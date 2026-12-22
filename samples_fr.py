from pathlib import Path
from phonon_fr import ROOT,MODEL,check,ptts,hashlib
import json, tempfile
folder=ROOT/'voices/fr'
out=ROOT/'samples'
out.mkdir(exist_ok=True)
text="Salut ! Tu sais quoi ? J’ai enfin trouvé un petit café près de la gare. On s’y retrouve demain vers dix heures et demie ? Si tu préfères, on peut aussi y aller samedi."
(out/'texte.txt').write_text(text)
ptts.set_num_threads(4)
model=ptts.TTS(str(MODEL),lang='fr',device='cpu',quant='q8')
for i,v in enumerate(json.loads((folder/'manifest.json').read_text())['voices'],1):
 voice=folder/(v['id']+'.safetensors')
 assert hashlib.sha256(voice.read_bytes()).hexdigest()==v['sha256']
 dest=out/f"{i:02}.wav"
 print(i,v['name'],flush=True)
 with tempfile.TemporaryDirectory(dir=out) as d:
  file=Path(d)/dest.name
  model.add_voice(v['name'],str(voice))
  model.save(str(file),text,voice=v['name'],seed=42,temperature=0.3)
  check(file)
  file.replace(dest)
