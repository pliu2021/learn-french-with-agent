from pathlib import Path
import subprocess as sp,json,hashlib,concurrent.futures
def get(url):return sp.check_output(['curl','-fsSL','--retry','2',url])
data=json.loads(get('https://huggingface.co/api/models/gradium/phonon-voices?blobs=true'))
items={i['rfilename']:i for i in data['siblings']}
folder=Path('voices/fr')
def fetch(line):
 name,vid=line.split()
 key='voices/'+vid+'.safetensors'
 digest=items[key]['lfs']['sha256']
 path=folder/Path(key).name
 local=Path('voices/phonon-40m-fr/default-voice.safetensors') if name=='Hélène' else path
 buf=local.read_bytes() if local.exists() else get('https://huggingface.co/gradium/phonon-voices/resolve/'+data['sha']+'/'+key)
 assert hashlib.sha256(buf).hexdigest()==digest
 path.write_bytes(buf)
 print(name,len(buf),flush=True)
 return dict(name=name,id=vid,sha256=digest)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 rows=list(pool.map(fetch,(folder/'list.txt').read_text().splitlines()))
(folder/'manifest.json').write_text(json.dumps(dict(revision=data['sha'],voices=rows),ensure_ascii=False,indent=2))
