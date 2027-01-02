# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.27 — 🦶 단식 6코너 실전 풋워크 전수 업그레이드 · 🩹 다크 아레나 LED 'SEOUL' 잘림 수정
   · 🛡 사이드 런지 비라켓팔 '수평 카운터밸런스'(등 뒤로 길게 뻗기)

  검증: Z1~Z4 정적(버전·static_scan·dist/court-smash 동기화·소스 불변식)
        A 6코너 분류(frontFH/BH·midFH/BH·rearFH/BH·C 3종)
        B 방향성 스플릿 스텝(포핸드 -x / 백핸드 +x 기울기·체중 이동)
        C 전위 코너 런지(앞발 발끝 셔틀 쪽 ±0.22rad · 상체 세움 -0.10rad) + 포워드 힐롤
        D 후위 포핸드 '차이나 점프'(양발 도약 → 양발 동시 착지 대칭) vs 가위차기
        E 후위 백핸드 '라운드 더 헤드'(비라켓발 미니 점프 피벗 + 가위차기)
        F 중위 좌우 사이드 런지 — 비라켓팔 수평 카운터밸런스(등 뒤 · 어깨 높이 · 신전)
        G 라이브(실제 tick): 전위 코너 타격 → 백스텝 복귀 → 센터 스플릿 스텝 · 차이나 점프 · RH
        H 다크 아레나 LED fit(46px · 68%) + 390 캡처 픽셀 여백 실측
        R 회귀 — 정면 코앞 런지 0 · 사이드 발동 조건 · AI 커트 비율 · 보스 문구 · 튜토리얼 세아
        I 필수 캡처 3장 저장

  실행: python3 test/verify-v12927.py
