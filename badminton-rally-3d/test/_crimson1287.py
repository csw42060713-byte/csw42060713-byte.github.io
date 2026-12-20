# -*- coding: utf-8 -*-
"""v1.28.7 — 셔틀릭스 '크림슨 카본' 프레임 동기화 캡처

  · 셔틀릭스에서 크림슨 세트(frame:crimson_carbon · string:crimson · grip:crimson)를 입고 오는 길(?c=)로
    게임에 들어가, 새 프레임이 기본 매트 블랙으로 떨어지지 않고 3D 라켓에 그대로 그려지는지 확인합니다.
  실행:
    python3 test/_crimson1287.py          → 로컬 캡처 (v1287-crimson-*.png)
    python3 test/_crimson1287.py live     → 라이브 캡처 (v1287-live-crimson*.png)
"""
import base64
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
LIVE = 'live' in sys.argv

cfg = {
    'body': 'power77', 'frame': 'crimson_carbon', 'string': 'crimson', 'grip': 'crimson',
    'stencil': 'none', 'charm': 'none', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9387
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1287&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=crimson1287' % (PORT, code)

errs = []
with P.sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, url, w=390, h=844, errs=errs)

    applied = pg.evaluate("""() => ({
      racket: window.__SR.save.racket,
      imported: window.__SR.save.imported || null,
      missing: (window.__SR.save.imported || {}).missing || null,
      footer: (document.querySelector('.m-foot') || {}).textContent || ''
    })""")
    print('applied', json.dumps(applied, ensure_ascii=False), flush=True)

    color = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.7');
      return { frame: C.partColor('frame', 'crimson_carbon'),
        name: C.partName('frame', 'crimson_carbon'),
        row: C.partRow('frame', 'crimson_carbon') };
    }""")
    print('color', json.dumps(color, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태와 착용 프레임 이름
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v1287-live-crimson-import.png' if LIVE else '/v1287-crimson-import.png'))

    # 2) 인게임 3D 라켓 — 짙은 크림슨 무광 프레임
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v1287-live-crimson.png' if LIVE else '/v1287-crimson-ingame.png'))

    # 3) 결과 카드(2D) — 로컬에서 한 장 더
    if not LIVE:
        card = pg.evaluate("""async () => {
          const mod = await import('./js/card.js?v=1.28.7');
          const cv = document.createElement('canvas');
          cv.id = 'crimson-card'; cv.width = 840; cv.height = 1200;
          cv.style.cssText = 'position:fixed;left:0;top:0;width:420px;height:600px;z-index:99999;background:#0b1a16';
          document.body.appendChild(cv);
          mod.drawRacket(cv, window.__SR.save.racket, { w: 420, h: 600 });
          return true;
        }""")
        print('card hook', card, flush=True)
        pg.wait_for_timeout(400)
        if card:
            pg.locator('#crimson-card').screenshot(path=OUT + '/v1287-crimson-card.png')

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (applied.get('racket', {}).get('frame') == 'crimson_carbon'
      and applied.get('missing') == []
      and color.get('frame') == '#9e1f24'
      and 'v1.28.7' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
