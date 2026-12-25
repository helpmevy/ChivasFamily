"""Pack the lessons into one file and stamp a new version when anything the app starts from changed.
Devices only fetch an update when this stamp changes, so run it after editing index.html, ui/,
pictures/, heart/index.json or Extracted/ (the commit hook runs it too). --check only compares."""
import hashlib, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MADE = ['ui/data.json', 'index.html', 'grape/index.html', 'sw.js']
FILES = ['index.html', 'ui/app.js', 'ui/sync.js', 'ui/style.css', 'ui/data.json', 'ui/nunito-latin-wght-normal.woff2',
         'ui/nunito-vietnamese-wght-normal.woff2', 'ui/grape-logo.webp', 'ui/grape-hero.webp', 'ui/units.webp']
STAMP = re.compile(r"stamp='\?v=([\w-]*)'")

def raw(path):
    """The bytes Git publishes: text always has plain line ends there."""
    data = (ROOT/path).read_bytes()
    return data.replace(b'\r\n', b'\n') if path.endswith(('.html', '.js', '.css', '.json')) else data

def load(path): return json.loads(raw(path).decode('utf-8-sig'))
def digest(data): return hashlib.sha256(data).hexdigest()[:12]

def build():
    units = []
    for n in range(1, 21):
        u = load(f'Extracted/U{n:02}/data.json')
        units.append({**({'status': u['status']} if u.get('status') else {}), 'vocabulary': u['vocabulary'],
                      'readings': [{k: r[k] for k in ('title', 'type', 'lines')} for r in u['readings']]})
    pictures = b''.join(p.name.encode() + hashlib.sha256(p.read_bytes()).digest() for p in sorted((ROOT/'pictures').glob('*.webp')))
    data = {'units': units, 'voice': load('heart/index.json'), 'pics': digest(pictures)[:8],
            **{k: load(f'ui/{k}.json') for k in ('ipa', 'pictures', 'meanings', 'icons')}}
    made = {'ui/data.json': json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()}
    page = raw('index.html').decode()
    old = STAMP.search(page)[1]
    blank = STAMP.sub("stamp='?v='", page).encode()
    code = digest(b''.join(blank if p == 'index.html' else made.get(p) or raw(p) for p in FILES))[:6]
    stamp = old if old.endswith('-' + code) else f'{date.today():%Y%m%d}-{code}'
    page = STAMP.sub(f"stamp='?v={stamp}'", page).encode()
    made['index.html'] = made['grape/index.html'] = page
    hashes = {p: digest(made.get(p) or raw(p)) for p in FILES}
    line = f"const VERSION='{stamp}',FILES={json.dumps(hashes, separators=(',', ':'))}"
    worker, n = re.subn(r"(?m)^const VERSION=.*$", lambda _: line, raw('sw.js').decode())
    assert n == 1
    made['sw.js'] = worker.encode()
    return stamp, made

if __name__ == '__main__':
    stamp, made = build()
    stale = [p for p in MADE if not (ROOT/p).exists() or raw(p) != made[p]]
    if '--check' in sys.argv:
        if stale: raise SystemExit('Run tools/build.py: out of date ' + ', '.join(stale))
    else:
        for p in stale: (ROOT/p).write_bytes(made[p])
    print(f'Version {stamp}' + (f', wrote {", ".join(stale)}' if stale else ', nothing changed'))
