# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.49 검증 — 일요일 마무리: 오프라인 1:1 토스트 줄바꿈(keep-all) · 공개 개인정보처리방침
(privacy.html) · Google Play 피처 그래픽 1024×500 · 그래픽/화질/사운드 헬스 체크.

  python3 test/verify-v12844.py [--live]
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9444
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12844&test=1'
    TAG = 'v12844-live'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12844' % PORT
    TAG = 'v12844'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:360] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12844' if not path.startswith('http') else '')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.headers.get('Content-Type', ''), r.read()
    except urllib.error.HTTPError as e:
        return e.code, '', b''


def rgb(s):
    m = re.match(r'rgba?\(([^)]+)\)', s or '')
    if not m:
        return None
    v = [float(x) for x in m.group(1).split(',')]
    return (v[0], v[1], v[2], v[3] if len(v) > 3 else 1.0)


def lum(c):
    def ch(x):
        x = x / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def contrast(fg, bg):
    """fg: (r,g,b[,a]) — a<1 이면 bg 위에 합성."""
    if len(fg) > 3 and fg[3] < 1:
        a = fg[3]
        fg = (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a))
    l1, l2 = lum(fg), lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


# ================= 정적 파일 (브라우저 밖) =================
st_i, _, html_b = get('index.html')
html = html_b.decode('utf-8', 'replace')
check('A1 index v1.28.49 + ?v=1.28.49 · 이전 ?v=1.28.43 없음',
      st_i == 200 and 'v1.28.49' in html and '?v=1.28.49' in html and '?v=1.28.43' not in html and '?v=1.28.42' not in html,
      {'http': st_i, 'n44': html.count('1.28.49')})
st_p, _, pkg_b = get('package.json')
pkg = pkg_b.decode('utf-8', 'replace')
check('A2 package.json 1.28.49', st_p == 200 and '"version": "1.28.49"' in pkg, {'http': st_p})
check('A3 index 경기 설정 하단 privacy.html 링크 (.setup-legal · target=_blank · rel=noopener)',
      'class="setup-legal"' in html and 'href="./privacy.html"' in html and 'rel="noopener"' in html and '개인정보처리방침' in html,
      {'setupLegal': 'class="setup-legal"' in html})

st_c, _, css_b = get('css/style.css')
css = css_b.decode('utf-8', 'replace')
tw = css[css.find('#toast.wrap'):css.find('#toast.wrap') + 760] if '#toast.wrap' in css else ''
st_o, _, on_b = get('js/online.js')
onjs = on_b.decode('utf-8', 'replace')
msg_m = re.search(r"_offlineGuard\(\)\s*\{[^}]*toast\('([^']+)'\)", onjs)
off_msg = msg_m.group(1) if msg_m else ''
check('A4 토스트 CSS keep-all·overflow-wrap·max-content·pre-line + 360px 이하 11px · online.js 두 줄 메시지(\\n)',
      'word-break: keep-all' in tw and 'overflow-wrap: break-word' in tw and 'width: max-content' in tw and 'white-space: pre-line' in tw
      and '@media (max-width: 360px)' in css and 'font-size: 11px' in css and '\\n' in off_msg and '오프라인 상태예요.' in off_msg,
      {'tw': len(tw), 'msg': off_msg[:60]})

# ---- privacy.html ----
st_pr, ct_pr, pr_b = get('privacy.html')
pr = pr_b.decode('utf-8', 'replace')
pr_scripts = len(re.findall(r'<script\b', pr))
ext_src = re.findall(r'(?:src|href)="(?!#)([^"]+)"', pr)
ext_remote = [u for u in ext_src if u.startswith('http')]
ext_other = [u for u in ext_src if not u.startswith('http') and not u.startswith('./')]
check('B1 privacy.html HTTP 200 · text/html · 스크립트 0 · 외부 리소스 없음(원격은 참고 링크 2개만)',
      st_pr == 200 and 'text/html' in ct_pr and pr_scripts == 0 and not ext_other
      and sorted(ext_remote) == sorted(['https://supabase.com/privacy', 'https://github.com/csw42060713-byte/csw42060713-byte.github.io/issues']),
      {'http': st_pr, 'ct': ct_pr, 'scripts': pr_scripts, 'remote': ext_remote, 'other': ext_other})
