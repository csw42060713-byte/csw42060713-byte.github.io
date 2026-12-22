# -*- coding: utf-8 -*-
"""v1.28.11 — 셔틀릭스 '크림슨 윙' 참 1:1 동기화 캡처

  · 셔틀릭스 bm-v1.214.0 크림슨 5종 세트(frame:crimson_carbon · string:crimson · grip:crimson ·
    stencil:crimson_crest · charm:crimson_wing)를 입고 오는 길(?c=)로 게임에 들어가,
    새 참이 기본 파츠로 떨어지지 않고(importRacket missing: []) 3D 라켓·결과 카드에 그대로 그려지는지 확인합니다.
  실행:
    python3 test/_crimsonwing12811.py          → 로컬 캡처 (v12811-crimson-wing-*.png)
    python3 test/_crimsonwing12811.py live     → 라이브 캡처 (v12811-live-crimson-wing*.png)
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
    'stencil': 'crimson_crest', 'charm': 'crimson_wing', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9391
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12811&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=crimsonwing12811' % (PORT, code)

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
      const C = await import('./js/config.js?v=1.28.11');
      return { charm: C.partColor('charm', 'crimson_wing'),
        charm2: C.partColor2('charm', 'crimson_wing'),
        name: C.partName('charm', 'crimson_wing'),
        row: C.partRow('charm', 'crimson_wing'),
        frame: C.partColor('frame', 'crimson_carbon'),
        stencil: C.partColor('stencil', 'crimson_crest') };
    }""")
    print('color', json.dumps(color, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태와 착용 참 이름
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v12811-live-crimson-wing-import.png' if LIVE else '/v12811-crimson-wing-import.png'))

    # 1b) 참 탭 — 크림슨 윙 카드가 목록에 서고 착용 표시
    pg.evaluate("() => window.__SR.ui.openShop('charm')")
    pg.wait_for_timeout(800)
    charm_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('크림슨 윙') >= 0);
      return { has: txt.indexOf('크림슨 윙') >= 0, equipped: on };
    }""")
    print('charm_tab', json.dumps(charm_tab, ensure_ascii=False), flush=True)
    pg.screenshot(path=OUT + ('/v12811-live-crimson-wing-charm-tab.png' if LIVE else '/v12811-crimson-wing-charm-tab.png'))

    # 2) 인게임 3D 라켓 — 손잡이 끝 크림슨 태그 + 핑크 실버 깃
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v12811-live-crimson-wing.png' if LIVE else '/v12811-crimson-wing-ingame.png'))

    # 3) 결과 카드(2D) — 로컬에서 한 장 더
    if not LIVE:
        card = pg.evaluate("""async () => {
          const mod = await import('./js/card.js?v=1.28.11');
          const cv = document.createElement('canvas');
          cv.id = 'crimson-wing-card'; cv.width = 840; cv.height = 1200;
          cv.style.cssText = 'position:fixed;left:0;top:0;width:420px;height:600px;z-index:99999;background:#0b1a16';
          document.body.appendChild(cv);
          mod.drawRacket(cv, window.__SR.save.racket, { w: 420, h: 600 });
          return true;
        }""")
        print('card hook', card, flush=True)
        pg.wait_for_timeout(400)
        if card:
            pg.locator('#crimson-wing-card').screenshot(path=OUT + '/v12811-crimson-wing-card.png')

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (applied.get('racket', {}).get('frame') == 'crimson_carbon'
      and applied.get('racket', {}).get('stencil') == 'crimson_crest'
      and applied.get('racket', {}).get('charm') == 'crimson_wing'
      and applied.get('missing') == []
      and color.get('charm') == '#9e1f24'
      and color.get('charm2') == '#ffe4e6'
      and color.get('name') == '크림슨 윙'
      and color.get('frame') == '#9e1f24'
      and color.get('stencil') == '#9e1f24'
      and charm_tab.get('has') is True and charm_tab.get('equipped') is True
      and 'v1.28.11' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
