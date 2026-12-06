/* ============================================================
 * shotmap.js — 스와이프 구질 판정 (앞 / 가운데 / 뒤 3구간)
 *
 *  스와이프 '방향 + 세기 + 좌우 각도'와 내 위치(코트 구역)로 샷을 정합니다.
 *  (타점 높이는 물리 보정에만 씁니다 — 아래 resolvePlayerHit)
 *
 *  앞(전위, 네트 앞)     아래→위 살짝 = 헤어핀 · 세게 = 언더 · 위→아래 = 푸시
 *                        ↖↗ 대각 살짝 = 크로스 헤어핀 (반대 코트 앞쪽으로 예리하게)
 *  가운데(중위)          수평/완만한 아래(빠르게) = 드라이브 · 아래→위 세게 = 클리어
 *                        · 위→아래 가파르게(높은 타점) = 공죽이기
 *                        · 높은 타점(1.5m+)에서 아래→위 = 세기 무관 클리어
 *  뒤(후위)              위로 올리면 = 클리어 (라켓이 위·체공 타점이면 세기 무관)
 *                        ↓ 살짝 = 드롭 · ↓ 세게 = 스매시 · 수평 살짝 = 드롭
 *                        ↖↗ 대각 살짝 내리거나 수평으로 = 크로스 드롭
 * ============================================================ */

/* 내 위치 z(네트=0, 뒤로 갈수록 음수)로 구역을 나눕니다 */
export const ZONE_EDGE = { front: -1.9, rear: -4.1 };

export function shotZone(z) {
  if (z > ZONE_EDGE.front) return 'front';
  if (z < ZONE_EDGE.rear) return 'rear';
  return 'mid';
}

/* 샷 이름 · 계열(궤적/사운드/연출에 쓰는 물리 계열) */
export const SHOT = {
  smash:   { label: '스매시',   family: 'smash' },
  jumpSmash: { label: '점프 스매시', family: 'smash' },
  jumpCut: { label: '점프 컷', family: 'smash' },
  kill:    { label: '공죽이기', family: 'smash' },
  clear:   { label: '클리어',   family: 'clear' },
  under:   { label: '언더',     family: 'clear' },
  drop:    { label: '드롭',     family: 'drop' },
  jumpDrop: { label: '점프 드롭', family: 'drop' },
  net:     { label: '네트 드롭', family: 'drop' },
  hairpin: { label: '헤어핀',   family: 'drop' },
  crossDrop:    { label: '크로스 드롭',    family: 'drop' },
  crossHairpin: { label: '크로스 헤어핀', family: 'drop' },
  push:    { label: '푸시',     family: 'push' },
  drive:   { label: '드라이브', family: 'drive' },
  lift:    { label: '리프트',   family: 'clear' },
};

/* 강한 스와이프 기준 — px/ms 기준 속도와 이동 거리를 함께 봅니다 */
export const POWER_STRONG = 0.55;

/* 대각 판정 기준 — 좌우 성분이 충분해야 '크로스'(|aim| 0..1) */
export const CROSS_AIM = 0.52;

export function swipePower(speed, dist) {
  const s = Math.min(1, Math.max(0, (speed || 0) / 1.5));
  const d = Math.min(1, Math.max(0, (dist || 0) / 240));
  return Math.min(1, Math.max(0.2, s * 0.72 + d * 0.28));
}

/**
 * @param {object} o
 *   zone     'front' | 'mid' | 'rear'
 *   dir      'up' | 'down' | 'flat'
 *   power    0..1
 *   aim      -1..1 (스와이프 좌우 성분, 화면 오른쪽 = +)
 *   contactY 타점 높이(m) — 선택. 없으면 1.4로 봅니다.
 * @returns {string} SHOT 키
 */
export function classifyShot(o) {
  const zone = o.zone || 'mid';
  const dir = o.dir || 'up';
  const power = o.power == null ? 0.6 : o.power;
  const contactY = o.contactY == null ? 1.4 : o.contactY;
  const strong = power >= POWER_STRONG;
  const cross = Math.abs(o.aim || 0) >= CROSS_AIM;
  const highContact = contactY >= 1.50;   // 라켓이 위에 있는 타점(오버헤드)

  /* 체공 중(점프) — 타점이 높아 내리치는 각이 훨씬 가파릅니다.
     · 네트 앞에서 내리치면 푸시/공죽이기 (네트에 걸리지 않게 낮게 찍어 넣기)
     · 가운데·후위에서 강하게 내리치면 점프 스매시(대각이면 점프 컷)
     · 살짝 내리치면 점프 드롭 — 내려오면서 툭 떨어뜨리는 페이크 */
  if (o.air) {
    if (dir === 'down') {
      if (zone === 'front') return strong ? 'kill' : 'push';
      if (!strong) return 'jumpDrop';
      if (cross) return 'jumpCut';
      return 'jumpSmash';
    }
    if (dir === 'flat') return zone === 'front' ? 'push' : 'drive';
    /* 위로 올리기 — 뒤에서는 세기 무관 클리어, 가운데도 라켓이 위(오버헤드)면 클리어 */
    if (zone === 'rear') return 'clear';
    if (zone === 'mid' && highContact) return 'clear';
    if (strong) return 'clear';
    return cross ? 'crossDrop' : 'jumpDrop';
  }

  if (zone === 'front') {
    /* 앞 — 드라이브 없음 */
    if (dir === 'down') return 'push';
    if (dir === 'flat') {
      if (strong) return 'push';
      return cross ? 'crossHairpin' : 'hairpin';
    }
    if (strong) return 'under';
    return cross ? 'crossHairpin' : 'hairpin';
  }

  if (zone === 'mid') {
    if (dir === 'down') {
      if (strong) return contactY >= 1.7 ? 'kill' : 'drive';
      return 'drop';
    }
    if (dir === 'flat') return 'drive';
    if (strong || highContact) return 'clear';   // 라켓이 위에 있을 때 올리면 클리어
    return cross ? 'crossDrop' : 'drop';
  }

  /* 뒤 — 뒤로 빠져 라켓이 위에 있을 때 올리면 세기와 무관하게 '클리어'.
     드롭·크로스 드롭은 아래로 살짝(↓) 또는 수평으로 살짝 보냅니다. */
  if (dir === 'down') return strong ? 'smash' : (cross ? 'crossDrop' : 'drop');
  if (dir === 'flat') {
    if (strong) return 'drive';
    return cross ? 'crossDrop' : 'drop';
  }
  return 'clear';
}
