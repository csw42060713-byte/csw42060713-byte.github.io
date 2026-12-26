# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.41 검증 — 3D 체육관·관중·조명·소품 디테일 업그레이드(프레임 유지).

  python3 test/verify-v12841.py [--live]
"""
import argparse
import io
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

PORT = 9441
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12841&test=1'
    TAG = 'v12841-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12841' % PORT
    TAG = 'v12841'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:340] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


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
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12841').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
        csrc = urllib.request.urlopen(BASE.split('?')[0] + 'js/court.js?v=1.28.41').read().decode('utf-8')
        msrc = urllib.request.urlopen(BASE.split('?')[0] + 'js/main.js?v=1.28.41').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12841' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
        csrc = open(os.path.join(ROOT, 'js/court.js'), encoding='utf-8').read()
        msrc = open(os.path.join(ROOT, 'js/main.js'), encoding='utf-8').read()
    check('A1 index v1.28.41 + ?v=1.28.41', 'v1.28.41' in html and '?v=1.28.41' in html and 'v1.28.40' not in html, {'v': html.count('1.28.41')})
    check('A2 package.json 1.28.41', '"version": "1.28.41"' in pkg, None)

    # ---------- B. 코드 경로(디테일 요소가 실제로 들어있는지) ----------
    src_ok = {
        'woodFloor': "roughness: 0.26, metalness: 0.06, color: 0xf2e4d0, envMapIntensity: 1.35" in csrc and "tones = ['#d3a469'" in csrc,
        'netMesh': "g.fillRect(x - 0.9, y - 0.9, 2.2, 2.2)" in csrc and 'netTex.repeat.set(6, 1)' in csrc,
        'lightPanel': "MeshBasicMaterial({ map: panelTex, toneMapped: false, color: 0xffffff })" in csrc and "for (let i = 0; i < 4; i++)" in csrc,
        'beams': "new THREE.InstancedMesh(beamGeo, beamMat, 12)" in csrc and "CylinderGeometry(0.42, 1.55, 7.2, 14, 1, true)" in csrc,
        'crowdStand': "const stand = cRnd() < 0.3;" in csrc and "const stand = fRnd() < 0.3;" in csrc and 'hairCols' in csrc and 'skinCols' in csrc,
        'crowdAnim': 'function poseCrowd(t, ck)' in csrc and 'crowdAcc >= 1 / 30' in csrc,
        'scoreboard': 'function drawScore(me, ai)' in csrc and "sbGroup.name = 'courtside-scoreboard'" in csrc,
        'mainHooks': "if (gym && gym.setScore) gym.setScore(m.points.me, m.points.ai);" in msrc and "gym.cheer(win ? (res.setEnded ? 1 : 0.86) : 0.42)" in msrc,
    }
    check('B1 코드 경로: 메이플 마루(roughness 0.26·envMap 1.35) · 네트 매듭 메시 · 4구 LED 패널 · 빛 기둥 인스턴스 12 · 관중 서있는 3할 · 30Hz poseCrowd · 전자 점수판 · main 훅',
          all(src_ok.values()), src_ok)

    # ---------- C. 관중 구성 · 단계별 인원 · 흔들림 ----------
    pg.evaluate("() => { const S = window.__SR; S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")
    c4 = pg.evaluate("() => window.__SR.arena.crowd()")
    st_ratio = c4['standing'] / max(1, c4['near'] + c4['far'])
    check('C1 체전 결승 관중: near 150 · far 70 · 서 있는 관중 18~42%(실측 27%) · 응원 팔 에이전트 73쌍(146) · 빛 기둥 12 · 평상시 팔 count 0',
          c4['near'] == 150 and c4['far'] == 70 and 0.18 <= st_ratio <= 0.42 and c4['armAgents'] == 73 and c4['armCap'] == 146 and c4['beamCount'] == 12 and c4['arms'] == 0,
          c4)
    stages = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const [k, t] of [['school', 0], ['national', 2], ['champ', 4]]) { S.setTier(t); S.start({ diff: 'mid', view: '3p' }); S.step(0.1); const c = S.arena.crowd(); out[k] = { near: c['near'], far: c['far'], standing: c['standing'] }; }
      S.setTier(4); return out; }""")
    check('C2 무대 단계별 관중 수 유지: school 54/28 · national 116/56 · champ 150/70 (단계마다 서 있는 관중 포함)',
          stages['school']['near'] == 54 and stages['school']['far'] == 28 and stages['national']['near'] == 116 and stages['national']['far'] == 56
          and stages['champ']['near'] == 150 and stages['champ']['far'] == 70 and stages['school']['standing'] > 0,
          {k: stages[k] for k in stages})

    sway = pg.evaluate("""() => { const S = window.__SR; S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.2);
      const probes = [S.arena.probe(0)];
      for (let k = 0; k < 6; k++) { S.step(0.13); probes.push(S.arena.probe(0)); }
      let rng = 0; for (let e = 0; e < 16; e++) { const vs = probes.map((p) => p[e]); rng = Math.max(rng, Math.max.apply(null, vs) - Math.min.apply(null, vs)); }
      return { rng: +rng.toFixed(4), p0: probes[0].slice(0, 4), p3: probes[3].slice(0, 4) }; }""")
    check('C3 평상시 미세한 응원 흔들림: 0.8초 동안 관중 인스턴스 행렬의 회전 성분 변화폭 0.006 이상', sway['rng'] >= 0.006, sway)

    # ---------- D. 득점 반응(환호 · 팔 · 감쇠) ----------
    ch = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      G.phase = 'rally'; G.rallyShots = 8;
      const before = S.arena.crowd().cheer;
      S.award('me', 'IN');
      const afterAward = S.arena.crowd().cheer;
      for (let i = 0; i < 6; i++) S.tick(1 / 60);
      const midC = S.arena.crowd();
      const seq = [];
      for (let k = 0; k < 4; k++) { for (let i = 0; i < 45; i++) S.tick(1 / 60); seq.push(+S.arena.crowd().cheer.toFixed(3)); }
      const endC = S.arena.crowd();
      // 실점 반응은 작게
      S.start({ diff: 'mid', view: '3p' }); S.step(0.2); G.phase = 'rally'; G.rallyShots = 8; S.award('ai', 'OUT');
      const loseC = S.arena.crowd().cheer;
      return { before, afterAward: +afterAward.toFixed(3), mid: { cheer: midC.cheer, arms: midC.arms }, seq, end: { cheer: endC.cheer, arms: endC.arms }, lose: +loseC.toFixed(3) }; }""")
    okd = (ch['before'] == 0 and 0.7 <= ch['afterAward'] <= 0.95 and ch['mid']['arms'] == 146
           and ch['seq'][0] < ch['mid']['cheer'] and ch['seq'][0] > ch['seq'][1] > ch['seq'][2] > ch['seq'][3]
           and ch['end']['cheer'] < 0.05 and ch['end']['arms'] == 0
           and 0.3 <= ch['lose'] <= 0.55)
    check('D1 득점 → 관중 환호(0.86) · 팔 146개 든 자세 · 3초 동안 단조 감쇠 · 끝나면 팔 내림(count 0) · 실점은 작은 반응(0.42)',
          okd, ch)

    # ---------- E. 코트사이드 전자 점수판 ----------
    sb = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.2);
      const s0 = S.arena.score();
      G.phase = 'rally'; G.rallyShots = 4; S.award('me', 'IN');
      const s1 = S.arena.score();
      S.score(3, 2); const s2 = S.arena.score();
      S.score(11, 9); const s3 = S.arena.score();
      S.start({ diff: 'mid', view: '3p' }); S.step(0.1); const s4 = S.arena.score();
      return { s0, s1, s2, s3, s4 }; }""")
    check('E1 전자 점수판: 새 경기 0:0 → 득점 1:0 → 3:2 → 11:9 → 새 경기 0:0 리셋 · 표시 좌표 [-4.78, 1.66, 7.72]',
          sb['s0']['me'] == 0 and sb['s0']['ai'] == 0 and sb['s1']['me'] == 1 and sb['s1']['ai'] == 0
          and sb['s2']['me'] == 3 and sb['s2']['ai'] == 2 and sb['s3']['me'] == 11 and sb['s3']['ai'] == 9
          and sb['s4']['me'] == 0 and sb['s4']['ai'] == 0 and sb['s0']['visible'] and sb['s0']['pos'] == [-4.78, 1.66, 7.72],
          sb)

    # ---------- F. 화면 픽셀 확인(마루 목재색 · 관중 다채색) ----------
    from PIL import Image
    pg.evaluate("""() => { const S = window.__SR; S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.1);
      document.querySelectorAll('#hud,.hud,#stick,#serve-ui,.serve-ui,#hint,#topbar,.topbar,.chips,#chips,.toast,.callout').forEach(e => { if (e) e.style.display = 'none'; });
      S.camAt(4.9, 2.6, 0.0, 4.9, 0.0, 0.05, 40); }""")
    pg.wait_for_timeout(120)
    img = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
    W, H = img.size
    crop = img.crop((int(W * 0.35), int(H * 0.35), int(W * 0.65), int(H * 0.65)))
    px = list(crop.getdata())
    avg = tuple(sum(c[i] for c in px) / len(px) for i in range(3))
    warm = avg[0] - avg[2]
    check('F1 바닥(코트 밖) 픽셀: 메이플 목재의 따뜻한 색(R−B ≥ 25 · 밝기 150+) — 예전 타일(차가운 흰색)과 구분',
          warm >= 25 and avg[0] >= 150 and avg[0] > avg[1] > avg[2], {'avg': [round(v, 1) for v in avg], 'warm': round(warm, 1)})

    pg.evaluate("""() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.1); S.setupRally({ x: 0.5, y: 2.7, z: -1.3, vx: 0.4, vy: -2.6, vz: -3.4, from: 'ai', shots: 4, px: 0.2, pz: -2.7 });
      S.camAt(0, 3.1, 2.0, 0, 1.9, 9.0, 46); }""")
    pg.wait_for_timeout(120)
    img2 = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
    W2, H2 = img2.size
    crop2 = img2.crop((0, int(H2 * 0.28), W2, int(H2 * 0.52)))
    px2 = list(crop2.getdata())
    # 채도(최대-최소 채널) 큰 픽셀 비율 = 다채로운 옷 색
    sat = sum(1 for r, g, bl in px2 if max(r, g, bl) - min(r, g, bl) >= 60) / len(px2)
    check('F2 관중 영역 픽셀: 팀 컬러 옷(채널 차 ≥ 60) 픽셀 4% 이상 — 단조로운 파스텔 캡슐에서 다채색으로',
          sat >= 0.04, {'satRatio': round(sat, 4)})

    # ---------- G. 성능(프레임 유지) ----------
    perf = pg.evaluate("""() => { const S = window.__SR; S.setTier(4); S.start({ diff: 'mid', view: '3p' }); S.step(0.2);
      const p = S.perf();
      const t1 = performance.now(); for (let i = 0; i < 120; i++) S.tick(1 / 60); const tickMs = (performance.now() - t1) / 120;
      S.arena.cheer(1); const t2 = performance.now(); for (let i = 0; i < 60; i++) S.tick(1 / 60); const cheerMs = (performance.now() - t2) / 60;
      return { calls: p.calls, tris: p.tris, geoms: p.geoms, tex: p.tex, tickMs: +tickMs.toFixed(3), cheerMs: +cheerMs.toFixed(3) }; }""")
    check('G1 성능 유지: 드로우콜 ≤ 345 (실측 332 · 이전 329 대비 +3) · 삼각형 ≤ 175k · tick ≤ 0.6ms(관중 30Hz 갱신 포함)',
          perf['calls'] <= 345 and perf['tris'] <= 175000 and perf['tickMs'] <= 0.6 and perf['cheerMs'] <= 0.8, perf)

    check('G2 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.41', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
