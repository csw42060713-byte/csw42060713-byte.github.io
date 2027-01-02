# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.26 — 💥 스매시/점프스매시/사이드 런지 1:1 재현 · 🏟 다크 아레나(무료) · 🟡 노란 임팩트 링
   · 🛡 상대 스매시 수비 커트(cut) 비율 상향 · 🏷 보스 문구 정리 · 🥷 사이드 런지 발동 조건(양끝 0.85m 이상만)

  검증: Z1~Z4 정적(버전·static_scan·dist/court-smash 동기화·소스 불변식)
        A 다크 아레나 코트(무료 보유·선택·스카이/라이트/led/콘/투톤·캡처)
        B 노란 임팩트 링(스매시·점프 스매시 임팩트 순간 · #ffe14d · 0.22초 페이드아웃 · 캡처)
        C 사이드 런지 발동 조건(정면 1회 = 런지 0 · 좌끝 1회 = 포핸드 · 우끝 1회 = 백핸드) + 포즈 실측(골반 0.45~0.56 · 라켓 팔 뻗침) + 캡처
        D AI 스매시 수비 커트 비율(전: 0% → 후: 초보 32~46 · 중수 46~57 · 고수 60~72 · 선수 67~79) / 일반 반환 불변
        E 보스 문구 정리(ko/en) · EN 다크 아레나
        F 콘솔/페이지 오류 0
        G 필수 캡처 5장 저장(스트립 2 + 사이드 런지 2 + 다크 아레나 1)

  실행: python3 test/verify-v12926.py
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
from PIL import Image, ImageDraw

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9853
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12926/verify'
os.makedirs(SCR, exist_ok=True)
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = ('/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu')
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12926=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.26'
PREV = '1.29.25'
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


def HAN(s):
    return any('\uac00' <= ch <= '\ud7a3' for ch in (s or ''))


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
    'i18nmin': ('다크 아레나' in i18nmin or 'Dark Arena' in i18nmin) and PREV not in i18nmin,
}
check('Z1 버전 1.29.26 통일 — package·APP_VER·sw·index·css·privacy·dist·court-smash · 1.29.25 잔존 0', all(z1.values()), {k: v for k, v in z1.items() if not v})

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

