# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.79 검증 — 다리 X자 꼬임 · 상자 아래 잔상 · 등급 문구 1:1 수정

  A. 정적 — 버전 1.28.79 통일 · v1.28.77 원본 3D 엔진 3파일 1:1 보존(md5) · v1.28.78 기능 마커 보존
            · v1.28.79 수정 마커(IK 발 재심기 · 빛 코어/오픈 글로우 소멸 · 모달 blur 배경 · 도감 등급 도우미)
            · 31종 스킨 6등급 분포
  L. 다리 X자 꼬임 — 로비(시우·하린, v1.28.78 버그 재현 시퀀스 그대로) · 인게임 시작(시우 + AI 하린)
            · 사이드 샤세 이동 · 런지 · 점프 스매시 · 승리 세리머니 — VRM 좌/우 무릎·발목 X 좌표 실측(부호 분리)
  C. 상자 잔상 정리 — 파열 후 빛 코어·열린 상자 빛·카운터 알약·파편·플래시·빛줄기 전부 opacity 0 / DOM 0
            · 모달 배경 더 어둡게 + blur · 5단계 연출(스쿼시·히트스톱·플래시·빛기둥·골드 흡입·요약) 회귀 유지
  R. 등급 문구 1:1 — 31종 전수: 카드 문구가 도감 rarity 등급명과 일치 · 능력치 % 일치 · 어긋난 rarity 주입도 도감 기준
  P. 회귀 — 인게임 시작·일시정지·결과 · 드로우콜 ≤350 · 390/320 전 화면 감사 · 콘솔 오류 0
  Z. 필수 캡처 6종 + v1.28.78 vs v1.28.79 다리 비교 시트

  python3 test/verify-v12879.py            # 로컬
  python3 test/verify-v12879.py --live     # 라이브
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch79'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9511
VER = '1.28.79'
TAG = 'v12879-live' if args.live else 'v12879'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12879&test=1'
    BASE2 = LIVE_CS + '?nocache=12879&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12879' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12879&test=1' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:700] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12879') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def boot(br, w=390, h=844, tag='', settle=4200):
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=25000)
    except Exception:
        pass
    pg.wait_for_timeout(settle)
    return ctx, pg, errs


def seed(pg):
    return pg.evaluate("""() => { const S = window.__SR; const s = S.save;
      s.coins = 50000; s.keys = 6; s.trophy = 520; s.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      s.profile.level = 12; s.profile.exp = 40;
      s.skills.lv = { gale_step: 2, flame_smash: 1, iron_defense: 1, time_freeze: 0 };
      s.skills.shards = { gale_step: 5, flame_smash: 4, iron_defense: 3, time_freeze: 6 };
      S.ui.refreshMenu(); return S.skins.catalog().length; }""")


# ---------- 다리 실측: VRM 본의 캐릭터 로컬 좌표(좌우 = x, +x = 캐릭터 왼쪽) ----------
LEGS_JS = r"""(mode) => {
  const S = window.__SR;
  const ath = (mode === 'rival') ? S.opp().athlete : S.body();
  const root = ath.root;
  root.updateMatrixWorld(true);
  let holder = null;
  for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) { holder = c; break; }
  if (!holder) return { err: 'no-vrm', kids: root.children.map(c => c.name || c.type) };
  const id = holder.name.replace('vrm-avatar-', '');
  const bone = (n) => holder.getObjectByName(n);
  const wp = (o) => { const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; };
  const yaw = root.rotation.y || 0, rx = root.position.x, rz = root.position.z;
  const cs = Math.cos(yaw), sn = Math.sin(yaw);
  const loc = (o) => { const p = wp(o); const dx = p[0] - rx, dz = p[2] - rz;
    return { x: +(dx * cs - dz * sn).toFixed(3), y: +p[1].toFixed(3), z: +(dx * sn + dz * cs).toFixed(3) }; };
  const R = { hip: loc(bone('J_Bip_R_UpperLeg')), knee: loc(bone('J_Bip_R_LowerLeg')), ankle: loc(bone('J_Bip_R_Foot')) };
  const L = { hip: loc(bone('J_Bip_L_UpperLeg')), knee: loc(bone('J_Bip_L_LowerLeg')), ankle: loc(bone('J_Bip_L_Foot')) };
  return { id, yaw: +yaw.toFixed(3), R, L,
    sepHip: +(L.hip.x - R.hip.x).toFixed(3), sepKnee: +(L.knee.x - R.knee.x).toFixed(3), sepAnkle: +(L.ankle.x - R.ankle.x).toFixed(3),
    hipZ: [+ath.legL.hip.rotation.z.toFixed(3), +ath.legR.hip.rotation.z.toFixed(3)],
    tp: (ath.ik && ath.ik.tp) || 0, ikMix: +(ath.ikMix || 0).toFixed(2), pose: Object.assign({}, ath._pose) };
}"""


def stance_ok(m, min_ank=0.20, min_knee=0.06):
    """좌/우 무릎·발목이 캐릭터 로컬 x 에서 제 몫의 쪽을 지키는가(교차 0 · 런지처럼 몸이 옮겨간 자세도 포함).
    오른다리(로컬 -x)의 무릎·발목이 왼다리보다 항상 왼쪽(더 작은 x)이면 X자 교차가 아닙니다."""
    if not m or m.get('err'):
        return False
    return (m['R']['hip']['x'] < m['L']['hip']['x']
            and m['sepKnee'] >= min_knee and m['sepAnkle'] >= min_ank
            and m['R']['knee']['x'] < m['L']['knee']['x']
            and m['R']['ankle']['x'] < m['L']['ankle']['x'])


def centered_ok(m, min_ank=0.30, min_knee=0.12):
    """선 자세(로비·준비 스탠스): 무릎·발목이 몸 중앙(0)을 사이에 두고 좌/우 제 쪽에 있는가."""
    if not stance_ok(m, min_ank, min_knee):
        return False
    return (m['R']['hip']['x'] < -0.03 and m['L']['hip']['x'] > 0.03
            and m['R']['knee']['x'] < 0 and m['L']['knee']['x'] > 0
            and m['R']['ankle']['x'] < 0 and m['L']['ankle']['x'] > 0)


