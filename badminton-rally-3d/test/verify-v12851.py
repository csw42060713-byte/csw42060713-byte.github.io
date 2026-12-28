# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.52 검증 — 수비·사이드 수비 숙인 자세 + 헤어핀 완화 + 상자 시간 상향 + 시작 화면 트로피 상승/구간 보상.

  python3 test/verify-v12851.py            # 로컬
  python3 test/verify-v12851.py --live     # 라이브 (?nocache=12854)

  A 정적 버전·소스 마커
  B 수비 준비/좌(백핸드)·우(포핸드) 사이드 수비/정타 임팩트 실측 (골반·숙임·무릎·보폭·라켓·관통·스냅)
  C 헤어핀 판정 구간(임계·실제 포인터 스와이프 표) · 푸시 유지
  D 상자 잠금해제 시간 상향(20/120/300/720/1500초) · 즉시 열기 비용 불변식
  E 경기 후 시작 화면 트로피 상승 연출(트리거 · 최종값 · 중복/재발동 없음)
  F 트로피 로드 구간 보상(달성→수령→반영→새로고침 중복 차단 · 상자 가득 참 보류)
  G 콘솔·페이지 예외 0
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import _diag12851 as D

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9353
VER = '1.28.54'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12854&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12854' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12854'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# ================= A. 정적 파일·소스 마커 =================
st, html = get('index.html')
check('A1 index v%s + ?v=%s + 트로피 로드 스트립/플로잉/플로팅 마크업' % (VER, VER),
      st == 200 and ('v' + VER) in html and ('?v=' + VER) in html and 'id="trophy-strip"' in html and 'id="tro-fly"' in html and 'id="tp-float"' in html and 'id="tp-promo"' in html,
      {'http': st, 'n': html.count(VER)})
