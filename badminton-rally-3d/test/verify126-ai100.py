"""SMASH RALLY 3D v1.26 — AI 난이도별 실제 플레이 검증 (기본 100판/난이도)

  python3 test/verify126-ai100.py --diff rookie --count 100 [--mode 11] [--live]

인페이지 자동 플레이 봇이 실제 게임 루프(stepGame)로 한 판을 끝까지 돌립니다.
기록: 승패·세트/점수·타구·서브·폴트·더블히트·코인·EXP·오류·프레임
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9091
OUT = '/workspace/work/badminton-rally-3d/badminton-rally-3d/runs126-ai.jsonl'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

ap = argparse.ArgumentParser()
ap.add_argument('--diff', default='rookie')
ap.add_argument('--count', type=int, default=100)
ap.add_argument('--mode', type=int, default=11)
ap.add_argument('--live', action='store_true')
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--out', default=OUT)
args = ap.parse_args()

EXT = ('supabase.co', 'google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
errors = []

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
else:
    BASE = 'http://127.0.0.1:%d/' % PORT
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

PLAY = r"""
(o) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  if (!window.__BOT) window.__BOT = { swings: 0, serves: 0, matches: 0 };
  const B = window.__BOT;
  const t0 = performance.now();
  S.start({ diff: o.diff, mode: o.mode, view: '3p' });
  let guard = 0, sw = 0, sv = 0, dh0 = 0, sf0 = 0;
  const startCoins = S.save.coins, startExp = S.save.profile.exp, startLv = S.save.profile.level;
  const r0 = (G.match && G.match.rules) || {};
  dh0 = r0.doubleHits || 0; sf0 = r0.serveFaults || 0;
  let maxRally = 0;
  while (G.phase !== 'over' && guard < 120000) {
    guard++;
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
      if ((guard % 24) === 0) { S.serve((B.matches + guard) % 3 === 0 ? 'long' : 'short'); sv++; }
    }
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      const sh = G.sh;
      const gd = S.guide();
      // 착지 예상점 뒤에 서서 공을 몸 앞에서 맞습니다 (풋워크 흉내)
      if (gd && gd.on && gd.in !== false) {
        const tx = clamp(gd.x + 0.05, -2.9, 2.9);
        const tz = clamp(gd.z - 0.55, -6.2, -1.15);
        S.pos(tx, tz);
      }
      const rr = S.reach();
      const pre = rr && (rr.ok || (rr.hd <= rr.reach + 1.1 && rr.dy < 1.0 && sh.z < 0.0));
      if (pre && !S.body().swingState && sh.y > 0.26 ) {
        const hi = sh.y;
        const type = hi > 2.15 ? 'clear' : (hi > 2.0 ? 'smash' : (hi > 1.3 ? 'drive' : 'lift'));
        S.swing({ type, power: hi > 2.0 ? 0.8 : 0.62, aim: (B.matches + sw) % 4 === 0 ? 0.35 : 0 });
        sw++;
      }
    }
    maxRally = Math.max(maxRally, G.rallyShots || 0);
    S.tick(1 / 60);
    if (G.pause) S.G.pause = false;
  }
  const m = G.match;
  const r = m.rules || {};
  const out = {
    diff: o.diff, mode: o.mode, guard,
    frames: G.frames, ms: +(performance.now() - t0).toFixed(0),
    ended: m.ended, winner: m.winner, sets: [m.sets.me, m.sets.ai],
    setScores: (m.setHistory || []).map(s => [s.me, s.ai]),
    points: [m.points.me, m.points.ai],
    swings: sw, serves: sv, maxRally,
    doubleHits: (r.doubleHits || 0) - dh0, serveFaults: (r.serveFaults || 0) - sf0,
    serveBoxFaults: r.boxFaults || {}, served: r.served || 0,
    coins: S.save.coins - startCoins,
    exp: (S.save.profile.level - startLv) > 0 ? -1 : S.save.profile.exp - startExp,
    levelUps: S.save.profile.level - startLv,
    log: (G.log || []).slice(-400).map(l => [l.who, l.reason, l.rally]),
    errors: (S.errors ? S.errors() : []).slice(0, 5),
  };
  B.matches++; B.swings += sw; B.serves += sv;
  return out;
}
"""

results = []
t_all = time.time()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    page.on('console', lambda m: errors.append('console.error: ' + m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    page.goto(BASE + '?test=1&nc=126', wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    page.wait_for_timeout(700)
    # 1:1 오프라인 검증용으로 저장을 초기화해 급수/레벨 영향 제거
    page.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
    def fresh_page():
        ctx.close()
        c = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        c.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = c.new_page()
        pg.on('console', lambda m: errors.append('console.error: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.goto(BASE + '?test=1&nc=126', wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(500)
        pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        return c, pg

    with open(args.out, 'a', encoding='utf-8') as fh:
        for i in range(args.start, args.start + args.count):
            if i > args.start and (i - args.start) % 20 == 0:
                # 20판마다 페이지를 새로 열어 메모리 누적·크래시를 막습니다
                ctx, page = fresh_page()
            r = page.evaluate(PLAY, {'diff': args.diff, 'mode': args.mode})
            r['idx'] = i
            r['at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
            results.append(r)
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
            fh.flush()
            if (i + 1) % 10 == 0:
                wins = sum(1 for x in results if x['winner'] == 'me')
                print('  [%s] %d/%d  wins=%d (%.0f%%) avgRally=%.1f serves=%d faults=%d dh=%d'
                      % (args.diff, i + 1, args.start + args.count, wins, 100.0 * wins / len(results),
                         sum(x['maxRally'] for x in results) / len(results),
                         sum(x['serves'] for x in results), sum(x['serveFaults'] for x in results),
                         sum(x['doubleHits'] for x in results)), flush=True)
    browser.close()

wins = sum(1 for x in results if x['winner'] == 'me')
notended = sum(1 for x in results if not x['ended'])
errs = [e for x in results for e in x['errors']]
print(json.dumps({
    'diff': args.diff, 'mode': args.mode, 'matches': len(results),
    'wins': wins, 'losses': len(results) - wins - notended, 'notEnded': notended,
    'winRate': round(100.0 * wins / max(1, len(results)), 1),
    'avgRally': round(sum(x['maxRally'] for x in results) / max(1, len(results)), 1),
    'avgSwings': round(sum(x['swings'] for x in results) / max(1, len(results)), 1),
    'serveFaults': sum(x['serveFaults'] for x in results),
    'doubleHits': sum(x['doubleHits'] for x in results),
    'avgCoins': round(sum(x['coins'] for x in results) / max(1, len(results)), 1),
    'frames': sum(x['frames'] for x in results),
    'errors': errs[:5], 'consoleErrors': errors[:5],
    'wallSec': round(time.time() - t_all, 1),
}, ensure_ascii=False))