def legs(pg, mode='me'):
    return pg.evaluate(LEGS_JS, mode)


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'js/main.js', 'js/ui.js', 'js/viewer.js',
             'js/athlete.js', 'js/vrm-avatar.js', 'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js',
             'js/court.js', 'js/audio.js', 'js/config.js', 'js/effects.js', 'js/ai.js', 'css/style.css']
    texts = {}
    for f in FILES:
        st, t = gett(f)
        texts[f] = t
        if st != 200:
            check('A0 파일 응답 ' + f, False, {'http': st})
    html, sw, pkg, mn, uij, vw = (texts['index.html'], texts['sw.js'], texts['package.json'],
                                  texts['js/main.js'], texts['js/ui.js'], texts['js/viewer.js'])
    ath, vrm, css = texts['js/athlete.js'], texts['js/vrm-avatar.js'], texts['css/style.css']
    r3, shim, ss = texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · import 쿼리' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.78' not in html + sw + uij + mn + vw + ath + vrm)
          and '?v=' + VER in mn and '?v=' + VER in vw,
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    import hashlib
    md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
    check('A2 v1.28.77 원본 3D 엔진 3파일 1:1 보존 — racket3d.js %d줄(%.0fKB) · racketshim.js %d줄 · smashsound.js %.1fKB' % (
        r3.count('\n'), len(r3.encode()) / 1024, shim.count('\n'), len(ss.encode()) / 1024),
          md5(r3) == '4ab6a89e9bbf285abdd7c11a32d182d8' and md5(shim) == 'f7a240056c75a35c6e645fe89d9cbebc'
          and md5(ss) == '820dae898f32ac2f3d65fe343024ebac',
          {'r3': md5(r3), 'shim': md5(shim), 'ss': md5(ss)})

    check('A3 v1.28.78 기능 마커 100% 보존 — 블루·골드 테마 · FEEL 손맛 4종 · PBR/콘/도시/할로 · 5단계 상자 연출 · VRM 아바타',
          all(k in css for k in ['#091e42', '#38d6ff', '#ffd233', '.co-beam', '.co-summary', '.co-card.rainbow::after'])
          and all(k in mn for k in ['FEEL.INPUT_BUFFER_S', 'swingBuf', 'jumpQueuedAt', 'telegraph('])
          and all(k in uij for k in ['_chestFlashSeq', '_chestCoinArc', '_chestShowSummary', 'chestState()', 'chestTap()'])
          and all(k in texts['js/court.js'] for k in ['spot-cones', 'buildCityDensity(', 'addGlowHalos('])
          and 'loadVrmAvatar' in vrm and 'rightUpperLeg' in vrm and 'leftUpperLeg' in vrm,
          {'css': '#091e42' in css, 'feel': 'FEEL.INPUT_BUFFER_S' in mn, 'chest': '_chestFlashSeq' in uij})

    check('A4 v1.28.79 수정 마커 — IK 발 재심기(yaw·tele 순간이동) · 빛 코어/오픈 글로우 끝 opacity 0 · 모달 blur 배경 · 도감 등급 도우미',
          'dyaw > 0.6' in ath and 'st.yaw' in ath and 'st.hx' in ath and 'tele' in ath and 'st.tp' in ath
          and 'coCoreBurst' in css and 'stage-3 .co-core' in css and 'coOpenGlow' in css
          and 'backdrop-filter: blur(12px)' in css and 'rgba(4, 12, 28, 0.9)' in css
          and 'chestSkinGradeKey' in uij and 'skinById' in uij,
          {})

    check('A5 VRM 다리 본 매핑·rest 축 검증 흔적 — rightUpperLeg→rHip/legL, leftUpperLeg→lHip/legR, 팔 보정 C_RIGHT/C_LEFT',
          "['rightUpperLeg', 'rHip', null]" in vrm and "['leftUpperLeg', 'lHip', null]" in vrm
          and "out.rHip.multiplyQuaternions(out.hips, ath.legL.hip.quaternion)" in vrm
          and "out.lHip.multiplyQuaternions(out.hips, ath.legR.hip.quaternion)" in vrm
          and 'C_RIGHT' in vrm and 'C_LEFT' in vrm, {})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- L. 다리 X자 꼬임 ----------
    ctx, pg, errs = boot(br, 390, 844, tag='390')
    ncat = seed(pg)

    # L1 로비(시우) — v1.28.78 버그 재현 시퀀스 그대로: toMenu → step(0.1) → 400ms
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); }")
    pg.wait_for_timeout(420)
    m_lob = legs(pg)
    shot(pg, os.path.join(OUT, 'v12879-lobby-legs-fixed-390.png'))
    check('L1 로비(시우) — 즉시(toMenu+0.1s) 다리 실측: 우 무릎/발목 x=%.3f/%.3f(음수) · 좌 무릎/발목 x=%.3f/%.3f(양수) · 무릎 간격 %.3f · 발목 간격 %.3f · 재심기 %d회' % (
        m_lob.get('R', {}).get('knee', {}).get('x', 9), m_lob.get('R', {}).get('ankle', {}).get('x', 9),
        m_lob.get('L', {}).get('knee', {}).get('x', 9), m_lob.get('L', {}).get('ankle', {}).get('x', 9),
        m_lob.get('sepKnee', -9), m_lob.get('sepAnkle', -9), m_lob.get('tp', -1)),
          m_lob.get('id') == 'siwoo' and centered_ok(m_lob, 0.30, 0.12) and m_lob.get('sepAnkle', 0) >= 0.36
          and m_lob['hipZ'][0] < 0 < m_lob['hipZ'][1], m_lob)

    # L2 로비(하린) — 같은 시퀀스
    pg.evaluate("async () => { const S=window.__SR; await S.setAvatar('harin', {toast:false}); S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(420)
    m_lobh = legs(pg)
    shot(pg, os.path.join(OUT, 'v12879-harin-legs-fixed-390.png'))
    check('L2 로비(하린) — 우 무릎/발목 x=%.3f/%.3f · 좌 무릎/발목 x=%.3f/%.3f · 무릎 간격 %.3f · 발목 간격 %.3f' % (
        m_lobh.get('R', {}).get('knee', {}).get('x', 9), m_lobh.get('R', {}).get('ankle', {}).get('x', 9),
        m_lobh.get('L', {}).get('knee', {}).get('x', 9), m_lobh.get('L', {}).get('ankle', {}).get('x', 9),
        m_lobh.get('sepKnee', -9), m_lobh.get('sepAnkle', -9)),
          m_lobh.get('id') == 'harin' and centered_ok(m_lobh, 0.30, 0.12) and m_lobh.get('sepAnkle', 0) >= 0.34, m_lobh)

    # 다시 시우로
    pg.evaluate("async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(450)

    # L3 인게임 시작 — 시우 + AI 하린 라이벌 VRM 둘 다
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); }")
    try:
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
    except Exception as ex:
        print('rival wait', ex)
    pg.wait_for_timeout(350)
    m_ing = legs(pg, 'me')
    m_riv = legs(pg, 'rival')
    shot(pg, os.path.join(OUT, 'v12879-ingame-legs-fixed-390.png'))
    rv = pg.evaluate("() => { const v=window.__SR.vrmState(); return { rival: v.rival ? { want: v.rival.want, id: v.rival.id, attached: v.rival.attached, loaded: v.rival.loaded } : null, calls: window.__SR.info().calls }; }")
    check('L3 인게임 시작 — 시우(나) 우 무릎/발목 %.3f/%.3f · 좌 무릎/발목 %.3f/%.3f · 간격 무릎 %.3f/발목 %.3f' % (
        m_ing.get('R', {}).get('knee', {}).get('x', 9), m_ing.get('R', {}).get('ankle', {}).get('x', 9),
        m_ing.get('L', {}).get('knee', {}).get('x', 9), m_ing.get('L', {}).get('ankle', {}).get('x', 9),
        m_ing.get('sepKnee', -9), m_ing.get('sepAnkle', -9)),
          m_ing.get('id') == 'siwoo' and centered_ok(m_ing, 0.25, 0.06) and m_ing.get('sepAnkle', 0) >= 0.30, m_ing)
    check('L4 인게임 AI 라이벌(하린 VRM) — 부착 %s · 우 무릎/발목 %.3f/%.3f · 좌 무릎/발목 %.3f/%.3f · 간격 무릎 %.3f/발목 %.3f' % (
        rv['rival'] and rv['rival']['attached'], m_riv.get('R', {}).get('knee', {}).get('x', 9), m_riv.get('R', {}).get('ankle', {}).get('x', 9),
        m_riv.get('L', {}).get('knee', {}).get('x', 9), m_riv.get('L', {}).get('ankle', {}).get('x', 9),
        m_riv.get('sepKnee', -9), m_riv.get('sepAnkle', -9)),
          bool(rv['rival'] and rv['rival']['attached']) and m_riv.get('id') == 'harin' and stance_ok(m_riv, 0.18, 0.06), m_riv)

    # L5 사이드 샤세 이동 — 프레임마다 좌우 교차 검사(최소 간격)
    chase = pg.evaluate(r"""() => {
      const S = window.__SR;
      S.setupRally({ px: 0, pz: -2.6, x: 0.3, y: 2.6, z: 2.6, vx: 0, vy: 1.0, vz: -0.5 });
      S.G.phase = 'rally';
      const pick = (m) => ({ sepK: m.sepKnee, sepA: m.sepAnkle, rk: m.R.knee.x, lk: m.L.knee.x, ra: m.R.ankle.x, la: m.L.ankle.x });
      const get = () => { const a = S.body(); const root = a.root; root.updateMatrixWorld(true);
        let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
        const b = (n) => h.getObjectByName(n); const wp = (o) => o.matrixWorld.elements;
        const yaw = root.rotation.y || 0, cs = Math.cos(yaw), sn = Math.sin(yaw), rx = root.position.x, rz = root.position.z;
        const lx = (o) => { const e = wp(o); const dx = e[12] - rx, dz = e[14] - rz; return dx * cs - dz * sn; };
        const Rk = lx(b('J_Bip_R_LowerLeg')), Lk = lx(b('J_Bip_L_LowerLeg')), Ra = lx(b('J_Bip_R_Foot')), La = lx(b('J_Bip_L_Foot'));
        return { sepK: Lk - Rk, sepA: La - Ra, rk: Rk, lk: Lk, ra: Ra, la: La };
      };
      const out = { n: 0, minK: 9, minA: 9, crossK: 0, crossA: 0, maxHipZ: 0, samples: 0 };
      for (let i = 0; i < 110; i++) {
        S.input.move.x = (i < 60) ? 0.95 : -0.95; S.input.move.y = 0;
        S.tick(1 / 60);
        if (i % 4 === 0) { const g = get(); out.n++; out.samples++;
          if (g.sepK < out.minK) out.minK = g.sepK; if (g.sepA < out.minA) out.minA = g.sepA;
          if (g.rk > g.lk) out.crossK++; if (g.ra > g.la) out.crossA++; }
      }
      S.input.move.x = 0; S.input.move.y = 0;
      for (let i = 0; i < 20; i++) { S.tick(1 / 60); const g = get(); if (g.sepA < out.minA) out.minA = g.sepA; if (g.sepK < out.minK) out.minK = g.sepK; }
      out.minK = +out.minK.toFixed(3); out.minA = +out.minA.toFixed(3);
      return out;
    }""")
    check('L5 사이드 샤세 이동 %d프레임 표본 — 교차(무릎/발목) %d/%d회 · 최소 무릎 간격 %.3f · 최소 발목 간격 %.3f' % (
        chase['samples'], chase['crossK'], chase['crossA'], chase['minK'], chase['minA']),
          chase['crossK'] == 0 and chase['crossA'] == 0 and chase['minK'] > 0.02 and chase['minA'] > 0.05, chase)

    # L6 런지 자세 — 포즈 파라미터 P.lunge 로 런지 진입
    lg = pg.evaluate(r"""() => {
      const S = window.__SR;
      S.setupRally({ px: 0.9, pz: -1.4, x: 0.9, y: 2.0, z: -1.2, vx: 0, vy: -1.0, vz: -1.5 });
      S.G.phase = 'rally';
      S.P.lunge = 0.9; S.P.lungeHold = 1.0; S.P.lungeSide = 1;
      let minK = 9, minA = 9, crossK = 0, crossA = 0;
      const get = () => { const a = S.body(); const root = a.root; root.updateMatrixWorld(true);
        let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
        const b = (n) => h.getObjectByName(n); const wx = (o) => o.matrixWorld.elements[12];
        const yaw = root.rotation.y || 0, cs = Math.cos(yaw), sn = Math.sin(yaw), rx = root.position.x, rz = root.position.z;
        const lx = (o) => { const e = o.matrixWorld.elements; const dx = e[12] - rx, dz = e[14] - rz; return dx * cs - dz * sn; };
        return { sepK: lx(b('J_Bip_L_LowerLeg')) - lx(b('J_Bip_R_LowerLeg')), sepA: lx(b('J_Bip_L_Foot')) - lx(b('J_Bip_R_Foot')),
                 rk: lx(b('J_Bip_R_LowerLeg')), lk: lx(b('J_Bip_L_LowerLeg')), ra: lx(b('J_Bip_R_Foot')), la: lx(b('J_Bip_L_Foot')) };
      };
      for (let i = 0; i < 40; i++) { S.tick(1 / 60); const g = get(); if (g.sepK < minK) minK = g.sepK; if (g.sepA < minA) minA = g.sepA;
        if (g.rk > g.lk) crossK++; if (g.ra > g.la) crossA++; }
      const lungeVal = +S.P.lunge.toFixed(2), pose = Object.assign({}, S.body()._pose);
      return { minK: +minK.toFixed(3), minA: +minA.toFixed(3), crossK, crossA, lunge: lungeVal, pose: { sl: +pose.sl.toFixed(3), sr: +pose.sr.toFixed(3) } };
    }""")
    check('L6 런지(대각·P.lunge %.2f) 40프레임 — 교차 %d/%d회 · 최소 무릎 %.3f · 최소 발목 %.3f · 좌/우 벌림 z %.3f/%.3f' % (
        lg['lunge'], lg['crossK'], lg['crossA'], lg['minK'], lg['minA'], lg['pose']['sl'], lg['pose']['sr']),
          lg['lunge'] > 0.3 and lg['crossK'] == 0 and lg['crossA'] == 0 and lg['pose']['sl'] > 0 and lg['pose']['sr'] < 0, lg)

    # L7 점프 스매시 — 가위차기(앞뒤 교차) 중 측면 벌림이 좁아지는 순간에도 무릎은 절대 교차하지 않고,
    #   발목은 잠깐 겹치는(가위 턱) 수준만 허용 · 착지 뒤에는 정상 스탠스로 복귀.
    #   (v1.28.79 수정 전에는 IK 발 목표가 뒤집혀 발목 간격이 음수로 고정됐습니다)
    js = pg.evaluate(r"""() => {
      const S = window.__SR;
      S.setupRally({ px: 0.2, pz: -2.6, x: 0.3, y: 2.3, z: -2.4, vx: 0, vy: -1.5, vz: -0.6 });
      S.G.phase = 'rally'; S.P.lunge = 0; S.P.lungeHold = 0;
      S.jump(); S.step(0.10); S.swing({ type: 'jumpSmash', aim: 0, power: 1.0 });
      let minK = 9, minA = 9, crossK = 0, crossA = 0, n = 0, lastA = 9, lastK = 9;
      const get = () => { const a = S.body(); const root = a.root; root.updateMatrixWorld(true);
        let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
        const b = (n2) => h.getObjectByName(n2);
        const yaw = root.rotation.y || 0, cs = Math.cos(yaw), sn = Math.sin(yaw), rx = root.position.x, rz = root.position.z;
        const lx = (o) => { const e = o.matrixWorld.elements; const dx = e[12] - rx, dz = e[14] - rz; return dx * cs - dz * sn; };
        const rk = lx(b('J_Bip_R_LowerLeg')), lk = lx(b('J_Bip_L_LowerLeg')), ra = lx(b('J_Bip_R_Foot')), la = lx(b('J_Bip_L_Foot'));
        return { sepK: lk - rk, sepA: la - ra, rk, lk, ra, la };
      };
      for (let i = 0; i < 78; i++) { S.tick(1 / 60); if (i < 6) continue; const g = get(); n++;
        if (g.sepK < minK) minK = g.sepK; if (g.sepA < minA) minA = g.sepA;
        if (g.rk > g.lk) crossK++; if (g.ra > g.la) crossA++; lastA = g.sepA; lastK = g.sepK; }
      return { n, minK: +minK.toFixed(3), minA: +minA.toFixed(3), crossK, crossA, lastA: +lastA.toFixed(3), lastK: +lastK.toFixed(3),
               air: +(S.body().dbg ? S.body().dbg.airK : -1).toFixed(2), px: +S.P.x.toFixed(2), pz: +S.P.z.toFixed(2) };
    }""")
    check('L7 점프 스매시 %d프레임(가위차기) — 무릎 교차 %d회 · 최소 무릎 %.3f · 발목 최소 %.3f(가위 턱 한정) · 교차 표본 %d회 · 종료 후 발목 간격 %.3f' % (
        js['n'], js['crossK'], js['minK'], js['minA'], js['crossA'], js['lastA']),
          js['crossK'] == 0 and js['minK'] > 0.0 and js['minA'] >= -0.08 and js['crossA'] <= 4 and js['lastA'] > 0.25, js)

    # L8 승리 세리머니 — 경기 종료 후 승리 자세에서도 교차 0
    vc = pg.evaluate(r"""() => {
      const S = window.__SR;
      S.beginMatchDebug && S.beginMatchDebug();
      S.score(11, 2); S.award('me', 'IN'); S.step(1.5);
      const a = S.body(); const root = a.root; root.updateMatrixWorld(true);
      let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
      const b = (n2) => h.getObjectByName(n2);
      const yaw = root.rotation.y || 0, cs = Math.cos(yaw), sn = Math.sin(yaw), rx = root.position.x, rz = root.position.z;
      const lx = (o) => { const e = o.matrixWorld.elements; const dx = e[12] - rx, dz = e[14] - rz; return dx * cs - dz * sn; };
      const Rk = lx(b('J_Bip_R_LowerLeg')), Lk = lx(b('J_Bip_L_LowerLeg')), Ra = lx(b('J_Bip_R_Foot')), La = lx(b('J_Bip_L_Foot'));
      return { phase: S.G.phase, result: !document.getElementById('result').classList.contains('hidden'),
               sepK: +(Lk - Rk).toFixed(3), sepA: +(La - Ra).toFixed(3), crossK: Rk > Lk, crossA: Ra > La,
               rk: +Rk.toFixed(3), lk: +Lk.toFixed(3), ra: +Ra.toFixed(3), la: +La.toFixed(3) };
    }""")
    check('L8 승리 세리머니 — phase %s · 교차(무릎/발목) %s/%s · 무릎 간격 %.3f · 발목 간격 %.3f' % (
        vc['phase'], vc['crossK'], vc['crossA'], vc['sepK'], vc['sepA']),
          vc['crossK'] is False and vc['crossA'] is False and vc['sepK'] > 0.0 and vc['sepA'] > 0.02, vc)

    # ---------- C. 상자 잔상 정리 + 5단계 회귀 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins = 1120; S.ui.refreshMenu(); }")
    pg.wait_for_timeout(200)

    def fake_chest(skin_rarity='e', skin_grade=''):
        return """() => { const S=window.__SR;
          const skin={ id:'aurora', name:'오로라', emoji:'🌌', rarity:'%s'%s, color:'#9be7ff', color2:'#b48cff', dup:false };
          const r={ ok:true, type:'legend', coins: 120, bonusCoin: 0, shards: { id:'gale_step', n:2, name:'질풍스텝', icon:'🌪️' }, skin, skinKind:'added', exhausted:false,
            def:{ name:'레전드 상자', color:'#ffd24a', edge:'#ffe9a8', img:'assets/chests/chest-legend.png' } };
          S.save.coins = 1120; S.ui.showChestReward(r); }""" % (skin_rarity, (", gradeName:'%s'" % skin_grade) if skin_grade else '')

    pg.evaluate(fake_chest('e'))
    pg.wait_for_timeout(120)
    c0 = pg.evaluate("() => window.__SR.ui.chestState()")
    # 에픽은 2탭: 1탭(스쿼시·차징·균열) → 2탭(히트스톱 120ms → 파열)
    pg.evaluate("() => { window.__SR.ui.chestTap(); }")
    pg.wait_for_timeout(30)
    c1a = pg.evaluate("() => window.__SR.ui.chestState()")
    c1 = pg.evaluate("() => { window.__SR.ui.chestTap(); return window.__SR.ui.chestState(); }")
    pg.wait_for_timeout(330)
    shot(pg, os.path.join(SCR, 'v12879-chest-burst-390.png'))
    c2 = pg.evaluate("() => window.__SR.ui.chestState()")
    check('C1 5단계 회귀(에픽 오로라) — 탭 %d/%d · 스쿼시 %d · 차징 %.2f→%.2f · 히트스톱 %.0fms · flashN %d(에픽 3) · 무지개 %s · grade %s' % (
        c1['tap'], c1['taps'], c2['squashN'], c1a['charge'], c1['charge'], c2['hitstopMs'], c2['flashN'], c2['rainbow'], c2['grade']),
          c0['open'] and c0['flow'] == 5 and c0['goldText'] == '1,000' and c0['taps'] == 2
          and c1a['squashN'] == 1 and c1['squashN'] == 2 and c1a['charge'] < c1['charge']
          and c1['hitstopMs'] == 120 and c2['flashN'] == 3 and c2['flashShown'] >= 2
          and c2['grade'] == 'e' and c2['rainbow'] is False, {'c0': c0, 'c1a': c1a, 'c1': c1, 'c2': c2})

    # 파열 후 정착: flyDone 될 때까지 대기 + 1.6s (카드 1장 자동 공개)
    try:
        pg.wait_for_function("() => { const s = window.__SR.ui.chestState(); return !!s.flyDone; }", timeout=6000)
    except Exception:
        pass
    c3 = pg.evaluate("() => window.__SR.ui.chestState()")
    pg.wait_for_timeout(1650)   # stage-3 전환(560ms) + 첫 카드 공개 + 1.45s 정리 타이머 완료
    # 첫 카드까지 공개
    pg.evaluate("() => { const S=window.__SR; if (S.ui._co && S.ui._co.cardIdx < 1) S.ui.chestTap(); }")
    pg.wait_for_timeout(250)
    shot(pg, os.path.join(OUT, 'v12879-chest-clean-390.png'))
    clean = pg.evaluate(r"""() => {
      const S = window.__SR; const ov = document.getElementById('chestopen');
      const cs = (sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); return { op: +(c.opacity), bg: c.backgroundColor, bf: c.backdropFilter || c.webkitBackdropFilter || '' }; };
      const cnt = (sel) => { const e = document.querySelector(sel); return e ? e.children.length : -1; };
      const st = S.ui.chestState();
      return {
        stage: st.stage, cardIdx: st.cardIdx,
        core: cs('#co-core'), openGlow: cs('.co-open-glow'), glow: cs('#co-glow'), rays: cs('#co-rays'),
        flash: cs('#co-flash'), shock: cs('#co-shock'), beam: cs('#co-beam'), count: cs('#co-count'),
        shards: cnt('#co-shards'), parts: cnt('#co-parts'), loot: cnt('#co-loot'),
        ov: cs('#chestopen'), ovBg: getComputedStyle(ov).backgroundColor,
        cls: { glow: document.getElementById('co-glow').className, rays: document.getElementById('co-rays').className,
               flash: document.getElementById('co-flash').className, beam: document.getElementById('co-beam').className,
               shock: document.getElementById('co-shock').className, count: document.getElementById('co-count').className,
               core: document.getElementById('co-core').className, card: document.querySelector('.chest-card').className },
      };
    }""")
    trans_zero = (clean['core'] and clean['core']['op'] == 0 and clean['openGlow'] and clean['openGlow']['op'] == 0
                  and clean['glow'] and clean['glow']['op'] == 0 and clean['rays']['op'] == 0 and clean['flash']['op'] == 0
                  and clean['shock']['op'] == 0 and clean['beam']['op'] == 0 and clean['count']['op'] == 0)
    check('C2 파열 정착 후 잔상 0 — 빛 코어 %.2f · 열린 상자 빛 %.2f · 글로우 %.2f · 광선 %.2f · 플래시 %.2f · 충격파 %.2f · 빛기둥 %.2f · 카운터 알약 %.2f · 파편 DOM %d · 파티클 DOM %d · 루트 DOM %d' % (
        clean['core']['op'], clean['openGlow']['op'], clean['glow']['op'], clean['rays']['op'], clean['flash']['op'],
        clean['shock']['op'], clean['beam']['op'], clean['count']['op'], clean['shards'], clean['parts'], clean['loot']),
          clean['stage'] == 3 and trans_zero and clean['shards'] == 0 and clean['parts'] == 0 and clean['loot'] == 0, clean)

    bf = clean['ov']['bf'] or ''
    ovbg = clean['ov']['bg'] if clean['ov'] else ''
    check('C3 상자 모달 배경 — 깔끔하게 어둡게(%s) + 흐림 블러(%s)' % (ovbg, bf),
          'rgba(4, 12, 28, 0.9)' in ovbg and 'blur(12px)' in bf and clean['ov']['op'] == 1, {'bg': ovbg, 'bf': bf})

    # 나머지 카드 공개 → 요약
    for i in range(3):
        pg.evaluate("() => { const S=window.__SR; if (S.ui._co && S.ui._co.cardIdx < S.ui._co.cards.length) S.ui.chestTap(); }")
        pg.wait_for_timeout(300)
    c4 = pg.evaluate("() => window.__SR.ui.chestState()")
    shot(pg, os.path.join(OUT, 'v12879-chest-summary-clean-390.png'))
    summ = pg.evaluate(r"""() => {
      const S = window.__SR;
      const card = [...document.querySelectorAll('#chest-rewards .cr-card')].find(e => e.dataset.kind === 'skin');
      const cs = (sel) => { const e = document.querySelector(sel); if (!e) return null; return +(getComputedStyle(e).opacity); };
      return {
        card: card ? { cls: card.className, text: card.textContent } : null,
        core: cs('#co-core'), openGlow: cs('.co-open-glow'), count: cs('#co-count'), glow: cs('#co-glow'), flash: cs('#co-flash'),
        shards: document.querySelectorAll('#co-shards .co-shard').length,
        summary: (document.getElementById('co-summary') || {}).textContent || '',
      };
    }""")
    skin_card = summ['card'] or {}
    check('C4 요약 화면 깔끔 — 카드 %d/%d · 요약 "%s" · 잔상(코어 %.2f · 오픈빛 %.2f · 카운터 %.2f · 글로우 %.2f · 플래시 %.2f) · 파편 %d' % (
        c4['cardIdx'], c4['cardsTotal'], summ['summary'], summ['core'], summ['openGlow'], summ['count'], summ['glow'], summ['flash'], summ['shards']),
          c4['summaryShown'] and c4['summaryVisible'] and c4['summaryItems'] == c4['cardsTotal']
          and '에픽 라켓 스킨 획득!' in skin_card.get('text', '') and '히든' not in skin_card.get('text', '')
          and 'rar-e' in skin_card.get('cls', '') and '+6%' in skin_card.get('text', '')
          and summ['core'] == 0 and summ['openGlow'] == 0 and summ['count'] == 0 and summ['glow'] == 0 and summ['flash'] == 0, summ)

    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
    pg.wait_for_timeout(200)
    closed = pg.evaluate("() => ({ hidden: document.getElementById('chestopen').classList.contains('hidden'), core: document.getElementById('co-core').className })")
    check('C5 상자 닫기 후 상태 초기화', closed['hidden'] and closed['core'] == 'co-core', closed)

    # ---------- R. 등급 문구 1:1 (31종) ----------
    rar = pg.evaluate(r"""() => {
      const S = window.__SR;
      const cat = S.skins.catalog();
      const out = [];
      for (const sk of cat) {
        const fake = { coins: 10, bonusCoin: 0, shards: null, skinKind: 'added', exhausted: false, def: { name: 'x', color: '#000', edge: '#000' },
          skin: { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, color: sk.color, color2: sk.color2, dup: false } };
        const cards = S.ui._chestRewardCards(fake);
        const sc = cards.find(c => c.kind === 'skin');
        out.push({ id: sk.id, name: sk.name, rarity: sk.rarity, hidden: !!sk.hidden, sub: sc ? sc.sub : null,
                   stat: sc && sc.lines ? sc.lines.stat : null, cls: sc ? sc.cls : null, gc: sc ? sc.gc : null, rar: sc ? sc.rarity : null });
      }
      /* 어긋난 rarity 주입(스크린샷 오류 재현): 오로라 + rarity 'h'(히든) → 도감 기준 에픽이어야 함 */
      const mis = S.ui._chestRewardCards({ coins: 1, skinKind: 'added', exhausted: false, skin: { id: 'aurora', name: '오로라', emoji: '🌌', rarity: 'h', gradeName: '히든', color: '#9be7ff', color2: '#b48cff', dup: false } }).find(c => c.kind === 'skin');
      /* 반대 방향: 셀레스티얼 크라운(도감 rarity 'h') + rarity 'e' → 도감 기준 히든 +10% */
      const mis2 = S.ui._chestRewardCards({ coins: 1, skinKind: 'added', exhausted: false, skin: { id: 'celestialCrown', name: '셀레스티얼 크라운', emoji: '👑', rarity: 'e', gradeName: '에픽', color: '#a9c9ff', color2: '#e8eeff', dup: false } }).find(c => c.kind === 'skin');
      return { cat: out, mis, mis2 };
    }""")
    GMAP = {'n': '일반', 'a': '고급', 'r': '레어', 'e': '에픽', 'l': '레전드', 'h': '히든'}
    PMAP = {'n': None, 'a': 2, 'r': 4, 'e': 6, 'l': 8, 'h': 10}
    bad = []
    dist = {}
    for c in rar['cat']:
        g = c['rarity']
        dist[g] = dist.get(g, 0) + 1
        ok = (c['sub'] == GMAP[g] + ' 라켓 스킨 획득!' and ('gr-' + g) in (c['cls'] or '') and ('rar-' + g) in (c['cls'] or '')
              and c['rar'] == g)
        if PMAP[g] is None:
            ok = ok and c['stat'] == '외형 전용'
        else:
            ok = ok and ('+' + str(PMAP[g]) + '%') in (c['stat'] or '')
        if not ok:
            bad.append(c)
    check('R1 31종 스킨 등급 문구 1:1 — 총 %d종(일반%d·고급%d·레어%d·에픽%d·레전드%d·히든%d) · 문구=등급명·능력치 %% 일치 · 불일치 %d' % (
        len(rar['cat']), dist.get('n', 0), dist.get('a', 0), dist.get('r', 0), dist.get('e', 0), dist.get('l', 0), dist.get('h', 0), len(bad)),
          len(rar['cat']) == 31 and dist == {'n': 8, 'a': 8, 'r': 6, 'e': 5, 'l': 2, 'h': 2} and not bad, bad[:5])
    mis, mis2 = rar['mis'], rar['mis2']
    check('R2 어긋난 rarity 방어 — 오로라+rarity h → "%s"(%s, %s) · 셀레스티얼 크라운+rarity e → "%s"(%s, %s)' % (
        mis['sub'], mis['cls'], mis['lines']['stat'], mis2['sub'], mis2['cls'], mis2['lines']['stat']),
          mis['sub'] == '에픽 라켓 스킨 획득!' and 'rar-e' in mis['cls'] and '+6%' in mis['lines']['stat']
          and mis2['sub'] == '히든 라켓 스킨 획득!' and 'rar-h' in mis2['cls'] and '+10%' in mis2['lines']['stat'], {'mis': mis, 'mis2': mis2})

    # ---------- P. 회귀 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); }")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.getElementById('start-btn'); if (b) b.click(); }")
    pg.wait_for_timeout(650)
    st = pg.evaluate("() => ({ phase: window.__SR.G.phase, hud: !document.getElementById('hud').classList.contains('hidden'), calls: window.__SR.info().calls })")
    pg.click('#btn-pause'); pg.wait_for_timeout(280)
    pz = pg.evaluate("() => !document.getElementById('pause').classList.contains('hidden')")
    pg.click('#resume-btn'); pg.wait_for_timeout(200)
    mres = pg.evaluate("""() => { const S = window.__SR; S.score(10, 3); S.award('me', 'IN'); S.step(1.5);
      return { result: !document.getElementById('result').classList.contains('hidden'),
               score: (document.getElementById('res-score')||{}).textContent||'',
               trophy: (document.getElementById('res-trophy-delta')||{}).textContent||'' }; }""")
    check('P1 인게임 회귀 — 시작·일시정지/계속·결과(점수 %s · 트로피 %s) · 드로우콜 %d(≤350)' % (mres['score'], mres['trophy'], st['calls']),
          st['hud'] and pz and mres['result'] and st['calls'] <= 350 and mres['score'].strip() != '', {'st': st, 'res': mres, 'pause': pz})
    check('P2 390 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])
    ctx.close()

    # ---------- 320×568 ----------
    errs3 = []
    ctx3, pg3, errs3 = boot(br, 320, 568, tag='320', settle=3800)
    seed(pg3)
    pg3.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); }")
    pg3.wait_for_timeout(420)
    m_lob3 = legs(pg3)
    shot(pg3, os.path.join(SCR, 'v12879-lobby-320.png'))
    ov3 = pg3.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    check('P3 320 로비 — 넘침 %d/%d · 다리 간격 무릎 %.3f/발목 %.3f' % (ov3['sw'], ov3['cw'], m_lob3.get('sepKnee', -9), m_lob3.get('sepAnkle', -9)),
          ov3['sw'] <= ov3['cw'] and centered_ok(m_lob3, 0.20, 0.06), {'ov': ov3, 'm': m_lob3})
    # 320 상자 요약 오버플로 확인
    ch3 = pg3.evaluate(fake_chest('e'))
    pg3.wait_for_timeout(120)
    pg3.evaluate("() => { const S=window.__SR; S.ui.chestTap(); S.ui.chestTap(); S.ui.chestTap(); }")
    pg3.wait_for_timeout(1700)
    pg3.evaluate("() => { const S=window.__SR; for (let i=0;i<4;i++) { if (S.ui._co && S.ui._co.cardIdx < S.ui._co.cards.length) S.ui.chestTap(); } }")
    pg3.wait_for_timeout(400)
    shot(pg3, os.path.join(SCR, 'v12879-chest-summary-320.png'))
    ovc = pg3.evaluate("""() => { const sw = document.documentElement.scrollWidth, cw = document.documentElement.clientWidth;
      const card = document.querySelector('#chestopen .chest-card'); const r = card.getBoundingClientRect();
      return { sw, cw, cardL: Math.round(r.left), cardR: Math.round(r.right), vw: innerWidth,
               core: +getComputedStyle(document.getElementById('co-core')).opacity, count: +getComputedStyle(document.getElementById('co-count')).opacity }; }""")
    check('P4 320 상자 요약 — 넘침 %d/%d · 카드 %d~%d(화면 0~%d) · 잔상 코어 %.2f/카운터 %.2f' % (
        ovc['sw'], ovc['cw'], ovc['cardL'], ovc['cardR'], ovc['vw'], ovc['core'], ovc['count']),
          ovc['sw'] <= ovc['cw'] and ovc['cardL'] >= 0 and ovc['cardR'] <= ovc['vw'] and ovc['core'] == 0 and ovc['count'] == 0, ovc)
    check('P5 320 콘솔 오류 0', len(ERG(errs3)) == 0, ERG(errs3)[:4])
    ctx3.close()

    # ---------- 라이브 ----------
    if args.live:
        ctx4 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg4 = ctx4.new_page(); le = []
        pg4.on('console', lambda m: le.append(m.text) if m.type == 'error' else None)
        pg4.on('pageerror', lambda e: le.append(str(e)))
        pg4.goto(BASE2, wait_until='load', timeout=60000)
        pg4.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg4.wait_for_timeout(4200)
        lv = pg4.evaluate("""() => { const S = window.__SR; const foot = (document.querySelector('.m-foot') || {}).textContent || '';
          S.ui.showPane('play'); S.toMenu(); S.step(0.1);
          const a = S.body(); const root = a.root; root.updateMatrixWorld(true);
          let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
          let m = null;
          if (h) { const b = (n) => h.getObjectByName(n); const yaw = root.rotation.y || 0, cs = Math.cos(yaw), sn = Math.sin(yaw);
            const rx = root.position.x, rz = root.position.z;
            const lx = (o) => { const e = o.matrixWorld.elements; return (e[12] - rx) * cs - (e[14] - rz) * sn; };
            m = { rk: lx(b('J_Bip_R_LowerLeg')), lk: lx(b('J_Bip_L_LowerLeg')), ra: lx(b('J_Bip_R_Foot')), la: lx(b('J_Bip_L_Foot')) }; }
          return { foot, vrm: !!h, m }; }""")
        shot(pg4, os.path.join(SCR, 'live-cs-390.png'))
        lvok = lv['vrm'] and lv['m'] and lv['m']['ra'] < 0 < lv['m']['la'] and lv['m']['rk'] < 0 < lv['m']['lk'] and (lv['m']['la'] - lv['m']['ra']) > 0.25
        check('L1 라이브 /court-smash/ — %s · VRM 로비 다리 발목 간격 %.3f · 무릎 분리 %s' % (
            lv['foot'].strip(), (lv['m']['la'] - lv['m']['ra']) if lv['m'] else -9, lvok),
              ('v' + VER) in lv['foot'] and lvok, lv)
        check('L2 라이브 /court-smash/ 콘솔 오류 0', len(ERG(le)) == 0, ERG(le)[:4])
        ctx4.close()

    br.close()

