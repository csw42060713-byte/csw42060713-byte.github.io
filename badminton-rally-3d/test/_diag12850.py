# -*- coding: utf-8 -*-
"""v1.28.50 — 메인 메뉴 레이아웃·3D 선수 투영 진단 (390×844 · 320×568).

  · 반드시 S.step() 으로 메뉴 카메라(updateMenuCam)를 돌린 뒤 캡처합니다.
    (v1.28.49 까지의 캡처는 step 없이 찍어 카메라가 원점(0,0,0)에 머문 상태였습니다)
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

RECTS = """() => {
  const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return { y0: +b.top.toFixed(1), y1: +b.bottom.toFixed(1), x0: +b.left.toFixed(1), x1: +b.right.toFixed(1), h: +b.height.toFixed(1) }; };
  return {
    top: r('.sb-top'), tier: r('.tier-progress'), strip: r('#tactic-strip'), center: r('.menu-center'),
    body: r('.m-body'), chest: r('#chest-row'), seg: r('.m-opp'), cta: r('#start-btn'), tabs: r('.m-tabs'), foot: r('.m-foot'),
    stripParts: { label: r('#tactic-strip .ts-label'), sub: r('#tactic-strip .ts-sub'), chips: r('#tactic-strip .ts-chips') },
  };
}"""

SEED = """() => {
  const S = window.__SR;
  S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
  S.save.stats = { stamina: 10, speed: 10, power: 10 }; S.statsSync();
  S.save.coins = 480;
  S.setTrophy(320);
  S.toMenu(); S.ui.showMenu(true); S.ui.refreshMenu();
  S.step(0.25);
}"""


def run(w, h, wtag, tag):
    with sync_playwright() as p:
        br = P.launch(p)
        P.serve(PORT + (0 if w >= 390 else 1))
        port = PORT + (0 if w >= 390 else 1)
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1.5,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s%s' % (port, tag, wtag), wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        pg.evaluate(SEED)
        pg.wait_for_timeout(200)
        out = {'rects': pg.evaluate(RECTS), 'proj': pg.evaluate('() => window.__SR.menuProj()')}
        pg.screenshot(path='/workspace/downloads/%s-menu-%d.png' % (tag, w))
        out['errs'] = errs[:4]
        br.close()
    return out


PORT = 9481
if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'diag12850'
    res = {'390': run(390, 844, 'a', tag), '320': run(320, 568, 'b', tag)}
    for k, v in res.items():
        print('==', k, '==')
        print(' rects', json.dumps(v['rects'], ensure_ascii=False))
        print(' proj ', json.dumps(v['proj'], ensure_ascii=False))
        print(' errs ', v['errs'])
    json.dump(res, open('/workspace/downloads/%s-layout.json' % tag, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
