# -*- coding: utf-8 -*-
"""v1.28.83 — dist 부팅 19초 롱태스크 세부 계측(이미지 디코드·GL 컴파일/링크/업로드·rAF)"""
import json, os, sys, time, socketserver, threading, http.server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9543
DIST = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/court-smash-dist'
socketserver.TCPServer.allow_reuse_address = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIST, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/?nc=inst1' % PORT

INIT = r"""
window.__PROF = { cib: [0,0], cs: [0,0], lp: [0,0], gpp: [0,0], link: [0,0], tex: [0,0], teximg: [0,0], raf: 0, gltex: [0,0], buf: [0,0], shaders: 0, programs: 0 };
(function(){
  const P_ = window.__PROF;
  if (window.createImageBitmap) {
    const o = window.createImageBitmap; window.createImageBitmap = function(){ const t = performance.now(); return o.apply(this, arguments).then((r) => { P_.cib[0]++; P_.cib[1] += performance.now() - t; return r; }, (e) => { P_.cib[0]++; P_.cib[1] += performance.now() - t; throw e; }); };
  }
  const wrap = (proto, name, key, cnt) => {
    if (!proto || !proto[name]) return;
    const o = proto[name];
    proto[name] = function(){
      const t = performance.now(); const r = o.apply(this, arguments);
      const d = performance.now() - t; P_[key][0]++; P_[key][1] += d; if (cnt) P_[key + '_n'] = (P_[key + '_n'] || 0) + 1;
      return r;
    };
  };
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
    if (!C) continue;
    wrap(C.prototype, 'compileShader', 'cs');
    wrap(C.prototype, 'linkProgram', 'lp');
    wrap(C.prototype, 'getProgramParameter', 'gpp');
    wrap(C.prototype, 'texImage2D', 'gltex');
    wrap(C.prototype, 'bufferData', 'buf');
    wrap(C.prototype, 'getShaderInfoLog', 'silog');
    wrap(C.prototype, 'getProgramInfoLog', 'pilog');
    wrap(C.prototype, 'getShaderParameter', 'sparm');
    wrap(C.prototype, 'texImage2D', 'teximg');
  }
  const oraf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = function(cb){ P_.raf++; return oraf(cb); };
})();
"""

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.add_init_script("window.__LT=[]; try{new PerformanceObserver(l=>{for(const e of l.getEntries()) window.__LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({entryTypes:['longtask']})}catch(e){}")
    pg.goto(URL, wait_until='commit', timeout=60000)
    for i in range(14):
        time.sleep(1.0)
        try:
            st = pg.evaluate("() => ({now: Math.round(performance.now()), b: !!window.__SR_BOOTED, w: window.__SR_WARM_DONE, v: window.__SR && window.__SR.vrmState ? window.__SR.vrmState().status : null, lt: window.__LT.slice(-4), prof: window.__PROF})")
        except Exception as ex:
            st = 'ERR ' + str(ex)[:60]
        print(i + 1, json.dumps(st))
    ctx.close(); br.close()