# ---------- 전/후 비교 시트: v1.28.78 X자 꼬임 vs v1.28.79 수정 ----------
try:
    from PIL import Image, ImageDraw
    pairs = [
        (os.path.join(OUT, 'v12878-lobby-390.png'), os.path.join(OUT, 'v12879-lobby-legs-fixed-390.png'), 'LOBBY', (118, 330, 282, 540)),
        (os.path.join(OUT, 'v12878-ingame-vs-390.png'), os.path.join(OUT, 'v12879-ingame-legs-fixed-390.png'), 'INGAME', (150, 470, 280, 650)),
    ]
    W0, H0 = 390, 844
    zws = [(390, int(390 * (c[3] - c[1]) / (c[2] - c[0]))) for _, _, _, c in pairs]
    total_h = 30 + H0 + 10 + H0 + 14 + zws[0][1] + 14 + zws[1][1] + 16
    sheet = Image.new('RGB', (W0 * 2 + 30, total_h), (10, 18, 34))
    dr = ImageDraw.Draw(sheet)
    dr.text((12, 8), 'v1.28.78  legs X-crossed (before)', fill=(255, 150, 150))
    dr.text((W0 + 22, 8), 'v1.28.79  legs fixed (after)', fill=(150, 230, 255))
    y = 30
    for i, (b, a, tag, crop) in enumerate(pairs):
        sheet.paste(Image.open(b).convert('RGB').resize((W0, H0)), (0, y))
        sheet.paste(Image.open(a).convert('RGB').resize((W0, H0)), (W0 + 10, y))
        y += H0 + 10
    y += 4
    for i, (b, a, tag, crop) in enumerate(pairs):
        zw, zh = zws[i]
        for j, pth in enumerate((b, a)):
            im = Image.open(pth).convert('RGB').crop(crop).resize((zw, zh), Image.LANCZOS)
            x = 0 if j == 0 else W0 + 10
            sheet.paste(im, (x, y + 12))
            dr.text((x + 6, y), '%s LEG ZOOM  %s' % (tag, 'v1.28.78 (X-crossed)' if j == 0 else 'v1.28.79 (fixed)'), fill=(255, 200, 120))
        y += zh + 16
    sheet.save(os.path.join(OUT, 'v12879-legs-compare.png'))