"""
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import static_scan_12913 as SC
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf', 16)
except Exception:
    KFONT = None

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9854
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12927/verify'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12927=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.27'
PREV = '1.29.26'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:120])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1500]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ================= Z 정적 =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'js/store.js', 'js/athlete.js', 'js/court.js', 'js/effects.js', 'js/ai.js',
                                               'js/i18n.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
idxmin = read(os.path.join(DIR, 'index.html'))
swmin = read(os.path.join(DIR, 'sw.js'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_sw = read(os.path.join(COURT, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

z1 = {
    'pkg': ('"version": "%s"' % VER) in src['package.json'] and ('"version": "%s"' % PREV) not in src['package.json'],
    'app_ver': ("const APP_VER = '%s';" % VER) in src['js/main.js'] and ("const APP_VER = '%s';" % PREV) not in src['js/main.js'],
    'sw_ver': ("const VERSION = '%s';" % VER) in src['sw.js'] and ("const VERSION = '%s';" % VER) in swmin and ("const VERSION = '%s';" % VER) in court_sw,
    'sw_prefix': "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin,
    'no_prev_q': all(('?v=' + PREV) not in x for x in [src['js/main.js'], src['index.html'], src['css/style.css'], idxmin, appmin, court_idx]),
    'no_prev_ver_lit': ('v' + PREV) not in src['privacy.html'] and ('v' + PREV) not in idxmin,
    'privacy': ('v%s' % VER) in src['privacy.html'] and (src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))),
    'css_var': (':root { --cs-css-ver: v%s; }' % VER) in src['css/style.css'] and ('--cs-css-ver: v%s' % VER) in cssmin and ('--cs-css-ver: v%s' % PREV) not in cssmin,
    'footer': ('<span>v%s</span></footer>' % VER) in src['index.html'] and ('<span>v%s</span></footer>' % VER) in idxmin,
    'want': "var WANT = 'v%s';" % VER in src['index.html'] and "var WANT = 'v%s';" % VER in idxmin,
    'i18nmin': ('다크 아레나' in i18nmin or 'Dark Arena' in i18nmin) and PREV not in i18nmin,
}
check('Z1 버전 1.29.27 통일 — package·APP_VER·sw·index(WANT)·css·privacy·dist·court-smash · 1.29.26 잔존 0', all(z1.values()), {k: v for k, v in z1.items() if not v})

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan — js %d개 · 주석 %d · 흡수 0 · 구문 0 · esbuild 0 · 미선언 0' % (len(jsfiles), sc_c['comments']), ok_scan,
      {'hits': sc_c['hits'][:3], 'syntax': sc_s[:2], 'esbuild': sc_e[:2], 'undecl': sc_u})

diff_files = []
for dp, dn, fn in os.walk(DIR):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), DIR)
        b = os.path.join(COURT, rel)
        if not os.path.exists(b) or sha(os.path.join(dp, f)) != sha(b):
            diff_files.append(rel)
check('Z3 dist == court-smash 전 파일 sha256 동일', not diff_files, diff_files[:6])

a = src['js/athlete.js']; m = src['js/main.js']; ct = src['js/court.js']; cfg = src['js/config.js']; ai = src['js/ai.js']; i18 = src['js/i18n.js']
z4 = {
    'split_dir': ('splitStep(power, dx, dz) {' in a) and ('this.splitDirX = (dx || 0) / dl; this.splitDirZ = (dz || 0) / dl;' in a)
                 and ('const spLean = sp * spLx;' in a) and ('if (sp > 0.02) this.hipsX += 0.05 * spLean;' in a)
                 and ('if (sp > 0.02) sideBendT += -0.15 * spLean;' in a),
    'corner_lunge': ('const cfL = Math.abs(cfK) * lg;' in a) and ('ankYL += cs * 0.22 * cfL;' in a) and ('- 0.10 * Math.abs(cfK) * lg' in a),
    'backstep': ("} else if (foot.kind === 'recover' && foot.back) {" in a) and ('const backRec = recov && !!(s.foot && s.foot.back);' in a)
                and ('(backRec ? -0.09 * side : 0)' in a) and ('(backRec ? side * 0.12 : 0)' in a),
    'china': ('const cj = Math.max(0, Math.min(1, chinaK)) * w;' in a) and ('tSpreadL = tSpreadL * (1 - cj) + 0.24 * cj;' in a)
             and ('ankYL = ankYL * (1 - cj) + (-0.20) * cj;' in a) and ('ankYR = ankYR * (1 - cj) + (0.20) * cj;' in a),
    'rh': ('const rhW = this.rhK * w * (1 - scTl);' in a) and ('liftR = Math.max(liftR, 0.045 * rhW);' in a) and ('ankYR += 0.24 * rhW;' in a),
    'arm_bal': ('const sdArmW = Math.max(0, Math.min(1, sideDef)) * (rxA ? 1 - rxA.w : 1);' in a)
               and ('this.armR.shoulder.rotation.z += (sdS * 0.80 - this.armR.shoulder.rotation.z) * sdArmW;' in a)
               and ('this.armR.shoulder.rotation.y += (sdS * 1.40 - this.armR.shoulder.rotation.y) * sdArmW;' in a)
               and ('this.armR.elbow.rotation.x += (-0.08 - this.armR.elbow.rotation.x) * sdArmW;' in a),
    'corner_fn': ('function footCornerOf(x, z) {' in m) and ("return { zone: 'front', key: ax < 0.80" in m) and ("return { zone: 'rear', key: ax < 0.80" in m)
                 and ('playerBody.splitStep(0.85, P.splitDirX, P.splitDirZ);' in m),
    'main_wire': ('P.jumpTwoFoot = P.jumpCorner === \'rearFH\' ? 1 : 0;' in m) and ("P.recoverBack = footCornerOf(P.x, P.z).zone === 'front' ? 1 : 0;" in m)
                 and ("const rhSwing = cornerSwing.key === 'rearBH' || (backhand && P.z < -4.0);" in m)
                 and ('playerBody.splitStep(0.5, 0, 0); P.centerSplitN = (P.centerSplitN || 0) + 1;' in m),
    'led_fit': ('const LED_FIT_FRAC = 0.68;' in ct) and ('const ledFit = (c, w, key, basePx) => {' in ct) and ('darkLedFit[key].px = px;' in ct)
               and ('fit: { frac: LED_FIT_FRAC, back: Object.assign({}, darkLedFit.back), side: Object.assign({}, darkLedFit.side) }' in ct),
    # v1.29.27 — 지휘 추가분: 튜토리얼 스매시 보조·피더 구역 · 10% 러키 보너스 파츠 · 남은 배지 · 보스 재도전 · 유키 밸런스 · 세아 프리로드
    'tut_smash': ('this.smashAssist && dy > 0 && ady >= adx * 0.25' in read(os.path.join(SRC, 'js/input.js'))) and ('input.smashAssist = (st.id === \'smash\');' in m),
    'tut_cfg': ("px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 62, tx: 0, tz: -4.9 }" in cfg) and ("px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 60, tx: 0, tz: -4.9 }" in cfg)
               and ("px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 58, tx: 0, tz: -5.0 }" in cfg) and ("px: 0, pz: -1.5, incoming: { kind: 'net', angle: 22, tx: 0, tz: -1.65 }" in cfg),
    'chest_bonus': ('export const CHEST_BONUS_PART_CHANCE = 0.10;' in src['js/store.js']) and ('function _rollBonusPart(def, rnd, opt) {' in src['js/store.js']) and ('const bonusPart = _rollBonusPart(def, rnd, opt);' in src['js/store.js'])
                   and ('id="co-rem-badge"' in src['index.html']) and ('id="co-lucky"' in src['index.html']) and ("rb.classList.add('bump');" in src['js/ui.js']),
    'boss_rematch': ('function startBossRematch(slot) {' in m) and ('const bossRematch = !!G.rival.bossRematch;' in m) and ("data-act=\"rematch\"" in src['js/ui.js']),
    'yuki_fix': ('aiSpeed: 5.05, aiAccel: 16.5, reaction: 0.17, reach: 1.88,' in cfg) and ('aimErr: 0.42, smashChance: 0.42,' in cfg) and ('read: 0.68,' in cfg)
                and ('shuttle: 1.00, tempo: 1.0, aiErrMul: 0.85, netRescue: 0.91, missBase: 0.032,' in cfg) and ('staminaDrain: 0.82,' in cfg),
    'legend_fix': ('aiSpeed: 5.60, aiAccel: 21.0, reaction: 0.09, reach: 1.88,' in cfg) and ('aimErr: 0.24, smashChance: 0.38, dropChance: 0.28, netAttack: 0.58,' in cfg)
                  and ('read: 0.90,' in cfg) and ('shuttle: 1.06, tempo: 1.0, aiErrMul: 0.62, netRescue: 0.90, missBase: 0.015,' in cfg) and ('staminaDrain: 0.66,' in cfg)
                  and ("title: { id: 'title_legend_gold', name: '전설 챔피언', icon: '🏆', gold: true, kind: 'title' }" in cfg),
    'tut_preload': ('function preloadTutorialRivalVrm() {' in m) and ('function tutorialVrmPreloadWanted() {' in m) and ('noTut=1' in m) and ("ui.callout('코트 준비 중...'" in m),
    'regress_keep': ('const FAR_SIDE = 0.85, FAR_SPAN = 0.35;' in m) and ('cutP = Math.min(0.78, 0.14 + 0.62 * readK' in ai)
                    and ('tutorialOppOn' in m) and ("tag: '전위 스페셜리스트'" in cfg) and ("'S조 최강의 최종 관문 · '" in src['js/ui.js']),
}
check('Z4 소스 불변식 — 방향성 스플릿 · 전위 코너 런지 토 · 백스텝 복귀 · 차이나 점프 · RH 피벗 · 비라켓팔 카운터밸런스 · LED fit · 회귀 보호선', all(z4.values()), {k: v for k, v in z4.items() if not v})


# ================= R 런타임 (dist) =================
def swipe(pg, x0, y0, dx, dy, ms, steps):
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(x0 + dx * i / steps, y0 + dy * i / steps)
        pg.wait_for_timeout(max(1, int(ms / steps)))
    pg.mouse.up()


def mk(br, w=390, h=844, errs=None, dsf=1.5):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda mm: errs.append('console: ' + mm.text) if mm.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=90000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=20000)
    except Exception:
        pass
    return ctx, pg


SETUP = """() => { const S = window.__SR; S.adaptive.pause(); S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true; save.flags.played = true;
  save.profile.level = 46; save.skills = save.skills || { lv: {}, equipped: null };
  save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }; save.skills.equipped = 'gale_step';
  S.ui.refreshMenu(); return true; }"""

HIDE = """() => { document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; }); return true; }"""

SHOTS = []


def shot(pg, name):
    p = os.path.join(OUT, name)
    pg.screenshot(path=p)
    SHOTS.append(p)
    return p


def strip_sheet(frames, labels, out_path, cols=6, scale=0.45, label_w=290):
    ims = [Image.open(p).convert('RGB') for p in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows), (10, 14, 22))
    dr = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y))
        dr.rectangle([x, y, x + label_w, y + 28], fill=(8, 12, 20))
        dr.text((x + 8, y + 5), labels[i], fill=(255, 235, 120), font=KFONT)
    sheet = sheet.resize((int(w * cols * scale), int(h * rows * scale)))
    sheet.save(out_path)
    return out_path


try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        pg.wait_for_timeout(300)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)

        # ---------- A. 6코너 분류 ----------
        A = pg.evaluate("""() => { const S = window.__SR, f = S.footwork().cornerOf;
          return [f(-1.5,-1.0).key, f(1.5,-1.0).key, f(-1.6,-3.2).key, f(1.6,-3.2).key, f(-1.5,-5.5).key, f(1.5,-5.5).key,
                  f(0.2,-1.0).key, f(0.2,-3.2).key, f(0.2,-5.5).key].concat([f(-1.5,-1.0).zone, f(1.5,-5.5).zone, f(-1.6,-3.2).zone]); }""")
        okA = A[:9] == ['frontFH', 'frontBH', 'midFH', 'midBH', 'rearFH', 'rearBH', 'frontC', 'midC', 'rearC'] and A[9:] == ['front', 'rear', 'mid']
        check('A 단식 6코너 분류 — 전위 FH/BH · 중위 FH/BH · 후위 FH/BH (+센터 3종) = %s' % ', '.join(A[:6]), okA, A)

        # ---------- B. 방향성 스플릿 스텝 ----------
        B = pg.evaluate("""() => { const S = window.__SR, b = S.body(), out = {};
          for (const [k, dx] of [['fh', -1], ['bh', 1]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 40);
            b.hipsX = 0; b.hips.position.x = 0; b.splitCool = 0; b.splitStep(1, dx, 0);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 12);
            out[k] = { split: r.split, splitLean: r.splitLean, hipsX: r.hipsX, torsoZ: r.torsoZ, dir: r.splitDir };
          }
          // 방향 없음(기존 동작)과 비교
          S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 40);
          b.hipsX = 0; b.hips.position.x = 0; b.splitCool = 0; b.splitStep(1);
          const r0 = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 12);
          out.plain = { splitLean: r0.splitLean, hipsX: r0.hipsX, torsoZ: r0.torsoZ, dir: r0.splitDir };
          return out;
        }""")
        fh, bh, pl = B['fh'], B['bh'], B['plain']
        okB = (fh['splitLean'] <= -0.6 and fh['torsoZ'] >= 0.05 and fh['hipsX'] <= -0.05 and fh['dir'] == [-1, 0]
               and bh['splitLean'] >= 0.6 and bh['torsoZ'] <= -0.05 and bh['hipsX'] >= 0.05 and bh['dir'] == [1, 0]
               and abs(pl['splitLean']) < 1e-6 and abs(pl['torsoZ']) <= 0.01)
        check('B 방향성 스플릿 스텝 — 포핸드(월드 -x): lean %.2f·기울임 torsoZ %+.3f·골반 hipsX %+.3f / 백핸드(+x): lean %.2f·torsoZ %+.3f·hipsX %+.3f / 방향 없음 lean %.2f torsoZ %+.3f(기존 유지)'
              % (fh['splitLean'], fh['torsoZ'], fh['hipsX'], bh['splitLean'], bh['torsoZ'], bh['hipsX'], pl['splitLean'], pl['torsoZ']), okB, B)

        # ---------- C. 전위 코너 런지 + 힐→토 롤 ----------
        C = pg.evaluate("""() => { const S = window.__SR, out = {};
          for (const [k, cf] of [['none', 0], ['fh', -1], ['bh', 1]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, lunge: 0, cornerFront: 0 }, 25);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, lunge: 1, cornerFront: cf }, 30);
            out[k] = { ankAzL: r.ankAzL, ankAzR: r.ankAzR, torsoX: r.torsoX, cornerFront: r.cornerFront, hipY: r.hipY, kneeL: r.kneeL };
          }
          // 힐→토 롤: 런지가 차오르는 순간 heelRoll 상승
          S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, lunge: 0 }, 30);
          S.body()._lgPrev = 0;
          let hrPeak = 0; for (let i = 0; i < 8; i++) { const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, lunge: 1, cornerFront: -1 }, 1); if (r.heelRoll > hrPeak) hrPeak = r.heelRoll; }
          out.heelRollPeak = hrPeak;
          return out;
        }""")
        cn, cfh, cbh = C['none'], C['fh'], C['bh']
        okC = (cfh['ankAzL'] <= -0.25 and cbh['ankAzL'] >= 0.08 and abs(cn['ankAzL'] + 0.08) <= 0.02
               and abs(cfh['ankAzR'] - cn['ankAzR']) <= 0.01
               and cfh['torsoX'] <= cn['torsoX'] - 0.05 and cbh['torsoX'] <= cn['torsoX'] - 0.05
               and abs(abs(cfh['cornerFront']) - 1) <= 0.05 and C['heelRollPeak'] > 0.02)
        check('C 전위 코너 런지 — 앞발 발끝: 포핸드 %.2f·백핸드 %+.2f·기준 %.2f rad (셔틀 쪽 ±0.22) · 상체 전경 %.2f→%.2f(안정 -0.10) · 힐→토 롤 피크 %.3f'
              % (cfh['ankAzL'], cbh['ankAzL'], cn['ankAzL'], cn['torsoX'], cfh['torsoX'], C['heelRollPeak']), okC, C)

        # ---------- D. 차이나 점프(양발 도약 → 양발 동시 착지) vs 가위차기 ----------
        D = pg.evaluate("""() => { const S = window.__SR, out = {};
          for (const [k, tf] of [['scissor', 0], ['china', 1]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 3);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, jumpTwoFoot: tf, jump: 0.05, swing: { type: 'jumpSmash', p: 0.80 }, scHold: 0.50 }, 40);
            out[k] = { chinaK: r.chinaK, kneeL: r.kneeL, kneeR: r.kneeR, hipL: r.hipL, hipR: r.hipR, spreadL: r.spreadL, spreadR: r.spreadR, ankAzL: r.ankAzL, ankAzR: r.ankAzR };
          }
          for (const [k, tf] of [['scissor_tuck', 0], ['china_tuck', 1]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 3);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, jumpTwoFoot: tf, jump: 0.55, swing: { type: 'jumpSmash', p: 0.36 }, scHold: 0.20 }, 40);
            out[k] = { kneeL: r.kneeL, kneeR: r.kneeR, hipL: r.hipL, hipR: r.hipR, spreadL: r.spreadL, spreadR: r.spreadR };
          }
          return out;
        }""")
        ch, sc = D['china'], D['scissor']
        ct2, st2 = D['china_tuck'], D['scissor_tuck']
        okD = (ch['chinaK'] >= 0.98 and abs(ch['kneeL'] - ch['kneeR']) <= 0.02 and abs(ch['hipL'] - ch['hipR']) <= 0.02
               and abs(ch['spreadL'] + 0.23) <= 0.02 and abs(ch['spreadR'] - 0.23) <= 0.02
               and abs(ch['ankAzL'] + 0.19) <= 0.02 and abs(ch['ankAzR'] - 0.19) <= 0.02
               and abs(sc['kneeL'] - sc['kneeR']) >= 0.15
               and abs(ct2['kneeL'] - ct2['kneeR']) <= 0.05 and abs(ct2['hipL'] - ct2['hipR']) <= 0.03 and abs(st2['hipL'] - st2['hipR']) >= 1.0)
        check('D 후위 포핸드 차이나 점프 — 착지 양무릎 %.2f/%.2f(대칭 · 가위차기 %.2f/%.2f) · 양무릎 굽힘 흡수 · 벌림 %.2f/%.2f · 양발끝 열기 %.2f/%+.2f(±0.20) · 공중 %.2f/%.2f 대칭'
              % (ch['kneeL'], ch['kneeR'], sc['kneeL'], sc['kneeR'], ch['spreadL'], ch['spreadR'], ch['ankAzL'], ch['ankAzR'], ct2['kneeL'], ct2['kneeR']), okD, D)

        # ---------- E. 라운드 더 헤드(후위 백핸드) — 비라켓발 미니 점프 피벗 + 가위차기 ----------
        E = pg.evaluate("""() => { const S = window.__SR, out = {};
          for (const [k, rh] of [['plain', false], ['rh', true]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 3);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, swing: { type: 'smash', p: 0.16, rh: rh }, scHold: 0.06 }, 30);
            out[k] = { rhK: r.rhK, kneeR: r.kneeR, kneeL: r.kneeL, ankAzR: r.ankAzR, ankAzL: r.ankAzL };
          }
          for (const [k, rh] of [['land_plain', false], ['land_rh', true]]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 3);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, swing: { type: 'smash', p: 0.62, rh: rh }, scHold: 0.55 }, 40);
            out[k] = { rhK: r.rhK, kneeL: r.kneeL, kneeR: r.kneeR, hipL: r.hipL, hipR: r.hipR, spreadL: r.spreadL, spreadR: r.spreadR };
          }
          return out;
        }""")
        ep, er = E['plain'], E['rh']
        elp, elr = E['land_plain'], E['land_rh']
        okE = (er['rhK'] >= 0.99 and er['kneeR'] >= ep['kneeR'] + 0.05 and er['ankAzR'] >= ep['ankAzR'] + 0.08
               and elr['rhK'] >= 0.99 and abs(elr['kneeL'] - elr['kneeR']) >= 0.15 and elr['hipL'] < elr['hipR']
               and abs(elr['spreadL']) <= 0.20)
        check('E 후위 백핸드 라운드 더 헤드 — 로딩 미니 점프 피벗: rhK %.2f · 비라켓 무릎 %.2f→%.2f · 발끝 피벗 %.3f→%.3f rad / 착지 가위차기 교차(무릎 %.2f/%.2f · hipL %.2f < hipR %.2f)'
              % (er['rhK'], ep['kneeR'], er['kneeR'], ep['ankAzR'], er['ankAzR'], elr['kneeL'], elr['kneeR'], elr['hipL'], elr['hipR']), okE, E)

        # ---------- F. 중위 좌우 사이드 런지 — 비라켓팔 수평 카운터밸런스 ----------
        F = pg.evaluate("""() => { const S = window.__SR, b = S.body(), out = {};
          for (const d of [1, -1]) {
            S.poseLab({ sideDef: 1, sideDefDir: d, defend: 1 }, 60);
            const r = S.poseLab({ sideDef: 1, sideDefDir: d, defend: 1 }, 1);
            const sh = r.shoulder[1], hd = r.hand[1], el = r.elbow[1];
            out[d > 0 ? 'fh' : 'bh'] = { hand: hd, elbow: el, shoulder: sh, armR: r.armR, hipY: r.hipY, torsoZ: r.torsoZ,
              reach: +Math.hypot(hd[0] - sh[0], hd[1] - sh[1], hd[2] - sh[2]).toFixed(3),
              horiz: +Math.hypot(hd[0] - sh[0], hd[2] - sh[2]).toFixed(3) };
          }
          return out;
        }""")
        Ffh, Fbh = F['fh'], F['bh']
        okF = (Ffh['hand'][2] <= -0.10 and Ffh['hand'][1] >= 0.88 and Fbh['hand'][2] <= -0.25 and Fbh['hand'][1] >= 0.78
               and Ffh['armR']['ex'] >= -0.15 and Fbh['armR']['ex'] >= -0.15
               and Ffh['reach'] >= 0.46 and Fbh['reach'] >= 0.46
               and abs(abs(Ffh['armR']['sy']) - 1.4) <= 0.1 and abs(abs(Fbh['armR']['sy']) - 1.4) <= 0.1
               and Ffh['hand'][1] >= Ffh['shoulder'][1] - 0.03 and Fbh['hand'][1] >= Fbh['shoulder'][1] - 0.03)
        check('F 사이드 런지 비라켓팔 수평 카운터밸런스 — 포핸드 손(%.2f, %.2f, %.2f)·어깨(%.2f, %.2f) 신전 %.2fm·elfit ex %.2f / 백핸드 손(%.2f, %.2f, %.2f) 신전 %.2fm·ex %.2f (이전: 손 z +0.53 앞·y 0.64 구부림)'
              % (Ffh['hand'][0], Ffh['hand'][1], Ffh['hand'][2], Ffh['shoulder'][0], Ffh['shoulder'][1], Ffh['reach'], Ffh['armR']['ex'],
                 Fbh['hand'][0], Fbh['hand'][1], Fbh['hand'][2], Fbh['reach'], Fbh['armR']['ex']), okF, F)

        # ---------- G. 라이브 6코너 풋워크 ----------
        FRONT_JS = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: o.px, pz: -1.15 });
          G.sh.x = o.px + 0.03; G.sh.y = 1.15; G.sh.z = -1.02; G.sh.vx = 0; G.sh.vy = -0.5; G.sh.vz = 0.0; G.sh.landed = false; G.sh.serveHold = false;
          G.phase = 'rally'; G.lastHit = 'ai'; G.lastShotType = 'drive';
          S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100; S.P.air = false;
          S.tick(1 / 60);
          G.lastShotType = 'drive'; G.lastHit = 'ai';
          b.swing('lift', {});
          S.P.pending = { type: 'lift', quality: 'good', power: 0.7, aim: 0, at: G.now + 0.015, contactY: G.sh.y, jump: 0, air: false, backhand: false, fake: null, tech: null };
          let hitAt = -1, doneAt = -1, recBackMax = 0, recStepN = 0;
          for (let i = 0; i < 200; i++) {
            S.tick(1 / 60);
            const f = S.footwork();
            if (hitAt < 0 && G.lastHit === 'me') hitAt = i;
            if (f.recoverBack) recBackMax = 1;
            if (S.legs().step.kind === 'recover') recStepN++;
            if (doneAt < 0 && f.centerSplitN > 0) doneAt = i;
            if (doneAt >= 0 && i > doneAt + 6) break;
          }
          return { hitAt: hitAt, doneAt: doneAt, fw: S.footwork(), recBackMax: recBackMax, recStepN: recStepN, px: +S.P.x.toFixed(2), pz: +S.P.z.toFixed(2) };
        }"""
        Gfh = pg.evaluate(FRONT_JS, {'px': -1.75})
        Gbh = pg.evaluate(FRONT_JS, {'px': 1.75})
        okG1 = (Gfh['fw']['hitCorner'] == 'frontFH' and Gbh['fw']['hitCorner'] == 'frontBH'
                and Gfh['recBackMax'] == 1 and Gbh['recBackMax'] == 1
                and Gfh['doneAt'] >= 0 and Gbh['doneAt'] >= 0 and Gfh['fw']['centerSplitN'] >= 1 and Gbh['fw']['centerSplitN'] >= 1
                and Gfh['recStepN'] >= 5 and Gbh['recStepN'] >= 5
                and abs(Gfh['px']) <= 0.2 and abs(Gfh['pz'] + 2.6) <= 0.2 and abs(Gbh['px']) <= 0.2 and abs(Gbh['pz'] + 2.6) <= 0.2)
        check('G1 전위 코너 타격 → 역순 백스텝 복귀 → 센터 스플릿 스텝 — 포핸드 hitCorner %s·recoverBack %d·복귀 스텝 %d·복귀 완료 i%d·센터 스플릿 %d·홈(%.2f, %.2f) / 백핸드 %s·%d·%d·i%d·%d·(%.2f, %.2f)'
              % (Gfh['fw']['hitCorner'], Gfh['recBackMax'], Gfh['recStepN'], Gfh['doneAt'], Gfh['fw']['centerSplitN'], Gfh['px'], Gfh['pz'],
                 Gbh['fw']['hitCorner'], Gbh['recBackMax'], Gbh['recStepN'], Gbh['doneAt'], Gbh['fw']['centerSplitN'], Gbh['px'], Gbh['pz']), okG1, {'fh': Gfh, 'bh': Gbh})

        JUMP_JS = """(o) => {
          const S = window.__SR, G = S.G;
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: o.px, pz: o.pz });
          G.sh.x = o.px + 0.05; G.sh.y = 2.5; G.sh.z = o.pz + 0.4; G.sh.vx = 0; G.sh.vy = -0.3; G.sh.vz = 0.0; G.sh.landed = false; G.sh.serveHold = false;
          G.phase = 'rally'; G.lastHit = 'ai'; G.lastShotType = 'clear';
          S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100; S.P.jumpCd = 0; S.P.air = false; S.P.jy = 0;
          S.tick(1 / 60);
          const jr = S.jump();
          let chinaPeak = 0, twoFoot = 0;
          for (let i = 0; i < 20; i++) { S.tick(1 / 60); const f = S.footwork(); chinaPeak = Math.max(chinaPeak, f.chinaK); twoFoot = Math.max(twoFoot, f.jumpTwoFoot); }
          const f = S.footwork();
          return { jumpRet: jr, jumpCorner: f.jumpCorner, twoFoot: twoFoot, chinaPeak: +chinaPeak.toFixed(3) };
        }"""
        GJrear = pg.evaluate(JUMP_JS, {'px': -1.6, 'pz': -5.0})
        GJmid = pg.evaluate(JUMP_JS, {'px': 0.2, 'pz': -3.0})
        okG2 = (GJrear['jumpRet'] is True and GJrear['jumpCorner'] == 'rearFH' and GJrear['twoFoot'] == 1 and GJrear['chinaPeak'] >= 0.95
                and GJmid['jumpCorner'] != 'rearFH' and GJmid['twoFoot'] == 0 and GJmid['chinaPeak'] <= 0.25)
        check('G2 후위 포핸드 코너 점프 → 차이나 점프(양발 착지) — rearFH: jumpCorner %s · jumpTwoFoot %d · chinaK 피크 %.2f / 중앙 점프: corner %s · twoFoot %d · chinaK 피크 %.2f(가위차기 유지)'
              % (GJrear['jumpCorner'], GJrear['twoFoot'], GJrear['chinaPeak'], GJmid['jumpCorner'], GJmid['twoFoot'], GJmid['chinaPeak']), okG2, {'rear': GJrear, 'mid': GJmid})

        RH_JS = """() => {
          const S = window.__SR, G = S.G;
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: 1.7, pz: -5.0 });
          G.sh.x = 1.78; G.sh.y = 2.25; G.sh.z = -4.9; G.sh.vx = 0; G.sh.vy = -0.3; G.sh.vz = 0.0; G.sh.landed = false; G.sh.serveHold = false;
          G.phase = 'rally'; G.lastHit = 'ai'; G.lastShotType = 'clear';
          S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100;
          S.tick(1 / 60);
          G.lastShotType = 'clear'; G.lastHit = 'ai';
          const before = S.footwork().rhK;
          S.gesture('up', 0.8, {});
          S.tick(1 / 60);
          const k1 = S.footwork().rhK;
          for (let i = 0; i < 6; i++) S.tick(1 / 60);
          const k7 = S.footwork().rhK;
          // 후위 포핸드(차이나)에서는 rh 가 꺼져야 함
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: -1.7, pz: -5.0 });
          G.sh.x = -1.78; G.sh.y = 2.25; G.sh.z = -4.9; G.sh.vx = 0; G.sh.vy = -0.3; G.sh.vz = 0.0; G.sh.landed = false; G.sh.serveHold = false;
          G.phase = 'rally'; G.lastHit = 'ai'; G.lastShotType = 'clear'; S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100;
          S.tick(1 / 60); G.lastShotType = 'clear'; G.lastHit = 'ai';
          S.gesture('up', 0.8, {});
          for (let i = 0; i < 7; i++) S.tick(1 / 60);
          const kFH = S.footwork().rhK;
          return { before: before, k1: +k1.toFixed(3), k7: +k7.toFixed(3), kFH: +kFH.toFixed(3), pending: S.P.pending && S.P.pending.type };
        }"""
        GRH = pg.evaluate(RH_JS)
        okG3 = (GRH['before'] == 0 and GRH['k1'] >= 0.25 and GRH['k7'] >= 0.9 and GRH['kFH'] <= 0.05)
        check('G3 후위 백핸드 코너 오버헤드 스윙 → 라운드 더 헤드 rh 켜짐(1f %.2f → 7f %.2f) · 후위 포핸드 스윙은 rh %.2f(차이나 점프와 구분)'
              % (GRH['k1'], GRH['k7'], GRH['kFH']), okG3, GRH)

        # ---------- R. 회귀 — 정면 코앞 런지 0 · 사이드 발동 조건 · AI 커트 비율 ----------
        LU = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          const base = { x: 0.1, y: 2.7, z: 1.6, vx: o.vx, vy: -1.2, vz: -4.4, from: 'ai', shots: 2, px: 0, pz: -3.2 };
          S.setupRally(Object.assign({}, base)); G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai';
          let f = 0; while (!G.sh.landed && f < 360) { S.tick(1 / 60); f++; }
          const landX = +G.sh.x.toFixed(2);
          S.setupRally(Object.assign({}, base)); G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai';
          S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
          let peak = { sd: 0, dir: 0, sdf: 0, df: 0, corner: null };
          for (let i = 0; i < 30; i++) {
            S.tick(1 / 60);
            const sdv = +(b.sideDef || 0).toFixed(3), tv = +(S.P.sideDefPose || 0).toFixed(3);
            if (tv > peak.sdf || sdv > peak.sd) peak = { sd: Math.max(sdv, peak.sd), sdf: Math.max(tv, peak.sdf), dir: S.P.sideDefDirPose | 0, df: +(S.P.defendTarget || 0).toFixed(2), corner: S.footwork().corner };
          }
          return { landX: landX, off: landX, peak: peak };
        }"""
        RC = pg.evaluate(LU, {'vx': -0.1})
        RL = pg.evaluate(LU, {'vx': -3.6})
        RR = pg.evaluate(LU, {'vx': 3.6})
        if abs(RL['landX']) < 1.05:
            RL = pg.evaluate(LU, {'vx': -4.4})
        if abs(RR['landX']) < 1.05:
            RR = pg.evaluate(LU, {'vx': 4.4})
        okR1 = (RC['peak']['sd'] < 0.05 and RC['peak']['sdf'] < 0.05
                and abs(RL['landX']) >= 0.85 and RL['landX'] < 0 and RL['peak']['sd'] >= 0.55 and RL['peak']['dir'] == 1 and RL['peak']['df'] >= 0.4
                and abs(RR['landX']) >= 0.85 and RR['landX'] > 0 and RR['peak']['sd'] >= 0.55 and RR['peak']['dir'] == -1 and RR['peak']['df'] >= 0.4)
        check('R1 회귀 — 정면 코앞 스매시 수비 런지 0 (land x %.2f · sideDef %.3f · defend %.2f) · 왼쪽 끝 포핸드 런지 %.2f dir %d · 오른쪽 끝 백핸드 런지 %.2f dir %d'
              % (RC['landX'], RC['peak']['sd'], RC['peak']['df'], RL['peak']['sdf'], RL['peak']['dir'], RR['peak']['sdf'], RR['peak']['dir']), okR1, {'c': RC, 'l': RL, 'r': RR})

        DR = pg.evaluate("""() => {
          const S = window.__SR, opp = S.opp();
          const res = {}; let seed = 424242; const orig = Math.random;
          Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
          const reads = { rookie: 0.12, mid: 0.42, pro: 0.72, elite: 0.90 }; const N = 600;
          try {
            for (const rk of Object.keys(reads)) {
              res[rk] = {}; opp.setStyle('attacker'); opp.readK = reads[rk];
              for (const inc of ['smash', 'clear']) {
                const tally = {};
                for (let i = 0; i < N; i++) {
                  opp.clearStreak = 0;
                  const yy = inc === 'smash' ? (0.55 + (i % 9) * 0.12) : (1.2 + (i % 9) * 0.3);
                  const sh = { x: -2.2 + (i % 13) * 0.36, y: yy, z: 3.2 + (i % 7) * 0.42, vx: 0, vy: -1, vz: -0.4 };
                  const k = opp.pickSwingKind(sh, { shotKind: inc, flame: false });
                  tally[k] = (tally[k] || 0) + 1;
                }
                const pct = {}; Object.keys(tally).sort().forEach((k) => { pct[k] = +(tally[k] * 100 / N).toFixed(1); });
                res[rk][inc === 'smash' ? 'def' : 'normal'] = pct;
              }
            }
          } finally { Math.random = orig; }
          return res;
        }""")
        cutR = {k: DR[k]['def'].get('cut', 0) for k in DR}
        okR2 = (cutR['rookie'] >= 18 and cutR['mid'] >= 35 and cutR['pro'] >= 50 and cutR['elite'] >= 60)
        check('R2 회귀 — AI 스매시 수비 커트 비율 유지: 초보 %.1f%% · 중수 %.1f%% · 고수 %.1f%% · 선수 %.1f%%' % (cutR['rookie'], cutR['mid'], cutR['pro'], cutR['elite']), okR2, DR)

        # ---------- H. 다크 아레나 LED ----------
        pg.evaluate(SETUP)
        H = pg.evaluate("""() => {
          const S = window.__SR;
          S.courtSkin('dark'); S.ui.refreshSkin();
          S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          for (let i = 0; i < 12; i++) S.tick(1 / 60);
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result').forEach(e => { if (e) e.style.display = 'none'; });
          S.render();
          return { look: S.arena.skinLook(), cam: S.arena.cam(), skin: S.courtSkin().skin };
        }""")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { window.__SR.render(); }")
        p_led = shot(pg, 'v12927-dark-arena-led-390.png')
        led = (H.get('look') or {}).get('led') or {}
        fit = led.get('fit') or {}
        fbk, fsd = fit.get('back') or {}, fit.get('side') or {}
        im = Image.open(p_led).convert('RGB')
        iw, ih = im.size
        pxl = im.load()
        rows = []
        for y in range(555, 640):
            xs = [x for x in range(iw) if pxl[x, y][0] > 170 and pxl[x, y][1] > 170 and pxl[x, y][2] > 200]
            if len(xs) > 25:
                rows.append((y, min(xs), max(xs)))
        if rows:
            xmin = min(r[1] for r in rows); xmax = max(r[2] for r in rows)
            lm = xmin; rm = iw - 1 - xmax
            y0 = rows[0][0]; y1 = rows[-1][0]
        else:
            lm = rm = -1; xmin = xmax = -1; y0 = y1 = -1
        okH = (H['skin'] == 'dark' and led.get('text') == 'COURT SMASH OPEN · SEOUL'
               and fbk.get('px') == 46 and fbk.get('w', 1e9) <= fbk.get('maxW', 0) and fsd.get('px') == 46 and fit.get('frac') == 0.68
               and iw == 585 and rows and lm >= 25 and rm >= 25 and (y1 - y0) >= 8)
        check('H 다크 아레나 LED — 폰트 %dpx(기본 52→46) · 글자 폭 %.1f/%.1fpx(68%%) · 390 캡처(%dx%d) 글자 여백 좌 %dpx·우 %dpx(≥25) · 줄 높이 y%d~%d · 캡처 v12927-dark-arena-led-390.png'
              % (fbk.get('px', -1), fbk.get('w', -1), fbk.get('maxW', -1), iw, ih, lm, rm, y0, y1), okH, {'led': led, 'rows': len(rows), 'xmin': xmin, 'xmax': xmax})

        # ---------- I. 스트립 캡처 2장 (6코너 스트립 · 사이드 런지 전/후) ----------
        # ---------- Y. 유키(3번 보스) 밸런스 계단 검증 (아영 < 유키 < 세아 < 선우) ----------
        YD = pg.evaluate("() => window.__SR.boss.diffs().map((b) => ({ slot: b.slot, who: b.who, final: b.final, d: b.diff }))")
        bySlot = {int(d0['slot']): d0 for d0 in YD}
        yk = bySlot[2]['d']
        wantY = {'aiSpeed': 5.05, 'aiAccel': 16.5, 'reaction': 0.17, 'read': 0.68, 'aimErr': 0.42, 'aiErrMul': 0.85, 'missBase': 0.032, 'shuttle': 1.00, 'staminaDrain': 0.82, 'smashChance': 0.42}
        okYv = all(abs(float(yk.get(k, -1)) - v) <= 1e-6 for k, v in wantY.items())
        largerHarder = ['aiSpeed', 'aiAccel', 'read']
        smallerHarder = ['reaction', 'aimErr', 'aiErrMul', 'missBase', 'staminaDrain']
        ladder = []
        gv = lambda i, k: float(bySlot[i]['d'].get(k, 0))
        for k in largerHarder:
            # 클수록 어려움: 아영 <= 유키 <= 세아 <= 선우
            ladder.append((k, gv(1, k) <= gv(2, k) <= gv(3, k) <= gv(4, k)))
        for k in smallerHarder:
            # 작을수록 어려움: 아영 >= 유키 >= 세아 >= 선우
            ladder.append((k, gv(1, k) >= gv(2, k) >= gv(3, k) >= gv(4, k)))
        # shuttle: 낮을수록 느린 공(쉬움) → 아영<=유키<=세아<=선우 · smashChance: 파워 히터 정체성상 유키가 세아·선우보다 높음
        ladder.append(('shuttle', gv(1, 'shuttle') <= gv(2, 'shuttle') <= gv(3, 'shuttle') <= gv(4, 'shuttle')))
        ladder.append(('smashChance_id', gv(2, 'smashChance') >= gv(3, 'smashChance') and gv(2, 'smashChance') >= gv(4, 'smashChance')))
        # 5번 선우 = 구 유키급 핵심 스펙 이식 + 선우 정체성(올라운더: netAttack/smashChance/dropChance) 유지
        lg = bySlot[4]['d']
        wantL = {'reaction': 0.09, 'aiSpeed': 5.60, 'aiAccel': 21.0, 'read': 0.90, 'aimErr': 0.24, 'aiErrMul': 0.62, 'missBase': 0.015, 'shuttle': 1.06, 'staminaDrain': 0.66, 'recov': 1}
        keepL = {'netAttack': 0.58, 'smashChance': 0.38, 'dropChance': 0.28, 'staminaMax': 130}
        okLv = all(abs(float(lg.get(k, -9)) - v) <= 1e-6 for k, v in wantL.items()) and all(abs(float(lg.get(k, -9)) - v) <= 1e-6 for k, v in keepL.items())
        ladder.append(('legend_exact', okLv))
        ytbl = ' | '.join('%s: 아영 %.2f < 선우(3번) %.2f < 세아 %.2f < 유키(5번) %.2f' % (k, gv(1, k), gv(2, k), gv(3, k), gv(4, k)) for k in ['aiSpeed', 'aiAccel', 'read', 'reaction', 'aimErr', 'aiErrMul', 'missBase', 'staminaDrain'])
        shv = [gv(i, 'shuttle') for i in (1, 2, 3, 4)]
        smv = [gv(i, 'smashChance') for i in (1, 2, 3, 4)]
        # v1.29.27 — 이름 교환(외형·슬롯 그대로): 3번＝선우/boss_yuki · 5번＝유키/boss_seonwoo
        NAMES = pg.evaluate("() => window.__SR.boss.defs().map((b) => ({ slot: b.slot, who: b.who, whoEn: b.whoEn, vrm: b.vrm, photo: b.photo, name: b.name }))")
        nm = {int(x['slot']): x for x in NAMES}
        okNames = (nm[2]['who'] == '선우' and nm[2]['whoEn'] == 'Seonwoo' and nm[2]['vrm'] == 'boss_yuki' and nm[2]['photo'] == './assets/boss_yuki.webp' and nm[2]['name'] == '스매시 헌터'
                   and nm[4]['who'] == '유키' and nm[4]['whoEn'] == 'Yuki' and nm[4]['vrm'] == 'boss_seonwoo' and nm[4]['photo'] == './assets/boss_seonwoo.webp' and nm[4]['name'] == '전설 챔피언'
                   and [nm[i]['who'] for i in (0, 1, 2, 3, 4)] == ['예린', '아영', '선우', '세아', '유키'])
        ladder.append(('names_swap', okNames))
        okY = okYv and all(v for _, v in ladder)
        check('Y 보스 밸런스 계단 1 예린 < 2 아영 < 3 선우(완화) < 4 세아 < 5 유키(=구 3번 흉악 스펙 이식 최종): %s | shuttle 아영→유키(5번) %.3f/%.3f/%.3f/%.3f · smashChance(파워히터 정체성) %.2f/%.2f/%.2f/%.2f · 5번 유지 항목(netAttack %.2f·smashChance %.2f·dropChance %.2f) %s · 이름 교환(3번 선우/boss_yuki · 5번 유키/boss_seonwoo) %s' % (ytbl, shv[0], shv[1], shv[2], shv[3], smv[0], smv[1], smv[2], smv[3], gv(4, 'netAttack'), gv(4, 'smashChance'), gv(4, 'dropChance'), 'OK' if okLv else 'X', 'OK' if okNames else 'X'), okY, {'bad': [k for k, v in ladder if not v], 'yk': {k: yk.get(k) for k in wantY}, 'lg': {k: lg.get(k) for k in list(wantL) + list(keepL)}, 'names': NAMES})

        # ---------- T. 튜토리얼 피더 공 구역(후위 vs 전위) + 5/5 스매시 실제 스와이프 ----------
        TUT_TRAJ = """(idx) => { const S = window.__SR, G = S.G, P = S.P;
          S.tutorialStart('test'); S.tutorialStep(idx);
          let st = S.tutorialState(); const base = st.launches; let g = 0;
          while (st.launches <= base && g < 500) { S.tick(1 / 60); st = S.tutorialState(); g++; }
          const gd = S.tutorialState().guide; let feas = 0, rN = 0, fN = 0, apex = 0, landZ = null, firstY = 0;
          for (let i = 0; i < 460; i++) { S.tick(1 / 60); const sh = G.sh;
            const o = { x: P.x, y: 1.05, z: P.z + 0.1 }; const hd = Math.hypot(sh.x - o.x, sh.z - o.z), dy = sh.y - o.y;
            const reach = !sh.landed && sh.z <= 0.02 && sh.y >= 0.28 && sh.y <= 3.35 && hd <= 1.35 && dy <= 1.45 && dy >= -1.0;
            if (sh.y > apex) apex = sh.y; landZ = sh.z;
            const zn = S.zone(sh.z);
            if (reach) { feas++; if (zn === 'rear') rN++; if (zn === 'front') fN++; }
            const cur = S.tutorialState();
            if (cur.busy || cur.step !== idx) break;
          }
          return { idx: idx, id: S.tutorialDef()[idx].id, slow: S.tutorialDef()[idx].slow, guideZ: gd.z, pz: S.tutorialState().pz, apex: +apex.toFixed(2), feas: feas, rear: rN, front: fN, zoneGuide: S.zone(gd.z) };
        }"""
        zexp = {1: ('rear', 0, -4.5), 2: ('rear', 0, -4.5), 3: ('front', 1, 0), 4: ('rear', 0, -4.5)}
        T1 = []
        okT1 = True
        for idx in (1, 2, 3, 4):
            r1 = pg.evaluate(TUT_TRAJ, idx)
            T1.append(r1)
            ze = zexp[idx]
            cond = (r1['zoneGuide'] == ze[0])
            if ze[0] == 'rear':
                cond = cond and r1['guideZ'] <= -4.5 and r1['rear'] >= r1['feas'] * 0.95 and r1['rear'] >= 30 and r1['apex'] >= 4.0
            else:
                cond = cond and -2.2 <= r1['guideZ'] <= -1.3 and r1['front'] >= r1['feas'] * 0.95 and r1['front'] >= 20
            okT1 = okT1 and cond
        check('T1 튜토리얼 피더 공 구역 — ' + ' · '.join('%d/%s: %s z목표 %.2f (pz %.2f) apex %.1f m · 타점창 %d프레임(후위 %d·전위 %d)' % (r['idx'] + 1, r['id'], r['zoneGuide'], r['guideZ'], r['pz'], r['apex'], r['feas'], r['rear'], r['front']) for r in T1),
              okT1, T1)

        def tut_enter_smash():
            return pg.evaluate("() => { const S = window.__SR; S.tutorialStart('test'); S.tutorialStep(4); let st = S.tutorialState(); const b = st.launches; let g = 0; while (st.launches <= b && g < 500) { S.tick(1 / 60); st = S.tutorialState(); g++; } return { launches: st.launches, attempts: st.attempts, success: st.success }; }")

        def tut_wait_window(yMax, yMin):
            return pg.evaluate("(o) => { const S = window.__SR, G = S.G, P = S.P; let i = 0; let r = null; while (i < 420) { S.tick(1 / 60); i++; const sh = G.sh; const o2 = { x: P.x, y: 1.05, z: P.z + 0.1 }; const hd = Math.hypot(sh.x - o2.x, sh.z - o2.z), dy = sh.y - o2.y; if (sh.z < 0.2 && sh.vy < 0 && sh.y <= o.yMax && sh.y >= o.yMin && !sh.landed && hd <= 1.35 && dy <= 1.45 && dy >= -1.0) { r = { i: i, x: +sh.x.toFixed(2), y: +sh.y.toFixed(2), z: +sh.z.toFixed(2), zone: S.zone(sh.z), px: +P.x.toFixed(2), pz: +P.z.toFixed(2), hd: +hd.toFixed(2) }; break; } } return r; }", {'yMax': yMax, 'yMin': yMin})

        def tut_after():
            return pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 45; i++) S.tick(1 / 60); const st = S.tutorialState(); return { step: st.step, cleared: st.cleared, success: st.success, attempts: st.attempts, last: st.lastResult, lastShot: S.lastShot(), hint: st.lastHint, sw: st.lastSwing }; }")

        # T2: 2~5단계 실제 포인터 스와이프로 1회 성공 (구역별 올바른 구질)
        t_cases = [
            (1, 'clear', 2.40, 2.00, 0, -260, 45, 5, ['clear']),
            (2, 'drop', 2.40, 2.00, 0, -95, 420, 14, ['drop', 'crossDrop', 'net']),
            (3, 'under', 1.65, 1.15, 0, -260, 45, 5, ['under']),
            (4, 'smash', 2.35, 1.95, 0, 150, 60, 5, ['smash']),
        ]
        T2 = []
        okT2 = True
        for idx, nm, yMx, yMn, dx, dy, ms, steps_, exp in t_cases:
            pg.evaluate("() => { const S = window.__SR; S.tutorialStart('test'); S.tutorialStep(%d); let st = S.tutorialState(); const b = st.launches; let g = 0; while (st.launches <= b && g < 500) { S.tick(1 / 60); st = S.tutorialState(); g++; } return st.launches; }" % idx)
            w0 = tut_wait_window(yMx, yMn)
            swipe(pg, 250, 320, dx, dy, ms, steps_)
            a0 = tut_after()
            good = bool(w0) and a0['last'] is not None and a0['last'].get('ok') is True and a0['last'].get('type') in exp
            T2.append({'id': nm, 'win': w0, 'last': a0['last'], 'shot': (a0['lastShot'] or {}).get('type'), 'cleared': a0['cleared']})
            okT2 = okT2 and good
        check('T2 튜토리얼 2~5단계 실제 터치 스와이프 1회 성공 — ' + ' · '.join('%s: 타점 z%s(%s) → %s(%s)' % (t['id'], (t['win'] or {}).get('z'), (t['win'] or {}).get('zone'), (t['last'] or {}).get('type'), t['shot']) for t in T2), okT2, T2)

        # T3: 5/5 스매시 — 짧은·비스듬한 아래 스와이프 포함 5종 모두 첫 스와이프에 통과
        smash_cases = [
            ('직선 아래', 0, 150, 60, 5),
            ('짧은 아래 55px', 0, 55, 45, 4),
            ('대각 아래 ↘', 110, 130, 60, 5),
            ('대각 아래 ↙ 완만', -90, 70, 60, 5),
            ('아주 짧은 아래 34px', 0, 34, 35, 3),
        ]
        T3 = []
        okT3 = True
        for nm, dx, dy, ms, steps_ in smash_cases:
            e0 = tut_enter_smash()
            w0 = tut_wait_window(2.30, 1.90)
            swipe(pg, 250, 320, dx, dy, ms, steps_)
            a0 = tut_after()
            one = (a0['last'] is not None and a0['last'].get('ok') is True and a0['last'].get('type') == 'smash' and a0['cleared'] == 5)
            T3.append({'nm': nm, 'win': w0, 'last': a0['last'], 'cleared': a0['cleared'], 'sw': a0['sw']})
            okT3 = okT3 and one
        check('T3 튜토리얼 5/5 스매시 한 번에 100%% — ' + ' · '.join('%s: 타점(%.2f, %.2f) → %s (power %.2f)' % (t['nm'], (t['win'] or {}).get('y', 0), (t['win'] or {}).get('z', 0), (t['last'] or {}).get('type'), float((t['sw'] or {}).get('power', 0))) for t in T3), okT3, T3)

        # ---------- K. 상자 개봉: 10% 러키 보너스 파츠 + 오른쪽 위 남은 보상 배지 ----------
        pg.evaluate(SETUP)
        pg.wait_for_timeout(120)
        Kstat = pg.evaluate("""() => { const S = window.__SR; let hit = 0; const gr = {}; const N = 300;
          for (let i = 0; i < N; i++) { S.chests.grant('wood'); const ix = S.save.chests.slots.findIndex((x) => x); S.chests.unlock(ix); S.chests.finish(ix); const r = S.chests.open(ix, false, {}); if (r && r.ok && r.bonusPart) { hit++; gr[r.bonusPart.gradeKey] = (gr[r.bonusPart.gradeKey] || 0) + 1; } }
          return { N: N, hit: hit, pct: +(hit * 100 / N).toFixed(1), grades: gr }; }""")
        okK1 = 15 <= Kstat['hit'] <= 45
        check('K1 러키 보너스 파츠 10%% 확률 (우드 상자 %d회 → %d회 = %.1f%% · 등급 분포 %s)' % (Kstat['N'], Kstat['hit'], Kstat['pct'], Kstat['grades']), okK1, Kstat)

        pg.evaluate(SETUP)
        pg.wait_for_timeout(100)
        K0 = pg.evaluate("""() => { const S = window.__SR; S.chests.grant('epic'); const ix = S.save.chests.slots.findIndex((x) => x); S.chests.unlock(ix); S.chests.finish(ix);
          const r = S.chests.open(ix, false, { forceBonus: true }); S.ui.showChestReward(r); const cs = S.ui.chestState();
          return { bp: r.bonusPart ? { grade: r.bonusPart.gradeName, name: r.bonusPart.pieceName, dup: r.bonusPart.dup } : null, bonusCards: cs.bonusCards, cardsTotal: cs.cardsTotal, remLeft: cs.remLeft, remText: cs.remText, remClass: cs.remClass, luckyClass: cs.luckyClass }; }""")
        okK2a = bool(K0['bp']) and K0['bonusCards'] == 1 and K0['cardsTotal'] >= 2 and K0['remText'] == str(K0['cardsTotal']) and K0['remLeft'] == K0['cardsTotal']
        chest_shot = os.path.join(OUT, 'v12927-chest-rem-390.png')
        Kseq = []
        shot_taken = False
        for it in range(46):
            pg.wait_for_timeout(330)
            stp = pg.evaluate("() => { const ui = window.__SR.ui; let s = ui.chestState(); if (!s.summaryVisible) { ui.chestTap(); s = ui.chestState(); } return { stage: s.stage, cardIdx: s.cardIdx, remLeft: s.remLeft, remText: s.remText, remClass: s.remClass, luckyShown: s.luckyShown, summary: s.summaryVisible, remLog: s.remLog, cardsTotal: s.cardsTotal }; }")
            Kseq.append(stp)
            if stp['remLeft'] == 2 and stp['cardIdx'] >= 1 and not shot_taken:
                pg.wait_for_timeout(120)
                pg.screenshot(path=chest_shot)
                shot_taken = True
            if stp['summary']:
                break
        pg.wait_for_timeout(1000)
        Kfin = pg.evaluate("() => { const cs = window.__SR.ui.chestState(); return { remClass: cs.remClass, remText: cs.remText, luckyShown: cs.luckyShown, remLog: cs.remLog, cardsTotal: cs.cardsTotal }; }")
        logs = Kfin['remLog']
        exp_log = list(range(Kfin['cardsTotal'] - 1, -1, -1))
        saw_bump = any('bump' in (x['remClass'] or '') for x in Kseq)
        okK2 = (okK2a and logs == exp_log and saw_bump and Kfin['luckyShown'] == 1 and 'hidden' in (Kfin['remClass'] or '') and 'zero' in (Kfin['remClass'] or '') and shot_taken and os.path.exists(chest_shot))
        check('K2 상자 개봉 남은 보상 배지 #co-rem-badge — 보너스 포함 총 %d장(러키 보너스 카드 1장: %s) · 탭마다 %s 톡!바운스 · 0에서 부드럽게 사라짐(%s) · 럭키 배지 %d회 · 캡처 v12927-chest-rem-390.png' % (K0['cardsTotal'], (K0['bp'] or {}).get('name'), '→'.join(str(x) for x in logs), Kfin['remClass'], Kfin['luckyShown']), okK2, {'K0': K0, 'fin': Kfin, 'bump': saw_bump, 'shot': shot_taken})

        pg.evaluate(SETUP)
        pg.wait_for_timeout(80)
        Knb = pg.evaluate("""() => { const S = window.__SR; S.chests.grant('wood'); const ix = S.save.chests.slots.findIndex((x) => x); S.chests.unlock(ix); S.chests.finish(ix);
          const r = S.chests.open(ix, false, { rng: () => 0.99 }); S.ui.showChestReward(r); const cs = S.ui.chestState(); const o = { bp: !!r.bonusPart, bonusCards: cs.bonusCards, cardsTotal: cs.cardsTotal, remText: cs.remText }; S.ui.closeChestReward(true); return o; }""")
        check('K3 보너스 0%%일 때는 보너스 카드 0·배지가 실제 장수만 표기 (cardsTotal %d · rem %s)' % (Knb['cardsTotal'], Knb['remText']), (not Knb['bp']) and Knb['bonusCards'] == 0 and Knb['remText'] == str(Knb['cardsTotal']), Knb)

        # ---------- K4. 프리미엄 박스 소진 대체 골드 상향 + 안내 한 줄 ----------
        K4 = pg.evaluate("""() => { const S = window.__SR; const types = S.chests.types(); const ex = {}; types.forEach((t) => { if (t.premium) ex[t.id] = t.exhausted ? t.exhausted.gold : null; });
          const cards = S.ui._chestRewardCards({ coins: 10000, bonusCoin: 0, premium: true, premiumExhausted: true, skinKind: 'premium-exhausted', exhausted: true });
          return { ex: ex, cards: cards.map((c) => ({ kind: c.kind, main: c.main, sub: c.sub })) }; }""")
        okK4 = (K4['ex'].get('challenger') == 10000 and K4['ex'].get('probox') == 20000 and K4['ex'].get('grandmaster') == 40000 and any('전 스킨 보유 · 대체 골드 지급' in (c.get('sub') or '') for c in K4['cards']))
        check('K4 프리미엄 박스 소진 대체 골드 — 챌린저 %s · 프로 %s · 그랜드마스터 %s G · 소진 팝업 카드 문구 "%s"' % (K4['ex'].get('challenger'), K4['ex'].get('probox'), K4['ex'].get('grandmaster'), next((c['sub'] for c in K4['cards'] if '대체 골드' in (c.get('sub') or '')), '')), okK4, K4)

        # ---------- M. 보스 재도전 (이미 격파한 보스 · 첫 클리어 보상 중복 0) ----------
        pg.evaluate(SETUP)
        pg.evaluate("""() => { const S = window.__SR, save = S.save; save.boss.cleared = { '0': true, '1': true, '2': true, '3': true, '4': true };
          save.trophy = 4900; save.unlockedLeague = 4; save.keys = 10; save.coins = 5000; save.boss.titles = []; save.chests.slots = [null, null, null, null]; S.ui.refreshMenu(); S.openChallengeSheet(); S.step(0.05); return true; }""")
        M0 = pg.evaluate(r"""() => { const rows = [...document.querySelectorAll('#ch-boss-box .ch-boss-row')];
          const info = rows.map((r) => ({ slot: r.dataset.bossSlot, btn: !!r.querySelector('.ch-btn.rematch'), txt: r.innerText.replace(/\s+/g, ' '), who: r.dataset.bossWho }));
          const b2 = document.querySelector('#ch-boss-box .ch-boss-row[data-boss-slot="2"] .ch-btn.rematch'); if (b2) b2.click();
          const S = window.__SR; const rv = S.G.rival || null;
          return { rows: info, clicked: !!b2, rematch: rv ? !!rv.bossRematch : null, id: rv ? rv.id : '', slot: rv ? rv.bossSlot : -1, phase: S.G.phase, sheetOpen: S.challengeSheetOpen(), want: S.boss.diffs().length }; }""")
        okM1 = (len(M0['rows']) == 5 and all(r['btn'] for r in M0['rows']) and all('재도전 · 첫 클리어 보상 수령 완료' in r['txt'] for r in M0['rows']) and M0['clicked'] and M0['rematch'] is True and M0['id'] == 'boss-boss_smasher' and M0['slot'] == 2 and M0['sheetOpen'] is False)
        check('M1 도전 시트 — 격파한 보스 5인 모두 [🔁 재도전] 버튼 + "재도전 · 첫 클리어 보상 수령 완료" 표기 · 유키 재도전 클릭 → rival %s · bossRematch %s' % (M0['id'], M0['rematch']), okM1, M0)

        M2 = pg.evaluate("""() => { const S = window.__SR, G = S.G, save = S.save; const b0 = { keys: save.keys, coins: save.coins, titles: (save.boss.titles || []).length, league: save.unlockedLeague, trophy: save.trophy, cleared: JSON.stringify(save.boss.cleared), pieces: (save.skins.pieces || []).length };
          G.match.winner = 'me'; S.end(); for (let i = 0; i < 20; i++) S.tick(1 / 60);
          const b1 = { keys: save.keys, coins: save.coins, titles: (save.boss.titles || []).length, league: save.unlockedLeague, trophy: save.trophy, cleared: JSON.stringify(save.boss.cleared), pieces: (save.skins.pieces || []).length, slots: save.chests.slots.filter((x) => x).length, phase: S.G.phase };
          return { b0: b0, b1: b1, ended: !!G.match.ended }; }""")
        d0 = M2['b0']; d1 = M2['b1']
        okM2 = (d1['keys'] == d0['keys'] and d1['titles'] == d0['titles'] and d1['league'] == d0['league'] and d1['cleared'] == d0['cleared'] and d1['trophy'] > d0['trophy'] and d1['coins'] - d0['coins'] >= 80 and d1['slots'] <= 1)
        check('M2 재도전 승리 — 첫 클리어 보상 중복 0: 🔑 %d→%d · 칭호 %d→%d · 승급(리그) %d→%d · 격파기록 동일 · 일반 1판 수준만 (🪙 +%d · 트로피 +%d · 일반 상자 %d칸)' % (d0['keys'], d1['keys'], d0['titles'], d1['titles'], d0['league'], d1['league'], d1['coins'] - d0['coins'], d1['trophy'] - d0['trophy'], d1['slots']), okM2, M2)

        M3 = pg.evaluate("""() => { const S = window.__SR, save = S.save; save.boss.cleared = {}; S.ui.refreshMenu(); return { started: S.startBossRematch(0) }; }""")
        check('M3 미격파 보스는 재도전 불가 (startBossRematch(0) → %s)' % M3['started'], M3['started'] is False, M3)

        ctx.close()

        # ---------- L. 튜토리얼 진입 랙: 신규 방문자 유휴 프리로드 → 진입 3초 프레임 시간 실측 ----------
        lag_ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1.5)
        lag_ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        lag_pg = lag_ctx.new_page()
        errs_l = []
        lag_pg.on('console', lambda mm: errs_l.append('console: ' + mm.text) if mm.type == 'error' else None)
        lag_pg.on('pageerror', lambda e: errs_l.append('pageerror: ' + str(e)))
        lag_pg.goto(BASE + '&tutPre=1', wait_until='load', timeout=60000)
        lag_pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=90000)
        try:
            lag_pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=20000)
        except Exception:
            pass
        try:
            lag_pg.wait_for_function("() => { const a = window.__SR_TUTPRE || []; return a.some((x) => x.ev === 'ready' || x.ev === 'error'); }", timeout=15000)
        except Exception:
            pass
        errs_all2 = errs_l
        lag_pg.evaluate("() => { window.__SR.adaptive.pause(); }")
        L0 = lag_pg.evaluate("() => ({ pre: (window.__SR_TUTPRE || []).slice(), perf: Object.assign({}, window.__SR_PERF || {}), tutDone: !!(window.__SR.save.flags && window.__SR.save.flags.tutorialDone) })")
        lag_pg.evaluate("() => { window.__FT = []; window.__LT = []; let last = performance.now(); const t0 = last; window.__FTREC = true; const loop = (t) => { if (!window.__FTREC) return; window.__FT.push(t - last); last = t; if (t - t0 < 4200) requestAnimationFrame(loop); }; requestAnimationFrame(loop); return true; }")
        lag_pg.evaluate("() => { try { const po = new PerformanceObserver((list) => { const es = list.getEntries(); for (let i = 0; i < es.length; i++) window.__LT.push(es[i].duration); }); po.observe({ entryTypes: ['longtask'] }); } catch (e) {} return true; }")
        lag_pg.evaluate("() => { window.__SR.tutorialStart('test'); }")
        lag_pg.wait_for_timeout(3000)
        L1 = lag_pg.evaluate("() => { window.__FTREC = false; const ft = window.__FT.slice(1).map((x) => Math.round(x * 10) / 10); const s2 = ft.slice().sort((a, b) => a - b); const v = window.__SR.vrmState().rival; return { frames: ft.length, max: Math.max.apply(null, ft.concat([0])), p95: s2[Math.floor(s2.length * 0.95)] || 0, longtask: window.__LT.map((x) => Math.round(x)), reused: (window.__SR_PERF || {}).tutPreloadReused || 0, rivalWarm: v && v.warm ? v.warm.mode : null, rivalStatus: v ? v.status : null, phase: window.__SR.G.phase, step: window.__SR.tutorialState().step }; }")
        lag_ctx.close()
        okL = (any(e.get('ev') == 'ready' for e in L0['pre']) and L1['reused'] == 1 and L1['rivalWarm'] == 'preloaded' and L1['rivalStatus'] == 'ready' and L1['max'] <= 50 and all(x <= 60 for x in L1['longtask']))
        check('L 튜토리얼 진입 랙 — 신규 방문자 유휴 프리로드(세아 boss_seah) %s → 진입 3초 rAF 최대 프레임 %.1fms(이전 50ms) · longtask %s(이전 [96, 57]ms) · rival warm %s(재사용 %d) · status %s' % ('ready' if any(e.get('ev') == 'ready' for e in L0['pre']) else 'none', L1['max'], L1['longtask'], L1['rivalWarm'], L1['reused'], L1['rivalStatus']), okL, {'pre': L0['pre'], 'L1': L1})
        ctx2, pg2 = mk(br, 520, 500, None, dsf=1.0)
        pg2.evaluate(SETUP)
        pg2.evaluate(INIT_JS := """() => { const S = window.__SR;
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; });
          S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -2.0;
          for (let i = 0; i < 6; i++) S.tick(1 / 60);
          return true; }""")
        PANELS = [
            ('1 전위 FH 런지', "() => { const S=window.__SR, b=S.body(); S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34,lunge:0,cornerFront:0,front:0},25); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34,lunge:1,cornerFront:-1,front:0.55},45); S.camAt(-4.3,1.35,-2.0,0,1.05,-1.82,44); }"),
            ('2 전위 BH 런지', "() => { const S=window.__SR, b=S.body(); S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34,lunge:0,cornerFront:0,front:0},25); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34,lunge:1,cornerFront:1,front:0.55},45); S.camAt(-4.3,1.35,-2.0,0,1.05,-1.82,44); }"),
            ('3 중위 FH 사이드', "() => { const S=window.__SR; S.poseLab({sideDef:1,sideDefDir:1,defend:1},60); S.camAt(0,1.9,-5.6,0,0.8,-1.7,50); }"),
            ('4 중위 BH 사이드', "() => { const S=window.__SR; S.poseLab({sideDef:1,sideDefDir:-1,defend:1},60); S.camAt(0,1.9,-5.6,0,0.8,-1.7,50); }"),
            ('5 후위 FH 차이나 점프 도약', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30},3); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30,jumpTwoFoot:1,swing:{type:'jumpSmash',p:0.36},scHold:0.20,jump:0.55},40); S.camAt(-4.3,1.6,-2.0,0,1.25,-2.0,44); }"),
            ('6 후위 BH 라운드더헤드 가위차기', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30},3); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30,swing:{type:'smash',p:0.60,rh:true},scHold:0.55,jump:0},40); S.camAt(-4.3,1.35,-2.0,0,1.05,-2.0,44); }"),
            ('1 전위 FH 백스텝 복귀', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34},15); S.poseLab({speed:0.5,vx:0.32,vz:-0.38,faceYaw:0,ready:1,crouch:0.34,foot:{kind:'recover',phase:0.55,alt:0,dx:0.6,dz:-0.75,mag:0.6,plant:0,back:1}},6); S.camAt(-4.3,1.4,-2.0,0,1.0,-2.0,44); }"),
            ('2 전위 BH 백스텝 복귀', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.34},15); S.poseLab({speed:0.5,vx:-0.32,vz:-0.38,faceYaw:0,ready:1,crouch:0.34,foot:{kind:'recover',phase:0.55,alt:0,dx:-0.6,dz:-0.75,mag:0.6,plant:0,back:1}},6); S.camAt(-4.3,1.4,-2.0,0,1.0,-2.0,44); }"),
            ('3 중위 FH 카운터밸런스', "() => { const S=window.__SR; S.poseLab({sideDef:1,sideDefDir:1,defend:1},60); S.camAt(2.2,1.7,-5.0,0,0.7,-1.7,50); }"),
            ('4 중위 BH 카운터밸런스', "() => { const S=window.__SR; S.poseLab({sideDef:1,sideDefDir:-1,defend:1},60); S.camAt(-2.2,1.7,-5.0,0,0.7,-1.7,50); }"),
            ('5 차이나 점프 양발 착지', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30},3); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30,jumpTwoFoot:1,swing:{type:'jumpSmash',p:0.80},scHold:0.50,jump:0.05},40); S.camAt(-4.3,1.35,-2.0,0,1.05,-2.0,44); }"),
            ('6 RH 미니 점프 피벗', "() => { const S=window.__SR; S.poseLab({noSwing:true,speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30},3); S.poseLab({speed:0,vx:0,vz:0,faceYaw:0,ready:1,crouch:0.30,swing:{type:'smash',p:0.16,rh:true},scHold:0.06,jump:0},30); S.camAt(-4.3,1.35,-2.0,0,1.05,-2.0,44); }"),
        ]
        pf, pl_lab = [], []
        for i, (lab, js) in enumerate(PANELS):
            pg2.evaluate(js)
            fp = os.path.join(SCR, 'fw-%02d.png' % i)
            pg2.screenshot(path=fp)
            pf.append(fp); pl_lab.append(lab)
        strip_sheet(pf, pl_lab, os.path.join(OUT, 'v12927-footwork-6corner-strip.png'), cols=6, scale=0.45)
        ctx2.close()

        # 사이드 런지 비라켓팔 전/후 (390)
        errs2 = []
        ctx3, pg3 = mk(br, 390, 844, errs2)
        pg3.evaluate(SETUP)
        LU2 = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.courtSkin('dark'); S.ui.refreshSkin(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          const base = { x: 0.1, y: 2.7, z: 1.6, vx: o.vx, vy: -1.2, vz: -4.4, from: 'ai', shots: 2, px: 0, pz: -3.2 };
          S.setupRally(Object.assign({}, base)); G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai';
          S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
          let peak = { sd: 0, sdf: 0 };
          for (let i = 0; i < 30; i++) { S.tick(1 / 60); const sdv = +(b.sideDef || 0).toFixed(3), tv = +(S.P.sideDefPose || 0).toFixed(3); if (tv > peak.sdf || sdv > peak.sd) peak = { sd: Math.max(sdv, peak.sd), sdf: Math.max(tv, peak.sdf) }; }
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; });
          S.render();
          return peak;
        }"""
        pl_ = pg3.evaluate(LU2, {'vx': -3.4})
        if pl_['sdf'] < 0.75:
            pl_ = pg3.evaluate(LU2, {'vx': -4.2})
        fh_after = shot(pg3, '_tmp12927_arms_fh.png')
        pr_ = pg3.evaluate(LU2, {'vx': 3.4})
        if pr_['sdf'] < 0.75:
            pr_ = pg3.evaluate(LU2, {'vx': 4.2})
        bh_after = shot(pg3, '_tmp12927_arms_bh.png')
        ctx3.close()

        before_fh = os.path.join(OUT, 'v12926-side-lunge-fh-390.png')
        before_bh = os.path.join(OUT, 'v12926-side-lunge-bh-390.png')
        crops = []
        labels2 = []
        for path, lab in [(before_fh, 'v1.29.26 이전 · 포핸드'), (fh_after, 'v1.29.27 이후 · 포핸드'), (before_bh, 'v1.29.26 이전 · 백핸드'), (bh_after, 'v1.29.27 이후 · 백핸드')]:
            im2 = Image.open(path).convert('RGB')
            W, Hh = im2.size
            sc2 = W / 585.0
            c = im2.crop((0, int(560 * sc2), W, int(1040 * sc2)))
            crops.append(c); labels2.append(lab)
        cw, chh = crops[0].size
        sheet2 = Image.new('RGB', (cw * 2, chh * 2), (10, 14, 22))
        dr2 = ImageDraw.Draw(sheet2)
        for i, (c, lab) in enumerate(zip(crops, labels2)):
            x, y = (i % 2) * cw, (i // 2) * chh
            sheet2.paste(c, (x, y))
            dr2.rectangle([x, y, x + 260, y + 28], fill=(8, 12, 20))
            dr2.text((x + 8, y + 5), lab, fill=(255, 235, 120), font=KFONT)
        sheet2 = sheet2.resize((int(cw * 2 * 0.80), int(chh * 2 * 0.80)))
        sheet2.save(os.path.join(OUT, 'v12927-side-lunge-arms-390.png'))
        for tmpn in ('_tmp12927_arms_fh.png', '_tmp12927_arms_bh.png'):
            try:
                os.remove(os.path.join(OUT, tmpn))
            except Exception:
                pass

        need = ['v12927-footwork-6corner-strip.png', 'v12927-side-lunge-arms-390.png', 'v12927-dark-arena-led-390.png']
        miss = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < 8000]
        check('I 필수 캡처 3장 저장 — ' + ', '.join(need), not miss, miss)

        e_all = ERG(errs + errs2 + errs_all2)
        check('X 콘솔/페이지 오류 0', not e_all, e_all[:6])
        br.close()
except Exception as ex:
    traceback.print_exc()
    check('EXCEPTION', False, str(ex))

print('\n==== v1.29.27 verify: %d/%d PASS (%.1fs) ====' % (len(res) - len(fails), len(res), time.time() - T0), flush=True)
json.dump({'ver': VER, 'res': res, 'fails': fails, 'sec': round(time.time() - T0, 1)}, open(os.path.join(OUT, 'v12927-verify.json'), 'w'), ensure_ascii=False, indent=1, default=str)
sys.exit(1 if fails else 0)
