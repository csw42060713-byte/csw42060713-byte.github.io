/* ============================================================
 * canvasreg.js — v1.28.91 — 2D 캔버스 텍스처 재페인트 레지스트리
 *
 *  🚨 검은 코트 · 검은 하늘 · 깨진 하린 의상의 근본 원인:
 *   · GPU 프로세스가 크래시하거나 WebGL 컨텍스트가 끊겼다 복구되면 Chrome 은
 *     "가속 2D 캔버스"의 내용을 통째로 비워 버립니다(canvas.width/height 는 그대로, 픽셀 0).
 *   · three.js 의 webglcontextrestored 는 properties 만 새로 만들고, 캔버스가 빈 Texture 는
 *     그 빈 캔버스를 그대로 다시 업로드합니다 → 매트·하늘·관중석·의상이 검게/투명하게 보임.
 *   · 해결: 캔버스 텍스처를 만들 때 그리기 함수를 함께 기억해 두고,
 *     GPU 복구(_onGlRestored) 때 모든 캔버스 텍스처를 다시 그립니다(repaintCanvasTextures).
 * ============================================================ */
import * as THREE from 'three';

const _list = [];
let _lastRepaintAt = 0, _lastRepaintN = 0, _repaintCalls = 0;

/** 캔버스 텍스처를 다시 그리는 함수를 등록합니다. */
export function registerCanvasRepaint(fn) {
  if (typeof fn === 'function') _list.push(fn);
}

/** 등록된 모든 캔버스 텍스처를 다시 그립니다(GPU 컨텍스트 복구 시). */
export function repaintCanvasTextures() {
  let n = 0;
  for (let i = 0; i < _list.length; i++) {
    try { _list[i](); n++; } catch (e) { /* 텍스처 하나 실패해도 나머지는 계속 */ }
  }
  _lastRepaintAt = (typeof performance !== 'undefined' ? performance.now() : Date.now());
  _lastRepaintN = n; _repaintCalls += 1;
  return n;
}

export function canvasRepaintCount() { return _list.length; }
export function canvasRepaintState() {
  return { total: _list.length, lastN: _lastRepaintN, lastAt: Math.round(_lastRepaintAt), calls: _repaintCalls };
}

/** 캔버스 + CanvasTexture 를 만들고 최초 1회 paint(g,w,h) 후 복구용 재페인트를 등록합니다. */
export function paintCanvasTex(w, h, paint, setup) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  paint(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (setup) setup(t, c, g);
  registerCanvasRepaint(() => {
    const gg = c.getContext('2d');
    try { gg.clearRect(0, 0, w, h); } catch (e) { /* 무시 */ }
    paint(gg, w, h);
    t.needsUpdate = true;
  });
  return t;
}
