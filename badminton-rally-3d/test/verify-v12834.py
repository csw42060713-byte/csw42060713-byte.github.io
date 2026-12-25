# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.34 검증 — 야간 11차: 서브 재배치 무릎 스냅 제거 · 낙하지점 링 대비 강화

  python3 test/verify-v12834.py [--live]

검사
 A. 버전 v1.28.34 (index ?v=1.28.34 · footer · package.json)
 B. 서브 재배치 리셋(resetForServe) — 60Hz 연속 프레임 실측:
    B1 먼 자리(1.8,-4.6)에서 AI 서브 재배치(testServe) 후 첫 14프레임 최대 관절 변화 ≤ 12°/f
    B2 가까운 자리(-1.4,-2.4)에서 내 서브 재배치 후 첫 14프레임 최대 관절 변화 ≤ 12°/f
    B3 25°/f 초과 프레임 0 · 두 발 IK 목표가 정착 구간 동안 새 홈에 고정(이동 ≤ 1cm)
    B4 정착 후에도 관절이 목표 각도로 수렴(정착 18f 뒤 추가 점프 없음: 다음 6프레임 ≤ 12°/f)
 C. 실제 AI 랠리 60초 관찰(60Hz): point→serve 전환마다 전환 프레임 +0~+3 최대 관절 변화 ≤ 12°/f,
    25°/f 초과 0 (플레이어 · AI 상대 모두) · 전환 표본 ≥ 2회
 D. 낙하지점 링 대비 강화: ringGlow 표시/숨김 · 색 · 불투명도 ≥ 0.5 (guide 0.7 기준)
 E. 콘솔/페이지 예외 0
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

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9389
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12834&test=1'
    TAG = 'v12834-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12834' % PORT
    TAG = 'v12834'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:320] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


JN = ['hips.y', 'torso.x', 'torso.y', 'torso.z', 'hipL.x', 'hipL.z', 'kneeL.x', 'hipR.x', 'hipR.z', 'kneeR.x', 'shL.x', 'shR.x', 'elbR.x']

# 한 프레임 진행 + 두 몸(플레이어·AI)의 관절·루트·IK 발 기록
FRAME = r"""(o) => {
  const S = window.__SR, G = S.G;
  const b = S.body(), ob = S.opponent && S.opponent.athlete;
  const J = (x) => [x.hips.rotation.y, x.torso.rotation.x, x.torso.rotation.y, x.torso.rotation.z,
    x.legL.hip.rotation.x, x.legL.hip.rotation.z, x.legL.knee.rotation.x,
    x.legR.hip.rotation.x, x.legR.hip.rotation.z, x.legR.knee.rotation.x,
    x.armL.shoulder.rotation.x, x.armR.shoulder.rotation.x, x.armR.elbow.rotation.x];
  const gd = S.guide();
  if (o.bot) {
    const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
      window.__T = (window.__T || 0) + 1;
      if (window.__T > 14) { window.__T = 0; S.serve(((o.k + window.__T) % 3 === 0) ? 'long' : 'short'); }
    } else if (G.phase === 'serve') { window.__T = 0; window.__MISS = false; }
    if (G.phase !== 'rally') window.__MISS = false;
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
      const sh = G.sh;
      if ((G.rallyShots || 0) >= 8) window.__MISS = true;
      const rr = S.reach();
      if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !b.swingState && sh.y > 0.26) {
        if (!window.__MISS && Math.random() > 0.02) S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
      }
    } else { S.input.move.x = 0; S.input.move.y = 0; }
  }
  if (o.tick !== false) S.tick(1 / 60);
  const ik = b.ik || {};
  return { ph: G.phase, settle: +(b.settleT || 0).toFixed(3),
    J: J(b).map((v) => +v.toFixed(4)), root: [+b.root.position.x.toFixed(3), +b.root.position.z.toFixed(3)],
    Jai: ob ? J(ob).map((v) => +v.toFixed(4)) : null,
    rootAi: ob ? [+ob.root.position.x.toFixed(3), +ob.root.position.z.toFixed(3)] : null,
    ikL: ik.L ? [+ik.L.x.toFixed(3), +ik.L.z.toFixed(3)] : null, ikR: ik.R ? [+ik.R.x.toFixed(3), +ik.R.z.toFixed(3)] : null };
}"""


def step_delta(a, b, key='J'):
    if not a.get(key) or not b.get(key):
        return 0.0, ''
    dj = [abs(x - y) * 57.2958 for x, y in zip(a[key], b[key])]
    mx = max(dj)
    return mx, JN[dj.index(mx)]


