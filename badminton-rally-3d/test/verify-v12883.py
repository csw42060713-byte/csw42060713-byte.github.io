# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.83 검증 —
   ① 인게임 VS 점수판 2줄 레이아웃(1줄 닉네임 최대 10자 온전히 / 2줄 🏆 N + 슬림 체력 바) — 390·320 잘림 0
   ② 닉네임 중복 방지(예약어·사칭 · localStorage 사용 이력 · 1:1 매칭/대기실 실시간 상대·대기열 참가자 대조 · 실시간 확인 실패 안내)
   ③ 1시간 전수 점검 — 로비·가방 4탭·라켓 랩 9탭(+3D 보기)·상자 6종 개봉·인게임(3p/1p·서브/리시브 박스·5구질·점프 스매시·스킬·물 마시기·도발·세리머니·연승)·1:1 실제 WebSocket 2브라우저·설정/관리자 SHA-256·privacy·SW 캐시
   ④ 플레이 스토어 심사 체크리스트(타사 상표 0 · 실존 선수 실명 0 · privacy 200 · 버전/매니페스트 일치)

  python3 test/verify-v12882.py            # 로컬
  python3 test/verify-v12882.py --live     # 라이브
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import re
import socketserver
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 14)
except Exception:
    KFONT = None

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch82'
BEFORE_IMG = '/workspace/work/scratch81/v12881-ingame-tex-390.png'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
AP.add_argument('--part', default='all', choices=['all', 'a', 'b'])
args = AP.parse_args()
PART = args.part

PORT = 9514
VER = '1.28.83'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12882&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12882' % PORT

ADMIN_CODE = base64.b64decode('Q1MtQURNSU4tODg0Mg==').decode()

fails = []
res = []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:600] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12882') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def shot(pg, path):
    for k in range(3):
        try:
            pg.evaluate("() => { window.__SR.render(); }")
            pg.wait_for_timeout(50)
            pg.screenshot(path=path, timeout=20000)
            return os.path.exists(path) and os.path.getsize(path) > 5000
        except Exception as ex:
            print('shot err', ex)
            pg.wait_for_timeout(150)
    return False


def final_path(name):
    return os.path.join(OUT if not args.live else SCR, name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def boot(br, w=390, h=844, tag='', settle=600, wait_vrm=False, init=None, base=None, offline=False):
    print(el() + ' boot %s ...' % tag, flush=True)
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    if offline:
        ctx.set_offline(True)
        return ctx, pg, errs
    pg.goto(base or BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); else if (sp && sp.close) sp.close(); }")
    except Exception:
        pass
    pg.wait_for_timeout(settle)
    if wait_vrm:
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
        except Exception:
            pass
    return ctx, pg, errs


def seed(pg):
    return pg.evaluate("""() => { const S = window.__SR; const s = S.save;
      s.coins = 50000; s.keys = 6; s.trophy = 520; s.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      s.profile.level = 12; s.profile.exp = 40;
      s.skills.lv = { gale_step: 2, flame_smash: 1, iron_defense: 1, time_freeze: 0 };
      s.skills.shards = { gale_step: 5, flame_smash: 4, iron_defense: 3, time_freeze: 6 };
      S.ui.refreshMenu(); return S.skins.catalog().length; }""")


VS_JS = r"""() => {
  const S = window.__SR;
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { x:+r.x.toFixed(2), y:+r.y.toFixed(2), w:+r.width.toFixed(2), h:+r.height.toFixed(2), r:+r.right.toFixed(2), b:+r.bottom.toFixed(2) }; };
  const name = (id) => { const e = document.getElementById(id); if (!e) return null; const rr = document.createRange(); rr.selectNodeContents(e);
    const rg = rr.getBoundingClientRect(); const b = e.getBoundingClientRect(); const row = e.parentElement.getBoundingClientRect();
    return { text: e.textContent, fs: +parseFloat(getComputedStyle(e).fontSize).toFixed(2), rangeW: +rg.width.toFixed(2), boxW: +b.width.toFixed(2),
      rowW: +row.width.toFixed(2), clipped: e.scrollWidth > e.clientWidth,
      fits: (rg.width <= row.width + 0.3) && (rg.left >= row.left - 0.3) && (rg.right <= row.right + 0.3) }; };
  const q = (s) => document.querySelector(s);
  const tro = [...document.querySelectorAll('#hud .sbt-trobox')].map(R);
  const sta = [R(document.getElementById('vs-my-sta')), R(document.getElementById('vs-ai-sta'))];
  return {
    sb: R(q('#hud .scoreboard.vs-hud')), my: name('vs-my-name'), ai: name('ai-name'),
    myTop: R(q('#hud .sb-team.me .sbt-top')), myBot: R(q('#hud .sb-team.me .sbt-bot')),
    aiTop: R(q('#hud .sb-team.ai .sbt-top')), aiBot: R(q('#hud .sb-team.ai .sbt-bot')),
    tro, sta, dot: [R(document.getElementById('serve-me')), R(document.getElementById('serve-ai'))],
    ava: [...document.querySelectorAll('#hud .sbt-ava')].map(R),
    score: [R(document.getElementById('me-score')), R(document.getElementById('ai-score'))],
    doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
    calls: S.info().calls, phase: S.G.phase,
  };
}"""


def vs_ok(v, w, my_txt, ai_txt):
    my, ai = v.get('my') or {}, v.get('ai') or {}
    g = lambda R: R or {'x': 0, 'y': 0, 'w': 0, 'h': 0, 'r': 0, 'b': 0}
    myTop, myBot, aiTop, aiBot = g(v.get('myTop')), g(v.get('myBot')), g(v.get('aiTop')), g(v.get('aiBot'))
    tro = v.get('tro') or [g(None), g(None)]
    sta = v.get('sta') or [g(None), g(None)]
    dot = v.get('dot') or [g(None), g(None)]
    ava = v.get('ava') or [g(None), g(None)]
    inside = lambda a, b: a['x'] >= b['x'] - 0.8 and a['r'] <= b['r'] + 0.8 and a['y'] >= b['y'] - 0.8 and a['b'] <= b['b'] + 0.8
    return (my.get('text') == my_txt and ai.get('text') == ai_txt
            and my.get('fits') and ai.get('fits') and (not my.get('clipped')) and (not ai.get('clipped'))
            and myTop['b'] <= myBot['y'] + 0.6 and aiTop['b'] <= aiBot['y'] + 0.6          # 2줄: 이름 줄이 아래 줄 위에
            and myTop['h'] >= 10 and myTop['h'] <= 18 and aiTop['h'] >= 10 and aiTop['h'] <= 18
            and inside(tro[0], myBot) and inside(sta[0], myBot) and inside(tro[1], aiBot) and inside(sta[1], aiBot)
            and sta[0]['h'] <= 6.5 and sta[1]['h'] <= 6.5 and sta[0]['w'] >= 30 and sta[1]['w'] >= 30      # 슬림 체력 바
            and tro[0]['h'] <= 17 and tro[1]['h'] <= 17
            and myBot['y'] >= myTop['b'] - 0.5 and aiBot['y'] >= aiTop['b'] - 0.5
            and v['sb']['h'] <= 56 and v['doc'][0] <= v['doc'][1] and v['calls'] <= 350
            # 서브 점은 아바타 모서리 배지 — 닉네임 글자(range)와 겹치지 않음
            and abs((dot[0]['x'] + dot[0]['w'] / 2) - (ava[0]['r'] - 3)) <= 10 and abs((dot[1]['x'] + dot[1]['w'] / 2) - (ava[1]['x'] + 3)) <= 10
            and dot[0]['y'] <= ava[0]['y'] + 4 and dot[1]['y'] <= ava[1]['y'] + 4)


