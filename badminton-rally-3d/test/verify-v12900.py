# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.00 — 실제 3D 라켓·파츠 클로즈업 교체 + 영문 로비 '#' 치환 버그 2건 수정 검증.

  Z1  3D 자산 43종 풀샷(256×308) + 172종 파츠 클로즈업(160×160) — 존재·WebP 매직·크기·용량
  Z2  버전 1.29.00 통일 (dist index/app.min/sw · 소스 sw/APP_VER/package · ?v= 스테일 0)
  Z3  회귀 0 — 기준 커밋(34f50b9) 대비 변경 파일 = 예상(ui.js·main.js·i18n.js·index.html·style.css·sw.js) 밖 0
      (밸런스 config.js · AI ai.js · physics.js · court.js · athlete.js · racket3d/racketshim/canvasreg/store diff 0)
  Z4  평면 SVG 파츠 아이콘(partIconSvg) 완전 제거 · partIconImg/partIconSrc → assets/parts/{skinId}_{part}.webp
  Z5  sw.js(독립 앱·저장소 원본) 파츠 172 + 라켓 43 캐시 목록 · VERSION 1.29.00
  Z6  i18n '#' 수정 정적 확인 — dictVal() 경유 · "1/5 조 도전"→"#/5" · "도전 버튼"→"Boss" · index data-i18n
      · 숫자 없는 키에 '#' 템플릿 0
  Z7  스킨 색 차이 실측 — 43종 평균 RGB 서로 다름 · 36종 이상 유채색(chroma≥15) · 대표 스킨 핑크/골드/파랑/레드/흰색/검정
  Z8  파츠 이미지 색 실측 — 체리 블라썸 프레임·그립=핑크 · 썸네일 골드 · 코발트 글린트 파랑 · 블레이즈 레드 빨강
  W1  가방 스킨 목록(43종) 3D 썸네일 전부 로드(256) · 잠긴 카드도 회색 필터 0 · 캡처 v12900-bag-skins-390.png
  W2  체리 블라썸 파츠 4행(프레임·거트·그립·샤프트) = 3D 클로즈업 160 로드 · 52px · SVG 0 · 캡처 v12900-bag-parts-3d-390.png
  W3  오늘의 상점 6칸 파츠 카드 = 3D 클로즈업 58px · 캡처 v12900-shop-parts-3d-390.png
  W4  영문 로비 — '#' 잔존 0 · 'Singles 11 pts' · '6 shot types' · 🏆 Boss 1/5 잘림 0 · 캡처 v12900-lobby-en-fixed-390.png
  W5  ko→en→ko 무새로고침 회귀 — ko 로비 원문 100% 복원 · navigation 1회
  W6  상자 보상 '파츠 획득' 카드 = 3D 파츠 클로즈업(52px)
  W7  콘솔 오류 0 · W8 390/320 가로 넘침 0 · 320 파츠 아이콘 44px 이상