except Exception as ex:
    print('compare err', ex)

# ---------- 비교 픽셀 측정: 모달 뒤 로비 버튼 비침 (v1.28.78 vs v1.28.79) ----------
#  카드 아래 순수 배경 띠에서 윤곽선(엣지) 에너지를 재면 로비 버튼·글씨가 비치는 정도가 나옵니다.
#  v1.28.78 (파열 330ms, 배경 rgba(3,10,26,.9) blur 없음) → v1.28.79 (정착 화면, rgba(4,12,28,.9)+blur(12px))
try:
    from PIL import Image, ImageStat, ImageFilter
    def edge_stats(path, box):
        im = Image.open(path).convert('L').crop(box)
        st = ImageStat.Stat(im); es = ImageStat.Stat(im.filter(ImageFilter.FIND_EDGES))
        return st.mean[0], st.stddev[0], es.mean[0]
    bm, bs, be = edge_stats(os.path.join(OUT, 'v12878-chest-burst-390.png'), (10, 640, 380, 840))
    am, asd, ae = edge_stats(os.path.join(OUT, 'v12879-chest-clean-390.png'), (10, 665, 380, 840))
    check('C6 상자 모달 뒤 로비 비침 — 배경 윤곽선 에너지 %.2f → %.2f (%.0f%% 감소) · 밝기 편차 %.1f → %.1f' % (
        be, ae, (1 - ae / max(1e-6, be)) * 100, bs, asd),
          ae <= be * 0.45 and asd <= bs * 0.85, {'before': [round(bm, 1), round(bs, 1), round(be, 2)], 'after': [round(am, 1), round(asd, 1), round(ae, 2)]})
except Exception as ex:
    print('pixel err', ex)

# ---------- 필수 캡처 ----------
need = ['v12879-lobby-legs-fixed-390.png', 'v12879-ingame-legs-fixed-390.png', 'v12879-harin-legs-fixed-390.png',
        'v12879-chest-clean-390.png', 'v12879-chest-summary-clean-390.png', 'v12879-legs-compare.png']
sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in need if os.path.exists(os.path.join(OUT, f))}
check('Z1 필수 캡처 %d종 /workspace/downloads' % len(need), len(sizes) == len(need) and all(v > 5000 for v in sizes.values()), sizes)

summary = {'ok': len([r for r in res if r['ok']]), 'fail': len(fails), 'total': len(res), 'fails': fails}
with open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w') as f:
    json.dump({'summary': summary, 'results': res}, f, ensure_ascii=False, indent=1)
print('\n==== SUMMARY %s ====' % TAG)
print('PASS %d / %d  FAIL %d' % (summary['ok'], summary['total'], summary['fail']))
for f_ in fails:
    print(' - FAIL:', f_)
sys.exit(1 if fails else 0)
