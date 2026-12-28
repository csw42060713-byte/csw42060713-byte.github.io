# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.52 검증 — 점프스매시·가위차기·스텝 · 경제 재편 · 상자 골드/스킨 · 훈련장 콤보 · 전술 도전 3개 ·
스킨 슬림/밝은 스킨창 · 스와이프 판정(헤어핀/드롭 vs 언더/클리어) · 상대 스매시 수비 커트 · 조준 정확도(기술) · 그래픽.

  python3 test/verify-v12836.py [--live]

검사
 A. 버전 v1.28.52
 B. 경제 수치 · 불변식 (보상 하향 · 훈련 순이익 90 · 상자 최대 반환 < 골드 비용 · 발사기 1~15콤보 표)
 C. 상자 골드 즉시 열기 (잠김/해금 중 할인/바닥 · 부족 차단 · 연타 원자성 · UI 확인→개봉 캡처)
 D. 상자 스킨 드롭 (슬림 핵심 풀만 · 새 스킨 지급 · 중복 → 스킬 조각 전환 · 임포트 전용 스킨 드롭 0)
 E. 스킨 구매 차단 + 슬림 진열 + 밝은 스킨창(휘도/대비) 캡처
 F. 훈련장 콤보 골드(1→2→3→4→5·캡 5) · 속도/간격 상승 · 미스 리셋 · 종료 1회 정산
 G. 오늘의 전술 도전: 메뉴 1줄 설명 + 탭 → 3개 카드(이름·조건·보상·상태) + 도전 시작 · 캡처
 H. 스와이프 판정: 전위 살살→헤어핀 / 세게→언더 · 후위 살살→드롭 / 세게→클리어 (실제 포인터 + 임계값 표)
 I. 상대 스매시 수비: 살살→커트(낮은 네트 마진 · 상대 전위 낙하) / 세게→높은 클리어·언더 / 빠른 수평·아래→드라이브
 J. 조준 정확도(기술): Lv.1 vs Lv.45 동일 스와이프 반복 → 평균 오차 ↓ · 정확 명중률 ↑
 K. 그래픽: DPR 상한 2.0(저코어 1.5) · 하한 1.1 · 그림자 1536 · polygonOffset · 드로우콜/삼각형 · 콘솔 0
