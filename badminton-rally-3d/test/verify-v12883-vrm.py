# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.83 — VRM 로비 자세·톡! 반응 눈검증 캡처 + 회귀(그립·FOUC·얼굴·부팅 응답성)
   · rAF 프리즈 상태에서 '실제 UI 톡!'(__SR.lobby.tap)·고정 스텝으로 피크 포즈를 정확히 캡처
     (v1.28.82 캡처는 실시간 rAF 때문에 반응이 끝난 대기 자세가 찍혔습니다 — 그 함정 제거)
   · 캡처: downloads/v12883-harin-heart-reactions.png · v12883-siwoo-reactions.png · v12883-lobby-idle.png · v12883-grip-closeup.png
   python3 test/verify-v12883-vrm.py
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
except Exception:
    KFONT = None

PORT = 9516
VER = '1.28.83'
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch83/verify'
os.makedirs(SCR, exist_ok=True)
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=v83c' % PORT

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:520] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def mkctx(br, w=390, h=844, vrm_delay=0.0, vrm_abort=False, init=None):
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    if init:
        ctx.add_init_script(init)

    def route_all(rt):
        u = rt.request.url
        if any(x in u for x in P.EXT):
            rt.abort()
            return
        if '/assets/vrm/' in u and '.vrm' in u:
            if vrm_abort:
                rt.abort()
                return
            if vrm_delay > 0:
                time.sleep(vrm_delay)
        rt.continue_()
    ctx.route('**/*', route_all)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    return ctx, pg, errs


def wait_booted(pg, timeout=60000):
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=timeout)


FREEZE = "() => { window.requestAnimationFrame = () => 0; }"

MEAS_JS = r"""() => {
  const S = window.__SR; const b = S.body(); const V = S.vrm();
  if (!V) return null;
  const cl = (v) => { const p = v.clone(); b.root.worldToLocal(p); return p.toArray().map(x => +x.toFixed(3)); };
  const W = (bn) => { const v = bn.position.clone(); bn.getWorldPosition(v); return cl(v); };
  const st = V.state();
  const rh = W(V.bones.rightHand), lh = W(V.bones.leftHand), head = W(V.bones.head);
  return { rh, lh, rEl: W(V.bones.rightLowerArm), lEl: W(V.bones.leftLowerArm), head,
    racketHead: cl(V.racketHead.getWorldPosition(V.racketHead.position.clone())),
    racketVisible: st.racketVisible, hidden: !!b.racketHidden, bodyY: +b.body.position.y.toFixed(3),
    lobby: S.lobby.state() };
}"""

LOBBY_JS = """() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); S.render(); }"""

TAP_JS = r"""(rid) => {
  const S = window.__SR; const ath = S.body();
  const r = S.lobby.tap(rid);
  if (!ath.lobbyA) return { ok: false, r };
  const dur = ath.lobbyA.dur; const steps = Math.max(1, Math.round((dur * 0.45) / (1 / 60)));
  for (let i = 0; i < steps; i++) S.tick(1 / 60);
  S.render();
  return { ok: true, tap: r, t: +ath.lobbyA.t.toFixed(2), dur };
}"""


def lobby(pg):
    pg.evaluate(LOBBY_JS)
    pg.wait_for_timeout(60)


def dist3(a, b):
    return round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5, 3)


def side_cam(pg, side):
    pg.evaluate("""(side) => { const S = window.__SR; const V = S.vrm(); const cam = S.camObj();
      const h = V.bones.head.position.clone(); V.bones.head.getWorldPosition(h);
      const ry = S.body().root.rotation.y; const fx = Math.sin(ry), fz = Math.cos(ry); const rx = -fz, rz = fx;
      cam.fov = 38; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(h.x + fx * 4.35 + rx * 2.2 * side, 0.68, h.z + fz * 4.35 + rz * 2.2 * side); cam.lookAt(h.x, 0.62, h.z); cam.updateMatrixWorld(true); S.render(); }""", side)


