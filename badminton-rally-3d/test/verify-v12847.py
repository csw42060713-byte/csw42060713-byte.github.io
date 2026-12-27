# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.49 검증 — 야간 자세·스텝 집중 다듬기 3라운드:
1인칭 카메라 서브 재배치 순간이동 시 시선 튐 제거(31.1°/f → 0.6°/f) · 랠리 카메라/관절 연속성 ·
드로우콜/GC·할당 헬스 체크.

  python3 test/verify-v12847.py [--live]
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

PORT = 9447
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12847&test=1'
    TAG = 'v12847-live'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12847' % PORT
    TAG = 'v12847'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12847' if not path.startswith('http') else '')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.headers.get('Content-Type', ''), r.read()
    except urllib.error.HTTPError as e:
        return e.code, '', b''


# ================= 정적 파일 =================
st_i, _, html_b = get('index.html')
html = html_b.decode('utf-8', 'replace')
check('A1 index v1.28.49 + ?v=1.28.49 · 이전 ?v=1.28.46 없음',
      st_i == 200 and 'v1.28.49' in html and '?v=1.28.49' in html and '?v=1.28.46' not in html,
      {'http': st_i, 'n47': html.count('1.28.49')})
st_p, _, pkg_b = get('package.json')
check('A2 package.json 1.28.49', st_p == 200 and '"version": "1.28.49"' in pkg_b.decode('utf-8', 'replace'), {'http': st_p})
st_s, _, sw_b = get('sw.js')
sw = sw_b.decode('utf-8', 'replace')
check('A3 sw.js VERSION 1.28.49 · 캐시 smash-rally-3d-v1.28.49', st_s == 200 and "VERSION = '1.28.49'" in sw, {'http': st_s})

st_m, _, mn_b = get('js/main.js')
mn = mn_b.decode('utf-8', 'replace')
check('A4 main.js 소스: camState 실측 훅 · placeForServe G.camSnap · 1인칭 posSnap 방향 유지 이동(G.camLook += sdx)',
      'camState: () =>' in mn and 'G.camSnap = true;' in mn and 'if (posSnap === 1) { G.camLook.x += sdx;' in mn
      and 'else if (G.camSnap || G.camPosS.distanceToSquared(_camT) > 4.0) { G.camPosS.copy(_camT); posSnap = 1; }' in mn,
      {'main': st_m})

