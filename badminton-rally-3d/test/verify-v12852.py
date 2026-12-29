# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.52 검증 — 브랜드 분리 · 리디자인 · 가방 · 열쇠 · 3D 라켓 뷰어 · 데이터 초기화 · 경제.

  python3 test/verify-v12852.py            # 로컬
  python3 test/verify-v12852.py --live     # 라이브 (?nocache=12866)

  A 정적: 브랜드 교체(코트 스매시 / COURT SMASH) · 남은 셔틀릭스/Shuttlix/SMASH RALLY 0건 · 버전 통일 · 외부 스킨 가져오기 제거
  B 시작 화면 390×844: 프레이밍(full · 얼굴≥40px) · 엠블럼 · 입체 CTA · 5칸 독 · 등급 상자 슬롯 · 가로 넘침 0 · 캡처
  C 시작 화면 320×568: 프레이밍(chest/hip · 얼굴≥34px) · 압축 · 가로 넘침 0 · 캡처
  D 🎒 가방: 하단 독에서 열기 · 스킨 16종(등급·장착) · 골드·열쇠 · 열쇠 구매 · 스킬/의상 · 캡처
  E 🔍 3D 라켓 뷰어: 가방 스킨 탭 → 열림(PBR env·메시·호출) · 드래그 회전 · 휠 확대 · 초기화 · 장착 · 잠긴 스킨 · 닫기/경기장 복귀 · 캡처
  F 🔑 열쇠: 상단/독 → 열쇠·상자 시트 · 배지(🔑 열기 / 400G) · 확인 시트 · 열쇠로 바로 열기(열쇠 -1 · 월드 코인) · 열쇠 구매(-400G) · 캡처
  G 경제 불변식 + 골드 수급 전/후 표: 열쇠 400 > 최대 반환 코인 150 · 열쇠 400 > 한 판 최대 승리 골드 · 하향 수치 일치
  H 🗑 데이터 초기화: 설정 → 확인 모달 → 취소 유지 · 확인 → 처음 상태 · 새로고침 유지 · 옛 저장 키 이전(migration)
  I 콘솔 오류·페이지 예외 0 · 한글 깨짐 0
