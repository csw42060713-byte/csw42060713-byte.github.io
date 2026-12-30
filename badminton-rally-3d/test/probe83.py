# -*- coding: utf-8 -*-
"""v1.28.83 probe — rAF 프리즈 후 로비 반응 포즈를 정확한 피크에서 캡처 (진단용)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9525
OUT = '/workspace/work/scratch83'
os.makedirs(OUT, exist_ok=True)
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=p83' % PORT

FREEZE = "() => { window.requestAnimationFrame = () => 0; }"

def mkctx(br):
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    def route_all(rt):
        u = rt.request.url
        if any(x in u for x in P.EXT):
            rt.abort(); return
        rt.continue_()
    ctx.route('**/*', route_all)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    return ctx, pg, errs

REACT_JS = r"""(rid) => {
  const S = window.__SR; const ath = S.body();
  ath.lobbyTap(rid);
  const dur = ath.lobbyA.dur; const steps = Math.max(1, Math.round((dur * 0.45) / (1/60)));
  for (let i = 0; i < steps; i++) S.tick(1/60);
  S.render();
  const V = S.vrm(); const W = (b) => { const v = b.position.clone(); b.getWorldPosition(v); return v.toArray().map(x => +x.toFixed(3)); };
  const st = V.state();
  return { rid, t: +ath.lobbyA.t.toFixed(2), dur, rh: W(V.bones.rightHand), lh: W(V.bones.leftHand), head: W(V.bones.head),
    rEl: W(V.bones.rightLowerArm), lEl: W(V.bones.leftLowerArm), rSh: W(V.bones.rightUpperArm), lSh: W(V.bones.leftUpperArm),
    racketHead: st.racketHead, racketVisible: st.racketVisible, hidden: !!ath.racketHidden, bodyY: +S.body().body.position.y.toFixed(3) };
}"""

IDLE_JS = r"""() => {
  const S = window.__SR; const V = S.vrm(); const W = (b) => { const v = b.position.clone(); b.getWorldPosition(v); return v.toArray().map(x => +x.toFixed(3)); };
  const st = V.state();
  return { rh: W(V.bones.rightHand), lh: W(V.bones.leftHand), head: W(V.bones.head), racketHead: st.racketHead, racketVisible: st.racketVisible,
    rEl: W(V.bones.rightLowerArm), lEl: W(V.bones.leftLowerArm) };
}"""

def prep(pg):
    pg.evaluate(FREEZE)
    pg.wait_for_timeout(400)

def lobby(pg):
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); S.render(); }")
    pg.wait_for_timeout(100)

with sync_playwright() as p:
    br = P.launch(p)
    ctx, pg, errs = mkctx(br)
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    try: pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception: pass
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    prep(pg)
    out = {}
    for who, ids in [('siwoo', ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up']), ('harin', ['wink_heart', 'wave_both', 'hop_giggle', 'excited'])]:
        pg.evaluate("([w]) => { const S = window.__SR; S.ui.showPane('bag'); S.setAvatar(w, { toast: false }); }", [who])
        pg.wait_for_function("([w]) => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === w", arg=[who], timeout=45000)
        lobby(pg)
        out[who] = {'idle': pg.evaluate(IDLE_JS)}
        pg.screenshot(path=os.path.join(OUT, 'idle_%s.png' % who))
        for rid in ids:
            lobby(pg)
            info = pg.evaluate(REACT_JS, rid)
            pg.screenshot(path=os.path.join(OUT, 'react_%s_%s.png' % (who, rid)))
            out[who][rid] = info
    print(json.dumps(out, indent=1))
    print('ERRORS', errs[:5])
    ctx.close(); br.close()
