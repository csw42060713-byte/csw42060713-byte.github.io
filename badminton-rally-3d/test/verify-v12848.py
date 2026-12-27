# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.48 검증 — 야간 4라운드: 풋워크 접지 발 미끄러짐 축소 & 착지/복귀 모션.

  python3 test/verify-v12848.py            # 로컬
  python3 test/verify-v12848.py --live     # 라이브

실측(verify-v12820 과 같은 tick 시나리오, 60Hz):
  · 접지 발 미끄러짐(20~60f, 밑창 ≤1.8cm 접지 프레임 수평 이동 합)
      v1.28.47: diagFwdR 49.3~49.9 · diagFwdL 34.9~35.4 · frontLunge 11.0cm
      v1.28.48: ≤ 20 / 20 / 8cm 목표
  · 무릎 스냅(전 시나리오 ≤ 18°/f) · 복귀 첫 걸음(28~33f) ≤ 13°/f · 최소 무릎 ≥ 0.35rad
  · 밑창 관통 0 · 허벅지–반바지 관통 0 · 양발 부양 0 · 정착 73~90f ≤ 0.5cm
  · 사이드 샤세(일반 이동)는 복귀가 아니면 기존대로 동작
"""
import argparse
import json
import math
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import verify_v12818_lib as L

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9351
VER = '1.28.49'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12848&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12848' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12848')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


# ================= A. 정적 파일 · 소스 =================
st, html = get('index.html')
check('A1 index v%s + ?v=%s' % (VER, VER), st == 200 and 'v' + VER in html and '?v=' + VER in html, {'http': st, 'n': html.count(VER)})
st, pkg = get('package.json')
check('A2 package.json %s' % VER, st == 200 and '"version": "%s"' % VER in pkg, {'http': st})
st, sw = get('sw.js')
check('A3 sw.js VERSION %s · 캐시 smash-rally-3d-v%s' % (VER, VER), st == 200 and "VERSION = '%s'" % VER in sw and 'smash-rally-3d-v' in sw, {'http': st})
st, ath = get('js/athlete.js')
marks = {
    'levelFoot': 'raw2 + (cur + 0.06) / kSd' in ath,                      # 공중 발끝 수평 보정
    'fastRecovK': 'recovStep > this.recovK ? 90 : 6' in ath,              # 복귀 포즈→IK 인계 가속(recovK)
    'fastIkMix': "foot.kind === 'recover') ? 55 : 24" in ath,             # 복귀 ikMix 55/s
    'deferStep': '!(recovStep && this.ikMix < 0.999)' in ath,             # 인계 완료 후 복귀 걸음
    'stepClamp': 'if (jd > 0.38)' in ath,                                 # 복귀 한 걸음 ≤0.38m
    'dropSlow': 'const drUp = dropFast ? 6.0 : 1.6;' in ath,              # 최대 신장 골반 하강 1.6m/s
    'chasseRecovOff': 'const isChasse = latK > 0.62 && speed > 0.35 && !recovNow;' in ath,
    'chasseNowRecovOff': 'const isChasseNow = latK > 0.62 && !recovStep &&' in ath,
}
check('A4 athlete.js 소스: 발끝 수평 보정 · 복귀 인계 가속(90/s·55/s) · 인계 후 걸음 · 한 걸음 0.38m · 골반 하강 1.6m/s · 복귀 중 샤세 닫기',
      st == 200 and all(marks.values()), {'http': st, 'marks': marks})

# ================= B. 런타임 =================
EXT_JS = r"""
window.__SNAP0 = window.__SNAP;
window.__SNAP = () => {
  const o = window.__SNAP0();
  const S = window.__SR, b = S.body();
  o.spd = +Math.hypot(S.P.vx || 0, S.P.vz || 0).toFixed(2);
  o.recovK = +(b.recovK || 0).toFixed(2);
  o.chSt = b.ik.chSt || '';
  const f = (k) => { const q = b.ik[k]; return { x: +q.x.toFixed(4), z: +q.z.toFixed(4), sw: +q.swing.toFixed(3),
    lift: +q.lift.toFixed(3), hold: +(q.hold || 1).toFixed(2), dur: +q.dur.toFixed(3), ease: q.ease || '' }; };
  o.ikL = f('L'); o.ikR = f('R');
  return o;
};
"""

JS_CHASSE = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -2.2 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -2.2; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.recoverT = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.input.move.x = 1.0; S.input.move.y = 0;
  const out = []; let chN = 0, lead = '';
  for (let i = 0; i < 40; i++) {
    S.tick(1 / 60); const f = window.__SNAP(); f.i = i; out.push(f);
    if (b.ik.chSt) { chN++; lead = b.ik.chSt; }
  }
  S.input.move.x = 0;
  return { frames: out, chN, lead, x0: +out[0].x.toFixed(2), x1: +out[out.length - 1].x.toFixed(2) };
}"""


