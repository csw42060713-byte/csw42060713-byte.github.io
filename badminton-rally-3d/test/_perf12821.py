"""v1.28.23 Round C — 렉·끊김 프로파일링.

  python3 test/_perf12821.py [tag]

- tick(1/60) CPU 시간 분포(ms): p50/p95/p99/max · 16.7/33.3ms 초과 프레임 수 (일반 · CDP CPU 4x 스로틀)
- 프레임당 힙 할당(CDP HeapProfiler 샘플링): 상위 할당 지점
- renderer.info: 드로우콜·삼각형
"""
import json
import statistics
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9374
OUT = '/workspace/downloads'

SETUP = r"""() => {
  const S = window.__SR;
  S.start({ diff: 'mid', view: '3p' });
  S.step(1.2);
  return S.state().phase;
}"""

# 자동으로 공을 주고받는 상태(발사기 훈련) 대신: 랠리로 두고 셔틀을 반복 발사해 게임 로직을 계속 돌림
TICKBENCH = r"""(N) => {
  const S = window.__SR, G = S.G, P = S.P;
  const out = [];
  for (let i = 0; i < N; i++) {
    // 1초마다 셔틀이 내 코트로 날아오게 해 AI·가이드·판정 등 랠리 경로를 태움
    if (G.sh.landed || G.sh.serveHold || (i % 90) === 0) {
      S.setupRally({ shots: 3, px: 0, pz: -1.45 });
      G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0;
    }
    if ((i % 90) === 30) { if (S.body && S.body().swing) S.body().swing(i % 180 === 30 ? 'smash' : 'clear', {}); }
    const t0 = performance.now();
    S.tick(1 / 60);
    const t1 = performance.now();
    out.push(t1 - t0);
  }
  return out;
}"""

STATS = r"""(a) => {
  const s = a.slice().sort((x, y) => x - y);
  const q = (p) => +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(3);
  return { n: s.length, p50: q(0.5), p95: q(0.95), p99: q(0.99), max: +s[s.length - 1].toFixed(3), mean: +(s.reduce((x, y) => x + y, 0) / s.length).toFixed(3),
    over16: a.filter((x) => x > 16.7).length, over33: a.filter((x) => x > 33.3).length };
}"""


def top_sites(profile, n=22):
    """CDP SamplingProfile(head 트리) → selfSize 합산(할당 바이트)."""
    agg = {}
    tot = 0
    stack = [profile.get('head')] if profile.get('head') else []
    for nd in profile.get('nodes', []) or []:
        stack.append(nd)
    while stack:
        nd = stack.pop()
        if not nd:
            continue
        for ch in nd.get('children', []) or []:
            stack.append(ch)
        cf = nd.get('callFrame', {})
        url = (cf.get('url') or '').split('/')[-1].split('?')[0]
        key = '%s @ %s:%d' % (cf.get('functionName') or '(anon)', url, cf.get('lineNumber', -1) + 1)
        sz = nd.get('selfSize', 0)
        agg[key] = agg.get(key, 0) + sz
        tot += sz
    rows = sorted(agg.items(), key=lambda kv: -kv[1])[:n]
    return [(k, round(v / 1024.0, 1), round(100.0 * v / max(1, tot), 1)) for k, v in rows], tot


def run(tag):
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=perf%s' % (PORT, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        pg.evaluate(SETUP)
        cdp = ctx.new_cdp_session(pg)
        res = {}
        for rate in (1, 4):
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate})
            pg.evaluate(TICKBENCH, 60)  # 웜업
            ts = pg.evaluate(TICKBENCH, 420)
            res['tick_cpu_%dx' % rate] = pg.evaluate(STATS, ts)
            # 렌더 포함(1회 프레임 총 JS+GL 호출 시간)
            rt = pg.evaluate("""(N) => { const S = window.__SR, out = []; for (let i = 0; i < N; i++) {
                if (S.G.sh.landed || (i % 90) === 0) { S.setupRally({ shots: 3, px: 0, pz: -1.45 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.P.x = 0; S.P.z = -1.45; }
                const t0 = performance.now(); S.tick(1 / 60); const t1 = performance.now(); S.render(); const t2 = performance.now();
                out.push([t1 - t0, t2 - t1]); } return out; }""", 120)
            res['tick_render_%dx' % rate] = pg.evaluate(STATS, [x[0] for x in rt])
            res['render_%dx' % rate] = pg.evaluate(STATS, [x[1] for x in rt])
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        # 힙 샘플링 (할당 지점)
        cdp.send('HeapProfiler.enable')
        cdp.send('HeapProfiler.startSampling', {'samplingInterval': 2048, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
        pg.evaluate(TICKBENCH, 240)
        prof = cdp.send('HeapProfiler.stopSampling')
        prof_obj = (prof.get('profile') if isinstance(prof, dict) else None)
        po = prof.get('profile', prof) if isinstance(prof, dict) else {}
        res['alloc_top'], tot_b = top_sites(po)
        res['alloc_kb_total'] = round(tot_b / 1024.0, 1)
        res['alloc_kb_per_frame'] = round(tot_b / 1024.0 / 240.0, 2)
        res['alloc_dur_ms'] = round(sum(po.get('timeDeltas', [])) / 1000.0, 1)
        res['perf'] = pg.evaluate("() => window.__SR.perf()")
        res['errs'] = errs[:4]
        br.close()
    print(json.dumps(res, ensure_ascii=False, indent=1))
    json.dump(res, open(OUT + '/v12823-perf-%s.json' % tag, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'after')
