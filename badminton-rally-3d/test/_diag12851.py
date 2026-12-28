# -*- coding: utf-8 -*-
"""v1.28.51 진단·캡처 — 수비 준비 / 좌(백핸드)·우(포핸드) 사이드 수비 / 정타 임팩트.

  python3 test/_diag12851.py before <root>   # 이전 버전(v1.28.50 worktree) 캡처 + 수치
  python3 test/_diag12851.py after           # 현재 작업본 캡처 + 수치
  python3 test/_diag12851.py compose         # downloads/v12851-defense-side-compare.png

같은 tick 시나리오로 3인칭 뒷자세(인게임 카메라) + 측면 프로필(고정 카메라)을 찍고
골반 높이·상체 숙임·무릎 굽힘·스탠스 폭·밑창 관통·무릎 스냅을 실측합니다.
"""
import http.server
import json
import os
import socketserver
import sys
import threading

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = '/workspace/downloads'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'

HIDE = ("() => { document.querySelectorAll('.toast,#toast,.hud,.top-actions,.scoreboard,.vitals,#stick,"
        "#hint,#callout,.callout,#coach,#coach-pop,#speed-badge,.special-stack,#tactic-hud,#fever-btn,#tech-btn,#jump-btn,"
        "#swipe-trail-canvas,.menu,.overlay,#serve-ui,.serve-ui').forEach(e => { if (e) e.style.display = 'none'; }); }")

