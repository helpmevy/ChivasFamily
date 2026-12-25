"""Generate static Heart audio. Run from project root with kokoro-onnx and lameenc.

A word is read as it stands. A reading is read one sentence at a time, with a rest after
each sentence and the model itself resting at every comma. Clips are named after what is
said, and devices keep them for good: to make readings sound different, raise STYLE.
"""
import json, os, re, hashlib, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import sys, tempfile, subprocess
folder=Path(os.environ.get("KOKORO_DIR", Path(os.getenv('LOCALAPPDATA',tempfile.gettempdir()))/'ChivasEnglish'/'voice'))
out=Path('heart')
STYLE='2'
SPEED={'word':.94,'reading':.9}   # a story comes to about 150 words a minute, rests included
REST,PAGE=.6,.9          # seconds after a sentence, and after the last sentence of a book page
HOLD=8                   # shortest rest at a mark inside a sentence, in model frames of 25 ms

def clip(text):
    return hashlib.sha256(re.sub(r'\s+',' ',text).strip().encode()).hexdigest()[:16]
def word(text):
    return text.replace('/',', ')

# Most lines of a story end where the printed page ran out, so they are read straight on.
# A line of a poem or song that is a whole phrase gets a comma, and a heading a full stop.
small={'a','an','the','in','on','at','of','for','to','and','me','my','it','you'}
hanging=set('''a an the and or but to of in on at for with from by my your his her our their its that than then is are was
were will can do does did not no so very some other said asked says she he i we they you it me this these what who where why
when if as like likes don’t won’t see many all up go come much'''.split())
starts=set('and but or at in on up for with that inside upside one just high back growing we'.split())
def join(a,b,song):
    """What to put between two printed lines."""
    if re.search(r'[.!?,;:…—–-]["”’\')]*$',a):return ' '
    last,first=(re.sub(r'[^\w’]','',t).lower() for t in (a.split()[-1],b.split()[0]))
    title=all(t[0].isupper() or t.lower() in small for t in a.split()) and a[0].isupper()
    if b.lstrip('"“‘')[:1].isupper() and (title and len(a.split())<7 or first in ('he','she','they') and last not in hanging):return '. '
    return ', ' if song and last not in hanging and first in starts else ' '
def spoken(reading):
    """The sentences of a reading as they are said, each with the rest that follows it."""
    song=re.search('POEM|BIG BOOK',reading['type'])
    pages=reading['lines'] if any('\n' in t for t in reading['lines']) else ['\n'.join(reading['lines'])]
    said=[]
    for page in pages:
        lines=[t.strip() for t in page.split('\n') if t.strip()]
        text=''.join(a+join(a,b,song) for a,b in zip(lines,lines[1:]))+lines[-1]
        text=re.sub(r'\s*(\. ?){3,}','… ',text)
        # no rest inside "Mr. Black" or "10:30"
        text=re.sub(r'(\d):(?=\d\d\b)',r'\1 ',text.replace('Mr. ','Mister ').replace('Mrs. ','Misses '))
        # a sentence goes on when a small letter follows, or "Jonny says" follows a quotation
        parts=re.split(r'(?<!\bMs\.)(?<!\bDr\.)(?<=[.!?…])\s+(?=["“‘(]*[A-Z0-9])|(?<=[.!?…]["”’)])\s+(?=["“‘(]*[A-Z0-9])(?!(?:[A-Z]\w+ ){1,3}(?:says|said|asks|asked|shouts|shouted|yells|yelled|cries|cried|thought)\b)',text)
        parts=[t.strip() for t in parts if re.search(r'\w',t)]
        tiny=[len(t.split())<3 for t in parts]+[False]
        said+=[[t,.4 if tiny[i] and tiny[i+1] else REST] for i,t in enumerate(parts)]
        said[-1][1]=PAGE if re.search(r'[.!?…]\W*$',said[-1][0]) else .5
    said[-1][1]=.3
    return said
def reading(r):
    return clip(STYLE+'\n'+'\n'.join(f'{t} {rest}' for t,rest in spoken(r)))

