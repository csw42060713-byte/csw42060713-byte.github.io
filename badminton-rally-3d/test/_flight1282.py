"""v1.28.2 — 셔틀 궤적 리본·착지 링 시인성 캡처 (내 코트로 떨어지는 공 + 가이드 링)

  python3 test/_flight1282.py [tag]
"""
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1282'
PORT = 9299
P.serve(PORT)
OUT = P.ROOT + '/downloads'

SET = """() => { const S = window.__SR, G = S.G;
  S.start({ diff: 'mid', view: '3p' }); for (let i = 0; i < 20; i++) S.step(1 / 60);
  S.setupRally({ shots: 6, px: 0.4, pz: -2.2 });
  G.phase = 'rally'; G.pause = false;
  const sh = G.sh;
  sh.x = -1.1; sh.y = 2.35; sh.z = 0.05; sh.vx = 0.9; sh.vy = -1.6; sh.vz = -3.6;
  sh.landed = false; sh.net = false; sh.caught = false; sh.ceiling = false; sh.serveHold = false;
  G.guide.on = true; G.guide.x = 0.62; G.guide.z = -1.75; G.guide.in = true; G.guide.t = 1.15;
}"""
STEP = """() => { const S = window.__SR, G = S.G;
  S.step(1 / 60);
  G.guide.on = true; G.guide.t = Math.max(0.5, G.guide.t - 1 / 60);
  S.render();
  const sh = G.sh; const v = S.projSh();
  return { x: +v.x.toFixed(2), y: +v.y.toFixed(2), sy: +sh.y.toFixed(2), sz: +sh.z.toFixed(2) };
}"""

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=flight1282' % PORT, w=390, h=844)
    d = P.TickDriver(pg)
    pg.click('#start-btn')
    d.tick(30)
    keep = []
    for skin in ('gym', 'beach'):
        pg.evaluate("(sk) => { try { window.__SR.courtSkin(sk); } catch (e) {} }", skin)
        pg.evaluate(SET)
        n = 0
        for i in range(200):
            st = pg.evaluate(STEP)
            if abs(st['x']) < 0.96 and 0.02 < st['y'] < 0.99 and st['sz'] < -0.2 and st['sy'] < 2.6:
                if n % 4 == 0 and n < 16:
                    f = '%s/%s-flight-%s-%d.png' % (OUT, tag, skin, n)
                    pg.screenshot(path=f)
                    keep.append(('%s #%d y=%.1f' % (skin, n, st['sy']), f))
                n += 1
            if n >= 16:
                break
    b.close()

cells = [Image.open(f).convert('RGB').resize((300, 650), Image.LANCZOS) for _, f in keep]
sheet = Image.new('RGB', (300 * max(1, len(cells)), 666), (12, 20, 26))
dr = ImageDraw.Draw(sheet)
for i, (im, (name, _)) in enumerate(zip(cells, keep)):
    sheet.paste(im, (i * 300, 16))
    dr.text((i * 300 + 4, 3), name, fill=(255, 230, 120))
sheet.save(OUT + '/%s-flight-sheet.png' % tag)
print('saved', OUT + '/%s-flight-sheet.png' % tag, sheet.size, len(cells))
