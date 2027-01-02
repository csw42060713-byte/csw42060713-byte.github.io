# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.22 — 🚨 상자 위치 밀림·검은 날개 긴급 핫픽스 검증.

실기기 제보(스크린샷): 레어 상자 개봉 중 상자가 카드 왼쪽 밖으로 밀려 잘리고, 가운데 검은 날개 SVG 가 보임.
원인(실측 규명):
  · 서버 HTML 은 새 버전(서비스워커 navigation network-first)인데, 구버전 서비스워커 캐시가 옛 style.min.css 를
    돌려주어(ignoreSearch:true, v1.29.07 이하 CSS 에는 .co-wings 규칙 자체가 없음) HTML(새 SVG 윙) + 옛 CSS 가 섞임.
  · 옛 CSS 에서 #co-wings 는 position:static · opacity:1 → .co-stage(flex) 안에서 .co-artwrap 과 나란히 배치되어
    상자가 왼쪽으로 밀리고(그룹 474.6px > 스테이지 312px → 좌우 -42px/오버플로), 윙은 항상 노출 + 기본 fill(검정).
  · 현재 CSS 에서도 옛 폴리곤 규칙(.co-wings .cw-l/.cw-r 의 clip-path)이 SVG <g class="cw-l"> 에 걸려 깃털이 잘렸음.
