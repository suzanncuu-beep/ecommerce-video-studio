"""Build disposable hook reels and audio checkpoints from a checked video-batch.json."""
import argparse, json, math, re, subprocess, tempfile, wave
from pathlib import Path
from batch import digest, require, write

def ff(*args,stdin=None):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','2',*map(str,args)],
        input=stdin,check=True,stdout=subprocess.PIPE).stdout
def frames(path):
    return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(path)]))
def clip(path,begin,dur):
    return bytearray(ff('-ss',round(begin,4),'-i',path,'-t',dur,'-vn','-af','afade=t=in:d=0.012,afade=t=out:st='+str(dur-.08)+':d=0.075','-f','s16le','-ar','48000','-ac','2','-'))
def badge(index):
    """Draw digits with seven segments, independent of installed fonts."""
    digits=('abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg')
    segments={'a':(2,0,12,3),'b':(13,2,3,12),'c':(13,16,3,12),'d':(2,27,12,3),
              'e':(0,16,3,12),'f':(0,2,3,12),'g':(2,14,12,3)}
    label=f'{index:02d}'
    ops=[f'drawbox=38:67:{22*len(label)+26}:54:0x19372B@0.86:t=fill']
    for i,num in enumerate(label):
        for part in digits[int(num)]:
            x,y,w,h=segments[part]
            ops.append(f'drawbox={54+22*i+x}:{79+y}:{w}:{h}:white:t=fill')
    return ','.join(ops)

def review(root,grouped,numbers=False):
    f=root/'video-batch.json'
    data=json.loads(f.read_text('utf-8-sig'));items=data['items']
    require(data.get('decoded') and items,'先运行 batch.py check --full')
    movies=[root/x['file'] for x in items]
    require(set(movies)=={p for p in (root/'成片').rglob('*') if p.suffix.lower()=='.mp4'},'片单已改变，请重新核对')
    for i,x in enumerate(items):
        require(movies[i].resolve().is_relative_to(root) and movies[i].resolve().is_relative_to((root/'成片').resolve()) and digest(movies[i])==x['sha256'],'文件已改变 '+x['name'])
    out=root/'审片';out.mkdir(exist_ok=True)
    rows={};checks=[];opening=[];marks=[]
    with tempfile.TemporaryDirectory(dir=out)as tmp:
        scratch=Path(tmp)
        for i,(path,item)in enumerate(zip(movies,items)):
            info=data['notes'].get(item['name'],{})
            group=item['group']
            if grouped:rows.setdefault(group,[]).append(i)
            vf="fps=30,scale=720:1280:flags=bicubic,format=yuv420p"
            if numbers:
                vf+=','+badge(i+1)
            ff('-i',path,'-an','-frames:v','90','-vf',vf,'-c:v','libx264','-preset','veryfast','-threads','3','-crf','18','-g','90',scratch/f'h{i}.ts')
            a=clip(path,0,3)
            require(len(a)==576000,'开场音频不足三秒 '+item['name'])
            opening.append(a)
            # Use source timelines where available. Similarity flags are suggestions for visual review.
            shot=info.get('opening_shot',{})
            if shot.get('source') and shot.get('end',0)>shot.get('start',0):
                for j,old in marks:
                    if shot['source']==old['source'] and min(shot['end'],old['end'])-max(shot['start'],old['start'])>.35:
                        checks.append([j+1,i+1])
                marks.append((i,shot))
        def concat(name,ind):
            lst=scratch/'files.txt'
            lst.write_text(''.join("file 'h%d.ts'\n"%i for i in ind),'ascii')
            dest=scratch/'reel.mp4'
            ff('-f','concat','-safe','1','-i',lst,'-f','s16le','-ar','48000','-ac','2','-i','pipe:0','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dest,stdin=b''.join(opening[i]for i in ind))
            require(frames(dest)==90*len(ind),'连看帧数异常')
            dest.replace(out/name)
        concat('00_前三秒连看.mp4',range(len(items)))
        for j,(name,indices) in enumerate(rows.items(),1):
            label=re.sub(r'[^\w-]','_',name)[:40]
            concat(f'{j:02d}_{label}_开场.mp4',indices)
        cues=[]
        with wave.open(str(scratch/'listen.wav'),'wb')as fp:
            fp.setparams((2,2,48000,0,'NONE','NONE'))
            for i,(path,item)in enumerate(zip(movies,items)):
                meta=data['notes'].get(item['name'],{})
                points=meta.get('joins') or ([item['join']] if item.get('join') else [])
                for pt in sorted(set(points)):
                    require(0<pt<item['seconds'] and math.isfinite(pt),'衔接点超出成片 '+item['name'])
                    start=max(0,pt-3);dur=round(min(item['seconds'],pt+3)-start,4)
                    buf=clip(path,start,dur)
                    require(abs(len(buf)/192000-dur)<.08,'试听音频长度异常')
                    cues.append(dict(no=i+1,at=pt,from_sec=round(fp.tell()/48000,3),name=item['name']))
                    fp.writeframes(buf);fp.writeframes(bytes(57600))
        if cues:
            ff('-i',scratch/'listen.wav','-ar',24000,'-ac',1,'-b:a','80k',scratch/'join.mp3')
            (scratch/'join.mp3').replace(out/'口播接缝试听.mp3')
            (out/'试听索引.txt').write_text('\n'.join(f"{x['from_sec']:7.2f} 秒　{x['name']}　原片 {x['at']:.2f} 秒处" for x in cues),'utf-8-sig')
        data['preview']=dict(clip_count=len(items),cut_count=len(cues),shared_shots=checks,order=[x['sha256']for x in items])
        write(f,data)
        print('开场',len(items),'处，口播接缝',len(cues),'处。按原片时间重叠需回看',checks)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--groups',action='store_true')
    parser.add_argument('--numbers',action='store_true',help='仅在审片汇编显示顺序号')
    args=parser.parse_args()
    review(args.folder.resolve(),args.groups,args.numbers)
