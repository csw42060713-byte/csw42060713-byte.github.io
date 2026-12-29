# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.63 검증 — 경기장 배경·관중석·채광창·아치 트러스·사선 햇빛·고대비 네트·힙 실루엣.

  python3 test/verify-v12863.py            # 로컬
  python3 test/verify-v12863.py --live     # 라이브 (?nocache=12863)

  A 정적: 버전 1.28.63 통일 · court.js(crowd backdrop 2048×512 일러스트 관중석 · 채광창 밴드 2048×512 ·
          아치 트러스 인스턴스 · 사선 햇빛 인스턴스 · 채광창 지붕 1024² · LED 리본 · 고대비 네트 테이프/격자) ·
          athlete.js(힙 실루엣 프로파일) · 구 브랜드 0 · 회귀 테스트 버전 참조
  B 인게임 3인칭 390: 드로우콜 ≤360 · 가로 넘침 0 · lookState · 채광창 밝기/관중석 명암·채도 픽셀 실측(셔틀 대비)
  C 인게임 1인칭 390: 드로우콜 ≤360 · 네트 격자·흰 테이프 픽셀 실측 · 채광창/관중석 구도
  D 스매시 측면 390: 힙 실루엣(seat z 두께 −) s· 캡처 · 드로우콜 · 스매시 임팩트 순간 드로우콜 ≤360
  E 320×568: 인게임 드로우콜 ≤360 · 넘침 0
  F 캡처 저장: v12863-ingame-3p-390 · v12863-ingame-1p-390 · v12863-smash-side-390 · v12863-arena-compare(전/후)
  G 콘솔 오류·페이지 예외 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch63'
os.makedirs(SCR, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9367
VER = '1.28.63'
TAG = 'v12863-live' if args.live else 'v12863'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12863&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12863' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12863' if args.live else 'nc=12863') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/court.js', 'js/athlete.js', 'js/main.js', 'manifest.webmanifest']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, crt, ath, mn, pkg, prv, mf = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/court.js'],
                                             texts['js/athlete.js'], texts['js/main.js'], texts['package.json'], texts['privacy.html'], texts['manifest.webmanifest'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('assets/keyart-splash.jpg?v=' + VER) in css
      and ('"version": "%s"' % VER) in pkg and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in prv,
      {'ver': html.count(VER)})

