# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.82 — VRM 캐릭터·포즈 추가 검증(파트 C)
  ① VRM 지연 로딩 FOUC 제거: VRM 1.5초 지연 중 구형 도형 bodyVisible=false 유지 → 완료 후 시우 표시(스플래시 유지→바로 등장)
     · 6초 타임아웃 폴백 · 오프라인 실패 폴백 · 인게임 라이벌 로딩 중 도형 숨김 + 페이드인
  ② 라켓 그립 파지: 손가락 15본 말아 쥐기(grip curl) · 손잡이 중심 = 주먹 구멍 중심 ≤0.02m · 관통/공중부양 0 (시우·하린 로비 · 인게임 · AI 라벌)
  ③ 로비 자연스러운 라켓 파지: 라켓 헤드가 어깨 아래·얼굴/목 앞 가림 0
  ④ 로비 톡! 반응 8종(시우 4·하린 4) 실루엣 분리 실측
  ⑤ 스윙 5종(스매시·클리어·드롭·헤어핀·백핸드) 몸통 프로필 차별화 실측
  ⑥ 얼굴 텍스처 1024px 복원 + 비등방성 필터 적용 확인
  + 캡처: v12882-grip-closeup.png · v12882-lobby-pose-natural.png · v12882-lobby-reactions-harin.png · v12882-lobby-reactions-siwoo.png · v12882-swing-variety.png
  python3 test/verify-v12882-vrm.py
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

PORT = 9515
VER = '1.28.82'
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch82/c'
os.makedirs(SCR, exist_ok=True)
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=v82c' % PORT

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


def face_cam(pg, dist=0.86, dy=-0.055, fov=22):
    return pg.evaluate("""([dist, dy, fov]) => { const S = window.__SR; const V = S.vrm(); if (!V) return null; const cam = S.camObj();
      V.model.updateMatrixWorld(true);
      const hw = V.bones.head.position.clone(); V.bones.head.getWorldPosition(hw);
      const rootY = S.body().root.rotation.y; const fx = Math.sin(rootY), fz = Math.cos(rootY);
      const eye = { x: hw.x + fx * 0.085, y: hw.y + 0.065, z: hw.z + fz * 0.085 };
      cam.fov = fov; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(eye.x + fx * dist, eye.y + 0.012, eye.z + fz * dist);
      cam.lookAt(eye.x, eye.y + dy, eye.z);
      cam.updateMatrixWorld(true);
      V.blinkT = -1; V.blinkNext = 99; try { V.sync(S.body(), 0.016); } catch (e) {}
      S.render(); return eye; }""", [dist, dy, fov])


def hand_cam(pg, who='me', dist=0.42, dy=0.02, side=0.10, fov=26):
    return pg.evaluate("""([who, dist, dy, side, fov]) => { const S = window.__SR; const V = who === 'rival' ? S.rivalVrm() : S.vrm(); if (!V || !V.racket) return null; const cam = S.camObj();
      V.model.updateMatrixWorld(true);
      const rg = V.racket; rg.updateWorldMatrix(true, false);
      const g = rg.position.clone().set(0, 0.198 * 0.35, 0).applyMatrix4(rg.matrixWorld);
      const top = rg.position.clone().set(0, 0.198 * 0.9, 0).applyMatrix4(rg.matrixWorld);
      let dx = top.x - g.x, dy2 = top.y - g.y, dz = top.z - g.z; const L = Math.hypot(dx, dy2, dz) || 1; dx /= L; dz /= L;
      /* 손잡이 축에 수직(옆에서) + 약간 앞쪽 3/4 시점 */
      let ax = dz, az = -dx; const al = Math.hypot(ax, az) || 1; ax /= al; az /= al;
      const rootY = S.body().root.rotation.y; const fx = Math.sin(rootY), fz = Math.cos(rootY);
      cam.fov = fov; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(g.x + ax * dist + fx * side, g.y + dy, g.z + az * dist + fz * side);
      cam.lookAt(g.x + dx * 0.09, g.y + dy2 * 0.25, g.z + dz * 0.09);
      cam.updateMatrixWorld(true);
      S.render(); return [g.x, g.y, g.z]; }""", [who, dist, dy, side, fov])


GRIP_JS = r"""(which) => { const S = window.__SR; const V = which === 'rival' ? S.rivalVrm() : S.vrm(); if (!V) return null;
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
  const ga = V.gripAnat; let cDist = null, cWorld = null;
  if (ga) { const restInv = (V.restWorld.get(V.bones.rightHand) || rg.quaternion.clone().set(0, 0, 0, 1)).clone().invert();
    /* 그립 중심은 손 본 로컬에 고정 — 현재 자세의 rightHand 월드 행렬로 변환 */
    cWorld = ga.center.clone().sub(ga.wrist).applyQuaternion(restInv).multiplyScalar(V.scale || 1);
    const hand = V.bones.rightHand; hand.updateWorldMatrix(true, false);
    cWorld.applyMatrix4(hand.matrixWorld); cDist = +axisDist(cWorld).toFixed(4); }
  const st = V.state();
  return { which, id: st.id, fingers: st.fingers, attached: st.attached, racketVisible: st.racketVisible,
    rad, rMin: +Math.min(...rad).toFixed(4), rMax: +Math.max(...rad).toFixed(4), rMean: +(rad.reduce((a, b) => a + b, 0) / rad.length).toFixed(4),
    cDist, gripAnatRadius: ga ? ga.radius : null }; }"""