PROBE_JS = r"""
window.__penProbe = () => {
  const b = window.__SR.body();
  const out = {};
  const measure = (key) => {
    const leg = key === 'L' ? b.legL : b.legR;
    const hip = leg.hip, slv = leg.shortSleeve;
    const thigh = hip.children[0];
    const mesh = slv.children[0];
    b.root.updateWorldMatrix(true, true);
    const sg = mesh.geometry.attributes.position;
    const prof = new Map();
    for (let i = 0; i < sg.count; i++) {
      const y = sg.getY(i), r = Math.hypot(sg.getX(i), sg.getZ(i));
      const k = Math.round(y * 200) / 200;
      if (!prof.has(k) || prof.get(k) < r) prof.set(k, r);
    }
    const ys = Array.from(prof.keys()).sort((a, c) => a - c);
    const rAt = (y) => {
      if (y < ys[0] || y > ys[ys.length - 1]) return -1;
      let best = 0, bd = 1e9;
      for (const k of ys) { const d = Math.abs(k - y); if (d < bd) { bd = d; best = prof.get(k); } }
      return best;
    };
    const tg = thigh.geometry.attributes.position;
    let pen = 0, outN = 0;
    for (let i = 0; i < tg.count; i++) {
      const v = new hip.position.constructor(tg.getX(i), tg.getY(i), tg.getZ(i));
      thigh.localToWorld(v);
      slv.worldToLocal(v);
      const r = Math.hypot(v.x, v.z);
      const rs = rAt(v.y);
      if (rs < 0) continue;
      if (r > rs + 0.0005) { outN++; if (r - rs > pen) pen = r - rs; }
    }
    out[key] = { pen: +pen.toFixed(4), outV: outN };
  };
  measure('L'); measure('R');
  const V = new (b.root.position.constructor)();
  const lowOf = (leg) => {
    let m = 1e9;
    const stack = [leg.ankle];
    while (stack.length) {
      const o = stack.pop();
      for (const c of o.children) {
        if (c.isMesh && c.geometry && c.geometry.attributes.position) {
          const pa = c.geometry.attributes.position;
          for (let i = 0; i < pa.count; i++) {
            V.set(pa.getX(i), pa.getY(i), pa.getZ(i));
            c.localToWorld(V);
            if (V.y < m) m = V.y;
          }
        } else stack.push(c);
      }
    }
    return +m.toFixed(4);
  };
  out.lowL = lowOf(b.legL); out.lowR = lowOf(b.legR);
  return out;
};
window.__SNAP51 = () => {
  const S = window.__SR, b = S.body(), V = b.root.position.constructor;
  const pr = window.__penProbe();
  const wp = (o) => { const v = new V(); o.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
  const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
  const kLw = wp(b.legL.knee), kRw = wp(b.legR.knee);
  const hLw = wp(b.legL.hip), hRw = wp(b.legR.hip);
  const shL = wp(b.armL.shoulder), shR = wp(b.armR.shoulder);
  const elL = wp(b.armL.elbow), elR = wp(b.armR.elbow);
  const haL = wp(b.armL.hand), haR = wp(b.armR.hand);
  const hd = wp(b.hips), head = wp(b.head);
  const rk = b.racketHead ? wp(b.racketHead) : null;
  const shM = [(shL[0]+shR[0])/2, (shL[1]+shR[1])/2, (shL[2]+shR[2])/2];
  // 몸통 기울기 — 골반→어깨 중점 벡터가 수직에서 앞(+z)·옆(+x)으로 기운 각
  const dy = shM[1] - hd[1], dz = shM[2] - hd[2], dx = shM[0] - hd[0];
  const torsoPitch = Math.atan2(dz, dy) * 57.2958;
  const torsoRoll = Math.atan2(dx, dy) * 57.2958;
  // 허벅지·정강이 수직 대비 각(월드, 전방 +z 기준)
  const thighL = Math.atan2(kLw[2] - hLw[2], hLw[1] - kLw[1]) * 57.2958;
  const thighR = Math.atan2(kRw[2] - hRw[2], hRw[1] - kRw[1]) * 57.2958;
  const shinL = Math.atan2(aL[2] - kLw[2], kLw[1] - aL[1]) * 57.2958;
  const shinR = Math.atan2(aR[2] - kRw[2], kRw[1] - aR[1]) * 57.2958;
  // 다리 좌우 벌림(월드)
  const legSpreadL = Math.atan2(hLw[0] - kLw[0], hLw[1] - kLw[1]) * 57.2958;
  const legSpreadR = Math.atan2(kRw[0] - hRw[0], hRw[1] - kRw[1]) * 57.2958;
  const ankMidX = (aL[0] + aR[0]) / 2, ankMidZ = (aL[2] + aR[2]) / 2;
  return {
    t: +S.G.now.toFixed(3),
    phase: S.G.phase, lastShot: S.G.lastShotType || null, lastHit: S.G.lastHit || null,
    sh: [+S.G.sh.x.toFixed(2), +S.G.sh.y.toFixed(2), +S.G.sh.z.toFixed(2)],
    defK: +b.defK.toFixed(3), sideDef: +b.sideDef.toFixed(3), sideDir: +b.sideDefDir.toFixed(2), readyK: +b.readyK.toFixed(2),
    defendTarget: +(S.P.defendTarget || 0).toFixed(2), sideDefPose: +(S.P.sideDefPose || 0).toFixed(2),
    sw: b.swingState ? b.swingState.type : '', sp: b.swingState ? +(Math.min(1, b.swingState.t / b.swingState.dur)).toFixed(3) : -1,
    hipY: +b.hips.position.y.toFixed(3), hipW: hd,
    kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
    hipL: +b.legL.hip.rotation.x.toFixed(3), hipR: +b.legR.hip.rotation.x.toFixed(3),
    spL: +b.legL.hip.rotation.z.toFixed(3), spR: +b.legR.hip.rotation.z.toFixed(3),
    torsoX: +b.torso.rotation.x.toFixed(3), bodyRX: +b.body.rotation.x.toFixed(3), lean: +b.lean.toFixed(3),
    torsoY: +b.torso.rotation.y.toFixed(3), torsoZ: +b.torso.rotation.z.toFixed(3),
    torsoPitch: +torsoPitch.toFixed(1), torsoRoll: +torsoRoll.toFixed(1),
    thighL: +thighL.toFixed(1), thighR: +thighR.toFixed(1), shinL: +shinL.toFixed(1), shinR: +shinR.toFixed(1),
    legSpreadL: +legSpreadL.toFixed(1), legSpreadR: +legSpreadR.toFixed(1),
    stance: +(Math.abs(aL[0] - aR[0])).toFixed(3), stagZ: +(aL[2] - aR[2]).toFixed(3),
    hipFwd: +(hd[2] - ankMidZ).toFixed(3),
    aL, aR, kLw, kRw, hLw, hRw,
    headY: +head[1].toFixed(3),
    rk: rk ? [+(rk[0] - S.P.x).toFixed(3), +rk[1].toFixed(3), +(rk[2] - S.P.z).toFixed(3)] : null,
    hand: [+(haL[0] - S.P.x).toFixed(3), +haL[1].toFixed(3), +(haL[2] - S.P.z).toFixed(3)],
    elbow: [+(elL[0] - S.P.x).toFixed(3), +elL[1].toFixed(3), +(elL[2] - S.P.z).toFixed(3)],
    offHand: [+(haR[0] - S.P.x).toFixed(3), +haR[1].toFixed(3), +(haR[2] - S.P.z).toFixed(3)],
    armLx: +b.armL.shoulder.rotation.x.toFixed(2), armLz: +b.armL.shoulder.rotation.z.toFixed(2),
    armLel: +b.armL.elbow.rotation.x.toFixed(2),
    armRx: +b.armR.shoulder.rotation.x.toFixed(2), armRz: +b.armR.shoulder.rotation.z.toFixed(2),
    pen: pr, lowL: pr.lowL, lowR: pr.lowR,
    px: +S.P.x.toFixed(2), pz: +S.P.z.toFixed(2),
  };
};
"""

