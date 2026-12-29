# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.60 검증 — 3D 머리카락 전면 재설계 · 얼굴 CanvasTexture · 유니폼 CanvasTexture · 배너 문구 통일

  python3 test/verify-v12855.py            # 로컬
  python3 test/verify-v12855.py --live     # 라이브 (?nocache=12860)

  A 정적: 버전 1.28.60 · 구 브랜드 문구(SHUTTLE RALLY LEAGUE / SMASH RALLY / SHUTTLE LEAGUE) 잔존 0건 ·
         헤어 셸/가닥 · 얼굴 512² · 유니폼 1024² · 콘/막대 제거 마커 · 라이벌 rival 키트
  B 로비(390·320): 가로 넘침 0 · 3D 캔버스 숨김 · 콘솔 오류 0
  C 인게임 3D(390): 3인칭 · 드로우콜 ≤ 370 · 주인공/라이벌 얼굴·유니폼 CanvasTexture 실측 ·
         머리카락 콘 0개(밀착 헤어 셸+가닥) · 캡처 v12855-ingame-390.png
  D 히어로 정면 근접(v12855-hero-closeup-390.png): 머리 뿔 없음 · 유니폼 비비드 스카이블루/라임 ·
         피부 웜톤 · 카메라 근접 픽셀 실측 · 드로우콜 ≤ 370
  E 히어로 측면/3·4 각도 근접(v12855-hero-side-390.png) + 라이벌 근접(v12855-rival-390.png)
  F 320×568 인게임: 넘침 0
  G 콘솔 오류 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9357
VER = '1.28.60'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12860&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12860' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12860'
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


# ================= A. 정적: 버전 · 소스 마커 · 구 브랜드 문구 0건 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/ui.js', 'js/config.js', 'js/main.js', 'js/store.js', 'js/card.js',
         'js/viewer.js', 'js/racket.js', 'js/effects.js', 'js/athlete.js', 'js/court.js', 'js/online.js', 'js/ai.js', 'js/audio.js', 'js/input.js',
         'js/net.js', 'js/physics.js', 'js/progress.js', 'js/rules.js', 'js/shuttle.js', 'js/shotmap.js', 'js/swipetrail.js', 'js/restview.js', 'js/merge.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})