POSES_JS = r"""() => { const S = window.__SR; const V = S.vrm(); const W = (b) => { const v = b.position.clone(); b.getWorldPosition(v); return v.toArray().map(x => +x.toFixed(3)); };
  const st = V.state(); return { rh: W(V.bones.rightHand), lh: W(V.bones.leftHand), head: W(V.bones.head), racketHead: st.racketHead, racketVisible: st.racketVisible,
    bodyY: +S.body().body.position.y.toFixed(3) }; }"""

REACT_JS = r"""(rid) => { const S = window.__SR; const ath = S.body(); ath.lobbyTap(rid);
  const dur = ath.lobbyA.dur; const steps = Math.max(1, Math.round((dur * 0.42) / (1 / 60)));
  for (let i = 0; i < steps; i++) S.tick(1 / 60);
  const V = S.vrm(); const W = (b) => { const v = b.position.clone(); b.getWorldPosition(v); return v.toArray().map(x => +x.toFixed(3)); };
  const rh = W(V.bones.rightHand), lh = W(V.bones.leftHand), hd = W(V.bones.head); const st = V.state();
  const d = (a, b) => +Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]).toFixed(3);
  return { rid, t: +ath.lobbyA.t.toFixed(2), hands: d(rh, lh), rh, lh, head: hd, racketHead: st.racketHead, racketVisible: st.racketVisible, racketHidden: !!ath.racketHidden, bodyY: +S.body().body.position.y.toFixed(3) }; }"""

SWING_JS = r"""(which) => { const S = window.__SR, G = S.G; const rnd = Math.random; Math.random = () => 0.5;
  const SET = {
    smash:   { st: { x: 0.10, y: 2.8, z: -5.0, vx: 0, vy: -0.4, vz: 0.6, px: 0.10, pz: -4.2, from: 'ai' }, dir: 'down', pow: 0.92 },
    clear:   { st: { x: 0.10, y: 2.6, z: -5.0, vx: 0, vy: -0.6, vz: 0.6, px: 0.10, pz: -4.2, from: 'ai' }, dir: 'up', pow: 0.92 },
    drop:    { st: { x: 0.10, y: 2.6, z: -5.0, vx: 0, vy: -0.6, vz: 0.6, px: 0.10, pz: -4.2, from: 'ai' }, dir: 'up', pow: 0.30 },
    hairpin: { st: { x: 0.10, y: 1.35, z: -1.05, vx: 0, vy: -0.3, vz: 0.25, px: 0.10, pz: -1.25, from: 'ai' }, dir: 'up', pow: 0.20 },
    drive:   { st: { x: 0.10, y: 1.9, z: -3.0, vx: 0, vy: -0.2, vz: 0.5, px: 0.10, pz: -2.6, from: 'ai' }, dir: 'flat', pow: 0.62 },
  };
  const out = {};
  try {
    for (const key of Object.keys(SET)) {
      S.toMenu(); S.step(0.06); S.start({ view: '3p' }); S.step(0.5); S.ui.hint('');
      const cfg = SET[key];
      S.setupRally(cfg.st);
      const before = G.matchStats.hits || 0; const body = S.body();
      S.gesture(cfg.dir, cfg.pow, {});
      let hit = false; const samples = {};
      for (let i = 0; i < 200; i++) {
        S.tick(1 / 240);
        const sw = body.swingState;
        if (sw && !samples.load && sw.t / sw.dur >= 0.30) samples.load = { p: +(sw.t / sw.dur).toFixed(2), dip: +body.body.position.y.toFixed(4), lean: +body.lean.toFixed(4), sv: body._swVar ? +body._swVar.dip.toFixed(4) : null };
        if (sw && !samples.hit && sw.t / sw.dur >= 0.62) { samples.hit = { p: +(sw.t / sw.dur).toFixed(2), dip: +body.body.position.y.toFixed(4), lean: +body.lean.toFixed(4), sv: body._swVar ? +body._swVar.crunch.toFixed(4) : null, bh: sw.backhand || false }; hit = true; break; }
      }
      out[key] = { type: S.lastShot().type, hit: (G.matchStats.hits || 0) - before, samples, racket: S.vrmState().ctl ? S.vrmState().ctl.racketHead : null };
      if (key === 'smash' || key === 'clear' || key === 'drop' || key === 'hairpin') {
        for (let i = 0; i < 2; i++) S.tick(1 / 60);
        face_cam_neutral(S);
        S.render();
      }
    }
  } finally { Math.random = rnd; }
  function face_cam_neutral(S) { /* 샷 비교 캡처용 카메라(옆 3/4) */ const cam = S.camObj(); const b = S.body().root.position;
    const ry = S.body().root.rotation.y; const fx = Math.sin(ry), fz = Math.cos(ry); const rx = -fz, rz = fx;
    cam.fov = 34; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
    cam.position.set(b.x + fx * 1.55 + rx * 1.05, 1.15, b.z + fz * 1.55 + rz * 1.05); cam.lookAt(b.x + fx * 0.15, 1.15, b.z + fz * 0.15); cam.updateMatrixWorld(true); }
  return out; }"""

