# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 순하고 밝은 얼굴 · 둥근 정수리 · 슬림 목선 · 광고 보드 COURT SMASH 통일 · SW 구 캐시 정리/네트워크 우선

  python3 test/verify-v12857.py            # 로컬
  python3 test/verify-v12857.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · sw.js 레거시 캐시(smash-rally-3d-*) 삭제 + navigate 네트워크 우선 ·
         구 브랜드 문구 0건 · 광고 보드 'COURT SMASH' 통일(SH… LE… 출처 제거) ·
         athlete.js 마커(큰 홍채 r19.5·하이라이트 2점·부드러운 눈썹·올린 입·둥근 정수리 돔·슬림 목)
  B 로비(390·320): 가로 넘침 0 · 3D 캔버스 숨김 · 콘솔 오류 0
  C 인게임 3D(390): 3인칭 · 드로우콜 ≤ 350 · 주인공/라이벌 얼굴 CanvasTexture 512² ·
         홍채 세로 길이 실측(≥ 34px, 눈 세로의 ~86%) · 홍채 면적 확대 실측 · 정수리 돔 실루엣 실측
  D 히어로 근접(v12857-hero-closeup-390.png · v12857-hero-face-390.png): 픽셀 실측(셔츠·라임·머리·피부) ·
         미소(밝은 치아) 확인 · 드로우콜 ≤ 350
  E 라이벌 근접(v12857-rival-390.png) + 인게임(v12857-ingame-390.png): 드로우콜 ≤ 350
  F 320×568 인게임: 넘침 0 · 드로우콜 ≤ 350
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

PORT = 9358
VER = '1.28.67'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12867'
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


