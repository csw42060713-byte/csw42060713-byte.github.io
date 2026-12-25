"""v1.28.34 — 서브 재배치 무릎 스냅 BEFORE(v1.28.33) / AFTER(v1.28.34) 비교 시트.

  python3 test/_compare12834.py

같은 시나리오(랠리 중 (1.8,-4.6) ⇒ AI 서브 재배치 testServe('ai'))를
  BEFORE: /workspace/work/badminton-rally-3d/oldv33 (v1.28.33 js/athlete.js·main.js·shuttle.js)
  AFTER : 현재 리포
에서 60Hz 연속 캡처·계측하고 downloads/v12834-compare-serve-reset.png 로 합칩니다.
"""
import http.server
import json
import os
import socketserver
import sys
import threading

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OLD = '/workspace/work/badminton-rally-3d/oldv33'
OUT = ROOT + '/downloads'
JN = ['hips.y', 'torso.x', 'torso.y', 'torso.z', 'hipL.x', 'hipL.z', 'kneeL.x', 'hipR.x', 'hipR.z', 'kneeR.x', 'shL.x', 'shR.x', 'elbR.x']

REC = r"""(o) => {
  const S = window.__SR, G = S.G, b = S.body();
  if (o.tick) S.tick(1 / 60);
  S.render();
  const J = (x) => [x.hips.rotation.y, x.torso.rotation.x, x.torso.rotation.y, x.torso.rotation.z,
    x.legL.hip.rotation.x, x.legL.hip.rotation.z, x.legL.knee.rotation.x,
    x.legR.hip.rotation.x, x.legR.hip.rotation.z, x.legR.knee.rotation.x,
    x.armL.shoulder.rotation.x, x.armR.shoulder.rotation.x, x.armR.elbow.rotation.x];
  return { ph: G.phase, J: J(b).map((v) => +v.toFixed(4)) };
}"""


def serve_dir(port, directory):
    socketserver.TCPServer.allow_reuse_address = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=directory, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def capture(p, port, tag):
    serve_dir(port, OLD if tag == 'before' else ROOT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=cmp12834%s' % (port, tag), 390, 844, errs)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    pg.evaluate("() => { const S = window.__SR; S.G.phase = 'rally'; const sg = S.rulesInfo().serveTargetSign; S.pos(sg * 0.75, -3.65); for (let i = 0; i < 30; i++) S.tick(1/60); }")
    recs = [pg.evaluate(REC, {'tick': False})]
    pg.screenshot(path=os.path.join(OUT, 'v12834-cmp-%s-rel0.png' % tag))
    pg.evaluate("() => { window.__SR.testServe('ai'); }")
    shots = []
    # rel0 = 재배치 직전(자세 기준), +1..+5 = 재배치 뒤 60Hz 프레임
    pg.evaluate("() => window.__SR.render()")
    pg.screenshot(path=os.path.join(OUT, 'v12834-cmp-%s-f0.png' % tag))
    shots.append('v12834-cmp-%s-f0.png' % tag)
    ds = []
    for i in range(1, 6):
        r = pg.evaluate(REC, {'tick': True})
        recs.append(r)
        dj = [abs(x - y) * 57.2958 for x, y in zip(recs[i - 1]['J'], r['J'])]
        mx = max(dj)
        ds.append({'f': i, 'deg': round(mx, 1), 'j': JN[dj.index(mx)]})
        fp = 'v12834-cmp-%s-f%d.png' % (tag, i)
        pg.screenshot(path=os.path.join(OUT, fp))
        shots.append(fp)
    b.close()
    return {'tag': tag, 'shots': shots, 'deltas': ds, 'peak': max(x['deg'] for x in ds), 'over25': sum(1 for x in ds if x['deg'] > 25)}


with sync_playwright() as p:
    A = capture(p, 9388, 'before')
    B = capture(p, 9387, 'after')

print(json.dumps({'before': A['deltas'], 'after': B['deltas']}, ensure_ascii=False))

# ---- 시트 ----
CW, CH = 234, 506
PAD = 14
W = CW * 6
H = 2 * (28 + CH + 18 + PAD) + 26
sheet = Image.new('RGB', (W, H), (16, 18, 22))
d = ImageDraw.Draw(sheet)
y = 0
rows = [
    ('BEFORE  v1.28.33  |  serve reset frame peak %s deg/f (%s)  |  frames >25 deg/f: %d' % (A['peak'], max(A['deltas'], key=lambda x: x['deg'])['j'], A['over25']), A),
    ('AFTER   v1.28.34  |  serve reset frame peak %s deg/f  |  frames >25 deg/f: %d  |  9 deg/f settle blend' % (B['peak'], B['over25']), B),
]
for title, C in rows:
    d.rectangle([0, y, W, y + 26], fill=(28, 34, 44))
    d.text((8, y + 7), title, fill=(255, 225, 110))
    y += 28
    for c in range(6):
        im = Image.open(os.path.join(OUT, C['shots'][c])).convert('RGB').resize((CW, CH), Image.LANCZOS)
        sheet.paste(im, (c * CW, y))
        if c == 0:
            lab = 'rel -1 (before reset)'
        else:
            g = C['deltas'][c - 1]
            lab = '+%df  %.1f deg/f%s' % (c, g['deg'], ('  ' + g['j']) if g['deg'] > 25 else '')
        over = (c > 0 and C['deltas'][c - 1]['deg'] > 25)
        d.rectangle([c * CW, y, c * CW + CW, y + 16], fill=(16, 18, 22))
        d.text((c * CW + 4, y + 2), lab, fill=(255, 120, 110) if over else (230, 235, 240))
    y += CH + 18 + PAD

d.text((8, H - 20), 'SMASH RALLY 3D v1.28.34  -  60Hz frames around placeForServe (point -> serve reset), joint angle max delta per frame', fill=(180, 190, 200))
sheet.save(os.path.join(OUT, 'v12834-compare-serve-reset.png'))
print('sheet', os.path.join(OUT, 'v12834-compare-serve-reset.png'), sheet.size)
json.dump({'before': A, 'after': B}, open(os.path.join(OUT, 'v12834-compare-serve-reset.json'), 'w'), ensure_ascii=False, indent=1)
