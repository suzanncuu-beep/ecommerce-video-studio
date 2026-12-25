"""One product per workspace. No browser calls, no generation fees and no uploads."""
import argparse, csv, hashlib, json, math, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote
from fractions import Fraction

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def write(p,d):
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=p.parent,delete=False) as tmp:
        json.dump(d,tmp,ensure_ascii=False,indent=2)
    Path(tmp.name).replace(p)

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()

def caption_info(file,sec,avoid):
    lines=[]
    prev=0
    cues=re.split(r'\n\s*\n',file.read_text('utf-8-sig').strip())
    for cue in cues:
        parts=cue.strip().splitlines()
        require(len(parts)>=3 and parts[0].strip().isdigit(),'字幕格式错误 '+str(file))
        def t(s):
            h,m,ss=s.strip().replace(',','.').split(':')
            return int(h)*3600+int(m)*60+float(ss)
        a,b=map(t,parts[1].split('-->'))
        text=''.join(parts[2:]).strip()
        require(prev-.002<=a<b<=sec+.08 and text,'字幕时序错误 '+cue[:72])
        lines.append([a,b,text])
        prev=b
    alltext=''.join(q[2]for q in lines)
    for w in avoid:
        require(not w or w not in alltext,'禁用项 '+w+' '+str(file))
    return ' / '.join(q[2] for q in lines if q[0]<3),len(lines)

def run_check(root,d,full,allow_missing_srt=False):
    directory=root/'成片'
    def order(path):
        match=re.match(r'(\d+)',path.stem)
        return (int(match[1]) if match else math.inf,path.stem.casefold(),path.as_posix())
    files=sorted((p for p in directory.rglob('*')if p.is_file()and p.suffix.lower()=='.mp4'),key=order)
    require(files and (not d['count'] or len(files)==d['count']),f'发现 {len(files)} 条，预期 '+str(d['count']))
    ids=set()
    hashes=set()
    out=[]
    for p in files:
        require(p.resolve().is_relative_to(root) and p.resolve().is_relative_to(directory.resolve()),'成片文件越界')
        require(p.stem.casefold()not in ids,'成片重名 '+p.name)
        ids.add(p.stem.casefold())
        sha=digest(p)
        require(sha not in hashes,'成片内容重复 '+p.name)
        hashes.add(sha)
        media=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))
        v=next(x for x in media['streams']if x['codec_type']=='video')
        a=next((x for x in media['streams']if x['codec_type']=='audio'),None)
        require(a,'没有音频 '+p.name)
        seconds=float(v['duration'])
        require(d['min_sec']-.01<=seconds<=d['max_sec']+.01,'时长越界 '+p.name)
        require(abs(float(a['duration'])-seconds)<.10,'音画时长不一致 '+p.name)
        require([v['width'],v['height']]==d['size'] and abs(float(Fraction(v['avg_frame_rate']))-d['fps'])<.06,'画幅或帧率有误 '+p.name)
        require(v['codec_name']=='h264'and a['codec_name']=='aac','编码有误 '+p.name)
        srts=[s for s in (p.with_suffix('.srt'),root/'字幕'/(p.stem+'.srt'))if s.is_file()]
        require(len(srts)==1 or (not srts and allow_missing_srt),'缺少或有重名字幕 '+p.name)
        if srts:
            require(srts[0].resolve().is_relative_to(root),'字幕文件越界')
            intro,n=caption_info(srts[0],seconds,d.get('avoid',[]))
        else:
            require(not d.get('avoid'),'未提供字幕，无法核对禁用项 '+p.name)
            intro,n='',0
        meta=d.get('notes',{}).get(p.stem,{})
        group=meta.get('group')or(p.parent.name if p.parent!=directory else (p.stem.split('_',2)+['其他'])[1])
        details=dict(file=p.relative_to(root).as_posix(),name=p.stem,group=group,sha256=sha,seconds=round(seconds,3),intro=intro,cues=n,voice=meta.get('voice','未标注'),join=meta.get('join'),srt=srts[0].relative_to(root).as_posix() if srts else None,warnings=[])
        if not srts:details['warnings'].append('未提供 SRT，未检查字幕')
        elif not intro:details['warnings'].append('前三秒无字幕')
        if full:
            cmd=['ffmpeg','-nostdin','-v','info','-nostats','-xerror','-threads','3','-i',str(p),'-map','0:v:0','-map','0:a:0','-vf','scale=180:-2,blackdetect=d=0.22:pix_th=0.06,freezedetect=n=-55dB:d=0.8','-af','volumedetect','-f','null','-']
            r=subprocess.run(cmd,capture_output=True)
            log=r.stderr.decode('utf8','replace')
            require(r.returncode==0,log[-540:])
            alerts=[x.strip()for x in log.splitlines()if 'black_start:'in x or 'freeze_start:'in x]
            details['warnings']+=alerts
            for k in ('mean_volume','max_volume'):
                hit=re.search(k+r':\s+(-?[.0-9]+) dB',log)
                require(hit,'未取得音频数据 '+p.name)
                details[k]=float(hit[1])
            require(details['mean_volume']>-70,'近静音 '+p.name)
            if details['max_volume']>=-.1:details['warnings'].append('检查峰值和失真')
        out.append(details)
    old=[(x['file'],x['sha256'])for x in d.get('items',[])]
    new=[(x['file'],x['sha256'])for x in out]
    if d.get('receipt') and sorted(old)!=sorted(new):
        raise ValueError('文件已变化，保留既有入库记录，另建修订批次')
    if old!=new:d.pop('preview',None)
    if not full and d.get('decoded') and old==new:
        for item,prior in zip(out,d['items']):
            for key in ('mean_volume','max_volume'):
                if key in prior:item[key]=prior[key]
            item['warnings']+= [x for x in prior['warnings']if x not in ('前三秒无字幕','未提供 SRT，未检查字幕')]
    else:d['decoded']=full
    d['items']=out
    print(len(out),'条，独立开场字幕',len(set(x['intro']for x in out if x['intro'])),'需复看',[(x['name'],x['warnings']) for x in out if x['warnings']][:8])

