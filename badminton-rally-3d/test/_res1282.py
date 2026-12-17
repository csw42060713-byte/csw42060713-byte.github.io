"""결과 화면 하단 고정 버튼 위로 포스터가 비치는지 확인 — 캡처 + rect 측정

  python3 test/_res1282.py [before|after]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'before'
PORT = 9284
P.serve(PORT)
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=res1282' % PORT, w=390, h=844)
    d = P.TickDriver(pg)
    pg.click('#start-btn')
    d.tick(30)
    pg.evaluate("() => { window.__SR.end(); }")
    d.tick(30)
    pg.wait_for_timeout(300)
    # 결과 카드 본문을 맨 아래까지 스크롤
    pg.evaluate("""() => { const c = document.querySelector('#result .overlay-card');
        c.scrollTop = c.scrollHeight; }""")
    d.tick(2)
    pg.wait_for_timeout(200)
    info = pg.evaluate("""() => {
      const r = (s) => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); return { y: +b.y.toFixed(1), h: +b.height.toFixed(1), b: +b.bottom.toFixed(1) }; };
      const card = document.querySelector('#result .overlay-card');
      return { card: r('#result .overlay-card'), btns: r('#result .ov-btns'),
        wrap: r('.res-card-wrap'), img: r('#res-card'), online: r('#result .res-online'),
        scrollTop: Math.round(card.scrollTop), scrollH: Math.round(card.scrollHeight),
        clientH: Math.round(card.clientHeight), vh: innerHeight,
        barBg: getComputedStyle(document.querySelector('#result .ov-btns')).backgroundImage,
        barZ: getComputedStyle(document.querySelector('#result .ov-btns')).zIndex };
    }""")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    f1 = OUT + '/v1282-res-%s.png' % tag
    d.shot(f1)
    im = Image.open(f1)
    # 하단 버튼 바 위 경계 40px 띠를 3배 확대해 확인
    y0 = int(info['btns']['y']) - 36
    crop = im.crop((0, max(0, y0), im.width, min(im.height, int(info['btns']['b']) + 6)))
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    f2 = OUT + '/v1282-res-%s-barzoom.png' % tag
    crop.save(f2)
    print('saved', f1, f2)
    b.close()
