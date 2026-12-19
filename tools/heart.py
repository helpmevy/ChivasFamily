"""Generate static Heart audio. Run from project root with kokoro-onnx and lameenc."""
import json, os, re, hashlib, time
from pathlib import Path
import sys, tempfile, subprocess
folder=Path(os.environ.get("KOKORO_DIR", Path(os.getenv('LOCALAPPDATA',tempfile.gettempdir()))/'ChivasEnglish'/'voice'))
def setup():
    sys.path.insert(0,str(folder))
    import numpy as np, lameenc, onnxruntime as ort
    from kokoro_onnx import Kokoro
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=5
    opts.inter_op_num_threads=1
    session=ort.InferenceSession(str(folder/'kokoro-v1.0.int8.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    k=Kokoro.from_session(session,str(folder/'voices-v1.0.bin'))
    return k,np,lameenc
out=Path('heart')
out.mkdir(exist_ok=True)
jobs={}
index={}
def add(text):
    text=re.sub(r'\s+',' ',text).strip()
    key=hashlib.sha256(text.encode()).hexdigest()[:16]
    jobs[key]=text
    return key
staged='--staged' in sys.argv
units=[]
for n in range(1,21):
    p=f'Extracted/U{n:02}/data.json'
    raw=subprocess.check_output(['git','show',':'+p]) if staged else Path(p).read_bytes()
    units.append(json.loads(raw.decode('utf-8-sig')))
for d in units:
    index[d['unit']]={'words':[add(w.replace('/',', ')) for w in d['vocabulary']]}
for d in units:
    index[d['unit']]['stories']=[add(' '.join(r['lines'])) for r in d['readings']]
missing=[key for key in jobs if not (out/(key+'.mp3')).is_file()]
if missing:k,np,lameenc=setup()
start=time.time()
for i,(key,text) in enumerate(jobs.items()):
    path=out/(key+'.mp3')
    if path.exists(): continue
    try:
        samples,sr=k.create(text,voice='af_heart',speed=.94,lang='en-us')
        assert len(samples)>2000 and np.isfinite(samples).all()
        enc=lameenc.Encoder()
        enc.set_bit_rate(48)
        enc.set_in_sample_rate(sr)
        enc.set_channels(1)
        enc.set_quality(3)
        temp=path.with_suffix(".part")
        temp.write_bytes(enc.encode((np.clip(samples,-1,1)*31000).astype('<i2').tobytes())+enc.flush())
        temp.replace(path)
        if i%30==0:print(i,len(jobs),round(time.time()-start),flush=True)
    except Exception as e: print('ERROR',i,key,e,flush=True)

if any(not (out/(key+'.mp3')).is_file() for key in jobs):
    raise SystemExit('Some clips could not be generated.')
(out/'index.json').write_text(json.dumps(index))
if staged:
    subprocess.run(['git','add','--','heart/index.json'],check=True)
    for n in range(0,len(jobs),100):
        subprocess.run(['git','add','--',*[f'heart/{key}.mp3' for key in list(jobs)[n:n+100]]],check=True)
