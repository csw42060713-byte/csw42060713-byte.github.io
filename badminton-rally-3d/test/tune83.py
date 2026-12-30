# -*- coding: utf-8 -*-
"""v1.28.83 tune — rAF 프리즈 상태에서 후보 로비 포즈(JSON)를 주입해 캡처·실측
   cfg: { "who": {"idle": {...}, "react": {rid: {"base": {...}, "osc": {"f":..,"amp":{..},"jump":..,"cycles":..}}}},
          "react_who": [rid,...] }
   usage: python3 test/tune83.py <cfg.json> <tag> [who ...]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

CFG = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else 'cand'
WHOS = sys.argv[3:] if len(sys.argv) > 3 else ['siwoo', 'harin']
PORT = 9528
OUT = '/workspace/work/scratch83/tune'
os.makedirs(OUT, exist_ok=True)
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=t83' % PORT
cfg = json.load(open(CFG, encoding='utf-8'))

PATCH_JS = r"""(cfg) => {
  const b = window.__SR.body();
  window.__SR83 = cfg;
  b.__cfg = null;
  b._lobbyPose = function (dt, female, t) {
    const o = {};
    for (const k in this.__cfg.idle) o[k] = this.__cfg.idle[k];
    if (this.lobbyA) {
      const e = this.lobbyA; e.t += dt;
      const k = Math.min(1, e.t / e.dur);
      const inK = Math.min(1, k / 0.14);
      const outK = k > 0.80 ? Math.min(1, (k - 0.80) / 0.20) : 0;
      const w = Math.max(0, inK - outK);
      const R = this._lobbyAct(e, k, w);
      if (R) for (const key in o) if (R[key] != null) o[key] = o[key] * (1 - w) + R[key] * w;
      if (k >= 1) this.lobbyA = null;
    }
    const hideRk = !!(this.lobbyA && (this.__cfg.hide || ['wink_heart', 'wave_both']).indexOf(this.lobbyA.id) >= 0);
    if (hideRk && !this._lobbyRkHidden) { this._lobbyRkHidden = true; if (this.racketGroup) this.racketGroup.visible = false; }
    else if (!hideRk && this._lobbyRkHidden) { this._lobbyRkHidden = false; if (this.racketGroup) this.racketGroup.visible = true; }
    this.racketHidden = !!this._lobbyRkHidden;
    return o;
  };
  b._lobbyAct = function (e, k, w) {
    const r = this.__cfg.react[e.id];
    if (!r) return null;
    const o = Object.assign({}, r.base);
    if (r.osc) {
      const s = Math.sin(e.t * r.osc.f);
      for (const kk in r.osc.amp) o[kk] = (o[kk] || 0) + r.osc.amp[kk] * s;
      if (r.osc.jump) o.body = (o.body || 0) + r.osc.jump * Math.abs(Math.sin(k * Math.PI * r.osc.cycles));
    }
    return o;
  };
  return true;
}"""

MEAS_JS = r"""() => {
  const S = window.__SR; const b = S.body(); const V = S.vrm();
  if (!V) return null;
  const cl = (v) => { const p = v.clone(); b.root.worldToLocal(p); return p.toArray().map(x => +x.toFixed(3)); };
  const W = (bn) => { const v = bn.position.clone(); bn.getWorldPosition(v); return cl(v); };
  const st = V.state();
  return { rh: W(V.bones.rightHand), lh: W(V.bones.leftHand), rEl: W(V.bones.rightLowerArm), lEl: W(V.bones.leftLowerArm),
    head: W(V.bones.head), racketHead: cl(V.racketHead.getWorldPosition(V.racketHead.position.clone())),
    racketVisible: st.racketVisible, hidden: !!b.racketHidden, bodyY: +b.body.position.y.toFixed(3) };
}"""

REACT_JS = r"""(rid) => {
  const S = window.__SR; const ath = S.body();
  ath.lobbyTap(rid);
  const dur = ath.lobbyA.dur; const steps = Math.max(1, Math.round((dur * 0.45) / (1/60)));
  for (let i = 0; i < steps; i++) S.tick(1/60);
  S.render();
  return +ath.lobbyA.t.toFixed(2);
}"""

def lobby(pg, who):
    pg.evaluate("([w]) => { window.__SR.body().__cfg = window.__SR83[w]; const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); S.render(); }", [who])
    pg.wait_for_timeout(80)

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    try: pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception: pass
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pg.evaluate("() => { window.requestAnimationFrame = () => 0; }")
    pg.wait_for_timeout(400)
    pg.evaluate(PATCH_JS, cfg)
    out = {}
    for who in WHOS:
        if pg.evaluate("() => window.__SR.avatar()") != who:
            pg.evaluate("([w]) => { const S = window.__SR; S.ui.showPane('bag'); S.setAvatar(w, { toast: false }); }", [who])
            pg.wait_for_function("([w]) => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === w", arg=[who], timeout=45000)
        lobby(pg, who)
        pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT, '%s_%s_idle.png' % (TAG, who)))
        out[who] = {'idle': pg.evaluate(MEAS_JS)}
        for rid in cfg['react_' + who]:
            lobby(pg, who)
            pg.wait_for_timeout(80)
            t = pg.evaluate(REACT_JS, rid)
            pg.screenshot(path=os.path.join(OUT, '%s_%s_%s.png' % (TAG, who, rid)))
            m = pg.evaluate(MEAS_JS) or {}
            m['t'] = t
            out[who][rid] = m
    print(json.dumps(out, ensure_ascii=False))
    print('ERRORS', errs[:5])
    ctx.close(); br.close()