# ================= A. 정적 =================
if not args.live and PART in ('a', 'all'):
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'manifest.webmanifest', 'js/main.js', 'js/ui.js',
             'js/online.js', 'js/net.js', 'js/court.js', 'js/store.js', 'js/config.js', 'js/vrm-avatar.js', 'js/viewer.js',
             'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js', 'css/style.css']
    texts = {}
    for f in FILES:
        try:
            st, t = gett(f)
            texts[f] = t
        except Exception as ex:
            texts[f] = ''
            check('A0 파일 응답 ' + f, False, {'err': str(ex)})
    html, sw, pkg, mn, uij, onj, netj = (texts['index.html'], texts['sw.js'], texts['package.json'], texts['js/main.js'],
                                         texts['js/ui.js'], texts['js/online.js'], texts['js/net.js'])
    css, cj = texts['css/style.css'], texts['js/court.js']
    r3, shim, ss = texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']
    mfw = texts['manifest.webmanifest']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · manifest · import 쿼리 · APP_VER · 이전 버전 잔재 0' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.81' not in html + sw + uij + mn + onj + netj + cj + css)
          and ('?v=' + VER) in mn and ('?v=' + VER) in onj and ("APP_VER = '%s'" % VER) in mn
          and '"version"' not in mfw,
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg, 'app': ("APP_VER = '%s'" % VER) in mn})

    md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
    check('A2 v1.28.77 원본 3D 엔진 3파일 1:1 보존 — racket3d.js · racketshim.js · smashsound.js md5 동일',
          md5(r3) == '4ab6a89e9bbf285abdd7c11a32d182d8' and md5(shim) == 'f7a240056c75a35c6e645fe89d9cbebc'
          and md5(ss) == '820dae898f32ac2f3d65fe343024ebac',
          {'r3': md5(r3), 'shim': md5(shim), 'ss': md5(ss)})

    check('A3 v1.28.78~81 기능 마커 보존 — 실사 텍스처 · 슬림 트로피 바 · 닉 모달 · 31종 썸네일 · 5단계 상자 · 스킬 · 물 마시기/도발 · 연승 · 서브 위치 · 프리셋 WebP',
          all(k in uij for k in ['bs-thumb', 'skinId', '_chestShowSummary', 'chestState()', 'chestTap()', 'validateNick(', 'saveNickModal(', 'defaultNick()', 'PRESET_THUMB'])
          and all(k in mn for k in ['FEEL.INPUT_BUFFER_S', 'EMOTE_LINES', 'aiTaunt(', 'streakTrophyBonus(', 'serveSpot:', 'onNickChange:'])
          and all(k in cj for k in ['lobby-contact', 'crowd-bokeh', 'CAP_HALF = 0.278', 'paintCourtDecal', 'SR_REPEAT = { wood: [10, 12], mat: [2, 4] }'])
          and all(k in css for k in ['.co-beam', '.co-summary', '.bag-skin .bs-swatch', '.bs-thumb', '.lobby-head.v81-slim', '.tier-progress.tro-strip.v81-tro'])
          and 'openChestDirect' in texts['js/store.js'] and 'v81-slim' in html and 'tro-medal' in html, {})

    # v1.28.83 VS 점수판 2줄 정적
    sb_html = html.split('<div class="scoreboard vs-hud"')[1].split('<!-- v1.28.67 — 체력 게이지는')[0]
    me_block = sb_html.split('sb-team me')[1].split('sb-team ai')[0]
    ai_block = sb_html.split('sb-team ai')[1]
    check('A4 v1.28.83 VS 점수판 2줄 정적 — 1줄(.sbt-top>#vs-my-name/#ai-name) · 2줄(.sbt-bot>트로피 알약+체력 바) · 서브 점 아바타 배지 · CSS·fitVsNick',
          'id="vs-my-name"' in me_block and 'id="ai-name"' in ai_block
          and 'sbt-bot' in me_block and 'sbt-bot' in ai_block and 'id="vs-my-sta"' in me_block.split('sbt-bot')[1] and 'id="vs-ai-sta"' in ai_block.split('sbt-bot')[1]
          and 'id="vs-my-trophy"' in me_block.split('sbt-bot')[1] and 'id="vs-ai-trophy"' in ai_block.split('sbt-bot')[1]
          and 'id="vs-my-trophy"' not in me_block.split('sbt-top')[1].split('sbt-bot')[0]
          and 'id="serve-me"' in me_block and 'id="serve-ai"' in ai_block
          and 'serve-dot' in me_block.split('sbt-info')[0] and 'sbt-bot' not in me_block.split('sbt-info')[0]
          and 'fitVsNick(force)' in uij and 'this.fitVsNick();' in uij and 'this.fitVsNick(true);' in uij
          and '#hud .scoreboard.vs-hud .sbt-bot' in css and '#hud .scoreboard.vs-hud .sbt-name' in css
          and 'fitKey' in uij and 'createRange()' in uij, {})

    # v1.28.83 닉네임 중복 방지 정적
    check('A5 v1.28.83 닉네임 중복 방지 정적 — 예약어 목록(AI·나·상대·관리자·운영자·admin·system·courtsmash·코트스매시·shuttlix·셔틀릭스) · nickNorm · 사용 이력 localStorage · 1:1 검증·실시간 대조',
          "NICK_RESERVED_EXACT = ['ai', '나', '상대']" in uij
          and "NICK_RESERVED_PART = ['관리자', '운영자', 'admin', 'system', 'courtsmash', '코트스매시', 'shuttlix', '셔틀릭스']" in uij
          and "NICK_USED_KEY = 'courtsmash.nick.used.v1'" in uij
          and all(k in uij for k in ['nickNorm(raw)', '_nickStore()', '_nickStoreSave(o)', 'rememberNick(raw)', 'rememberPeerNick(raw)',
                                      '이 기기에서 이미 사용한 닉네임이에요', '1:1 대전에서 만난 상대가 쓰던 닉네임이에요',
                                      '사용할 수 없는 예약어예요', '운영자·게임 이름은 닉네임으로 쓸 수 없어요'])
          and all(k in onj for k in ['_normNick(v)', '_sameNick(a, b)', '_validateNick(raw)', '_ensureNick()', '_queuePeers(list)', '_checkRoomDup()',
                                      '_roomDupNick()', 'recheckNick()', '상대와 닉네임이 같아 시작할 수 없어요', '매칭하지 않았어요',
                                      '닉네임 중복을 확인할 수 없어요', 'peers: (list) =>'])
          and all(k in netj for k in ['this.peers = []', '_emitPeers()', '_trackPresence(force)', 'peers'])
          and all(k in mn for k in ['validateNick: (n) =>', 'rememberNick: (n) =>', 'rememberPeerNick: (n) =>', 'online.recheckNick()']), {})

    st_pv, pvb = get('privacy.html')
    pv = pvb.decode('utf-8', 'replace')
    check('A6 개인정보처리방침 — 200 · 닉네임 사용 이력 키(courtsmash.nick.used.v1) 안내 · 글로벌 영구 유니크 미보장 고지 · v%s · privacy 링크' % VER,
          st_pv == 200 and 'courtsmash.nick.used.v1' in pv and '닉네임 중복 방지' in pv and '영구히 독점하는 것은 보장하지 않습니다' in pv
          and ('v' + VER) in pv and 'href="./privacy.html"' in html and 'setup-legal' in html, {'status': st_pv})

    # 플레이 스토어 심사 체크리스트
    audit_files = [os.path.join(ROOT, f) for f in ['index.html', 'privacy.html', 'manifest.webmanifest', 'sw.js', 'package.json', 'css/style.css']]
    audit_files += glob.glob(os.path.join(ROOT, 'js', '*.js')) + glob.glob(os.path.join(ROOT, '*.md'))
    BAD_RE = re.compile(r'요넥스|yonex|\b빅터\b|\bVictor\b|li-?ning|리닝|김원호|서승재|안세영|이용대|정쓰웨이', re.I)
    BWF_RE = re.compile(r'\bBWF\b')
    hits_bad, hits_bwf = [], []
    for fp in audit_files:
        if not os.path.exists(fp):
            continue
        try:
            t = open(fp, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        for m in BAD_RE.finditer(t):
            hits_bad.append((os.path.relpath(fp, ROOT), m.group(0)))
        for m in BWF_RE.finditer(t):
            hits_bwf.append(os.path.relpath(fp, ROOT))
    vis_text = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    vis_text = re.sub(r'<[^>]+>', ' ', vis_text)
    vis_bad = BAD_RE.findall(vis_text) + BWF_RE.findall(vis_text)
    check('A7 플레이 심사 grep — 타사 상표(요넥스/빅터/리닝 등)·실존 선수 실명·BWF 대문자 0 (%d개 파일) · 화면 문자열 0 · 평문 관리자 코드 0' % len(audit_files),
          len(hits_bad) == 0 and len(hits_bwf) == 0 and len(vis_bad) == 0
          and all(ADMIN_CODE not in t and ADMIN_CODE.lower() not in t.lower() for t in texts.values()),
          {'bad': hits_bad[:8], 'bwf': hits_bwf[:8], 'vis': vis_bad[:8]})

    # 자산 · 셸
    n_rackets = len(glob.glob(os.path.join(ROOT, 'assets', 'rackets', '*.webp')))
    n_tex = len(glob.glob(os.path.join(ROOT, 'assets', 'textures', '*.webp')))
    shell_js = re.findall(r"'\./js/([a-z0-9\-]+)\.js\?v='", sw)
    missing = [j for j in shell_js if not os.path.exists(os.path.join(ROOT, 'js', j + '.js'))]
    check('A8 자산·SW 셸 — 라켓 썸네일 %d종 · 텍스처 %d종 · 셸 JS %d개 전부 존재(%s) · manifest start_url/scope/id=./ · name/theme' % (
        n_rackets, n_tex, len(shell_js), ','.join(missing[:4])),
          n_rackets == 34 and n_tex == 2 and len(missing) == 0 and len(shell_js) >= 20
          and '"start_url": "./?source=pwa"' in mfw and '"scope": "./"' in mfw and '"id": "./"' in mfw
          and './assets/textures/gym-wood.webp' in sw and './assets/rackets/presetBasic.webp' in sw
          and './js/online.js?v=\' + VERSION' in sw, {'rackets': n_rackets, 'tex': n_tex, 'shell': len(shell_js)})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    if PART in ('a', 'all'):
        # ---------- 1) 메인 390 컨텍스트 — VS 2줄 · 닉 검증/이력/모달 · 로비·가방·라켓랩·상자·인게임 스윕 ----------
        ctx, pg, errs = boot(br, 390, 844, tag='M', settle=600, wait_vrm=False)
        seed(pg)
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 12; k++) S.tick(1/60); }")
        pg.wait_for_timeout(200)

        # --- ① VS 점수판 2줄 (390) ---
        pg.evaluate("""() => { const S = window.__SR; localStorage.removeItem('courtsmash.nick.used.v1'); S.save.profile.nick = '승우짱';
          S.setTrophy(120); S.start({view:'3p'}); S.step(0.45); S.ui.hint(''); for (let i=0;i<20;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(200)
        v390a = pg.evaluate(VS_JS)
        check('V1 VS 점수판 2줄(390) — "승우짱" 이름 %.2fpx / 줄 %.1fpx (잘림 %s) · 2줄(이름 y%.1f~%.1f → 아래줄 y%.1f, 트로피 %.0fx%.0f · 체력 바 높이 %.1fpx 너비 %.0f) · 점수판 높이 %.0f · 넘침 %d/%d · 콜 %d' % (
            (v390a['my'] or {}).get('fs', 0), (v390a['my'] or {}).get('rowW', 0), (v390a['my'] or {}).get('clipped'),
            v390a['myTop']['y'], v390a['myTop']['b'], v390a['myBot']['y'], v390a['tro'][0]['w'], v390a['tro'][0]['h'],
            v390a['sta'][0]['h'], v390a['sta'][0]['w'], v390a['sb']['h'], v390a['doc'][0], v390a['doc'][1], v390a['calls']),
              vs_ok(v390a, 390, '승우짱', 'AI'), {'my': v390a['my'], 'ai': v390a['ai'], 'top': v390a['myTop'], 'bot': v390a['myBot'], 'tro': v390a['tro'], 'sta': v390a['sta'], 'dot': v390a['dot'], 'ava': v390a['ava'], 'sb': v390a['sb']})
        # 7~10자 닉: '배드민턴고수'(6) · '가나다라마바사아자차'(10)
        pg.evaluate("""() => { const S = window.__SR; S.save.profile.nick = '배드민턴고수'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        v390b = pg.evaluate(VS_JS)
        check('V2 VS 점수판(390) "배드민턴고수" 온전히 — 폰트 %.2fpx · 텍스트 %.1fpx ≤ 줄 %.1fpx · 잘림 %s' % (
            v390b['my']['fs'], v390b['my']['rangeW'], v390b['my']['rowW'], v390b['my']['clipped']),
              vs_ok(v390b, 390, '배드민턴고수', 'AI'), v390b['my'])
        pg.evaluate("""() => { const S = window.__SR; S.save.profile.nick = '가나다라마바사아자차'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        v390c = pg.evaluate(VS_JS)
        check('V3 VS 점수판(390) 10자 "가나다라마바사아자차" 온전히 — 폰트 %.2fpx(≥9) · 텍스트 %.1fpx ≤ 줄 %.1fpx · 잘림 %s' % (
            v390c['my']['fs'], v390c['my']['rangeW'], v390c['my']['rowW'], v390c['my']['clipped']),
              vs_ok(v390c, 390, '가나다라마바사아자차', 'AI') and v390c['my']['fs'] >= 9.0, v390c['my'])
        # 점수 두 자리(10+)에도 10자 닉 유지
        pg.evaluate("""() => { const S = window.__SR; S.score(12, 10); for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(120)
        v390d = pg.evaluate(VS_JS)
        check('V4 점수 두 자리(12:10)에서도 10자 닉 잘림 0 — 폰트 %.2fpx · 이름 %.1f/%.1f · 점수 %s' % (
            v390d['my']['fs'], v390d['my']['rangeW'], v390d['my']['rowW'], (v390d['my'] or {}).get('clipped')),
              v390d['my']['fits'] and not v390d['my']['clipped'] and v390d['doc'][0] <= v390d['doc'][1], v390d['my'])

        # 상대(온라인) 10자 닉 — opponentName 경로
        pg.evaluate("""() => { const S = window.__SR; S.save.profile.nick = '승우짱'; S.G.online = { active: true, peerNick: '가나다라마바사아자차' };
          for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        v390e = pg.evaluate(VS_JS)
        check('V5 VS 점수판(390) 상대 10자 닉 — 내 "승우짱" %.2fpx · 상대 10자 %.2fpx · 양쪽 잘림 %s/%s' % (
            v390e['my']['fs'], v390e['ai']['fs'], v390e['my']['clipped'], v390e['ai']['clipped']),
              vs_ok(v390e, 390, '승우짱', '가나다라마바사아자차') and v390e['ai']['fits'], {'my': v390e['my'], 'ai': v390e['ai']})
        pg.evaluate("() => { const S = window.__SR; S.G.online = null; S.save.profile.nick = '승우짱'; S.score(0, 0); for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); }")
        shot(pg, final_path('v12882-vs-nick-fixed-390.png'))

        # 320×568
        pg.set_viewport_size({'width': 320, 'height': 568})
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; for (let i=0;i<8;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); S.render(); }")
        v320a = pg.evaluate(VS_JS)
        check('V6 VS 점수판 2줄(320×568) — "승우짱" 폰트 %.2fpx · 텍스트 %.1fpx ≤ 줄 %.1fpx · 체력 바 %.1fpx · 점수판 높이 %.0f · 넘침 %d/%d · 콜 %d' % (
            v320a['my']['fs'], v320a['my']['rangeW'], v320a['my']['rowW'], v320a['sta'][0]['h'], v320a['sb']['h'], v320a['doc'][0], v320a['doc'][1], v320a['calls']),
              vs_ok(v320a, 320, '승우짱', 'AI') and v320a['my']['fs'] >= 8.0, {'my': v320a['my'], 'ai': v320a['ai'], 'sb': v320a['sb'], 'sta': v320a['sta'], 'dot': v320a['dot'], 'doc': v320a['doc']})
        pg.evaluate("""() => { const S = window.__SR; S.save.profile.nick = '가나다라마바사아자차'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        v320b = pg.evaluate(VS_JS)
        check('V7 VS 점수판(320) 10자 "가나다라마바사아자차" 온전히 — 폰트 %.2fpx(≥8) · 텍스트 %.1fpx ≤ 줄 %.1fpx · 잘림 %s' % (
            v320b['my']['fs'], v320b['my']['rangeW'], v320b['my']['rowW'], v320b['my']['clipped']),
              vs_ok(v320b, 320, '가나다라마바사아자차', 'AI') and v320b['my']['fs'] >= 8.0, v320b['my'])
        # 320 · 점수 두 자리에서도 10자 닉 잘림 0 (폰트는 자동으로 더 작아짐)
        pg.evaluate("""() => { const S = window.__SR; S.score(12, 10); for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(120)
        v320d = pg.evaluate(VS_JS)
        v320d_ok = v320d['my']['fits'] and not v320d['my']['clipped'] and v320d['doc'][0] <= v320d['doc'][1]
        res.append({'name': 'V7b 320 점수 두 자리(12:10) + 10자 닉 잘림 0', 'ok': bool(v320d_ok), 'detail': v320d['my']})
        print(el() + (' PASS ' if v320d_ok else ' FAIL ') + 'V7b 320 점수 두 자리(12:10) + 10자 닉 잘림 0 — 폰트 %.2fpx · 텍스트 %.1f/%.1f' % (v320d['my']['fs'], v320d['my']['rangeW'], v320d['my']['rowW']), flush=True)
        if not v320d_ok:
            fails.append('V7b 320 점수 두 자리(12:10) + 10자 닉 잘림 0')
        pg.evaluate("""() => { const S = window.__SR; S.score(0, 0); S.save.profile.nick = '배드민턴고수'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        v320c = pg.evaluate(VS_JS)
        check('V8 VS 점수판(320) "배드민턴고수" 온전히 — 폰트 %.2fpx · 텍스트 %.1fpx ≤ 줄 %.1fpx' % (
            v320c['my']['fs'], v320c['my']['rangeW'], v320c['my']['rowW']),
              vs_ok(v320c, 320, '배드민턴고수', 'AI'), v320c['my'])
        shot(pg, os.path.join(SCR, 'v12882-vs-320-6char.png'))
        pg.evaluate("""() => { const S = window.__SR; S.save.profile.nick = '가나다라마바사아자차'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }""")
        pg.wait_for_timeout(150)
        shot(pg, final_path('v12882-vs-nick-fixed-320.png'))
        pg.set_viewport_size({'width': 390, 'height': 844})
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('play'); S.save.profile.nick = '승우짱'; localStorage.removeItem('courtsmash.nick.used.v1'); S.ui.refreshMenu(); for (let i=0;i<8;i++) S.tick(1/60); }")
        pg.wait_for_timeout(200)

        # --- ② 닉네임 검증: 예약어·사칭·정규화 ---
        nv = pg.evaluate("""() => {
          const ui = window.__SR.ui; localStorage.removeItem('courtsmash.nick.used.v1'); window.__SR.save.profile.nick = '';
          const blockExact = ['AI', 'ai', 'a i', 'Ai', '나', '나 ', '상대', '상 대'];
          const blockPart = ['관리자', '운영자', 'admin', 'Admin', 'a d m i n', 'system', 'SYSTEM', 'courtsmash', 'CourtSmash', '코트스매시', '코트 스매시', 'shuttlix', '셔틀릭스', '셔틀 릭스', '관리자1', '운영자봇', 'the admin'];
          const allow = ['승우짱', '배드민턴고수', 'abcdefghij', '나나', '상대방', 'AiFan', 'kai', 'ginger', 'player-1', '코트왕'];
          const r = { blockExact: {}, blockPart: {}, allow: {} };
          blockExact.forEach(t => { const v = ui.validateNick(t); r.blockExact[t] = [v.ok, v.msg]; });
          blockPart.forEach(t => { const v = ui.validateNick(t); r.blockPart[t] = [v.ok, v.msg]; });
          allow.forEach(t => { const v = ui.validateNick(t); r.allow[t] = [v.ok, v.value]; });
          const old = { blank: ui.validateNick('   '), bad: ui.validateNick('시발123'), sym: ui.validateNick('!!!@@@###'), cut: ui.validateNick('abcdefghijkl'), sp: ui.validateNick('승우 짱!') };
          return { r, old, norm: [ui.nickNorm('승 우 짱'), ui.nickNorm('승우짱'), ui.nickNorm('Admin'), ui.nickNorm('ADMIN')] }; }""")
        be, bp, al = nv['r']['blockExact'], nv['r']['blockPart'], nv['r']['allow']
        check('N1 예약어·사칭 차단(대소문자·공백 무시) — 정확 %d/%d 거절(예시 AI/Ai/"a i"/나/상대) · 포함 %d/%d 거절(관리자·admin·"a d m i n"·system·코트스매시·"코트 스매시"·셔틀릭스 등)' % (
            sum(1 for v in be.values() if v[0] is False), len(be), sum(1 for v in bp.values() if v[0] is False), len(bp)),
              all(v[0] is False and ('예약어' in v[1] or '운영자·게임 이름' in v[1]) for v in be.values())
              and all(v[0] is False and '운영자·게임 이름' in v[1] for v in bp.values()), {'be': be, 'bp': bp})
        check('N2 정상 닉 허용 + 기존 규칙 유지 — 허용 %d/%d(승우짱·배드민턴고수·나나·상대방·AiFan·kai 등) · 공백만/금칙어/기호만 거절 · 10자 잘림 · "승우 짱!"→"%s" · 정규화 %s' % (
            sum(1 for v in al.values() if v[0] is True), len(al), nv['old']['sp']['value'], nv['norm']),
              all(v[0] is True for v in al.values())
              and nv['old']['blank']['ok'] is False and nv['old']['bad']['ok'] is False and nv['old']['sym']['ok'] is False
              and nv['old']['cut']['ok'] is True and nv['old']['cut']['value'] == 'abcdefghij'
              and nv['old']['sp']['ok'] is True and nv['old']['sp']['value'] == '승우 짱'
              and nv['norm'][0] == nv['norm'][1] == '승우짱' and nv['norm'][2] == nv['norm'][3] == 'admin',
              {'al': {k: v for k, v in al.items() if not v[0]}, 'old': nv['old'], 'norm': nv['norm']})

        # --- ③ localStorage 사용 이력 중복 ---
        hist = pg.evaluate("""() => { const ui = window.__SR.ui; localStorage.removeItem('courtsmash.nick.used.v1'); window.__SR.save.profile.nick = '';
          const a0 = ui.validateNick('승우짱');
          ui.rememberNick('승우짱');
          const a1 = ui.validateNick('승 우 짱');      // 공백만 다른 같은 닉
          const a2 = ui.validateNick('승우짱');
          const a3 = ui.validateNick('배드민턴고수');   // 새 닉
          ui.rememberPeerNick('민수');
          const b1 = ui.validateNick('민 수');
          const b2 = ui.validateNick('민수형');
          window.__SR.save.profile.nick = '승우짱';      // 지금 쓰는 닉 재저장은 통과
          const a4 = ui.validateNick('승우짱');
          const def = ui.validateNick('시우');
          return { a0: a0.ok, a1: [a1.ok, a1.msg], a2: [a2.ok, a2.msg], a3: a3.ok, b1: [b1.ok, b1.msg], b2: b2.ok, a4: a4.ok, def: def.ok,
            store: JSON.parse(localStorage.getItem('courtsmash.nick.used.v1') || '{}') }; }""")
        check('N3 localStorage 사용 이력 중복 — 내 닉 "승우짱" 기록 후 "승 우 짱" 거절(%s) · "배드민턴고수" 허용 %s · 1:1 상대 "민수" 기록 후 "민 수" 거절(%s) · "민수형" 허용 %s · 현재 닉 재저장 허용 %s · 기본 이름 허용 %s' % (
            hist['a1'][1], hist['a3'], hist['b1'][1], hist['b2'], hist['a4'], hist['def']),
              hist['a0'] is True and hist['a1'][0] is False and '이 기기에서 이미 사용한 닉네임이에요' in hist['a1'][1]
              and hist['a2'][0] is False and hist['a3'] is True and hist['b1'][0] is False
              and '1:1 대전에서 만난 상대가 쓰던 닉네임이에요' in hist['b1'][1] and hist['b2'] is True
              and hist['a4'] is True and hist['def'] is True
              and '승우짱' in hist['store'].get('mine', []) and '민수' in hist['store'].get('others', []), hist)

        # --- ④ 프로필 닉네임 모달(클릭 → 저장/차단) + 중복 안내 캡처 ---
        pg.evaluate("() => { const S = window.__SR; localStorage.removeItem('courtsmash.nick.used.v1'); S.save.profile.nick = ''; S.ui.refreshMenu(); }")
        box = pg.evaluate("() => { const r = document.getElementById('lobby-ava').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")
        pg.mouse.click(box[0], box[1])
        pg.wait_for_timeout(200)
        m0 = pg.evaluate("() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), val: document.getElementById('nick-input').value, maxlen: document.getElementById('nick-input').getAttribute('maxlength') })")
        # 예약어 '관리자' → 차단 + 캡처
        pg.evaluate("() => { const i = document.getElementById('nick-input'); i.value = '관리자'; i.dispatchEvent(new Event('input')); }")
        pg.click('#nick-save')
        pg.wait_for_timeout(150)
        m1 = pg.evaluate("() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), err: document.getElementById('nick-err').textContent, nick: window.__SR.save.profile.nick })")
        pg.evaluate("() => { window.__SR.render(); }")
        pg.wait_for_timeout(40)
        shot(pg, os.path.join(SCR, 'v12882-nick-reserved-modal.png'))
        # '승우짱' 저장 → 반영
        pg.evaluate("() => { const i = document.getElementById('nick-input'); i.value = '승우짱'; i.dispatchEvent(new Event('input')); }")
        pg.click('#nick-save')
        pg.wait_for_timeout(180)
        m2 = pg.evaluate("""() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), lobby: document.getElementById('lobby-name').textContent,
          nick: window.__SR.save.profile.nick, ls: (JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}').profile || {}).nick,
          vs: document.getElementById('vs-my-name').textContent, oc: document.getElementById('oc-nick').value,
          hist: JSON.parse(localStorage.getItem('courtsmash.nick.used.v1') || '{}').mine || [] })""")
        # 다른 닉 저장 후 이전 닉 재사용 시도 → 이력 차단 + 캡처
        pg.evaluate("() => { window.__SR.ui.openNickModal(); const i = document.getElementById('nick-input'); i.value = '배드민턴고수'; i.dispatchEvent(new Event('input')); }")
        pg.click('#nick-save')
        pg.wait_for_timeout(180)
        pg.evaluate("() => { window.__SR.ui.openNickModal(); const i = document.getElementById('nick-input'); i.value = '승우 짱'; i.dispatchEvent(new Event('input')); }")
        pg.click('#nick-save')
        pg.wait_for_timeout(150)
        m3 = pg.evaluate("""() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), err: document.getElementById('nick-err').textContent,
          nick: window.__SR.save.profile.nick, lobby: document.getElementById('lobby-name').textContent })""")
        shot(pg, os.path.join(SCR, 'v12882-nick-dup-modal.png'))
        pg.evaluate("() => window.__SR.ui.closeNickModal()")
        pg.wait_for_timeout(80)
        check('N4 프로필 모달 — 열림 %s/초기 "%s"(10자) · 예약어 "관리자" 차단(모달 유지 %s · "%s") · "승우짱" 저장 → 로비 "%s" VS "%s" localStorage "%s" 1:1 "%s" 이력 %s' % (
            m0['open'], m0['val'], m1['open'], m1['err'], m2['lobby'], m2['vs'], m2['ls'], m2['oc'], m2['hist']),
              m0['open'] and m0['val'] == '시우' and m0['maxlen'] == '10'
              and m1['open'] and '운영자·게임 이름' in m1['err'] and m1['nick'] == ''
              and m2['lobby'] == '승우짱' and m2['vs'] == '승우짱' and m2['ls'] == '승우짱' and m2['oc'] == '승우짱' and '승우짱' in m2['hist'],
              {'m0': m0, 'm1': m1, 'm2': m2})
        check('N5 이전에 쓴 닉 재사용 차단 — "배드민턴고수" 저장 후 "승우 짱" 시도 → 모달 유지 %s · "%s" · 현재 닉 "%s" 유지' % (
            m3['open'], m3['err'], m3['nick']),
              m3['open'] and '이 기기에서 이미 사용한 닉네임이에요' in m3['err'] and m3['nick'] == '배드민턴고수' and m3['lobby'] == '배드민턴고수', m3)

        # --- ⑤ 1:1 로비 입력란 검증(예약어 차단 → 시합 시작 막힘) ---
        pg.evaluate("() => { const S = window.__SR; S.save.profile.nick = '승우짱'; S.ui.refreshMenu(); window.__ONLINE.open(); }")
        pg.wait_for_timeout(150)
        pg.evaluate("""() => { const i = document.getElementById('oc-nick'); i.value = 'Ad Min'; i.dispatchEvent(new Event('input')); }""")
        pg.wait_for_timeout(80)
        o1 = pg.evaluate("() => ({ err: document.getElementById('oc-err').textContent, nick: window.__SR.save.profile.nick })")
        pg.evaluate("() => document.getElementById('oc-quick').click()")
        pg.wait_for_timeout(250)
        o2 = pg.evaluate("() => ({ st: window.__ONLINE.state, queue: window.__ONLINE.queueState().active, err: document.getElementById('oc-err').textContent, lobbyOpen: !document.getElementById('online').classList.contains('hidden') })")
        pg.evaluate("""() => { const i = document.getElementById('oc-nick'); i.value = '승우짱'; i.dispatchEvent(new Event('input')); }""")
        pg.wait_for_timeout(80)
        o3 = pg.evaluate("() => ({ err: document.getElementById('oc-err').textContent, nick: window.__SR.save.profile.nick, field: document.getElementById('oc-nick').value })")
        pg.evaluate("() => { try { window.__ONLINE.closeLobby(); } catch (e) {} }")
        pg.wait_for_timeout(100)
        check('N6 1:1 로비 닉 입력 검증 — "Ad Min" 입력 시 안내 "%s" · 시합 시작 차단(상태 %s · 대기열 %s · 로비 유지 %s) · 수정 후 "%s" 저장' % (
            o1['err'], o2['st'], o2['queue'], o2['lobbyOpen'], o3['nick']),
              '운영자·게임 이름' in o1['err'] and o1['nick'] == '승우짱' and o2['st'] == 'lobby' and o2['queue'] is False
              and o2['lobbyOpen'] and o3['nick'] == '승우짱' and o3['err'] == '', {'o1': o1, 'o2': o2, 'o3': o3})

        # --- ⑥ 로비 스윕(390) ---
        lobby = pg.evaluate(r"""() => { const S = window.__SR;
          S.ui.showPane('play'); S.toMenu(); S.setUnlockedLeague(1); S.setTrophy(520); S.ui.refreshMenu();
          for (let k = 0; k < 16; k++) S.tick(1/60);
          const head = document.querySelector('#menu .lobby-head'); const hr = head.getBoundingClientRect();
          const strip = document.getElementById('trophy-strip'); const sr = strip.getBoundingClientRect();
          const kids = [...strip.children].filter(e => getComputedStyle(e).display !== 'none' && !e.classList.contains('hidden'));
          const rowSpread = Math.max(...kids.map(e => e.getBoundingClientRect().y + e.getBoundingClientRect().height / 2)) - Math.min(...kids.map(e => e.getBoundingClientRect().y + e.getBoundingClientRect().height / 2));
          const tap = S.lobby.tap();
          const bub = document.getElementById('lobby-bubble');
          return { headH: Math.round(hr.height), rowSpread: +rowSpread.toFixed(1), big: document.getElementById('tro-big').textContent,
            medal: document.getElementById('tro-medal-ico').textContent, go: document.querySelector('#trophy-strip .tro-go').textContent,
            next: document.getElementById('tro-next-txt').textContent, chestSlots: document.querySelectorAll('#chest-row .chest-slot').length,
            chips: ['tactic-strip','attend-strip','streak-badge','tutorial-banner'].map(id => !!document.getElementById(id)),
            tap: [tap.ok, tap.id, tap.hearts], bubShow: bub.classList.contains('show'), bubTxt: bub.textContent,
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], calls: S.info().calls }; }""")
        check('L1 로비(390) — 슬림 트로피 바 높이 %dpx(≤46)·1줄 중심편차 %.1fpx · 🏆 %s · 메달 %s · "%s" · 보상 "%s" · 상자 슬롯 %d칸 · 칩 4종 %s · 넘침 %d/%d' % (
            lobby['headH'], lobby['rowSpread'], lobby['big'], lobby['medal'], lobby['go'], lobby['next'], lobby['chestSlots'], lobby['chips'], lobby['doc'][0], lobby['doc'][1]),
              lobby['headH'] <= 46 and lobby['rowSpread'] <= 8 and lobby['big'] == '520' and lobby['go'].startswith('보기')
              and lobby['chestSlots'] == 4 and all(lobby['chips']) and lobby['doc'][0] <= lobby['doc'][1], lobby)
        check('L2 로비 캐릭터 톡! — 탭 %s · 말풍선 표시 %s · "%s"' % (lobby['tap'][:2], lobby['bubShow'], lobby['bubTxt'][:24]),
              lobby['tap'][0] is True and lobby['bubShow'] is True and len(lobby['bubTxt'] or '') > 0, lobby['tap'])
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 100; k++) S.tick(1/60); }")
        # 전술 · 출석 · 연승 · 튜토리얼 · 설정 시트
        sheets = pg.evaluate(r"""() => { const S = window.__SR; const out = {};
          const vis = (id) => { const e = document.getElementById(id); return !!(e && !e.classList.contains('hidden')); };
          document.getElementById('tactic-strip').click(); out.tacticOpen = vis('tactic-sheet');
          const tsc = document.querySelector('#tactic-sheet #ts-close'); if (tsc) tsc.click(); out.tacticClosed = !vis('tactic-sheet');
          document.getElementById('attend-strip').click(); out.attendOpen = vis('key-info');
          document.querySelector('#key-info #ki-close-btn').click(); out.attendClosed = !vis('key-info');
          document.getElementById('streak-badge').click(); out.streakOpen = vis('key-info');
          S.ui.closeKeyInfo();
          out.tutBefore = S.tutorialState().active; S.tutorialStart('menu'); out.tutOn = S.tutorialState().active; S.tutorialSkip(); out.tutOff = S.tutorialState().active;
          out.tutorialBanner = !!document.getElementById('tutorial-banner');
          return out; }""")
        check('L3 로비 시트 5종 — 전술 열림 %s/닫힘 %s · 출석 열림 %s/닫힘 %s · 연승 열림 %s · 튜토리얼 배너 %s · 시작 %s→스킵 %s' % (
            sheets['tacticOpen'], sheets['tacticClosed'], sheets['attendOpen'], sheets['attendClosed'], sheets['streakOpen'],
            sheets['tutorialBanner'], sheets['tutOn'], sheets['tutOff']),
              sheets['tacticOpen'] and sheets['tacticClosed'] and sheets['attendOpen'] and sheets['attendClosed']
              and sheets['streakOpen'] and sheets['tutorialBanner'] and sheets['tutOn'] and not sheets['tutOff'], sheets)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); }")

        # 설정 + 관리자 SHA-256
        pg.click('#m-settings')
        pg.wait_for_timeout(200)
        st1 = pg.evaluate("() => ({ open: !document.getElementById('setup').classList.contains('hidden'), priv: !!document.querySelector('#setup a[href=\"./privacy.html\"]'), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], adminSec: !!document.getElementById('admin-sec') })")
        pg.evaluate("() => { const i = document.getElementById('admin-code'); if (i) { i.value = %s; i.dispatchEvent(new Event('input')); } }" % json.dumps(ADMIN_CODE))
        pg.click('#admin-login')
        pg.wait_for_timeout(450)
        adm = pg.evaluate("() => { const S = window.__SR; const st = S.admin.state(); const msg = (document.getElementById('admin-msg') || {}).textContent || ''; return { unlocked: st.unlocked, msg, coins: st.coins, sha: S.admin.state ? true : false }; }")
        pg.evaluate("() => { const b = document.querySelector('[data-admin=\"gold\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(150)
        adm2 = pg.evaluate("() => window.__SR.admin.state()")
        pg.click('#setup-close')
        pg.wait_for_timeout(120)
        st1['closed'] = pg.evaluate("() => document.getElementById('setup').classList.contains('hidden')")
        check('SET 설정·관리자(SHA-256) — 설정 열림 %s/닫힘 %s · privacy 링크 %s · 관리자 해제 %s ("%s") · 골드 지급 +%d · 넘침 %d/%d' % (
            st1['open'], st1['closed'], st1['priv'], adm['unlocked'], adm['msg'][:20], adm2['coins'] - adm['coins'], st1['doc'][0], st1['doc'][1]),
              st1['open'] and st1['closed'] and st1['priv'] and adm['unlocked'] and adm2['coins'] - adm['coins'] == 10000
              and st1['doc'][0] <= st1['doc'][1] and st1['adminSec'], {'st1': st1, 'adm': adm, 'adm2': adm2})

        # --- ⑦ 가방 4탭 ---
        pg.click('#bag-tab')
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; S.save.skins = { owned: S.skins.catalog().map(s => s.id) }; S.ui.showPane('bag'); }")
        try:
            pg.wait_for_function("() => { const sw = [...document.querySelectorAll('#bag-skins img.bs-thumb')]; return sw.length === 31 && sw.every(i => i.complete && i.naturalWidth > 0); }", timeout=12000)
        except Exception as ex:
            print('thumb wait', ex)
        bag = pg.evaluate(r"""() => { const S = window.__SR; const out = {};
          const sw = [...document.querySelectorAll('#bag-skins img.bs-thumb')];
          out.thumb = [sw.length, sw.filter(i => i.complete && i.naturalWidth > 0).length];
          out.tabs = [...document.querySelectorAll('[data-bagmain]')].map(b => b.dataset.bagmain);
          // 스킬 탭
          document.querySelector('[data-bagmain="skill"]').click();
          out.skill = { panel: !!document.querySelector('[data-bagpanel="skill"]'), cards: document.querySelectorAll('[data-bagpanel="skill"] .bsk-row').length };
          // 코트/의상 탭 — 5종 코트 스킨 전부 클릭
          document.querySelector('[data-bagmain="court"]').click();
          const courts = [...document.querySelectorAll('[data-bagpanel="court"] [data-court]')];
          out.courtN = courts.length; out.courtIds = courts.map(e => e.dataset.court);
          out.courtApply = [];
          for (const c of courts) {
            const id = c.dataset.court; document.querySelector('[data-bagmain="court"]').click();
            const el2 = document.querySelector('[data-bagpanel="court"] [data-court="' + id + '"]'); if (el2) el2.click();
            out.courtApply.push([id, S.courtSkin().skin]);
          }
          document.querySelector('[data-bagmain="court"]').click();
          const gEl = document.querySelector('[data-bagpanel="court"] [data-court="gym"]'); if (gEl) gEl.click();
          out.gymBack = S.courtSkin().skin;
          // 거트 탭 — 저장 / 삭제
          document.querySelector('[data-bagmain="gut"]').click();
          const nm = document.querySelector('#gut-name'), tn = document.querySelector('#gut-tension');
          if (nm) { nm.value = '테스트 라켓'; nm.dispatchEvent(new Event('input')); }
          if (tn) { tn.value = '26'; tn.dispatchEvent(new Event('input')); }
          const sv = document.querySelector('#gut-save'); if (sv) sv.click();
          out.gutSaved = localStorage.getItem('courtsmash.gut.v1');
          const del = document.querySelector('#gut-del'); if (del) del.click();
          out.gutAfterDel = localStorage.getItem('courtsmash.gut.v1');
          out.doc = [document.documentElement.scrollWidth, document.documentElement.clientWidth]; out.calls = S.info().calls;
          return out; }""")
        check('B1 가방 4탭 — 탭 %s · 라켓 31종 썸네일 %d/%d 로드 · 스킬 카드 %d · 코트 스킨 %d종 전부 클릭 반영 %s · 거트 저장 %s → 삭제 %s · 넘침 %d/%d' % (
            bag['tabs'], bag['thumb'][1], bag['thumb'][0], bag['skill']['cards'], bag['courtN'], bag['courtApply'],
            bool(bag['gutSaved']), bag['gutAfterDel'], bag['doc'][0], bag['doc'][1]),
              bag['tabs'] == ['racket', 'skill', 'court', 'gut'] and bag['thumb'] == [31, 31] and bag['skill']['cards'] >= 4
              and bag['courtN'] == 5 and all(a[0] == a[1] for a in bag['courtApply']) and bag['gymBack'] == 'gym'
              and bag['gutSaved'] and ('26' in bag['gutSaved']) and bag['gutAfterDel'] is None
              and bag['doc'][0] <= bag['doc'][1], bag)
        shot(pg, os.path.join(SCR, 'v12882-bag-390.png'))

        # --- ⑧ 라켓 랩 9탭 + 3D 보기 ---
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openShop('preset'); }")
        pg.wait_for_timeout(500)
        try:
            pg.wait_for_function("() => { const ims = [...document.querySelectorAll('#shop .preset-btn img.preset-thumb')]; return ims.length === 3 && ims.every(i => i.complete && i.naturalWidth > 0); }", timeout=10000)
        except Exception as ex:
            print('preset wait', ex)
        shop = pg.evaluate(r"""() => { const S = window.__SR; const ov = document.getElementById('shop'); const out = {};
          const tabs = [...ov.querySelectorAll('.shop-tab')]; out.tabs = tabs.map(b => b.dataset.tab); out.labels = tabs.map(b => b.textContent);
          const ims = [...ov.querySelectorAll('.preset-btn img.preset-thumb')];
          out.preset = [ims.length, ims.filter(i => i.complete && i.naturalWidth > 0).length, ims.map(i => (i.getAttribute('src') || '').split('/').pop().split('?')[0])];
          out.perTab = {};
          for (const b of tabs) {
            b.click(); const body = ov.querySelector('.shop-body');
            out.perTab[b.dataset.tab] = { active: b.classList.contains('active'), kids: body ? body.children.length : 0, txt: body ? (body.textContent || '').replace(/\s+/g, ' ').trim().length : 0 };
          }
          tabs[0].click();
          out.doc = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          out.has3d = !!document.getElementById('shop-3d');
          return out; }""")
        check('B2 라켓 랩 9탭 — %s · 프리셋 3D WebP %d/%d %s · 탭별 내용 %s · 3D 보기 버튼 %s · 넘침 %d/%d' % (
            shop['tabs'], shop['preset'][1], shop['preset'][0], shop['preset'][2],
            {k: v['kids'] for k, v in shop['perTab'].items()}, shop['has3d'], shop['doc'][0], shop['doc'][1]),
              shop['tabs'] == ['preset', 'evolve', 'body', 'frame', 'string', 'grip', 'stencil', 'charm', 'effect']
              and shop['preset'] == [3, 3, ['presetBasic.webp', 'presetNeon.webp', 'presetChampion.webp']]
              and all(v['kids'] > 0 for v in shop['perTab'].values()) and shop['has3d'] and shop['doc'][0] <= shop['doc'][1], shop)
        pg.evaluate("() => document.getElementById('shop-3d').click()")
        pg.wait_for_timeout(900)
        vw0 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, engine: s.engine, meshes: s.meshes, calls: s.calls, name: s.name }; }")
        pg.evaluate("() => document.getElementById('rv-shuttle').click()")
        pg.wait_for_timeout(120)
        vw1 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { smashCount: s.smashCount, smashOn: s.smashOn, soundPlay: s.soundPlay, open: s.open }; }")
        pg.evaluate("() => document.getElementById('rv-slam').click()")
        pg.wait_for_timeout(120)
        vw2 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { smashCount: s.smashCount, motionCount: s.motionCount }; }")
        shot(pg, os.path.join(SCR, 'v12882-viewer-390.png'))
        pg.evaluate("() => document.getElementById('rv-close').click()")
        pg.wait_for_timeout(250)
        vw3 = pg.evaluate("() => ({ open: window.__SR.viewerState().open, appViewerOn: document.getElementById('app').classList.contains('viewer-on') })")
        check('B3 3D 보기(원본 엔진) — 열기 %s(%s · 메시 %d · 콜 %d) · 스매시 타격 카운트 %d→%d(사운드 %d) · 바닥 강타 후 %d · 닫기 %s' % (
            vw0['open'], vw0['engine'], vw0['meshes'], vw0['calls'], vw1['smashCount'], vw2['smashCount'], vw1['soundPlay'], vw2['smashCount'], not vw3['open']),
              vw0['open'] and vw0['engine'] == 'racket3d-shuttlix-1.230.0' and vw0['meshes'] > 40 and vw0['calls'] <= 350
              and vw1['smashCount'] >= 1 and vw2['smashCount'] >= 2 and not vw3['open'], {'vw0': vw0, 'vw1': vw1, 'vw2': vw2, 'vw3': vw3})
        pg.evaluate("() => window.__SR.ui.closeShop()")
        pg.wait_for_timeout(150)

        # --- ⑨ 상자 6종 개봉(5단계) + 즉시 개봉 + 슬롯 1칸 타이머 ---
        chests = []
        for ctype in ['wood', 'rare', 'epic', 'master', 'pro', 'legend']:
            r = pg.evaluate("""(type) => { const S = window.__SR;
              try { S.ui.closeChestReward(true); } catch (e) {}
              S.save.chests.slots = [{ type, state: 'ready', endsAt: 0 }, null, null, null]; S.save.chests.unlocking = -1;
              const c0 = S.save.coins || 0;
              S.ui.onChestTap(0);
              const st0 = S.ui.chestState();
              // 1단계: 탭해서 찌그러뜨리기 → 파쇄 → 3단계 카드
              let guard = 0, st = st0;
              while (st.stage === 1 && guard < 10 && st.open) { S.ui.chestTap(); st = S.ui.chestState(); guard++; }
              return { open: st0.open, stage0: st0.stage, taps: st0.taps, afterTapStage: st.stage, squashN: S.ui.chestState().squashN,
                grade: st0.grade, cardsTotal: st0.cardsTotal, card0: st0.cardIdx, goldFrom: st0.goldFrom, goldTo: st0.goldTo,
                sound0: st0.sound, coins0: c0 }; }""", ctype)
            # 2단계 → 3단계 전환(타이머) 대기 후 카드 탭 → 골드 카운트업 → 요약
            pg.wait_for_timeout(1100)
            mid = pg.evaluate("() => { const S = window.__SR; let st = S.ui.chestState(); let g = 0; while (st.open && st.cardIdx < st.cardsTotal && g < 8) { S.ui.chestTap(); st = S.ui.chestState(); g++; } return { stage: st.stage, cardIdx: st.cardIdx, cardsTotal: st.cardsTotal, summary: st.summaryShown, summaryItems: st.summaryItems }; }")
            pg.wait_for_timeout(1700)
            fin = pg.evaluate("""() => { const S = window.__SR; const st = S.ui.chestState();
              return { stage: st.stage, goldFrom: st.goldFrom, goldShown: st.goldShown, goldTo: st.goldTo, goldText: st.goldText, flyDone: st.flyDone, flyN: st.flyN,
                summaryShown: st.summaryShown, summaryVisible: st.summaryVisible, summaryItems: st.summaryItems, summaryText: st.summaryText,
                sound: st.sound, beam: st.beamShown, rainbow: st.rainbow, coins: S.save.coins, opened: S.save.chests.opened || 0 }; }""")
            # 닫기 → 잔상 0
            pg.wait_for_timeout(200)
            cl = pg.evaluate("""() => { const S = window.__SR; try { S.ui.closeChestReward(true); } catch (e) {}
              return { ovHidden: document.getElementById('chestopen').classList.contains('hidden'),
                flyCoins: document.querySelectorAll('#co-fly .co-flycoin').length, flyHTML: (document.getElementById('co-fly') || {}).innerHTML || '',
                lootHTML: (document.getElementById('co-loot') || {}).innerHTML || '', cards: document.querySelectorAll('#chestopen .cr-card').length,
                summaryHidden: document.getElementById('co-summary').classList.contains('hidden'),
                poprays: document.querySelectorAll('#chestopen .co-poprays').length,
                parts: (document.getElementById('co-parts') || {}).textContent || '', partsCls: (document.getElementById('co-parts') || {}).className || '',
                beamCls: (document.getElementById('co-beam') || {}).className || '' }; }""")
            chests.append({'type': ctype, 'r': r, 'mid': mid, 'fin': fin, 'cl': cl})
        c_ok = True
        for c in chests:
            r, mid, fin, cl = c['r'], c['mid'], c['fin'], c['cl']
            good = (r['open'] is True and r['stage0'] == 1 and r['taps'] >= 1 and r['afterTapStage'] in (2, 3) and r['squashN'] >= r['taps']
                    and mid['stage'] == 3 and mid['cardIdx'] == mid['cardsTotal'] and mid['summary'] is True and mid['summaryItems'] >= 1
                    and fin['goldShown'] == fin['goldTo'] and fin['flyN'] >= 1 and fin['summaryVisible'] is True
                    and cl['ovHidden'] and cl['flyCoins'] == 0 and cl['flyHTML'] == '' and cl['lootHTML'] == ''
                    and cl['summaryHidden'] and cl['poprays'] == 0 and cl['parts'] == '' and 'show' not in cl['partsCls'] and 'show' not in (cl['beamCls'] or ''))
            if not good:
                c_ok = False
                print('  chest bad', c['type'], json.dumps({'r': r, 'mid': mid, 'fin': fin, 'cl': cl}, ensure_ascii=True)[:1400])
        check('C1 상자 6종 개봉 5단계 — %s · 전 등급 골드 카운트업(goldShown==goldTo) · 한 줄 요약 · 닫은 뒤(오버레이 숨김) 파편/잔상 0(flycoin·poprays·beam·parts·summary)' % (
            ' · '.join('%s(%s→%s, +%s🪙)' % (c['type'], c['r']['taps'], c['mid']['cardIdx'], c['fin']['goldTo'] - c['fin']['goldFrom']) for c in chests)),
              c_ok, [{'t': c['type'], 'fin': c['fin'].get('goldShown'), 'to': c['fin'].get('goldTo')} for c in chests])
        cap = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15);
          S.save.trophyRoad = { claimed: [] }; S.setTrophy(320);
          S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
          const r = S.ui.claimTrophyRoadTap('tr300'); return { ok: r.ok, direct: r.direct, chest: r.chest, slots: S.save.chests.slots.filter(Boolean).length,
            open: !document.getElementById('chestopen').classList.contains('hidden'), coins: r.reward ? r.reward.coins : 0 }; }""")
        pg.wait_for_timeout(250)
        shot(pg, os.path.join(SCR, 'v12882-chest-390.png'))
        pg.evaluate("() => { try { window.__SR.ui.closeChestReward(true); } catch (e) {} }")
        # 슬롯 해금 1칸 제한
        lock = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1); try { S.ui.closeChestReward(true); } catch (e) {}
          S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, { type: 'rare', state: 'locked', endsAt: 0 }, null, null]; S.save.chests.unlocking = -1;
          const r1 = S.chests.unlock(0);
          S.ui.askChestKey(1);
          const cc = document.getElementById('chest-confirm');
          const tbtn = cc ? cc.querySelector('#cc-timer') : null;
          const out = { r1: r1.ok, open: !!(cc && !cc.classList.contains('hidden')), timerDisabled: !!(tbtn && tbtn.disabled), timerTxt: tbtn ? tbtn.textContent : '',
            hint: (cc && cc.querySelector('#cc-hint')) ? cc.querySelector('#cc-hint').textContent : '', unlocking: S.save.chests.unlocking };
          if (cc) cc.classList.add('hidden');
          S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
          return out; }""")
        check('C2 트로피 보상 상자 즉시 개봉(ok %s · 직접 %s · %s상자 · 슬롯 %d칸) · 슬롯 타이머 1칸 제한 — 0번 시작 %s · 1번 확인 모달 열림 %s · 해금 버튼 비활성 %s("%s") · 안내 "%s"' % (
            cap['ok'], cap['direct'], cap['chest'], cap['slots'], lock['r1'], lock['open'], lock['timerDisabled'], lock['timerTxt'][:14], lock['hint'][:30]),
              cap['ok'] and cap['direct'] is True and cap['chest'] == 'wood' and cap['slots'] == 0 and cap['open']
              and lock['r1'] is True and lock['open'] and lock['timerDisabled'] and '이미 다른 상자 해금 중' in lock['timerTxt']
              and '이미 다른 상자가 열리는 중' in lock['hint'], {'cap': cap, 'lock': lock})

        # --- ⑩ 인게임: 3p/1p · 5구질 · 점프 스매시 · 스킬 · 짝/홀 서브·리시브 박스 · 물 마시기/도발 · 세리머니/결과/연승 ---
        shots = pg.evaluate(r"""(shots) => {
          const S = window.__SR, G = S.G; S.toMenu(); S.step(0.08); S.start({view:'3p'}); S.step(0.5); S.ui.hint('');
          const out = {}; const rnd = Math.random; Math.random = () => 0.5;
          try {
            for (const [name, setup, dir, pow] of shots) {
              S.setupRally(setup);
              const before = G.matchStats.hits || 0;
              S.gesture(dir, pow, {});
              for (let i = 0; i < 160 && !((G.matchStats.hits || 0) > before); i++) S.tick(1/240);
              out[name] = { hit: (G.matchStats.hits || 0) - before, type: S.lastShot().type, label: S.lastShot().label };
            }
          } finally { Math.random = rnd; }
          return out; }""", [
            ['clear', {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'up', 0.92],
            ['drop', {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'up', 0.30],
            ['smash', {'x': 0.10, 'y': 2.8, 'z': -5.0, 'vx': 0, 'vy': -0.4, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'down', 0.92],
            ['drive', {'x': 0.10, 'y': 1.9, 'z': -3.0, 'vx': 0, 'vy': -0.2, 'vz': 0.5, 'px': 0.10, 'pz': -2.6, 'from': 'ai'}, 'flat', 0.62],
            ['hairpin', {'x': 0.10, 'y': 1.35, 'z': -1.05, 'vx': 0, 'vy': -0.3, 'vz': 0.25, 'px': 0.10, 'pz': -1.25, 'from': 'ai'}, 'up', 0.2],
          ])
        check('G1 인게임 5구질(실제 스와이프 판정) — 클리어 %s · 드롭 %s · 스매시 %s · 드라이브 %s · 헤어핀 %s (%s)' % (
            shots['clear']['type'], shots['drop']['type'], shots['smash']['type'], shots['drive']['type'], shots['hairpin']['type'],
            '·'.join('%s:%s' % (k, v['hit']) for k, v in shots.items())),
              all(v['hit'] == 1 for v in shots.values()) and shots['clear']['type'] == 'clear' and shots['drop']['type'] == 'drop'
              and shots['smash']['type'] == 'smash' and shots['drive']['type'] == 'drive' and shots['hairpin']['type'] == 'hairpin', shots)

        jsk = pg.evaluate(r"""() => {
          const S = window.__SR, G = S.G; const out = {};
          S.toMenu(); S.step(0.08); S.start({view:'3p'}); S.step(0.5); S.ui.hint('');
          const rnd = Math.random; Math.random = () => 0.5;
          // 점프 스매시
          S.setupRally({ x: 0.10, y: 3.3, z: -5.0, vx: 0, vy: -0.5, vz: 0.8, px: 0.10, pz: -4.2, from: 'ai' });
          S.jump(); for (let i = 0; i < 8; i++) S.tick(1/120);
          const b0 = G.matchStats.hits || 0; S.gesture('down', 0.92, {});
          for (let i = 0; i < 200 && !((G.matchStats.hits || 0) > b0); i++) S.tick(1/240);
          Math.random = rnd;
          out.jump = { hit: (G.matchStats.hits || 0) - b0, type: S.lastShot().type, jumpSmash: S.jumpSmash() };
          // 스킬 발동 (기본 장착 gale_step)
          S.setupRally({ x: 0.10, y: 2.6, z: -5.0, vx: 0, vy: -0.6, vz: 0.6, px: 0.10, pz: -4.2, from: 'ai' });
          out.sk0 = S.skillState(); out.tap = S.skillTap();
          for (let i = 0; i < 45; i++) S.tick(1/60);
          out.sk1 = S.skillState();
          // 1인칭 + 실전형 체력
          S.toMenu(); S.step(0.08); S.save.settings.view = '1p'; S.start({view:'1p'}); S.step(0.45); S.ui.hint(''); S.tick(1/60);
          out.oneP = { view: S.state().view, phase: G.phase, hud: getComputedStyle(document.getElementById('hud')).display !== 'none' };
          return out; }""")
        sk1 = jsk['sk1']
        check('G2 점프 스매시 · 스킬 발동 · 1인칭 — 점프 스매시 %s(%s, 누적 %d) · 스킬 "%s" 시전 %s→발동 %s(남은 %.1fs) · %s · HUD %s' % (
            jsk['jump']['type'], '적중', jsk['jump']['jumpSmash'], jsk['sk0']['equipped'], jsk['tap'], (sk1.get('active') or {}).get('id'), (sk1.get('active') or {}).get('t', 0),
            jsk['oneP']['view'], jsk['oneP']['hud']),
              jsk['jump']['hit'] == 1 and jsk['jump']['type'] == 'jumpSmash' and jsk['jump']['jumpSmash'] >= 1
              and jsk['tap'] is True and sk1.get('active') and sk1['active'].get('id') == sk1.get('equipped') and sk1.get('cast') is None
              and jsk['oneP']['phase'] in ('serve', 'rally') and jsk['oneP']['hud'], jsk)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.08); S.save.settings.view = '3p'; }")

        # 짝/홀 서브·리시브 박스 (V1~V3 from v12880)
        vres = []
        for pts in [[0, 0], [1, 0], [0, 1]]:
            pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.35); }")
            rr = pg.evaluate("""(pts) => { const S = window.__SR, G = S.G; S.score(pts[0], pts[1]); S.testServe('ai');
              for (let i = 0; i < 4; i++) S.tick(1/60); const ri = S.rulesInfo();
              return { boxAi: ri.serveBoxAi.xSign, tsign: ri.serveTargetSign, oppX: +S.opp().x.toFixed(2), pX: +S.P.x.toFixed(2), pZ: +S.P.z.toFixed(2), shZ: +G.sh.z.toFixed(2) }; }""", pts)
            ai_sign = 1 if pts[1] % 2 == 0 else -1
            okp = abs(rr['oppX'] - ai_sign * 1.05) <= 0.05 and rr['boxAi'] == -ai_sign and abs(rr['pX'] - (-ai_sign) * 1.15) <= 0.05
            vres.append([pts, rr, okp])
        check('G3 짝/홀 서브·리시브 박스(AI 서브) — %s' % [(v[0], v[1]['oppX'], v[1]['boxAi'], v[1]['pX'], v[2]) for v in vres], all(v[2] for v in vres), vres)
        vme = []
        for pts in [[0, 0], [1, 0], [0, 1], [2, 0]]:
            pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3); }")
            rr = pg.evaluate("""(pts) => { const S = window.__SR; S.score(pts[0], pts[1]); S.testServe('me'); for (let i=0;i<3;i++) S.tick(1/60);
              const ri = S.rulesInfo(); return { sign: ri.serveCourtSign, tsign: ri.serveTargetSign, box: ri.serveBox.xSign, pX: +S.P.x.toFixed(2) }; }""", pts)
            my_sign = 1 if pts[0] % 2 == 1 else -1
            vme.append([pts, rr['sign'], rr['tsign'], rr['box'], rr['pX'], rr['sign'] == my_sign and rr['tsign'] == -my_sign and rr['box'] == -my_sign and abs(rr['pX'] - my_sign * 1.05) <= 0.05])
        check('G4 짝/홀 서브 박스(내 서브) — %s' % [(v[0], v[5]) for v in vme], all(v[5] for v in vme), vme)

        # 물 마시기 + AI 도발 말풍선 (1p)
        w1 = pg.evaluate(r"""() => { const S = window.__SR, G = S.G; S.toMenu(); S.step(0.1); S.setTrophy(120); S.start({view:'1p'}); S.step(0.4); S.ui.hint('');
          S.score(5, 3); S.award('me', 'IN');
          let found = -1; for (let i = 0; i < 140; i++) { S.tick(1/60); const iv = S.interval(); if (iv.rest || G.phase === 'setbreak') { found = i; break; } }
          const taunt = S.aiTaunt('smirk_sip'); for (let i = 0; i < 42; i++) S.tick(1/60);
          return { found, taunt }; }""")
        pg.wait_for_timeout(250)
        w2 = pg.evaluate(r"""() => { const S = window.__SR, G = S.G; const ath = S.body(); ath.root.updateMatrixWorld(true);
          const V = ath.root.position.constructor; const hp = new V(); ath.armR.hand.getWorldPosition(hp); const hd = new V(); ath.head.getWorldPosition(hd);
          const b = document.getElementById('emote-bubble-ai'); const br = b.getBoundingClientRect(); const iv = S.interval();
          return { phase: G.phase, rest: iv.rest, restView: iv.restView, handMouth: +hp.distanceTo(hd).toFixed(2), bottleVis: ath.bottleProp.visible,
            bottleRotX: +ath.bottleProp.rotation.x.toFixed(2), headRotX: +ath.head.rotation.x.toFixed(2),
            bubble: { cls: b.className, txt: b.textContent, rect: [Math.round(br.x), Math.round(br.y), Math.round(br.width), Math.round(br.height)] } }; }""")
        bub = w2.get('bubble') or {}
        check('G5 물 마시기 인터벌(물병 모션) + AI 도발 말풍선 — 진입 f%d · rest %s · 병 표시 %s(기울기 %.2f) · 손-머리 %.2f · 말풍선 "%s" %s' % (
            w1['found'], (w2.get('rest') or {}).get('kind'), w2.get('bottleVis'), w2.get('bottleRotX', 0), w2.get('handMouth', 9),
            (bub.get('txt') or '')[:18], bub.get('rect')),
              w1['found'] >= 0 and (w2.get('rest') or {}).get('kind') == 'drink' and w2.get('bottleVis') is True
              and w2.get('bottleRotX', 0) <= -0.7 and w1['taunt'] is not False and 'show' in (bub.get('cls') or ''), {'w1': w1, 'w2': w2})
        pg.evaluate("() => { try { window.__SR.G.rest = null; } catch (e) {} window.__SR.toMenu(); window.__SR.step(0.12); }")
        pg.wait_for_timeout(120)

        # 승리 세리머니(라켓 던지기) + 결과 화면 + 연승 트로피 보너스
        win = pg.evaluate(r"""() => { const S = window.__SR; S.toMenu(); S.step(0.12);
          S.save.trophyRoad = { claimed: [] }; S.setUnlockedLeague(1); S.setTrophy(120); S.setStreak(2);
          try { S.ui.closeChestReward(true); } catch (e) {}
          S.celebs.grant('racket_toss'); S.celebs.equip('racket_toss');
          S.save.emotes = { owned: ['fist'], equipped: 'fist' };
          S.start({view:'3p'}); S.step(0.5); S.ui.hint('');
          const t0 = S.trophy().trophy;
          S.score(10, 3); S.award('me', 'IN');
          for (let i = 0; i < 64; i++) S.tick(1/60);     /* 득점 0.9초 뒤 endMatch → 세리머니 시작 */
          const v0 = S.celebs.state();
          for (let i = 0; i < 150; i++) S.tick(1/60);    /* 세리머니 2.2초 재생 뒤 결과 화면 */
          const v1 = S.celebs.state();
          const badge = document.querySelector('#res-streak .st-tr');
          return { equip: S.celebs.equipped(), v0: { active: v0.active, id: v0.id, ui: v0.ui, toss: v0.toss && v0.toss.active, sub: v0.sub },
            v1: { active: v1.active, resultVisible: v1.resultVisible, ui: v1.ui }, streak: S.save.profile.streak, delta: S.trophy().trophy - t0,
            badge: badge ? badge.textContent : null, result: !document.getElementById('result').classList.contains('hidden') }; }""")
        pg.wait_for_timeout(200)
        shot(pg, os.path.join(SCR, 'v12882-result-390.png'))
        g6_ok = (win['equip'] == 'racket_toss' and win['v0']['active'] and win['v0']['id'] == 'racket_toss' and win['v0']['ui'] and win['v0']['toss']
                 and win['result'] and win['streak'] == 3 and win['badge'] == '🔥 3연승 보너스 🏆 +2' and win['delta'] >= 1)
        check('G6 승리 세리머니 "라켓 던지기" → 결과 화면 — 장착 %s · 세리머니 %s(활성 %s · 던지기 %s · UI %s) · 결과 %s · 3연승 트로피 +%d · 배지 "%s"' % (
            win['equip'], win['v0']['id'], win['v0']['active'], win['v0']['toss'], win['v0']['ui'], win['result'], win['delta'], win['badge']),
              g6_ok, win)

        # 콘솔 오류 0 (메인 390) + 320 스윕
        check('M1 메인 390 전 여정 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:5])
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('play'); }")
        pg.set_viewport_size({'width': 320, 'height': 568})
        pg.wait_for_timeout(350)
        s320 = pg.evaluate(r"""() => { const S = window.__SR; const out = {}; const D = () => [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          S.toMenu(); S.step(0.12); out.lobby = D();
          S.ui.openSetup(); out.setup = D(); S.ui.closeSetup();
          S.ui.showPane('bag'); out.bag = D();
          S.ui.showPane('play'); S.ui.openShop('preset'); out.shop = D(); S.ui.closeShop();
          S.ui.openNickModal(); out.nick = D(); S.ui.closeNickModal();
          S.ui.showPane('play'); S.step(0.08); S.start({view:'3p'}); S.step(0.45); S.ui.hint(''); out.ingame = D(); out.calls = S.info().calls;
          S.toMenu(); S.step(0.1);
          out.chestSlots = document.querySelectorAll('#chest-row .chest-slot').length;
          return out; }""")
        ok320 = all(s320[k][0] <= s320[k][1] for k in ['lobby', 'setup', 'bag', 'shop', 'nick', 'ingame']) and s320['calls'] <= 350
        check('M2 320×568 전 화면 넘침 0 — 로비 %s · 설정 %s · 가방 %s · 라켓 랩 %s · 닉 모달 %s · 인게임 %s · 콜 %d' % (
            s320['lobby'], s320['setup'], s320['bag'], s320['shop'], s320['nick'], s320['ingame'], s320['calls']), ok320, s320)

        # 저장 유지용 상태 스냅샷 — 현재 닉 '배드민턴고수' · 이력 [승우짱, 배드민턴고수]
        pg.set_viewport_size({'width': 390, 'height': 844})
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.ui.showPane('play'); }")
        pg.wait_for_timeout(150)
        state = ctx.storage_state()
        ctx.close()

        # ---------- 2) 새 컨텍스트: 닉 영속 + 이력 차단 + 실제 키보드 10자 ---
        ctx2 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR', storage_state=state)
        ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('R console: ' + m.text) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('R pageerror: ' + str(e)))
        pg2.goto(BASE, wait_until='load', timeout=60000)
        pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg2.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
        pg2.wait_for_timeout(600)
        persist = pg2.evaluate("() => ({ lobby: document.getElementById('lobby-name').textContent, nick: window.__SR.save.profile.nick, hist: JSON.parse(localStorage.getItem('courtsmash.nick.used.v1') || '{}') })")
        pg2.evaluate("() => document.getElementById('lobby-name').click()")
        pg2.wait_for_timeout(200)
        rr1 = pg2.evaluate("() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), val: document.getElementById('nick-input').value })")
        pg2.click('#nick-reset')
        pg2.wait_for_timeout(180)
        rr2 = pg2.evaluate("() => ({ lobby: document.getElementById('lobby-name').textContent, nick: window.__SR.save.profile.nick })")
        # 기본 이름 리셋 후 이전 닉 재입력 → 이력 차단
        pg2.evaluate("() => { window.__SR.ui.openNickModal(); const i = document.getElementById('nick-input'); i.value = '승우짱'; i.dispatchEvent(new Event('input')); }")
        pg2.click('#nick-save')
        pg2.wait_for_timeout(150)
        rr3 = pg2.evaluate("() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), err: document.getElementById('nick-err').textContent, nick: window.__SR.save.profile.nick })")
        # 실제 키보드 14자 → maxlength 10
        pg2.evaluate("() => { const i = document.getElementById('nick-input'); i.value = ''; i.dispatchEvent(new Event('input')); }")
        pg2.focus('#nick-input')
        pg2.keyboard.type('abcdEFGHIJKLMN', delay=10)
        typed = pg2.evaluate("() => ({ val: document.getElementById('nick-input').value, cnt: document.getElementById('nick-count').textContent })")
        pg2.click('#nick-close')
        pg2.wait_for_timeout(100)
        check('N7 새로고침 영속 — 로비 "%s" · 저장값 "%s" · 이력 내 닉 %s(시드 포함) · 모달 값 "%s" · 기본 이름 리셋 → "%s" · 이후 "승우짱" 재입력 차단 %s("%s") · 키보드 14자→"%s"(%s)' % (
            persist['lobby'], persist['nick'], persist['hist'].get('mine'), rr1['val'], rr2['lobby'], rr3['open'], rr3['err'], typed['val'], typed['cnt']),
              persist['lobby'] == '승우짱' and persist['nick'] == '승우짱' and '승우짱' in (persist['hist'].get('mine') or [])
              and rr1['open'] and rr1['val'] == '승우짱' and rr2['lobby'] == '시우' and rr2['nick'] == ''
              and rr3['open'] and '이 기기에서 이미 사용한 닉네임이에요' in rr3['err'] and rr3['nick'] == ''
              and typed['val'] == 'abcdEFGHIJ' and typed['cnt'] == '10/10',
              {'persist': persist, 'rr1': rr1, 'rr2': rr2, 'rr3': rr3, 'typed': typed})
        # 오프라인 SW 캐시(1:1 오프라인 안내 포함)
        off = pg2.evaluate("""async () => { const reg = 'serviceWorker' in navigator; let keys = []; try { if (navigator.serviceWorker && navigator.serviceWorker.ready) { const r = await Promise.race([navigator.serviceWorker.ready, new Promise(res => setTimeout(() => res(null), 2500))]); if (r) { keys = await caches.keys(); } } } catch (e) {}
          return { sw: reg, keys, ctrl: !!navigator.serviceWorker.controller }; }""")
        pg2.evaluate("() => window.__ONLINE.open()")
        pg2.wait_for_timeout(150)
        pg2.context.set_offline(True)
        pg2.evaluate("() => { window.__ONLINE.closeLobby(); window.__ONLINE.open(); }")
        pg2.wait_for_timeout(120)
        off2 = pg2.evaluate("() => ({ toast: (document.getElementById('toast') || {}).textContent || '', st: window.__ONLINE.state, tab: (document.querySelector('#online-duel-btn small') || {}).textContent || '' })")
        pg2.wait_for_timeout(100)
        pg2.context.set_offline(False)
        check('SET2 SW 캐시 · 오프라인 1:1 안내 — caches %s(버전 v%s 포함 %s) · 오프라인 1:1 열기 → 상태 %s · 토스트 "%s" · 탭 라벨 "%s"' % (
            off['keys'], VER, any(VER in k for k in off['keys']), off2['st'], off2['st'] and (off2['toast'] or '').replace('\n', ' ')[:40], off2['tab']),
              off['sw'] and any(VER in k for k in off['keys']) and off2['st'] == 'idle' and '오프라인' in (off2['toast'] or ''), {'off': off, 'off2': off2})
        check('R1 재부팅 컨텍스트 콘솔 오류 0', len(ERG(errs2)) == 0, ERG(errs2)[:4])
        ctx2.close()

        # ---------- 3) 하린 로비: 핑크 하트 💕 (톡! 순환) ----------
        ctxH, pgH, errsH = boot(br, 390, 844, tag='H', settle=500, wait_vrm=True,
                                init="try { localStorage.setItem('courtsmash.save.v1', JSON.stringify({ avatar: 'harin', playerGender: 'female', v: 2 })); } catch (e) {}")
        try:
            pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'harin'", timeout=45000)
        except Exception:
            pass
        pgH.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 12; k++) S.tick(1/60); S.G.lobbyTapSeq = 0; }")
        tac = None
        for i in range(4):
            r = pgH.evaluate("""() => { const S = window.__SR; const r = S.lobby.tap(); const b = document.getElementById('lobby-bubble');
              const hs = [...document.querySelectorAll('#lobby-hearts .lh')];
              return { ok: r.ok, id: r.id, hearts: r.hearts, cls: b.className, txt: b.textContent, n: hs.length, glyph: hs.map(e => e.textContent).join('') }; }""")
            if r.get('hearts'):
                pgH.evaluate("() => { const S = window.__SR; for (let k = 0; k < 20; k++) S.tick(1/60); }")
                pgH.wait_for_timeout(160)
                r['ops'] = pgH.evaluate("() => [...document.querySelectorAll('#lobby-hearts .lh')].map(e => e.style.opacity).join(',')")
                tac = r
                break
            pgH.evaluate("() => { const S = window.__SR; for (let k = 0; k < 95; k++) S.tick(1/60); }")
        check('H1 로비 하린 톡! + 핑크 하트 — id %s · 하트 %s · DOM %d개(%s) · 말풍선 "%s" · opacity %s' % (
            (tac or {}).get('id'), (tac or {}).get('hearts'), (tac or {}).get('n', 0), (tac or {}).get('glyph'), ((tac or {}).get('txt') or '')[:20], (tac or {}).get('ops')),
              bool(tac) and tac.get('hearts') is True and tac.get('n') == 6 and '💕' in (tac.get('glyph') or '') and 'heart' in (tac.get('cls') or ''), tac)
        check('H2 하린 컨텍스트 콘솔 오류 0', len(ERG(errsH)) == 0, ERG(errsH)[:4])
        ctxH.close()

    if PART in ('b', 'all'):
        # ---------- 4) 1:1 실제 WebSocket 2브라우저: 입장·중복 차단·닉 동기화·서브/랠리/득점·재대결·기권 ----------
        cA, A, eA = boot(br, 390, 844, tag='A', settle=400)
        cB, B, eB = boot(br, 390, 844, tag='B', settle=400)
        A.evaluate("() => { window.__SR.save.profile.nick = '승우짱'; window.__SR.save.trophy = 120; window.__ONLINE.open(); }")
        B.evaluate("() => { window.__SR.save.profile.nick = '승우짱'; window.__SR.save.trophy = 120; window.__ONLINE.open(); }")
        A.wait_for_timeout(200)
        A.click('#oc-create')
        try:
            A.wait_for_function("() => window.__ONLINE.state === 'waiting'", timeout=15000)
        except Exception:
            pass
        code = A.evaluate("() => window.__ONLINE.code")
        B.evaluate("(c) => { document.getElementById('oc-code').value = c; }", code)
        B.click('#oc-join')
        try:
            A.wait_for_function("() => !!window.__ONLINE.peer", timeout=15000)
            B.wait_for_function("() => !!window.__ONLINE.peer", timeout=15000)
        except Exception as ex:
            print('peer wait', ex)
        A.wait_for_timeout(500)   # hello 교환 대기
        RST = """() => { const O = window.__ONLINE; return { st: O.state, role: O.role, peer: O.peer && O.peer.nick, dup: O._dupNick, dupPeer: O._roomDupNick(),
          tip: document.getElementById('room-tip').textContent, readyDis: document.getElementById('room-ready').disabled,
          peerName: document.getElementById('rv-peer-name').textContent, err: document.getElementById('oc-err').textContent }; }"""
        a0, b0 = A.evaluate(RST), B.evaluate(RST)
        check('O1 1:1 방 입장 + 닉 중복 실시간 차단 — 방 코드 %s · A(방장) %s · B(게스트) %s · 양쪽 상대 "승우짱"이 내 닉과 같음 → dup %s/%s · 준비 버튼 비활성 %s/%s · 안내 "%s"' % (
            code, a0['st'], b0['st'], a0['dup'], b0['dup'], a0['readyDis'], b0['readyDis'], (a0['tip'] or '')[:34]),
              len(code or '') == 5 and a0['role'] == 'host' and b0['role'] == 'guest' and a0['st'] == 'waiting' and b0['st'] == 'waiting'
              and a0['peer'] == '승우짱' and b0['peer'] == '승우짱' and a0['dup'] == '승우짱' and b0['dup'] == '승우짱'
              and a0['readyDis'] and b0['readyDis'] and '닉네임이 같아요' in (a0['tip'] or '') and '닉네임이 같아요' in (b0['tip'] or ''),
              {'a0': a0, 'b0': b0, 'code': code})
        # 중복 상태에서 준비 시도 → 막힘
        A.evaluate("() => window.__ONLINE._toggleReady()")
        A.wait_for_timeout(200)
        a1 = A.evaluate("() => ({ readyMe: window.__ONLINE.ready.me, st: window.__ONLINE.state })")
        # B 닉 변경(프로필 저장 경로와 동일: setNick → rememberNick → applyNickChange) → 양쪽 실시간 해제
        B.evaluate("() => { const ui = window.__SR.ui; ui.game.setNick('배드민턴고수'); ui.rememberNick('배드민턴고수'); ui.applyNickChange('배드민턴고수', '배드민턴고수'); }")
        A.wait_for_timeout(1000)
        a2, b2 = A.evaluate(RST), B.evaluate(RST)
        check('O2 중복 상태 준비 차단 + 닉 변경 실시간 해제 — 중복 중 준비 %s(상태 %s) · B "배드민턴고수" 변경 후 A가 본 상대 "%s" · dup %s/%s · 준비 버튼 활성 %s/%s' % (
            a1['readyMe'], a1['st'], a2['peer'], a2['dup'], b2['dup'], not a2['readyDis'], not b2['readyDis']),
              a1['readyMe'] is False and a1['st'] == 'waiting' and a2['peer'] == '배드민턴고수' and a2['dup'] == '' and b2['dup'] == ''
              and (not a2['readyDis']) and (not b2['readyDis']), {'a1': a1, 'a2': a2, 'b2': b2})
        # 준비 → 카운트다운(온라인 tick 직접 구동) → 대전 시작
        A.click('#room-ready')
        B.wait_for_timeout(300)
        B.click('#room-ready')
        for _ in range(40):
            A.evaluate("() => { for (let i = 0; i < 4; i++) window.__ONLINE.tick(0.12, null); }")
            B.evaluate("() => { for (let i = 0; i < 4; i++) window.__ONLINE.tick(0.12, null); }")
            A.wait_for_timeout(120)
            if A.evaluate("() => window.__ONLINE.state") == 'playing' and B.evaluate("() => window.__ONLINE.state") == 'playing':
                break
        A.wait_for_timeout(500)
        ING = "() => ({ st: window.__ONLINE.state, ph: window.__SR.G.phase, my: document.getElementById('vs-my-name').textContent, ai: document.getElementById('ai-name').textContent, pts: window.__SR.G.match ? [window.__SR.G.match.points.me, window.__SR.G.match.points.ai] : null })"
        ia, ib = A.evaluate(ING), B.evaluate(ING)
        A.evaluate("() => { for (let i=0;i<4;i++) window.__SR.tick(1/60); window.__SR.ui.updateHud(window.__SR.G.match); window.__SR.ui.fitVsNick(true); window.__SR.render(); }")
        B.evaluate("() => { for (let i=0;i<4;i++) window.__SR.tick(1/60); window.__SR.ui.updateHud(window.__SR.G.match); window.__SR.ui.fitVsNick(true); window.__SR.render(); }")
        A.wait_for_timeout(100)
        va = A.evaluate(VS_JS)
        shot(A, final_path('v12882-vs-nick-fixed-online-390.png'))
        shot(B, os.path.join(SCR, 'v12882-online-guest-390.png'))
        check('O3 닉네임 동기화 + VS 점수판(온라인 390) — A(방장) 내 "%s"/상대 "%s" · B(게스트) 내 "%s"/상대 "%s" · 양쪽 잘림 %s/%s (A) %s/%s (B)' % (
            ia['my'], ia['ai'], ib['my'], ib['ai'], va['my']['clipped'], va['ai']['clipped'], ib['st'], ib['ph']),
              ia['st'] == 'playing' and ib['st'] == 'playing' and ia['my'] == '승우짱' and ia['ai'] == '배드민턴고수'
              and ib['my'] == '배드민턴고수' and ib['ai'] == '승우짱'
              and vs_ok(va, 390, '승우짱', '배드민턴고수') and not va['my']['clipped'] and not va['ai']['clipped'], {'ia': ia, 'ib': ib, 'va': {'my': va['my'], 'ai': va['ai']}})

        # 실제 랠리 1점: 양쪽 봇이 서브·리시브·랠리 → 두 타 뒤 한 번 놓쳐 득점 (host 권위)
        BOT = r"""(n) => { const S = window.__SR, G = S.G;
          if (!window.__T) window.__T = 0;
          for (let k = 0; k < n; k++) {
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) { window.__T += 1; if (window.__T > 10) { window.__T = 0; S.serve('long'); } }
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(Math.max(-2.9, Math.min(2.9, gd.x)), Math.max(-6.2, Math.min(-1.15, gd.z - 0.55)));
              const sh = G.sh; const rr = S.reach();
              if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !S.body().swingState && sh.y > 0.26) {
                if ((G.rallyShots || 0) >= 2) window.__MISS = true;
                if (!window.__MISS) S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
              }
            }
            if (G.phase !== 'rally') window.__MISS = false;
            S.tick(1 / 60);
            if (G.match && (G.match.points.me + G.match.points.ai) > 0) break;
            if (G.match && G.match.ended) break;
          }
          return { ph: G.phase, me: G.match ? G.match.points.me : 0, ai: G.match ? G.match.points.ai : 0, hits: G.matchStats ? (G.matchStats.hits || 0) : 0, rally: G.rallyShots || 0 };
        }"""
        rally = None
        for i in range(110):
            A.evaluate("() => { for (let k = 0; k < 2; k++) window.__ONLINE.tick(1/60, null); }")
            B.evaluate("() => { for (let k = 0; k < 2; k++) window.__ONLINE.tick(1/60, null); }")
            ra = A.evaluate(BOT, 4)
            rb = B.evaluate(BOT, 4)
            A.wait_for_timeout(15)
            if (ra['me'] + ra['ai']) > 0 or ra['ph'] == 'over':
                rally = {'a': ra, 'b': rb}
                break
        A.wait_for_timeout(300)
        if not rally:
            rally = {'a': A.evaluate(BOT, 1), 'b': B.evaluate(BOT, 1)}
        pts_a = A.evaluate("() => [window.__SR.G.match.points.me, window.__SR.G.match.points.ai]")
        pts_b = B.evaluate("() => [window.__SR.G.match.points.me, window.__SR.G.match.points.ai]")
        check('O4 실제 서브·리시브·랠리 → 득점 동기화 — A 점수 %s · B 점수 %s(좌우 반전) · 랠리타구 A %s / B %s' % (
            pts_a, pts_b, (rally['a'].get('hits')), (rally['b'].get('hits'))),
              sum(pts_a) >= 1 and pts_a[0] == pts_b[1] and pts_a[1] == pts_b[0] and (rally['a'].get('hits', 0) + rally['b'].get('hits', 0)) >= 1,
              {'pts_a': pts_a, 'pts_b': pts_b, 'rally': rally})

        # 경기 종료(방장 권위 득점 11점) → 양쪽 결과 화면 → 재대결
        #  (경기 종료 순간 Match.addPoint 가 세트 요약을 lastSetSummary 에 남기고 현재 점수를 0:0 으로 되돌립니다)
        for i in range(16):
            if A.evaluate("() => window.__SR.G.match.ended"):
                break
            A.evaluate("() => { const S = window.__SR; S.G.phase = 'rally'; S.award('me', 'IN'); for (let k = 0; k < 100; k++) S.tick(1/60); }")
            B.evaluate("() => { for (let k = 0; k < 100; k++) window.__SR.tick(1/60); }")
            A.wait_for_timeout(140)
        A.evaluate("() => { for (let k = 0; k < 120; k++) window.__SR.tick(1/60); }")
        B.evaluate("() => { for (let k = 0; k < 120; k++) window.__SR.tick(1/60); }")
        A.wait_for_timeout(500)
        B.wait_for_timeout(200)
        FIN = "() => ({ ended: window.__SR.G.match.ended, winner: window.__SR.G.match.winner, summary: window.__SR.G.match.lastSetSummary, sets: window.__SR.G.match.sets, res: !document.getElementById('result').classList.contains('hidden'), st: window.__ONLINE.state })"
        finA = A.evaluate(FIN)
        finB = B.evaluate(FIN)
        sa = finA.get('summary') or {}
        sb = finB.get('summary') or {}
        check('O5 경기 종료·결과 동기화 — A 승자 %s 세트 %s:%s 결과 %s(상태 %s) · B 승자 %s 세트 %s:%s 결과 %s(상태 %s)' % (
            finA['winner'], sa.get('me'), sa.get('ai'), finA['res'], finA['st'], finB['winner'], sb.get('me'), sb.get('ai'), finB['res'], finB['st']),
              finA['ended'] and finB['ended'] and finA['winner'] == 'me' and finB['winner'] == 'ai' and finA['res'] and finB['res']
              and sa.get('me') == 11 and (finA.get('sets') or {}).get('me') == 1 and (finB.get('sets') or {}).get('ai') == 1
              and (sb.get('me') is None or (sa.get('me') == sb.get('ai') and sa.get('ai') == sb.get('me'))), {'finA': finA, 'finB': finB})
        shot(B, os.path.join(SCR, 'v12882-online-result-guest-390.png'))
        # 재대결: 양쪽 #rematch-btn 클릭 → 다음 판 시작
        rnd0 = A.evaluate("() => window.__ONLINE._round")
        B.evaluate("() => { const b = document.getElementById('rematch-btn'); if (b) b.click(); }")
        B.wait_for_timeout(250)
        A.evaluate("() => { const b = document.getElementById('rematch-btn'); if (b) b.click(); }")
        for _ in range(40):
            A.evaluate("() => { for (let i = 0; i < 4; i++) window.__ONLINE.tick(0.12, null); }")
            B.evaluate("() => { for (let i = 0; i < 4; i++) window.__ONLINE.tick(0.12, null); }")
            A.wait_for_timeout(110)
            if A.evaluate("() => window.__ONLINE.state") == 'playing' and B.evaluate("() => window.__ONLINE.state") == 'playing':
                break
        A.wait_for_timeout(300)
        r2 = {'a': A.evaluate("() => ({ st: window.__ONLINE.state, round: window.__ONLINE._round, pts: [window.__SR.G.match.points.me, window.__SR.G.match.points.ai], res: !document.getElementById('result').classList.contains('hidden') })"),
              'b': B.evaluate("() => ({ st: window.__ONLINE.state, round: window.__ONLINE._round, pts: [window.__SR.G.match.points.me, window.__SR.G.match.points.ai], res: !document.getElementById('result').classList.contains('hidden') })")}
        check('O6 재대결 — 새 판 번호 %s→%s · 양쪽 재대전 상태 %s/%s · 점수 초기화 %s/%s' % (
            rnd0, r2['a']['round'], r2['a']['st'], r2['b']['st'], r2['a']['pts'], r2['b']['pts']),
              r2['a']['round'] > rnd0 and r2['a']['st'] == 'playing' and r2['b']['st'] == 'playing'
              and r2['a']['pts'] == [0, 0] and r2['b']['pts'] == [0, 0], r2)
        # 이탈 유예(3.2초) → 기권승: B 나가기 (유예 3.2s + 기권 정리 2s = 5.2s)
        B.evaluate("() => window.__ONLINE.leave('나갔습니다')")
        A.wait_for_timeout(900)
        ban = A.evaluate("() => ({ st: window.__ONLINE.state, banner: !document.getElementById('netbanner').classList.contains('hidden'), txt: document.getElementById('netbanner-txt').textContent })")
        A.wait_for_timeout(4800)
        A.evaluate("() => { for (let i = 0; i < 60; i++) window.__SR.tick(1/60); }")
        A.wait_for_timeout(300)
        fgt = A.evaluate("() => ({ ended: window.__SR.G.match.ended, winner: window.__SR.G.match.winner, st: window.__ONLINE.state, res: !document.getElementById('result').classList.contains('hidden'), banner: !document.getElementById('netbanner').classList.contains('hidden'), txt: document.getElementById('netbanner-txt').textContent })")
        check('O7 이탈 유예(3.2초) → 기권승 — 직후 배너 %s("%s") · 5.7초 뒤 A 승리 %s · 상태 %s · 결과 %s' % (
            ban['banner'], (ban['txt'] or '')[:22], fgt['winner'], fgt['st'], fgt['res']),
              ban['banner'] and '연결이 끊겼어요' in (ban['txt'] or '') and fgt['ended'] and fgt['winner'] == 'me' and fgt['res'], {'ban': ban, 'fgt': fgt})
        check('O8 1:1 콘솔 오류 0 (A/B)', len(ERG(eA)) == 0 and len(ERG(eB)) == 0, {'A': ERG(eA)[:3], 'B': ERG(eB)[:3]})
        cA.close()
        cB.close()

        # ---------- 5) 1:1 대기열(20초 매칭): 같은 닉 차단 → 다른 닉 매칭 · 실시간 확인 실패 안내 ----------
        cC, C, eC = boot(br, 390, 844, tag='C', settle=400)
        cD, D, eD = boot(br, 390, 844, tag='D', settle=400)
        C.evaluate("() => { window.__SR.save.profile.nick = '큐중복'; window.__SR.save.trophy = 120; window.__ONLINE.open(); const i = document.getElementById('oc-nick'); i.value = '큐중복'; i.dispatchEvent(new Event('input')); }")
        D.evaluate("() => { window.__SR.save.profile.nick = '큐중복'; window.__SR.save.trophy = 120; window.__ONLINE.open(); const i = document.getElementById('oc-nick'); i.value = '큐 중 복'; i.dispatchEvent(new Event('input')); }")
        C.wait_for_timeout(150)
        C.click('#oc-quick')
        D.wait_for_timeout(100)
        D.click('#oc-quick')
        qc = qd = None
        for _ in range(30):
            C.wait_for_timeout(300)
            qc = C.evaluate("() => window.__ONLINE.queueState()")
            qd = D.evaluate("() => window.__ONLINE.queueState()")
            if qc.get('netState') == 'joined' and qd.get('netState') == 'joined' and qc.get('peers', 0) >= 1 and qd.get('peers', 0) >= 1:
                break
        C.wait_for_timeout(700)
        qc = C.evaluate("() => window.__ONLINE.queueState()")
        qd = D.evaluate("() => window.__ONLINE.queueState()")
        shot(C, os.path.join(SCR, 'v12882-queue-dup-390.png'))
        check('Q1 대기열 같은 닉(공백만 다름) 실시간 차단 — 채널 %s/%s · 참가 %s/%s · state %s/%s · dup "%s"/"%s" · 안내 "%s"' % (
            qc.get('channel'), qd.get('channel'), qc.get('peers'), qd.get('peers'), qc.get('state'), qd.get('state'),
            qc.get('dup'), qd.get('dup'), (qc.get('note') or '')[:36]),
              qc.get('state') == 'queue' and qd.get('state') == 'queue' and qc.get('channel') == qd.get('channel')
              and qc.get('dup') == '큐 중 복' and qd.get('dup') == '큐중복'
              and '매칭하지 않았어요' in (qc.get('note') or '') and '매칭하지 않았어요' in (qd.get('note') or ''), {'qc': qc, 'qd': qd})
        # 실시간 확인 실패 안내(오류 상태)
        fnote = C.evaluate("""() => { const O = window.__ONLINE; const q = O.queue; q.netState = 'error'; O._paintQueue(); return O.queueState().note; }""")
        fnote2 = C.evaluate("""() => { const O = window.__ONLINE; const q = O.queue; q.netState = 'closed'; O._paintQueue(); return O.queueState().note; }""")
        C.evaluate("() => window.__ONLINE.cancelQueue()")
        D.evaluate("() => window.__ONLINE.cancelQueue()")
        # 다른 닉으로 다시 큐 → 매칭
        D.wait_for_timeout(200)
        D.evaluate("() => { const ui = window.__SR.ui; ui.game.setNick('다른선수7'); ui.rememberNick('다른선수7'); ui.applyNickChange('다른선수7', '다른선수7'); window.__ONLINE.open(); document.getElementById('oc-quick').click(); }")
        C.wait_for_timeout(100)
        C.evaluate("() => { window.__ONLINE.open(); document.getElementById('oc-quick').click(); }")
        m = False
        for _ in range(30):
            C.wait_for_timeout(300)
            if C.evaluate("() => window.__ONLINE.state") == 'waiting' and D.evaluate("() => window.__ONLINE.state") == 'waiting':
                m = True
                break
        cm = C.evaluate("() => ({ st: window.__ONLINE.state, peer: window.__ONLINE.peer && window.__ONLINE.peer.nick, room: !document.getElementById('room').classList.contains('hidden'), dup: window.__ONLINE._dupNick })")
        dm = D.evaluate("() => ({ st: window.__ONLINE.state, peer: window.__ONLINE.peer && window.__ONLINE.peer.nick, dup: window.__ONLINE._dupNick })")
        check('Q2 실시간 확인 실패 안내 + 다른 닉 재매칭 — 오류/종료 시 "%s" · 다른 닉("다른선수7") 후 매칭 %s · C 상대 "%s"(방 열림 %s) · D 상대 "%s" · 중복 %s' % (
            fnote[:30], m, cm['peer'], cm['room'], dm['peer'], cm['dup']),
              '닉네임 중복을 확인할 수 없어요' in fnote and '닉네임 중복을 확인할 수 없어요' in fnote2
              and m and cm['peer'] == '다른선수7' and dm['peer'] == '큐중복' and cm['dup'] == '' and dm['dup'] == '', {'fnote': fnote, 'cm': cm, 'dm': dm})
        check('Q3 대기열 콘솔 오류 0 (C/D)', len(ERG(eC)) == 0 and len(ERG(eD)) == 0, {'C': ERG(eC)[:3], 'D': ERG(eD)[:3]})
        cC.close()
        cD.close()

    br.close()