def slide(fr, key, lo, i0=20, i1=60):
    tot = 0.0
    mx = 0.0
    for a, b in zip(fr, fr[1:]):
        if a['i'] < i0 or a['i'] > i1:
            continue
        if a[lo] <= 0.018 and b[lo] <= 0.018:
            d = math.hypot(b['a' + key][0] - a['a' + key][0], b['a' + key][2] - a['a' + key][2])
            tot += d
            mx = max(mx, d)
    return tot, mx


def knee_snap(fr):
    m = 0.0
    for a, b in zip(fr, fr[1:]):
        m = max(m, abs(b['kL'] - a['kL']), abs(b['kR'] - a['kR']))
    return m * 57.2958


errs = []
with sync_playwright() as p:
    br = P.launch(p)
    pg = P.page(br, BASE)
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { " + L.PROBE_JS + " window.__SNAP = " + L.SNAP_JS + "; " + EXT_JS + "; }")
    sc = {}
    sc['jumpSmash'] = pg.evaluate(L.JS_JUMP, 18)
    sc['scissor'] = pg.evaluate(L.JS_SCISSOR)
    sc['frontLunge'] = pg.evaluate(L.JS_FRONT_LUNGE)
    sc['diagFwdR'] = pg.evaluate(L.JS_DIAG_LUNGE, [-0.70, -0.70])
    sc['diagFwdL'] = pg.evaluate(L.JS_DIAG_LUNGE, [0.70, -0.70])
    ch = pg.evaluate(JS_CHASSE)

    # B1~B3 접지 발 미끄러짐 (v1.28.47: 49.9 / 35.4 / 11.0cm)
    sl = {}
    for nm, lim in (('diagFwdR', 20), ('diagFwdL', 20), ('frontLunge', 8)):
        tl, ml = slide(sc[nm], 'L', 'lowL')
        tr, mr = slide(sc[nm], 'R', 'lowR')
        sl[nm] = {'L_cm': round(tl * 100, 1), 'R_cm': round(tr * 100, 1), 'total_cm': round((tl + tr) * 100, 1), 'max_cm': round(max(ml, mr) * 100, 1), 'limit': lim}
        check('B%s %s 접지 발 미끄러짐 ≤ %dcm (v1.28.47: %s)' % ({'diagFwdR': '1', 'diagFwdL': '2', 'frontLunge': '3'}[nm], nm, lim,
              {'diagFwdR': '49.9', 'diagFwdL': '35.4', 'frontLunge': '11.0'}[nm]), (tl + tr) * 100 <= lim, sl[nm])

    # B4 무릎 스냅
    snaps = {k: round(knee_snap(v), 1) for k, v in sc.items()}
    check('B4 무릎 스냅 최대 ≤ 18°/프레임 (전 시나리오)', all(v <= 18.0 for v in snaps.values()), snaps)

    def snap_range(fr, lo, hi):
        m = 0.0
        for a, b in zip(fr, fr[1:]):
            if lo <= b['i'] <= hi:
                m = max(m, abs(b['kL'] - a['kL']), abs(b['kR'] - a['kR']))
        return m * 57.2958
    rsnap = {k: round(snap_range(sc[k], 28, 33), 2) for k in ('diagFwdR', 'diagFwdL')}
    check('B5 복귀 첫 걸음(28~33f) 무릎 스냅 ≤ 13°/f (v1.28.47: 11.5~11.8)', all(v <= 13.0 for v in rsnap.values()), rsnap)

    # B6 최소 무릎 굽힘 · 과신전 0
    km = {k: round(min(min(f['kL'], f['kR']) for f in v), 3) for k, v in sc.items()}
    check('B6 최소 무릎 굽힘: 대각 런지 ≥ 0.35rad · 가위차기 ≥ 0.24 · 점프 스매시 ≥ 0.60',
          km['diagFwdL'] >= 0.35 and km['diagFwdR'] >= 0.35 and km['frontLunge'] >= 0.35 and km['scissor'] >= 0.24 and km['jumpSmash'] >= 0.60, km)

    # B7 밑창 관통 0 · 허벅지–반바지 관통 0
    lmin = {k: round(min(min(f['lowL'], f['lowR']) for f in v), 4) for k, v in sc.items()}
    pen = {k: sum(1 for f in v if max(f['pen']['L']['pen'], f['pen']['R']['pen']) > 0.0005) for k, v in sc.items()}
    check('B7 밑창 관통 0 (−1mm 이상) · 허벅지–반바지 관통 0프레임 (전 시나리오)',
          all(v >= -0.001 for v in lmin.values()) and all(v == 0 for v in pen.values()), {'low_min': lmin, 'pen_frames': pen})

    # B8 접지(양발 부양 0 · 정착)
    ikg = ('diagFwdR', 'diagFwdL', 'frontLunge')
    both08 = {k: sum(1 for f in sc[k] if f['jumpY'] < 0.04 and f['lowL'] > 0.008 and f['lowR'] > 0.008) for k in ikg}
    micro = {k: sum(1 for f in sc[k] if f['jumpY'] < 0.04 and min(f['lowL'], f['lowR']) > 0.010) for k in ikg}
    settle = {k: round(max((min(f['lowL'], f['lowR']) for f in sc[k] if 73 <= f['i'] <= 90), default=0) * 100, 2) for k in ('diagFwdR', 'diagFwdL')}
    check('B8 IK 걷기 양발 0.8cm↑ 0f · 지지발 1.0cm↑ 0f · 복귀 정착(73~90f) 최소 밑창 ≤ 0.5cm',
          all(v == 0 for v in both08.values()) and all(v == 0 for v in micro.values()) and all(v <= 0.5 for v in settle.values()),
          {'both08': both08, 'micro': micro, 'settle': settle})

    # B9 사이드 샤세(일반 이동)는 유지: 복귀 중이 아니면 샤세 걸음이 잡힌다
    check('B9 사이드 샤세(일반 이동, 복귀 아님) 동작 유지: 40f 안에 샤세 스텝(chSt) 발생 · 좌우 이동',
          ch['chN'] > 0 and abs(ch['x1'] - ch['x0']) > 0.3, {'chN': ch['chN'], 'lead': ch['lead'], 'dx': round(ch['x1'] - ch['x0'], 2)})

    check('B10 콘솔·페이지 예외 0', len(errs) == 0, errs[:5])

    rep = {'version': 'v1.28.48', 'live': bool(args.live), 'pass': len([r for r in res if r['ok']]),
           'fail': len([r for r in res if not r['ok']]), 'fails': fails, 'results': res,
           'slide': sl, 'knee_snap_deg': snaps, 'recover_snap_28_33': rsnap, 'knee_min': km,
           'low_min': lmin, 'pen_frames': pen, 'both08': both08, 'micro_float': micro, 'settle_73_90': settle,
           'chasse': {'chN': ch['chN'], 'lead': ch['lead'], 'dx': round(ch['x1'] - ch['x0'], 2)}}
    fn = 'verify-v12848-live.json' if args.live else 'verify-v12848.json'
    json.dump(rep, open(os.path.join(OUT, fn), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': rep['pass'], 'fail': rep['fail'], 'fails': fails, 'report': os.path.join(OUT, fn)}, ensure_ascii=False))
    br.close()
sys.exit(1 if fails else 0)