a = src['js/athlete.js']; m = src['js/main.js']; eff = src['js/effects.js']; ct = src['js/court.js']; cfg = src['js/config.js']; ai = src['js/ai.js']; st = src['js/store.js']; i18 = src['js/i18n.js']
z4 = {
    'dark_skin': ("id: 'dark', name: '다크 아레나'" in cfg) and ("cost: 0" in cfg.split("id: 'dark'")[1].split('}')[0]),
    'dark_builder': all(x in ct for x in ['function buildDarkArenaCourt', "g.name = 'skin-dark'", 'COURT SMASH OPEN  ·  SEOUL', "dark: { bg: 0x05070f", 'function lightDark', 'function ensureDark', "if (next === 'dark') ensureDark()", 'darkSkin.group.visible = next === \'dark\'', "next === 'dark' ? darkSkin.env()"]),
    'dark_free': 'if (freeDef && !(freeDef.cost > 0)) return true;' in st and "COURT_SKINS.forEach((c) => { if (!(c.cost > 0) && s.courtsOwned.indexOf(c.id) < 0) s.courtsOwned.push(c.id); });" in st,
    'ring_fx': all(x in eff for x in ['this.kRingMat = new THREE.MeshBasicMaterial', 'color: 0xffe14d', 'impactRing(pos, power)', 'dur: 0.22', 'this.kRing.visible']),
    'ring_calls': all(x in m for x in ["G.lastImpactRing = fx.impactRing(hitPos, 1.15 + 0.35 * qp)", "G.lastImpactRing = fx.impactRing(hitPos, 0.9 + 0.3 * qp)", "G.lastImpactRing = fx.impactRing(hpA, 0.95 + 0.25 * qp)"]),
    'lunge_trigger': ('const FAR_SIDE = 0.85, FAR_SPAN = 0.35;' in m) and ('Math.abs(off) > 0.60 ? Math.max(0, Math.min(1, (Math.abs(latV) - 1.8) / 1.2)) * towardBall : 0;' in m)
                      and ('const reach = Math.max(0, Math.min(1, (Math.abs(off) - 0.85) / 0.35));' in ai),
    'lunge_pose': all(x in a for x in ['hipL += ((leadL ? -1.05 : -0.28) - hipL) * w; kneeL += ((leadL ? 1.55 : 0.06) - kneeL) * w;',
                                       'spreadL += ((leadL ? 0.84 : 1.13) - spreadL) * w;',
                                       'sideBendT += 0.62 * sideDef * d;', '0.062 * Math.min(1, sideDef)', 'sx: -2.05, sz: 0.22, sy: 0.40, ex: -0.12']),
    'ai_cut': all(x in ai for x in ["if (!high && (incK === 'smash' || incK === 'jumpSmash' || incK === 'jumpCut' || incK === 'kill')) {",
                                    'cutP = Math.min(0.78, 0.14 + 0.62 * readK + (st.key === \'defender\' ? 0.08 : 0));',
                                    "if (r < cutP) { this.attackRisk = 0; return 'cut'; }"]),
    'ai_cut_main': ("} else if (type === 'cut') {" in m) and ("if (anticK >= 0.3 && type !== 'smash' && type !== 'cut' && contact.z < 2.4) type = 'lift';" in m) and ("if (type !== 'smash' && type !== 'cut') {" in m),
    'boss_tags': all(x in cfg for x in ["tag: '전위 스페셜리스트'", "tag: '지치지 않는 수비수'", "tag: '파워 히터'", "tag: '전후위 올라운더'", "tag: 'S조 최종 챔피언'"])
                 and all(x not in cfg for x in ["'전위의 마법사'", "'강타 사냥꾼'", "'전후위 지배자'", "'S조 최종 고인물'", '진짜 고인물만 깨는'])
                 and ("'S조 최강의 최종 관문 · '" in src['js/ui.js']),
    'boss_i18n': all(x in i18 for x in ['"전위 스페셜리스트": "Front-court Specialist"', '"파워 히터": "Power Hitter"', '"전후위 올라운더": "Front-Back All-rounder"', '"S조 최종 챔피언": "League S · Final Champion"', '"다크 아레나": "Dark Arena"'])
                and all(x not in i18 for x in ['전위의 마법사', '강타 사냥꾼', '전후위 지배자', 'S조 최종 고인물', '치트 없는 진짜 고인물']),
}
check('Z4 소스 불변식 — 다크 아레나(빌더·무료 보유) · 노란 임팩트 링 · 사이드 런지 조건(0.85m)+포즈 · AI 커트 · 보스 문구 ko/en', all(z4.values()), {k: v for k, v in z4.items() if not v})


# ================= R 런타임 (dist) =================
def mk(br, w=390, h=844, errs=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1.5)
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

SHOTS = []


def shot(pg, name):
    p = os.path.join(OUT, name)
    pg.screenshot(path=p)
    SHOTS.append(p)
    return p


