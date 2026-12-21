# -*- coding: utf-8 -*-
"""v1.28.9 — 셔틀릭스 '크림슨 크레스트' 스텐실 1:1 동기화 캡처

  · 셔틀릭스 bm-v1.208.0 크림슨 4종 세트(frame:crimson_carbon · string:crimson · grip:crimson · stencil:crimson_crest)를
    입고 오는 길(?c=)로 게임에 들어가, 새 스텐실이 기본 'none' 으로 떨어지지 않고 3D 라켓에 그대로 그려지는지 확인합니다.
  실행:
    python3 test/_crimson1289.py          → 로컬 캡처 (v1289-crimson-crest-*.png)
    python3 test/_crimson1289.py live     → 라이브 캡처 (v1289-live-crimson-crest*.png)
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
    'stencil': 'crimson_crest', 'charm': 'none', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9389
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1289&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=crimson1289' % (PORT, code)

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
      const C = await import('./js/config.js?v=1.28.9');
      return { stencil: C.partColor('stencil', 'crimson_crest'),
        stencil2: C.partColor2('stencil', 'crimson_crest'),
        name: C.partName('stencil', 'crimson_crest'),
        row: C.partRow('stencil', 'crimson_crest'),
        frame: C.partColor('frame', 'crimson_carbon') };
    }""")
    print('color', json.dumps(color, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태와 착용 스텐실 이름
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v1289-live-crimson-crest-import.png' if LIVE else '/v1289-crimson-crest-import.png'))

    # 1b) 스텐실 탭 — 크림슨 크레스트 카드가 목록에 선다
    pg.evaluate("() => window.__SR.ui.openShop('stencil')")
    pg.wait_for_timeout(800)
    stencil_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('크림슨 크레스트') >= 0);
      return { has: txt.indexOf('크림슨 크레스트') >= 0, equipped: on };
    }""")
    print('stencil_tab', json.dumps(stencil_tab, ensure_ascii=False), flush=True)
    pg.screenshot(path=OUT + ('/v1289-live-crimson-crest-stencil.png' if LIVE else '/v1289-crimson-crest-stencil.png'))

    # 2) 인게임 3D 라켓 — 짙은 크림슨 무광 프레임 + 크림슨 크레스트 스텐실
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v1289-live-crimson-crest.png' if LIVE else '/v1289-crimson-crest-ingame.png'))

    # 3) 결과 카드(2D) — 로컬에서 한 장 더
    if not LIVE:
        card = pg.evaluate("""async () => {
          const mod = await import('./js/card.js?v=1.28.9');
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
            pg.locator('#crimson-card').screenshot(path=OUT + '/v1289-crimson-crest-card.png')

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (applied.get('racket', {}).get('frame') == 'crimson_carbon'
      and applied.get('racket', {}).get('stencil') == 'crimson_crest'
      and applied.get('missing') == []
      and color.get('stencil') == '#9e1f24'
      and color.get('stencil2') == '#ffe4e6'
      and color.get('name') == '크림슨 크레스트'
      and color.get('frame') == '#9e1f24'
      and stencil_tab.get('has') is True and stencil_tab.get('equipped') is True
      and 'v1.28.9' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
