# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.93 — ① 신규 라켓 스킨 12종(43종 · 172피스) · ② 30일 출석 캘린더 ·
③ 비매품 프리미엄 등급 박스 3종(4파츠 풀세트 100% 확정 · 리그별 0/0.6/0.9/1.0% 잭팟 드롭 · 승급 보스 보상) ·
④ 트로피 로드 100~5,000 확장 · 리그별 해금 상자·라켓 등급 배지 · 3,000/5,000 그랜드 마스터 박스 · 검증/캡처."""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9606
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch92'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v93=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()
VER = '1.28.93'


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:520] if detail is not None else ''), flush=True)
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


def new_page(br, w, h, url, errs, dsf=1, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


NEW_IDS = ['navyMat', 'ivoryPearl', 'sageMint', 'cobaltSteel', 'forestPine', 'warmSand', 'slateStorm', 'sunsetPeach', 'silverFrost', 'cherryBlossom', 'cobaltGlint', 'roseGlint']
BOX_IDS = ['challenger', 'probox', 'grandmaster']

# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    wp = os.path.join(SRC, 'js', f)
    h_now = sha(wp)
    try:
        out = subprocess.check_output(['git', '-C', REPO, 'show', 'HEAD:badminton-rally-3d/js/' + f], stderr=subprocess.DEVNULL)
        h_head = hashlib.sha256(out).hexdigest()
    except Exception as e:
        h_head = 'ERR:' + str(e)[:40]
    orig_det[f] = [h_now[:12], h_head[:12]]
    if h_now != h_head:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0', orig_ok, orig_det)

idx = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
dcss = open(os.path.join(DIR, 'css/style.min.css'), encoding='utf-8').read()
scss = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.93" in idx and "?v=1.28.92" not in idx and "1.28.92" not in appmin and "VERSION = '1.28.93'" in dsw
      and "VERSION = '1.28.93'" in ssw and str(pkg.get('version', '')).endswith('1.28.93') and "APP_VER = '1.28.93'" in main_src)
check('Z2 버전 1.28.93 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.92 빌드 잔존 0', z2,
      {'idx': '1.28.93' in idx, 'app92': appmin.count('1.28.92'), 'dsw': '1.28.93' in dsw, 'ssw': '1.28.93' in ssw, 'pkg': pkg.get('version')})

# Z3 신규 12종 스킨 소스 정의(일반 +5 고급 +5 레어 +2) · 43종 172피스
z3_defs = []
for sid in NEW_IDS:
    m = re.search(r"\{ id: '%s', name: '[^']+',.*?rarity: '([nar elh])'" % sid, cfg_src)
    z3_defs.append((sid, m.group(1) if m else None))
z3_ok = all(r for _, r in z3_defs) and [r for _, r in z3_defs].count('n') == 5 and [r for _, r in z3_defs].count('a') == 5 and [r for _, r in z3_defs].count('r') == 2
check('Z3 신규 스킨 12종 정의(일반 5 · 고급 5 · 레어 2) · 총 43종 172피스 소스', z3_ok and '43종' in cfg_src and '172' in cfg_src, {'defs': z3_defs})

# Z4 신규 12종 WebP 썸네일 (SRC · DIST · sw DEFERRED)
z4 = {}
for sid in NEW_IDS:
    p1 = os.path.join(SRC, 'assets/rackets/%s.webp' % sid)
    p2 = os.path.join(DIR, 'assets/rackets/%s.webp' % sid)
    z4[sid] = [os.path.exists(p1) and os.path.getsize(p1) > 5000, os.path.exists(p2) and os.path.getsize(p2) > 5000,
               ("'./assets/rackets/%s.webp'" % sid) in dsw, ("'./assets/rackets/%s.webp'" % sid) in ssw]
check('Z4 신규 12종 WebP 썸네일 — SRC/DIST 존재(≥5KB) · sw.js DEFERRED(독립 앱 sw 포함) 반영', all(all(v) for v in z4.values()), {k: v for k, v in z4.items() if not all(v)} or {'n': len(z4)})

# Z5 프리미엄 박스 3종 원본 아트 WebP (SRC · DIST · sw) — 사용자 원본 크롭과 같은 비율
src_png = {'challenger': '/workspace/downloads/box-challenger-v12893.png', 'probox': '/workspace/downloads/box-pro-v12893.png', 'grandmaster': '/workspace/downloads/box-grandmaster-v12893.png'}
z5 = {}
for bid in BOX_IDS:
    wp = 'box-challenger.webp' if bid == 'challenger' else ('box-pro.webp' if bid == 'probox' else 'box-grandmaster.webp')
    p1 = os.path.join(SRC, 'assets/chests', wp)
    p2 = os.path.join(DIR, 'assets/chests', wp)
    ok_dim = False
    if os.path.exists(p1) and os.path.exists(src_png[bid]):
        ok_dim = Image.open(p1).size == Image.open(src_png[bid]).size
    z5[bid] = [os.path.exists(p1), os.path.exists(p2) and os.path.getsize(p2) > 10000, ok_dim,
               ("'./assets/chests/%s'" % wp) in dsw, ("'./assets/chests/%s'" % wp) in ssw]
check('Z5 프리미엄 박스 3종 아트 WebP — SRC/DIST 존재 · 사용자 원본 PNG 와 동일 크기(원본 크롭 그대로) · sw DEFERRED', all(all(v) for v in z5.values()), z5)

# Z6 CSS — 30일 달력 6열 격자 · 트로피 해금 배지 · 프리미엄 결과 배너
z6_ok = ('.att2-grid' in scss and 'repeat(6, minmax(0, 1fr))' in scss and '.att2-cell.st-today' in scss and '.att2-stamp' in scss
         and '.tr-unlock' in scss and '.tr-league.tr-gm' in scss and '.res-premium' in scss and 'box-challenger.webp' not in scss
         and '.att2-grid' in dcss and '.tr-unlock' in dcss and '.res-premium' in dcss and 'repeat(6,minmax(0,1fr))' in dcss.replace(' ', ''))
check('Z6 CSS — 30일 달력 6열 격자·오늘 칸 빛남(.att2-cell.st-today)·✓ 도장 · .tr-unlock 해금 배지 · .tr-gm · .res-premium (src+dist)', z6_ok, {'src': '.att2-grid' in scss, 'dist': '.att2-grid' in dcss})

# Z7 기능 소스 정적
z7_ok = ('ATTENDANCE_DAYS = 30' in cfg_src and 'attendanceRewardOf' in cfg_src and 'PREMIUM_BOX_ORDER' in cfg_src and 'PREMIUM_DROP_BY_ARENA' in cfg_src
         and "premium: 'challenger'" in cfg_src and "premium: 'probox'" in cfg_src and "premium: 'grandmaster'" in cfg_src
         and 'TROPHY_ROAD_MAX = 5000' in cfg_src and 'GRANDMASTER_LEAGUE' in cfg_src
         and 'export function rollPremiumDrop' in store_src and 'export function awardPremiumChest' in store_src and '_rollPremiumReward' in store_src
         and 'export function claimAttendance' in store_src and 'claimDate' in store_src
         and 'premiumWinDrop' in main_src and 'premium: premiumDrop' in main_src and 'trophyRoadMax' not in main_src)
check('Z7 소스 정적 — 30일 출석 상수·보상함수 · 프리미엄 박스 3종/드롭표 · 보스 보상 premium · 트로피 5,000 · rollPremiumDrop/awardPremiumChest/claimAttendance', z7_ok, {})

# ============================================================
# 컨텍스트 A — 390×844 · dsf=3
# ============================================================
with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=3)
    pg.wait_for_timeout(1400)

    # ---------- A. 신규 12종 스킨 · 43종 172피스 도감 ----------
    try:
        pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.ui.bagTab='codex'; S.ui.bagFilter='all'; S.ui.showPane('bag'); S.ui.renderBag(); }""")
        pg.wait_for_timeout(1200)
        pg.evaluate("""() => { const pane=document.querySelector('.menu-pane[data-pane="bag"]'); const sec=document.querySelector('#bag-skins'); if (pane && sec) pane.scrollTop = sec.offsetTop - 8; }""")
        pg.wait_for_timeout(900)
        cap(pg, os.path.join(OUT, 'v12893-bag-43skins-390.png'))
        bag = pg.evaluate("""() => { const S=window.__SR; const cards=[...document.querySelectorAll('#bag-skins .bag-skin')];
          const ids=cards.map(c=>c.dataset.skin); const thumbs=[...document.querySelectorAll('#bag-skins .bs-thumb')];
          const loaded=thumbs.filter(i=>i.complete && i.naturalWidth>0).length;
          const newThumbs=thumbs.filter(i=>new Set(%s).has(i.getAttribute('src').match(/rackets\\/([^.?]+)/)[1]));
          const newLoaded=newThumbs.filter(i=>i.complete && i.naturalWidth>0).length;
          const filters=[...document.querySelectorAll('#bag-skins .bf-tab')].map(b=>b.innerText.replace(/\\s+/g,' ').trim());
          const head=document.querySelector('#bag-skins .bag-sec-head').innerText.replace(/\\s+/g,' ').trim();
          const count=document.getElementById('bag-skin-count').textContent;
          const tabs=[...document.querySelectorAll('#bag-skins .bg-tab')].map(b=>b.innerText.replace(/\\s+/g,' ').trim());
          const pane=document.querySelector('.menu-pane[data-pane="bag"]');
          const grid=document.querySelector('#bag-skins .bag-skins');
          return { total:S.pieces.total(), catalog:S.skins.catalog().length, cards:cards.length, ids, loaded, thumbs:thumbs.length, newThumbs:newThumbs.length, newLoaded,
            filters, head, count, tabs, paneSW:pane.scrollWidth, paneCW:pane.clientWidth, gridSW:grid?grid.scrollWidth:0, gridCW:grid?grid.clientWidth:0,
            catById: S.pieces.all().reduce((m,p)=>{ m[p.rarity]=(m[p.rarity]||0)+1; return m; }, {}) };
        }""" % json.dumps(NEW_IDS), )
        rar = bag['catById']
        a1_ok = (bag['total'] == 172 and bag['catalog'] == 43 and bag['cards'] == 43 and rar == {'n': 52, 'a': 52, 'r': 32, 'e': 20, 'l': 8, 'h': 8}
                 and '43종 172피스' in bag['head'] and '도감 전체 (43종)' in bag['tabs'][1] and '전체 0/172' in bag['filters'][0]
                 and '일반 0/52' in bag['filters'][1] and '고급 0/52' in bag['filters'][2] and '레어 0/32' in bag['filters'][3]
                 and '에픽 0/20' in bag['filters'][4] and '레전드 0/8' in bag['filters'][5] and '히든 0/8' in bag['filters'][6]
                 and all(s in bag['ids'] for s in NEW_IDS) and bag['newThumbs'] == 12 and bag['newLoaded'] == 12
                 and bag['paneSW'] <= bag['paneCW'] + 1 and bag['gridSW'] <= bag['gridCW'] + 1)
        check('A1 가방 도감 — 43종 · 172피스(일반 52·고급 52·레어 32·에픽 20·레전드 8·히든 8) · 카드 43장 · 신규 12종 썸네일 로드 %d/12 · 필터 %s · 가로넘침 0' % (bag['newLoaded'], bag['filters'][:3]),
              a1_ok, {'head': bag['head'], 'count': bag['count'], 'tabs': bag['tabs'], 'rar': rar, 'newLoaded': bag['newLoaded'], 'paneSW': bag['paneSW'], 'paneCW': bag['paneCW']})

        # 신규 12종 WebP HTTP 200
        statuses = pg.evaluate("""async (ids) => { const out = {}; for (const id of ids) { const r = await fetch('./assets/rackets/' + id + '.webp', { method: 'GET' }); out[id] = r.status; } return out; }""", NEW_IDS)
        boxst = pg.evaluate("""async () => { const out = {}; for (const f of ['box-challenger.webp','box-pro.webp','box-grandmaster.webp']) { const r = await fetch('./assets/chests/' + f); out[f] = r.status; } return out; }""")
        check('A2 신규 12종 WebP 썸네일 HTTP 200 · 프리미엄 박스 아트 3종 HTTP 200', all(v == 200 for v in statuses.values()) and all(v == 200 for v in boxst.values()), {'thumbs': statuses, 'boxes': boxst})
        # 스킨 3D 뷰어/상세: 신규 스킨 1종(체리 블라썸) 파츠 4개 가방 상세 정상
        pg.evaluate("""() => { const S=window.__SR; S.ui.bagTab='codex'; S.ui.bagSelSkin='cherryBlossom'; S.ui.renderBag(); }""")
        pg.wait_for_timeout(400)
        det = pg.evaluate("""() => { const d=document.getElementById('bag-skin-detail'); return d ? { id:d.dataset.detailSkin, rows:d.querySelectorAll('.bag-piece-row').length, txt:d.innerText.replace(/\\s+/g,' ').slice(0,80) } : null; }""")
        check('A3 신규 스킨(체리 블라썸) 파츠 상세 — 4파츠 행 렌더', det and det['id'] == 'cherryBlossom' and det['rows'] == 4, det)
    except Exception:
        traceback.print_exc()
        check('A 신규 스킨 도감 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- B. 30일 출석 캘린더 ----------
    try:
        pg.evaluate("""() => { const S=window.__SR; S.ui.closeBag && S.ui.closeBag(); try { S.ui.showPane('menu'); } catch(e) {} S.toMenu(); S.attendance.reset(); S.attendance.setDays(1); S.ui.openBenefit('attend'); }""")
        pg.wait_for_timeout(600)
        cap(pg, os.path.join(OUT, 'v12893-attendance-30d-390.png'))
        att = pg.evaluate("""() => { const g=document.querySelector('#bn-attend .att2-grid'); const cs=[...g.querySelectorAll('.att2-cell')];
          const r=g.getBoundingClientRect(); const tops=[...new Set(cs.map(c=>Math.round(c.getBoundingClientRect().top)))];
          const cols=getComputedStyle(g).gridTemplateColumns.split(' ').length;
          const ov=cs.filter(c=>c.scrollWidth>c.clientWidth+1).length;
          const card=document.querySelector('#benefit .benefit-card');
          const days=cs.map(c=>Number(c.dataset.attDay));
          const todayCell=cs.find(c=>c.dataset.attState==='today');
          const ct=document.querySelector('#bn-attend .att2-cta');
          return { n:cs.length, cols, rows:tops.length, days, cellW:Math.round(cs[0].getBoundingClientRect().width), cellH:Math.round(cs[0].getBoundingClientRect().height),
            ov, cardSW:card.scrollWidth, cardCW:card.clientWidth,
            today: cs.filter(c=>c.dataset.attState==='today').map(c=>c.dataset.attDay),
            todayClaim: todayCell ? todayCell.dataset.attClaim : null,
            claimed: cs.filter(c=>c.dataset.attState==='claimed').length,
            stamps: cs.filter(c=>c.querySelector('.att2-stamp')).length,
            special: cs.filter(c=>c.classList.contains('special')).map(c=>c.dataset.attDay),
            milestone: cs.filter(c=>c.classList.contains('mile')).map(c=>c.dataset.attDay),
            final: cs.filter(c=>c.classList.contains('final')).map(c=>c.dataset.attDay),
            cta: ct ? { cls: ct.className, txt: ct.innerText.replace(/\\s+/g,' ').trim(), claim: ct.dataset.attClaim || '', disabled: ct.disabled } : null,
            head: document.querySelector('#bn-attend .att2-head').innerText.replace(/\\s+/g,' ').trim(),
            d30: (()=>{ const c=cs[29]; return { img:c.querySelector('img') ? c.querySelector('img').getAttribute('src') : '', short:c.querySelector('.att2-short').innerText, key:(c.querySelector('.att2-key')||{}).innerText||'' }; })() };
        }""")
        b1_ok = (att['n'] == 30 and att['cols'] == 6 and att['rows'] == 5 and att['days'] == list(range(1, 31)) and att['ov'] == 0
                 and att['cardSW'] <= att['cardCW'] + 1 and att['today'] == ['1'] and att['todayClaim'] == '1' and att['claimed'] == 0 and att['stamps'] == 0
                 and att['special'] == ['5', '10', '15', '20', '25', '30'] and att['milestone'] == ['5', '10', '15', '20', '25', '30'] and att['final'] == ['30']
                 and att['cta'] and 'ready' in att['cta']['cls'] and att['cta']['claim'] == 'day' and '1일차' in att['cta']['txt'] and '150 G' in att['cta']['txt']
                 and '30일 출석 캘린더' in att['head'] and '0/30' in att['head']
                 and 'chest-master.png' in att['d30']['img'] and '마스터' in att['d30']['short'] and '+2' in att['d30']['key'])
        check('B1 30일 출석 캘린더 — 30칸 6열×5행 · 오늘 칸(1일차) 빛남+data-att-claim · 특별일 5·10·15·20·25·30 강조 · 30일=마스터 상자+🔑+2 · 넘침 0',
              b1_ok, {'n': att['n'], 'cols': att['cols'], 'rows': att['rows'], 'today': att['today'], 'special': att['special'], 'cta': att['cta'], 'head': att['head'], 'd30': att['d30'], 'ov': att['ov']})

        # B2 원탭 수령(CTA 클릭) → 골드 150 + fxCoinFly + ✓ 도장
        r2 = pg.evaluate("""() => { const S=window.__SR; const c0=S.save.coins; const btn=document.querySelector('#bn-attend .att2-cta.ready'); const fly0=document.querySelectorAll('#coin-fly .cf-coin').length; btn.click();
          const st=S.attendance.state(); const cs=[...document.querySelectorAll('#bn-attend .att2-cell')];
          return { c0, c1:S.save.coins, flyNow: document.querySelectorAll('#coin-fly .cf-coin').length, fly0,
            cell1: cs[0].className, stamp1: !!cs[0].querySelector('.att2-stamp'), st1: cs[0].dataset.attState,
            claimed: st.claimed, claimedCount: st.claimedCount, nextDay: st.nextDay, claimedToday: st.claimedToday, canClaimToday: st.canClaimToday,
            cta: (document.querySelector('#bn-attend .att2-cta')||{}).innerText || '', toast: (document.getElementById('toast')||{}).textContent||'' }; }""")
        b2_ok = (r2['c1'] == r2['c0'] + 150 and r2['flyNow'] > r2['fly0'] and r2['st1'] == 'claimed' and r2['stamp1'] is True
                 and r2['claimed'] == [1] and r2['claimedCount'] == 1 and r2['nextDay'] == 2 and r2['claimedToday'] is True and r2['canClaimToday'] is False
                 and '내일' in r2['cta'] and '1일차' in r2['toast'])
        check('B2 원탭 수령(오늘 1일차) — 🪙 %d→%d(+150) · fxCoinFly 동전 %d개 · 1일차 칸 ✓ 도장(claimed) · 다음 2일차 · 오늘 중복 불가 · 토스트 "%s"' % (r2['c0'], r2['c1'], r2['flyNow'], r2['toast'][:26]),
              b2_ok, r2)

        # B3 같은 날(KST) 중복 수령 차단
        r3 = pg.evaluate("""() => { const S=window.__SR; const c0=S.save.coins; const k0=S.save.keys; const r=S.attendance.claim('day'); const r2=S.attendance.claim(2); return { ok1:r.ok, reason1:r.reason, ok2:r2.ok, reason2:r2.reason, c0, c1:S.save.coins, k0, k1:S.save.keys }; }""")
        check('B3 같은 날(KST) 중복 수령 차단 — claim(\'day\') %s/%s · claim(2) %s/%s · 골드·열쇠 불변' % (r3['ok1'], r3['reason1'], r3['ok2'], r3['reason2']),
              r3['ok1'] is False and r3['reason1'] == 'today' and r3['ok2'] is False and r3['reason2'] == 'today' and r3['c0'] == r3['c1'] and r3['k0'] == r3['k1'], r3)

        # B4 다음 날(KST +1일) tick → 2일차 수령: 일반 상자(상자 칸에 저장)
        r4 = pg.evaluate("""() => { const S=window.__SR; const tmr=Date.now()+86400000; S.attendance.tick(tmr); const st0=S.attendance.state(tmr);
          S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; const r=S.attendance.claim('day', tmr);
          return { ok:r.ok, day:r.day, text:r.text, chest:r.chest, placed:r.placed, slot:r.slot, direct:r.direct,
            slot0: S.save.chests.slots[0] ? S.save.chests.slots[0].type : null, st0:{ days:st0.days, nextDay:st0.nextDay, canClaimToday:st0.canClaimToday }, claimed:r.claimedCount }; }""")
        check('B4 다음 날(KST +1일) 출석 → 2일차 수령 · 일반 상자 획득 · 빈 상자 칸(0번)에 저장(placed)',
              r4['ok'] is True and r4['day'] == 2 and r4['chest'] == 'wood' and r4['placed'] is True and r4['slot'] == 0 and r4['slot0'] == 'wood'
              and r4['st0']['days'] == 2 and r4['st0']['nextDay'] == 2 and r4['st0']['canClaimToday'] is True and r4['claimed'] == 2, r4)

        # B5 30일 보상표 — 평소 150G/일반/레어 번갈아 · 5/15/25 에픽+🔑1 · 10/20 에픽+300G · 30 마스터+🔑2+500G · 선수/레전드/프리미엄 0
        rw = pg.evaluate("() => window.__SR.attendance.rewards()")
        pat = []
        bad = []
        for r in rw:
            d = r['day']
            ch = r.get('chest')
            if ch in ('pro', 'legend', 'challenger', 'probox', 'grandmaster'):
                bad.append(('forbidden', d, ch))
            if d == 30:
                if not (ch == 'master' and r['keys'] == 2 and r['gold'] == 500):
                    bad.append(('d30', r))
            elif d in (10, 20):
                if not (ch == 'epic' and r['gold'] == 300 and r['keys'] == 0):
                    bad.append(('epicGold', r))
            elif d in (5, 15, 25):
                if not (ch == 'epic' and r['keys'] == 1 and r['gold'] == 0):
                    bad.append(('epicKey', r))
            else:
                pat.append((ch, r['gold']))
        exp_pat = [(None, 150), ('wood', 0), ('rare', 0)] * 8
        b5_ok = (len(rw) == 30 and len(bad) == 0 and pat == exp_pat)
        check('B5 30일 보상표 — 5·15·25=에픽+🔑1 · 10·20=에픽+300G · 30=마스터+🔑2+500G · 평소 24일=150G/일반/레어 8회 반복 · 선수/레전드/프리미엄 0',
              b5_ok, {'pat': pat[:9], 'bad': bad[:3]})

        # B6 5일차 특별 보상 수령: 에픽 상자 + 🔑1
        r6 = pg.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(5); S.save.attendance.claimed=[1,2,3,4]; S.save.attendance.claimDate=''; S.save.attendance.last='';
          S.save.chests.slots=[null,null,null,null]; const k0=S.save.keys; const c0=S.save.coins; const r=S.attendance.claim('day'); return { ok:r.ok, day:r.day, k0, k1:S.save.keys, keysAdded:r.keysAdded, c0, c1:S.save.coins, chest:r.chest, placed:r.placed }; }""")
        check('B6 5일차 특별 보상 — 에픽 상자 + 🔑+1 (열쇠 %d→%d) · 골드 불변 · 상자 칸 저장' % (r6['k0'], r6['k1']),
              r6['ok'] is True and r6['day'] == 5 and r6['keysAdded'] == 1 and r6['k1'] == r6['k0'] + 1 and r6['c0'] == r6['c1'] and r6['chest'] == 'epic' and r6['placed'] is True, r6)

        # B7 10일차 특별 보상: 에픽 상자 + 300G
        r7 = pg.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(10); S.save.attendance.claimed=[1,2,3,4,5,6,7,8,9]; S.save.attendance.claimDate=''; S.save.attendance.last='';
          S.save.chests.slots=[null,null,null,null]; const c0=S.save.coins; const k0=S.save.keys; const r=S.attendance.claim('day'); return { ok:r.ok, day:r.day, c0, c1:S.save.coins, goldAdded:r.goldAdded, k0, k1:S.save.keys, chest:r.chest }; }""")
        check('B7 10일차 특별 보상 — 에픽 상자 + 300G (🪙 %d→%d) · 열쇠 불변' % (r7['c0'], r7['c1']),
              r7['ok'] is True and r7['day'] == 10 and r7['goldAdded'] == 300 and r7['c1'] == r7['c0'] + 300 and r7['k0'] == r7['k1'] and r7['chest'] == 'epic', r7)

        # B8 30일 완주 — 빈 칸: 마스터 상자 + 🔑2 + 500G
        r8 = pg.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(30); S.save.attendance.claimed=Array.from({length:29},(_,i)=>i+1); S.save.attendance.claimDate=''; S.save.attendance.last='';
          S.save.chests.slots=[null,null,null,null]; const c0=S.save.coins; const k0=S.save.keys; const r=S.attendance.claim('day');
          return { ok:r.ok, day:r.day, final:r.final, goldAdded:r.goldAdded, c1:S.save.coins, c0, k0, k1:S.save.keys, keysAdded:r.keysAdded, chest:r.chest, placed:r.placed, slot:S.save.chests.slots.findIndex(c=>c&&c.type==='master'), claimedCount:r.claimedCount }; }""")
        check('B8 30일 완주 — 마스터 상자 + 🔑+2 + 500G · 상자 칸 저장 · 완주 플래그 · 30/30',
              r8['ok'] is True and r8['day'] == 30 and r8['final'] is True and r8['goldAdded'] == 500 and r8['c1'] == r8['c0'] + 500
              and r8['keysAdded'] == 2 and r8['k1'] == r8['k0'] + 2 and r8['chest'] == 'master' and r8['placed'] is True and r8['slot'] == 0 and r8['claimedCount'] == 30, r8)

        # B9 안전망: 상자 4칸 꽉 찬 상태에서 30일 완주 → 날아가지 않고 즉시 개봉
        r9 = pg.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(30); S.save.attendance.claimed=Array.from({length:29},(_,i)=>i+1); S.save.attendance.claimDate=''; S.save.attendance.last='';
          S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
          const opened0=S.save.chests.opened||0; const c0=S.save.coins; const k0=S.save.keys; const r=S.attendance.claim('day');
          return { ok:r.ok, placed:r.placed, direct:r.direct, openedOk: !!(r.opened && r.opened.ok), openedType: r.opened && r.opened.type,
            slotsAfter:S.save.chests.slots.map(c=>c&&c.type), slotsStill4:S.save.chests.slots.every(c=>c&&c.type==='wood'),
            openedDelta:(S.save.chests.opened||0)-opened0, keysDelta:S.save.keys-k0, goldDelta:S.save.coins-c0, rewardCoins: r.opened&&r.opened.coins,
            rewardShards: r.opened&&r.opened.shards ? r.opened.shards.n : 0, claimed30: S.save.attendance.claimed.indexOf(30)>=0 }; }""")
        b9_ok = (r9['ok'] is True and r9['placed'] is False and r9['direct'] is True and r9['openedOk'] is True and r9['openedType'] == 'master'
                 and r9['slotsStill4'] is True and r9['openedDelta'] == 1 and r9['keysDelta'] == 2 and r9['rewardShards'] > 0
                 and r9['goldDelta'] == 500 + (r9['rewardCoins'] or 0) and r9['claimed30'] is True)
        check('B9 안전망 — 상자 4칸 꽉 참 + 30일 마스터 상자 수령 → 유실 0 즉시 개봉(direct) · 개봉 +1 · 🔑+2 · 골드 +500+상자보상(%s) · 슬롯 4칸 유지' % r9['rewardCoins'],
              b9_ok, r9)

        # B10 아직 모자란 일차는 잠김
        r10 = pg.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(0); S.save.attendance.claimDate=''; const r=S.attendance.claim(1); return { ok:r.ok, reason:r.reason, remain:r.remain }; }""")
        check('B10 출석일 미달 — days 0에서 1일차 수령 차단(locked · remain 1)', r10['ok'] is False and r10['reason'] == 'locked' and r10['remain'] == 1, r10)
    except Exception:
        traceback.print_exc()
        check('B 30일 출석 캘린더 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- C. 프리미엄 등급 박스 3종 ----------
    try:
        pg.evaluate("""() => { const S=window.__SR; S.ui.closeBenefit(); S.toMenu(); window.scrollTo(0,0); }""")
        prem = pg.evaluate("() => window.__SR.premium.types()")
        pmap = {t['id']: t for t in prem}
        sums = {t['id']: sum(t['grades'].values()) for t in prem}
        c1_ok = (len(prem) == 3 and [t['id'] for t in prem] == BOX_IDS
                 and pmap['challenger']['grades'] == {'n': 60, 'a': 30, 'r': 10}
                 and pmap['probox']['grades'] == {'a': 20, 'r': 50, 'e': 25, 'l': 5}
                 and pmap['grandmaster']['grades'] == {'e': 50, 'l': 30, 'h': 20}
                 and all(v == 100 for v in sums.values())
                 and pmap['challenger']['name'] == '챌린저 박스' and pmap['probox']['name'] == '프로 박스' and pmap['grandmaster']['name'] == '그랜드 마스터 박스'
                 and pmap['challenger']['img'] == 'assets/chests/box-challenger.webp' and pmap['probox']['img'] == 'assets/chests/box-pro.webp' and pmap['grandmaster']['img'] == 'assets/chests/box-grandmaster.webp'
                 and all(t['premium'] is True and t['inShop'] is False for t in prem))
        check('C1 프리미엄 박스 3종 정의 — 챌린저(일반60·고급30·레어10) · 프로(고급20·레어50·에픽25·전설5) · 그랜드 마스터(에픽50·전설30·히든20) · 합계 100% · 상점 가격표 없음 · 원본 아트',
              c1_ok, {'sums': sums, 'names': [t['name'] for t in prem]})

        # C2 빈 칸 → 상자 칸에 저장(placed)
        c2 = pg.evaluate("""() => { const S=window.__SR; S.save.skins={owned:[],pieces:[],equippedParts:{}}; S.save.chests.slots=[null,null,null,null]; S.save.keys=0;
          const a=S.premium.award('challenger'); return { ok:a.ok, placed:a.placed, slot:a.slot, opened:a.opened, slotType:(S.save.chests.slots[a.slot]||{}).type, owned:S.save.skins.owned.length }; }""")
        check('C2 빈 상자 칸이 있으면 프리미엄 박스 저장 — placed · slot 0 · challenger · 미개봉(owned 0)',
              c2['ok'] is True and c2['placed'] is True and c2['slot'] == 0 and c2['slotType'] == 'challenger' and c2['opened'] is False and c2['owned'] == 0, c2)

        # C3 3종 각각 4파츠 풀세트 100% 확정 (꽉 찬 슬롯 → 즉시 개봉 경로)
        c3 = {}
        for bid in BOX_IDS:
            r = pg.evaluate("""(bid) => { const S=window.__SR; S.save.skins={owned:[],pieces:[],equippedParts:{}};
               S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
               const a=S.premium.award(bid); const rw=a.reward; const ids=(S.save.skins.pieces||[]).slice();
               const sizes={}; const cx=S.skins.catalog();
               return { ok:a.ok, placed:a.placed, opened:a.opened, rwOk: !!(rw&&rw.ok), premium: !!(rw&&rw.premium), exhausted: rw&&rw.exhausted,
                 skinId: rw&&rw.skin?rw.skin.id:null, skinName: rw&&rw.skin?rw.skin.name:null, rarity: rw&&rw.skin?rw.skin.rarity:null, fullSet: rw&&rw.skin?!!rw.skin.fullSet:false,
                 gradeName: rw&&rw.skin?rw.skin.gradeName:null, owned:S.save.skins.owned.slice(), pieces: ids.length, pieceIds: ids,
                 allSameSkin: ids.every(p=>p.split(':')[0]===rw.skin.id), parts: ids.map(p=>p.split(':')[1]).sort().join(','),
                 coinsDelta: rw?rw.coins:null, slotsFull: S.save.chests.slots.every(c=>c&&c.type==='wood') }; }""", bid)
            c3[bid] = r
        allowed = {'challenger': ('n', 'a', 'r'), 'probox': ('a', 'r', 'e', 'l'), 'grandmaster': ('e', 'l', 'h')}
        c3_ok = all(r['ok'] is True and r['opened'] is True and r['rwOk'] is True and r['premium'] is True and r['fullSet'] is True
                    and r['rarity'] in allowed[bid] and len(r['owned']) == 1 and r['owned'][0] == r['skinId'] and r['pieces'] == 4
                    and r['allSameSkin'] is True and r['parts'] == 'body,frame,grip,string' and r['slotsFull'] is True
                    for bid, r in c3.items())
        check('C3 프리미엄 박스 3종 — 미보유 4파츠 풀세트 100% 확정 지급(풀세트 등록 + 4파츠 body·frame·grip·string) · 꽉 찬 슬롯에선 즉시 개봉 · 등급은 박스 허용 등급 안',
              c3_ok, {k: {'skin': v['skinName'], 'rarity': v['rarity'], 'pieces': v['pieces'], 'parts': v['parts'], 'owned': v['owned'], 'grade': v['gradeName']} for k, v in c3.items()})

        # C4 이미 풀세트 다 보유 시 대량 스킬 조각 + 골드 전환
        c4 = pg.evaluate("""() => { const S=window.__SR; S.save.skins={owned:[],pieces:[],equippedParts:{}};
           S.skins.catalog().filter(s=>['e','l','h'].indexOf(s.rarity)>=0).forEach(s=>S.skins.grant(s.id));
           const c0=S.save.coins; const sh0=JSON.parse(JSON.stringify(S.save.skills.shards));
           const r=S.premium.open('grandmaster'); const sh1=S.save.skills.shards; const diff={}; Object.keys(sh1).forEach(k=>{ const d=(sh1[k]||0)-(sh0[k]||0); if(d) diff[k]=d; });
           return { ok:r.ok, exhausted:r.exhausted, coins:r.coins, coinsDelta:S.save.coins-c0, diff, shards:r.shards, skin:r.skin, ex:Object.assign({}, (S.premium.types().find(t=>t.id==='grandmaster').exhausted||{})) } ; }""")
        check('C4 소진 전환 — 그랜드 마스터 박스 등급 풀세트 모두 보유 시 대량 스킬 조각 +%s · 골드 +%s (ex %s)' % (c4['diff'], c4['coinsDelta'], c4['ex']),
              c4['ok'] is True and c4['exhausted'] is True and c4['skin'] is None and c4['coinsDelta'] == c4['ex']['gold']
              and list(c4['diff'].values()) == [c4['ex']['shard']], c4)

        # C5 상점 비매품 — 상점에 프리미엄 박스 구매 버튼 0 · 기존 마스터/선수/레전드 3상자 + 오늘의 상점 6칸 그대로
        pg.evaluate("() => { const S=window.__SR; S.save.profile.level=20; S.save.dailyShop={date:'',topGrade:'',offers:[]}; S.ui.openKeyChest(); }")
        pg.wait_for_timeout(600)
        shop = pg.evaluate("""() => { const ov=document.getElementById('keychest'); const ios=[...ov.querySelectorAll('[data-shop-chest]')].map(b=>b.dataset.shopChest);
           const daily=[...ov.querySelectorAll('#kc-daily-grid .kcd-cell')].length; const txt=ov.innerText; const S=window.__SR;
           const premiumHits=[]; ['챌린저','프로 박스','그랜드 마스터','box-challenger','box-pro','box-grandmaster'].forEach(w=>{ if(txt.indexOf(w)>=0) premiumHits.push(w); });
           const btns=[...ov.querySelectorAll('button')].filter(b=>/챌린저|프로 박스|그랜드 마스터/.test(b.innerText) || /challenger|probox|grandmaster/.test((b.dataset.shopChest||'')+(b.dataset.dailyBuy||'')+(b.dataset.kcKey||''))).length;
           return { ios, daily, premiumHits, btns, price0:S.shop.price('challenger'), price1:S.shop.price('probox'), price2:S.shop.price('grandmaster'),
             shopIds: (window.__SR.chests.types().filter(t=>t.premium).map(t=>t.id)) }; }""")
        check('C5 상점 비매품 — 구매 버튼 [%s] 3상자 유지 · 오늘의 상점 %d칸 · 프리미엄 박스 문구/버튼 0 · shop.price 0/0/0' % (','.join(shop['ios']), shop['daily']),
              shop['ios'] == ['master', 'pro', 'legend'] and shop['daily'] == 6 and shop['premiumHits'] == [] and shop['btns'] == 0
              and shop['price0'] == 0 and shop['price1'] == 0 and shop['price2'] == 0, shop)
        pg.evaluate("() => window.__SR.ui.closeKeyChest()")
        pg.wait_for_timeout(250)

        # C6 리그별 잭팟 드롭 확률표 0 / 0.6 / 0.9 / 1.0 / 1.0 + 구성
        tbl = pg.evaluate("() => window.__SR.premium.dropTables()")
        totals = [t['totalPct'] for t in tbl]
        rows = {t['arena']: {r['id']: r['pct'] for r in t['rows']} for t in tbl}
        c6_ok = (totals == [0, 0.6, 0.9, 1.0, 1.0] and rows['d'] == {} and rows['c'] == {'challenger': 0.6}
                 and rows['b'] == {'challenger': 0.6, 'probox': 0.3}
                 and rows['m'] == {'challenger': 0.6, 'probox': 0.3, 'grandmaster': 0.1} and rows['p'] == rows['m'])
        check('C6 리그별 프리미엄 박스 드롭표 — D조 0% 잠김 · C조 0.6%(챌린저) · B~A조 0.9%(+프로 0.3) · 자강조·선수 1.0%(+그랜드 마스터 0.1)',
              c6_ok, {'totals': totals, 'rows': rows})

        # C7 몬테카를로 실측 (아레나별 60000회) — 0 / 0.6 / 0.9 / 1.0% · 자강조 세부 0.6/0.3/0.1
        mc = pg.evaluate("""() => { const S=window.__SR; const out={}; const N=60000;
           for (let i=0;i<5;i++) { let s=(1234567+i*7919)>>>0; const rng=()=>{ s=(Math.imul(s,1664525)+1013904223)>>>0; return s/4294967296; };
             let hit=0; const by={}; for (let k=0;k<N;k++) { const r=S.premium.roll(i, rng); if (r.hit) { hit++; by[r.id]=(by[r.id]||0)+1; } }
             out[i]={ pct:+(hit/N*100).toFixed(3), by }; } return out; }""")
        cm = mc['1']['pct']; cb = mc['2']['pct']; cmm = mc['3']['pct']; cp = mc['4']['pct']
        by3 = mc['3']['by']
        c7_ok = (mc['0']['pct'] == 0 and 0.45 <= cm <= 0.75 and 0.72 <= cb <= 1.08 and 0.82 <= cmm <= 1.18 and 0.82 <= cp <= 1.18
                 and 0.48 <= by3.get('challenger', 0) / 600 and 0.22 <= by3.get('probox', 0) / 600 and 0.05 <= by3.get('grandmaster', 0) / 600)
        check('C7 드롭 확률 실측 6만회/리그 — D %.2f%% · C %.2f%% · B~A %.2f%% · 자강 %.2f%% · 선수 %.2f%% (자강 구성 챌린저 %.2f/프로 %.2f/그랜드마스터 %.2f)' % (
            mc['0']['pct'], cm, cb, cmm, cp, by3.get('challenger', 0) / 600, by3.get('probox', 0) / 600, by3.get('grandmaster', 0) / 600), c7_ok, mc)

        # C8 실제 시합 승리 경로 premium.winDrop — 리그별 히트/미스 + 슬롯 저장/즉시 개봉
        w = pg.evaluate("""() => { const S=window.__SR; const out={};
           S.save.skins={owned:[],pieces:[],equippedParts:{}}; S.save.chests.slots=[null,null,null,null];
           S.setTrophy(150); S.setUnlockedLeague(0); out.d_rng0 = S.premium.winDrop(()=>0.00001);
           S.setTrophy(400); S.setUnlockedLeague(1); out.c_miss = S.premium.winDrop(()=>0.5);
           out.c_hit = (()=>{ const r=S.premium.winDrop(()=>0.001); return r ? { id:r.id, placed:r.placed, slot:r.slot, opened:r.opened, slotType: S.save.chests.slots[r.slot] && S.save.chests.slots[r.slot].type } : null; })();
           S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
           S.setTrophy(1500); out.m_gm = (()=>{ const own0=S.save.skins.owned.length; const r=S.premium.winDrop(()=>0.0095); return r ? { id:r.id, placed:r.placed, opened:r.opened, rwOk: !!(r.reward&&r.reward.ok), skinId:r.reward&&r.reward.skin?r.reward.skin.id:null, ownedDelta: S.save.skins.owned.length-own0, parts: S.save.skins.pieces.length } : null; })();
           S.setTrophy(900); out.b_pro = (()=>{ const r=S.premium.winDrop(()=>0.008); return r ? { id:r.id } : null; })();
           return out; }""")
        c8_ok = (w['d_rng0'] is None and w['c_miss'] is None and w['c_hit'] and w['c_hit']['id'] == 'challenger' and w['c_hit']['placed'] is True
                 and w['c_hit']['slotType'] == 'challenger' and w['m_gm'] and w['m_gm']['id'] == 'grandmaster' and w['m_gm']['opened'] is True
                 and w['m_gm']['rwOk'] is True and w['m_gm']['ownedDelta'] == 1 and w['m_gm']['parts'] == 4 and w['b_pro'] and w['b_pro']['id'] == 'probox')
        check('C8 시합 승리 잭팟 경로(premium.winDrop) — D조 0%(미스) · C조 히트→챌린저 빈 칸 저장 · 자강조 그랜드 마스터 히트→4칸 꽉 참 즉시 개봉(풀세트 4파츠) · B~A조 프로 박스',
              c8_ok, w)

        # C9 프리미엄 박스 개봉 연출 + 풀세트 보상 카드 + 캡처
        pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.save.skins={owned:[],pieces:[],equippedParts:{}};
           S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
           S.save.chests.unlocking=-1; const a=S.premium.award('grandmaster'); window.__rw = a.reward; S.ui.showChestReward(a.reward); }""")
        pg.wait_for_timeout(500)
        st0 = pg.evaluate("() => window.__SR.ui.chestState()")
        taps = st0['taps'] if st0.get('taps') else 3
        for i in range(taps):
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(230 if i < taps - 1 else 620)
        pg.wait_for_timeout(750)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(900)
        cap(pg, os.path.join(OUT, 'v12893-premium-box-390.png'))
        c9 = pg.evaluate("""() => { const S=window.__SR; const st=S.ui.chestState(); const cards=[...document.querySelectorAll('#chest-rewards .cr-card')].map(e=>e.innerText.replace(/\\s+/g,' ').trim());
           const img=document.getElementById('co-img'); const card=document.querySelector('#chestopen .chest-card');
           return { open: st.open, stage: st.stage, cardIdx: st.cardIdx, cardsTotal: st.cardsTotal, grade: st.grade, hi: st.hi,
             title: (document.getElementById('chest-title')||{}).textContent||'', imgSrc: img?img.getAttribute('src'):'', imgW: img?img.naturalWidth:0,
             cardCls: card?card.className:'', summary: (document.getElementById('co-summary')||{}).innerText.replace(/\\s+/g,' ').trim(), cards,
             premiumCls: !!(card && card.classList.contains('premium')),
             hasPremText: cards.some(t=>/4파츠 풀세트 확정 획득/.test(t)), hasNew: cards.some(t=>/NEW!/.test(t)) }; }""")
        check('C9 프리미엄 박스 개봉 연출 — 타이틀 "%s" · 원본 아트(box-grandmaster.webp %s px) · 풀세트 확정 카드 "%s" · 요약 "%s" · premium 클래스' % (
            c9['title'][:16], c9['imgW'], (c9['cards'][0] if c9['cards'] else '')[:46], c9['summary'][:24]),
              c9['open'] is True and c9['stage'] == 3 and c9['cardIdx'] == 1 and c9['cardsTotal'] == 1 and '그랜드 마스터 박스' in c9['title']
              and 'box-grandmaster.webp' in c9['imgSrc'] and c9['imgW'] > 100 and c9['premiumCls'] is True and c9['hasPremText'] is True and c9['hasNew'] is True
              and c9['grade'] in ('e', 'l', 'h'), c9)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(300)
    except Exception:
        traceback.print_exc()
        check('C 프리미엄 박스 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- D. 트로피 로드 100~5,000 · 해금 배지 · 그랜드 마스터 보상 ----------
    try:
        rows = pg.evaluate("() => window.__SR.trophyRoad()")
        trs = [r['trophy'] for r in rows]
        exp_trs = [100, 200, 300, 400, 500, 600, 700, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
        rmap = {r['id']: r for r in rows}
        def parts(r):
            return [(p['icon'], p['text']) for p in r['parts']]
        d1_checks = {
            'tr100': rmap['tr100']['gold'] == 100 and rmap['tr100']['chest'] is None,
            'tr200': rmap['tr200']['gold'] == 150,
            'tr300': rmap['tr300']['chest'] == 'rare',
            'tr400': rmap['tr400']['gold'] == 150,
            'tr500': rmap['tr500']['gold'] == 200,
            'tr600': rmap['tr600']['chest'] == 'challenger' and rmap['tr600']['premium'] is True,
            'tr700': rmap['tr700']['chest'] == 'epic' and rmap['tr700']['keys'] == 1,
            'tr800': rmap['tr800']['gold'] == 250,
            'tr1000': rmap['tr1000']['gold'] == 300,
            'tr1200': rmap['tr1200']['chest'] == 'probox' and rmap['tr1200']['keys'] == 1,
            'tr1400': rmap['tr1400']['gold'] == 400,
            'tr1600': rmap['tr1600']['gold'] == 500,
            'tr1800': rmap['tr1800']['chest'] == 'pro' and rmap['tr1800']['keys'] == 2,
            'tr2000': rmap['tr2000']['chest'] == 'legend' and rmap['tr2000']['keys'] == 2,
            'tr2500': rmap['tr2500']['gold'] == 600 and rmap['tr2500']['chest'] == 'pro',
            'tr3000': rmap['tr3000']['chest'] == 'grandmaster' and rmap['tr3000']['keys'] == 3 and rmap['tr3000']['title'] and rmap['tr3000']['title']['name'] == '그랜드 마스터',
            'tr3500': rmap['tr3500']['gold'] == 800 and rmap['tr3500']['chest'] == 'epic',
            'tr4000': rmap['tr4000']['chest'] == 'probox' and rmap['tr4000']['keys'] == 3,
            'tr4500': rmap['tr4500']['gold'] == 1000 and rmap['tr4500']['chest'] == 'legend',
            'tr5000': rmap['tr5000']['chest'] == 'grandmaster' and rmap['tr5000']['keys'] == 5 and rmap['tr5000']['gold'] == 2000 and rmap['tr5000']['title'] and rmap['tr5000']['title']['gold'] is True,
        }
        check('D1 트로피 로드 100~5,000 구간 20개 · 보상 개편 일치(600 챌린저 · 700 에픽+🔑1 · 1200 프로+🔑1 · 1800 선수+🔑2 · 2000 레전드+🔑2 · 2500 600G+선수 · 3000 그랜드마스터+🔑3+칭호 · 3500 800G+에픽 · 4000 프로+🔑3 · 4500 1000G+레전드 · 5000 그랜드마스터+🔑5+2000G+최종 황금 칭호)',
              trs == exp_trs and all(d1_checks.values()), {'trs': trs, 'bad': [k for k, v in d1_checks.items() if not v]})

        # D2 모달 렌더 — 리그 헤더 6개(그랜드 마스터 3,000~5,000 포함) + 🔓 해금 상자·라켓 등급 배지 6개
        pg.evaluate("""() => { const S=window.__SR; S.setTrophy(5200); S.setUnlockedLeague(4); S.ui.openTrophyRoad('here'); }""")
        pg.wait_for_timeout(600)
        tro = pg.evaluate("""() => { const tr=document.getElementById('tro-road'); const card=document.querySelector('#trophyroad .tr-card');
           const lgs=[...tr.querySelectorAll('.tr-league')].map(e=>({id:e.dataset.league, txt:e.innerText.replace(/\\s+/g,' ').trim()}));
           const uns=[...tr.querySelectorAll('.tr-unlock')].map(e=>({id:e.dataset.unlock, txt:e.innerText.replace(/\\s+/g,' ').trim(), ov:e.scrollWidth>e.clientWidth+1}));
           const nodes=[...tr.querySelectorAll('.tr-node')].map(n=>({id:n.dataset.node, cls:n.className, txt:n.innerText.replace(/\\s+/g,' ').trim(), ov:n.querySelector('.tr-card2').scrollWidth>n.querySelector('.tr-card2').clientWidth+1, chip:n.querySelector('.tr-chip')?n.querySelector('.tr-chip').className:'' }));
           return { lgs, uns, nodes, trackSW:tr.scrollWidth, trackCW:tr.clientWidth, cardSW:card.scrollWidth, cardCW:card.clientWidth }; }""")
        lg_ids = [l['id'] for l in tro['lgs']]
        uns = {u['id']: u for u in tro['uns']}
        nmap = {n['id']: n for n in tro['nodes']}
        d2_ok = (lg_ids == ['d', 'c', 'b', 'm', 'p', 'gm']
                 and any('그랜드 마스터' in l['txt'] and '3,000~5,000' in l['txt'] for l in tro['lgs'] if l['id'] == 'gm')
                 and len(tro['uns']) == 6 and all('해금 상자 · 라켓 등급' in u['txt'] for u in tro['uns'])
                 and '일반 · 레어 상자' in uns['d']['txt'] and '0%' in uns['d']['txt']
                 and '에픽 상자 해금' in uns['c']['txt'] and '챌린저 박스 0.6%' in uns['c']['txt']
                 and '마스터 상자 해금' in uns['b']['txt'] and '프로 박스 0.3%' in uns['b']['txt']
                 and '선수 · 레전드 상자 해금' in uns['m']['txt'] and '그랜드 마스터 박스 0.1%' in uns['m']['txt']
                 and '히든 스킨' in uns['m']['txt'] and '잭팟 합계 1.0%' in uns['gm']['txt']
                 and len(tro['nodes']) == 20
                 and all('그랜드 마스터 박스' in nmap['tr3000']['txt'] and '그랜드 마스터' in nmap['tr3000']['txt'] and 'MAX' not in nmap['tr3000']['txt'] for _ in [0])
                 and 'MAX' in nmap['tr5000']['txt'] and '그랜드 마스터 박스' in nmap['tr5000']['txt'] and '최종 황금 칭호' in nmap['tr5000']['txt'] and '2,000G' in nmap['tr5000']['txt']
                 and not any(u['ov'] for u in tro['uns']) and not any(n['ov'] for n in tro['nodes'])
                 and tro['trackSW'] <= tro['trackCW'] + 1 and tro['cardSW'] <= tro['cardCW'] + 1)
        check('D2 트로피 로드 모달 — 리그 헤더 6개(D·C·B~A·자강·선수·그랜드 마스터 3,000~5,000) · 🔓 해금 상자·라켓 등급 배지 6개(0%→0.6→0.3→0.1→1.0%) · 20노드 · 3,000/5,000 그랜드 마스터 박스+칭호 · MAX · 넘침 0',
              d2_ok, {'lg': lg_ids, 'uns': {k: v['txt'][:60] for k, v in uns.items()}, 'n3000': nmap['tr3000']['txt'][:70], 'n5000': nmap['tr5000']['txt'][:80], 'nodes': len(tro['nodes'])})

        # D3 캡처: 그랜드 마스터 구간(해금 배지 + 5,000)이 보이게 스크롤
        pg.evaluate("""() => { const tr=document.getElementById('tro-road'); const gm=tr.querySelector('.tr-league.tr-gm'); if (gm) tr.scrollTop = Math.max(0, gm.offsetTop - 4); }""")
        pg.wait_for_timeout(400)
        cap(pg, os.path.join(OUT, 'v12893-trophy-road-5000-390.png'))
        vis = pg.evaluate("""() => { const tr=document.getElementById('tro-road'); const r=tr.getBoundingClientRect(); const g=tr.querySelector('.tr-league.tr-gm').getBoundingClientRect(); const n5=tr.querySelector('[data-node="tr5000"]').getBoundingClientRect(); return { gmTop:Math.round(g.top-r.top), n5000Top:Math.round(n5.top-r.top), n5000Bottom:Math.round(n5.bottom-r.top), trackH:Math.round(r.height), scrollTop:Math.round(tr.scrollTop) }; }""")
        check('D3 트로피 로드 캡처 — 그랜드 마스터 해금 배지·5,000 노드가 화면 안(gm %dpx · 5000 %d~%dpx / track %dpx)' % (vis['gmTop'], vis['n5000Top'], vis['n5000Bottom'], vis['trackH']),
              0 <= vis['gmTop'] and vis['n5000Top'] >= 0 and vis['n5000Bottom'] <= vis['trackH'], vis)
        pg.evaluate("() => window.__SR.ui.closeTrophyRoad()")

        # D4 수령 로직 — 100G + fxCoinFly · 600 챌린저 박스 · 1200 프로 박스 · 3000 그랜드 마스터+🔑3+칭호 · 5000 그랜드 마스터+🔑5+2000G+최종 황금 칭호
        pg.evaluate("""() => { const S=window.__SR; S.save.trophyRoad={claimed:[]}; S.save.skins={owned:[],pieces:[],equippedParts:{}};
           S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; S.setTrophy(100); S.setUnlockedLeague(4); S.ui.openTrophyRoad('here'); }""")
        pg.wait_for_timeout(500)
        r100 = pg.evaluate("""() => { const S=window.__SR; const c0=S.save.coins; const fly0=document.querySelectorAll('#coin-fly .cf-coin').length; S.ui.claimTrophyRoadTap('tr100');
           return { c0, c1:S.save.coins, fly: document.querySelectorAll('#coin-fly .cf-coin').length - fly0, toast:(document.getElementById('toast')||{}).textContent||'', claimed:S.save.trophyRoad.claimed.slice() }; }""")
        check('D4 100 트로피 보상 수령 — 🪙 +100(%d→%d) · fxCoinFly 동전 %d개 · 수령 기록' % (r100['c0'], r100['c1'], r100['fly']),
              r100['c1'] == r100['c0'] + 100 and r100['fly'] > 0 and r100['claimed'] == ['tr100'] and '+100G' in r100['toast'], r100)

        r600 = pg.evaluate("""() => { const S=window.__SR; S.setTrophy(600); const o0=S.save.skins.owned.length; const r=S.claimTrophyRoad('tr600'); return { ok:r.ok, premium:r.premium, chest:r.chest, direct:r.direct, rwOk: !!(r.reward&&r.reward.ok), rwPrem: !!(r.reward&&r.reward.premium), skin: r.reward&&r.reward.skin?r.reward.skin.id:null, rarity: r.reward&&r.reward.skin?r.reward.skin.rarity:null, ownedDelta:S.save.skins.owned.length-o0, text:r.text, claimed:S.save.trophyRoad.claimed.slice() }; }""")
        check('D5 600 트로피 보상 — 🥉 챌린저 박스 즉시 개봉 · 4파츠 풀세트 확정(일반/고급/레어) · "%s"' % r600['text'],
              r600['ok'] is True and r600['premium'] is True and r600['chest'] == 'challenger' and r600['direct'] is True and r600['rwOk'] is True
              and r600['rwPrem'] is True and r600['rarity'] in ('n', 'a', 'r') and r600['ownedDelta'] == 1 and r600['skin'] is not None and '챌린저 박스' in r600['text'], r600)

        r1200 = pg.evaluate("""() => { const S=window.__SR; S.setTrophy(1200); const k0=S.save.keys; const r=S.claimTrophyRoad('tr1200'); return { ok:r.ok, keys:r.keys, k0, k1:S.save.keys, chest:r.chest, rwPrem: !!(r.reward&&r.reward.premium), rwOk: !!(r.reward&&r.reward.ok), rarity: r.reward&&r.reward.skin?r.reward.skin.rarity:null, exhausted: r.reward&&r.reward.exhausted }; }""")
        check('D6 1,200 트로피 보상 — 🥈 프로 박스 즉시 개봉 + 🔑+1(%d→%d) · 고급/레어/에픽/전설 풀세트' % (r1200['k0'], r1200['k1']),
              r1200['ok'] is True and r1200['keys'] == 1 and r1200['k1'] == r1200['k0'] + 1 and r1200['chest'] == 'probox' and r1200['rwPrem'] is True and r1200['rwOk'] is True
              and (r1200['rarity'] in ('a', 'r', 'e', 'l') or r1200['exhausted'] is True), r1200)

        r3000 = pg.evaluate("""() => { const S=window.__SR; S.setTrophy(3000); const k0=S.save.keys; const t0=S.boss.state().titles.length; const r=S.claimTrophyRoad('tr3000');
           return { ok:r.ok, keys:r.keys, k1:S.save.keys, k0, chest:r.chest, rwPrem: !!(r.reward&&r.reward.premium), rwOk: !!(r.reward&&r.reward.ok), title:r.title, titles:S.boss.state().titles, t0, text:r.text }; }""")
        tnames = [t['name'] for t in r3000['titles']]
        check('D7 3,000 트로피 보상 — 👑 그랜드 마스터 박스 + 🔑+3 · 칭호 "%s" 지급 · "%s"' % (tnames, r3000['text']),
              r3000['ok'] is True and r3000['keys'] == 3 and r3000['k1'] == r3000['k0'] + 3 and r3000['chest'] == 'grandmaster' and r3000['rwPrem'] is True and r3000['rwOk'] is True
              and '그랜드 마스터' in tnames and '그랜드 마스터 박스' in r3000['text'], r3000)

        r5000 = pg.evaluate("""() => { const S=window.__SR; S.setTrophy(5000); const k0=S.save.keys; const c0=S.save.coins; const r=S.claimTrophyRoad('tr5000');
           const r2=S.claimTrophyRoad('tr5000');
           return { ok:r.ok, keys:r.keys, k1:S.save.keys, k0, gold:r.gold, c0, c1:S.save.coins, chest:r.chest, rwPrem: !!(r.reward&&r.reward.premium), rwOk: !!(r.reward&&r.reward.ok), title:r.title, titles:S.boss.state().titles, txt2:r2.ok, reason2:r2.reason, text:r.text }; }""")
        tnames2 = [t['name'] for t in r5000['titles']]
        check('D8 5,000 MAX 트로피 보상 — 👑 그랜드 마스터 박스 + 🔑+5 + 🪙+2,000 + 최종 황금 칭호(골드) · 중복 수령 차단(%s)' % r5000['reason2'],
              r5000['ok'] is True and r5000['keys'] == 5 and r5000['k1'] == r5000['k0'] + 5 and r5000['gold'] == 2000 and r5000['c1'] == r5000['c0'] + 2000
              and r5000['chest'] == 'grandmaster' and r5000['rwPrem'] is True and r5000['rwOk'] is True and '최종 황금 칭호' in tnames2
              and r5000['txt2'] is False and r5000['reason2'] == 'claimed' and '2,000' in r5000['text'], r5000)

        # D9 잠김(미달) + 보스 보상 연계(프리미엄 박스 3종)
        d9 = pg.evaluate("""() => { const S=window.__SR; S.setTrophy(3900); const r1=S.claimTrophyRoad('tr4000');
           const defs=S.boss.defs(); const prem={}; defs.forEach((b,i)=>{ if (b.reward && b.reward.premium) prem[i]={ id:b.reward.premium, text:S.boss.rewardText(b) }; });
           S.save.chests.slots=[null,null,null,null]; S.save.keys=0; const g0=S.boss.grantReward(0);
           S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
           const g2=S.boss.grantReward(2); const g4=S.boss.grantReward(4);
           return { r1ok:r1.ok, r1reason:r1.reason, prem, g0:{ keys:g0.keys, premium:g0.premium && { ok:g0.premium.ok, type:g0.premium.type, placed:g0.premium.placed, slot:g0.premium.slot } },
             g2:{ keys:g2.keys, premium:g2.premium && { ok:g2.premium.ok, type:g2.premium.type, opened:g2.premium.opened, rwPrem: !!(g2.premium.reward&&g2.premium.reward.premium), rwOk: !!(g2.premium.reward&&g2.premium.reward.ok) } },
             g4:{ keys:g4.keys, premium:g4.premium && { ok:g4.premium.ok, type:g4.premium.type, opened:g4.premium.opened, rwPrem: !!(g4.premium.reward&&g4.premium.reward.premium), rwOk: !!(g4.premium.reward&&g4.premium.reward.ok), title:g4.title && g4.title.name } } }; }""")
        d9_ok = (d9['r1ok'] is False and d9['r1reason'] == 'locked'
                 and d9['prem'].get('0', {}).get('id') == 'challenger' and '챌린저 박스' in d9['prem'].get('0', {}).get('text', '')
                 and d9['prem'].get('2', {}).get('id') == 'probox' and '프로 박스' in d9['prem'].get('2', {}).get('text', '')
                 and d9['prem'].get('4', {}).get('id') == 'grandmaster' and '그랜드 마스터 박스' in d9['prem'].get('4', {}).get('text', '')
                 and d9['g0']['premium'] and d9['g0']['premium']['type'] == 'challenger' and d9['g0']['premium']['placed'] is True
                 and d9['g2']['premium'] and d9['g2']['premium']['type'] == 'probox' and d9['g2']['premium']['opened'] is True and d9['g2']['premium']['rwPrem'] is True
                 and d9['g4']['premium'] and d9['g4']['premium']['type'] == 'grandmaster' and d9['g4']['premium']['opened'] is True and d9['g4']['premium']['rwPrem'] is True and d9['g4']['premium']['title'] == '전설 챔피언')
        check('D9 잠김 보상 차단(3,900에서 4,000 잠김) · 승급 보스 보상 연계 — 네트 마스터(D→C) 🥉 챌린저 박스 · 스매시 헌터(B→A) 🥈 프로 박스 · 전설 챔피언(S조 최종) 👑 그랜드 마스터 박스',
              d9_ok, d9)
        pg.evaluate("() => { const S=window.__SR; S.ui.closeTrophyRoad(); S.ui.closeChestReward && S.ui.closeChestReward(true); }")
        pg.wait_for_timeout(200)
    except Exception:
        traceback.print_exc()
        check('D 트로피 로드 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- E. 결과 화면 프리미엄 잭팟 배너 렌더 ----------
    try:
        resE = pg.evaluate("""() => { const S=window.__SR; S.toMenu();
           const pre = { ok:true, id:'challenger', def:S.premium.types().find(t=>t.id==='challenger'), pct:0.6, totalPct:0.9, placed:true, slot:0, opened:false, reward:null };
           const data = { win:true, online:false, sets:[{me:11,ai:7}], opponent:'테스트 상대', rewardMul:1, perfect:60, bestRally:5, winners:6, miss:2, coins:45, matchCoins:45, bonus:0,
             grade:{name:'A조', color:'#d9a21c'}, gradeName:'A조', rating:1010, ratingDelta:10, racket:S.body().store ? {} : {}, racketName:'파워 77', date:'12. 31.', url:'x', shareText:'x',
             dna:{ total:20, ratio:{smash:0.4,drop:0.2,clear:0.2,drive:0.2}, title:'테스트', titleDesc:'', titleColor:'#fff' },
             level:5, levelFrac:0.2, expGain:30, skinBonus:null, skinName:null, passiveProc:{}, levelUps:[], streak:1, streakKey:0, streakTrophy:0, streakRemain:14, streakEligible:true,
             missionsDone:0, rivalClear:null, rivalNext:null, promo:null, promoOpen:false, promoGain:0, rank:null,
             trophy:{ before:100, after:124, delta:24, arenaBefore:0, arenaAfter:0 }, promoLeague:null, boss:null, challenge:null,
             arena:null, arenaBefore:null, arenaAfter:{ icon:'🥈', name:'C조', color:'#8fa7bb' }, arenaUp:true, leagueUp:false, promoReady:false,
             chest:{ ok:true, type:'wood', def:S.chests.types().find(t=>t.id==='wood'), slot:1 }, premium: pre,
             comboMax:3, comboBonus:0, smash:{ kmh:180, matchBest:180, label:'스매시', type:'smash', comboMax:3, hasReplay:false },
             tactics:{ cleared:[], coins:0, doneToday:0, total:3 } };
           try { S.ui.showResult(data); } catch (e) { return { err: String(e && e.message || e).slice(0, 200) }; }
           const el=document.getElementById('res-premium'); const r=el.getBoundingClientRect();
           return { hidden: el.classList.contains('hidden'), txt: el.innerText.replace(/\\s+/g,' ').trim(), img: el.querySelector('img') ? el.querySelector('img').getAttribute('src') : '', w: Math.round(r.width), h: Math.round(r.height), premiumAttr: el.dataset.premium || '' }; }""")
        check('E1 결과 화면 프리미엄 잭팟 배너 — "%s" · 원본 아트 %s · 카드 %dx%d' % (str(resE.get('txt', ''))[:60], resE.get('img'), resE.get('w', 0), resE.get('h', 0)),
              not resE.get('err') and resE.get('hidden') is False and '잭팟' in resE.get('txt', '') and '챌린저 박스' in resE.get('txt', '')
              and 'box-challenger.webp' in resE.get('img', '') and resE.get('premiumAttr') == 'challenger' and resE.get('w', 0) > 200,
              resE)
        pg.evaluate("() => window.__SR.ui.hideResult()")
    except Exception:
        traceback.print_exc()
        check('E 결과 프리미엄 배너 예외', False, traceback.format_exc()[-300:])

    check('Z8 A 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:5])
    ctxA.close()

    # ============================================================
    # 컨텍스트 S — 320×568
    # ============================================================
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE + '&onboard=0', errsS, dsf=2)
        pgS.wait_for_timeout(1300)
        pgS.evaluate("""() => { const S=window.__SR; S.attendance.reset(); S.attendance.setDays(1); S.ui.openBenefit('attend'); }""")
        pgS.wait_for_timeout(600)
        a320 = pgS.evaluate("""() => { const g=document.querySelector('#bn-attend .att2-grid'); const cs=[...g.querySelectorAll('.att2-cell')];
           const card=document.querySelector('#benefit .benefit-card'); const pane=document.getElementById('bn-attend');
           return { n:cs.length, cols:getComputedStyle(g).gridTemplateColumns.split(' ').length, cellW:Math.round(cs[0].getBoundingClientRect().width),
             ov: cs.filter(c=>c.scrollWidth>c.clientWidth+1).length, cardSW:card.scrollWidth, cardCW:card.clientWidth, innerSW:pane.scrollWidth, innerCW:pane.clientWidth,
             cta: (document.querySelector('#bn-attend .att2-cta')||{}).innerText||'' }; }""")
        check('S1 320×568 출석 캘린더 — 30칸 %d열(칸폭 %dpx) · 칸/카드 가로넘침 0 (%d · %d/%d · %d/%d)' % (a320['cols'], a320['cellW'], a320['ov'], a320['cardSW'], a320['cardCW'], a320['innerSW'], a320['innerCW']),
              a320['n'] == 30 and a320['cols'] == 6 and a320['ov'] == 0 and a320['cardSW'] <= a320['cardCW'] + 1 and a320['innerSW'] <= a320['innerCW'] + 1 and '1일차' in a320['cta'], a320)
        pgS.evaluate("""() => { const S=window.__SR; S.ui.closeBenefit(); S.setTrophy(5200); S.setUnlockedLeague(4); S.ui.openTrophyRoad('here'); }""")
        pgS.wait_for_timeout(600)
        t320 = pgS.evaluate("""() => { const tr=document.getElementById('tro-road'); const card=document.querySelector('#trophyroad .tr-card');
           const gm=tr.querySelector('.tr-league.tr-gm'); const n5=tr.querySelector('[data-node="tr5000"]'); if (gm) tr.scrollTop = Math.max(0, gm.offsetTop - 4);
           return { lgs: tr.querySelectorAll('.tr-league').length, uns: tr.querySelectorAll('.tr-unlock').length, nodes: tr.querySelectorAll('.tr-node').length,
             unlockOv: [...tr.querySelectorAll('.tr-unlock')].filter(e=>e.scrollWidth>e.clientWidth+1).length,
             nodeOv: [...tr.querySelectorAll('.tr-card2')].filter(e=>e.scrollWidth>e.clientWidth+1).length,
             trackSW:tr.scrollWidth, trackCW:tr.clientWidth, cardSW:card.scrollWidth, cardCW:card.clientWidth, has5000: !!n5, hasGm: !!gm }; }""")
        check('S2 320×568 트로피 로드 — 리그 6 · 해금 배지 %d · 노드 %d · 그랜드 마스터/5,000 · 넘침 배지 %d·노드 %d · track %d/%d · card %d/%d' % (
            t320['uns'], t320['nodes'], t320['unlockOv'], t320['nodeOv'], t320['trackSW'], t320['trackCW'], t320['cardSW'], t320['cardCW']),
              t320['lgs'] == 6 and t320['uns'] == 6 and t320['nodes'] == 20 and t320['unlockOv'] == 0 and t320['nodeOv'] == 0 and t320['has5000'] and t320['hasGm']
              and t320['trackSW'] <= t320['trackCW'] + 1 and t320['cardSW'] <= t320['cardCW'] + 1, t320)
        pgS.evaluate("() => window.__SR.ui.closeTrophyRoad()")
        pgS.wait_for_timeout(200)
        # 320 가방 도감 43종
        pgS.evaluate("""() => { const S=window.__SR; S.ui.bagTab='codex'; S.ui.bagFilter='all'; S.ui.showPane('bag'); S.ui.renderBag(); }""")
        pgS.wait_for_timeout(700)
        b320 = pgS.evaluate("""() => { const S=window.__SR; const pane=document.querySelector('.menu-pane[data-pane="bag"]'); const cards=document.querySelectorAll('#bag-skins .bag-skin').length;
           const grid=document.querySelector('#bag-skins .bag-skins'); return { cards, paneSW:pane.scrollWidth, paneCW:pane.clientWidth, gridSW:grid?grid.scrollWidth:0, gridCW:grid?grid.clientWidth:0, head:document.querySelector('#bag-skins .bag-sec-head').innerText.replace(/\\s+/g,' ').trim() }; }""")
        check('S3 320×568 가방 도감 — 43장 · "%s" · 가로넘침 0 (%d/%d)' % (b320['head'][:22], b320['paneSW'], b320['paneCW']),
              b320['cards'] == 43 and '43종 172피스' in b320['head'] and b320['paneSW'] <= b320['paneCW'] + 1 and b320['gridSW'] <= b320['gridCW'] + 1, b320)
        check('S4 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 검증 예외', False, traceback.format_exc()[-300:])

    br.close()

# ============================================================
# 캡처 파일 · 최종
# ============================================================
caps = ['v12893-bag-43skins-390.png', 'v12893-attendance-30d-390.png', 'v12893-trophy-road-5000-390.png', 'v12893-premium-box-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z9 필수 캡처 4장 ≥ 8KB', all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': '1.28.93', 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12893.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