with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.0,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12834').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12834' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
    check('A1 index v1.28.34 + ?v=1.28.34 · 이전 v1.28.33 없음',
          'v1.28.34' in html and '?v=1.28.34' in html and 'v1.28.33' not in html,
          {'v34': html.count('1.28.34'), 'old': html.count('1.28.33')})
    check('A2 package.json 1.28.34', '"version": "1.28.34"' in pkg, None)

    # ---------- B. 결정적 서브 재배치 리셋 ----------
    pg.evaluate("""() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5);
      document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }""")

    def reset_case(px, pz, server):
        # 랠리 중 자리로 옮겨 0.5초 서 있게 한 뒤(발 IK 가 그 자리에 심김) testServe 로 서브 재배치
        pg.evaluate("(o) => { const S = window.__SR; S.G.phase = 'rally'; S.pos(o.x, o.z); for (let i = 0; i < 30; i++) S.tick(1/60); }", {'x': px, 'z': pz})
        pre = pg.evaluate(FRAME, {'tick': False})
        pg.evaluate("(o) => { window.__SR.testServe(o); }", server)
        recs = [pre]
        for i in range(24):
            recs.append(pg.evaluate(FRAME, {'tick': True}))
        # 전환(재배치) 첫 프레임부터 14프레임
        ds = []
        for i in range(1, 15):
            m, j = step_delta(recs[i - 1], recs[i])
            ds.append({'f': i, 'deg': round(m, 1), 'j': j, 'settle': recs[i]['settle']})
        # 정착 구간(settle>0) 동안 IK 발 목표 이동
        f_at = [recs[i] for i in range(1, 9)]
        f_mv = 0.0
        for a, c in zip(f_at, f_at[1:]):
            if a['ikL'] and c['ikL']:
                f_mv = max(f_mv, math.dist(a['ikL'], c['ikL']), math.dist(a['ikR'], c['ikR']))
        tail = []
        for i in range(19, 25):
            m, j = step_delta(recs[i - 1], recs[i])
            tail.append(round(m, 1))
        return {'max': max(x['deg'] for x in ds), 'over25': sum(1 for x in ds if x['deg'] > 25),
                'frames': ds, 'footMoveM': round(f_mv, 4), 'tail': tail}

    b1 = reset_case(1.8, -4.6, 'ai')
    check('B1 먼 자리 → AI 서브 재배치(리시브): 첫 14프레임 최대 관절 변화 ≤ 12°/f',
          b1['max'] <= 12.0, {'max': b1['max'], 'over25': b1['over25'], 'peakJ': max(b1['frames'], key=lambda x: x['deg'])['j']})
    b2 = reset_case(-1.4, -2.4, 'me')
    check('B2 서브 박스 근처 → 내 서브 재배치(서브): 첫 14프레임 최대 관절 변화 ≤ 12°/f',
          b2['max'] <= 12.0, {'max': b2['max'], 'over25': b2['over25'], 'peakJ': max(b2['frames'], key=lambda x: x['deg'])['j']})
    check('B3 25°/f 초과 프레임 0 (두 경우 합)', b1['over25'] + b2['over25'] == 0, {'b1': b1['over25'], 'b2': b2['over25']})
    check('B4 정착 구간 두 발 IK 목표 고정(최대 이동 ≤ 1cm)', b1['footMoveM'] <= 0.010 and b2['footMoveM'] <= 0.010,
          {'b1m': b1['footMoveM'], 'b2m': b2['footMoveM']})
    check('B5 정착 종료 뒤(19~24f) 추가 점프 없음(≤ 12°/f)', max(b1['tail'] + b2['tail']) <= 12.0,
          {'b1': b1['tail'], 'b2': b2['tail']})

    # ---------- C. 실제 AI 랠리 관찰 ----------
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); window.__T = 0; window.__MISS = false; }")
    recs = []
    MAXF = 60 * 100
    n_serve_trans = 0
    trans = []
    i = 0
    while i < MAXF and len(trans) < 3:
        r = pg.evaluate(FRAME, {'tick': True, 'bot': True, 'k': i})
        recs.append(r)
        if i > 0 and recs[i - 1]['ph'] != 'serve' and r['ph'] == 'serve':
            trans.append(i)
            n_serve_trans += 1
        i += 1
    frames_run = len(recs)
    windows = []
    for f0 in trans:
        lo, hi = f0, min(len(recs) - 1, f0 + 3)
        wmax, wj, wai, over = 0.0, '', 0.0, 0
        for k in range(lo, hi + 1):
            m, j = step_delta(recs[k - 1], recs[k], 'J')
            if m > wmax:
                wmax, wj = m, j
            if m > 25:
                over += 1
            if recs[k].get('Jai') and recs[k - 1].get('Jai'):
                ma, _ = step_delta(recs[k - 1], recs[k], 'Jai')
                wai = max(wai, ma)
        windows.append({'f': f0, 'max': round(wmax, 1), 'j': wj, 'over25': over, 'aiMax': round(wai, 1)})

    check('C1 AI 랠리 60Hz 관찰에서 point→serve 전환 표본 ≥ 2회', len(windows) >= 2,
          {'frames': frames_run, 'transitions': len(windows)})
    pmax = max((w['max'] for w in windows), default=999)
    amax = max((w['aiMax'] for w in windows), default=999)
    check('C2 서브 재배치 창(+0~+3f) 플레이어 최대 관절 변화 ≤ 12°/f (v1.28.33: 35.3°/f)',
          len(windows) >= 1 and pmax <= 12.0, {'peak': pmax, 'windows': windows})
    check('C3 서브 재배치 창 25°/f 초과 프레임 0', sum(w['over25'] for w in windows) == 0,
          {'over25': sum(w['over25'] for w in windows)})
    check('C4 AI 상대도 서브 재배치 창 최대 ≤ 12°/f', len(windows) >= 1 and amax <= 12.0, {'aiPeak': amax})

    # ---------- D. 낙하지점 링 대비 ----------
    ring = pg.evaluate("""() => {
      const S = window.__SR; const sv = S.G && window.__SR ? null : null;
      return null;
    }""")
    ring = pg.evaluate("""async () => {
      const mod = await import('./js/shuttle.js?v=1.28.34');
      return { has: typeof mod.ShuttleView };
    }""")
    # 실제 셔틀뷰 인스턴스 접근: 테스트 API 의 fx() 인접 — 씬에서 ringGlow 를 가진 객체를 찾음
    ringchk = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.2, pz: -2.6 });
      S.G.guide.on = true; S.G.guideLive = -1e9;
      for (let i = 0; i < 46; i++) S.tick(1 / 60);
      const out = { guide: S.guide(), ring: null, hidden: null };
      // 씬 순회로 ringGlow(흰-노랑 하이라이트) 찾기
      const scene = S.body().root.parent;
      let glow = null, edge = null;
      scene.traverse((o) => { if (o.isMesh && o.geometry && o.geometry.parameters) { const p = o.geometry.parameters; if (Math.abs((p.innerRadius || 0) - 0.516) < 1e-3) glow = o; if (Math.abs((p.innerRadius || 0) - 0.530) < 1e-3) edge = o; } });
      if (glow) out.ring = { vis: glow.visible, op: +glow.material.opacity.toFixed(2), color: '#' + glow.material.color.getHexString(), y: +glow.position.y.toFixed(4), edgeVis: edge ? edge.visible : null };
      // 가이드가 꺼지면(alpha 0) 함께 숨는지
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.2, pz: -2.6 });
      S.G.guide.on = false;
      for (let i = 0; i < 4; i++) S.tick(1 / 60);
      if (glow) out.hidden = !glow.visible;
      return out;
    }""")
    rk = ringchk.get('ring') or {}
    check('D1 낙하지점 링 하이라이트(ringGlow) 표시 · 투명도 ≥ 0.5 · 흰-노랑',
          bool(rk) and rk.get('vis') is True and rk.get('op', 0) >= 0.5 and rk.get('color') in ('#fff7dc',),
          rk)
    check('D2 가이드 꺼짐(alpha 0) → 하이라이트도 숨김', ringchk.get('hidden') is True, ringchk.get('hidden'))

    # ---------- E. 콘솔 ----------
    check('E1 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.34', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res),
           'fails': fails, 'serve_reset': {'det_far': b1, 'det_near': b2, 'rally_windows': windows,
                                            'rally_frames': frames_run, 'errs': errs[:5]}}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps({k: v for k, v in summary.items() if k != 'serve_reset'}, ensure_ascii=False))
print('SERVE_RESET', json.dumps({'far': b1['max'], 'near': b2['max'], 'windows': windows}, ensure_ascii=False))
sys.exit(1 if fails else 0)
