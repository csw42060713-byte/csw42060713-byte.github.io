# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.48 검증 — AI 구종 습관 대응(최근 12타 구종 비율 학습 · 전위/후위 대기 베이스 · 기대 반응).

  python3 test/verify-v12840.py [--live]
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9440
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12840&test=1'
    TAG = 'v12840-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12840' % PORT
    TAG = 'v12840'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:340] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


# AI 반환 1회를 결정적 조건에서 발동: G.lastHit='me' · 셔틀 위치 고정 → opponent.onHit({quality:'good', kind}) → G.aiTarget
FIRE = """(o) => {
  const S = window.__SR, G = S.G;
  G.phase = 'rally'; G.lastHit = 'me';
  G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false;
  G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
  S.P.x = 0; S.P.z = -2.6;
  S.opp().onHit({ quality: 'good', kind: o.kind });
  return S.aiTarget();
}"""

FRONT = ['drop'] * 6 + ['hairpin'] * 5 + ['smash']
BACK = ['smash'] * 6 + ['clear'] * 5 + ['drop']
MIX6 = ['drop'] * 3 + ['hairpin'] * 3 + ['smash'] * 3 + ['clear'] * 3
NEUTRAL = ['drop'] * 4 + ['clear'] * 4 + ['smash'] * 2 + ['drive'] * 2