need_pr = ['개인정보처리방침', 'smashrally3d.save.v1', 'localStorage', 'wss://mwgpakntlollndfluwgg.supabase.co/realtime/v1/websocket',
           'Supabase', '쿠키', '광고', '분석', '2026-12-27', 'v1.28.49', 'lang="en"', 'English summary', 'href="./"', 'issues',
           '만 14세 미만', '초대 링크', 'Cache Storage']
miss_pr = [s for s in need_pr if s not in pr]
check('B2 privacy.html 필수 내용(로컬 저장 키 · Supabase 중계 · 쿠키/광고/분석 없음 · 아동 · 시행일 · 영문 요약 · 뒤로가기 · 문의)',
      not miss_pr, {'missing': miss_pr, 'bytes': len(pr_b)})
check('B3 privacy.html 실존 선수 이름 없음 · 외부 글꼴/이미지/CDN 없음',
      not re.search(r'김원호|안세영|서승재|전혜진|최솔규|김소영|공희용', pr) and 'fonts.googleapis' not in pr and 'gstatic' not in pr
      and 'cdn.jsdelivr' not in pr and 'unpkg.com' not in pr and '<img' in pr and pr.count('<img') == 1,
      {'bytes': len(pr_b), 'imgs': pr.count('<img')})

# ---- sw.js ----
st_sw, ct_sw, sw_b = get('sw.js')
sw = sw_b.decode('utf-8', 'replace')
check('C1 sw.js HTTP 200 · VERSION 1.28.49 · 캐시 smash-rally-3d-v1.28.49 · SHELL 에 ./privacy.html 포함',
      st_sw == 200 and "VERSION = '1.28.49'" in sw and "'smash-rally-3d-v' + VERSION" in sw and "'./privacy.html'" in sw
      and 'url.pathname.slice(scopePath.length)' in sw and 'supabase' in sw,
      {'http': st_sw, 'bytes': len(sw_b)})

# ---- 헬스 체크: 소스 설정 ----
st_m, _, main_b = get('js/main.js')
mainjs = main_b.decode('utf-8', 'replace')
st_ct, _, court_b = get('js/court.js')
courtjs = court_b.decode('utf-8', 'replace')
st_au, _, au_b = get('js/audio.js')
aujs = au_b.decode('utf-8', 'replace')
src_ok = {
    'antialias': 'antialias: !PERF' in mainjs,
    'shadowMap': 'renderer.shadowMap.enabled = !PERF' in mainjs and 'THREE.PCFShadowMap' in mainjs,
    'dprCap': 'window.devicePixelRatio || 1,' in mainjs and '? 1.5 : 2.0' in mainjs.replace('\n', ' '),
    'dprMin': 'const DPR_MIN = 1.1;' in mainjs and 'Math.max(DPR_MIN, dprNow - 0.25)' in mainjs,
    'lineOffset': 'polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1' in courtjs,
    'tapeOffset': courtjs.count('polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1') >= 2,
}
check('H1 화질 설정: antialias · PCF 그림자맵 · DPR 상한 2.0/1.5 · 하한 1.1 · 코트 라인·네트 테이프 polygonOffset',
      all(src_ok.values()), src_ok)

# 사운드: 마스터 1.4 → 1/3 → tanh 소프트 클리퍼(피크 0.88 상한) — 디지털 클리핑(>1.0) 없음
import math
peak = 0.88 * math.tanh(3 * 1.0) / math.tanh(3)
au_ok = {'master': 'const MASTER_GAIN = 1.4;' in aujs, 'pre': 'pre.gain.value = 1 / 3;' in aujs,
         'shaper': 'curve[i] = 0.88 * Math.tanh(3 * x) / norm;' in aujs, 'peak': round(peak, 4)}
check('H2 사운드 클리핑 점검: 마스터 1.4 → 1/3 → tanh 소프트 클리퍼 · 커브 최대 0.88 (< 1.0, 클리핑 불가)',
      au_ok['master'] and au_ok['pre'] and au_ok['shaper'] and peak <= 0.9, au_ok)

