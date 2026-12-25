"""Render one reviewed edit. Only uses local media and never sends or replaces an asset."""
import argparse, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path

def require(ok, message):
    if not ok:
        raise ValueError(message)

def tc(t, ass=False):
    scale=100 if ass else 1000
    sec, frac=divmod(round(t*scale),scale)
    minutes, sec=divmod(sec,60)
    return f'0:{minutes:02}:{sec:02}.{frac:02}' if ass else f'00:{minutes:02}:{sec:02},{frac:03}'

def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))

def captions(rows, font, seconds, endpoint):
    require(rows and re.fullmatch(r'[^,\r\n{}\\]+',font), '缺字幕或字体名称无效')
    ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 2','ScaledBorderAndShadow: yes','[V4+ Styles]',
      'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
      f'Style: Body,{font},85,&H00FFFFFF,&H00FFFFFF,&H07070707,&H66000000,-1,0,0,0,100,100,1,0,1,5.5,2,5,0,0,0,1',
      '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    srt=[]
    prev=0
    for i,row in enumerate(rows,1):
        a,b,line,*rest=row
        require(prev<=a and a+.1<=b<=seconds+.002 and line.strip() and len(line)<=18 and not re.search(r'[\r\n{}\\]',line),f'检查第 {i} 条字幕时间、文本或断行')
        prev=b
        srt.append(f'{i}\n{tc(a)} --> {tc(b)}\n{line}\n')
        size=min(100 if a<3 else 86,int(920/len(line)))
        if rest and rest[0]:
            word=rest[0]
            require(word in line,f'第 {i} 条强调词不匹配')
            line=line.replace(word,r'{\c&H56E7FF&}'+word+r'{\c&HFFFFFF&}',1)
        ass.append(f'Dialogue: 0,{tc(a,True)},{tc(b,True)},Body,,0,0,0,,'+r'{\pos(503,1324)\fs%d}'%size+line)
    if endpoint:
        require(len(endpoint)<=16 and not re.search(r'[\r\n{}\\]',endpoint),'检查收尾短句')
        ass.append(f'Dialogue: 1,{tc(max(0,seconds-2),True)},{tc(seconds,True)},Body,,0,0,0,,'+r'{\pos(500,310)\fs52\fad(100,120)}'+endpoint)
    return '\n'.join(ass)+'\n','\n'.join(srt)+'\n'

def render(spec):
    spec=Path(spec).resolve()
    d=json.loads(spec.read_text(encoding='utf-8-sig'))
    def media(name):
        p=(spec.parent/name).resolve(strict=True)
        require(p.is_file(),'找不到素材 '+str(p))
        return p
    movie=(spec.parent/d['output']).resolve()
    subtitle=movie.with_suffix('.srt')
    require(movie.suffix.lower()=='.mp4' and not movie.exists() and not subtitle.exists(),'输出名已用或扩展名不正确，另存新版')
    voice=media(d['voice'])
    font=media(d['font_file'])
    require(font.suffix.lower() in ('.ttf','.otf','.ttc'),'字体格式不支持')
    inputs=[]
    graph=[]
    current=0
    lengths={}
    for j,(name,start,stop) in enumerate(d['shots']):
        file=media(name)
        if file not in lengths:
            lengths[file]=duration(file)
        frames=round(30*stop)-current
        require(frames>0 and start>=0 and start+frames/30<=lengths[file]+.02,f'镜头 {j+1} 时长不足或终点错误')
        if frames<=12:
            print(f'复看镜头 {j+1}，从 {current/30:.3f} 秒开始，仅 {frames} 帧，请确认动作完整')
        inputs.extend(['-threads','2','-ss',str(start),'-t',str(frames/30+.06),'-i',str(file)])
        graph.append(f'[{j}:v]setpts=PTS-STARTPTS,fps=30,scale=1080:1920:force_original_aspect_ratio=increase:force_divisible_by=2,crop=1080:1920,setsar=1,format=yuv420p,trim=end_frame={frames},settb=1/30,setpts=N[c{j}]')
        current+=frames
    nc=len(d['shots'])
    seconds=current/30
    require(nc and seconds<3600 and .0<=seconds-duration(voice)+.08<=1.65,'镜头总长和口播不匹配，调整尾音或镜头时长')
    ass,srt=captions(d['captions'],d['font_name'],seconds,d.get('end_text') if d.get('show_end_text') is True else None)
    graph.append(''.join(f'[c{i}]'for i in range(nc))+f'concat=n={nc}:v=1:a=0,ass=filename=sub.ass:fontsdir=fonts,format=yuv420p[v]')
    inputs.extend(['-i',str(voice)])
    graph.append(f'[{nc}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=72,loudnorm=I=-16:TP=-2:LRA=8,aresample=48000,apad,atrim=duration={seconds}[sp]')
    src='sp'
    if d.get('music'):
        bg=media(d['music'])
        offset=float(d.get('music_start',0))
        gain=float(d.get('music_lufs',-29))
        require(0<=offset and duration(bg)>=offset+seconds-.01 and -50<=gain<=-12,'配乐时间或响度设置不合适')
        inputs.extend(['-ss',str(offset),'-t',str(seconds),'-i',str(bg)])
        graph.append(f'[{nc+1}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I={gain}:TP=-5:LRA=9,aresample=48000,afade=t=in:d=0.1,afade=t=out:st={max(0,seconds-.65)}:d=0.65[bed]')
        graph.append('[sp][bed]amix=inputs=2:duration=first:normalize=0[mix]')
        src='mix'
    graph.append(f'[{src}]alimiter=limit=0.90:level=0:latency=1[a]')
    movie.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=movie.parent) as td:
        tmp=Path(td)
        (tmp/'fonts').mkdir()
        shutil.copy2(font,tmp/'fonts'/font.name)
        (tmp/'sub.ass').write_text(ass,'utf-8-sig')
        (tmp/'out.srt').write_text(srt,'utf-8-sig')
        cmd=['ffmpeg','-nostdin','-v','verbose','-nostats','-filter_complex_threads','4',*inputs,'-filter_complex',';'.join(graph),'-map','[v]','-map','[a]','-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-threads:v','4','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-g','60','-c:a','aac','-ar','48000','-ac','2','-b:a','192k','-movflags','+faststart','out.mp4']
        r=subprocess.run(cmd,cwd=tmp,capture_output=True)
        log=r.stderr.decode('utf8','replace')
        require(r.returncode==0,log[-1200:])
        selected=sorted({line.split('fontselect:')[-1].strip()for line in log.splitlines() if 'fontselect:'in line})
        require(selected and 'Glyph 0x'not in log and 'failed to find any fallback'not in log,'检查缺字及回退字体 '+str(selected))
        print('实际字体',selected)
        streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json','out.mp4'],cwd=tmp))['streams']
        require(int(streams[0]['nb_frames'])==current and abs(float(streams[1]['duration'])-seconds)<.09,'导出帧数或音画时长异常')
        require(not movie.exists()and not subtitle.exists(),'同名输出已生成')
        (tmp/'out.srt').rename(subtitle)
        (tmp/'out.mp4').rename(movie)
    print(movie,round(seconds,2),'秒',nc,'个镜头')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    render(parser.parse_args().spec)
