"""Generate and validate local lesson audio. Only script.txt goes to TTS."""
import argparse, hashlib, json, os, re, subprocess as sp, tempfile, time
from pathlib import Path

def run(*args):
    return sp.check_output(list(map(str,args)), timeout=90, text=True)

def stamp(t):
    h,m,s,ms=map(int,re.split('[:,]',t))
    return h*3600+m*60+s+ms/1000

def check(base,source):
    audio=base.with_suffix('.mp3')
    sub=base.with_suffix('.srt').read_text()
    clean=lambda t: re.sub(r'[\W_]+','',t.casefold())
    blocks=[b.splitlines() for b in re.split(r'\n\s*\n',sub.strip())]
    if clean(' '.join(' '.join(b[2:]) for b in blocks))!=clean(source):
        raise ValueError('字幕与原文不符，请检查数字、缩写或缺失内容')
    spans=[tuple(map(stamp,b[1].split(' --> '))) for b in blocks]
    duration=float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio))
    if not all(0<=a<b<=duration+.25 for a,b in spans) or abs(duration-spans[-1][1])>1.5:
        raise ValueError('时间轴异常')
    stats=sp.run(['ffmpeg','-nostdin','-xerror','-i',audio,'-af','volumedetect','-f','null','-'],capture_output=True,text=True,check=True).stderr
    peak=float(re.search(r'max_volume: ([-.\d]+)',stats)[1])
    mean=float(re.search(r'mean_volume: ([-.\d]+)',stats)[1])
    if not -38<mean<-9 or peak>=0: raise ValueError('音量异常')
    print(f'{base.name}  {duration:.2f}s  peak {peak} dBFS  {len(spans)} segments')
    return spans,duration

def render(root,voice,source,rates,pitch):
    script=root.parent/"input.txt"
    script.write_text(source)
    for name,rate in zip(('normal','slow'),rates):
        base=root/name
        for attempt in range(3):
            try:
                run('.online/bin/edge-tts','--voice',voice,'--rate='+rate,'--pitch='+pitch,'--file',script,
                    '--write-media',base.with_suffix('.mp3'),'--write-subtitles',base.with_suffix('.srt'))
                break
            except (sp.CalledProcessError,sp.TimeoutExpired):
                if attempt==2: raise RuntimeError('在线语音服务不可用，保留已有音频') from None
                time.sleep(2**attempt)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('lesson',type=str)
    parser.add_argument('--voice',choices=['Yvette','Yves'],default='Yvette')
    parser.add_argument('--online',action='store_true',help='允许发送本课虚构原文')
    parser.add_argument('--style',choices=['standard','creative'],default='standard')
    args=parser.parse_args()
    if not re.fullmatch('[0-9]{3,}',args.lesson): parser.error('课号应为三位以上数字')
    folder=Path('lessons')/args.lesson
    script=folder/'script.txt'
    if folder.is_symlink() or script.is_symlink(): parser.error('拒绝链接文件')
    source=script.read_text().strip()
    if not 1<=len(source)<=2500: parser.error('请将原文分成短篇')
    voice='fr-FR-'+args.voice+'Neural'
    rates,pitch=['+0%','-18%'],'+0Hz'
    spoken=source
    signature=voice+'|0|-18|'+source
    if args.style=='creative':
        rates,pitch=['+6%','-13%'],'+5Hz'
        variant=folder/'creative.txt'
        if variant.is_symlink(): parser.error('拒绝链接文件')
        if variant.exists():
            spoken=variant.read_text().strip()
            if re.findall(r"\w+",spoken)!=re.findall(r"\w+",source) or len(spoken)>2500:
                parser.error('创意版只允许调整标点和空格')
        signature=json.dumps([voice,rates,pitch,spoken])
    key=hashlib.sha256(signature.encode()).hexdigest()[:12]
    dest=folder/('edge-'+key)
    if dest.exists():
        for name in ['normal','slow']: check(dest/name,source)
    else:
        if not args.online: parser.error('无缓存。确认原文可发送给微软后加 --online')
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            root=Path(tmp)/'out'
            root.mkdir()
            render(root,voice,spoken,rates,pitch)
            spans,d=check(root/'normal',source)
            _,slow=check(root/'slow',source)
            if slow<1.10*d: raise ValueError('慢速版时长异常')
            for i,(start,end) in enumerate(spans,1):
                run('ffmpeg','-nostdin','-v','error','-xerror','-i',root/'normal.mp3',
                    '-ss',max(0,start-.09),'-to',min(d,end+.09),root/f'{i:02}.wav')
            (root/'info.json').write_text(json.dumps(dict(voice=voice,rate=rates,pitch=pitch,style=args.style,seconds=[d,slow],segments=len(spans)),indent=2))
            root.rename(dest)
    print(dest.resolve())

if __name__=='__main__': main()
