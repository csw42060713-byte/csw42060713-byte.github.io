# -*- coding: utf-8 -*-
"""v1.28.49 — 모바일 5화면 캡처·점검 (390×844 · 320×568): 메인 메뉴 · 인게임 HUD · 전술 도전 시트 · 스킨창 · 결과 화면.

  python3 test/_ui12849.py [tag]
출력: /workspace/downloads/{tag}-{menu,hud,tactic,skin,result}-{390,320}.png + 레이아웃 json
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

TAG = sys.argv[1] if len(sys.argv) > 1 else 'v12849'
OUT = '/workspace/downloads'
PORT = 9491

OVER = """() => {
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    if (r.right > innerWidth + 1 || r.left < -1) off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 30), l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
    if (off.length > 6) break;
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, off };
}"""

SEED = """() => {
  const S = window.__SR;
  S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
  S.save.stats = { stamina: 10, speed: 10, power: 10 }; S.statsSync();
  S.save.coins = 480;
  S.setTrophy(320);
  S.toMenu(); S.ui.showMenu(true); S.ui.refreshMenu();
}"""

HUD = """() => {
  const S = window.__SR, G = S.G;
  S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); S.ui.hint(''); S.ui.clearCallout();
  const realR = Math.random; Math.random = () => 0.5;
  S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
  G.phase = 'rally'; G.lastHit = 'ai';
  for (let i = 0; i < 6; i++) S.step(1 / 60);
  S.swing({ type: 'smash', power: 1.0, aim: 0 });
  for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1 / 60);
  S.step(0.04);
  Math.random = realR;
}"""

RESULT = """() => {
  const S = window.__SR;
  S.ui.closeShop && S.ui.closeShop();
  S.ui.closeTacticSheet && S.ui.closeTacticSheet();
  S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' });
  S.step(0.25);
  for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); }
  S.step(1.5);
}"""


def run(w, h, wtag):
    shots = {}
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
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s%s' % (port, TAG, wtag), wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)

        pg.evaluate(SEED)
        pg.wait_for_timeout(350)
        shots['menu'] = pg.evaluate(OVER)
        pg.screenshot(path=os.path.join(OUT, '%s-menu-%d.png' % (TAG, w)))

        pg.evaluate(HUD)
        pg.wait_for_timeout(120)
        shots['hud'] = pg.evaluate(OVER)
        pg.screenshot(path=os.path.join(OUT, '%s-hud-%d.png' % (TAG, w)))

        pg.evaluate("() => { window.__SR.ui.openTacticSheet(); }")
        pg.wait_for_timeout(200)
        shots['tactic'] = pg.evaluate(OVER)
        pg.screenshot(path=os.path.join(OUT, '%s-tactic-%d.png' % (TAG, w)))
        pg.evaluate("() => { window.__SR.ui.closeTacticSheet(); }")

        pg.evaluate("() => { window.__SR.ui.hideResult && window.__SR.ui.hideResult(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); window.__SR.ui.refreshMenu(); window.__SR.ui.openShop('frame'); }")
        pg.wait_for_timeout(250)
        shots['skin'] = pg.evaluate(OVER)
        pg.screenshot(path=os.path.join(OUT, '%s-skin-%d.png' % (TAG, w)))
        pg.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); }")
        pg.wait_for_timeout(150)

        pg.evaluate(RESULT)
        pg.wait_for_timeout(300)
        shots['result'] = pg.evaluate(OVER)
        pg.screenshot(path=os.path.join(OUT, '%s-result-%d.png' % (TAG, w)))

        shots['errs'] = errs[:6]
        br.close()
    return shots


if __name__ == '__main__':
    allshots = {'390': run(390, 844, 'a'), '320': run(320, 568, 'b')}
    json.dump(allshots, open(os.path.join(OUT, '%s-ui-layout.json' % TAG), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for w in ('390', '320'):
        bad = {k: v for k, v in allshots[w].items() if k != 'errs' and (v['off'] or v['sw'] > v['cw'])}
        print(w, 'overflow:', json.dumps(bad, ensure_ascii=False)[:400], 'errs', allshots[w]['errs'][:3])
