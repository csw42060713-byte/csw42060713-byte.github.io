#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_shots_v12918.py 결과 JSON 들을 합쳐 (상대·봇 × 정책) 승률·실점·아웃/네트 표를 만든다."""
import glob
import json
import sys

files = sys.argv[1:]
rows = []
seen = set()
for f in files:
    for p in sorted(glob.glob(f)):
        d = json.load(open(p, encoding='utf-8'))
        for r in d.get('rows', []):
            k = (r['opp'], r['bot'], r['shot'], r['seed'])
            if k in seen:
                continue
            seen.add(k)
            rows.append(r)
    for p in sorted(glob.glob(f + '.jsonl')):
        for ln in open(p, encoding='utf-8'):
            ln = ln.strip()
            if not ln:
                continue
            r = json.loads(ln)
            k = (r['opp'], r['bot'], r['shot'], r['seed'])
            if k in seen:
                continue
            seen.add(k)
            rows.append(r)
    if f.endswith('.json'):
        for p in sorted(glob.glob(f[:-5] + '.jsonl')):
            for ln in open(p, encoding='utf-8'):
                ln = ln.strip()
                if not ln:
                    continue
                r = json.loads(ln)
                k = (r['opp'], r['bot'], r['shot'], r['seed'])
                if k in seen:
                    continue
                seen.add(k)
                rows.append(r)

ERR_MINE = ['OUT', 'NET', '자기 코트', '서브 폴트', '더블히트']
ERR_AI = ['OUT', 'NET', '자기 코트', '서브 폴트']


def split_err(m):
    o = {'OUT': 0, 'NET': 0, '자기 코트': 0, '서브 폴트': 0, '더블히트': 0}
    for k, v in (m or {}).items():
        r = k.split('|')[0]
        if r in o:
            o[r] += v
    return o


groups = {}
for r in rows:
    key = (r['opp'], r['bot'])
    groups.setdefault(key, {}).setdefault(r['shot'], []).append(r)

policies = ['mixed', 'smash', 'drop', 'clear', 'hairpin', 'drive']
order = sorted(groups.keys(), key=lambda k: ['d', 'mid', 'pro', 'elite', 'boss0', 'boss1', 'boss2', 'boss3', 'boss4'].index(k[0]) if k[0] in ['d', 'mid', 'pro', 'elite', 'boss0', 'boss1', 'boss2', 'boss3', 'boss4'] else 99)

print('%-6s %-8s | %-8s %5s %6s %6s %5s | %s' % ('opp', 'bot', 'policy', 'n', 'win%', 'avg', 'dots', '아웃/네트/자기코트/서브폴트(내 실점) · 내 타구수 · AI범실'))
summary = {}
for key in order:
    opp, bot = key
    for pol in policies:
        rs = groups[key].get(pol) or []
        if not rs:
            continue
        n = len(rs)
        w = sum(1 for x in rs if x['winner'] == 'me')
        me = sum(x['me'] for x in rs) / n
        ai = sum(x['ai'] for x in rs) / n
        hits = sum(x['hits'] for x in rs)
        myErr = {'OUT': 0, 'NET': 0, '자기 코트': 0, '서브 폴트': 0, '더블히트': 0}
        aiErr = {'OUT': 0, 'NET': 0, '자기 코트': 0, '서브 폴트': 0}
        shotCnt = {}
        for x in rs:
            e = split_err(x['myErr'])
            for k in myErr:
                myErr[k] += e[k]
            for k, v in (x['aiErr'] or {}).items():
                k0 = k.split('|')[0]
                if k0 in aiErr:
                    aiErr[k0] += v
            for k, v in (x.get('shotCnt') or {}).items():
                shotCnt[k] = shotCnt.get(k, 0) + v
        tot_err = sum(myErr.values())
        s = {
            'opp': opp, 'bot': bot, 'policy': pol, 'n': n, 'wins': w, 'winRate': round(w / n, 3),
            'avgMe': round(me, 2), 'avgAi': round(ai, 2), 'hits': hits, 'shotCnt': shotCnt,
            'myOut': myErr['OUT'], 'myNet': myErr['NET'], 'mySelf': myErr['자기 코트'], 'myServeFault': myErr['서브 폴트'], 'myDouble': myErr['더블히트'],
            'myErrTotal': tot_err, 'myErrPerHit': round(tot_err / max(1, hits), 3),
            'myOutPerHit': round(myErr['OUT'] / max(1, hits), 3), 'myNetPerHit': round(myErr['NET'] / max(1, hits), 3),
            'aiOut': aiErr['OUT'], 'aiNet': aiErr['NET'], 'aiErrTotal': sum(aiErr.values()),
            'seeds': [x['seed'] for x in rs],
        }
        summary['%s:%s:%s' % (opp, bot, pol)] = s
        print('%-6s %-8s | %-8s %5d %5.1f%% %5.1f:%4.1f %5d | OUT %d NET %d self %d sf %d (err/타구 %.3f) · 타구 %d %s · AI범실 %d(OUT %d NET %d)' % (
            opp, bot, pol, n, 100.0 * w / n, me, ai, tot_err, myErr['OUT'], myErr['NET'], myErr['자기 코트'], myErr['서브 폴트'],
            tot_err / max(1, hits), hits, shotCnt, sum(aiErr.values()), aiErr['OUT'], aiErr['NET']))

out = sys.argv[0].replace('.py', '.json')
json.dump(summary, open('/workspace/work/scratch12918/summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('summary ->', '/workspace/work/scratch12918/summary.json')
