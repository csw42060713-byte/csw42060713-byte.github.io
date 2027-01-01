# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.07 — 실코드 상수 기반 밸런스 시뮬레이터 (읽기 전용: 게임 코드 수정 없음)

 v1.29.03 도감 4/4 보유효과(골드 +0.8%/세트·히든 +2%) + v1.29.04 등급별 파편 합성(§n→a 2개 30%+5 · a→r 3개 25%+4 · r→e 4개 20%+3 · e→l 5개 15%+2 · l→h 6개 10%+2)
 + v1.28.98~v1.29.06 경제 상수(일일 상점 500G 일반 파츠·조각팩 3500/6000G·상위 파츠 🔑15/35 · 스킬 조각 [2,4,10,18,36]·코인 [600..8000] · 상자 스킨확률·중복→그 등급 파편+1+골드)를 실제 config.js/store.js 에서 읽어 시뮬레이션합니다.

· js/config.js 를 node 로 그대로 import 해 실제 상수를 읽고, js/store.js · js/main.js 의
  상수(일일상점 가격 · 후가산 골드)는 정규식으로 읽습니다.
· 하루 10판 · 승률 50% · 11점 단판 · KST 30일 출석 월간 리셋 · 훈련장 발사기 일일 상한(500G/200EXP)
  · 상자 4칸 자동 해금 · 중복 ✨ 스킨 파편 · 확률 진화(천장 100%) · 열쇠 소비(오늘의 상점 상위 파츠 → 레전드/마스터 상자)
  · 트로피 자동 매칭(AI 난이도 배율) · 보스 승급전 · 트로피 로드 · 레벨업 보상 · 프리미엄 박스 드롭.
· 사용법:
    python3 test/balance-v12898.py            # 기본: v1.28.98 현재 상수로 측정
    python3 test/balance-v12898.py --trials 16 --json out.json