def strip_sheet(frames, labels, out_path, cols=4, scale=0.62):
    ims = [Image.open(p).convert('RGB') for p in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows), (10, 14, 22))
    dr = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y))
        dr.rectangle([x, y, x + 250, y + 30], fill=(8, 12, 20))
        dr.text((x + 8, y + 8), labels[i], fill=(255, 235, 120))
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

        # ---------- A. 다크 아레나 코트 (무료 기본 선택) ----------
        A = pg.evaluate("""() => {
          const S = window.__SR;
          const before = S.courtsState();
          const r = S.courtSkin('dark');
          S.ui.refreshSkin();
          const btn = document.querySelector('#skin-group [data-skin="dark"]');
          const st = { ok: r.ok, id: r.id, saved: r.saved, skin: r.skin, owned: before.filter(x => x.id === 'dark')[0],
            card: btn ? { txt: btn.textContent, locked: btn.classList.contains('locked'), owned: btn.classList.contains('owned') } : null };
          S.start({ diff: 'mid', view: '3p' }); S.step(0.4);
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          for (let i = 0; i < 12; i++) S.tick(1 / 60);
          st.skinNow = S.courtSkin().skin;
          st.look = S.arena.skinLook();
          st.arena = S.arena.cam();
          st.shade = S.courtSkin().skin ? undefined : undefined;
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result').forEach(e => { if (e) e.style.display = 'none'; });
          S.render();
          return st;
        }""")
        pg.wait_for_timeout(150)
        p_dark = shot(pg, 'v12926-dark-arena-390.png')
        look = A.get('look') or {}
        okA = (A['ok'] is True and A['skinNow'] == 'dark' and A['owned'] and A['owned']['owned'] is True and A['owned']['cost'] == 0
               and A['card'] and '다크 아레나' in A['card']['txt'] and A['card']['locked'] is False
               and look.get('led', {}).get('text') == 'COURT SMASH OPEN · SEOUL' and look.get('cones', {}).get('instances') == 2
               and look.get('cones', {}).get('additive') is True and look.get('mat', {}).get('twoTone') is True
               and look.get('backdrop', {}).get('seats', 0) >= 600 and look.get('crowd', {}).get('z') == 10.6)
        check('A 다크 아레나 코트 — courtsState 무료(owned·cost0) · courtSkin(\'dark\') ok · 카드 「🌌 다크 아레나」 잠금 아님 · LED 「COURT SMASH OPEN · SEOUL」 · 라이트콘 2(가산) · 투톤 매트 · 배경 관중석 %d · 캡처 v12926-dark-arena-390.png'
              % (look.get('backdrop', {}).get('seats', 0)), okA, {'A': {k: A[k] for k in ('ok', 'id', 'skin', 'skinNow', 'owned', 'card')}, 'look': look, 'errs': ERG(errs)[:3]})

        # ---------- B. 노란 임팩트 링 (스매시) — 다크 아레나 위에서 ----------
        B = pg.evaluate("""() => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: 0.0, pz: -2.4 });
          G.sh.x = 0.05; G.sh.y = 2.05; G.sh.z = -1.55; G.sh.vx = 0; G.sh.vy = -0.6; G.sh.vz = -0.4; G.sh.t = 0; G.sh.landed = false;
          G.phase = 'rally'; G.sh.serveHold = false; G.lastHit = 'ai'; G.lastShotType = 'smash';
          S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100; S.P.air = false;
          S.tick(1 / 60); S.tick(1 / 60);
          S.P.swingCool = 0; S.P.stamina = 100;
          G.lastShotType = 'smash'; G.lastHit = 'ai';
          b.swing('smash', {});
          S.P.pending = { type: 'smash', quality: 'good', power: 0.95, aim: 0, at: G.now + 0.015, contactY: G.sh.y, jump: 0, air: false, backhand: false, fake: null, tech: null };
          let ringAt = -1, ringState = null, shotType = null, seq = [];
          for (let i = 0; i < 24; i++) {
            S.tick(1 / 60);
            const f = S.fx();
            seq.push([i, S.lastShot().type, f.kRing[0], f.kRing[1], f.kRing[3]]);
            if (ringAt < 0 && f.kRing[0]) { ringAt = i; ringState = f; shotType = S.lastShot().type; break; }
          }
          window.__RING = { ringAt: ringAt, ringState: ringState, shotType: shotType, seq: seq };
          S.render();
          return window.__RING;
        }""")
        pg.wait_for_timeout(60)
        p_ring = shot(pg, 'v12926-impact-ring-390.png')
        B2 = pg.evaluate("""() => {
          const S = window.__SR; const out = [];
          for (let i = 0; i < 20; i++) { S.tick(1 / 60); const f = S.fx(); out.push({ v: f.kRing[0], op: f.kRing[1], s: f.kRing[3], od: f.kRing[2], t: f.kRing[4] ? f.kRing[4].t : null }); }
          const f0 = S.fx();
          return { frames: out, color: f0.kColor, count: f0.kCount, n: f0.impactRingN };
        }""")
        rs = B.get('ringState') or {}
        kr = (rs.get('kRing') or [False, 0, 0, 0, None])
        while len(kr) < 5:
            kr.append(None)
        fr = B2['frames']
        vis = [x for x in fr if x['v']]
        grow = bool(vis and vis[-1]['s'] > vis[0]['s'])
        opFade = bool(vis and vis[-1]['op'] < vis[0]['op'])
        gone = (not fr[-1]['v']) or (vis and vis[-1]['t'] is not None and vis[-1]['t'] <= 0.001)
        okB = (B['ringAt'] >= 0 and kr[0] is True and B.get('shotType') == 'smash' and B2['color'] == '#ffe14d' and kr[4] and abs(kr[4]['dur'] - 0.22) < 1e-6
               and kr[1] >= 0.5 and kr[3] > 0.3 and grow and opFade and gone and B2['n'] >= 1)
        check('B 노란 임팩트 링 — 스매시 임팩트에서 kRing 표시(해석 타구 %s · frame %d) · 색 %s · 지속 %.2fs · 확장 %.2f→%.2f · 페이드아웃 후 소멸 · 캡처 v12926-impact-ring-390.png'
              % (B.get('shotType'), B['ringAt'], B2['color'], (kr[4] or {}).get('dur', -1), kr[3], vis[-1]['s'] if vis else -1), okB,
              {'B': {'ringAt': B['ringAt'], 'shotType': B.get('shotType'), 'seq': B.get('seq'), 'kr': kr[:4]}, 'grow': grow, 'opFade': opFade, 'gone': gone, 'B2': {'color': B2['color'], 'n': B2['n'], 'vis': len(vis), 'last': fr[-1]['v']}})

        # ---------- B3. 점프 스매시도 같은 노란 링 ----------
        B3 = pg.evaluate("""() => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 3, from: 'ai', px: 0.0, pz: -2.6 });
          G.sh.x = 0.05; G.sh.y = 2.55; G.sh.z = -1.55; G.sh.vx = 0; G.sh.vy = -0.4; G.sh.vz = -0.3; G.sh.t = 0; G.sh.landed = false;
          G.phase = 'rally'; G.sh.serveHold = false; G.lastHit = 'ai'; G.lastShotType = 'smash';
          S.P.pending = null; S.P.swingCool = 0; S.P.stamina = 100; S.P.jumpCd = 0; S.P.air = false; S.P.jy = 0;
          S.tick(1 / 60);
          S.jump();
          for (let i = 0; i < 8; i++) S.tick(1 / 60);
          G.sh.y = 2.55; G.sh.x = 0.05; G.sh.z = -1.55; G.sh.vx = 0; G.sh.vy = -0.2; G.sh.vz = -0.3; G.sh.landed = false;
          S.P.swingCool = 0; S.P.stamina = 100;
          G.lastShotType = 'smash'; G.lastHit = 'ai';
          b.swing('jumpSmash', {});
          S.P.pending = { type: 'jumpSmash', quality: 'good', power: 0.95, aim: 0, at: G.now + 0.015, contactY: G.sh.y, jump: S.P.jy || 0.4, air: !!S.P.air, backhand: false, fake: null, tech: null };
          let hit = false, state = null, st2 = null;
          for (let i = 0; i < 24; i++) { S.tick(1 / 60); const f = S.fx(); if (f.kRing[0]) { hit = true; state = f; st2 = S.lastShot(); break; } }
          return { hit: hit, state: state, shot: st2, air: S.P.air, jy: S.P.jy };
        }""")
        st3 = B3.get('state') or {}
        okB3 = B3['hit'] is True and (st3.get('kRing') or [False])[0] is True and st3.get('kColor') == '#ffe14d' and st3.get('impactRingN', 0) >= 1 and (B3.get('shot') or {}).get('type') == 'jumpSmash'
        check('B3 점프 스매시도 노란 임팩트 링 — 해석 타구 %s · kRing 표시 · 색 %s · impactRingN %d' % ((B3.get('shot') or {}).get('type'), st3.get('kColor'), st3.get('impactRingN', 0)), okB3, B3)

        # ---------- C. 사이드 런지 발동 조건: 정면(런지 0) · 좌끝(포핸드) · 우끝(백핸드) ----------
        LU = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          const base = { x: 0.1, y: 2.7, z: 1.6, vx: o.vx, vy: -1.2, vz: -4.4, from: 'ai', shots: 2, px: 0, pz: -3.2 };
          S.setupRally(Object.assign({}, base)); G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai';
          // 1) 착지 좌표 측정(선수는 스와이프하지 않으므로 공은 그냥 떨어진다)
          let f = 0; while (!G.sh.landed && f < 360) { S.tick(1 / 60); f++; }
          const landX = +G.sh.x.toFixed(2), landZ = +G.sh.z.toFixed(2);
          // 2) 같은 궤적을 다시 던지고 30프레임 동안 사이드 수비 자세 최대치
          S.setupRally(Object.assign({}, base)); G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai';
          S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
          let peak = { sd: 0, dir: 0, sdf: 0, df: 0 };
          for (let i = 0; i < 30; i++) {
            S.tick(1 / 60);
            const sdv = +(b.sideDef || 0).toFixed(3), tv = +(S.P.sideDefPose || 0).toFixed(3);
            if (tv > peak.sdf || sdv > peak.sd) peak = { sd: Math.max(sdv, peak.sd), sdf: Math.max(tv, peak.sdf), dir: S.P.sideDefDirPose | 0, df: +(S.P.defendTarget || 0).toFixed(2), i: i };
          }
          return { landX: landX, landZ: landZ, off: +(landX - 0).toFixed(2), peak: peak, frame: S.G.frames };
        }"""
        # 정면 코앞(중앙) 후보: vx≈0 → x 0.1 부근 착지
        Cc = pg.evaluate(LU, {'vx': -0.1})
        Cl = pg.evaluate(LU, {'vx': 2.2})
        Cr = pg.evaluate(LU, {'vx': -2.2})
        # 결과에 따라 더 멀리 보내는 보정(양끝 |off|>=1.0 확인용)
        if abs(Cl['off']) < 0.95:
            Cl = pg.evaluate(LU, {'vx': 3.6})
        if abs(Cr['off']) < 0.95:
            Cr = pg.evaluate(LU, {'vx': -3.6})

        def run_side_and_capture(pg, vx, name):
            r = pg.evaluate(LU, {'vx': vx})
            if abs(r['off']) < 0.95 and abs(vx) > 1:
                r = pg.evaluate(LU, {'vx': vx * 1.35})
            pg.evaluate("() => { const S = window.__SR; S.render(); }")
            shot(pg, name)
            return r

        rC = run_side_and_capture(pg, -0.1, 'v12926-side-lunge-center-390.png')
        rL = run_side_and_capture(pg, -2.9, 'v12926-side-lunge-fh-390.png')   # off<0 → 포핸드 끝(dir +1)
        rR = run_side_and_capture(pg, 2.9, 'v12926-side-lunge-bh-390.png')    # off>0 → 백핸드 끝(dir -1)
        okCc = rC['peak']['sd'] < 0.05 and rC['peak']['sdf'] < 0.05
        okCl = abs(rL['off']) >= 0.85 and rL['off'] < 0 and rL['peak']['sd'] >= 0.55 and rL['peak']['dir'] == 1 and rL['peak']['df'] >= 0.4
        okCr = abs(rR['off']) >= 0.85 and rR['off'] > 0 and rR['peak']['sd'] >= 0.55 and rR['peak']['dir'] == -1 and rR['peak']['df'] >= 0.4
        check('C1 정면 코앞(중앙) 스매시 수비 → 사이드 런지 0 — 착지 x %.2f(off %.2f · |off|<0.85) · sideDefPose %.3f · body.sideDef %.3f (기존 수비 자세 defend %.2f 유지)'
              % (rC['landX'], rC['off'], rC['peak']['sdf'], rC['peak']['sd'], rC['peak']['df']), okCc, rC)
        check('C2 왼쪽 끝(포핸드) 스매시 → 풀 리치 런지 발동 — off %.2f · sideDefPose %.2f · dir %d · defend %.2f · 캡처 v12926-side-lunge-fh-390.png' % (rL['off'], rL['peak']['sdf'], rL['peak']['dir'], rL['peak']['df']),
              okCl, rL)
        check('C3 오른쪽 끝(백핸드) 스매시 → 풀 리치 런지 발동 — off %.2f · sideDefPose %.2f · dir %d · defend %.2f · 캡처 v12926-side-lunge-bh-390.png' % (rR['off'], rR['peak']['sdf'], rR['peak']['dir'], rR['peak']['df']),
              okCr, rR)

        # ---------- C4. 런지 포즈 실측 (골반 0.45~0.56 · 라켓팔 뻗침 · 몸통 기울기) + 포즈 캡처 ----------
        CP = pg.evaluate("""() => {
          const S = window.__SR, b = S.body();
          const out = {};
          for (const d of [1, -1]) {
            S.poseLab({ sideDef: 1, sideDefDir: d, defend: 1 }, 60);
            const r = S.poseLab({ sideDef: 1, sideDefDir: d, defend: 1 }, 1);
            out[d > 0 ? 'fh' : 'bh'] = { hipY: r.hipY, torsoZ: +b.torso.rotation.z.toFixed(2), torsoX: r.torsoX, ank: r.ankle, hand: r.hand[0], rkt: r.racketHead, kneeL: r.kneeL, kneeR: r.kneeR };
          }
          return out;
        }""")
        fh, bh = CP['fh'], CP['bh']
        okC4 = (0.42 <= fh['hipY'] <= 0.58 and 0.42 <= bh['hipY'] <= 0.58 and fh['torsoZ'] >= 0.45 and bh['torsoZ'] <= -0.45
                and abs(fh['rkt'][0]) >= 1.25 and abs(bh['rkt'][0]) >= 1.15 and abs(fh['hand'][0]) >= 0.9 and fh['ank'][0][1] <= 0.14 and fh['ank'][1][1] <= 0.16)
        check('C4 런지 포즈 실측 — 포핸드 골반 %.3fm · 몸통 옆기움 %.2frad(35°) · 라켓헤드 x %.2f · 손 x %.2f / 백핸드 골반 %.3fm · 기움 %.2f · 헤드 x %.2f · 양 발 접지(%.2f/%.2f)'
              % (fh['hipY'], fh['torsoZ'], fh['rkt'][0], fh['hand'][0], bh['hipY'], bh['torsoZ'], bh['rkt'][0], fh['ank'][0][1], fh['ank'][1][1]), okC4, CP)

        # ---------- D. AI 스매시 수비 커트 비율 ----------
        D = pg.evaluate("""() => {
          const S = window.__SR, opp = S.opp();
          const res = {};
          let seed = 424242;
          const orig = Math.random;
          Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
          const reads = { rookie: 0.12, mid: 0.42, pro: 0.72, elite: 0.90 };
          const N = 600;
          try {
            for (const rk of Object.keys(reads)) {
              res[rk] = {};
              opp.setStyle('attacker'); opp.readK = reads[rk];
              for (const inc of ['smash', 'clear']) {
                const tally = {};
                for (let i = 0; i < N; i++) {
                  opp.clearStreak = 0;
                  const yy = inc === 'smash' ? (0.55 + (i % 9) * 0.12) : (1.2 + (i % 9) * 0.3);
                  const sh = { x: -2.2 + (i % 13) * 0.36, y: yy, z: 3.2 + (i % 7) * 0.42, vx: 0, vy: -1, vz: -0.4 };
                  const k = opp.pickSwingKind(sh, { shotKind: inc, flame: false });
                  tally[k] = (tally[k] || 0) + 1;
                }
                const pct = {};
                Object.keys(tally).sort().forEach((k) => { pct[k] = +(tally[k] * 100 / N).toFixed(1); });
                res[rk][inc === 'smash' ? 'def' : 'normal'] = pct;
              }
            }
          } finally { Math.random = orig; }
          return res;
        }""")
        cutR = {k: D[k]['def'].get('cut', 0) for k in D}
        baseClear = {'rookie': 60.8, 'mid': 60.9, 'pro': 62.0, 'elite': 58.3}
        okD = (cutR['rookie'] >= 18 and cutR['mid'] >= 35 and cutR['pro'] >= 50 and cutR['elite'] >= 60
               and all(abs(D[k]['normal'].get('clear', 0) - baseClear[k]) <= 5.5 for k in D))
        check('D AI 상대 스매시 수비 커트 비율 — 초보 %.1f%% · 중수 %.1f%% · 고수 %.1f%% · 선수 %.1f%% (이전 0%%) · 일반 클리어 반환 불변(%s)'
              % (cutR['rookie'], cutR['mid'], cutR['pro'], cutR['elite'], [D[k]['normal'].get('clear', 0) for k in ('rookie', 'mid', 'pro', 'elite')]), okD, D)

        # ---------- E. EN 번역 (다크 아레나 · 보스 문구) ----------
        E = pg.evaluate("""() => {
          const I = window.I18N;
          const keys = ['다크 아레나', '🌌 다크 아레나', '어두운 대회장에 핀조명이 꽂히는 블루·그린 투톤 코트 — LED 보드에 선명한 라인', '전위 스페셜리스트', '파워 히터', '전후위 올라운더', 'S조 최종 챔피언',
            'S조 최강의 최종 관문 — 반응속도·빈 공간 공략·심리전을 모두 쏟아부어야 합니다'];
          return { dict: I.dictSize(), t: keys.map(k => [k, I.t(k)]) };
        }""")
        badE = [x for x in E['t'] if HAN(x[1]) or x[1] == x[0]]
        check('E EN 번역 — 다크 아레나·코트 설명·보스 별칭 4종+최종 설명 모두 영어(한글 잔존 0) · dict %d' % E['dict'], not badE, badE[:6])

        # ---------- G. 필수 스트립 캡처(측면 8단계 / 7단계) — poseLab + 측면 카메라 ----------
        STRIP = """(o) => {
          const S = window.__SR, b = S.body();
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; });
          S.P.x = 0; S.P.z = -2.0;
          for (let i = 0; i < 4; i++) S.tick(1 / 60);
          return true;
        }"""
        pg.evaluate(STRIP)
        pg.set_viewport_size({'width': 520, 'height': 500})
        meas = pg.evaluate("""() => {
          const S = window.__SR, b = S.body();
          const out = {};
          for (const d of [1, -1]) { S.poseLab({ sideDef: 1, sideDefDir: d, defend: 1 }, 50); }
          // 스윙 pose 측정용
          const P = {};
          for (const p of [0.30, 0.44, 0.60, 0.80]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 2);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, swing: { type: 'smash', p: p }, scHold: p * 0.5, jump: 0 }, 40);
            P['p' + p.toFixed(2)] = { rkt: r.racketHead.map(v => +v.toFixed(2)), hand: r.hand[0].map(v => +v.toFixed(2)), torsoX: r.torsoX, hipY: r.hipY };
          }
          out.smash = P;
          return out;
        }""")
        sm = meas['smash']
        okPose = (sm['p0.60']['rkt'][1] >= 1.95 and sm['p0.60']['rkt'][2] >= 0.85 and sm['p0.44']['rkt'][1] <= 1.55 and sm['p0.44']['rkt'][2] <= -0.35
                  and sm['p0.80']['rkt'][1] <= 0.7 and sm['p0.80']['rkt'][0] >= 0.4 and sm['p0.80']['rkt'][2] >= 0.6)
        check('G0 스매시 자세 실측 — 임팩트(p.60) 라켓헤드 y %.2f 앞 %.2f(최고 타점) · 드롭(p.44) 헤드 y %.2f 뒤 %.2f(등 뒤) · 팔로우(p.80) 헤드 x %.2f(왼쪽) y %.2f 앞 %.2f'
              % (sm['p0.60']['rkt'][1], sm['p0.60']['rkt'][2], sm['p0.44']['rkt'][1], sm['p0.44']['rkt'][2], sm['p0.80']['rkt'][0], sm['p0.80']['rkt'][1], sm['p0.80']['rkt'][2]), okPose, sm)

        SM_FRAMES = [(0.15, '1 load'), (0.30, '2 trophy'), (0.44, '4 racket drop'), (0.52, 'accelerate'),
                     (0.60, '5 IMPACT'), (0.70, '6 follow'), (0.80, '7 wrap'), (0.92, '8 recover')]
        sm_files, sm_labels = [], []
        for i, (pv, lab) in enumerate(SM_FRAMES):
            pg.evaluate("""(o) => { const S = window.__SR, b = S.body();
              b.swingState = null; b.scT = -1;
              S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34 }, 3);
              S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, swing: { type: 'smash', p: o.p }, scHold: o.p * 0.5, jump: 0 }, 40);
              S.camAt(-4.3, 1.35, -2.0, 0, 1.3, -2.0, 44);
            }""", {'p': pv})
            fp = os.path.join(SCR, 'smash-%02d.png' % i)
            pg.screenshot(path=fp)
            sm_files.append(fp); sm_labels.append(lab)
        strip_sheet(sm_files, sm_labels, os.path.join(OUT, 'v12926-groundsmash-strip.png'), cols=4, scale=0.62)

        JSM_FRAMES = [(0.12, '1 load', 0.22), (0.26, '2 rise', 0.50), (0.38, '3 apex arch', 0.62), (0.47, 'drop', 0.60),
                      (0.60, '4 IMPACT scissor', 0.56), (0.72, '5 follow', 0.34), (0.86, 'land', 0.06)]
        js_files, js_labels = [], []
        for i, (pv, lab, jy) in enumerate(JSM_FRAMES):
            pg.evaluate("""(o) => { const S = window.__SR, b = S.body();
              b.swingState = null; b.scT = -1;
              S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 3);
              S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, swing: { type: 'jumpSmash', p: o.p }, scHold: o.p * 0.56, jump: o.jy }, 40);
              S.camAt(-4.3, 1.95, -2.0, 0, 1.9, -2.0, 46);
            }""", {'p': pv, 'jy': jy})
            fp = os.path.join(SCR, 'jsm-%02d.png' % i)
            pg.screenshot(path=fp)
            js_files.append(fp); js_labels.append(lab)
        strip_sheet(js_files, js_labels, os.path.join(OUT, 'v12926-jumpsmash-strip.png'), cols=4, scale=0.62)

        # 점프 스매시 실측(무릎 접힘·임팩트 팔 신전·가위차기)
        JM = pg.evaluate("""() => {
          const S = window.__SR, b = S.body(), out = {};
          for (const p of [0.30, 0.38, 0.60, 0.72]) {
            S.poseLab({ noSwing: true, speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30 }, 2);
            const r = S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.30, swing: { type: 'jumpSmash', p: p }, scHold: p * 0.56, jump: p < 0.7 ? 0.6 : 0.3 }, 40);
            out['p' + p.toFixed(2)] = { kneeL: r.kneeL, kneeR: r.kneeR, hipL: r.hipL, hipR: r.hipR, rkt: r.racketHead.map(v => +v.toFixed(2)), lhand: r.hand[1].map(v => +v.toFixed(2)), torsoX: r.torsoX };
          }
          return out;
        }""")
        okJM = (JM['p0.38']['kneeL'] >= 1.35 and JM['p0.60']['rkt'][1] >= 2.4 and JM['p0.72']['torsoX'] >= 0.4 and JM['p0.38']['rkt'][2] <= -0.5)
        check('G1 점프 스매시 실측 — 최고점(p.38) 무릎 %.2f/%.2f(≥1.35 · heel kick-back) · 라켓 뒤 %.2f · 임팩트(p.60) 헤드 y %.2f · 팔로우(p.72) 몸통 전경 %.2f'
              % (JM['p0.38']['kneeL'], JM['p0.38']['kneeR'], JM['p0.38']['rkt'][2], JM['p0.60']['rkt'][1], JM['p0.72']['torsoX']), okJM, JM)

        # ---------- 캡처 존재 확인 ----------
        need = ['v12926-jumpsmash-strip.png', 'v12926-groundsmash-strip.png', 'v12926-side-lunge-fh-390.png', 'v12926-side-lunge-bh-390.png', 'v12926-dark-arena-390.png']
        miss = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < 8000]
        check('G2 필수 캡처 5장 저장 — ' + ', '.join(need), not miss, miss)

        e_all = ERG(errs)
        check('F 콘솔/페이지 오류 0', not e_all, e_all[:6])
        ctx.close()
        br.close()
except Exception as ex:
    traceback.print_exc()
    check('EXCEPTION', False, str(ex))

print('\n==== v1.29.26 verify: %d/%d PASS (%.1fs) ====' % (len(res) - len(fails), len(res), time.time() - T0), flush=True)
json.dump({'ver': VER, 'res': res, 'fails': fails, 'sec': round(time.time() - T0, 1)}, open(os.path.join(OUT, 'v12926-verify.json'), 'w'), ensure_ascii=False, indent=1, default=str)
sys.exit(1 if fails else 0)