# 시나리오: setupRally 로 상대 스매시(또는 평시)를 만들고 N 프레임 뒤 자세를 잰다.
#  ready  : defend=0 (내가 상대 코트로 보낸 평범한 공)
#  defend : 상대 스매시가 정면(중앙)으로 — defK=1, sideDef≈0
#  sideL  : 상대 스매시가 몸 왼쪽(+x = 백핸드)으로 — sideDef=1, sideDir=-1
#  sideR  : 상대 스매시가 몸 오른쪽(-x = 포핸드)으로 — sideDef=1, sideDir=+1
#  impactL/impactR : 사이드 수비 자세에서 수비 스윙(lift) 정타(p≈0.60) 프레임
SC = {
    'ready':   {'o': {'x': 0.0, 'y': 3.2, 'z': 1.0, 'vx': 0, 'vy': 0, 'vz': -0.4, 'from': 'me', 'px': 0, 'pz': -2.8}, 'ls': 'drop', 'n': 40},
    'defend':  {'o': {'x': 0.0, 'y': 2.2, 'z': -2.6, 'vx': 0, 'vy': 0.6, 'vz': -0.4, 'from': 'ai', 'px': 0, 'pz': -2.8}, 'ls': 'smash', 'n': 40},
    'sideL':   {'o': {'x': 1.15, 'y': 2.2, 'z': -2.6, 'vx': 0, 'vy': 0.6, 'vz': -0.4, 'from': 'ai', 'px': 0, 'pz': -2.8}, 'ls': 'smash', 'n': 40},
    'sideR':   {'o': {'x': -1.15, 'y': 2.2, 'z': -2.6, 'vx': 0, 'vy': 0.6, 'vz': -0.4, 'from': 'ai', 'px': 0, 'pz': -2.8}, 'ls': 'smash', 'n': 40},
}

JS_SETUP = r"""(a) => {
  const S = window.__SR, b = S.body();
  S.setupRally(Object.assign({ shots: 2 }, a.o));
  S.G.lastShotType = a.ls;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0; S.P.recoverT = 0;
  S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.slide = null; S.P.slideT = 0;
  S.P.vx = 0; S.P.vz = 0; S.P.footVx = 0; S.P.footVz = 0; S.P.footPhase = 1;
  S.input.move.x = 0; S.input.move.y = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  b.swingState = null; b.defK = 0; b.sideDef = 0; b.sideDefDir = 0; b.lean = 0; b.readyK = 1; b.frontK = 0; b.recvK = 0; b.serveK = 0;
  b._sp = {};                      // 스프링 새로 시작(시나리오 간 잔재 제거)
  b._hipY = null; if (b._sp.hipY) b._sp.hipY.v = 0.9;
  b.ikAnkL = null; b.ikAnkR = null;
  window.__SR.G.pause = false;
  return true;
}"""


