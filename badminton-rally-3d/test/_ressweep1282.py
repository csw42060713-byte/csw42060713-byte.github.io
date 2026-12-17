"""결과 화면 스크롤 스윕 — 하단 고정 버튼 바 위로 내용이 비치는지 띠 이미지로 확인

  python3 test/_ressweep1282.py [before|after]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'before'
PORT = 9285
P.serve(PORT)
OUT = P.ROOT + '/downloads'

rows = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=resw' % PORT, w=390, h=844)
    d = P.TickDriver(pg)
    pg.click('#start-btn')
    d.tick(30)
    pg.evaluate("() => { window.__SR.end(); }")
    d.tick(30)
    pg.wait_for_timeout(300)
    sh = pg.evaluate("""() => { const c = document.querySelector('#result .overlay-card');
        return { max: c.scrollHeight - c.clientHeight }; }""")['max']
    print('max scroll', sh)
    for s in range(0, int(sh) + 1, 30):
        pg.evaluate("(v) => { document.querySelector('#result .overlay-card').scrollTop = v; }", s)
        d.tick(1)
        pg.wait_for_timeout(60)
        box = pg.evaluate("""() => { const r = document.querySelector('#result .ov-btns').getBoundingClientRect();
            const im = document.querySelector('#res-card').getBoundingClientRect();
            return { y: r.y, b: r.bottom, imgY: im.y, imgB: im.bottom }; }""")
        f = '/tmp/sweep-%d.png' % s
        pg.screenshot(path=f)
        im = Image.open(f).convert('RGB')
        crop = im.crop((0, int(box['y']) - 10, im.width, int(box['y']) + 26))
        rows.append((s, crop, round(box['imgB'] - box['y'], 1)))
    b.close()

W = rows[0][1].width
H = rows[0][1].height
sheet = Image.new('RGB', (W, (H + 14) * len(rows)), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for i, (s, crop, dlt) in enumerate(rows):
    sheet.paste(crop, (0, i * (H + 14) + 12))
    dr.text((3, i * (H + 14) + 1), 'scrollTop=%d  poster.bottom-bar.y=%s' % (s, dlt), fill=(255, 220, 120))
f = OUT + '/v1282-ressweep-%s.png' % tag
sheet.resize((W * 2, sheet.height * 2), Image.LANCZOS).save(f)
print('saved', f)
print(json.dumps([r[0] for r in rows]))