mk_c = {
    'stadium': ("const stadiumTex = canvasTex(2048, 512, paintStadiumBackdrop);" in crt and "stadium.name = 'stadium-backdrop';" in crt
                and "new THREE.PlaneGeometry(25.6, 6.4)" in crt and "stadium.position.set(0, 3.2, 12.6);" in crt and 'function paintStadiumBackdrop' in crt),
    'skyband': ("const skyTex = canvasTex(2048, 512, paintSkyBand);" in crt and "skyBand.name = 'skylight-band';" in crt and 'function paintSkyBand' in crt),
    'arch': ("archTruss.name = 'arch-truss';" in crt and 'ARCH_HALF = 13.8, ARCH_BASE = 7.15, ARCH_RISE = 2.55' in crt and 'for (const z of [12.95, 11.75])' in crt),
    'rays': ("rays.name = 'god-rays';" in crt and 'RAY_DEFS' in crt and 'blending: THREE.AdditiveBlending' in crt and '[4.6, 10.6, -0.9, 2.2, 2.6]' in crt),
    'roof': ("ceil.name = 'skylight-roof';" in crt and 'const ceilTex = canvasTex(1024, 1024' in crt and 'skyPane(' in crt),
    'led': ("led.name = 'stage-led';" in crt and 'led.position.set(0, 3.94, 12.52);' in crt and 'const makeLed = (title, sub, accent) => canvasTex(1024, 160' in crt),
    'ribbon': ("farRibbon.name = 'far-led-ribbon';" in crt and 'new THREE.PlaneGeometry(16.6, 0.95)' in crt),
    'net': ("tapeH = 0.078;" in crt and 'const tapeTex = canvasTex(256, 32' in crt and "tape.name = 'net-tape';" in crt and 'const tapeShadow' in crt
            and 'const postWhite' in crt and 'const wires = new THREE.LineSegments(' in crt and "netMesh.name = 'net-mesh';" in crt),
    'netgrid': ("const netTex = canvasTex(1024, 128" in crt and 'const cell = 8;' in crt and "[[2.3, 'rgba(7,20,32,0.52)'], [1.15, 'rgba(246,252,249,0.97)']]" in crt),
    'crowd': ("new THREE.CapsuleGeometry(0.128, 0.30, 4, 8)" in crt and 'seatCells.sort((a, b) => (a[1] - b[1])' in crt and 'farCrowd =' not in crt and 'farHeads' not in crt
              and 'const colors = [0x2a5f9e, 0x3273b8, 0x204a80, 0x3a82c4];' in crt),
    'instancing': ('const panelsBack = new THREE.InstancedMesh(panelGeo, panelMat, 13);' in crt and 'const hiTruss = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), trussHiMat, 36);' in crt
                   and 'const lightPanels = new THREE.InstancedMesh(' in crt and 'const ads = new THREE.InstancedMesh(adGeo, adMat, adSpots.length);' in crt
                   and 'const fencePl = new THREE.InstancedMesh(fenceGeo, fenceMat, 20);' in crt and 'const corkI = new THREE.InstancedMesh(cGeo, propCork, 6);' in crt),
    'mat': ('const matTex = canvasTex(512, 1024' in crt and "grd.addColorStop(0, '#9cc0b0');" in crt and "tones = ['#cf9557'" in crt),
    'look': ('lookState: () => ({' in crt and 'backdrop:' in crt and 'net: { tapeH: 0.078' in crt),
}
check('A2 court.js v%s 마커 — 일러스트 관중석 2048×512·채광창 밴드 2048×512·아치 트러스 2열·사선 햇빛 5장·채광창 지붕 1024²·LED 리본·고대비 네트(테이프 0.078·격자 8px 2중 스트로크)·관중 재배치·인스턴싱·매트 대비' % VER,
      all(mk_c.values()), {k: v for k, v in mk_c.items() if not v})

mk_a = {
    'seat_lower': ('[0.150, -0.080], [0.158, -0.055], [0.176, -0.028],' in ath and '(y) => 0.66 + y * 0.95' in ath),
    'seat_top_keep': ('[0.188, 0.000], [0.181, 0.026], [0.158, 0.040], [0.124, 0.052], [0.098, 0.064]' in ath),
    'waist_slim': ('this.shortsMat, 22, 0.66);' in ath and 'this.accentMat, 24, 0.68);' in ath),
    'v62_keep': ("this.overK = 0" in ath and "wtLoad" in ath and 'const cap = 14 * 0.017453292519943295 * 60 * dt;' in ath),
}
check('A3 athlete.js v%s 마커 — 힙 실루엣 프로파일(0.148→0.188 완만·z 0.66+y*0.95) · 윗단 감춤 값(v1.28.60) 유지 · waistBand/Line z 0.66/0.68 · v1.28.62 스매시 체중이동/스냅 유지' % VER,
      all(mk_a.values()), {k: v for k, v in mk_a.items() if not v})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE', 'SHUTTLE', 'RALLY']
hits = [f + ':' + pat for f in ('js/court.js',) for pat in OLD_BRAND if pat in texts[f]]
check('A4 구 브랜드 문구 잔존 0건 (court.js — SHUTTLE/RALLY 포함)', len(hits) == 0, {'hits': hits[:6]})

