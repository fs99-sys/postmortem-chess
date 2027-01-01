"""Packs src.html, the Stockfish engine and the data into one file.
index.html works straight from disk; docs/ is the same app as a website that can be installed and used offline."""
import base64, gzip, hashlib, json, pathlib, re, shutil, subprocess
d = pathlib.Path(__file__).parent
js = (d/'engine/stockfish-19-lite-single.js').read_text()
wasm = base64.b64encode(gzip.compress((d/'engine/stockfish-19-lite-single.wasm').read_bytes(), 9, mtime=0)).decode()
page = (d/'src.html').read_text()
# The number at the bottom of Settings: how many updates were published, counting the one being built.
num = int(subprocess.check_output(['git', '-C', str(d), 'rev-list', '--count', 'HEAD'])) + 1
assert page.count('<!--VERSION-->') == 1
page = page.replace('<!--VERSION-->', str(num))
ids = re.findall(r'\sid="([\w-]+)"', page)
assert len(ids) == len(set(ids)), 'an id is used twice: ' + ', '.join({i for i in ids if ids.count(i) > 1})
fns = re.findall(r'^(?:async )?function ([\w$]+)\(', page, re.M)
assert len(fns) == len(set(fns)), 'a function is defined twice: ' + ', '.join({f for f in fns if fns.count(f) > 1})
assert '</script' not in js.lower() and page.count('<!--ENGINE-->') == 1
page = page.replace('<!--ENGINE-->', f'<script type="text/plain" id="sfjs">{js}</script>\n<script type="text/plain" id="sfwasm">{wasm}</script>')
ops = (d/'engine/openings.txt').read_text()  # lichess-org/chess-openings, CC0
assert page.count('<!--OPENINGS-->') == 1
page = page.replace('<!--OPENINGS-->', f'<script type="text/plain" id="ops">{ops}</script>')
puz = (d/'engine/puzzles.txt')  # database.lichess.org puzzles, CC0
assert page.count('<!--PUZZLES-->') == 1
page = page.replace('<!--PUZZLES-->', f'<script type="text/plain" id="puz">{puz.read_text() if puz.exists() else ""}</script>')
ppl = (d/'engine/players.txt')  # what players do, from database.lichess.org games, CC0
assert page.count('<!--IDEAS-->') == 1
page = page.replace('<!--IDEAS-->', f'<script type="text/plain" id="ideas">{(d/"engine/ideas.txt").read_text().strip()}</script>')
assert page.count('<!--PLAYERS-->') == 1
page = page.replace('<!--PLAYERS-->', f'<script type="text/plain" id="ply">{ppl.read_text() if ppl.exists() else ""}</script>')
pos = (d/'engine/bookpos.txt').read_text()  # hashes of every position in openings.txt
assert page.count('<!--BOOKPOS-->') == 1 and len(pos.split('\n')[1].split()) == len(ops.split('\n'))
page = page.replace('<!--BOOKPOS-->', f'<script type="text/plain" id="bpos">{pos}</script>')
assert page.count('<!--WEB-->') == 1
(d/'index.html').write_text(page.replace('<!--WEB-->\n', ''))
print('index.html', round(len(page)/1e6, 1), 'MB')

# The website: its own font copy, an app icon, and a service worker that keeps everything for offline use.
web, docs = d/'web', d/'docs'
docs.mkdir(exist_ok=True)
shutil.copy(web/'OFL.txt', docs/'OFL.txt')
files = ['schibsted-grotesk.woff2']
shutil.copy(web/files[0], docs/files[0])
# Browsers keep icons for a very long time, so each icon's name holds a fingerprint: a changed icon is a new file.
for old in [*docs.glob('icon-*.png'), *docs.glob('favicon*.png')]: old.unlink()
icons = {}
for f in ['icon-180.png', 'icon-192.png', 'icon-512.png', 'favicon.png']:
    b = (web/f).read_bytes()
    icons[f] = f[:-4] + '-' + hashlib.sha256(b).hexdigest()[:8] + '.png'
    (docs/icons[f]).write_bytes(b)
files += icons.values()
# Maia, which plays the opponent's moves in opening practice. The two large files download only when practice first needs them.
(docs/'maia').mkdir(exist_ok=True)
big = ['model.gz', 'runtime.gz']
for f in [*big, 'LICENSE.txt']: shutil.copy(web/'maia'/f, docs/'maia'/f)
stamp = hashlib.sha256(b''.join((web/'maia'/f).read_bytes() for f in big)).hexdigest()[:12]
(docs/'maia/worker.js').write_text((web/'maia/worker.js').read_text().replace('VERSION', stamp))
shutil.copy(web/'maia/ort.mjs', docs/'maia/ort.mjs')
files += ['maia/worker.js', 'maia/ort.mjs']
font = [l for l in page.split('\n') if 'fonts.googleapis.com' in l]
assert len(font) == 1
site = page.replace(font[0], '<style>@font-face{font-family:"Schibsted Grotesk";font-weight:400 800;font-display:swap;src:url(schibsted-grotesk.woff2) format("woff2")}</style>')
head = (web/'head.html').read_text().strip()
for f in ['icon-180.png', 'favicon.png']:
    assert head.count(f'"{f}"') == 1
    head = head.replace(f'"{f}"', f'"{icons[f]}"')
site = site.replace('<!--WEB-->', head)
# The browser runs only the scripts listed here by fingerprint, and lets the page talk only to Chess.com and GitHub.
# Text from outside that somehow got into the page could therefore neither run nor send anything elsewhere.
code = [m[2] for m in re.finditer(r'<script([^>]*)>(.*?)</script>', site, re.S) if 'text/plain' not in m[1]]
assert len(code) == 2 and not re.search(r'<[a-z][^<>]*\son[a-z]+=["\']', re.sub(r'<script.*?</script>', '', site, flags=re.S))
prints = ' '.join("'sha256-" + base64.b64encode(hashlib.sha256(c.encode()).digest()).decode() + "'" for c in code)
rules = f"default-src 'none'; script-src 'self' {prints} 'wasm-unsafe-eval'; worker-src 'self' blob:; connect-src 'self' blob: https://api.chess.com https://api.github.com; img-src 'self' data: blob:; style-src 'unsafe-inline'; font-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'"
assert site.count('<meta charset="utf-8">') == 1
site = site.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{rules}">\n<meta name="referrer" content="no-referrer">')
(docs/'index.html').write_text(site)
(docs/'manifest.webmanifest').write_text(json.dumps({'name': 'Hindsight chess review', 'short_name': 'Hindsight', 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#141414', 'theme_color': '#1f1f1f',
  'icons': [{'src': icons[f'icon-{n}.png'], 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'any'} for n in (192, 512)]}, indent=1))
(docs/'.nojekyll').write_text('')
mark = hashlib.sha256(b''.join((docs/f).read_bytes() for f in ['index.html', 'manifest.webmanifest', *files])).hexdigest()[:12]
(docs/'sw.js').write_text((web/'sw.js').read_text().replace('VERSION', mark).replace("'FILES'", json.dumps(['./', 'manifest.webmanifest', *files])))
print('docs/', mark, f'v0.{num}')
