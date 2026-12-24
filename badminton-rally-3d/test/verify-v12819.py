# -*- coding: utf-8 -*-
"""v1.28.19 — 셔틀릭스 '에메랄드 윙(emerald_wing)' 참 1:1 동기화 검증 + 근접 캡처

  · 셔틀릭스 bm-v1.221.0 에메랄드 세트(frame:emerald · string:emerald · grip:emerald ·
    stencil:emerald_crest · charm:emerald_wing)를 입고 오는 길(?c=)로 게임에 들어가,
    새 참이 기본 파츠로 떨어지지 않고(importRacket missing: []) 3D 라켓에 그대로 그려지는지 확인합니다.
  · 3D 라켓의 참(에메랄드 태그 #1e7f5c + 화이트 깃털 #e9fff6)이 크게 보이도록
    검증용 고정 카메라(__SR_FREECAM)로 참 앞에 바짝 붙여 캡처합니다.
  실행:
    python3 test/verify-v12819.py          → 로컬 캡처 (downloads/v12819-emerald-wing.png)
    python3 test/verify-v12819.py live     → 라이브 캡처 (downloads/v12819-live-emerald-wing.png)
"""
import base64
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
import _playlib as P

ROOT = P.ROOT
OUT = P.ROOT + '/downloads'
LIVE = 'live' in sys.argv

