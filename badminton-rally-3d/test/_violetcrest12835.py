# -*- coding: utf-8 -*-
"""v1.28.35 — 셔틀릭스 '바이올렛 크레스트' 스텐실 1:1 동기화 캡처

  · 셔틀릭스 bm-v1.229.0 바이올렛 세트(frame:violet · string:violet · grip:violet ·
    stencil:violet_crest)를 입고 오는 길(?c=)로 게임에 들어가,
    새 스텐실이 기본 파츠로 떨어지지 않고(importRacket missing: []) 3D 라켓·스텐실 탭에 그대로 붙는지 확인합니다.
  · 거트 텍스처(256×320) 픽셀에서 바이올렛 방패(#4a3aa8) · 연보라 실버 선(#ede8ff)을 실측합니다.
  실행:
    python3 test/_violetcrest12835.py          → 로컬 캡처 (v12835-violet-crest-*.png)
    python3 test/_violetcrest12835.py live     → 라이브 캡처 (v12835-live-violet-crest-*.png)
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
    'body': 'power77', 'frame': 'violet', 'string': 'violet', 'grip': 'violet',
    'stencil': 'violet_crest', 'charm': 'none', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9396
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12835&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=violetcrest12835' % (PORT, code)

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
      const C = await import('./js/config.js?v=1.28.35');
      let parts = 0;
      Object.keys(C.PARTS).forEach(k => { parts += C.PARTS[k].length; });
      return { violet: C.partColor('stencil', 'violet_crest'),
        violetLight: C.partColor2('stencil', 'violet_crest'),
        name: C.partName('stencil', 'violet_crest'),
        row: C.partRow('stencil', 'violet_crest'),
        frameViolet: C.partColor('frame', 'violet'),
        crimson: C.partColor('stencil', 'crimson_crest'),
        crimsonLight: C.partColor2('stencil', 'crimson_crest'),
        cobalt: C.partColor('stencil', 'cobalt_crest'),
        emerald: C.partColor('stencil', 'emerald_crest'),
        stencilCount: C.PARTS.stencil.length, parts: parts, bodies: Object.keys(C.BODIES).length,
        counts: Object.keys(C.PARTS).reduce((a, k) => { a[k] = C.PARTS[k].length; return a; }, {}),
        lastStencil: C.PARTS.stencil[C.PARTS.stencil.length - 1][0],
        stencilIds: C.PARTS.stencil.map(r => r[0]) };
    }""")
    print('info', json.dumps(info, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v12835-live-violet-crest-import.png' if LIVE else '/v12835-violet-crest-import.png'))

    # 1b) 스텐실 탭 — 바이올렛 크레스트 카드가 목록에 서고 착용 표시
    pg.evaluate("() => window.__SR.ui.openShop('stencil')")
    pg.wait_for_timeout(800)
    st_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('바이올렛 크레스트') >= 0);
      return { has: txt.indexOf('바이올렛 크레스트') >= 0, equipped: on };
    }""")
    print('stencil_tab', json.dumps(st_tab, ensure_ascii=False), flush=True)
    pg.screenshot(path=OUT + ('/v12835-live-violet-crest-stencil-tab.png' if LIVE else '/v12835-violet-crest-stencil-tab.png'))

    # 2) 인게임 3D 라켓 — 헤드에 바이올렛 크레스트
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + ('/v12835-live-violet-crest-ingame.png' if LIVE else '/v12835-violet-crest-ingame.png'))

    # 2b) 헤드 클로즈업 — 거트 텍스처(256×320) 픽셀 실측 + 바이올렛 크레스트가 그려진 헤드 근접 캡처
    close = pg.evaluate("""() => {
      try {
        window.__SR_FREECAM = true;
        const bd = window.__SR.body();
        const g = bd.racketPivot.children[0];
        let bed = null;
        g.traverse(o => {
          if (!o.isMesh || !o.material || !o.material.map) return;
          const im = o.material.map.image;
          if (im && im.width === 256 && im.height === 320) bed = o;
        });
        if (!bed) return { ok: false, why: 'no string texture mesh' };
        let px = null, violet = 0, light = 0, crimson = 0, cobalt = 0, emerald = 0;
        try {
          const im = bed.material.map.image;
          const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height;
          const cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
          const d = cx.getImageData(0, 0, im.width, im.height).data;
          for (let i = 0; i < d.length; i += 4) {
            if (d[i + 3] < 20) continue;
            const r = d[i], gr = d[i + 1], b = d[i + 2];
            if (Math.abs(r - 74) < 28 && Math.abs(gr - 58) < 28 && Math.abs(b - 168) < 34) violet++;
            if (r > 205 && gr > 200 && b > 225 && b >= r) light++;
            if (Math.abs(r - 158) < 18 && Math.abs(gr - 31) < 18 && Math.abs(b - 36) < 18) crimson++;
            if (Math.abs(r - 30) < 18 && Math.abs(gr - 79) < 18 && Math.abs(b - 163) < 18) cobalt++;
            if (Math.abs(r - 30) < 18 && Math.abs(gr - 127) < 18 && Math.abs(b - 92) < 18) emerald++;
          }
          px = [violet, light];
        } catch (e) { px = String(e); }
        bd.root.updateWorldMatrix(true, true);
        const V = bd.root.position.constructor;
        const center = new V(); bed.getWorldPosition(center);
        const dir = new V(0, 0, 1).transformDirection(bed.matrixWorld);
        let p = bd.racketPivot; while (p && p.parent) p = p.parent;
        const scene = p;
        const cam = scene.children.find(o => o.isCamera);
        if (!cam) return { ok: false, why: 'no camera' };
        const cp = center.clone().addScaledVector(dir, 0.42);
        window.__SR.camAt(cp.x, cp.y, cp.z, center.x, center.y, center.z, 42);
        return { ok: true, head: center.toArray().map(x => +x.toFixed(3)), px: px,
          counts: { violet: violet, light: light, crimson: crimson, cobalt: cobalt, emerald: emerald } };
      } catch (e) { return { ok: false, why: String(e) }; }
    }""")
    print('close', json.dumps(close, ensure_ascii=False), flush=True)
    pg.wait_for_timeout(140)
    pg.screenshot(path=OUT + ('/v12835-live-violet-crest-head-close.png' if LIVE else '/v12835-violet-crest-head-close.png'))

    b.close()
if httpd is not None:
    httpd.shutdown()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
cc = close.get('counts') or {}
ok = (applied.get('racket', {}).get('frame') == 'violet'
      and applied.get('racket', {}).get('string') == 'violet'
      and applied.get('racket', {}).get('grip') == 'violet'
      and applied.get('racket', {}).get('stencil') == 'violet_crest'
      and applied.get('missing') == []
      and info.get('violet') == '#4a3aa8'
      and info.get('violetLight') == '#ede8ff'
      and info.get('name') == '바이올렛 크레스트'
      and info.get('frameViolet') == '#4a3aa8'
      and info.get('crimson') == '#9e1f24' and info.get('crimsonLight') == '#ffe4e6'
      and info.get('cobalt') == '#1e4fa3' and info.get('emerald') == '#1e7f5c'
      and info.get('stencilCount') == 12 and info.get('parts') == 98 and info.get('bodies') == 4
      and info.get('counts', {}).get('stencil') == 12
      and info.get('lastStencil') == 'violet_crest'
      and info.get('stencilIds', [])[-2:] == ['crimson_crest', 'violet_crest']
      and isinstance(close.get('px'), list) and cc.get('violet', 0) > 60 and cc.get('light', 0) > 30
      and cc.get('crimson', 0) == 0 and cc.get('cobalt', 0) == 0 and cc.get('emerald', 0) == 0
      and st_tab.get('has') is True and st_tab.get('equipped') is True
      and 'v1.28.35' in applied.get('footer', ''))
print('RESULT', 'PASS' if ok and not errs else 'FAIL')
raise SystemExit(0 if ok and not errs else 1)
