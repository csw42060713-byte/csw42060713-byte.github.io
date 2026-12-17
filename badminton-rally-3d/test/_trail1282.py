"""v1.28.2 — 궤적 리본·낙하 링 측면 클로즈업 (연속 프레임)

  python3 test/_trail1282.py [tag]
"""
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1282'
PORT = 9303
P.serve(PORT)
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=trail1282' % PORT, w=520, h=420)
    d = P.TickDriver(pg)
    pg.click('#start-btn')
    d.tick(30)
    pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.start({ diff: 'mid', view: '3p' }); for (let i = 0; i < 20; i++) S.step(1 / 60);
      S.setupRally({ shots: 6, px: 0.0, pz: -2.6 });
      G.phase = 'rally'; G.pause = false;
      const sh = G.sh;
      sh.x = -2.4; sh.y = 2.4; sh.z = 0.5; sh.vx = 1.6; sh.vy = 2.2; sh.vz = -0.9;
      sh.landed = false; sh.net = false; sh.caught = false; sh.ceiling = false; sh.serveHold = false;
      G.guide.on = true; G.guide.x = 1.5; G.guide.z = -0.1; G.guide.in = true; G.guide.t = 1.1;
    }""")
    files = []
    for i in range(10):
        pg.evaluate("""() => { const S = window.__SR, G = S.G;
          for (let k = 0; k < 5; k++) S.step(1 / 60);
          G.guide.on = true; G.guide.t = 1.0;
          S.camAt(0.4, 2.2, -3.4, 0, 1.5, 0.2, 46); }""")
        f = '%s/%s-trail-%d.png' % (OUT, tag, i)
        pg.screenshot(path=f)
        files.append(f)
    b.close()

cell = (300, 242)
sheet = Image.new('RGB', (cell[0] * 5, (cell[1] + 14) * 2), (12, 20, 26))
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
    sheet.paste(im, ((i % 5) * cell[0], (i // 5) * (cell[1] + 14) + 12))
    dr.text(((i % 5) * cell[0] + 3, (i // 5) * (cell[1] + 14),), 'f%d' % i, fill=(255, 230, 120))
sheet.save(OUT + '/%s-trail-sheet.png' % tag)
print('saved', OUT + '/%s-trail-sheet.png' % tag, sheet.size)
