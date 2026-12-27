# -*- coding: utf-8 -*-
"""v1.28.48 — 카메라·시선 전환·선수 복귀 모션 전환 프레임 단위 실측 (+ GC/할당·드로우콜).

3인칭·1인칭 AI 랠리를 60Hz 틱으로 돌리며 프레임마다
  · 카메라 위치 이동(m/f) · 카메라 회전(°/f) · 시선(camLook) 방향 변화(°/f) · FOV 변화(°/f)
  · 플레이어 관절 최대 각속도(°/f, 순간이동 프레임 제외) · G.shake
를 기록해 상위 튐 프레임을 찾습니다. 이어서 CDP 힙으로 GC 횟수·할당 증가량, 드로우콜을 잽니다.

  python3 test/_perf12847.py [tag]
"""
import json
import math
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
PORT = 9481
OUT = P.ROOT + '/downloads'

STEP = r"""(o) => {
  const S = window.__SR, G = S.G, P = S.P;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const b = S.body();
  window.__T = window.__T || 0;
  if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
    window.__T++;
    if (window.__T > 12) { window.__T = 0; S.serve('short'); }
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
    if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) {
      S.swing({ type: G.sh.y > 2.1 ? 'smash' : (G.sh.y > 1.3 ? 'drive' : 'clear'), power: 0.85, aim: 0.3 });
    }
  }
  S.tick(1 / 60);
  const c = S.camState();
  const J = [b.hips.rotation.y, b.torso.rotation.x, b.torso.rotation.y, b.torso.rotation.z,
    b.legL.hip.rotation.x, b.legL.hip.rotation.z, b.legL.knee.rotation.x,
    b.legR.hip.rotation.x, b.legR.hip.rotation.z, b.legR.knee.rotation.x,
    b.armL.shoulder.rotation.x, b.armL.shoulder.rotation.z, b.armL.elbow.rotation.x, b.armL.hand.rotation.x,
    b.armR.shoulder.rotation.x, b.armR.elbow.rotation.x];
  return { ph: G.phase, tele, shots: G.rallyShots || 0, sw: b.swingState ? b.swingState.type : '',
    swp: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1, rec: +(P.recoverT || 0).toFixed(2),
    pc: [c.pos, c.quat, c.look, +c.fov.toFixed(3), +c.shake.toFixed(4), +c.punch.toFixed(3)],
    J, root: [+b.root.position.x.toFixed(4), +b.root.position.z.toFixed(4)],
    perf: (G.frames % 30 === 0) ? S.perf() : null };
}"""


def quat_angle_deg(q1, q2):
    d = abs(q1[0] * q2[0] + q1[1] * q2[1] + q1[2] * q2[2] + q1[3] * q2[3])
    d = min(1.0, d)
    return math.degrees(2 * math.acos(d))


def look_dir(l):
    return l


