"""Run from repository root: python -B -X utf8 tools/check_app.py. Uses only Python's standard library."""
import json, re
from pathlib import Path
from build import MADE, build, raw
from heart import clip, reading, word

def load(name):
    return json.loads(Path(name).read_text(encoding='utf-8'))

index=load('heart/index.json')
translations=load('ui/meanings.json')
assert Path('index.html').read_bytes()==Path('grape/index.html').read_bytes()
for p in ('manifest.json','grape/manifest.json'):
    for icon in load(p)['icons']:
        assert (Path(p).parent/icon['src']).exists()
version,made=build()
assert all(raw(p)==made[p] for p in MADE),'Run tools/build.py, or devices will not get this version'
words=stories=0
missing=[]
odd=[]
seen=set()
for n in range(1,21):
    unit=f'U{n:02}'
    data=load(f'Extracted/{unit}/data.json')
    assert data['unit']==unit
    vocab,readings=data['vocabulary'],data['readings']
    assert len(readings)>=4 and len(vocab)>=8
    assert all(translations[unit].get(t) for t in vocab)
    words+=len(vocab)
    stories+=len(readings)
    for field,keys in [('words',[clip(word(w)) for w in vocab]),('stories',[reading(r) for r in readings])]:
        assert keys==index[unit][field],f'Outdated voice index {unit}'
        for i,key in enumerate(keys):
            f=Path('heart')/(key+'.mp3')
            if not f.exists():
                missing.append((unit,i,f.name))
                continue
            seen.add(f)
            with f.open('rb') as audio:
                assert audio.read(2)[:1]==b'\xff',f
            if field=='stories':
                secs,size=f.stat().st_size/6000,len(' '.join(readings[i]['lines']))
                if not 6<size/secs<17:
                    odd.append((unit,i,size,round(secs,1)))
print(f'Version {version}')
print(f'{words} words, {stories} readings, {len(seen)} unique clips, {sum(f.stat().st_size for f in seen)/1e6:.2f} MB, {sum(f.stat().st_size for f in seen)/360000:.0f} minutes')
print('Review durations:',odd)
if missing:raise SystemExit(f'{len(missing)} audio references missing, first: {missing[0]}')

pictures=load('ui/pictures.json')
ipa=load('ui/ipa.json')
files=set()
for n in range(1,21):
    uid=f'U{n:02}'
    vocab=load(f'Extracted/{uid}/data.json')['vocabulary']
    usable=set()
    for w in vocab:
        assert ipa[w] and '*' not in ipa[w],w
        key=pictures[uid][w]
        if key not in pictures['exclude'] and re.fullmatch("[a-zA-Z ’'-]+",w):
            usable.add(key)
        files.add(Path('pictures')/(key+'.webp'))
    assert len(usable)>=8,uid
for f in files:
    with f.open('rb') as im:
        assert im.read(12)[8:]==b'WEBP',f
print(f'{len(files)} pictures · {sum(f.stat().st_size for f in files)/1e6:.2f} MB')