def serve_dir(port, root):
    socketserver.TCPServer.allow_reuse_address = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=root, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def run(tag, root=None, port=9471):
    root = root or P.ROOT
    serve_dir(port, root)
    data = {}
    shots = {}
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 420, 'height': 400}, device_scale_factor=1.5,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (port, tag), wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.evaluate(HIDE)
        pg.evaluate("() => { " + PROBE_JS + " }")

        for name, sc in SC.items():
            pg.evaluate("() => { window.__SR_FREECAM = false; }")
            pg.evaluate(JS_SETUP, sc)
            # 40프레임 동안 매 프레임 스냅(무릎 스냅·관통 확인) → 마지막 프레임이 정착 자세
            series = pg.evaluate("""(n) => { const S = window.__SR, out = []; for (let i = 0; i < n; i++) { S.tick(1 / 60); out.push(window.__SNAP51()); } return out; }""", sc['n'])
            data[name] = {'settle': series[-1], 'series': series}
            # 3인칭 뒷자세(인게임 카메라)
            pg.evaluate("() => { window.__SR_FREECAM = false; window.__SR.step(1 / 60); }")
            pg.evaluate(HIDE)
            p3 = os.path.join(OUT, '%s-def-%s-3p.png' % (tag, name))
            pg.screenshot(path=p3)
            shots[name + '_3p'] = p3
            # 측면 프로필(고정 카메라) — 나가는 쪽(+x 백핸드 / -x 포핸드)에서 본 측면
            sideSign = 1 if name == 'sideL' else (-1 if name == 'sideR' else 1)
            lookK = 0.55 if name in ('sideL', 'sideR') else 0.10
            pg.evaluate("""(a) => {
              const S = window.__SR, P = S.P;
              window.__SR_FREECAM = true;
              S.camAt(P.x + 3.8 * a.sg, 1.05, P.z + 0.22, P.x + a.lk * a.sg, 0.58, P.z + 0.04, 42);
            }""", {'sg': sideSign, 'lk': lookK})
            ps = os.path.join(OUT, '%s-def-%s-side.png' % (tag, name))
            pg.screenshot(path=ps)
            shots[name + '_side'] = ps

        # 정타 임팩트 (사이드 수비 스윙 — 공이 허리 높이쯤 내려오는 순간에 정타)
        for name, cx, backhand in (('impactL', 1.15, True), ('impactR', -1.15, False)):
            sc = dict(SC['sideL' if backhand else 'sideR'])
            sc['o'] = dict(sc['o']); sc['o'].update({'y': 2.6, 'vy': 1.0})
            pg.evaluate("() => { window.__SR_FREECAM = false; }")
            pg.evaluate(JS_SETUP, sc)
            pg.evaluate("""() => { const S = window.__SR; for (let i = 0; i < 30; i++) S.tick(1 / 60); }""")
            pg.evaluate("""(bh) => { const b = window.__SR.body(); b.swing('lift', { backhand: bh }); }""", backhand)
            series = pg.evaluate("""() => { const S = window.__SR, b = S.body(), out = []; let hit = null;
              for (let i = 0; i < 40; i++) { S.tick(1 / 60); const f = window.__SNAP51(); f.i = i; out.push(f);
                if (!hit && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.60) { hit = i; break; } }
              return out; }""")
            data[name] = {'settle': series[-1], 'series': series}
            pg.evaluate("() => { window.__SR_FREECAM = false; window.__SR.render(); }")
            p3 = os.path.join(OUT, '%s-def-%s-3p.png' % (tag, name))
            pg.screenshot(path=p3)
            shots[name + '_3p'] = p3
            sideSign = 1 if backhand else -1
            pg.evaluate("""(a) => {
              const S = window.__SR, P = S.P;
              window.__SR_FREECAM = true;
              S.camAt(P.x + 3.8 * a.sg, 1.05, P.z + 0.22, P.x + a.lk * a.sg, 0.58, P.z + 0.04, 42);
            }""", {'sg': sideSign, 'lk': 0.55})
            ps = os.path.join(OUT, '%s-def-%s-side.png' % (tag, name))
            pg.screenshot(path=ps)
            shots[name + '_side'] = ps
        b.close()
    print('captured', tag, 'errs', errs[:5], flush=True)
    summary = {}
    for k, v in data.items():
        s = v['settle']
        ser = v['series']
        ksnap = 0.0
        snap_at = -1
        for i, (a, c) in enumerate(zip(ser, ser[1:])):
            d = max(abs(c['kL'] - a['kL']), abs(c['kR'] - a['kR']))
            if d > ksnap:
                ksnap = d; snap_at = i + 1
        low_min = min(min(f['lowL'], f['lowR']) for f in ser)
        pen_max = max(max(f['pen']['L']['pen'], f['pen']['R']['pen']) for f in ser)
        summary[k] = {
            'hipY': s['hipY'], 'kneeDeg': [round(s['kL'] * 57.2958), round(s['kR'] * 57.2958)],
            'hipFlexDeg': [round(s['hipL'] * 57.2958), round(s['hipR'] * 57.2958)],
            'torsoPitch': s['torsoPitch'], 'torsoRoll': s['torsoRoll'], 'spineDeg': round((s['torsoX'] + s['bodyRX']) * 57.2958, 1),
            'stance': s['stance'], 'stagZ': s['stagZ'], 'hipFwd': s['hipFwd'],
            'thighDeg': [s['thighL'], s['thighR']], 'shinDeg': [s['shinL'], s['shinR']],
            'legSpread': [s['legSpreadL'], s['legSpreadR']], 'headY': s['headY'],
            'hand': s['hand'], 'racket': s['rk'], 'elbow': s['elbow'], 'offHand': s['offHand'],
            'defK': s['defK'], 'sideDef': s['sideDef'], 'sideDir': s['sideDir'],
            'kneeSnapDeg': round(ksnap * 57.2958, 1), 'snapAt': snap_at, 'lowMin': round(low_min, 4), 'penMax': pen_max,
            'lowL': s['lowL'], 'lowR': s['lowR'], 'lowL_world': s['aL'][1], 'lowR_world': s['aR'][1],
        }
    with open(os.path.join(OUT, '_diag12851-%s.json' % tag), 'w', encoding='utf-8') as f:
        json.dump({'summary': summary, 'shots': shots}, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1), flush=True)
    return data


