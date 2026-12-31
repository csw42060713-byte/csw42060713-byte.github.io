#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.28.96 보스 diff 파라미터 스윕 — 빌드 없이 defs()[slot].diff 를 런타임에 바꿔가며 승률 측정.

  python3 sweep12896.py --exps '[{"opp":"boss3","bot":"pro","ov":{"aiSpeed":4.9},"matches":8}]' --out scratch96/sweep.json

  · bench12896.py 의 PLAY 봇을 그대로 쓰되, 실험마다 o.ov 를 보스 diffObj 에 덮어씁니다.
  · 실험 순서와 무관하게 같은 시드 집합(1000+k)을 씁니다.
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--dist', default='/workspace/work/court-smash-dist')
ap.add_argument('--exps', required=True)
ap.add_argument('--out', default='/workspace/work/scratch96/sweep.json')
ap.add_argument('--port', type=int, default=9631)
args = ap.parse_args()
DIST = args.dist
PORT = args.port
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIST, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v=96sw&onboard=0&test=1' % PORT

src = open('/workspace/work/court-smash-build/bench12896.py', encoding='utf-8').read()
PLAY = src.split('PLAY = r"""')[1].split('"""')[0]
# 보스 diff 덮어쓰기 훅 삽입 (S.boss.start() 직전)
hook_old = "        S.boss.start();\n        for (let i = 0; i < 3; i++) S.tick(1 / 60);"
hook_new = ("        if (o.ov) { const bd = S.boss.defs()[slot].diff; for (const k in o.ov) bd[k] = o.ov[k]; }\n"
            "        S.boss.start();\n        for (let i = 0; i < 3; i++) S.tick(1 / 60);")
assert PLAY.count(hook_old) == 1
PLAY = PLAY.replace(hook_old, hook_new)
# diff 정보 반환
PLAY = PLAY.replace("const oppInfo = { name: oppName, max: opp.maxStamina, style: opp.style && opp.style.key, diff: S.diffInfo && S.diffInfo() ? S.diffInfo().key : null,\n        aiSpeed: S.diffInfo ? S.diffInfo().aiSpeed : null };",
                    "const oppInfo = { name: oppName, max: opp.maxStamina, style: opp.style && opp.style.key };")

try:
    exps = json.loads(args.exps)
except Exception:
    exps = json.loads(open(args.exps, encoding='utf-8').read())

t0 = time.time()
res = []
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.evaluate("() => { try { window.__SR.toMenu(); window.__SR.step(0.1); } catch (e) {} }")
    for ei, ex in enumerate(exps):
        rows = []
        n = ex.get('matches', 8)
        for k in range(n):
            r = pg.evaluate(PLAY, {'opp': ex['opp'], 'bot': ex['bot'], 'matches': 1, 'seed': 1000 + k, 'ov': ex.get('ov')})
            rows.extend(r)
        w = sum(1 for x in rows if x['winner'] == 'me')
        pm = sum(x['me'] for x in rows); pa = sum(x['ai'] for x in rows)
        agg = {'label': ex.get('label', ''), 'opp': ex['opp'], 'bot': ex['bot'], 'ov': ex.get('ov'), 'n': n,
               'wins': w, 'winRate': round(w / max(1, n), 3), 'avgMe': round(pm / max(1, n), 2), 'avgAi': round(pa / max(1, n), 2),
               'scores': ['%d-%d' % (x['me'], x['ai']) for x in rows]}
        a = {}
        for x in rows:
            for kk, vv in (x.get('meReasons') or {}).items():
                a[kk] = a.get(kk, 0) + vv
        b = {}
        for x in rows:
            for kk, vv in (x.get('aiReasons') or {}).items():
                b[kk] = b.get(kk, 0) + vv
        agg['meReasons'] = a; agg['aiReasons'] = b
        res.append(agg)
        print('[%s] %s %s W %d/%d %.0f%% avg %.1f:%.1f  (%s) %s' % (agg['label'], ex['opp'], ex['bot'], w, n, 100.0 * w / max(1, n), agg['avgMe'], agg['avgAi'], agg['scores'], 'AI득점' + json.dumps(a, ensure_ascii=False)), flush=True)
    print('ERRS', len(errs), errs[:3], flush=True)
    br.close()
os.makedirs(os.path.dirname(args.out), exist_ok=True)
json.dump({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'res': res, 'errs': errs[:5], 'sec': round(time.time() - t0, 1)},
          open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', args.out, 'in %.0fs' % (time.time() - t0), flush=True)
server.shutdown()
