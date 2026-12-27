# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.43 검증 — 구종별 실전 밸런스 QA 후속: 선수(elite) 실수율 기본값 결함 수정 · 긴 랠리 판단 흔들림 상한 완화.

  python3 test/verify-v12842.py [--live]
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9443
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12842&test=1'
    TAG = 'v12842-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12842' % PORT
    TAG = 'v12842'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:340] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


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

    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12842').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
        asrc = urllib.request.urlopen(BASE.split('?')[0] + 'js/ai.js?v=1.28.43').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12842' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
        asrc = open(os.path.join(ROOT, 'js/ai.js'), encoding='utf-8').read()
    check('A1 index v1.28.43 + ?v=1.28.43', 'v1.28.43' in html and '?v=1.28.43' in html and 'v1.28.41' not in html, {'v': html.count('1.28.43')})
    check('A2 package.json 1.28.43', '"version": "1.28.43"' in pkg, None)

    ok_src = ('const missBase = { rookie: 0.085, mid: 0.052, pro: 0.034, elite: 0.024 }[diff.key] || 0.05;' in asrc
              and 'if (rl > 12) miss *= 1 + Math.min(2.4, (rl - 12) * 0.05);' in asrc)
    check('B1 ai.js 코드 경로: elite missBase 0.024 명시(이전 기본값 0.05) · 긴 랠리 배율 ×(1+min(2.4,(rl−12)×0.05)) (이전 최대 ×7.5)', ok_src,
          {'eliteBase': 'elite: 0.024' in asrc, 'cap': 'Math.min(2.4, (rl - 12) * 0.05)' in asrc})

    # 행동 실측: onIncoming 을 반복 호출해 willMiss 확률을 난이도·랠리 타수별로 측정(스태미나·위치 고정)
    mm = pg.evaluate("""async () => { const S = window.__SR; const C = await import('./js/config.js?v=1.28.43');
      S.start({ diff: 'elite', view: '3p' }); S.step(0.2);
      const opp = S.opp();
      const trial = (diffKey, rally, N) => {
        const d = C.DIFF[diffKey]; let miss = 0;
        for (let i = 0; i < N; i++) {
          opp.stamina = opp.maxStamina; opp.x = 0.3; opp.z = 3.0;
          opp.onIncoming({ x: 0.3, z: 3.0 }, 1.2, d, { quality: 'good', kind: 'clear', corner: true, rally });
          if (opp.willMiss) miss++;
        }
        return +(miss / N).toFixed(4);
      };
      return { elite5: trial('elite', 5, 12000), elite40: trial('elite', 40, 12000),
               pro5: trial('pro', 5, 12000), pro40: trial('pro', 40, 12000),
               mid5: trial('mid', 5, 12000), rookie5: trial('rookie', 5, 12000) }; }""")
    check('C1 선수(elite) 실수율이 고수(pro)보다 낮음 — 이전에는 elite 가 기본값 0.05 로 pro(0.034)보다 자주 놓침. 실측 elite5 < pro5 < mid5 < rookie5 (단조)',
          mm['elite5'] < mm['pro5'] < mm['mid5'] < mm['rookie5'], mm)
    check('C2 긴 랠리(40타) 판단 흔들림 배율 상한: elite40/elite5·pro40/pro5 모두 1.5~3.6 (예전 모델이면 ×6~7.5)',
          all(1.5 <= (mm[k + '40'] / mm[k + '5']) <= 3.6 for k in ('elite', 'pro')),
          {'eliteRatio': round(mm['elite40'] / mm['elite5'], 2), 'proRatio': round(mm['pro40'] / mm['pro5'], 2)})

    check('D1 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.43', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails, 'miss': mm}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
