"""v1.28.30 — 실제 V8 힙 기준 할당률 실측(CDP Runtime.getHeapUsage 를 tick 배치마다 샘플).

  스택 기반 HeapProfiler 샘플링은 이 Chromium 에서 시간 분포를 섞어 반환해
  '할당 바이트'로 쓸 수 없습니다(순수 Math.sin 루프에도 KB 가 잡힘 — 확인).
  대신 TICKBENCH 랠리·스윙 경로를 CHUNK tick 씩 돌리고 사용 힙을 읽어
  · 힙 하락(작은 GC) 횟수 / 프레임
  · GC 사이 힙 증가량(구간 길이·평균) 을 잽니다.

  python3 test/_gcalloc12830.py [frames] [chunk]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9383
STEP = r"""(k) => {
  const S = window.__SR, G = S.G;
  window.__at = window.__at || 0;
  for (let j = 0; j < k; j++) {
    const i = window.__at++;
    if (G.sh.landed || G.sh.serveHold || (i % 90) === 0) {
      S.setupRally({ shots: 3, px: 0, pz: -1.45 });
      G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0;
    }
    if ((i % 90) === 30) { if (S.body && S.body().swing) S.body().swing(i % 180 === 30 ? 'smash' : 'clear', {}); }
    S.tick(1 / 60);
  }
  return window.__at;
}"""


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 900
    ch = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=gcalloc' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.5); window.__at = 0; }")
        cdp = ctx.new_cdp_session(pg)
        cdp.send('HeapProfiler.enable')
        cdp.send('HeapProfiler.collectGarbage')
        pg.evaluate(STEP, 240)                 # 웜업
        cdp.send('HeapProfiler.collectGarbage')
        pg.evaluate("() => { window.__at = 0; }")
        u = []
        for _ in range(n // ch):
            pg.evaluate(STEP, ch)
            u.append(cdp.send('Runtime.getHeapUsage')['usedSize'])
        drops = []
        for i in range(1, len(u)):
            if u[i] < u[i - 1] - 250 * 1024:
                drops.append(i)
        segs = []
        prev = 0
        for di in drops:
            segs.append(di - prev)
            prev = di
        segs.append(len(u) - prev)
        segFrames = [s * ch for s in segs[:-1]]
        grow = [u[di] - u[prev_i] for di, prev_i in zip(drops, [0] + drops[:-1])]
        print(json.dumps({
            'frames': n, 'chunk': ch,
            'gcs': len(drops), 'framesPerGc': round(n / max(1, len(drops)), 1),
            'segFramesAvg': round(sum(segFrames) / len(segFrames), 1) if segFrames else None,
            'growKBPerGcAvg': round(sum(grow) / len(grow) / 1024.0, 1) if grow else None,
            'heapStartMB': round(u[0] / 1048576.0, 2), 'heapEndMB': round(u[-1] / 1048576.0, 2),
        }, ensure_ascii=False))
        br.close()


if __name__ == '__main__':
    main()