def analyze(recs, label, jump_move=0.12):
    out = {'label': label, 'frames': len(recs)}
    cp, cr, cl, cf, rj = [], [], [], [], []
    for k, (a, b) in enumerate(zip(recs, recs[1:])):
        dpos = math.dist(a['pc'][0], b['pc'][0])
        drot = quat_angle_deg(a['pc'][1], b['pc'][1])
        # look direction: camera -> camLook
        la = [a['pc'][2][i] - a['pc'][0][i] for i in range(3)]
        lb = [b['pc'][2][i] - b['pc'][0][i] for i in range(3)]
        na = math.sqrt(sum(v * v for v in la)) or 1; nb = math.sqrt(sum(v * v for v in lb)) or 1
        dot = sum(la[i] * lb[i] for i in range(3)) / (na * nb)
        dlook = math.degrees(math.acos(max(-1, min(1, dot))))
        dfov = abs(b['pc'][3] - a['pc'][3])
        dJ = [abs(b['J'][i] - a['J'][i]) for i in range(len(a['J']))]
        rmove = math.hypot(b['root'][0] - a['root'][0], b['root'][1] - a['root'][1])
        clean = (not b['tele']) and rmove < 0.25 and (not a['tele'])
        cp.append((dpos, b, clean)); cr.append((drot, b, clean)); cl.append((dlook, b, clean)); cf.append((dfov, b, clean))
        rj.append((max(dJ), b, rmove, clean))
    def stats(arr, only_clean=True):
        v = [x[0] for x in arr if (x[2] if only_clean else True)]
        v2 = sorted(v)
        n = len(v2)
        return {'n': n, 'p50': round(v2[n // 2], 3), 'p95': round(v2[int(n * 0.95)], 3), 'max': round(max(v), 3)}
    out['cam_pos_m_f'] = stats(cp)
    out['cam_rot_deg_f'] = stats(cr)
    out['look_deg_f'] = stats(cl)
    out['fov_deg_f'] = stats(cf)
    out['joint_deg_f_clean'] = stats(rj)
    out['tele_frames'] = sum(1 for b in recs if b['tele'])
    out['shake_max'] = round(max(b['pc'][4] for b in recs), 4)
    top_rot = sorted([(d, i, b) for i, (d, b, c) in enumerate(cr) if c], key=lambda t: -t[0])[:6]
    out['top_rot_ctx'] = [{'i': i, 'deg': round(d, 2), 'ph': b['ph'], 'sw': b['sw'], 'swp': b['swp'], 'rec': b['rec'],
                           'shots': b['shots'], 'punch': b['pc'][5]} for d, i, b in top_rot]
    top_lk = sorted([(d, i, b) for i, (d, b, c) in enumerate(cl) if c], key=lambda t: -t[0])[:6]
    out['top_look_ctx'] = [{'i': i, 'deg': round(d, 2), 'ph': b['ph'], 'sw': b['sw'], 'swp': b['swp'], 'rec': b['rec'], 'shots': b['shots']} for d, i, b in top_lk]
    top_j = sorted([x for x in rj if x[3]], key=lambda t: -t[0])[:6]
    out['top_joint_ctx'] = [{'deg': round(d, 1), 'ph': b['ph'], 'sw': b['sw'], 'swp': b['swp'], 'rec': b['rec'], 'rmove': round(rm, 3)} for d, b, rm, c in top_j]
    top_p = sorted([(d, i, b) for i, (d, b, c) in enumerate(cp) if c], key=lambda t: -t[0])[:5]
    out['top_pos_ctx'] = [{'m': round(d, 3), 'ph': b['ph'], 'sw': b['sw'], 'shots': b['shots']} for d, i, b in top_p]
    # 위상 전환(득점·서브 재배치·랠리 시작) 전후 프레임
    trans = []
    for i in range(1, len(recs)):
        if recs[i]['ph'] != recs[i - 1]['ph']:
            win = recs[i:i + 14]
            rot = [round(quat_angle_deg(win[j - 1]['pc'][1], win[j]['pc'][1]), 2) for j in range(1, len(win))]
            pos = [round(math.dist(win[j - 1]['pc'][0], win[j]['pc'][0]), 3) for j in range(1, len(win))]
            trans.append({'i': i, 'from': recs[i - 1]['ph'], 'to': recs[i]['ph'], 'rot_max': max(rot) if rot else 0, 'pos_max': max(pos) if pos else 0,
                          'rot14': rot[:8], 'pos14': pos[:8]})
    out['transitions'] = trans
    pc = [b['perf'] for d, b, c in cp if b.get('perf')]
    if pc:
        out['perf'] = {'calls': pc[-1]['calls'], 'tris': pc[-1]['tris'], 'geoms': pc[-1]['geoms'], 'tex': pc[-1]['tex']}
    return out


with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    res = {}
    for view, diff, n in (('3p', 'mid', 1500), ('1p', 'mid', 1100)):
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=perf%s%s' % (PORT, TAG, view), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("(v) => { const S = window.__SR; S.start({ diff: 'mid', view: v }); S.step(0.4); }", view)
        recs = []
        for i in range(n):
            recs.append(pg.evaluate(STEP, {}))
        res[view] = analyze(recs, view)
        res[view]['errs'] = errs[:3]
        ctx.close()
    b.close()

open(OUT + '/v12847-perf-%s.json' % TAG, 'w').write(json.dumps(res, ensure_ascii=False, indent=1))
for v in ('3p', '1p'):
    r = res[v]
    print('==', v, 'frames', r['frames'], 'tele', r['tele_frames'], 'shakeMax', r['shake_max'])
    for k in ('cam_pos_m_f', 'cam_rot_deg_f', 'look_deg_f', 'fov_deg_f', 'joint_deg_f_clean'):
        print('  ', k, r[k]['p50'], r[k]['p95'], r[k]['max'])
    print('   trans', [(t['from'], t['to'], t['rot_max'], t['pos_max']) for t in r['transitions']][:8])
    print('   trans14', r['transitions'][:3])
    print('   top_rot', r['top_rot_ctx'][:4])
    print('   top_look', r['top_look_ctx'][:4])
    print('   top_joint', r['top_joint_ctx'][:4])
    print('   top_pos', r['top_pos_ctx'][:3])
    print('   perf', r.get('perf'), 'errs', r['errs'])