if not args.live:
    bad_ref = []
    for f in ['verify-v12859.py', 'verify-v12860.py', 'verify-v12861.py']:
        s = open(os.path.join(ROOT, 'test', f), encoding='utf-8').read()
        if "VER = '1.28.63'" not in s or 'nc=12863' not in s or 'nocache=12863' not in s:
            bad_ref.append(f)
    check('A5 회귀 테스트 버전 참조 갱신 — verify-v12859/60/61 VER 1.28.63 · nc/nocache 12863', len(bad_ref) == 0, {'bad': bad_ref})

# ================= 런타임 =================
with sync_playwright() as pw:
    br = P.launch(pw)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, '390')

    # ---------- B. 3인칭 인게임 390 ----------
    r3 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120);
      S.start({ view: '3p', diff: 'c' }); S.step(0.35); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.serve('long'); S.step(0.26);
      const d = document.documentElement; const over = [];
      document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: S.G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 5),
        look: S.arena.look(), cam: S.arena.cam(),
        pp: { top: S.arena.project(0, 6.4, 12.6), bot: S.arena.project(0, 0, 12.6), skyMid: S.arena.project(0, 9.2, 13.15), ribbon: S.arena.project(0, 3.94, 12.52) } }; }""")
    pg.wait_for_timeout(140)
    ok3p = shot(pg, OUT + '/v12863-ingame-3p-390.png')
    lk = r3['look'] or {}
    check('B1 3인칭 390 인게임: phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s) · 캡처 %s' % (
          r3['phase'], r3['calls'], r3['sw'], r3['cw'], r3['over'] or '-', ok3p),
          r3['phase'] in ('serve', 'rally') and r3['calls'] <= 360 and r3['sw'] <= r3['cw'] + 1 and len(r3['over']) == 0 and ok3p, r3['calls'])
    check('B2 경기장 배경 상태: 관중석 배경 %s · 채광창 밴드 %s · 지붕 %s · 아치 %d본(정점 y %.2f) · 사선 햇빛 %d장(op %.2f) · LED %s' % (
          lk.get('backdrop', {}).get('tex'), lk.get('skyBand', {}).get('tex'), lk.get('roof', {}).get('tex'),
          lk.get('arch', {}).get('instances', 0), lk.get('arch', {}).get('apex', 0), lk.get('rays', {}).get('instances', 0), lk.get('rays', {}).get('opacity', 0), lk.get('led', {}).get('pos')),
          lk.get('backdrop', {}).get('tex') == [2048, 512] and lk.get('skyBand', {}).get('tex') == [2048, 512] and lk.get('roof', {}).get('tex') == [1024, 1024]
          and lk.get('arch', {}).get('instances') == 112 and lk.get('rays', {}).get('instances') == 5 and lk.get('net', {}).get('tapeH') == 0.078
          and lk.get('net', {}).get('tex') == [1024, 128] and lk.get('net', {}).get('tapeMap') is True and lk.get('net', {}).get('tapeShadow') is True,
          lk)

    try:
        from PIL import Image
        im = Image.open(OUT + '/v12863-ingame-3p-390.png').convert('RGB')
        px = im.load()

        def stats(img, y0, y1, x0=0, x1=390):
            p = img.load()
            v = [p[x, y] for y in range(y0, y1) for x in range(x0, x1)]
            n = len(v)
            return {
                'lum': round(sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in v) / n, 1),
                'sat': round(sum(1 for r, g, b in v if max(r, g, b) - min(r, g, b) >= 55) / n, 3),
                'navy': round(sum(1 for r, g, b in v if b > r + 12 and b < 120 and r < 70) / n, 3),
                'lime': round(sum(1 for r, g, b in v if g >= 185 and r >= 150 and b <= 125) / n, 3),
                'sky': round(sum(1 for r, g, b in v if b >= 190 and b >= r + 8 and g >= 150) / n, 3),
            }

        st_sky = stats(im, 90, 180)       # 채광창 밴드
        st_low = stats(im, 200, 300)        # 위층 관중석
        st_low2 = stats(im, 300, 380)       # 아래층 관중석 + LED 리본
        check('B3 3인칭 캡처 픽셀 실측: 채광창 밴드 밝기 %.0f·하늘색 %.0f%% · 관중석 밝기 %.0f/%.0f(어두움)·채도 %.0f%%/%.0f%%·네이비 %.0f%%/%.0f%% · 라임 %.1f%%' % (
              st_sky['lum'], st_sky['sky'] * 100, st_low['lum'], st_low2['lum'], st_low['sat'] * 100, st_low2['sat'] * 100,
              st_low['navy'] * 100, st_low2['navy'] * 100, max(st_low['lime'], st_low2['lime']) * 100),
              st_sky['lum'] >= 170 and st_sky['sky'] >= 0.35 and st_low['lum'] <= 135 and st_low2['lum'] <= 135
              and st_low['sat'] >= 0.35 and st_low2['sat'] >= 0.35 and st_low['navy'] >= 0.2 and st_low2['navy'] >= 0.2
              and max(st_low['lime'], st_low2['lime']) >= 0.02,
              {'sky': st_sky, 'upper': st_low, 'lower': st_low2})

        # 네트: 흰 테이프 줄(밝기 급등 행)이 3인칭 화면(400~460px)에 존재
        rows = []
        for y in range(410, 470):
            row = [px[x, y] for x in range(90, 300)]
            rows.append((y, sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in row) / len(row)))
        bright_rows = [y for y, l in rows if l >= 222]
        check('B4 3인칭 네트 흰 테이프 띠: 밝은 행 %s (밝기 최대 %.0f) — 관중석·리본(밝기 %.0f) 위로 테이프가 또렷' % (
              bright_rows[:6], max(l for _, l in rows), st_low2['lum']),
              len(bright_rows) >= 2 and max(l for _, l in rows) >= 228, {'bright': bright_rows[:8], 'max': round(max(l for _, l in rows), 1)})
    except Exception as ex:
        check('B3/B4 픽셀 실측', False, str(ex))

    # ---------- 스매시 임팩트 순간 드로우콜 ----------
    imp = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket();
      S.setTrophy(120); S.start({ view: '3p' }); S.step(0.25); S.ui.hint('');
      const base = S.info().calls;
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      let hitCalls = 0, hit = 0;
      for (let i = 0; i < 80; i++) { S.step(1 / 120); if ((G.matchStats.hits || 0) >= 1 && !hit) { hit = G.matchStats.hits; hitCalls = S.info().calls; break; } }
      return { base, hit, hitCalls }; }""")
    check('D1 스매시 임팩트 순간 드로우콜: 기본 %d · 임팩트 %d (둘 다 ≤360)' % (imp['base'], imp['hitCalls']),
          imp['hit'] >= 1 and imp['base'] <= 360 and 0 < imp['hitCalls'] <= 360, imp)

    # ---------- C. 1인칭 390 ----------
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120);
      S.start({ view: '1p', diff: 'c' }); S.step(0.45); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.serve('long'); S.step(0.26); }""")
    pg.wait_for_timeout(140)
    r1 = pg.evaluate("""() => { const S = window.__SR; const d = document.documentElement; const over = [];
      document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: S.G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 5),
        netTop: S.arena.project(0, 1.55, 0), netBot: S.arena.project(0, 0.76, 0) }; }""")
    ok1p = shot(pg, OUT + '/v12863-ingame-1p-390.png')
    check('C1 1인칭 390 인게임: phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s) · 캡처 %s' % (
          r1['phase'], r1['calls'], r1['sw'], r1['cw'], r1['over'] or '-', ok1p),
          r1['phase'] in ('serve', 'rally') and r1['calls'] <= 360 and r1['sw'] <= r1['cw'] + 1 and len(r1['over']) == 0 and ok1p, r1['calls'])
    try:
        from PIL import Image
        im1 = Image.open(OUT + '/v12863-ingame-1p-390.png').convert('RGB')
        p1 = im1.load()
        # 네트 격자: 테이프 아래(상단 1.55 → 화면 좌표) 구간에서 가로 방향 밝기 진동이 규칙적으로 반복되는지
        ty = int(r1['netTop']['y'])
        by = int(r1['netBot']['y'])
        ymid = max(ty + 30, min(by - 20, ty + (by - ty) // 2))
        line = [sum(p1[x, yy]) / 3 for yy in range(ymid - 10, ymid + 10) for x in range(40, 350)]
        mn = min(line); mx = max(line)
        rowvals = [sum(0.299 * p1[x, ymid][0] + 0.587 * p1[x, ymid][1] + 0.114 * p1[x, ymid][2] for x in range(40, 350)) / 310.0 for ymid2 in [0]]
        # 한 행에서 밝기 스윙(실·구멍 교차) 세기: 인접 픽셀 차이 평균
        diffs = []
        for yy in (ymid - 4, ymid, ymid + 4):
            rv = [0.299 * p1[x, yy][0] + 0.587 * p1[x, yy][1] + 0.114 * p1[x, yy][2] for x in range(40, 350)]
            diffs.append(sum(abs(rv[i + 1] - rv[i]) for i in range(len(rv) - 1)) / (len(rv) - 1))
        # 테이프: netTop y 부근 가로줄의 밝은 픽셀 비율
        tape_row = [p1[x, max(4, ty + 6)] for x in range(30, 360)]
        tape_white = sum(1 for r, g, b in tape_row if r >= 225 and g >= 228 and b >= 225) / len(tape_row)
        check('C2 1인칭 네트 픽셀 실측: 테이프 행 흰 픽셀 %.0f%% (y=%d) · 격자 행 밝기 스윙 %.1f(인접 차) · 밝기 범위 %d~%d' % (
              tape_white * 100, ty + 6, sum(diffs) / len(diffs), mn, mx),
              tape_white >= 0.45 and (sum(diffs) / len(diffs)) >= 6.0, {'tape': round(tape_white, 3), 'diff': round(sum(diffs) / len(diffs), 2), 'ty': ty, 'by': by})
    except Exception as ex:
        check('C2 1인칭 네트 픽셀 실측', False, str(ex))

    # ---------- D. 스매시 측면(힙 실루엣) ----------
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
      document.getElementById('hud').style.opacity = '0'; const m = document.getElementById('menu'); if (m) m.classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      document.getElementById('scene').style.visibility = 'visible'; }""")
    pg.wait_for_timeout(120)
    hip = pg.evaluate("""() => { const S = window.__SR; const b = S.body();
      const bb = (m) => { const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); const x = g.boundingBox;
        return { x: +(x.max.x - x.min.x).toFixed(3), y: +(x.max.y - x.min.y).toFixed(3), z: +(x.max.z - x.min.z).toFixed(3) }; };
      const kids = b.hips.children;
      return { seat: bb(kids[2]), waistBand: bb(kids[0]), waistLine: bb(kids[1]), count: kids.length }; }""")
    SIDE_JS = """(pv) => { const S = window.__SR; S.poseLab({ ready: 0.3, crouch: 0.25, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 24);
      const P = S.state().p; S.camAt(P.x - 3.15, 1.58, P.z + 2.55, P.x, 1.30, P.z + 0.15, 44); }"""
    pg.evaluate(SIDE_JS, 0.44)
    oksm = shot(pg, OUT + '/v12863-smash-side-390.png')
    check('D2 스매시 측면 힙 실루엣: seat 두께 x %.3f / z %.3f (이전 z 0.263) · waistBand z %.3f (이전 0.228) · waistLine z %.3f · 캡처 %s' % (
          hip['seat']['x'], hip['seat']['z'], hip['waistBand']['z'], hip['waistLine']['z'], oksm),
          oksm and hip['seat']['z'] <= 0.255 and hip['seat']['x'] >= 0.36 and hip['waistBand']['z'] <= 0.21 and hip['waistLine']['z'] <= 0.215, hip)

    # 4컷 시트(작업용)
    try:
        from PIL import Image
        frames = [(0.20, '① 로딩'), (0.30, '② 코킹'), (0.44, '③ 힙턴 · 발 교차'), (0.60, '④ 임팩트')]
        cell = (240, 360)
        sheet = Image.new('RGB', (cell[0] * 4, cell[1]), (246, 248, 249))
        for ci, (pv, _lab) in enumerate(frames):
            pg.evaluate(SIDE_JS, pv)
            f = SCR + '/sm63-%d.png' % int(pv * 100)
            pg.screenshot(path=f)
            sheet.paste(Image.open(f).convert('RGB').resize(cell, Image.LANCZOS), (ci * cell[0], 0))
        sheet.save(OUT + '/v12863-smash-side-sheet.png')
        pg.evaluate("() => { document.getElementById('hud').style.opacity = ''; }")
    except Exception as ex:
        print('sheet err', ex)

    # ---------- E. 320 ----------
    pg2 = P.page(br, BASE, 320, 568, errs, '320')
    pg2.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p', diff: 'c' }); S.step(0.35); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    pg2.wait_for_timeout(140)
    r32 = pg2.evaluate("""() => { const S = window.__SR; const d = document.documentElement; const over = [];
      document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: S.G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 5) }; }""")
    ok32 = shot(pg2, SCR + '/v12863-ingame-320.png')
    check('E1 320×568 인게임: phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s) · 캡처 %s' % (
          r32['phase'], r32['calls'], r32['sw'], r32['cw'], r32['over'] or '-', ok32),
          r32['phase'] in ('serve', 'rally') and r32['calls'] <= 360 and r32['sw'] <= r32['cw'] + 1 and len(r32['over']) == 0 and ok32, r32['calls'])

    # ---------- F. 전/후 비교 시트 ----------
    try:
        from PIL import Image, ImageDraw, ImageFont
        before_p = '/workspace/work/scratch63/live12862-3p-390.png'   # 배포 전 라이브 v1.28.62 실측
        if not os.path.exists(before_p):
            before_p = '/workspace/work/scratch63/base-3p-390.png'
        a = Image.open(before_p).convert('RGB')
        b = Image.open(OUT + '/v12863-ingame-3p-390.png').convert('RGB')
        w, h = a.size
        sheet = Image.new('RGB', (w * 2 + 12, h + 34), (10, 22, 34))
        dr = ImageDraw.Draw(sheet)
        try:
            fnt = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 18)
        except Exception:
            fnt = ImageFont.load_default()
        dr.text((8, 6), 'BEFORE  v1.28.62  (326콜)', fill=(200, 224, 240), font=fnt)
        dr.text((w + 20, 6), 'AFTER  v1.28.63  (%d콜)' % r3['calls'], fill=(214, 255, 79), font=fnt)
        sheet.paste(a, (0, 34)); sheet.paste(b, (w + 12, 34))
        sheet.save(OUT + '/v12863-arena-compare.png')
        check('F1 전/후 비교 시트(v12863-arena-compare.png): 이전 v1.28.62 vs v1.28.63 · %dx%d' % sheet.size, sheet.size[0] == w * 2 + 12 and sheet.size[1] == h + 34, {'size': sheet.size})
    except Exception as ex:
        check('F1 전/후 비교 시트', False, str(ex))

    # ---------- G. 콘솔/한글 ----------
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && (n.parentElement.id || n.parentElement.className) || '') + ':' + n.nodeValue.slice(0, 20)); }
      return out.slice(0, 4); }""")
    check('G1 콘솔 오류·페이지 예외 0 · 한글 깨짐 0', len(errs) == 0 and len(kr) == 0, {'errs': errs[:4], 'kr': kr})
    br.close()

summary = {'version': 'v1.28.63', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