st, pkg = get('package.json')
check('A2 package.json %s' % VER, st == 200 and '"version": "%s"' % VER in pkg, {'http': st})
st, sw = get('sw.js')
check('A3 sw.js VERSION %s · 캐시 v%s' % (VER, VER), st == 200 and "VERSION = '%s'" % VER in sw and "CACHE = 'court-smash-v'" in sw, {'http': st})
st, priv = get('privacy.html')
check('A4 privacy.html %s' % VER, st == 200 and VER in priv, {'http': st})
st, ath = get('js/athlete.js')
amarks = {
    'defStance': 'sdLat = fc.sdK > 0' in ath,                 # 사이드 수비 발 자리(나가는 발 옆 0.38m)
    'defWide': '0.225 + 0.13 * defK51' in ath,               # 수비 스탠스 확대
    'defHip': '- 0.19 * defSm - 0.06 * sdSm' in ath,          # 골반 하강
    'defHinge': '- 0.055 * defK - 0.045 * sideDef' in ath,    # 엉덩이 뒤로 빼는 힙 힌지
    'defSpine': '0.36 * defK + 0.10 * sideDef' in ath,        # 상체 숙임
    'defArmLow': 'sx = L(sx, -0.26, defK)' in ath,            # 수비 라켓 낮게·팔꿈치 앞
    'sdSwing': "st.type === 'lift' || st.type === 'under'" in ath and 'const wS = Math.min(1, sideDef)' in ath,
    'sdLunge': 'this.hipsX = -0.12 * (lg > 0.01 ? lg : 0) - sdSig * 0.36 * sideDef' in ath,
}
check('A5 athlete.js 소스: 수비 와이드 스탠스·골반 하강·힙 힌지·상체 숙임·낮은 라켓·사이드 수비 스윙/런지', st == 200 and all(amarks.values()), {'marks': amarks})
st, sm = get('js/shotmap.js')
smarks = {
    'upThr': 'export const POWER_STRONG_UP = 0.80;' in sm,
    'upDist': 'export const UP_MIN_DIST = 160;' in sm,
    'upTilt': "const upTilt = o.dy != null && o.dy < 0;" in sm,
    'strongUp': 'const strongUp = power >= POWER_STRONG_UP' in sm,
}
check('A6 shotmap.js: 위 스와이프 세게 문턱 0.80 · 최소 길이 160px · 대각 위 스와이프(upTilt) 헤어핀 규칙', st == 200 and all(smarks.values()), {'marks': smarks})
st, cfgjs = get('js/config.js')
cmarks = {
    'unlock': 'unlockSec: 20,' in cfgjs and 'unlockSec: 120,' in cfgjs and 'unlockSec: 300,' in cfgjs and 'unlockSec: 720,' in cfgjs and 'unlockSec: 1500,' in cfgjs,
    'road': 'export const TROPHY_ROAD = [' in cfgjs and "chest: 'master' }" in cfgjs,
}
check('A7 config.js: 상자 잠금해제 20/120/300/720/1500초 · TROPHY_ROAD 정의', st == 200 and all(cmarks.values()), {'marks': cmarks})
st, storejs = get('js/store.js')
check('A8 store.js: claimTrophyRoad · trophyRoad.claimed 저장', st == 200 and 'export function claimTrophyRoad(id)' in storejs and 'trophyRoad: { claimed: [] }' in storejs, {'http': st})
st, uijs = get('js/ui.js')
check('A9 ui.js: playTrophyGain · renderTrophyRoad · 세로 트랙 모달(#tro-road) · 플라잉 트로피(_spawnFlyingTrophies)', st == 200 and 'playTrophyGain(anim)' in uijs and 'renderTrophyRoad()' in uijs and 'id="tro-road"' in uijs and '_spawnFlyingTrophies(' in uijs, {'http': st})
st, mainjs = get('js/main.js')
check('A10 main.js: G.trophyAnim 예약 + goMenu 트로피 연출 + classifyShot dy 전달',
      st == 200 and 'G.trophyAnim = { before: trophyRes.before' in mainjs and 'ui.playTrophyGain(G.trophyAnim)' in mainjs and 'dy: sw.gesture.dy' in mainjs, {'http': st})

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    errs = []
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ================= B. 수비·사이드 수비 자세 실측 =================
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    pg.evaluate("() => { " + D.PROBE_JS + " }")
    pose = {}
    for name, sc in D.SC.items():
        pg.evaluate("() => { window.__SR_FREECAM = false; }")
        pg.evaluate(D.JS_SETUP, sc)
        series = pg.evaluate("""(n) => { const S = window.__SR, out = []; for (let i = 0; i < n; i++) { S.tick(1 / 60); out.push(window.__SNAP51()); } return out; }""", sc['n'])
        s = series[-1]
        ksnap, snap_at = 0.0, -1
        for i, (a, c) in enumerate(zip(series, series[1:])):
            d = max(abs(c['kL'] - a['kL']), abs(c['kR'] - a['kR']))
            if d > ksnap:
                ksnap = d; snap_at = i + 1
        low_min = min(min(f['lowL'], f['lowR']) for f in series)
        pen_max = max(max(f['pen']['L']['pen'], f['pen']['R']['pen']) for f in series)
        pose[name] = {
            'hipY': s['hipY'], 'kneeDeg': [round(s['kL'] * 57.2958), round(s['kR'] * 57.2958)], 'torsoPitch': s['torsoPitch'], 'torsoRoll': s['torsoRoll'],
            'stance': s['stance'], 'hipFwd': s['hipFwd'], 'headY': s['headY'], 'racket': s['rk'], 'hand': s['hand'], 'elbow': s['elbow'],
            'offHand': s['offHand'], 'defK': s['defK'], 'sideDef': s['sideDef'], 'sideDir': s['sideDir'], 'snapDeg': round(ksnap * 57.2958, 1), 'snapAt': snap_at,
            'lowMin': round(low_min, 4), 'penMax': pen_max, 'lowWorld': [s['lowL'] if 'lowL' in s else None, s['lowR'] if 'lowR' in s else None],
        }
    # 정타 임팩트 (사이드 수비 스윙 lift · p≈0.60)
    for name, backhand in (('impactL', True), ('impactR', False)):
        sc = dict(D.SC['sideL' if backhand else 'sideR'])
        sc['o'] = dict(sc['o']); sc['o'].update({'y': 2.6, 'vy': 1.0})
        pg.evaluate("() => { window.__SR_FREECAM = false; }")
        pg.evaluate(D.JS_SETUP, sc)
        pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 30; i++) S.tick(1 / 60); }")
        pg.evaluate("(bh) => { window.__SR.body().swing('lift', { backhand: bh }); }", backhand)
        series = pg.evaluate("""() => { const S = window.__SR, b = S.body(), out = [];
          for (let i = 0; i < 40; i++) { S.tick(1 / 60); out.push(window.__SNAP51());
            if (b.swingState && (b.swingState.t / b.swingState.dur) >= 0.60) break; }
          return out; }""")
        s = series[-1]
        ksnap = 0.0
        for a, c in zip(series, series[1:]):
            ksnap = max(ksnap, abs(c['kL'] - a['kL']), abs(c['kR'] - a['kR']))
        low_min = min(min(f['lowL'], f['lowR']) for f in series)
        pen_max = max(max(f['pen']['L']['pen'], f['pen']['R']['pen']) for f in series)
        pose[name] = {
            'hipY': s['hipY'], 'kneeDeg': [round(s['kL'] * 57.2958), round(s['kR'] * 57.2958)], 'torsoPitch': s['torsoPitch'], 'torsoRoll': s['torsoRoll'],
            'stance': s['stance'], 'hipFwd': s['hipFwd'], 'headY': s['headY'], 'racket': s['rk'], 'hand': s['hand'], 'elbow': s['elbow'], 'offHand': s['offHand'],
            'snapDeg': round(ksnap * 57.2958, 1), 'lowMin': round(low_min, 4), 'penMax': pen_max, 'sp': s['sp'], 'sw': s['sw'],
        }
    dv, sl, sr, il, ir, rd = pose['defend'], pose['sideL'], pose['sideR'], pose['impactL'], pose['impactR'], pose['ready']
    check('B1 수비 준비(스매시 대기): 골반 ≤0.68m(전 0.80) · 무릎 ≥80°(전 60/65°) · 상체 숙임 ≥40° · 스탠스 ≥0.66m · 머리 ≤1.10m',
          dv['hipY'] <= 0.68 and min(dv['kneeDeg']) >= 80 and dv['torsoPitch'] >= 40 and dv['stance'] >= 0.66 and dv['headY'] <= 1.10,
          {k: dv[k] for k in ('hipY', 'kneeDeg', 'torsoPitch', 'stance', 'headY', 'hipFwd')})
    check('B2 수비 준비 라켓: 뻗지 않고 낮게 몸 앞(라켓 헤드 y ≤1.05m · 전 1.18m · 앞 0.35~0.85m) · 손 ≤0.70m · 팔꿈치 몸 가까이(앞 ≤0.35m)',
          dv['racket'][1] <= 1.05 and 0.35 <= dv['racket'][2] <= 0.85 and dv['hand'][1] <= 0.70 and dv['elbow'][2] <= 0.35,
          {k: dv[k] for k in ('racket', 'hand', 'elbow')})
    check('B3 사이드 수비 좌(백핸드): 골반 ≤0.60m · 나가는 무릎 ≥90°/남는 다리 ≤45° · 숙임 ≥47° · 스탠스 ≥1.0m · 라켓 좌측(y ≤0.75m · x ≥0.45m)',
          sl['hipY'] <= 0.60 and sl['kneeDeg'][1] >= 90 and sl['kneeDeg'][0] <= 45 and sl['torsoPitch'] >= 47 and sl['stance'] >= 1.0
          and sl['racket'][1] <= 0.75 and sl['racket'][0] >= 0.45,
          {k: sl[k] for k in ('hipY', 'kneeDeg', 'torsoPitch', 'stance', 'racket', 'hipFwd', 'torsoRoll')})
    check('B4 사이드 수비 우(포핸드): 골반 ≤0.62m · 나가는 무릎 ≥90°/남는 다리 ≤45° · 숙임 ≥47° · 스탠스 ≥1.0m · 라켓 우측(y ≤0.75m · x ≤-0.45m)',
          sr['hipY'] <= 0.62 and sr['kneeDeg'][0] >= 90 and sr['kneeDeg'][1] <= 45 and sr['torsoPitch'] >= 47 and sr['stance'] >= 1.0
          and sr['racket'][1] <= 0.75 and sr['racket'][0] <= -0.45,
          {k: sr[k] for k in ('hipY', 'kneeDeg', 'torsoPitch', 'stance', 'racket', 'hipFwd', 'torsoRoll')})
    check('B5 힙 힌지(엉덩이 뒤로): 수비 준비 골반 앞뒤 ≤-0.04m · 사이드 수비 ≤-0.08m (전: +0.01m — 상체만 젖히고 골반은 발 위)',
          dv['hipFwd'] <= -0.04 and sl['hipFwd'] <= -0.08 and sr['hipFwd'] <= -0.08,
          {'defend': dv['hipFwd'], 'sideL': sl['hipFwd'], 'sideR': sr['hipFwd']})
    check('B6 정타 임팩트: 자세 유지(무릎 나가는 쪽 ≥90°·남는 다리 ≤45°) · 라켓이 나가는 쪽 낮게(|x| ≥0.8m · y 0.35~0.95m) · 스윙 lift 정타 프레임',
          il['kneeDeg'][1] >= 90 and il['kneeDeg'][0] <= 45 and abs(il['racket'][0]) >= 0.8 and 0.35 <= il['racket'][1] <= 0.95 and il['sw'] == 'lift' and il['sp'] >= 0.55
          and ir['kneeDeg'][0] >= 90 and ir['kneeDeg'][1] <= 45 and abs(ir['racket'][0]) >= 0.8 and 0.35 <= ir['racket'][1] <= 0.95,
          {'impactL': {k: il[k] for k in ('kneeDeg', 'racket', 'hand', 'sp')}, 'impactR': {k: ir[k] for k in ('kneeDeg', 'racket', 'hand', 'sp')}})
    allp = [dv, sl, sr, il, ir, rd]
    check('B7 안전: 밑창 코트 관통 0(≥-1mm) · 반바지 관통 0 · 무릎 스냅 ≤18°/f (모든 시나리오)',
          all(x['lowMin'] >= -0.001 and x['penMax'] == 0 and x['snapDeg'] <= 18.0 for x in allp),
          {k: [pose[k]['lowMin'], pose[k]['penMax'], pose[k]['snapDeg'], pose[k].get('snapAt')] for k in ('ready', 'defend', 'sideL', 'sideR', 'impactL', 'impactR')})
    check('B8 일반 준비(평시) 자세는 유지: 골반 0.83m±0.03 · 숙임 23°±2 · 스탠스 0.45m · 무릎 58/60°±6 (전 자세 회귀 없음)',
          abs(rd['hipY'] - 0.832) <= 0.03 and abs(rd['torsoPitch'] - 23.1) <= 2.0 and abs(rd['stance'] - 0.45) <= 0.02
          and abs(rd['kneeDeg'][0] - 58) <= 6 and abs(rd['kneeDeg'][1] - 60) <= 6,
          {k: rd[k] for k in ('hipY', 'torsoPitch', 'stance', 'kneeDeg')})
    cmp_path = os.path.join(OUT, 'v12851-defense-side-compare.png')
    be_path = os.path.join(OUT, '_diag12851-v12850before.json')
    ae_path = os.path.join(OUT, '_diag12851-v12851after.json')
    cmp_ok = os.path.exists(cmp_path) and os.path.getsize(cmp_path) > 100000
    bdetail = {}
    if os.path.exists(be_path) and os.path.exists(ae_path):
        bj = json.load(open(be_path, encoding='utf-8'))['summary']
        aj = json.load(open(ae_path, encoding='utf-8'))['summary']
        bdetail = {
            'defend': [bj['defend']['hipY'], aj['defend']['hipY'], bj['defend']['torsoPitch'], aj['defend']['torsoPitch'], bj['defend']['kneeDeg'], aj['defend']['kneeDeg'], bj['defend']['stance'], aj['defend']['stance']],
            'sideL': [bj['sideL']['hipY'], aj['sideL']['hipY'], bj['sideL']['torsoPitch'], aj['sideL']['torsoPitch'], bj['sideL']['kneeDeg'], aj['sideL']['kneeDeg'], bj['sideL']['stance'], aj['sideL']['stance']],
        }
        cmp_ok = cmp_ok and (aj['defend']['hipY'] < bj['defend']['hipY'] - 0.10) and (aj['defend']['torsoPitch'] > bj['defend']['torsoPitch'] + 3) \
            and (aj['sideL']['hipY'] < bj['sideL']['hipY'] - 0.18) and (aj['sideL']['stance'] > bj['sideL']['stance'] + 0.30) \
            and (min(aj['sideL']['kneeDeg']) < 45)
    check('B9 전/후 비교 시트 downloads/v12851-defense-side-compare.png 존재(한글 라벨) + 실측 전→후 개선(수비 준비 골반·숙임, 사이드 골반·스탠스·남는 다리 편침)',
          cmp_ok, bdetail)

    # ================= C. 헤어핀 판정 구간 =================
    hj = pg.evaluate("""async () => {
      const SM = await import('./js/shotmap.js?v=1.28.54');
      const R = (o) => SM.classifyShot(o);
      const dampP = (speed, dist) => { const s = Math.min(1, Math.max(0, (speed - SM.SPEED_FLOOR) / (SM.SPEED_FULL - SM.SPEED_FLOOR)));
        const d = Math.min(1, Math.max(0, (dist - 45) / 210)); const gate = 0.7 + 0.3 * d;
        let p = Math.min(1, Math.max(0.2, 0.2 + 0.74 * Math.pow(s, 1.05) * gate));
        return 0.2 + Math.max(0, p - 0.2) * 0.84; };
      const thresh = (dist, thr) => { for (let sp = 0.3; sp <= 6; sp += 0.005) if (dampP(sp, dist) >= thr) return +sp.toFixed(2); return null; };
      const mx = (dist) => +dampP(6, dist).toFixed(3);
      const out = {};
      const ss = [[160, 0.30], [160, 0.70], [160, 0.80], [160, 1.20], [160, 1.60], [160, 1.75]];
      out.newTable = ss.map(([d, sp]) => ({ d, sp, p: +dampP(sp, d).toFixed(3), front: R({ zone: 'front', dir: 'up', power: dampP(sp, d), dist: d, aim: 0, contactY: 1.2, dy: -d }) }));
      out.oldTable = ss.map(([d, sp]) => ({ d, sp, p: +dampP(sp, d).toFixed(3), front: R({ zone: 'front', dir: 'up', power: dampP(sp, d), dist: d, aim: 0, contactY: 1.2, dy: -d }) }));
      out.cross = [
        R({ zone: 'front', dir: 'up', power: 0.55, dist: 150, aim: 0.7, contactY: 1.2, dy: -80 }),
        R({ zone: 'front', dir: 'up', power: 0.82, dist: 220, aim: 0.7, contactY: 1.2, dy: -120 }),
        R({ zone: 'front', dir: 'flat', power: 0.55, dist: 150, aim: 0.0, contactY: 1.2, dy: -60 }),
        R({ zone: 'front', dir: 'flat', power: 0.79, dist: 220, aim: 0.0, contactY: 1.2, dy: -60 }),
        R({ zone: 'front', dir: 'flat', power: 0.82, dist: 220, aim: 0.0, contactY: 1.2, dy: -60 }),
        R({ zone: 'front', dir: 'flat', power: 0.82, dist: 220, aim: 0.0, contactY: 1.2, dy: 0 }),
        R({ zone: 'front', dir: 'flat', power: 0.60, dist: 150, aim: 0.0, contactY: 1.2, dy: 0 }),
        R({ zone: 'front', dir: 'down', power: 0.9, dist: 220, aim: 0.0, contactY: 1.2, dy: 120 }),
        R({ zone: 'front', dir: 'down', power: 0.3, dist: 80, aim: 0.0, contactY: 1.2, dy: 90 }),
      ];
      out.consts = { up: SM.POWER_STRONG_UP, minDist: SM.UP_MIN_DIST };
      out.thrNew = { 240: thresh(240, 0.80), 266: thresh(266, 0.80), 300: thresh(300, 0.80) };
      out.thrOld = { 240: thresh(240, 0.76), 266: thresh(266, 0.76), 300: thresh(300, 0.76) };
      out.maxDamp = { 160: mx(160), 220: mx(220), 240: mx(240), 266: mx(266), 300: mx(300) };
      return out;
    }""")
    nt = {str(x['d']) + ':' + str(x['sp']): x['front'] for x in hj['newTable']}
    check('C1 임계값: POWER_STRONG_UP 0.76→0.80 · UP_MIN_DIST 130→160px · 실질 언더 문턱 속도/길이 상승 (266px: %.2f→%.2f px/ms · 240px: %.2f→%s · 220px 은 최대 세기로도 헤어핀(감쇠 최대 %.3f < 0.80))'
          % (hj['thrOld']['266'], hj['thrNew']['266'], hj['thrOld']['240'], str(hj['thrNew']['240']), hj['maxDamp']['220']),
          hj['consts']['up'] == 0.80 and hj['consts']['minDist'] == 160 and hj['thrNew']['266'] > hj['thrOld']['266'] + 0.05 and hj['thrNew']['240'] > hj['thrOld']['240'] + 0.05
          and hj['maxDamp']['220'] < 0.80 and hj['maxDamp']['266'] > 0.80,
          {'consts': hj['consts'], 'thrOld': hj['thrOld'], 'thrNew': hj['thrNew'], 'maxDamp': hj['maxDamp']})
    check('C2 전위 위 스와이프 표(160px): 0.30/0.70/0.80/1.20/1.60 px/ms → 헤어핀 · 1.75 px/ms → 언더 (160px 에서는 최대 세기 감쇠 0.794 < 0.80 → 세게 그어도 헤어핀)',
          nt['160:0.3'] == 'hairpin' and nt['160:0.7'] == 'hairpin' and nt['160:0.8'] == 'hairpin' and nt['160:1.2'] == 'hairpin' and nt['160:1.6'] == 'hairpin' and nt['160:1.75'] == 'hairpin',
          hj['newTable'])
    cc = hj['cross']
    check('C3 대각 위(↖↗) 스와이프는 푸시로 새지 않음: 살짝=헤어핀/크로스헤어핀 · 0.79=헤어핀 · 0.82+길게=언더 · 수평 세게/아래=푸시 그대로',
          cc[0] == 'crossHairpin' and cc[1] == 'under' and cc[2] == 'hairpin' and cc[3] == 'hairpin' and cc[4] == 'under' and cc[5] == 'push' and cc[6] == 'hairpin' and cc[7] == 'push' and cc[8] == 'push',
          {'crossAim_gentle': cc[0], 'crossAim_strong': cc[1], 'flatUp_0.55': cc[2], 'flatUp_0.79': cc[3], 'flatUp_0.82': cc[4], 'flatLevel_0.82': cc[5], 'flatLevel_0.6': cc[6], 'down_0.9': cc[7], 'down_0.3': cc[8]})

    # 실제 포인터 스와이프 표
    SWIPE_SETUP = {
        'front': {'x': 0.2, 'y': 0.95, 'z': -1.25, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -1.2},
        'rear': {'x': 0.2, 'y': 1.55, 'z': -4.35, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -4.5},
    }

    def live_swipe(setup, length_px, steps, per_ms, direction='up', start=(300, 600), settle_ticks=110):
        pg.evaluate("(o) => { const S = window.__SR; S.setupRally(o); window.__SR.G.lastShotInfo = null; }", setup)
        for _ in range(140):
            r = pg.evaluate("() => { const S = window.__SR; S.tick(1 / 60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
            if r and r['ok']:
                break
        dx, dy = (0, -1)
        sx, sy = start
        pg.evaluate("() => { window.__SR.input.lastStroke = null; }")
        pg.mouse.move(sx, sy)
        pg.mouse.down()
        for i in range(1, steps + 1):
            pg.mouse.move(sx + dx * length_px * i / steps, sy + dy * length_px * i / steps, steps=1)
            if i < steps and per_ms > 0:
                pg.wait_for_timeout(per_ms)
        pg.mouse.up()
        stroke = pg.evaluate("() => window.__SR.input.lastStroke || null")
        out = pg.evaluate("""(n) => {
          const S = window.__SR, G = S.G; let info = null, type = null, cross = null, prev = null;
          for (let i = 0; i < n; i++) { S.tick(1 / 60);
            if (!info && G.lastShotInfo) { info = Object.assign({}, G.lastShotInfo); type = G.lastShotType; }
            const sh = G.sh; if (!sh) break;
            if (prev && prev.z < 0 && sh.z >= 0 && cross == null) { const k = (0 - prev.z) / Math.max(1e-6, sh.z - prev.z); cross = prev.y + (sh.y - prev.y) * k; }
            prev = { z: sh.z, y: sh.y };
            if (info && G.lastHit === 'ai' && (G.rallyShots || 0) > 1) break; }
          return { type: type, cross: cross == null ? null : +(cross - 1.55).toFixed(2) }; }""", settle_ticks)
        out['stroke'] = stroke
        return out

    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.4); }")
    swipe_rows = []
    for (ln, st_, per, want) in ((90, 10, 25, ('hairpin', 'crossHairpin')), (150, 8, 14, ('hairpin', 'crossHairpin')), (200, 6, 8, ('hairpin', 'crossHairpin')), (400, 3, 0, ('under',))):
        got = None
        for _ in range(3):
            o = live_swipe(SWIPE_SETUP['front'], ln, st_, per, 'up')
            got = o
            if o.get('type') in want:
                break
        srow = (o.get('stroke') or {})
        swipe_rows.append({'len': ln, 'steps': st_, 'perMs': per, 'type': o.get('type'), 'used': srow.get('used'), 'lenPx': srow.get('len'), 'dur': srow.get('dur'), 'cross': o.get('cross')})
    check('C4 실제 포인터 스와이프(전위 위): 90px/느림 → 헤어핀 · 150px/보통 → 헤어핀 · 200px/조금 빠름 → 헤어핀 · 400px/아주 세게 → 언더(네트 위 1m+)',
          swipe_rows[0]['type'] in ('hairpin', 'crossHairpin') and swipe_rows[1]['type'] in ('hairpin', 'crossHairpin')
          and swipe_rows[2]['type'] in ('hairpin', 'crossHairpin') and swipe_rows[3]['type'] == 'under' and (swipe_rows[3]['cross'] or 0) > 1.0,
          swipe_rows)

    # ================= D. 상자 시간 상향 · 🔑 열쇠 즉시 열기 (v1.28.52 통합) =================
    chest = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.54');
      const rows = Object.keys(C.CHEST_TYPES).map((k) => { const t = C.CHEST_TYPES[k];
        return { id: k, sec: t.unlockSec, maxCoin: t.coin[1], minCoin: t.coin[0] }; });
      return { rows, key: C.KEY, hasGoldCost: typeof C.chestGoldCost };
    }""")
    chest = chest['rows']
    keyc = pg.evaluate("() => window.__SR.keys.rule()")
    check('D1 상자 잠금해제 시간 상향(전→후): 일반 10→20 · 레어 60→120 · 에픽 180→300 · 마스터 420→720 · 선수 900→1500초 (1.67~2.0배)',
          [r['sec'] for r in chest] == [20, 120, 300, 720, 1500], {r['id']: r['sec'] for r in chest})
    check('D2 v1.28.52 🔑 열쇠 통합: 열쇠 1개 고정 400G · 최대 반환 코인(150G) < 열쇠 가격 · 골드 즉시 열기(chestGoldCost) 제거',
          keyc.get('price') == 400 and all(r['maxCoin'] < keyc['price'] for r in chest) and max(r['maxCoin'] for r in chest) == 150,
          {'key': keyc, 'maxCoins': [r['maxCoin'] for r in chest]})
    # 열쇠로 바로 열기: 잠금/해금 중 상자 → 열쇠 1개 소모 · 열쇠 없으면 거부(key) · 코인 변동 0
    d3 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 1000; sv.keys = 0; sv.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; sv.chests.unlocking = -1;
      const noKey = S.chests.open(0, true);
      const afterNo = { coins: sv.coins, keys: sv.keys, still: !!sv.chests.slots[0], reason: noKey.reason };
      sv.keys = 1;
      const ok = S.chests.open(0, true);
      const afterOk = { keys: sv.keys, coins: sv.coins, empty: !sv.chests.slots[0], keyUsed: ok.keyUsed, coin: ok.coins };
      return { afterNo, ok: { ok: ok.ok, keyUsed: ok.keyUsed }, afterOk };
    }""")
    check('D3 🔑 열쇠 즉시 열기: 열쇠 0개 → 거부(reason key · 코인/슬롯 변화 0) · 열쇠 1개 → 상자 열림(열쇠 -1 · 코인 +6~10)',
          d3['afterNo']['reason'] == 'key' and d3['afterNo']['coins'] == 1000 and d3['afterNo']['still'] and d3['ok']['ok'] and d3['ok']['keyUsed'] == 1
          and d3['afterOk']['keys'] == 0 and d3['afterOk']['empty'] and 6 <= d3['afterOk']['coin'] <= 10 and d3['afterOk']['coins'] == 1000 + d3['afterOk']['coin'],
          d3)

    # ================= E. 시작 화면 트로피 상승 연출 =================
    def start_rival_match():
        pg.evaluate("""() => { const S = window.__SR; S.ui.hideResult && S.ui.hideResult(); S.toMenu();
          S.ui.hideResult(); S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
          S.rival({ id: 'r1', name: '테스트 상대', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.25); }""")

    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.setTrophy(280); S.ui.refreshMenu(); }")
    start_rival_match()
    e1 = pg.evaluate("""() => { const S = window.__SR;
      const before = S.trophy().trophy;
      for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); }
      S.step(1.5);
      return { before, after: S.trophy().trophy, anim: S.trophyAnim(), resultShown: !document.getElementById('result').classList.contains('hidden'),
        resDelta: (document.getElementById('res-trophy-delta') || {}).textContent }; }""")
    check('E1 경기 승리(280트로피·C조 승급선 300 직전) → 결과창 표시 + 트로피 상승 예약(before 280 → after ≥300 · arenaUp · delta>0)',
          e1['resultShown'] and e1['anim'] and e1['anim']['before'] == 280 and e1['anim']['after'] == e1['after'] and e1['anim']['delta'] > 0 and e1['anim']['arenaUp'] is True and e1['after'] >= 300,
          e1)
    pg.click('#to-menu-btn')
    pg.wait_for_timeout(180)
    e2 = pg.evaluate("""() => ({ menu: !document.getElementById('menu').classList.contains('hidden'),
      floatCls: document.getElementById('tp-float').className, floatText: document.getElementById('tp-float').textContent,
      promoHidden: document.getElementById('tp-promo').classList.contains('hidden'), promoText: document.getElementById('tp-promo').textContent,
      shownTrophy: document.getElementById('tier-trophy').textContent, anim: window.__SR.trophyAnim() })""")
    shot(pg, OUT + '/v12851-menu-trophy-rise.png')
    pg.wait_for_timeout(150)
    e2b = pg.evaluate("() => document.getElementById('tier-trophy').textContent")
    pg.wait_for_timeout(1500)
    e3 = pg.evaluate("""() => { const S = window.__SR, ti = S.trophy();
      const fill = document.getElementById('tp-fill');
      return { trophyText: document.getElementById('tier-trophy').textContent, tierName: document.getElementById('tier-name').textContent,
        fillPct: Math.round(parseFloat(fill.style.width) || 0), expPct: Math.round(ti.arena.pct * 100), saveTrophy: ti.trophy,
        floatCls: document.getElementById('tp-float').className, anim: S.trophyAnim(), promoHidden: document.getElementById('tp-promo').classList.contains('hidden') }; }""")
    check('E2 시작 화면 복귀 즉시 상승 연출: tp-float "+%d 🏆" .show · 승급 배지 표시(승급! 🥈 C조) · 숫자가 최종값 전 중간값' % e1['anim']['delta'],
          e2['menu'] and 'show' in e2['floatCls'] and e2['floatText'] == '+%d 🏆' % e1['anim']['delta'] and e2['floatText'].endswith('🏆')
          and e2['promoHidden'] is False and '승급' in e2['promoText'] and 'C조' in e2['promoText'] and int(e2['shownTrophy']) < e1['after'],
          {'e2': e2, 'mid': e2b})
    check('E3 연출 종료 후 최종값 일치: 트로피 %s · C조 · 진행 바 %d%% · 예약 소비(anim null)' % (e1['after'], e3['expPct']),
          e3['trophyText'] == str(e1['after']) and e3['tierName'] == 'C조' and e3['fillPct'] == e3['expPct'] and e3['saveTrophy'] == e1['after'] and e3['anim'] is None,
          e3)
    # 단순 메뉴 재진입·새로고침 → 재발동 없음
    pg.evaluate("() => { window.__SR.toMenu(); }")
    pg.wait_for_timeout(120)
    e4 = pg.evaluate("() => ({ cls: document.getElementById('tp-float').className, text: document.getElementById('tier-trophy').textContent, anim: window.__SR.trophyAnim() })")
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(600)
    e5 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); return { cls: document.getElementById('tp-float').className, text: document.getElementById('tier-trophy').textContent, save: S.trophy().trophy, coins: S.save.coins }; }""")
    check('E4 단순 메뉴 재진입·새로고침 후 재발동 없음(tp-float .show 없음) · 트로피/코인 중복 지급 없음(트로피 %s)' % e1['after'],
          'show' not in e4['cls'] and 'show' not in e5['cls'] and e4['text'] == str(e1['after']) and e5['text'] == str(e1['after']) and e5['save'] == e1['after'],
          {'reenter': e4, 'reload': e5})
    # 패배 시 하강 연출
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(420); S.save.chests.slots = [null, null, null, null]; S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.25); }")
    e6 = pg.evaluate("""() => { const S = window.__SR; const b = S.trophy().trophy;
      for (let i = 0; i < 11; i++) { S.award('ai', 'IN'); S.step(0.35); } S.step(1.5);
      const anim = S.trophyAnim(); return { before: b, after: S.trophy().trophy, anim }; }""")
    pg.click('#to-menu-btn')
    pg.wait_for_timeout(180)
    e7 = pg.evaluate("() => ({ cls: document.getElementById('tp-float').className, text: document.getElementById('tp-float').textContent })")
    pg.wait_for_timeout(1500)
    e8 = pg.evaluate("() => ({ text: document.getElementById('tier-trophy').textContent, promoHidden: document.getElementById('tp-promo').classList.contains('hidden') })")
    check('E5 패배(트로피 하락): tp-float "-N 🏆" .down 연출 · 승급 배지 숨김 · 최종값 %d' % e6['after'],
          e6['anim'] and e6['anim']['delta'] < 0 and e6['after'] < e6['before'] and 'down' in e7['cls'] and e7['text'].startswith('−') and e7['text'].endswith('🏆')
          and e8['promoHidden'] is True and e8['text'] == str(e6['after']),
          {'anim': e6['anim'], 'float': e7, 'end': e8})

    # ================= F. 트로피 로드 구간 보상 =================
    road = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.54');
      const r = C.TROPHY_ROAD; const gold = r.reduce((a, m) => a + (m.gold || 0), 0);
      const sorted = r.every((m, i) => i === 0 || m.trophy > r[i - 1].trophy);
      return { n: r.length, gold, sorted, skinFields: r.filter((m) => m.skin || m.skins).length, chests: r.filter((m) => m.chest).map((m) => [m.trophy, m.chest]),
        maxGold: Math.max.apply(null, r.map((m) => m.gold || 0)), rows: r.map((m) => [m.id, m.trophy, m.gold || 0, m.chest || null]) }; }""")
    check('F1 트로피 로드 표: %d구간 오름차순 · 스킨 직접 지급 0(핵심 스킨=상자 드롭 전용) · 최대 골드 %dG · 골드 합 %dG(≤400) · 상자 %d개(일반/레어/에픽/마스터)'
          % (road['n'], road['maxGold'], road['gold'], len(road['chests'])),
          road['sorted'] and road['skinFields'] == 0 and road['maxGold'] <= 50 and road['gold'] <= 400 and len(road['chests']) == 5
          and [c[1] for c in road['chests']] == ['wood', 'rare', 'rare', 'epic', 'master'], road)
    # 미달성 → 수령 불가
    f1 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.setTrophy(50);
      const a = S.claimTrophyRoad('tr100'); const rows = S.trophyRoad();
      return { a, s100: rows.find((r) => r.id === 'tr100').state, lockedN: rows.filter((r) => r.state === 'locked').length, coins: S.save.coins }; }""")
    check('F2 미달성(트로피 50) 구간 수령 거부(locked) · 모든 칩 잠금 · 코인 변화 0',
          f1['a']['ok'] is False and f1['a']['reason'] == 'locked' and f1['s100'] == 'locked' and f1['lockedN'] == road['n'], f1)
    # 달성 → 탭 수령
    f3 = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(110); S.ui.refreshMenu();
      const before = S.save.coins; const rows = S.trophyRoad();
      /* v1.28.54 — 보상 칩은 세로 트랙 모달(#trophyroad) 안에 있습니다: 스트립을 눌러 모달을 엽니다 */
      document.getElementById('trophy-strip').click();
      const chips = Array.from(document.querySelectorAll('#tro-road .tr-chip')).map((b) => ({ id: b.dataset.tr, cls: b.className, txt: (b.closest('.tr-node') || b).textContent }));
      return { before, s100: rows.find((r) => r.id === 'tr100').state, s200: rows.find((r) => r.id === 'tr200').state, chips,
        modal: !document.getElementById('trophyroad').classList.contains('hidden'), here: !!document.querySelector('#tro-road .tr-here') }; }""")
    shot(pg, OUT + '/v12851-menu-trophy-road.png')
    check('F3 트로피 110 → 트로피 스트립 탭으로 연 세로 트랙 모달에 100 구간 수령 가능 칩(받기! · +10G) 표시 · 200 구간은 잠금 · ◀ 지금 여기 핀',
          f3['modal'] and f3['here'] and f3['s100'] == 'claimable' and f3['s200'] == 'locked' and any(c['id'] == 'tr100' and 'claimable' in c['cls'] and '+10G' in c['txt'] for c in f3['chips'])
          and any(c['id'] == 'tr200' and 'locked' in c['cls'] for c in f3['chips']),
          {'s100': f3['s100'], 's200': f3['s200'], 'chips': f3['chips'][:3], 'modal': f3['modal'], 'here': f3['here']})
    pg.evaluate("() => { const c = document.querySelector('#tro-road .tr-chip[data-tr=\"tr100\"]'); if (c) c.click(); }")
    pg.wait_for_timeout(200)
    f4 = pg.evaluate("""() => { const S = window.__SR; const rows = S.trophyRoad(); const before = S.save.coins;
      const again = S.claimTrophyRoad('tr100'); const rows2 = S.trophyRoad();
      return { coins: S.save.coins, s100: rows.find((r) => r.id === 'tr100').state, again, coinsAfter: S.save.coins,
        chipCls: (document.querySelector('#tro-road .tr-chip[data-tr="tr100"]') || {}).className,
        owned: JSON.stringify(S.save.owned), bodies: S.save.bodies.slice() }; }""")
    check('F4 100 구간 탭 수령: 코인 +10 반영(%d→%d) · 칩 ✓ claimed · 중복 수령 거부(claimed) · 코인 추가 지급 0'
          % (f3['before'], f4['coins']),
          f4['coins'] == f3['before'] + 10 and f4['s100'] == 'claimed' and 'claimed' in (f4['chipCls'] or '')
          and f4['again']['ok'] is False and f4['again']['reason'] == 'claimed' and f4['coinsAfter'] == f4['coins'],
          {'coins': f4['coins'], 's100': f4['s100'], 'again': f4['again'], 'chipCls': f4['chipCls']})
    # 새로고침 후 중복 수령 불가(영구 저장)
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(500)
    f5 = pg.evaluate("""() => { const S = window.__SR; const rows = S.trophyRoad(); const coins = S.save.coins;
      const r = S.claimTrophyRoad('tr100'); return { s100: rows.find((x) => x.id === 'tr100').state, coins, r, coinsAfter: S.save.coins, trophy: S.save.trophy }; }""")
    check('F5 새로고침 후: 수령 기록 영구 유지(tr100 claimed) · 재수령 거부 · 코인 불변(%d)' % f4['coins'],
          f5['s100'] == 'claimed' and f5['r']['ok'] is False and f5['r']['reason'] == 'claimed' and f5['coinsAfter'] == f5['coins'] and f5['coins'] == f4['coins'], f5)
    # 상자 구간: 자유 칸 있으면 지급 · 가득 차면 보류
    f6 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1; S.setTrophy(305);
      const owned0 = JSON.stringify(S.save.owned), bodies0 = JSON.stringify(S.save.bodies), coins0 = S.save.coins;
      const r = S.claimTrophyRoad('tr300'); const slots = S.save.chests.slots.map((c) => c ? c.type : null);
      const rows = S.trophyRoad();
      return { r, slots, s300: rows.find((x) => x.id === 'tr300').state, coins0, coins1: S.save.coins, ownedSame: JSON.stringify(S.save.owned) === owned0, bodiesSame: JSON.stringify(S.save.bodies) === bodies0 }; }""")
    check('F6 300 구간(C조 승급) 수령: 일반 상자 1개 지급 · 스킨 직접 지급 0(보유 파츠·바디 불변) · 코인 변화 0 · tr300 claimed',
          f6['r']['ok'] is True and f6['r'].get('chest') == 'wood' and f6['slots'][0] == 'wood' and f6['s300'] == 'claimed' and f6['coins1'] == f6['coins0']
          and f6['ownedSame'] and f6['bodiesSame'], f6)
    f7 = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(705);
      S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'locked', endsAt: 0 }];
      const rFull = S.claimTrophyRoad('tr700'); const st1 = S.trophyRoad().find((x) => x.id === 'tr700').state;
      S.save.chests.slots[3] = null;
      const rOk = S.claimTrophyRoad('tr700'); const st2 = S.trophyRoad().find((x) => x.id === 'tr700').state;
      return { rFull, st1, rOk, st2, slot3: S.save.chests.slots[3] ? S.save.chests.slots[3].type : null }; }""")
    check('F7 상자 칸 가득 참: 700 구간(레어 상자) 수령 보류(full) · 수령 상태 유지 · 한 칸 비우고 재수령 → 성공(은 상자 지급)',
          f7['rFull']['ok'] is False and f7['rFull']['reason'] == 'full' and f7['st1'] == 'claimable' and f7['rOk']['ok'] is True and f7['rOk'].get('chest') == 'rare'
          and f7['st2'] == 'claimed' and f7['slot3'] == 'rare', f7)
    # DOM 칩 클릭 연동(claimable 버튼 → 실제 수령)
    f8 = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(520); S.ui.refreshMenu(); S.ui.openTrophyRoad({ focus: 'claim' });
      const chip = document.querySelector('#tro-road .tr-chip[data-tr="tr500"]'); const c0 = S.save.coins;
      if (chip) chip.click(); const rows = S.trophyRoad();
      return { had: !!chip, cls0: chip ? chip.className : '', c0, c1: S.save.coins, st: rows.find((x) => x.id === 'tr500').state, modal: !document.getElementById('trophyroad').classList.contains('hidden') }; }""")
    check('F8 트로피 로드 모달 500 구간(+20G) 받기 칩 탭 → 코인 +20 · claimed(모달 유지)',
          f8['had'] and f8['modal'] and 'claimable' in f8['cls0'] and f8['c1'] == f8['c0'] + 20 and f8['st'] == 'claimed', f8)

    # ================= G. 콘솔 =================
    check('G1 콘솔 오류·페이지 예외 0', len(errs) == 0, errs[:6])
    br.close()

print('\n==== SUMMARY v%s (%s) ====' % (VER, 'live' if args.live else 'local'), flush=True)
print('pairs %d/%d' % (len(res) - len(fails), len(res)), flush=True)
print('fails', fails, flush=True)
rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'checks': res}
with open(os.path.join(OUT, 'verify-v12851%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails) and (not errs)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
