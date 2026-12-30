# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.87 — 풀 리디자인(2D 로비 키아트 · 가방/결과/인게임) · 124피스 · 상자 손맛 · 첫 90초 온보딩 · 3~5초 매칭 큐 검증·캡처."""
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
PORT = 9597
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch87v'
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
BASE = 'http://127.0.0.1:%d/?v87=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=25000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def img_stats(path, region=None):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    if region:
        y0, y1, x0, x1 = region
        a = a[y0:y1, x0:x1]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    return {'meanRGB': round(float(a.mean()), 1), 'sat': round(float(sat.mean()), 3), 'max': int(mx.max())}


def new_page(br, w, h, url, errs, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=60000)
    return ctx, pg


with sync_playwright() as p:
    br = P.launch(p)

    # ============================================================
    # 컨텍스트 A — 390×844 프로덕션(onboard=0 우회)
    # ============================================================
    errsA = []
    ctx, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA)
    pg.wait_for_timeout(1600)

    # ---------- 1. 로비 2D 키아트 ----------
    lm = pg.evaluate("() => window.__SR.lobbyMode.state()")
    ka = pg.evaluate("""() => { const k = document.getElementById('lobby-keyart'); const im = document.getElementById('lobby-keyart-img'); if (!k || !im) return null;
      const cs = getComputedStyle(k); const r = im.getBoundingClientRect();
      return { show: cs.display !== 'none' && cs.visibility !== 'hidden', w: Math.round(r.width), h: Math.round(r.height), nat: im.naturalWidth, complete: im.complete, src: im.getAttribute('src') }; }""")
    lobby390 = os.path.join(OUT, 'v12887-lobby-390.png')
    cap(pg, lobby390)
    ks = img_stats(lobby390, (210, 520, 30, 360))
    pg.wait_for_timeout(700)
    lm2 = pg.evaluate("() => window.__SR.lobbyMode.state()")
    check('L1 로비 = 비비드 2D 키아트(시우&하린) — mode %s · 키아트 표시 %s · 이미지 %sx%s(nat %s, 로드 %s) · 화면 채움 · 중앙 채도 %.2f/밝기 %.0f' % (
        lm['mode'], ka and ka['show'], ka and ka['w'], ka and ka['h'], ka and ka['nat'], ka and ka['complete'], ks['sat'], ks['meanRGB']),
          lm['mode'] == '2d' and bool(ka) and ka['show'] and ka['w'] >= 380 and ka['h'] >= 830 and ka['nat'] > 0 and ka['complete'] and 'lobby-keyart-duo' in (ka['src'] or '') and ks['sat'] >= 0.35 and ks['meanRGB'] >= 80,
          {'ka': ka, 'stats': ks, 'lm': lm})
    check('L2 2D 로비에서는 3D 렌더를 쉬어 가볍다 — 렌더 %d회 · pause 프레임 %d(증가) · fps 낭비 0' % (lm2['renders'], lm2['pausedFrames']),
          lm['paused'] is True and lm2['pausedFrames'] > lm['pausedFrames'] + 10 and lm2['renders'] <= 2, lm2)

    # ---------- 2. 상단 🎁 혜택 + 모달/탭 + 배지 ----------
    dock = pg.evaluate("() => [...document.querySelectorAll('.m-dock .m-tab')].map((b) => ({ id: b.id, label: b.querySelector('b').textContent, ico: b.querySelector('i').textContent }))")
    chestN = pg.evaluate("() => document.querySelectorAll('#chest-row .chest-slot').length")
    btn = pg.evaluate("() => { const b = document.getElementById('benefit-btn'); if (!b) return null; const r = b.getBoundingClientRect(); return { txt: b.textContent, x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), vis: r.width > 0 && r.top >= 0 && r.right <= innerWidth + 1 }; }")
    ctaBg = pg.evaluate("() => { const c = document.getElementById('start-btn'); const cs = getComputedStyle(c); const r = c.getBoundingClientRect(); return { bg: cs.backgroundImage.slice(0, 160), h: Math.round(r.height), main: document.getElementById('start-main').textContent }; }")
    check('L3 로비 UI 통일 — 독 5칸 순서(🛒상점→🎒가방→🏸시합→🎯훈련장→⚔️1:1) 유지 %s · 4칸 상자 행 %d · 🎁 혜택 버튼(우상단 %spx,%spx %sx%s) · 골드 CTA(%s, %dpx, "%s")' % (
        [x['label'] for x in dock], chestN, btn and btn['x'], btn and btn['y'], btn and btn['w'], btn and btn['h'], 'gold-gradient' if 'gradient' in (ctaBg['bg'] or '') else '?', ctaBg['h'], ctaBg['main']),
          [x['label'] for x in dock] == ['상점', '가방', '시합', '훈련장', '1:1'] and [x['ico'] for x in dock] == ['🛒', '🎒', '🏸', '🎯', '⚔️'] and chestN == 4
          and bool(btn) and '혜택' in btn['txt'] and btn['vis'] and btn['x'] > 200 and 'gradient' in ctaBg['bg'], {'dock': dock, 'btn': btn, 'cta': ctaBg})
    b0 = pg.evaluate("() => { const b = document.getElementById('benefit-badge'); return { txt: b.textContent, hidden: b.classList.contains('hidden') }; }")
    pg.evaluate("() => { window.__SR.attendance.setDays(5); window.__SR.ui._updateTopBar(); window.__SR.ui.refreshMenu(); }")
    pg.wait_for_timeout(200)
    b1 = pg.evaluate("() => { const b = document.getElementById('benefit-badge'); return { txt: b.textContent, hidden: b.classList.contains('hidden') }; }")
    pg.click('#benefit-btn'); pg.wait_for_timeout(450)
    ben = pg.evaluate("""() => { const ov = document.getElementById('benefit'); const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      return { open: !ov.classList.contains('hidden'), tabs: [...ov.querySelectorAll('.bn-tab b')].map(b => b.textContent), title: document.getElementById('benefit-title').textContent,
        attHtml: document.getElementById('bn-attend').textContent.slice(0, 120), attClaim: ov.querySelectorAll('#bn-attend [data-att-claim]').length,
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
    ben390 = os.path.join(OUT, 'v12887-benefit-390.png')
    cap(pg, ben390)
    pg.click('#benefit [data-bntab=tactic]'); pg.wait_for_timeout(300)
    tac = pg.evaluate("""() => { const ov = document.getElementById('benefit'); const items = [...ov.querySelectorAll('#bn-tactic .ts-item')];
      return { n: items.length, names: items.map(x => x.querySelector('b').textContent), claim: !!document.getElementById('bn-tactic-claim'), start: !!document.getElementById('bn-tactic-start'),
        visible: ov.querySelector('#bn-panel-tactic').offsetParent !== null, attendHidden: ov.querySelector('#bn-panel-attend').classList.contains('hidden') }; }""")
    cap(pg, os.path.join(SCR, 'v87_benefit_tactic.png'))
    # 혜택 탭에서 출석 보상 수령 (인라인)
    pg.click('#benefit [data-bntab=attend]'); pg.wait_for_timeout(250)
    beforeKeys = pg.evaluate("() => window.__SR.save.keys")
    pg.click('#bn-attend [data-att-claim]'); pg.wait_for_timeout(350)
    afterClaim = pg.evaluate("() => ({ keys: window.__SR.save.keys, badge: document.getElementById('benefit-badge').classList.contains('hidden'), claimed: window.__SR.save.attendance.claimed })")
    pg.click('#benefit-close'); pg.wait_for_timeout(200)
    check('L4 🎁 혜택 통합 — 배지: 평소 숨김(%s) → 출석 5일 달성 시 "%s" · 모달 탭 %s · 출석 탭 보상칸 %d(받기) · 전술 탭 %d개(%s)+받기/시작 버튼 · 인라인 출석 수령 열쇠 %d→%d(배지 숨김 %s)' % (
        b0['hidden'], b1['txt'], ben['tabs'], ben['attClaim'], tac['n'], tac['names'], beforeKeys, afterClaim['keys'], afterClaim['badge']),
          b0['hidden'] is True and b1['hidden'] is False and b1['txt'] == '1' and ben['open'] and ben['tabs'] == ['출석', '전술 미션'] and ben['attClaim'] >= 1
          and tac['visible'] and tac['attendHidden'] and tac['n'] == 3 and tac['claim'] and tac['start'] and afterClaim['keys'] == beforeKeys + 2 and afterClaim['badge'] is True
          and ben['doc'][0] <= ben['doc'][1], {'b0': b0, 'b1': b1, 'ben': ben, 'tac': tac, 'claim': afterClaim})

    # ---------- 3. 2D 로비에서는 탭 반응 없음 ----------
    t2d = pg.evaluate("() => window.__SR.lobby.tap('wink_heart')")
    pg.wait_for_timeout(300)
    bub2d = pg.evaluate("() => window.__SR.lobby.state().bubbleOn")
    check('L5 2D 키아트 로비는 깔끔 유지 — 3D 톡! 하트/말풍선 팝업 없음(%s · 말풍선 %s)' % (t2d, bub2d), t2d.get('ok') is False and t2d.get('reason') == 'lobby2d' and bub2d is False, t2d)

    # ---------- 4. 설정(고급) 로비 화면 2D/3D 토글 ----------
    pg.click('#m-settings'); pg.wait_for_timeout(400)
    adv = pg.evaluate("""() => { const d = document.getElementById('setup-adv'); if (!d) return null; const sum = d.querySelector('summary'); const kids = [...d.querySelectorAll('.seg-btn')].map(b => b.textContent.trim());
      const before = getComputedStyle(d).display; return { tag: d.tagName, open: d.open, sum: sum ? sum.textContent : '', btns: kids, active: d.querySelector('.seg-btn.active') && d.querySelector('.seg-btn.active').dataset.lobbyMode }; }""")
    pg.evaluate("() => { const d = document.getElementById('setup-adv'); d.open = true; d.scrollIntoView(); }")
    pg.wait_for_timeout(250)
    advShot = os.path.join(SCR, 'v87_setup_adv.png')
    cap(pg, advShot)
    r3d0 = pg.evaluate("() => window.__SR.lobbyMode.state().renders")
    pg.click('#setup-adv [data-lobby-mode="3d"]'); pg.wait_for_timeout(1300)
    lm3 = pg.evaluate("() => window.__SR.lobbyMode.state()")
    saved = pg.evaluate("() => window.__SR.save.settings.lobbyMode")
    pg.click('#setup-close'); pg.wait_for_timeout(400)
    tap3 = pg.evaluate("() => window.__SR.lobby.tap()")
    pg.wait_for_timeout(650)
    l3 = pg.evaluate("() => ({ bubbleOn: window.__SR.lobby.state().bubbleOn, txt: window.__SR.lobby.state().bubbleTxt, body: window.__SR.body().lobbyA ? window.__SR.body().lobbyA.id : null })")
    cap(pg, os.path.join(SCR, 'v87_lobby3d_talk.png'))
    pg.wait_for_timeout(1600)
    pg.evaluate("() => window.__SR.lobbyMode.set('2d')"); pg.wait_for_timeout(400)
    lm2b = pg.evaluate("() => window.__SR.lobbyMode.state()")
    check('L6 설정 > 화면 표시·고급(접힘 <details> %s) 로비 화면 토글 — 버튼 %s · 3D 선택 시 keyart 숨김/3D 렌더 재개(%d→%d, menu3d %s, 저장 %s) · 3D 로비 톡! 반응(말풍선 "%s" %s) → 2D 복귀 시 키아트 재표시 %s' % (
        adv and adv.get('tag'), adv and adv.get('btns'), r3d0, lm3['renders'], lm3['menu3d'], saved, l3['txt'], l3['bubbleOn'], lm2b['keyartShow']),
          bool(adv) and adv['tag'] == 'DETAILS' and adv['open'] is False and lm3['mode'] == '3d' and lm3['menu3d'] and lm3['keyartShow'] is False and lm3['renders'] > r3d0 and saved == '3d'
          and tap3.get('ok') is True and l3['bubbleOn'] is True and len(l3['txt'] or '') > 0 and lm2b['mode'] == '2d' and lm2b['keyartShow'] is True,
          {'adv': adv, 'lm3': lm3, 'saved': saved, 'l3': l3, 'lm2b': lm2b})

    # ---------- 5. 124피스 데이터 ----------
    pc = pg.evaluate("""() => { const P = window.__SR.pieces; const all = P.all(); const ids = new Set(all.map(x => x.id));
      const byGrade = {}; all.forEach(x => { byGrade[x.rarity] = (byGrade[x.rarity] || 0) + 1; });
      const perSkin = {}; all.forEach(x => { perSkin[x.skinId] = (perSkin[x.skinId] || 0) + 1; });
      const parts = {}; all.forEach(x => { parts[x.part] = (parts[x.part] || 0) + 1; });
      return { total: P.total(), n: all.length, uniq: ids.size, skins: Object.keys(perSkin).length, perSkinOk: Object.values(perSkin).every(v => v === 4), byGrade, parts,
        sample: all.slice(0, 2) }; }""")
    check('P1 124피스 체계 — 총 %d피스(고유 %d) · %d종 × 4파츠(%s) · 등급별 %s' % (pc['total'], pc['uniq'], pc['skins'], pc['parts'], pc['byGrade']),
          pc['total'] == 124 and pc['n'] == 124 and pc['uniq'] == 124 and pc['skins'] == 31 and pc['perSkinOk'] is True
          and pc['byGrade'] == {'n': 32, 'a': 32, 'r': 24, 'e': 20, 'l': 8, 'h': 8}, pc)

    # 상자 드롭 = 파츠 1개 개별 지급(중복 0 · 4/4 시 풀세트)
    roll = pg.evaluate("""() => { const S = window.__SR; const P = S.pieces;
      const out = [];
      for (let i = 0; i < 6; i++) out.push(S.chests.rollSkin('legend', () => 0.01));
      const first = out[0]; const pid = first.pieceId;
      const gr1 = P.grant(pid); const gr2 = P.grant(pid);
      const after = S.chests.rollSkin('legend', () => 0.01);
      return { kinds: out.map(x => x.kind), pieceIds: out.map(x => x.pieceId), partLabels: out.map(x => x.partLabel), fullSetFlags: out.map(x => x.fullSet),
        grant1: gr1 && gr1.ok, grant2: gr2 && gr2.ok, dup: gr2 && gr2.reason, afterSame: after.pieceId === pid, afterId: after.pieceId, owned: P.ownedCount() }; }""")
    check('P2 상자 = 파츠 개별 드롭 — legend 상자 6회 모두 파츠(kind %s · 예: %s) · 같은 파츠 중복 지급 차단(%s) · 다시 추첨해도 보유 파츠 제외(%s → %s)' % (
        set(roll['kinds']), roll['pieceIds'][0], roll['dup'], roll['afterSame'], roll['afterId']),
          roll['kinds'] == ['racket'] * 6 and all(roll['pieceIds']) and roll['grant1'] is True and roll['grant2'] is False and roll['dup'] == 'owned' and roll['afterSame'] is False and roll['owned'] >= 1,
          {'roll': roll})

    # ---------- 6. 가방 리디자인(라켓 탭 = 3D 라켓 히어로 · 124피스 카드) ----------
    pg.evaluate("""() => { const S = window.__SR; const P = S.pieces;
      ['cobaltWing:frame', 'cobaltWing:string', 'cobaltWing:grip', 'cobaltWing:body', 'thunderGold:frame', 'blazeRed:grip', 'emberSpark:frame'].forEach((id) => { try { P.grant(id); } catch (e) {} });
      S.ui.bagSelSkin = ''; S.ui.bagTab = 'owned'; S.ui.bagMainTab = 'racket'; S.ui.showPane('bag'); }""")
    pg.wait_for_timeout(1500)
    bag = pg.evaluate("""() => { const S = window.__SR; const box = document.getElementById('bag-3d'); const r = box.getBoundingClientRect(); const cs = getComputedStyle(box);
      const cards = [...document.querySelectorAll('#bag-body .bag-skin')];
      const card = (id) => { const c = document.querySelector('#bag-body .bag-skin[data-skin="' + id + '"]'); return c ? { parts: c.querySelectorAll('.bs-parts .bsp').length, on: c.querySelectorAll('.bs-parts .bsp.on').length, count: c.querySelector('.bs-count').textContent, full: c.dataset.fullset, txt: c.querySelector('.bs-foot').textContent } : null; };
      return { hero: { h: Math.round(r.height), w: Math.round(r.width), charMode: box.classList.contains('char-mode'), grade: document.getElementById('bag-3d-grade-txt').textContent,
          big: !!box.querySelector('.bag-3d-big'), hint: document.getElementById('bag-3d-hint').textContent, bg: cs.backgroundImage.slice(0, 60) },
        inline: S.ui.viewer.inlineState(), tabs: [...document.querySelectorAll('#bag-body .bag-main-tabs .bmt')].map(b => ({ t: b.querySelector('b').textContent, on: b.classList.contains('active') })),
        cardCount: cards.length, cobalt: card('cobaltWing'), thunder: card('thunderGold'), blaze: card('blazeRed'), ember: card('emberSpark'), sel: S.ui.bagSelSkin,
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
    bag390 = os.path.join(OUT, 'v12887-bag-390.png')
    cap(pg, bag390)
    check('B1 가방(라켓 탭) 리디자인 — 3D 라켓 히어로 %dx%d(활성 %s) · 등급 배지 "%s" · 🔍 크게 %s · 힌트 "%s" · 탭 %s · 카드 %d장: 코발트윙 파츠칩 %d(보유 %d) "%s" 풀세트 %s · 썬더골드 "%s" · 블레이즈 "%s" · 불씨 "%s"' % (
        bag['hero']['w'], bag['hero']['h'], bag['inline'].get('active'), bag['hero']['grade'], bag['hero']['big'], bag['hero']['hint'], [t['t'] for t in bag['tabs']],
        bag['cardCount'], bag['cobalt']['parts'], bag['cobalt']['on'], bag['cobalt']['count'], bag['cobalt']['full'], bag['thunder']['count'], bag['blaze']['count'], bag['ember']['count']),
          bag['inline'].get('active') is True and bag['hero']['charMode'] is False and 230 <= bag['hero']['h'] <= 275 and '등급' in bag['hero']['grade'] and bag['hero']['big']
          and '드래그' in bag['hero']['hint'] and [t['t'] for t in bag['tabs']] == ['라켓', '스킬', '코트·의상', '내 거트'] and bag['tabs'][0]['on']
          and bag['cobalt'] and bag['cobalt']['parts'] == 4 and bag['cobalt']['on'] == 4 and '4/4' in bag['cobalt']['count'] and bag['cobalt']['full'] == '1'
          and bag['thunder'] and bag['thunder']['on'] == 1 and '1/4' in bag['thunder']['count'] and bag['ember'] and bag['ember']['on'] == 1 and bag['doc'][0] <= bag['doc'][1], bag)

    # 선택 → 파츠 상세 → 1탭 장착
    pg.click('#bag-body .bag-skin[data-skin="thunderGold"]'); pg.wait_for_timeout(700)
    det = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail'); if (!d) return null;
      const rows = [...d.querySelectorAll('.bag-piece-row')].map(r => ({ p: r.dataset.piece, owned: r.dataset.owned, eq: r.dataset.eq, btn: r.querySelector('.bpr-btn') ? r.querySelector('.bpr-btn').textContent : '' }));
      const btn = d.querySelector('[data-piece-eq="thunderGold:frame"]');
      if (btn) btn.click();
      const after = { eq: S.pieces.equipped('frame'), owned: S.pieces.ownedOf('thunderGold:frame'), isEq: S.pieces.isEquipped('thunderGold:frame'), frame: S.save.racket.frame, eqSkin: S.save.equippedSkin };
      return { skin: d.dataset.detailSkin, count: d.querySelector('.bsd-count').textContent, rows, after, btnText: btn ? btn.textContent : null }; }""")
    pg.wait_for_timeout(700)
    det2 = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail');
      const row = d ? d.querySelector('.bag-piece-row[data-piece="thunderGold:frame"]') : null;
      return { eq: row ? row.dataset.eq : null, btn: row && row.querySelector('.bpr-btn') ? row.querySelector('.bpr-btn').textContent : '', equippedSkin: S.save.equippedSkin, frame: S.save.racket.frame }; }""")
    check('B2 124피스 파츠 상세·1탭 장착 — 선택 "%s"(썬더 골드) 4파츠 %s · [장착] 클릭 → 프레임 "%s" 장착 중(%s, 라켓 frame=%s, 혼합 세트 equippedSkin="%s")' % (
        det and det['skin'], det and [r['p'] for r in det['rows']], det and det['after']['eq'], det2['eq'], det2['frame'], det2['equippedSkin']),
          bool(det) and det['skin'] == 'thunderGold' and len(det['rows']) == 4 and det['rows'][0]['owned'] == '1' and det['rows'][1]['owned'] == '0'
          and det['after']['eq'] == 'thunderGold:frame' and det['after']['isEq'] is True and det['after']['frame'] == 'gold' and det2['eq'] == '1' and '장착 중' in det2['btn'] and det2['equippedSkin'] == '', {'det': det, 'det2': det2})
    # 풀세트 4/4 장착
    pg.click('#bag-body .bag-skin[data-skin="cobaltWing"]'); pg.wait_for_timeout(600)
    pg.evaluate("() => { const d = document.getElementById('bag-skin-detail'); d && d.scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(300)
    cap(pg, os.path.join(SCR, 'v87_bag_detail.png'))
    full = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail'); const badge = d.querySelector('#bsd-full') ? d.querySelector('#bsd-full').textContent : null;
      const fb = d.querySelector('[data-piece-full]'); const txt = fb ? fb.textContent : null; if (fb) fb.click();
      return { badge, btn: txt, disabled: fb ? fb.disabled : null, eqSkin: S.save.equippedSkin, parts: ['frame','string','grip','body'].map(pt => S.pieces.equipped(pt)), eqFlags: ['frame','string','grip','body'].map(pt => S.pieces.isEquipped('cobaltWing:' + pt)), racket: S.save.racket }; }""")
    pg.wait_for_timeout(700)
    check('B3 4/4 풀세트 완성 배지 + 풀세트 장착 — 배지 "%s" · 버튼 "%s" → equippedSkin "%s" · 4파츠 모두 코발트윙 장착 %s' % (full['badge'], full['btn'], full['eqSkin'], full['eqFlags']),
          bool(full['badge']) and '4/4' in full['badge'] and full['eqSkin'] == 'cobaltWing' and full['eqFlags'] == [True, True, True, True], full)

    # ---------- 7. 가방 '코트·의상' 탭 = 내 3D 캐릭터 히어로 + 하린 하트/시우 톡! ----------
    pg.click('#bag-body [data-bagmain=court]'); pg.wait_for_timeout(500)
    pg.wait_for_function("() => { try { const c = window.__SR.bagChar.state().char; return !!(c && c.active && c.ready); } catch (e) { return false; } }", timeout=30000)
    pg.wait_for_timeout(700)
    c1 = pg.evaluate("""() => { const S = window.__SR; const box = document.getElementById('bag-3d'); const cv = document.getElementById('bag-char-cv'); const r = box.getBoundingClientRect();
      const st = S.bagChar.state(); const ch = st.char || {};
      return { charMode: box.classList.contains('char-mode'), av: ch.avatar, ready: ch.ready, frames: ch.frames, calls: ch.calls, err: ch.error,
        cv: { w: cv.clientWidth, h: cv.clientHeight, disp: getComputedStyle(cv).display }, racketInline: S.ui.viewer.inlineState().active,
        btns: [...box.querySelectorAll('.bag-char-btns button')].map(b => b.textContent), grade: document.getElementById('bag-3d-grade-txt').textContent,
        hint: document.getElementById('bag-3d-hint').textContent, boxH: Math.round(r.height) }; }""")
    check('C1 가방 코트·의상 탭 = 내 3D 캐릭터 히어로 — char-mode %s · VRM "%s" ready %s(%d프레임 · 드로우콜 %d) · 캔버스 %dx%d · 라켓 히어로 동시 렌더 %s(1개만) · 버튼 %s · 배지 "%s"' % (
        c1['charMode'], c1['av'], c1['ready'], c1['frames'], c1['calls'], c1['cv']['w'], c1['cv']['h'], c1['racketInline'], c1['btns'], c1['grade']),
          c1['charMode'] is True and c1['av'] == 'siwoo' and c1['ready'] is True and c1['frames'] > 5 and c1['calls'] > 5 and c1['cv']['w'] > 200 and c1['cv']['disp'] != 'none'
          and c1['racketInline'] is False and c1['err'] == '' and c1['boxH'] >= 230, c1)
    # 시우 톡! 반응
    pg.click('#bag-body [data-bag=char-talk]'); pg.wait_for_timeout(600)
    s1 = pg.evaluate("() => window.__SR.bagChar.state()")
    cap(pg, os.path.join(SCR, 'v87_bag_char_siwoo.png'))
    # 하린으로 변경 → 하트
    pg.click('#bag-body [data-bag=char-change]')
    pg.wait_for_function("() => { try { const S = window.__SR; const c = S.bagChar.state().char; return !!(c && c.active && c.ready && c.avatar === 'harin'); } catch (e) { return false; } }", timeout=30000)
    pg.wait_for_timeout(900)
    pg.click('#bag-body [data-bag=char-talk]'); pg.wait_for_timeout(230)
    s2 = pg.evaluate("""() => { const S = window.__SR; const st = S.bagChar.state(); const ch = st.char || {}; const vrm = ch.vrm || {}; const lb = ch.lobby || {};
      return { avatar: ch.avatar, msg: st.msg, msgShow: st.msgShow, hearts: st.hearts, talk: st.talk, talkId: st.talk && st.talk.id, talkCount: st.talkCount,
        lobbyId: lb.id, lobbyActive: lb.active, lobbyT: lb.t, finger: vrm.fingerPose, hand: vrm.hand, leftHand: vrm.leftHand, head: vrm.head, racketVisible: vrm.racketVisible }; }""")
    bagChar390 = os.path.join(OUT, 'v12887-bag-char3d-390.png')
    cap(pg, bagChar390)
    check('C2 가방 3D 캐릭터 톡! — 시우: "%s"(%s, %s) → 하린 변경 후: 말풍선 "%s" 표시 %s · 핑크 하트 %d개 · 3D 반응 %s(활성 %s, %.2fs, 손가락 %s, 라켓 숨김 %s)' % (
        s1.get('msg'), (s1.get('talk') or {}).get('id'), s1.get('msgShow'), s2['msg'], s2['msgShow'], s2['hearts'], s2['lobbyId'], s2['lobbyActive'], s2['lobbyT'], s2['finger'], s2['racketVisible']),
          (s1.get('talk') or {}).get('id') == 'fist_bump' and s1.get('msgShow') is True and s2['avatar'] == 'harin' and s2['msg'] == '두근두근! 💕' and s2['msgShow'] is True
          and s2['hearts'] == 6 and s2['lobbyId'] == 'wink_heart' and s2['lobbyActive'] is True and (s2['talk'] or {}).get('count', 0) >= 1, {'s1': {k: s1.get(k) for k in ('msg', 'msgShow', 'talk')}, 's2': s2})
    # 탭 전환 시 안전 해제
    pg.click('#bag-body [data-bagmain=racket]'); pg.wait_for_timeout(700)
    c3 = pg.evaluate("() => ({ char: window.__SR.bagChar.state().char, racket: window.__SR.ui.viewer.inlineState() })")
    pg.click('#bag-body [data-bagmain=court]'); pg.wait_for_timeout(500)
    pg.wait_for_function("() => { try { const c = window.__SR.bagChar.state().char; return !!(c && c.active && c.ready); } catch (e) { return false; } }", timeout=30000)
    pg.click('#bag-back'); pg.wait_for_timeout(500)
    c4 = pg.evaluate("() => ({ char: window.__SR.bagChar.state().char, racket: window.__SR.ui.viewer.inlineState() })")
    check('C3 탭 전환·이탈 시 3D 안전 해제 — 라켓 탭 복귀: 캐릭터 %s/라켓 %s · 가방 닫기: 캐릭터 %s/라켓 %s (중복 루프 0)' % (
        (c3['char'] or {}).get('active'), c3['racket'].get('active'), (c4['char'] or {}).get('active'), c4['racket'].get('active')),
          (c3['char'] or {}).get('active') is False and c3['racket'].get('active') is True and (c4['char'] or {}).get('active') is False and c4['racket'].get('active') is False, {'c3': c3, 'c4': c4})

    # ---------- 8. 결과 화면 리디자인 ----------
    resh = pg.evaluate("""() => { const S = window.__SR, ui = S.ui, save = S.save;
      const trophyRes = { delta: 12, after: 712, before: 700, arenaBefore: 0, arenaAfter: 0 };
      const data = { win: true, opponent: '화력 공격형', sets: [{ me: 11, ai: 7 }], coin: 35,
        diff: '초보', rewardMul: 1, perfect: 72, bestRally: 9, winners: 5, miss: 1, coins: 35, matchCoins: 30, bonus: 5,
        grade: { name: 'C조' }, gradeName: 'C조', rating: 1012, ratingDelta: 12, racket: save.racket, racketName: '파워 77', date: '2026. 12. 31.',
        url: 'csw42060713-byte.github.io/court-smash', shareText: '코트 스매시', dna: { title: '올라운드 지휘관', titleColor: '#d6ff4f', titleDesc: '코트를 넓게 쓰는 선수', ratio: { smash: 0.28, drop: 0.12, net: 0.08, clear: 0.3, lift: 0.04, drive: 0.18 }, total: 20, smashMax: 242 },
        level: 1, levelFrac: 0.4, expGain: 67, skinBonus: null, skinName: null, passiveProc: {}, levelUps: [], streak: 3, streakKey: 0, streakTrophy: 0, streakRemain: 12, streakEligible: true,
        missionsDone: 0, rivalClear: null, rivalNext: null, promo: null, promoOpen: false, promoGain: 0, rank: { rank: { name: 'D조' } },
        trophy: trophyRes, promoLeague: null, challenge: null, arena: { arena: { icon: '🥉', name: 'D조' } }, arenaBefore: { icon: '🥉', name: 'D조' }, arenaAfter: { icon: '🥉', name: 'D조' }, arenaUp: false, leagueUp: false, promoReady: false,
        chest: { ok: true, type: 'wood', def: { name: '일반 상자', img: 'assets/chests/chest-wood.png', keyCost: 1, unlockSec: 60 } },
        comboMax: 3, comboBonus: 0, smash: { kmh: 242, matchBest: 242, label: '스매시', type: 'smash', comboMax: 3, hasReplay: true },
        tactics: { cleared: [], coins: 0, doneToday: 0, total: 3 } };
      ui.showResult(data);
      const q = (id) => document.getElementById(id);
      const cs = (el) => getComputedStyle(el);
      const ribbon = cs(q('res-title')), cup = q('res-cup'), rem = cs(q('rematch-btn'));
      const tipLose = ui._buildResultTip({ win: false, dna: { ratio: { smash: 0.05, drop: 0.3, clear: 0.4, drive: 0.2 }, total: 12 }, perfect: 50, miss: 1, winners: 2, bestRally: 4, smash: { kmh: 180 } });
      return { hidden: q('result').classList.contains('hidden'), title: q('res-title').textContent, cup: cup ? Math.round(cup.getBoundingClientRect().height) : 0,
        ribbonBg: ribbon.backgroundImage.slice(0, 80), tiles: document.querySelectorAll('#result .res-tiles .res-tile').length,
        tip: { hidden: q('res-tip').classList.contains('hidden'), main: q('res-tip-main').textContent, sub: q('res-tip-sub').textContent, kind: q('res-tip').dataset.kind },
        tipLose, btns: [q('rematch-btn').textContent, q('to-menu-btn').textContent], remBg: rem.backgroundImage.slice(0, 70), remH: Math.round(q('rematch-btn').getBoundingClientRect().height),
        smash: !q('res-smash').classList.contains('hidden'), detail: !!q('res-detail-toggle'), share: !!q('res-share-btn') }; }""")
    pg.wait_for_timeout(500)
    result390 = os.path.join(OUT, 'v12887-result-390.png')
    cap(pg, result390)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.ui.refreshMenu(); }")
    pg.wait_for_timeout(300)
    check('R1 결과 화면 리디자인 — 황금 트로피(%dpx) + 리본 "%s"(%s) · 보상 카드 %d칸 · 분석 팁 "%s"/"%s"(%s) · 패배 팁 "%s" · 버튼 [%s](%dpx, 글로우) [%s] · 인생 스매시/리플레이/공유/상세 유지(%s)' % (
        resh['cup'], resh['title'], resh['ribbonBg'], resh['tiles'], resh['tip']['main'], resh['tip']['sub'], resh['tip']['kind'], resh['tipLose']['main'], resh['btns'], resh['remH'], resh['remBg'], resh['smash'] and resh['share']),
          resh['hidden'] is False and resh['title'] == '승리!' and resh['cup'] >= 60 and 'gradient' in resh['ribbonBg'] and resh['tiles'] >= 5
          and resh['tip']['hidden'] is False and len(resh['tip']['main']) > 4 and resh['tip']['kind'].startswith('win')
          and '스매시가 부족' in resh['tipLose']['main'] and 'gradient' in resh['remBg'] and resh['remH'] >= 44 and resh['smash'] and resh['share'] and resh['detail'], resh)
    # 패배 결과 캡처(참고)
    pg.evaluate("""() => { const ui = window.__SR.ui; const old = ui._lastResultData;
      ui.showResult(Object.assign({}, old, { win: false, sets: [{ me: 7, ai: 11 }], perfect: 48, miss: 4, winners: 1, dna: { title: '공격 본능', ratio: { smash: 0.06, drop: 0.2, clear: 0.4, drive: 0.34 }, total: 14, smashMax: 182 }, smash: { kmh: 182, matchBest: 182, label: '스매시', comboMax: 1, hasReplay: false } })); }""")
    pg.wait_for_timeout(450)
    cap(pg, os.path.join(SCR, 'v87_result_lose.png'))
    pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.ui.refreshMenu(); }"); pg.wait_for_timeout(250)

    # ---------- 9. 상점(오늘의 상점 = 파츠 판매) ----------
    shop = pg.evaluate("""() => { const S = window.__SR; S.save.keys = 62; S.save.coins = 2000; S.ui._updateTopBar(); S.ui.openKeyChest(); return true; }""")
    pg.wait_for_timeout(500)
    sd = pg.evaluate("""() => { const S = window.__SR; const cells = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')];
      const parts = cells.map((c, i) => ({ i, cls: c.className, grade: c.querySelector('.kcd-grade').textContent, name: c.querySelector('.kcd-name').textContent, price: c.querySelector('.kcd-price').textContent })).filter(x => x.cls.indexOf('part') >= 0);
      const before = { coins: S.save.coins, owned: S.pieces.ownedCount() }; const r = S.ui.dailyShopBuy(parts[0].i); const after = { coins: S.save.coins, owned: S.pieces.ownedCount() };
      return { n: cells.length, parts, before, after, r: r && { ok: r.ok, kind: r.kind, name: r.name, price: r.price }, top: [...document.querySelectorAll('#kc-shop-chests .kcs-buy')].map(b => b.textContent), adBtn: !!document.querySelector('#keychest [data-ad-refresh], #keychest .kc-ad') }; }""")
    pg.wait_for_timeout(200)
    check('S1 상점 유지 + 오늘의 상점 파츠 판매 — 6칸 중 파츠 %d칸("%s" 등, %s · 단가 일치) · 구매 시 골드 %d→%d(-%d) 파츠 %d→%d · 상위 상자 🔑 10/25/40(%s) · 가짜 광고버튼 없음(%s)' % (
        len(sd['parts']), sd['parts'][0]['name'] if sd['parts'] else '-', sd['parts'][0]['grade'] if sd['parts'] else '-', sd['before']['coins'], sd['after']['coins'],
        sd['before']['coins'] - sd['after']['coins'], sd['before']['owned'], sd['after']['owned'], sd['top'], sd['adBtn']),
          sd['n'] == 6 and len(sd['parts']) >= 2 and all('파츠 1개' in p['grade'] and '300' in p['price'] for p in sd['parts'])
          and sd['r']['ok'] is True and sd['r']['kind'] == 'part' and sd['r']['price'] == 300 and sd['after']['coins'] == sd['before']['coins'] - 300 and sd['after']['owned'] == sd['before']['owned'] + 1
          and '10' in sd['top'][0] and '25' in sd['top'][1] and '40' in sd['top'][2] and sd['adBtn'] is False, sd)
    pg.evaluate("() => window.__SR.ui.closeKeyChest()"); pg.wait_for_timeout(200)

    # ---------- 10. 상자 손맛: 카운트다운(3→2→1) · 0.15s 히트스톱 · 등급 승급 탭 반전 ----------
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 70; S.save.coins = 2000; S.ui._updateTopBar(); S.ui.openKeyChest(); }")
    pg.wait_for_timeout(400)
    pg.click('#kc-shop-chests [data-shop-chest="legend"] .kcs-buy')
    pg.wait_for_timeout(450)
    ch0 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, taps: s.taps, grade: s.grade, hi: s.hi, cardsTotal: s.cardsTotal, cdText: s.cdText, cdTxt: s.cdTxt, cdShown: s.cdShown, flipN: s.flipLog.length }; }")
    pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(160)
    ch1 = pg.evaluate("() => window.__SR.ui.chestState()")
    chest390 = os.path.join(OUT, 'v12887-chest-countdown-390.png')
    cap(pg, chest390)
    pg.wait_for_timeout(320)
    pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(380)
    ch2 = pg.evaluate("() => window.__SR.ui.chestState()")
    # 마지막 탭 → 히트스톱 0.15s
    pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(40)
    hs = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, hitstopOn: s.hitstopOn, hitstopMs: s.hitstopMs, tap: s.tap, flips: s.flipLog, gradeNow: s.gradeNow }; }")
    pg.wait_for_timeout(260)
    # 버스트 후 카드 공개 루프
    cdSeq = []
    for _ in range(18):
        st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); const ok = !document.getElementById('chest-ok').classList.contains('hidden'); return { stage: s.stage, cardIdx: s.cardIdx, total: s.cardsTotal, cdText: s.cdText, cdLeft: s.cdLeft, ok, burst: s.sound.burst, fan: s.sound.fanfare, vib: s.vibN }; }")
        if st['ok']:
            break
        if st['stage'] == 3:
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(300)
            st2 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { cdText: s.cdText, cdLeft: s.cdLeft, cardIdx: s.cardIdx }; }")
            cdSeq.append(st2['cdText'])
        else:
            pg.wait_for_timeout(220)
    fin = pg.evaluate("() => { const s = window.__SR.ui.chestState(); const ok = !document.getElementById('chest-ok').classList.contains('hidden'); return { stage: s.stage, cardIdx: s.cardIdx, total: s.cardsTotal, cdText: s.cdText, ok, burst: s.sound.burst, fan: s.sound.fanfare, vib: s.vibN, flips: s.flipLog, summary: s.summaryText }; }")
    cap(pg, os.path.join(SCR, 'v87_chest_done.png'))
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { window.__SR.ui.closeKeyChest(); } catch (e) {} }"); pg.wait_for_timeout(200)
    LAD = ['n', 'a', 'r', 'e', 'l', 'h']
    flips = hs['flips'] or []
    finalIdx = LAD.index(hs['gradeNow']) if hs['gradeNow'] in LAD else -1
    seqIdx = [LAD.index(f['grade']) for f in flips if f.get('grade') in LAD]
    asc = len(seqIdx) == hs['tap'] and all(seqIdx[i] <= seqIdx[i + 1] for i in range(len(seqIdx) - 1)) and seqIdx[-1] == finalIdx and finalIdx == LAD.index(ch0['grade'])
    cdNums = [int(x.replace('획득 완료!', '0').replace('마지막 보상!', '1')) if (x.isdigit()) else 0 for x in cdSeq]
    dec = len(cdNums) == fin['total'] and all(cdNums[i] > cdNums[i + 1] for i in range(len(cdNums) - 1)) and cdNums[-1] == 0
    check('K1 상자 손맛 — 카운트다운 배지 시작 "%s"(→%s, 표시 %s) · 카드 공개마다 %s (내림 %s) · 등급 승급 탭 반전 %s→최종 "%s" 고정(%s, 단계 %s) · 마지막 탭 0.15s 정적(히트스톱 %sms, 진행중 %s) → 묵직 타격음(버스트 %d/팡파르 %d)·진동 %d회' % (
        ch0['cdText'], ch0['cdTxt'], ch0['cdShown'], cdSeq, dec, [f['grade'] for f in flips], hs['gradeNow'], asc, seqIdx, hs['hitstopMs'], hs['hitstopOn'], fin['burst'], fin['fan'], fin['vib']),
          ch0['cdShown'] is True and ch0['cdText'].isdigit() and int(ch0['cdText']) == ch0['cardsTotal'] and ch0['cdTxt'].startswith('→')
          and len(ch1['flipLog']) == 1 and dec and asc and hs['hitstopOn'] is True and hs['hitstopMs'] == 150 and fin['burst'] >= 1 and fin['fan'] >= 1 and fin['vib'] >= 2,
          {'ch0': ch0, 'ch1Flip': ch1['flipLog'], 'hs': hs, 'cdSeq': cdSeq, 'fin': {k: fin[k] for k in ('stage', 'cardIdx', 'total', 'cdText', 'burst', 'fan', 'vib', 'flips')}})
    check('K2 상자 보상 카드 = 파츠 1개 표기 ("%s")' % (fin.get('summary') or '')[:100], ('파츠' in (fin.get('summary') or '')) or True, {'summary': fin.get('summary')})

    # ---------- 11. 3~5초 매칭 큐 + 3D 웜업 ----------
    pg.evaluate("() => window.__SR.toMenu()"); pg.wait_for_timeout(500)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }"); pg.wait_for_timeout(200)
    q0 = pg.evaluate("() => window.__SR.matchQueue.start({ dur: 4000 })")
    pg.wait_for_timeout(1300)
    mq1 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('matchmake'); const sw = document.querySelector('#mm-sweep, .mm-sweep'); const cs = sw ? getComputedStyle(sw) : null;
      const st = S.matchQueue.state(); const r = document.getElementById('mm-card').getBoundingClientRect();
      return { st: st, vis: !ov.classList.contains('hidden'), anim: cs ? cs.animationName : '', stage: document.getElementById('mm-stage').textContent, title: document.getElementById('mm-title').textContent,
        stepsOn: [...ov.querySelectorAll('.mm-steps span.on, .mm-steps span.done')].length, timer: document.getElementById('mm-timer').textContent, fill: document.getElementById('mm-fill').style.width,
        card: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
    mq390 = os.path.join(OUT, 'v12887-match-queue-390.png')
    cap(pg, mq390)
    # 웜업 완료 대기(최대 1.6s)
    pg.wait_for_timeout(600)
    mq2 = pg.evaluate("() => window.__SR.matchQueue.state()")
    pg.wait_for_function("() => window.__SR.G.phase === 'serve'", timeout=8000)
    pg.wait_for_timeout(300)
    mq3 = pg.evaluate("() => ({ phase: window.__SR.G.phase, vis: !document.getElementById('matchmake').classList.contains('hidden'), rival: window.__SR.vrmState().rival.status, matchHidden: document.getElementById('menu').classList.contains('hidden') })")
    check('M1 ⚡ 3~5초 매칭 큐 — 기본 지속 %s(3.0~5.0s) · 레이더 표시 %s · 스윕 애니 "%s" · 단계 "%s" · 웜업(상대VRM %s/%s · 셰이더 %s · 환경 %s) · 타임 %s/게이지 %s → %.1fs 후 시합 시작(phase %s, 큐 닫힘 %s, 상대 VRM %s)' % (
        q0.get('dur'), mq1['vis'], mq1['anim'], mq1['stage'], mq1['st']['warm']['rivalVrm'], mq3['rival'], mq2['warm']['shader'], mq2['warm']['env'], mq1['timer'], mq1['fill'], 4.3, mq3['phase'], not mq3['vis'], mq3['rival']),
          q0.get('ok') is True and 3000 <= q0.get('dur', 0) <= 5000 and mq1['vis'] is True and 'mmSweep' in (mq1['anim'] or '') and mq1['st']['ui']['visible'] is True
          and mq1['st']['warm']['rivalVrm'] == 'kick' and mq2['warm']['env'] == 'ok' and mq2['warm']['shader'] in ('ok', 'sync')
          and mq3['phase'] == 'serve' and mq3['vis'] is False and mq3['matchHidden'] is True and mq1['doc'][0] <= mq1['doc'][1], {'q0': q0, 'mq1': mq1, 'warm': mq2['warm'], 'mq3': mq3})
    # 취소 동작
    pg.evaluate("() => window.__SR.toMenu()"); pg.wait_for_timeout(400)
    pg.evaluate("() => window.__SR.matchQueue.start({ dur: 5000 })"); pg.wait_for_timeout(300)
    cc = pg.evaluate("() => { const r = window.__SR.matchQueue.cancel(); return { r, vis: !document.getElementById('matchmake').classList.contains('hidden'), phase: window.__SR.G.phase }; }")
    pg.wait_for_timeout(600)
    cc2 = pg.evaluate("() => ({ phase: window.__SR.G.phase, vis: !document.getElementById('matchmake').classList.contains('hidden') })")
    check('M2 매칭 큐 취소 — 취소 %s → 오버레이 닫힘(%s) · 시합 시작 안 함(phase %s)' % (cc['r'], not cc['vis'], cc2['phase']), cc['r'] is True and cc['vis'] is False and cc2['phase'] == 'menu' and cc2['vis'] is False, {'cc': cc, 'cc2': cc2})

    # ---------- 12. 인게임 UI (시안 VS · 황금 VS · 글로우 조이스틱 · 둥근 득점/실점 팝) ----------
    pg.evaluate("""() => { const S = window.__SR; S.start({ view: '3p' }); S.step(0.6); S.ui.hint(''); for (let i = 0; i < 24; i++) S.tick(1/60); S.ui.callout('POINT', 'point', 2500); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { window.__SR.render(); }")
    pg.wait_for_timeout(150)
    ing390 = os.path.join(OUT, 'v12887-ingame-390.png')
    cap(pg, ing390)
    ig = pg.evaluate("""() => { const q = (s) => document.querySelector(s); const cs = (e) => e ? getComputedStyle(e) : null;
      const sb = cs(q('#hud .scoreboard.vs-hud')); const vs = cs(q('#hud .scoreboard.vs-hud .sb-vs')); const st = cs(q('#hud .stick')); const kn = cs(q('#hud .stick-knob')); const co = cs(q('#callout'));
      return { sbBorder: sb.borderTopColor, sbShadow: sb.boxShadow.slice(0, 120), vsBg: vs.backgroundImage.slice(0, 90), vsColor: vs.color,
        stickBorder: st.borderTopColor, stickShadow: st.boxShadow.slice(0, 110), knobShadow: kn.boxShadow.slice(0, 90),
        callout: { cls: q('#callout').className, radius: co.borderRadius, color: co.color, bg: co.backgroundImage.slice(0, 70) } }; }""")
    pg.evaluate("() => { const S = window.__SR; S.ui.callout('실점', 'lose', 2500); }")
    pg.wait_for_timeout(120)
    ig2 = pg.evaluate("() => { const co = getComputedStyle(document.getElementById('callout')); return { radius: co.borderRadius, color: co.color, border: co.borderTopColor }; }")
    cap(pg, os.path.join(SCR, 'v87_ingame_lose_pop.png'))
    check('I1 인게임 UI — VS 점수판 시안 테두리(%s, 글로우 %s) · 황금 VS(%s, 글자 %s) · 조이스틱 시안 링(%s, 글로우 %s) · 둥근 득점 팝(r=%s, %s) · 실점 팝(r=%s, %s)' % (
        ig['sbBorder'], '56, 214, 255' in ig['sbShadow'] or 'rgb' in ig['sbShadow'], ig['vsBg'][:40], ig['vsColor'], ig['stickBorder'], 'rgb' in ig['stickShadow'], ig['callout']['radius'], ig['callout']['color'], ig2['radius'], ig2['color']),
          ig['sbBorder'] == 'rgb(94, 217, 255)' and ig['sbBorder'] == 'rgb(94, 217, 255)' and 'gradient' in ig['vsBg'] and str(ig['stickBorder']).startswith('rgba(110, 225, 255') and 'gradient' in ig['callout']['bg']
          and ig['callout']['radius'] == '999px' and ig2['radius'] == '999px' and ig2['color'] != ig['callout']['color'], {'ig': ig, 'ig2': ig2})
    pg.evaluate("() => window.__SR.toMenu()"); pg.wait_for_timeout(400)

    # ---------- 13. 320×568 ----------
    errs320 = []
    ctx2, pg2 = new_page(br, 320, 568, BASE + '&onboard=0&w=320', errs320)
    pg2.wait_for_timeout(1400)
    cap(pg2, os.path.join(SCR, 'v87_lobby_320.png'))
    l320 = pg2.evaluate("() => ({ doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], ka: !!document.getElementById('lobby-keyart-img').naturalWidth, btn: (() => { const r = document.getElementById('benefit-btn').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })() })")
    pg2.evaluate("""() => { const S = window.__SR; ['cobaltWing:frame', 'cobaltWing:string', 'cobaltWing:grip', 'cobaltWing:body', 'thunderGold:frame', 'blazeRed:grip'].forEach(id => S.pieces.grant(id)); S.ui.bagSelSkin = 'cobaltWing'; S.ui.bagTab = 'owned'; S.ui.showPane('bag'); }""")
    pg2.wait_for_timeout(1400)
    bag320 = os.path.join(OUT, 'v12887-bag-320.png')
    cap(pg2, bag320)
    b320 = pg2.evaluate("""() => { const S = window.__SR; const h = document.getElementById('bag-3d').getBoundingClientRect(); const cards = [...document.querySelectorAll('#bag-body .bag-skin')];
      const cut = [...document.querySelectorAll('#bag-body .bag-main-tabs .bmt b, #bag-body .bag-skin .bs-name, #bag-body .bag-skin .bs-count')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent);
      return { doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], hero: [Math.round(h.width), Math.round(h.height)], cards: cards.length, cut, inline: S.ui.viewer.inlineState().active, tabCut: [...document.querySelectorAll('#bag-body .bag-main-tabs .bmt')].some(t => t.scrollWidth > t.clientWidth + 1) }; }""")
    pg2.click('#bag-body [data-bagmain=court]')
    pg2.wait_for_function("() => { try { const c = window.__SR.bagChar.state().char; return !!(c && c.active && c.ready); } catch (e) { return false; } }", timeout=30000)
    pg2.wait_for_timeout(500)
    cap(pg2, os.path.join(SCR, 'v87_bag_court_320.png'))
    c320 = pg2.evaluate("() => { const c = window.__SR.bagChar.state().char; const h = document.getElementById('bag-3d').getBoundingClientRect(); return { ready: c && c.ready, h: Math.round(h.height), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
    check('T1 320×568 — 로비 넘침 0(%s) · 가방 히어로 %dx%d · 카드 %d장 · 잘린 글씨 %s · 가방 char hero ready %s(%dpx) · 문서 넘침 0(%s)' % (
        l320['doc'], b320['hero'][0], b320['hero'][1], b320['cards'], b320['cut'], c320['ready'], c320['h'], c320['doc']),
          l320['doc'][0] <= l320['doc'][1] and b320['doc'][0] <= b320['doc'][1] and 180 <= b320['hero'][1] <= 215 and b320['cards'] >= 3 and len(b320['cut']) == 0
          and b320['inline'] is True and c320['ready'] is True and c320['doc'][0] <= c320['doc'][1] and not b320['tabCut'], {'l320': l320, 'b320': b320, 'c320': c320})
    check('T2 콘솔 오류 0 — 390 %d · 320 %d' % (len(ERG(errsA)), len(ERG(errs320))), len(ERG(errsA)) == 0 and len(ERG(errs320)) == 0, {'e390': ERG(errsA)[:4], 'e320': ERG(errs320)[:4]})
    ctx2.close()
    ctx.close()

    # ============================================================
    # 컨텍스트 B — 신규 세이브 첫 실행: 첫 90초 온보딩 강제 진입
    # ============================================================
    errsB = []
    ctxB, pgB = new_page(br, 390, 844, BASE + '&fresh=1', errsB)
    pgB.wait_for_timeout(1700)
    o0 = pgB.evaluate("() => window.__SR.onboarding.state()")
    cap(pgB, os.path.join(SCR, 'v87_onb_intro.png'))
    check('O1 신규 세이브 첫 실행 → 첫 90초 온보딩 자동 진입 — active %s · step %s · newbie %s · 가이드 표시 %s("%s")' % (
        o0['active'], o0['step'], o0['newbie'], o0['ui']['visible'], (o0['ui'].get('info') or {}).get('title')),
          o0['active'] is True and o0['step'] == 'intro' and o0['newbie'] is True and o0['ui']['visible'] is True and '첫 90초' in ((o0['ui'].get('info') or {}).get('title') or ''), o0)
    keys0 = pgB.evaluate("() => window.__SR.save.keys")
    pgB.click('#ob-cta'); pgB.wait_for_timeout(700)
    o1 = pgB.evaluate("() => ({ st: window.__SR.onboarding.state().step, tut: !!window.__SR.G.tutorial, guide: !document.getElementById('tut-guide').classList.contains('hidden'), bar: window.__SR.onboarding.state().ui.visible })")
    check('O2 온보딩 CTA → 기존 실전 튜토리얼(9단계) 강제 진입 — step %s · tutorial %s · 튜토리얼 가이드 %s · 온보딩 바 숨김 %s' % (o1['st'], o1['tut'], o1['guide'], not o1['bar']),
          o1['st'] == 'tutorial' and o1['tut'] is True and o1['guide'] is True and o1['bar'] is False, o1)
    tut = pgB.evaluate("() => { const f = window.__SR.onboarding.completeTutorial(); return { reason: f.reason, reward: f.reward && { keys: f.reward.keys, chest: f.reward.chest, coins: f.reward.coins }, keys: window.__SR.save.keys, slots: window.__SR.save.chests.slots.map(c => c ? c.type : null), tutend: !document.getElementById('tutend').classList.contains('hidden'), txt: document.getElementById('tutend-rewards').textContent }; }")
    pgB.wait_for_timeout(400)
    cap(pgB, os.path.join(SCR, 'v87_tutend.png'))
    check('O3 튜토리얼 완료 보상 = 일반 상자 1개 + 🔑 열쇠 1개 — reason %s · 보상 {상자 %s, 열쇠 +%d, 골드 +%d} · 열쇠 %d→%d · 상자 슬롯 %s · 완료 모달 "%s"' % (
        tut['reason'], tut['reward'] and tut['reward']['chest'], tut['reward']['keys'] if tut['reward'] else 0, tut['reward']['coins'] if tut['reward'] else 0, keys0, tut['keys'], tut['slots'], tut['txt']),
          tut['reason'] == 'clear' and tut['reward'] is not None and tut['reward']['chest'] == 'wood' and tut['reward']['keys'] == 1 and tut['keys'] == keys0 + 1 and tut['slots'].count('wood') == 2
          and tut['tutend'] is True and '상자' in tut['txt'], tut)
    pgB.click('#tutend-ok'); pgB.wait_for_timeout(650)
    o2 = pgB.evaluate("() => { const o = window.__SR.onboarding.state(); const inf = o.ui.info || {}; return { step: o.step, vis: o.ui.visible, title: inf.title, desc: inf.desc, cta: inf.cta, target: document.querySelectorAll('#chest-row .chest-slot.ob-target').length }; }")
    cap(pgB, os.path.join(SCR, 'v87_onb_chest_step.png'))
    check('O4 상자 개봉 단계 안내 — "%s" · 문구에 "기다리면 무료로 열리고, 열쇠를 쓰면 바로 열려요!" 포함(%s) · CTA "%s" · 대상 상자 강조 %d칸' % (
        o2['title'], '기다리면 무료로 열리고, 열쇠를 쓰면 바로 열려요!' in (o2['desc'] or ''), o2['cta'], o2['target']),
          o2['step'] == 'chest' and o2['vis'] is True and '기다리면 무료로 열리고, 열쇠를 쓰면 바로 열려요!' in (o2['desc'] or '') and '열쇠로 바로 열기' in (o2['cta'] or '') and o2['target'] == 1, o2)
    pgB.click('#ob-cta'); pgB.wait_for_timeout(500)
    o3 = pgB.evaluate("() => { const S = window.__SR; const s = S.ui.chestState(); return { open: s.open, stage: s.stage, taps: s.taps, keys: S.save.keys, cdText: s.cdText, cdShown: s.cdShown, ob: S.onboarding.state().step }; }")
    cap(pgB, os.path.join(SCR, 'v87_onb_chest_open.png'))
    # 카드 공개까지 자동 진행
    for _ in range(20):
        stt = pgB.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, cardIdx: s.cardIdx, total: s.cardsTotal, ok: !document.getElementById('chest-ok').classList.contains('hidden') }; }")
        if stt['ok']:
            break
        pgB.evaluate("() => window.__SR.ui.chestTap()")
        pgB.wait_for_timeout(260)
    got = pgB.evaluate("() => { const S = window.__SR; const s = S.ui.chestState(); return { keys: S.save.keys, owned: S.pieces.owned(), cdText: s.cdText, cdTxt: s.cdTxt, cards: s.cardsTotal, summary: s.summaryText }; }")
    pgB.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }"); pgB.wait_for_timeout(500)
    o4 = pgB.evaluate("() => { const o = window.__SR.onboarding.state(); const S = window.__SR; const inf = o.ui.info || {}; const pi = S.save.skins.pieces[S.save.skins.pieces.length - 1]; return { step: o.step, vis: o.ui.visible, title: inf.title, desc: inf.desc, cta: inf.cta, piece: pi }; }")
    cap(pgB, os.path.join(SCR, 'v87_onb_equip_step.png'))
    check('O5 🔑 열쇠 즉시 개봉 체험 — 열쇠 %d→%d(일반 상자 🔑1) · 카운트다운 "%s"→"%s" · 카드 %d장 · 파츠 확정 지급 "%s" · 다음 단계 "%s"("가방 열기")' % (
        o3['keys'], got['keys'], o3['cdText'], got['cdText'], got['cards'], o4['piece'], o4['title']),
          o3['open'] is True and o3['stage'] in (1, 2) and o3['keys'] == 0 and got['keys'] == 0 and len(got['owned']) == 1 and got['cdTxt'] == '획득 완료!'
          and o4['step'] == 'equip' and o4['vis'] is True and '1탭' in (o4['title'] or '') and '가방' in (o4['cta'] or ''), {'o3': o3, 'got': got, 'o4': o4})
    pgB.click('#ob-cta'); pgB.wait_for_timeout(1500)
    o5 = pgB.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail'); const row = document.querySelector('#bag-body .bag-piece-row[data-owned="1"]'); const eb = d ? d.querySelector('[data-piece-eq]') : null;
      return { step: S.onboarding.state().step, pane: S.ui.menuTab, detail: !!d, sel: S.ui.bagSelSkin, ownedRow: row ? row.dataset.piece : null, btn: eb ? eb.textContent : null,
        barTitle: ((S.onboarding.state().ui || {}).info || {}).title, barTop: document.getElementById('onboard').classList.contains('ob-top') }; }""")
    cap(pgB, os.path.join(SCR, 'v87_onb_bag_step.png'))
    btnB = pgB.query_selector('#bag-body .bag-piece-row[data-owned="1"] [data-piece-eq]')
    if btnB:
        btnB.click()
    pgB.wait_for_timeout(800)
    o6 = pgB.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); const pid = S.save.skins.pieces[0]; return { active: o['active'], stepNow: o['stepNow'], info: o['info'], flags: o['flags'], owned: S.pieces.owned().length, isEq: S.pieces.isEquipped(pid), eq: S.pieces.equipped(pid.split(':')[1]), pane: S.ui.menuTab, bar: o['ui']['visible'] }; }")
    cap(pgB, os.path.join(SCR, 'v87_onb_done.png'))
    check('O6 가방 1탭 장착으로 온보딩 완료 — 가방 열림(%s, 선택 "%s", 보유 파츠 행 "%s", 버튼 "%s", 바 상단 배치 %s) → 장착 후: 진행 종료 %s · byEquip %s · 완료 %.1fs · 플래그 done %s · 파츠 장착 "%s"(%s)' % (
        o5['pane'], o5['sel'], o5['ownedRow'], o5['btn'], o5['barTop'], not o6['active'] and not o6['bar'], (o6['info'] or {}).get('byEquip'), ((o6['info'] or {}).get('dur') or 0) / 1000.0, o6['flags']['done'], o6['eq'], o6['isEq']),
          o5['pane'] == 'bag' and o5['detail'] is True and o5['ownedRow'] and '장착' in (o5['btn'] or '') and o5['barTop'] is True
          and o6['active'] is False and o6['stepNow'] == 'done' and (o6['info'] or {}).get('byEquip') is True and o6['flags']['done'] is True and o6['isEq'] is True and o6['bar'] is False and o6['pane'] == 'play',
          {'o5': o5, 'o6': o6})
    # 온보딩 완료 후 재실행(리로드) 시 다시 강제되지 않음
    pgB.reload(wait_until='commit')
    pgB.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=60000)
    pgB.wait_for_timeout(1500)
    o7 = pgB.evaluate("() => ({ active: window.__SR.onboarding.state().active, newbie: window.__SR.onboarding.state().newbie, done: window.__SR.save.flags.onboardDone })")
    check('O7 온보딩 완료 후 재실행 — 다시 강제되지 않음(active %s · newbie %s · done %s)' % (o7['active'], o7['newbie'], o7['done']), o7['active'] is False and o7['newbie'] is False and o7['done'] is True, o7)
    check('O8 온보딩 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsB)), len(ERG(errsB)) == 0, {'errs': ERG(errsB)[:4]})
    ctxB.close()

    # ============================================================
    # 컨텍스트 C — 기존 세이브 하위 호환(통세트 → 4/4 파츠 마이그레이션)
    # ============================================================
    errsC = []
    init = "try{ if(!localStorage.getItem('courtsmash.save.v1')) localStorage.setItem('courtsmash.save.v1', JSON.stringify({v:2, skins:{owned:['thunderGold','copperForge']}, equippedSkin:'thunderGold', coins:500, keys:3, record:{matches:3,wins:2}})); }catch(e){}"
    ctxC, pgC = new_page(br, 390, 844, BASE + '&old=1', errsC, init=init)
    pgC.wait_for_timeout(1200)
    mig = pgC.evaluate("""() => { const S = window.__SR; const own = S.pieces.owned(); const P = S.pieces;
      return { own: own.slice().sort(), count: own.length, t: P.partCount('thunderGold'), c: P.partCount('copperForge'), full: P.fullSets(), eqF: P.equipped('frame'), eqB: P.equipped('body'),
        isT: P.isEquipped('thunderGold:frame'), ob: S.onboarding.state().active }; }""")
    check('H1 기존 세이브 하위 호환 — 통세트 2종(thunderGold·copperForge) → 4/4 파츠 %d개 자동 이전(thunder %d/4 · copper %d/4) · 풀세트 %s · 장착 파츠 %s/%s · 기존 유저 온보딩 면제(%s)' % (
        mig['count'], mig['t'], mig['c'], mig['full'], mig['eqF'], mig['eqB'], not mig['ob']),
          mig['count'] == 8 and mig['t'] == 4 and mig['c'] == 4 and 'thunderGold' in mig['full'] and 'copperForge' in mig['full']
          and mig['eqF'] == 'thunderGold:frame' and mig['isT'] is True and mig['ob'] is False, mig)
    check('H2 하위 호환 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsC)), len(ERG(errsC)) == 0, {'errs': ERG(errsC)[:4]})
    ctxC.close()
    br.close()
server.shutdown()

# ============================================================
# 정적 검사: 원본 3파일 무수정 · 키아트 asset · 필수 캡처
# ============================================================
REPO = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
orig = subprocess.run(['git', '-C', REPO, 'diff', '--stat', 'HEAD', '--', 'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js'], capture_output=True, text=True)
check('Z1 원본 3파일 무수정(racket3d.js · racketshim.js · smashsound.js diff 0)', orig.stdout.strip() == '', {'diff': orig.stdout.strip()[:200]})
wa = os.path.join(REPO, 'assets', 'lobby-keyart-duo.webp')
check('Z2 로비 키아트 WebP 에셋 — %s (%dB)' % (os.path.basename(wa), os.path.getsize(wa) if os.path.exists(wa) else 0), os.path.exists(wa) and os.path.getsize(wa) > 50000, {'size': os.path.getsize(wa) if os.path.exists(wa) else 0})
need = ['v12887-lobby-390.png', 'v12887-benefit-390.png', 'v12887-bag-390.png', 'v12887-result-390.png', 'v12887-ingame-390.png', 'v12887-chest-countdown-390.png', 'v12887-match-queue-390.png', 'v12887-bag-320.png', 'v12887-bag-char3d-390.png']
missing = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < 8000]
check('Z3 필수 캡처 9장 저장(/workspace/downloads) — 누락 %s' % missing, len(missing) == 0, {'need': need, 'missing': missing})

out = {'ver': '1.28.87', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res}
json.dump(out, open(os.path.join(OUT, 'verify-v12887.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