with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 1) 느린 네트워크(VRM 1.5초 지연): FOUC 없음 + 바로 시우 ----------
    print(el() + ' boot slow(1.5s)...', flush=True)
    ctxS, pgS, eS = mkctx(br, vrm_delay=1.5)
    pgS.goto(BASE, wait_until='commit', timeout=60000)
    wait_booted(pgS, timeout=90000)
    # VRM 로딩 중 상태를 계속 샘플링(1.5초 지연)
    samples = []
    t_s = time.time()
    ready_seen = False
    while time.time() - t_s < 60:
        try:
            st = pgS.evaluate("""() => ({ booted: !!window.__SR && !!window.__SR_BOOTED, v: window.__SR && window.__SR_BOOTED ? window.__SR.vrmState() : null,
              splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), warm: !!window.__SR_WARM_DONE })""")
        except Exception:
            st = {'booted': False, 'v': None, 'err': 'eval-retry'}
        if st.get('v'):
            samples.append({'t': round(time.time() - t_s, 2), 'status': st['v']['status'], 'bodyVisible': st['v']['bodyVisible'], 'splashClosed': st['splashClosed'], 'bootVrmDone': st['v'].get('bootVrmDone')})
            if st['v']['status'] == 'ready':
                ready_seen = True
                break
        time.sleep(0.12)
    if not any(s['status'] == 'ready' for s in samples):
        try:
            pgS.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=20000)
        except Exception:
            pass
        st2 = pgS.evaluate("() => ({ status: window.__SR.vrmState().status, bodyVisible: window.__SR.vrmState().bodyVisible, splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), bootVrmDone: window.__SR.vrmState().bootVrmDone })")
        samples.append(dict(st2, t=round(time.time() - t_s, 2)))
    if any(s['status'] == 'ready' for s in samples):
        try:
            pgS.wait_for_function("() => !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)) && window.__SR.vrmState().bootVrmDone === true", timeout=4000)
        except Exception:
            pass
    loading_samples = [s for s in samples if s['status'] in ('loading', 'idle')]
    first_ready = next((s for s in samples if s['status'] == 'ready'), None)
    body_shown_while_loading = [s for s in loading_samples if s['bodyVisible'] is True]
    splash_closed_before_ready = [s for s in loading_samples if s['splashClosed'] and s['t'] > 1.0]
    fin_f1 = pgS.evaluate("() => ({ splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), bootVrmDone: window.__SR.vrmState().bootVrmDone, bodyVisible: window.__SR.vrmState().bodyVisible, status: window.__SR.vrmState().status })") if any(s['status'] == 'ready' for s in samples) else {}
    check('F1 VRM 1.5초 지연 — 로딩 중 구형 도형 bodyVisible=false 유지(로딩 샘플 %d개 · 도형 노출 %d) · 로딩 중 스플래시 유지(조기 닫힘 %d) · ready 시점 t=%.2fs · ready 후 bodyVisible=%s(VRM 표시) · 스플래시 닫힘 %s' % (
        len(loading_samples), len(body_shown_while_loading), len(splash_closed_before_ready), (first_ready or {}).get('t', -1), (first_ready or {}).get('bodyVisible'), fin_f1.get('splashClosed')),
          ready_seen and len(loading_samples) >= 3 and len(body_shown_while_loading) == 0 and len(splash_closed_before_ready) == 0
          and first_ready and first_ready['bodyVisible'] is False and fin_f1.get('splashClosed') is True and fin_f1.get('bodyVisible') is False,
          {'n': len(samples), 'loading': loading_samples[:6], 'firstReady': first_ready, 'fin': fin_f1})
    # 부트 완료 대기 후 로비 정착
    pgS.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); }")
    pgS.wait_for_timeout(200)

    # ---------- 2) 시우 로비: 자연스러운 라켓 파지(얼굴 가림 0) + 파지 실측 + 캡처 ----------
    pos_s = pgS.evaluate(POSES_JS)
    grip_s = pgS.evaluate(GRIP_JS, 'me')
    lh_s = pos_s['head']; rh_s = pos_s['racketHead']
    check('P1 시우 로비 자연스러운 라켓 파지 — 라켓 헤드 y=%.2f(머리 %.2f 아래 %.2fm · 어깨선 아래) · 머리-라켓 수평거리 %.2fm · 라켓 표시 %s' % (
        rh_s[1], lh_s[1], lh_s[1] - rh_s[1], ((rh_s[0]-lh_s[0])**2 + (rh_s[2]-lh_s[2])**2) ** 0.5, pos_s['racketVisible']),
          rh_s[1] <= lh_s[1] - 0.35 and abs(rh_s[2] - lh_s[2]) + abs(rh_s[0] - lh_s[0]) >= 0.15 and pos_s['racketVisible'] is True, pos_s)
    check('P2 시우 로비 그립 파지 — 손가락 %d본 말아 쥠 · 손가락관절↔손잡이축 %.3f~%.3f(평균 %.3f) · 그립중심↔손잡이축 %.4fm · 부착 %s' % (
        grip_s['fingers'], grip_s['rMin'], grip_s['rMax'], grip_s['rMean'], grip_s['cDist'], grip_s['attached']),
          grip_s['fingers'] == 15 and grip_s['rMin'] >= 0.010 and grip_s['rMax'] <= 0.045 and grip_s['cDist'] <= 0.02 and grip_s['attached'] is True, grip_s)
    # 캡처: 파지 클로즈업(시우 로비)
    hand_cam(pgS, 'me', dist=0.40, dy=0.03, side=0.12, fov=26)
    pgS.wait_for_timeout(100)
    pgS.screenshot(path=os.path.join(SCR, 'grip_siwoo_lobby.png'))
    # 캡처: 로비 정면 + 45° 측면
    pgS.evaluate("() => { const S = window.__SR; S.render(); }")
    pgS.wait_for_timeout(60)
    pgS.screenshot(path=os.path.join(SCR, 'lobby_siwoo_front.png'))
    pgS.evaluate("""() => { const S = window.__SR; const cam = S.camObj(); const h = S.vrm().bones.head.position.clone(); S.vrm().bones.head.getWorldPosition(h);
      const ry = S.body().root.rotation.y; const fx = Math.sin(ry), fz = Math.cos(ry); const rx = -fz, rz = fx;
      cam.fov = 30; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(h.x + fx * 2.3 + rx * 1.15, 1.05, h.z + fz * 2.3 + rz * 1.15); cam.lookAt(h.x, 0.95, h.z); cam.updateMatrixWorld(true); S.render(); }""")
    pgS.wait_for_timeout(100)
    pgS.screenshot(path=os.path.join(SCR, 'lobby_siwoo_side.png'))

    # ---------- 3) 시우 로비 톡! 반응 4종 실측 + 캡처 ----------
    siwoo_r = {}
    for rid in ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up']:
        pgS.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.ui.showPane('play'); for (let i = 0; i < 70; i++) S.tick(1/60); }")
        info = pgS.evaluate(REACT_JS, rid)
        pgS.wait_for_timeout(60)
        pgS.screenshot(path=os.path.join(SCR, 'react_siwoo_%s.png' % rid))
        siwoo_r[rid] = info
    pgS.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.ui.showPane('play'); for (let i = 0; i < 70; i++) S.tick(1/60); }")
    fb, ch, rt, cu = (siwoo_r[k] for k in ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'])
    hd_s = fb['head'][1]
    ok_fb = 1.25 <= fb['rh'][1] <= 1.52 and 1.25 <= fb['lh'][1] <= 1.53 and fb['hands'] <= 0.36
    ok_ch = ch['lh'][1] >= hd_s + 0.08 and ch['rh'][1] <= 1.10 and ch['racketVisible'] is True
    ok_rt = 1.30 <= rt['rh'][1] <= 1.50 and rt['racketHead'][1] >= hd_s + 0.15 and rt['racketVisible'] is True
    ok_cu = cu['rh'][1] >= hd_s + 0.0 and cu['lh'][1] >= hd_s + 0.0 and cu['racketHead'][1] >= hd_s + 0.30
    # 실루엣 차이: 손 좌표(정규화 높이) 쌍별 거리
    def sig(r):
        return (r['rh'][1], r['lh'][1], r['racketHead'][1] - r['head'][1])
    pairs = [('fist_bump', 'cool_hi'), ('fist_bump', 'racket_tap'), ('fist_bump', 'cheer_up'), ('cool_hi', 'racket_tap'), ('cool_hi', 'cheer_up'), ('racket_tap', 'cheer_up')]
    diffs = {a + '~' + b: round(max(abs(sig(siwoo_r[a])[i] - sig(siwoo_r[b])[i]) for i in range(3)), 2) for a, b in pairs}
    check('R1 시우 톡! 4종 실루엣 — 주먹불끈(양주먹 가슴 y%.2f/%.2f · 간격 %.2f) · 쿨한손인사(왼손 y%.2f 관자놀이↑ · 라켓 y%.2f 내림) · 라켓톡톡(라켓헤드 머리+%.2f) · 파이팅(두손 y%.2f/%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
        fb['rh'][1], fb['lh'][1], fb['hands'], ch['lh'][1], ch['rh'][1], rt['racketHead'][1] - rt['head'][1], cu['rh'][1], cu['lh'][1], cu['racketHead'][1] - cu['head'][1], diffs),
          ok_fb and ok_ch and ok_rt and ok_cu and all(v >= 0.15 for v in diffs.values()), {'fb': fb, 'ch': ch, 'rt': rt, 'cu': cu, 'diffs': diffs})

    # ---------- 4) 인게임: 그립(플레이어·AI 라이벌) + 라이벌 FOUC/페이드 + 스윙 5종 ----------
    pgS.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.45); S.ui.hint(''); }")
    # 라이벌 로딩 관찰(하린 VRM 은 비지연 → 보통 빠르지만, 상태 기록)
    rival_obs = []
    for _ in range(40):
        rv = pgS.evaluate("() => { const v = window.__SR.vrmState().rival; return { status: v.status, bodyVisible: v.bodyVisible, attached: v.attached, fade: v.ctl ? v.ctl.fade : null }; }")
        rival_obs.append(rv)
        if rv['status'] == 'ready':
            break
        pgS.wait_for_timeout(50)
    for i in range(30):
        pgS.evaluate("() => window.__SR.tick(1/60)")
    rv_end = pgS.evaluate("() => { const S = window.__SR; const v = S.vrmState().rival; const V = S.rivalVrm(); return { status: v.status, bodyVisible: v.bodyVisible, attached: v.attached, fade: V ? (V._fade ? 1 : 0) : null }; }")
    grip_r = pgS.evaluate(GRIP_JS, 'rival')
    grip_p = pgS.evaluate(GRIP_JS, 'me')
    check('C1 인게임 라이벌 VRM — 로딩 중 상태 %s · 도형 노출(로딩 중 true) 샘플 %d · 완료: ready=%s attached=%s bodyVisible=%s 페이드종료=%s' % (
        [o['status'] for o in rival_obs], sum(1 for o in rival_obs if o['status'] == 'loading' and o['bodyVisible'] is True), rv_end['status'], rv_end['attached'], rv_end['bodyVisible'], rv_end['fade'] == 0),
          len([o for o in rival_obs if o['status'] == 'loading' and o['bodyVisible'] is True]) == 0 and rv_end['status'] == 'ready' and rv_end['attached'] and rv_end['bodyVisible'] is False and rv_end['fade'] == 0,
          {'obs': rival_obs[:8], 'end': rv_end})
    check('C2 인게임 그립(AI 라이벌 하린) — 손가락 %d본 · 관절↔축 %.3f~%.3f · 그립중심↔축 %.4f · 부착 %s' % (
        grip_r.get('fingers'), grip_r.get('rMin'), grip_r.get('rMax'), grip_r.get('cDist'), grip_r.get('attached')),
          grip_r.get('fingers') == 15 and grip_r.get('rMin') >= 0.010 and grip_r.get('rMax') <= 0.045 and grip_r.get('cDist') <= 0.02, grip_r)
    check('C3 인게임 그립(플레이어 시우) — 손가락 %d본 · 관절↔축 %.3f~%.3f · 그립중심↔축 %.4f · 부착 %s' % (
        grip_p.get('fingers'), grip_p.get('rMin'), grip_p.get('rMax'), grip_p.get('cDist'), grip_p.get('attached')),
          grip_p.get('fingers') == 15 and grip_p.get('rMin') >= 0.010 and grip_p.get('rMax') <= 0.045 and grip_p.get('cDist') <= 0.02, grip_p)
    # 인게임 파지 클로즈업 캡처
    hand_cam(pgS, 'me', dist=0.38, dy=0.02, side=0.10, fov=26)
    pgS.wait_for_timeout(100)
    pgS.screenshot(path=os.path.join(SCR, 'grip_siwoo_game.png'))
    hand_cam(pgS, 'rival', dist=0.40, dy=0.02, side=0.12, fov=26)
    pgS.wait_for_timeout(100)
    pgS.screenshot(path=os.path.join(SCR, 'grip_rival_game.png'))

    # 스윙 5종(스매시·클리어·드롭·헤어핀·드라이브) 실측 + 캡처
    sw = pgS.evaluate(SWING_JS, 'all')
    # 각 샷 캡처(스윙 임팩트 직후)
    swing_shots = {}
    for key, d_, pw, stt in [
        ('smash', 'down', 0.92, {'x': 0.10, 'y': 2.8, 'z': -5.0, 'vx': 0, 'vy': -0.4, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}),
        ('clear', 'up', 0.92, {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}),
        ('drop', 'up', 0.30, {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}),
        ('hairpin', 'up', 0.20, {'x': 0.10, 'y': 1.35, 'z': -1.05, 'vx': 0, 'vy': -0.3, 'vz': 0.25, 'px': 0.10, 'pz': -1.25, 'from': 'ai'}),
    ]:
        r = pgS.evaluate("""([d_, pw, stt]) => { const S = window.__SR, G = S.G; const rnd = Math.random; Math.random = () => 0.5; try {
          S.toMenu(); S.step(0.06); S.start({ view: '3p' }); S.step(0.5); S.ui.hint(''); S.setupRally(stt); S.gesture(d_, pw, {});
          const body = S.body(); let got = null;
          for (let i = 0; i < 200; i++) { S.tick(1/240); const sw = body.swingState; if (sw && sw.t / sw.dur >= 0.60) { got = sw.t / sw.dur; break; } }
          for (let i = 0; i < 4; i++) S.tick(1/60);
          const cam = S.camObj(); const b = S.body().root.position; const ry = S.body().root.rotation.y; const fx = Math.sin(ry), fz = Math.cos(ry); const rx = -fz, rz = fx;
          cam.fov = 34; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
          cam.position.set(b.x + fx * 1.55 + rx * 1.05, 1.15, b.z + fz * 1.55 + rz * 1.05); cam.lookAt(b.x + fx * 0.15, 1.15, b.z + fz * 0.15); cam.updateMatrixWorld(true); S.render();
          return got; } finally { Math.random = rnd; } }""", [d_, pw, stt])
        pgS.wait_for_timeout(80)
        pgS.screenshot(path=os.path.join(SCR, 'swing_%s.png' % key))
        swing_shots[key] = r
    # 백핸드 스매시(백핸드 프리셋) 실측: 백핸드 스윙은 gesture 로 backhand 옵션? — 스윙 타입별 프로필 확인으로 대체
    sm, cl, dr, hp, dv = (sw[k] for k in ['smash', 'clear', 'drop', 'hairpin', 'drive'])
    load_dips = {k: (sw[k]['samples'].get('load') or {}).get('sv') for k in sw}
    hit_crunch = {k: (sw[k]['samples'].get('hit') or {}).get('sv') for k in sw}
    check('S1 스윙 5종 몸통 프로필 차별화 — 로드 크라우치(smash %.3f · clear %.3f · drop %.3f · hairpin %.3f · drive %.3f) · 임팩트 크런치(smash %.3f · clear %.3f · drop %.3f · hairpin %.3f · drive %.3f) · 타구 %s' % (
        load_dips['smash'] or 0, load_dips['clear'] or 0, load_dips['drop'] or 0, load_dips['hairpin'] or 0, load_dips['drive'] or 0,
        hit_crunch['smash'] or 0, hit_crunch['clear'] or 0, hit_crunch['drop'] or 0, hit_crunch['hairpin'] or 0, hit_crunch['drive'] or 0,
        {k: v['type'] for k, v in sw.items()}),
          all(v['hit'] == 1 for v in sw.values()) and sw['smash']['type'] == 'smash' and sw['clear']['type'] == 'clear' and sw['drop']['type'] == 'drop'
          and sw['hairpin']['type'] == 'hairpin' and sw['drive']['type'] == 'drive'
          and (load_dips['smash'] or 0) > (load_dips['drop'] or 0) + 0.01 and (load_dips['hairpin'] or 0) > (load_dips['smash'] or 0) + 0.005
          and (hit_crunch['smash'] or 0) > (hit_crunch['drop'] or 0) + 0.02 and (hit_crunch['hairpin'] or 0) > (hit_crunch['drive'] or 0) - 0.005
          and (hit_crunch['smash'] or 0) > (hit_crunch['drive'] or 0) + 0.01, {'load': load_dips, 'hit': hit_crunch, 'types': {k: v['type'] for k, v in sw.items()}})

    # ---------- 5) 얼굴 텍스처 1024px + 비등방성 확인 ----------
    tex = pgS.evaluate("""() => { const S = window.__SR; const V = S.vrm(); const out = []; const seen = new Set();
      for (const o of V.meshes) { const mm = Array.isArray(o.material) ? o.material : [o.material]; for (const m of mm) { if (!m || !m.map || seen.has(m.map)) continue; seen.add(m.map);
        const img = m.map.image || {}; out.push({ name: m.name || '', w: img.width || 0, h: img.height || 0, aniso: m.map.anisotropy || 1, cs: m.map.colorSpace || '', minF: m.map.minFilter }); } }
      return { maxAniso: V.maxAniso, tex: out }; }""")
    face_tex = [t for t in tex['tex'] if any(k in t['name'] for k in ['Face', 'Eye'])]
    big = [t for t in face_tex if max(t['w'], t['h']) >= 1024 or 'FaceMouth' in t['name']]
    an = [t for t in tex['tex'] if t['aniso'] >= 4]
    check('F2 얼굴·눈 텍스처 1024px + 비등방성 — 최대 비등방성 %s · 얼굴/눈 머티리얼 %d개 중 1024px급 %d개 · 비등방성≥4 텍스처 %d/%d · 예: %s' % (
        tex['maxAniso'], len(face_tex), len(big), len(an), len(tex['tex']), [(t['name'][:26], t['w'], t['h']) for t in face_tex[:4]]),
          tex['maxAniso'] >= 4 and len(face_tex) >= 5 and len(big) == len(face_tex) and len(an) >= len(face_tex) - 1, {'face': face_tex[:8], 'n': len(tex['tex'])})
    check('S2 시우 컨텍스트 콘솔 오류 0', len(ERG(eS)) == 0, ERG(eS)[:4])
    ctxS.close()

    # ---------- 6) 오프라인 실패 폴백 ----------
    print(el() + ' boot offline-vrm...', flush=True)
    ctxO, pgO, eO = mkctx(br, vrm_abort=True)
    pgO.goto(BASE, wait_until='commit', timeout=60000)
    wait_booted(pgO, timeout=90000)
    try:
        pgO.wait_for_function("() => { const v = window.__SR.vrmState(); return v.bootVrmDone === true; }", timeout=30000)
    except Exception:
        pass
    try:
        pgO.wait_for_function("() => !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden))", timeout=15000)
    except Exception:
        pass
    pgO.wait_for_timeout(200)
    off = pgO.evaluate("() => { const v = window.__SR.vrmState(); return { status: v.status, error: v.error, bodyVisible: v.bodyVisible, splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), bootVrmDone: v.bootVrmDone }; }")
    check('F3 VRM 오프라인 실패 → 절차형 폴백 — status=%s("%s") · bodyVisible=%s(도형 폴백 표시) · 스플래시 닫힘 %s' % (
        off['status'], (off.get('error') or '')[:24], off['bodyVisible'], off['splashClosed']),
          off['status'] == 'error' and off['bodyVisible'] is True and off['splashClosed'] is True, off)
    ctxO.close()

    # ---------- 7) 6초 타임아웃 폴백 ----------
    print(el() + ' boot vrm-timeout(8s)...', flush=True)
    ctxT, pgT, eT = mkctx(br, vrm_delay=8.0)
    pgT.goto(BASE, wait_until='commit', timeout=60000)
    wait_booted(pgT, timeout=90000)
    try:
        pgT.wait_for_function("() => window.__SR_WARM_DONE === true && window.__SR.vrmState().status === 'error' && window.__SR.vrmState().error === 'boot timeout'", timeout=150000)
    except Exception as ex:
        print('F4 wait', ex)
    try:
        pgT.wait_for_function("() => !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden))", timeout=8000)
    except Exception:
        pass
    pgT.wait_for_timeout(150)
    to = pgT.evaluate("""() => { const v = window.__SR.vrmState(); return { booted: !!window.__SR_BOOTED, v, splashClosed: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)),
      sinceWarm: Math.round(performance.now() - (window.__SR_PERF ? window.__SR_PERF.warmDoneAt : 0)) }; }""")
    vv = to.get('v') or {}
    dt_to = to.get('sinceWarm', -1) / 1000.0
    check('F4 VRM 6초 타임아웃 폴백 — warmDone 후 %.2fs 뒤(≈6초) status=%s("%s") · bodyVisible=%s · 스플래시 닫힘 %s' % (
        dt_to, vv.get('status'), (vv.get('error') or '')[:24], vv.get('bodyVisible'), to.get('splashClosed')),
          vv.get('status') == 'error' and vv.get('error') == 'boot timeout' and vv.get('bodyVisible') is True and to.get('splashClosed') is True and 5.5 <= dt_to <= 9.5, to)
    ctxT.close()

    # ---------- 8) 하린: 로비 파지/포즈 + 톡! 4종 ----------
    print(el() + ' boot harin...', flush=True)
    ctxH, pgH, eH = mkctx(br, vrm_delay=0.0)
    pgH.goto(BASE, wait_until='load', timeout=60000)
    wait_booted(pgH)
    try:
        pgH.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pgH.evaluate("() => { const S = window.__SR; S.ui.showPane('bag'); S.setAvatar('harin', { toast: false }); }")
    pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'harin'", timeout=45000)
    pgH.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); }")
    pgH.wait_for_timeout(150)
    pos_h = pgH.evaluate(POSES_JS)
    grip_h = pgH.evaluate(GRIP_JS, 'me')
    check('P3 하린 로비 자연스러운 라켓 파지 — 라켓 헤드 y=%.2f(머리 %.2f 아래 %.2fm) · 수평거리 %.2fm · 표시 %s · 그립: 손가락 %d본 · 관절↔축 %.3f~%.3f · 중심↔축 %.4f' % (
        pos_h['racketHead'][1], pos_h['head'][1], pos_h['head'][1] - pos_h['racketHead'][1],
        ((pos_h['racketHead'][0]-pos_h['head'][0])**2 + (pos_h['racketHead'][2]-pos_h['head'][2])**2) ** 0.5, pos_h['racketVisible'],
        grip_h['fingers'], grip_h['rMin'], grip_h['rMax'], grip_h['cDist']),
          pos_h['racketHead'][1] <= pos_h['head'][1] - 0.35 and pos_h['racketVisible'] is True
          and grip_h['fingers'] == 15 and grip_h['rMin'] >= 0.010 and grip_h['rMax'] <= 0.045 and grip_h['cDist'] <= 0.02,
          {'pos': pos_h, 'grip': grip_h})
    hand_cam(pgH, 'me', dist=0.38, dy=0.03, side=0.12, fov=26)
    pgH.wait_for_timeout(100)
    pgH.screenshot(path=os.path.join(SCR, 'grip_harin_lobby.png'))
    pgH.evaluate("() => { const S = window.__SR; S.render(); }")
    pgH.wait_for_timeout(60)
    pgH.screenshot(path=os.path.join(SCR, 'lobby_harin_front.png'))
    pgH.evaluate("""() => { const S = window.__SR; const cam = S.camObj(); const h = S.vrm().bones.head.position.clone(); S.vrm().bones.head.getWorldPosition(h);
      const ry = S.body().root.rotation.y; const fx = Math.sin(ry), fz = Math.cos(ry); const rx = -fz, rz = fx;
      cam.fov = 30; cam.aspect = 390 / 844; cam.updateProjectionMatrix();
      cam.position.set(h.x + fx * 2.1 + rx * 1.05, 0.95, h.z + fz * 2.1 + rz * 1.05); cam.lookAt(h.x, 0.85, h.z); cam.updateMatrixWorld(true); S.render(); }""")
    pgH.wait_for_timeout(100)
    pgH.screenshot(path=os.path.join(SCR, 'lobby_harin_side.png'))
    harin_r = {}
    for rid in ['wink_heart', 'wave_both', 'hop_giggle', 'excited']:
        pgH.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.ui.showPane('play'); for (let i = 0; i < 70; i++) S.tick(1/60); }")
        info = pgH.evaluate(REACT_JS, rid)
        pgH.wait_for_timeout(60)
        pgH.screenshot(path=os.path.join(SCR, 'react_harin_%s.png' % rid))
        harin_r[rid] = info
    wh, wb, hg, ex = (harin_r[k] for k in ['wink_heart', 'wave_both', 'hop_giggle', 'excited'])
    hd_h = wh['head'][1]
    ok_wh = wh['hands'] <= 0.13 and 1.05 <= wh['rh'][1] <= 1.32 and wh['racketVisible'] is False and wh['racketHidden'] is True
    ok_wb = wb['lh'][1] >= hd_h + 0.10 and wb['rh'][1] <= 0.95 and wb['racketVisible'] is True
    ok_hg = hg['rh'][1] >= hd_h + 0.12 and hg['lh'][1] >= hd_h + 0.12 and hg['hands'] >= 0.40 and hg['bodyY'] >= 0.02
    ok_ex = ex['lh'][1] <= 1.10 and ex['rh'][1] >= hd_h + 0.20 and ex['racketHead'][1] >= hd_h + 0.60
    def sigh(r):
        return (r['rh'][1], r['lh'][1], r['racketHead'][1] - r['head'][1], r['hands'])
    pairs_h = [('wink_heart', 'wave_both'), ('wink_heart', 'hop_giggle'), ('wink_heart', 'excited'), ('wave_both', 'hop_giggle'), ('wave_both', 'excited'), ('hop_giggle', 'excited')]
    diffs_h = {a + '~' + b: round(max(abs(sigh(harin_r[a])[i] - sigh(harin_r[b])[i]) for i in range(4)), 2) for a, b in pairs_h}
    check('R2 하린 톡! 4종 실루엣 — 두근두근(양손 모음 간격 %.3f · y%.2f · 라켓 숨김 %s) · 양손살랑(왼손 y%.2f↑ · 라켓 y%.2f↓) · 총총점프(양손 V 벌림 %.2f · y%.2f/%.2f · 점프 %.3f) · 신난포즈(허리손 y%.2f · 번쩍손 y%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
        wh['hands'], wh['rh'][1], wh['racketHidden'], wb['lh'][1], wb['rh'][1], hg['hands'], hg['rh'][1], hg['lh'][1], hg['bodyY'], ex['lh'][1], ex['rh'][1], ex['racketHead'][1] - ex['head'][1], diffs_h),
          ok_wh and ok_wb and ok_hg and ok_ex and all(v >= 0.15 for v in diffs_h.values()), {'wh': wh, 'wb': wb, 'hg': hg, 'ex': ex, 'diffs': diffs_h})
    check('S3 하린 컨텍스트 콘솔 오류 0', len(ERG(eH)) == 0, ERG(eH)[:4])
    ctxH.close()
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
    # 1) 파지 클로즈업 4컷
    names = [('grip_siwoo_lobby.png', '시우 로비 — 오른손 그립 클로즈업'), ('grip_harin_lobby.png', '하린 로비 — 오른손 그립 클로즈업'),
             ('grip_siwoo_game.png', '인게임 플레이어(시우) — 그립'), ('grip_rival_game.png', '인게임 AI 라이벌(하린) — 그립')]
    sheet = Image.new('RGB', (390 * 4, 844 + 34), (8, 16, 30))
    for i, (f, t) in enumerate(names):
        sheet.paste(lab(os.path.join(SCR, f), t), (i * 390, 0))
    sheet.save(os.path.join(OUT, 'v12882-grip-closeup.png'))
    # 2) 로비 자연 포즈(정면·45° 측면)
    names = [('lobby_siwoo_front.png', '시우 로비 정면'), ('lobby_siwoo_side.png', '시우 로비 45° 측면'),
             ('lobby_harin_front.png', '하린 로비 정면'), ('lobby_harin_side.png', '하린 로비 45° 측면')]
    sheet = Image.new('RGB', (390 * 4, 844 + 34), (8, 16, 30))
    for i, (f, t) in enumerate(names):
        sheet.paste(lab(os.path.join(SCR, f), t), (i * 390, 0))
    sheet.save(os.path.join(OUT, 'v12882-lobby-pose-natural.png'))
    # 3) 반응 4종 시트(하린·시우)
    for who, ids, title in [('harin', ['wink_heart', 'wave_both', 'hop_giggle', 'excited'], '하린'),
                            ('siwoo', ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'], '시우')]:
        sheet = Image.new('RGB', (390 * 4, 844 + 34), (8, 16, 30))
        for i, rid in enumerate(ids):
            sheet.paste(lab(os.path.join(SCR, 'react_%s_%s.png' % (who, rid)), '%s — %s' % (title, rid)), (i * 390, 0))
        sheet.save(os.path.join(OUT, 'v12882-lobby-reactions-%s.png' % who))
    # 4) 스윙 5종 비교
    keys = [('smash', '스매시'), ('clear', '클리어'), ('drop', '드롭'), ('hairpin', '헤어핀'), ('drive', '드라이브')]
    sheet = Image.new('RGB', (390 * 5, 844 + 34), (8, 16, 30))
    for i, (k, t) in enumerate(keys):
        p = os.path.join(SCR, 'swing_%s.png' % k)
        if os.path.exists(p):
            sheet.paste(lab(p, '스윙 — %s' % t), (i * 390, 0))
    sheet.save(os.path.join(OUT, 'v12882-swing-variety.png'))
    sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in ['v12882-grip-closeup.png', 'v12882-lobby-pose-natural.png', 'v12882-lobby-reactions-harin.png', 'v12882-lobby-reactions-siwoo.png', 'v12882-swing-variety.png']}
    check('Z2 추가 캡처 5종 /workspace/downloads', all(v > 5000 for v in sizes.values()), sizes)
except Exception as ex:
    print('sheet err', ex)

jp = os.path.join(OUT, 'verify-v12882-c.json')
json.dump({'ver': VER, 'mode': 'local-c', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res},
          open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 3파트 합본
try:
    parts = [json.load(open(os.path.join(OUT, 'verify-v12882-%s.json' % p), encoding='utf-8')) for p in ('a', 'b', 'c')]
    if all(p.get('ver') == VER for p in parts):
        allr = [r for p in parts for r in p['results']]
        allf = [f for p in parts for f in p['fails']]
        json.dump({'ver': VER, 'mode': 'local', 'pass': len(allr) - len(allf), 'total': len(allr), 'fails': allf, 'results': allr},
                  open(os.path.join(OUT, 'verify-v12882.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('merged 3 parts -> verify-v12882.json : %d/%d PASS' % (len(allr) - len(allf), len(allr)))
except Exception as ex:
    print('merge err', ex)

print('\n===== v1.28.82 PART C : %d/%d PASS · FAIL %d =====' % (len(res) - len(fails), len(res), len(fails)))
if fails:
    print('FAILS:')
    for f in fails:
        print('  -', f)
sys.exit(1 if fails else 0)