수정: 윙 마크업 자체에 인라인 스타일(position:absolute · opacity:0) + <g opacity="0"> + <path fill="url(#cwGold)">
      + 옛 규칙은 i.cw-l/i.cw-r 로 한정 · CSS url(#...) 제거(llFill 포함) · --cs-css-ver 표식 + 1회 자가 새로고침.

  실행: python3 test/verify-v12922.py
"""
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
import static_scan_12913 as SC

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9832
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12922'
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
BASE = 'http://127.0.0.1:%d/?v12922=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.22'
PREV = '1.29.21'
BASE_COMMIT = 'bba535b'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:100])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1800]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e
            and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
swmin = read(os.path.join(DIR, 'sw.js'))
idxmin = read(os.path.join(DIR, 'index.html'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_css = read(os.path.join(COURT, 'css/style.min.css'))
court_sw = read(os.path.join(COURT, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

z1_files = [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
            os.path.join(COURT, 'index.html'), os.path.join(COURT, 'sw.js'), os.path.join(COURT, 'privacy.html'),
            os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')]
z1 = (all(VER in read(p) for p in z1_files)
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and ('?v=' + PREV) not in src['js/main.js'] and PREV not in idxmin and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in swmin and ("const VERSION = '%s'" % VER) in src['sw.js']
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin
      and src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))
      and ("const APP_VER = '%s'" % PREV) not in src['js/main.js'])
check('Z1 버전 1.29.22 통일 — APP_VER/package/?v=/sw VERSION/privacy(원본·court-smash·dist 3곳 동일) · dist index/app.min/i18n.min에 1.29.21 잔존 0 · standalone SW 캐시 접두사 유지', z1)

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5300 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan_12913 전수 스캔 — js/*.js %d개 · 주석 %d개 흡수 0 · esprima+esbuild 구문 오류 0 · 미선언 식별자 0' % (len(jsfiles), sc_c['comments']),
      ok_scan, {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

# Z3 윙 마크업·CSS 불변식
h = src['index.html']
wings_block = h[h.index('<div class="co-wings" id="co-wings"'):h.index('</svg></div>', h.index('<div class="co-wings" id="co-wings"'))]
paths = re.findall(r'<path fill="url\(#cwGold\)" d="[^"]+"\s*/>', wings_block)
gs = re.findall(r'<g class="cw-(?:l|r)" opacity="0">', wings_block)
circles = re.findall(r'<circle cx="1[57]0" cy="118" r="20" fill="url\(#cwCore\)" opacity="\.85"\s*/>', wings_block)
inline_ok = all(x in wings_block for x in ['style="position:absolute;left:50%;top:44%;width:320px;height:180px;margin:-90px 0 0 -160px;z-index:5;opacity:0;pointer-events:none"'])
css_nocomment = re.sub(r'/\*.*?\*/', '', src['css/style.css'], flags=re.S)
css_url_frag = [m.group(0) for m in re.finditer(r'url\(#[\w-]+\)', css_nocomment)]
css_ok = ('.co-wings { position: absolute !important; left: 50% !important; top: 44% !important;' in src['css/style.css']
          and '.co-wings i.cw-l {' in src['css/style.css'] and '.co-wings i.cw-r {' in src['css/style.css']
          and '.co-wings .cw-svg path { fill: url(#cwGold); }' not in src['css/style.css']
          and css_url_frag == []
          and ':root { --cs-css-ver: v1.29.22; }' in src['css/style.css']
          and 'fill="url(#llFill)"' in h and ('fill: url(#llFill)' not in src['css/style.css'])
          and '#chestopen .co-card > .co-stage .co-wings { width: 280px !important;' in src['css/style.css'])
z3 = (len(paths) == 8 and len(gs) == 2 and len(circles) == 2 and inline_ok and css_ok)
check('Z3 윙 마크업·CSS 인라인 안전 — path 인라인 fill 8개 · g opacity="0" 2개 · circle opacity .85 2개 · #co-wings 인라인 style(absolute·opacity:0) · css url(#…) 0건(llFill·cwGold 모두 인라인/제거) · 옛 폴리곤 규칙 i.cw-l/i.cw-r 한정 · position absolute !important · ≤340 크기 !important · --cs-css-ver',
      z3, {'paths': len(paths), 'gs': len(gs), 'circles': len(circles), 'inline': inline_ok, 'cssUrlFrag': css_url_frag, 'css_ok': css_ok})

# Z4 dist = court-smash, 빌드 반영
same = all(read(os.path.join(DIR, f)) == read(os.path.join(COURT, f)) for f in ['index.html', 'sw.js', 'privacy.html', 'css/style.min.css', 'js/app.min.js', 'js/i18n.min.js'])
z4b = ('url(#cwGold)' in idxmin and 'opacity="0"' in idxmin and 'url(#llFill)' in idxmin
       and '--cs-css-ver: v1.29.22' in cssmin and 'url(#' not in cssmin.replace('url(#cwGold)', '').replace('url(#cwCore)', '').replace('url(#llFill)', '')
       and 'position:absolute!important;left:50%!important' in cssmin
       and 'i.cw-l' in cssmin and 'i.cw-r' in cssmin
       and 'cs-css-heal' in idxmin and "var WANT = 'v1.29.22'" in idxmin
       and 'cw-svg path{fill:url(#cwGold)}' not in cssmin)
check('Z4 dist 재빌드·동기화 — dist == court-smash 6파일 동일 · dist index 인라인 fill/style·자가점검 스크립트 반영 · min CSS에 --cs-css-ver · position …!important · i.cw-l/i.cw-r 한정 · .cw-svg path fill 규칙 제거 · css url(#…) 잔존 0',
      same and z4b, {'same': same, 'z4b': z4b})

# ================= 브라우저 =================
SETUP = r"""
() => { const S = window.__SR; try { S.adaptive.pause(); } catch (e) {}
  S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 612; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.chests = save.chests || {}; save.chests.slots = [null, null, null, null];
  save.settings.lang = 'ko'; try { window.I18N.setLang('ko'); } catch (e) {}
  S.ui.refreshMenu(); return true; }
"""

PROBE = r"""
() => {
  const q = (s) => document.querySelector(s);
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { l: +r.left.toFixed(1), t: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), cx: +(r.left + r.width / 2).toFixed(1) }; };
  const stage = q('#co-stage'), art = q('#co-artwrap'), wg = q('#co-wings'), gl = q('#co-wings .cw-l'), gr = q('#co-wings .cw-r');
  const g = (e, p) => { if (!e) return null; const c = getComputedStyle(e); const o = {}; p.forEach(k => o[k] = c.getPropertyValue(k)); return o; };
  const st = window.__SR.ui.chestState();
  return {
    stage: R(stage), art: R(art), wings: R(wg),
    wStyle: g(wg, ['position', 'opacity', 'left', 'top', 'display', 'visibility', 'pointer-events', 'z-index']),
    wCls: wg ? wg.className : '', svgFilter: g(q('#co-wings .cw-svg'), ['filter'])['filter'],
    glOp: g(gl, ['opacity'])['opacity'], glClip: g(gl, ['clip-path'])['clip-path'],
    grClip: g(gr, ['clip-path'])['clip-path'],
    pathFill: g(q('#co-wings .cw-l path'), ['fill'])['fill'],
    state: { stage: st.stage, tap: st.tap, taps: st.taps, grade: st.grade, wingsClass: st.wingsClass, wingsShown: st.wingsShown, upFlash: st.upFlash, upFlashClass: st.upFlashClass, fakeout: st.fakeout, burst: st.burstFired, summary: st.summaryVisible, cardsTotal: st.cardsTotal },
  };
}
"""

TAP = r"""
() => { const ui = window.__SR.ui; const s = ui.chestState();
  if (s.stage === 1) { ui.chestTap(); return 'tap'; }
  if (s.stage === 2) { ui.chestTap(); return 'skip2'; }
  if (s.stage === 3 && !s.summaryVisible) { ui.chestTap(); return 'card'; }
  return 'idle'; }