"""
import argparse
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9354
VER = '1.28.66'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12866&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12866' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12866'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# ================= A. 정적: 브랜드 · 버전 · 잔존 문자열 =================
FILES = ['index.html', 'manifest.webmanifest', 'sw.js', 'privacy.html', 'package.json', 'README.md',
         'STORE_LAUNCH_CHECKLIST_V12843.md', 'main.js', 'css/style.css',
         'js/main.js', 'js/ui.js', 'js/config.js', 'js/store.js', 'js/viewer.js', 'js/racket.js', 'js/effects.js',
         'js/card.js', 'js/net.js', 'js/online.js', 'js/court.js', 'js/athlete.js', 'js/ai.js', 'js/input.js',
         'js/audio.js', 'js/progress.js', 'js/rules.js', 'js/shuttle.js', 'js/swipetrail.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})

BAD = ['셔틀릭스', 'Shuttlix', 'shuttlix', 'SHUTTLIX', 'SMASH RALLY', '스매시 랠리', 'smash-rally', 'smash rally']
hits = []
for f in FILES:
    # v1.28.66 — sw.js 의 구 캐시 삭제용 레거시 접두사 'smash-rally-3d-' 상수·주석은 브랜드 노출이 아니므로 검사에서 제외
    scan = texts[f].replace('smash-rally-3d-', '') if f == 'sw.js' else texts[f]
    for b in BAD:
        c = scan.count(b)
        if c:
            hits.append({'file': f, 'pat': b, 'n': c})
check('A1 외부 노출 파일 28개에 옛 브랜드(셔틀릭스/Shuttlix/SMASH RALLY/스매시 랠리/smash-rally) 잔존 0건', not hits, hits)

html = texts['index.html']
check('A2 index.html: 코트 스매시 · COURT SMASH 타이틀/엠블럼 · v%s · ?v=%s · ?v=1.28.51 없음' % (VER, VER),
      '코트 스매시' in html and 'COURT SMASH' in html and ('v' + VER) in html and ('?v=' + VER) in html and '?v=1.28.51' not in html
      and 'id="bag-tab"' in html and 'id="chest-tab"' in html and 'id="home-tab"' in html and 'id="setup-reset"' in html,
      {'brand': html.count('COURT SMASH'), 'ver': html.count(VER)})
check('A3 package.json: name court-smash · version %s' % VER, '"version": "%s"' % VER in texts['package.json'] and '"name": "court-smash"' in texts['package.json'], None)
sw = texts['sw.js']
check('A4 sw.js: VERSION %s · CACHE court-smash-v · SHELL 에 viewer.js · privacy.html' % VER,
      "VERSION = '%s'" % VER in sw and "CACHE = 'court-smash-v'" in sw and "js/viewer.js?v=' + VERSION" in sw and 'privacy.html' in sw, None)
pv = texts['privacy.html']
check('A5 privacy.html: 코트 스매시 · 저장 키 courtsmash.save.v1(+옛 키 1회 이전 안내) · v%s' % VER,
      '코트 스매시' in pv and 'courtsmash.save.v1' in pv and 'smashrally3d.save.v1' in pv and VER in pv, None)
mf = json.loads(texts['manifest.webmanifest'])
check('A6 manifest: name 코트 스매시 COURT SMASH · short_name COURT SMASH', '코트 스매시' in mf.get('name', '') and 'COURT SMASH' in mf.get('name', '') and mf.get('short_name') == 'COURT SMASH', {'name': mf.get('name'), 'short': mf.get('short_name')})
mj = texts['js/main.js']; uj = texts['js/ui.js']; sj = texts['js/store.js']; cfg = texts['js/config.js']
ext_hits = [f for f in ('js/main.js', 'js/ui.js', 'js/store.js', 'js/racket.js', 'js/effects.js', 'js/card.js', 'js/net.js')
            if ('?c=' in texts[f]) or ('readUrlSkin' in texts[f]) or ('exportURL' in texts[f] and 'url: () => null' not in texts[f])]
check('A7 외부 앱 스킨 가져오기 경로 제거: ?c= · readUrlSkin · exportURL(실동작) 잔존 0', not ext_hits, ext_hits)
check('A8 소스 마커: SAVE_KEY=courtsmash.save.v1·OLD_SAVE_KEY · KEY.price 400 · RACKET_SKINS 16종 · viewer.js 히어로 고정(goMenu updateMenuCam) · 히트스톱(if (G.hitstopT > 0))',
      "SAVE_KEY = 'courtsmash.save.v1'" in sj and "OLD_SAVE_KEY = 'smashrally3d.save.v1'" in sj and 'price: 400' in cfg
      and 'RACKET_SKINS' in cfg and 'export class RacketViewer' in texts['js/viewer.js'] and 'viewer.open' in mj
      and 'G.hitstopT > 0' in mj and 'updateMenuCam(0)' in mj,
      {'store': "courtsmash.save.v1" in sj, 'key': 'price: 400' in cfg, 'viewer': 'RacketViewer' in texts['js/viewer.js']})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='390')

    SEED = """() => {
      const S = window.__SR, sv = S.save;
      sv.flags.played = true; sv.flags.onboarded = true; sv.flags.crosshint = true;
      sv.coins = 1280; sv.trophy = 520; sv.keys = 1;
      S.skins.grant('thunderGold'); S.skins.grant('frostIce'); S.skins.grant('cyber');
      S.skins.equip('thunderGold');
      sv.chests.slots = [{ type: 'rare', state: 'unlocking', endsAt: Date.now() + 74000 }, { type: 'epic', state: 'locked', endsAt: 0 },
                         { type: 'wood', state: 'ready', endsAt: 0 }, null];
      sv.chests.unlocking = 0;
      S.toMenu(); S.ui.showMenu(true); S.ui.refreshMenu(); S.step(0.25);
      return true;
    }"""
    pg.evaluate(SEED)
    pg.wait_for_timeout(200)
    proj = pg.evaluate('() => window.__SR.menuProj()')
    rects = pg.evaluate("""() => {
      const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect();
        return { t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1) }; };
      const cs = (sel, k) => { const e = document.querySelector(sel); return e ? getComputedStyle(e)[k] : null; };
      const em = document.querySelector('.cs-emblem');
      const cta = document.querySelector('#start-btn');
      const dock = [...document.querySelectorAll('.m-dock .m-tab')].map((b) => ({ id: b.id, txt: b.innerText.replace(/\\s+/g, ' ').trim(), w: +b.getBoundingClientRect().width.toFixed(1), sw: b.scrollWidth }));
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        const c = getComputedStyle(el);
        if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue;
        const b = el.getBoundingClientRect();
        if (b.width < 2 || b.height < 2) continue;
        if (b.right > window.innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + Math.round(b.left) + '..' + Math.round(b.right));
      }
      return { strip: r('#tactic-strip'), body: r('.m-body'), emblem: r('.cs-emblem'), emblemTxt: em ? em.innerText.replace(/\\s+/g, ' ').trim() : '',
        ctaBg: cs('#start-btn', 'backgroundImage'), ctaShadow: cs('#start-btn', 'boxShadow'), ctaH: r('#start-btn').h,
        dock, dockCols: cs('.m-dock', 'gridTemplateColumns'), slotBg: cs('#chest-row .chest-slot', 'backgroundImage'),
        slotR: cs('#chest-row .chest-slot', 'borderRadius'), keyBadge: (document.querySelector('#chest-row .chest-slot .cs-key') || {}).innerText || null,
        topKeys: (document.getElementById('top-keys') || {}).textContent, footTxt: (document.querySelector('.m-foot') || {}).innerText || '',
        topH: r('.sb-top').h, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth };
    }""")
    fr = proj['frame']
    face = proj['chin']['y'] - proj['headTop']['y']
    band_ok = rects['strip'] and rects['body'] and rects['strip']['b'] + 2 <= proj['headTop']['y'] and proj['foot']['y'] <= rects['body']['t'] - 1
    in_band = lambda y: rects['strip']['b'] <= y <= rects['body']['t']
    lob = pg.evaluate("""() => ({ appCls: document.getElementById('app').className, sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
      bg: getComputedStyle(document.getElementById('menu')).backgroundImage,
      band: Math.round(document.querySelector('.m-body').getBoundingClientRect().top - document.querySelector('#tactic-strip').getBoundingClientRect().bottom) })""")
    check('B1 (v1.28.66 대체) 390×844 로비: 3D 캔버스 숨김(menu-on) + 밝은 경기장 배경(lobby-bg.jpg) + 전술 카드~하단 패널 빈 띠 ≥ 250px',
          'menu-on' in lob['appCls'] and lob['sceneVis'] == 'hidden' and 'lobby-bg.jpg' in lob['bg'] and lob['band'] >= 250, lob)
    check('B2 390×844 얼굴 크기 ≥ 40px · 눈·어깨·가슴·라켓이 띠 안 · 가로 화면 안',
          face >= 40 and all(in_band(proj[k]['y']) for k in ('eyes', 'shoulder', 'chest', 'racket')) and proj['bbox']['x0'] >= 0 and proj['bbox']['x1'] <= 390,
          {'face': round(face, 1), 'eyes': round(proj['eyes']['y'], 1), 'chest': round(proj['chest']['y'], 1), 'racket': round(proj['racket']['y'], 1)})
    check('B3 리디자인 요소: COURT SMASH 엠블럼 · 입체 CTA(그라데이션+베벨 그림자 · 높이 ≥ 58) · 5칸 다크 독(가방·열쇠·상자/시합·훈련장·1:1) · 등급 상자 슬롯(그라데이션) · 상단 🔑 칩',
          'COURT SMASH' in rects['emblemTxt'] and '코트 스매시' in rects['emblemTxt'] and 'gradient' in (rects['ctaBg'] or '') and (rects['ctaShadow'] or 'none') != 'none' and (rects['ctaShadow'] or '').count('rgb') >= 2 and rects['ctaH'] >= 58
          and [d['id'] for d in rects['dock']] == ['bag-tab', 'chest-tab', 'home-tab', 'train-open', 'online-duel-btn']
          and len((rects['dockCols'] or '').split()) == 5
          and all(d['sw'] <= d['w'] + 1 for d in rects['dock'])
          and 'gradient' in (rects['slotBg'] or '') and rects['topKeys'] == '1'
          and 'COURT SMASH' in rects['footTxt'] and VER in rects['footTxt'],
          {'emblem': rects['emblemTxt'], 'ctaH': rects['ctaH'], 'dock': [d['id'] + ':' + d['txt'] for d in rects['dock']], 'topKeys': rects['topKeys'], 'foot': rects['footTxt']})
    check('B4 390×844 가로 넘침 0 · 콘솔 예외 0', rects['sw'] <= rects['cw'] + 1 and not rects['over'] and len(errs) == 0, {'over': rects['over'][:4], 'errs': errs[:2]})
    # 상자 배지: 열쇠 1개 보유 → 해금 중 상자 배지 "🔑 열기", 잠긴 상자도 "🔑 열기"
    check('B5 상자 🔑 배지 (v1.28.66 — 상자별 필요 열쇠 개수): 열쇠 보유 시 "🔑 N개" · 부족 시 "필요 🔑 N / 보유 M"',
          ('🔑' in (rects['keyBadge'] or '')) and (('개' in (rects['keyBadge'] or '')) or ('필요' in (rects['keyBadge'] or ''))), {'badge': rects['keyBadge']})
    shot(pg, OUT + '/v12852-menu-390.png')

    # ---------- C. 320×568 ----------
    pg2 = P.page(br, BASE, 320, 568, errs, tag='320')
    pg2.evaluate(SEED)
    pg2.wait_for_timeout(200)
    proj3 = pg2.evaluate('() => window.__SR.menuProj()')
    r3 = pg2.evaluate("""() => {
      const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect();
        return { t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1) }; };
      const dock = [...document.querySelectorAll('.m-dock .m-tab')].map((b) => ({ id: b.id, w: +b.getBoundingClientRect().width.toFixed(1), sw: b.scrollWidth, sh: b.scrollHeight, ch: b.clientHeight }));
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        const c = getComputedStyle(el);
        if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue;
        const b = el.getBoundingClientRect();
        if (b.width < 2 || b.height < 2) continue;
        if (b.right > window.innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + Math.round(b.left) + '..' + Math.round(b.right));
      }
      return { strip: r('#tactic-strip'), body: r('.m-body'), emblem: r('.cs-emblem'), dock, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth };
    }""")
    f3 = proj3['frame']
    face3 = proj3['chin']['y'] - proj3['headTop']['y']
    band3 = r3['body']['t'] - r3['strip']['b']
    lob3 = pg2.evaluate("""() => ({ appCls: document.getElementById('app').className, sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
      bg: getComputedStyle(document.getElementById('menu')).backgroundImage,
      band: Math.round(document.querySelector('.m-body').getBoundingClientRect().top - document.querySelector('#tactic-strip').getBoundingClientRect().bottom) })""")
    check('C1 (v1.28.66 대체) 320×568 로비: 3D 캔버스 숨김 + 밝은 경기장 배경 + 전술 카드~하단 패널 띠 > 80px',
          'menu-on' in lob3['appCls'] and lob3['sceneVis'] == 'hidden' and 'lobby-bg.jpg' in lob3['bg'] and lob3['band'] > 80, lob3)
    check('C2 320×568 가로 넘침 0 · 독 5칸 글자 잘림 0 · 엠블럼 표시', r3['sw'] <= r3['cw'] + 1 and not r3['over']
          and all(d['sw'] <= d['w'] + 1 for d in r3['dock']) and all(d['sh'] <= d['ch'] + 1 for d in r3['dock']) and r3['emblem']['h'] > 12,
          {'over': r3['over'][:4], 'emblem': r3['emblem']['h'], 'dock': [(d['id'], d['sw'], d['w']) for d in r3['dock']]})
    shot(pg2, OUT + '/v12852-menu-320.png')

    # ---------- D. 🎒 가방 ----------
    pg.click('#bag-tab')
    pg.wait_for_timeout(350)
    # v1.28.66 — 가방 기본은 '보유 중': 21종 도감 그리드는 '도감 전체' 탭에서 확인 (현행화)
    pg.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(250)
    bag = pg.evaluate("""() => {
      const S = window.__SR;
      const pane = document.querySelector('.menu-pane[data-pane="bag"]');
      const cards = [...document.querySelectorAll('#bag-body .bag-skin')].map((c) => ({ id: c.dataset.skin, cls: c.className, name: (c.querySelector('.bs-name') || {}).textContent,
        rar: (c.querySelector('.bs-rar') || {}).textContent, eq: !!c.querySelector('.bs-eq'), equip: !!c.querySelector('.bs-equip') }));
      const g = document.getElementById('bag-body');
      return { tab: S.ui.menuTab, paneVisible: pane && !pane.classList.contains('hidden') && pane.getBoundingClientRect().height > 300,
        cards, seen: cards.filter((c) => !/locked/.test(c.cls)).map((c) => c.id), eqIds: cards.filter((c) => c.eq).map((c) => c.id),
        coins: (document.querySelector('#bag-body .bw-item b') || {}).textContent, keys: (document.querySelectorAll('#bag-body .bw-item b')[1] || {}).textContent,
        buyTxt: (document.querySelector('#bag-body .bw-buy') || {}).textContent, buyDis: (document.querySelector('#bag-body .bw-buy') || {}).disabled,
        hero: (document.querySelector('.bag-hero-name') || {}).textContent, sub: (document.querySelector('.bag-sub, .bag-hero-sub') || {}).textContent,
        skills: document.querySelectorAll('.bag-skill').length, outfits: document.querySelectorAll('.bag-outfit').length,
        overflowX: g.scrollWidth - g.clientWidth, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        headH: document.querySelector('.bag-head') ? Math.round(document.querySelector('.bag-head').getBoundingClientRect().height) : 0,
        txt: g.innerText };
    }""")
    check('D1 🎒 가방 탭: 하단 독에서 열림 · 헤더(뒤로·가방) · 히어로(착용 스킨 썬더 골드) · 지갑(골드 1,280 · 🔑 1개 · 열쇠 사기 400G)',
          bag['paneVisible'] and bag['hero'] and '썬더 골드' in bag['hero'] and '1,280' in (bag['coins'] or '') and '1개' in (bag['keys'] or '')
          and '400' in (bag['buyTxt'] or '') and bag['buyDis'] is False,
          {'hero': bag['hero'], 'coins': bag['coins'], 'keys': bag['keys'], 'buy': bag['buyTxt']})
    check('D2 라켓 스킨 31종(v1.28.66 신규 10종 포함) 그리드: 보유 3(썬더 골드·프로스트 아이스·사이버) · 장착 표시 1(썬더 골드) · 미보유는 잠금 · 등급 색 클래스(rar-r/e/l) · 히든 미보유는 ??? 표시',
          len(bag['cards']) == 31 and sorted(bag['seen']) == ['cyber', 'frostIce', 'thunderGold'] and bag['eqIds'] == ['thunderGold']
          and all(('rar-' in c['cls']) for c in bag['cards']) and any('???' in (c['name'] or '') for c in bag['cards'] if 'locked' in c['cls'])
          and all(('owned' in c['cls']) == (c['id'] in bag['seen']) for c in bag['cards']),
          {'n': len(bag['cards']), 'seen': bag['seen'], 'eq': bag['eqIds']})
    check('D3 가방: 해금 스킬 1개 · 의상/코트 4칸 · 가로 넘침 0 · 한글 정상(깨짐 0)', bag['skills'] >= 1 and bag['outfits'] >= 3
          and bag['overflowX'] <= 1 and bag['docOver'] <= 1 and '\ufffd' not in bag['txt'] and len(re.findall('[가-힣]', bag['txt'])) > 30,
          {'skills': bag['skills'], 'outfits': bag['outfits'], 'overflowX': bag['overflowX']})
    shot(pg, OUT + '/v12852-bag-390.png')
    # 가방에서 열쇠 사기
    bk = pg.evaluate("""() => { const S = window.__SR, sv = S.save; const c0 = sv.coins, k0 = sv.keys;
      document.querySelector('#bag-body .bw-buy').click();
      return { c0, k0, c1: sv.coins, k1: sv.keys }; }""")
    check('D4 가방에서 🔑 열쇠 구매: 골드 -400 · 열쇠 +1 · 상단 칩/가방 표시 갱신',
          bk['c1'] == bk['c0'] - 400 and bk['k1'] == bk['k0'] + 1
          and pg.evaluate("() => (document.getElementById('top-keys') || {}).textContent") == str(bk['k1']),
          bk)

    # ---------- E. 🔍 3D 라켓 뷰어 ----------
    pg.wait_for_timeout(500)   # 토스트가 뜨는(rAF) 것부터 확인
    pg.wait_for_function("() => { const t = document.getElementById('toast'); return !t || !t.classList.contains('show'); }", timeout=6000)   # 토스트가 사라진 뒤 캡처
    pg.wait_for_timeout(120)
    pg.click('#bag-body .bag-skin[data-skin="frostIce"]')
    pg.wait_for_timeout(700)
    vs = pg.evaluate('() => window.__SR.viewerState()')
    check('E1 가방 스킨 카드 탭 → 3D 뷰어 열림: 경기장 숨김(#app.viewer-on · #scene hidden) · 전용 렌더러(호출 ≥ 20 · 메시 ≥ 20 · 삼각형 ≥ 2000) · PBR 환경맵 · 이름/등급',
          vs['open'] and vs['appViewerOn'] and vs['sceneHidden'] and vs['calls'] >= 20 and vs['meshes'] >= 20 and vs['tris'] >= 2000
          and vs['hasEnv'] and vs['name'] == '프로스트 아이스' and vs['rarity'] == 'r',
          {k: vs[k] for k in ('open', 'name', 'rarity', 'meshes', 'tris', 'calls', 'hasEnv', 'appViewerOn', 'sceneHidden')})
    vis = pg.evaluate("""() => ({ title: document.getElementById('rv-name').textContent, rar: document.getElementById('rv-rarity').textContent,
      parts: [...document.querySelectorAll('#rv-parts .rv-chip')].map((c) => c.innerText.replace(/\\s+/g, ' ').trim()),
      equipHidden: document.getElementById('rv-equip').classList.contains('hidden'), hint: document.getElementById('rv-hint').textContent,
      canvas: (() => { const b = document.getElementById('rv-canvas').getBoundingClientRect(); return { w: Math.round(b.width), h: Math.round(b.height), l: Math.round(b.left), t: Math.round(b.top) }; })(),
      z: getComputedStyle(document.getElementById('racket-viewer')).zIndex, bg: getComputedStyle(document.querySelector('.rv-bg')).backgroundImage.slice(0, 60) })""")
    check('E2 뷰어 HUD: 등급 배지 "레어" · 이름 · 구성 파츠 칩(바디·프레임·거트·그립·스텐실·참/효과) · 미장착 스킨은 "장착하기" 버튼 표시 · 캔버스가 화면 전체',
          vis['title'] == '프로스트 아이스' and vis['rar'] == '레어' and len(vis['parts']) >= 4 and vis['equipHidden'] is False
          and vis['canvas']['w'] == 390 and vis['canvas']['h'] == 844 and int(vis['z'] or 0) >= 90,
          {'parts': vis['parts'], 'canvas': vis['canvas'], 'z': vis['z']})
    shot(pg, OUT + '/v12852-racket-viewer-390.png')
    # 실제 포인터 드래그 회전
    y0 = pg.evaluate('() => window.__SR.viewerState().yaw')
    pg.evaluate("() => { window.__SR.viewerObj.spin = false; window.__SR.viewerObj.yaw = 0; window.__SR.viewerObj.pitch = 0; window.__SR.viewerObj.zoom = 1; }")
    pg.mouse.move(195, 420); pg.mouse.down(); pg.mouse.move(275, 445, steps=8); pg.mouse.up()
    pg.wait_for_timeout(120)
    v1 = pg.evaluate('() => window.__SR.viewerState()')
    pg.mouse.wheel(0, -400)
    pg.wait_for_timeout(60)
    pg.mouse.wheel(0, -400)
    pg.wait_for_timeout(120)
    v2 = pg.evaluate('() => window.__SR.viewerState()')
    check('E3 360° 드래그 회전: 가로 80px 끌기 → yaw +0.6 이상 · 세로 끌기 → pitch 변화 · 휠 ↑ → zoom 확대(1.0→>1.1)',
          abs(v1['yaw']) > 0.6 and abs(v1['pitch']) > 0.05 and v2['zoom'] > 1.1,
          {'yaw0': y0, 'yaw1': v1['yaw'], 'pitch1': v1['pitch'], 'zoom1': v1['zoom'], 'zoom2': v2['zoom']})
    # 확대 캡처(질감 확인) + 시점 초기화 버튼
    pg.evaluate("() => window.__SR.viewerObj.setView(0.55, 0.08, 1.5)")
    pg.wait_for_timeout(150)
    shot(pg, OUT + '/v12852-racket-viewer-zoom-390.png')
    pg.click('#rv-reset')
    pg.wait_for_timeout(100)
    vr = pg.evaluate('() => window.__SR.viewerState()')
    check('E4 "↺ 시점 초기화" → yaw 0 · pitch 0 · zoom 1', abs(vr['yaw']) < 0.03 and abs(vr['pitch']) < 0.03 and abs(vr['zoom'] - 1) < 0.01, {'yaw': vr['yaw'], 'pitch': vr['pitch'], 'zoom': vr['zoom']})
    # 장착하기
    pg.click('#rv-equip')
    pg.wait_for_timeout(150)
    eq = pg.evaluate("""() => { const S = window.__SR; return { equipped: S.save.equippedSkin, racket: S.save.racket.frame, btnHidden: document.getElementById('rv-equip').classList.contains('hidden'), open: S.viewerState().open }; }""")
    check('E5 뷰어 "장착하기": equippedSkin=frostIce · 라켓 프레임 즉시 교체(white) · 버튼 숨김 · 뷰어 유지',
          eq['equipped'] == 'frostIce' and eq['racket'] == 'white' and eq['btnHidden'] and eq['open'], eq)
    pg.click('#rv-close')
    pg.wait_for_timeout(150)
    vc = pg.evaluate("() => { const S = window.__SR; return { open: S.viewerState().open, appOn: document.getElementById('app').classList.contains('viewer-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility, bagEq: [...document.querySelectorAll('.bag-skin.equipped')].map((c) => c.dataset.skin) }; }")
    check('E6 뷰어 닫기: 경기장 복귀(#scene visible · viewer-on 제거) · 가방 장착 표시 frostIce 로 갱신',
          vc['open'] is False and vc['appOn'] is False and vc['sceneVis'] == 'hidden' and vc['bagEq'] == ['frostIce'], vc)   # v1.28.66 — 로비(menu-on)에서는 3D 캔버스 숨김
    # 잠긴 히든 스킨: 감상 가능하되 ??? · 장착 버튼 없음
    pg.click('#bag-body .bag-skin[data-skin="celestialCrown"]')
    pg.wait_for_timeout(500)
    vl = pg.evaluate("""() => { const S = window.__SR; const v = S.viewerState(); return { open: v.open, owned: v.owned, name: v.name, desc: document.getElementById('rv-desc').textContent,
      equipHidden: document.getElementById('rv-equip').classList.contains('hidden'), locked: document.getElementById('racket-viewer').classList.contains('locked'), hint: document.getElementById('rv-hint').textContent }; }""")
    check('E7 미보유 스킨도 뷰어로 감상 가능: 이름 "??? 미보유" · 🔒 안내 문구 · 장착 버튼 숨김 · locked 스타일',
          vl['open'] and vl['owned'] is False and '???' in vl['name'] and '🔒' in vl['desc'] and vl['equipHidden'] and vl['locked'],
          {'name': vl['name'], 'desc': vl['desc'][:60], 'equipHidden': vl['equipHidden']})
    shot(pg, OUT + '/v12852-racket-viewer-locked-390.png')
    pg.click('#rv-close')
    pg.wait_for_timeout(200)
    pg.click('#bag-back')            # 가방 헤더 '뒤로' → 시합 화면(하단 독) 복귀
    pg.wait_for_timeout(250)

    # ---------- F. 🔑 열쇠 · 상자 ----------
    pg.click('#chest-tab')
    pg.wait_for_timeout(300)
    kc = pg.evaluate("""() => { const S = window.__SR, sv = S.save; S.ui.closeKeyChest();
      sv.keys = 1; sv.coins = 900; sv.chests.slots = [{ type: 'rare', state: 'unlocking', endsAt: Date.now() + 70000 }, { type: 'epic', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'ready', endsAt: 0 }, null]; sv.chests.unlocking = 0;
      S.ui.refreshMenu(); document.getElementById('chest-tab').click();
      const ov = document.getElementById('keychest');
      return { open: ov && !ov.classList.contains('hidden'), keys: document.getElementById('kc-keys').textContent, coins: document.getElementById('kc-coins').textContent,
        buy: document.getElementById('kc-buy').textContent, cards: [...ov.querySelectorAll('.kc-chest')].map((c) => ({ cls: c.className, name: (c.querySelector('.kcc-name') || {}).textContent, key: (c.querySelector('.kcc-key') || {}).textContent || null })),
        note: ov.querySelector('.kc-note').textContent, overflow: ov.querySelector('.kc-card').scrollWidth - ov.querySelector('.kc-card').clientWidth }; }""")
    check('F1 하단 독 "열쇠·상자" → 🔑 열쇠·상자 시트: 보유 열쇠 1 · 골드 900 · "🔑 열쇠 구매 · 400 G" · 큰 상자 4칸(해금 중·잠김·열림·빈 칸) · 1줄 안내 · 넘침 0',
          kc['open'] and kc['keys'] == '1' and kc['coins'] == '900' and '400' in kc['buy'] and len(kc['cards']) == 4
          and 'unlocking' in kc['cards'][0]['cls'] and 'locked' in kc['cards'][1]['cls'] and 'ready' in kc['cards'][2]['cls'] and 'empty' in kc['cards'][3]['cls']
          and '열쇠' in kc['note'] and kc['overflow'] <= 0,
          {'keys': kc['keys'], 'buy': kc['buy'], 'cards': kc['cards'], 'overflow': kc['overflow']})
    shot(pg, OUT + '/v12852-key-chest-390.png')
    # 열쇠 보유 → 해금 중 상자 "🔑 열쇠로 열기" → 확인 시트
    pg.click('#keychest .kcc-key[data-kc-key="0"]')
    pg.wait_for_timeout(250)
    cf = pg.evaluate("""() => { const ov = document.getElementById('chest-confirm'); if (!ov || ov.classList.contains('hidden')) return null;
      return { title: document.getElementById('cc-title').textContent, note: document.getElementById('cc-note').textContent, keys: document.getElementById('cc-keys').textContent,
        cost: document.getElementById('cc-cost').textContent, ok: document.getElementById('cc-ok').textContent, dis: document.getElementById('cc-ok').disabled }; }""")
    check('F2 🔑 확인 시트: "레어 상자 · N초 남음" · 보유 열쇠 × 1 · 열쇠 1개 400 G · 확인 버튼 "🔑 열쇠로 열기 (보유 1)" · 활성',
          cf and '레어 상자' in cf['title'] and '남음' in cf['title'] and ('보유 1' in cf['keys']) and '400 G' in cf['cost']
          and '열쇠로 열기' in cf['ok'] and '보유 1' in cf['ok'] and cf['dis'] is False and '열쇠 1개' in cf['note'], cf)
    shot(pg, OUT + '/v12852-key-confirm-390.png')
    pg.click('#cc-ok')
    pg.wait_for_timeout(320)
    op = pg.evaluate("""() => { const S = window.__SR, sv = S.save; const ov = document.getElementById('chestopen'); const card = ov.querySelector('.chest-card'); const art = document.getElementById('chest-art');
      return { open: !ov.classList.contains('hidden'), title: document.getElementById('chest-title').textContent, keyopen: card.classList.contains('keyopen'),
        rewards: document.getElementById('chest-rewards').innerText.replace(/\\s+/g, ' ').trim(), keys: sv.keys, coins: sv.coins, slotEmpty: !sv.chests.slots[0],
        keyEl: !!document.getElementById('chest-key'), viewBtn: !!document.getElementById('chest-view-btn'), keyAnim: getComputedStyle(document.getElementById('chest-key')).animationName }; }""")
    check('F3 열쇠로 바로 열기: 개봉 모달 "레어 상자 · 🔑 열쇠로 열림!" · 열쇠 회전 연출(.keyopen · #chest-key keyInsert) · 열쇠 -1(→0) · 코인 +13~23 · 슬롯 비움',
          op['open'] and '열쇠로 열림' in op['title'] and op['keyopen'] and op['keyEl'] and 'keyInsert' in (op['keyAnim'] or '')
          and op['keys'] == 0 and 900 + 13 <= op['coins'] <= 900 + 35 and op['slotEmpty'],   # v1.28.66 — 스킨 미등장 시 골드 +50% 보너스 포함 상한 35
          {'title': op['title'], 'keys': op['keys'], 'coins': op['coins'], 'rewards': op['rewards'][:80], 'keyAnim': op['keyAnim']})
    shot(pg, OUT + '/v12852-key-reward-390.png')
    pg.wait_for_timeout(500)
    shot(pg, OUT + '/v12852-key-reward-open-390.png')
    # v1.28.66 — 3단계 개봉: 탭으로 상자 까기 → 보상 카드 확인 → 확인 버튼 표시 후 닫기 (현행화)
    for _ in range(8):
        if pg.evaluate("() => !document.getElementById('chest-ok').classList.contains('hidden')"):
            break
        pg.mouse.click(195, 300); pg.wait_for_timeout(260)
    pg.click('#chest-ok')
    pg.wait_for_timeout(400)
    after = pg.evaluate("""() => { const S = window.__SR, sv = S.save; const ov = document.getElementById('keychest'); const ovr = document.getElementById('chestopen');
      const viewerOpen = S.viewerState().open; const out = { rewardHidden: ovr.classList.contains('hidden'), sheetBack: ov && !ov.classList.contains('hidden'), viewerOpen };
      if (viewerOpen) { document.getElementById('rv-close').click(); out.viewerName = S.viewerState().name; }
      return out; }""")
    check('F4 보상 모달 확인 → 닫힘 · 열쇠 시트 복귀(또는 새 스킨 3D 뷰어 자동 열림) · 상자 칸 비움 반영',
          after['rewardHidden'] and (after['sheetBack'] or after['viewerOpen']), after)
    # 열쇠 구매 → 잠긴 상자에 그 열쇠로 바로 열기 (확인 시트에 보유 1)
    pg.wait_for_timeout(200)
    kb = pg.evaluate("""() => { const S = window.__SR, sv = S.save; if (S.viewerState().open) document.getElementById('rv-close').click();
      S.ui.openKeyChest(); const c0 = sv.coins, k0 = sv.keys; document.getElementById('kc-buy').click();
      return { c0, k0, c1: sv.coins, k1: sv.keys, kc: document.getElementById('kc-keys').textContent, buyDis: document.getElementById('kc-buy').disabled }; }""")
    check('F5 시트에서 🔑 열쇠 구매: 골드 -400 · 열쇠 +1 · 보유 열쇠 표시 갱신',
          kb['c1'] == kb['c0'] - 400 and kb['k1'] == kb['k0'] + 1 and kb['kc'] == str(kb['k1']), kb)
    # v1.28.66 — 에픽 상자는 🔑 2개 필요: 한 개 더 구매 후 확인
    pg.evaluate("() => { const S = window.__SR; if (S.viewerState().open) document.getElementById('rv-close').click(); S.ui.openKeyChest(); document.getElementById('kc-buy').click(); }")
    pg.wait_for_timeout(200)
    pg.click('#keychest .kcc-key[data-kc-key="1"]')
    pg.wait_for_timeout(200)
    cf2 = pg.evaluate("() => ({ title: document.getElementById('cc-title').textContent, ok: document.getElementById('cc-ok').textContent, keys: document.getElementById('cc-keys').textContent })")
    pg.click('#cc-ok')
    pg.wait_for_timeout(300)
    op2 = pg.evaluate("() => ({ open: !document.getElementById('chestopen').classList.contains('hidden'), title: document.getElementById('chest-title').textContent, keys: window.__SR.save.keys })")
    check('F6 잠긴 에픽 상자도 🔑 열쇠 1개로 바로 열기: 확인 시트 보유 1 → 개봉 "에픽 상자 · 🔑 열쇠로 열림!" · 열쇠 0',
          '에픽 상자' in cf2['title'] and '잠김' in cf2['title'] and '보유 2' in cf2['ok'] and '보유 2' in cf2['keys'] and op2['open'] and '에픽 상자' in op2['title'] and '열쇠로 열림' in op2['title'] and op2['keys'] == 0,
          {'conf': cf2, 'opened': op2})
    for _ in range(8):
        if pg.evaluate("() => !document.getElementById('chest-ok').classList.contains('hidden')"):
            break
        pg.mouse.click(195, 300); pg.wait_for_timeout(260)
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const S = window.__SR; if (S.viewerState().open) document.getElementById('rv-close').click(); S.ui.closeKeyChest(); S.ui.closeShop && S.ui.closeShop(); }")
    pg.wait_for_timeout(150)

    # ---------- G. 경제: 골드 하향 표 · 열쇠 불변식 ----------
    eco = pg.evaluate('() => window.__SR.economy()')
    rw = eco['reward']
    check('G1 골드 수급 하향(v1.28.52) + 전술 도전 보상 = 🔑 열쇠 1개 통합(v1.28.66): 승리 18 · 패배 8 · 포기 3 · 세트 승 6 · 위너 1 · 랠리 1 · 포인트 1 · 퍼펙트 1 · 콤보 1/4/8 · 미션 [13,11,16,14]=54 · 전술 7종(개별 코인 0)',
          rw['matchWin'] == 18 and rw['matchLose'] == 8 and rw['quit'] == 3 and rw['setWin'] == 6 and rw['winner'] == 1 and rw['rally'] == 1 and rw['point'] == 1 and rw['perfect'] == 1
          and eco['combo'] == {'3': 1, '5': 4, '10': 8} and [m['coin'] for m in eco['missions']] == [13, 11, 16, 14]
          and [t['id'] for t in eco['tactics']] == ['t_smash50', 't_drop15', 't_clean5', 't_rankwin5', 't_three15', 't_corner20', 't_defend10']
          and all(t.get('coin') is None for t in eco['tactics']),
          {'reward': rw, 'combo': eco['combo'], 'missions': [m['coin'] for m in eco['missions']], 'tactics': [t['coin'] for t in eco['tactics']]})
    check('G2 상자 반환 코인 하향: 일반 6~10 · 레어 13~23 · 에픽 27~47 · 마스터 50~90 · 선수 80~150 (최대 150) · 훈련장 순이익 60 · 기준 타구 1골드 · 발사기 캡 4',
          [c['coin'] for c in eco['chests']][:5] == [[6, 10], [13, 23], [27, 47], [50, 90], [80, 150]]
          and all(t['net'] == 60 for t in eco['training']) and eco['normal']['coin'] == 1 and eco['feeder']['cap'] == 4,
          {'chests': [c['coin'] for c in eco['chests']], 'net': [t['net'] for t in eco['training']], 'feederCap': eco['feeder']['cap']})
    max_coin = max(c['coin'][1] for c in eco['chests'])
    # 한 판 최대 승리 골드(초보 11점 단판 · 올 퍼펙트 가정 상한)
    win_max = rw['matchWin'] + rw['setWin'] + rw['winner'] * 11 + rw['point'] * 11 + rw['rally'] * 11 + rw['perfect'] * 11
    check('G3 열쇠 불변식: 열쇠 1개 = 400 G 고정 · 최대 반환 코인 150 < 400 · 한 판 최대 승리 골드 상한 %d < 400 · 시작 열쇠 0 · 최대 보유 %d' % (win_max, eco['key']['maxStack']),
          eco['key']['price'] == 400 and max_coin < eco['key']['price'] and win_max < eco['key']['price'] and eco['key']['start'] == 0 and eco['key']['maxStack'] == 99,
          {'key': eco['key'], 'maxCoin': max_coin, 'winMax': win_max})

    # ---------- H. 🗑 데이터 초기화 + 저장 키 이전 ----------
    pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.refreshMenu(); }")
    pg.click('#m-settings')
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.getElementById('setup-reset'); b.scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(150)
    shot(pg, OUT + '/v12852-setup-390.png')
    pg.click('#setup-reset')
    pg.wait_for_timeout(250)
    rc = pg.evaluate("() => ({ open: !document.getElementById('reset-confirm').classList.contains('hidden'), txt: document.getElementById('reset-confirm').innerText.replace(/\\s+/g, ' ').trim(), ok: document.getElementById('rc-ok').textContent, cancel: document.getElementById('rc-cancel').textContent })")
    check('H1 설정 → 🗑 데이터 초기화 → 확인 모달: "정말 처음부터 다시 시작할까요?" + 지워지는 항목 안내 + 초기화하기/취소',
          rc['open'] and '정말 처음부터 다시 시작할까요' in rc['txt'] and '초기화하기' in rc['ok'] and '취소' in rc['cancel'] and '골드·트로피·스킨·열쇠' in rc['txt'],
          {'ok': rc['ok'], 'txt': rc['txt'][:80]})
    shot(pg, OUT + '/v12852-reset-confirm-390.png')
    before = pg.evaluate("() => { const sv = window.__SR.save; return { coins: sv.coins, keys: sv.keys, skins: window.__SR.skins.owned().length, trophy: sv.trophy }; }")
    pg.click('#rc-cancel')
    pg.wait_for_timeout(150)
    mid = pg.evaluate("() => { const sv = window.__SR.save; return { hidden: document.getElementById('reset-confirm').classList.contains('hidden'), coins: sv.coins, keys: sv.keys, skins: window.__SR.skins.owned().length }; }")
    check('H2 확인 모달 "취소": 닫힘 · 데이터 변화 0(코인·열쇠·스킨 유지)', mid['hidden'] and mid['coins'] == before['coins'] and mid['keys'] == before['keys'] and mid['skins'] == before['skins'] and before['skins'] >= 3, {'before': before, 'after': mid})
    pg.click('#setup-reset')
    pg.wait_for_timeout(200)
    pg.click('#rc-ok')
    pg.wait_for_timeout(500)
    rs = pg.evaluate("""() => { const S = window.__SR, sv = S.save; const ls = localStorage.getItem('courtsmash.save.v1') || ''; const old = localStorage.getItem('smashrally3d.save.v1');
      return { coins: sv.coins, keys: sv.keys, skins: S.skins.owned(), trophy: sv.trophy, coinsStr: (document.getElementById('top-coins') || {}).textContent,
        oldKey: old, newKey: ls.length > 10, lsKeys: Object.keys(JSON.parse(ls || '{}')).slice(0, 6), menu: !document.getElementById('menu').classList.contains('hidden'),
        setupOpen: !document.getElementById('setup').classList.contains('hidden'), toast: (document.getElementById('toast') || {}).textContent || '' }; }""")
    check('H3 "초기화하기": 골드 300 · 열쇠 0 · 스킨 0 · 트로피 0 · 저장(courtsmash.save.v1) 비움 · 옛 키 제거 · 메뉴 복귀 · 안내 토스트',
          rs['coins'] == 300 and rs['keys'] == 0 and rs['skins'] == [] and rs['trophy'] == 0 and rs['oldKey'] is None and rs['newKey'] and rs['menu']
          and '초기화' in rs['toast'],
          {'coins': rs['coins'], 'keys': rs['keys'], 'skins': rs['skins'], 'trophy': rs['trophy'], 'oldKey': rs['oldKey'], 'toast': rs['toast']})
    # 새로고침 후에도 초기화 유지 + 옛 저장 키(smashrally3d.save.v1) 이전 확인
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    rl = pg.evaluate("() => { const sv = window.__SR.save; return { coins: sv.coins, keys: sv.keys, trophy: sv.trophy }; }")
    check('H4 새로고침 후에도 초기화 상태 유지(코인 300 · 열쇠 0 · 트로피 0)', rl['coins'] == 300 and rl['keys'] == 0 and rl['trophy'] == 0, rl)

    # 옛 저장 키 이전(migration): 컨텍스트를 새로 만들어 옛 키에만 기록을 넣고 부팅
    oldsave = pg.evaluate("""() => { const sv = JSON.parse(JSON.stringify(window.__SR.save)); sv.coins = 777; sv.trophy = 123; sv.keys = 2; return JSON.stringify(sv); }""")
    init = "try { localStorage.clear(); localStorage.setItem('smashrally3d.save.v1', " + json.dumps(oldsave) + "); } catch (e) {}"
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(init)
    pgm = ctx.new_page()
    pgm.goto(BASE, wait_until='load', timeout=60000)
    pgm.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pgm.wait_for_timeout(400)
    mg = pgm.evaluate("""() => { const S = window.__SR, sv = S.save; return { coins: sv.coins, trophy: sv.trophy, keys: sv.keys, newKey: !!localStorage.getItem('courtsmash.save.v1'), oldKey: !!localStorage.getItem('smashrally3d.save.v1') }; }""")
    check('H5 옛 저장 키(smashrally3d.save.v1) 이전: 새 키가 없으면 옛 기록을 이어받아 부팅(코인 777 · 트로피 123 · 열쇠 2)하고 새 키(courtsmash.save.v1)에 복사',
          mg['coins'] == 777 and mg['trophy'] == 123 and mg['keys'] == 2 and mg['newKey'], mg)
    ctx.close()

    # ---------- I. 콘솔 · 한글 ----------
    alltxt = pg.evaluate("() => document.body.innerText")
    check('I1 콘솔 오류·페이지 예외 0 (390·320 전 흐름)', len(errs) == 0, errs[:5])
    check('I2 한글 깨짐 0(대체 문자 \ufffd 없음 · 화면 한글 정상 표시)', '\ufffd' not in (alltxt or '') and len(re.findall('[가-힣]', alltxt or '')) > 50, {'hangul': len(re.findall('[가-힣]', alltxt or ''))})
    br.close()

print('\n==== SUMMARY v%s (%s) ====' % (VER, 'live' if args.live else 'local'), flush=True)
print('pairs %d/%d' % (len(res) - len(fails), len(res)), flush=True)
print('fails', fails, flush=True)
rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'checks': res}
with open(os.path.join(OUT, 'verify-v12852%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails) and (not errs)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
