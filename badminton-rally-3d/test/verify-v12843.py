# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.47 검증 — PWA 오프라인(manifest·아이콘·Service Worker) · 오프라인 1:1 안내 · 스토어 체크리스트.

  python3 test/verify-v12843.py [--live]
"""
import argparse
import io
import json
import os
import struct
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

PORT = 9443
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12843&test=1'
    TAG = 'v12843-live'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12843' % PORT
    TAG = 'v12843'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:340] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12843' if not path.startswith('http') else '')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.headers.get('Content-Type', ''), r.read()
    except urllib.error.HTTPError as e:
        return e.code, '', b''


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        return None
    w, h = struct.unpack('>II', data[16:24])
    return (w, h)


# ---------------- 정적 파일 확인 (브라우저 밖) ----------------
st_code, _, html_b = get('index.html')
html = html_b.decode('utf-8', 'replace')
check('A1 index v1.28.47 + ?v=1.28.47 · 이전 1.28.42 없음',
      'v1.28.47' in html and '?v=1.28.47' in html and '1.28.42' not in html,
      {'n': html.count('1.28.47')})
st_pkg, _, pkg_b = get('package.json')
pkg = pkg_b.decode('utf-8', 'replace') if st_pkg == 200 else ''
check('A2 package.json 1.28.47', st_pkg == 200 and '"version": "1.28.47"' in pkg, {'http': st_pkg})
check('A3 index 에 manifest · theme-color · apple-touch-icon · SW 등록 스크립트',
      'rel="manifest" href="./manifest.webmanifest"' in html
      and '<meta name="theme-color" content="#0b1f1a"' in html
      and 'rel="apple-touch-icon" href="./icons/apple-touch-icon.png"' in html
      and "serviceWorker.register('./sw.js'" in html,
      {'manifest': 'rel="manifest"' in html, 'theme': '#0b1f1a' in html, 'swreg': "register('./sw.js'" in html})

st_m, ct_m, man_b = get('manifest.webmanifest')
man = {}
try:
    man = json.loads(man_b.decode('utf-8'))
except Exception:
    pass
icons = man.get('icons', [])
ic_sizes = sorted(set(i.get('sizes') for i in icons))
ic_purposes = sorted(set(i.get('purpose', 'any') for i in icons))
check('B1 manifest.webmanifest HTTP 200 + JSON 필드',
      st_m == 200 and man.get('name') == 'SMASH RALLY 3D'
      and man.get('short_name') and man.get('start_url') and man.get('scope') == './'
      and man.get('display') in ('standalone', 'fullscreen') and man.get('orientation') == 'portrait'
      and bool(man.get('theme_color')) and bool(man.get('background_color')),
      {'http': st_m, 'ct': ct_m, 'name': man.get('name'), 'display': man.get('display'), 'theme': man.get('theme_color'), 'bg': man.get('background_color')})
check('B2 manifest 아이콘 192·512 · maskable 포함 · 상대경로 icons/',
      '192x192' in ic_sizes and '512x512' in ic_sizes and 'maskable' in ic_purposes
      and all(str(i.get('src', '')).startswith('icons/') for i in icons) and len(icons) >= 3,
      {'sizes': ic_sizes, 'purposes': ic_purposes, 'srcs': [i.get('src') for i in icons]})

ic_info = {}
ic_ok = True
for it in icons:
    s, ct, b = get(it['src'])
    sz = png_size(b)
    want = tuple(int(x) for x in it['sizes'].split('x'))
    ic_info[it['src']] = {'http': s, 'ct': ct, 'size': sz, 'bytes': len(b)}
    if s != 200 or not ct.startswith('image/png') or sz != want or len(b) < 3000:
        ic_ok = False
s_a, _, b_a = get('icons/apple-touch-icon.png')
ic_info['apple-touch-icon.png'] = {'http': s_a, 'size': png_size(b_a), 'bytes': len(b_a)}
check('B3 모든 아이콘 HTTP 200 · image/png · PNG 실제 픽셀 크기 = 선언 크기', ic_ok and s_a == 200 and png_size(b_a) == (180, 180), ic_info)

st_sw, ct_sw, sw_b = get('sw.js')
sw = sw_b.decode('utf-8', 'replace')
check('C1 sw.js HTTP 200 · 캐시 버전 smash-rally-3d-v1.28.47 · 외부/시그널링 예외',
      st_sw == 200 and "'smash-rally-3d-v' + VERSION" in sw and "VERSION = '1.28.47'" in sw
      and 'supabase' in sw and 'url.origin !== self.location.origin' in sw and 'req.mode === \'navigate\'' in sw,
      {'http': st_sw, 'bytes': len(sw_b), 'ct': ct_sw})
shell_js = ['ai', 'athlete', 'audio', 'card', 'config', 'court', 'effects', 'input', 'main', 'merge', 'net', 'online',
            'physics', 'progress', 'racket', 'restview', 'rules', 'shotmap', 'shuttle', 'store', 'swipetrail', 'ui']
miss_js = [n for n in shell_js if ("'./js/%s.js?v=' + VERSION" % n) not in sw]
check('C2 sw.js 앱 셸 목록에 js 22개 · css · vendor/three · manifest · 아이콘 전부', not miss_js and "./css/style.css?v=' + VERSION" in sw
      and "./vendor/three.module.js?v=' + VERSION" in sw and "./manifest.webmanifest" in sw and "./icons/icon-maskable-512.png" in sw,
      {'missing': miss_js})

errors = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)

    # ---- SW 등록·활성·제어 ----
    swr = pg.evaluate("""async () => {
      const reg = await Promise.race([
        navigator.serviceWorker.ready,
        new Promise((_, rej) => setTimeout(() => rej(new Error('sw-ready-timeout')), 20000)),
      ]);
      const t0 = Date.now();
      while (!navigator.serviceWorker.controller && Date.now() - t0 < 8000) await new Promise(r => setTimeout(r, 100));
      return { scope: reg.scope, active: !!(reg.active), state: reg.active && reg.active.state, controller: !!navigator.serviceWorker.controller, script: reg.active && reg.active.scriptURL };
    }""")
    check('D1 Service Worker 등록·활성(activated)·페이지 제어(controller)', swr.get('active') and swr.get('state') == 'activated' and swr.get('controller')
          and str(swr.get('script', '')).endswith('/sw.js') and str(swr.get('scope', '')).endswith('/'),
          swr)

    # ---- Cache Storage 내용 ----
    cache = pg.evaluate("""async () => {
      const keys = await caches.keys();
      const name = keys.find(k => k === 'smash-rally-3d-v1.28.47');
      if (!name) return { keys };
      const c = await caches.open(name);
      const reqs = (await c.keys()).map(r => r.url);
      return { keys, name, count: reqs.length, urls: reqs };
    }""")
    urls = cache.get('urls', [])
    shell_n = sw.split('const SHELL = [')[1].split('];')[0].count("'./")
    need = ['index.html', 'manifest.webmanifest', 'css/style.css?v=1.28.47', 'js/main.js?v=1.28.47', 'js/config.js?v=1.28.47',
            'js/online.js?v=1.28.47', 'vendor/three.module.js?v=1.28.47', 'icons/icon-192.png', 'icons/icon-512.png',
            'icons/icon-maskable-512.png']
    absent = [n for n in need if not any(u.endswith('/' + n) or u.endswith(n) for u in urls)]
    ext = [u for u in urls if 'supabase' in u or not u.startswith(ORIGIN)]
    check('D2 caches["smash-rally-3d-v1.28.47"] 에 앱 셸 핵심 파일 포함 · 외부/supabase 캐시 0',
          cache.get('name') == 'smash-rally-3d-v1.28.47' and not absent and len(ext) == 0 and cache.get('count', 0) >= shell_n,
          {'count': cache.get('count'), 'shell': shell_n, 'absent': absent, 'external': ext[:3], 'keys': cache.get('keys')})

    # ---- 오프라인 전환 후 새로고침 ----
    ctx.set_offline(True)
    pg.wait_for_timeout(200)
    offline_err0 = len(errors)
    reloaded = False
    try:
        pg.reload(wait_until='load', timeout=45000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        reloaded = True
    except Exception as e:
        errors.append('offline-reload: ' + str(e))
    pg.wait_for_timeout(600)
    off = pg.evaluate("""() => {
      const menu = document.getElementById('menu');
      const cv = document.getElementById('scene');
      const r = cv.getBoundingClientRect();
      const tab = document.querySelector('#online-duel-btn small');
      const S = window.__SR;
      return {
        onLine: navigator.onLine,
        menuShown: !!menu && !menu.classList.contains('hidden'),
        canvas: { w: Math.round(r.width), h: Math.round(r.height) },
        hasSR: !!S, hasG: !!(S && S.G), version: (document.querySelector('.m-foot') || {}).textContent || '',
        onlineSub: tab ? tab.textContent : null,
        offlineCls: document.getElementById('online-duel-btn').classList.contains('is-offline'),
        swController: !!navigator.serviceWorker.controller,
        startBtn: !!document.getElementById('start-btn'),
        title: document.title,
      };
    }""")
    check('E1 오프라인 새로고침 → 게임 부팅·메뉴 표시·3D 캔버스(390×844)·v1.28.47',
          reloaded and off['menuShown'] and off['hasSR'] and off['hasG'] and off['canvas']['w'] >= 380 and off['canvas']['h'] >= 800
          and 'v1.28.47' in off['version'] and off['startBtn'],
          off)
    check('E2 오프라인에서 Service Worker 가 계속 페이지를 제어 · 1:1 탭 "오프라인" 표시',
          off['swController'] and off['onLine'] is False and off['onlineSub'] == '오프라인' and off['offlineCls'],
          {'controller': off['swController'], 'onLine': off['onLine'], 'sub': off['onlineSub']})

    # 오프라인 캡처(TESTMODE — rAF 없이도 step/render 로 메뉴 카메라를 적용해 빠르게 촬영)
    try:
        os.makedirs(OUT, exist_ok=True)
        pg.evaluate("() => { const S = window.__SR; S.step(0.15); S.render(); }")
        pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT, 'v12843-offline-menu.png'))
    except Exception as e:
        errors.append('shot: ' + str(e))

    # ---- 오프라인 1:1 버튼 클릭 → 안내 토스트, 로비 안 열림, 예외 0 ----
    pg.click('#online-duel-btn')
    pg.wait_for_timeout(350)
    t1 = pg.evaluate("""() => {
      const lobby = document.getElementById('online');
      const toast = document.getElementById('toast');
      const O = window.__ONLINE;
      return { lobbyOpen: !!lobby && !lobby.classList.contains('hidden'),
               toast: toast ? toast.textContent : null,
               toastShown: !!toast && toast.classList.contains('show'),
               wrap: !!toast && toast.classList.contains('wrap'),
               state: O ? O.state : null };
    }""")
    try:
        pg.screenshot(path=os.path.join(OUT, 'v12843-offline-duel-toast.png'))
    except Exception as e:
        errors.append('shot2: ' + str(e))
    check('F1 오프라인에서 1:1 클릭 → 로비 안 열림 + 안내 토스트(두 줄 wrap · 크래시 없음)',
          (not t1['lobbyOpen']) and t1['toastShown'] and t1['wrap'] and '오프라인 상태예요' in (t1['toast'] or '') and '즐길 수 있어요' in (t1['toast'] or ''),
          t1)
    check('F2 오프라인 새로고침·1:1 클릭 동안 콘솔/페이지 예외 0', len(errors) == offline_err0, errors[offline_err0:offline_err0 + 3])

    # ---- 온라인 복귀 → 기존 1:1 로비 정상 ----
    ctx.set_offline(False)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { if (!navigator.onLine) return; window.dispatchEvent(new Event('online')); }")
    pg.wait_for_timeout(200)
    sub_on = pg.evaluate("() => (document.querySelector('#online-duel-btn small') || {}).textContent")
    pg.click('#online-duel-btn')
    pg.wait_for_timeout(250)
    t2 = pg.evaluate("""() => { const l = document.getElementById('online'); return { lobbyOpen: !!l && !l.classList.contains('hidden'), sub: (document.querySelector('#online-duel-btn small') || {}).textContent }; }""")
    check('G1 온라인 복귀 → 탭 "실시간" · 1:1 클릭 시 기존 로비 정상 표시',
          sub_on == '실시간' and t2['lobbyOpen'] and t2['sub'] == '실시간', {'sub_on': sub_on, 'lobbyOpen': t2['lobbyOpen']})
    if t2['lobbyOpen']:
        pg.click('#oc-close')
        pg.wait_for_timeout(150)

    check('G2 전체 콘솔/페이지 예외 0', len(errors) == 0, errors[:3])

    # ---- 실제 모드(TESTMODE 아님 · rAF 루프 생존) 오프라인 새로고침 + 캡처 ----
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    BASE2 = ORIGIN + '?source=pwa&nc=12843r'
    pg2.goto(BASE2, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    sw2 = pg2.evaluate("""async () => { const reg = await navigator.serviceWorker.ready;
      const t0 = Date.now(); while (!navigator.serviceWorker.controller && Date.now() - t0 < 8000) await new Promise(r => setTimeout(r, 100));
      return { active: !!(reg.active), controller: !!navigator.serviceWorker.controller }; }""")
    pg2.wait_for_timeout(700)
    ctx2.set_offline(True)
    pg2.wait_for_timeout(200)
    r2 = {}
    try:
        pg2.reload(wait_until='load', timeout=45000)
        pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        pg2.wait_for_timeout(1500)
        r2 = pg2.evaluate("""() => { const S = window.__SR; const cv = document.getElementById('scene').getBoundingClientRect(); const menu = document.getElementById('menu');
          return { frames0: S.G.frames || 0, cam: S.cam(), menuShown: !menu.classList.contains('hidden'), canvas: [Math.round(cv.width), Math.round(cv.height)],
                   onLine: navigator.onLine, sub: (document.querySelector('#online-duel-btn small') || {}).textContent, ctrl: !!navigator.serviceWorker.controller,
                   version: (document.querySelector('.m-foot') || {}).textContent || '' }; }""")
        pg2.wait_for_timeout(500)
        r2['frames1'] = pg2.evaluate("() => window.__SR.G.frames || 0")
    except Exception as e:
        errs2.append('offline-real: ' + str(e))
    check('H1 실제 모드(부팅 rAF 루프) 오프라인 새로고침 → 루프 생존(frames 증가) · 로비 카메라 · 메뉴 390×844 · v1.28.47',
          bool(r2) and sw2.get('controller') and r2.get('frames1', 0) > r2.get('frames0', 0) and r2.get('canvas') == [390, 844]
          and r2.get('menuShown') and r2.get('onLine') is False and r2.get('ctrl') and abs(r2.get('cam', [0, 0, 0])[2] + 11.4) < 1.5
          and r2.get('sub') == '오프라인' and 'v1.28.47' in r2.get('version', ''),
          {**r2, 'sw2': sw2})
    t3 = {'lobbyOpen': None, 'toast': None, 'wrap': False}
    if r2:
        pg2.click('#online-duel-btn')
        try:
            pg2.wait_for_function("() => { const t = document.getElementById('toast'); return !!t && t.classList.contains('show') && t.textContent.indexOf('오프라인 상태예요') === 0; }", polling=80, timeout=8000)
        except Exception:
            pass
        t3 = pg2.evaluate("""() => { const l = document.getElementById('online'); const t = document.getElementById('toast');
          return { lobbyOpen: !l.classList.contains('hidden'), toast: t ? t.textContent : null, wrap: !!t && t.classList.contains('wrap'), shown: !!t && t.classList.contains('show') }; }""")
    check('H2 실제 모드 오프라인 1:1 클릭 → 안내 토스트(두 줄 wrap · 표시) · 로비 안 열림 · 콘솔/페이지 예외 0',
          t3['lobbyOpen'] is False and t3['wrap'] and t3.get('shown') and '오프라인 상태예요' in (t3['toast'] or '') and len(errs2) == 0,
          {'toast': t3['toast'], 'wrap': t3['wrap'], 'shown': t3.get('shown'), 'lobbyOpen': t3['lobbyOpen'], 'errs': errs2[:2]})
    ctx2.close()
    b.close()

# ---------------- 아이콘 미리보기 시트 (512 · maskable 원형 마스크 · 192 · 48) ----------------
try:
    from PIL import Image, ImageDraw
    ic512 = Image.open(os.path.join(ROOT, 'icons/icon-512.png')).convert('RGBA')
    icm = Image.open(os.path.join(ROOT, 'icons/icon-maskable-512.png')).convert('RGBA')
    ic192 = Image.open(os.path.join(ROOT, 'icons/icon-192.png')).convert('RGBA')
    W, H = 1160, 800
    sheet = Image.new('RGB', (W, H), (238, 245, 250))
    d = ImageDraw.Draw(sheet)
    # 512 any
    sheet.paste(ic512, (30, 24))
    # maskable → 원형 마스크
    mask = Image.new('L', (512, 512), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 511, 511], fill=255)
    circ = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    circ.paste(icm, (0, 0), mask)
    # 둥근 사각형 마스크(안드로이드 런처 스타일)
    rmask = Image.new('L', (512, 512), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([0, 0, 511, 511], radius=150, fill=255)
    rnd = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    rnd.paste(icm, (0, 0), rmask)
    sheet.paste(circ, (574, 24), circ)
    # 아래 줄: 192 · 96 · 64 · 48 · 29 (작은 크기 가독성)
    sheet.paste(ic192, (30, 576), ic192)
    x = 260
    for sz in (96, 64, 48, 29):
        im = ic192.resize((sz, sz), Image.LANCZOS)
        sheet.paste(im, (x, 576 + (192 - sz) // 2), im)
        x += sz + 26
    # maskable 둥근 사각형 192
    rnd_small = rnd.resize((192, 192), Image.LANCZOS)
    sheet.paste(rnd_small, (574, 576), rnd_small)
    # 오프라인 메뉴 캡처 썸네일(있으면)
    offp = os.path.join(OUT, 'v12843-offline-menu.png')
    if os.path.exists(offp):
        om = Image.open(offp).convert('RGB')
        oh = 192
        ow = int(om.width * oh / om.height)
        sheet.paste(om.resize((ow, oh), Image.LANCZOS), (820, 576))
    sheet.save(os.path.join(OUT, 'v12843-icon-preview.png'))
except Exception as e:
    fails.append('icon-preview: ' + str(e))
    print('FAIL icon-preview', e)

summary = {'version': 'v1.28.47', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'cacheCount': cache.get('count') if 'cache' in dir() else None}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
