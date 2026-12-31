# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.97 — ① 무과금 2년 밸런스 일괄 패치(골드 폭주 분리·statCost·스킬 조각/코인·EXP·훈련장 상한·트로피 5,000·출석 월간 리셋)
② 상자 100% 드롭 유지 + 중복 파츠 → ✨ 스킨 파편 + 확률 진화(성공/실패/천장·보유 파츠 파괴 0)
③ 가방 4파츠 고유 컬러 SVG 아이콘(.bpr-ico) · 오늘의 상점 파츠 카드(.kcd-ico) · RACKET_SKINS 중복 색/그립 정리
④ 390/320 가로 넘침 0 · 콘솔 오류 0 · 캡처 3장."""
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
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9609
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch96'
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
BASE = 'http://127.0.0.1:%d/?v97=%d&onboard=0&test=1' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()
VER = '1.28.97'


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:560] if detail is not None else ''), flush=True)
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
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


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
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.97" in idx and "1.28.96" not in idx and "1.28.96" not in appmin and "VERSION = '1.28.97'" in dsw
      and "VERSION = '1.28.97'" in ssw and str(pkg.get('version', '')).endswith('1.28.97') and "APP_VER = '1.28.97'" in main_src)
check('Z2 버전 1.28.97 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.96 잔존 0', z2,
      {'idx': '1.28.97' in idx, 'app96': appmin.count('1.28.96'), 'dsw': "VERSION = '1.28.97'" in dsw, 'ssw': "VERSION = '1.28.97'" in ssw, 'pkg': pkg.get('version')})

# Z3 config.js 밸런스 수치
z3 = {
    'exp': 'expFor(level) { return Math.round(90 + 58 * Math.pow(Math.max(1, level), 1.38)); }' in cfg_src,
    'stat': '250 + 120 * n * n * (1 + 0.4 * n)' in cfg_src,
    'tac': all(s in cfg_src for s in ['base: 1520, step: 1040', 'base: 1360, step: 960', 'base: 1440, step: 1000']),
    'evo': all(s in cfg_src for s in ['cost: 3600,', 'cost: 10400,', 'cost: 26000,']),
    'shard': 'SKILL_SHARD_NEED = [2, 5, 12, 26, 55]' in cfg_src and 'SKILL_COIN_COST = [600, 1200, 2400, 4500, 8000]' in cfg_src,
    'chest_shard0': all(re.search(r'\b' + k + r":\s*\{[^\n]*shard: \[0, 0\]", cfg_src) for k in ['wood', 'rare', 'epic', 'master', 'pro', 'legend']),
    'noskin': 'CHEST_NOSKIN_BONUS = { coinMul: 1.5, shardAdd: 0 }' in cfg_src,
    'feeder': all(s in cfg_src for s in ['hitGoldCap: 2,', 'hitExp: 1,', 'dailyGoldCap: 500,', 'dailyExpCap: 200,']),
    'trophy': 'export const TROPHY_MAX = 5000;' in cfg_src,
    'evolve_tbl': all(s in cfg_src for s in ["{ key: 'n2a', from: 'n', to: 'a', cost: 12, base: 50, step: 15 }", "{ key: 'a2r', from: 'a', to: 'r', cost: 20, base: 40, step: 12 }",
                                              "{ key: 'r2e', from: 'r', to: 'e', cost: 35, base: 30, step: 10 }", "{ key: 'e2l', from: 'e', to: 'l', cost: 60, base: 20, step: 8 }", "{ key: 'l2h', from: 'l', to: 'h', cost: 100, base: 10, step: 5 }"]),
    'dup': 'DUP_SHARDS = { n: 1, a: 2, r: 4, e: 10, l: 25, h: 50 }' in cfg_src and 'DUP_GOLD = { n: 6, a: 12, r: 20, e: 35, l: 60, h: 120 }' in cfg_src,
    'shop_pack': 'DAILY_SHOP_SHARD_PACKS = [{ n: 2, price: 3500 }, { n: 4, price: 6000 }]' in store_src,
    'att_month': 'export function kstMonthStr' in store_src and 'function _attMonth(ms)' in store_src,
    'streak': 'return st >= 3 ? 1 : 0;' in store_src,
}
check('Z3 config/store 밸런스 수치 — expFor 58 · statCost 120n²(1+0.4n) · 전술×4 · 진화×4 · 조각 [2,5,12,26,55] · 코인×5 · 상자 조각 0 · 노스킨 +0 · FEEDER 2G/1EXP/상한 500·200 · TROPHY_MAX 5000 · 진화표 5단계 · 중복 표 · 조각팩 3500/6000 · 출석 월 리셋 · 연승 보너스 1', all(z3.values()), z3)

# Z4 골드 폭주 분리 (main.js)
z4 = {
    'postdef': 'function addPostCoins(n)' in main_src,
    'rally': 'addPostCoins(tier === 5 ? 2 : (tier === 10 ? 4 : 8));' in main_src,
    'fever': 'addPostCoins(4);   /* v1.28.97 — 피버 보너스 14→4' in main_src,
    'old_rally_gone': 'addCoinsLater(tier === 5 ? 6' not in main_src,
    'old_fever_gone': 'addCoinsLater(14)' not in main_src,
    'settle': 'const coins = Math.round((G.coinsEarned + (win ? REWARD.matchWin : REWARD.matchLose) + (win ? REWARD.setWin * m.sets.me : 0)) * recMul) + postCoins;' in main_src,
    'post_reset': main_src.count('G.coinsPost = 0') >= 4,
    'quit': 'addCoins((G.coinsEarned || 0) + (G.coinsPost || 0) + REWARD.quit);' in main_src,
    'feeder_gate': 'feederDailyGrant(wantGain, FEEDER.hitExp || 1)' in main_src and 'grant.gold === 0 && grant.exp === 0 && !t.capNoted' in main_src,
    'win_chest_100': ('if (win && !friendly) {\n    const ctype = rollChestForArena(arenaIndex(save.trophy || 0));\n    const g = grantChest(ctype);' in main_src),
    'trophy_clamp': 'Math.min(TROPHY_MAX, Math.round(n || 0))' in main_src and 'Math.min(99999' not in main_src,
}
check('Z4 골드 폭주 분리 — 랠리 2/4/8·피버 4 addPostCoins(배율 밖 후가산) · 정산 +postCoins · G.coinsPost 리셋 4곳+포기 경로 · 발사기 일일 상한 게이트 · 승리 상자 100% 지급 유지 · 트로피 clamp 5000', all(z4.values()), z4)

# Z5 진화/중복 저장소 구현
z5 = {
    'roll_dup': "if (isDup) {\n    return Object.assign(base, { kind: 'dup', owned: true, dup: true, dupShards, dupGold, dupName" in store_src,
    'reward_dup': "} else if (skinKind === 'dup') {" in store_src and 'save.skinShards = Math.max(0, Math.round(save.skinShards || 0)) + (rolled.dupShards || 0);' in store_src,
    'shards_field': 'skinShards: 0,' in store_src and 'evolvePity: {},' in store_src,
    'evolve_fn': 'export function evolveByShards(key, rng)' in store_src and 'const success = chance >= 100 ? true : roll < chance;' in store_src,
    'no_destroy': 'pieceOwned' in store_src and ("const fresh = pool.filter((p) => !pieceOwned(p.id));" in store_src),
    'feeder_fn': 'export function feederDailyGrant(wantGold, wantExp, ms)' in store_src,
    'ui_icon': 'export function partIconSvg(part, sk)' in ui_src and "partIconSvg(part, sk)" in ui_src and 'partIconSvg(pi.part' in ui_src,
    'ui_evolve': 'openEvolveSheet()' in ui_src and 'evolveTap(key)' in ui_src and 'data-evolve-open' in ui_src,
}
check('Z5 저장소/UI 구현 — 중복 dup 분기·파편 적립·evolveByShards(천장 100%)·보유 파츠 비파괴·feederDailyGrant·파츠 SVG 아이콘·확률 진화 모달', all(z5.values()), z5)

# ============================================================
# 브라우저 검증 (390)
# ============================================================
try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = new_page(br, 390, 844, BASE, errs, dsf=1)
        pg.wait_for_timeout(900)

        # ---------- C1 밸런스 훅 ----------
        bal = pg.evaluate("() => window.__SR.balance()")
        c1_ok = (bal['expTotal'] == 1394591 and bal['statOne'] == 654750 and bal['statAll'] == 1964250 and bal['tacticTotal'] == 51600
                 and bal['evoTotal'] == 40000 and bal['skillShardNeed'] == [2, 5, 12, 26, 55] and bal['skillCoinCost'] == [600, 1200, 2400, 4500, 8000]
                 and bal['trophyMax'] == 5000 and bal['feeder'] == {'hitGold': 1, 'cap': 2, 'hitExp': 1, 'dailyGoldCap': 500, 'dailyExpCap': 200}
                 and [[t['cost'], t['base'], t['step']] for t in bal['shardEvolve']] == [[12, 50, 15], [20, 40, 12], [35, 30, 10], [60, 20, 8], [100, 10, 5]]
                 and bal['dupShards'] == {'n': 1, 'a': 2, 'r': 4, 'e': 10, 'l': 25, 'h': 50}
                 and bal['testChance'] == [[50, 65, 100], [40, 52, 100], [30, 40, 100], [20, 28, 100], [10, 15, 100]])
        check('C1 밸런스 실측 훅 — EXP 합 1,394,591 · 스탯 654,750×3=1,964,250 · 전술 51,600 · 진화 40,000 · 스킬 조각 400·코인 66,800 · 확률 천장(50+15→100 · 10+5→100)', c1_ok, bal)

        # ---------- C2 RACKET_SKINS 중복 색/그립 정리 ----------
        cat = pg.evaluate("() => window.__SR.skins.catalog().map(s => ({id:s.id, color:s.color, color2:s.color2, cfg:s.cfg}))")
        from collections import Counter
        gC = Counter(s['cfg']['grip'] for s in cat)
        fgC = Counter(s['cfg']['frame'] + '/' + s['cfg']['grip'] for s in cat)
        triC = Counter(s['cfg']['frame'] + '/' + s['cfg']['string'] + '/' + s['cfg']['grip'] for s in cat)
        cC = Counter(s['color'] for s in cat)
        c2C = Counter(s['color2'] for s in cat)
        c2 = {'n': len(cat), 'gripMax': max(gC.values()), 'gripsUsed': len(gC), 'black': gC.get('black', 0), 'white': gC.get('white', 0),
              'fgDup': [k for k, v in fgC.items() if v > 1], 'triDup': [k for k, v in triC.items() if v > 1],
              'colorDup': [k for k, v in cC.items() if v > 1], 'color2Dup': [k for k, v in c2C.items() if v > 1]}
        c2_ok = (c2['n'] == 43 and c2['gripMax'] <= 2 and c2['gripsUsed'] >= 22 and c2['black'] <= 2 and c2['white'] <= 2
                 and c2['fgDup'] == [] and c2['triDup'] == [] and c2['colorDup'] == [] and c2['color2Dup'] == [])
        check('C2 RACKET_SKINS 정리 — 43종 · 그립 최대 2회(사용 %d종 · black %d · white %d) · frame+grip 중복 0 · 3중복 0 · color/color2 중복 0' % (c2['gripsUsed'], c2['black'], c2['white']), c2_ok, c2)

        # ---------- C3 파츠 SVG 아이콘 (43종 × 4파츠) ----------
        ic = pg.evaluate("""() => { const S = window.__SR; const out = { bad: [], fewColor: [], combos: [], shapeCount: 0 };
          const parts = ['frame', 'string', 'grip', 'body'];
          S.skins.catalog().forEach(sk => {
            const cols = [], shapes = [];
            parts.forEach(pt => { const svg = S.partIcon(pt, sk.id);
              const cs = svg.match(/class="psi psi-([a-z]+)"/); const c1 = svg.match(/data-c1="([^"]+)"/); const c2 = svg.match(/data-c2="([^"]+)"/);
              if (!svg.startsWith('<svg') || !cs || cs[1] !== pt || !c1 || !/^#[0-9a-f]{6}$/i.test(c1[1]) || !c2) out.bad.push([sk.id, pt]);
              shapes.push(pt); if (c1) cols.push(c1[1].toLowerCase()); });
            out.shapeCount += new Set(shapes).size;
            if (new Set(cols).size < 3) out.fewColor.push([sk.id, cols]);
            out.combos.push(cols.join(','));
          });
          out.uniqCombos = new Set(out.combos).size; out.n = out.combos.length;
          return out; }""")
        c3_ok = (ic['bad'] == [] and ic['fewColor'] == [] and ic['shapeCount'] == 43 * 4 and ic['uniqCombos'] >= 40)
        check('C3 파츠 SVG 아이콘 43종×4 — shape 4종(frame/string/grip/body) · 데이터 색 hex · 스킨당 4파츠 색 3종 이상 · 파츠 색 조합 %d/%d종 고유' % (ic['uniqCombos'], ic['n']), c3_ok, {'bad': ic['bad'][:4], 'few': ic['fewColor'][:4], 'uniq': ic['uniqCombos'], 'n': ic['n']})

        # ---------- C4 상자 100% 드롭 유지 + 중복 → ✨ 스킨 파편 ----------
        STD_CHESTS = ('wood', 'rare', 'epic', 'master', 'pro', 'legend')
        ch = pg.evaluate("""() => { const S = window.__SR;
          S.save.skins.pieces = []; S.save.skinShards = 0; S.save.coins = 1000; S.keys.add(5);
          const rolledA = S.chests.rollSkin('wood', () => 0);
          S.pieces.grant(rolledA.pieceId);
          const coins0 = S.save.coins;
          S.chests.grant('wood');
          const idx = S.chests.slots().findIndex(c => c && c.type === 'wood');
          const r = S.chests.open(idx, true, { rng: () => 0 });
          const rolledB = S.chests.rollSkin('master', () => 0.01);
          return { rolledA: rolledA.kind, dupKind: r.ok ? r.skinKind : ('ERR:' + r.reason), dup: !!(r.skin && r.skin.dup), dupShards: r.dupShards, dupGold: r.dupGold,
            bonusCoin: r.bonusCoin, shards: S.save.skinShards, coinsDelta: S.save.coins - coins0, baseCoin: r.coins, owned: S.pieces.owned().length,
            partLabel: r.skin && r.skin.partLabel, shardsObj: r.shards, dupLv: S.chests.types().map(t => [t.id, t.skinChance, t.shard]) };
        }""")
        c4_ok = (ch['rolledA'] == 'racket' and ch['dupKind'] == 'dup' and ch['dup'] and ch['dupShards'] == 1 and ch['dupGold'] == 6
                 and ch['bonusCoin'] == 6 and ch['shards'] == 1 and ch['coinsDelta'] == ch['baseCoin'] + 6 and ch['owned'] == 1 and ch['shardsObj'] is None
                 and all(t[2] == [0, 0] for t in ch['dupLv'] if t[0] in STD_CHESTS)
                 and [t[1] for t in ch['dupLv'] if t[0] in STD_CHESTS] == [0.4, 0.6, 0.8, 1, 1, 1])
        check('C4 상자 중복 전환 — 보유 파츠 재당첨 → kind dup · ✨ 스킨 파편 +1 · 🪙 +6 · 스킬 조각 0 · 상자 6종 skinChance 40/60/80/100/100/100 유지', c4_ok, ch)

        # ---------- C5 확률 진화 성공/실패/천장/비파괴 ----------
        ev = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard;
          S.save.evolvePity = {}; E.addShards(1000 - E.shards());
          const owned0 = S.pieces.owned().length; const sh0 = E.shards();
          const ok1 = E.try('n2a', () => 0);
          const owned1 = S.pieces.owned().length; const sh1 = E.shards();
          const fail = E.try('n2a', () => 0.99);
          const owned2 = S.pieces.owned().length;
          const info1 = E.info().find(t => t.key === 'n2a');
          E.setPity('l2h', 18);
          const info2 = E.info().find(t => t.key === 'l2h');
          const ceil = E.try('l2h', () => 0.999);
          const infoAll = E.info();
          E.addShards(-E.shards());
          const poor = E.try('n2a', () => 0);
          return { ok1: { ok: ok1.ok, success: ok1.success, chance: ok1.chance, piece: ok1.piece && { id: ok1.piece.id, rarity: ok1.piece.rarity, name: ok1.piece.name }, shards: ok1.shards },
            owned0, owned1, owned2, sh0, sh1, fail: { success: fail.success, chance: fail.chance, next: fail.nextChance, pity: fail.pity, shards: fail.shards },
            info1: { chance: info1.chance, pity: info1.pity, can: info1.can }, info2: { chance: info2.chance, guaranteed: info2.guaranteed },
            ceil: { success: ceil.success, chance: ceil.chance, piece: ceil.piece && ceil.piece.id, shards: ceil.shards },
            keys: infoAll.map(t => t.key), poor: { ok: poor.ok, reason: poor.reason } };
        }""")
        c5_ok = (ev['ok1']['ok'] and ev['ok1']['success'] and ev['ok1']['chance'] == 50 and ev['ok1']['piece'] and ev['ok1']['piece']['rarity'] == 'a'
                 and ev['sh1'] == ev['sh0'] - 12 and ev['owned1'] == ev['owned0'] + 1
                 and ev['fail']['success'] is False and ev['fail']['next'] == 65 and ev['fail']['pity'] == 1 and ev['fail']['shards'] == ev['sh1'] - 12
                 and ev['owned2'] == ev['owned1'] and ev['info1']['chance'] == 65
                 and ev['info2']['chance'] == 100 and ev['info2']['guaranteed'] and ev['ceil']['success'] is True and ev['ceil']['chance'] == 100
                 and ev['keys'] == ['n2a', 'a2r', 'r2e', 'e2l', 'l2h'] and ev['poor'] == {'ok': False, 'reason': 'shard'})
        check('C5 확률 진화 — n→a 성공(50%·파편 -12·고급 파츠 +1) · 실패(파편만 -12·보유 파츠 유지·보정 65%) · l→h 18실패 후 100% 천장 성공 · 파편 부족 거부', c5_ok, ev)

        # ---------- C6 트로피 5,000 상한 ----------
        tr = pg.evaluate("() => { const S = window.__SR; S.setTrophy(99999); const a = S.save.trophy; S.setTrophy(4800); const b = S.save.trophy; S.setTrophy(0); const c = S.save.trophy; return { cap: a, mid: b, zero: c, max: S.balance().trophyMax }; }")
        check('C6 트로피 5,000 상한 — setTrophy(99999)→%d · 4800 유지 %d · 0 회복 %d' % (tr['cap'], tr['mid'], tr['zero']), tr['cap'] == 5000 and tr['mid'] == 4800 and tr['zero'] == 0, tr)

        # ---------- C7 30일 출석 월간(KST YYYY-MM) 자동 리셋 ----------
        at = pg.evaluate("""() => { const S = window.__SR; S.attendance.reset();
          const DEC = Date.UTC(2026, 11, 10, 3, 0, 0), JAN = Date.UTC(2027, 0, 5, 3, 0, 0);
          S.attendance.tick(DEC); const a0 = S.attendance.state(DEC);
          const c0 = S.attendance.claim(1, DEC); const a0b = S.attendance.state(DEC);
          S.attendance.tick(JAN); const a1 = S.attendance.state(JAN); const a1b = S.attendance.state(JAN);
          const r = { m0: a0.month, days0: a0.days, can0: a0.canClaimToday, c0: c0.ok, cl0: a0b.claimedCount,
            m1: a1.month, days1: a1.days, cl1: a1.claimedCount, can1: a1.canClaimToday, cl1b: a1b.claimedCount, days1b: a1b.days, next1: a1.nextDay, claimed0: a1.claimed };
          S.attendance.reset();
          return r; }""")
        c7_ok = (at['m0'] == '2026-12' and at['days0'] == 1 and at['can0'] and at['c0'] and at['cl0'] == 1
                 and at['m1'] == '2027-01' and at['days1'] == 1 and at['cl1'] == 0 and at['claimed0'] == [] and at['next1'] == 1 and at['can1'])
        check('C7 출석 월간 리셋 — 2026-12 1일차 수령(claimed 1) → 2027-01: 새 달 cycle·claimed 0·다음 1일차·수령 가능(canClaimToday)', c7_ok, at)

        # ---------- C8 훈련장 발사기 일일 상한 ----------
        fd = pg.evaluate("""() => { const S = window.__SR; S.save.feederDaily = { date: '', gold: 0, exp: 0 };
          const g1 = S.feeder.grant(100, 5), g2 = S.feeder.grant(450, 250), g3 = S.feeder.grant(2, 1), st = S.feeder.daily();
          S.save.feederDaily = { date: '', gold: 0, exp: 0 };
          return { g1: [g1.gold, g1.exp], g2: [g2.gold, g2.exp, g2.capReached], g3: [g3.gold, g3.exp, g3.capReached], used: [st.gold, st.exp], banks: S.balance().feeder }; }""")
        c8_ok = (fd['g1'] == [100, 5] and fd['g2'] == [400, 195, True] and fd['g3'] == [0, 0, True] and fd['used'] == [500, 200]
                 and fd['banks'] == {'hitGold': 1, 'cap': 2, 'hitExp': 1, 'dailyGoldCap': 500, 'dailyExpCap': 200})
        check('C8 발사기 일일 상한 — 100G/5 → 400G/195(합 500G·200EXP 상한 도달) → 0G/0EXP(보상 중단) · 1타 최대 2G·EXP 1', c8_ok, fd)

        # ---------- C9 오늘의 상점 조각팩 가격 ----------
        so = pg.evaluate("""() => { const S = window.__SR; const off = S.shop.offers(Date.UTC(2026, 11, 31, 3, 0, 0));
          return { n: off.offers.length, sh: off.offers.filter(o => o.kind === 'shards').map(o => o.n + '/' + o.price), parts: off.offers.filter(o => o.kind === 'part').map(o => o.price + '/' + o.currency) }; }""")
        c9_ok = so['n'] == 6 and '2/3500' in so['sh'] and '4/6000' in so['sh'] and all(p == '500/coin' or p.endswith('/key') for p in so['parts'])
        check('C9 오늘의 상점 6칸 — 스킬 조각팩 ×2 3,500G · ×4 6,000G · 일반 파츠 500G · 상위 파츠 🔑', c9_ok, so)

        # ---------- D1 가방 파츠 아이콘 UI + 캡처 ----------
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagSelSkin = 'cherryBlossom'; S.ui.showPane('bag'); S.ui.renderBag({ resetScroll: true }); }""")
        pg.wait_for_timeout(500)
        b1 = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail');
          const rows = d ? [...d.querySelectorAll('.bag-piece-row')] : [];
          const icos = rows.map(r => { const svg = r.querySelector('.bpr-ico svg.psi'); return svg ? { part: svg.getAttribute('data-psi'), c1: svg.getAttribute('data-c1'), c2: svg.getAttribute('data-c2'), box: (() => { const b = svg.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })() } : null; });
          const bar = document.getElementById('bag-shard-bar');
          const pane = document.querySelector('.menu-pane[data-pane="bag"]');
          return { id: d && d.dataset.detailSkin, rows: rows.length, icos, shardBar: !!bar, barTxt: bar ? bar.innerText.replace(/\\s+/g, ' ').trim() : '',
            docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth, paneSW: pane ? pane.scrollWidth : 0, paneCW: pane ? pane.clientWidth : 0,
            colors: icos.filter(Boolean).map(i => i.c1).filter(Boolean) }; }""")
        if b1.get('icos'):
            try:
                pg.evaluate("() => { const d = document.getElementById('bag-skin-detail'); if (d) d.scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(250)
            except Exception:
                pass
        cap(pg, os.path.join(OUT, 'v12897-bag-parts-390.png'))
        d1_ok = (b1['id'] == 'cherryBlossom' and b1['rows'] == 4 and all(b1['icos']) and [i['part'] for i in b1['icos']] == ['frame', 'string', 'grip', 'body']
                 and len(set(b1['colors'])) >= 3 and all(i['box'][0] >= 18 for i in b1['icos']) and b1['shardBar']
                 and b1['docSW'] <= b1['docCW'] + 1 and b1['paneSW'] <= b1['paneCW'] + 1)
        check('D1 가방 스킨 상세 4파츠 — .bpr-ico 안 SVG 4종(frame/string/grip/body) · 실제 배색 %d색 · ✨ 스킨 파편 바 · 가로 넘침 0 → v12897-bag-parts-390.png' % len(set(b1['colors'])), d1_ok, b1)

        # ---------- D2 확률 진화 모달 UI + 성공 연출 + 캡처 ----------
        pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; S.save.evolvePity = {}; E.addShards(500 - E.shards()); S.ui.renderBag(); }""")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('#bag-shard-bar [data-evolve-open]'); if (b) b.click(); }")
        pg.wait_for_timeout(350)
        m1 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('evolve-modal');
          const rows = [...document.querySelectorAll('#ev-list .ev-row')].map(r => r.innerText.replace(/\\s+/g, ' ').trim());
          const btns = document.querySelectorAll('#ev-list .ev-btn').length;
          return { hidden: !ov || ov.classList.contains('hidden'), rows, btns, shards: document.getElementById('ev-shards') ? document.getElementById('ev-shards').textContent : '',
            card: (() => { const c = ov ? ov.querySelector('.ev-card') : null; const b = c ? c.getBoundingClientRect() : null; return b ? [Math.round(b.width), Math.round(b.height)] : null; })(),
            sw: ov ? ov.scrollWidth : 0, cw: ov ? ov.clientWidth : 0 }; }""")
        cap(pg, os.path.join(OUT, 'v12897-evolve-390.png'))
        d2_ok = (not m1['hidden'] and len(m1['rows']) == 5 and m1['btns'] == 5 and m1['shards'] == '500'
                 and all(s in m1['rows'][0] for s in ['일반 → 고급', '50%', '기본 50%', '실패 +15%', '12', '보유 500'])
                 and all(s in m1['rows'][4] for s in ['레전드 → 히든', '10%', '기본 10%', '실패 +5%', '100'])
                 and m1['sw'] <= m1['cw'] + 1)
        check('D2 ✨ 확률 진화 모달 — 5단계 행(비용·기본 확률·실패 보정·현재 확률·보유 파편 500) · 진화 버튼 5 · 넘침 0 → v12897-evolve-390.png', d2_ok, m1)

        ev2 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; E.setPity('n2a', 4);
          S.ui.renderEvolveSheet(); const row0 = document.querySelector('#ev-list .ev-row[data-ev="n2a"]');
          const btn = row0.querySelector('.ev-btn'); const enabled = !btn.disabled; const txt0 = row0.innerText.replace(/\\s+/g, ' ').trim();
          const sh0 = E.shards(); const owned0 = S.pieces.owned().length; btn.click(); const g = document.getElementById('toast');
          const ov = document.getElementById('evolve-modal');
          return { enabled, txt0, sh0, sh1: E.shards(), owned0, owned1: S.pieces.owned().length, toast: g ? g.textContent : '', win: ov.classList.contains('ev-win'),
            pityAfter: E.info().find(t => t.key === 'n2a').pity, info: E.info().find(t => t.key === 'n2a') }; }""")
        pg.wait_for_timeout(300)
        d2b_ok = (ev2['enabled'] and '100%' in ev2['txt0'] and '확정' in ev2['txt0'] and ev2['sh1'] == ev2['sh0'] - 12 and ev2['owned1'] == ev2['owned0'] + 1
                  and '진화 성공' in ev2['toast'] and ev2['win'] and ev2['pityAfter'] == 0)
        check('D2b 진화 버튼 클릭(천장 100%) — 확률 100%·확정 표시 · 파편 -12 · 상위 등급 파츠 +1 · 팡파르(ev-win) · toast "진화 성공" · 실패 보정 리셋', d2b_ok, ev2)
        cap(pg, os.path.join(OUT, 'v12897-evolve-result-390.png'))

        # ---------- D3 오늘의 상점 파츠 카드 컬러 아이콘 UI + 캡처 ----------
        pg.evaluate("() => { const S = window.__SR; S.ui.closeEvolveSheet(); S.ui.bagSelSkin = ''; S.ui.renderBag(); S.ui.refreshMenu(); S.ui.openKeyChest(); }")
        pg.wait_for_timeout(600)
        sh1 = pg.evaluate("""() => { const S = window.__SR; const grid = document.getElementById('kc-daily-grid');
          const cells = grid ? [...grid.querySelectorAll('.kcd-cell')] : [];
          const parts = grid ? [...grid.querySelectorAll('.kcd-cell.skin.part')] : [];
          const icos = parts.map(c => { const svg = c.querySelector('.kcd-ico svg.psi'); return svg ? { piece: c.dataset.piece, part: svg.getAttribute('data-psi'), c1: svg.getAttribute('data-c1'), c2: svg.getAttribute('data-c2'), box: (() => { const b = svg.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })() } : null; });
          const card = document.querySelector('#keychest .kc-card');
          return { cells: cells.length, parts: parts.length, icos, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
            cardSW: card ? card.scrollWidth : 0, cardCW: card ? card.clientWidth : 0 }; }""")
        try:
            pg.evaluate("() => { const g = document.getElementById('kc-daily-grid'); if (g) g.scrollIntoView({ block: 'center' }); }")
            pg.wait_for_timeout(250)
        except Exception:
            pass
        cap(pg, os.path.join(OUT, 'v12897-shop-parts-390.png'))
        d3_ok = (sh1['cells'] == 6 and sh1['parts'] >= 2 and len(sh1['icos']) == sh1['parts'] and all(sh1['icos'])
                 and all(i['part'] in ('frame', 'string', 'grip', 'body') for i in sh1['icos'])
                 and len(set(i['c1'] for i in sh1['icos'])) >= 2 and all(i['box'][0] >= 18 for i in sh1['icos'])
                 and sh1['docSW'] <= sh1['docCW'] + 1 and sh1['cardSW'] <= sh1['cardCW'] + 1)
        check('D3 오늘의 상점 파츠 카드 — 6칸 중 파츠 %d장 .kcd-ico SVG(%s) · 실제 배색 · 넘침 0 → v12897-shop-parts-390.png' % (sh1['parts'], ','.join(i['part'] for i in sh1['icos'])), d3_ok, sh1)

        # 콘솔 오류 0 (390)
        check('D4 390 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:5])
        ctx.close()

        # ---------- E 320×568 넘침 0 · 콘솔 오류 0 ----------
        try:
            errsS = []
            ctxS, pgS = new_page(br, 320, 568, BASE, errsS, dsf=2)
            pgS.wait_for_timeout(700)
            e1 = pgS.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = 'thunderGold';
              ['thunderGold:frame', 'thunderGold:string', 'thunderGold:grip', 'thunderGold:body'].forEach(id => S.pieces.grant(id));
              S.ui.showPane('bag'); S.ui.renderBag({ resetScroll: true }); const S2 = window.__SR; S2.evolveShard.addShards(200 - S2.evolveShard.shards()); S2.ui.renderBag(); S2.ui.openEvolveSheet();
              const ov = document.getElementById('evolve-modal'); const card = ov.querySelector('.ev-card'); const cb = card.getBoundingClientRect();
              const pane = document.querySelector('.menu-pane[data-pane="bag"]');
              const d = document.getElementById('bag-skin-detail'); const rows = d ? [...d.querySelectorAll('.bag-piece-row')] : [];
              const ovf = [...card.querySelectorAll('*')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => (e.className || e.tagName).toString().slice(0, 24));
              const dSW = document.documentElement.scrollWidth, dCW = document.documentElement.clientWidth;
              S2.ui.closeEvolveSheet();
              return { shardBar: !!document.getElementById('bag-shard-bar'), rows: rows.length, svg: document.querySelectorAll('#bag-skin-detail .bpr-ico svg.psi').length,
                modalW: Math.round(cb.width), modalSW: card.scrollWidth, modalCW: card.clientWidth, ovf, dSW, dCW, paneSW: pane ? pane.scrollWidth : 0, paneCW: pane ? pane.clientWidth : 0 }; }""")
            e2 = pgS.evaluate("""() => { const S = window.__SR; S.ui.refreshMenu(); S.ui.openKeyChest(); const grid = document.getElementById('kc-daily-grid');
              const card = document.querySelector('#keychest .kc-card');
              return { cells: grid ? grid.querySelectorAll('.kcd-cell').length : 0, svg: grid ? grid.querySelectorAll('.kcd-ico svg.psi').length : 0,
                dSW: document.documentElement.scrollWidth, dCW: document.documentElement.clientWidth, cardSW: card ? card.scrollWidth : 0, cardCW: card ? card.clientWidth : 0 }; }""")
            cap(pgS, os.path.join(SCR, 'v12897-320.png'))
            e_ok = (e1['shardBar'] and e1['rows'] == 4 and e1['svg'] == 4 and e1['modalW'] <= 320 and e1['modalSW'] <= e1['modalCW'] + 1 and e1['ovf'] == []
                    and e1['dSW'] <= e1['dCW'] + 1 and e1['paneSW'] <= e1['paneCW'] + 1
                    and e2['cells'] == 6 and e2['svg'] >= 1 and e2['dSW'] <= e2['dCW'] + 1 and e2['cardSW'] <= e2['cardCW'] + 1)
            check('E1 320×568 — 가방 파츠 SVG 4 · 진화 모달 폭 %d·넘침 0 · 상점 6칸 SVG %d · 가로 넘침 0(%d/%d)' % (e1['modalW'], e2['svg'], e1['dSW'], e1['dCW']), e_ok, {'bag': e1, 'shop': e2})
            check('E2 320 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
            ctxS.close()
        except Exception:
            traceback.print_exc()
            check('E 320 검증 예외', False, traceback.format_exc()[-400:])

        br.close()
except Exception:
    traceback.print_exc()
    check('브라우저 검증 예외', False, traceback.format_exc()[-500:])

# 캡처 확인
caps = ['v12897-bag-parts-390.png', 'v12897-evolve-390.png', 'v12897-shop-parts-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z6 필수 캡처 ≥ 8KB (%s)' % ', '.join('%s %dKB' % (c.replace('v12897-', '').replace('.png', ''), v // 1024) for c, v in sz.items()), all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': VER, 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12897.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