# ---- 피처 그래픽 (실파일) ----
fg_path = os.path.join(ROOT, 'store', 'play-feature-1024x500.png')
fg_dl = os.path.join(OUT, 'v12844-play-feature-1024x500.png')
fg_ok = False
fg_info = {}
try:
    fg_im = Image.open(fg_path)
    fg_info = {'size': list(fg_im.size), 'mode': fg_im.mode, 'bytes': os.path.getsize(fg_path)}
    h1 = hashlib.sha256(open(fg_path, 'rb').read()).hexdigest()[:16]
    h2 = hashlib.sha256(open(fg_dl, 'rb').read()).hexdigest()[:16] if os.path.exists(fg_dl) else None
    st_fg, ct_fg, fg_b = get('store/play-feature-1024x500.png')
    fg_info.update({'http': st_fg, 'ct': ct_fg, 'same': h1 == h2, 'sha': h1})
    fg_ok = (fg_im.size == (1024, 500) and fg_im.mode == 'RGB' and fg_info['bytes'] >= 100000
             and st_fg == 200 and ct_fg.startswith('image/png') and h1 == h2)
except Exception as e:
    fg_info['error'] = str(e)
check('D1 피처 그래픽 store/play-feature-1024x500.png = 실픽셀 (1024,500) · RGB 24비트(알파 없음) · downloads 사본 동일 · HTTP 200 image/png',
      fg_ok, fg_info)

# 픽셀 검수: 왼쪽 타이틀(밝은 흰 글씨 vs 어두운 코트 그린) · 오른쪽 장면(색 다양) · 중앙 여백(어두운 그라데이션)
try:
    im = fg_im.convert('RGB')
    px = im.load()
    def avg_region(x0, y0, x1, y1):
        s = [0, 0, 0]; n = 0
        for y in range(y0, y1, 3):
            for x in range(x0, x1, 3):
                r, g, b = px[x, y]; s[0] += r; s[1] += g; s[2] += b; n += 1
        return [round(v / n) for v in s]
    title = avg_region(58, 120, 390, 250)
    left_bg = avg_region(0, 420, 40, 500)
    scene = avg_region(620, 200, 1000, 480)
    center = avg_region(430, 60, 512, 440)
    bright = sum(1 for y in range(120, 250, 2) for x in range(58, 390, 2) if sum(px[x, y]) / 3 > 200)
    colors = len(set(px[x, y] for y in range(150, 480, 4) for x in range(640, 1020, 4)))
    fg_px_ok = (sum(title) / 3 > 110 and sum(left_bg) / 3 < 45 and sum(scene) / 3 > 90 and bright > 800 and colors > 600
                and sum(center) / 3 < 90)
    check('D2 피처 그래픽 픽셀 검수: 타이틀 대비(밝은 글자 %d px) · 왼쪽 딥 그린 · 중앙 어두운 여백 · 오른쪽 3D 장면 다색(%d색)' % (bright, colors),
          fg_px_ok, {'title': title, 'leftBg': left_bg, 'center': center, 'scene': scene, 'bright': bright, 'colors': colors})
except Exception as e:
    check('D2 피처 그래픽 픽셀 검수', False, str(e))

# ---- 화면 크기별 상수 ----
TOAST_JS = """() => {
  const t = document.getElementById('toast');
  const cs = getComputedStyle(t);
  const r = t.getBoundingClientRect();
  const txt = t.textContent, node = t.firstChild;
  const rg = document.createRange(); const chars = [];
  for (let i = 0; i < txt.length; i++) {
    rg.setStart(node, i); rg.setEnd(node, i + 1);
    const b = rg.getBoundingClientRect();
    chars.push({ i, c: txt[i], y: b.top, x: b.left, right: b.right, bottom: b.bottom });
  }
  const breaks = [];
  for (let i = 1; i < chars.length; i++) {
    const a = chars[i - 1], b = chars[i];
    if (!a.c.trim() || !b.c.trim()) continue;
    if (Math.abs(a.y - b.y) > 3) breaks.push(a.c + '|' + b.c);
  }
  const groups = [];
  chars.forEach(ch => { if (!ch.c.trim()) return; let g = groups.find(l => Math.abs(l.y - ch.y) <= 3); if (!g) { g = { y: ch.y, text: '' }; groups.push(g); } g.text += ch.c; });
  const maxRight = Math.max.apply(null, chars.map(c => c.right));
  return { txt, shown: t.classList.contains('show'), wrap: t.classList.contains('wrap'), lobbyOpen: !document.getElementById('online').classList.contains('hidden'),
    rect: { l: +r.left.toFixed(1), r: +r.right.toFixed(1), t: +r.top.toFixed(1), b: +r.bottom.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) },
    vw: innerWidth, vh: innerHeight, lines: groups.map(g => g.text), breaks,
    wordBreak: cs.wordBreak, overflowWrap: cs.overflowWrap, whiteSpace: cs.whiteSpace, width: cs.width, maxWidth: cs.maxWidth,
    fontSize: cs.fontSize, color: cs.color, bg: cs.backgroundColor, maxRight: +maxRight.toFixed(1) };
}"""