# ================= A. 정적: 버전 · SW · 소스 마커 · 구 브랜드 0건 =================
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
sw = texts['sw.js']
check('A1 index.html v%s · ?v=%s · 모듈 체인 전부 ?v=%s · 스플래시/로비 마크업 유지' % (VER, VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and all(k in html for k in ('id="boot" class="screen splash"', 'id="start-main"', 'id="promo-banner"', 'id="challenge-btn"')),
      {'ver': html.count(VER)})
check('A2 package.json %s · sw.js VERSION %s / CACHE court-smash-v · privacy.html v%s' % (VER, VER, VER),
      ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw
      and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html'], None)

# SW: 구 브랜드 캐시(smash-rally-3d-*) 삭제 + navigate 네트워크 우선
act = sw[sw.find("addEventListener('activate'"):sw.find("addEventListener('fetch'")]
nav = sw[sw.find("req.mode === 'navigate'"):sw.find("/* 정적 파일")]
nav_net_first = nav.find('fetch(req') >= 0 and nav.find('fetch(req') < nav.find('cache.match(')
check('A3 sw.js activate: 구 캐시 smash-rally-3d-* + court-smash-* 함께 삭제 · navigate 네트워크 우선(no-store) → 오프라인 시에만 캐시 폴백',
      ("k.indexOf('smash-rally-3d-') === 0" in act) and ('k.indexOf(CACHE_PREFIX) === 0' in act) and ('k !== CACHE' in act)
      and nav_net_first and ("fetch(req, { cache: 'no-store' })" in nav) and ('cache.match' in nav),
      {'act_legacy': "k.indexOf('smash-rally-3d-') === 0" in act, 'nav_net_first': nav_net_first})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE', 'RALLY  ·', 'Shuttle Rally', 'Smash Rally']
hits = []
for f in FILES:
    t = texts[f]
    if f == 'sw.js':
        t = t.replace("'smash-rally-3d-'", '')   # v1.28.67 — 레거시 캐시 삭제용 상수는 브랜드 노출 아님
    for pat in OLD_BRAND:
        if pat in t:
            hits.append(f + ':' + pat)
check('A4 구 브랜드 문구(SHUTTLE RALLY LEAGUE · SMASH RALLY · SHUTTLE LEAGUE) 앱 소스 잔존 0건 (파일 %d개 · %s)' % (len(FILES), hits[:6]),
      len(hits) == 0, {'hits': hits[:8]})

crt = texts['js/court.js']
ad_block = crt[crt.find('const adTex = canvasTex(1024, 128'):crt.find('const adMat =')]
ad_lines = [l.strip() for l in ad_block.splitlines() if 'fillText' in l]
check('A5 광고 보드(v12855-rival 낮은 초록 보드의 SH… LE… 출처) = COURT SMASH 단일 문구: 구 "COURT  ·  SMASH  ·  LEAGUE" 0건 · SHUTTLE/RALLY 0건 · 스폰서 띠/펜스/벽 배너 유지',
      ad_lines == ["g.fillText('COURT SMASH', w / 2, h / 2 + 2);"] and 'LEAGUE' not in ad_block
      and "'COURT  ·  SMASH  ·  LEAGUE'" not in crt and 'SHUTTLE' not in crt and 'RALLY' not in crt
      and "'COURT SMASH LEAGUE  ·  COURT A'" in crt and "'COURT SMASH LEAGUE'" in crt
      and "g.fillText('COURT SMASH', w / 2, h / 2 + 6)" in crt,
      {'ad_lines': ad_lines})

ath = texts['js/athlete.js']
am = {
    'eye_big_round': ("const ex = CX(sd * 0.0315, 0.134), ey = CY(0.134)" in ath and 'const ix = ex - sd * 44, ox = ex + sd * 48' in ath
                      and 'const irx = ex + sd * 0.5, iry = ey - 0.8, ir = 19.5' in ath and "'#fbf8f3'" in ath),
    'iris_warm': ("ig.addColorStop(0, '#24120a')" in ath and "ig.addColorStop(1, '#b96f2e')" in ath and "rgba(226,150,70,0.42)" in ath),
    'hi_2pt': ('irx - sd * 7.0, iry - 7.8, 6.4' in ath and 'irx + sd * 6.8, iry + 7.6, 3.2' in ath),
    'no_wing': ('ox + sd * 10, oy - 0.5' not in ath and 'lineWidth = 6.2' not in ath and 'irx - sd * 4.2' not in ath),
    'brow_soft': ('th0 = 7.4, th1 = 8.8, th2 = 2.2' in ath and 'quadraticCurveTo(p1x, p1y - th1 * 0.95' in ath and 'th0 = 11, th1 = 12' not in ath),
    'mouth_soft': ('const my = CY(0.082), mx = 256' in ath and 'quadraticCurveTo(mx, my + 38, mL, my - 7)' in ath
                   and "g.strokeStyle = '#6f382e'" not in ath and 'rgba(120,105,90,0.35)' not in ath and 'mx, my + 0.5, mx, my + 10' not in ath),
    'blush': ('[[0, rgbCss(blush, 0.40)], [0.55, rgbCss(blush, 0.16)], [1, rgbCss(blush, 0)]]' in ath),
    'nose_soft': ('sphere(0.0058, this.skinMat, 0.90, 1.0, 1.0, 10)' in ath and 'nose.position.set(0, 0.108, 0.0705)' in ath),
    'dome_round': ('const Y_DOME = 0.243, R_DOME = 0.0675, ZS_DOME = 0.912, H_DOME = 0.0295' in ath and '0.2745' not in ath and '0.2630, 0.927' not in ath),
    'chin_round': ('const HEAD_Y0 = 0.020, HEAD_Y1 = 0.258' in ath and '[0.002, 0.020]' in ath and '[0.027, 0.030]' in ath and '[0.041, 0.041]' in ath),
    'neck_slim': ('lathe([[0.037, -0.040], [0.0385, -0.005], [0.0385, 0.022], [0.0375, 0.044]' in ath and '[0.046, -0.035], [0.049, 0.015]' not in ath),
    'keep': ('function drawJersey(' in ath and 'makeCanvasTex(512' in ath and 'makeCanvasTex(1024' in ath and 'function placeLock(' in ath),
}
check('A6 athlete.js 마커: 큰 둥근 눈·홍채 r19.5(따뜻한 다크브라운·하이라이트 2점 6.4/3.2)·날카로운 눈꼬리 윙 제거·부드러운 눈썹(7.4/8.8/2.2)·올린 입(0.082) 부드러운 미소·피치 홍조 0.40·작은 콧날 · 완만한 정수리 돔(Y_DOME 0.243·H 0.0295)·둥근 턱(0.020)·슬림 목(0.0385)',
      all(am.values()), am)

# v1.28.67 — 스와이프 구질 판정: 전위 헤어핀(front)과 중위·후위 클리어(mid/rear) 기준 분리
smj = texts['js/shotmap.js']
sm_ok = {
    'up': 'export const POWER_STRONG_UP = 0.62;' in smj,
    'upDist': 'export const UP_MIN_DIST = 133;' in smj,   # v1.28.67 95×1.4
    'hair': 'export const POWER_STRONG_HAIRPIN = 0.78;' in smj,
    'hairDist': 'export const HAIRPIN_MIN_DIST = 210;' in smj,   # v1.28.67 150×1.4
    'split': ('const frontZone = zone === \'front\';' in smj and 'const tut = !!o.tutorial;' in smj
              and 'frontZone ? TUT_POWER_HAIRPIN : TUT_POWER_UP' in smj and 'frontZone ? POWER_STRONG_HAIRPIN : POWER_STRONG_UP' in smj
              and 'const upMinDist = tut ? (frontZone ? TUT_HAIRPIN_MIN_DIST : TUT_MIN_DIST) : (frontZone ? HAIRPIN_MIN_DIST : UP_MIN_DIST);' in smj
              and 'const strongUp = power >= upPower && (o.dist == null || o.dist >= upMinDist);' in smj and 'POWER_STRONG_UP = 0.80' not in smj),
}
check('A7 shotmap.js 위 스와이프 기준 분리: 전위(front) POWER_STRONG_HAIRPIN 0.78 · HAIRPIN_MIN_DIST 210(×1.4) / 중위·후위(mid·rear) POWER_STRONG_UP 0.62 · UP_MIN_DIST 133(×1.4) · strongUp 구역별 계산 · 튜토리얼 완화 문턱',
      all(sm_ok.values()), sm_ok)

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
    check('B1 로비(390×844): 3D 캔버스 숨김 · 시작 버튼 "%s" · 가로 넘침 0' % lob['startMain'].strip(),
          lob['menuOn'] and lob['sceneVis'] == 'hidden' and lob['sw'] <= lob['cw'] + 1 and not lob['over'] and '시합 시작' in lob['startMain'],
          {'over': lob['over'][:4]})
    shot(pg, OUT + '/v12857-menu-390.png')

    pg320 = P.page(br, BASE, 320, 568, errs, tag='320')
    pg320.wait_for_timeout(200)
    l3 = pg320.evaluate("""() => { const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      return { menuOn: document.getElementById('app').classList.contains('menu-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('B2 로비(320×568): 3D 캔버스 숨김 · 가로 넘침 0', l3['menuOn'] and l3['sceneVis'] == 'hidden' and l3['sw'] <= l3['cw'] + 1 and not l3['over'], l3)
    shot(pg320, OUT + '/v12857-menu-320.png')
    pg320.context.close()

    # ================= H. classifyShot 단위 검증 (위 스와이프 구역 분리 — v1.28.67) =================
    cls = pg.evaluate("""async () => {
      const SM = await import('./js/shotmap.js?v=1.28.67');
      const upP = (speed, dist) => 0.2 + Math.max(0, SM.swipePower(speed, dist) - 0.2) * 0.84;   // input._classify 위 스와이프 감쇠(×0.84)
      const run = (zone, dir, power, dist, dy, aim) => SM.classifyShot({ zone, dir, power, dist, dy: dy == null ? (dir === 'up' ? -Math.max(60, dist) : Math.max(60, dist)) : dy, aim: aim || 0, contactY: 1.6 });
      /* v1.28.67 — 스와이프 허용 폭 1.4배(SPEED_FULL 2.314): 같은 문턱에 도달하는 속도가 1.4배로 올라 테스트 속도도 함께 조정 */
      const normal = upP(1.90, 220), gentle = upP(0.90, 200), hard = upP(2.30, 240);
      return {
        consts: { up: SM.POWER_STRONG_UP, upDist: SM.UP_MIN_DIST, hair: SM.POWER_STRONG_HAIRPIN, hairDist: SM.HAIRPIN_MIN_DIST, down: SM.POWER_STRONG_DOWN },
        p: { normal: +normal.toFixed(3), gentle: +gentle.toFixed(3), hard: +hard.toFixed(3) },
        front_normal: run('front', 'up', normal, 220), front_gentle: run('front', 'up', gentle, 150), front_hard: run('front', 'up', hard, 240),
        front_short: run('front', 'up', 0.72, 120), front_cross: run('front', 'flat', normal, 220, -180, 0.8),
        mid_normal: run('mid', 'up', normal, 220), rear_normal: run('rear', 'up', normal, 220),
        mid_gentle: run('mid', 'up', gentle, 150), rear_gentle: run('rear', 'up', gentle, 150),
        mid_hard: run('mid', 'up', hard, 240), rear_hard: run('rear', 'up', hard, 240), mid_short: run('mid', 'up', 0.70, 80),
        mid_down_hard: run('mid', 'down', 0.80, 160), rear_down_hard: run('rear', 'down', 0.80, 160), mid_down_soft: run('mid', 'down', 0.30, 160),
      };
    }""")
    check('H1 classifyShot 단위 — 전위(front) 보통 위=hairpin(%s) · 살살 위=hairpin(%s) · 짧은 세게 위=hairpin(%s) · 대각 위=hairpin 계열(%s) · 세게+길게 위=under(%s)' % (
          cls['front_normal'], cls['front_gentle'], cls['front_short'], cls['front_cross'], cls['front_hard']),
          cls['front_normal'] == 'hairpin' and cls['front_gentle'] == 'hairpin' and cls['front_short'] == 'hairpin' and cls['front_cross'] == 'crossHairpin' and cls['front_hard'] == 'under', cls)
    check('H2 classifyShot 단위 — 중위·후위 보통 위=clear(mid %s · rear %s) · 살살 위=drop(mid %s · rear %s) · 세게 위=clear(mid %s · rear %s) · 짧은 위=drop(%s) · 아래 세게=smash(mid %s · rear %s) · 아래 살살=drop(%s)' % (
          cls['mid_normal'], cls['rear_normal'], cls['mid_gentle'], cls['rear_gentle'], cls['mid_hard'], cls['rear_hard'], cls['mid_short'], cls['mid_down_hard'], cls['rear_down_hard'], cls['mid_down_soft']),
          cls['mid_normal'] == 'clear' and cls['rear_normal'] == 'clear' and cls['mid_gentle'] == 'drop' and cls['rear_gentle'] == 'drop'
          and cls['mid_hard'] == 'clear' and cls['rear_hard'] == 'clear' and cls['mid_short'] == 'drop'
          and cls['mid_down_hard'] == 'smash' and cls['rear_down_hard'] == 'smash' and cls['mid_down_soft'] == 'drop'
          and cls['consts'] == {'up': 0.62, 'upDist': 133, 'hair': 0.78, 'hairDist': 210, 'down': 0.56}, cls)

    # ================= C. 인게임 3D (390) =================
    ig = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      const b = S.body(), o = S.opp(), ra = o.athlete;
      const F = (tx) => { const c = tx.canvas, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const at = (x, y) => { const i = (y * c.width + x) * 4; return [d[i], d[i + 1], d[i + 2]]; };
        const lum = (p) => p[0] + p[1] + p[2];
        // 눈 영역(좌: cx 130..240 · 우: cx 272..392, cy 236..302)에서 어두운(홍채·동공·속눈썹) 픽셀의 세로 최장 연속 길이와 면적
        let bestRun = 0, bestX = 0, bestY = 0, dark = 0, white = 0, bright = 0;
        for (let x = 110; x <= 402; x++) {
          if (x > 240 && x < 272) continue;
          let run = 0, rs = 0;
          for (let y = 234; y <= 304; y++) {
            const p = at(x, y);
            if (lum(p) < 330) { run++; if (run > bestRun) { bestRun = run; bestX = x; bestY = y - run + 1; } } else run = 0;
            if (p[0] > 240 && p[1] > 235 && p[2] > 225) white++;
          }
          for (let y = 234; y <= 304; y++) { const p = at(x, y); if (lum(p) < 330) { dark++; if (run > 0) {} } }
        }
        // 홍채로 추정되는 영역(어두움) 중 흰 하이라이트(밝은 흰색) 픽셀 수
        for (let y = 234; y <= 304; y++) for (let x = 110; x <= 402; x++) { if (x > 240 && x < 272) continue; const p = at(x, y); if (p[0] > 246 && p[1] > 246 && p[2] > 240) bright++; }
        return { w: c.width, h: c.height, maxRun: bestRun, runX: bestX, runTopY: bestY, dark: dark, white: white, hi: bright, spec: tx.canvas.__faceSpec || null };
      };
      const hair = (a) => { let top = -1; a.head.traverse((m) => { if (!m.isMesh || m.material !== a.hairMat) return;
          const pos = m.geometry.attributes.position;
          for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); if (y > top) top = y; } });
        // 꼭대기 부근 반지름(둥근 돔인지): y ≥ top-0.006 / top-0.012 인 정점들의 최대 수평 반지름
        let rTop = 0, rMid = 0;
        a.head.traverse((m) => { if (!m.isMesh || m.material !== a.hairMat) return; const pos = m.geometry.attributes.position;
          for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i); const r = Math.hypot(x, z);
            if (y >= top - 0.006 && r > rTop) rTop = r; if (y >= top - 0.012 && r > rMid) rMid = r; } });
        return { top: +top.toFixed(4), rTop: +rTop.toFixed(4), rMid: +rMid.toFixed(4) }; };
      return { phase: S.G.phase, view: S.G.view, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, appCls: document.getElementById('app').className,
        kit: { shirt: b.shirtMat.color.getHexString(), shorts: b.shortsMat.color.getHexString(), accent: b.kitColors.accent.toString(16), hair: b.hairMat.color.getHexString() },
        heroFace: F(b.faceTx), rivalFace: F(ra.faceTx), heroHair: hair(b), rivalHair: hair(ra), rivalFlag: ra.isRival, rivalShirt: ra.kitColors.shirt.toString(16),
        info: S.info() }; }""")
    check('C1 인게임 3D: 3인칭(phase %s) · #scene visible · 주인공 셔츠 #%s · 헤어 #%s · 라이벌 rival %s/빨강 #%s · 드로우콜 %d회(≤350)' % (
          ig['phase'], ig['kit']['shirt'], ig['kit']['hair'], ig['rivalFlag'], ig['rivalShirt'], ig['info']['calls']),
          ig['phase'] in ('serve', 'rally') and ig['sceneVis'] == 'visible' and ig['appCls'] == '' and ig['kit']['shirt'] == '18a4f0' and ig['kit']['hair'] == '24262b'
          and ig['rivalFlag'] is True and ig['rivalShirt'] == 'd92d3a' and 0 < ig['info']['calls'] <= 350, {'info': ig['info'], 'kit': ig['kit']})
    hf, rf = ig['heroFace'], ig['rivalFace']
    hs, rs = hf.get('spec') or {}, rf.get('spec') or {}
    check('C2 주인공 얼굴 텍스처 512² 로드 · 눈 세로 %spx 중 홍채 지름 %spx(충전율 %s ≥0.85) · 홍채 중심 y %s · 픽셀 실측: 어두운 홍채/속눈썹 %d(≥2600) · 흰자 %d · 하이라이트 %d · 최장 어두운 세로연속 %dpx' % (
          hs.get('eyeH'), hs.get('irisD'), hs.get('irisFill'), hs.get('irisY'), hf['dark'], hf['white'], hf['hi'], hf['maxRun']),
          hf['w'] == 512 and hf['h'] == 512 and hs.get('eyeH') == 45 and hs.get('irisD') == 39 and hs.get('irisFill', 0) >= 0.85 and hs.get('irisR') == 19.5
          and hf['dark'] >= 2600 and hf['white'] >= 150 and hf['hi'] >= 20 and hf['maxRun'] >= 30, hf)
    check('C3 라이벌 얼굴 텍스처 512² 로드 · 눈 세로 %spx 중 홍채 지름 %spx(충전율 %s ≥0.85) · 픽셀 실측: 어두운 홍채/속눈썹 %d(≥2600) · 흰자 %d · 하이라이트 %d · 최장 어두운 세로연속 %dpx (무섭지 않은 쿨한 인상)' % (
          rs.get('eyeH'), rs.get('irisD'), rs.get('irisFill'), rf['dark'], rf['white'], rf['hi'], rf['maxRun']),
          rf['w'] == 512 and rf['h'] == 512 and rs.get('eyeH') == 45 and rs.get('irisD') == 39 and rs.get('irisFill', 0) >= 0.85 and rs.get('irisR') == 19.5 and rs.get('rival') is True
          and rf['dark'] >= 2600 and rf['white'] >= 150 and rf['hi'] >= 20 and rf['maxRun'] >= 30, rf)
    check('C4 정수리 실루엣: 주인공 헤어 꼭대기 y %.4f(스컬 0.258 위 · ≤0.2735) · 꼭대기 반지름 %.4f(≥0.024 완만한 돔, 뾰족한 봉우리 아님) · top-12mm 반지름 %.4f(≥0.040) · 라이벌 y %.4f / r %.4f' % (
          ig['heroHair']['top'], ig['heroHair']['rTop'], ig['heroHair']['rMid'], ig['rivalHair']['top'], ig['rivalHair']['rTop']),
          0.2700 <= ig['heroHair']['top'] <= 0.2735 and ig['heroHair']['rTop'] >= 0.024 and ig['heroHair']['rMid'] >= 0.040
          and 0.2700 <= ig['rivalHair']['top'] <= 0.2735 and ig['rivalHair']['rTop'] >= 0.024 and ig['rivalHair']['rMid'] >= 0.040, {'hero': ig['heroHair'], 'rival': ig['rivalHair']})

    # 서브 → 인게임 3인칭 캡처
    pg.evaluate("() => { const S = window.__SR; document.getElementById('hud').style.opacity = '0.92'; S.serve('long'); S.step(0.26); }")
    pg.wait_for_timeout(60)
    ig2 = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, rally: S.G.rallyShots || 0, info: S.info() }; }")
    shot(pg, OUT + '/v12857-ingame-390.png')
    check('C5 인게임 캡처(v12857-ingame-390.png): phase %s · 랠리 %d타 · 드로우콜 %d회(≤350) / 삼각형 %d / 텍스처 %d' % (
          ig2['phase'], ig2['rally'], ig2['info']['calls'], ig2['info']['tris'], ig2['info']['textures']),
          ig2['phase'] in ('serve', 'rally') and 0 < ig2['info']['calls'] <= 350 and ig2['info']['textures'] <= 40, ig2['info'])

    # ================= D. 히어로 정면 근접 (상반신 클로즈업) =================
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.45); const m = document.getElementById('menu'); m.classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); document.getElementById('hud').style.opacity = '0';
      S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      const r = S.heroCloseup({ d: 1.05, side: -0.30, h: 1.53, ty: 1.48, front: true }); window.__HC = r; }""")
    pg.wait_for_timeout(140)
    hc = pg.evaluate("() => ({ hc: window.__HC, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, info: window.__SR.info() })")
    shot(pg, OUT + '/v12857-hero-closeup-390.png')
    check('D1 히어로 정면 근접 캡처(v12857-hero-closeup-390.png): 카메라 %s · #scene visible · 드로우콜 %d회(≤350)' % (
          hc['hc']['pos'], hc['info']['calls']),
          hc['hc']['ok'] is True and hc['sceneVis'] == 'visible' and 0 < hc['info']['calls'] <= 350, hc)
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12857-hero-closeup-390.png').convert('RGB')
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
        check('D2 근접 픽셀 실측: 셔츠 스카이블루 RGB(%.0f, %.0f, %.0f) (%d픽셀) · 라임 %d · 머리 다크 차콜 RGB(%.0f, %.0f, %.0f) (%.0f%%) · 피부 웜톤 RGB(%.0f, %.0f, %.0f) (%d픽셀)' % (
              s_avg[0], s_avg[1], s_avg[2], len(sblue), len(lime), h_avg[0], h_avg[1], h_avg[2], h_frac * 100, f_avg[0], f_avg[1], f_avg[2], len(skin)),
              len(sblue) >= 2000 and 40 <= s_avg[0] <= 95 and 95 <= s_avg[1] <= 165 and s_avg[2] >= 185 and (s_avg[2] - s_avg[0]) >= 110
              and len(lime) >= 100
              and h_frac >= 0.35 and h_avg[0] <= 90 and h_avg[1] <= 95 and h_avg[2] <= 95
              and len(skin) >= 800 and f_avg[0] >= 160 and f_avg[0] > f_avg[2] + 50 and f_avg[1] > f_avg[2],
              {'shirt': [round(x) for x in s_avg], 'sblue': len(sblue), 'lime': len(lime), 'hair': [round(x) for x in h_avg], 'hfrac': round(h_frac, 2), 'face': [round(x) for x in f_avg], 'skin': len(skin)})
    except Exception as ex:
        check('D2 근접 픽셀 실측', False, str(ex))

    # 얼굴 초근접
    pg.evaluate("() => window.__SR.heroCloseup({ d: 0.90, side: -0.10, h: 1.68, ty: 1.665, front: true })")
    pg.wait_for_timeout(90)
    fc = pg.evaluate("() => ({ info: window.__SR.info(), sceneVis: getComputedStyle(document.getElementById('scene')).visibility })")
    shot(pg, OUT + '/v12857-hero-face-390.png')
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12857-hero-face-390.png').convert('RGB')
        # 얼굴 영역: 밝은 미소(치아 흰띠) 픽셀 · 눈 흰자 · 홍채 브라운 픽셀
        reg = im.crop((140, 440, 250, 640))
        px = list(reg.getdata())
        teeth = [c for c in px if c[0] > 225 and c[1] > 215 and c[2] > 190 and c[0] - c[2] < 45]
        dark = [c for c in px if sum(c) < 300]
        brown = [c for c in px if 90 <= c[0] <= 200 and c[1] < 130 and c[2] < 90 and c[0] > c[1] + 15]
        check('D3 얼굴 초근접 캡처(v12857-hero-face-390.png): 드로우콜 %d회(≤350) · 얼굴 영역 치아 흰띠 %d픽셀(≥40) · 어두운 홍채/속눈썹 %d · 브라운 홍채 %d' % (
              fc['info']['calls'], len(teeth), len(dark), len(brown)),
              fc['sceneVis'] == 'visible' and 0 < fc['info']['calls'] <= 350 and len(teeth) >= 40 and len(dark) >= 200 and len(brown) >= 60,
              {'teeth': len(teeth), 'dark': len(dark), 'brown': len(brown)})
    except Exception as ex:
        check('D3 얼굴 초근접 캡처', False, str(ex))

    # ================= E. 라이벌 근접 =================
    pg.evaluate("""() => { const S = window.__SR; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); const a = S.opp().athlete;
      S.opp().athlete.root.visible = true; a.root.position.set(0, 0, 3.05); a.root.rotation.y = Math.PI;
      for (let i = 0; i < 40; i++) a.update(1 / 60, { vx: 0, vz: 0, faceYaw: Math.PI, ready: 1, crouch: 0.08 });
      S.P.x = 0; S.P.z = 3.05; const c = S.heroCloseup({ d: 1.25, side: -0.2, h: 1.68, ty: 1.63, front: true }); window.__RC = c; }""")
    pg.wait_for_timeout(90)
    rc = pg.evaluate("() => ({ rc: window.__RC, info: window.__SR.info() })")
    shot(pg, OUT + '/v12857-rival-390.png')
    check('E1 라이벌 근접 캡처(v12857-rival-390.png): 카메라 %s · 드로우콜 %d회(≤350) · 뒤 낮은 초록 광고 보드 = COURT SMASH(정적 A5)' % (
          rc['rc']['pos'], rc['info']['calls']),
          rc['rc']['ok'] is True and 0 < rc['info']['calls'] <= 350, rc['info'])

    # ================= E2. 사이드 수비 자세 트리거 점검 + 3인칭 캡처 (v12857-side-defense-check.png) =================
    sd = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.toMenu(); S.step(0.2); S.start({ view: '3p' }); S.step(0.35);
      document.getElementById('hud').style.opacity = '0.92'; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.setupRally({ x: 0.42, y: 2.35, z: -1.05, vx: 0.9, vy: -2.4, vz: -5.2, from: 'ai', shots: 2, px: -0.05, pz: -3.3 });
      G.lastShotType = 'smash'; G.lastShotBy = 'ai';
      let peak = { sd: 0, sdd: 0, df: 0 };
      for (let i = 0; i < 27; i++) { S.tick(1 / 60); const st = S.state(); const sdv = +(S.body().sideDef || 0).toFixed(2);
        if (sdv > peak.sd) peak = { f: i, sd: sdv, sdd: +(S.body().sideDefDir || 0).toFixed(2), df: st.defend, sdfT: +(S.P.sideDefPose || 0).toFixed(2), dirT: S.P.sideDefDirPose | 0, ph: st.phase }; }
      S.render();
      return Object.assign(peak, { info: S.info(), sceneVis: getComputedStyle(document.getElementById('scene')).visibility }); }""")
    shot(pg, OUT + '/v12857-side-defense-check.png')
    check('E2 사이드 수비 자세 트리거(상대 스매시 → 내 백핸드 +x 옆): defend %.2f · sideDefPose %.2f · sideDefDir %d → body.sideDef %.2f / sideDefDir %.2f (3프레임 연속 수렴) · 3인칭 캡처 v12857-side-defense-check.png · 드로우콜 %d회(≤350)' % (
          sd['df'], sd['sdfT'], sd['dirT'], sd['sd'], sd['sdd'], sd['info']['calls']),
          sd['ph'] == 'rally' and sd['df'] >= 0.5 and sd['sdfT'] >= 0.5 and sd['dirT'] == -1 and sd['sd'] >= 0.8 and sd['sdd'] <= -0.5 and sd['sceneVis'] == 'visible' and 0 < sd['info']['calls'] <= 350, sd)


    # ================= F. 320×568 인게임 =================
    pg320 = P.page(br, BASE, 320, 568, errs, tag='320g')
    pg320.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.serve('long'); S.step(0.26); }")
    pg320.wait_for_timeout(80)
    g3 = pg320.evaluate("""() => { const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      return { phase: window.__SR.G.phase, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, info: window.__SR.info() }; }""")
    shot(pg320, OUT + '/v12857-ingame-320.png')
    check('F1 320×568 인게임: phase %s · #scene visible · 가로 넘침 0 · 드로우콜 %d회(≤350)' % (g3['phase'], g3['info']['calls']),
          g3['phase'] in ('serve', 'rally') and g3['sceneVis'] == 'visible' and g3['sw'] <= g3['cw'] + 1 and not g3['over'] and 0 < g3['info']['calls'] <= 350,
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
with open(os.path.join(OUT, 'verify-v12857%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
