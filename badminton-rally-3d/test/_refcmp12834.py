"""v1.28.34 — 기준 영상 프레임 vs 현재 인게임 3인칭 비교 캡처.

  python3 test/_refcmp12834.py [tag]

캡처(3인칭 · HUD 숨김, 390x844):
  A ready  — 랠리 중 준비/수비 자세(셔틀이 상대 코트에 있을 때)
  B recv   — 상대 서브 리시브 자세
  C land   — 셔틀이 내 코트로 떨어지는 낙하지점 링(가이드) 표시 순간
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9391
OUT = P.ROOT + '/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'v12834'

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2.0,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    errs = []
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=refcmp12834' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#serve-ui').forEach(e=>{ if(e) e.style.display='none'; }); }")

    out = {}
    # ---- B. 리시브 자세: AI 서브 차례 만들고 서브 대기 구도로
    pg.evaluate("() => { const S = window.__SR; S.testServe('ai'); S.step(0.9); }")
    pg.evaluate('() => window.__SR.render()')
    pg.screenshot(path=os.path.join(OUT, 'refcmp-%s-recv.png' % TAG))
    out['recv'] = pg.evaluate("() => ({ ph: window.__SR.G.phase, server: window.__SR.G.match.server, x: window.__SR.P.x, z: window.__SR.P.z, legs: window.__SR.legs() })")

    # ---- A. 준비/수비 자세: 내가 서브 → 상대가 리턴 → 랠리 중 대기(가이드 켜짐)
    pg.evaluate("() => { const S = window.__SR; S.testServe('me'); S.step(0.3); S.serve('short'); S.step(1.3); }")
    pg.evaluate('() => window.__SR.render()')
    pg.screenshot(path=os.path.join(OUT, 'refcmp-%s-ready.png' % TAG))
    out['ready'] = pg.evaluate("() => ({ ph: window.__SR.G.phase, sh: window.__SR.G.sh && { y: +window.__SR.G.sh.y.toFixed(2), z: +window.__SR.G.sh.z.toFixed(2) }, guide: window.__SR.guide(), legs: window.__SR.legs() })")

    # ---- C. 낙하지점 링: 셔틀이 내 코트로 날아와 링이 켜진 순간
    pg.evaluate("""() => { const S = window.__SR; const G = S.G;
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.2, pz: -2.6 });
      G.guide.on = true; G.guideLive = -1e9;
      for (let i = 0; i < 46; i++) S.tick(1/60);
      S.render();
    }""")
    pg.screenshot(path=os.path.join(OUT, 'refcmp-%s-land.png' % TAG))
    out['land'] = pg.evaluate("() => ({ ph: window.__SR.G.phase, guide: window.__SR.guide(), sh: window.__SR.G.sh && { y: +window.__SR.G.sh.y.toFixed(2), z: +window.__SR.G.sh.z.toFixed(2) } })")
    out['errs'] = errs[:5]
    print(json.dumps(out, ensure_ascii=False))
    b.close()