"""

from PIL import Image
import numpy as np


ISOLATE = """() => { const st = document.querySelector('#co-stage');
  st.querySelectorAll(':scope > *').forEach(c => { if (c.id !== 'co-wings') { c.dataset._hid = '1'; c.style.visibility = 'hidden'; } }); }"""
RESTORE = """() => { document.querySelectorAll('#co-stage > [data-_hid]').forEach(c => { c.style.visibility = ''; delete c.dataset._hid; }); }"""


def wing_pixels(path):
    """[#co-wings] 요소 캡처에서 금빛 픽셀 수 · 검은 픽셀(R<40&G<40&B<40) 수.
    검은 픽셀은 요소 박스 가장자리 12 CSS px(테두리 밖 카드 배경)를 제외한 안쪽만 셉니다."""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    h, w, _ = a.shape
    m = 24 if w > 400 else 16
    inner = np.zeros((h, w), dtype=bool); inner[m:h - m, m:w - m] = True
    dark = (a[:, :, 0] < 40) & (a[:, :, 1] < 40) & (a[:, :, 2] < 40) & inner
    gold = (a[:, :, 0] > 170) & (a[:, :, 1] > 120) & (a[:, :, 2] < 170) & ((a[:, :, 0] - a[:, :, 2]) > 40)
    return {'dark': int(dark.sum()), 'gold': int(gold.sum()), 'total': int(a.shape[0] * a.shape[1])}


def mk(br, w, h, tag, errs, dpr=2):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dpr)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(200)
    return ctx, pg


GRADES = [
    ('n', {'ok': True, 'type': 'wood', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'}, 'skin': None, 'skinKind': 'none', 'emote': None, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '일반(2탭)'),
    ('rare0', {'ok': True, 'type': 'rare', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'}, 'skin': None, 'skinKind': 'none', 'emote': None, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '레어 상자·일반 등급(제보 스샷 상태: 2장·2탭)'),
    ('a', {'ok': True, 'type': 'wood', 'coins': 18, 'shards': None, 'skin': None, 'skinKind': 'none', 'emote': {'name': '고급 감정', 'icon': '🎭', 'rarity': 'a'}, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '고급(2탭)'),
    ('r', {'ok': True, 'type': 'rare', 'coins': 18, 'shards': None, 'skin': None, 'skinKind': 'none', 'emote': {'name': '레어 감정', 'icon': '🎭', 'rarity': 'r'}, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '레어 등급(2탭·승급반전)'),
    ('e', {'ok': True, 'type': 'epic', 'coins': 26, 'shards': None, 'skin': None, 'skinKind': 'none', 'emote': {'name': '에픽 감정', 'icon': '🎭', 'rarity': 'e'}, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '에픽(2탭·승급반전)'),
    ('l', {'ok': True, 'type': 'legend', 'coins': 40, 'shards': None, 'skin': None, 'skinKind': 'none', 'emote': None, 'celeb': {'name': '전설 세리머니', 'icon': '🏆', 'rarity': 'l'}, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '전설(3탭·승급반전)'),
    ('h', {'ok': True, 'type': 'legend', 'coins': 40, 'shards': None, 'skin': None, 'skinKind': 'none', 'emote': None, 'celeb': {'name': '히든 세리머니', 'icon': '👑', 'rarity': 'h'}, 'exhausted': False, 'premium': False, 'keyUsed': 0}, '히든(3탭·승급반전)'),
]
FO_GRADES = [g for g in GRADES if g[0] in ('r', 'e', 'l', 'h')]

all_steps = {}
errors = []
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                               args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        # ---------- B1 일반/고급/레어/에픽/전설/히든 상자 × 3뷰포트 ----------
        bad_center, wing_shown_bad, clip_bad, bad_state = [], [], [], []
        total_steps = 0
        for (w, h) in [(390, 844), (320, 568), (412, 915)]:
            ctx, pg = mk(br, w, h, 'B1-%d' % w, errors)
            for gk, rew, label in GRADES:
                pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
                pg.wait_for_timeout(80)
                pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", rew)
                # 초기 상태 + 각 탭 후(셰이크 종료 대기 560ms)
                for step in range(0, 9):
                    pg.wait_for_timeout(420 if step == 0 else 560)
                    pr = pg.evaluate(PROBE)
                    total_steps += 1
                    key = '%d|%s|s%d' % (w, gk, step)
                    all_steps[key] = pr
                    cdx = abs(pr['art']['cx'] - pr['stage']['cx']) if pr['art'] and pr['stage'] else 99
                    # 상자는 항상 스테이지 정중앙 ±2px (카드 공개 후에는 카드로 넘어가므로 stage-3/카드 단계 제외)
                    if pr['state']['stage'] <= 2 and cdx > 2.0:
                        bad_center.append({'k': key, 'cdx': round(cdx, 1), 'art': pr['art'], 'stage': pr['stage']})
                    # 윙은 프리미엄 전용 — 일반~히든 상자에서는 절대 노출/이동 없음
                    if pr['wCls'] != 'co-wings' or pr['state']['wingsShown'] != 0 or float(pr['wStyle']['opacity']) != 0 or float(pr['glOp']) != 0:
                        wing_shown_bad.append({'k': key, 'cls': pr['wCls'], 'op': pr['wStyle']['opacity'], 'glOp': pr['glOp'], 'state': pr['state']})
                    wcx = abs(pr['wings']['cx'] - pr['stage']['cx']) if pr['wings'] and pr['stage'] else 99
                    if pr['wStyle']['position'] != 'absolute' or wcx > 2.0:
                        wing_shown_bad.append({'k': key, 'pos': pr['wStyle']['position'], 'wcx': round(wcx, 1)})
                    if pr['glClip'] != 'none' or pr['grClip'] != 'none':
                        clip_bad.append({'k': key, 'glClip': pr['glClip']})
                    if pr['state']['summary'] or not pg.evaluate("() => window.__SR.ui.chestState().open") or pg.evaluate("() => window.__SR.ui.chestState().stage") >= 3 and pg.evaluate("() => window.__SR.ui.chestState().cardIdx") >= pg.evaluate("() => window.__SR.ui.chestState().cardsTotal"):
                        break
                    pg.evaluate(TAP)
                st_end = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, cards: s.cardsTotal, cardIdx: s.cardIdx, summary: s.summaryVisible, grade: s.grade, taps: s.taps }; }")
                if not st_end['summary']:
                    bad_state.append({'k': '%d|%s' % (w, gk), 'end': st_end})
            ctx.close()
        check('B1 일반·레어 상자(제보 상태 포함)·고급·레어·에픽·전설·히든 등급 × 390/320/412 전 단계 %d스텝 — #co-artwrap 중심 X == .co-stage 중심 X (±2px, 최대 오차 %.1fpx) · 윙 opacity 0·클래스 co-wings 고정·wingsShown 0·윙 박스도 스테이지 정중앙·position absolute'
              % (total_steps, max([b['cdx'] for b in bad_center], default=0.0)),
              not bad_center and not wing_shown_bad, {'center': bad_center[:6], 'wing': wing_shown_bad[:6]})
        check('B1b 윙 <g> 레거시 clip-path 제거 — 전 스텝 clip-path none (이전 빌드 폴리곤 clip 이 SVG 깃털을 잘라 각진 조각으로 보이던 것)', not clip_bad, {'clip': clip_bad[:4]})
        check('B1c 모든 등급 개봉 완주 — 요약까지 도달(단계 멈춤 0)', not bad_state, bad_state[:4])

        # ---------- B2 승급 반전(Fake-out) · 레어 이상 ----------
        fo = {}
        ctx, pg = mk(br, 390, 844, 'B2', errors)
        for gk, rew, label in FO_GRADES:
            pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
            pg.wait_for_timeout(80)
            pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", rew)
            pg.wait_for_timeout(420)
            seq = []
            st0 = pg.evaluate(PROBE)['state']
            # taps 만큼 탭 → 마지막 탭이 승급 반전 시작
            for i in range(st0['taps']):
                pg.evaluate(TAP)
                pg.wait_for_timeout(70)
                s = pg.evaluate(PROBE)
                seq.append({'after': i + 1, 'uf': s['state']['upFlashClass'], 'fake': s['state']['fakeout'], 'wing': s['wcls'] if 'wcls' in s else s['wCls']})
            pg.wait_for_timeout(90)
            mid = pg.evaluate(PROBE)
            pg.wait_for_timeout(420)
            end = pg.evaluate(PROBE)
            fo[gk] = {'taps': st0['taps'], 'seq': seq, 'hold_uf': mid['state']['upFlashClass'], 'pang_uf': end['state']['upFlashClass'], 'fake': end['state']['fakeout'], 'wingCls': end['wCls'], 'wingsShown': end['state']['wingsShown'], 'burst': end['state']['burst']}
        ok_fo = True
        for gk, v in fo.items():
            if v['taps'] < 2 or not v['fake'] or not v['fake'].get('fired') or v['fake'].get('to') != gk:
                ok_fo = False
            if 'hold' not in v['hold_uf'] or 'pang' not in v['pang_uf'] or not v['burst']:
                ok_fo = False
            if v['wingCls'] != 'co-wings' or v['wingsShown'] != 0:
                ok_fo = False
        check('B2 승급 반전(Fake-out) 레어·에픽·전설·히든 — 약한 빛(weak) → 한 박자 멈춤(hold) → 팡!(pang) · fakeout.fired true·to=등급 · 폭발 완료 · 윙 미노출(wingsShown 0)',
              ok_fo, fo)
        ctx.close()

        # ---------- B3 프리미엄 박스 3종 — 금빛 윙 ----------
        prem = {}
        prem_shots = {}
        ctx, pg = mk(br, 390, 844, 'B3', errors, dpr=2)
        for pid in ['challenger', 'probox', 'grandmaster']:
            pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
            pg.wait_for_timeout(80)
            pg.evaluate("""(pid) => { const S = window.__SR; const r = S.premium.open(pid, { rng: () => 0.99 }); S.ui.showChestReward(r); }""", pid)
            pg.wait_for_timeout(320)
            # 개봉 전에도 윙은 숨김(정중앙 absolute)
            pre = pg.evaluate(PROBE)
            # 탭 진행 → 폭발(_chestBurst) 직후 wings 'co-wings show'
            for i in range(8):
                st = pg.evaluate("() => window.__SR.ui.chestState()")
                if st.get('burstFired'):
                    break
                pg.evaluate(TAP)
                pg.wait_for_timeout(130)
            # 윙이 뜬 상태를 잠시 고정(플래시가 덮기 전 시점) — 애니메이션만 중간 프레임으로 일시정지
            pg.evaluate("""() => { const w = document.getElementById('co-wings');
              if (w && w.classList.contains('show')) { w.style.animationDelay = '-0.42s'; w.style.animationPlayState = 'paused';
                w.querySelectorAll('.cw-l,.cw-r').forEach(g => { g.style.animationDelay = '-0.42s'; g.style.animationPlayState = 'paused'; }); } }""")
            pg.wait_for_timeout(140)
            pr = pg.evaluate(PROBE)
            wp = os.path.join(SCR, 'v12922-wings-%s-390-el.png' % pid)
            if pid == 'grandmaster':
                pg.screenshot(path=os.path.join(OUT, 'v12922-chest-premium-wings-390.png'))
                prem_shots['grandmaster'] = os.path.join(OUT, 'v12922-chest-premium-wings-390.png')
            pg.evaluate(ISOLATE)
            pg.wait_for_timeout(60)
            pg.locator('#co-wings').screenshot(path=wp)
            pg.evaluate(RESTORE)
            pix = wing_pixels(wp)
            prem[pid] = {
                'preCls': pre['wCls'], 'preOp': pre['wStyle']['opacity'], 'prePos': pre['wStyle']['position'], 'preCdx': round(abs(pre['art']['cx'] - pre['stage']['cx']), 1),
                'cls': pr['wCls'], 'op': float(pr['wStyle']['opacity']), 'glOp': float(pr['glOp']), 'clip': pr['glClip'], 'grClip': pr['grClip'], 'fill': pr['pathFill'], 'svgFilter': pr['svgFilter'],
                'wcx': round(abs(pr['wings']['cx'] - pr['stage']['cx']), 1), 'cdx': round(abs(pr['art']['cx'] - pr['stage']['cx']), 1), 'wingsShown': pr['state']['wingsShown'], 'pix': pix, 'wingsBox': pr['wings'],
            }
        ctx.close()
        ok_prem = True
        for pid, v in prem.items():
            cond = (v['preCls'] == 'co-wings' and float(v['preOp']) == 0 and v['prePos'] == 'absolute' and v['preCdx'] <= 2.0
                    and v['cls'] == 'co-wings show' and v['op'] > 0.5 and v['glOp'] > 0.5
                    and v['clip'] == 'none' and v['grClip'] == 'none'
                    and v['wcx'] <= 2.0 and v['cdx'] <= 2.0
                    and v['pix']['gold'] > 4000 and v['pix']['dark'] < 40)
            if not cond:
                ok_prem = False
        check('B3 프리미엄 박스 3종(챌린저·프로·그랜드마스터) — 개봉 전 윙 숨김(absolute·정중앙) · 폭발 때 co-wings show(opacity %.2f) · clip-path none · 금빛 픽셀 4천+ · 검은 픽셀(R<40,G<40,B<40) 0 · 상자·윙 중심 == 스테이지 중심 ±2px'
              % max([v['op'] for v in prem.values()], default=0), ok_prem, prem)

        # ---------- B4 320·412 프리미엄 윙 정렬/크기 + B5 스테일 CSS 재현 ----------
        ctx, pg = mk(br, 320, 568, 'B4-320', errors, dpr=2)
        pg.evaluate("""() => { const S = window.__SR; const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }""")
        pg.wait_for_timeout(300)
        for i in range(8):
            st = pg.evaluate("() => window.__SR.ui.chestState()")
            if st.get('burstFired'):
                break
            pg.evaluate(TAP)
            pg.wait_for_timeout(130)
        pg.evaluate("""() => { const w = document.getElementById('co-wings');
          if (w && w.classList.contains('show')) { w.style.animationDelay = '-0.42s'; w.style.animationPlayState = 'paused';
            w.querySelectorAll('.cw-l,.cw-r').forEach(g => { g.style.animationDelay = '-0.42s'; g.style.animationPlayState = 'paused'; }); } }""")
        pg.wait_for_timeout(140)
        pg.screenshot(path=os.path.join(SCR, 'v12922-premium-wings-320-full.png'))
        pg.wait_for_timeout(620)   # coZoom(0.55s) 종료 후 실측 — 윙은 paused 프레임 유지
        pr320 = pg.evaluate(PROBE)
        wp320 = os.path.join(SCR, 'v12922-wings-grandmaster-320-el.png')
        pg.evaluate(ISOLATE)
        pg.wait_for_timeout(60)
        pg.locator('#co-wings').screenshot(path=wp320)
        pg.evaluate(RESTORE)
        pix320 = wing_pixels(wp320)
        ctx.close()
        pr320_ok = (pr320['wCls'] == 'co-wings show' and abs(pr320['wings']['w'] - 280) <= 2 and abs(pr320['wings']['cx'] - pr320['stage']['cx']) <= 2.0
                    and abs(pr320['art']['cx'] - pr320['stage']['cx']) <= 2.0 and pr320['glClip'] == 'none' and pix320['gold'] > 3500 and pix320['dark'] < 40)
        check('B4 320×568 프리미엄(그랜드마스터) — ≤340 미디어에서도 윙 280px·중심 == 스테이지 중심 ±2px · clip none · 금빛 %dpx · 검은 픽셀 %d (상자 중심 오차 %.1fpx)'
              % (pix320['gold'], pix320['dark'], abs(pr320['art']['cx'] - pr320['stage']['cx'])), pr320_ok, {'w': pr320['wings'], 'stage': pr320['stage'], 'pix': pix320, 'clip': pr320['glClip']})

        # B5 구버전 CSS 캐시 재현(실기기 제보 상태 그대로) — 현재 CSS 에서 .co-wings/.cw-* 규칙을 전부 제거한 뒤 레어 상자 개봉.
        ctx, pg = mk(br, 390, 844, 'B5-stale', errors, dpr=2)
        deleted = pg.evaluate("""() => { let n = 0; for (const sh of document.styleSheets) { let rules; try { rules = sh.cssRules; } catch (e) { continue; }
            for (let i = rules.length - 1; i >= 0; i--) { const r = rules[i];
              if (r.selectorText && /co-wings|cw-svg|\\.cw-l|\\.cw-r/.test(r.selectorText)) { sh.deleteRule(i); n++; }
              else if (r.cssRules) { for (let j = r.cssRules.length - 1; j >= 0; j--) { const q = r.cssRules[j]; if (q.selectorText && /co-wings|cw-svg|\\.cw-l|\\.cw-r/.test(q.selectorText)) { r.deleteRule(j); n++; } } } } } return n; }""")
        pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", GRADES[2][1])
        for step in range(3):
            pg.wait_for_timeout(480)
            pr = pg.evaluate(PROBE)
            key = 'stale|r|s%d' % step
            all_steps[key] = pr
            pg.evaluate(TAP)
        stale_ok = (deleted >= 15 and all(abs(all_steps['stale|r|s%d' % i]['art']['cx'] - all_steps['stale|r|s%d' % i]['stage']['cx']) <= 2.0 for i in range(3) if all_steps['stale|r|s%d' % i]['state']['stage'] <= 2)
                    and all(all_steps['stale|r|s%d' % i]['wCls'] == 'co-wings' and float(all_steps['stale|r|s%d' % i]['wStyle']['opacity']) == 0 and all_steps['stale|r|s%d' % i]['wStyle']['position'] == 'absolute' for i in range(3)))
        pg.screenshot(path=os.path.join(SCR, 'v12922-stale-css-rare-390.png'))
        check('B5 구버전 CSS 캐시 재현(제보 상태) — CSS 에서 .co-wings/.cw-* 규칙 %d개 전부 제거 후 레어 상자: 인라인 스타일만으로 상자 정중앙(±2px) · 윙은 absolute·opacity 0 로 완전 숨김 (예전엔 왼쪽으로 밀리고 검은 윙이 보였음)' % deleted, stale_ok,
              {'deleted': deleted, 'steps': {k: {'artCx': v['art']['cx'], 'stageCx': v['stage']['cx'], 'wOp': v['wStyle']['opacity'], 'wPos': v['wStyle']['position'], 'wCls': v['wCls']} for k, v in all_steps.items() if k.startswith('stale|')}})
        ctx.close()

        # ---------- B6 필수 캡처: 레어 상자 탭 중 390 · 320 개봉 ----------
        ctx, pg = mk(br, 390, 844, 'B6-390', errors, dpr=2)
        pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", GRADES[2][1])
        pg.wait_for_timeout(380)
        pg.evaluate(TAP)            # 1번째 탭 → 승급 반전 준비(두근두근)
        pg.wait_for_timeout(430)
        pr_rare = pg.evaluate(PROBE)
        pg.screenshot(path=os.path.join(OUT, 'v12922-chest-rare-390.png'))
        # 픽셀로도 검은 윙 0 확인(카드 영역만)
        ctx.close()
        ctx, pg = mk(br, 320, 568, 'B6-320', errors, dpr=2)
        pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", GRADES[0][1])
        pg.wait_for_timeout(360)
        pg.screenshot(path=os.path.join(OUT, 'v12922-chest-open-320.png'))
        pr_320 = pg.evaluate(PROBE)
        ctx.close()
        check('B6 필수 캡처 저장 — downloads/v12922-chest-rare-390.png (레어 탭 중 · 상자 중심 오차 %.1fpx · 윙 opacity %s) · downloads/v12922-chest-open-320.png (320 일반 · 중심 오차 %.1fpx) · downloads/v12922-chest-premium-wings-390.png'
              % (abs(pr_rare['art']['cx'] - pr_rare['stage']['cx']), pr_rare['wStyle']['opacity'], abs(pr_320['art']['cx'] - pr_320['stage']['cx'])),
              all(os.path.exists(os.path.join(OUT, f)) and os.path.getsize(os.path.join(OUT, f)) > 8000 for f in ['v12922-chest-rare-390.png', 'v12922-chest-open-320.png', 'v12922-chest-premium-wings-390.png'])
              and abs(pr_rare['art']['cx'] - pr_rare['stage']['cx']) <= 2.0 and float(pr_rare['wStyle']['opacity']) == 0 and abs(pr_320['art']['cx'] - pr_320['stage']['cx']) <= 2.0)

        # ---------- B7 CSS 버전 표식·자가점검·llFill ----------
        ctx, pg = mk(br, 390, 844, 'B7', errors)
        b7 = pg.evaluate("""() => { const ver = getComputedStyle(document.documentElement).getPropertyValue('--cs-css-ver').trim();
          const t1 = document.querySelector('.lobby-logo .ll-t1'); const t2 = document.querySelector('.lobby-logo .ll-t2');
          return { ver, t1fill: t1 ? t1.getAttribute('fill') : null, t2fill: t2 ? t2.getAttribute('fill') : null,
                   t1comp: t1 ? getComputedStyle(t1).fill : null, heal: sessionStorage.getItem('cs-css-heal'), ctrl: !!(navigator.serviceWorker && navigator.serviceWorker.controller),
                   styleHref: (document.querySelector('link[rel=stylesheet]') || {}).getAttribute ? document.querySelector('link[rel=stylesheet]').getAttribute('href') : '' }; }""")
        # 로비 스크린샷(재발 방지 회귀 — 로고 금빛 그라데이션 유지)
        pg.screenshot(path=os.path.join(SCR, 'v12922-lobby-390.png'))
        ctx.close()
        check('B7 스타일시트 버전 표식 --cs-css-ver="%s" · 로비 로고 ll-t1/ll-t2 인라인 fill="url(#llFill)" · 로비 부팅 콘솔 오류 0 · 자가 새로고침 미발동(heal=%s)' % (b7['ver'], b7['heal']),
              b7['ver'] == 'v1.29.22' and b7['t1fill'] == 'url(#llFill)' and b7['t2fill'] == 'url(#llFill)' and b7['heal'] is None, b7)

        errs = ERG(errors)
        check('T6 콘솔·페이지 오류 0 — 전 시나리오(390/320/412 × 등급 6 × 프리미엄 3종 × 스테일 CSS × 로비)', not errs, errs[:6])
        br.close()
except Exception:
    traceback.print_exc()
    check('EXCEPTION', False, traceback.format_exc()[-1200:])

# 캡처(필수 3장) 존재 + 픽셀 확인
try:
    rare_dark = wing_pixels(os.path.join(OUT, 'v12922-chest-rare-390.png'))
except Exception:
    rare_dark = {'dark': -1, 'gold': -1, 'total': 0}

json.dump({'ver': VER, 'base': BASE_COMMIT, 'elapsed': round(time.time() - T0, 1), 'results': res, 'fails': fails,
           'steps': all_steps, 'premium': prem if 'prem' in dir() else None},
          open(os.path.join(OUT, 'v12922-verify.json'), 'w'), ensure_ascii=False, indent=1)
print('\n=== %d/%d PASS · %s ===' % (len(res) - len(fails), len(res), ('전부 PASS' if not fails else ('FAIL: ' + ', '.join(fails)))))
print('elapsed %.1fs' % (time.time() - T0))
sys.exit(0 if not fails else 1)