def reconcile(root,d,source):
    require(d.get('items') and d.get('category'),'先核对成片，并填写实际云端分类全路径')
    require(not d.get('count') or len(d['items'])==d['count'],'数量不一致')
    with source.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    expected={x['name']:x for x in d['items']}
    seen={}
    canon=lambda s:re.sub(r'\s*/\s*','/',s.strip())
    for row in rows:
        name=row['成片文件名'].strip().removesuffix('.mp4')
        if name not in expected:continue
        rid=row['素材ID'].strip()
        require(name not in seen and rid.isdigit() and rid not in [x['id']for x in seen.values()],'重名或 ID 异常 '+name)
        require(canon(row['分类'])==canon(d['category']),'分类不符 '+name)
        require(row['云端状态'].strip()and not any(s in row['云端状态'] for s in ('失败','上传中','待核验','未完成','拒绝','驳回','已删除')),'核对云端状态 '+name)
        labels=[s.strip()for s in re.split('[、,，|]',row.get('标签',''))]
        require(set(d.get('tags',[])).issubset(labels),'标签不符 '+name)
        require(digest(root/expected[name]['file'])==expected[name]['sha256'],'本地版本已变化 '+name)
        seen[name]=dict(id=rid,status=row['云端状态'],tags=labels,category=row['分类'])
    require(set(seen)==set(expected),'缺记录 '+str(sorted(set(expected)-set(seen))[:10]))
    for name,prior in d.get('receipt',{}).items():
        require(seen[name]['id']==prior['id'],'同名 ID 发生变化，需核对历史版本')
    d['receipt']=seen
    print('回执文件与本地清单匹配',len(seen),'条。仍需以本次真实分类页回读为准。')

def gallery(root,d):
    require(d.get('items'),'先运行 check')
    for x in d['items']:
        for key in ('file','srt'):
            if key=='srt' and x[key] is None:continue
            src=(root/x[key]).resolve()
            require(not Path(x[key]).is_absolute() and src.is_relative_to(root) and src.is_file(),'缺失或非本批文件，请重新检查')
        require(digest(root/x['file'])==x['sha256'],'成片内容已变更，请重新检查')
    template=(Path(__file__).parent.parent/'assets'/'review.html').read_text('utf8')
    reel='审片/00_前三秒连看.mp4'
    ready=d.get('preview',{}).get('order')==[x['sha256']for x in d['items']] and (root/reel).is_file()
    notes=d.get('notes',{})
    obj=dict(product=d['product'],reel=quote(reel) if ready else None,
             items=[{**{k:x[k] for k in ('name','seconds','intro','group','voice','join','sha256')},'file':quote(x['file']),'srt':quote(x['srt']) if x['srt'] else None,
                'review':notes.get(x['name'],{}).get('review',''),
                'bgm':notes.get(x['name'],{}).get('music','')}for x in d['items']])
    refs=d.get('comparisons',[])
    if refs:
        require(len(refs)==2,'对照页需要两条参考原片')
        comp={**obj,'context':d.get('comparison_context',''),'defaultIndex':d.get('comparison_index',0),'references':[]}
        for ref in refs:
            src=(root/ref['file']).resolve()
            require(src.is_relative_to((root/'参考原片').resolve()) and src.is_relative_to(root) and src.is_file(),'需将对照原片单独放在批次下的参考原片目录')
            require(digest(src)==ref['sha256'],'参考原片校验不符')
            comp['references'].append({k:ref[k] for k in ('label','title','sub','note')}|{'file':quote(src.relative_to(root).as_posix())})
        obj['compare']=quote('01_原片对照.html')
        view=(Path(__file__).parent.parent/'assets'/'compare.html').read_text('utf8')
        (root/'01_原片对照.html').write_text(view.replace('@@DATA@@',json.dumps(comp,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')),'utf8')
    data=json.dumps(obj,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
    target=root/'00_成片选片.html'
    target.write_text(template.replace('@@DATA@@',data),'utf8')
    print(target)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['init','check','match','gallery'])
    p.add_argument('folder',type=Path)
    p.add_argument('--product')
    p.add_argument('--count',type=int)
    p.add_argument('--category')
    p.add_argument('--full',action='store_true')
    p.add_argument('--allow-missing-srt',action='store_true',help='仅允许缺失字幕，仍检查已有字幕和重名')
    p.add_argument('--csv',type=Path)
    args=p.parse_args()
    root=args.folder.resolve()
    state=root/'video-batch.json'
    if args.action=='init':
        require(args.product and not state.exists() and (args.count is None or args.count>0),'请指定产品和有效数量，已有批次请续做')
        root.mkdir(exist_ok=True,parents=True)
        (root/'成片').mkdir(exist_ok=True)
        d=dict(product=args.product,category=args.category,count=args.count,min_sec=30,max_sec=60,size=[1080,1920],fps=30,avoid=[],tags=[],facts=[],references=[],notes={},credits=[],items=[])
    else:
        d=json.loads(state.read_text('utf-8-sig'))
        if args.action=='gallery':
            gallery(root,d)
            return
        if args.action=='check':run_check(root,d,args.full,args.allow_missing_srt)
        if args.action=='match':
            require(args.csv,'提供 --csv 真实回读文件')
            reconcile(root,d,args.csv)
    write(state,d)
    print(state)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError)as exc:
        sys.exit(str(exc))
