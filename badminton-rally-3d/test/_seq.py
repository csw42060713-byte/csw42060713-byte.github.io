"""실제 랠리 연속 프레임 시트 — 인게임 카메라 그대로 8프레임 간격으로 캡처"""
import json, os, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9227
TAG = sys.argv[2] if len(sys.argv) > 2 else 'cur'
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=seq' % PORT
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, w=390, h=844)
    d = P.TickDriver(pg)
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(120)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(80)
    pg.click('#setup-close'); pg.wait_for_timeout(80)
    pg.click('#start-btn'); d.tick(20)
    # AI 서브 기다리기
    for i in range(400):
        st = d.pg.evaluate(P.READ)
        if st['ph'] == 'rally':
            break
        d.tick(5)
    frames = []
    stick = P.Stick(d)
    rally0 = None
    for i in range(260):
        st = d.pg.evaluate(P.READ)
        if st['ph'] != 'rally':
            break
        if rally0 is None:
            rally0 = st['rally']
        sh = st['sh']
        if i % 3 == 0:
            frames.append(d.shot(os.path.join(OUT, 'seq-%s-%03d.png' % (TAG, i))))
        if sh and sh.get('z', 0) < -0.3 and not sh.get('landed'):
            tgt = (sh['x'], min(-1.25, sh['z'] - 0.05))
        elif st['guide'] and st['guide']['on']:
            tgt = (st['guide']['x'], st['guide']['z'] - 0.42)
        else:
            tgt = None
        if tgt:
            stick.push(tgt[0] - st['me']['x'], tgt[1] - st['me']['z'])
            d.tick(3)
        else:
            d.tick(5)
        r = st['reach']
        if r and r['ok'] and st['ph'] == 'rally':
            stick.up()
            P.swipe_power(pg, 'downsteep' if sh['y'] > 1.6 else 'up', 0.5, start=(300, 600))
            d.tick(4)
    stick.up()
    b.close()

print('frames', len(frames))
cols = 6
cw, ch = 195, 422
rows = (len(frames) + cols - 1) // cols
sheet = Image.new('RGB', (cw * cols, ch * rows), (240, 244, 245))
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(frames):
    im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x, y))
    dr.text((x + 3, y + 2), str(i * 3), fill=(0, 60, 0))
sheet.save(OUT + '/seq-%s-sheet.png' % TAG)
print('saved', OUT + '/seq-%s-sheet.png' % TAG, sheet.size)
