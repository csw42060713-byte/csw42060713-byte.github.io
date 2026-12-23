# -*- coding: utf-8 -*-
"""v1.28.13 — 셔틀릭스 '크림슨 타월' 그립 1:1 동기화 캡처

  · 셔틀릭스 bm-v1.218.0 크림슨 타월 세트(frame:crimson_carbon · string:crimson · grip:crimson_towel ·
    stencil:crimson_crest · charm:crimson_wing)를 입고 오는 길(?c=)로 게임에 들어가,
    새 그립이 기본 파츠로 떨어지지 않고(importRacket missing: []) 3D 라켓·그립 탭에 그대로 붙는지 확인합니다.
  실행:
    python3 test/_crimsontowel12813.py          → 로컬 캡처 (v12813-crimson-towel-*.png)
    python3 test/_crimsontowel12813.py live     → 라이브 캡처 (v12813-live-crimson-towel*.png)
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
    'body': 'power77', 'frame': 'crimson_carbon', 'string': 'crimson', 'grip': 'crimson_towel',
    'stencil': 'crimson_crest', 'charm': 'crimson_wing', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9393
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12813&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=crimsontowel12813' % (PORT, code)

errs = []
with P.sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, url, w=390, h=844, errs=errs)

    applied = pg.evaluate("""() => ({
      racket: window.__SR.save.racket,
      missing: (window.__SR.save.imported || {}).missing || null,
      footer: (document.querySelector('.m-foot') || {}).textContent || ''
    })""")
    print('applied', json.dumps(applied, ensure_ascii=False), flush=True)

    info = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.13');
      let total = C.PARTS.grip.length;
      return { grip: C.partColor('grip', 'crimson_towel'),
        name: C.partName('grip', 'crimson_towel'),
        row: C.partRow('grip', 'crimson_towel'),
        frame: C.partColor('frame', 'crimson_carbon'),
        cobaltTowel: C.partColor('grip', 'cobalt_towel'),
        total: total, bodies: Object.keys(C.BODIES).length };
    }""")
    print('info', json.dumps(info, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v12813-live-crimson-towel-import.png' if LIVE else '/v12813-crimson-towel-import.png'))

    # 1b) 그립 탭 — 크림슨 타월 카드가 목록에 서고 착용 표시
    pg.evaluate("() => window.__SR.ui.openShop('grip')")
    pg.wait_for_timeout(800)
    grip_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('크림슨 타월') >= 0);
      return { has: txt.indexOf('크림슨 타월') >= 0, equipped: on };
    }""")
    print('grip_tab', json.dumps(grip_tab, ensure_ascii=False), flush=True)
    pg.screenshot(path=OUT + ('/v12813-live-crimson-towel-grip-tab.png' if LIVE else '/v12813-crimson-towel-grip-tab.png'))

    # 2) 인게임 3D 라켓 — 손잡이에 딥 크림슨 타월 그립
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v12813-live-crimson-towel.png' if LIVE else '/v12813-crimson-towel-ingame.png'))

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (applied.get('racket', {}).get('frame') == 'crimson_carbon'
      and applied.get('racket', {}).get('grip') == 'crimson_towel'
      and applied.get('racket', {}).get('charm') == 'crimson_wing'
      and applied.get('missing') == []
      and info.get('grip') == '#8e1e23'
      and info.get('name') == '크림슨 타월'
      and info.get('cobaltTowel') == '#2356b8'
      and info.get('total') == 22 and info.get('bodies') == 4
      and grip_tab.get('has') is True and grip_tab.get('equipped') is True
      and 'v1.28.13' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