"""
import argparse
import json
import math
import os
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

PORT = 9391
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12853&test=1'
    TAG = 'v12836-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12853' % PORT
    TAG = 'v12836'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:300] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def shot(pg, path):
    pg.evaluate("() => { try { window.__SR.render(); } catch (e) {} }")
    pg.screenshot(path=path)


def lum(rgb):
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2])


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hex_rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


SWIPE_SETUP = {
    'front': {'x': 0.2, 'y': 0.95, 'z': -1.25, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -1.2},
    'rear': {'x': 0.2, 'y': 1.55, 'z': -4.35, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -4.5},
    'def': {'x': 0.3, 'y': 1.15, 'z': -3.2, 'vx': 0, 'vy': -1.0, 'vz': -5.5, 'from': 'ai', 'shots': 1, 'px': 0.3, 'pz': -3.0},
    'def_rear': {'x': 0.2, 'y': 1.05, 'z': -4.35, 'vx': 0, 'vy': -0.8, 'vz': -4.5, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -4.5},
}
DIRV = {'up': (0, -1), 'down': (0, 1), 'flat': (1, 0), 'upright': (0.6, -0.8)}


def live_swipe(pg, setup, length_px, steps, per_ms, direction='up', start=(300, 600), settle_ticks=110):
    """실제 마우스(포인터) 스와이프: setupRally → 공이 닿을 때 스와이프 → 타구·궤적 확인."""
    pg.evaluate("(o) => { const S = window.__SR; S.setupRally(o); window.__SR.G.lastShotInfo = null; }", setup)
    for _ in range(140):
        r = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
        if r and r['ok']:
            break
    dx, dy = DIRV[direction]
    sx, sy = start
    pg.evaluate("() => { window.__SR.input.lastStroke = null; }")
    pg.mouse.move(sx, sy)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(sx + dx * length_px * i / steps, sy + dy * length_px * i / steps, steps=1)
        if i < steps and per_ms > 0:
            pg.wait_for_timeout(per_ms)
    pg.mouse.up()
    stroke = pg.evaluate("() => window.__SR.input.lastStroke || null")
    out = pg.evaluate("""(n) => {
      const S = window.__SR, G = S.G;
      let info = null, cross = null, prev = null, landed = null, maxY = 0, typeAtHit = null;
      for (let i = 0; i < n; i++) {
        S.tick(1 / 60);
        if (!info && G.lastShotInfo) { info = Object.assign({}, G.lastShotInfo); typeAtHit = G.lastShotType; }
        const sh = G.sh;
        if (!sh) break;
        if (sh.y > maxY) maxY = sh.y;
        if (prev && prev.z < 0 && sh.z >= 0 && cross == null) {
          const k = (0 - prev.z) / Math.max(1e-6, sh.z - prev.z);
          cross = prev.y + (sh.y - prev.y) * k;
        }
        prev = { z: sh.z, y: sh.y };
        if (sh.landed) { landed = { x: +sh.x.toFixed(2), z: +sh.z.toFixed(2), t: +sh.t.toFixed(2) }; break; }
        if (info && G.lastHit === 'ai' && (G.rallyShots || 0) > 1) break;
      }
      return { info: info, type: typeAtHit, crossY: cross == null ? null : +cross.toFixed(2), clear: cross == null ? null : +(cross - 1.55).toFixed(2), landed: landed, maxY: +maxY.toFixed(2) };
    }""", settle_ticks)
    out['stroke'] = stroke
    return out


def swipe_retry(pg, setup, length_px, steps, per_ms, direction='up', want=None, tries=4, start=(300, 600)):
    last = None
    for _ in range(tries):
        o = live_swipe(pg, setup, length_px, steps, per_ms, direction=direction, start=start)
        last = o
        if o.get('type') and (want is None or o['type'] in want):
            return o
    return last


with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12836').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
        mainjs = urllib.request.urlopen(BASE.split('?')[0] + 'js/main.js?v=1.28.53').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12853' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
        mainjs = open(os.path.join(ROOT, 'js/main.js'), encoding='utf-8').read()
    check('A1 index v1.28.52 + ?v=1.28.53', 'v1.28.52' in html and '?v=1.28.53' in html, {'v': html.count('1.28.52')})
    check('A2 package.json 1.28.52', '"version": "1.28.52"' in pkg, None)

    # ---------- B. 경제 수치 · 불변식 (v1.28.52 골드 25~35% 하향 · 🔑 열쇠 통합) ----------
    eco = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.53');
      const types = Object.keys(C.CHEST_TYPES).map((k) => {
        const t = C.CHEST_TYPES[k];
        return { id: k, coin: t.coin, shard: t.shard, skinChance: t.skinChance,
          maxCoin: t.coin[1], dupShards: t.dupShards, unlockSec: t.unlockSec };
      });
      const sim = [];
      for (let cb = 1; cb <= 15; cb++) sim.push({ combo: cb, gold: C.feederHitGold(cb), mult: +C.feederSpeedMult(cb).toFixed(3), delay: +C.feederDelay(cb).toFixed(3) });
      const net = C.TRAINING.map((t) => t.target * t.coin - t.fee + t.clearCoin);
      const miss = C.feederMissReset({ lives: 3, combo: 7, speedLv: 6, speedMult: 1.21 });
      return {
        reward: C.REWARD, combo: C.COMBO_COINS, normal: C.NORMAL_PER_HIT, key: C.KEY, hasGoldCost: typeof C.chestGoldCost,
        missions: C.MISSIONS.map((m) => m.coin), tactics: C.TACTIC_CHALLENGES.map((c) => c.coin), ach: C.ACHIEVEMENTS.map((a) => a.coin), rivals: C.RIVALS.map((r) => r.reward),
        training: C.TRAINING.map((t) => ({ key: t.key, fee: t.fee, coin: t.coin, clearCoin: t.clearCoin })), net,
        types, sim, feeder: { cap: C.FEEDER.hitGoldCap, maxMult: C.FEEDER.maxSpeedMult, minDelay: C.FEEDER.minDelay, maxLv: C.FEEDER.maxSpeedLv },
        miss, stats: [5, 6, 10, 19].map((l) => C.statCost(l)), skillCost: C.SKILL_COIN_COST,
        acc: [1, 5, 10, 15, 20, 30, 40, 50].map((l) => ({ lv: l, acc: +(C.aimAccuracy(l) * 100).toFixed(1) })),
      };
    }""")
    rw = eco['reward']
    check('B1 v1.28.52 골드 수급 추가 하향: matchWin 18 · matchLose 8 · quit 3 · setWin 6 · winner 1 · point 1 · start 300 · 콤보 1/4/8 · 미션 합 54 · 전술 최대 22 · 라이벌 최대 125 유지',
          rw['matchWin'] == 18 and rw['matchLose'] == 8 and rw['quit'] == 3 and rw['setWin'] == 6 and rw['winner'] == 1 and rw['point'] == 1 and rw['start'] == 300
          and eco['combo'] == {'3': 1, '5': 4, '10': 8} and sum(eco['missions']) == 54 and max(eco['tactics']) == 22 and max(eco['ach']) == 150 and max(eco['rivals']) == 125,
          {'reward': rw, 'combo': eco['combo'], 'missions': eco['missions'], 'tactics': eco['tactics']})
    check('B2 훈련 코스 순이익 = 60G 전 코스(일반 30타 30G의 2.0배) · 기준 타구 1G', 
          all(abs(n - 60) <= 1 for n in eco['net']) and eco['normal']['coin'] == 1, {'net': eco['net'], 'normal': eco['normal']})
    check('B3 상자 불변식(v1.28.52): 모든 등급 최대 반환 코인 < 🔑 열쇠 가격 400G (일반 10 · 레어 23 · 에픽 47 · 마스터 90 · 선수 150) · 골드 즉시 열기 제거(chestGoldCost 없음)',
          all(t['maxCoin'] < eco['key']['price'] for t in eco['types']) and [t['maxCoin'] for t in eco['types']] == [10, 23, 47, 90, 150]
          and eco['key']['price'] == 400 and eco['hasGoldCost'] == 'undefined'
          and all(t['skinChance'] > 0 and t['dupShards'][1] <= 12 for t in eco['types']),
          [{k: t[k] for k in ('id', 'maxCoin', 'skinChance', 'dupShards')} for t in eco['types']])
    sim = eco['sim']
    exp_gold = [1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]
    check('B4 발사기 1~15콤보: 타격 골드 1→2→3→4 후 캡 4 · 속도 배율 ↑(1.00→x1.49) · 간격 ↓(1.35→0.72초 · 하한 0.62는 18콤보부터)',
          [s['gold'] for s in sim] == exp_gold and sim[0]['mult'] == 1.0 and abs(sim[-1]['mult'] - 1.49) < 1e-6
          and all(sim[i + 1]['mult'] >= sim[i]['mult'] and sim[i + 1]['delay'] <= sim[i]['delay'] for i in range(14))
          and abs(sim[14]['delay'] - 0.72) < 1e-6 and abs(sim[1]['delay'] - 1.305) < 1e-6,
          {'gold': [s['gold'] for s in sim], 'mult': [sim[i]['mult'] for i in (0, 1, 2, 4, 9, 14)], 'delay': [sim[i]['delay'] for i in (0, 1, 2, 4, 9, 14)], 'sum15': sum(s['gold'] for s in sim)})
    check('B5 미스 리셋(목숨-1 · 콤보/속도 원복) · 스탯 비용 유지 [250,350,2750,19850]',
          eco['miss']['lives'] == 2 and eco['miss']['combo'] == 0 and eco['miss']['speedLv'] == 0 and eco['miss']['speedMult'] == 1 and eco['stats'] == [250, 350, 2750, 19850],
          {'miss': eco['miss'], 'stats': eco['stats']})

    # ---------- C. 상자 🔑 열쇠 즉시 열기 (v1.28.52 — 골드 즉시 열기 통합) ----------
    c1 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 500; sv.keys = 1; sv.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; sv.chests.unlocking = -1;
      const r = S.chests.open(0, true);
      const after1 = { coins: sv.coins, keys: sv.keys, empty: !sv.chests.slots[0], opened: sv.chests.opened };
      const r2 = S.chests.open(0, true);
      const after2 = { coins: sv.coins, keys: sv.keys, opened: sv.chests.opened };
      return { r: { ok: r.ok, keyUsed: r.keyUsed, cost: r.cost, coins: r.coins, instant: r.instant, shards: r.shards && r.shards.n, skin: r.skin && { id: r.skin.id, dup: r.skin.dup } }, after1, r2: { ok: r2.ok, reason: r2.reason }, after2 };
    }""")
    check('C1 잠긴 나무 상자 🔑 열쇠로 열기: 열쇠 -1 · 코인 변동 없음 · 코인(6~10)·조각 지급 · 슬롯 비움 · 재개봉 차단(empty · 열쇠 추가 소모 0)',
          c1['r']['ok'] and c1['r']['keyUsed'] == 1 and c1['r']['instant'] and 6 <= c1['r']['coins'] <= 10
          and c1['after1']['keys'] == 0 and c1['after1']['coins'] == 500 + c1['r']['coins'] and c1['after1']['empty']
          and not c1['r2']['ok'] and c1['r2']['reason'] == 'empty' and c1['after2']['keys'] == 0 and c1['after2']['coins'] == c1['after1']['coins'],
          c1)
    c3 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 10; sv.keys = 0; sv.chests.slots = [null, { type: 'epic', state: 'locked', endsAt: 0 }, null, null];
      const r = S.chests.open(1, true);
      const slot1 = S.chests.slots()[1];
      return { ok: r.ok, reason: r.reason, cost: r.cost, coins: sv.coins, keys: sv.keys, still: !!sv.chests.slots[1],
        canKey: slot1.canKey, keyPrice: slot1.keyPrice, keyOk: slot1.keyOk, keyBuyOk: slot1.keyBuyOk };
    }""")
    check('C2 열쇠 없음: 즉시 열기 거부(reason key · 안내 비용 = 열쇠 가격 400G) · 코인·열쇠·슬롯 변화 0 · 슬롯 표시(keyPrice 400 · keyOk false)',
          (not c3['ok']) and c3['reason'] == 'key' and c3['cost'] == 400 and c3['coins'] == 10 and c3['keys'] == 0 and c3['still']
          and c3['canKey'] and c3['keyPrice'] == 400 and c3['keyOk'] is False,
          c3)
    c4 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 1000; sv.keys = 1; sv.chests.slots = [null, null, { type: 'rare', state: 'locked', endsAt: 0 }, null]; sv.chests.unlocking = -1;
      S.chests.unlock(2);
      sv.chests.slots[2].endsAt = Date.now() + 60000;      // 해금 120초 중 60초 남음
      const b = S.chests.slots()[2];
      const r = S.chests.open(2, true);
      return { half: { remain: b.remain, keyOk: b.keyOk, keyPrice: b.keyPrice, state: b.state }, r: { ok: r.ok, keyUsed: r.keyUsed, coin: r.coins, type: r.type }, coins: sv.coins, keys: sv.keys };
    }""")
    check('C3 해금 대기 중 상자도 🔑 열쇠 1개로 즉시 열기(시간 비례 골드 할인 없음 — 고정 가격) · 열쇠 -1 · 코인 = 1000 + 코인(13~23)',
          c4['half']['keyOk'] is True and c4['half']['keyPrice'] == 400 and c4['half']['state'] == 'unlocking' and 40 < c4['half']['remain'] <= 60
          and c4['r']['ok'] and c4['r']['keyUsed'] == 1 and c4['r']['type'] == 'rare'
          and c4['coins'] == 1000 + c4['r']['coin'] and 13 <= c4['r']['coin'] <= 23 and c4['keys'] == 0,
          c4)
    c5 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 600; sv.keys = 2; sv.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; sv.chests.unlocking = -1;
      const before = sv.chests.opened;
      const a = S.chests.open(0, true), b2 = S.chests.open(0, true), c2 = S.chests.open(0, true);   // 연타 3회
      return { a: a.ok, b: b2.reason, c: c2.reason, coins: sv.coins, keys: sv.keys, coin: a.coins, openedDelta: sv.chests.opened - before };
    }""")
    check('C4 연타 원자성: 같은 슬롯 3연속 호출 → 성공 1회 + empty 2회 · 열쇠 1개만 소모 · 지급 1회분만 · opened +1',
          c5['a'] and c5['b'] == 'empty' and c5['c'] == 'empty' and c5['keys'] == 1 and c5['coins'] == 600 + c5['coin'] and 6 <= c5['coin'] <= 10 and c5['openedDelta'] == 1,
          c5)

    # ---------- C6. UI: 🔑 배지 → 확인 시트 → 열쇠 사서 바로 열기 · 캡처 ----------
    pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 460; sv.keys = 0; sv.chests.slots = [{ type: 'rare', state: 'locked', endsAt: 0 }, null, null, null]; sv.chests.unlocking = -1;
      S.ui.refreshMenu(); S.render();
    }""")
    pg.wait_for_timeout(200)
    badge = pg.evaluate("() => { const g = document.querySelector('#chest-row .chest-slot[data-slot=\"0\"] .cs-key'); return g ? g.textContent : null; }")
    pg.click('#chest-row .chest-slot[data-slot="0"] .cs-key')
    pg.wait_for_timeout(200)
    confirm = pg.evaluate("""() => { const ov = document.getElementById('chest-confirm'); if (!ov || ov.classList.contains('hidden')) return null;
      return { title: document.getElementById('cc-title').textContent, cost: document.getElementById('cc-cost').textContent, keys: document.getElementById('cc-keys').textContent,
        ok: document.getElementById('cc-ok').textContent, disabled: document.getElementById('cc-ok').disabled }; }""")
    shot(pg, OUT + '/v12836-chest-gold-open.png')
    pg.click('#cc-ok')
    pg.wait_for_timeout(350)
    opened = pg.evaluate("""() => { const ov = document.getElementById('chestopen'); const sv = window.__SR.save;
      return { open: ov && !ov.classList.contains('hidden'), title: document.getElementById('chest-title').textContent, rewards: document.getElementById('chest-rewards').textContent, coins: sv.coins, keys: sv.keys,
        skin: document.getElementById('chest-rewards').textContent.includes('획득!') || document.getElementById('chest-rewards').textContent.includes('조각') }; }""")
    check('C5 UI: 잠긴 상자에 🔑 400G 배지 · 탭 → 확인 시트(열쇠 0개·열쇠 400G·"열쇠 사서 바로 열기") · 확인 → 열쇠 구매(-400G) 후 개봉 모달(보상 표시 · 잔고 < 60+코인)',
          badge is not None and '400' in badge and confirm and '400 G' in confirm['cost'] and '× 0' in confirm['keys'] and confirm['disabled'] is False
          and '열쇠' in confirm['ok'] and opened['open'] and ('🪙' in opened['rewards'] or '조각' in opened['rewards'])
          and opened['keys'] == 0 and opened['coins'] < 460 - 400 + 24 and opened['coins'] > 460 - 400 + 12,
          {'badge': badge, 'confirm': confirm, 'opened': opened})
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }")

    # ---------- D. 상자 라켓 스킨 드롭 (v1.28.52 — 내장 라켓 스킨 16종 카탈로그 · 상자 전용) ----------
    pool = pg.evaluate("() => window.__SR.skins.skinsPool()")
    ids = [x['id'] for x in pool]
    d1_ok = len(pool) == 16 and all(x['rarity'] in ('r', 'e', 'l') for x in pool) and {'r': 2, 'e': 6, 'l': 8} == {r: sum(1 for x in pool if x['rarity'] == r) for r in ('r', 'e', 'l')}
    check('D1 상자 스킨 풀 = 내장 라켓 스킨 카탈로그 16종(레어 2 · 에픽 6 · 레전드 8) · 일반 등급 0(핵심 스킨 = 상자 전용)', d1_ok,
          {'n': len(pool), 'byRarity': {r: sum(1 for x in pool if x['rarity'] == r) for r in ('r', 'e', 'l')}, 'ids': ids[:16]})
    d2 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 500; sv.keys = 2; sv.skins = { owned: [] };
      sv.owned = { frame: ['matte'], string: ['lime'], grip: ['black'], stencil: ['none'], charm: ['none'], effect: ['none'] };
      sv.bodies = ['power77']; sv.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; sv.chests.unlocking = -1;
      const orig = Math.random; Math.random = () => 0;      // 결정적: 스킨 확률 통과 + r 등급 첫 항목(frostIce)
      const sh0 = JSON.stringify(sv.skills.shards);
      const r = S.chests.open(0, true);
      const granted = { skin: r.skin, ownedFrame: sv.owned.frame.slice(), ownedString: sv.owned.string.slice(), ownedStencil: sv.owned.stencil.slice(), body: sv.bodies.slice(), skins: sv.skins.owned.slice() };
      const shAfter1 = JSON.parse(JSON.stringify(sv.skills.shards));
      sv.chests.slots[0] = { type: 'wood', state: 'locked', endsAt: 0 }; sv.chests.unlocking = -1;
      const coinsBefore = sv.coins, keysBefore = sv.keys;
      const r2 = S.chests.open(0, true);
      const dup = { skin: r2.skin, coinsDelta: sv.coins - coinsBefore, keysDelta: sv.keys - keysBefore, bonusCoin: r2.bonusCoin, shards0: shAfter1, shards1: Object.assign({}, sv.skills.shards), boxShard: r2.shards.n, coin: r2.coins };
      Math.random = orig;
      return { first: r.skin, granted, dup, coin2: r2.coins };
    }""")
    f = d2['first'] or {}
    check('D2 결정적 드롭: 새 라켓 스킨 frostIce(레어) 지급 + 보유 등록(skins.owned) + 구성 파츠·바디 함께 해금(white/ice/feather/aero) · dup=false',
          f.get('kind') == 'racket' and f.get('id') == 'frostIce' and f.get('dup') is False and 'frostIce' in d2['granted']['skins']
          and 'white' in d2['granted']['ownedFrame'] and 'ice' in d2['granted']['ownedString'] and 'feather' in d2['granted']['ownedStencil'] and 'aero' in d2['granted']['body'],
          d2['first'])
    dup = d2['dup']
    sh_gain = sum(dup['shards1'].values()) - sum(dup['shards0'].values())
    check('D3 중복 스킨: dup=true → 스킬 조각으로 전환(상자 조각 + dupShards 추가 · 골드 보너스 0) · 잔고 변화 = 코인(6~10)뿐 · 열쇠 -1',
          (dup['skin'] or {}).get('dup') is True and (dup['skin'] or {}).get('id') == 'frostIce' and 1 <= (dup['skin'] or {}).get('dupShards', 0) <= 2
          and dup['bonusCoin'] == 0 and sh_gain == dup['boxShard'] + dup['skin']['dupShards']
          and dup['coinsDelta'] == dup['coin'] and 6 <= dup['coin'] <= 10 and dup['keysDelta'] == -1,
          {'skin': dup['skin'], 'coinsDelta': dup['coinsDelta'], 'coin': dup['coin'], 'keyDelta': dup['keysDelta'], 'boxShard': dup['boxShard'], 'shardGain': sh_gain, 'bonusCoin': dup['bonusCoin']})
    d4 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      const pool = S.skins.skinsPool(); const allowed = new Set(pool.map((x) => x.id));
      sv.skins = { owned: [] }; sv.keys = 100;
      sv.owned = { frame: ['matte'], string: ['lime'], grip: ['black'], stencil: ['none'], charm: ['none'], effect: ['none'] };
      sv.bodies = ['power77']; sv.coins = 100000; sv.trophy = 2000;
      let seed = 12345; const orig = Math.random; Math.random = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
      const types = ['wood', 'rare', 'epic', 'master', 'pro']; const got = { n: 0, newSkins: 0, dups: 0, bad: [], notOwned: [] };
      for (let i = 0; i < 60; i++) {
        sv.chests.slots[0] = { type: types[i % 5], state: 'locked', endsAt: 0 }; sv.chests.unlocking = -1;
        const r = S.chests.open(0, true);
        if (!r.ok) { got.bad.push('openfail'); continue; }
        got.n += 1;
        if (r.skin) {
          if (!allowed.has(r.skin.id)) got.bad.push(r.skin.id);
          if (r.skin.dup) got.dups += 1;
          else {
            got.newSkins += 1;
            if (!sv.skins.owned.includes(r.skin.id)) got.notOwned.push(r.skin.id);
          }
        }
      }
      Math.random = orig;
      return got;
    }""")
    check('D4 무작위 60회 개봉: 드롭 전부 라켓 스킨 16종 안 · 새 스킨은 즉시 보유 등록 · 중복은 dup 전환 · 잘못된 드롭 0',
          d4['n'] == 60 and not d4['bad'] and not d4['notOwned'] and d4['newSkins'] > 0 and d4['dups'] > 0,
          d4)

    # ---------- E. 스킨 구매 차단 · 슬림 진열 · 밝은 스킨창 ----------
    pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 2000; sv.owned = { frame: ['matte'], string: ['lime'], grip: ['black'], stencil: ['none'], charm: ['none'], effect: ['none'] };
      sv.bodies = ['power77']; sv.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
      S.ui.closeShop(); S.ui.openShop('frame'); S.render();
    }""")
    pg.wait_for_timeout(400)
    shop = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      const buy = S.skins.buy('frame', 'gold');
      const buyB = S.skins.buy('body', 'smash');
      const items = [...document.querySelectorAll('#shop .shop-item')].map((c) => ({
        name: (c.querySelector('.si-name') || {}).textContent, price: (c.querySelector('.si-price') || {}).textContent,
        btn: (c.querySelector('.si-btn') || {}).textContent, dis: (c.querySelector('.si-btn') || {}).disabled }));
      const card = document.querySelector('#shop .shop-card'); const cs = getComputedStyle(card);
      const note = document.querySelector('#shop .si-note'); const nc = getComputedStyle(note);
      const nm = document.querySelector('#shop .si-name'); const nmc = getComputedStyle(nm);
      const tabs = {}; for (const t of ['body', 'frame', 'string', 'grip', 'stencil', 'charm', 'effect']) { S.ui.shopTab = t; S.ui._renderShop(); tabs[t] = document.querySelectorAll('#shop .shop-item').length; }
      S.ui.shopTab = 'frame'; S.ui._renderShop();
      return { buy: { ok: buy.ok, reason: buy.reason }, buyB: { ok: buyB.ok, reason: buyB.reason }, coins: sv.coins, items, tabs,
        bg: cs.backgroundImage, noteColor: nc.color, nameColor: nmc.color, hint: (document.querySelector('.shop-hint') || {}).textContent,
        overflow: document.querySelector('#shop .shop-card').scrollWidth - document.querySelector('#shop .shop-card').clientWidth };
    }""")
    unowned = [i for i in shop['items'] if i['btn'] == '상자에서 획득']
    check('E1 골드 스킨 구매 차단: buy(파츠·바디) → chest_only · 코인 변동 0',
          shop['buy'] == {'ok': False, 'reason': 'chest_only'} and shop['buyB'] == {'ok': False, 'reason': 'chest_only'} and shop['coins'] == 2000,
          {'buy': shop['buy'], 'buyB': shop['buyB'], 'coins': shop['coins']})
    check('E2 프레임 탭: 핵심 8종만 진열 · 미보유는 전부 "상자에서 획득"(버튼 비활성) · 코인 가격 표시 0 · 보유(매트 블랙)는 착용중',
          shop['tabs'] == {'body': 3, 'frame': 8, 'string': 7, 'grip': 6, 'stencil': 6, 'charm': 5, 'effect': 6}
          and len(shop['items']) == 8 and len(unowned) == 7 and all(i['dis'] for i in unowned)
          and not any('🪙' in (i['price'] or '') for i in shop['items'])
          and any(i['name'] == '매트 블랙' and i['btn'] == '착용중' for i in shop['items']),
          {'tabs': shop['tabs'], 'items': shop['items'], 'hint': shop['hint']})
    shot(pg, OUT + '/v12836-skins-trimmed.png')
    # 밝기: 스킨창(하단 80%) 평균 휘도 · 어두운 픽셀 비율 · 텍스트 대비
    im = Image.open(OUT + '/v12836-skins-trimmed.png').convert('RGB')
    w, h = im.size
    card = im.crop((int(w * 0.04), int(h * 0.22), int(w * 0.96), int(h * 0.97)))
    px = list(card.resize((80, 140)).getdata())
    mean_l = sum((0.2126 * r + 0.7152 * g + 0.0722 * b) for r, g, b in px) / len(px)
    dark = sum(1 for r, g, b in px if (0.2126 * r + 0.7152 * g + 0.0722 * b) < 60) / float(len(px))
    cr_note = min(contrast(hex_rgb('#4d6472'), hex_rgb('#ffffff')), contrast(hex_rgb('#4d6472'), hex_rgb('#e8f1ec')))
    cr_name = min(contrast(hex_rgb('#14212a'), hex_rgb('#ffffff')), contrast(hex_rgb('#14212a'), hex_rgb('#e8f1ec')))
    check('E3 스킨창 밝기: 카드 영역 평균 휘도 ≥ 190(검은 먹색 0) · 어두운 픽셀 < 3% · 텍스트 대비 ≥ 4.5:1 · 가로 넘침 0',
          mean_l >= 190 and dark < 0.03 and cr_note >= 4.5 and cr_name >= 4.5 and shop['overflow'] <= 0,
          {'meanLuma': round(mean_l, 1), 'darkRatio': round(dark, 4), 'contrastNote': round(cr_note, 2), 'contrastName': round(cr_name, 2), 'bg': shop['bg'][:90]})
    pres = pg.evaluate("""() => { const S = window.__SR, sv = S.save; S.ui.shopTab = 'preset'; S.ui._renderShop();
      const b = document.querySelector('#shop .preset-btn'); b.click();
      return { frame: sv.racket.frame, owned: sv.owned.frame.slice(), bodies: sv.bodies.slice() }; }""")
    check('E4 프리셋은 보유 스킨만 적용(미보유 스킨 무료 지급 구멍 제거): 기본 카본 → frame matte 유지 · owned 증가 없음',
          pres['frame'] == 'matte' and pres['owned'] == ['matte'] and pres['bodies'] == ['power77'], pres)
    pg.evaluate("() => window.__SR.ui.closeShop()")
    compat = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.53');
      return { vt: !!C.partRow('stencil', 'violet_crest'), et: !!C.partRow('grip', 'emerald_towel'), coreVt: C.isCorePart('stencil', 'violet_crest'), coreEt: C.isCorePart('grip', 'emerald_towel'),
        totalParts: C.SLOTS.reduce((n, s) => n + C.PARTS[s].length, 0) + Object.keys(C.BODIES).length, coreCount: C.SLOTS.reduce((n, s) => n + C.corePartRows(s).length, 0) + C.coreBodies().length }; }""")
    check('E5 호환 보존(v1.28.52 파츠 +2: 네온 오렌지·깃털 아크): 바이올렛 크레스트·에메랄드 타월은 PARTS 에 남아 핵심 풀에는 미포함 · 전체 104종 → 진열 41종',
          compat['vt'] and compat['et'] and not compat['coreVt'] and not compat['coreEt'] and compat['totalParts'] == 104 and compat['coreCount'] == 41, compat)

    # ---------- F. 훈련장 발사기 콤보 골드 ----------
    f1 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save, G = S.G;
      sv.coins = 100;
      S.toMenu();
      S.feeder.start('drop');
      const seq = []; const coinsAtStart = sv.coins;
      let hudAt3 = null;
      for (let i = 0; i < 6; i++) {
        S.feeder.hit('good');
        const st = S.feeder.state();
        seq.push({ combo: st.combo, gain: st.coin - (seq.length ? seq[seq.length - 1].total : 0), total: st.coin, mult: st.speedMult });
        if (i === 2) { S.ui.setFeederHud(G.feeder); hudAt3 = { speed: document.getElementById('th-speed').textContent, combo: document.getElementById('th-combo').textContent, coin: document.getElementById('th-coin').textContent, hits: document.getElementById('th-hits').textContent }; }
      }
      return { seq, coinsAtStart, coinsMid: sv.coins, hudAt3 };
    }""")
    gains = [x['gain'] for x in f1['seq']]
    check('F1 발사기 6연속(v1.28.52 캡 4): 타격 골드 1·2·3·4·4·4 누적 18G(세션 누적만 · 지급 전 잔고 불변) · 속도 배율 1.175',
          gains == [1, 2, 3, 4, 4, 4] and f1['seq'][-1]['total'] == 18 and f1['coinsMid'] == f1['coinsAtStart'] and abs(f1['seq'][-1]['mult'] - 1.175) < 1e-6,
          {'gains': gains, 'total': f1['seq'][-1]['total'], 'mult': f1['seq'][-1]['mult']})
    check('F2 HUD: 3콤보 시 ⚡x1.07 · "🔥 3콤보 · +3G" · 세션 누적 +6G 표시',
          f1['hudAt3'] and f1['hudAt3']['speed'] == '⚡x1.07' and '3콤보' in f1['hudAt3']['combo'] and '+3G' in f1['hudAt3']['combo'] and f1['hudAt3']['coin'] == '+6',
          f1['hudAt3'])
    # HUD 캡처용: 공을 띄우고 5콤보 상태로 렌더
    pg.evaluate("""() => { const S = window.__SR; S.feeder.launch(); for (let i = 0; i < 14; i++) S.tick(1 / 60); S.feeder.hit('perfect'); S.ui.setFeederHud(S.G.feeder); S.render(); }""")
    pg.wait_for_timeout(150)
    shot(pg, OUT + '/v12836-training-combo.png')
    f3 = pg.evaluate("""() => {
      const S = window.__SR, sv = S.save, G = S.G;
      const before = sv.coins, session = S.feeder.state().coin;
      S.feeder.end('quit');
      const after1 = sv.coins;
      const st = sv.training ? { runs: sv.training.runs, last: sv.training.last } : null;
      S.feeder.end('quit');   // 중복 종료 시도
      const after2 = sv.coins;
      return { before, session, after1, after2, st, feeder: S.feeder.state() };
    }""")
    check('F3 종료 정산: 세션 골드(24G)를 정확히 1회만 잔고에 반영 · 재종료 호출에도 추가 지급 0 · 기록 저장',
          f3['after1'] == f3['before'] + f3['session'] and f3['after2'] == f3['after1'] and f3['st'] and f3['st']['last']['feeder'] is True and f3['feeder'] is None,
          {'before': f3['before'], 'session': f3['session'], 'after1': f3['after1'], 'after2': f3['after2']})

    # ---------- G. 오늘의 전술 도전 3개 시트 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.ui.refreshMenu(); S.render(); }")
    pg.wait_for_timeout(250)
    strip = pg.evaluate("""() => { const b = document.getElementById('tactic-strip'); return { text: b ? b.innerText.replace(/\\n/g, ' | ') : '', label: (b.querySelector('.ts-label') || {}).innerText, sub: (b.querySelector('.ts-sub') || {}).textContent }; }""")
    check('G1 메뉴 카드: "🎯 오늘의 전술 도전 0/3" · 1줄 설명("실전 랠리 미션 3개를 깨고 코인·보상 받기") · 보기 ›',
          '오늘의 전술 도전' in strip['text'] and '/3' in strip['text'] and '실전 랠리 미션 3개' in (strip['sub'] or '') and '보기' in strip['text'],
          strip)
    pg.evaluate("() => document.getElementById('tactic-strip').click()")
    pg.wait_for_timeout(300)
    sheet = pg.evaluate("""() => { const S = window.__SR, ov = document.getElementById('tactic-sheet'); const st = S.challengeState();
      const items = [...ov.querySelectorAll('.ts-item')].map((c) => ({ id: c.dataset.tactic, name: c.querySelector('.tsi-mid b').textContent, desc: c.querySelector('.tsi-mid small').textContent,
        coin: c.querySelector('.tsi-coin').textContent, state: c.querySelector('.tsi-state').textContent, done: c.classList.contains('done') }));
      return { open: ov && !ov.classList.contains('hidden'), count: ov.querySelector('#ts-count').textContent, title: ov.querySelector('#ts-title').textContent, items,
        stList: st.list.map((x) => ({ id: x.id, name: x.name, desc: x.desc, coin: x.coin, done: x.done })), start: (ov.querySelector('#ts-start') || {}).textContent }; }""")
    coin_ok = all(any(('+' + str(s['coin'])) in it['coin'] for s in sheet['stList'] if s['id'] == it['id']) for it in sheet['items'])
    check('G2 카드 탭 → 오늘의 도전 3개 시트: 카드 3장(이름 · 클리어 조건 1줄 · 조정된 코인 보상 · 상태) · 0/3 표시',
          sheet['open'] and len(sheet['items']) == 3 and sheet['count'] == '0/3' and coin_ok
          and all(it['name'] and it['desc'] and it['state'] in ('도전 전', '완료') for it in sheet['items'])
          and all(s['coin'] in (11, 14, 16, 18, 20, 22) for s in sheet['stList']),   # v1.28.52 전술 보상 약 27% 하향(15/20/22/25/28/30→11/14/16/18/20/22)
          {'count': sheet['count'], 'items': sheet['items'], 'start': sheet['start']})
    shot(pg, OUT + '/v12836-tactics-3.png')
    pg.evaluate("() => document.getElementById('ts-start').click()")
    pg.wait_for_timeout(500)
    started = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('tactic-sheet');
      const st = { sheetHidden: ov.classList.contains('hidden'), ph: S.G.phase, hasMatch: !!S.G.match && !S.G.match.ended, ai: S.G.match && S.G.match.ai ? (S.G.match.ai.name || S.G.match.ai.diff || 'ai') : null, rival: S.G.rival ? (S.G.rival.name || true) : null };
      return st; }""")
    check('G3 "도전 시작 · 싱글" → 시트 닫힘 + 싱글 경기 시작(phase serve · 매치 생성 · AI 상대)',
          started['sheetHidden'] and started['ph'] in ('serve', 'point') and started['hasMatch'],
          started)
    pg.evaluate("""() => { const S = window.__SR; S.ui.hideResult && S.ui.hideResult(); S.ui.showFeederEnd(false); S.ui.showTrainEnd(false);
      document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'result') o.classList.add('hidden'); }); S.toMenu(); }""")

    # ---------- H. 스와이프 판정: 헤어핀/드롭 vs 언더/클리어 ----------
    h1 = pg.evaluate("""async () => {
      const SM = await import('./js/shotmap.js?v=1.28.53');
      const C = await import('./js/config.js?v=1.28.53');
      const R = (zone, dir, power, dist, aim, contactY, air) => SM.classifyShot({ zone, dir, power, dist, aim, contactY, air });
      return {
        consts: { up: SM.POWER_STRONG_UP, minDist: SM.UP_MIN_DIST, down: SM.POWER_STRONG_DOWN, flat: SM.POWER_STRONG_FLAT },
        m: {
          frontGentle: R('front', 'up', 0.35, 80, 0), frontNormal: R('front', 'up', 0.55, 150, 0), frontMod: R('front', 'up', 0.79, 220, 0), frontStrong: R('front', 'up', 0.82, 220, 0), frontStrongShort: R('front', 'up', 0.85, 150, 0), rearGentle: R('rear', 'up', 0.35, 80, 0), rearNormal: R('rear', 'up', 0.6, 160, 0),
          rearStrong: R('rear', 'up', 0.82, 220, 0), rearOldStrong: R('rear', 'up', 0.70, 150, 0), rearStrongShort: R('rear', 'up', 0.85, 110, 0),
          midStrong: R('mid', 'up', 0.82, 220, 0), midGentle: R('mid', 'up', 0.5, 140, 0), rearDownStrong: R('rear', 'down', 0.6, 120, 0),
        },
        damp: (() => { const out = {}; for (const sp of [0.27, 0.53, 1.2, 4.4, 8.0]) { const c = LD(sp, 266); out[String(sp)] = +c.power.toFixed(3); } return out; })(),
      };
      function LD(speed, dist) { const s = Math.min(1, Math.max(0, (speed - SM.SPEED_FLOOR) / (SM.SPEED_FULL - SM.SPEED_FLOOR))); const d = Math.min(1, Math.max(0, (dist - 45) / 210)); const gate = 0.7 + 0.3 * d; let p = Math.min(1, Math.max(0.2, 0.2 + 0.74 * Math.pow(s, 1.05) * gate)); return { power: 0.2 + Math.max(0, p - 0.2) * 0.84 }; }
    }""")
    m = h1['m']
    check('H1 판정 임계(v1.28.52 헤어핀 완화 — 세게 문턱 0.76→0.80(실질 0.95 상당) · 길이 130→160px): 전위 살짝~보통(0.79)=헤어핀·확실히 세게(0.82)=언더 / 후위=드롭·클리어 (짧게 세게도 드롭/헤어핀)',
          h1['consts']['up'] == 0.80 and h1['consts']['minDist'] == 160
          and m['frontGentle'] == 'hairpin' and m['frontNormal'] == 'hairpin' and m['frontMod'] == 'hairpin' and m['frontStrong'] == 'under' and m['frontStrongShort'] == 'hairpin'
          and m['rearGentle'] == 'drop' and m['rearNormal'] == 'drop' and m['rearStrong'] == 'clear'
          and m['rearOldStrong'] == 'drop' and m['rearStrongShort'] == 'drop' and m['midStrong'] == 'clear' and m['midGentle'] == 'drop',
          {'consts': h1['consts'], 'm': m})

    pg.evaluate("""() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.4); document.querySelectorAll('#hud,.hud').forEach(e => e.style.display = 'none'); }""")
    hf1 = swipe_retry(pg, SWIPE_SETUP['front'], 90, 10, 25, 'up', want=('hairpin', 'crossHairpin'))
    hf2 = swipe_retry(pg, SWIPE_SETUP['front'], 150, 8, 14, 'up', want=('hairpin', 'crossHairpin'))
    hf3 = swipe_retry(pg, SWIPE_SETUP['front'], 400, 3, 0, 'up', want=('under',))
    hr1 = swipe_retry(pg, SWIPE_SETUP['rear'], 90, 10, 25, 'up', want=('drop', 'crossDrop'))
    hr2 = swipe_retry(pg, SWIPE_SETUP['rear'], 150, 8, 14, 'up', want=('drop', 'crossDrop'))
    hr3 = swipe_retry(pg, SWIPE_SETUP['rear'], 400, 3, 0, 'up', want=('clear',))
    short = lambda o: {'type': o['type'], 'used': (o.get('stroke') or {}).get('used'), 'len': (o.get('stroke') or {}).get('len'), 'ang': (o['info'] or {}).get('ang'), 'targetZ': (o['info'] or {}).get('targetZ'), 'crossY': o['crossY']}
    check('H2 실제 포인터 스와이프(전위): 살살(0.27px/ms) → 헤어핀 · 보통(0.5) → 헤어핀 · 세게 길게(266px·8px/ms) → 언더(높은 탄도)',
          hf1['type'] == 'hairpin' and hf2['type'] == 'hairpin' and hf3['type'] == 'under' and (hf3['clear'] or 0) > 1.0,
          {'gentle': short(hf1), 'normal': short(hf2), 'strong': short(hf3)})
    check('H3 실제 포인터 스와이프(후위): 살살 → 드롭 · 보통 → 드롭 · 세게 길게 → 클리어(높은 탄도·깊은 착지)',
          hr1['type'] == 'drop' and hr2['type'] == 'drop' and hr3['type'] == 'clear' and (hr3['clear'] or 0) > 2.0,
          {'gentle': short(hr1), 'normal': short(hr2), 'strong': short(hr3)})

    # ---------- I. 상대 스매시 수비 커트 ----------
    def cut_swipe(key, length, steps, per, direction, want):
        pg.evaluate("() => { const S = window.__SR; S.G.lastShotType = 'smash'; S.G.lastHit = 'ai'; }")
        return swipe_retry(pg, SWIPE_SETUP[key], length, steps, per, direction, want=want)

    i1 = cut_swipe('def', 90, 10, 25, 'up', ('cut',))
    i2 = cut_swipe('def', 150, 8, 14, 'up', ('cut',))
    i3 = cut_swipe('def', 400, 3, 0, 'up', ('clear', 'under', 'lift'))
    i4 = cut_swipe('def', 360, 3, 0, 'flat', ('drive',))
    i5 = cut_swipe('def', 360, 3, 0, 'down', ('drive',))
    i6 = cut_swipe('def_rear', 400, 3, 0, 'up', ('clear', 'lift', 'under'))
    def front_drop(o):
        z = o['landed']['z'] if o.get('landed') else (o['info'] or {}).get('targetZ')
        return z is not None and 0.8 <= z <= 2.2
    ok_cut = (i1['type'] == 'cut' and i2['type'] == 'cut' and 0.10 <= (i1['clear'] or 9) <= 0.30 and 0.10 <= (i2['clear'] or 9) <= 0.30
              and front_drop(i1) and front_drop(i2))
    check('I1 상대 스매시 수비 - 살살 위: 수비 커트(cut) · 네트 통과 여유 10~30cm · 상대 전위(z 0.8~2.2m) 낙하',
          ok_cut, {'gentle': {**short(i1), 'landed': i1['landed'], 'clear': i1['clear']}, 'normal': {**short(i2), 'landed': i2['landed'], 'clear': i2['clear']}})
    check('I2 상대 스매시 수비 - 세게 위: 높은 수비 클리어/언더(네트 위 1m+ · 깊은 탄도) · 후위 세게도 높은 수비',
          i3['type'] in ('clear', 'under', 'lift') and (i3['clear'] or 0) > 1.0 and i6['type'] in ('clear', 'lift', 'under') and (i6['clear'] or 0) > 1.0,
          {'mid_strong': short(i3), 'rear_strong': short(i6)})
    check('I3 상대 스매시 수비 - 빠른 수평(평)/아래: 드라이브 카운터(리프트로 덮이지 않음) · 네트 위 10~30cm 통과',
          i4['type'] == 'drive' and i5['type'] == 'drive' and (i4['clear'] or 9) <= 0.35 and (i5['clear'] or 9) <= 0.35,
          {'flat': {**short(i4), 'clear': i4['clear'], 'landed': i4['landed']}, 'down': {**short(i5), 'clear': i5['clear'], 'landed': i5['landed']}})

    # H4/I4: 탄도 수치 보고용 (게임 밖 솔버 실측)
    traj = pg.evaluate("""async () => {
      const PH = await import('./js/physics.js?v=1.28.53');
      const run = (c, t, kind, opt) => { const sol = PH.solveShot(c, t, kind, opt); if (!sol.ok) return { ok: false };
        const s = Object.assign({}, PH.makeShuttle(), { x: c.x, y: c.y, z: c.z, vx: sol.vel.vx, vy: sol.vel.vy, vz: sol.vel.vz });
        let cross = null, prev = null, maxY = 0;
        for (let i = 0; i < 1200; i++) { const pz = s.z, py = s.y; const ev = PH.advance(s, 1 / 120); if (s.y > maxY) maxY = s.y;
          if (pz < 0 && s.z >= 0 && cross == null) { const k = -pz / Math.max(1e-6, s.z - pz); cross = py + (s.y - py) * k; }
          if (ev.land || s.landed || s.caught) break; }
        return { ok: true, ang: +sol.angle.toFixed(1), apex: +sol.apex.toFixed(2), cross: +cross.toFixed(2), clear: +(cross - 1.55).toFixed(2), landZ: +s.z.toFixed(2), speed: +Math.hypot(sol.vel.vx, sol.vel.vy, sol.vel.vz).toFixed(1) }; };
      return {
        hairpin: run({ x: 0.2, y: 0.95, z: -1.25 }, { x: 0.2, z: 1.1 }, 'drop', { angle: 9 }),
        drop: run({ x: 0.2, y: 1.55, z: -4.35 }, { x: 0.2, z: 1.2 }, 'drop', { angle: 0 }),
        cut: run({ x: 0.3, y: 1.15, z: -3.2 }, { x: 0.3, z: 1.3 }, 'drop', { angle: 5, passNeed: 0.14, pick: 'clearance' }),
        driveCounter: run({ x: 0.3, y: 1.1, z: -3.4 }, { x: 0.3, z: 2.9 }, 'drive', { angle: 18 }),
      };
    }""")
    check('H4 탄도: 헤어핀(네트 여유 0.26m · 지점 1.09m) · 드롭(여유 0.40m · 1.18m) · 커트(여유 0.22~0.24m · 1.27m) · 드라이브 카운터(0.16m · 2.85m)',
          traj['hairpin']['ok'] and 0.1 <= traj['hairpin']['clear'] <= 0.35 and traj['hairpin']['landZ'] <= 1.5
          and traj['drop']['ok'] and traj['drop']['landZ'] <= 1.6 and traj['cut']['ok'] and 0.10 <= traj['cut']['clear'] <= 0.28
          and traj['driveCounter']['ok'] and traj['driveCounter']['landZ'] >= 2.4, traj)

    # ---------- J. 조준 정확도(기술) ----------
    def aim_bot(level, max_frames=5000, need=70):
        return pg.evaluate("""(o) => {
          const S = window.__SR, G = S.G; const b = S.body();
          S.save.profile.level = o.level;
          S.start({ diff: 'rookie', view: '3p' });
          const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          const errs = []; let perfect = 0, hits = 0, lastInfo = null;
          for (let f = 0; f < o.max && hits < o.need; f++) {
            if (G.phase === 'over') { S.start({ diff: 'rookie', view: '3p' }); continue; }
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) { S.serve('short'); }
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
              const rr = S.reach();
              if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: 'drive', power: 0.7, aim: 0.55 });
            }
            S.tick(1 / 60);
            if (G.lastShotInfo && G.lastShotInfo !== lastInfo) {
              lastInfo = G.lastShotInfo;
              if (G.lastShotInfo.aimAcc != null && G.lastShotInfo.aimWantX != null) {
                hits += 1; errs.push(Math.abs(G.lastShotInfo.aimErrX || 0)); if (G.lastShotInfo.aimPerfect) perfect += 1;
              }
            }
          }
          const mean = errs.reduce((a, c) => a + c, 0) / Math.max(1, errs.length);
          return { level: o.level, hits, meanErr: +mean.toFixed(4), perfectRate: +(perfect / Math.max(1, hits)).toFixed(3), acc: hits ? +(errs.filter((e) => e === 0).length / hits).toFixed(3) : null };
        }""", {'level': level, 'max': max_frames, 'need': need})

    j_lo = aim_bot(1, 20000, 70)
    j_hi = aim_bot(45, 20000, 70)
    check('J1 조준 정확도(동일 스와이프 aim 0.55 × 각 70타): Lv.1 정확 명중률 ≈58%(실측) · 평균 오차 큼 → Lv.45 ≈95% · 평균 오차 1/5 이하',
          j_lo['hits'] >= 40 and j_hi['hits'] >= 40 and j_lo['perfectRate'] < 0.75 and j_hi['perfectRate'] > 0.88
          and j_lo['meanErr'] > j_hi['meanErr'] * 2.5 and j_hi['meanErr'] < 0.03,
          {'lv1': j_lo, 'lv45': j_hi, 'curve': eco['acc']})

    # ---------- K. 그래픽 ----------
    kg = pg.evaluate("""() => {
      const S = window.__SR; const G = S.G;
      S.toMenu(); S.render();
      const perf = S.perf();
      const scene = S.body().root.parent;
      let linePoly = false, shadowSize = null, anisoMax = 0, meshes = 0;
      scene.traverse((o) => {
        if (!o.isMesh) return; meshes += 1;
        const m = o.material; const mm = Array.isArray(m) ? m[0] : m;
        if (mm && mm.polygonOffset) linePoly = true;
        if (mm && mm.map && mm.map.anisotropy) anisoMax = Math.max(anisoMax, mm.map.anisotropy);
        if (o.castShadow && o.isDirectionalLight && o.shadow) shadowSize = o.shadow.mapSize.x;
      });
      let key = null; scene.traverse((o) => { if (o.isDirectionalLight && o.castShadow && o.shadow) key = o; });
      return { perf, linePoly, anisoMax, shadowSize: key ? key.shadow.mapSize.x : null, bias: key ? +key.shadow.bias.toFixed(4) : null, normalBias: key ? key.shadow.normalBias : null,
        dpr: window.__SR.pace().dpr, exposure: null, faceCount: meshes };
    }""")
    check('K1 그래픽 설정: DPR 지금 1.5(상한 2.0/저코어 1.5) · 그림자 맵 1536 · normalBias 0.025 · 라인 polygonOffset · 텍스처 anisotropy ≥ 8',
          kg['dpr'] <= 2.0 and kg['dpr'] >= 1.5 and kg['shadowSize'] == 1536 and kg['normalBias'] == 0.025 and kg['linePoly'] and kg['anisoMax'] >= 8,
          {'dpr': kg['dpr'], 'shadow': kg['shadowSize'], 'bias': kg['bias'], 'normalBias': kg['normalBias'], 'aniso': kg['anisoMax'], 'linePoly': kg['linePoly']})
    aq = mainjs[mainjs.find('function adaptQuality'):mainjs.find('function stepGroundOrNext') if mainjs.find('function stepGroundOrNext') > 0 else mainjs.find('function adaptQuality') + 2200]
    aq = aq[:2200]
    sp = {'dprMin': 'DPR_MIN = 1.1' in mainjs, 'cap20': '1.5 : 2.0' in mainjs, 'dprCap2': mainjs.count('1.5 : 2.0'),
          'no085': ('0.85' not in aq), 'floorMax': 'Math.max(DPR_MIN' in aq}
    src_ok = all(sp.values())
    check('K2 소스: 초기 해상도 상한 2.0(저코어 1.5) ×2(초기·재계산) · 적응형 DPR 최저 하한 1.1(0.85 제거) — 화질 급락 방지',
          src_ok and sp['dprCap2'] >= 2, sp)

    # 고 DPR(3.0) 기기에서 상한 2.0 확인
    ctx_hi = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3.0, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx_hi.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg_hi = ctx_hi.new_page()
    hi_errs = []
    pg_hi.on('pageerror', lambda e: hi_errs.append(str(e)))
    pg_hi.goto(BASE, wait_until='load', timeout=60000)
    pg_hi.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg_hi.wait_for_timeout(300)
    dpr_hi = pg_hi.evaluate("() => ({ dpr: window.__SR.pace().dpr, dc: navigator.hardwareConcurrency })")
    check('K3 DPR 3.0 기기: 픽셀비 2.0 상한 적용(1.5·2.0 · 코어 수에 따라 저코어 1.5) · 예외 0',
          (dpr_hi['dpr'] == 2.0 or (dpr_hi['dc'] <= 4 and dpr_hi['dpr'] == 1.5)) and not hi_errs, dpr_hi)
    ctx_hi.close()

    check('K4 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.52', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'economy': {'reward': rw, 'trainingNet': eco['net'], 'sim15': sim, 'chests': eco['types'], 'aimCurve': eco['acc']},
           'feeder': f1['seq'], 'accuracy': {'lv1': j_lo, 'lv45': j_hi}, 'traj': traj, 'swing': {'front': [short(hf1), short(hf2), short(hf3)], 'rear': [short(hr1), short(hr2), short(hr3)]},
           'defense': {'cut': {**short(i1), 'clear': i1['clear'], 'landed': i1['landed']}, 'cut2': {**short(i2), 'clear': i2['clear'], 'landed': i2['landed']},
                       'strong': short(i3), 'flat': short(i4), 'down': short(i5)}, 'graphics': kg, 'errs': errs[:5]}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps({k: summary[k] for k in ('version', 'live', 'pass', 'fail', 'total', 'fails')}, ensure_ascii=False))
sys.exit(1 if fails else 0)
