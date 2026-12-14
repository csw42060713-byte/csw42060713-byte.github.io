"""SMASH RALLY 3D v1.24.2 검증 — 셔틀릭스 최신 파츠 4종 동기화

  로컬:  python3 test/verify-1242-local.py
  라이브: python3 test/verify-1242-local.py --live

확인
 A) 버전(index.html · main.js?v= · package.json 1.24.2)
 B) PARTS 4종 정의 — 프레임 forest · 그립 mintcushion · 참 wing_tag · 스텐실 emerald_crest
    (색·색2가 셔틀릭스 racketcustom.js 와 1:1, 등급 레어, 가격 150)
 C) ?c= 스킨(위 4종)으로 들어와 내 라켓에 그대로 입혀지고 빠진 파츠(missing) 0
 D) 3D 라켓 모델 빌드(racket.js) · 공유 카드(drawRacket)가 예외 없이 그려짐
 E) 콘솔 오류 0 · 페이지 예외 0
"""
import base64
import http.server
import json
import os
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9091
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
PREFIX = 'live-1242' if LIVE else 'local-1242'

if LIVE:
    ROOT_URL = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ROOT_URL + '?nocache=1242'
else:
    ROOT_URL = 'http://127.0.0.1:%d/' % PORT
    BASE = ROOT_URL + 'index.html'
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

errors = []
checks = []


def check(name, ok, detail=''):
    checks.append({'name': name, 'ok': bool(ok), 'detail': str(detail)[:600]})
    print(('  OK  ' if ok else '  FAIL ') + name + ((' / ' + str(detail)[:240]) if detail else ''), flush=True)


