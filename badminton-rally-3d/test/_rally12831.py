"""v1.28.31 — 실제 3인칭 AI 랠리 20초 연속 관찰: 카메라 흔들림·자세 튐 실측 + 0.3초 간격 캡처.

  python3 test/_rally12831.py [seconds] [sheet_tag]
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9396
OUT = P.ROOT + '/downloads'
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
TAG = sys.argv[2] if len(sys.argv) > 2 else 'v12831'

STEP = r"""(o) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const b = S.body();
  if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
    window.__T = (window.__T || 0) + 1;
    if (window.__T > 14) { window.__T = 0; S.serve(((o.k + window.__T) % 3 === 0) ? 'long' : 'short'); }
  } else if (G.phase === 'serve') { window.__T = 0; window.__MISS = false; }
  if (G.phase !== 'rally') window.__MISS = false;
  if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
    const gd = S.guide();
    if (gd && gd.on && gd.in !== false) {
      /* 봇은 자리로 순간이동(pos)시켜 랠리를 이어갑니다. 순간이동 프레임(rootStep>0.25m)은
       *  분석에서 제외하고, 실제 이동 중(비텔레포트) 프레임의 관절 속도만 봅니다. */
      S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
    }
    const sh = G.sh;
    if ((G.rallyShots || 0) >= 8) window.__MISS = true;
    const rr = S.reach();
    if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !b.swingState && sh.y > 0.26) {
      if (!window.__MISS && Math.random() > 0.02) S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
    }
  } else { S.input.move.x = 0; S.input.move.y = 0; }
  const camP = S.cam ? S.cam() : null;
  S.tick(1 / 60);
  const J = [b.hips.rotation.y, b.torso.rotation.x, b.torso.rotation.y, b.torso.rotation.z,
    b.legL.hip.rotation.x, b.legL.hip.rotation.z, b.legL.knee.rotation.x,
    b.legR.hip.rotation.x, b.legR.hip.rotation.z, b.legR.knee.rotation.x,
    b.armL.shoulder.rotation.x, b.armR.shoulder.rotation.x, b.armR.elbow.rotation.x];
  return { ph: G.phase, shots: G.rallyShots || 0, J,
    root: [+b.root.position.x.toFixed(4), +b.root.position.y.toFixed(4), +b.root.position.z.toFixed(4)],
    camP: camP, camQ: null,
    swing: b.swingState ? b.swingState.type : '' };
}"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.0,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    errs = []
    pg = P.page(b, None, 390, 844, errs, 'rally') if False else ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=rally31' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    # 카메라 내부 접근 확인: S.camera / S.cam 이 없으면 camAt 위치로 대체
    has_cam = pg.evaluate("() => { const S = window.__SR; return { cam: !!S.cam, camera: !!S.camera }; }")
    print('api', has_cam)
    N = int(SECS * 60)
    snaps = []
    recs = []
    shot_every = 18   # 0.3초
    for i in range(N):
        r = pg.evaluate(STEP, {'k': i})
        recs.append(r)
        if i % shot_every == 0:
            pg.screenshot(path=os.path.join(OUT, 'rl31-%s-%03d.png' % (TAG, i // shot_every)))
            snaps.append(i // shot_every)
    # --- 분석 ---
    def ang(q1, q2):
        d = abs(q1[0]*q2[0] + q1[1]*q2[1] + q1[2]*q2[2] + q1[3]*q2[3])
        d = min(1.0, d)
        return 2 * 57.2958 * __import__('math').acos(d)
    cam_step = []
    cam_rot = []
    root_step = []
    jmax = []
    jarg = []
    prev_rs = 0.0
    for a, c in zip(recs, recs[1:]):
        rs = sum((x - y) ** 2 for x, y in zip(a['root'], c['root'])) ** 0.5
        tele = rs > 0.25 or prev_rs > 0.25
        prev_rs = rs
        root_step.append(rs)
        if a['camP'] and c['camP'] and not tele:
            cam_step.append(sum((x - y) ** 2 for x, y in zip(a['camP'], c['camP'])) ** 0.5)
        if a.get('camQ') and c.get('camQ'):
            cam_rot.append(ang(a['camQ'], c['camQ']))
        dj = [abs(x - y) * 57.2958 for x, y in zip(a['J'], c['J'])]
        jarg.append(-1 if tele else max(range(len(dj)), key=lambda k: dj[k]))
        jmax.append(-1 if tele else max(dj))   # v1.28.31 — 텔레포트 프레임 제외
    import statistics as st
    def sm(v):
        if not v:
            return None
        s = sorted(v)
        return {'p50': round(s[len(s) // 2], 3), 'p95': round(s[int(len(s) * 0.95)], 3), 'max': round(s[-1], 3), 'maxAt': int(max(range(len(v)), key=lambda k: v[k]))}
    out = {
        'frames': N, 'frames_phases': {k: sum(1 for r in recs if r['ph'] == k) for k in set(r['ph'] for r in recs)},
        'maxShots': max(r['shots'] for r in recs),
        'swings': sum(1 for r in recs if r['swing']),
        'camStep_m': sm(cam_step), 'camRot_deg': sm(cam_rot), 'rootStep_m': sm(root_step), 'jointMax_deg': sm(jmax),
        'errs': errs[:5],
    }
    print(json.dumps(out, ensure_ascii=False))
    # 큰 튐 프레임 나열 (joint > 25°/f 또는 camRot > 6°/f)
    spikes = []
    for i, v in enumerate(jmax):
        if v > 25 or (cam_rot and cam_rot[i] > 6):
            spikes.append({'f': i, 'ph': recs[i + 1]['ph'], 'sw': recs[i + 1]['swing'], 'jmax': round(v, 1), 'camRot': round(cam_rot[i], 2) if cam_rot else None})
    print('spikes>25deg:', json.dumps(spikes[:25], ensure_ascii=False))
    open(os.path.join(OUT, 'rl31-%s.json' % TAG), 'w').write(json.dumps({'summary': out, 'spikes': spikes}, ensure_ascii=False, indent=1))
    JN = ['hips.y', 'torso.x', 'torso.y', 'torso.z', 'hipL.x', 'hipL.z', 'kneeL.x', 'hipR.x', 'hipR.z', 'kneeR.x', 'shL.x', 'shR.x', 'elbR.x']
    top = sorted(range(len(jmax)), key=lambda k: -jmax[k])[:15]
    print('top joint jumps (teleport 제외):', json.dumps([{'f': k, 'ph': recs[k + 1]['ph'], 'sw': recs[k + 1]['swing'], 'j': JN[jarg[k]] if jarg[k] >= 0 else 'tele', 'deg': round(jmax[k], 1), 'rootStep': round(root_step[k], 3)} for k in top], ensure_ascii=False))
    open(os.path.join(OUT, 'rl31-%s-frames.json' % TAG), 'w').write(json.dumps({'jmax': [round(v, 2) for v in jmax], 'jarg': jarg, 'JN': JN, 'rootStep': [round(v, 3) for v in root_step], 'camStep': [round(v, 3) for v in cam_step], 'ph': [r['ph'] for r in recs], 'sw': [r['swing'] for r in recs], 'shots': [r['shots'] for r in recs],
        'J': [[round(x, 3) for x in r['J']] for r in recs], 'root': [r['root'] for r in recs]}))
    b.close()

# 시트 (0.3초 간격 → 8열)
idx = list(range(0, len(snaps), 8))
CW, CH = 195, 422
sheet = Image.new('RGB', (CW * 8, (CH + 14) * len(idx)), (16, 18, 22))
d = ImageDraw.Draw(sheet)
for r, i0 in enumerate(idx):
    for c in range(8):
        k = i0 + c
        if k >= len(snaps):
            break
        fp = os.path.join(OUT, 'rl31-%s-%03d.png' % (TAG, k))
        if os.path.exists(fp):
            sheet.paste(Image.open(fp).convert('RGB').resize((CW, CH), Image.LANCZOS), (c * CW, r * (CH + 14) + 14))
        d.text((c * CW + 3, r * (CH + 14) + 2), '%s  t=%.1fs' % (TAG, k * 0.3), fill=(255, 220, 90))
sheet.save(os.path.join(OUT, 'rl31-%s-sheet.png' % TAG))
print('sheet', os.path.join(OUT, 'rl31-%s-sheet.png' % TAG), sheet.size)
