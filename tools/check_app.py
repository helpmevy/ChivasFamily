"""Run from repository root. Uses only Python's standard library."""
import json, hashlib, re
from pathlib import Path

def load(name):
    return json.loads(Path(name).read_text(encoding='utf-8'))

def key(text):
    return hashlib.sha256(re.sub(r'\s+',' ',text).strip().encode()).hexdigest()[:16]

index=load('heart/index.json')
translations=load('ui/meanings.json')
assert Path('index.html').read_bytes()==Path('grape/index.html').read_bytes()
for p in ('manifest.json','grape/manifest.json'):
    for icon in load(p)['icons']:
        assert (Path(p).parent/icon['src']).exists()
words=stories=0
missing=[]
short=[]
seen=set()
for n in range(1,21):
    unit=f'U{n:02}'
    data=load(f'Extracted/{unit}/data.json')
    assert data['unit']==unit
    vocab=data['vocabulary']
    texts=[' '.join(r['lines']) for r in data['readings']]
    assert len(texts)>=4 and len(vocab)>=8
    assert all(translations[unit].get(t) for t in vocab)
    words+=len(vocab)
    stories+=len(texts)
    for field,items in [('words',[w.replace('/',', ') for w in vocab]),('stories',texts)]:
        assert [key(t) for t in items]==index[unit][field],f'Outdated voice index {unit}'
        for i,t in enumerate(items):
            f=Path('heart')/(key(t)+'.mp3')
            if not f.exists():
                missing.append((unit,i,f.name))
                continue
            seen.add(f)
            with f.open('rb') as audio:
                assert audio.read(2)[:1]==b'\xff',f
            secs=f.stat().st_size/6000
            if field=='stories' and not 5<len(t)/secs<24:
                short.append((unit,i,len(t),round(secs,1)))
print(f'{words} words, {stories} readings, {len(seen)} unique clips, {sum(f.stat().st_size for f in seen)/1e6:.2f} MB')
print('Review durations:',short)
if missing:raise SystemExit(f'{len(missing)} audio references missing, first: {missing[0]}')