PRIV_JS = """() => {
  const de = document.documentElement;
  const wide = [];
  document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > de.clientWidth + 0.5 || r.left < -0.5)) wide.push(e.tagName + '.' + (e.className || '')); });
  const cs = (sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); return { color: c.color, bg: c.backgroundColor, fs: c.fontSize }; };
  return { title: document.title, h1: (document.querySelector('h1') || {}).textContent,
    h2: [...document.querySelectorAll('h2')].map(h => h.textContent.trim()),
    sections: document.querySelectorAll('main section').length,
    overflow: de.scrollWidth - de.clientWidth, wide: wide.slice(0, 6), scrollH: de.scrollHeight,
    body: cs('body'), h1c: cs('.hero h1'), eyebrow: cs('.hero .eyebrow'), meta: cs('.hero .meta'), sumb: cs('.summary b'),
    sub: cs('.sub'), link: cs('#contact a'), note: cs('.note'), warn: cs('.note.warn'), dt: cs('.facts dt'), pill: cs('.pill-row li'),
    back: cs('.back'), en: cs('.en p') };
}"""

errors = []
warnings = []


def hook(pg, bucket=None):
    bucket = errors if bucket is None else bucket
    pg.on('console', lambda m: bucket.append('console: ' + m.text) if m.type == 'error' else (warnings.append('warn: ' + m.text) if re.search(r'GL_INVALID|GL error|context lost|CONTEXT_LOST|WebGL: INVALID|webgl.*error', m.text, re.I) and 'ReadPixels' not in m.text else None))
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)))


def new_ctx(b, w=390, h=844, dsf=1.5, mobile=True):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, is_mobile=mobile, has_touch=True, locale='ko-KR')
    c.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    return c


toast390 = {}
toast320 = {}
sw_info = {}
cache_info = {}
health = {}
priv390 = {}
priv320 = {}