def setup():
    global k,np,lameenc,session
    sys.path.insert(0,str(folder))
    import ctypes
    if os.name=='nt':ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)  # leave the PC usable
    import numpy as np, lameenc, onnxruntime as ort
    from kokoro_onnx import Kokoro
    # The model decides how long each sound lasts. These bytes add an input, "floor", holding
    # the shortest time each one may last, so that it rests at a comma instead of running on.
    def field(n,data):
        size,head=len(data),b''
        while size>127:head+=bytes([size&127|128]);size>>=7
        return bytes([n<<3|2])+head+bytes([size])+data
    name=lambda n,t:field(n,t.encode())
    lasts,longer='/encoder/Clip_output_0','/encoder/Clap_output_0'
    model=(folder/'kokoro-v1.0.int8.onnx').read_bytes()
    assert name(1,lasts) in model,'This Kokoro model has another layout.'
    model=model.replace(name(1,lasts),name(1,longer))+field(7,
        field(1,name(1,lasts)+name(1,'floor')+name(2,longer)+name(4,'Max'))+
        field(11,name(1,'floor')+field(2,field(1,b'\x08\x01'))))
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    opts.inter_op_num_threads=1
    session=ort.InferenceSession(model,sess_options=opts,providers=['CPUExecutionProvider'])
    session._model_path=str(folder/'kokoro-v1.0.int8.onnx')
    k=Kokoro.from_session(session,str(folder/'voices-v1.0.bin'))
def say(text,speed,hold):
    known=k.tokenizer.known(' '.join(k.tokenizer.phonemize(text,'en-us').split()))
    ids,voice=k.tokenizer.tokenize(known),k.voices['af_heart']
    floor=np.zeros((1,len(ids)+2),np.float32)
    inner=len(known.rstrip(' .!?…,;:—"“”'))
    for i,c in enumerate(known[:inner]):
        if c in '.!?…,;:—':floor[0,i+1]=hold
    samples=session.run(None,{'tokens':[[0,*ids,0]],'style':voice[min(len(ids),len(voice))-1],'speed':np.array([speed],np.float32),'floor':floor})[0].ravel()
    assert len(samples)>2000 and np.isfinite(samples).all()
    f=np.sqrt((samples[:len(samples)//240*240].reshape(-1,240)**2).mean(1))
    heard=np.flatnonzero(f>f.max()*.01)
    return samples[max(0,heard[0]-2)*240:(heard[-1]+6)*240]  # silence at the ends is ours to add
def level(samples):
    """Loudness of the voice itself, rests left out."""
    f=np.sqrt((samples[:len(samples)//480*480].reshape(-1,480)**2).mean(1))
    return float(np.sqrt((f[f>f.max()*.1]**2).mean()))
def make(key,said,speed,hold):
    parts=[]
    for text,rest in said:
        a=say(text,speed,hold)
        if len(said)>1:a=a*np.clip(.085/level(a),.6,1.7)  # short sentences come out louder or softer
        n=min(120,len(a)//2);ramp=np.linspace(0,1,n,dtype=np.float32)
        a[:n]*=ramp;a[-n:]*=ramp[::-1]
        parts+=[a,np.zeros(int(rest*24000),np.float32)]
    enc=lameenc.Encoder()
    enc.set_bit_rate(48)
    enc.set_in_sample_rate(24000)
    enc.set_channels(1)
    enc.set_quality(3)
    path=out/(key+'.mp3')
    temp=path.with_suffix('.part')
    temp.write_bytes(enc.encode((np.clip(np.concatenate(parts),-1,1)*31000).astype('<i2').tobytes())+enc.flush())
    temp.replace(path)

def main():
    staged='--staged' in sys.argv
    out.mkdir(exist_ok=True)
    jobs,index={},{}
    for n in range(1,21):
        p=f'Extracted/U{n:02}/data.json'
        raw=subprocess.check_output(['git','show',':'+p]) if staged else Path(p).read_bytes()
        d=json.loads(raw.decode('utf-8-sig'))
        for w in d['vocabulary']:jobs[clip(word(w))]=([[re.sub(r'\s+',' ',word(w)).strip(),0]],SPEED['word'],0)
        for r in d['readings']:jobs[reading(r)]=(spoken(r),SPEED['reading'],HOLD)
        index[d['unit']]={'words':[clip(word(w)) for w in d['vocabulary']],'stories':[reading(r) for r in d['readings']]}
    missing=[key for key in jobs if not (out/(key+'.mp3')).is_file()]
    start=time.time()
    if missing:
        with ProcessPoolExecutor(min(2,len(missing)),initializer=setup) as pool:
            work={pool.submit(make,key,*jobs[key]):key for key in missing}
            for i,done in enumerate(as_completed(work),1):
                try:done.result()
                except Exception as e:print('ERROR',work[done],repr(e),flush=True)
                if i%10==0 or i==len(missing):print(i,len(missing),round(time.time()-start),flush=True)
    if any(not (out/(key+'.mp3')).is_file() for key in jobs):
        raise SystemExit('Some clips could not be generated.')
    (out/'index.json').write_text(json.dumps(index))
    if staged:
        subprocess.run(['git','add','--','heart/index.json'],check=True)
        for n in range(0,len(jobs),100):
            subprocess.run(['git','add','--',*[f'heart/{key}.mp3' for key in list(jobs)[n:n+100]]],check=True)

if __name__=='__main__':main()