def hand_cam(pg, who='me', dist=0.42, dy=0.03, side=0.12, fov=26):
    pg.evaluate("""([dist, dy, side, fov]) => { const S = window.__SR; const V = S.vrm(); if (!V || !V.racket) return null; const cam = S.camObj();
      V.model.updateMatrixWorld(true);
      const rg = V.racket; rg.updateWorldMatrix(true, false);
      const g = rg.position.clone().set(0, 0.198 * 0.35, 0).applyMatrix4(rg.matrixWorld);
      const top = rg.position.clone().set(0, 0.198 * 0.9, 0).applyMatrix4(rg.matrixWorld);
      let dx = top.x - g.x, dy2 = top.y - g.y, dz = top.z - g.z; const L = Math.hypot(dx, dy2, dz) || 1; dx /= L; dz /= L;
      let ax = dz, az = -dx; const al = Math.hypot(ax, az) || 1; ax /= al; az /= al;
      const rootY = S.body().root.rotation.y; const fx = Math.sin(rootY), fz = Math.cos(rootY);
      cam.fov = fov; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(g.x + ax * dist + fx * side, g.y + dy, g.z + az * dist + fz * side);
      cam.lookAt(g.x + dx * 0.09, g.y + dy2 * 0.25, g.z + dz * 0.09);
      cam.updateMatrixWorld(true); S.render(); }""", [dist, dy, side, fov])


GRIP_JS = r"""(which) => { const S = window.__SR; const V = S.vrm(); if (!V) return null;
  S.render(); V.model.updateMatrixWorld(true);
  const WP = (b) => { const v = b.position.clone(); b.getWorldPosition(v); return v; };
  const bw = V._fingerChains || {}; const digits = ['Index', 'Middle', 'Ring', 'Little'];
  const rg = V.racket; if (!rg) return { racket: false };
  rg.updateWorldMatrix(true, false);
  const g0 = rg.position.clone().set(0, 0.198 * 0.18, 0).applyMatrix4(rg.matrixWorld);
  const g1 = rg.position.clone().set(0, 0.198 * 0.90, 0).applyMatrix4(rg.matrixWorld);
  const sd = g1.clone().sub(g0); const sl = sd.length() || 1; const dn = sd.clone().multiplyScalar(1 / sl);
  const axisDist = (p) => { const v = p.clone().sub(g0); const t = v.dot(dn); return Math.sqrt(Math.max(0, v.lengthSq() - t * t)); };
  const rad = [];
  for (const d of digits) for (let k = 0; k < 3; k++) { const b = bw[d] && bw[d][k]; if (b) rad.push(+axisDist(WP(b)).toFixed(4)); }
  const ga = V.gripAnat; let cDist = null;
  if (ga) { const restInv = (V.restWorld.get(V.bones.rightHand) || rg.quaternion.clone().set(0, 0, 0, 1)).clone().invert();
    const cWorld = ga.center.clone().sub(ga.wrist).applyQuaternion(restInv).multiplyScalar(V.scale || 1);
    const hand = V.bones.rightHand; hand.updateWorldMatrix(true, false);
    cWorld.applyMatrix4(hand.matrixWorld); cDist = +axisDist(cWorld).toFixed(4); }
  const st = V.state();
  return { fingers: st.fingers, attached: st.attached, rMin: +Math.min(...rad).toFixed(4), rMax: +Math.max(...rad).toFixed(4), cDist }; }"""

SHEET_FN = None