def compose():
    f = ImageFont.truetype(FONT, 12)
    f2 = ImageFont.truetype(FONT, 15)
    f3 = ImageFont.truetype(FONT, 11)
    f4 = ImageFont.truetype(FONT, 13)
    order = [('defend', '수비 준비'), ('sideL', '사이드 수비 좌(백핸드)'), ('sideR', '사이드 수비 우(포핸드)'), ('impactL', '정타 임팩트(백핸드)')]
    cw, ch, bar = 300, 286, 20
    blocks = []
    for tag, lab in (('v12850before', 'BEFORE  v1.28.50'), ('v12851after', 'AFTER  v1.28.51')):
        meta = json.load(open(os.path.join(OUT, '_diag12851-%s.json' % tag), encoding='utf-8'))
        summ, shots = meta['summary'], meta['shots']
        im = Image.new('RGB', (cw * len(order), bar + ch * 2), (238, 242, 245))
        dr = ImageDraw.Draw(im)
        for k, (key, name) in enumerate(order):
            s = summ[key]
            for r, view in enumerate(('3p', 'side')):
                p = shots.get(key + '_' + view) or os.path.join(OUT, '%s-def-%s-%s.png' % (tag, key, view))
                y0 = r * ch
                if os.path.exists(p):
                    cell = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
                    im.paste(cell, (k * cw, y0))
                dr.rectangle([k * cw, y0, k * cw + cw, y0 + bar], fill=(10, 36, 24) if r == 0 else (24, 44, 66))
                if r == 0:
                    txt = '%s · %s · 3인칭' % (lab, name)
                else:
                    txt = 'hip %.2fm · 숙임 %.1f° · 무릎 %s° · 폭 %.2fm' % (s['hipY'], s['torsoPitch'], '/'.join(str(x) for x in s['kneeDeg']), s['stance'])
                dr.text((k * cw + 5, y0 + 2), txt, font=f if r == 0 else f3, fill=(225, 255, 215) if r == 0 else (255, 240, 190))
        blocks.append(im)
    W = blocks[0].width
    title_h, note_h = 28, 40
    H = title_h + blocks[0].height * 2 + 8 + note_h
    out = Image.new('RGB', (W, H), (238, 242, 245))
    dr = ImageDraw.Draw(out)
    dr.rectangle([0, 0, W, title_h], fill=(22, 44, 78))
    dr.text((8, 4), 'SMASH RALLY 3D v1.28.51 — 수비 준비·사이드 수비(좌 백핸드 / 우 포핸드 / 정타 임팩트): BEFORE(v1.28.50) vs AFTER(v1.28.51)', font=f2, fill=(255, 255, 255))
    out.paste(blocks[0], (0, title_h))
    out.paste(blocks[1], (0, title_h + blocks[0].height + 4))
    dr.text((8, H - note_h + 2),
            'AFTER: 수비 준비 골반 0.80→0.63m · 상체 숙임 38.5→43.1° · 무릎 60/65→91/95° · 스탠스 0.63→0.68m · 라켓 높이 1.18→0.97m',
            font=f4, fill=(20, 40, 30))
    dr.text((8, H - note_h + 20),
            '사이드 수비: 골반 0.81→0.54~0.58m · 숙임 40.6→50.4° · 나가는 무릎 104° / 남는 다리 21~31° · 스탠스 0.72→1.17m · 라켓 높이 1.03→0.62m · 관통 0 · 무릎 스냅 ≤15.5°/f',
            font=f3, fill=(40, 50, 60))
    path = os.path.join(OUT, 'v12851-defense-side-compare.png')
    out.save(path)
    print('saved', path, out.size)
    return path


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'after'
    if arg == 'before':
        run('v12850before', sys.argv[2] if len(sys.argv) > 2 else '/workspace/tmp/wt12851-before/badminton-rally-3d', 9471)
    elif arg == 'compose':
        compose()
    else:
        run('v12851after', None, 9472)