"""
import glob
import json
import os
import random
import re
import statistics
import subprocess
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_node():
    for p in ['/workspace/work/node20/node-v20.18.0-linux-x64/bin/node'] + glob.glob('/workspace/work/node20/*/bin/node'):
        if os.path.exists(p):
            return p
    return 'node'


NODE = find_node()

JS_DUMP = r"""
import * as C from './js/config.js';
const out = {
  LEVEL: { MAX: C.LEVEL.MAX, expFor: Array.from({length:100},(_,i)=>C.LEVEL.expFor(i+1)), coinsFor: Array.from({length:101},(_,i)=>C.LEVEL.coinsFor(i)),
    shardsFor: Array.from({length:101},(_,i)=>C.LEVEL.shardsFor(i)), keysFor: Array.from({length:101},(_,i)=>C.LEVEL.keysFor(i)),
    chestFor: Array.from({length:101},(_,i)=>C.LEVEL.chestFor(i)), keyEvery: C.LEVEL.keyMilestoneEvery },
  statCost: Array.from({length:16},(_,i)=>C.statCost(5+i)), STAT: C.STAT,
  STAT_INFO: Object.keys(C.STAT_INFO),
  TACTICS: C.TACTICS.map(t=>({id:t.id, base:t.base, step:t.step})), TACTIC_MAX: C.TACTIC_MAX,
  tacticCosts: C.TACTICS.map(t=>Array.from({length:C.TACTIC_MAX},(_,lv)=>C.tacticCost(t.id, lv))),
  EVOLVE: C.EVOLVE.map(e=>e.cost),
  SKILL_SHARD_NEED: C.SKILL_SHARD_NEED, SKILL_COIN_COST: C.SKILL_COIN_COST, SKILL_MAX: C.SKILL_MAX,
  SKILLS: C.SKILLS.map(s=>({id:s.id, unlockLevel:s.unlockLevel})),
  RACKET_SKINS: C.RACKET_SKINS.map(s=>({id:s.id, rarity:s.rarity})),
  SKIN_ORDER: C.SKIN_ORDER, SKIN_PART_ORDER: C.SKIN_PART_ORDER,
  CHEST_TYPES: C.CHEST_TYPES, CHEST_ORDER: C.CHEST_ORDER, PREMIUM_BOX_ORDER: C.PREMIUM_BOX_ORDER,
  CHEST_GRADE_SKIN_PCT: C.CHEST_GRADE_SKIN_PCT, CHEST_NOSKIN_BONUS: C.CHEST_NOSKIN_BONUS,
  DUP_SHARDS: C.DUP_SHARDS, DUP_GOLD: C.DUP_GOLD, SHARD_EVOLVE: C.SHARD_EVOLVE, SHARD_EVOLVE_FULL: C.SHARD_EVOLVE_FULL,
  ARENAS: C.ARENAS.map(a=>({id:a.id, min:a.min, max:a.max, chests:a.chests})),
  PREMIUM_DROP: C.PREMIUM_DROP_BY_ARENA,
  DIFF: C.DIFF, DIFF_REWARD: C.DIFF_REWARD, REWARD: C.REWARD, COMBO_COINS: C.COMBO_COINS,
  FEEDER: C.FEEDER, TROPHY_ROAD: C.TROPHY_ROAD, TROPHY_GAIN: C.TROPHY_GAIN, TROPHY_LOSS: C.TROPHY_LOSS,
  TROPHY_MAX: C.TROPHY_MAX, BOSS_LOSS_DROP: C.BOSS_LOSS_DROP, LEAGUE_PROMO: C.LEAGUE_PROMO,
  MISSIONS: C.MISSIONS, ACHIEVEMENTS: C.ACHIEVEMENTS.map(a=>({id:a.id, coin:a.coin})),
  RIVALS: C.RIVALS.map(r=>({id:r.id, reward:r.reward, diff:r.diff})),
  ATTENDANCE_REWARDS: C.ATTENDANCE_REWARDS.map(r=>({day:r.day, chest:r.chest||null, keys:r.keys||0, gold:r.gold||0})),
  ATTENDANCE_DAYS: C.ATTENDANCE_DAYS,
  STREAK_KEY_EVERY: C.STREAK_KEY_EVERY, STREAK_KEY_REWARD: C.STREAK_KEY_REWARD,
  BOSSES: C.BOSSES.map(b=>({name:b.name, reward:b.reward||null, diffKey:b.diff&&b.diff.key, dir:b.diff&&{aiSpeed:b.diff.aiSpeed, reaction:b.diff.reaction}})),
  KEY: C.KEY, TUTORIAL_REWARD: C.TUTORIAL_REWARD, COLLECTION_BONUS: C.COLLECTION_BONUS,
  CHEST_GRADE_BONUS: C.CHEST_GRADE_BONUS, DUP_SHARDS: C.DUP_SHARDS,
  SKIN_GRADES: C.SKIN_GRADES.map(g=>({key:g.key, name:g.name})),
  TROPHY_STYLE_BONUS: C.TROPHY_STYLE_BONUS,
  LEAGUE_AI_KEY: C.LEAGUE_AI_KEY,
};
console.log(JSON.stringify(out));
"""


def load_consts():
    r = subprocess.run([NODE, '--input-type=module', '-e', JS_DUMP], cwd=SRC, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit('node config dump failed: ' + r.stderr[:500])
    c = json.loads(r.stdout.strip().splitlines()[-1])
    store = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
    main = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
    m = re.search(r'DAILY_SHOP_PART_PRICE = (\d+);', store)
    c['SHOP_PART_PRICE'] = int(m.group(1))
    m = re.search(r'DAILY_SHOP_SHARD_PACKS = \[\{ n: (\d+), price: (\d+) \}, \{ n: (\d+), price: (\d+) \}\]', store)
    c['SHOP_SHARD_PACKS'] = [[int(m.group(1)), int(m.group(2))], [int(m.group(3)), int(m.group(4))]]
    m = re.search(r'DAILY_SHOP_KEY_PRICE = \{ e: (\d+), l: (\d+) \}', store)
    c['SHOP_KEY_PRICE'] = {'e': int(m.group(1)), 'l': int(m.group(2))}
    m = re.search(r'SHOP_CHEST_KEYS = \{ master: (\d+), pro: (\d+), legend: (\d+) \}', store)
    c['SHOP_CHEST_KEYS'] = {'master': int(m.group(1)), 'pro': int(m.group(2)), 'legend': int(m.group(3))}
    # v1.28.97 후가산 골드 (배율 밖) — main.js 실코드
    m = re.search(r'addPostCoins\(tier === 5 \? (\d+) : \(tier === 10 \? (\d+) : (\d+)\)\);', main)
    c['POST_RALLY'] = [int(m.group(1)), int(m.group(2)), int(m.group(3))]
    m = re.search(r'addPostCoins\((\d+)\);', main)
    c['POST_FEVER'] = int(m.group(1))
    # dup 전환은 DUP_SHARDS/DUP_GOLD/CHEST_TYPES 사용
    return c


# ---------------------------------------------------------------
# 판당 골드·EXP 몬테카를로 (감사 MC 모델: 스테이지별 랠리 길이·퍼펙트 분포 — 플레이어 숙련도 가정)
# ---------------------------------------------------------------
STAGE = [
    (0.25, 0.04, 0.005, 0.16, 0.55, 0.22),
    (0.38, 0.09, 0.015, 0.21, 0.55, 0.24),
    (0.48, 0.15, 0.030, 0.26, 0.55, 0.26),
    (0.55, 0.20, 0.050, 0.30, 0.55, 0.27),
    (0.60, 0.25, 0.070, 0.33, 0.55, 0.28),
]
ARENA_MUL_KEYS = ['rookie', 'mid', 'pro', 'pro', 'elite']   # LEAGUE_AI_KEY (c = mid, b/m = pro, p = elite)


def match_mc(c, N=20000, seed=11):
    r = random.Random(seed)
    rw = c['REWARD']; combo = c['COMBO_COINS']; post = c['POST_RALLY']; fever_post = c['POST_FEVER']
    golds, exps = [], []
    for ai, (p5, p10, p15, qp, qg, sm) in enumerate(STAGE):
        gs = []; es = []
        for _ in range(N):
            win = r.random() < 0.5
            T = 19 if win else 18
            won = 11 if win else 7
            coins_in = 0; coins_post = 0; perfect = 0; gauge = 0; best = 0; smashes = 0
            for pt in range(T):
                u = r.random()
                if u < p15: L = 16 + int(r.random() * 6); tier = 15
                elif u < p10: L = 11 + int(r.random() * 3); tier = 10
                elif u < p5: L = 6 + int(r.random() * 3); tier = 5
                else: L = 1 + int(r.random() * 4); tier = 0
                best = max(best, L)
                hp = max(1, round(L / 2))
                for h in range(hp):
                    x = r.random()
                    if x < qp:
                        perfect += 1; coins_in += rw['perfect']; gauge = min(100, gauge + 24)
                        if gauge >= 100 and r.random() < 0.85 and r.random() < sm + 0.25:
                            gauge = 0; coins_post += fever_post; smashes += 1
                    elif x < qp + qg: gauge = min(100, gauge + 9)
                    else: gauge = max(0, gauge - 5)
                coins_in += rw['point']
                if L >= 6: coins_in += rw['rally']
                if tier >= 5: coins_post += post[0]
                if tier >= 10: coins_post += post[1]
                if tier >= 15: coins_post += post[2]
                gauge = max(0, gauge - 1.5)
            wc = int(round(won * 0.75))
            coins_in += wc * rw['winner']
            coins_in += rw['matchWin'] + rw['setWin'] if win else rw['matchLose']
            mul = c['DIFF_REWARD'][ARENA_MUL_KEYS[ai]]['mul']
            gs.append(round(coins_in * mul) + coins_post)
            es.append(round((70 if win else 34) * mul) + min(40, best * 2) + min(30, perfect * 2) + min(24, wc * 2))
        golds.append(statistics.mean(gs)); exps.append(statistics.mean(es))
    return [round(x) for x in golds], [round(x) for x in exps]


def simulate_day_loop(c, mg, me, M=10, w=0.5, seed=1, days=1100, stat_total=None, core_total=None, n_shop=False,
                      start_state=None, n_evolve_policy=1):
    r = random.Random(seed)
    skins = c['RACKET_SKINS']
    by_grade = {}
    for s in skins: by_grade.setdefault(s['rarity'], []).append(s['id'])
    pieces = set()
    def grade_of_piece(pid):
        for g, ids in by_grade.items():
            for sid in ids:
                if pid.startswith(sid + ':'): return g
        return 'n'
    all_pieces = [sid + ':' + part for sid in c['SKIN_ORDER'] for part in c['SKIN_PART_ORDER']]
    piece_grade = {p: grade_of_piece(p) for p in all_pieces}
    grade_pieces = {}
    for p in all_pieces: grade_pieces.setdefault(piece_grade[p], []).append(p)
    skins_of_grade = by_grade

    CT = c['CHEST_TYPES']; PCT = c['CHEST_GRADE_SKIN_PCT']; DSH = c['DUP_SHARDS']; DG = c['DUP_GOLD']
    CB_GOLD = {k: float((v or {}).get('gold', 0) or 0) for k, v in (c.get('COLLECTION_BONUS') or {}).items()}
    EV = c['SHARD_EVOLVE']; AR = c['ARENAS']; TR = c['TROPHY_ROAD']; BOSSES = c['BOSSES']
    ATT = c['ATTENDANCE_REWARDS']; LV = c['LEVEL']; SK = c['SKILLS']; SKN = c['SKILL_SHARD_NEED']

    st = dict(gold=c['REWARD']['start'], goldEarned=c['REWARD']['start'], exp=0, totalExp=0, level=1,
              gradeShards={k: 0 for k in ('n','a','r','e','l','h')}, pity={}, keys=0, trophy=0, unlocked=0, streak=0, day=0)
    shards = {s['id']: 0 for s in SK}
    skill_lv = {s['id']: 0 for s in SK}
    boss_cleared = set(); boss_retry = None; tro_claimed = set()
    slots = []; inbox = []; unlocking = None
    log = {}
    stat_first = {}; day7 = {}
    evolve_tries = {}; evolve_ok = {}
    keys_by = {}
    pack_gold = [0]   # 오늘의 상점 스킬 조각팩에 지출한 골드
    _PACKS = c.get('SHOP_SHARD_PACKS') or [[2, 3500], [4, 6000]]
    def pack_price(need):
        # 2장/4장 팩 조합 중 need 장 이상을 최소 골드로 (v1.29.06 일일 상점 조각팩 3,500 / 6,000 G)
        INF = 10 ** 9
        best = [INF] * (need + 5)
        best[0] = 0
        for i in range(need + 1):
            if best[i] >= INF: continue
            for n, pr in _PACKS:
                j = min(need + 4, i + n)
                if best[i] + pr < best[j]: best[j] = best[i] + pr
        return min(best[need:])


    # ---------- 상자 (v1.29.07 실코드 미러: rollChestSkin — 등급 내 전체 파츠 균등 추첨 · 중복 = 그 등급 파편 +1 + DUP_GOLD) ----------
    def grade_of_piece(pid):
        sid = pid.split(':')[0]
        for g, ids in by_grade.items():
            if sid in ids: return g
        return 'n'
    grade_pieces = {}
    for p in all_pieces: grade_pieces.setdefault(grade_of_piece(p), []).append(p)
    grade_num_to_key = {1: 'n', 2: 'a', 3: 'r', 4: 'e', 5: 'l', 6: 'h'}

    def draw_piece(grade):
        pool = grade_pieces.get(grade, [])
        pc = pool[r.randrange(len(pool))]
        if pc in pieces:
            st['gradeShards'][grade] += (DSH.get(grade, 1) if isinstance(DSH, dict) else 1)
            st['gold'] += DG[grade]; st['goldEarned'] += DG[grade]
            return 'dup'
        pieces.add(pc)
        return 'new'

    def open_chest(ct):
        d = CT[ct]
        if d.get('premium'):
            grades = d.get('grades') or {}
            owned_skins = set(sid for sid in skins_of_grade_all if all((sid + ':' + p) in pieces for p in c['SKIN_PART_ORDER']))
            un = {g: [s for s in skins_of_grade.get(g, []) if s not in owned_skins] for g in grades}
            avail = [g for g in grades if un[g]]
            tot = sum(grades[g] for g in avail)
            if avail and tot > 0:
                roll = r.random() * tot; pick = avail[-1]
                for g in grades:
                    if g not in un or not un[g]: continue
                    if roll < grades[g]: pick = g; break
                    roll -= grades[g]
                sid = un[pick][r.randrange(len(un[pick]))]
                for p in c['SKIN_PART_ORDER']: pieces.add(sid + ':' + p)
            else:
                ex = d.get('exhausted') or {}
                st['gold'] += ex.get('gold', 0); st['goldEarned'] += ex.get('gold', 0)
                sk_pool = [s['id'] for s in SK if st['level'] >= s['unlockLevel'] or skill_lv[s['id']] >= 1] or [SK[0]['id']]
                shards[sk_pool[r.randrange(len(sk_pool))]] += ex.get('shard', 0)
            return
        coin = r.randint(d['coin'][0], d['coin'][1])
        if r.random() >= d['skinChance']:
            bonus = round(coin * (c['CHEST_NOSKIN_BONUS']['coinMul'] - 1))
            st['gold'] += coin + bonus; st['goldEarned'] += coin + bonus
            return
        row = PCT[str(d['grade'])]; tot = sum(row.values()); roll = r.random() * tot; sg = None
        for g, wt in row.items():
            if roll < wt: sg = g; break
            roll -= wt
        gk = grade_num_to_key[int(sg or 1)]
        draw_piece(gk)
        st['gold'] += coin; st['goldEarned'] += coin

    skins_of_grade_all = [s['id'] for s in skins]

    def unlock_of(ct): return CT[ct]['unlockSec']

    def advance(t):
        nonlocal unlocking
        for _ in range(600):
            if unlocking is not None and unlocking['end'] <= t:
                open_chest(unlocking['type'])
                if unlocking in slots: slots.remove(unlocking)
                unlocking = None
            while inbox and len(slots) < 4:
                slots.append({'type': inbox.pop(0), 'state': 'locked', 'end': 0})
            if unlocking is None:
                lk = [x for x in slots if x['state'] == 'locked']
                if lk:
                    x = lk[0]; x['state'] = 'unlocking'; x['end'] = t + unlock_of(x['type']); unlocking = x
                    continue
            if unlocking is not None and unlocking['end'] <= t: continue
            break

    def add_chest(ct, t, direct=False, safe=False):
        nonlocal unlocking
        if direct:
            open_chest(ct); return
        if len(slots) >= 4:
            if safe: inbox.append(ct)
            return
        slots.append({'type': ct, 'state': 'locked', 'end': 0})
        if unlocking is None:
            unlocking = slots[0]; unlocking['state'] = 'unlocking'; unlocking['end'] = t + unlock_of(ct)

    # ---------- 레벨/EXP ----------
    def gain_exp(n):
        nonlocal boss_retry
        st['exp'] += n; st['totalExp'] += n
        while st['level'] < LV['MAX'] and st['exp'] >= LV['expFor'][st['level']]:
            st['exp'] -= LV['expFor'][st['level']]; st['level'] += 1
            L = st['level']
            st['gold'] += LV['coinsFor'][L]; st['goldEarned'] += LV['coinsFor'][L]
            sk_pool = [s['id'] for s in SK if L >= s['unlockLevel'] or skill_lv[s['id']] >= 1] or [SK[0]['id']]
            nsh = LV['shardsFor'][L]
            for k in range(nsh):
                shards[sk_pool[(L + st['totalExp'] + k) % len(sk_pool)]] += 1
            kk = LV['keysFor'][L]
            if kk: st['keys'] += kk; keys_by['level'] = keys_by.get('level', 0) + kk
            ct = LV['chestFor'][L]
            if ct: add_chest(ct, (st['day'] - 1) * 86400, safe=True)
            for lv in (5, 10, 16, 20, 30, 44, 50):
                if L >= lv and ('lv%d' % lv) not in log: log['lv%d' % lv] = st['day']

    def claim_trophy_road(t):
        for row in TR:
            rid = row['id']
            if rid in tro_claimed: continue
            if st['trophy'] < row['trophy']: break
            tro_claimed.add(rid)
            if row.get('keys'): st['keys'] += row['keys']; keys_by['trophyroad'] = keys_by.get('trophyroad', 0) + row['keys']
            if row.get('gold'): st['gold'] += row['gold']; st['goldEarned'] += row['gold']
            if row.get('chest'): add_chest(row['chest'], t, direct=True)

    def arena_idx(t):
        i = 0
        for k, a in enumerate(AR): 
            if t >= a['min']: i = k
        return i

    def boss_pending():
        if st['unlocked'] >= 4: return (4 not in boss_cleared) and st['trophy'] >= 1800
        if st['unlocked'] in boss_cleared: return False
        cap = AR[st['unlocked'] + 1]['min']
        return st['trophy'] >= cap or boss_retry == st['unlocked']

    def do_boss(t):
        nonlocal boss_retry, unlocking
        slot = 4 if st['unlocked'] >= 4 else st['unlocked']
        b = BOSSES[slot]; rw = b.get('reward') or {}
        wb = w + (0.15 if slot == 0 else (0.08 if slot == 1 else 0.0))
        if r.random() < wb:
            boss_cleared.add(slot); boss_retry = None
            if rw.get('keys'): st['keys'] += rw['keys']; keys_by['boss'] = keys_by.get('boss', 0) + rw['keys']
            if rw.get('premium'): add_chest(rw['premium'], t, safe=True)
            if rw.get('chest'): add_chest(rw['chest'], t, safe=True)
            st['gold'] += c['LEAGUE_PROMO']['gold']; st['goldEarned'] += c['LEAGUE_PROMO']['gold']
            if slot < 4: st['unlocked'] = slot + 1; st['trophy'] += c['LEAGUE_PROMO']['trophy']
            else: st['trophy'] += 24
            st['streak'] += 1
            if st['streak'] % c['STREAK_KEY_EVERY'] == 0:
                st['keys'] += c['STREAK_KEY_REWARD']; keys_by['streak'] = keys_by.get('streak', 0) + c['STREAK_KEY_REWARD']
        else:
            boss_retry = slot
            floor = AR[st['unlocked']]['min']
            if slot == 4: floor = max(floor, 1800)
            st['trophy'] = max(floor, st['trophy'] - c['BOSS_LOSS_DROP']); st['streak'] = 0
        gain_exp(me[arena_idx(st['trophy'])]); claim_trophy_road(t)

    def do_match(t):
        ai = arena_idx(st['trophy']); a = AR[ai]
        win = r.random() < w
        if win:
            st['streak'] += 1
            if st['streak'] % c['STREAK_KEY_EVERY'] == 0:
                st['keys'] += c['STREAK_KEY_REWARD']; keys_by['streak'] = keys_by.get('streak', 0) + c['STREAK_KEY_REWARD']
        else:
            st['streak'] = 0
        st['gold'] += mg[ai]; st['goldEarned'] += mg[ai]
        # v1.29.03 — 도감 4/4 보유효과 골드 보너스: 완성 세트의 등급별 gold% × matchCoins (settleMatch collectionGoldPct 실코드)
        _cg = 0.0
        for _sid in skins_of_grade_all:
            if all((_sid + ':' + _pp) in pieces for _pp in c['SKIN_PART_ORDER']):
                _cg += CB_GOLD.get(grade_of_piece(_sid + ':' + c['SKIN_PART_ORDER'][0]), 0)
        if _cg > 0:
            _cb = int(round(round(mg[ai] * 0) + 0)) if False else int(round(mg[ai] * _cg))
            st['gold'] += _cb; st['goldEarned'] += _cb
        if win:
            sb = max(0, st['streak'] - 1) * 15 + (25 if st['streak'] >= 3 else 0)   # settleMatch streakBonus 실코드
            st['gold'] += sb; st['goldEarned'] += sb
        gain_exp(me[ai])
        if win:
            cap = AR[st['unlocked'] + 1]['min'] if st['unlocked'] < 4 else None
            gain = c['TROPHY_GAIN'][ARENA_MUL_KEYS[ai]] + 2 + (1 if st['streak'] >= 3 else 0)
            if cap is not None:
                if st['trophy'] < cap: st['trophy'] = min(cap, st['trophy'] + gain)
            else:
                st['trophy'] = min(c['TROPHY_MAX'], st['trophy'] + gain)
            # 승리 상자 100% (grantChest — 4칸 꽉 차면 유실)
            mp = a['chests']; tot = sum(mp.values()); roll = r.random() * tot; ct = None
            for k, v in mp.items():
                if roll < v: ct = k; break
                roll -= v
            add_chest(ct or list(mp)[-1], t)
            # 프리미엄 박스 잭팟 드롭 (리그별 %)
            pd = c['PREMIUM_DROP'][ai]
            if pd['totalPct'] > 0 and r.random() * 100 < pd['totalPct']:
                rr = r.random() * pd['totalPct']; pick = None
                for row in pd['rows']:
                    if rr < row['pct']: pick = row['id']; break
                    rr -= row['pct']
                add_chest(pick or pd['rows'][-1]['id'], t, safe=True)
        else:
            st['trophy'] = max(a['min'], st['trophy'] - c['TROPHY_LOSS'][ARENA_MUL_KEYS[ai]])
        claim_trophy_road(t)

    def try_craft():
        """v1.29.07 — v1.29.04 등급별 파편 합성 미러: 높은 단계부터, 그 등급 파편이 레시피만큼 있고 윗등급 미보유 파츠가 있을 때 시도.
        실패 = 그 등급 파편만 소모 + craftPity[tier] += 1 (다음 성공률 +step% · 100% 천장) / 성공 = 천장 0 리셋 + 윗등급 미보유 파츠 1개."""
        if n_evolve_policy <= 0: return
        for tier in reversed(EV):
            key = tier['key']; src = tier['from']; to = tier['to']; cost = tier['cost']
            while st['gradeShards'].get(src, 0) >= cost and any(p not in pieces for p in grade_pieces.get(to, [])):
                st['gradeShards'][src] -= cost
                pity = st['pity'].get(key, 0)
                chance = min(100, tier['base'] + tier['step'] * pity)
                success = True if chance >= 100 else (r.random() * 100 < chance)
                evolve_tries[key] = evolve_tries.get(key, 0) + 1
                if not success:
                    st['pity'][key] = pity + 1; continue
                st['pity'][key] = 0
                evolve_ok[key] = evolve_ok.get(key, 0) + 1
                fresh = [p for p in grade_pieces.get(to, []) if p not in pieces]
                pieces.add(fresh[r.randrange(len(fresh))])
            if st['gradeShards'].get(src, 0) < cost: continue

    skills_ready_day = None
    for d in range(1, days + 1):
        st['day'] = d; base = (d - 1) * 86400
        # 출석(월간 리셋: 30일 사이클 근사 — 달마다 1일차부터)
        ad = ((d - 1) % c['ATTENDANCE_DAYS']) + 1
        aw = next(x for x in ATT if x['day'] == ad)
        if aw['keys']: st['keys'] += aw['keys']; keys_by['att'] = keys_by.get('att', 0) + aw['keys']
        if aw['gold']: st['gold'] += aw['gold']; st['goldEarned'] += aw['gold']
        if aw['chest']: add_chest(aw['chest'], base, safe=True)
        if d == 1:
            st['keys'] += c['TUTORIAL_REWARD']['keys']; st['gold'] += c['TUTORIAL_REWARD']['coins']; st['goldEarned'] += c['TUTORIAL_REWARD']['coins']
            trg = c['TUTORIAL_REWARD'].get('gradeShards') or {}
            for _gk, _gn in trg.items(): st['gradeShards'][_gk] = st['gradeShards'].get(_gk, 0) + int(_gn or 0)
            add_chest('wood', base, safe=True)
        # 일일 미션(4종 전부 달성 가정) + 전술 도전 3/3 열쇠 + 훈련장 발사기 일일 상한
        mis = sum(m['coin'] for m in c['MISSIONS'])
        st['gold'] += mis; st['goldEarned'] += mis
        st['keys'] += 1; keys_by['tactic'] = keys_by.get('tactic', 0) + 1
        st['gold'] += c['FEEDER']['dailyGoldCap']; st['goldEarned'] += c['FEEDER']['dailyGoldCap']
        gain_exp(c['FEEDER']['dailyExpCap'])
        if d <= 10:   # 일회성: 업적 675G·도장 400G 근사(초반 10일 분산)
            pass
        if d == 3: st['gold'] += 400; st['goldEarned'] += 400   # 도장깨기 6인 합
        if d == 5: st['gold'] += 675; st['goldEarned'] += 675   # 업적 7종 합
        advance(base)
        for i in range(M):
            t = base + int((i + 0.5) / M * 86400); advance(t)
            if boss_pending(): do_boss(t)
            else: do_match(t)
        advance(base + 86400)
        # 열쇠 소비: 오늘의 상점 상위 파츠(에픽 15 / 전설 35, 50:50) → 레전드(40) → 마스터(10)
        topg = 'e' if r.random() < 0.5 else 'l'
        if any(p not in pieces for p in grade_pieces.get(topg, [])) and st['keys'] >= c['SHOP_KEY_PRICE'][topg]:
            st['keys'] -= c['SHOP_KEY_PRICE'][topg]
            fresh = [p for p in grade_pieces.get(topg, []) if p not in pieces]; pieces.add(fresh[r.randrange(len(fresh))])
        for _ in range(30):
            miss_lh = any(p not in pieces for g in ('l', 'h') for p in grade_pieces.get(g, []))
            miss_re = any(p not in pieces for g in ('r', 'e') for p in grade_pieces.get(g, []))
            if miss_lh and st['keys'] >= c['SHOP_CHEST_KEYS']['legend']:
                st['keys'] -= c['SHOP_CHEST_KEYS']['legend']; open_chest('legend'); continue
            if not miss_lh and miss_re and st['keys'] >= c['SHOP_CHEST_KEYS']['master']:
                st['keys'] -= c['SHOP_CHEST_KEYS']['master']; open_chest('master'); continue
            break
        if n_shop:   # 일반 파츠 500G 구매(골드를 아껴 스탯에 쓸 때는 끔)
            freshn = [p for p in grade_pieces['n'] if p not in pieces]
            if freshn and st['gold'] >= c['SHOP_PART_PRICE']:
                st['gold'] -= c['SHOP_PART_PRICE']; pieces.add(freshn[r.randrange(len(freshn))])
        try_craft()
        # 스킬 강화 — 레벨업 조각으로 부족한 만큼은 '오늘의 상점' 조각팩(최저 1,500G/장)으로 보충(골드 소모)
        for s in SK:
            sid = s['id']; lv = skill_lv[sid]
            while lv < c['SKILL_MAX'] and (st['level'] >= s['unlockLevel'] or lv >= 1):
                need = SKN[min(lv, len(SKN) - 1)]; coin = c['SKILL_COIN_COST'][min(lv, len(c['SKILL_COIN_COST']) - 1)]
                if shards[sid] < need:
                    miss = need - shards[sid]
                    price = pack_price(miss)
                    if st['goldEarned'] - pack_gold[0] - stat_total >= price and st['level'] >= 16:   # 스탯 몫을 빼고 남는 골드로만 보충
                        st['gold'] -= price; pack_gold[0] += price; shards[sid] += max(2, ((miss + 3) // 4) * 4)
                    else: break
                if shards[sid] >= need and st['gold'] >= coin:
                    shards[sid] -= need; st['gold'] -= coin; lv += 1; skill_lv[sid] = lv
                else: break
        # 기록
        gold_eff = st['goldEarned'] - pack_gold[0]   # 조각팩에 쓴 골드 제외 = 스탯·전술 등에 쓸 수 있었던 골드
        for key, th in [('t1800', 1800), ('t3000', 3000), ('t5000', 5000)]:
            if st['trophy'] >= th and key not in log: log[key] = d
        if stat_total and gold_eff >= stat_total and 'gold_stats' not in log: log['gold_stats'] = d
        if core_total and gold_eff >= core_total and 'gold_core' not in log: log['gold_core'] = d
        if st['level'] >= 100 and 'lv100' not in log: log['lv100'] = d
        if skills_ready_day is None and all(skill_lv[s['id']] >= c['SKILL_MAX'] for s in SK):
            skills_ready_day = d; log['skills'] = d
        if len(pieces) >= len(all_pieces) and 'all172' not in log: log['all172'] = d
        for g in ['n', 'a', 'r', 'e', 'l', 'h']:
            k = 'g_' + g
            if k not in log and all(p in pieces for p in grade_pieces[g]): log[k] = d
        if d in (1, 2, 3, 7):
            day7['d%d' % d] = dict(level=st['level'], goldEarned=st['goldEarned'], gold=st['gold'], pieces=len(pieces),
                skinShards=sum(st['gradeShards'].values()), gradeShards=dict(st['gradeShards']), skills=[skill_lv[s['id']] for s in SK], exp=st['exp'],
                statSteps=int(st['goldEarned'] // c['statCost'][0]), keys=st['keys'], chests=len(pieces))
        if 'first_evolve' not in log and evolve_ok:
            log['first_evolve'] = d
        if all(k in log for k in ('lv100', 'gold_stats', 'gold_core', 'skills', 'all172')) and d >= 7: break
    log['final_day'] = st['day']; log['owned'] = len(pieces); log['keys_left'] = st['keys']
    log['keys_by'] = keys_by; log['evolve_tries'] = evolve_tries; log['evolve_ok'] = evolve_ok
    log['day7'] = day7; log['gold_earned_final'] = st['goldEarned']; log['skin_shards_end'] = sum(st['gradeShards'].values()); log['gradeShards_end'] = dict(st['gradeShards'])
    log['shards_skill'] = dict(shards); log['skill_lv'] = dict(skill_lv)
    return log


KEYS = ['lv16', 'lv30', 'lv44', 'lv100', 'gold_stats', 'gold_core', 'skills', 'g_n', 'g_a', 'g_r', 'g_e', 'g_l', 'g_h', 'all172', 'first_evolve']


def run(c, trials=14, M=10, w=0.5, days=1100, verbose=True):
    mg, me = match_mc(c)
    stat_total = sum(c['statCost'][:15]) * len(c['STAT_INFO'])
    tac_total = sum(sum(x) for x in c['tacticCosts'])
    evo_total = sum(c['EVOLVE'])
    skill_coin_total = sum(c['SKILL_COIN_COST']) * len(c['SKILLS'])
    core_total = stat_total + tac_total + evo_total + skill_coin_total
    out = {k: [] for k in KEYS}
    day7 = {d: [] for d in ('d1', 'd2', 'd3', 'd7')}
    extra = {k: [] for k in ('keys_left', 'shards_skill', 'skill_lv', 'evolve_ok', 'gold_earned_final')}
    for i in range(trials):
        lg = simulate_day_loop(c, mg, me, M=M, w=w, seed=1000 + i, days=days, stat_total=stat_total, core_total=core_total)
        for k in KEYS: out[k].append(lg.get(k, days + 1))
        for d in day7: day7[d].append(lg['day7'].get(d))
        for k in extra: extra[k].append(lg.get(k))
    if verbose:
        print('판당 골드(MC):', mg, '| 판당 EXP(MC):', me)
        print('스탯 총액:', stat_total, '| 전술:', tac_total, '| 진화:', evo_total, '| 스킬코인:', skill_coin_total, '| core 합:', core_total)
        print('=== 일수(중앙값 / 사분위) ===')
        for k in KEYS:
            v = sorted(out[k]); med = statistics.median(v)
            print('  %-12s med %4.0f  (p25 %4.0f ~ p75 %4.0f)' % (k, med, v[max(0, len(v)//4)], v[min(len(v)-1, 3*len(v)//4)]))
        for d in day7:
            vs = [x for x in day7[d] if x]
            if vs:
                print('  day %s: level %s goldEarned %s gold %s pieces %s shards %s skills %s' % (d,
                    statistics.median(x['level'] for x in vs), statistics.median(x['goldEarned'] for x in vs),
                    statistics.median(x['gold'] for x in vs), statistics.median(x['pieces'] for x in vs),
                    statistics.median(x['skinShards'] for x in vs), statistics.median(x['skills'][0] for x in vs)))
        ev_ok = [x for x in extra['evolve_ok'] if x]
        if ev_ok: print('  진화 성공(중앙):', {k: statistics.median(x.get(k, 0) for x in ev_ok) for k in ('n2a', 'a2r', 'r2e', 'e2l', 'l2h')})
    res = {k: statistics.median(v) for k, v in out.items()}
    res['_detail'] = {k: out[k] for k in KEYS}
    res['_meta'] = dict(matchGold=mg, matchExp=me, stat_total=stat_total, tac_total=tac_total, evo_total=evo_total,
                        skill_coin_total=skill_coin_total, core_total=core_total)
    res['_day7'] = {d: day7[d][0] for d in day7}
    return res


def baseline_v12897(c):
    """v1.28.97 때의 상수로 되돌려 '전 → 후' 비교표를 같은 시뮬레이터로 측정한다."""
    c = json.loads(json.dumps(c))
    c['LEVEL']['expFor'] = [round(90 + 58 * (max(1, lv) ** 1.38)) for lv in range(1, 101)]
    c['statCost'] = [round(250 + 120 * n * n * (1 + 0.4 * n)) for n in range(16)]
    base_arena = [
        {'wood': 70, 'rare': 30},
        {'wood': 55, 'rare': 33, 'epic': 12},
        {'wood': 42, 'rare': 34, 'epic': 20, 'master': 4},
        {'wood': 22, 'rare': 32, 'epic': 28, 'master': 14, 'pro': 3, 'legend': 1},
        {'wood': 12, 'rare': 26, 'epic': 30, 'master': 20, 'pro': 9, 'legend': 3},
    ]
    for i, w in enumerate(base_arena): c['ARENAS'][i]['chests'] = w
    c['CHEST_TYPES']['challenger']['grades'] = {'n': 60, 'a': 30, 'r': 10}
    c['CHEST_TYPES']['challenger']['exhausted'] = {'shard': 20, 'gold': 800}
    c['CHEST_TYPES']['probox']['exhausted'] = {'shard': 40, 'gold': 2000}
    c['CHEST_TYPES']['grandmaster']['exhausted'] = {'shard': 80, 'gold': 5000}
    c['SKILL_SHARD_NEED'] = [2, 5, 12, 26, 55]
    for t in c['SHARD_EVOLVE']:
        if t['key'] == 'n2a': t['cost'] = 12; t['base'] = 50
    c['TUTORIAL_REWARD'] = dict(c['TUTORIAL_REWARD']); c['TUTORIAL_REWARD']['skinShards'] = 0
    return c


if __name__ == '__main__':
    c = load_consts()
    trials = 14
    js = None
    mode = 'after'
    for i, a in enumerate(sys.argv):
        if a == '--trials': trials = int(sys.argv[i + 1])
        if a == '--json': js = sys.argv[i + 1]
        if a == '--baseline': mode = 'baseline'
    if mode == 'baseline':
        print('===== v1.28.97 상수 기준선 =====')
        res = run(baseline_v12897(c), trials=trials)
    else:
        print('===== v1.29.07 현재 상수 =====')
        res = run(c, trials=trials)
    if js:
        json.dump(res, open(js, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
        print('saved', js)
