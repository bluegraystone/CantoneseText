"""Restore CPU speech recognition files for the embedded Python 3.9 runtime."""
from pathlib import Path
import urllib.request as u, hashlib, json, zipfile, io
root = Path(__file__).resolve().parent / 'work'
for folder in ['temp','home','roles','output','asr','asrlib']:
    (root/folder).mkdir(exist_ok=True,parents=True)
def fetch(url):
    with u.urlopen(url,timeout=240) as f:
        return f.read()
def checked(url,sha):
    data=fetch(url)
    if hashlib.sha256(data).hexdigest()!=sha:
        raise ValueError('SHA256 mismatch')
    return data
repo='csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17'
meta=json.loads(fetch('https://huggingface.co/api/models/'+repo+'?blobs=true'))
for f in meta['siblings']:
    name=f['rfilename']
    if name not in ('model.int8.onnx','tokens.txt','LICENSE','README.md','test_wavs/yue.wav','test_wavs/zh.wav'): continue
    url='https://huggingface.co/'+repo+'/resolve/'+meta['sha']+'/'+name
    data=checked(url,f['lfs']['sha256']) if 'lfs' in f else fetch(url)
    if len(data)!=f['size']: raise ValueError(name)
    if 'lfs' not in f and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=f['blobId']: raise ValueError(name)
    (root/'asr'/Path(name).name).write_bytes(data)
wheel=next(f for f in json.loads(fetch('https://pypi.org/pypi/sherpa-onnx/1.10.46/json'))['urls'] if 'cp39-cp39-win_amd64' in f['filename'])
with zipfile.ZipFile(io.BytesIO(checked(wheel['url'],wheel['digests']['sha256']))) as z:
    z.extractall(root/'asrlib')
print('ASR restored. Extract the official GPT-SoVITS archive separately.')
