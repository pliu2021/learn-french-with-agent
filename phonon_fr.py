"""Gradium phonon-40m-fr, pinned Q8 model. Network only during --install."""
from pathlib import Path
import json, argparse, shutil, hashlib, os, re, sys, tempfile, time, wave
import ptts
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = ROOT/'voices'/'phonon-40m-fr'
REV = 'dfb11c3a9bf695b4276d3fa6a79c99030e96813e'
FILES = {
    'tokenizer.json':'e2d7bebf27916234f26883ad8e55c5219d0ae148',
    'config.json':'1dea1b999c441ebfdbf2f88a0f655636daabb09e',
    'tokenizer.model':'6ff32b815a8325c2989b1b140794cb18ec4ffabda8fc80df955fa336cd58b162',
    'default-voice.safetensors':'a8c97074fdb4044fc8da2873bdccd8b2a64beeedab859d241d5fc11c0c400aad',
    'model.q8.gguf':'5582f05aae9bd8fffcdf19782e5ca4c14a9c15c2233d9be6bd98e656762f5c97',
}

def valid(path, name=None):
    name = name or path.name
    if not path.is_file():
        return False
    data = path.read_bytes()
    digest = (hashlib.sha1(f'blob {len(data)}\0'.encode()+data)
              if name.endswith('.json') else hashlib.sha256(data))
    return digest.hexdigest()==FILES[name]

def install():
    MODEL.mkdir(parents=True,exist_ok=True)
    downloads=Path.home()/'Downloads'
    for name in FILES:
        if valid(MODEL/name):
            continue
        base=Path(name)
        for folder in (downloads,downloads/'phonon-40m-fr',downloads/'gradium-phonon-40m-fr'):
            if not folder.is_dir() or folder.is_symlink(): continue
            candidates=[folder/name,*folder.glob(base.stem+' *'+base.suffix)]
            for src in candidates:
                if src.is_symlink() or not src.is_file() or src.stat().st_size>80000000: continue
                if not valid(src,name): continue
                with tempfile.TemporaryDirectory(dir=MODEL) as tmp:
                    copy=Path(tmp)/name
                    shutil.copyfile(src,copy)
                    if not valid(copy): sys.exit('文件校验失败 '+name)
                    copy.replace(MODEL/name)
                print('已校验并复制',name,flush=True)
                break
            if valid(MODEL/name): break

def check(path):
    with wave.open(str(path),'rb') as wav:
        if (wav.getframerate(),wav.getsampwidth(),wav.getnchannels())!=(24000,2,1):
            sys.exit('WAV 格式异常')
        samples=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2')
        if len(samples)<2400 or np.max(np.abs(samples.astype(float)))<100:
            sys.exit('音频过短或无声')
        print(f'{len(samples)/24000:.2f} s, 24 kHz')

import random, fcntl

def choose(state, lesson):
    assigned=state['assigned']
    if lesson in assigned:
        return assigned[lesson]
    queue=state['remaining']
    if not queue:
        queue.extend(range(1,16))
        previous=list(assigned.values())[-1] if assigned else None
        random.shuffle(queue)
        for favorite in (1,2):
            queue.remove(favorite)
        for pos,num in zip(sorted([0,random.randrange(1,5)]),random.sample([1,2],2)):
            queue.insert(pos,num)
        if queue[0]==previous:
            j=queue.index(3-previous)
            queue[0],queue[j]=queue[j],queue[0]
    assigned[lesson]=queue.pop(0)
    return assigned[lesson]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('lesson',nargs='?',default='001')
    parser.add_argument('--install',action='store_true')
    parser.add_argument('--voice',default='default')
    args=parser.parse_args()
    if not re.fullmatch('[0-9]{3,}',args.lesson): parser.error('课号应为三位以上数字')
    if args.install: install()
    missing=[name for name in FILES if not valid(MODEL/name)]
    if missing: sys.exit('未安装或校验未通过，请运行「安装法语语音.command」: '+', '.join(missing))
    os.environ['HF_HUB_OFFLINE']='1'
    lesson=ROOT/'lessons'/args.lesson
    text=(lesson/'script.txt').read_text().strip()
    if not text: sys.exit('原文为空')
    statefile=ROOT/'voices/fr/rotation.json'
    auto=args.voice=='default'
    if auto:
        lock=(statefile.parent/'.rotation.lock').open('a')
        fcntl.flock(lock,fcntl.LOCK_EX)
        state=json.loads(statefile.read_text())
        args.voice=str(choose(state,args.lesson))
    voicefile=None
    tag=''
    if args.voice!='default':
        folder=ROOT/'voices/fr'
        rows=json.loads((folder/'manifest.json').read_text())['voices']
        voice=next((v for i,v in enumerate(rows,1) if args.voice.casefold() in
                    (str(i),f'{i:02}',v['name'].casefold())),None)
        if not voice: parser.error('请使用音色名或 01 到 15 的编号')
        voicefile=folder/(voice['id']+'.safetensors')
        tag=hashlib.sha256(voicefile.read_bytes()).hexdigest()
        if tag!=voice['sha256']: sys.exit('音色校验未通过')
        print(voice['name'])
        if voice['name']=='Hélène':
            tag=''
            voicefile=None
    key=hashlib.sha256((REV+ptts.__version__+tag+text).encode()).hexdigest()[:12]
    dest=lesson/f'phonon-{key}.wav'
    if not dest.exists():
        ptts.set_num_threads(4)
        start=time.monotonic()
        model=ptts.TTS(str(MODEL),lang='fr',device='cpu',quant='q8')
        print('本地合成中…',model.device,model.quant,flush=True)
        with tempfile.TemporaryDirectory(dir=lesson) as tmp:
            out=Path(tmp)/'speech.wav'
            if voicefile:
                model.add_voice(voice['name'],str(voicefile))
            model.save(str(out),text,voice=voice['name'] if voicefile else None)
            check(out)
            out.rename(dest)
        print(f'合成耗时 {time.monotonic()-start:.1f} 秒')
    else:
        check(dest)
    if auto:
        tmpstate=statefile.with_suffix('.tmp')
        tmpstate.write_text(json.dumps(state,indent=2)+'\n')
        tmpstate.replace(statefile)
        lock.close()
    print(dest)

if __name__=='__main__': main()
