# -*- coding: utf-8 -*-
"""v1.28.40 AI 구종 습관 대응 프로브 — 기록·난이도 사다리·대기 베이스·기대 반응."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9444

FIRE = """(o) => {
  const S = window.__SR, G = S.G;
  G.phase = 'rally'; G.lastHit = 'me';
  G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false;
  G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
  S.P.x = o.px; S.P.z = o.pz;
  S.opp().onHit({ quality: 'good', kind: o.kind });
  return S.aiTarget();
}"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=ai40' % PORT, errs=errs)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")

    # 기록 매핑
    r = pg.evaluate("""() => { const S = window.__SR; S.aiHabit.reset();
      const out = {};
      for (const t of ['smash','jumpSmash','kill','jumpCut','drop','crossDrop','jumpDrop','net','hairpin','crossHairpin','clear','under','lift','drive','push','cut','serve','serveLong','xxx']) out[t] = S.aiHabit.record(t);
      out.state = S.aiHabit.state('pro');
      return out; }""")
    print('REC', json.dumps(r, ensure_ascii=False))

    # 창 크기 12
    r2 = pg.evaluate("""() => { const S = window.__SR; S.aiHabit.reset();
      for (let i = 0; i < 15; i++) S.aiHabit.record('clear');
      const st = S.aiHabit.state('pro');
      S.aiHabit.reset();
      for (let i = 0; i < 3; i++) S.aiHabit.record('drop');
      const st3 = S.aiHabit.state('elite');
      return { n: st.n, histLen: st.hist.length, clear: st.clear, n3: st3.n, hz3: st3.habitZ }; }""")
    print('WIN', json.dumps(r2, ensure_ascii=False))

    # 난이도 사다리
    for label, seq in [('FRONT', ['drop'] * 6 + ['hairpin'] * 5 + ['smash']),
                       ('BACK', ['smash'] * 6 + ['clear'] * 5 + ['drop']),
                       ('MIX6', ['drop'] * 3 + ['hairpin'] * 3 + ['smash'] * 3 + ['clear'] * 3),
                       ('NEUTRAL', ['drop'] * 4 + ['clear'] * 4 + ['smash'] * 2 + ['drive'] * 2),
                       ('OTHER', ['drive'] * 12)]:
        res = pg.evaluate("""(seq) => { const S = window.__SR; S.aiHabit.reset();
          for (const t of seq) S.aiHabit.record(t);
          const out = {};
          for (const d of ['rookie', 'mid', 'pro', 'elite']) { const st = S.aiHabit.state(d); out[d] = { hz: st.habitZ, fr: st.frontRate, br: st.backRate, fw: st.frontW, bw: st.backW, ad: S.aiHabit.evalFor(d, 'drop').antic, as: S.aiHabit.evalFor(d, 'smash').antic }; }
          return out; }""", seq)
        print(label, json.dumps(res, ensure_ascii=False))

    # baseZ 실제 반영
    base = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const d of ['pro', 'elite']) {
        S.start({ diff: d, view: '3p' }); S.step(0.3); S.aiHabit.reset();
        const z0 = S.aiHabit.baseZ(0);
        for (let i = 0; i < 12; i++) S.aiHabit.record(i < 2 ? 'smash' : (i % 2 ? 'drop' : 'hairpin'));
        const t = (() => { const G = S.G; G.phase = 'rally'; G.lastHit = 'me'; G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false; G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3; S.P.x = 0; S.P.z = -2.6; S.opp().onHit({ quality: 'good', kind: 'drop' }); return S.aiTarget(); })();
        const zFront = S.aiHabit.baseZ(0);
        S.start({ diff: d, view: '3p' }); S.step(0.3); S.aiHabit.reset();
        for (let i = 0; i < 12; i++) S.aiHabit.record(i < 2 ? 'drop' : (i % 2 ? 'smash' : 'clear'));
        const t2 = (() => { const G = S.G; G.phase = 'rally'; G.lastHit = 'me'; G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false; G.sh.serve = false; G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3; S.P.x = 0; S.P.z = -2.6; S.opp().onHit({ quality: 'good', kind: 'clear' }); return S.aiTarget(); })();
        const zBack = S.aiHabit.baseZ(0);
        const adv = S.opp().advanceT;
        out[d] = { z0: +z0.toFixed(3), zFront: +zFront.toFixed(3), zBack: +zBack.toFixed(3), t: t.habitZ, t2: t2.habitZ, adv };
      }
      return out; }""")
    print('BASE', json.dumps(base, ensure_ascii=False))

    # antic 반응 시간 실측
    reac = pg.evaluate("""async () => {
      const S = window.__SR; const C = await import('./js/config.js?v=1.28.40');
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3);
      const opp = S.opp(); const diff = C.DIFF.pro; const out = {};
      for (const antic of [0, 0.72]) {
        let sum = 0; const N = 400;
        for (let i = 0; i < N; i++) { opp.onIncoming({ x: 0.3, z: 3.0 }, 1.2, diff, { quality: 'good', kind: 'drop', antic }); sum += opp.reactionT; }
        out['a' + antic] = { mean: +(sum / N).toFixed(4), lastAntic: opp.lastAntic };
      }
      return { out, react: diff.reaction }; }""")
    print('REAC', json.dumps(reac, ensure_ascii=False))

    # 실제 플레이어 타격 → 습관 기록 연동
    real = pg.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0.2, y: 1.55, z: -4.35, vx: 0, vy: -0.4, vz: -0.9, from: 'ai', shots: 1, px: 0.2, pz: -4.5 });
      return { n0: S.aiHabit.state('pro').n }; }""")
    for _ in range(140):
        rr = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
        if rr and rr['ok']:
            break
    pg.mouse.move(300, 600); pg.mouse.down()
    for i in range(1, 4):
        pg.mouse.move(300, 600 + 400 * i / 3, steps=1)
    pg.mouse.up()
    real2 = pg.evaluate("""() => { const S = window.__SR; let hit = null;
      for (let i = 0; i < 40; i++) { S.tick(1/60); if (S.G.lastShotInfo && !hit) { hit = true; break; } }
      return { type: S.G.lastShotType, st: S.aiHabit.state('pro'), oppZ: S.ai().z }; }""")
    print('REAL', json.dumps({'before': real, 'after': real2}, ensure_ascii=False))
    print('ERRS', errs[:5])
    b.close()
