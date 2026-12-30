# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.81 — 라켓 랩 [프리셋] 카드 3종 '실제 3D(racket3d.js)' 썸네일 생성기.

  v1.28.80 캡처에서 발견된 프리셋 탭의 구형 작은 2D 캔버스(막대사탕) 아이콘을 가방 31종과 같은
  실제 3D WebP 썸네일로 통일합니다. 프리셋 3종(기본 카본 · 네온 스트라이커 · 챔피언 골드)의
  cfg 를 그대로 넣어 assets/rackets/presetBasic.webp · presetNeon.webp · presetChampion.webp 로 저장.

  (원본 31종 스킨 썸네일은 이 스크립트로 덮어쓰지 않습니다 — 아래 OUTDIR/IDS 참고)

  가방/도감/상자 카드의 2D 그림(drawRacket)이 3D 보기와 달라 보이던 문제(사용자: "가방안에서 선택할때
  너무 3D랑 보이는거랑 차이가나서 사고싶지 않아")를 고치기 위해, 빌드 시 Playwright(swiftshader)로
  셔틀릭스 원본 3D 엔진(BM.racket3d)을 그대로 돌려 31종 RACKET_SKINS 의 실제 3D 프레임·거트·그립·
  스텐실·참·오라/번개/불꽃/얼음/왕관/오로라 이펙트가 살아 있는 **투명 배경 256×308 WebP** 를 만듭니다.

  · 런타임 3D 렌더링 0 (A25 무렉) — 카드에서는 <img src="./assets/rackets/{id}.webp"> 즉시 로드.
  · 3D 뷰어(viewer.js)와 100% 같은 cfg/효과 규칙(effect none → 속성 대표 연출 THEME_FX)을 씁니다.
  · 결과: assets/rackets/{id}.webp (31개)

  python3 test/gen-racket-thumbs-v12880.py
"""
import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUTDIR = os.path.join(ROOT, 'assets', 'rackets')
PORT = 9533
VER = '1.28.81'
W, H = 256, 308
YAW, PITCH, FITK = -0.46, 0.12, 0.92

JS_SETUP = r"""
async (ver) => {
  await import('./js/viewer.js?v=' + ver);
  const R3 = window.BM && window.BM.racket3d;
  if (!R3) return { err: 'no racket3d' };
  if (!window.BM.ui) window.BM.ui = { haptic: () => {} };
  const host = document.createElement('div');
  host.id = 'thumb-host';
  host.style.cssText = 'position:fixed;left:0;top:0;width:256px;height:308px;z-index:99999;background:transparent;pointer-events:none;';
  const cv = document.createElement('canvas');
  cv.className = 'rk3d__cv';
  cv.style.cssText = 'width:256px;height:308px;display:block;background:transparent;';
  host.appendChild(cv);
  document.body.appendChild(host);
  window.__TH = { host, cv, R3 };
  return { ok: true, available: R3.available() };
}
"""

JS_CATALOG = r"""
async (ver) => {
  const C = await import('./js/config.js?v=' + ver);
  const IDS = ['presetBasic', 'presetNeon', 'presetChampion'];
  return C.PRESETS.map((p, i) => ({ id: IDS[i], name: p.name, rarity: 'n', cfg: Object.assign({}, p.c) }));
}
"""

JS_RENDER = r"""
(arg) => {
  const T = window.__TH;
  const R3 = T.R3;
  const old = T.host.querySelector('.rk3d__cv');
  const cv = old.cloneNode(false);
  old.parentNode.replaceChild(cv, old);
  T.cv = cv;
  const ctx = { store: { state: { me: { cfg: arg.cfg } } } };
  let api = null;
  try { api = R3.create(T.host, ctx, { manual: true, transparent: true, dpr: 2, fitK: arg.fitK }); }
  catch (e) { return { err: String((e && e.message) || e) }; }
  if (!api) return { err: 'create null' };
  try {
    api.frame({ idle: true, yaw: arg.yaw, pitch: arg.pitch });
    const out = api.snap(arg.w, arg.h, { bg: false });
    if (!out) return { err: 'snap null' };
    const c2 = document.createElement('canvas');
    c2.width = arg.w; c2.height = arg.h;
    const g = c2.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.drawImage(out, 0, 0, arg.w, arg.h);
    const url = c2.toDataURL('image/webp', 0.92);
    const id = g.getImageData(0, 0, arg.w, arg.h).data;
    let opaque = 0, lum = 0;
    for (let i = 0; i < id.length; i += 4) {
      if (id[i + 3] > 16) { opaque++; lum += (0.2126 * id[i] + 0.7152 * id[i + 1] + 0.0722 * id[i + 2]); }
    }
    return { url, srcSize: out.width + 'x' + out.height, opaquePct: +(opaque / (arg.w * arg.h) * 100).toFixed(1),
      meanLum: opaque ? +(lum / opaque).toFixed(1) : 0 };
  } finally {
    try { api.dispose(); } catch (e) { /* 무시 */ }
  }
}
"""


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    PORT_USE = PORT
    P.serve(PORT_USE)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=thumbs' % PORT_USE
    with sync_playwright() as p:
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.add_init_script("Object.defineProperty(window,'devicePixelRatio',{value:2,configurable:true});")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(1200)
        setup = pg.evaluate(JS_SETUP, VER)
        assert setup.get('ok'), setup
        catalog = pg.evaluate(JS_CATALOG, VER)
        report = []
        for sk in catalog:
            r = pg.evaluate(JS_RENDER, {'cfg': sk['cfg'], 'w': W, 'h': H, 'yaw': YAW, 'pitch': PITCH, 'fitK': FITK})
            if 'url' not in r:
                raise SystemExit('FAILED ' + sk['id'] + ' ' + json.dumps(r))
            data = base64.b64decode(r['url'].split(',', 1)[1])
            fn = os.path.join(OUTDIR, sk['id'] + '.webp')
            with open(fn, 'wb') as f:
                f.write(data)
            report.append({'id': sk['id'], 'rarity': sk['rarity'], 'bytes': len(data), 'opaquePct': r['opaquePct'], 'meanLum': r['meanLum']})
            print('%-16s %-2s %6dB opaque %5.1f%% lum %5.1f' % (sk['id'], sk['rarity'], len(data), r['opaquePct'], r['meanLum']), flush=True)
        br.close()
    print('TOTAL', len(report), 'files ·', sum(x['bytes'] for x in report), 'bytes · errs', len(errs))
    with open('/workspace/downloads/thumbs-v12881-presets.json', 'w', encoding='utf-8') as f:
        json.dump({'files': report, 'w': W, 'h': H, 'yaw': YAW, 'pitch': PITCH, 'fitK': FITK}, f, ensure_ascii=False)


if __name__ == '__main__':
    main()
