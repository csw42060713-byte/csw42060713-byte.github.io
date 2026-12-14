"""특정 화면 지점에 보이는 오브젝트를 레이캐스트로 확인 (v1.26 디버그)"""
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9097
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.goto('http://127.0.0.1:%d/?test=1&nc=126' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    page.wait_for_timeout(800)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.26.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(2.0); }")
    out = page.evaluate("""() => {
      const S = window.__SR, T = window.THREE;
      const scene = S.body().root.parent;
      const cam = scene.children.find(o => o.isCamera);
      const rc = new T.Raycaster();
      const res = [];
      const probe = (ndcx, ndcy) => {
        rc.setFromCamera(new T.Vector2(ndcx, ndcy), cam);
        const hits = rc.intersectObjects(scene.children, true).slice(0, 3).map(h => ({
          name: h.object.name || (h.object.type + '#' + (h.object.id)),
          dist: +h.distance.toFixed(2),
          y: +h.point.y.toFixed(2), z: +h.point.z.toFixed(2),
          col: h.object.material && h.object.material.color ? h.object.material.color.getHexString() : null,
          inst: h.instanceId != null ? h.instanceId : null,
        }));
        return { at: [ndcx, ndcy], hits };
      };
      [[0, 0.95], [-0.5, 0.9], [0.5, 0.9], [0, 0.82], [0, 0.7], [-0.3, 0.78]].forEach(([x, y]) => res.push(probe(x, y)));
      return { cam: cam.position.toArray().map(v => +v.toFixed(2)), res };
    }""")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:4000])
    ctx.close()
    browser.close()