"""
import colorsys
import hashlib
import http.server
import itertools
import json
import math
import os
import re
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9641
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch100'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
TS = int(time.time())
BASE = 'http://127.0.0.1:%d/?v129=%d&onboard=0&test=1' % (PORT, TS)

res, fails = [], []
T0 = time.time()
VER = '1.29.00'
PARTS = ['frame', 'string', 'grip', 'body']


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    d = '' if detail is None else json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:700]
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + d if d else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=30000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def new_page(br, w, h, url, errs, dsf=1):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(900)
    return ctx, pg


LEFT_JS = r"""() => {
  const out = [];
  const vis = (el) => { if (!el || !el.isConnected) return false; const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') return false;
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (!/[\uac00-\ud7a3]/.test(s)) continue;
    const e2 = n.parentElement; if (!e2 || !vis(e2) || e2.closest('script,style')) continue;
    out.push('T:' + s.replace(/\s+/g,' ').trim().slice(0,90)); }
  ['placeholder','aria-label','title','alt'].forEach((a) => { document.querySelectorAll('['+a+']').forEach((e3) => {
    const s = e3.getAttribute(a) || ''; if (!/[\uac00-\ud7a3]/.test(s)) return; if (!vis(e3)) return;
    out.push(a + ':' + s.slice(0,90)); }); });
  return Array.from(new Set(out)).filter((x) => x !== 'T:한국어');
}"""

HASH_JS = r"""() => {
  const out = [];
  const vis = (el) => { if (!el || !el.isConnected) return false; const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') return false;
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (s.indexOf('#') < 0) continue;
    const e2 = n.parentElement; if (!e2 || !vis(e2) || e2.closest('script,style')) continue;
    out.push(s.slice(0, 80)); }
  return Array.from(new Set(out));
}"""

OVER_JS = r"""() => { const root = document.documentElement;
  return { sw: root.scrollWidth, cw: root.clientWidth, bodySW: document.body.scrollWidth, bodyCW: document.body.clientWidth }; }"""

SCROLL_JS = """(id) => { const el = document.getElementById(id); if (!el) return null; let p = el.parentElement;
  while (p) { const cs = getComputedStyle(p); if (p.scrollHeight > p.clientHeight + 4 && /(auto|scroll)/.test(cs.overflowY)) { p.scrollTop = el.offsetTop - p.offsetTop - 4; return true; } p = p.parentElement; }
  return false; }"""

# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
skins = json.loads(subprocess.check_output(['python3', '-c', '''
import re, json
s = open("/workspace/work/court-smash-src/js/config.js", encoding="utf-8").read()
ids = re.findall(r"\\{ id: '([A-Za-z0-9_]+)', name: '[^']+', emoji", s)
print(json.dumps(ids))
''']).decode())
assert len(skins) == 43, len(skins)

# Z1 자산
full_dir = os.path.join(SRC, 'assets/rackets')
part_dir = os.path.join(SRC, 'assets/parts')
dfull = os.path.join(DIR, 'assets/rackets')
dpart = os.path.join(DIR, 'assets/parts')
z1 = {'missing': [], 'bad': [], 'bytes_full': 0, 'bytes_part': 0}
seen_hash = set()
for sid in skins:
    for base, tag in ((full_dir, 'src'), (dfull, 'dist')):
        p = os.path.join(base, sid + '.webp')
        if not os.path.exists(p):
            z1['missing'].append(tag + ':' + sid + '.webp'); continue
        b = open(p, 'rb').read()
        if len(b) < 800 or b[:4] != b'RIFF' or b[8:12] != b'WEBP':
            z1['bad'].append(tag + ':' + sid)
        elif tag == 'src':
            z1['bytes_full'] += len(b)
            im = Image.open(p)
            if im.size != (256, 308) or im.mode != 'RGBA':
                z1['bad'].append('dims:' + sid + str(im.size) + im.mode)
    for part in PARTS:
        for base, tag in ((part_dir, 'src'), (dpart, 'dist')):
            p = os.path.join(base, sid + '_' + part + '.webp')
            if not os.path.exists(p):
                z1['missing'].append(tag + ':' + sid + '_' + part); continue
            b = open(p, 'rb').read()
            if len(b) < 300 or b[:4] != b'RIFF' or b[8:12] != b'WEBP':
                z1['bad'].append(tag + ':' + sid + '_' + part)
            elif tag == 'src':
                z1['bytes_part'] += len(b)
                im = Image.open(p)
                if im.size != (160, 160) or im.mode != 'RGBA':
                    z1['bad'].append('dims:' + sid + '_' + part + str(im.size))
nfull = len([f for f in os.listdir(full_dir) if f.endswith('.webp') and not f.startswith('preset')])
npart = len([f for f in os.listdir(part_dir) if f.endswith('.webp')])
z1['nfull'] = nfull; z1['npart'] = npart
check('Z1 3D 자산 — 풀샷 %d종(256×308 RGBA) + 파츠 클로즈업 %d종(160×160 RGBA) = src·dist 전부 존재 · WebP 매직 · 깨짐 0 · 풀샷 %.1fKB + 파츠 %.1fKB = %.1fKB' % (
    nfull, npart, z1['bytes_full'] / 1024.0, z1['bytes_part'] / 1024.0, (z1['bytes_full'] + z1['bytes_part']) / 1024.0),
      nfull == 43 and npart == 172 and not z1['missing'] and not z1['bad'], z1)

# Z2 버전 통일
idx_d = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
idx_s = open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
i18n_src = open(os.path.join(SRC, 'js/i18n.js'), encoding='utf-8').read()
i18n_min = open(os.path.join(DIR, 'js/i18n.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
rsw = open(os.path.join(REPO, 'badminton-rally-3d/sw.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
css_src = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
stale = {}
for rel in ('index.html', 'sw.js', 'package.json', 'css/style.css', 'js/ui.js', 'js/main.js', 'js/i18n.js', 'js/config.js', 'js/store.js', 'js/viewer.js'):
    txt = open(os.path.join(SRC, rel), encoding='utf-8').read()
    if '1.28.99' in txt:
        stale[rel] = txt.count('1.28.99')
z2 = ("1.29.00" in idx_d and "1.28.99" not in idx_d and "1.29.00" in appmin and "1.28.99" not in appmin
      and "VERSION = '1.29.00'" in dsw and "VERSION = '1.29.00'" in ssw and "VERSION = '1.29.00'" in rsw
      and str(pkg.get('version', '')).endswith('1.29.00') and "APP_VER = '1.29.00'" in main_src and not stale)
check('Z2 버전 1.29.00 통일 — dist index/app.min/sw · 소스 sw(VERSION)·main APP_VER · package.json · 1.28.99 스테일 0',
      z2, {'stale': stale, 'pkg': pkg.get('version'), 'app99': appmin.count('1.29.00'), 'idx99': idx_d.count('1.29.00')})

# Z3 회귀 0 — 기준 커밋 대비 변경 파일
try:
    subprocess.check_output(['git', '-C', REPO, 'cat-file', '-e', '34f50b9^{commit}'], stderr=subprocess.DEVNULL)
    BASE_COMMIT = '34f50b9'
except Exception:
    BASE_COMMIT = 'HEAD'
HEAD_FILES = subprocess.check_output(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', BASE_COMMIT]).decode().splitlines()
head_cache = {}


def head_text(rel):
    if rel not in head_cache:
        head_cache[rel] = subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + rel]).decode('utf-8', 'replace')
    return head_cache[rel]


def normver(s):
    return s.replace('1.29.00', '@VER@').replace('1.28.99', '@VER@')


changed_expected = {'js/ui.js', 'js/main.js', 'js/i18n.js', 'index.html', 'css/style.css', 'sw.js'}
diff_files, extra_changed, core_changed = [], [], []
CORE = ('js/config.js', 'js/ai.js', 'js/physics.js', 'js/court.js', 'js/athlete.js', 'js/racket3d.js', 'js/racketshim.js', 'js/canvasreg.js', 'js/store.js', 'js/shuttle.js', 'js/rules.js', 'js/input.js', 'js/audio.js', 'js/effects.js', 'js/viewer.js', 'js/online.js', 'js/net.js', 'js/card.js', 'js/progress.js', 'js/shotmap.js')
for rel in HEAD_FILES:
    if not rel.startswith('badminton-rally-3d/'):
        continue
    sub = rel[len('badminton-rally-3d/'):]
    if sub.startswith('test/') or sub.startswith('downloads/') or sub.endswith('.md') or sub.endswith('.json'):
        continue
    if not sub.endswith(('.js', '.html', '.css', '.webmanifest')):
        continue
    p = os.path.join(SRC, sub)
    if not os.path.exists(p):
        continue
    now = open(p, encoding='utf-8').read()
    hd = head_text(rel)
    if normver(now) != normver(hd):
        diff_files.append(sub)
        if sub not in changed_expected:
            extra_changed.append(sub)
        if sub in CORE:
            core_changed.append(sub)
check('Z3 회귀 0 — 버전 문자열 제외 시 변경 파일 = 예상 %s 뿐 (그 외 0) · 밸런스 config.js·AI ai.js·physics·court·athlete·racket3d·racketshim·canvasreg·store 등 핵심 %d파일 diff 0' % (sorted(changed_expected), len(CORE)),
      (not extra_changed) and (not core_changed) and changed_expected <= set(diff_files),
      {'changed': sorted(diff_files), 'unexpected': extra_changed, 'core_changed': core_changed, 'base': BASE_COMMIT})

# Z4 파츠 아이콘 교체
z4 = {
    'no_svg_fn': 'partIconSvg' not in ui_src and 'partIconColors' not in ui_src,
    'img_fn': ('export function partIconImg' in ui_src and 'export function partIconSrc' in ui_src),
    'parts_path': "'./assets/parts/' + skinId + '_' + part + '.webp?v=' + PART_ICON_VER" in ui_src,
    'no_inline_psi_svg': ('class="psi psi-' in ui_src and '<svg' not in ui_src[ui_src.index('export function partIconImg'): ui_src.index('export function partIconImg') + 250]),
    'bag_uses_img': 'partIconImg(part, sk)' in ui_src,
    'shop_uses_img': 'partIconImg(pi.part, pi.skin || pi.skinId || null)' in ui_src and 'kcd-ico3d' in ui_src,
    'chest_piece_img': 'cr-ico-piece' in ui_src and 'partIconSrc(c.skinId, piecePart)' in ui_src,
    'dist_bundle': ('assets/parts/' in appmin),
    'main_api': 'partIconImg(part, sk)' in main_src,
    'css_sizes': ('#menu .bag-piece-row .bpr-ico' in css_src and 'width: 52px; height: 52px' in css_src and 'width: 58px; height: 58px' in css_src and 'cr-ico-piece' in css_src),
    'css_locked_color': ('#menu .bag-skin.locked .bs-swatch img.bs-thumb { filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.45)); opacity: 1; }' in css_src),
    'css_bright_swatch': ('color-mix(in srgb, var(--gc, #9fd0ff) 14%, #f2faff)' in css_src),
}
check('Z4 평면 SVG 파츠 아이콘 완전 제거 — partIconSvg/partIconColors 0 · partIconImg/partIconSrc → ./assets/parts/{skinId}_{part}.webp?v=1.29.00 · 가방(.bpr-ico 52px)·상점(.kcd-ico3d 58px)·상자 파츠 카드(.cr-ico-piece 52px) · app.min 번들 포함 · 잠금 회색 필터 제거 · 밝은 등급별 스와치', all(z4.values()), z4)

# Z5 sw.js
z5 = {
    'src_parts': ssw.count("'./assets/parts/") == 172, 'repo_parts': rsw.count("'./assets/parts/") == 172,
    'dist_parts': dsw.count("'./assets/parts/") == 172,
    'src_rackets': ssw.count("'./assets/rackets/") >= 43, 'repo_rackets': rsw.count("'./assets/rackets/") >= 43,
    'dist_ver': "const VERSION = '1.29.00';" in dsw, 'src_ver': "const VERSION = '1.29.00';" in ssw, 'repo_ver': "const VERSION = '1.29.00';" in rsw,
}
check('Z5 sw.js — 독립 앱(src·dist)·저장소 원본 모두 파츠 172장 + 라켓 43장 캐시 목록 · VERSION 1.29.00', all(z5.values()), z5)

# Z6 i18n '#' 수정 정적
dict_body = i18n_src[i18n_src.index('var DICT = {'):i18n_src.index('\n};\n\n  var HANGUL')]
bad_tpl = []
for ln in dict_body.split('\n'):
    m = re.match(r'^\s*("(?:[^"\\]|\\.)*")\s*:\s*("(?:[^"\\]|\\.)*")\s*,?\s*$', ln)
    if not m:
        continue
    k = json.loads(m.group(1)); v = json.loads(m.group(2))
    if '#' in v and not re.search(r'\d', k):
        bad_tpl.append(k)
z6 = {
    'dictVal': 'function dictVal(key)' in i18n_src and 'if (e.indexOf(\'#\') >= 0 && /\\d/.test(key)) return fill(e, key);' in i18n_src,
    'apply_key_uses': i18n_src.count('= dictVal(v)') == 5 and 'var a = DICT[v]' not in i18n_src,
    't_uses': 'if (has(DICT, base)) out = dictVal(base);' in i18n_src,
    'lookup_uses': 'return dictVal(s);' in i18n_src,
    'sub_short': '"1/5 조 도전": "#/5",' in i18n_src,
    'boss_btn': '"도전 버튼": "Boss",' in i18n_src and '<b data-i18n="도전 버튼">도전</b>' in idx_s and 'data-i18n="도전 버튼"' in idx_d,
    'no_bad_tpl': not bad_tpl,
    'dist_i18n': ('"#/5"' in i18n_min and 'Boss' in i18n_min),
}
check('Z6 i18n \'#\' 수정 — dictVal() 경유 5속성(data-i18n*)·t·lookup · "1/5 조 도전"→"#/5" · "도전 버튼"→"Boss"(index data-i18n) · 숫자 없는 키에 # 템플릿 %d · dist i18n.min 반영' % len(bad_tpl),
      all(z6.values()), z6)


# Z7 / Z8 — 색 실측
def mean_rgb(path, amin=40):
    im = Image.open(path).convert('RGBA'); px = im.load(); w, h = im.size
    r = g = b = n = 0
    for y in range(h):
        for x in range(w):
            R, G, B, A = px[x, y]
            if A >= amin:
                r += R; g += G; b += B; n += 1
    return (r / n, g / n, b / n) if n else (0, 0, 0)


means = {sid: mean_rgb(os.path.join(full_dir, sid + '.webp')) for sid in skins}
hashes = {sid: hashlib.sha256(open(os.path.join(full_dir, sid + '.webp'), 'rb').read()).hexdigest() for sid in skins}
dists = [(math.dist(means[a], means[b]), a, b) for a, b in itertools.combinations(skins, 2)]
mind = min(dists)
chroma = {sid: max(means[sid]) - min(means[sid]) for sid in skins}
ncolor = sum(1 for v in chroma.values() if v >= 15)
def rgb(sid):
    return [round(v) for v in means[sid]]
ch = {
    'pink': means['cherryBlossom'][0] - means['cherryBlossom'][1] >= 25 and means['cherryBlossom'][0] - means['cherryBlossom'][2] >= 15,
    'gold': means['thunderGold'][0] - means['thunderGold'][2] >= 50 and means['thunderGold'][1] - means['thunderGold'][2] >= 40 and means['thunderGold'][0] >= 190,
    'blue': means['cobaltGlint'][2] - means['cobaltGlint'][0] >= 30 and means['cobaltGlint'][2] >= means['cobaltGlint'][1],
    'navy': means['navyMat'][2] - means['navyMat'][0] >= 30,
    'red': means['blazeRed'][0] - means['blazeRed'][1] >= 50 and means['blazeRed'][0] - means['blazeRed'][2] >= 60,
    'white': min(means['iceShard']) >= 180,
    'dark': max(means['darkOnyx']) <= 90,
}
check('Z7 스킨 색 차이 실측 — 43종 평균 RGB 모두 다름(최소 거리 %.1f · %s vs %s) · SHA256 43개 전부 다름 · 유채색(chroma≥15) %d/43종 · 체리 블라썸=핑크%s · 썬더 골드=골드%s · 코발트 글린트=파랑%s · 네이비 매트=파랑%s · 블레이즈 레드=빨강%s · 프로스트/성에=흰색%s · 다크 오닉스=검정%s' % (
    mind[0], mind[1], mind[2], ncolor, rgb('cherryBlossom'), rgb('thunderGold'), rgb('cobaltGlint'), rgb('navyMat'), rgb('blazeRed'), rgb('iceShard'), rgb('darkOnyx')),
      mind[0] >= 2.0 and len(set(hashes.values())) == 43 and ncolor >= 36 and all(ch.values()),
      {'min_dist': round(mind[0], 1), 'min_pair': [mind[1], mind[2]], 'ncolor': ncolor, 'ch': ch, 'rgb': {k: rgb(k) for k in ('cherryBlossom', 'thunderGold', 'cobaltGlint', 'navyMat', 'blazeRed', 'iceShard', 'darkOnyx', 'ivoryPearl', 'moonSilver')}, 'chroma_lt15': sorted([k for k, v in chroma.items() if v < 15])})

pm = {sid: {p: mean_rgb(os.path.join(part_dir, sid + '_' + p + '.webp')) for p in PARTS} for sid in ('cherryBlossom', 'cobaltGlint', 'thunderGold', 'blazeRed')}
p_hash = {sid: [hashlib.sha256(open(os.path.join(part_dir, sid + '_' + p + '.webp'), 'rb').read()).hexdigest() for p in PARTS] for sid in skins}
all_part_hashes = [h for v in p_hash.values() for h in v]
z8 = {
    'uniq4': all(len(set(v)) == 4 for v in p_hash.values()),
    'cherry_frame_pink': pm['cherryBlossom']['frame'][0] - pm['cherryBlossom']['frame'][1] >= 15 and pm['cherryBlossom']['frame'][0] - pm['cherryBlossom']['frame'][2] >= 10,
    'cherry_grip_pink': pm['cherryBlossom']['grip'][0] > pm['cherryBlossom']['grip'][1] and pm['cherryBlossom']['grip'][0] > pm['cherryBlossom']['grip'][2],
    'cobalt_frame_blue': pm['cobaltGlint']['frame'][2] - pm['cobaltGlint']['frame'][0] >= 50,
    'gold_frame_gold': pm['thunderGold']['frame'][0] - pm['thunderGold']['frame'][2] >= 40 and pm['thunderGold']['frame'][1] - pm['thunderGold']['frame'][2] >= 30,
    'gold_grip_gold': pm['thunderGold']['grip'][0] - pm['thunderGold']['grip'][2] >= 60,
    'red_frame_red': pm['blazeRed']['frame'][0] - pm['blazeRed']['frame'][1] >= 50,
    'frame_diff_skins': len(set(p_hash[s][0] for s in skins)) >= 38,
    'n_unique_parts': len(set(all_part_hashes)),
}
check('Z8 파츠 클로즈업 색 실측 — 스킨별 4파츠 모두 서로 다른 이미지 · 체리 블라썸 프레임 %s(핑크)·그립 %s · 코발트 글린트 프레임 %s(파랑) · 썬더 골드 프레임 %s·그립 %s(골드) · 블레이즈 레드 프레임 %s · 172장 중 고유 %d장' % (
    [round(v) for v in pm['cherryBlossom']['frame']], [round(v) for v in pm['cherryBlossom']['grip']], [round(v) for v in pm['cobaltGlint']['frame']],
    [round(v) for v in pm['thunderGold']['frame']], [round(v) for v in pm['thunderGold']['grip']], [round(v) for v in pm['blazeRed']['frame']], z8['n_unique_parts']),
      all(z8.values()), z8)

# ============================================================
# W — Playwright
# ============================================================
try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ---------- 메인 컨텍스트 390×844 · ko ----------
        errs = []
        ctx, pg = new_page(br, 390, 844, BASE, errs)

        api_ico = pg.evaluate("() => window.__SR.partIcon('frame', 'cherryBlossom')")
        check('W0 파츠 아이콘 API — __SR.partIcon(frame, cherryBlossom) = 3D 클로즈업 <img> (assets/parts/cherryBlossom_frame.webp?v=1.29.00 · SVG 0)',
              ('<img' in api_ico and './assets/parts/cherryBlossom_frame.webp?v=1.29.00' in api_ico and '<svg' not in api_ico), {'html': api_ico[:200]})

        # W1 가방 스킨 목록(잠금 상태 → 전체 해금)
        pg.evaluate("() => window.__SR.ui.showPane('bag')")
        pg.wait_for_timeout(800)
        pg.evaluate("() => { const c = document.querySelector('[data-bagtab=\"codex\"]'); if (c) c.click(); }")
        pg.wait_for_timeout(700)
        locked = pg.evaluate("""() => { const c = document.querySelector('.bag-skin.locked .bs-swatch'); const im = document.querySelector('.bag-skin.locked .bs-swatch img.bs-thumb');
          return { cards: document.querySelectorAll('#bag-skins .bag-skin').length, locked: document.querySelectorAll('#bag-skins .bag-skin.locked').length,
            bgFilter: c ? getComputedStyle(c).filter : null, imgFilter: im ? getComputedStyle(im).filter : null }; }""")
        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.admin.grant('skins'); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const c = document.querySelector('[data-bagtab=\"codex\"]'); if (c) c.click(); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { document.querySelectorAll('#bag-skins img.bs-thumb').forEach(i => { i.loading = 'eager'; }); }")
        pg.evaluate(SCROLL_JS, 'bag-skins')
        pg.wait_for_timeout(1800)
        bag = pg.evaluate("""() => { const cards = [...document.querySelectorAll('#bag-skins .bag-skin')];
          const imgs = [...document.querySelectorAll('#bag-skins img.bs-thumb')];
          const bad = imgs.filter(i => !i.complete || i.naturalWidth !== 256 || i.naturalHeight !== 308).map(i => i.getAttribute('src'));
          const swatch = document.querySelector('#bag-skins .bag-skin .bs-swatch');
          return { cards: cards.length, imgs: imgs.length, bad, srcs: imgs.slice(0, 2).map(i => i.getAttribute('src')),
            bgOk: imgs.every(i => /assets\\/rackets\\/[A-Za-z0-9_]+\\.webp\\?v=1\\.29\\.00$/.test(i.getAttribute('src') || '')),
            lockFilter: document.querySelector('.bag-skin.locked') ? getComputedStyle(document.querySelector('.bag-skin.locked .bs-swatch')).filter : 'none',
            swatchBg: swatch ? getComputedStyle(swatch).backgroundImage.slice(0, 120) : '' }; }""")
        cap(pg, os.path.join(OUT, 'v12900-bag-skins-390.png'))
        ov1 = pg.evaluate(OVER_JS)
        w1 = (locked['cards'] == 43 and locked['locked'] == 43 and bag['cards'] == 43 and bag['imgs'] == 43 and not bag['bad'] and bag['bgOk']
              and 'grayscale' not in (locked['bgFilter'] or '') and 'grayscale' not in (locked['imgFilter'] or '')
              and 'radial-gradient' in bag['swatchBg'] and ov1['sw'] <= ov1['cw'])
        check('W1 가방 스킨 목록 43종 — 3D 풀샷 WebP(256×308) 43/43 로드 · 깨짐 0 · src=assets/rackets/{id}.webp?v=1.29.00 · 잠긴 카드 회색 필터 0(swatch=%s · img=%s) · 밝은 등급별 그라데이션 스와치 · 390 넘침 0 · 캡처 v12900-bag-skins-390.png' % (locked['bgFilter'], locked['imgFilter']),
              w1, {'locked': locked, 'bag': bag, 'over': ov1})

        # W2 체리 블라썸 파츠 4행
        pg.evaluate("() => { const c = document.querySelector('#bag-skins [data-skin=\"cherryBlossom\"]'); if (c) c.click(); }")
        pg.wait_for_timeout(600)
        pg.evaluate(SCROLL_JS, 'bag-skin-detail')
        pg.wait_for_timeout(1200)
        det = pg.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); if (!d) return { no: true };
          const rows = [...d.querySelectorAll('.bag-piece-row')].map(r => { const im = r.querySelector('.bpr-ico img.psi'); const ico = r.querySelector('.bpr-ico');
            const rb = ico ? ico.getBoundingClientRect() : { width: 0, height: 0 };
            return { piece: r.getAttribute('data-piece'), src: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0,
              box: [Math.round(rb.width), Math.round(rb.height)], svg: r.querySelectorAll('.bpr-ico svg').length }; });
          return { skin: d.getAttribute('data-detail-skin'), rows, svgAll: d.querySelectorAll('.bpr-ico svg').length }; }""")
        pg.evaluate(SCROLL_JS, 'bag-skin-detail')      # 이미지 로드로 행 높이가 커진 뒤 다시 하단까지 스크롤
        pg.wait_for_timeout(500)
        cap(pg, os.path.join(OUT, 'v12900-bag-parts-3d-390.png'))
        ov2 = pg.evaluate(OVER_JS)
        exp_srcs = ['./assets/parts/cherryBlossom_%s.webp?v=1.29.00' % p_ for p_ in PARTS]
        w2 = (det.get('skin') == 'cherryBlossom' and len(det['rows']) == 4 and [r['src'] for r in det['rows']] == exp_srcs
              and all(r['nw'] == 160 and r['box'][0] >= 44 and r['box'][1] >= 44 for r in det['rows']) and det['svgAll'] == 0 and ov2['sw'] <= ov2['cw'])
        check('W2 체리 블라썸 파츠 4행 = 실제 3D 클로즈업 WebP — 순서 %s · 160×160 로드 4/4 · 아이콘 상자 %spx(≥44) · 인라인 SVG 0 · 390 넘침 0 · 캡처 v12900-bag-parts-3d-390.png' % (
            [r['piece'].split(':')[1] for r in det['rows']], det['rows'][0]['box'][0] if det['rows'] else 0), w2, {'det': det, 'over': ov2})

        # W3 오늘의 상점 6칸
        pg.evaluate("() => { window.__SR.ui.showPane('play'); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => document.getElementById('chest-tab').click()")
        pg.wait_for_timeout(1000)
        shop = pg.evaluate("""() => { const cells = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')];
          const rows = cells.map(c => { const im = c.querySelector('.kcd-ico img.psi'); const ico = c.querySelector('.kcd-ico'); const rb = ico ? ico.getBoundingClientRect() : { width: 0, height: 0 };
            return { part: ico ? (ico.getAttribute('data-part') || '') : '', src: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0, box: [Math.round(rb.width), Math.round(rb.height)], svg: c.querySelectorAll('.kcd-ico svg').length }; });
          return { n: cells.length, rows, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        cap(pg, os.path.join(OUT, 'v12900-shop-parts-3d-390.png'))
        partRows = [r for r in shop['rows'] if r['src']]
        w3 = (shop['n'] == 6 and len(partRows) >= 3 and all(r['nw'] == 160 and r['box'][0] >= 44 for r in partRows)
              and all('/assets/parts/' in r['src'] and '?v=1.29.00' in r['src'] for r in partRows) and all(r['svg'] == 0 for r in shop['rows'])
              and shop['doc'][0] <= shop['doc'][1])
        check('W3 오늘의 상점 6칸 — 파츠 카드 %d칸이 3D 클로즈업 WebP(160 로드 · 상자 %spx ≥44) · 인라인 SVG 0 · 390 넘침 0 · 캡처 v12900-shop-parts-3d-390.png' % (
            len(partRows), partRows[0]['box'][0] if partRows else 0), w3, {'n': shop['n'], 'partRows': partRows, 'doc': shop['doc']})

        # W4 영문 로비 — '#' 0 · 잘림 0
        pg.evaluate("() => { window.__SR.ui.closeKeyChest && window.__SR.ui.closeKeyChest(); window.__SR.ui.showPane('play'); }")
        pg.wait_for_timeout(400)
        ko_lobby0 = pg.evaluate("() => document.getElementById('menu').innerText.replace(/\\s+/g, ' ').trim()")
        pg.evaluate("() => { window.__nav0 = performance.getEntriesByType('navigation').length; window.__alive = 'ok-' + Date.now(); window.I18N.setLang('en'); }")
        pg.wait_for_timeout(700)
        en = pg.evaluate("""() => { const b = document.getElementById('challenge-btn'); const rb = b.getBoundingClientRect();
          const kids = [...b.children].map(k => ({ t: k.innerText.trim(), sw: k.scrollWidth, cw: k.clientWidth, w: Math.round(k.getBoundingClientRect().width) }));
          const dock = [...document.querySelectorAll('.m-dock small, .m-dock b')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
          const dockClip = [...document.querySelectorAll('.m-dock .dock-item')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.innerText.replace(/\\s+/g, ' ').slice(0, 40));
          return { lang: window.I18N.getLang(), btn: b.innerText.replace(/\\s+/g, ' ').trim(), box: [Math.round(rb.width), Math.round(rb.height)],
            bsw: b.scrollWidth, bcw: b.clientWidth, kids, dock, dockClip,
            singles: document.querySelector('#home-tab small') ? document.querySelector('#home-tab small').innerText : '',
            shots: document.querySelector('#train-open small') ? document.querySelector('#train-open small').innerText : '' }; }""")
        hash_lobby = pg.evaluate(HASH_JS)
        left_en = pg.evaluate(LEFT_JS)
        cap(pg, os.path.join(OUT, 'v12900-lobby-en-fixed-390.png'))
        w4 = (en['lang'] == 'en' and en['singles'] == 'Singles 11 pts' and en['shots'] == '6 shot types'
              and en['btn'] == '🏆 Boss 1/5' and all(k['sw'] <= k['cw'] + 0 for k in en['kids']) and en['bsw'] <= en['bcw'] + 1
              and not [k for k in en['kids'] if k['t'] in ('Bat...', 'leag...')] and len(hash_lobby) == 0 and len(en['dockClip']) == 0)
        check('W4 영문 로비 — \'Singles 11 pts\' · \'6 shot types\'(# 잔존 0 · 실제 숫자 11/6 보존) · 도전 버튼 "%s"(자식 %s · 잘림 0) · 독 잘림 0 · 노출 텍스트 \'#\' %d건 · 캡처 v12900-lobby-en-fixed-390.png' % (
            en['btn'], [(k['t'], k['sw'], k['cw']) for k in en['kids']], len(hash_lobby)),
              w4, {'en': en, 'hash_lobby': hash_lobby, 'left_en': left_en[:4]})

        # EN 화면별 '#' 잔재 (상점 · 가방)
        pg.evaluate("() => document.getElementById('chest-tab').click()")
        pg.wait_for_timeout(900)
        hash_shop = pg.evaluate(HASH_JS)
        pg.evaluate("() => { window.__SR.ui.closeKeyChest && window.__SR.ui.closeKeyChest(); window.__SR.ui.showPane('bag'); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { const c = document.querySelector('[data-bagtab=\"codex\"]'); if (c) c.click(); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { const c = document.querySelector('#bag-skins [data-skin=\"cherryBlossom\"]'); if (c) c.click(); }")
        pg.wait_for_timeout(600)
        hash_bag = pg.evaluate(HASH_JS)

        # W5 ko 복귀 — 원문 100%
        pg.evaluate("() => { window.SR_ui_back && 0; window.__SR.ui.showPane('play'); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => window.I18N.setLang('ko')")
        pg.wait_for_timeout(600)
        ko2 = pg.evaluate("() => document.getElementById('menu').innerText.replace(/\\s+/g, ' ').trim()")
        st = pg.evaluate("() => ({ lang: window.I18N.getLang(), htmlLang: document.documentElement.lang, navs: performance.getEntriesByType('navigation').length, nav0: window.__nav0, alive: window.__alive, switches: window.I18N.stats().switches, dock: document.querySelector('#home-tab small').innerText })")
        w5 = (st['lang'] == 'ko' and st['htmlLang'] == 'ko' and st['navs'] == st['nav0'] and str(st['alive']).startswith('ok-') and st['switches'] == 2 and st['dock'] == '단식 11점' and ko2 == ko_lobby0)
        check('W5 ko→en→ko 무새로고침 회귀 — ko 로비 innerText 스냅샷 100%% 복원(%s) · navigation %d회 유지 · switches 2 · 독 "단식 11점" 복원 · EN 상점/가방 \'#\' 잔재 %d/%d건' % (
            '일치' if ko2 == ko_lobby0 else '불일치', st['navs'], len(hash_shop), len(hash_bag)),
              w5 and len(hash_shop) == 0 and len(hash_bag) == 0, {'st': st, 'hash_shop': hash_shop, 'hash_bag': hash_bag, 'koEq': ko2 == ko_lobby0})

        # W6 상자 보상 파츠 카드
        chest = pg.evaluate("""() => { const S = window.__SR;
          const r = { type: 'wood', coins: 60, skinKind: 'piece', skin: { id: 'cherryBlossom', pieceId: 'cherryBlossom:frame', pieceName: '체리 블라썸 프레임', partLabel: '프레임', name: '체리 블라썸', rarity: 'a', ownedParts: 0 } };
          S.ui.showChestReward(r); return S.ui._co ? S.ui._co.cards.map(c => ({ kind: c.kind, pieceId: c.pieceId || null })) : null; }""")
        for i in range(5):
            pg.wait_for_timeout(650)
            pg.evaluate("() => { try { window.__SR.ui.chestTap(); } catch (e) { return 0; } }")
        pg.wait_for_timeout(700)
        cw6 = pg.evaluate("""() => { const c = [...document.querySelectorAll('#chest-rewards .cr-card')].find(e => e.querySelector('.cr-ico-piece')); if (!c) return { no: true };
          const im = c.querySelector('.cr-ico-piece img'); const ico = c.querySelector('.cr-ico-piece'); const rb = ico.getBoundingClientRect();
          return { src: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0, box: [Math.round(rb.width), Math.round(rb.height)], svg: c.querySelectorAll('svg').length, txt: c.innerText.replace(/\\s+/g, ' ').trim().slice(0, 50) }; }""")
        cap(pg, os.path.join(SCR, 'v12900-chest-piece-390.png'))
        pg.evaluate("() => { const ok = document.getElementById('chest-ok'); if (ok) ok.click(); }")
        pg.wait_for_timeout(600)
        w6 = (not cw6.get('no') and cw6['src'] == './assets/parts/cherryBlossom_frame.webp?v=1.29.00' and cw6['nw'] == 160
              and cw6['box'][0] >= 48 and cw6['svg'] == 0 and '프레임' in cw6['txt'])
        check('W6 상자 보상 파츠 획득 카드 — 3D 클로즈업 WebP(assets/parts/cherryBlossom_frame.webp?v=1.29.00 · 160 로드 · 상자 %spx · SVG 0) · 카드 문구 "%s"' % (
            cw6['box'][0] if not cw6.get('no') else 0, cw6.get('txt', '')), w6, {'chest': chest, 'card': cw6})

        # W7 콘솔 오류 0
        check('W7 메인 컨텍스트(가방·파츠·상점·영문 로비·ko 복귀·상자 보상) 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:5])
        ctx.close()

        # ---------- 320×568 ----------
        errs2 = []
        ctx2, pg2 = new_page(br, 320, 568, BASE, errs2)
        pg2.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.admin.grant('skins'); S.ui.showPane('bag'); }")
        pg2.wait_for_timeout(800)
        pg2.evaluate("() => { const c = document.querySelector('[data-bagtab=\"codex\"]'); if (c) c.click(); }")
        pg2.wait_for_timeout(600)
        pg2.evaluate("() => { const c = document.querySelector('#bag-skins [data-skin=\"cherryBlossom\"]'); if (c) c.click(); }")
        pg2.wait_for_timeout(500)
        pg2.evaluate(SCROLL_JS, 'bag-skin-detail')
        pg2.wait_for_timeout(900)
        s320 = pg2.evaluate("""() => { const rows = [...document.querySelectorAll('#bag-skin-detail .bag-piece-row')].map(r => { const ico = r.querySelector('.bpr-ico'); const im = r.querySelector('.bpr-ico img.psi'); const rb = ico.getBoundingClientRect();
            return { box: Math.round(rb.width), nw: im ? im.naturalWidth : 0 }; });
          const doc = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          return { rows, doc }; }""")
        cap(pg2, os.path.join(SCR, 'v12900-bag-parts-320.png'))
        pg2.evaluate("() => { window.__SR.ui.showPane('play'); }")
        pg2.wait_for_timeout(300)
        pg2.evaluate("() => document.getElementById('chest-tab').click()")
        pg2.wait_for_timeout(900)
        sh320 = pg2.evaluate("""() => { const rows = [...document.querySelectorAll('#kc-daily-grid .kcd-ico')].map(ico => ({ box: Math.round(ico.getBoundingClientRect().width), img: !!ico.querySelector('img.psi'), nw: (ico.querySelector('img.psi') || {}).naturalWidth || 0 }));
          const doc = [document.documentElement.scrollWidth, document.documentElement.clientWidth]; return { rows, doc }; }""")
        cap(pg2, os.path.join(SCR, 'v12900-shop-320.png'))
        w8 = (len(s320['rows']) == 4 and all(r['box'] >= 40 and r['nw'] == 160 for r in s320['rows']) and s320['doc'][0] <= s320['doc'][1]
              and all((not r['img']) or (r['box'] >= 40 and r['nw'] == 160) for r in sh320['rows']) and sh320['doc'][0] <= sh320['doc'][1]
              and len(ERG(errs2)) == 0)
        check('W8 320×568 — 가방 파츠 아이콘 %s(≥40) · 160 로드 · 상점 파츠 아이콘 %s · 가로 넘침 0(가방 %s · 상점 %s) · 콘솔 오류 0' % (
            [r['box'] for r in s320['rows']], sorted(set(r['box'] for r in sh320['rows'] if r['img'])), s320['doc'], sh320['doc']), w8,
              {'bag': s320, 'shop': sh320, 'errs': ERG(errs2)[:4]})
        ctx2.close()
        br.close()
except Exception:
    import traceback
    traceback.print_exc()
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-400:])

# ---------- 캡처 확인 ----------
caps = ['v12900-bag-skins-390.png', 'v12900-bag-parts-3d-390.png', 'v12900-shop-parts-3d-390.png', 'v12900-lobby-en-fixed-390.png']
caps_det = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('B13 캡처 4장 저장(/workspace/downloads) — 가방 스킨 43종 · 가방 파츠 3D · 상점 파츠 3D · 영문 로비 수정', all(v > 20000 for v in caps_det.values()), caps_det)

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.00 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
if fails:
    print('FAILED:', fails)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12900.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if not fails else 1)