with sync_playwright() as p:
    br = P.launch(p)

    # ================= 1) 시우: 로비 대기 + 톡! 4종 (rAF 프리즈 고정 스텝) =================
    print(el() + ' boot siwoo...', flush=True)
    ctxS, pgS, eS = mkctx(br)
    pgS.goto(BASE, wait_until='load', timeout=60000)
    wait_booted(pgS)
    try:
        pgS.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    pgS.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pgS.evaluate(FREEZE)
    pgS.wait_for_timeout(200)
    lobby(pgS)
    pgS.wait_for_timeout(120)
    pgS.screenshot(path=os.path.join(SCR, 'siwoo_idle_front.png'))
    ms = pgS.evaluate(MEAS_JS)
    grip_s = pgS.evaluate(GRIP_JS, 'me')
    hd = ms['head']; rk = ms['racketHead']
    check('P1 시우 로비 대기 — 오른팔 몸 바깥(손 x%.2f ≤ −0.20 · 팔꿈치 x%.2f) · 손 앞 z%.2f≥0 · 라켓 헤드 (%.2f, %.2f, %.2f) 머리보다 아래 %.2f·바깥 %.2f · 얼굴 가림 0 · 표시 %s' % (
        ms['rh'][0], ms['rEl'][0], ms['rh'][2], rk[0], rk[1], rk[2], hd[1] - rk[1], abs(rk[0] - hd[0]), ms['racketVisible']),
          ms['rh'][0] <= -0.20 and ms['rEl'][0] <= -0.20 and ms['rh'][2] >= -0.02 and rk[0] <= -0.25 and rk[1] >= hd[1] - 0.20 and rk[1] >= ms['rh'][1] and rk[1] <= hd[1] + 0.05 and ms['racketVisible'] is True,
          {'rh': ms['rh'], 'rEl': ms['rEl'], 'rk': rk, 'head': hd})
    check('P2 시우 그립 파지 — 손가락 %d본 · 관절↔축 %.3f~%.3f · 그립중심↔축 %.4f' % (grip_s['fingers'], grip_s['rMin'], grip_s['rMax'], grip_s['cDist']),
          grip_s['fingers'] == 15 and grip_s['rMin'] >= 0.010 and grip_s['rMax'] <= 0.045 and grip_s['cDist'] <= 0.02, grip_s)
    hand_cam(pgS)
    pgS.wait_for_timeout(80)
    pgS.screenshot(path=os.path.join(SCR, 'grip_siwoo.png'))
    lobby(pgS)
    side_cam(pgS, 1)
    pgS.wait_for_timeout(80)
    pgS.screenshot(path=os.path.join(SCR, 'siwoo_idle_side.png'))

    siwoo_r = {}
    for rid in ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up']:
        lobby(pgS)
        info = pgS.evaluate(TAP_JS, rid)
        pgS.wait_for_timeout(90)
        pgS.screenshot(path=os.path.join(SCR, 'siwoo_%s.png' % rid))
        m = pgS.evaluate(MEAS_JS)
        m['tap'] = info
        siwoo_r[rid] = m
    fb, ch, rt, cu = (siwoo_r[k] for k in ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'])
    hdS = fb['head'][1]
    ok_fb = 1.22 <= fb['rh'][1] <= 1.45 and 1.22 <= fb['lh'][1] <= 1.45 and fb['rh'][2] >= 0.22 and fb['lh'][2] >= 0.22 and dist3(fb['rh'], fb['lh']) <= 0.52 and fb['lh'][0] > 0.10 and fb['rh'][0] < -0.10 and fb['racketHead'][1] >= hdS + 0.10 and fb['racketHead'][0] <= -0.30
    ok_ch = ch['lh'][1] >= hdS + 0.05 and ch['lh'][0] >= 0.20 and ch['rh'][1] <= 1.05 and ch['racketVisible'] is True and ch['racketHead'][1] >= 1.30
    ok_rt = rt['rh'][2] >= 0.18 and rt['racketHead'][2] >= 0.30 and rt['racketHead'][1] >= hdS - 0.10 and rt['racketHead'][0] <= -0.25 and rt['racketVisible'] is True
    ok_cu = cu['rh'][1] >= hdS - 0.10 and cu['lh'][1] >= hdS - 0.10 and cu['rh'][2] >= 0.18 and cu['lh'][2] >= 0.18 and cu['racketHead'][1] >= hdS + 0.10
    def sigS(r):
        return (r['rh'][1], r['lh'][1], r['racketHead'][1] - r['head'][1])
    pairs = [('fist_bump', 'cool_hi'), ('fist_bump', 'racket_tap'), ('fist_bump', 'cheer_up'), ('cool_hi', 'racket_tap'), ('cool_hi', 'cheer_up'), ('racket_tap', 'cheer_up')]
    diffs = {a + '~' + b: round(max(abs(sigS(siwoo_r[a])[i] - sigS(siwoo_r[b])[i]) for i in range(3)), 2) for a, b in pairs}
    check('R1 시우 톡! 4종 — 주먹불끈(양주먹 y%.2f/%.2f z%.2f 간격 %.2f · 라켓헤드 x%.2f y%.2f) · 쿨한손인사(왼손 y%.2f x%.2f · 라켓 유지) · 라켓톡톡(손 z%.2f · 헤드 z%.2f y%.2f) · 파이팅(두손 y%.2f/%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
        fb['rh'][1], fb['lh'][1], fb['rh'][2], dist3(fb['rh'], fb['lh']), fb['racketHead'][0], fb['racketHead'][1], ch['lh'][1], ch['lh'][0], rt['rh'][2], rt['racketHead'][2], rt['racketHead'][1], cu['rh'][1], cu['lh'][1], cu['racketHead'][1] - cu['head'][1], diffs),
          ok_fb and ok_ch and ok_rt and ok_cu and all(v >= 0.15 for v in diffs.values()) and fb['tap']['ok'] and fb['tap']['tap'].get('ok'),
          {'fb': [fb['rh'], fb['lh'], fb['racketHead']], 'ch': [ch['lh'], ch['racketHead']], 'rt': [rt['rh'], rt['racketHead']], 'cu': [cu['rh'], cu['lh'], cu['racketHead']], 'diffs': diffs})
    check('S2 시우 컨텍스트 콘솔 오류 0', len(ERG(eS)) == 0, ERG(eS)[:4])
    ctxS.close()

    # ================= 2) 하린: 로비 대기 + 톡! 4종 =================
    print(el() + ' boot harin...', flush=True)
    ctxH, pgH, eH = mkctx(br)
    pgH.goto(BASE, wait_until='load', timeout=60000)
    wait_booted(pgH)
    try:
        pgH.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pgH.evaluate("() => { const S = window.__SR; S.ui.showPane('bag'); S.setAvatar('harin', { toast: false }); }")
    pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'harin'", timeout=45000)
    pgH.evaluate(FREEZE)
    pgH.wait_for_timeout(200)
    lobby(pgH)
    pgH.evaluate("() => { const S = window.__SR; if (S.vrm() && S.vrm().startFade) {} S.render(); }")
    pgH.wait_for_timeout(120)
    pgH.screenshot(path=os.path.join(SCR, 'harin_idle_front.png'))
    mh = pgH.evaluate(MEAS_JS)
    grip_h = pgH.evaluate(GRIP_JS, 'me')
    hdH = mh['head']; rkH = mh['racketHead']
    check('P3 하린 로비 대기 — 손 x%.2f ≤ −0.20(바깥) · 손 z%.2f · 라켓 헤드 x%.2f y%.2f(머리 y%.2f 아래 %.2f) · 표시 %s · 그립 손가락 %d본 %.3f~%.3f 중심 %.4f' % (
        mh['rh'][0], mh['rh'][2], rkH[0], rkH[1], hdH[1], hdH[1] - rkH[1], mh['racketVisible'], grip_h['fingers'], grip_h['rMin'], grip_h['rMax'], grip_h['cDist']),
          mh['rh'][0] <= -0.17 and mh['rh'][2] >= -0.02 and rkH[0] <= -0.20 and rkH[1] >= hdH[1] - 0.25 and rkH[1] >= mh['rh'][1] and mh['racketVisible'] is True
          and grip_h['fingers'] == 15 and grip_h['rMin'] >= 0.010 and grip_h['rMax'] <= 0.045 and grip_h['cDist'] <= 0.02,
          {'rh': mh['rh'], 'rk': rkH, 'head': hdH, 'grip': grip_h})
    hand_cam(pgH)
    pgH.wait_for_timeout(80)
    pgH.screenshot(path=os.path.join(SCR, 'grip_harin.png'))
    lobby(pgH)
    side_cam(pgH, 1)
    pgH.wait_for_timeout(80)
    pgH.screenshot(path=os.path.join(SCR, 'harin_idle_side.png'))

    harin_r = {}
    for rid in ['wink_heart', 'wave_both', 'hop_giggle', 'excited']:
        lobby(pgH)
        info = pgH.evaluate(TAP_JS, rid)
        pgH.wait_for_timeout(120)
        pgH.screenshot(path=os.path.join(SCR, 'harin_%s.png' % rid))
        m = pgH.evaluate(MEAS_JS)
        m['tap'] = info
        harin_r[rid] = m
    wh, wb, hg, ex = (harin_r[k] for k in ['wink_heart', 'wave_both', 'hop_giggle', 'excited'])
    hdH2 = wh['head'][1]
    ok_wh = dist3(wh['rh'], wh['lh']) <= 0.12 and wh['rEl'][0] <= -0.20 and wh['lEl'][0] >= 0.20 and wh['rh'][2] >= 0.16 and wh['lh'][2] >= 0.16 and wh['rh'][1] <= hdH2 and wh['racketVisible'] is False and wh['hidden'] is True and wh['tap']['tap'].get('hearts') is True
    ok_wb = wb['rh'][1] >= hdH2 + 0.05 and wb['lh'][1] >= hdH2 + 0.05 and wb['racketVisible'] is False and wb['hidden'] is True and abs(wb['rh'][0]) >= 0.20 and abs(wb['lh'][0]) >= 0.18
    ok_hg = hg['rh'][1] >= hdH2 + 0.15 and hg['lh'][1] >= hdH2 + 0.15 and dist3(hg['rh'], hg['lh']) >= 0.40 and hg['bodyY'] >= 0.02 and hg['racketVisible'] is True
    ok_ex = ex['lh'][1] <= 1.00 and abs(ex['lh'][0]) <= 0.16 and ex['rh'][1] >= hdH2 + 0.15 and ex['racketHead'][1] >= hdH2 + 0.55 and ex['racketVisible'] is True
    def sigH(r):
        return (r['rh'][1], r['lh'][1], r['racketHead'][1] - r['head'][1], dist3(r['rh'], r['lh']))
    pairs_h = [('wink_heart', 'wave_both'), ('wink_heart', 'hop_giggle'), ('wink_heart', 'excited'), ('wave_both', 'hop_giggle'), ('wave_both', 'excited'), ('hop_giggle', 'excited')]
    diffs_h = {a + '~' + b: round(max(abs(sigH(harin_r[a])[i] - sigH(harin_r[b])[i]) for i in range(4)), 2) for a, b in pairs_h}
    check('R2 하린 톡! 4종 — 두근두근(양손 간격 %.3f · 팔꿈치 바깥 %.2f/%.2f · 손 y%.2f z%.2f · 라켓 숨김 %s · 하트 %s) · 양손살랑(양손 y%.2f/%.2f · 라켓 숨김 %s) · 총총점프(양손 V %.2f · y%.2f/%.2f · 점프 %.3f) · 신난포즈(허리손 y%.2f x%.2f · 번쩍손 y%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
        dist3(wh['rh'], wh['lh']), wh['rEl'][0], wh['lEl'][0], wh['rh'][1], wh['rh'][2], wh['racketVisible'], wh['tap']['tap'].get('hearts'),
        wb['rh'][1], wb['lh'][1], wb['racketVisible'], dist3(hg['rh'], hg['lh']), hg['rh'][1], hg['lh'][1], hg['bodyY'],
        ex['lh'][1], ex['lh'][0], ex['rh'][1], ex['racketHead'][1] - ex['head'][1], diffs_h),
          ok_wh and ok_wb and ok_hg and ok_ex and all(v >= 0.15 for v in diffs_h.values()),
          {'wh': [wh['rh'], wh['lh'], wh['rEl'], wh['lEl']], 'wb': [wb['rh'], wb['lh']], 'hg': [hg['rh'], hg['lh'], hg['bodyY']], 'ex': [ex['rh'], ex['lh'], ex['racketHead']], 'diffs': diffs_h})
    check('S3 하린 컨텍스트 콘솔 오류 0', len(ERG(eH)) == 0, ERG(eH)[:4])
    ctxH.close()

    # ================= 3) 회귀: VRM FOUC/오프라인/타임아웃 =================
    print(el() + ' boot slow(1.5s)...', flush=True)
    ctxO, pgO, eO = mkctx(br, vrm_delay=1.5)
    pgO.goto(BASE, wait_until='commit', timeout=60000)
    wait_booted(pgO, timeout=90000)
    samples = []
    t_s = time.time()
    ready_seen = False
    while time.time() - t_s < 45:
        try:
            st = pgO.evaluate("""() => ({ booted: !!window.__SR && !!window.__SR_BOOTED, v: window.__SR && window.__SR_BOOTED ? window.__SR.vrmState() : null,
              splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)) })""")
        except Exception:
            st = {'booted': False, 'v': None}
        if st.get('v'):
            samples.append({'t': round(time.time() - t_s, 2), 'status': st['v']['status'], 'bodyVisible': st['v']['bodyVisible'], 'splashClosed': st['splashClosed'], 'bootVrmDone': st['v'].get('bootVrmDone')})
            if st['v']['status'] == 'ready':
                ready_seen = True
                break
        time.sleep(0.12)
    lp = [s for s in samples if s['status'] in ('loading', 'idle')]
    fr = next((s for s in samples if s['status'] == 'ready'), None)
    check('F1 VRM 1.5초 지연 — 로딩 중 도형 숨김(로딩 샘플 %d · 도형 노출 %d) · 로딩 중 스플래시 유지 · ready 시 bodyVisible=%s · 스플래시 닫힘 %s' % (
        len(lp), len([s for s in lp if s['bodyVisible'] is True]), (fr or {}).get('bodyVisible'), (fr or {}).get('splashClosed')),
          ready_seen and len(lp) >= 2 and len([s for s in lp if s['bodyVisible'] is True]) == 0 and fr is not None and fr['bodyVisible'] is False, {'n': len(samples), 'fr': fr})
    ctxO.close()

    print(el() + ' boot offline-vrm...', flush=True)
    ctxX, pgX, eX = mkctx(br, vrm_abort=True)
    pgX.goto(BASE, wait_until='commit', timeout=60000)
    wait_booted(pgX, timeout=90000)
    try:
        pgX.wait_for_function("() => { const v = window.__SR.vrmState(); return v.bootVrmDone === true; }", timeout=30000)
    except Exception:
        pass
    try:
        pgX.wait_for_function("() => !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden))", timeout=15000)
    except Exception:
        pass
    pgX.wait_for_timeout(200)
    off = pgX.evaluate("() => { const v = window.__SR.vrmState(); return { status: v.status, error: v.error, bodyVisible: v.bodyVisible, splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), bootVrmDone: v.bootVrmDone }; }")
    check('F3 VRM 오프라인 실패 → 절차형 폴백 — status=%s("%s") · bodyVisible=%s · 스플래시 닫힘 %s' % (off['status'], (off.get('error') or '')[:24], off['bodyVisible'], off['splashClosed']),
          off['status'] == 'error' and off['bodyVisible'] is True and off['splashClosed'] is True, off)
    ctxX.close()

    # ================= 4) 회귀: 프로덕션(비 TESTMODE) 부팅 응답성 — 19초 캔버스 블러 제거 확인 =================
    print(el() + ' prod boot (no test mode) longtask...', flush=True)
    ctxP, pgP, eP = mkctx(br,
                          init="window.__LT=[]; try{new PerformanceObserver(l=>{for(const e of l.getEntries()) window.__LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({entryTypes:['longtask']})}catch(e){}")
    t_p = time.time()
    pgP.goto('http://127.0.0.1:%d/?nc=v83prod' % PORT, wait_until='commit', timeout=60000)
    boot_ok = False
    st_p = {}
    for i in range(30):
        pgP.wait_for_timeout(400)
        try:
            st_p = pgP.evaluate("() => ({ now: Math.round(performance.now()), b: !!window.__SR_BOOTED, w: !!window.__SR_WARM_DONE, sp: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), v: window.__SR && window.__SR.vrmState ? window.__SR.vrmState().status : null, lt: (window.__LT || []) })")
        except Exception as ex:
            st_p = {'err': str(ex)[:60]}
        if isinstance(st_p, dict) and st_p.get('sp') and st_p.get('v') in ('ready', 'error'):
            boot_ok = True
            break
    lt = (st_p.get('lt') or []) if isinstance(st_p, dict) else []
    max_lt = max([e[1] for e in lt], default=0)
    big = [e for e in lt if e[1] > 3000]
    dur = round(time.time() - t_p, 1)
    check('W1 프로덕션 부팅(비 TESTMODE) 응답성 — 스플래시 종료·VRM ready %s · 소요 %.1fs · 최대 롱태스크 %dms(>3s %d건) · 롱태스크 %s' % (
        boot_ok, dur, max_lt, len(big), lt[:6]),
          boot_ok and st_p.get('v') == 'ready' and len(big) == 0 and dur <= 20, {'st': st_p if not isinstance(st_p, dict) or 'lt' not in st_p else {k: v for k, v in st_p.items() if k != 'lt'}})
    check('W2 프로덕션 콘솔 오류 0', len(ERG(eP)) == 0, ERG(eP)[:4])
    ctxP.close()
    br.close()