html = texts['index.html']
check('A1 index.html v%s · ?v=%s · 모듈 체인 전부 ?v=%s · 스플래시/로비 마크업 유지' % (VER, VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and all(k in html for k in ('id="boot" class="screen splash"', 'id="start-main"', 'id="promo-banner"', 'id="challenge-btn"')),
      {'ver': html.count(VER)})
check('A2 package.json %s · sw.js VERSION %s / CACHE court-smash-v · privacy.html v%s' % (VER, VER, VER),
      ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in texts['sw.js']
      and "CACHE = 'court-smash-v'" in texts['sw.js'] and ('v' + VER) in texts['privacy.html'], None)

# 구 브랜드 문구 잔존 0건 — 앱 소스 전체(js/* · index.html · css · sw.js)
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE', 'RALLY  ·', 'Shuttle Rally', 'Smash Rally']
hits = []
for f in FILES:
    t = texts[f]
    for pat in OLD_BRAND:
        if pat in t:
            hits.append(f + ':' + pat)
check('A3 구 브랜드 문구(SHUTTLE RALLY LEAGUE · SMASH RALLY · SHUTTLE LEAGUE) 앱 소스 잔존 0건 (파일 %d개 검사 · %s)' % (len(FILES), hits[:6]),
      len(hits) == 0, {'hits': hits[:8]})
crt = texts['js/court.js']
check('A4 체육관 뒷벽 배너 = COURT SMASH 통일: 스폰서 띠 "COURT SMASH LEAGUE  ·  COURT A" · 광고 보드 "COURT SMASH"(v1.28.60) · 펜스 "COURT SMASH LEAGUE" · 벽 배너 "COURT SMASH"',
      "'COURT SMASH LEAGUE  ·  COURT A'" in crt and "g.fillText('COURT SMASH', w / 2, h / 2 + 2)" in crt and "'COURT SMASH LEAGUE'" in crt
      and "g.fillText('COURT SMASH', w / 2, h / 2 + 6)" in crt
      and 'SHUTTLE' not in crt and 'RALLY' not in crt, {'court_old': [l for l in crt.splitlines() if 'SHUTTLE' in l or 'RALLY' in l][:3]})

ath = texts['js/athlete.js']
am = {
    'hair_shell': 'function buildHairShell()' in ath and 'hairShellPoint' in ath and 'HAIRLINE' in ath,
    'locks': 'function placeLock(' in ath and 'locks.forEach((L) => placeLock(hairG' in ath,
    'no_horn': 'ConeGeometry' not in ath and 'spike(0.036' not in ath and 'hairG.position.y = -0.036' not in ath,
    'no_old_face': 'eyeWhiteMat' not in ath and 'pupilMat' not in ath and 'mouthMat' not in ath,
    'face_tex': 'function drawFace(g, o)' in ath and 'makeCanvasTex(512' in ath and 'this.faceMat = new THREE.MeshStandardMaterial({ map: this.faceTx.tex' in ath,
    'eye_art': "'#fbf8f3'" in ath and 'irx - sd * 7.0' in ath and 'irx + sd * 6.8' in ath and "ig.addColorStop(1, '#b96f2e')" in ath,
    'brow_art': 'browCol' in ath and 'p0x - sd * 2' in ath and 'th0 = 7.4, th1 = 8.8, th2 = 2.2' in ath,
    'jersey_tex': 'function drawJersey(g, S, o)' in ath and 'makeCanvasTex(1024' in ath and 'this.shirtTexMat = new THREE.MeshStandardMaterial({ map: this.jerseyTx.tex, roughness: 0.72' in ath,
    'no_floating': 'vStripe' not in ath and 'backStripe' not in ath and 'sideStripe' not in ath and 'chevron' not in ath and 'jerseyNumber' not in ath,
    'tone': 'function deepHex(' in ath and 'function accentTone(' in ath and 'const SKIN = 0xb56341' in ath,
    'hair_matte': "this.hairMat = mat(this.kitColors.hair, { roughness: 0.92, metalness: 0 })" in ath,
    'rival': 'this.isRival = !!kit.rival' in ath and 'function drawFace' in ath and 'if (!rival)' in ath,
    'redraw': 'this.jerseyTx.redraw(' in ath and 'this.faceTx.redraw(' in ath,
}
check('A5 athlete.js 마커: 밀착 헤어 셸+납작 가닥 · 콘(뿔)/구 눈·입·눈썹 제거 · 얼굴 512² CanvasTexture(하이라이트 2점·각진 눈썹·미소/라이벌) · 유니폼 1024²(roughness 0.72) · 떠 있던 3D 막대 제거 · 톤 보정(deepHex·accentTone·SKIN) · 매트 헤어',
      all(am.values()), am)
ai = texts['js/ai.js']
check('A6 상대 라이벌 키트 rival:true 로 Athlete 생성 · setKit 시 색 변경되면 얼굴·유니폼 텍스처 재드로잉',
      'Object.assign({ rival: true }, this.style.kit)' in ai, None)

W, H = 390, 844
with sync_playwright() as p:
    br = P.launch(p)
    errs = []

    # ================= B. 로비 390 / 320 =================
    pg = P.page(br, BASE, W, H, errs, tag='390')
    pg.wait_for_timeout(200)
    lob = pg.evaluate("""() => { const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      return { menuOn: document.getElementById('app').classList.contains('menu-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
        startMain: document.getElementById('start-main').textContent, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('B1 로비(390×844): 3D 캔버스 숨김 · 시작 버튼 "%s" · 가로 넘침 0' % lob['startMain'],
          lob['menuOn'] and lob['sceneVis'] == 'hidden' and lob['sw'] <= lob['cw'] + 1 and not lob['over'] and '시합 시작' in lob['startMain'],
          {'over': lob['over'][:4]})
    shot(pg, OUT + '/v12855-menu-390.png')

    pg320 = P.page(br, BASE, 320, 568, errs, tag='320')
    pg320.wait_for_timeout(200)
    l3 = pg320.evaluate("""() => { const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      return { menuOn: document.getElementById('app').classList.contains('menu-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('B2 로비(320×568): 3D 캔버스 숨김 · 가로 넘침 0', l3['menuOn'] and l3['sceneVis'] == 'hidden' and l3['sw'] <= l3['cw'] + 1 and not l3['over'], l3)
    shot(pg320, OUT + '/v12855-menu-320.png')
    pg320.context.close()

    # ================= C. 인게임 3D (390) =================
    ig = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      const b = S.body(), o = S.opp(), ra = o.athlete;
      const cv = (tx) => { const c = tx.canvas, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let blue = 0, lime = 0, dark = 0, navy = 0, white = 0, red = 0, n = 0;
        for (let i = 0; i < d.length; i += 4 * 9) { const r = d[i], g = d[i + 1], bl = d[i + 2]; n++;
          if (bl > 170 && bl > r + 80 && bl > g + 40) blue++;
          if (g > 150 && r > 80 && bl < 120 && g > bl + 80) lime++;
          if (r < 80 && g < 70 && bl < 70) dark++;
          if (r < 70 && g < 95 && bl >= 80 && bl < 170) navy++;
          if (r > 230 && g > 225 && bl > 205) white++;
          if (r >= 125 && g < 90 && bl < 110 && r > g + 50) red++; }
        return { w: c.width, h: c.height, blue: blue, lime: lime, dark: dark, navy: navy, white: white, red: red, n: n }; };
      const headInfo = (a) => { let cone = 0, hair = 0, meshes = 0, hairTris = 0; const mats = [];
        a.head.traverse((m) => { if (!m.isMesh) return; if (m.parent && m.parent.visible === false) return; meshes++; if (m.geometry && /Cone/.test(m.geometry.type || '')) cone++;   /* v1.28.60 — 숨겨진 여자 헤어 그룹(포니테일·여자 가닥)은 제외하고 보이는 남자 헤어만 셉니다 */
          if (m.material === a.hairMat || m.material === a.hairHiMat) { hair++; const g = m.geometry; hairTris += g.index ? g.index.count / 3 : (g.attributes.position ? g.attributes.position.count / 3 : 0); } });
        return { cone, hair, meshes, hairTris: Math.round(hairTris) }; };
      const torso = () => { let tex = 0, box = 0; b.torso.traverse((m) => { if (!m.isMesh) return; if (m.material === b.shirtTexMat) tex++; }); b.torso.children.forEach((m) => { if (m.isMesh && m.geometry && m.geometry.type === 'BoxGeometry') box++; }); return { tex, box }; };
      return { phase: S.G.phase, view: S.G.view, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, appCls: document.getElementById('app').className,
        kit: { shirt: b.shirtMat.color.getHexString(), shorts: b.shortsMat.color.getHexString(), accent: b.kitColors.accent.toString(16), hair: b.hairMat.color.getHexString(), hairHi: b.hairHiMat.color.getHexString() },
        heroFace: cv(b.faceTx), heroJersey: cv(b.jerseyTx), faceTexObj: !!(b.faceTx.tex.isCanvasTexture && b.faceTx.tex.colorSpace === 'srgb'),
        jerseyTexObj: !!(b.jerseyTx.tex.isCanvasTexture && b.jerseyTx.tex.colorSpace === 'srgb'), head: headInfo(b), torso: torso(),
        rival: { flag: ra.isRival, face: cv(ra.faceTx), jersey: cv(ra.jerseyTx), head: headInfo(ra), hair: ra.hairMat.color.getHexString(), shirt: ra.kitColors.shirt.toString(16) },
        info: S.info() }; }""")
    check('C1 인게임 3D: 3인칭(phase %s) · #scene visible · 주인공 셔츠 #%s · 반바지 #%s · 라임 #%s · 헤어 #%s/#%s' % (
          ig['phase'], ig['kit']['shirt'], ig['kit']['shorts'], ig['kit']['accent'], ig['kit']['hair'], ig['kit']['hairHi']),
          ig['phase'] in ('serve', 'rally') and ig['sceneVis'] == 'visible' and ig['appCls'] == ''
          and ig['kit']['shirt'] == '18a4f0' and ig['kit']['shorts'] == '1a2d5a' and ig['kit']['accent'] == 'b4f034' and ig['kit']['hair'] == '24262b', ig['kit'])
    check('C2 주인공 얼굴 CanvasTexture 512²: srgb %s · 캔버스 %dx%d · 흰자/하이라이트 %d · 어두운 속눈썹/홍채/눈썹 %d (표본 %d)' % (
          ig['faceTexObj'], ig['heroFace']['w'], ig['heroFace']['h'], ig['heroFace']['white'], ig['heroFace']['dark'], ig['heroFace']['n']),
          ig['faceTexObj'] and ig['heroFace']['w'] == 512 and ig['heroFace']['h'] == 512 and ig['heroFace']['white'] >= 15 and ig['heroFace']['dark'] >= 120, ig['heroFace'])
    jf = ig['heroJersey']
    check('C3 주인공 유니폼 CanvasTexture 1024²: srgb %s · 캔버스 %dx%d · 비비드 블루 %d · 라임 %d · 네이비/어두운 트림 %d · 흰 등번호 %d' % (
          ig['jerseyTexObj'], jf['w'], jf['h'], jf['blue'], jf['lime'], jf['navy'], jf['white']),
          ig['jerseyTexObj'] and jf['w'] == 1024 and jf['h'] == 1024 and jf['blue'] >= 250 and jf['lime'] >= 30 and jf['navy'] >= 100 and jf['white'] >= 10, jf)
    check('C4 머리카락 밀착형: 주인공 헤드 콘(뿔) 메시 %d개(0) · 헤어 메시 %d(셸+가닥 병합) · 헤어 삼각형 %d · 떠 있던 몸통 Box 메시 %d개(0) · 상의 텍스처 메시 %d' % (
          ig['head']['cone'], ig['head']['hair'], ig['head']['hairTris'], ig['torso']['box'], ig['torso']['tex']),
          ig['head']['cone'] == 0 and ig['head']['hair'] >= 1 and ig['head']['hair'] <= 3 and ig['head']['hairTris'] >= 1500
          and ig['head']['meshes'] <= 10 and ig['torso']['tex'] == 1 and ig['torso']['box'] == 0, {'head': ig['head'], 'torso': ig['torso']})
    rv = ig['rival']
    check('C5 상대 라이벌(red/black) 텍스처: rival %s · 셔츠 키트 #%s · 헤어 #%s · 콘 %d개(0) · 유니폼 빨강 %d · 얼굴 흰자 %d/어두운 %d' % (
          rv['flag'], rv['shirt'], rv['hair'], rv['head']['cone'], rv['jersey']['red'], rv['face']['white'], rv['face']['dark']),
          rv['flag'] is True and rv['shirt'] == 'd92d3a' and rv['head']['cone'] == 0 and rv['head']['hair'] >= 1 and rv['head']['hairTris'] >= 1500
          and rv['jersey']['red'] >= 250 and rv['jersey']['w'] == 1024 and rv['face']['w'] == 512 and rv['face']['white'] >= 15 and rv['face']['dark'] >= 120, rv)
    # 서브 → 인게임 3인칭 캡처
    pg.evaluate("() => { const S = window.__SR; document.getElementById('hud').style.opacity = '0.92'; S.serve('long'); S.step(0.26); }")
    pg.wait_for_timeout(60)
    ig2 = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, rally: S.G.rallyShots || 0, info: S.info() }; }")
    shot(pg, OUT + '/v12855-ingame-390.png')
    check('C6 인게임 캡처(v12855-ingame-390.png): phase %s · 랠리 %d타 · 드로우콜 %d회(≤370) / 삼각형 %d / 텍스처 %d' % (
          ig2['phase'], ig2['rally'], ig2['info']['calls'], ig2['info']['tris'], ig2['info']['textures']),
          ig2['phase'] in ('serve', 'rally') and 0 < ig2['info']['calls'] <= 370 and ig2['info']['textures'] <= 40,
          ig2['info'])
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12855-ingame-390.png').convert('RGB')
        pxs = list(im.crop((30, 500, 360, 700)).resize((60, 60)).getdata())
        n = len(pxs)
        avg = [sum(c[i] for c in pxs) / n for i in range(3)]
        green_dom = sum(1 for c in pxs if c[1] > c[0] + 6 and c[1] > c[2] + 2) / n
        lum = 0.2126 * avg[0] + 0.7152 * avg[1] + 0.0722 * avg[2]
        check('C7 인게임 코트 픽셀 실측: 평균 RGB(%.0f, %.0f, %.0f) · 밝기 %.0f(≥110) · 초록 우세 %.0f%%(≥70%%)' % (avg[0], avg[1], avg[2], lum, green_dom * 100),
              lum >= 110 and green_dom >= 0.7 and avg[1] > avg[0] + 18, {'avg': [round(x) for x in avg], 'green': round(green_dom, 3)})
    except Exception as ex:
        check('C7 인게임 코트 픽셀 실측', False, str(ex))

    # ================= D. 히어로 정면 근접 샷 (상반신 클로즈업 — 머리·얼굴·유니폼) =================
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.45); const m = document.getElementById('menu'); m.classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); document.getElementById('hud').style.opacity = '0';
      S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      const r = S.heroCloseup({ d: 1.05, side: -0.30, h: 1.53, ty: 1.48, front: true }); window.__HC = r; }""")
    pg.wait_for_timeout(140)
    hc = pg.evaluate("() => ({ hc: window.__HC, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, info: window.__SR.info() })")
    shot(pg, OUT + '/v12855-hero-closeup-390.png')
    check('D1 히어로 정면 근접 캡처(v12855-hero-closeup-390.png): 카메라 %s · #scene visible · 드로우콜 %d회(≤370)' % (
          hc['hc']['pos'], hc['info']['calls']),
          hc['hc']['ok'] is True and hc['sceneVis'] == 'visible' and 0 < hc['info']['calls'] <= 370, hc)
    # 픽셀 실측(동적 밴드): 셔츠(비비드 블루) · 라임 · 머리(어두운 차콜 — 회색 하이라이트 없음) · 피부 웜톤
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12855-hero-closeup-390.png').convert('RGB')
        W2, H2 = im.size
        def band(x0, x1, y0, y1, step=2):
            return [im.getpixel((x, y)) for y in range(int(H2 * y0), int(H2 * y1), step) for x in range(int(W2 * x0), int(W2 * x1), step)]
        spx = band(0.28, 0.72, 0.58, 0.82)
        sblue = [c for c in spx if c[2] > c[0] + 60 and c[2] > c[1]]
        s_avg = [sum(c[i] for c in sblue) / max(1, len(sblue)) for i in range(3)]
        lime = [c for c in spx if c[1] > 180 and c[2] < 170 and c[1] > c[2] + 45 and c[0] > 100]
        hpx = band(0.20, 0.80, 0.28, 0.44)
        hd = [c for c in hpx if sum(c) / 3 < 115]
        h_avg = [sum(c[i] for c in hd) / max(1, len(hd)) for i in range(3)]
        h_frac = len(hd) / max(1, len(hpx))
        fpx = band(0.30, 0.70, 0.42, 0.54)
        skin = [c for c in fpx if c[0] > 150 and c[0] > c[2] + 50 and c[1] > c[2] and c[0] >= c[1]]
        f_avg = [sum(c[i] for c in skin) / max(1, len(skin)) for i in range(3)]
        check('D2 근접 픽셀 실측: 셔츠 비비드 스카이블루 평균 RGB(%.0f, %.0f, %.0f) (파랑 우세 %d픽셀 · R<95 · B-R≥110) · 라임 %d픽셀 · 머리 다크 차콜 평균 RGB(%.0f, %.0f, %.0f) (어두운 비율 %.0f%%) · 피부 웜톤 RGB(%.0f, %.0f, %.0f) (%d픽셀)' % (
              s_avg[0], s_avg[1], s_avg[2], len(sblue), len(lime), h_avg[0], h_avg[1], h_avg[2], h_frac * 100, f_avg[0], f_avg[1], f_avg[2], len(skin)),
              len(sblue) >= 2000 and 40 <= s_avg[0] <= 95 and 95 <= s_avg[1] <= 165 and s_avg[2] >= 185 and (s_avg[2] - s_avg[0]) >= 110
              and len(lime) >= 100
              and h_frac >= 0.35 and h_avg[0] <= 90 and h_avg[1] <= 95 and h_avg[2] <= 95
              and len(skin) >= 800 and f_avg[0] >= 160 and f_avg[0] > f_avg[2] + 50 and f_avg[1] > f_avg[2],
              {'shirt': [round(x) for x in s_avg], 'sblue': len(sblue), 'lime': len(lime), 'hair': [round(x) for x in h_avg], 'hfrac': round(h_frac, 2), 'face': [round(x) for x in f_avg], 'skin': len(skin)})
    except Exception as ex:
        check('D2 근접 픽셀 실측', False, str(ex))

    # ================= E. 측면/3·4 각도 근접 + 라이벌 =================
    pg.evaluate("""() => { const S = window.__SR; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.heroCloseup({ d: 1.00, side: -0.95, h: 1.53, ty: 1.47, front: true }); }""")
    pg.wait_for_timeout(70)
    sc = pg.evaluate("() => ({ info: window.__SR.info(), sceneVis: getComputedStyle(document.getElementById('scene')).visibility })")
    shot(pg, OUT + '/v12855-hero-side-390.png')
    check('E1 히어로 측면/3·4 근접 캡처(v12855-hero-side-390.png): #scene visible · 드로우콜 %d회(≤370) · 텍스처 %d' % (sc['info']['calls'], sc['info']['textures']),
          sc['sceneVis'] == 'visible' and 0 < sc['info']['calls'] <= 370, sc['info'])
    pg.evaluate("() => window.__SR.heroCloseup({ d: 0.90, side: -0.10, h: 1.68, ty: 1.665, front: true })")
    pg.wait_for_timeout(70)
    shot(pg, OUT + '/v12855-hero-face-390.png')
    # 라이벌 근접 — 상대 위치를 기준점으로 카메라를 잡고, 중립 자세로 갱신
    pg.evaluate("""() => { const S = window.__SR; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); const a = S.opp().athlete;
      S.opp().athlete.root.visible = true; a.root.position.set(0, 0, 3.05); a.root.rotation.y = Math.PI;
      for (let i = 0; i < 40; i++) a.update(1 / 60, { vx: 0, vz: 0, faceYaw: Math.PI, ready: 1, crouch: 0.08 });
      S.P.x = 0; S.P.z = 3.05; const c = S.heroCloseup({ d: 1.25, side: -0.2, h: 1.68, ty: 1.63, front: true }); window.__RC = c; }""")
    pg.wait_for_timeout(70)
    rc = pg.evaluate("() => ({ rc: window.__RC, info: window.__SR.info() })")
    shot(pg, OUT + '/v12855-rival-390.png')
    check('E2 라이벌 근접 캡처(v12855-rival-390.png): 카메라 %s · 드로우콜 %d회(≤370)' % (rc['rc']['pos'], rc['info']['calls']),
          rc['rc']['ok'] is True and 0 < rc['info']['calls'] <= 370, rc['info'])

    # ================= F. 320×568 인게임 =================
    pg320 = P.page(br, BASE, 320, 568, errs, tag='320g')
    pg320.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.serve('long'); S.step(0.26); }")
    pg320.wait_for_timeout(80)
    g3 = pg320.evaluate("""() => { const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      return { phase: window.__SR.G.phase, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, info: window.__SR.info() }; }""")
    shot(pg320, OUT + '/v12855-ingame-320.png')
    check('F1 320×568 인게임: phase %s · #scene visible · 가로 넘침 0 · 드로우콜 %d회(≤370)' % (g3['phase'], g3['info']['calls']),
          g3['phase'] in ('serve', 'rally') and g3['sceneVis'] == 'visible' and g3['sw'] <= g3['cw'] + 1 and not g3['over'] and 0 < g3['info']['calls'] <= 370,
          {'over': g3['over'][:4], 'info': g3['info']})
    pg320.context.close()

    # ================= G. 콘솔 오류 · 한글 =================
    alltxt = pg.evaluate("() => document.body.innerText")
    check('G1 콘솔 오류·페이지 예외 0 (390·320·인게임·근접 전 흐름)', len(errs) == 0, {'errs': errs[:4]})
    check('G2 한글 깨짐 0 (대체 문자 \\ufffd 없음)', '\\ufffd' not in (alltxt or '') and len(re.findall('[가-힣]', alltxt or '')) > 0, {'hangul': len(re.findall('[가-힣]', alltxt or ''))})
    br.close()

print('\n==== SUMMARY v%s (%s) ====' % (VER, 'live' if args.live else 'local'), flush=True)
print('pairs %d/%d' % (len(res) - len(fails), len(res)), flush=True)
print('fails', fails, flush=True)
rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'checks': res}
with open(os.path.join(OUT, 'verify-v12855%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
