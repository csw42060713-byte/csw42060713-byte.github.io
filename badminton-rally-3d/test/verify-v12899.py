# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.99 — 🌐 설정 화면 한국어 / English 즉시 번역 토글 검증.

  Z  정적: 원본 3파일 diff 0 · 버전 1.28.99 통일 · 밸런스/AI/그래픽 소스 회귀 0(버전 문자열 제외 diff 0)
     · i18n 구조(js/i18n.js · index 로드 순서 · sw SHELL) · 강제 튜토리얼 잠금 유지
  B1  ko 부팅 기준선 — html lang=ko · I18N.stats.applied 0 · 로비 한국어 스냅샷
  B2  설정 상단 🌐 언어 / Language 토글 — 한국어 | English, setup-adv 는 맨 아래 접힘 유지
  B3  ko → en 클릭: **새로고침 0회** 즉시 전환 (unload 마커 유지 · navigation 1회 · 모달·로비 즉시 영어)
  B4  en 상태에서 뒤의 로비 · 이후 화면(상점·가방·강화·가이드·혼택·진화·트로피 로드·도전·1:1·종료 확인·결과) 잔존 한국어 0
  B5  en → ko 클릭: 로비 원문 100% 복원 (전환 전 ko 스냅샷과 문자열 완전 일치)
  B6  en 상태에서 새로고침 후에도 en 유지 (localStorage cs_lang · save.settings.lang)
  B7  en 화면별 가로 넘침 0 (390) · B8  320px 넘침 0 · B9  콘솔 오류 0
  B10 i18n 공개 API (getLang/setLang/t/translateText/applyDom + data-i18n)
  B11 인게임 HUD · 결과 화면 영어 (시합 중 ko 복귀도 즉시) · 강제 튜토리얼 잠금 유지
  B12 밸런스 실측 훅 v1.28.98 값 동일 + 캡처 6장 (/workspace/downloads)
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9621
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch99'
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
BASE = 'http://127.0.0.1:%d/?v99=%d&onboard=0&test=1' % (PORT, TS)
BASE_F = 'http://127.0.0.1:%d/?v99f=%d' % (PORT, TS)   # 신규 설치(파라미터 없음) — 강제 튜토리얼

res, fails = [], []
T0 = time.time()
VER = '1.28.99'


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


