"""Construit le site publié dans public/ :
- public/index.html = src/game.src.html + données des lettres (data/ : l'export le plus récent, ou chemin en argument)
  + balises PWA (manifest, icônes, service worker) ;
- public/sw.js avec un numéro de version tiré du contenu, pour que les téléphones prennent la nouvelle version.
Usage : python3 build.py [data/liee-lettres-N.json]
"""
import json, glob, re, sys, os, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)

fs = sorted(glob.glob(P('data', 'liee-lettres-*.json')), key=lambda f: int(re.findall(r'(\d+)\.json$', f)[0]))
src_json = sys.argv[1] if len(sys.argv) > 1 else fs[-1]
print('données :', os.path.relpath(src_json, ROOT))
d = json.load(open(src_json, encoding='utf-8'))
out = {'font': d['font'], 'glyphs': {}, 'updated': d.get('updated', '')}
for c, g in d['glyphs'].items():
    if not g.get('pieces'): continue
    ps = []
    for p in g['pieces']:
        q = {k: v for k, v in p.items() if k in ('bez', 'dot', 'lift', 'join')}
        if 'bez' in q: q['bez'] = [[[round(x, 1), round(y, 1)] for x, y in b] for b in q['bez']]
        ps.append(q)
    out['glyphs'][c] = {'pieces': ps, 'advance': g.get('advance')}

src = open(P('src', 'game.src.html'), encoding='utf-8').read()
assert '/*DATA*/' in src, 'marqueur /*DATA*/ introuvable dans src/game.src.html'
html = src.replace('/*DATA*/', json.dumps(out, separators=(',', ':')))

HEAD = '''<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="Lettres liées">
'''
import datetime
try:
    from zoneinfo import ZoneInfo
    BUILD = datetime.datetime.now(ZoneInfo('Europe/Zurich')).strftime('%d.%m.%Y %H:%M')
except Exception:
    BUILD = datetime.datetime.now().strftime('%d.%m.%Y %H:%M')
SW = '''<script>
// Service worker : hors ligne + vérification d'une nouvelle version à chaque retour dans l'app
if ('serviceWorker' in navigator) addEventListener('load', () => {
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(reg => {
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') reg.update().catch(() => {}); });
  }).catch(() => {});
});
// Version affichée dans les réglages parents (⚙︎), pour vérifier quelle version tourne sur le téléphone
addEventListener('load', () => { let v = document.getElementById('aboutVersion');
  if (!v) { const box = document.querySelector('#parent .box'); if (!box) return; v = document.createElement('div');
    v.style.cssText = 'margin-top:12px;font-size:12px;color:#9a8f80;text-align:center'; box.appendChild(v); }
  v.textContent = 'Version du ' + __BUILD__ + (location.host ? ' · ' + location.host : ''); });
</script>
'''.replace('__BUILD__', json.dumps(BUILD))
assert '</head>' in html and '</body>' in html
html = html.replace('</head>', HEAD + '</head>', 1)
i = html.rfind('</body>'); html = html[:i] + SW + html[i:]
open(P('public', 'index.html'), 'w', encoding='utf-8').write(html)

# Version du cache = empreinte de tout ce qui est publié (hors sw.js)
h = hashlib.sha256()
for root, _, files in sorted(os.walk(P('public'))):
    for f in sorted(files):
        if f == 'sw.js': continue
        h.update(f.encode()); h.update(open(os.path.join(root, f), 'rb').read())
version = h.hexdigest()[:10]
sw = open(P('src', 'sw.template.js'), encoding='utf-8').read().replace('__VERSION__', version)
open(P('public', 'sw.js'), 'w', encoding='utf-8').write(sw)
print('public/index.html : %d Ko, version %s' % (len(html.encode()) // 1024, version))