def fetch(path):
    import urllib.request
    sep = '&' if '?' in path else '?'
    req = urllib.request.Request(ROOT_URL + path + sep + 'nocache=1242',
                                 headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


idx = fetch('index.html')
cfgjs = fetch('js/config.js')
rjjs = fetch('js/racket.js')
cardjs = fetch('js/card.js')
pkg = json.loads(fetch('package.json'))

check('버전 index.html v1.24.2', '<span>v1.24.2</span>' in idx, '')
check('버전 main.js?v=1.24.2 로딩', 'js/main.js?v=1.24.2' in idx, '')
check('버전 package.json 1.24.2', pkg.get('version') == '1.24.2', pkg.get('version'))
check('버전 내부 import 캐시 키 ?v=1.24.2 (1.24.0 잔여 없음)',
      '?v=1.24.0' not in cfgjs and '?v=1.24.0' not in rjjs and '?v=1.24.0' not in cardjs, '')

# 셔틀릭스(racketcustom.js) 정의와 1:1 인지 — 색·이름·id
PARTS = {
    'frame': ('forest', '포레스트 카본', '#1e4d3b', ''),
    'grip': ('mintcushion', '민트 쿠션', '#7fe3c4', ''),
    'charm': ('wing_tag', '에메랄드 윙', '#1e7f5c', '#e9fff6'),
    'stencil': ('emerald_crest', '에메랄드 크레스트', '#1e7f5c', '#e9fff6'),
}
for slot, (pid, name, c1, c2) in PARTS.items():
    pat = r"\['%s', '%s', '%s', '%s', 150, 'r'\]" % (re.escape(pid), re.escape(name), c1, c2)
    check('PARTS.%s — %s %s %s/레어 150' % (slot, name, pid, c1),
          re.search(pat, cfgjs) is not None, pat)

check('racket.js — 에메랄드 크레스트 스텐실 분기', "cfg.stencil === 'emerald_crest'" in rjjs, '')
check('racket.js — 에메랄드 윙 참 분기', "cfg.charm === 'wing_tag'" in rjjs, '')
check('racket.js — 민트 쿠션 그립 타월 결', "'mintcushion'" in rjjs and "grip === 'mintcushion'" in rjjs, '')
check('card.js — 공유 카드에도 에메랄드 크레스트', "cfg.stencil === 'emerald_crest'" in cardjs, '')

# ?c= 스킨 — 셔틀릭스 play3dCode 와 같은 모양(JSON → base64url)
SKIN = {
    'body': 'power77', 'frame': 'forest', 'string': 'lime', 'grip': 'mintcushion',
    'stencil': 'emerald_crest', 'charm': 'wing_tag', 'effect': 'none', 'initial': '',
}
code = base64.urlsafe_b64encode(json.dumps(SKIN, ensure_ascii=False).encode('utf-8')).decode().rstrip('=')
URL = BASE + ('&' if '?' in BASE else '?') + 'c=' + code

PROBE = r"""
() => {
  const S = window.__SR;
  const save = S && S.save;
  const rk = save ? save.racket : null;
  const body = S && S.body ? S.body() : null;
  return {
    booted: !!window.__SR_BOOTED,
    rk: rk ? { body: rk.body, frame: rk.frame, string: rk.string, grip: rk.grip,
               stencil: rk.stencil, charm: rk.charm, effect: rk.effect } : null,
    missing: (save && save.imported && save.imported.missing) || null,
    importedAt: (save && save.imported && save.imported.at) || 0,
    owned: (save && save.owned) ? { frame: save.owned.frame, grip: save.owned.grip,
              stencil: save.owned.stencil, charm: save.owned.charm } : null,
    errors: (S && S.errors) ? S.errors() : null,
    docW: document.documentElement.scrollWidth, vw: innerWidth
  };
}
"""

MODEL = r"""
async (skin) => {
  const mods = await import('./js/racket.js?v=1.24.2');
  const cfg = await import('./js/config.js?v=1.24.2');
  const out = {};
  const built = mods.buildRacketModel(skin);
  const model = built.group;
  out.children = model.children.length;
  out.headCY = Math.round(built.headCY * 1000) / 1000;
  const kids = [];
  model.traverse((n) => { if (n.isMesh || n.isGroup) kids.push(n.type); });
  out.meshes = kids.length;
  out.color = {
    frame: cfg.partColor('frame', skin.frame),
    grip: cfg.partColor('grip', skin.grip),
    stencil: cfg.partColor('stencil', skin.stencil),
    stencil2: cfg.partColor2('stencil', skin.stencil),
    charm: cfg.partColor('charm', skin.charm),
    charm2: cfg.partColor2('charm', skin.charm)
  };
  out.names = {
    frame: cfg.partName('frame', skin.frame), grip: cfg.partName('grip', skin.grip),
    stencil: cfg.partName('stencil', skin.stencil), charm: cfg.partName('charm', skin.charm)
  };
  /* 참 그룹 안 자식(태그 + 깃 6장 = 7개 이상)인지 */
  let charmGroup = null;
  model.traverse((n) => { if (!charmGroup && n.isGroup && n.children.length >= 7) charmGroup = n; });
  out.charmChildren = charmGroup ? charmGroup.children.length : 0;
  /* 공유 카드(SVG 없이 캔버스) — 같은 스킨으로 그려 보고 예외가 없는지 */
  const card = await import('./js/card.js?v=1.24.2');
  const cv = document.createElement('canvas');
  cv.width = 400; cv.height = 600;
  card.drawRacket(cv, skin, { scale: 1 });
  out.cardPainted = cv.getContext('2d').getImageData(0, 0, 400, 600).data.some((v, i) => i % 4 === 3 && v > 0);
  return out;
}
"""

EXT = ('supabase.co', 'google-analytics', 'googletag', 'fonts.g', 'jsdelivr')


def on_console(m):
    if m.type == 'error':
        loc = getattr(m, 'location', None) or {}
        loc = loc.get('url', '') if isinstance(loc, dict) else ''
        if not any(x in loc or x in m.text for x in EXT):
            errors.append('console.error: ' + m.text + (' @ ' + loc if loc else ''))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE,
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h, tag in ((390, 844, '390'), (320, 568, '320')):
        ctx = browser.new_context(viewport={'width': w, 'height': h},
                                  device_scale_factor=2 if w == 390 else 1,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        page.on('console', on_console)
        page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        page.wait_for_timeout(2500)
        info = page.evaluate(PROBE)
        print(json.dumps({k: v for k, v in info.items()}, ensure_ascii=False)[:700], flush=True)
        check('[%s] 게임이 부팅된다' % tag, info['booted'] is True, info['booted'])
        rk = info['rk'] or {}
        check('[%s] ?c= — 프레임 forest' % tag, rk.get('frame') == 'forest', rk.get('frame'))
        check('[%s] ?c= — 그립 mintcushion' % tag, rk.get('grip') == 'mintcushion', rk.get('grip'))
        check('[%s] ?c= — 스텐실 emerald_crest' % tag, rk.get('stencil') == 'emerald_crest', rk.get('stencil'))
        check('[%s] ?c= — 참 wing_tag' % tag, rk.get('charm') == 'wing_tag', rk.get('charm'))
        check('[%s] ?c= — 빠진 파츠(missing) 0' % tag, info['missing'] == [], info['missing'])
        check('[%s] ?c= — 보유 목록에 등록' % tag,
              all(k in (info['owned'] or {}).get(s, []) for s, k in
                  (('frame', 'forest'), ('grip', 'mintcushion'), ('stencil', 'emerald_crest'), ('charm', 'wing_tag'))),
              info['owned'])
        check('[%s] 게임 내부 오류 0' % tag, not info['errors'], info['errors'])
        check('[%s] 가로 넘침 0' % tag, info['docW'] <= w + 1, info['docW'])

        if tag == '390':
            # 2D 공유 카드 그림으로 파츠 4종을 눈으로도 확인 (forest + mintcushion + emerald_crest + wing_tag)
            page.evaluate("""async (skin) => {
              const card = await import('./js/card.js?v=1.24.2');
              const cv = document.createElement('canvas');
              cv.id = 'verify-racket';
              cv.width = 520; cv.height = 760;
              cv.style.cssText = 'position:fixed;left:50%;top:8%;transform:translateX(-50%);z-index:99999;background:#0a1410;border-radius:12px';
              document.body.appendChild(cv);
              card.drawRacket(cv, skin, { scale: 2.2 });
            }""", SKIN)
            page.wait_for_timeout(600)
            shot2 = os.path.join(OUT, '%s-racket-parts-390.png' % PREFIX)
            el = page.query_selector('#verify-racket')
            if el:
                el.screenshot(path=shot2)
                check('[%s] 라켓 그림 캡처(4파츠)' % tag, True, shot2)
            page.evaluate("() => { const n = document.querySelector('#verify-racket'); if (n) n.remove(); }")
            # 실제 시합을 시작해 새 파츠를 단 라켓으로 랠리가 도는지 (참·스텐실이 리그에 얹힌 상태)
            page.evaluate("() => { window.__SR.start({ diff: 'rookie' }); }")
            page.wait_for_timeout(3000)
            ingame = page.evaluate("() => ({ phase: (window.__SR.G || {}).phase, errors: window.__SR.errors() })")
            check('[%s] 시합이 시작된다(새 파츠 단 라켓)' % tag, ingame.get('phase') in ('rally', 'serve', 'point', 'match'), ingame)
            check('[%s] 시합 중에도 내부 오류 0' % tag, not ingame.get('errors'), ingame.get('errors'))
            page.screenshot(path=os.path.join(OUT, '%s-ingame-390.png' % PREFIX))
            model = page.evaluate(MODEL, SKIN)
            print(json.dumps(model, ensure_ascii=False)[:700], flush=True)
            check('[%s] 3D 모델 빌드(자식 8개 이상 — 그립·콘·샤프트·헤드·거트·참)' % tag, model['children'] >= 8, model['children'])
            check('[%s] 메시·그룹이 그려짐(15개 이상)' % tag, model['meshes'] >= 15, model['meshes'])
            check('[%s] 파츠 색이 셔틀릭스와 같다' % tag,
                  model['color'] == {'frame': '#1e4d3b', 'grip': '#7fe3c4', 'stencil': '#1e7f5c',
                                     'stencil2': '#e9fff6', 'charm': '#1e7f5c', 'charm2': '#e9fff6'},
                  model['color'])
            check('[%s] 파츠 이름이 그대로' % tag,
                  model['names'] == {'frame': '포레스트 카본', 'grip': '민트 쿠션',
                                     'stencil': '에메랄드 크레스트', 'charm': '에메랄드 윙'}, model['names'])
            check('[%s] 에메랄드 윙 = 태그 + 깃 6장' % tag, model['charmChildren'] >= 7, model['charmChildren'])
            check('[%s] 공유 카드도 예외 없이 그려짐' % tag, model['cardPainted'] is True, model['cardPainted'])
            shot = os.path.join(OUT, '%s-menu-390.png' % PREFIX)
            page.screenshot(path=shot)
            check('[%s] 캡처' % tag, True, shot)
        ctx.close()
    browser.close()

check('콘솔 오류 0 · 페이지 예외 0', len(errors) == 0, ' | '.join(errors[:3]))

okN = sum(1 for c in checks if c['ok'])
print('\n%s %d/%d 통과 · 콘솔 오류 %d' % ('라이브' if LIVE else '로컬', okN, len(checks), len(errors)))
for e in errors[:6]:
    print(' ·', e)
with open(os.path.join(OUT, 'verify-1242-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf8') as f:
    json.dump({'ok': okN, 'total': len(checks), 'checks': checks, 'errors': errors}, f, ensure_ascii=False, indent=1)
if not LIVE:
    httpd.shutdown()
if okN != len(checks):
    raise SystemExit(1)