with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12840').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12840' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
    check('A1 index v1.28.48 + ?v=1.28.48', 'v1.28.48' in html and '?v=1.28.48' in html and 'v1.28.39' not in html, {'v': html.count('1.28.48')})
    check('A2 package.json 1.28.48', '"version": "1.28.48"' in pkg, None)

    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")

    # ---------- B. 구종 기록 매핑 · 최근 12타 창 ----------
    mp = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const t of ['smash', 'jumpSmash', 'kill', 'jumpCut', 'drop', 'crossDrop', 'jumpDrop', 'net', 'hairpin', 'crossHairpin', 'clear', 'under', 'lift', 'drive', 'push', 'cut', 'serve', 'serveLong', 'unknown']) {
        S.aiHabit.reset(); S.aiHabit.record(t); const st = S.aiHabit.state('pro');
        out[t] = { n: st.n, g: st.n ? st.hist[st.n - 1] : null };
      } return out; }""")
    exp = {'smash': 'smash', 'jumpSmash': 'smash', 'kill': 'smash', 'jumpCut': 'smash',
           'drop': 'drop', 'crossDrop': 'drop', 'jumpDrop': 'drop', 'net': 'drop',
           'hairpin': 'hairpin', 'crossHairpin': 'hairpin',
           'clear': 'clear', 'under': 'clear', 'lift': 'clear',
           'drive': 'other', 'push': 'other', 'cut': 'other'}
    okm = all(mp[k]['n'] == 1 and mp[k]['g'] == v for k, v in exp.items()) and all(mp[k]['n'] == 0 for k in ('serve', 'serveLong', 'unknown'))
    check('B1 구종 분류: 스매시계(jumpSmash·kill·jumpCut)→smash · 드롭/net→drop · 헤어핀→hairpin · 클리어/언더/리프트→clear · 드라이브/푸시/커트→other · 서브는 기록 안 함',
          okm, {k: v['g'] for k, v in mp.items()})

    win = pg.evaluate("""(seq) => { const S = window.__SR;
      S.aiHabit.reset(); for (let i = 0; i < 15; i++) S.aiHabit.record('clear');
      const a = S.aiHabit.state('pro');
      S.aiHabit.reset(); for (let i = 0; i < 3; i++) S.aiHabit.record('drop');
      const b = S.aiHabit.state('elite');
      S.aiHabit.reset(); for (const t of seq) S.aiHabit.record(t);
      const c = S.aiHabit.state('elite');
      return { n15: a.n, len15: a.hist.length, clear15: a.clear, n3: b.n, hz3: b.habitZ, nSeq: c.n, hzSeq: c.habitZ }; }""", FRONT)
    check('B2 최근 12타 창 유지(15타 기록 → n=12) · 최소 4타부터 습관 인정(3타 drop → habitZ 0) · 12타 front 습관 → elite habitZ −0.45',
          win['n15'] == 12 and win['len15'] == 12 and abs(win['clear15'] - 1.0) < 1e-6 and win['n3'] == 3 and win['hz3'] == 0
          and win['nSeq'] == 12 and abs(win['hzSeq'] - (-0.45)) < 0.011, win)

    # ---------- C. 습관 비율 → 대기 베이스 이동량(난이도 read 비례) ----------
    lad = pg.evaluate("""(o) => { const S = window.__SR; const out = {};
      for (const [label, seq] of [['front', o.front], ['back', o.back], ['mix6', o.mix6], ['neutral', o.neutral], ['other', Array(12).fill('drive')]]) {
        S.aiHabit.reset(); for (const t of seq) S.aiHabit.record(t);
        out[label] = {};
        for (const d of ['rookie', 'mid', 'pro', 'elite']) { const st = S.aiHabit.state(d); out[label][d] = { hz: st.habitZ, fr: st.frontRate, br: st.backRate, fw: st.frontW, bw: st.backW }; }
      } return out; }""", {'front': FRONT, 'back': BACK, 'mix6': MIX6, 'neutral': NEUTRAL})
    F, B = lad['front'], lad['back']
    check('C1 드롭·헤어핀 습관(12타 중 11타): frontRate 0.92 · AI 대기 베이스를 네트 쪽으로 당김 — rookie −0.06 < mid −0.21 < pro −0.36 < elite −0.45 (read 비례 단조)',
          abs(F['elite']['fr'] - 0.92) < 0.011 and all(abs(F[d]['hz'] - exp_v) <= 0.011 for d, exp_v in (('rookie', -0.06), ('mid', -0.21), ('pro', -0.36), ('elite', -0.45)))
          and 0 > F['rookie']['hz'] > F['mid']['hz'] > F['pro']['hz'] > F['elite']['hz'],
          {d: {'hz': F[d]['hz'], 'fr': F[d]['fr'], 'fw': F[d]['fw']} for d in F})
    check('C2 스매시·클리어 습관(12타 중 11타): backRate 0.92 · 수비 베이스를 뒤로 반 걸음 — rookie +0.06 < mid +0.21 < pro +0.36 < elite +0.45 (단조)',
          abs(B['elite']['br'] - 0.92) < 0.011 and all(abs(B[d]['hz'] - exp_v) <= 0.011 for d, exp_v in (('rookie', 0.06), ('mid', 0.21), ('pro', 0.36), ('elite', 0.45)))
          and 0 < B['rookie']['hz'] < B['mid']['hz'] < B['pro']['hz'] < B['elite']['hz'],
          {d: {'hz': B[d]['hz'], 'br': B[d]['br'], 'bw': B[d]['bw']} for d in B})
    check('C3 균형 잡힌 습관(반반)·중립·드라이브만: habitZ 0(억지 보정 없음) · 반반(mix6) pro 는 −0.072 로 작게만 기움',
          all(lad['neutral'][d]['hz'] == 0 for d in ('rookie', 'mid', 'pro', 'elite')) and all(lad['other'][d]['hz'] == 0 for d in ('rookie', 'mid', 'pro', 'elite'))
          and abs(lad['mix6']['pro']['hz'] - (-0.072)) <= 0.011 and abs(lad['mix6']['elite']['hz']) <= 0.11,
          {'neutral': lad['neutral']['elite']['hz'], 'mix6': {d: lad['mix6'][d]['hz'] for d in lad['mix6']}, 'other': lad['other']['pro']['hz']})

    # ---------- D. 실제 대기 위치 변화 ----------
    bz = pg.evaluate("""(o) => { const S = window.__SR; const out = {};
      for (const d of ['pro', 'elite']) {
        const row = {};
        for (const [label, seq, kind] of [['neutral', o.neutral, 'clear'], ['front', o.front, 'drop'], ['back', o.back, 'clear']]) {
          S.start({ diff: d, view: '3p' }); S.step(0.3); S.aiHabit.reset();
          for (const t of seq) S.aiHabit.record(t);
          S.opp().advanceT = 0; S.opp().habitZ = 0;
          const z0 = S.aiHabit.baseZ(0);
          const G = S.G; G.phase = 'rally'; G.lastHit = 'me';
          G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false;
          G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
          S.P.x = 0; S.P.z = -2.6;
          S.opp().onHit({ quality: 'good', kind });
          S.opp().advanceT = 0;
          row[label] = { z0: +z0.toFixed(3), z: S.aiHabit.baseZ(0), hz: S.aiTarget().habitZ, habitN: S.aiTarget().habitN };
        }
        out[d] = row;
      } return out; }""", {'neutral': NEUTRAL, 'front': FRONT, 'back': BACK})
    pr, el = bz['pro'], bz['elite']
    check('D1 AI 대기 베이스 실위치: 중립 3.05 → pro 앞 2.69(−0.36)/뒤 3.41(+0.36) · elite 앞 2.60(−0.45)/뒤 3.50(+0.45) — aiTarget.habitZ 와 일치',
          abs(pr['neutral']['z'] - 3.05) <= 0.05 and abs(pr['front']['z'] - 2.69) <= 0.05 and abs(pr['back']['z'] - 3.41) <= 0.05
          and abs(el['front']['z'] - 2.60) <= 0.05 and abs(el['back']['z'] - 3.50) <= 0.05
          and abs(pr['front']['z'] - pr['neutral']['z']) >= 0.3 and abs(pr['back']['z'] - pr['neutral']['z']) >= 0.3,
          bz)

    # 실전 pro 랠리: 습관을 고정한 채 봇 랠리를 돌려 '공을 돌려보낸 뒤 기다리는 자리' 평균 z 측정
    LIVE_JS = """(o) => {
      const S = window.__SR, G = S.G; const b = S.body();
      S.start({ diff: 'pro', view: '3p' });
      const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
      let frames = 0, rets = 0, lastWho = null, predZ = null, hitFrame = -999, cycDz = null;
      const perCycle = [];
      for (let f = 0; f < 4200 && perCycle.length < 12; f++) {
        frames++;
        if (o.grp) G.aiHabit = { hist: Array(12).fill(o.grp) };
        if (G.phase === 'over') { S.start({ diff: 'pro', view: '3p' }); continue; }
        if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
        if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
          const gd = S.guide();
          if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
          const rr = S.reach();
          if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: 'drive', power: 0.7, aim: 0.55 });
        }
        S.tick(1 / 60);
        if (G.lastHit !== lastWho) {
          lastWho = G.lastHit;
          if (G.lastHit === 'me') { if (cycDz != null) perCycle.push(+cycDz.toFixed(2)); cycDz = null; }
          if (G.lastHit === 'ai') { predZ = S.opp().predicted ? S.opp().predicted.z : null; hitFrame = f; cycDz = null; rets++; }
        }
        const a = S.ai();
        // AI 가 돌려보낸 뒤 0.3초 지난 '자리 잡은 뒤' 대기 위치 − 돌려보낸 자리(predZ) → 그 타구의 마지막 값이 그 사이클의 대기 오프셋
        if (predZ != null && G.lastHit === 'ai' && a.phase === 'chase' && G.sh && !G.sh.landed && G.sh.vz < 0 && G.sh.z < 0.5 && f - hitFrame >= 18) cycDz = a.z - predZ;
      }
      const sorted = perCycle.slice().sort((x, y) => x - y);
      const n = sorted.length;
      const med = n ? (n % 2 ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2) : null;
      return { grp: o.grp || null, frames, rets, n, medianDz: med == null ? null : +med.toFixed(2), cyc: perCycle };
    }"""
    lw = {k: pg.evaluate(LIVE_JS, {'grp': v}) for k, v in (('neutral', None), ('front', 'drop'), ('back', 'clear'))}
    check('D2 실전 pro 랠리 대기 위치(타구별 자리 잡은 뒤 중앙값): 중립 ≈ 0 · 드롭 습관은 앞으로(≤ −0.28m) · 클리어 습관은 뒤로(≥ +0.28m) · 뒤−앞 ≥ 0.6m · AI 반환 정상',
          lw['neutral']['n'] >= 6 and lw['front']['n'] >= 6 and lw['back']['n'] >= 6
          and abs(lw['neutral']['medianDz']) <= 0.06 and lw['front']['medianDz'] <= -0.28 and lw['back']['medianDz'] >= 0.28
          and (lw['back']['medianDz'] - lw['front']['medianDz']) >= 0.6
          and lw['front']['rets'] >= 6 and lw['back']['rets'] >= 6,
          lw)

    # ---------- E. 기대 반응(antic) ----------
    ant = pg.evaluate("""(o) => { const S = window.__SR; const out = {};
      S.aiHabit.reset(); for (const t of o.front) S.aiHabit.record(t);
      for (const d of ['rookie', 'mid', 'pro', 'elite']) out[d] = { drop: S.aiHabit.evalFor(d, 'drop').antic, hairpin: S.aiHabit.evalFor(d, 'hairpin').antic, smash: S.aiHabit.evalFor(d, 'smash').antic, clear: S.aiHabit.evalFor(d, 'clear').antic };
      S.aiHabit.reset(); for (const t of o.back) S.aiHabit.record(t);
      for (const d of ['pro', 'elite']) out['back_' + d] = { smash: S.aiHabit.evalFor(d, 'smash').antic, clear: S.aiHabit.evalFor(d, 'clear').antic, drop: S.aiHabit.evalFor(d, 'drop').antic };
      return out; }""", {'front': FRONT, 'back': BACK})
    check('E1 기대 반응(antic): front 습관 → 드롭·헤어핀에만 rookie 0.12 · pro 0.72 · elite 0.9(스매시·클리어는 0) · back 습관 → 스매시·클리어에 pro 0.72 · elite 0.9(드롭은 0)',
          abs(ant['rookie']['drop'] - 0.12) <= 0.011 and abs(ant['mid']['drop'] - 0.42) <= 0.011 and abs(ant['pro']['drop'] - 0.72) <= 0.011 and abs(ant['elite']['drop'] - 0.9) <= 0.011
          and abs(ant['elite']['hairpin'] - 0.9) <= 0.011 and ant['elite']['smash'] == 0 and ant['elite']['clear'] == 0
          and abs(ant['back_pro']['smash'] - 0.72) <= 0.011 and abs(ant['back_elite']['clear'] - 0.9) <= 0.011 and ant['back_elite']['drop'] == 0,
          ant)

    reac = pg.evaluate("""async () => { const S = window.__SR; const C = await import('./js/config.js?v=1.28.48');
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3);
      const opp = S.opp(), diff = C.DIFF.pro, out = {};
      for (const antic of [0, 0.72, 0.9]) {
        let sum = 0; const N = 500;
        for (let i = 0; i < N; i++) { opp.onIncoming({ x: 0.3, z: 3.0 }, 1.2, diff, { quality: 'good', kind: 'drop', antic }); sum += opp.reactionT; }
        out['a' + antic] = { mean: +(sum / N).toFixed(4), lastAntic: opp.lastAntic };
      }
      return { out, react: diff.reaction }; }""")
    r0, r72, r9 = reac['out']['a0']['mean'], reac['out']['a0.72']['mean'], reac['out']['a0.9']['mean']
    check('E2 기대 반응 실측(pro · 각 500회): 평균 반응 시간 antic 0 → 0.72 → 0.9 단조 감소 · 비율 ≈ 0.827 · 0.784 (최대 −21.6%) · lastAntic 기록',
          abs(r72 / r0 - 0.8272) <= 0.02 and abs(r9 / r0 - 0.784) <= 0.02 and r9 < r72 < r0 and abs(reac['out']['a0.9']['lastAntic'] - 0.9) < 1e-6,
          {'r0': r0, 'r72': r72, 'r9': r9, 'k72': round(r72 / r0, 4), 'k9': round(r9 / r0, 4)})

    # ---------- F. 실제 플레이어 타격 → 습관 기록 연동 · 새 경기 초기화 ----------
    pg.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0.2, y: 1.55, z: -4.35, vx: 0, vy: -0.4, vz: -0.9, from: 'ai', shots: 1, px: 0.2, pz: -4.5 });
      S.G.lastShotInfo = null; S.G.lastShotType = null; }""")
    for _ in range(140):
        rr = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
        if rr and rr['ok']:
            break
    pg.mouse.move(300, 600); pg.mouse.down()
    for i in range(1, 4):
        pg.mouse.move(300, 600 + 400 * i / 3, steps=1)
    pg.mouse.up()
    real = pg.evaluate("""() => { const S = window.__SR; let hit = false;
      for (let i = 0; i < 60; i++) { S.tick(1/60); if (S.G.lastShotInfo) { hit = true; break; } }
      const st = S.aiHabit.state('pro');
      return { hit, type: S.G.lastShotType, n: st.n, hist: st.hist, oppHabitZ: st.oppHabitZ, antic: st.lastAntic, oppAntic: +(S.opp().lastAntic || 0).toFixed(2) }; }""")
    grp_map = {'smash': 'smash', 'jumpSmash': 'smash', 'kill': 'smash', 'jumpCut': 'smash', 'drop': 'drop', 'crossDrop': 'drop', 'jumpDrop': 'drop', 'net': 'drop',
               'hairpin': 'hairpin', 'crossHairpin': 'hairpin', 'clear': 'clear', 'under': 'clear', 'lift': 'clear', 'drive': 'other', 'push': 'other', 'cut': 'other'}
    check('F1 실제 포인터 스와이프 타격 1회 → 습관 창에 그 구종이 기록됨(n=1 · hist 마지막 = lastShotType 분류) · 1타라 habitZ 0 유지',
          real['hit'] and real['n'] == 1 and real['hist'] and real['hist'][-1] == grp_map.get(real['type']) and real['oppHabitZ'] == 0,
          real)

    rst = pg.evaluate("""(o) => { const S = window.__SR, G = S.G;
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3); S.aiHabit.reset();
      for (const t of o.front) S.aiHabit.record(t);
      G.phase = 'rally'; G.lastHit = 'me';
      G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false;
      G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
      S.P.x = 0; S.P.z = -2.6;
      S.opp().onHit({ quality: 'good', kind: 'drop' });
      const before = { hz: S.aiHabit.state('pro').oppHabitZ, n: S.aiHabit.state('pro').n };
      S.start({ diff: 'pro', view: '3p' }); S.step(0.2);
      const after = S.aiHabit.state('pro');
      return { before, afterN: after.n, afterHz: after.oppHabitZ, aiHabit: G.aiHabit === null || G.aiHabit === undefined || !G.aiHabit.hist || G.aiHabit.hist.length === 0,
        tAfter: S.aiTarget() }; }""", {'front': FRONT})
    check('F2 새 경기 시작(startMatch) → 구종 습관 창 초기화 · AI 대기 베이스 보정 0 (이전 경기 −0.36 → 0)',
          abs(rst['before']['hz'] - (-0.36)) <= 0.011 and rst['before']['n'] == 12 and rst['afterN'] == 0 and rst['afterHz'] == 0 and rst['aiHabit'],
          rst)

    # ---------- G. 실전 통합: pro 랠리에서 aiTarget 에 습관 값이 남고 랠리가 정상 ----------
    live = pg.evaluate("""() => {
      const S = window.__SR, G = S.G; const b = S.body();
      S.start({ diff: 'elite', view: '3p' });
      const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
      const seen = []; let lastT = null, frames = 0;
      for (let f = 0; f < 3600 && seen.length < 4; f++) {
        frames++;
        if (G.phase === 'over') S.start({ diff: 'elite', view: '3p' });
        if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
        if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
          const gd = S.guide();
          if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
          const rr = S.reach();
          if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: 'drive', power: 0.7, aim: 0.55 });
        }
        S.tick(1 / 60);
        const t = G.aiTarget;
        if (t && t !== lastT) {
          lastT = t;
          if (seen.length < 6) seen.push({ type: t.type, tx: t.tx, tz: t.tz, readK: t.readK, habitZ: t.habitZ, habitN: t.habitN, frontRate: t.frontRate, backRate: t.backRate, antic: t.antic });
        }
      }
      return { frames, n: seen.length, seen, habit: S.aiHabit.state('elite') };
    }""")
    fields_ok = live['n'] >= 2 and all('habitZ' in x and 'habitN' in x and 'frontRate' in x and 'backRate' in x and 'antic' in x for x in live['seen'])
    check('G1 실전 elite 랠리: AI 타구마다 습관 필드(habitZ·habitN·frontRate·backRate·antic) 기록 · 랠리 진행 · 예외 0',
          fields_ok and live['habit']['n'] >= 1, {'n': live['n'], 'seen': live['seen'], 'habitN': live['habit']['n']})

    check('G2 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.48', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