with sync_playwright() as p:
    b = P.launch(p)

    # ======================= 390×844 (dsf 1.5) =======================
    ctx = new_ctx(b, 390, 844, 1.5)
    pg = ctx.new_page()
    hook(pg)
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)

    sw_info = pg.evaluate("""async () => {
      const reg = await Promise.race([navigator.serviceWorker.ready, new Promise((_, rej) => setTimeout(() => rej(new Error('sw-ready-timeout')), 20000))]);
      const t0 = Date.now(); while (!navigator.serviceWorker.controller && Date.now() - t0 < 8000) await new Promise(r => setTimeout(r, 100));
      return { scope: reg.scope, active: !!(reg.active), state: reg.active && reg.active.state, controller: !!navigator.serviceWorker.controller, script: reg.active && reg.active.scriptURL };
    }""")
    check('E1 Service Worker 등록·활성(activated)·페이지 제어(controller) · scope /',
          sw_info.get('active') and sw_info.get('state') == 'activated' and sw_info.get('controller')
          and str(sw_info.get('script', '')).endswith('/sw.js') and str(sw_info.get('scope', '')).endswith('/'), sw_info)

    cache_info = pg.evaluate("""async () => {
      const keys = await caches.keys(); const name = keys.find(k => k === 'smash-rally-3d-v1.28.49');
      if (!name) return { keys };
      const c = await caches.open(name); const reqs = (await c.keys()).map(r => r.url);
      return { keys, name, count: reqs.length, urls: reqs };
    }""")
    urls = cache_info.get('urls', [])
    shell_n = sw.split('const SHELL = [')[1].split('];')[0].count("'./")
    absent = [n for n in ['index.html', 'privacy.html', 'manifest.webmanifest', 'css/style.css?v=1.28.49', 'js/main.js?v=1.28.49',
                          'js/online.js?v=1.28.49', 'vendor/three.module.js?v=1.28.49', 'icons/icon-192.png'] if not any(u.endswith('/' + n) for u in urls)]
    ext = [u for u in urls if 'supabase' in u or not u.startswith(ORIGIN)]
    check('E2 캐시 smash-rally-3d-v1.28.49 = 앱 셸 %d개(privacy.html 포함) · 외부/supabase 캐시 0 · 이전 캐시 삭제' % shell_n,
          cache_info.get('name') == 'smash-rally-3d-v1.28.49' and not absent and len(ext) == 0
          and cache_info.get('count', 0) == shell_n and len(cache_info.get('keys', [])) == 1,
          {'count': cache_info.get('count'), 'shell': shell_n, 'absent': absent, 'external': ext[:3], 'keys': cache_info.get('keys')})

    # 헬스 수치 (3D 캔버스·DPR·그림자·드로우콜·삼각형)
    health = pg.evaluate("""() => { const S = window.__SR; const cv = document.getElementById('scene');
      const pc = S.pace(); const pf = S.perf();
      return { dpr: pc.dpr, shadowOff: pc.shadowOff, frameMs: pc.frameMs, calls: pf.calls, tris: pf.tris, geoms: pf.geoms, tex: pf.tex,
               canvas: [cv.width, cv.height], css: [cv.clientWidth, cv.clientHeight], dprDevice: devicePixelRatio, cores: navigator.hardwareConcurrency }; }""")
    check('H3 런타임 화질: DPR %.2f (1.1 ≤ dpr ≤ 2.0) · 그림자 ON(shadowOff false) · 드로우콜 ≤ 345 · 삼각형 ≤ 175000' % health['dpr'],
          1.1 <= health['dpr'] <= 2.0 and health['shadowOff'] is False and health['calls'] <= 345 and health['tris'] <= 175000
          and health['canvas'][0] == round(390 * health['dpr']), health)

    # ---- 오프라인 새로고침 → 1:1 안내 토스트 (390×844) ----
    ctx.set_offline(True)
    pg.wait_for_timeout(200)
    err0 = len(errors)
    reloaded = False
    try:
        pg.reload(wait_until='load', timeout=45000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        reloaded = True
    except Exception as e:
        errors.append('offline-reload: ' + str(e))
    pg.wait_for_timeout(500)
    off = pg.evaluate("""() => { const S = window.__SR; const cv = document.getElementById('scene'); const m = document.getElementById('menu');
      return { onLine: navigator.onLine, menu: !!m && !m.classList.contains('hidden'), cw: cv.clientWidth, ch: cv.clientHeight,
               sub: (document.querySelector('#online-duel-btn small') || {}).textContent, ctrl: !!navigator.serviceWorker.controller,
               ver: (document.querySelector('.m-foot') || {}).textContent || '', start: !!document.getElementById('start-btn') }; }""")
    check('F1 오프라인 새로고침 → 부팅 · 메뉴 · 3D 캔버스 390×844 · 1:1 탭 "오프라인" · v1.28.49 · SW 제어 유지',
          reloaded and off['menu'] and off['onLine'] is False and off['sub'] == '오프라인' and off['ctrl']
          and off['cw'] == 390 and off['ch'] == 844 and 'v1.28.49' in off['ver'] and off['start'], off)
    pg.evaluate("() => { const S = window.__SR; S.step(0.15); S.render(); }")
    pg.wait_for_timeout(120)
    pg.click('#online-duel-btn')
    pg.wait_for_timeout(350)
    toast390 = pg.evaluate(TOAST_JS)
    try:
        pg.screenshot(path=os.path.join(OUT, 'v12844-offline-duel-toast-390.png'))
    except Exception as e:
        errors.append('shot390: ' + str(e))
    cont390 = contrast(rgb(toast390['color']), tuple([v * 0.97 for v in (255, 255, 255)]))  # 흰 97% 를 최악(검정) 위에 합성
    check('F2 390×844 오프라인 1:1 클릭 → 로비 안 열림 · 두 줄 토스트 · 단어 중간 끊김 0 · keep-all/break-word · 뷰포트 안',
          (not toast390['lobbyOpen']) and toast390['shown'] and toast390['wrap'] and len(toast390['lines']) == 2 and not toast390['breaks']
          and toast390['wordBreak'] == 'keep-all' and toast390['overflowWrap'] == 'break-word' and toast390['whiteSpace'] == 'pre-line'
          and toast390['rect']['l'] >= 0 and toast390['rect']['r'] <= toast390['vw'] + 0.5 and toast390['maxRight'] <= toast390['rect']['r'] + 0.5,
          {k: toast390[k] for k in ('lines', 'breaks', 'rect', 'wordBreak', 'overflowWrap', 'width', 'maxWidth', 'fontSize')})
    check('F3 토스트 명암 대비 %.2f:1 (≥ 4.5) · 글자색 %s · 배경 흰 97%%' % (cont390, toast390['color']),
          cont390 >= 4.5, {'contrast': cont390, 'color': toast390['color'], 'bg': toast390['bg']})
    check('F4 오프라인 새로고침·1:1 클릭 콘솔/페이지 예외 0', len(errors) == err0, errors[err0:err0 + 3])

    # ---- 오프라인에서도 privacy.html 이 SW 캐시로 열림 (navigate 라우팅) ----
    priv_off = {}
    try:
        pg.goto(ORIGIN + 'privacy.html?nc=offline', wait_until='load', timeout=30000)
        pg.wait_for_timeout(200)
        priv_off = pg.evaluate("() => ({ title: document.title, h1: (document.querySelector('h1') || {}).textContent, ctrl: !!navigator.serviceWorker.controller, h2: document.querySelectorAll('h2').length })")
    except Exception as e:
        errors.append('offline-privacy: ' + str(e))
    check('F5 오프라인 상태에서도 privacy.html 이 캐시에서 열림(게임 index.html 이 아니라 개인정보처리방침) · h2 9개 · SW 제어',
          priv_off.get('h1') == '개인정보처리방침' and '개인정보처리방침' in priv_off.get('title', '') and priv_off.get('ctrl') and priv_off.get('h2', 0) >= 9,
          priv_off)

    # ---- 온라인 복귀 → 1:1 로비 정상 ----
    ctx.set_offline(False)
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    sub_on = pg.evaluate("() => (document.querySelector('#online-duel-btn small') || {}).textContent")
    pg.click('#online-duel-btn')
    pg.wait_for_timeout(250)
    lobby_open = pg.evaluate("() => !document.getElementById('online').classList.contains('hidden')")
    if lobby_open:
        pg.click('#oc-close')
        pg.wait_for_timeout(150)
    check('F6 온라인 복귀 → 1:1 탭 "실시간" · 클릭 시 기존 로비 정상', sub_on == '실시간' and lobby_open, {'sub': sub_on, 'lobby': lobby_open})

    # ---- 설정 시트 privacy 링크 → 새 창에서 개인정보처리방침(SW 라우팅 확인) ----
    link_info = {}
    try:
        pg.click('#m-settings')
        pg.wait_for_timeout(300)
        link_info = pg.evaluate("""() => { const a = document.querySelector('.setup-legal a'); if (!a) return { missing: true };
          const r = a.getBoundingClientRect(); const c = getComputedStyle(a);
          return { text: a.textContent.trim(), href: a.getAttribute('href'), target: a.target, w: Math.round(r.width), h: Math.round(r.height), color: c.color, fs: c.fontSize }; }""")
        with ctx.expect_page(timeout=15000) as pi:
            pg.click('.setup-legal a')
        pp = pi.value
        pp.wait_for_load_state('load', timeout=30000)
        pp.wait_for_timeout(200)
        link_info['popup'] = pp.evaluate("() => ({ title: document.title, h1: (document.querySelector('h1') || {}).textContent })")
        pp.close()
    except Exception as e:
        link_info['error'] = str(e)
    check('F7 경기 설정 하단 "개인정보처리방침 ↗" 링크 · 탭 높이 ≥ 28 · 클릭 시 개인정보처리방침 페이지가 새 창에서 열림(SW navigate 라우팅 정상)',
          link_info.get('href') == './privacy.html' and link_info.get('target') == '_blank' and link_info.get('h', 0) >= 28
          and (link_info.get('popup') or {}).get('h1') == '개인정보처리방침', link_info)
    try:
        pg.click('#setup-close')
        pg.wait_for_timeout(120)
    except Exception:
        pass

    # ---- 사운드 런타임: 첫 사용자 제스처(시합 시작)로 AudioContext 잠금 해제 · 마스터 gain 1.4 ----
    aud = {}
    try:
        pg.click('#start-btn')
        pg.wait_for_timeout(450)
        aud = pg.evaluate("() => window.__SR.audio()")
        pg.evaluate("() => { try { window.__SR.toMenu(); } catch (e) {} }")
        pg.wait_for_timeout(200)
    except Exception as e:
        errors.append('audio: ' + str(e))
    check('H2b 사운드 런타임: 시합 시작 클릭 → AudioContext running · 마스터 gain 1.4 · 예외 0',
          aud.get('ctx') == 'running' and abs((aud.get('gain') or 0) - 1.4) < 0.01 and aud.get('muted') is False, aud)

    # ---- privacy.html 390×844 (온라인 · 직접 로드) ----
    pp2 = ctx.new_page()
    hook(pp2)
    errp = len(errors)
    rp = pp2.goto(ORIGIN + 'privacy.html', wait_until='load', timeout=30000)
    pp2.wait_for_timeout(250)
    priv390 = pp2.evaluate(PRIV_JS)
    pp2.screenshot(path=os.path.join(OUT, 'v12844-privacy-mobile.png'))
    pp2.screenshot(path=os.path.join(OUT, 'v12844-privacy-mobile-full.png'), full_page=True)
    priv_contrast = {
        'body': contrast(rgb(priv390['body']['color']), (242, 247, 244)),
        'h1(hero)': contrast(rgb(priv390['h1c']['color']), (11, 31, 26)),
        'eyebrow': contrast(rgb(priv390['eyebrow']['color']), (11, 31, 26)),
        'meta(hero)': contrast(rgb(priv390['meta']['color']), (11, 31, 26)),
        'summary b': contrast(rgb(priv390['sumb']['color']), (255, 255, 255)),
        'sub': contrast(rgb(priv390['sub']['color']), (255, 255, 255)),
        'link': contrast(rgb(priv390['link']['color']), (255, 255, 255)),
        'note': contrast(rgb(priv390['note']['color']), (238, 246, 236)),
        'note warn': contrast(rgb(priv390['warn']['color']), (255, 248, 230)),
        'facts dt': contrast(rgb(priv390['dt']['color']), (255, 255, 255)),
        'pill': contrast(rgb(priv390['pill']['color']), (255, 255, 255)),
        'back btn': contrast(rgb(priv390['back']['color']), (11, 31, 26)),
    }
    min_c = min(priv_contrast.values())
    check('G1 privacy.html 390×844: HTTP %s · 콘솔/페이지 예외 0 · 가로 넘침 %dpx · 넘친 요소 %d · h2 %d개 · 캡처 2장' %
          (rp.status, priv390['overflow'], len(priv390['wide']), len(priv390['h2'])),
          rp.status == 200 and len(errors) == errp and priv390['overflow'] == 0 and not priv390['wide'] and len(priv390['h2']) >= 9
          and priv390['h1'] == '개인정보처리방침', {'overflow': priv390['overflow'], 'wide': priv390['wide'], 'h2': priv390['h2'], 'scrollH': priv390['scrollH']})
    check('G2 privacy.html 명암 대비 전 항목 ≥ 4.5:1 (최솟값 %.2f:1)' % min_c, min_c >= 4.5, priv_contrast)
    pp2.close()
    ctx.close()

    # ======================= 320×568 (dsf 1.5) — 오프라인 토스트·privacy =======================
    ctx3 = new_ctx(b, 320, 568, 1.5)
    pg3 = ctx3.new_page()
    hook(pg3)
    pg3.goto('http://127.0.0.1:%d/?test=1&nc=12844s' % PORT if not args.live else ORIGIN + '?nocache=12844s&test=1',
             wait_until='load', timeout=60000)
    pg3.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg3.evaluate("""async () => { await Promise.race([navigator.serviceWorker.ready, new Promise(r => setTimeout(r, 15000))]);
          const t0 = Date.now(); while (!navigator.serviceWorker.controller && Date.now() - t0 < 8000) await new Promise(r => setTimeout(r, 100)); }""")
    except Exception:
        pass
    pg3.wait_for_timeout(300)
    ctx3.set_offline(True)
    pg3.wait_for_timeout(200)
    err320 = len(errors)
    ok320 = False
    try:
        pg3.reload(wait_until='load', timeout=45000)
        pg3.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        ok320 = True
    except Exception as e:
        errors.append('offline320: ' + str(e))
    pg3.wait_for_timeout(500)
    pg3.evaluate("() => { const S = window.__SR; S.step(0.15); S.render(); }")
    pg3.wait_for_timeout(120)
    pg3.click('#online-duel-btn')
    pg3.wait_for_timeout(350)
    toast320 = pg3.evaluate(TOAST_JS)
    try:
        pg3.screenshot(path=os.path.join(OUT, 'v12844-offline-duel-toast-320.png'))
    except Exception as e:
        errors.append('shot320: ' + str(e))
    cont320 = contrast(rgb(toast320['color']), tuple([v * 0.97 for v in (255, 255, 255)]))
    check('F8 320×568 오프라인 1:1 토스트: 두 줄 · 단어 중간 끊김 0 · keep-all · 뷰포트 안 · 대비 %.2f:1' % cont320,
          ok320 and (not toast320['lobbyOpen']) and toast320['shown'] and toast320['wrap'] and len(toast320['lines']) == 2 and not toast320['breaks']
          and toast320['wordBreak'] == 'keep-all' and toast320['rect']['l'] >= 0 and toast320['rect']['r'] <= toast320['vw'] + 0.5
          and toast320['maxRight'] <= toast320['rect']['r'] + 0.5 and cont320 >= 4.5 and len(errors) == err320,
          {'lines': toast320['lines'], 'breaks': toast320['breaks'], 'rect': toast320['rect'], 'fontSize': toast320['fontSize'], 'contrast': cont320})
    # 320 privacy
    ctx3.set_offline(False)
    pp3 = ctx3.new_page()
    hook(pp3)
    errp3 = len(errors)
    rp3 = pp3.goto(ORIGIN + 'privacy.html', wait_until='load', timeout=30000)
    pp3.wait_for_timeout(200)
    priv320 = pp3.evaluate(PRIV_JS)
    pp3.screenshot(path=os.path.join(OUT, 'v12844-privacy-320.png'), full_page=True)
    check('G3 privacy.html 320×568: HTTP %d · 가로 넘침 %dpx · 넘친 요소 %d · 예외 0' % (rp3.status, priv320['overflow'], len(priv320['wide'])),
          rp3.status == 200 and priv320['overflow'] == 0 and not priv320['wide'] and len(errors) == errp3,
          {'overflow': priv320['overflow'], 'wide': priv320['wide'], 'scrollH': priv320['scrollH']})
    pp3.close()
    ctx3.close()

    # ======================= DPR 3x 기기 상한 · 실제 모드 rAF 루프 =======================
    ctx4 = new_ctx(b, 390, 844, 3.0, mobile=True)
    pg4 = ctx4.new_page()
    hook(pg4)
    pg4.goto(ORIGIN + ('?nocache=12844cap' if args.live else '?nc=12844cap'), wait_until='load', timeout=60000)
    pg4.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg4.wait_for_timeout(500)
    cap = pg4.evaluate("""() => { const S = window.__SR; const cv = document.getElementById('scene'); const pc = S.pace(); const pf = S.perf();
      return { dpr: pc.dpr, device: devicePixelRatio, cores: navigator.hardwareConcurrency, shadowOff: pc.shadowOff, frameMs: pc.frameMs,
               calls: pf.calls, tris: pf.tris, canvas: [cv.width, cv.height], frames: S.G.frames || 0 }; }""")
    pg4.wait_for_timeout(1600)
    cap['frames2'] = pg4.evaluate("() => window.__SR.G.frames || 0")
    cap['frameMs2'] = pg4.evaluate("() => window.__SR.pace().frameMs")
    cap['shadowOff2'] = pg4.evaluate("() => window.__SR.pace().shadowOff")
    check('H4 3x 기기(dpr 3.0): 렌더 DPR %.2f ≤ 2.0 · ≥ 1.1 · 실제 모드 rAF 루프 생존(frames %d→%d) · 드로우콜 %d · 삼각형 %d' %
          (cap['dpr'], cap['frames'], cap['frames2'], cap['calls'], cap['tris']),
          1.1 <= cap['dpr'] <= 2.0 and cap['dpr'] < 3.0 and cap['frames2'] > cap['frames'] and cap['calls'] <= 345 and cap['tris'] <= 175000,
          cap)
    ctx4.close()
    b.close()

check('J1 전 화면 콘솔/페이지 예외 0 · WebGL 경고 0', len(errors) == 0 and len(warnings) == 0, {'errors': errors[:3], 'warnings': warnings[:3]})

summary = {'version': 'v1.28.49', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'health': {'run': health, 'dpr3x': cap, 'toast390': {'lines': toast390.get('lines'), 'breaks': toast390.get('breaks'), 'contrast': cont390},
                      'toast320': {'lines': toast320.get('lines'), 'breaks': toast320.get('breaks'), 'contrast': cont320, 'fontSize': toast320.get('fontSize')},
                      'privacyMinContrast': min_c}}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False)[:1200])
sys.exit(1 if fails else 0)
