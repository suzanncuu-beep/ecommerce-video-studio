"""Scan native content, including edits baked into a source. Output intervals are sampled at 30 fps."""
import argparse, csv, hashlib, json, statistics, subprocess, sys
from pathlib import Path
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
FPS=30

def detect(path):
    buf=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),
        '-map','0:v:0','-an','-vf','fps=30,scale=72:128:flags=bilinear','-f','rawvideo','-pix_fmt','bgr24','-'])
    frames=np.frombuffer(buf,np.uint8).reshape(-1,128,72,3)
    if not len(frames):
        raise ValueError('没有可用画面 '+str(path))
    # Compare whole images as well as the outer strips to reduce false positives on moving hands.
    y=frames[:,3:123:2,2:70:2,:].copy()
    err=np.abs(np.diff(y.astype(np.int16),axis=0)).mean(3)
    diff=err.mean((1,2))
    wide=(err>16).mean((1,2))
    edge=np.stack([err[:,:,:5],err[:,:,-5:]]).mean((0,2,3))
    hist=[]
    for frame in y:
        h=cv.calcHist([frame],[0,1,2],None,[8,8,8],[0,256]*3)
        hist.append(cv.normalize(h,h,alpha=1,norm_type=cv.NORM_L1))
    change=np.array([cv.compareHist(a,b,cv.HISTCMP_BHATTACHARYYA)for a,b in zip(hist,hist[1:])])
    signal=(.55*diff+.45*edge)*(.38+wide)*(.65+change)
    cuts=[0]
    for k,v in enumerate(signal):
        med=max(2.2,np.median(signal[max(0,k-5):k+6]))
        peak=v==max(signal[max(0,k-2):k+3])
        if peak and ((v>19 and v/med>2.4) or v>41 or (change[k]>.43 and v>9 and v>3.6*med)):
            cuts.append(k+1)
    cuts.append(len(frames))
    return list(zip(cuts,cuts[1:]))

def files(source):
    if source.is_file():
        yield source,None
        return
    state=json.loads((source/'video-batch.json').read_text('utf-8-sig'))
    for record in state['items']:
        p=(source/record['file']).resolve()
        if not p.is_relative_to(source.resolve()) or not p.is_relative_to((source/'成片').resolve()):
            raise ValueError('清单包含成片目录外的路径')
        yield p,record['sha256']

def scan(args):
    rows=[]
    for path,expected in files(args.source):
        with path.open('rb')as f:
            h=hashlib.sha256()
            for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
        if expected and h.hexdigest()!=expected:
            raise ValueError('文件已改变，请先更新批次检查 '+str(path))
        periods=detect(path)
        counts=[b-a for a,b in periods]
        short=0
        for a,b in periods:
            flag=b-a<=args.seconds*FPS+1e-6
            short+=int(flag)
            label=path.name if not path.name.lstrip().startswith(("=","-","+","@")) else "\u0027"+path.name
            rows.append([label,h.hexdigest(),a,b,round(a/FPS,4),round(b/FPS,4),b-a,round((b-a)/FPS,4),'复看' if flag else ''])
        print(path.name,'间隔数',len(periods),'最短帧',min(counts),'中位秒',round(statistics.median(counts)/FPS,3),'需复看',short,flush=True)
    if not rows:raise ValueError('输入为空')
    args.csv.parent.mkdir(parents=True,exist_ok=True)
    with args.csv.open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['文件','SHA256','起帧_30fps','截止帧不含_30fps','起秒','止秒','帧数_30fps','持续秒','疑似短镜头'])
        w.writerows(rows)
    print('总计需复看',sum(bool(x[-1])for x in rows),'处。另查叠化、口型、动作与停顿。')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path,help='单条视频或含 video-batch.json 的批次目录')
    p.add_argument('--csv',required=True,type=Path,help='新建的检查结果文件')
    p.add_argument('--seconds',type=float,default=.4,help='复看阈值，包含端点')
    args=p.parse_args()
    if not 0<args.seconds<60 or args.csv.suffix.lower()!='.csv' or args.csv.exists():
        p.error('请使用合理的复看阈值和未使用的 CSV 文件名')
    scan(args)