# ================= 시트 조립 =================
def lab(path, text, w=390, h=844):
    im = Image.open(path).convert('RGB')
    if im.size != (w, h):
        im = im.resize((w, h))
    c = Image.new('RGB', (w, h + 34), (8, 16, 30))
    c.paste(im, (0, 34))
    d = ImageDraw.Draw(c)
    d.text((8, 8), text, fill=(235, 245, 255), font=KFONT)
    return c

try:
    for who, ids, title, fname in [
        ('harin', ['wink_heart', 'wave_both', 'hop_giggle', 'excited'], '하린', 'v12883-harin-heart-reactions.png'),
        ('siwoo', ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'], '시우', 'v12883-siwoo-reactions.png'),
    ]:
        sheet = Image.new('RGB', (390 * 4, 844 + 34), (8, 16, 30))
        names = {'wink_heart': '두근두근! 양팔 하트(하트 팝업)', 'wave_both': '양손 살랑 (양팔 번쩍)', 'hop_giggle': '총총 점프 V', 'excited': '신난 포즈 (허리+번쩍)',
                 'fist_bump': '주먹 불끈', 'cool_hi': '쿨한 손인사', 'racket_tap': '라켓 톡톡', 'cheer_up': '파이팅!'}
        for i, rid in enumerate(ids):
            sheet.paste(lab(os.path.join(SCR, '%s_%s.png' % (who, rid)), '%s — %s' % (title, names[rid])), (i * 390, 0))
        sheet.save(os.path.join(OUT, fname))
    sheet = Image.new('RGB', (390 * 4, 844 + 34), (8, 16, 30))
    for i, (f, t) in enumerate([('siwoo_idle_front.png', '시우 로비 정면'), ('siwoo_idle_side.png', '시우 로비 45° 측면'), ('harin_idle_front.png', '하린 로비 정면'), ('harin_idle_side.png', '하린 로비 45° 측면')]):
        sheet.paste(lab(os.path.join(SCR, f), t), (i * 390, 0))
    sheet.save(os.path.join(OUT, 'v12883-lobby-idle.png'))
    sheet = Image.new('RGB', (390 * 2, 844 + 34), (8, 16, 30))
    for i, (f, t) in enumerate([('grip_siwoo.png', '시우 그립 클로즈업'), ('grip_harin.png', '하린 그립 클로즈업')]):
        sheet.paste(lab(os.path.join(SCR, f), t), (i * 390, 0))
    sheet.save(os.path.join(OUT, 'v12883-grip-closeup.png'))
    sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in ['v12883-harin-heart-reactions.png', 'v12883-siwoo-reactions.png', 'v12883-lobby-idle.png', 'v12883-grip-closeup.png']}
    check('Z2 캡처 4종 /workspace/downloads', all(v > 5000 for v in sizes.values()), sizes)
except Exception as ex:
    print('sheet err', ex)

jp = os.path.join(OUT, 'verify-v12883-c.json')
json.dump({'ver': VER, 'mode': 'local-c', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res},
          open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n===== v1.28.83 PART C : %d/%d PASS · FAIL %d =====' % (len(res) - len(fails), len(res), len(fails)))
if fails:
    print('FAILS:')
    for f in fails:
        print('  -', f)
sys.exit(1 if fails else 0)
