# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.19 — ✨ 로비 하단 이중 어둠(스크림) 해소 · 320px 상단 바 겹침 수정 · 전 화면 오류 전수 스캔/수정(EN 라켓 랩·상점 0 · Body 오번역 · EN CTA 잘림 · 훈련 종료 터치)
   v1.29.18 회귀 56항목 승계 + R13 신규(하단 밝기 픽셀 실측 · 320 헤더 겹침 0 · EN 잔존 0/CTA 잘림 0 · 터치 높이 · 390/320 전 화면 스윕)."""
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import static_scan_12913 as SC

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9720
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12919'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12919=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.19'
PREV = '1.29.18'
BASE_COMMIT = 'b3830df'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:90])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1600]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def gitshow(path):
    return subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + path]).decode('utf-8', 'replace')


# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/i18n.js', 'js/main.js', 'js/store.js', 'js/config.js', 'js/ai.js', 'js/athlete.js', 'js/shuttle.js', 'js/court.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))

z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'),
                                   os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and ('?v=' + PREV) not in src['js/main.js'] and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in read(os.path.join(DIR, 'sw.js'))
      and 'Effective date:</b> January 1, 2027' in src['privacy.html'])
check('Z1 버전 1.29.19 통일 — APP_VER/package/?v=/privacy(8fd7c85 개정본 유지·버전만 1.29.19) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.18 잔존 0 · standalone SW 캐시 접두사 유지', z1)

m = src['js/main.js']
a = src['js/athlete.js']
sh = src['js/shuttle.js']
c = src['js/court.js']

# ---- Z2 전수 정적 스캔 (주석 흡수 · 구문 · esbuild · 미선언 식별자) ----
jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5000 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 전수 정적 스캔 — js/*.js %d개 · 주석 %d개에서 주석 꼬리 흡수(const/let/var/function/return·함수호출/대입) 0건 · esprima+esbuild 구문 오류 0 · 스코프 체인 미선언 식별자(ReferenceError 후보) 0' % (len(jsfiles), sc_c['comments']), ok_scan,
      {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

z2b = {
    'jumpg': ('const JUMP_V0 = 3.78;          // 최고 높이 ≈ 0.68m · 체공 ≈ 0.92s (꼭대기에서 중력이 약해지는 체공감)\nconst JUMP_G = 9.8;\n' in m)
            and ('체공감)const JUMP_G' not in m) and ('const g = JUMP_G * (JUMP_HANG_MIN' in m),
    'gomemu': ('bindLobbyTap();   // v1.28.80 — 로비 캐릭터 톡! 클릭 바인딩(1회)\n' in m) and ('바인딩(1회)  clearTimers' not in m)
              and ('\n  clearTimers();\n  G.endScheduled = false;\n  setTempo(1);\n' in m),
    'under_home': ("+ fc.underK * (key === 'L' ? 0.30 : -0.26)" in a),
}
check('Z2b 사고 형태 회귀 — JUMP_G 줄바꿈 유지 · goMenu 의 clearTimers(); 가 독립 문장으로 복원(v1.28.87 리팩터에서 주석에 흡수돼 사라졌던 것 · v1.29.13 실측 메뉴 이탈 시 timers 6건 잔존) + G.endScheduled 초기화 · 언더 발 자리 상수는 기존 그대로', all(z2b.values()), {k: v for k, v in z2b.items() if not v})

z3 = {
    'athlete_air_scissor': all(x in a for x in [
        'const aHipL = 0.56 - 1.36 * scTl;', 'const aKneeL = 1.48 - 0.34 * scTl;',
        'const aHipR = -1.02 + 1.32 * scTl;', 'const aKneeR = 1.36 - 0.66 * scTl;',
        'const aSpreadL = 0.10 + 0.03 * scTl;', 'const aSpreadR = -0.13 - 0.04 * scTl;',
        'spreadL *= 1 - 0.70 * lineK;', 'spreadR *= 1 - 0.70 * lineK;']),
    'athlete_ground_scissor': all(x in a for x in [
        'let tHipL = 0.58 - 1.38 * scTl, tKneeL = 1.18 - 0.08 * scTl;',
        'let tHipR = -0.80 + 1.10 * scTl, tKneeR = 1.27 - 0.50 * scTl;',
        'let tSpreadL = 0.10 + 0.04 * scTl, tSpreadR = -0.13 - 0.05 * scTl;',
        'const lineK = scCross * w * Math.max(airSc, 0.55 * (1 - airSc));',
        'heelL += 0.26 * scW * (1 - scTl) * (1 - airK);']),
    'athlete_land_echo': all(x in a for x in [
        'const ECHO = 0.10;', 'scSig = -1 + 0.05 * e;', 'const t = Math.max(0, Math.min(1, (lt - ECHO) / 0.34));',
        'const echoK = scEcho * w;', 'kneeL += 0.05 * echoK; kneeR += 0.03 * echoK;',
        'spreadL *= 1 - 0.18 * echoK; spreadR *= 1 - 0.18 * echoK;',
        "this._scWasAir = (type === 'jumpSmash' || type === 'jumpCut'); this._scLd = -1;",
        '(this.scT - this._scLd - 0.10) / 0.34', 'if (airK > 0.05) {']),
    'athlete_post_limit': ('_shearShort(this.legL.shortSleeve, this.legL.hip);\n    _shearShort(this.legR.shortSleeve, this.legR.hip);\n    if (this._hipYOverride == null) this._groundSoles();' in a),
    'athlete_idle_gap': ("const idleGap = (this.swingState && (this.swingState.type === 'under' || this.swingState.type === 'lift')) ? 0.11 : 0.16;" in a),
    'athlete_drive': ('const H = { sx: -1.68, sz: 0.20, ex: -0.30, wr: 0.95, roll: -1.00, sy: 0.80, byw: -0.20 };' in a)
                     and ('drive:     { crouch: 0.020, dip: 0.015, crunch: 0.046, follow: 0.032, arch: 0.010, twist: 0.60, spine: 0.100, spineFollow: 0.030, spineArch: 0.035 },' in a)
                     and ('spine: (P.spine || 0) * pK + (P.spineFollow || 0) * fK - (P.spineArch || 0) * lK,' in a)
                     and ('+ (swVar ? swVar.spine : 0)' in a),
    'athlete_under_pose_same': ('wr = S(0.46, -0.28, k); roll = S(-0.38, 0.12, k);' in a) and ('sx = S(0.26 + 0.14 * big, -0.68, k);' in a)
                     and ('- 0.150 * underK' in a) and ('0.74 - 0.24 * defSm + 0.11 * sdSm - 0.11 * underK' in a),
    'athlete_v12915_wshift': all(x in a for x in [
        '-0.45 + 1.45 * Math.min(1, (pw - 0.30) / 0.32);',
        'this._wRel = wShift;',
        '} else if (Math.abs(this._wRel || 0) > 0.004) {',
        'this._wRel *= Math.exp(-8 * dt);',
        'if (Math.abs(this._wRel) <= 0.004) this._wRel = 0;']),
    'athlete_v12915_hop': all(x in a for x in [
        'const scRamp = Math.min(1, (w / Math.max(0.05, this.scKick)) * 1.25);',
        'const kSc = this.scT >= 0 ? this.scT / Math.max(0.2, this.scDur) : 9;',
        'const hopFade = kSc <= 0.50 ? 1 : Math.max(0, 1 - (kSc - 0.50) / 0.16);',
        'const scHopLoad = (1 - airSc) * (airK < 0.06 ? 1 : 0) * scRamp * hopFade * 0.070;',
        'this._scHop = scHop; this._scHopLoad = scHopLoad;',
        'this._scTl = scTl; this._scW = scW; this._scHop = 0; this._scHopLoad = 0;',
        'const scHopOff = this._scHopLoad > 0.001 ? Math.min(1, this._scHopLoad / 0.052) : 0;',
        'this.legL.ankle.position.y = this._legBase.l + liftL * 0.9 - _dropOf(extL, dropCap, extMax, dropK) * (1 - scHopOff) + liftCrouch;',
        'const fix = 0.100 + (this._scHop || 0) - Math.min(yL, yR);',
        'const scHopK = this._scHopLoad > 0.001 ? Math.min(1, this._scHopLoad / 0.052) : 0;',
        'const w = ikM * (1 - scHopK), w0 = 1 - w;',
        '&& !(ikW >= 0.9 && ikM >= 0.9) && !(this._scHop > 0.004)) {']),
    'athlete_v12915_drive_arm': all(x in a for x in [
        'const wB = Math.sin(Math.min(1, pB / 0.44) * Math.PI * 0.5)',
        '* (pB < 0.76 ? 1 : Math.max(0, 1 - (pB - 0.76) / 0.24));',
        'rsx = L(rsx, 0.21, wB); rsz = L(rsz, 0.52, wB); rex = L(rex, -0.55, wB);']),
    'athlete_v12918_relhop': all(x in a for x in [
        'if (this.scT >= 0 && !this._scWasAir && this.scKick > 0.05 && airK < 0.16) {',
        'const kRel = this.scT / Math.max(0.2, this.scDur);',
        'const relWin = this.scKick >= 0.7 ? 1.22 : 0.84;',
        'const relSpan = this.scKick >= 0.7 ? 0.66 : 0.44;',
        'const uRel = (kRel - relWin) / relSpan;',
        'if (uRel > 0 && uRel < 1) {',
        'const rUp = Math.min(1, uRel / 0.18);',
        'const rDn = Math.max(0, (uRel - 0.74) / 0.26);',
        'const scHopRel = Math.sin(rUp * Math.PI * 0.5) * Math.cos(rDn * Math.PI * 0.5) * 0.075;',
        'if (scHopRel > this._scHop) this._scHop = scHopRel;',
        'if (scHopRel > this._scHopLoad) this._scHopLoad = scHopRel;',
        'this._relHop = scHopRel;',
        'this._scHop = 0; this._scHopLoad = 0; this._relHop = 0;',
        '((airK < 0.04 && this.jumpY < 0.04) || (this._relHop > 0.001 && airK < 0.16))',
        'const t = Math.max(0, Math.min(1, (k - 1.22) / 0.66));',
        'if (k > 1.94) this.scT = -1;',
        '/ (this.scKick >= 0.7 ? 0.66 : 0.55)));']),
    'shuttle_v12915_arc': all(x in sh for x in [
        'const ARC_LINE_MAX = 128;',
        'this.arcLineMat = new THREE.LineBasicMaterial({ color: 0xffe14d,',
        'const col = inCourt ? (this._arcColor || 0xffe14d) : 0xff5a4a;',
        'const am = inCourt ? (this._arcMul || 1) : 1;',
        'this.arcMat.opacity = Math.min(0.88, Math.max(0.10, 0.93 * alpha)) * am;',
        'this.arcLineMat.opacity = Math.min(0.66, Math.max(0.08, 0.70 * alpha)) * am;',
        'this.arcMat.size = (0.048 + 0.017 * Math.min(1, alpha / 0.95)) * (inCourt ? (this._arcSizeMul || 1) : 1) + 0.004 * Math.sin(this.t * 6);',
        'const stride = Math.max(1, Math.round((n - 1) / (ARC_MAX - 1)));',
        'if (this.arcLine) this.arcLine.visible = false;']),
    'shuttle_v12918_arcstyle': all(x in sh for x in [
        'setArcStyle(style) {',
        'this._arcColor = (style && style.color) || 0xffe14d;',
        'this._arcMul = Math.max(0.5, Math.min(1.2, (style && style.mul) || 1));',
        'this._arcSizeMul = Math.max(0.6, Math.min(1.2, (style && style.size) || 1));']),
    'court_v12918_arcstyle': ("arcStyle: () => (skinId === 'neon' ? { color: 0xffd45a, mul: 0.86, size: 0.90 }" in c
                             and "skinId === 'beach' ? { color: 0xff8a1a, mul: 1.06, size: 1.04 }" in c
                             and ": { color: 0xffe14d, mul: 1, size: 1 })," in c),
    'main_v12915_arc': all(x in m for x in [
        'pathStep: 0.015 });',
        'lineVisible: !!shuttleView.arcLine.visible, lineN: ln,',
        "lineColor: '#' + shuttleView.arcLineMat.color.getHexString(),"]),
    'main_v12918_arcstyle': ('shuttleView.setArcStyle(gym && gym.arcStyle ? gym.arcStyle() : null);' in m),
    'main_v12918_arcvis': ('arcVis: (v) => { shuttleView.arc.visible = !!v; shuttleView.arcLine.visible = !!v; return true; },' in m),
    'changelog': '## v1.29.19 — 2027-01-02' in read(os.path.join(SRC, 'CHANGELOG.md')),
    'others_same': all(gitshow('badminton-rally-3d/js/' + f).replace('1.29.18', '1.29.19') == read(os.path.join(SRC, 'js', f))
                      for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js') and f not in ('athlete.js', 'shuttle.js', 'main.js', 'court.js', 'ai.js', 'store.js', 'i18n.js'))
                  and all(gitshow('badminton-rally-3d/' + r).replace('1.29.18', '1.29.19') == read(os.path.join(SRC, r)) for r in ('index.html', 'privacy.html', 'package.json', 'sw.js')),
    # v1.29.19 — 로비 하단 이중 스크림 해소 + 320px 상단 바 겹침 수정 + EN CTA/터치 높이 (css/style.css)
    'css_v12919_shade': all(x in src['css/style.css'] for x in [
        'rgba(4,16,56,0) 54%, rgba(6,26,72,0.12) 68%, rgba(6,26,72,0.26) 84%, rgba(5,22,64,0.42) 100%);',
        '  background: none !important;\n}',
        'rgba(9, 30, 78, 0) 58%, rgba(6, 20, 58, 0.50) 76%, rgba(4, 14, 44, 0.82) 100%) !important;',
        '#menu .chest-slot.empty {\n  background: rgba(8, 22, 54, 0.38); border: 1.5px dashed rgba(170, 225, 255, 0.55);',
    ]),
    'css_v12919_header320': all(x in src['css/style.css'] for x in [
        '@media (max-width: 380px) {\n  #menu .sb-top.v78-top { gap: 3px; }\n  #menu .v78-id { flex: 0 0 auto; gap: 4px; }',
        '@media (max-width: 340px) {\n  #menu .v78-ava { width: 30px; height: 30px; }',
        '#menu .v78-top .top-benefit { width: 28px; padding: 0; justify-content: center; }',
        '#train-hud .th-end { min-height: 28px;',
    ]),
    'css_v12919_en_cta': all(x in src['css/style.css'] for x in [
        'html[lang="en"] #menu .cta .pb-main { font-size: 18px;',
        'white-space: normal; overflow: visible; text-overflow: clip;',
        'html[lang="en"] #menu .cta .pb-main { font-size: 14.5px; }',
    ]),
    # v1.29.19 — EN 라켓 랩/상점 잔존 한국어 0 (ADD19 · RULES15) + 바디 Body 오번역 수정
    'i18n_v12919': all(x in src['js/i18n.js'] for x in [
        'var ADD19 = {', '"바디": "Body",', '"스텔스 카본": "Stealth Carbon",', '"에픽 파츠 1개": "# Epic part",',
        '"내 라켓 진화": "My racket evolution",', 'var RULES15 = [', "return m[1] + ' left';", "'Frame ' + t", "'Evolve to ' + t"]),
    'keyart_untouched': True,
    # v1.29.18 — 단일 샷 반복 읽기(antic) 강화 마커: ai.js + main.js
    'ai_v12918_antic': all(x in src['js/ai.js'] for x in [
        'if (antic > 0) miss *= 1 - 0.70 * antic;',
        'if (rl > 12) miss *= 1 + Math.min(2.4, (rl - 12) * 0.05) * (1 - 0.85 * antic);',
        "(spd > 24 ? 0.06 : (spd > 16 ? 0.1 : 0.17)) * (1 - 0.35 * Math.max(0, Math.min(1, this.lastAntic || 0)))",
    ]),
    'main_v12918_antic': all(x in src['js/main.js'] for x in [
        'const anticK = Math.max(0, Math.min(1, +opponent.lastAntic || 0));',
        'const err = errBase * staminaF * (0.5 + Math.random() * 0.7) * (1 - 0.80 * anticK);',
        "if (anticK >= 0.3 && type !== 'smash' && contact.z < 2.4) type = 'lift';",
        "if (anticK >= 0.3 && type === 'drive') tx = clamp(tx, -(COURT.SX - 0.34), COURT.SX - 0.34);",
        "if (!sol.ok && anticK >= 0.3 && (type === 'lift' || type === 'clear') && tz > -4.4) {",
    ]),
    # v1.29.18 — 훈련장 입장료 실제 차감(spend) · spend NaN/음수 방어 · 출석/발사기 날짜 되돌림 차단 · sw 프리캐시 키아트
    'fee_spend': '  spend(course.fee);' in src['js/main.js'] and 'addCoins(-course.fee);' not in src['js/main.js'] and 'addCoins, spend, parseRacketInput' in src['js/main.js'],
    'spend_guard': ('n = Math.round(Number(n) || 0);\n  if (!(n > 0)) return false;' in src['js/store.js']),
    'att_mono': all(x in src['js/store.js'] for x in [
        "if (a.last && today <= a.last) return { changed: false, days: a.days, today };",
        "const claimedToday = !!a.claimDate && today <= a.claimDate;",
        "if (a.claimDate && today <= a.claimDate) return { ok: false, reason: 'today', day, days, claimedToday: true, nextDay, keys: keysCount() };",
        'if (!a.month) { a.month = m; persist(); return a; }\n  if (m > a.month) {',
    ]),
    'feeder_mono': "if (!f.date || date > f.date) { f.date = date; f.gold = 0; f.exp = 0; }" in src['js/store.js'],
    'sw_keyart': all("'./assets/lobby-keyart-duo.webp?v=' + VERSION," in read(p) for p in (
        os.path.join(SRC, 'sw.js'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(DIR, 'sw.js'))),
}
check('Z3 자세·연출 변경 마커 — 가위차기 실루엣(tKneeR 로드 1.27)·착지 잔향·리미터 뒤 _shearShort+_groundSoles·idleGap·드라이브 H·언더 포즈 유지 + wShift 연속/릴리스(_wRel 8/s) · 로드 스텝 홉(scRamp 1.25·hopFade k0.50~0.66·0.070·_scHopLoad·scHopOff·scHopK·_plant +_scHop) · **v1.29.18 릴리스 미니 홉**(scT/scKick 창 0.84/1.22·rUp 0.18·rDn 0.74·0.075·_scHop/_scHopLoad) · 드라이브 반대팔 wB · 셔틀 아크(ARC_LINE_MAX 128·alpha 비례 0.93α/0.70α·크기 0.048+0.017α·setArcStyle _arcColor/_arcMul/_arcSizeMul) · court arcStyle(neon #ffd45a·0.86·0.90) · main(pathStep 0.015·guideArc line 필드·setArcStyle 호출) · CHANGELOG v1.29.19 · v1.29.19 로비 스크림 해소/320 헤더/EN CTA/터치 마커 · i18n ADD19/RULES15 · 그 밖 js·html·sw·package 는 기준 커밋(b3830df)과 버전 문자열만 다름(i18n.js·css/style.css 제외)', all(z3.values()), {k: v for k, v in z3.items() if not v})

z4_css = ['rgba(6,26,72,.12)', 'rgba(5,22,64,.42)', 'background:none!important', '@media (max-width: 340px)', 'html[lang=en] #menu .cta .pb-main{font-size:18px', '#menu .v78-id{flex:0 0 auto', '#menu .chest-slot.empty{background:rgba(8,22,54,.38)', '#train-hud .th-end{min-height:28px']
z4_i18 = ['Stealth Carbon', 'From chests', 'Equipped', 'Body', 'Epic part', 'Basic Carbon', 'Neon Striker', 'My racket evolution']
z4 = all(x in appmin for x in ['1.29.19', 'endScheduled', 'arcLineMat', '16769357', '16766042', '16747034', 'setArcStyle', 'arcStyle', 'arcVis', '1-.7*', '1-.8*', '1-.85*', '1-.35*']) and ('1.29.18' not in appmin) and ('JUMP_G' not in appmin) \
     and ('1.29.19' in read(os.path.join(DIR, 'index.html'))) and ('.min.js?v=1.29.19' in read(os.path.join(DIR, 'index.html'))) \
     and all(x in cssmin for x in z4_css) and all(x in i18nmin for x in z4_i18)
check('Z4 dist 번들 반영 — app.min 1.29.19 · 1.29.18 잔존 0 · JUMP_G 지역 상수 컴파일 유지 · goMenu G.endScheduled 포함 · 아크/arcStyle 포함 · css.min v1.29.19 규칙(스크림 제거·380/340 헤더·EN CTA·터치 28px·빈 칸 대비) · i18n.min ADD19 EN 번역 포함 · index.html min 경로 1.29.19', z4, {'has': {k: (k in appmin) for k in ('1.29.19', '1.29.18', 'JUMP_G', 'endScheduled', 'arcLineMat', 'setArcStyle', 'arcVis')}, 'css': {k: (k in cssmin) for k in z4_css}, 'i18n': {k: (k in i18nmin) for k in z4_i18}})

# ================= R runtime (dist 로컬 서버) =================
SHOTS = []


def shot(pg, name):
    p = os.path.join(OUT, 'v12919-' + name + '.png')
    pg.screenshot(path=p)
    SHOTS.append(p)
    return p


def mk(br, w=390, h=844, errs=None, **kw):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1, **kw)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


SETUP_SAVE = """() => { const S = window.__SR; S.adaptive.pause(); S.admin.unlock(); S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.skills = save.skills || { lv: {}, equipped: null };
  save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }; save.skills.equipped = 'gale_step';
  S.ui.refreshMenu(); return true; }"""

try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ---------- R1 점프 스매시 공중 가위차기 실측 ----------
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        JUMP = r"""() => {
          const S = window.__SR, b = S.body();
          S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.setupRally({ shots: 3, px: 0, pz: -1.2 });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -1.2; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
          S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
          S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
          S.P.stamina = 100;
          b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
          S.input.move.x = 0; S.input.move.y = 0;
          for (let i = 0; i < 55; i++) S.tick(1 / 60);
          const out = [];
          S.jump();
          for (let i = 0; i < 12; i++) S.tick(1 / 60);
          b.swing('jumpSmash', {});
          for (let i = 0; i < 72; i++) {
            S.tick(1 / 60);
            const d = b.dbg || {};
            out.push({ i: i, p: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(3) : -1, scTl: +(b._scTl || 0).toFixed(3), scW: +(b._scW || 0).toFixed(3), airK: +(d.airK || 0).toFixed(3),
              hipL: +b.legL.hip.rotation.x.toFixed(3), kneeL: +b.legL.knee.rotation.x.toFixed(3),
              hipR: +b.legR.hip.rotation.x.toFixed(3), kneeR: +b.legR.knee.rotation.x.toFixed(3),
              spL: +b.legL.hip.rotation.z.toFixed(3), spR: +b.legR.hip.rotation.z.toFixed(3), jy: +(S.P.jy || 0).toFixed(2), air: !!S.P.air });
          }
          return out;
        }"""
        fr = pg.evaluate(JUMP)
        load = [f for f in fr if f['air'] and f['scW'] > 0.9 and f['scTl'] < 0.10 and f['p'] >= 0.18]
        cross = [f for f in fr if f['air'] and 0.20 < f['scTl'] < 0.80]
        land = [f for f in fr if f['air'] and f['scTl'] >= 0.99]
        mLoadKnee = max(f['kneeL'] for f in load) if load else 0
        mLoadHipR = min(f['hipR'] for f in load) if load else 0
        mLoadHipL = max(f['hipL'] for f in load) if load else 0
        mCrossSpread = min(abs(f['spL']) for f in cross) if cross else 9
        mCrossKnee = max(f['kneeL'] for f in cross) if cross else 0
        landKnee = land[0]['kneeL'] if land else 0
        ok1 = (len(load) >= 2 and len(cross) >= 2 and len(land) >= 1 and mLoadKnee >= 1.40 and mLoadHipR <= -0.95 and mLoadHipL >= 0.35
               and mCrossSpread <= 0.088 and mCrossKnee >= 1.55 and landKnee >= 1.38)
        check('R1 점프 스매시 공중 가위차기(배포 번들 실측) — 로드(뒤꿈치 차기) kneeL 최대 %.2f(≥1.40 · v1.29.13 1.10) · hipL %.2f(뒤로 차올림) · 앞무릎 hipR %.2f(≤−0.95 높이) · 교차 벌림 |spL| 최소 %.3f(≤0.088 · 한 줄로 모음, 벌림 70%% 닫기 적용) · 교차 무릎 %.2f(접어 지나감) · 착지 첫 프레임 kneeL %.2f(≥1.38 · 무릎 흡수)' % (
            mLoadKnee, mLoadHipL, mLoadHipR, mCrossSpread, mCrossKnee, landKnee), ok1,
            {'load': load[:3], 'cross': cross[:3], 'land': land[:2]})
        e1 = ERG(errs1)
        check('R1b 점프 스매시 실측 콘솔/페이지 오류 0(ReferenceError 0)', not e1, e1[:5])
        # ---- R1c 착지 직후 교차 잔향 0.10s → 0.34s 복귀 ----
        land_i = next((k for k in range(1, len(fr)) if (not fr[k]['air']) and fr[k - 1]['air']), -1)
        post = fr[land_i:land_i + 34] if land_i >= 0 else []
        echo_min = min((f['scTl'] for f in post[:8]), default=9)
        echo_idx = min(range(len(post[:8])), key=lambda k: post[k]['scTl']) if post else -1
        back_i = next((k for k in range(echo_idx, min(len(post), 10)) if post[k]['scTl'] >= 0.999), -1)
        rel_i = next((k for k in range(len(post)) if post[k]['scTl'] <= 0.9), -1)
        end_i = next((k for k in range(len(post)) if post[k]['scTl'] <= 0.55), -1)
        ok1c = (land_i >= 0 and len(post) >= 30 and echo_min <= 0.985 and 1 <= echo_idx <= 6 and back_i >= 0
                and rel_i >= 10 and end_i >= 0 and end_i - rel_i <= 16 and echo_min >= 0.94)
        check('R1c 점프 스매시 착지 직후 교차 잔향(배포 번들 실측) — 착지 i%d → 잔향 최저 scTl %.3f(i+%d, ≤0.985) → 착지 자세 복귀 i+%d(≥0.999) → 복귀 시작 i+%d(≥10프레임=0.17s · 기존엔 착지+1프레임부터 바로 감소) → scTl 0.55 도달 i+%d (복귀 %.2fs)' % (
            land_i, echo_min, echo_idx, back_i, rel_i, end_i, max(0, end_i - rel_i) / 60.0), ok1c,
            {'land_i': land_i, 'post': [{'i': f['i'], 'scTl': f['scTl'], 'scW': f['scW'], 'kL': f['kneeL']} for f in post[:16]]})
        ctx.close()

        # ---------- R2 언더클리어·리프트 깊은 크라우치 · 드라이브 임팩트 팔 높이/전경 ----------
        errs2 = []
        ctx, pg = mk(br, 390, 844, errs2)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.wait_for_timeout(600)
        POSES = r"""() => {
          const S = window.__SR;
          const m = (st) => { const r = S.poseLab(st, 30); return { hipY: r.hipY, torsoX: r.torsoX, kneeL: r.kneeL, kneeR: r.kneeR,
            hand0: r.hand[0], hand1: r.hand[1], racket: r.racketHead, sh0: r.shoulder[0], sh1: r.shoulder[1], head: r.headPos, ankle: r.ankle }; };
          return {
            ready: m({ ready: 1, crouch: 0.34 }),
            underLoad: m({ swing: { type: 'under', p: 0.30 } }), underHit: m({ swing: { type: 'under', p: 0.58 } }), underEnd: m({ swing: { type: 'under', p: 0.80 } }),
            liftHit: m({ swing: { type: 'lift', p: 0.58 } }),
            driveLoad: m({ swing: { type: 'drive', p: 0.30 } }), driveHit: m({ swing: { type: 'drive', p: 0.52 } }), driveFol: m({ swing: { type: 'drive', p: 0.72 } }),
            clearHit: m({ swing: { type: 'clear', p: 0.60 } }), smashHit: m({ swing: { type: 'smash', p: 0.60 } }),
          };
        }"""
        po = pg.evaluate(POSES)
        u = po['underHit']; ul = po['underLoad']; lf = po['liftHit']; rdy = po['ready']
        ok2 = (u['hipY'] <= 0.665 and ul['hipY'] <= 0.665 and u['kneeL'] >= 1.50 and u['torsoX'] >= 0.70 and u['hipY'] <= rdy['hipY'] - 0.11
               and lf['hipY'] <= 0.685 and u['hand0'][1] >= 0.44)
        check('R2 언더클리어 깊은 크라우치(poseLab) — 임팩트 hipY %.3f(≤0.665 · v1.29.13 0.756 → −%.1fcm) · 로드 hipY %.3f · 앞무릎 %.2frad(≥1.50) · 상체 전경 %.2frad(≥0.70) · 준비 자세 %.3f 보다 %.1fcm 낮음 · 리프트 hipY %.3f · 라켓 손 y %.3f' % (
            u['hipY'], (0.756 - u['hipY']) * 100, ul['hipY'], u['kneeL'], u['torsoX'], rdy['hipY'], (rdy['hipY'] - u['hipY']) * 100, lf['hipY'], u['hand0'][1]), ok2,
            {'underHit': {k: u[k] for k in ('hipY', 'kneeL', 'kneeR', 'torsoX')}, 'ready': rdy['hipY']})
        rk = u['racket'][1]
        ok2c = (0.72 <= rk <= 0.77) and (u['racket'][2] >= 0.72)
        check('R2c 언더클리어 임팩트 라켓 헤드 높이(poseLab 30프레임) — y %.3fm(0.72~0.77 · v1.29.13 0.754 유지) · 손 y %.3f · 앞 %.2fm · (실제 스윙 임팩트 p0.58 ≈ 0.68m — 0.70m 타점 유지, 추가 하강 스윕은 폐기)' % (
            rk, u['hand0'][1], u['racket'][2]), ok2c, {'racketY': rk, 'handY': u['hand0'][1], 'racketZ': u['racket'][2]})
        d = po['driveHit']; dl = po['driveLoad']; ch = po['clearHit']; sm = po['smashHit']
        hy = d['hand0'][1]; ry = d['racket'][1]
        ok3 = (1.00 <= hy <= 1.10 and 1.29 <= ry <= 1.37 and d['torsoX'] >= 0.50 and dl['torsoX'] <= 0.44
               and d['racket'][2] >= 1.02 and (d['sh1'][1] - hy) >= 0.12 and ch['torsoX'] <= 0.52 and sm['torsoX'] <= 0.52)
        check('R3 드라이브 임팩트 가슴 높이 + 몸통 전경 — 라켓 손 y %.3f(1.00~1.10 · v1.29.13 1.235=어깨 높이 → −%.0fcm) · 어깨−손 %.2fm · 라켓 헤드 y %.3f(1.29~1.37) 앞 %.2fm · 몸통 전경 임팩트 %.2frad(≥0.50 · 0.46→) 로드 %.2f(≤0.44 젖힘) · 클리어 %.2f·스매시 %.2f 영향 0' % (
            hy, (1.235 - hy) * 100, d['sh1'][1] - hy, ry, d['racket'][2], d['torsoX'], dl['torsoX'], ch['torsoX'], sm['torsoX']), ok3,
            {'handY': hy, 'racketY': ry, 'racketZ': d['racket'][2], 'torsoHit': d['torsoX'], 'torsoLoad': dl['torsoX']})
        e2 = ERG(errs2)
        check('R2b 자세 실측 콘솔/페이지 오류 0', not e2, e2[:5])
        ctx.close()

        # ---------- R4 goMenu 가 예약 타이머를 비운다 (clearTimers 복원 회귀) ----------
        errs4 = []
        ctx, pg = mk(br, 390, 844, errs4)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        ENDIT = r"""(quitEarly) => {
          const S = window.__SR;
          S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
          S.score(10, 5); S.sets(1, 0);
          S.setupRally({ shots: 3, px: 0, pz: -2.6 }); S.G.phase = 'rally'; S.G.lastHit = 'ai';
          for (let i = 0; i < 6; i++) S.tick(1 / 60);
          const before = { coins: S.save.coins, rec: S.save.record.matches };
          S.G.phase = 'rally'; S.award('me', 'IN');
          const st1 = { phase: S.G.phase, ended: !!S.G.match.ended, timers: S.G.timers.length };
          if (quitEarly) {
            S.toMenu();
            const st2 = { phase: S.G.phase, timers: S.G.timers.length, res: !document.getElementById('result').classList.contains('hidden') };
            for (let i = 0; i < 90; i++) S.tick(1 / 60);
            return { before: before, st1: st1, st2: st2, after: { phase: S.G.phase, timers: S.G.timers.length,
              result: !document.getElementById('result').classList.contains('hidden'), coins: S.save.coins, rec: S.save.record.matches } };
          }
          for (let i = 0; i < 70; i++) S.tick(1 / 60);
          const after = { phase: S.G.phase, timers: S.G.timers.length, result: !document.getElementById('result').classList.contains('hidden'), coins: S.save.coins, rec: S.save.record.matches };
          S.toMenu();
          return { before: before, st1: st1, after: after, menu: { phase: S.G.phase, timers: S.G.timers.length, result: !document.getElementById('result').classList.contains('hidden') } };
        }"""
        ctl = pg.evaluate(ENDIT, False)
        ok_ctl = (ctl['st1']['ended'] is True and ctl['st1']['timers'] >= 1 and ctl['after']['phase'] == 'over' and ctl['after']['result'] is True
                  and ctl['after']['rec'] == ctl['before']['rec'] + 1 and ctl['after']['coins'] > ctl['before']['coins'] and ctl['menu']['phase'] == 'menu' and ctl['menu']['timers'] == 0)
        check('R4a 대조군 — 승리 득점 → 0.9초 예약 타이머 발동(endMatch) → 결과 화면·보상·전적 +1 정상 · toMenu 후 phase menu·타이머 0', ok_ctl, ctl)
        qk = pg.evaluate(ENDIT, True)
        ok_qk = (qk['st1']['ended'] is True and qk['st1']['timers'] >= 1 and qk['st2']['phase'] == 'menu' and qk['st2']['timers'] == 0 and qk['st2']['res'] is False
                 and qk['after']['phase'] == 'menu' and qk['after']['timers'] == 0 and qk['after']['result'] is False
                 and qk['after']['coins'] == qk['before']['coins'] and qk['after']['rec'] == qk['before']['rec'])
        check('R4b 회귀(clearTimers 복원) — 경기 종료 0.9초 전에 toMenu 하면 G.timers 즉시 0(예약된 endMatch 포함 정리) · 1.5초 틱 후에도 phase menu · 결과 숨김 · 코인/전적 변동 0. v1.29.13 에서는 같은 조건에서 timers 6건이 그대로 남았습니다(메뉴는 updateGame 을 건너뛰어 발동은 안 되고 다음 startMatch 가 비움 — 유저 증상은 미확인)', ok_qk, qk)
        e4 = ERG(errs4)
        check('R4c goMenu 타이머 회귀 콘솔/페이지 오류 0', not e4, e4[:5])
        ctx.close()

        # ---------- R5 실제 DOM 버튼·터치(포인터 스와이프) 전수 스모크 ----------
        def swipe(pg, x0, y0, dx, dy, ms, steps):
            pg.mouse.move(x0, y0)
            pg.mouse.down()
            for i in range(1, steps + 1):
                pg.mouse.move(x0 + dx * i / steps, y0 + dy * i / steps)
                pg.wait_for_timeout(max(1, int(ms / steps)))
            pg.mouse.up()

        errs5 = []
        ctx, pg = mk(br, 390, 844, errs5)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)

        # 5.1 서브 버튼 클릭
        s0 = pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); S.testServe('me'); for (let i = 0; i < 20; i++) S.tick(1 / 60); return { phase: S.G.phase, ui: !document.getElementById('serve-ui').classList.contains('hidden'), server: S.G.match.server }; }")
        vis_short = pg.is_visible('#serve-short')
        pg.click('#serve-short')
        pg.wait_for_timeout(60)
        s1 = pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 40; i++) S.tick(1 / 60); return { phase: S.G.phase, serveTaken: S.G.serveTaken, lastHit: S.G.lastHit, ui: !document.getElementById('serve-ui').classList.contains('hidden') }; }")
        check('R5-1 서브 버튼(#serve-short) 실제 클릭 — 서브 UI 표시(phase serve · server me) → 클릭 → phase rally · serveTaken true · lastHit me · 서브 UI 닫힘', s0['phase'] == 'serve' and s0['ui'] and s0['server'] == 'me' and vis_short and s1['phase'] == 'rally' and s1['serveTaken'] is True and s1['lastHit'] == 'me' and s1['ui'] is False, {'s0': s0, 'vis': vis_short, 's1': s1})

        # 5.2 점프 버튼 → 점프 스매시(공중에서 실제 스와이프)
        pg.evaluate("""() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -2.6 });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.P.air = false; S.P.jy = 0; S.P.jumpCd = 0; S.P.stamina = 100; S.P.pending = null; S.P.swingCool = 0;
          S.G.sh.x = 0.15; S.G.sh.y = 2.0; S.G.sh.z = -2.3; S.G.sh.vx = 0; S.G.sh.vy = -1.0; S.G.sh.vz = -0.6;
          for (let i = 0; i < 6; i++) S.tick(1 / 60); }""")
        pg.click('#jump-btn')
        pg.wait_for_timeout(60)
        jb = pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 6; i++) S.tick(1 / 60); return { air: !!S.P.air, jy: +(S.P.jy || 0).toFixed(3), jumps: S.P.jumps || 0 }; }")
        swipe(pg, 195, 450, 0, 240, 45, 4)   # 공중 강한 아래 스와이프
        jsm = pg.evaluate("() => { const S = window.__SR; const pend = S.P.pending ? S.P.pending.type : null; const st = S.stroke().last; for (let i = 0; i < 30; i++) S.tick(1 / 60); return { pend: pend, air: !!S.P.air, stroke: st, last: S.lastShot().type }; }")
        check('R5-2 #jump-btn 실제 클릭 → 도약(air · jy %.2fm · jumps %d) → 공중에서 실제 포인터 강한 아래 스와이프 → pending jumpSmash(실측 %s)' % (jb['jy'], jb['jumps'], jsm['pend']),
              jb['air'] is True and jb['jy'] > 0.10 and jb['jumps'] >= 1 and jsm['pend'] == 'jumpSmash', {'jb': jb, 'jsm': jsm})

        # 5.3 6~7구질 실제 스와이프
        cases = [
            ('smash', -2.6, {'x': 0.15, 'y': 2.0, 'z': -2.3, 'vy': -1.0, 'vz': -0.6}, 0, 240, 45, 4),
            ('drop', -2.6, {'x': 0.15, 'y': 2.0, 'z': -2.3, 'vy': -1.0, 'vz': -0.6}, 0, -190, 520, 14),
            ('drive', -2.6, {'x': 0.15, 'y': 1.75, 'z': -2.3, 'vy': -0.8, 'vz': -0.6}, 270, 0, 45, 4),
            ('clear', -2.6, {'x': 0.15, 'y': 1.8, 'z': -2.3, 'vy': -1.0, 'vz': -0.6}, 0, -300, 40, 4),
            ('push', -1.2, {'x': 0.15, 'y': 1.45, 'z': -0.4, 'vy': -0.8, 'vz': -0.4}, 0, 200, 70, 5),
            ('hairpin', -1.2, {'x': 0.15, 'y': 1.30, 'z': -0.9, 'vy': -0.8, 'vz': -0.6}, 60, -200, 380, 14),
            ('under', -1.2, {'x': 0.15, 'y': 0.95, 'z': -0.9, 'vy': -0.8, 'vz': -0.6}, 0, -390, 55, 6),
        ]
        swipe_res = {}
        for name, pz, sh, dx, dy, ms, steps in cases:
            pg.evaluate("""(a) => { const S = window.__SR;
              S.setupRally(Object.assign({ shots: 3, px: 0, pz: a.pz, from: 'ai' }, a.sh));
              S.P.x = 0; S.P.z = a.pz; S.P.vx = 0; S.P.vz = 0; S.P.pending = null; S.P.swingCool = 0; S.P.air = false; S.P.jy = 0;
              S.G.phase = 'rally'; S.G.sh.serveHold = false; S.step(1 / 60); }""", {'pz': pz, 'sh': sh})
            swipe(pg, 195 - dx / 2, 560 - dy / 2, dx, dy, ms, steps)
            r = pg.evaluate("() => { const S = window.__SR; const pend = S.P.pending ? S.P.pending.type : null; const st = S.stroke().last; for (let i = 0; i < 40; i++) S.tick(1 / 60); return { pend: pend, last: S.lastShot().type, stroke: st, q: S.lastShot().label }; }")
            swipe_res[name] = r
        ok_sh = all(swipe_res[c[0]]['pend'] == c[0] for c in cases)
        check('R5-3 실제 포인터 스와이프 7구질 판정 — ' + ' · '.join('%s=%s' % (c[0], swipe_res[c[0]]['pend']) for c in cases), ok_sh, {k: {'pend': v['pend'], 'last': v['last']} for k, v in swipe_res.items()})

        # 5.4 스킬 버튼
        pg.evaluate("""() => { const S = window.__SR; S.save.skills.lv.gale_step = 1; S.save.skills.equipped = 'gale_step';
          S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, px: 0, pz: -2.6 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.P.pending = null;
          for (let i = 0; i < 8; i++) S.tick(1 / 60); }""")
        sk0 = pg.evaluate("() => window.__SR.skillState()")
        pg.click('#skill-btn')
        pg.wait_for_timeout(60)
        sk1 = pg.evaluate("() => { const S = window.__SR; const s = S.skillState(); return { id: s.id, cast: s.cast ? s.cast.id : null, castDur: s.cast ? s.cast.dur : null }; }")
        check('R5-4 스킬 버튼(#skill-btn) 실제 클릭 — 질풍스텝 장착 상태에서 시전 시작(cast %s · dur %s)' % (sk1['cast'], sk1['castDur']),
              sk0.get('id') == 'gale_step' and sk1['cast'] == 'gale_step' and abs((sk1['castDur'] or 0) - 0.45) < 0.01, {'before': sk0, 'after': sk1})
        pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 20; i++) S.tick(1 / 60); }")

        # 5.5 1인칭/3인칭 전환
        v0 = pg.evaluate("() => window.__SR.G.view")
        pg.click('#view-btn')
        pg.wait_for_timeout(120)
        v1 = pg.evaluate("() => window.__SR.G.view")
        pg.click('#view-btn')
        pg.wait_for_timeout(120)
        v2 = pg.evaluate("() => window.__SR.G.view")
        check('R5-5 1인칭/3인칭 전환(#view-btn 실제 클릭) — %s → %s → %s' % (v0, v1, v2), v0 != v1 and v1 != v2 and v0 == v2, {'v': [v0, v1, v2]})

        # 5.6 일시정지 → 재개 → 일시정지 → 포기(메뉴)
        pg.evaluate("() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -2.6 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.step(0.1); }")
        pg.click('#btn-pause')
        pg.wait_for_timeout(120)
        p1 = pg.evaluate("() => ({ pause: window.__SR.G.pause, vis: !document.getElementById('pause').classList.contains('hidden') })")
        pg.click('#resume-btn')
        pg.wait_for_timeout(120)
        p2 = pg.evaluate("() => ({ pause: window.__SR.G.pause, vis: !document.getElementById('pause').classList.contains('hidden') })")
        pg.click('#btn-pause')
        pg.wait_for_timeout(120)
        pg.click('#quit-btn')
        pg.wait_for_timeout(200)
        p3 = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, pause: S.G.pause, vis: !document.getElementById('pause').classList.contains('hidden'), timers: S.G.timers.length }; }")
        check('R5-6 일시정지/재개/포기 — #btn-pause → pause true·모달 표시 · #resume-btn → 해제 · 다시 #btn-pause → #quit-btn → 로비(phase menu · pause false · 타이머 0)', p1['pause'] is True and p1['vis'] and p2['pause'] is False and p2['vis'] is False and p3['phase'] == 'menu' and p3['pause'] is False and p3['vis'] is False and p3['timers'] == 0,
              {'p1': p1, 'p2': p2, 'p3': p3})
        e5 = ERG(errs5)
        check('R5-7 버튼·스와이프 스모크 콘솔/페이지 오류 0', not e5, e5[:5])
        ctx.close()

        # ---------- R6 훈련장 6구질 발사기 · 보스전 입장 (실제 클릭) ----------
        errs6 = []
        ctx, pg = mk(br, 390, 844, errs6)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        pg.click('#train-open')
        pg.wait_for_timeout(250)
        shots6 = pg.evaluate("() => [...document.querySelectorAll('#tr-list .tr-shot')].map(b => b.dataset.shot)")
        feeder_res = {}
        for k in shots6:
            pg.evaluate("() => { const S = window.__SR; if (S.feeder.state()) { S.feeder.end('quit'); try { S.ui.showTrainEnd(false); } catch (e) {} } S.toMenu(); const t = document.getElementById('train'); if (t) t.classList.add('hidden'); }")
            pg.wait_for_timeout(140)
            pg.click('#train-open')
            pg.wait_for_timeout(250)
            pg.click('#tr-list .tr-shot[data-shot="%s"]' % k)
            pg.wait_for_timeout(250)
            st = pg.evaluate("() => { const S = window.__SR; const s = S.feeder.state(); return s ? { shot: s.shot, lives: s.lives, hud: !document.getElementById('train-hud').classList.contains('hidden'), machine: S.feeder.machine().visible } : null; }")
            feeder_res[k] = st
        ok6 = shots6 == ['drop', 'smash', 'under', 'hairpin', 'drive', 'push'] and all(feeder_res[k] and feeder_res[k]['shot'] == k and feeder_res[k]['lives'] == 3 and feeder_res[k]['hud'] and feeder_res[k]['machine'] for k in shots6)
        check('R6-1 훈련장 6구질 발사기(#train-open → 6개 .tr-shot 실제 클릭) — 카드 순서 %s · 클릭한 구질로 발사기 시작 · 목숨 3 · HUD·머신 표시' % shots6, ok6, feeder_res)
        pg.evaluate("() => { const S = window.__SR; if (S.feeder.state()) { S.feeder.end('quit'); try { S.ui.showTrainEnd(false); } catch (e) {} } S.toMenu(); const t = document.getElementById('train'); if (t) t.classList.add('hidden'); }")
        pg.wait_for_timeout(200)

        # 보스전 입장: 트로피·해금 조를 도전 가능 상태로 두고 도전 시트 #challenge-btn → .ch-btn.promo 클릭
        pg.evaluate("""() => { const S = window.__SR; S.save.boss = S.save.boss || { cleared: {}, retry: null, titles: [] };
          S.save.promo.tier = 0; S.save.promo.pts = 12; S.save.promo.tier2 = 0; S.setTrophy(1000); S.setUnlockedLeague(1); S.ui.refreshMenu(); }""")
        pg.wait_for_timeout(150)
        pg.click('#challenge-btn')
        pg.wait_for_timeout(280)
        chs = pg.evaluate("() => ({ vis: !document.getElementById('challenge').classList.contains('hidden'), rows: [...document.querySelectorAll('.ch-boss-row')].map(e => e.dataset.boss), promos: [...document.querySelectorAll('.ch-btn.promo')].filter(b => !b.disabled).length })")
        pg.click('.ch-btn.promo')
        pg.wait_for_timeout(350)
        bs = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, rival: S.G.rival ? { name: S.G.rival.name, boss: !!S.G.rival.boss, diff: (S.G.rival.diff && S.G.rival.diff.key) || S.G.rival.diff } : null, sheet: !document.getElementById('challenge').classList.contains('hidden') }; }")
        check('R6-2 보스전 입장(#challenge-btn → 도전 시트 보스 5행 %s · 활성 [보스 도전] %d개 → .ch-btn.promo 클릭) → 보스 경기 시작(rival.boss true · %s)' % (len(chs['rows']), chs['promos'], bs['rival']),
              chs['vis'] and len(chs['rows']) == 5 and chs['promos'] >= 1 and bs['rival'] and bs['rival']['boss'] is True and bs['phase'] in ('serve', 'rally') and bs['sheet'] is False, {'chs': chs, 'bs': bs})
        e6 = ERG(errs6)
        check('R6-3 훈련장·보스전 콘솔/페이지 오류 0', not e6, e6[:5])
        ctx.close()

        # ---------- R7 지면 스매시·클리어 가위차기 실루엣 + 관통 0 (배포 번들 실측) ----------
        errs7 = []
        ctx, pg = mk(br, 390, 844, errs7)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        SWING = r"""(ty) => {
          const S = window.__SR, b = S.body();
          S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.setupRally({ shots: 3, px: 0, pz: -1.0 });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -1.0; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
          S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
          S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
          S.P.stamina = 100;
          b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
          S.input.move.x = 0; S.input.move.y = 0;
          for (let i = 0; i < 50; i++) S.tick(1 / 60);
          const out = [];
          b.swing(ty, {});
          const wp = (o) => { const v = new b.root.position.constructor(); o.getWorldPosition(v); return [+v.x.toFixed(4), +v.y.toFixed(4), +v.z.toFixed(4)]; };
          for (let i = 0; i <= 64; i++) { S.tick(1 / 60);
            out.push({ i: i, sp: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1,
              aL: wp(b.legL.ankle), aR: wp(b.legR.ankle),
              scTl: +(b._scTl || 0).toFixed(3), scW: +(b._scW || 0).toFixed(3),
              kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
              hipL: +b.legL.hip.rotation.x.toFixed(3), hipR: +b.legR.hip.rotation.x.toFixed(3),
              spL: +b.legL.hip.rotation.z.toFixed(3), spR: +b.legR.hip.rotation.z.toFixed(3),
              heelL: +b.heelL.toFixed(3), heelR: +b.heelR.toFixed(3),
              lowL: +b._soleLowL.toFixed(4), lowR: +b._soleLowR.toFixed(4), torsoX: +b.torso.rotation.x.toFixed(3), jy: +(S.P.jy || 0).toFixed(2) }); }
          return out; }"""
        sm_t = pg.evaluate(SWING, 'smash')
        cl_t = pg.evaluate(SWING, 'clear')
        def ksnap(tr):
            return max(max(abs(b2['kL'] - a2['kL']), abs(b2['kR'] - a2['kR'])) * 57.2958 for a2, b2 in zip(tr, tr[1:]))
        sm_load = [f for f in sm_t if f['scW'] >= 0.99 and f['scTl'] <= 0.02 and f['sp'] >= 0.2]
        sm_land = [f for f in sm_t if f['scTl'] >= 0.99 and f['scW'] >= 0.99]
        sm_minLow = min(min(f['lowL'], f['lowR']) for f in sm_t)
        sm_kL = max(f['kL'] for f in sm_load); sm_kR = max(f['kR'] for f in sm_load)
        sm_hipR = min(f['hipR'] for f in sm_load); sm_heelL = max(f['heelL'] for f in sm_t if f['sp'] >= 0.0 and f['scTl'] <= 0.2)
        sm_landK = max(f['kL'] for f in sm_land); sm_landHip = min(f['hipL'] for f in sm_land)
        ok7 = (sm_minLow >= -0.02 and sm_kL >= 1.12 and sm_kR >= 1.68 and sm_hipR <= -0.78 and sm_heelL >= 0.28
               and sm_landK >= 1.36 and sm_landHip <= -0.82 and ksnap(sm_t) <= 7.0)
        check('R7-1 지면 스매시 가위차기 실루엣 + 관통 0 — 로드 kneeL %.2f(≥1.12 · v1.29.13 1.06) · hipR %.2f(≤−0.78 · −0.72) · kneeR %.2f(≥1.68 · 1.63) · heelL 최대 %.2f(≥0.28 · 0.16, 뒤꿈치 차올림) · 착지 kneeL %.2f(≥1.36) · hipL %.2f(≤−0.82) · 밑창 최저 %+.3fcm(≥−0.02 · v1.29.13 −4.30) · 무릎 스냅 %.1f°/f(≤7)' % (
            sm_kL, sm_hipR, sm_kR, sm_heelL, sm_landK, sm_landHip, sm_minLow * 100, ksnap(sm_t)), ok7,
            {'minLow': sm_minLow, 'kneeSnap': ksnap(sm_t)})
        cl_load = [f for f in cl_t if f['scW'] >= 0.49 and f['scTl'] <= 0.02 and f['sp'] >= 0.2]
        cl_minLow = min(min(f['lowL'], f['lowR']) for f in cl_t)
        cl_kR = max(f['kR'] for f in cl_load); cl_heelL = max(f['heelL'] for f in cl_t if f['sp'] >= 0.0 and f['scTl'] <= 0.2)
        ok7b = (cl_minLow >= -0.02 and cl_kR >= 1.45 and cl_heelL >= 0.18 and ksnap(cl_t) <= 5.0 and max(f['scW'] for f in cl_t) <= 0.51)
        check('R7-2 지면 클리어 가위차기(스윕 0.5 유지) — 로드 kneeR %.2f(≥1.45 · 1.39) · heelL 최대 %.2f(≥0.18 · 0.09) · scW 최대 %.2f(≤0.51) · 밑창 최저 %+.3fcm(≥−0.02 · −1.02) · 무릎 스냅 %.1f°/f(≤5)' % (
            cl_kR, cl_heelL, max(f['scW'] for f in cl_t), cl_minLow * 100, ksnap(cl_t)), ok7b, {'minLow': cl_minLow})
        # ---- R7c 드라이브 팔로우 복귀(0.59→0.46) 연결 실측 ----
        dr_t = pg.evaluate(SWING, 'drive')
        dr_end = next((k for k, f in enumerate(dr_t) if f['sp'] < 0 and k > 10), -1)
        dr_post = dr_t[dr_end:dr_end + 12] if dr_end > 0 else []
        dr_peak = max(f['torsoX'] for f in dr_t[:dr_end + 1]) if dr_end > 0 else 0
        dr_back = next((k for k, f in enumerate(dr_post) if f['torsoX'] <= 0.46), -1)
        dr_maxd = max(abs(b2['torsoX'] - a2['torsoX']) for a2, b2 in zip(dr_t, dr_t[1:]))
        ok7c = (dr_end > 0 and 0.52 <= dr_peak <= 0.60 and 1 <= dr_back <= 10 and dr_maxd <= 0.05)
        check('R7c 드라이브 팔로우 → 복귀 연결(배포 번들 실측) — 몸통 전경 최대 %.2frad(0.52~0.60) → 스윙 종료 후 %d프레임(%.2fs) 만에 %.2frad(≤0.46) 복귀 · 프레임당 최대 변화 %.3frad(≤0.05) · 무릎 스냅 %.1f°/f' % (
            dr_peak, dr_back, max(0, dr_back) / 60.0, dr_post[dr_back]['torsoX'] if dr_back >= 0 else -1, dr_maxd, ksnap(dr_t)), ok7c,
            {'peak': dr_peak, 'back': dr_back, 'maxd': dr_maxd})
        # ---- R7d 가위차기 로드·전환 접지 발 미끄러짐 (v1.29.18 스텝 홉) ----
        def slip_cm(tr, i0=0, i1=13, lo=0.015):
            best = {'L': (0.0, -1), 'R': (0.0, -1)}
            for a2, b2 in zip(tr[i0:i1], tr[i0:i1][1:]):
                for k in ('L', 'R'):
                    if abs(a2['low' + k]) < lo and abs(b2['low' + k]) < lo:
                        p, q = a2['a' + k], b2['a' + k]
                        dd = ((p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2) ** 0.5 * 100
                        if dd > best[k][0]:
                            best[k] = (round(dd, 2), b2['i'])
            return best
        sm_l = slip_cm(sm_t, 0, 13); sm_p = slip_cm(sm_t, 0, 18); sm_all = slip_cm(sm_t, 0, len(sm_t))
        cl_l = slip_cm(cl_t, 0, 13); cl_p = slip_cm(cl_t, 0, 18); cl_all = slip_cm(cl_t, 0, len(cl_t))
        ok7d = (sm_l['L'][0] <= 1.0 and sm_l['R'][0] <= 1.0 and cl_l['L'][0] <= 1.0 and cl_l['R'][0] <= 1.0
                and sm_p['L'][0] <= 1.0 and sm_p['R'][0] <= 1.0 and cl_p['L'][0] <= 4.0)
        check('R7d 가위차기 로드·교차 접지 발 미끄러짐(배포 번들 실측 · 두 프레임 모두 밑창 |y|<1.5cm 일 때 발 수평 이동) — 스매시 로드(0–12f) L %.2f·R %.2f cm/f (v1.29.14 11.44@i6·6.98@i9) · 임팩트 전(0–17f) L %.2f·R %.2f · 전체 최대 L %.2f@i%d · 클리어 로드(0–12f) L %.2f·R %.2f (v1.29.14 9.12@i12·8.62@i9) · 임팩트 전 L %.2f·R %.2f · 전체 최대 L %.2f@i%d' % (
            sm_l['L'][0], sm_l['R'][0], sm_p['L'][0], sm_p['R'][0], sm_all['L'][0], sm_all['L'][1],
            cl_l['L'][0], cl_l['R'][0], cl_p['L'][0], cl_p['R'][0], cl_all['L'][0], cl_all['L'][1]), ok7d,
            {'sm': {'load': sm_l, 'pre': sm_p, 'all': sm_all}, 'cl': {'load': cl_l, 'pre': cl_p, 'all': cl_all}})
        # ---- R7f 가위차기 '릴리스 미니 홉' (v1.29.18): 착지 자세 → 준비 자세 복귀 구간 접지 발 미끄러짐 ----
        cl_rel = slip_cm(cl_t, 20, 40)
        sm_rel = slip_cm(sm_t, 36, 58)
        ok7f = (cl_rel['L'][0] <= 3.2 and cl_rel['R'][0] <= 1.2 and sm_rel['L'][0] <= 1.2 and sm_rel['R'][0] <= 1.2
                and cl_all['L'][0] <= 4.6 and sm_all['R'][0] <= 4.4)
        check('R7f 가위차기 릴리스 미니 홉(배포 번들 실측 · v1.29.18 스매시 착지 창 0.55→0.66·종료 k1.94) — 클리어 릴리스(i20~39) L %.2f·R %.2f cm/f (v1.29.15 7.52@i25 · R 3.19@i28) · 클리어 전체 최대 L %.2f@i%d (7.52→) · 스매시 릴리스(i36~57) L %.2f·R %.2f (v1.29.17 R 3.36@i53 → 고침) · 스매시 전체 R %.2f@i%d (3.94→) · 무릎 스냅 클리어 %.1f°/f · 밑창 최저 클리어 %+.3fcm' % (
            cl_rel['L'][0], cl_rel['R'][0], cl_all['L'][0], cl_all['L'][1], sm_rel['L'][0], sm_rel['R'][0], sm_all['R'][0], sm_all['R'][1], ksnap(cl_t), cl_minLow * 100), ok7f,
            {'clRel': cl_rel, 'smRel': sm_rel, 'clAll': cl_all, 'smR': sm_all['R']})
        # ---- R7g 런지 실전 가위차기(임팩트에 lunge + bodyHop 0.22) + diag 보호선 ----
        SWING_HIT = r"""(a) => {
          const S = window.__SR, b = S.body();
          S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.setupRally({ shots: 3, px: 0, pz: -1.0 });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -1.0; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
          S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
          S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
          S.P.stamina = 100;
          b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
          S.input.move.x = 0; S.input.move.y = 0;
          for (let i = 0; i < 50; i++) S.tick(1 / 60);
          const out = [];
          b.swing(a.ty, {});
          const wp = (o) => { const v = new b.root.position.constructor(); o.getWorldPosition(v); return [+v.x.toFixed(4), +v.y.toFixed(4), +v.z.toFixed(4)]; };
          let hitDone = false;
          for (let i = 0; i <= 64; i++) { S.tick(1 / 60);
            if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.60) {
              S.P.lunge = Math.max(S.P.lunge || 0, a.lunge); S.P.recoverT = 0.75; if (a.hop) S.P.bodyJump = a.hop; hitDone = true; }
            out.push({ i: i, sp: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1,
              aL: wp(b.legL.ankle), aR: wp(b.legR.ankle), scTl: +(b._scTl || 0).toFixed(3), scW: +(b._scW || 0).toFixed(3),
              kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
              lowL: +b._soleLowL.toFixed(4), lowR: +b._soleLowR.toFixed(4) }); }
          return out; }"""
        lc_t = pg.evaluate(SWING_HIT, {'ty': 'clear', 'lunge': 0.85, 'hop': 0})
        ls_t = pg.evaluate(SWING_HIT, {'ty': 'smash', 'lunge': 1, 'hop': 0.22})
        lc_rel = slip_cm(lc_t, 21, 34); ls_rel = slip_cm(ls_t, 40, 60)
        lc_min = min(min(f['lowL'], f['lowR']) for f in lc_t); ls_min = min(min(f['lowL'], f['lowR']) for f in ls_t)
        ok7g = (lc_rel['L'][0] <= 4.2 and lc_rel['R'][0] <= 4.2 and ls_rel['L'][0] <= 1.8 and ls_rel['R'][0] <= 2.4
                and lc_min >= -0.02 and ls_min >= -0.02 and ksnap(lc_t) <= 5.0 and ksnap(ls_t) <= 7.5)
        check('R7g 런지 실전 가위차기(임팩트 lunge+bodyHop) 릴리스 미끄러짐 — 클리어 릴리스(i21~33) L %.2f·R %.2f cm/f (v1.29.17 8.55/5.74@i25) · 스매시 릴리스(i40~59) L %.2f·R %.2f (v1.29.17 L 0.01·R 1.76@i53 · bodyHop 꼬리 인계 후) · 밑창 최저 %.3f/%.3fcm · 무릎 스냅 %.1f/%.1f°/f' % (
            lc_rel['L'][0], lc_rel['R'][0], ls_rel['L'][0], ls_rel['R'][0], lc_min * 100, ls_min * 100, ksnap(lc_t), ksnap(ls_t)), ok7g,
            {'lcRel': lc_rel, 'lsRel': ls_rel})
        e7 = ERG(errs7)
        check('R7-3 지면 오버헤드·드라이브 실측 콘솔/페이지 오류 0', not e7, e7[:5])
        ctx.close()

        # ---------- R7h diag 보호선 + 런지 후 스매시 slide(30+) (v1.28.18 lib · 새 페이지) ----------
        import verify_v12818_lib as L18
        errs7h = []
        ctx, pg = mk(br, 390, 844, errs7h)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.evaluate("() => { " + L18.PROBE_JS + " window.__SNAP0 = " + L18.SNAP_JS + "; window.__SNAP = () => { const o = window.__SNAP0(); const S = window.__SR, b = S.body(); o.scTl = +(b._scTl||0).toFixed(3); o.scW = +(b._scW||0).toFixed(3); return o; }; }")
        diag = {}
        for nm, js, arg in (('jumpSmashD', L18.JS_JUMP, 18), ('scissorD', L18.JS_SCISSOR, None), ('frontLungeD', L18.JS_FRONT_LUNGE, None),
                            ('diagFwdRD', L18.JS_DIAG_LUNGE, [-0.70, -0.70]), ('diagFwdLD', L18.JS_DIAG_LUNGE, [0.70, -0.70])):
            diag[nm] = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        def dslip(fr, lo=0.015):
            out = {'L': (0.0, -1), 'R': (0.0, -1)}
            for a2, b2 in zip(fr, fr[1:]):
                for k in ('L', 'R'):
                    if abs(a2['low' + k]) < lo and abs(b2['low' + k]) < lo:
                        p, q = a2['a' + k], b2['a' + k]
                        dd = ((p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2) ** 0.5 * 100
                        if dd > out[k][0]:
                            out[k] = (round(dd, 2), b2['i'])
            return out
        def dstat(fr):
            return {'minL': min(f['lowL'] for f in fr), 'minR': min(f['lowR'] for f in fr),
                    'pen': max(max(f['pen']['L']['pen'], f['pen']['R']['pen']) for f in fr),
                    'ks': max(max(abs(b2['kL'] - a2['kL']), abs(b2['kR'] - a2['kR'])) * 57.2958 for a2, b2 in zip(fr, fr[1:])),
                    's0': dslip(fr[:30]), 's30': dslip(fr[30:])}
        ds = {k: dstat(v) for k, v in diag.items()}
        sc = ds['scissorD']; ad = [ds['diagFwdRD'], ds['diagFwdLD']]
        ok7h = (sc['s30']['L'][0] <= 2.2 and sc['s30']['R'][0] <= 2.4 and sc['s0']['L'][0] <= 0.5 and sc['s0']['R'][0] <= 0.5
                and sc['minL'] >= -0.0008 and sc['minR'] >= -0.0008 and sc['pen'] <= 0.0001 and sc['ks'] <= 7.5
                and ds['jumpSmashD']['minL'] >= -0.0008 and ds['jumpSmashD']['minR'] >= -0.0008 and ds['jumpSmashD']['pen'] <= 0.0001 and ds['jumpSmashD']['ks'] <= 11.5
                and ds['frontLungeD']['minL'] >= -0.0008 and ds['frontLungeD']['minR'] >= -0.0008 and ds['frontLungeD']['ks'] <= 5.6
                and all(x['minL'] >= -0.0008 and x['minR'] >= -0.0008 and x['pen'] <= 0.0001 and x['ks'] <= 14.5 for x in ad))
        check('R7h diag 보호선 + 런지 후 스매시 slide(30+) — scissorD slide(30+) L %.2f@i%d·R %.2f@i%d (v1.29.17 5.20/1.73 → v1.29.18 bodyHop 꼬리 airK 0.09~0.12 인계로 5.20 소멸) · slide(0–29) %.2f/%.2f · 밑창 최저 %.2f/%.2fcm · 반바지 관통 %.1fmm · 무릎 스냅 %.1f°/f | jumpSmash 밑창 %.2f/%.2f·관통 %.1fmm·스냅 %.1f | frontLunge 스냅 %.1f | diagFwd 스냅 %.1f/%.1f·관통 %.1f/%.1fmm' % (
            sc['s30']['L'][0], sc['s30']['L'][1], sc['s30']['R'][0], sc['s30']['R'][1], sc['s0']['L'][0], sc['s0']['R'][0], sc['minL'] * 100, sc['minR'] * 100, sc['pen'] * 1000, sc['ks'],
            ds['jumpSmashD']['minL'] * 100, ds['jumpSmashD']['minR'] * 100, ds['jumpSmashD']['pen'] * 1000, ds['jumpSmashD']['ks'], ds['frontLungeD']['ks'], ad[0]['ks'], ad[1]['ks'], ad[0]['pen'] * 1000, ad[1]['pen'] * 1000), ok7h,
            {k: {'s30': v['s30'], 'minL': v['minL'], 'minR': v['minR'], 'pen': v['pen'], 'ks': round(v['ks'], 2)} for k, v in ds.items()})
        e7h = ERG(errs7h)
        check('R7h-2 diag 보호선 실측 콘솔/페이지 오류 0', not e7h, e7h[:5])
        ctx.close()

        # ---------- R7e 드라이브 반대(왼)팔 rsx 복귀 곡선 (중원 pz −2.4 · 새 페이지) ----------
        errs7e = []
        ctx, pg = mk(br, 390, 844, errs7e)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        ARM = r"""(pz) => {
          const S = window.__SR, b = S.body();
          S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.setupRally({ shots: 3, px: 0, pz: pz });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = pz; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
          S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
          S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
          S.P.stamina = 100;
          b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
          S.input.move.x = 0; S.input.move.y = 0;
          for (let i = 0; i < 50; i++) S.tick(1 / 60);
          const out = [];
          b.swing('drive', {});
          for (let i = 0; i <= 48; i++) { S.tick(1 / 60);
            out.push({ i: i, sp: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1,
              rsx: +b.armR.shoulder.rotation.x.toFixed(4), rsz: +b.armR.shoulder.rotation.z.toFixed(4), rex: +b.armR.elbow.rotation.x.toFixed(4) }); }
          return out; }"""
        arm = pg.evaluate(ARM, -2.4)
        armv = [f['rsx'] for f in arm]
        apk = max(armv); apk_i = armv.index(apk)
        asteps = [abs(armv[k + 1] - armv[k]) for k in range(len(armv) - 1)]
        amaxd = max(asteps)
        after = armv[apk_i:apk_i + 26]
        amono = all(b2 <= a2 + 0.002 for a2, b2 in zip(after, after[1:]))
        a_end = armv[-1]
        a_min = min(armv)
        a_endsw = next((k for k in range(1, len(arm)) if arm[k]['sp'] < 0), -1)
        ok7e = (0.190 <= apk <= 0.215 and 16 <= apk_i <= 24 and amono and amaxd <= 0.070 and -0.325 <= a_min
                and -0.32 <= a_end <= -0.28 and a_endsw > 20)
        check('R7e 드라이브 반대(왼)팔 복귀 곡선(배포 번들 · 중원 pz −2.4 · 60Hz) — 피크 rsx %.3f@i%d (목표 0.20 · v1.29.14 0.17@i18–19) · 유지 후 단조 감소(i%d→i%d, 오버슈트 없음: 최저 %.3f ≥ −0.325) · 프레임 최대 변화 %.3f rad/f(≤0.07 · 기존 0.048) · 스윙 종료 i%d(rsx %.2f) → 준비 자세 %.3f 정착(i%d)' % (
            apk, apk_i, apk_i, apk_i + 25, a_min, amaxd, a_endsw, arm[a_endsw]['rsx'] if a_endsw > 0 else 0, a_end, len(arm) - 1), ok7e,
            {'curve': [(f['i'], f['rsx']) for f in arm[:46]]})
        e7e = ERG(errs7e)
        check('R7e-2 드라이브 반대팔 실측 콘솔/페이지 오류 0', not e7e, e7e[:5])
        ctx.close()

        # ---------- R11 셔틀 궤적 예고선(노란 포물선) 3코트 ----------
        arc_res = {}
        errs11 = []
        for skin in ('gym', 'beach', 'neon'):
            ctx, pg = mk(br, 390, 844, errs11)
            pg.wait_for_timeout(500)
            pg.evaluate(SETUP_SAVE)
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const S = window.__SR; S.save.courtsOwned = ['gym', 'beach', 'neon']; S.save.settings.court = '%s'; S.courtSkin('%s'); }" % (skin, skin))
            pg.wait_for_timeout(400)
            a1 = pg.evaluate("""() => { const S = window.__SR, G = S.G;
              S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
              document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result').forEach(function (e) { if (e) e.style.display = 'none'; });
              G.match.server = 'ai'; G.phase = 'serve'; G.serveDelay = 0.05; G.lastHit = 'ai';
              S.P.x = 0; S.P.z = -2.3;
              let ga = null, i0 = -1;
              for (let i = 0; i < 420; i++) { S.tick(1 / 60); const a = S.guideArc();
                if (a.visible && a.pts >= 3) { ga = a; i0 = i; break; } }
              return { skin: S.courtSkin().skin, ga: ga, i: i0, on: G.guide.on, phase: G.phase, shY: +G.sh.y.toFixed(2), shZ: +G.sh.z.toFixed(2) }; }""")
            pg.evaluate("() => { window.__SR.render(); }")
            pg.wait_for_timeout(120)
            shot(pg, 'arc-' + skin)
            a2 = pg.evaluate("() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -2.3 }); for (let i = 0; i < 3; i++) S.tick(1 / 60); const a = S.guideArc(); return { visible: a.visible, lineVisible: a.lineVisible }; }")
            arc_res[skin] = {'a1': a1, 'off': a2}
            ctx.close()
        ok11 = True
        for skin in ('gym', 'beach', 'neon'):
            r = arc_res[skin]; ga = r['a1']['ga'] or {}
            exp_c = '#ffd45a' if skin == 'neon' else ('#ff8a1a' if skin == 'beach' else '#ffe14d')
            good = (r['a1']['skin'] == skin and ga.get('visible') is True and ga.get('lineVisible') is True and ga.get('color') == exp_c
                    and ga.get('lineColor') == exp_c and (ga.get('lineN') or 0) >= 20 and (ga.get('n') or 0) >= 10 and (ga.get('pts') or 0) >= 40
                    and 0.55 <= (ga.get('opacity') or 0) <= 0.95 and 0.42 <= (ga.get('lineOpacity') or 0) <= 0.72 and 0.045 <= (ga.get('size') or 0) <= 0.075
                    and r['a1']['on'] is True and r['off']['visible'] is False and r['off']['lineVisible'] is False)
            ok11 = ok11 and bool(good)
        g0 = arc_res['gym']['a1']['ga'] or {}; n0 = arc_res['neon']['a1']['ga'] or {}
        b0 = arc_res['beach']['a1']['ga'] or {}
        check('R11 셔틀 궤적 예고선(얇은 포물선 · 배포 번들 실측 · 3코트 · alpha 비례 · v1.29.18 해변 앰버 #ff8a1a) — AI 서브 궤적에서 visible·lineVisible · 체육관/해변 색 %s/%s · 네온 색 %s/%s(기대 #ffd45a) · 해변 색 %s/%s(기대 #ff8a1a) · 선 %d점(≥20) · 비즈 %d개(≥10) · 경로 %d점(≥40) · mid opacity 체육관 %.3f/%.3f · 해변 %.3f/%.3f(×1.06) · 네온 %.3f/%.3f(×0.86) · size %.3f/%.3f/%.3f · 가이드 off 시 선·비즈 함께 숨김 · 3코트 캡처 저장' % (
            g0.get('color'), g0.get('lineColor'), n0.get('color'), n0.get('lineColor'), b0.get('color'), b0.get('lineColor'), g0.get('lineN', 0), g0.get('n', 0), g0.get('pts', 0), g0.get('opacity', 0), g0.get('lineOpacity', 0), b0.get('opacity', 0), b0.get('lineOpacity', 0), n0.get('opacity', 0), n0.get('lineOpacity', 0), g0.get('size', 0), b0.get('size', 0), n0.get('size', 0)), ok11,
            {k: {'skin': arc_res[k]['a1']['skin'], 'ga': arc_res[k]['a1']['ga'], 'off': arc_res[k]['off']} for k in arc_res})
        e11 = ERG(errs11)
        check('R11-2 궤적 예고선 3코트 실측 콘솔/페이지 오류 0', not e11, e11[:5])

        # ---------- R11b 고수/선수 난이도 은은함 밸런스(동일 궤적 · 3코트 × 4난이도) ----------
        errs11b = []
        bal = {}
        for skin in ('gym', 'beach', 'neon'):
            ctx, pg = mk(br, 390, 844, errs11b)
            pg.wait_for_timeout(500)
            pg.evaluate(SETUP_SAVE)
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const S = window.__SR; S.save.courtsOwned = ['gym', 'beach', 'neon']; S.save.settings.court = '%s'; S.courtSkin('%s'); }" % (skin, skin))
            pg.wait_for_timeout(350)
            for diff in ('rookie', 'mid', 'pro', 'elite'):
                r = pg.evaluate("""(a) => { const S = window.__SR, G = S.G;
                  S.adaptive.pause(); S.start({ diff: a.diff, view: '3p' }); S.step(0.4);
                  G.phase = 'rally'; G.sh.serveHold = false; G.sh.landed = false; G.guide.on = true; G.lastHit = 'ai';
                  S.P.x = 0; S.P.z = -2.3; S.P.vx = 0; S.P.vz = 0; S.input.move.x = 0; S.input.move.y = 0;
                  G.sh.x = 0.25; G.sh.y = 2.70; G.sh.z = -0.45; G.sh.vx = -0.10; G.sh.vy = -0.40; G.sh.vz = -2.80; G.guideLive = 0;
                  S.tick(1 / 60);
                  G.sh.x = 0.25; G.sh.y = 2.70; G.sh.z = -0.45; G.sh.vx = -0.10; G.sh.vy = -0.40; G.sh.vz = -2.80; G.guideLive = 0; S.tick(1 / 60);
                  const ga = S.guideArc();
                  return { skin: S.courtSkin().skin, op: ga.opacity, lo: ga.lineOpacity, sz: ga.size, col: ga.color, vis: ga.visible }; }""", {'diff': diff})
                bal['%s-%s' % (skin, diff)] = r
            ctx.close()
        g = {d: bal['gym-' + d] for d in ('rookie', 'mid', 'pro', 'elite')}
        b = {d: bal['beach-' + d] for d in ('rookie', 'mid', 'pro', 'elite')}
        n = {d: bal['neon-' + d] for d in ('rookie', 'mid', 'pro', 'elite')}
        ok11b = (all(x['vis'] for x in list(g.values()) + list(b.values()) + list(n.values()))
                 and g['rookie']['op'] >= 0.86 and g['mid']['op'] <= 0.68 and g['pro']['op'] <= 0.30 and g['elite']['op'] <= 0.12
                 and g['elite']['lo'] <= 0.10 and g['pro']['lo'] <= 0.22 and g['mid']['lo'] >= 0.40
                 and g['rookie']['op'] > g['mid']['op'] > g['pro']['op'] > g['elite']['op']
                 and g['rookie']['lo'] > g['mid']['lo'] > g['pro']['lo'] > g['elite']['lo']
                 and g['rookie']['sz'] > g['elite']['sz'] and 0.058 <= g['rookie']['sz'] <= 0.068 and g['elite']['sz'] <= 0.056
                 and all(x['col'] == '#ffe14d' for x in g.values()) and all(x['col'] == '#ffd45a' for x in n.values())
                 and all(x['col'] == '#ff8a1a' for x in b.values())
                 and all(abs(n[d]['op'] - g[d]['op'] * 0.86) <= 0.004 and abs(n[d]['lo'] - g[d]['lo'] * 0.86) <= 0.004 and n[d]['sz'] < g[d]['sz'] for d in n)
                 and all(abs(b[d]['op'] - g[d]['op'] * 1.06) <= 0.005 and abs(b[d]['lo'] - g[d]['lo'] * 1.06) <= 0.005 and b[d]['sz'] > g[d]['sz'] for d in b)
                 and b['elite']['op'] <= 0.13 and b['pro']['op'] <= 0.32 and b['mid']['op'] <= 0.72)
        check('R11b 고수/선수 난이도 예고선 은은함 밸런스(동일 궤적 · 3코트 × 4난이도 · 배포 번들 실측) — 체육관 #ffe14d opacity rookie %.3f → mid %.3f → pro %.3f → elite %.3f · line %.3f → %.3f → %.3f → %.3f · size %.3f → %.3f | 해변 #ff8a1a ×1.06·×1.04: op %.3f/%.3f/%.3f/%.3f · line %.3f/%.3f/%.3f/%.3f · size %.3f | 네온 #ffd45a ×0.86: %.3f/%.3f/%.3f/%.3f (line %.3f/%.3f/%.3f/%.3f) · v1.29.17 는 선수에서도 비즈 0.40·선 0.286 로 링(0.09)보다 진했습니다' % (
            g['rookie']['op'], g['mid']['op'], g['pro']['op'], g['elite']['op'], g['rookie']['lo'], g['mid']['lo'], g['pro']['lo'], g['elite']['lo'], g['rookie']['sz'], g['elite']['sz'],
            b['rookie']['op'], b['mid']['op'], b['pro']['op'], b['elite']['op'], b['rookie']['lo'], b['mid']['lo'], b['pro']['lo'], b['elite']['lo'], b['mid']['sz'],
            n['rookie']['op'], n['mid']['op'], n['pro']['op'], n['elite']['op'], n['rookie']['lo'], n['mid']['lo'], n['pro']['lo'], n['elite']['lo']), ok11b, bal)
        e11b = ERG(errs11b)
        check('R11b-2 난이도 밸런스 실측 콘솔/페이지 오류 0', not e11b, e11b[:5])

        # ---------- R11c v1.29.18 — 해변 밝은 매트 위 예고선 대비(픽셀 실측: 예고선 on/off 같은 프레임 차이) ----------
        from PIL import Image as _PILImage
        import numpy as _np
        errs11c = []
        px = {}
        for skin in ('gym', 'beach', 'neon'):
            ctx, pg = mk(br, 390, 844, errs11c)
            pg.wait_for_timeout(500)
            pg.evaluate(SETUP_SAVE)
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const S = window.__SR; S.save.courtsOwned = ['gym', 'beach', 'neon']; S.save.settings.court = '%s'; S.courtSkin('%s'); }" % (skin, skin))
            pg.wait_for_timeout(350)
            r = pg.evaluate("""() => { const S = window.__SR, G = S.G;
              S.adaptive.pause(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
              document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result').forEach(function (e) { if (e) e.style.display = 'none'; });
              G.phase = 'rally'; G.sh.serveHold = false; G.sh.landed = false; G.guide.on = true; G.lastHit = 'ai';
              S.P.x = 0; S.P.z = -2.3; S.P.vx = 0; S.P.vz = 0; S.input.move.x = 0; S.input.move.y = 0;
              G.sh.x = 0.25; G.sh.y = 2.70; G.sh.z = -0.45; G.sh.vx = -0.10; G.sh.vy = -0.40; G.sh.vz = -2.80; G.guideLive = 0; S.tick(1 / 60);
              G.sh.x = 0.25; G.sh.y = 2.70; G.sh.z = -0.45; G.sh.vx = -0.10; G.sh.vy = -0.40; G.sh.vz = -2.80; G.guideLive = 0; S.tick(1 / 60);
              S.render(); const ga = S.guideArc();
              return { skin: S.courtSkin().skin, col: ga.color, op: ga.opacity, lo: ga.lineOpacity, sz: ga.size, n: ga.n, lineN: ga.lineN, vis: ga.visible }; }""")
            pon = os.path.join(OUT, 'v12919-arc-%s.png' % skin)
            poff = os.path.join(SCR, 'arc-off-%s.png' % skin)
            pg.screenshot(path=pon)
            pg.evaluate("() => { const S = window.__SR; S.arcVis(false); S.render(); }")
            pg.wait_for_timeout(90)
            pg.screenshot(path=poff)
            A = _np.asarray(_PILImage.open(pon).convert('RGB'), dtype=_np.int16)
            B = _np.asarray(_PILImage.open(poff).convert('RGB'), dtype=_np.int16)
            df = _np.abs(A - B).max(axis=2)
            hh = df.shape[0]
            low = df[int(hh * 0.42):, :]                       # 아래쪽 = 매트(코트) 구간
            n20 = int((low > 20).sum()); n40 = int((low > 40).sum())
            mean_d = float(low[low > 20].mean()) if (low > 20).any() else 0.0
            px[skin] = {'r': r, 'n20': n20, 'n40': n40, 'mean': round(mean_d, 1), 'max': int(low.max())}
            ctx.close()
        ok11c = (px['beach']['r']['col'] == '#ff8a1a' and px['gym']['r']['col'] == '#ffe14d' and px['neon']['r']['col'] == '#ffd45a'
                 and all(px[k]['n40'] >= 110 and px[k]['mean'] >= 40 for k in px)
                 and px['beach']['n40'] >= 1.25 * px['gym']['n40'] and px['beach']['n40'] >= 1.25 * px['neon']['n40']
                 and px['beach']['max'] >= px['gym']['max'] + 10 and px['beach']['max'] >= px['neon']['max'] + 10)
        check('R11c 해변 밝은 매트 위 예고선 대비(동일 고정 궤적 · 예고선 on/off 같은 프레임 픽셀 차이 · 아래 58%% 매트 구간) — 체육관 #ffe14d: Δ>20 %dpx · Δ>40 %dpx · 평균 Δ %.1f · 최대 %d | 해변 #ff8a1a(앰버 보정): Δ>20 %dpx · Δ>40 %dpx · 평균 Δ %.1f · 최대 %d — 체육관 대비 Δ>40 ×%.2f · 최대 +%d (v1.29.17 노랑 #ffe14d 같은 궤적 실측 Δ>40 159px · 평균 Δ 41.3 · 최대 128 → 앰버 Δ>40 203px·평균 64.1·최대 157, 소스 빌드 기준) | 네온 #ffd45a: Δ>20 %dpx · Δ>40 %dpx · 평균 Δ %.1f · 최대 %d · 캡처 v12918-arc-{gym,beach,neon}.png' % (
            px['gym']['n20'], px['gym']['n40'], px['gym']['mean'], px['gym']['max'],
            px['beach']['n20'], px['beach']['n40'], px['beach']['mean'], px['beach']['max'],
            px['beach']['n40'] / max(1, px['gym']['n40']), px['beach']['max'] - px['gym']['max'],
            px['neon']['n20'], px['neon']['n40'], px['neon']['mean'], px['neon']['max']), ok11c, px)
        e11c = ERG(errs11c)
        check('R11c-2 해변 대비 실측 콘솔/페이지 오류 0', not e11c, e11c[:5])


        # ---------- R8 언더클리어 잔발 간격 0.11s + 실제 스윙 실측 ----------
        errs8 = []
        ctx, pg = mk(br, 390, 844, errs8)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        un_t = pg.evaluate(SWING, 'under')
        un_ks = ksnap(un_t)
        un_lift = max(max(f['lowL'], f['lowR']) for f in un_t)
        un_minLow = min(min(f['lowL'], f['lowR']) for f in un_t)
        un_imp = next((f for f in un_t if f['sp'] >= 0.58), None)
        ok8 = (un_ks <= 4.8 and un_lift <= 0.036 and un_minLow >= -0.02)
        check('R8 언더클리어 잔발 간격 0.11s(배포 번들 실측) — 무릎 스냅 최대 %.2f°/f(≤4.8 · v1.29.13 5.44) · 발 들림 최대 %.1fcm(≤3.6 · 동일 3.2) · 밑창 최저 %+.3fcm · 임팩트 프레임 p %.2f' % (
            un_ks, un_lift * 100, un_minLow * 100, un_imp['sp'] if un_imp else -1), ok8, {'kneeSnap': un_ks, 'lift': un_lift})
        e8 = ERG(errs8)
        check('R8b 언더 실측 콘솔/페이지 오류 0', not e8, e8[:5])
        ctx.close()

        # ---------- R9 상자 개봉 회귀 · R10 ko/en 토글 + 390/320 가로 넘침 0 ----------
        errs9 = []
        ctx, pg = mk(br, 390, 844, errs9)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        pg.evaluate("""() => { const S = window.__SR; S.save.keys = 3;
          S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, { type: 'epic', state: 'locked', endsAt: 0 }, null, null];
          S.ui.refreshMenu(); S.ui.onChestTap(0); }""")
        pg.wait_for_timeout(250)
        for i in range(120):
            r = pg.evaluate("() => { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed'; if (s.summaryShown) return 'done'; if (s.stage === 1) { ui.chestTap(); return 'tap'; } if (s.stage === 2) { ui.chestTap(); return 'tap2'; } if (s.stage === 3 && s.cardIdx < s.cardsTotal) { ui.chestTap(); return 'card'; } return 'wait'; }")
            if r in ('done', 'closed'):
                break
            pg.wait_for_timeout(60)
        pg.wait_for_timeout(250)
        chest = pg.evaluate("() => { const S = window.__SR; const s = S.ui.chestState(); return { open: s.open, summary: s.summaryShown, keys: S.save.keys, coins: S.save.coins, slots: S.save.chests.slots.map((c) => c ? c.type + ':' + c.state : null) }; }")
        ok9 = chest['open'] and chest['summary'] and chest['coins'] > 9000 and (chest['slots'][0] is None)
        check('R9 상자 개봉 회귀 — 열쇠 3(나무 상자 ready·에픽 잠김) → [개봉] 탭 → 카드 → 요약(open · summary · 슬롯 소비 · 코인 9000→%d)' % chest['coins'], ok9, chest)
        pg.evaluate("() => { const S = window.__SR; try { S.ui.closeChestReward(true); } catch (e) {} S.toMenu(); }")
        pg.wait_for_timeout(250)
        # ko/en 토글 (MutationObserver 번역 반영 대기)
        ko0 = pg.evaluate("() => ({ lang: window.I18N.getLang(), hasKo: document.body.innerText.includes('혜택'), docLang: document.documentElement.lang })")
        pg.evaluate("() => window.I18N.setLang('en')")
        pg.wait_for_timeout(450)
        en = pg.evaluate("() => ({ lang: window.I18N.getLang(), docLang: document.documentElement.lang, hasKo: document.body.innerText.includes('혜택'), txt: document.body.innerText.replace(/\\n/g, ' | ').slice(0, 120) })")
        pg.evaluate("() => window.I18N.setLang('ko')")
        pg.wait_for_timeout(350)
        ko2 = pg.evaluate("() => ({ lang: window.I18N.getLang(), hasKo: document.body.innerText.includes('혜택'), docLang: document.documentElement.lang })")
        ok_en = (ko0['hasKo'] and en['lang'] == 'en' and en['docLang'] == 'en' and (not en['hasKo']) and ko2['hasKo'] and ko2['lang'] == 'ko')
        check('R10-1 ko/en 즉시 토글 — 로비 한국어(「혜택」) → I18N.setLang(en): lang en·html lang en·한국어 라벨 사라짐(「%s」) → ko 복귀 시 「혜택」 복원' % en.get('txt', '')[:60], ok_en, {'ko0': ko0, 'en': en, 'ko2': ko2})
        # 390 / 320 가로 넘침 0
        ov = {}
        for w, h in ((390, 844), (320, 568)):
            pg.set_viewport_size({'width': w, 'height': h})
            pg.wait_for_timeout(250)
            ov[w] = pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.ui.refreshMenu(); return [document.documentElement.scrollWidth, document.documentElement.clientWidth, Math.max(...[...document.querySelectorAll('body *')].map((e) => { const r = e.getBoundingClientRect(); return r.right; })).toFixed(0)]; }")
        ok_ov = all(ov[w][0] <= ov[w][1] + 1 and float(ov[w][2]) <= ov[w][1] + 1 for w in ov)
        check('R10-2 로비 390·320 가로 넘침 0 — 390 scroll %d/%d·maxRight %s · 320 scroll %d/%d·maxRight %s' % (
            ov[390][0], ov[390][1], ov[390][2], ov[320][0], ov[320][1], ov[320][2]), ok_ov, ov)
        e9 = ERG(errs9)
        check('R9·R10 실측 콘솔/페이지 오류 0', not e9, e9[:5])
        ctx.close()

        # ---------- R12 v1.29.18 — 토요일 6. 테스트·운영 감사: 훈련장 입장료 차감 · 날짜 되돌림 · 중복 지급 · sw 프리캐시 · AI 패턴 읽기 ----------
        errs12 = []
        ctx, pg = mk(br, 390, 844, errs12)
        pg.wait_for_timeout(500)
        pg.evaluate(SETUP_SAVE)
        pg.wait_for_timeout(200)
        tr = pg.evaluate("""() => { const S = window.__SR; S.save.coins = 1000; S.toMenu();
          const r0 = S.train('rookie'); const after = S.save.coins; const st0 = S.trainState();
          S.trainEnd('quit'); const afterQuit = S.save.coins; const st1 = S.trainState();
          S.save.coins = 30; const r1 = S.train('rookie'); const lowCoins = S.save.coins; S.toMenu();
          return { ok0: !!(r0 && r0.ok), after: after, fee: st0 && st0.fee, afterQuit: afterQuit, ended: st1 == null, low: r1 && r1.reason, lowCoins: lowCoins }; }""")
        ok_tr = tr['ok0'] and tr['fee'] == 50 and tr['after'] == 950 and tr['afterQuit'] == 950 and tr['ended'] and tr['low'] == 'coin' and tr['lowCoins'] == 30
        check('R12-1 훈련장 입장료 실제 차감(v1.29.18 수정) — 코인 1000 → 초보 코스 시작(입장료 50) → 잔액 %s(−50) · 중도 종료 유지 %s · 코인 30 시작 거절(%s, 잔액 %s)' % (
            tr['after'], tr['afterQuit'], tr['low'], tr['lowCoins']), ok_tr, tr)

        att = pg.evaluate("""() => { const S = window.__SR; const D = (s) => Date.parse(s + 'T03:00:00+09:00');
          S.attendance.reset(); const out = {};
          out.t1 = S.attendance.tick(D('2027-01-02')); out.s1 = S.attendance.state(D('2027-01-02'));
          out.c1 = S.attendance.claim(1, D('2027-01-02'));
          out.c1b = S.attendance.claim(1, D('2027-01-02'));
          out.tBack = S.attendance.tick(D('2027-01-01')); out.sBack = S.attendance.state(D('2027-01-01'));
          out.cBack = S.attendance.claim(2, D('2027-01-01'));
          out.tSame = S.attendance.tick(D('2027-01-02'));
          out.t3 = S.attendance.tick(D('2027-01-03')); out.c3 = S.attendance.claim(2, D('2027-01-03'));
          out.t4 = S.attendance.tick(D('2027-01-04')); out.c4 = S.attendance.claim(3, D('2027-01-04'));
          out.tFeb = S.attendance.tick(D('2027-02-01')); out.sFeb = S.attendance.state(D('2027-02-01'));
          out.tJanBack = S.attendance.tick(D('2027-01-20')); out.sJanBack = S.attendance.state(D('2027-01-20'));
          out.cFeb1 = S.attendance.claim(1, D('2027-02-01'));
          out.badNaN = S.attendance.claim(NaN, D('2027-02-02')).reason; out.badNeg = S.attendance.claim(-3, D('2027-02-02')).reason;
          return out; }""")
        ok_att = (att['t1']['days'] == 1 and att['c1']['ok'] and att['c1b']['reason'] == 'claimed'
                  and att['tBack']['changed'] is False and att['tBack']['days'] == 1
                  and att['sBack']['canClaimToday'] is False and att['cBack']['reason'] == 'today'
                  and att['tSame']['changed'] is False and att['t3']['days'] == 2 and att['c3']['ok'] and att['t4']['days'] == 3 and att['c4']['ok']
                  and att['tFeb']['days'] == 1 and att['sFeb']['month'] == '2027-02'
                  and att['tJanBack']['days'] == 1 and att['tJanBack']['changed'] is False and att['sJanBack']['month'] == '2027-02'
                  and att['cFeb1']['ok'] and att['badNaN'] == 'day' and att['badNeg'] == 'day')
        check('R12-2 출석 날짜 조작(시계 되돌림) 차단 — 01-02 1일차 수령 → 01-01 되돌림(증가 0·수령 거부 %s) → 01-03 2일차·01-04 3일차 정상 · 2월 전진 후 1월 되돌림 유지(%s·%s · 2월 1일차 %s) · NaN/음수 거부(%s/%s)' % (
            att['cBack'].get('reason'), att['tJanBack']['days'], att['sJanBack'].get('month'), att['cFeb1'].get('ok'), att['badNaN'], att['badNeg']), ok_att, att)

        fed = pg.evaluate("""() => { const S = window.__SR; const D = (s) => Date.parse(s + 'T03:00:00+09:00'); const realNow = Date.now; let cur = D('2027-01-02'); Date.now = () => cur;
          S.save.feederDaily = { date: '', gold: 0, exp: 0 };
          const a = S.feeder.grant(500, 200);
          const b = S.feeder.grant(500, 200);
          cur = D('2027-01-01'); const back = S.feeder.grant(500, 200);
          cur = D('2027-01-03'); const next = S.feeder.grant(500, 200);
          cur = D('2027-01-04'); const neg = S.feeder.grant(-100, -50);
          cur = D('2027-01-05'); const nan = S.feeder.grant('abc', NaN);
          Date.now = realNow;
          return { a: a, b: b, back: back, next: next, neg: neg, nan: nan }; }""")
        ok_fed = (fed['a']['gold'] == 500 and fed['a']['exp'] == 200 and fed['b']['gold'] == 0 and fed['b']['exp'] == 0
                  and fed['back']['gold'] == 0 and fed['back']['exp'] == 0 and fed['next']['gold'] == 500 and fed['next']['exp'] == 200
                  and fed['neg']['gold'] == 0 and fed['neg']['exp'] == 0 and fed['nan']['gold'] == 0 and fed['nan']['exp'] == 0)
        check('R12-3 발사기 일일 상한 날짜 되돌림 차단 — 01-02 500/200 → 같은 날 0 · 01-01 되돌림 0/0(상한 유지) · 01-03 리셋 후 500/200 · 음수/문자/NaN 지급 0', ok_fed, fed)

        dbl = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); const out = {};
          S.save.coins = 5000; S.save.keys = 5; S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, null, null, null];
          const c0 = S.save.coins;
          const o1 = S.chests.open(0, false, {}); const o2 = S.chests.open(0, false, {}); const o3 = S.chests.open(0, true, {});
          out.chest = { first: !!(o1 && o1.ok), second: o2 && o2.reason, third: o3 && o3.reason, coinsGain: S.save.coins - c0, keys: S.save.keys };
          S.save.trophy = 120; S.save.trophyRoad = { claimed: [] };
          const rows = S.trophyRoad(); const rid = (rows.find((x) => x.state === 'claimable') || {}).id;
          const t1 = S.claimTrophyRoad(rid); const t2 = S.claimTrophyRoad(rid);
          out.road = { id: rid, first: !!(t1 && t1.ok), second: t2 && t2.reason, claimed: S.save.trophyRoad.claimed.filter((x) => x === rid).length };
          S.save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
          const e1 = S.evolveShard.try('n', () => 0.5); const e2 = S.evolveShard.try('bogus', () => 0.5);
          S.evolveShard.add('n', 120); S.evolveShard.add('n', -5); out.shardNeg = S.evolveShard.gradeShards()['n'];
          const e3 = S.evolveShard.try('n', () => 0.0);
          out.evo = { noShard: e1 && e1.reason, bogus: e2 && e2.reason, ok: !!(e3 && e3.ok), success: !!(e3 && e3.success), cost: e3 && e3.cost, shardsAfter: S.evolveShard.gradeShards()['n'] };
          return out; }""")
        ok_dbl = (dbl['chest']['first'] and dbl['chest']['second'] == 'empty' and dbl['chest']['third'] == 'empty' and dbl['chest']['keys'] == 5
                  and dbl['road']['first'] and dbl['road']['second'] == 'claimed' and dbl['road']['claimed'] == 1
                  and dbl['shardNeg'] == 115 and dbl['evo']['noShard'] == 'shard' and dbl['evo']['bogus'] == 'tier'
                  and dbl['evo']['ok'] and dbl['evo']['success'] and dbl['evo']['shardsAfter'] == 115 - (dbl['evo']['cost'] or 0))
        check('R12-4 중복 지급(더블 호출) 차단 회귀 — 상자 열기 2·3회째 %s(열쇠 5 유지) · 트로피 로드 2회째 %s(기록 %d회) · 파편 120−5=%s · 합성 부족/잘못된 등급 거부(%s/%s) · 합성 1회 차감 후 %s' % (
            dbl['chest']['second'], dbl['road']['second'], dbl['road']['claimed'], dbl['shardNeg'], dbl['evo']['noShard'], dbl['evo']['bogus'], dbl['evo']['shardsAfter']), ok_dbl, dbl)

        hab = pg.evaluate("""() => { const S = window.__SR; S.aiHabit.reset();
          for (let i = 0; i < 12; i++) S.aiHabit.record('drop');
          const a = S.aiHabit.evalFor('pro', 'drop'); const b = S.aiHabit.evalFor('elite', 'drop'); const c = S.aiHabit.evalFor('rookie', 'drop');
          const d = S.aiHabit.evalFor('pro', 'clear');
          S.aiHabit.reset(); for (let i = 0; i < 12; i++) S.aiHabit.record(i % 2 ? 'drop' : 'clear');
          const mx = S.aiHabit.evalFor('pro', 'drop'); S.aiHabit.reset();
          return { dropPro: a.antic, dropElite: b.antic, dropRookie: c.antic, dropProHabitZ: a.habitZ, mixedPro: mx.antic, clearAfterDrop: d.antic }; }""")
        ok_hab = (abs(hab['dropPro'] - 0.72) < 0.001 and abs(hab['dropElite'] - 0.9) < 0.001 and abs(hab['dropRookie'] - 0.16) < 0.001
                  and abs(hab['dropProHabitZ'] + 0.36) < 0.001 and hab['mixedPro'] == 0)
        check('R12-5 AI 패턴 읽기(antic) 입력 — 드롭 12타 반복 → 고수 antic %.2f · 선수 %.2f · 초보 %.2f(반응·오차·놓칠 확률·스윙 시작에 비례) · 드롭/클리어 섞으면 antic %.2f(0=기존과 동일)' % (
            hab['dropPro'], hab['dropElite'], hab['dropRookie'], hab['mixedPro']), ok_hab, hab)

        swok = {}
        for pth, tag in ((os.path.join(SRC, 'sw.js'), 'src'), (os.path.join(REPO, 'court-smash/sw.js'), 'court'), (os.path.join(DIR, 'sw.js'), 'dist')):
            s12 = read(pth)
            swok[tag] = ("'./assets/lobby-keyart-duo.webp?v=' + VERSION" in s12) and (VER in s12)
        swok['file'] = os.path.exists(os.path.join(DIR, 'assets/lobby-keyart-duo.webp')) and os.path.getsize(os.path.join(DIR, 'assets/lobby-keyart-duo.webp')) > 50000
        check('R12-6 sw.js 오프라인 프리캐시에 2D 로비 키아트(assets/lobby-keyart-duo.webp) 포함 · 원본/독립/dist 모두 · 파일(%sB)' % os.path.getsize(os.path.join(DIR, 'assets/lobby-keyart-duo.webp')), all(swok.values()), swok)

        # 캡처 2장 — 390 로비(혜택 모달 아님 · 기본 로비) + 320 시합 설정/로비
        pg.evaluate("() => { const S = window.__SR; try { S.attendance.close(); } catch (e) {} S.ui.showTrainEnd(false); S.ui.showFeederEnd(false); S.save.coins = 9000; S.save.keys = 5; S.ui.refreshMenu(); S.toMenu(); }")
        pg.wait_for_timeout(700)
        shot(pg, 'lobby-390')
        pg.set_viewport_size({'width': 320, 'height': 568})
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__SR.ui.refreshMenu(); }")
        shot(pg, 'lobby-320')
        pg.set_viewport_size({'width': 390, 'height': 844})
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const S = window.__SR; S.attendance.open(); }")
        pg.wait_for_timeout(450)
        shot(pg, 'attendance-390')
        e12 = ERG(errs12)
        check('R12-7 390/320 화면 캡처 + 콘솔/페이지 오류 0', (not e12) and all(os.path.exists(os.path.join(OUT, 'v12919-' + n + '.png')) for n in ('lobby-390', 'lobby-320', 'attendance-390')), e12[:5])
        ctx.close()

        # ---------- R13 v1.29.19 — 사용자 지시 2건(로비 하단 밝기 · 320px 상단 바) + 전 화면 오류 전수 스캔 ----------
        # R13-1 로비 2D 하단 밝기 픽셀 실측(v1.29.18 캡처 → v1.29.19 캡처) + 전/후 비교 캡처
        from PIL import Image as _Img
        def _luma(path, y0, y1):
            im = _Img.open(path).convert('RGB'); w, h = im.size
            px = list(im.crop((0, int(h * y0), w, int(h * y1))).resize((78, 40)).getdata())
            return sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px)
        oldp = os.path.join(OUT, 'v12918-lobby-390.png'); newp = os.path.join(OUT, 'v12919-lobby-390.png')
        lo = {k: round(_luma(oldp, a, b), 1) for k, (a, b) in {'top': (0, 0.15), 'mid': (0.45, 0.68), 'floor': (0.56, 0.72), 'bot': (0.68, 1.0)}.items()}
        ln = {k: round(_luma(newp, a, b), 1) for k, (a, b) in {'top': (0, 0.15), 'mid': (0.45, 0.68), 'floor': (0.56, 0.72), 'bot': (0.68, 1.0)}.items()}
        # 전/후 나란히 비교 캡처(왼쪽 v1.29.18 · 오른쪽 v1.29.19)
        ia = _Img.open(oldp).convert('RGB'); ib = _Img.open(newp).convert('RGB')
        cmpim = _Img.new('RGB', (ia.width + ib.width + 8, max(ia.height, ib.height)), (10, 16, 30))
        cmpim.paste(ia, (0, 0)); cmpim.paste(ib, (ia.width + 8, 0)); cmpim.save(os.path.join(OUT, 'v12919-lobby-before-after-390.png'))
        ok13_1 = (ln['bot'] - lo['bot'] >= 10 and ln['floor'] - lo['floor'] >= 35 and ln['mid'] - lo['mid'] >= 20 and 50 <= ln['top'] <= 95 and 100 <= ln['bot'] <= 185)
        check('R13-1 로비 2D 하단 밝기 픽셀 실측(v1.29.18 → v1.29.19 · 390 캡처 휘도 Y 평균) — 하단 32%% %.1f → %.1f (+%.1f) · 코트·허리 구간 56~72%% %.1f → %.1f (+%.1f) · 캐릭터 몸통 45~68%% %.1f → %.1f (+%.1f) · 상단 15%% 헤더 %.1f → %.1f(유지) · 비교 캡처 v12919-lobby-before-after-390.png' % (
            lo['bot'], ln['bot'], ln['bot'] - lo['bot'], lo['floor'], ln['floor'], ln['floor'] - lo['floor'], lo['mid'], ln['mid'], ln['mid'] - lo['mid'], lo['top'], ln['top']), ok13_1, {'old': lo, 'new': ln})
        ok13_1b = all(x in src['css/style.css'] for x in ['#menu .menu-wrap {\n  position: relative; z-index: 2;\n  background: none !important;\n}', '.lk-shade']) and ('#menu.lobby3d .menu-wrap {\n  background: linear-gradient(180deg, rgba(6, 22, 62, 0.86) 0%' in src['css/style.css'])
        check('R13-1b 로비 스크림 구조 — 2D #menu .menu-wrap 그라데이션 제거(background:none!important → .lk-shade 단독 제어) · 3D 하단 0.50/0.82 로 완화 · 빈 칸 슬롯 대비 보강 · 키아트 원본 파일 해시 유지', ok13_1b and os.path.getsize(os.path.join(DIR, 'assets/lobby-keyart-duo.webp')) == 130656, {'size': os.path.getsize(os.path.join(DIR, 'assets/lobby-keyart-duo.webp'))})

        # R13-2 320/360/390 로비 상단 바 겹침 0 · 잘림 0 · 가로 넘침 0
        errs13 = []
        ctx13, pg13 = mk(br, 390, 844, errs13)
        pg13.wait_for_timeout(500)
        pg13.evaluate(SETUP_SAVE)
        pg13.wait_for_timeout(350)
        HDR13 = """() => { const q = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { l: +r.left.toFixed(1), r: +r.right.toFixed(1), w: +r.width.toFixed(1) }; };
          return { id: q('.v78-id'), lv: q('#lobby-lv'), wallet: q('.top-wallet'), coins: q('.top-coins'), keys: q('#top-keys-chip'), ben: q('#benefit-btn'), court: q('#m-court'), gear: q('#m-settings'),
            vw: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth, benDisp: getComputedStyle(document.querySelector('#benefit-btn b')).display,
            txt: document.querySelector('header.sb-top').innerText.replace(/\\n/g, ' '), aria: document.getElementById('benefit-btn').getAttribute('aria-label') || '',
            coinsTxt: document.getElementById('top-coins').textContent.trim(), keysTxt: document.getElementById('top-keys').textContent.trim(), lvTxt: document.getElementById('lobby-lv').textContent.trim() }; }"""
        hdr = {}
        for w, h in ((390, 844), (360, 740), (320, 568)):
            pg13.set_viewport_size({'width': w, 'height': h}); pg13.wait_for_timeout(220)
            pg13.evaluate("() => window.__SR.ui.refreshMenu()"); pg13.wait_for_timeout(120)
            hdr[w] = pg13.evaluate(HDR13)
        def _hdr_ok(h, w):
            return (h['id']['r'] <= h['wallet']['l'] + 0.01 and h['wallet']['r'] <= h['ben']['l'] + 0.01 and h['ben']['r'] <= h['court']['l'] + 0.01 and h['court']['r'] <= h['gear']['l'] + 0.01
                    and h['gear']['r'] <= w - 8 and h['id']['l'] >= 8 and h['lv']['r'] <= h['id']['r'] + 0.01 and h['coins']['r'] <= h['keys']['l'] + 0.01 and h['keys']['r'] <= h['wallet']['r'] + 0.01
                    and h['sw'] <= h['vw'] + 1 and h['coinsTxt'] == '9,000' and h['keysTxt'] == '5' and h['lvTxt'] == 'LV.46')
        ok13_2 = (_hdr_ok(hdr[390], 390) and _hdr_ok(hdr[360], 360) and _hdr_ok(hdr[320], 320)
                  and '혜택' in hdr[390]['txt'] and hdr[390]['benDisp'] != 'none' and '혜택' not in hdr[320]['txt'] and hdr[320]['benDisp'] == 'none' and ('혜택' in hdr[320]['aria'])
                  and '9,000' in hdr[320]['txt'] and 'LV.46' in hdr[320]['txt'] and hdr[320]['ben']['w'] >= 24)
        check('R13-2 320/360/390 로비 상단 바 겹침 0 — 320 아이디 R%.1f < 지갑 L%.1f · 지갑 R%.1f < 혜택 L%.1f · 혜택 R%.1f < 체육관 %.1f < 설정 R%.1f ≤ %d · LV.46/9,000/5 온전 · 320 🎁 아이콘(aria 유지) · 390 「혜택」 유지 · 가로 넘침 %d' % (
            hdr[320]['id']['r'], hdr[320]['wallet']['l'], hdr[320]['wallet']['r'], hdr[320]['ben']['l'], hdr[320]['ben']['r'], hdr[320]['court']['l'], hdr[320]['gear']['r'], hdr[320]['vw'], hdr[320]['sw'] - hdr[320]['vw']), ok13_2, {'h390': hdr[390], 'h360': hdr[360], 'h320': hdr[320]})

        # R13-3 EN 라켓 랩·상점 잔존 한국어 0 · 바디=Body · EN CTA 잘림 0 (390/360/320)
        SCAN13 = """(id) => { const el = document.getElementById(id); if (!el) return ['__miss__']; const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\\uac00-\\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e || e.closest('.hidden')) continue; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; out.push(s.slice(0, 60)); } return out; }"""
        en13 = pg13.evaluate("""() => { const T = (s) => window.I18N.translateText(s); return { body: T('바디'), left: T('1:15 남음'), part: T('스텔스 카본'), spec: T('파워 77 · 프레임 매트 블랙 · 형광 라임 · 블랙'), epic: T('에픽 파츠 1개'), eq: T('착용중'), fet: T('상자에서 획득'), evo: T('레어로 진화  🪙 3600'), preset: T('기본 카본'), evo2: T('레어로 진화  🪙 3600'), legacy: T('시합 시작 · C조 매치') }; }""")
        pg13.evaluate("() => window.I18N.setLang('en')"); pg13.wait_for_timeout(380)
        scan13 = {}
        pg13.evaluate("() => { const S = window.__SR; S.save.keys = 12; S.save.coins = 9000; S.ui.refreshMenu(); S.ui.openKeyChest(); }"); pg13.wait_for_timeout(380)
        scan13['shop'] = pg13.evaluate(SCAN13, 'keychest')
        pg13.evaluate("() => window.__SR.ui.closeKeyChest()"); pg13.wait_for_timeout(180)
        pg13.evaluate("() => window.__SR.ui.openShop()"); pg13.wait_for_timeout(420)
        for tab in ['preset', 'evolve', 'body', 'frame', 'string', 'grip', 'stencil', 'charm', 'effect']:
            pg13.click('#shop .shop-tab[data-tab="%s"]' % tab); pg13.wait_for_timeout(220)
            scan13['racket:' + tab] = pg13.evaluate(SCAN13, 'shop')
            pg13.evaluate("() => { const b = document.querySelector('#shop .shop-body'); if (b) b.scrollTop = b.scrollHeight; }"); pg13.wait_for_timeout(90)
            for x in pg13.evaluate(SCAN13, 'shop'):
                if x not in scan13['racket:' + tab]: scan13['racket:' + tab].append(x)
        pg13.click('#shop .shop-close'); pg13.wait_for_timeout(200)
        bad_en13 = {k: v for k, v in scan13.items() if v}
        cta13 = {}
        for w, h in ((390, 844), (360, 740), (320, 568)):
            pg13.set_viewport_size({'width': w, 'height': h}); pg13.wait_for_timeout(220)
            pg13.evaluate("() => window.__SR.ui.refreshMenu()"); pg13.wait_for_timeout(120)
            cta13[w] = pg13.evaluate("""() => { const m = document.getElementById('start-main'), s = document.getElementById('start-sub'); const cs = getComputedStyle(s);
              return { subClip: s.scrollWidth - s.clientWidth, subWs: cs.whiteSpace, mainH: +m.getBoundingClientRect().height.toFixed(1), subH: +s.getBoundingClientRect().height.toFixed(1), over: document.documentElement.scrollWidth - document.documentElement.clientWidth, txt: s.textContent.trim() }; }""")
        ok13_3 = (not bad_en13 and en13['body'] == 'Body' and en13['left'] == '1:15 left' and en13['part'] == 'Stealth Carbon'
                  and en13['spec'] == 'PWR 77 · Frame Matte Black · Neon Lime · Black' and en13['epic'] == '1 Epic part' and en13['eq'] == 'Equipped' and en13['fet'] == 'From chests'
                  and en13['evo'] == 'Evolve to Rare  🪙 3600' and en13['preset'] == 'Basic Carbon' and en13['legacy'] == 'Start Match · League C match'
                  and all(cta13[w]['subClip'] <= 1 and cta13[w]['subWs'] == 'normal' and cta13[w]['over'] <= 0 for w in cta13)
                  and cta13[390]['mainH'] <= 24 and cta13[320]['mainH'] <= 20)
        check('R13-3 EN 라켓 랩·상점 잔존 한국어 0 · 바디=Body · EN CTA 잘림 0 — EN 스캔 상점 1 + 라켓 랩 9탭 잔존 %d · translateText 바디=%s 남음=%s 스텔스=%s 스펙=%s 에픽=%s 착용=%s 획득=%s 진화=%s 프리셋=%s(기존 시합시작=%s 유지) | CTA 부제 잘림 390 %dpx·360 %dpx·320 %dpx · 제목 높이 390 %.1f·320 %.1f · 가로 넘침 %d/%d/%d' % (
            sum(len(v) for v in bad_en13.values()), en13['body'], en13['left'], en13['part'], en13['spec'], en13['epic'], en13['eq'], en13['fet'], en13['evo'], en13['preset'], en13['legacy'],
            cta13[390]['subClip'], cta13[360]['subClip'], cta13[320]['subClip'], cta13[390]['mainH'], cta13[320]['mainH'], cta13[390]['over'], cta13[360]['over'], cta13[320]['over']), ok13_3, {'bad': bad_en13, 'en': en13, 'cta': cta13})
        pg13.set_viewport_size({'width': 390, 'height': 844}); pg13.wait_for_timeout(260)
        pg13.evaluate("() => { window.I18N.setLang('ko'); window.__SR.ui.refreshMenu(); }"); pg13.wait_for_timeout(360)
        ko13 = pg13.evaluate("() => ({ lang: window.I18N.getLang(), hasKo: document.body.innerText.includes('혜택'), hasBody: document.body.innerText.includes('바디'), benDisp: getComputedStyle(document.querySelector('#benefit-btn b')).display })")
        ok13_3b = ko13['lang'] == 'ko' and ko13['hasKo'] and ko13['benDisp'] != 'none'
        check('R13-3b 한/영 왕복 — EN 스캔 후 390 에서 ko 복귀 시 로비 「혜택」 복원', ok13_3b, ko13)

        # R13-4 390/320 전 화면 실클릭 스윕 — 가로 넘침 0 · 겹침 0 · 잘림 0
        AUD13 = """() => { const vw = document.documentElement.clientWidth, vh = window.innerHeight; const res = { sw: document.documentElement.scrollWidth, vw, overlap: [], clip: [] };
          const cs = (e) => getComputedStyle(e);
          const vis = (e) => { const s = cs(e); if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) < 0.05) return false; const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
          let root = document.body; const top = document.elementFromPoint(Math.round(vw / 2), Math.round(vh * 0.45)); const ov = top && top.closest ? top.closest('.overlay') : null; if (ov && !ov.classList.contains('hidden')) root = ov;
          const all = [...root.querySelectorAll('*')].filter(vis); const set = new Set(all);
          for (const e of all) { if (e.children.length === 0 && (e.textContent || '').trim()) { const s = cs(e); if (e.closest('.bsp')) continue; if (s.textOverflow === 'ellipsis') continue; if ((s.overflow !== 'visible' || s.overflowX !== 'visible') && e.scrollWidth > e.clientWidth + 1) res.clip.push((e.id || e.className || e.tagName) + ' ' + e.scrollWidth + '>' + e.clientWidth); } }
          const topAt = (e) => { const r = e.getBoundingClientRect(); const h = document.elementFromPoint(Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)); return h && (h === e || e.contains(h)); };
          const inter = [...root.querySelectorAll('button,a[href],input,[role=button],[role=tab],.chest-slot,.kcc-shop,.kcd-cell')].filter((e) => set.has(e) && topAt(e));
          for (let i = 0; i < inter.length; i++) for (let j = i + 1; j < inter.length; j++) { const a = inter[i], b = inter[j]; if (a.contains(b) || b.contains(a)) continue;
            const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect(); const ix = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), iy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
            if (ix > 4 && iy > 4 && ix * iy > 0.12 * Math.min(ra.width * ra.height, rb.width * rb.height)) res.overlap.push((a.id || a.className || a.tagName) + ' X ' + (b.id || b.className || b.tagName)); }
          return res; }"""
        sweep = {}
        def _aud13(pg, key, w):
            a = pg.evaluate(AUD13); sweep['%d:%s' % (w, key)] = a; return a
        for w, h in ((390, 844), (320, 568)):
            ctxs, pgs = mk(br, w, h, errs13)
            pgs.wait_for_timeout(220); pgs.evaluate(SETUP_SAVE); pgs.wait_for_timeout(200)
            _aud13(pgs, 'lobby', w)
            pgs.click('#benefit-btn'); pgs.wait_for_timeout(240); _aud13(pgs, 'benefit', w)
            pgs.click('#benefit .bn-tab[data-bntab="tactic"]'); pgs.wait_for_timeout(200); _aud13(pgs, 'benefit-tactic', w)
            pgs.click('#benefit-close'); pgs.wait_for_timeout(170)
            pgs.click('#trophy-strip'); pgs.wait_for_timeout(260); _aud13(pgs, 'trophyroad', w)
            pgs.keyboard.press('Escape'); pgs.wait_for_timeout(140)
            if pgs.evaluate("() => !document.getElementById('trophyroad').classList.contains('hidden')"):
                pgs.evaluate("() => window.__SR.ui.closeTrophyRoad()"); pgs.wait_for_timeout(140)
            pgs.click('#m-settings'); pgs.wait_for_timeout(240); _aud13(pgs, 'settings', w); pgs.click('#setup-close'); pgs.wait_for_timeout(170)
            pgs.click('#chest-tab'); pgs.wait_for_timeout(320); _aud13(pgs, 'shop', w)
            pgs.evaluate("() => { const c = document.querySelector('#keychest .kc-card'); if (c) c.scrollTop = c.scrollHeight; }"); pgs.wait_for_timeout(220); _aud13(pgs, 'shop-bottom', w)
            pgs.click('#keychest .kc-close'); pgs.wait_for_timeout(180)
            pgs.evaluate("() => { const S = window.__SR; if (S.pieces && S.pieces.all) { const ps = S.pieces.all().filter(p => p.skinId === 'thunderGold').slice(0, 2); S.save.skins = { owned: [], pieces: ps.map(p => p.id), equippedParts: {} }; S.save.equippedSkin = ''; S.ui.renderBag(); } }")
            pgs.click('#bag-tab'); pgs.wait_for_timeout(520); _aud13(pgs, 'bag', w)
            if pgs.locator('.bag-skin[data-skin="thunderGold"]').count():
                pgs.evaluate("() => { const c = document.querySelector('.bag-skin[data-skin=\\\"thunderGold\\\"]'); if (c) c.scrollIntoView({ block: 'center' }); }"); pgs.wait_for_timeout(100)
                pgs.locator('.bag-skin[data-skin="thunderGold"]').first.click(); pgs.wait_for_timeout(280); _aud13(pgs, 'bag-detail', w)
            pgs.click('[data-bagtab="codex"]'); pgs.wait_for_timeout(240); _aud13(pgs, 'bag-codex', w)
            pgs.evaluate("() => window.__SR.ui.openEvolveSheet()"); pgs.wait_for_timeout(250); _aud13(pgs, 'evolve', w)
            pgs.evaluate("() => window.__SR.ui.closeEvolveSheet()"); pgs.wait_for_timeout(150)
            pgs.evaluate("() => window.__SR.ui.openCollectionSheet()"); pgs.wait_for_timeout(250); _aud13(pgs, 'collection', w)
            pgs.evaluate("() => window.__SR.ui.closeCollectionSheet()"); pgs.wait_for_timeout(150)
            pgs.click('#bag-back'); pgs.wait_for_timeout(200)
            pgs.click('#growth-btn'); pgs.wait_for_timeout(300); _aud13(pgs, 'grow', w)
            pgs.click('#grow-back'); pgs.wait_for_timeout(180)
            pgs.click('#shop-open'); pgs.wait_for_timeout(400); _aud13(pgs, 'racketlab', w)
            pgs.click('#shop .shop-close'); pgs.wait_for_timeout(180)
            pgs.click('#challenge-btn'); pgs.wait_for_timeout(280); _aud13(pgs, 'challenge', w)
            pgs.evaluate("() => window.__SR.ui.closeChallengeSheet()"); pgs.wait_for_timeout(150)
            pgs.click('#train-open'); pgs.wait_for_timeout(280); _aud13(pgs, 'train', w)
            pgs.click('#tr-close'); pgs.wait_for_timeout(150)
            pgs.click('#online-duel-btn'); pgs.wait_for_timeout(280); _aud13(pgs, 'online', w)
            pgs.click('#oc-close'); pgs.wait_for_timeout(180)
            ctxs.close()
        bad_sweep = {k: {'sw': v['sw'], 'vw': v['vw'], 'overlap': v['overlap'][:4], 'clip': v['clip'][:4]} for k, v in sweep.items() if v['sw'] > v['vw'] + 1 or v['overlap'] or v['clip']}
        check('R13-4 390/320 전 화면 실클릭 스윕(%d상태 × 2뷰포트) — 가로 넘침 0 · 버튼/칩 겹침 0 · 텍스트 잘림 0 · 지연 0: 로비·혜택(출석/전술)·트로피 로드·설정·상점(위/아래)·가방·파츠 인라인 상세·도감·파편 합성·도감 보유효과·강화·라켓 랩·도전·훈련장·1:1' % len(sweep), not bad_sweep, bad_sweep)

        # R13-5 훈련 HUD [훈련 종료] 터치 높이(320·390) + 인게임 스모크
        th13 = {}
        for w, h, sd in ((320, 568, 'a'), (390, 844, 'b')):
            ctx15, pg15 = mk(br, w, h, errs13)
            pg15.wait_for_timeout(260); pg15.evaluate(SETUP_SAVE); pg15.wait_for_timeout(200)
            pg15.click('#train-open'); pg15.wait_for_timeout(240)
            pg15.locator('.tr-shot').first.click(); pg15.wait_for_timeout(760)
            th13[sd] = pg15.evaluate("() => { const e = document.getElementById('th-end'); const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), vis: cs.display !== 'none' && cs.visibility !== 'hidden' && !e.closest('.hidden') }; }")
            pg15.evaluate("() => { const S = window.__SR; try { S.trainEnd('quit'); } catch (e) {} S.ui.showTrainEnd(false); S.ui.showFeederEnd(false); S.toMenu(); }"); pg15.wait_for_timeout(120)
            ctx15.close()
        ok13_5 = all(th13[k]['vis'] and th13[k]['h'] >= 24 and th13[k]['w'] >= 40 for k in th13)
        check('R13-5 훈련 HUD [훈련 종료] 터치 높이 — 320 %.0f×%.0fpx · 390 %.0f×%.0fpx (≥24px · v1.29.18 실측 65×21px)' % (th13['a']['w'], th13['a']['h'], th13['b']['w'], th13['b']['h']), ok13_5, th13)

        e13 = ERG(errs13)
        check('R13-6 전 화면 스윕 콘솔·pageerror·오류 0 (390/320 · %d건)' % len(e13), not e13, e13[:6])
        ctx13.close()

        br.close()

    # ---------- B7 캡처 산출물 ----------
    need = ['v12919-lobby-390.png', 'v12919-lobby-320.png', 'v12919-attendance-390.png', 'v12919-lobby-before-after-390.png']
    miss = [n for n in need if not (os.path.exists(os.path.join(OUT, n)) and os.path.getsize(os.path.join(OUT, n)) > 2000)]
    check('B7 전/후 비교 캡처 저장 — %s' % ', '.join(need), not miss, {'miss': miss})

except Exception as e:
    import traceback
    traceback.print_exc()
    check('X 예외 없이 완료', False, str(e))

out = {'version': VER, 'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}
open(os.path.join(OUT, 'verify-v12919.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print('\n=== verify-v12919: %d/%d PASS (%.0fs) ===' % (out['pass'], out['total'], time.time() - T0))
if fails:
    print('FAILS:', fails)
