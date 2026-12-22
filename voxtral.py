"""One non-streaming Voxtral request per uncached lesson, no automatic retries."""
import argparse, base64, getpass, hashlib, http.client, json, os, re, ssl, subprocess, sys, tempfile
from pathlib import Path
import certifi

def request(payload):
    key = os.environ.pop('MISTRAL_API_KEY', '') or getpass.getpass('Mistral API key (hidden): ')
    if not key.strip():
        sys.exit('Missing key')
    client = http.client.HTTPSConnection('api.mistral.ai', timeout=120,
        context=ssl.create_default_context(cafile=certifi.where()))
    try:
        client.request('POST','/v1/audio/speech', payload,
            {'Authorization':'Bearer '+key.strip(), 'Content-Type':'application/json'})
        response = client.getresponse()
        raw = response.read()
        if response.status != 200:
            try:
                error = json.loads(raw)
                msg = str(error.get('message') or error.get('detail') or error.get('error') or '')
                msg = msg.replace(key.strip(),'[redacted]')[:300]
            except (ValueError, AttributeError):
                msg = ''
            sys.exit(f'Mistral HTTP {response.status} {msg}')
        if raw.lstrip().startswith(b'{'):
            return base64.b64decode(json.loads(raw)['audio_data'],validate=True)
        return raw
    finally:
        client.close()

def validate(path):
    metadata = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,sample_rate:format=duration','-of','json',path]))
    if metadata['streams'][0]['codec_name']!='mp3' or float(metadata['format']['duration'])<=0:
        sys.exit('Unexpected audio format')
    stats = subprocess.run(['ffmpeg','-nostdin','-xerror','-i',path,'-af','volumedetect',
        '-f','null','-'],capture_output=True,text=True,check=True).stderr
    print(metadata, re.findall(r'(?:mean|max)_volume: .*',stats))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('lesson')
    parser.add_argument('--online',action='store_true')
    args=parser.parse_args()
    if not re.fullmatch('[0-9]{3,}',args.lesson): parser.error('Invalid lesson')
    folder=Path(__file__).resolve().parent/'lessons'/args.lesson
    script=folder/'script.txt'
    if folder.is_symlink() or script.is_symlink(): parser.error('No symlinks')
    source=script.read_text().strip()
    if not 1<=len(source)<=2500: parser.error('Invalid length')
    params=dict(model='voxtral-mini-tts-3-1',voice_id='voice_3137',expressiveness=4,
                response_format='mp3',stream=False)
    payload=json.dumps(dict(params,input=source),ensure_ascii=False).encode()
    dest=folder/('voxtral-'+hashlib.sha256(payload).hexdigest()[:12])
    if dest.exists():
        validate(dest/'normal.mp3')
    elif args.online:
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            root=Path(temp)/'result'
            root.mkdir()
            audio=root/'normal.mp3'
            audio.write_bytes(request(payload))
            validate(audio)
            (root/'info.json').write_text(json.dumps(params,indent=2))
            root.rename(dest)
    else:
        parser.error('No cache. Use --online for a billable request.')
    print(dest/'normal.mp3')

if __name__=='__main__': main()