# ================= Z. QA 요약 시트 + 필수 캡처 =================
def label(img_path, text, w=390, h=844):
    im = Image.open(img_path).convert('RGB')
    if im.size != (w, h):
        im = im.resize((w, h))
    cell = Image.new('RGB', (w, h + 40), (8, 16, 30))
    cell.paste(im, (0, 40))
    d = ImageDraw.Draw(cell)
    d.text((10, 12), text, fill=(235, 245, 255), font=KFONT)
    return cell

if not args.live and PART in ('b', 'all'):
    try:
        need = ['v12882-vs-nick-fixed-390.png', 'v12882-vs-nick-fixed-320.png', 'v12882-nick-dup-390.png', 'v12882-qa-summary.png']
        # 닉 중복/예약어 안내 시트 (모달 2종 + 1:1 방 중복 경고)
        mods = [os.path.join(SCR, 'v12882-nick-reserved-modal.png'), os.path.join(SCR, 'v12882-nick-dup-modal.png')]
        if all(os.path.exists(x) for x in mods):
            sheet = Image.new('RGB', (390 * 2, 844 + 46), (8, 16, 30))
            d = ImageDraw.Draw(sheet)
            sheet.paste(label(mods[0], '1. 예약어 "관리자" 차단 — 운영자·게임 이름은 쓸 수 없어요'), (0, 0))
            sheet.paste(label(mods[1], '2. 이력 중복 — 이미 사용한 닉네임(승우 짱) 차단'), (390, 0))
            sheet.save(os.path.join(OUT, 'v12882-nick-dup-390.png'))
        # QA 요약 시트: BEFORE/AFTER VS 크롭 + 주요 화면 6종
        W = 390
        cells = []
        if os.path.exists(BEFORE_IMG):
            b = Image.open(BEFORE_IMG).convert('RGB').crop((0, 0, 390, 78)).resize((390, 78))
        else:
            b = Image.new('RGB', (390, 78), (20, 20, 30))
        aft = Image.open(os.path.join(OUT, 'v12882-vs-nick-fixed-390.png')).convert('RGB').crop((0, 0, 390, 78)).resize((390, 78))
        af3 = Image.open(os.path.join(OUT, 'v12882-vs-nick-fixed-320.png')).convert('RGB').crop((0, 0, 320, 70)).resize((390, 78))
        strip = Image.new('RGB', (390 * 3, 78 + 46), (8, 16, 30))
        d = ImageDraw.Draw(strip)
        strip.paste(b, (0, 46)); strip.paste(aft, (390, 46)); strip.paste(af3, (780, 46))
        d.text((8, 12), 'BEFORE v1.28.81 — "승우짱" → "승." 잘림', fill=(255, 190, 180), font=KFONT)
        d.text((398, 12), 'AFTER v1.28.83 (390) — 2줄: 닉네임 온전히 + 🏆N·체력 바', fill=(190, 245, 210), font=KFONT)
        d.text((788, 12), 'AFTER v1.28.83 (320) — 10자 닉도 잘림 0', fill=(190, 245, 210), font=KFONT)
        # 주요 화면 6종 (390→260 폭으로 축소, 3x2)
        shots6 = [(os.path.join(SCR, 'v12882-bag-390.png'), '가방 31종 3D 썸네일'),
                  (os.path.join(SCR, 'v12882-chest-390.png'), '상자 5단계 개봉'),
                  (os.path.join(SCR, 'v12882-online-guest-390.png'), '1:1 온라인 VS 닉 동기화'),
                  (os.path.join(SCR, 'v12882-queue-dup-390.png'), '대기열 닉 중복 차단'),
                  (os.path.join(SCR, 'v12882-result-390.png'), '승리 세리머니·결과'),
                  (os.path.join(SCR, 'v12882-viewer-390.png'), '라켓 랩 3D 보기')]
        cw, ch = 260, 562
        grid = Image.new('RGB', (cw * 3, (ch + 34) * 2), (8, 16, 30))
        dg = ImageDraw.Draw(grid)
        for i, (fp, lab) in enumerate(shots6):
            if not os.path.exists(fp):
                continue
            im = Image.open(fp).convert('RGB').resize((cw, ch))
            x = (i % 3) * cw; y = (i // 3) * (ch + 34)
            grid.paste(im, (x, y + 34))
            dg.text((x + 6, y + 9), lab, fill=(235, 245, 255), font=KFONT)
        total = Image.new('RGB', (390 * 3, strip.size[1] + grid.size[1]), (8, 16, 30))
        total.paste(strip, (0, 0)); total.paste(grid, ((390 * 3 - cw * 3) // 2, strip.size[1]))
        total.save(os.path.join(OUT, 'v12882-qa-summary.png'))
    except Exception as ex:
        print('sheet err', ex)

    sizes = {}
    for f in need:
        fp = os.path.join(OUT, f)
        sizes[f] = os.path.getsize(fp) if os.path.exists(fp) else 0
    check('Z1 필수 캡처 4종 /workspace/downloads', all(v > 5000 for v in sizes.values()), sizes)

try:
    sfx = '' if PART == 'all' else '-' + PART
    jp = os.path.join(OUT, 'verify-v12882%s%s.json' % ('-live' if args.live else '', sfx))
    json.dump({'ver': VER, 'mode': ('live' if args.live else ('local-' + PART if PART != 'all' else 'local')),
               'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res},
              open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', jp)
    if PART != 'all' and not args.live:
        # 두 파트 결과를 하나로 합칩니다(전체 실행과 같은 verify-v12882.json)
        pa = os.path.join(OUT, 'verify-v12882-a.json')
        pb = os.path.join(OUT, 'verify-v12882-b.json')
        if os.path.exists(pa) and os.path.exists(pb):
            A_ = json.load(open(pa, encoding='utf-8'))
            B_ = json.load(open(pb, encoding='utf-8'))
            if A_.get('ver') == VER and B_.get('ver') == VER:
                allr = A_['results'] + B_['results']
                allf = A_['fails'] + B_['fails']
                json.dump({'ver': VER, 'mode': 'local', 'pass': len(allr) - len(allf), 'total': len(allr), 'fails': allf, 'results': allr},
                          open(os.path.join(OUT, 'verify-v12882.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                print('merged -> verify-v12882.json : %d/%d PASS' % (len(allr) - len(allf), len(allr)))
except Exception as ex:
    print('json save err', ex)

print('\n===== v1.28.83 %s : %d/%d PASS · FAIL %d =====' % ('LIVE' if args.live else 'LOCAL', len(res) - len(fails), len(res), len(fails)))
if fails:
    print('FAILS:')
    for f in fails:
        print('  -', f)
sys.exit(1 if fails else 0)