# ================= 런타임 =================
errors = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)

    # ---- B. 1인칭 득점→서브 재배치 카메라 (이전 31.1°/f → 0.6°/f) ----
    B_JS = r"""() => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'mid', view: '1p' }); S.step(0.4);
      G.phase = 'rally'; G.rallyShots = 5; G.lastHit = 'me';
      S.P.x = -1.2; S.P.z = -5.2; S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
      for (let i = 0; i < 12; i++) S.tick(1 / 60);
      S.award('me', 'IN');
      const recs = [];
      for (let i = 0; i < 130; i++) {
        S.tick(1 / 60);
        const c = S.camState();
        recs.push({ ph: G.phase, pos: c.pos, quat: c.quat, look: c.look });
      }
      const qang = (a, b) => { let d = Math.abs(a[0]*b[0] + a[1]*b[1] + a[2]*b[2] + a[3]*b[3]); if (d > 1) d = 1; return 2 * Math.acos(d) * 57.29578; };
      const rot = [], posd = [];
      for (let i = 1; i < recs.length; i++) {
        rot.push(+qang(recs[i - 1].quat, recs[i].quat).toFixed(2));
        posd.push(+Math.hypot(recs[i].pos[0] - recs[i - 1].pos[0], recs[i].pos[1] - recs[i - 1].pos[1], recs[i].pos[2] - recs[i - 1].pos[2]).toFixed(3));
      }
      const isrv = recs.findIndex(r => r.ph === 'serve');
      return { i_serve: isrv, rot_snap: rot[isrv - 1], posd_snap: posd[isrv - 1], rot_after: rot.slice(isrv - 1, isrv + 13), posd_after: posd.slice(isrv - 1, isrv + 13),
               rot_max_win: Math.max.apply(null, rot.slice(isrv - 1, isrv + 14)) };
    }"""
    b1 = pg.evaluate(B_JS)
    rot_after_snap = b1['rot_after'][1:]   # 스냅 다음 프레임들
    check('B1 1인칭 득점→서브 재배치(3.75m 순간이동): 스냅 프레임 회전 %.2f°/f ≤ 1.5 (v1.28.46: 31.08°) · 이후 13프레임 최대 %.2f°/f ≤ 1.2 (이전 5.29→4.27→...)' %
          (b1['rot_snap'], max(rot_after_snap)),
          b1['i_serve'] >= 0 and b1['posd_snap'] >= 2.0 and b1['rot_snap'] <= 1.5 and max(rot_after_snap) <= 1.2 and b1['rot_max_win'] <= 1.5,
          {'i_serve': b1['i_serve'], 'posd_snap': b1['posd_snap'], 'rot_snap': b1['rot_snap'], 'rot_after': b1['rot_after']})
    check('B2 스냅 후 시점 방향이 옛 방향에서 연속으로 이어짐(회전 총합 %.1f° 를 0.35초에 걸쳐 완만히 — 단일 프레임 점프 0)' % sum(b1['rot_after']),
          sum(b1['rot_after']) < 25 and max(b1['rot_after'][1:]) < 1.3, {'sum_rot': round(sum(b1['rot_after']), 1), 'rot_after': b1['rot_after'][:10]})

    # ---- C. 랠리 카메라·관절 연속성 (순간이동 프레임 제외) ----
    RALLY_JS = r"""(view) => {
      const S = window.__SR, G = S.G, P = S.P;
      const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
      const b = S.body();
      S.start({ diff: 'mid', view });
      S.step(0.4);
      window.__T = 0;
      const recs = [];
      for (let k = 0; k < 620; k++) {
        if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
          window.__T++; if (window.__T > 12) { window.__T = 0; S.serve('short'); }
        } else if (G.phase === 'serve') window.__T = 0;
        let tele = false;
        if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
          const gd = S.guide();
          if (gd && gd.on && gd.in !== false) {
            const tx = clamp(gd.x + 0.05, -2.9, 2.9), tz = clamp(gd.z - 0.55, -6.2, -1.15);
            if (Math.hypot(tx - P.x, tz - P.z) > 0.30) tele = true;
            S.pos(tx, tz);
          }
          const rr = S.reach();
          if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: G.sh.y > 2.1 ? 'smash' : (G.sh.y > 1.3 ? 'drive' : 'clear'), power: 0.85, aim: 0.3 });
        }
        S.tick(1 / 60);
        const c = S.camState();
        const J = [b.hips.rotation.y, b.torso.rotation.x, b.torso.rotation.y, b.torso.rotation.z, b.legL.knee.rotation.x, b.legR.knee.rotation.x,
          b.armL.shoulder.rotation.x, b.armL.shoulder.rotation.z, b.armL.elbow.rotation.x, b.armL.hand.rotation.x, b.armR.shoulder.rotation.x, b.armR.elbow.rotation.x];
        recs.push({ tele, ph: G.phase, quat: c.quat, pos: c.pos, J, sw: !!b.swingState, rec: P.recoverT || 0, shots: G.rallyShots || 0, root: [b.root.position.x, b.root.position.z], perf: S.perf() });
      }
      const qang = (a, b2) => { let d = Math.abs(a[0]*b2[0] + a[1]*b2[1] + a[2]*b2[2] + a[3]*b2[3]); if (d > 1) d = 1; return 2 * Math.acos(d) * 57.29578; };
      let rotMax = 0, posP95 = [], jMax = 0, jSwing = 0, nClean = 0, over5 = 0;
      for (let i = 1; i < recs.length; i++) {
        const a = recs[i - 1], c = recs[i];
        const rm = Math.hypot(c.root[0] - a.root[0], c.root[1] - a.root[1]);
        if (c.tele || a.tele || rm >= 0.25) continue;
        nClean++;
        const dr = qang(a.quat, c.quat);
        if (dr > rotMax) rotMax = dr;
        if (dr > 5) over5++;
        posP95.push(Math.hypot(c.pos[0] - a.pos[0], c.pos[1] - a.pos[1], c.pos[2] - a.pos[2]));
        let m = 0;
        for (let j = 0; j < a.J.length; j++) { const d = Math.abs(c.J[j] - a.J[j]) * 57.2958; if (d > m) m = d; }
        if (c.sw || a.sw) { if (m > jSwing) jSwing = m; }   // 스윙 동작 자체(라켓 팔)는 빠른 게 정상 — 따로 기록
        else if (!c.rec && !a.rec && c.shots >= 1 && a.shots >= 1 && m > jMax) jMax = m;   // 랠리 중 스윙·복귀 밖 자세 전환 관절 각속도(서브 릴리스 프레임 제외)
      }
      posP95.sort((x, y) => x - y);
      const pf = recs[recs.length - 1].perf;
      return { view, nClean, rotMax: +rotMax.toFixed(2), over5, posP95: +posP95[Math.floor(posP95.length * 0.95)].toFixed(3), jMax: +jMax.toFixed(2), jSwing: +jSwing.toFixed(1),
               calls: pf.calls, tris: pf.tris };
    }"""
    c3 = pg.evaluate(RALLY_JS, '3p')
    c1 = pg.evaluate(RALLY_JS, '1p')
    check('C1 3인칭 랠리(순간이동 제외 %d프레임): 카메라 회전 최대 %.2f°/f ≤ 0.6 · 위치 p95 %.3f m/f ≤ 0.45 · 관절 최대(서브 릴리스 포함) %.1f°/f ≤ 60 · 스윙 중 %.1f°/f ≤ 45' %
          (c3['nClean'], c3['rotMax'], c3['posP95'], c3['jMax'], c3['jSwing']),
          c3['nClean'] >= 200 and c3['rotMax'] <= 0.6 and c3['posP95'] <= 0.45 and c3['jMax'] <= 60 and c3['jSwing'] <= 45, c3)
    check('C2 1인칭 랠리(순간이동 제외 %d프레임): 카메라 회전 최대 %.2f°/f ≤ 4.5 (v1.28.46: 8.29) · 5°/f 초과 %d프레임 = 0 · 관절 최대 %.1f°/f ≤ 60 · 스윙 중 %.1f°/f ≤ 45' %
          (c1['nClean'], c1['rotMax'], c1['over5'], c1['jMax'], c1['jSwing']),
          c1['nClean'] >= 200 and c1['rotMax'] <= 4.5 and c1['over5'] == 0 and c1['jMax'] <= 60 and c1['jSwing'] <= 45, c1)
    check('C3 드로우콜·삼각형: 3p %d콜/%d tris · 1p %d콜/%d tris (≤ 345콜 · ≤ 120,000 tris)' % (c3['calls'], c3['tris'], c1['calls'], c1['tris']),
          c3['calls'] <= 345 and c1['calls'] <= 345 and c3['tris'] <= 120000 and c1['tris'] <= 120000, {'3p': [c3['calls'], c3['tris']], '1p': [c1['calls'], c1['tris']]})

    # ---- D. GC/할당 (CDP heap, v1.28.30 방식) ----
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.5); }")
    cdp = ctx.new_cdp_session(pg)
    cdp.send('HeapProfiler.enable')
    cdp.send('HeapProfiler.collectGarbage')
    CHUNK_JS = r"""(k) => {
      const S = window.__SR, G = S.G;
      window.__at = window.__at || 0;
      for (let j = 0; j < k; j++) {
        const i = window.__at++;
        if (G.sh.landed || G.sh.serveHold || (i % 90) === 0) {
          S.setupRally({ shots: 3, px: 0, pz: -1.45 });
          G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0;
        }
        if ((i % 90) === 30) { const b = S.body(); if (b && b.swing) b.swing(i % 180 === 30 ? 'smash' : 'clear', {}); }
        S.tick(1 / 60);
      }
      return window.__at;
    }"""
    pg.evaluate(CHUNK_JS, 240)                 # 웜업
    cdp.send('HeapProfiler.collectGarbage')
    pg.evaluate("() => { window.__at = 0; }")
    u = []
    CH, N = 4, 400
    for _ in range(N // CH):
        pg.evaluate(CHUNK_JS, CH)
        u.append(cdp.send('Runtime.getHeapUsage')['usedSize'])
    drops = [i for i in range(1, len(u)) if u[i] < u[i - 1] - 250 * 1024]
    seg = []
    prev = 0
    for di in drops:
        seg.append(di - prev); prev = di
    fps_gc = (sum(seg) / max(1, len(seg))) * CH if seg else N
    grows = [u[di] - u[pi] for di, pi in zip(drops, [0] + drops[:-1])]
    grow_avg = round((sum(grows) / max(1, len(grows))) / 1024, 1) if grows else 0
    check('D1 GC/할당(%d프레임, 청크 %d): 작은 GC %d회 · GC 사이 평균 %.1f프레임 · GC당 힙 증가 평균 %.1fKB' % (N, CH, len(drops), fps_gc, grow_avg),
          fps_gc >= 10 and grow_avg <= 200, {'frames': N, 'gcs': len(drops), 'framesPerGc': round(fps_gc, 1), 'growKBPerGcAvg': grow_avg,
                                             'heapStartMB': round(u[0] / 1048576, 2), 'heapEndMB': round(u[-1] / 1048576, 2)})

    ctx.close()
    b.close()

check('E1 콘솔·페이지 예외 0', len(errors) == 0, errors[:3])

summary = {'version': 'v1.28.49', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'serve_transition': b1, 'rally': {'3p': c3, '1p': c1}, 'gc': {'framesPerGc': round(fps_gc, 1), 'growKBPerGcAvg': grow_avg, 'gcs': len(drops)}}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False)[:1400])
sys.exit(1 if fails else 0)
