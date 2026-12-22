import wave,hashlib,subprocess,zipfile
from pathlib import Path
import numpy as np
root=Path('samples')
seen=set()
audio=bytearray()
chapters=[]
files=[root/'index.html',root/'texte.txt']
for i,row in enumerate(Path('voices/fr/list.txt').read_text().splitlines(),1):
 p=root/f'{i:02}.wav'
 files.append(p)
 with wave.open(str(p)) as f:
  assert f.getparams()[:3]==(1,2,24000)
  data=f.readframes(f.getnframes())
  assert len(data)==f.getnframes()*2
  seen.add(hashlib.sha256(data).digest())
  a=np.frombuffer(data,dtype='<i2').astype(float)/32768
  print(i,round(len(a)/24000,2),round(20*np.log10(np.max(abs(a))),2),int(sum(abs(a)>.9999)))
  t=round(len(audio)/48000)
  chapters.append(f'{t//60:02}:{t%60:02}  {i:02}  {row.split()[0]}')
  audio.extend(data)
  audio.extend(bytes(28800))
assert len(seen)==15
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','pipe:0','-b:a','112k',str(root/'Voix.mp3')],input=audio,check=True)
(root/'Voix.txt').write_text('\n'.join(chapters))
with zipfile.ZipFile('Phonon-FR.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[root/'Voix.mp3',root/'Voix.txt']:z.write(p)
