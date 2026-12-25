"""v1.28.34 — 서브 재배치(point→serve) 순간 무릎 스냅 BEFORE/AFTER 실측 프로브 (60Hz 1프레임 단위).

  python3 test/_probe12834.py [seconds] [tag]

AI 랠리를 실제 3인칭 시점에서 60Hz 로 이어가며(서브·스윙·이동은 _rally12831 과 동일한 봇),
'point' → 'serve' 전환 순간을 중심으로 ±8프레임의 관절 각도·IK 발 목표·루트·스윙 상태를 기록합니다.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9394
OUT = P.ROOT + '/downloads'
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
TAG = sys.argv[2] if len(sys.argv) > 2 else 'probe12834'

STEP = r"""(o) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const b = S.body();
  /* 봇: 랠리 중 가이드 자리로 이동(포지션 텔레포트), 서브 차례면 서브 */
  if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
    window.__T = (window.__T || 0) + 1;
    if (window.__T > 14) { window.__T = 0; S.serve(((o.k + window.__T) % 3 === 0) ? 'long' : 'short'); }
  } else if (G.phase === 'serve') { window.__T = 0; window.__MISS = false; }
  if (G.phase !== 'rally') window.__MISS = false;
  if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
    const gd = S.guide();
    if (gd && gd.on && gd.in !== false) {
      S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
    }
    const sh = G.sh;
    if ((G.rallyShots || 0) >= 8) window.__MISS = true;
    const rr = S.reach();
    if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !b.swingState && sh.y > 0.26) {
      if (!window.__MISS && Math.random() > 0.02) S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
    }
  } else { S.input.move.x = 0; S.input.move.y = 0; }
  S.tick(1 / 60);
  const ik = b.ik || {};
  const fL = ik.L || {}, fR = ik.R || {};
  const J = [b.hips.rotation.y, b.torso.rotation.x, b.torso.rotation.y, b.torso.rotation.z,
    b.legL.hip.rotation.x, b.legL.hip.rotation.z, b.legL.knee.rotation.x,
    b.legR.hip.rotation.x, b.legR.hip.rotation.z, b.legR.knee.rotation.x,
    b.armL.shoulder.rotation.x, b.armR.shoulder.rotation.x, b.armR.elbow.rotation.x];
  return { ph: G.phase, shots: G.rallyShots || 0, J,
    root: [+b.root.position.x.toFixed(4), +b.root.position.y.toFixed(4), +b.root.position.z.toFixed(4)],
    yaw: +b.root.rotation.y.toFixed(4),
    px: +S.P.x.toFixed(4), pz: +S.P.z.toFixed(4),
    ik: { init: !!ik.init, px: ik.px == null ? null : +ik.px.toFixed(3), pz: ik.pz == null ? null : +ik.pz.toFixed(3),
          L: [+(+fL.x || 0).toFixed(3), +(+fL.y || 0).toFixed(3), +(+fL.z || 0).toFixed(3), +(+fL.swing || 0).toFixed(2)],
          R: [+(+fR.x || 0).toFixed(3), +(+fR.y || 0).toFixed(3), +(+fR.z || 0).toFixed(3), +(+fR.swing || 0).toFixed(2)] },
    ikMix: +(b.ikMix || 0).toFixed(3), serveK: +(b.serveK || 0).toFixed(3), recvK: +(b.recvK || 0).toFixed(3),
    split: +(b.split || 0).toFixed(3), lunge: +(b.lunge || 0).toFixed(3), gait: +(b.gait || 0).toFixed(3),
    swing: b.swingState ? b.swingState.type : '', swT: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1,
    react: b.reactA ? b.reactA.kind : '' };
}"""

JN = ['hips.y', 'torso.x', 'torso.y', 'torso.z', 'hipL.x', 'hipL.z', 'kneeL.x', 'hipR.x', 'hipR.z', 'kneeR.x', 'shL.x', 'shR.x', 'elbR.x']


def run():
    with sync_playwright() as p:
        P.serve(PORT)
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.0,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        errs = []
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=probe12834' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
        N = int(SECS * 60)
        recs = []
        for i in range(N):
            recs.append(pg.evaluate(STEP, {'k': i}))
        b.close()

    # 전환(phase 변경) 지점과 서브 재배치 순간의 관절 변화량
    trans = []
    for i in range(len(recs) - 1):
        a, c = recs[i], recs[i + 1]
        if a['ph'] != c['ph']:
            trans.append({'f': i + 1, 'from': a['ph'], 'to': c['ph']})

    # 각 서브 전환마다 ±6프레임 창에서 관절 최대 deg/f
    serve_windows = []
    for t in trans:
        if t['to'] != 'serve':
            continue
        f0 = t['f']
        lo, hi = max(1, f0 - 6), min(len(recs) - 1, f0 + 5)
        frames = []
        for i in range(lo, hi + 1):
            a, c = recs[i - 1], recs[i]
            dj = [abs(x - y) * 57.2958 for x, y in zip(a['J'], c['J'])]
            mx = max(dj)
            k = dj.index(mx)
            rs = math.dist(a['root'], c['root'])
            frames.append({'f': i, 'rel': i - f0, 'ph': c['ph'], 'maxDeg': round(mx, 1), 'j': JN[k],
                           'kneeL': round(dj[6], 1), 'kneeR': round(dj[9], 1), 'hipL': round(dj[4], 1), 'hipR': round(dj[7], 1),
                           'rootStep': round(rs, 3), 'px': c['px'], 'pz': c['pz'], 'yaw': c['yaw'],
                           'ikInit': c['ik']['init'], 'ikL': c['ik']['L'], 'ikR': c['ik']['R'],
                           'ikMix': c['ikMix'], 'serveK': c['serveK'], 'recvK': c['recvK'],
                           'swing': c['swing'], 'swT': c['swT'], 'react': c['react']})
        # 창 최대
        win_max = max(frames, key=lambda x: x['maxDeg'])
        serve_windows.append({'f': f0, 'peakDeg': win_max['maxDeg'], 'peakJ': win_max['j'], 'peakRel': win_max['rel'],
                              'frames': frames})

    # 전체 60Hz 프레임 중 서브 전환 직후(post-serve 3프레임) 스파이크 통계
    def is_serve_reset_frame(i):
        # recs[i-1] 이 serve 이전 다른 phase 이거나, serve 진입 후 3프레임 이내
        for t in trans:
            if t['to'] == 'serve' and 0 <= i - t['f'] <= 3:
                return True
        return False

    all_d = []
    for i in range(1, len(recs)):
        a, c = recs[i - 1], recs[i]
        dj = [abs(x - y) * 57.2958 for x, y in zip(a['J'], c['J'])]
        all_d.append((i, max(dj), JN[dj.index(max(dj))], c['ph'], math.dist(a['root'], c['root'])))

    reset_frames = [(i, round(m, 1), j, ph, round(rs, 3)) for i, m, j, ph, rs in all_d if is_serve_reset_frame(i)]
    over25 = [(i, m, j) for i, m, j, ph, rs in reset_frames if m > 25]
    peak_all = max(reset_frames, key=lambda x: x[1]) if reset_frames else None

    # 참고: 서브 전환 외의 전체 스파이크(텔레포트 프레임 제외)
    other = [(i, round(m, 1), j, ph) for i, m, j, ph, rs in all_d if (not is_serve_reset_frame(i)) and m > 25 and rs < 0.25]

    out = {
        'tag': TAG, 'frames': len(recs), 'transitions': trans,
        'serve_windows': serve_windows,
        'reset_summary': {
            'frames_tested': len(reset_frames),
            'peak_deg_per_f': peak_all[1] if peak_all else None,
            'peak_at': peak_all,
            'over25_count': len(over25),
            'over25': over25,
            'all_reset_frames': reset_frames,
        },
        'other_spikes_over25_non_teleport': other[:30],
        'errs': errs[:5],
    }
    fp = os.path.join(OUT, 'probe12834-%s.json' % TAG)
    open(fp, 'w').write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({'tag': TAG, 'transitions_serve': sum(1 for t in trans if t['to'] == 'serve'),
                      'reset_summary': {k: v for k, v in out['reset_summary'].items() if k != 'all_reset_frames'},
                      'other_spikes_count': len(other), 'errs': errs[:3]}, ensure_ascii=False))
    for w in serve_windows:
        print('--- window f=%d peak %.1f deg/f (%s at rel %d)' % (w['f'], w['peakDeg'], w['peakJ'], w['peakRel']))
        for fr in w['frames']:
            print('  rel %+d f%4d %-6s max %5.1f (%s) kneeL %5.1f kneeR %5.1f rootStep %.3f ik(%s) L(%s) R(%s) ikMix %.2f serveK %.2f sw %s' % (
                fr['rel'], fr['f'], fr['ph'], fr['maxDeg'], fr['j'], fr['kneeL'], fr['kneeR'], fr['rootStep'],
                fr['ikInit'], fr['ikL'], fr['ikR'], fr['ikMix'], fr['serveK'], fr['swing']))
    print('saved', fp)


if __name__ == '__main__':
    run()