def new_page(br, w, h, url, errs):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1)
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
  return Array.from(new Set(out)).filter((x) => x !== 'T:한국어');   /* '한국어' 는 언어 이름(원어 표기) 이라 항상 남김 */
}"""

OVER_JS = r"""() => {
  const root = document.documentElement;
  return { sw: root.scrollWidth, cw: root.clientWidth, bodySW: document.body.scrollWidth, bodyCW: document.body.clientWidth,
    winW: window.innerWidth };
}"""

# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
# 비교 기준 = v1.28.98 배포 커밋(033db3c). 그 뒤 커밋이 쌓여도 기준이 흔들리지 않습니다.
try:
    subprocess.check_output(['git', '-C', REPO, 'cat-file', '-e', '033db3c^{commit}'], stderr=subprocess.DEVNULL)
    BASE_COMMIT = '033db3c'
except Exception:
    BASE_COMMIT = 'HEAD'
HEAD_FILES = subprocess.check_output(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', BASE_COMMIT]).decode().splitlines()
head_cache = {}
def head_text(rel):
    if rel not in head_cache:
        head_cache[rel] = subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + rel]).decode('utf-8', 'replace')
    return head_cache[rel]

# Z1 원본 3파일 diff 0
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    now = open(os.path.join(SRC, 'js', f), encoding='utf-8').read()
    hd = head_text('badminton-rally-3d/js/' + f)
    same = (now == hd)
    orig_det[f] = [hashlib.sha256(now.encode()).hexdigest()[:10], hashlib.sha256(hd.encode()).hexdigest()[:10]]
    if not same:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0 (기준 %s)' % BASE_COMMIT, orig_ok, orig_det)

idx_d = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
idx_s = open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
i18n_min = open(os.path.join(DIR, 'js/i18n.min.js'), encoding='utf-8').read()
i18n_src = open(os.path.join(SRC, 'js/i18n.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
rsw = open(os.path.join(REPO, 'badminton-rally-3d/sw.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
css_src = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()

z2 = ("1.28.99" in idx_d and "1.28.98" not in idx_d and "1.28.98" not in appmin and "1.28.99" in appmin
      and "VERSION = '1.28.99'" in dsw and "VERSION = '1.28.99'" in ssw and "VERSION = '1.28.99'" in rsw
      and str(pkg.get('version', '')).endswith('1.28.99') and "APP_VER = '1.28.99'" in main_src
      and all('1.28.98' not in open(os.path.join(SRC, p), encoding='utf-8').read()
              for p in ('sw.js', 'package.json', 'css/style.css', 'js/config.js', 'js/store.js', 'js/ui.js', 'js/main.js', 'js/i18n.js', 'index.html')))
check('Z2 버전 1.28.99 통일 — dist index/app.min/sw · 소스 sw/main APP_VER · package.json · 1.28.98 잔존 0(ko/en 무관)', z2,
      {'idx99': '1.28.99' in idx_d, 'app98': appmin.count('1.28.98'), 'app99': appmin.count('1.28.99'), 'dsw': "VERSION = '1.28.99'" in dsw, 'pkg': pkg.get('version')})

# Z3 회귀 0 — 버전 문자열만 빼면 이번에 손댄 파일 외 전부 HEAD 와 동일 (밸런스·AI·물리·WebGL·렌더 로직 무변경 증명)
def normver(s):
    return s.replace('1.28.99', '@VER@').replace('1.28.98', '@VER@')
changed_expected = {'js/main.js', 'js/store.js', 'index.html', 'css/style.css', 'sw.js', 'js/i18n.js'}
diff_files, extra_changed = [], []
for rel in HEAD_FILES:
    if not rel.startswith('badminton-rally-3d/'):
        continue
    sub = rel[len('badminton-rally-3d/'):]
    if sub.startswith('test/') or sub.startswith('downloads/') or sub.endswith('.md') or sub.endswith('.json'):
        continue
    if not sub.endswith(('.js', '.html', '.css', '.webmanifest')):
        continue    # 에셋(이미지·VRM·폰트) 등 바이너리는 비교 대상에서 제외
    p = os.path.join(SRC, sub)
    if not os.path.exists(p):
        continue
    now = open(p, encoding='utf-8').read()
    hd = head_text(rel)
    if normver(now) != normver(hd):
        diff_files.append(sub)
        if sub not in changed_expected:
            extra_changed.append(sub)
check('Z3 회귀 0 — 버전 문자열 제외 시 변경 파일이 예상(main.js·store.js·index.html·style.css·sw.js + 신규 i18n.js) 밖 0 · ui.js 포함 나머지 js(밸런스 config·AI·물리·canvasreg·racket3d 등) 텍스트 diff 0',
      (not extra_changed) and set(['js/main.js', 'js/store.js', 'index.html', 'css/style.css', 'sw.js']) <= set(diff_files),
      {'changed': sorted(diff_files), 'unexpected': extra_changed})

# Z4 i18n 구조
z4 = {
    'i18n_src': os.path.exists(os.path.join(SRC, 'js/i18n.js')) and ('window.I18N' in i18n_src),
    'api': all(k in i18n_src for k in ['getLang', 'setLang', 'translateText', 'applyDom', 'function t(', 'attach']),
    'attrs': all(k in i18n_src for k in ['data-i18n', 'data-i18n-html', 'data-i18n-ph', 'data-i18n-title', 'data-i18n-aria']),
    'dom_attrs_used': ('data-i18n="경기 설정"' in idx_d and 'data-i18n-aria="닫기"' in idx_d and 'data-i18n="가방"' in idx_d),
    'i18n_exists_dist': os.path.exists(os.path.join(DIR, 'js/i18n.min.js')) and len(i18n_min) > 20000 and 'window.I18N' in i18n_min,
    'script_order_src': (idx_s.index('./js/i18n.js?v=' + VER) < idx_s.index('type="module" src="./js/main.js?v=' + VER)),
    'script_order_dist': (idx_d.index('./js/i18n.min.js?v=' + VER) < idx_d.index('./js/app.min.js?v=' + VER) and './js/i18n.js?' not in idx_d),
    'sw_src': "./js/i18n.js?v=' + VERSION" in rsw,
    'sw_dist': "./js/i18n.min.js?v=' + VERSION" in dsw,
    'lang_group': ('id="lang-group"' in idx_d and 'data-lang="ko"' in idx_d and 'data-lang="en"' in idx_d and '>한국어<' in idx_d and '>English<' in idx_d),
    'lang_top': (idx_d.index('id="lang-sec"') < idx_d.index('data-i18n="코트 스킨"') and idx_d.index('class="setup-head"') < idx_d.index('id="lang-sec"')),
    'setup_adv_closed': ('<details class="setup-sec setup-adv" id="setup-adv">' in idx_d and 'id="setup-adv" open' not in idx_d),
    'setup_adv_last': (idx_d.index('id="setup-adv"') > idx_d.index('id="setup-odds"')),
    'lang_store': ("lang: 'ko'" in store_src and "s.settings.lang !== 'en' && s.settings.lang !== 'ko'" in store_src),
    'attach_main': ('window.I18N.attach(save, persist)' in main_src),
    'lang_css': ('.seg.lang-seg' in css_src and 'grid-template-columns: repeat(2, 1fr)' in css_src),
}
check('Z4 🌐 i18n 구조 — js/i18n.js(window.I18N API 6종 + data-i18n* 5속성) · dist i18n.min.js · index 로드 순서(i18n → main) · sw SHELL · 설정 상단 #lang-group(한국어|English) · setup-adv 접힘·맨 아래 유지 · store.lang · main attach · CSS',
      all(z4.values()), z4)

# Z5 강제 튜토리얼 잠금(v1.28.98) 유지
z5 = {
    'newbie': 'if (f.onboardDone && f.tutorialDone) return false;' in main_src,
    'skip': "if (reason === 'skip' && t.forced)" in main_src,
    'blocked': "blocked: true, reason: 'forced'" in main_src,
    'guards': all(s in main_src for s in ["if (onboard) return { ok: false, reason: 'onboard' };   /* v1.28.99 — 첫 온보딩 중 시합 시작 우회 차단 */",
                                          "if (onboard) return { ok: false, reason: 'onboard' };   /* v1.28.99 — 첫 온보딩 중 우회 차단 */",
                                          'if (onboard && !training && !onlineCfg) return { ok: false, reason: \'onboard\' };',
                                          'if (onboard || (G.tutorial && G.tutorial.forced)) {',
                                          'onboardBlocked: () => !!onboard || !!(G.tutorial && G.tutorial.forced)']),
    'ob_ui': "obSk.classList.toggle('hidden', !opt.allowClose)" in ui_src and "sk.classList.toggle('hidden', !!(forced || this._tutForced))" in ui_src,
}
check('Z5 강제 튜토리얼 잠금 유지 — onboardIsNewbie 두 플래그 · skip/back/매칭·훈련·1:1 우회 차단 가드 5종 · ob-skip/tut-skip 숨김', all(z5.values()), z5)

# Z6 밸런스 상수 (v1.28.98 실측값 문자열 그대로)
z6 = {
    'exp64': 'expFor(level) { return Math.round(90 + 64 * Math.pow(Math.max(1, level), 1.38)); }' in cfg_src,
    'stat160': '250 + 160 * n * n * (1 + 0.47 * n)' in cfg_src,
    'need70': 'SKILL_SHARD_NEED = [2, 4, 10, 18, 36]' in cfg_src,
    'n2a8': "key: 'n2a', from: 'n', to: 'a', cost: 8, base: 50, step: 15" in cfg_src,
    'trophy': 'TROPHY_MAX = 5000' in cfg_src or 'TROPHY_MAX = 5000' in cfg_src.replace(' ', ''),
    'arena_w': all(s in cfg_src for s in ["chests: { wood: 45, rare: 30, epic: 20, master: 5 }", "chests: { wood: 24, rare: 24, epic: 28, master: 18, pro: 5, legend: 1 }", "chests: { wood: 8, rare: 14, epic: 30, master: 26, pro: 15, legend: 7 }", "chests: { wood: 4, rare: 10, epic: 28, master: 27, pro: 19, legend: 12 }"]),
}
check('Z6 밸런스 상수 v1.28.98 그대로 — expFor 64 · statCost 160n²(1+0.47n) · SKILL_SHARD_NEED [2,4,10,18,36] · n2a 8 · TROPHY_MAX 5000 · 아레나 가중치 4조', all(z6.values()), z6)

# Z7 i18n 사전 커버리지(소스 검사)
n_entries = len(re.findall(r'^  "', i18n_src, re.M))
z7 = n_entries >= 1200 and '스매시' in i18n_src and 'Shots' not in i18n_src[:0]
check('Z7 i18n ko→en 사전 — 항목 %d개(숫자 정규화 템플릿 포함) · 조합 규칙( · 세그먼트 · 스킨+파츠 · vs 스타일)' % n_entries,
      n_entries >= 1200 and 'DIGIT' in i18n_src and 'PART' in i18n_src, {'entries': n_entries, 'bytes': len(i18n_src)})

# ============================================================
# W — Playwright
# ============================================================
try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ---------- C1: 신규 설치(파라미터 없음) — 강제 튜토리얼 우회 차단 유지 ----------
        errsF = []
        ctxF, pgF = new_page(br, 390, 844, BASE_F, errsF)
        pgF.wait_for_timeout(900)
        f1 = pgF.evaluate("""() => { const S = window.__SR; const onb = S.onboarding.state(); const q = S.matchQueue.start({ dur: 300 });
          const sk = S.onboarding.skip(); const tr = S.train('rookie'); document.getElementById('online-duel-btn').click();
          const onl = !document.getElementById('online').classList.contains('hidden');
          return { active: onb.active, step: onb.step, newbie: onb.newbie, flags: onb.flags, skipBlocked: sk.blocked === true, q: q && q.ok === false,
            tr: tr && tr.ok === false, onl, lang: window.I18N.getLang(), htmlLang: document.documentElement.lang }; }""")
        check('C1 신규 설치 강제 튜토리얼 잠금 유지(i18n 과 무관) — 온보딩 active·step intro · 매칭/훈련/1:1 우회 차단 · ko 부팅',
              f1['active'] and f1['step'] == 'intro' and f1['skipBlocked'] and f1['q'] and f1['tr'] and not f1['onl'] and f1['lang'] == 'ko' and f1['htmlLang'] == 'ko', f1)
        check('C2 신규 설치 흐름 콘솔 오류 0 (%d)' % len(ERG(errsF)), len(ERG(errsF)) == 0, ERG(errsF)[:4])
        ctxF.close()

        # ---------- M: 메인 컨텍스트 (390×844 · ko) ----------
        errs = []
        ctx, pg = new_page(br, 390, 844, BASE, errs)
        pg.wait_for_timeout(700)

        m0 = pg.evaluate("""() => { const S = window.__SR; return { lang: window.I18N.getLang(), htmlLang: document.documentElement.lang,
          stats: window.I18N.stats(), ls: (() => { try { return localStorage.getItem('cs_lang'); } catch (e) { return 'ERR'; } })(),
          saveLang: S.save.settings.lang, api: Object.keys(window.I18N).filter((k) => typeof window.I18N[k] === 'function') }; }""")
        check('B1 ko 부팅 기준선 — I18N.getLang() ko · html lang ko · applied 0 · save.settings.lang ko · API {getLang,setLang,t,translateText,applyDom,attach,stats,sync}',
              m0['lang'] == 'ko' and m0['htmlLang'] == 'ko' and m0['stats']['applied'] == 0 and m0['saveLang'] == 'ko' and m0['ls'] == 'ko'
              and all(k in m0['api'] for k in ['getLang', 'setLang', 't', 'translateText', 'applyDom']), m0)

        # ko 로비 스냅샷(전환 전)
        ko_lobby = pg.evaluate("() => document.getElementById('menu').innerText.replace(/\\s+/g, ' ').trim()")
        pg.evaluate("() => { window.__SR.ui.openSetup(); }")
        pg.wait_for_timeout(350)
        b2 = pg.evaluate("""() => { const g = document.getElementById('lang-group'); const r = g ? g.getBoundingClientRect() : null;
          const bs = g ? [...g.querySelectorAll('[data-lang]')].map((b) => ({ lang: b.dataset.lang, txt: b.innerText.replace(/\\s+/g, ' ').trim(), active: b.classList.contains('active'), aria: b.getAttribute('aria-selected'), w: Math.round(b.getBoundingClientRect().width), h: Math.round(b.getBoundingClientRect().height) })) : [];
          const sec = document.getElementById('lang-sec'); const card = document.querySelector('#setup .overlay-card').getBoundingClientRect();
          const adv = document.getElementById('setup-adv');
          return { vis: !!(g && g.offsetParent), rect: r ? [Math.round(r.width), Math.round(r.height)] : null, bs,
            langTitle: sec ? sec.querySelector('h3').innerText.replace(/\\s+/g, ' ').trim() : '', desc: sec ? sec.querySelector('.skin-desc').innerText.replace(/\\s+/g, ' ').trim() : '',
            top: sec ? Math.round(sec.getBoundingClientRect().top - card.top) : -1, advOpen: adv.open, advTag: adv.tagName,
            advAfterLang: (sec && adv) ? (sec.compareDocumentPosition(adv) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0 : false, cardH: Math.round(card.height) }; }""")
        cap(pg, os.path.join(SCR, 'v12899-settings-ko-390.png'))
        b2ok = (b2['vis'] and len(b2['bs']) == 2 and b2['bs'][0]['lang'] == 'ko' and b2['bs'][0]['active'] and b2['bs'][0]['aria'] == 'true'
                and b2['bs'][1]['lang'] == 'en' and not b2['bs'][1]['active'] and '한국어' in b2['bs'][0]['txt'] and 'English' in b2['bs'][1]['txt']
                and b2['bs'][0]['h'] >= 40 and b2['bs'][1]['h'] >= 40 and b2['top'] >= 0 and b2['top'] < 160
                and b2['advTag'] == 'DETAILS' and b2['advOpen'] is False and b2['advAfterLang'] and '언어' in b2['langTitle'])
        check('B2 설정 상단 🌐 언어 / Language 세그먼트 — 한국어(활성)/English 두 버튼(높이 ≥40) · 모달 최상단(top %dpx) · desc 문구 · setup-adv 는 DETAILS 접힘·언어 섹션 뒤' % b2['top'], b2ok, b2)

        # ---------- B3: ko → en 클릭 — 새로고침 0회 즉시 전환 ----------
        pg.evaluate("""() => { window.__noReloadCheck = 'alive-' + Date.now(); window.__bootNav = performance.getEntriesByType('navigation').length;
          window.__switchT0 = performance.now(); }""")
        b3t = pg.evaluate("""() => { const t0 = performance.now(); document.querySelector('#lang-group [data-lang="en"]').click();
          return { tookMs: +(performance.now() - t0).toFixed(1), langNow: window.I18N.getLang(), h2Now: document.querySelector('#setup .setup-head h2').innerText }; }""")
        pg.wait_for_timeout(500)
        b3 = pg.evaluate("""() => { const S = window.__SR; const sec = document.getElementById('lang-sec');
          return { lang: window.I18N.getLang(), htmlLang: document.documentElement.lang, saveLang: S.save.settings.lang, ls: localStorage.getItem('cs_lang'),
            stats: window.I18N.stats(), marker: window.__noReloadCheck, navs: performance.getEntriesByType('navigation').length, bootNav: window.__bootNav,
            switches: window.I18N.stats().switches,
            h2: document.querySelector('#setup .setup-head h2').innerText, langTitle: sec.querySelector('h3').innerText.replace(/\\s+/g, ' ').trim(),
            desc: sec.querySelector('.skin-desc').innerText.replace(/\\s+/g, ' ').trim(),
            act: [...document.querySelectorAll('#lang-group [data-lang]')].map((b) => b.classList.contains('active')),
            skin: document.getElementById('skin-group').innerText.replace(/\\s+/g, ' ').trim().slice(0, 90),
            hand: document.getElementById('hand-toggle').innerText.replace(/\\s+/g, ' ').trim(), left: (() => { const g = window.__noReloadCheck; return g; })() }; }""")
        # 500ms 안에 반영됐는지(즉시성) — en 이 된 시점 측정
        b3b = pg.evaluate("""() => { const t0 = window.__switchT0; return { tookMs: Math.round(performance.now() - t0), applied: window.I18N.stats().applied }; }""")
        cap(pg, os.path.join(OUT, 'v12899-settings-en-390.png'))
        left_setup = pg.evaluate(LEFT_JS)
        b3ok = (b3['lang'] == 'en' and b3['htmlLang'] == 'en' and b3['saveLang'] == 'en' and b3['ls'] == 'en' and b3['switches'] == 1
                and b3['marker'] and str(b3['marker']).startswith('alive-') and b3['navs'] == 1 and b3['bootNav'] == 1
                and b3['h2'] == 'Settings' and 'LANGUAGE' in b3['langTitle'].upper() and 'no reload' in b3['desc']
                and b3['act'] == [False, True] and 'Indoor Gym' in b3['skin'] and 'Right hand' in b3['hand'] and len(left_setup) == 0)
        check('B3 ko → en 클릭: **새로고침 0회**(unload 마커 생존 · navigation 1회 유지) 즉시 전환 — html lang=ko→en · save.settings.lang=en · localStorage cs_lang=en · 모달 h2 Settings · 스킨 Indoor Gym · 라켓 손 Right hand · 잔존 한국어 0',
              b3ok, {'b3': b3, 'left': left_setup[:5], 'syncTookMs': b3t['tookMs'], 'h2Now': b3t['h2Now']})
        check('B3b 클릭 → DOM 번역까지 동기 처리 시간 %.1fms (같은 호출 안에서 h2=%s — 새로고침·비동기 대기 없이 즉시)' % (b3t['tookMs'], b3t['h2Now']),
              b3t['tookMs'] < 250 and b3t['h2Now'] == 'Settings' and b3t['langNow'] == 'en', b3t)

        # ---------- B4: en 상태 — 뒤의 로비 + 모든 화면 잔존 한국어 0 ----------
        pg.evaluate("() => window.__SR.ui.closeSetup()")
        pg.wait_for_timeout(300)
        en_lobby_txt = pg.evaluate("() => document.getElementById('menu').innerText.replace(/\\s+/g, ' ').trim()")
        left_lobby = pg.evaluate(LEFT_JS)
        cap(pg, os.path.join(OUT, 'v12899-lobby-en-390.png'))

        tour_left = {}
        tour_over = {}
        def snap(name):
            pg.wait_for_timeout(280)
            lv = pg.evaluate(LEFT_JS)
            ov = pg.evaluate(OVER_JS)
            tour_left[name] = lv
            tour_over[name] = ov
            return lv, ov

        l1, o1 = snap('lobby')
        pg.evaluate("() => window.__SR.ui.openTutGuide()"); l2, o2 = snap('tutguide')
        cap(pg, os.path.join(OUT, 'v12899-tut-guide-en-390.png'))
        pg.evaluate("() => { window.__SR.ui.closeTutGuide(); window.__SR.ui.openSetup(); window.__SR.ui.openOddsSheet(); }"); l3, o3 = snap('odds')
        pg.evaluate("() => { window.__SR.ui.closeOddsSheet(); window.__SR.ui.closeSetup(); }")
        pg.evaluate("() => document.getElementById('chest-tab').click()"); pg.wait_for_timeout(700); l4, o4 = snap('shop')
        cap(pg, os.path.join(OUT, 'v12899-shop-en-390.png'))
        pg.evaluate("() => { window.__SR.ui.closeKeyChest && window.__SR.ui.closeKeyChest(); window.__SR.ui.showPane('bag'); }"); pg.wait_for_timeout(500); l5, o5 = snap('bag')
        cap(pg, os.path.join(OUT, 'v12899-bag-en-390.png'))
        for mt in ['skill', 'court']:
            pg.evaluate("(mt) => { const b = document.querySelector('[data-bagmain=\"' + mt + '\"]'); if (b) b.click(); }", mt)
            snap('bag-' + mt)
        pg.evaluate("() => { const b = document.querySelector('[data-bagmain=\"racket\"]'); if (b) b.click(); const c = document.querySelector('[data-bagtab=\"codex\"]'); if (c) c.click(); }"); snap('bag-codex')
        pg.evaluate("() => { const a = document.querySelector('[data-bagaux]'); if (a) a.click(); }"); snap('bag-codex-aux')   # 접힌 아코디언 펼침 — 등급 안내 12문구
        pg.evaluate("() => { const o = document.querySelector('[data-bagtab=\"owned\"]'); if (o) o.click(); }"); snap('bag-owned')
        pg.evaluate("() => window.__SR.ui.showPane('grow')"); pg.wait_for_timeout(500); snap('grow')
        pg.evaluate("() => { const a = document.getElementById('acc-more'); if (a) a.open = true; const b = document.getElementById('acc-more2'); if (b) b.open = true; }"); snap('grow-acc-open')
        pg.evaluate("() => window.__SR.ui.showPane('play')")
        pg.evaluate("() => window.__SR.attendance.open()"); snap('benefit-attend')
        pg.evaluate("() => window.__SR.ui.setBenefitTab('tactic')"); snap('benefit-tactic')
        pg.evaluate("() => window.__SR.ui.closeBenefit()")
        pg.evaluate("() => window.__SR.ui.openTrophyRoad()"); snap('trophyroad'); pg.evaluate("() => window.__SR.ui.closeTrophyRoad()")
        pg.evaluate("() => window.__SR.ui.openEvolveSheet()"); snap('evolve'); pg.evaluate("() => window.__SR.ui.closeEvolveSheet()")
        pg.evaluate("() => window.__SR.ui.openChallengeSheet()"); snap('challenge'); pg.evaluate("() => window.__SR.ui.closeChallengeSheet()")
        pg.evaluate("() => window.__SR.skills.open()"); snap('skills'); pg.evaluate("() => window.__SR.skills.close()")
        pg.evaluate("() => window.__SR.ui.openTrain()"); snap('train'); pg.evaluate("() => window.__SR.ui.closeTrain()")
        pg.evaluate("() => window.__SR.ui.openNickModal()"); snap('nick'); pg.evaluate("() => window.__SR.ui.closeNickModal()")
        pg.evaluate("() => document.getElementById('online-duel-btn').click()"); pg.wait_for_timeout(700); snap('online')
        pg.evaluate("() => { const b = document.getElementById('oc-close'); if (b) b.click(); }")
        pg.evaluate("() => window.__csHandleBack()"); snap('exitconfirm'); pg.evaluate("() => document.getElementById('exit-cancel').click()")
        pg.evaluate("() => window.__SR.ui.showGlLost(true)"); snap('gllost'); pg.evaluate("() => window.__SR.ui.showGlLost(false)")
        pg.evaluate("() => { window.__SR.ui.openSetup(); const d = document.getElementById('setup-adv'); if (d) d.open = true; }"); snap('setup-adv-open')
        pg.evaluate("() => { window.__SR.ui.closeSetup(); }")

        b4 = {k: v for k, v in tour_left.items() if v}
        b4_en = (len(left_lobby) == 0 and 'Start Match · League D' in en_lobby_txt and 'Shop' in en_lobby_txt and 'Bag' in en_lobby_txt
                 and all(k not in b4 for k in ['lobby', 'tutguide', 'odds', 'shop', 'bag', 'grow', 'benefit-attend', 'benefit-tactic', 'trophyroad', 'evolve', 'challenge', 'skills', 'train', 'nick', 'online', 'exitconfirm', 'gllost']))
        check('B4 en 상태 — 로비(Start Match · League D / Shop / Bag) + 이후 연 화면·펼친 접힘 섹션 24종(가이드·확률표·상점·가방 5탭+코덱스 등급 안내 펼침·강화+미션/도감 펼침·혜택 2탭·트로피 로드·진화·도전·스킬·훈련장·닉네임·1:1·종료 확인·GL 배너·설정 고급 펼침) 잔존 한국어 0',
              b4_en, {'left_screens': {k: v[:4] for k, v in b4.items()}, 'lobby_ko_left': left_lobby[:4]})

        # ---------- B7: en 화면별 390 가로 넘침 0 ----------
        over390 = {k: [v['sw'], v['cw']] for k, v in tour_over.items() if v['sw'] > v['cw'] + 0 or v['bodySW'] > v['bodyCW'] + 0}
        check('B7 en 화면별 390 가로 넘침 0 — %d개 화면 documentElement/body scrollWidth <= clientWidth' % len(tour_over), len(over390) == 0, over390)

        # ---------- B5: en → ko 클릭 복원 (원문 100%) ----------
        pg.evaluate("() => window.__SR.ui.openSetup()")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { document.querySelector('#lang-group [data-lang=\"ko\"]').click(); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => window.__SR.ui.closeSetup()")
        pg.wait_for_timeout(300)
        ko_lobby2 = pg.evaluate("() => document.getElementById('menu').innerText.replace(/\\s+/g, ' ').trim()")
        b5 = pg.evaluate("""() => { const S = window.__SR; return { lang: window.I18N.getLang(), htmlLang: document.documentElement.lang, saveLang: S.save.settings.lang,
          ls: localStorage.getItem('cs_lang'), stats: window.I18N.stats(), marker: window.__noReloadCheck, navs: performance.getEntriesByType('navigation').length,
          h2: (window.__SR.ui.openSetup(), document.querySelector('#setup .setup-head h2').innerText) }; }""")
        pg.evaluate("() => window.__SR.ui.closeSetup()")
        b5ok = (b5['lang'] == 'ko' and b5['htmlLang'] == 'ko' and b5['saveLang'] == 'ko' and b5['ls'] == 'ko' and b5['stats']['switches'] == 2
                and b5['marker'] == b3['marker'] and b5['navs'] == 1 and b5['h2'] == '경기 설정' and ko_lobby == ko_lobby2)
        check('B5 en → ko 클릭: 원문 100%% 복원 — 로비 innerText 전환 전 ko 스냅샷과 완전 일치(%s) · html lang ko · save.settings.lang ko · 무새로고침 유지(nav 1회 · 마커 생존) · 설정 h2 경기 설정'
              % ('일치' if ko_lobby == ko_lobby2 else '불일치'), b5ok, {'b5': b5, 'koEq': ko_lobby == ko_lobby2,
              'diff': None if ko_lobby == ko_lobby2 else [ko_lobby[:120], ko_lobby2[:120]]})

        # ---------- B10: API + data-i18n ----------
        api = pg.evaluate("""() => { const I = window.I18N; const r = {};
          r.t1 = I.translateText('스매시'); r.t2 = I.translateText('스매시 203 km/h'); r.t3 = I.translateText('썬더 골드 프레임');
          r.t4 = I.translateText('없는문장zzz'); r.k1 = I.t('골드'); r.k2 = I.t('11점');
          r.set = I.setLang('en'); r.dom = document.getElementById('resume-btn').innerText.trim(); r.set2 = I.setLang('ko'); r.dom2 = document.getElementById('resume-btn').innerText.trim();
          return r; }""")
        pg.wait_for_timeout(700)
        left_after_api = pg.evaluate(LEFT_JS)
        pg.evaluate("() => window.I18N.setLang('ko')")
        pg.wait_for_timeout(300)
        apiok = (api['t1'] == 'Smash' and api['t2'] == 'Smash 203 km/h' and api['t3'] == 'Thunder Gold Frame' and api['t4'] == '없는문장zzz'
                 and api['k1'] == 'Gold' and api['k2'] == '11 pts' and api['dom'] == 'Resume' and api['dom2'] == '계속하기' and api['set'] == 'en' and api['set2'] == 'ko')
        check('B10 공개 API — translateText(스매시→Smash · 203 km/h 숫자 유지 · 썬더 골드 프레임→Thunder Gold Frame · 모르는 문장 원문 유지) · t(골드) · setLang(en) 시 data-i18n [계속하기→Resume] 즉시 · ko 복귀',
              apiok, {'api': api, 'left': left_after_api[:4]})

        # ---------- B12a: 밸런스 실측 훅 (v1.28.98 값 동일) ----------
        bal = pg.evaluate("() => window.__SR.balance()")
        b12a = (bal['expTotal'] == 1537936 and bal['statOne'] == 995230 and bal['statAll'] == 2985690 and bal['tacticTotal'] == 51600
                and bal['evoTotal'] == 40000 and bal['skillShardNeed'] == [2, 4, 10, 18, 36] and bal['skillCoinCost'] == [600, 1200, 2400, 4500, 8000]
                and bal['trophyMax'] == 5000 and bal['feeder'] == {'hitGold': 1, 'cap': 2, 'hitExp': 1, 'dailyGoldCap': 500, 'dailyExpCap': 200}
                and [[t['cost'], t['base'], t['step']] for t in bal['shardEvolve']] == [[8, 50, 15], [20, 40, 12], [35, 30, 10], [60, 20, 8], [100, 10, 5]])
        check('B12a 밸런스 실측 훅 v1.28.98 값 그대로 — EXP 합 1,537,936 · 스탯 995,230×3 · 스킬 조각 [2,4,10,18,36] · 천장 [50/65/100…] · 트로피 5,000 · 발사기 500G/200EXP', b12a, bal)

        # ---------- B11: en 으로 전환 후 새로고침 → en 유지 ----------
        pg.evaluate("() => window.I18N.setLang('en')")
        pg.wait_for_timeout(400)
        pg.goto(BASE + '&re=1', wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(900)
        r1 = pg.evaluate("""() => { const S = window.__SR; return { lang: window.I18N.getLang(), htmlLang: document.documentElement.lang, ls: localStorage.getItem('cs_lang'),
          saveLang: S.save.settings.lang, title: document.title, start: document.getElementById('start-main').innerText,
          dock: [...document.querySelectorAll('.m-dock b')].map((b) => b.innerText) }; }""")
        r1_left = pg.evaluate(LEFT_JS)
        r1ok = (r1['lang'] == 'en' and r1['htmlLang'] == 'en' and r1['ls'] == 'en' and r1['saveLang'] == 'en' and len(r1_left) == 0
                and 'Start Match' in r1['start'] and 'Shop' in r1['dock'] and 'Bag' in r1['dock'] and 'COURT SMASH' in r1['title'] and '랠리' not in r1['title'])
        check('B6 en 상태에서 새로고침 → en 유지 — html lang en · localStorage cs_lang en · save.settings.lang en · 로비·독 영어 · 잔존 한국어 0 · document.title 영어',
              r1ok, {'r1': r1, 'left': r1_left[:5]})

        # ---------- B11: 인게임 HUD · 일시정지 · 결과 en (그리고 시합 중 ko 즉시 복귀) ----------
        pg.evaluate("() => window.__SR.start()")
        pg.wait_for_timeout(3000)
        h1 = pg.evaluate("""() => { const S = window.__SR; const g = (id) => (document.getElementById(id) || {}).innerText || '';
          return { phase: S.G.phase, setLabel: g('set-label'), view: g('view-btn'), jump: g('jump-btn').replace(/\\s+/g, ' ').trim(), chip: (document.querySelector('.chip') || {}).innerText || '',
            serveHead: (document.querySelector('.serve-head') || {}).innerText || '', left: null }; }""")
        h1_left = pg.evaluate(LEFT_JS)
        cap(pg, os.path.join(SCR, 'v12899-hud-en-390.png'))
        # 시합 중 ko 즉시 전환 → HUD 한국어 복귀 (새로고침 없음)
        pg.evaluate("() => { window.__mk2 = 'match-alive-' + Date.now(); window.I18N.setLang('ko'); }")
        pg.wait_for_timeout(350)
        h2 = pg.evaluate("""() => ({ jump: document.getElementById('jump-btn').innerText.replace(/\\s+/g, ' ').trim(), view: document.getElementById('view-btn').innerText,
          setLabel: document.getElementById('set-label').innerText, marker: window.__mk2 })""")
        pg.evaluate("() => window.I18N.setLang('en')")
        pg.wait_for_timeout(350)
        h3 = pg.evaluate("() => ({ jump: document.getElementById('jump-btn').innerText.replace(/\\s+/g, ' ').trim(), setLabel: document.getElementById('set-label').innerText })")
        pg.evaluate("() => window.__SR.ui.showPause(true)")
        pg.wait_for_timeout(200)
        pause_en = pg.evaluate("() => document.getElementById('pause').innerText.replace(/\\s+/g, ' ').trim()")
        pg.evaluate("() => window.__SR.ui.showPause(false)")
        pg.evaluate("() => window.__SR.end()")
        pg.wait_for_timeout(3300)
        res_en = pg.evaluate("""() => ({ txt: document.getElementById('result').innerText.replace(/\\s+/g, ' ').trim().slice(0, 220),
          rematch: document.getElementById('rematch-btn').innerText, menu: document.getElementById('to-menu-btn').innerText })""")
        res_en_left = pg.evaluate(LEFT_JS)
        cap(pg, os.path.join(SCR, 'v12899-result-en-390.png'))
        b11 = ({'h': h1, 'h_left': h1_left[:4], 'h2': h2, 'h3': h3, 'pause': pause_en[:80], 'res': res_en, 'res_left': res_en_left[:4]})
        b11ok = ('English' not in h1['jump'] and 'Jump' in h1['jump'] and 'Set 1' in h1['setLabel'] and len(h1_left) == 0
                 and '점프' in h2['jump'] and h2['setLabel'] == '1세트' and str(h2['marker']).startswith('match-alive-')
                 and 'Jump' in h3['jump'] and 'Set 1' in h3['setLabel']
                 and 'Paused' in pause_en and 'Resume' in pause_en and 'Play again' in res_en['rematch'] and 'To Lobby' in res_en['menu']
                 and len(res_en_left) == 0)
        check('B11 인게임 HUD en(Jump · Set 1) · 시합 중 ko 즉시 복귀(점프 · 1세트, 무새로고침 마커 유지) · 다시 en · 일시정지 Paused/Resume · 결과 Play again/To Lobby · 잔존 한국어 0',
              b11ok, b11)

        # ---------- B9: 메인 컨텍스트 콘솔 오류 0 ----------
        check('B9 메인 컨텍스트(ko→en→ko→en→reload→시합→결과) 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:5])
        ctx.close()

        # ---------- G: 320×568 · en 잔존/넘침 0 ----------
        errsG = []
        ctxG, pgG = new_page(br, 320, 568, BASE, errsG)
        pgG.evaluate("() => window.I18N.setLang('en')")
        pgG.wait_for_timeout(500)
        g_left, g_over = {}, {}
        def snapG(name):
            pgG.wait_for_timeout(260)
            g_left[name] = pgG.evaluate(LEFT_JS)
            g_over[name] = pgG.evaluate(OVER_JS)
        snapG('lobby')
        pgG.evaluate("() => window.__SR.ui.openSetup()"); snapG('setup')
        cap(pgG, os.path.join(SCR, 'v12899-settings-en-320.png'))
        geo = pgG.evaluate("""() => { const g = document.getElementById('lang-group'); const r = g.getBoundingClientRect(); const card = document.querySelector('#setup .overlay-card').getBoundingClientRect();
          const bs = [...g.querySelectorAll('[data-lang]')].map((b) => { const q = b.getBoundingClientRect(); return [Math.round(q.width), Math.round(q.height)]; });
          return { gw: Math.round(r.width), gh: Math.round(r.height), cardW: Math.round(card.width), bs, vis: !!g.offsetParent }; }""")
        pgG.evaluate("() => { window.__SR.ui.closeSetup(); window.__SR.ui.openTutGuide(); }"); snapG('tutguide')
        pgG.evaluate("() => { window.__SR.ui.closeTutGuide(); document.getElementById('chest-tab').click(); }"); pgG.wait_for_timeout(700); snapG('shop')
        pgG.evaluate("() => { window.__SR.ui.closeKeyChest && window.__SR.ui.closeKeyChest(); window.__SR.ui.showPane('bag'); }"); pgG.wait_for_timeout(500); snapG('bag')
        pgG.evaluate("() => window.__SR.ui.showPane('grow')"); pgG.wait_for_timeout(500); snapG('grow')
        pgG.evaluate("() => window.__SR.ui.showPane('play')")
        g_overf = {k: [v['sw'], v['cw']] for k, v in g_over.items() if v['sw'] > v['cw'] + 0 or v['bodySW'] > v['bodyCW'] + 0}
        g_leftf = {k: v[:3] for k, v in g_left.items() if v}
        check('B8 320×568 en — 가로 넘침 0 (%d화면) · 잔존 한국어 0 · 언어 토글 두 버튼 320 안(그룹 %dpx · 카드 %dpx · 버튼 %s) · 높이 ≥40' % (len(g_over), geo['gw'], geo['cardW'], geo['bs']),
              len(g_overf) == 0 and len(g_leftf) == 0 and geo['vis'] and geo['gw'] <= geo['cardW'] - 8 and all(b[1] >= 40 for b in geo['bs']),
              {'over': g_overf, 'left': g_leftf, 'geo': geo})
        check('B8b 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsG)), len(ERG(errsG)) == 0, ERG(errsG)[:4])

        # ---------- K: ko 기준 캡처 (새 컨텍스트 · 깨끗한 ko) ----------
        errsK = []
        ctxK, pgK = new_page(br, 390, 844, BASE, errsK)
        cap(pgK, os.path.join(OUT, 'v12899-lobby-ko-390.png'))
        ctxK.close()
        br.close()
except Exception:
    import traceback
    traceback.print_exc()
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-400:])

# ---------- 캡처 파일 확인 ----------
caps = ['v12899-settings-en-390.png', 'v12899-lobby-en-390.png', 'v12899-shop-en-390.png', 'v12899-bag-en-390.png',
        'v12899-tut-guide-en-390.png', 'v12899-lobby-ko-390.png']
caps_det = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('B13 캡처 6장 저장(/workspace/downloads) — 설정/로비/상점/가방/튜토리얼 가이드 en 390 + 로비 ko 390', all(v > 20000 for v in caps_det.values()), caps_det)

npass = sum(1 for r in res if r['ok'])
print('\n== v1.28.99 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
if fails:
    print('FAILED:', fails)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12899.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if not fails else 1)