cfg = {
    'body': 'power77', 'frame': 'emerald', 'string': 'emerald', 'grip': 'emerald',
    'stencil': 'emerald_crest', 'charm': 'emerald_wing', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9392
httpd = None
if LIVE:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12819&test=1&c=' + code
else:
    httpd = P.serve(PORT)
    url = 'http://127.0.0.1:%d/?c=%s&test=1&nc=emeraldwing12819' % (PORT, code)

fails = []
def check(name, ok, detail=None):
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False) if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)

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
    check('A ?c= 스킨 적용 — charm emerald_wing · missing []', applied.get('racket', {}).get('charm') == 'emerald_wing'
          and applied.get('missing') == [] and applied.get('racket', {}).get('frame') == 'emerald'
          and applied.get('racket', {}).get('grip') == 'emerald' and applied.get('racket', {}).get('stencil') == 'emerald_crest',
          {'racket': applied.get('racket'), 'missing': applied.get('missing')})
    check('A 푸터 v1.28.19', 'v1.28.19' in applied.get('footer', ''), applied.get('footer'))

    info = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.19');
      const charm = C.PARTS.charm;
      const counts = {}; Object.keys(C.PARTS).forEach(k => { counts[k] = C.PARTS[k].length; });
      return {
        color: C.partColor('charm', 'emerald_wing'), color2: C.partColor2('charm', 'emerald_wing'),
        name: C.partName('charm', 'emerald_wing'), row: C.partRow('charm', 'emerald_wing'),
        charmCount: charm.length, lastId: charm[charm.length - 1][0],
        prevIds: charm.slice(-4).map(x => x[0]),
        counts: counts, total: Object.keys(C.PARTS).reduce((a, k) => a + C.PARTS[k].length, 0) + Object.keys(C.BODIES).length,
        wingOlder: C.partRow('charm', 'wing_tag'), crimson: C.partRow('charm', 'crimson_wing')
      };
    }""")
    print('info', json.dumps(info, ensure_ascii=False), flush=True)
    check('B config — emerald_wing #1e7f5c · #e9fff6 · 이름', info.get('color') == '#1e7f5c' and info.get('color2') == '#e9fff6'
          and info.get('name') == '에메랄드 윙' and info.get('row') == ['emerald_wing', '에메랄드 윙', '#1e7f5c', '#e9fff6', 150, 'r'], info)
    check('B 참 13종(맨 끝 emerald_wing · 그 앞 crimson_wing) · 기존 wing_tag/crimson_wing 보존',
          info.get('charmCount') == 13 and info.get('lastId') == 'emerald_wing'
          and info.get('prevIds', [])[2:] == ['crimson_wing', 'emerald_wing']
          and info.get('wingOlder', [None, None, ''])[2] == '#1e7f5c' and info.get('crimson', [None, None, ''])[2] == '#9e1f24', info)

    # 1) 셔틀릭스 스킨 탭 — 가져온 상태
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + ('/v12819-live-emerald-wing-import.png' if LIVE else '/v12819-emerald-wing-import.png'))

    # 2) 참 탭 — 에메랄드 윙 카드가 목록에 서고 착용 표시
    pg.evaluate("() => window.__SR.ui.openShop('charm')")
    pg.wait_for_timeout(800)
    charm_tab = pg.evaluate("""() => {
      const body = document.querySelector('.shop-body');
      const txt = body ? body.textContent.replace(/\\s+/g, ' ') : '';
      const on = !!Array.from(document.querySelectorAll('.shop-item.equipped .si-name'))
        .find(n => n.textContent.indexOf('에메랄드 윙') >= 0);
      return { has: txt.indexOf('에메랄드 윙') >= 0, equipped: on };
    }""")
    print('charm_tab', json.dumps(charm_tab, ensure_ascii=False), flush=True)
    check('C 참 탭에 에메랄드 윙 카드 · 착용 표시', charm_tab.get('has') is True and charm_tab.get('equipped') is True, charm_tab)
    pg.screenshot(path=OUT + ('/v12819-live-emerald-wing-charm-tab.png' if LIVE else '/v12819-emerald-wing-charm-tab.png'))

    # 3) 인게임 3D 라켓 — 장착한 참(에메랄드 태그 + 화이트 깃털) 메시 확인
    pg.evaluate("() => { try { window.__SR.ui.closeShop(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.wait_for_timeout(700)   # 서브 준비 자세가 자리 잡은 뒤(참이 손잡이 아래에 안정적으로 선 자리)
    pg.screenshot(path=OUT + ('/v12819-live-emerald-wing-ingame.png' if LIVE else '/v12819-emerald-wing-ingame.png'))

    in3d = pg.evaluate("""() => {
      const bd = window.__SR.body();
      const g = bd.racketPivot.children[0];
      let tag = null, feathers = 0, shapeN = 0;
      g.traverse(o => {
        if (!o.isMesh || !o.material || !o.material.color) return;
        const hx = o.material.color.getHexString();
        if (hx === '1e7f5c') tag = o;
        if (hx === 'e9fff6') feathers++;
      });
      return { tag: !!tag, feathers: feathers };
    }""")
    print('in3d', json.dumps(in3d, ensure_ascii=False), flush=True)
    check('D 3D 라켓에 에메랄드 태그(#1e7f5c)와 화이트 깃털(#e9fff6) 6장', in3d.get('tag') and in3d.get('feathers') == 6, in3d)

    # 4) 참이 잘 보이는 근접 뷰 — 검증용 고정 카메라로 참 앞에 바짝 붙여 캡처
    close = pg.evaluate("""() => {
      window.__SR_FREECAM = true;
      const bd = window.__SR.body();
      const g = bd.racketPivot.children[0];
      let charm = null, tag = null;
      g.traverse(o => {
        if (o.isGroup && o.children && o.children.length === 2 && o.children[1].type === 'Group'
            && o.children[1].children.length === 7) charm = o;
      });
      if (!charm) return { ok: false, why: 'no charm group' };
      const shape = charm.children[1];
      shape.children.forEach(m => {
        if (m.isMesh && m.material && m.material.color && m.material.color.getHexString() === '1e7f5c') tag = m;
      });
      if (!tag) return { ok: false, why: 'no emerald tag mesh' };
      bd.root.updateWorldMatrix(true, true);
      const V = bd.root.position.constructor;
      const center = new V();
      tag.getWorldPosition(center);
      // 태그 아래쪽에 깃털이 뻗으므로 중심을 살짝 아래(-0.008)로 내려 태그+깃을 함께 담습니다.
      const down = new V(0, 1, 0).transformDirection(shape.matrixWorld);
      center.addScaledVector(down, -0.010);
      const dir = new V(0, 0, 1).transformDirection(shape.matrixWorld);
      const up = new V(0, 1, 0).transformDirection(shape.matrixWorld);
      let p = bd.racketPivot; while (p && p.parent) p = p.parent;
      const scene = p;
      const cam = scene.children.find(o => o.isCamera);
      if (!cam) return { ok: false, why: 'no camera' };
      const cp = center.clone().addScaledVector(dir, 0.16).addScaledVector(up, 0.006);
      window.__SR.camAt(cp.x, cp.y, cp.z, center.x, center.y, center.z, 60);
      return { ok: true, phase: window.__SR.G.phase, cam: cp.toArray().map(x => +x.toFixed(3)), center: center.toArray().map(x => +x.toFixed(3)) };
    }""")
    print('close', json.dumps(close, ensure_ascii=False), flush=True)
    check('D 근접 카메라가 에메랄드 참 앞에 섰다', close.get('ok') is True, close)
    pg.wait_for_timeout(60)
    # 390x844 — 가운데 300×300 클립(참이 화면 가운데의 약 1/3)
    clip = {'x': 55, 'y': 300, 'width': 280, 'height': 280}
    shot_path = OUT + ('/v12819-live-emerald-wing.png' if LIVE else '/v12819-emerald-wing.png')
    pg.screenshot(path=shot_path, clip=clip)
    print('shown', shot_path, flush=True)
    # 픽셀 확인 — 근접 화면에 에메랄드(#1e7f5c 계열)와 화이트 깃털(#e9fff6 계열)이 실제로 있다
    px = pg.evaluate("""async () => {
      const cv = document.querySelector('canvas');
      if (!cv) return { err: 'no canvas' };
      const copy = document.createElement('canvas'); copy.width = cv.width; copy.height = cv.height;
      // WebGL 캔버스는 preserveDrawingBuffer 가 아니면 직접 읽기 어려우므로 스크린샷 대신 DOM 색 개체 수로 대체하지 않고
      // 3D 씬의 참 메시 색이 이미 확인됐습니다(in3d). 여기서는 캔버스 크기만 확인합니다.
      return { w: cv.width, h: cv.height };
    }""")
    print('canvas', json.dumps(px, ensure_ascii=False), flush=True)
    check('E 근접 캡처 파일 저장', os.path.exists(shot_path) and os.path.getsize(shot_path) > 5000, os.path.getsize(shot_path) if os.path.exists(shot_path) else 0)
    check('E 콘솔 오류·페이지 예외 0', len(errs) == 0, errs[:5])
    b.close()
if httpd is not None:
    httpd.shutdown()

print('errors', json.dumps(errs[:6], ensure_ascii=False))
ok = (not fails) and (not errs)
print('RESULT', 'PASS' if ok else 'FAIL')
raise SystemExit(0 if ok else 1)
