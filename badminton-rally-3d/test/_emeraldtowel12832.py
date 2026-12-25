# -*- coding: utf-8 -*-
"""v1.28.33 — 셔틀릭스 '에메랄드 타월' 그립 1:1 동기화 캡처

  · 셔틀릭스 bm-v1.226.0 에메랄드 세트(frame:emerald · string:emerald · grip:emerald_towel ·
    stencil:emerald_crest · charm:emerald_wing)를 입고 오는 길(?c=)로 게임에 들어가,
    새 그립이 기본 파츠로 떨어지지 않고(importRacket missing: []) 3D 라켓·그립 탭에 그대로 붙는지 확인합니다.
  실행:
    python3 test/_emeraldtowel12832.py          → 로컬 캡처 (v12832-emerald-towel-*.png)
    python3 test/_emeraldtowel12832.py live     → 라이브 캡처 (v12832-live-emerald-towel*.png)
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
    'body': 'power77', 'frame': 'emerald', 'string': 'emerald', 'grip': 'emerald_towel',
    'stencil': 'emerald_crest', 'charm': 'emerald_wing', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9394
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12833&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=emeraldtowel12832' % (PORT, code)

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
      const C = await import('./js/config.js?v=1.28.33');
      let parts = 0;
      Object.keys(C.PARTS).forEach(k => { parts += C.PARTS[k].length; });
      return { grip: C.partColor('grip', 'emerald_towel'),
        name: C.partName('grip', 'emerald_towel'),
        row: C.partRow('grip', 'emerald_towel'),
        frame: C.partColor('frame', 'emerald'),
        crimsonTowel: C.partColor('grip', 'crimson_towel'),
        cobaltTowel: C.partColor('grip', 'cobalt_towel'),
        gripCount: C.PARTS.grip.length, parts: parts, bodies: Object.keys(C.BODIES).length,
        counts: Object.keys(C.PARTS).reduce((a, k) => { a[k] = C.PARTS[k].length; return a; }, {}),
        lastGrip: C.PARTS.grip[C.PARTS.grip.length - 1][0] };
    }""")
    print('info', json.dumps(info, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v12832-live-emerald-towel-import.png' if LIVE else '/v12832-emerald-towel-import.png'))

    # 1b) 그립 탭 — 에메랄드 타월 카드가 목록에 서고 착용 표시
    pg.evaluate("() => window.__SR.ui.openShop('grip')")
    pg.wait_for_timeout(800)
    grip_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('에메랄드 타월') >= 0);
      return { has: txt.indexOf('에메랄드 타월') >= 0, equipped: on };
    }""")
    print('grip_tab', json.dumps(grip_tab, ensure_ascii=False), flush=True)
    pg.screenshot(path=OUT + ('/v12832-live-emerald-towel-grip-tab.png' if LIVE else '/v12832-emerald-towel-grip-tab.png'))

    # 2) 인게임 3D 라켓 — 손잡이에 딥 에메랄드 타월 그립
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v12832-live-emerald-towel-ingame.png' if LIVE else '/v12832-emerald-towel-ingame.png'))

    # 2b) 손잡이 클로즈업 — 그립 텍스처가 딥 에메랄드로 보이는지 근접 캡처
    close = pg.evaluate("""() => {
      try {
        window.__SR_FREECAM = true;
        const bd = window.__SR.body();
        const g = bd.racketPivot.children[0];
        let gripMesh = null;
        g.traverse(o => {
          if (!o.isMesh || !o.material || !o.material.map) return;
          const im = o.material.map.image;
          if (im && im.width === 128 && im.height === 512) gripMesh = o;
        });
        if (!gripMesh) return { ok: false, why: 'no grip texture mesh' };
        /* 그립 캔버스 텍스처 픽셀 — 딥 에메랄드(#17684a)에 보풀 줄(검정 10%)이 얹힌 색 */
        let px = null;
        try {
          const im = gripMesh.material.map.image;
          const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height;
          const cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
          const dd = cx.getImageData(8, 200, 1, 1).data;
          px = [dd[0], dd[1], dd[2]];
        } catch (e) { px = String(e); }
        bd.root.updateWorldMatrix(true, true);
        const V = bd.root.position.constructor;
        const center = new V(); gripMesh.getWorldPosition(center);
        const dir = new V(0, 0, 1).transformDirection(gripMesh.matrixWorld);
        let p = bd.racketPivot; while (p && p.parent) p = p.parent;
        const scene = p;
        const cam = scene.children.find(o => o.isCamera);
        if (!cam) return { ok: false, why: 'no camera' };
        const cp = center.clone().addScaledVector(dir, 0.26);
        window.__SR.camAt(cp.x, cp.y + 0.02, cp.z, center.x, center.y, center.z, 60);
        return { ok: true, grip: center.toArray().map(x => +x.toFixed(3)), px: px };
      } catch (e) { return { ok: false, why: String(e) }; }
    }""")
    print('close', json.dumps(close, ensure_ascii=False), flush=True)
    pg.wait_for_timeout(120)
    pg.screenshot(path=OUT + ('/v12832-live-emerald-towel-grip-close.png' if LIVE else '/v12832-emerald-towel-grip-close.png'))

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (applied.get('racket', {}).get('frame') == 'emerald'
      and applied.get('racket', {}).get('grip') == 'emerald_towel'
      and applied.get('racket', {}).get('charm') == 'emerald_wing'
      and applied.get('missing') == []
      and info.get('grip') == '#17684a'
      and info.get('name') == '에메랄드 타월'
      and info.get('crimsonTowel') == '#8e1e23'
      and info.get('cobaltTowel') == '#2356b8'
      and info.get('gripCount') == 23
      and info.get('parts') == 97 and info.get('bodies') == 4
      and info.get('counts', {}).get('grip') == 23
      and info.get('lastGrip') == 'emerald_towel'
      and isinstance(close.get('px'), list)
      and abs(close['px'][0] - 21) < 16 and abs(close['px'][1] - 94) < 20 and abs(close['px'][2] - 67) < 16
      and grip_tab.get('has') is True and grip_tab.get('equipped') is True
      and 'v1.28.33' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
