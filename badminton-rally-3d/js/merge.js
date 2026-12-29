/* ============================================================
 * merge.js — v1.28.2 정적 배경 메시 병합 (드로우콜 절감)
 *  체육관·해변·네온 배경은 모두 움직이지 않는 정적 메시인데, 조각마다 하나의
 *  드로우콜을 쓰고 있었습니다(skin-gym 275개, 전체 460콜). 모바일에서는 드로우콜
 *  하나가 CPU 0.02~0.05ms라 프레임의 10~20%를 배경 그리기에 쓰던 셈입니다.
 *  같은 머티리얼끼리 월드 좌표로 구운 지오메트리를 합쳐 한 번에 그립니다.
 *  (조명이 움직이는 스포트라이트·투명 메시·인스턴스는 제외, 스킨별 묶음은 유지)
 * ============================================================ */
import * as THREE from 'three';

const KEEP = new Set(['spots', 'spotlights', 'net', 'netTape', 'stageLights']);

function canMerge(o) {
  if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) return false;
  if (!o.geometry || !o.material || Array.isArray(o.material)) return false;
  if (o.userData && o.userData.noMerge) return false;
  const m = o.material;
  if (m.transparent || (m.alphaTest || 0) > 0) return false;
  if (!(m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial || m.isMeshBasicMaterial)) return false;
  const g = o.geometry;
  if (!g.attributes.position || !g.attributes.normal) return false;
  if (g.morphAttributes && Object.keys(g.morphAttributes).length) return false;
  for (let p = o.parent; p; p = p.parent) {
    if (p.name && KEEP.has(p.name)) return false;
  }
  return true;
}

/** 정적 메시 병합 — 병합한 메시 수를 돌려줍니다. */
export function mergeStaticScene(root) {
  root.updateMatrixWorld(true);
  let merged = 0;
  const containers = root.children.filter((c) => c.isGroup || c.isObject3D);
  for (const box of containers) {
    if (box.name && KEEP.has(box.name)) continue;
    merged += mergeSubtree(box);
  }
  return merged;
}

/** v1.28.66 — 한 묶음(box) 안의 정적 메시만 병합 (지연 생성된 해변·네온 코트용) */
export function mergeSubtree(box) {
  if (!box || (box.name && KEEP.has(box.name))) return 0;
  let merged = 0;
  const inv = new THREE.Matrix4();
  box.updateMatrixWorld(true);
  inv.copy(box.matrixWorld).invert();
  const buckets = new Map();
  box.traverse((o) => {
    if (!canMerge(o)) return;
    if (o.userData && o.userData.merged) return;
    const g = o.geometry;
    const hasUV = !!(g.attributes.uv);
    const key = o.material.uuid + '|' + (hasUV ? 'uv' : 'nouv');
    let b = buckets.get(key);
    if (!b) { b = { mat: o.material, hasUV, items: [], cast: false, recv: false }; buckets.set(key, b); }
    b.items.push(o);
    if (o.castShadow) b.cast = true;
    if (o.receiveShadow) b.recv = true;
  });
  for (const b of buckets.values()) {
    if (b.items.length < 3) continue;
    let total = 0;
    const parts = [];
    const mat4 = new THREE.Matrix4();
    for (const o of b.items) {
      const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
      mat4.multiplyMatrices(inv, o.matrixWorld);
      g.applyMatrix4(mat4);
      parts.push(g);
      total += g.attributes.position.count;
    }
    const P = new Float32Array(total * 3);
    const N = new Float32Array(total * 3);
    const U = b.hasUV ? new Float32Array(total * 2) : null;
    let off = 0;
    for (const g of parts) {
      P.set(g.attributes.position.array, off * 3);
      N.set(g.attributes.normal.array, off * 3);
      if (U && g.attributes.uv) U.set(g.attributes.uv.array, off * 2);
      off += g.attributes.position.count;
      g.dispose();
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    if (U) geo.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, b.mat);
    mesh.castShadow = b.cast;
    mesh.receiveShadow = b.recv;
    mesh.userData.merged = true;
    mesh.name = 'merged-' + (b.mat.name || b.mat.type);
    box.add(mesh);
    for (const o of b.items) {
      if (o.parent) o.parent.remove(o);
      if (o.geometry && o.geometry !== geo) o.geometry.dispose();
    }
    merged += b.items.length;
  }
  return merged;
}

