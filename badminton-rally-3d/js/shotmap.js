/* ============================================================
 * shotmap.js — 스와이프 구질 판정 (앞 / 가운데 / 뒤 3구간) · 실전 페이크 판정
 *
 *  스와이프 '방향 + 세기 + 좌우 각도'와 내 위치(코트 구역)로 샷을 정합니다.
 *  (타점 높이는 물리 보정에만 씁니다 — 아래 resolvePlayerHit)
 *
 *  앞(전위, 네트 앞)     아래→위 살짝 = 헤어핀 · 세게 = 언더 · 위→아래 = 푸시
 *                        ↖↗ 대각 살짝 = 크로스 헤어핀 (반대 코트 앞쪽으로 예리하게)
 *  가운데(중위)          아래→위 세게 = 클리어 · **살짝 = 드롭** · 수평 = 드라이브
 *                        · 위→아래 세게 = 스매시 · 살짝 = 드롭
 *  뒤(후위)              아래→위 세게 = 클리어 · **살짝 = 드롭**
 *                        ↓ 세게 = 스매시 · ↓ 살짝 = 드롭 · 수평 살짝 = 드롭
 *                        ↖↗ 대각 살짝 = 크로스 드롭
 *                        **뒤에서는 드라이브가 나오지 않습니다(스매시·드롭·클리어뿐)**
 *  체공(점프)            뒤·가운데 살짝 = 점프 드롭 · 세게 = 점프 스매시(대각=점프 컷)
 *                        네트 앞 = 공죽이기 · 푸시 · 헤어핀
 *                        **점프해서 살살 치면 절대 드라이브가 아닙니다**
 *
 *  v1.25 — 사용자 제보 두 가지를 판정에서 없앴습니다.
 *   · "뒤에서는 스매시 드롭 클리어야" / "뒤에서 드라이브는 없어"
 *     → 후위에서 수평·낮은 타점 내리치기로 나오던 드라이브를 전부 스매시·드롭으로.
 *   · "점프쳐서 살살치는데 자꾸 드라이브가 되는거같아"
 *     → 체공 중 수평 스와이프가 세기와 무관하게 드라이브로 고정되던 분기를 없애고,
 *       살짝이면 점프 드롭, 세게일 때만 가운데에서 드라이브입니다.
 *
 *  v1.21 — 사용자가 정한 3구간 공식을 그대로 따르게 고쳤습니다.
 *   · v1.20까지는 후위에서 '위로' 치면 세기와 무관하게 무조건 클리어였고,
 *     중위도 타점이 높으면(highContact) 살짝 올려도 클리어가 나와
 *     '살살 쳐도 드롭이 안 나온다'는 제보가 있었습니다.
 *   · 이제 후위·중위에서 살짝 그으면 위/아래/수평 어느 방향이든 드롭(대각은 크로스 드롭)입니다.
 *   · '세게' 기준(POWER_STRONG)도 0.55 → 0.66으로 올려, 조금만 빠르게 그은 스와이프가
 *     세게로 잡혀 드롭이 클리어·스매시로 덮이던 문제를 없앴습니다.
 *
 *  v1.14 — '같은 힘으로 내려치면 같은 공이 나간다'
 *   · 세기는 이동 거리가 아니라 '손가락 속도(px/ms)'가 정합니다.
 *     거리는 '충분히 그었는가'의 조건으로만 쓰고, 아주 짧은 스트로크만 세기를 깎습니다.
 *   · 가운데에서 세게 내리치면 타점이 조금 낮아도 드라이브가 아니라 스매시가 나갑니다.
 *     (드라이브로 바뀌는 것은 실제로 스매시가 불가능한 1.5m 아래 타점뿐)
 *   · 페이크(디셉션)는 실제 배드민턴에 있는 세 가지만 인정합니다 —
 *     크로스 전환 / 컷 드롭 / 홀드 & 플릭. 그 밖의 꺾임은 마지막 유효 스와이프로 처리.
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
  /* v1.28.36 — 상대 스매시 수비 전용: 낮게 깎아 네트를 넘겨 상대 전위에 떨어뜨리는 수비 커트 */
  cut:     { label: '커트!',   family: 'drop' },
};

/* 강한 스와이프 기준 — px/ms 속도가 이 값을 넘으면 '세게'
 *  v1.24 — 방향별로 '세게' 문턱을 나눴습니다.
 *   · 위로 그을 때(드롭 vs 클리어): 0.74 — 손가락을 조금 빠르게 그어도 드롭이 살아납니다.
 *   · 아래로 내리칠 때(드롭 vs 스매시): 0.56 — 스매시는 예전처럼 쉽게 나갑니다.
 *   · 수평(드라이브 vs 드롭): 0.70
 *  v1.21에서 전체를 0.55→0.66으로 올렸지만, 위로 긋는 드롭은 1.2px/ms만 넘어도
 *  클리어로 덮여 '살살 쳐도 드롭이 안 나온다'는 제보가 이어졌습니다. */
export const POWER_STRONG = 0.66;
/* v1.28.36 — 위로 긋기(헤어핀/드롭 vs 언더/클리어): 살살 그어도 리프트·클리어로 튀던 제보("리프트가떠"·"살살해도")
 *  · 위 스와이프 세기는 입력 단계에서 한 번 감쇠(_classify: excess ×0.84)되고,
 *  · '세게' 문턱을 0.74 → 0.76(감쇠 후 기준: 원래 곡선 0.90 상당)으로 올리고 · 짧은 스트로크(UP_MIN_DIST 130px 미만)는 세게로 보지 않습니다.
 *  → 일상적인 살살/짧은 위 스와이프 = 헤어핀(전위)·드롭(후위) / 의식적으로 빠르고 길게 그을 때만 언더·클리어. */
/* v1.28.52 — 헤어핀 완화: "헤어핀이 너무 작아 좀 더 스윙해도 헤어핀되게".
 *  · 위 스와이프 '세게' 문턱을 0.76 → 0.80(입력 감쇠 후 기준; 최대 감쇠값 0.822의 97%)으로 올려,
 *    조금 더 크고 빠르게 그어도 헤어핀(전위)/드롭(후위)이 유지되고,
 *    정말 의식적으로 세게·길게 그은 스와이프만 언더/클리어로 나갑니다.
 *  · 최소 길이도 130 → 160px — 짧은 플릭은 세게 그어도 헤어핀.
 *  · 전위에서 위로 기울어 그은 대각 스와이프(↖↗)는 '플랫(푸시)'으로 새지 않고
 *    같은 위 스와이프 규칙을 탑니다(살짝 = 크로스 헤어핀 · 세게+길게 = 언더). */
export const POWER_STRONG_UP = 0.62;
/* v1.28.64 — 커트·드롭·헤어핀 스와이프 허용 폭 1.4배 ("컷트나 드롭 헤어핀 1.4배 올려줘 긋는거"):
 *  · 세기 곡선 swipePower 의 속도 축(SPEED_FULL − SPEED_FLOOR)을 1.4배로 늘렸습니다 → 같은 세기(파워)에 도달하는
 *    스와이프 속도 문턱이 정확히 1.4배(0.34 기준 초과분 ×1.4)로 올라가, 드롭·헤어핀·수비 커트로 남는 스와이프 폭이 1.4배 넓어집니다.
 *  · 최소 스트로크 길이 문턱도 1.4배: UP_MIN_DIST 95 → 133px · HAIRPIN_MIN_DIST 150 → 210px.
 *  · 최대 속도도 1.75 → 2.314 px/ms(0.34 + 1.41×1.4) 로 늘어 clear·under·smash(강타)는 같은 비율의 빠른 스와이프로 그대로 발동합니다. */
export const GENTLE_SWIPE_MULT = 1.4;
export const UP_MIN_DIST = 133;
/* v1.28.57 — 사용자 제보 "이제는 다 드롭이야": v1.28.52 의 POWER_STRONG_UP 0.80·UP_MIN_DIST 160 은
 *  전위 헤어핀 완화용 값이었는데 중위·후위 클리어/드롭 판정까지 같이 쓰여 거의 모든 위 스와이프가 드롭으로 떨어졌습니다.
 *  → 전위(front) 헤어핀/언더 판정에만 넉넉한 기준을 따로 두고,
 *  → 중위·후위(mid/rear) 위 스와이프는 0.62·95px 로 되돌려 보통~빠른 위 스와이프 = 클리어, 천천히/살살 = 드롭으로 복원. */
export const POWER_STRONG_HAIRPIN = 0.78;
export const HAIRPIN_MIN_DIST = 210;
export const POWER_STRONG_DOWN = 0.56;
export const POWER_STRONG_FLAT = 0.70;
/* 이 속도(px/ms)부터 세기가 붙기 시작합니다 — 화면에서 '빠르게 긋기'의 체감 기준 */
export const SPEED_FLOOR = 0.34;
export const SPEED_FULL = 2.314;     // v1.28.64 — 0.34 + (1.75−0.34)×1.4: 속도 축(초과분)이 정확히 1.4배 → 드롭·헤어핀·커트 허용 폭 1.4배
/* v1.28.64 — 튜토리얼 모드 완화 기준 (허용 오차 넉넉히): 세기 문턱을 낮추고 최소 길이도 줄여
 *  화면 가이드대로 그었는데 살짝 어긋났을 때 실패하지 않게 합니다. */
export const TUT_POWER_UP = 0.50;
export const TUT_POWER_HAIRPIN = 0.62;
export const TUT_POWER_DOWN = 0.46;
export const TUT_POWER_FLAT = 0.60;
export const TUT_MIN_DIST = 48;
export const TUT_HAIRPIN_MIN_DIST = 80;

/* 대각 판정 기준 — 좌우 성분이 충분해야 '크로스'(|aim| 0..1) */
export const CROSS_AIM = 0.52;

/**
 * 스와이프 세기(0.2~1) — 속도가 주인공, 거리는 조건입니다.
 *  · 0.3px/ms(천천히) → 0.2 · 0.9px/ms(보통) → 약 0.5 · 1.6px/ms 이상(강하게) → 0.95+
 *  · 아주 짧은 스트로크(60px 미만)는 힘이 실리지 않은 것으로 보고 세기를 깎습니다.
 */
export function swipePower(speed, dist) {
  const s = Math.min(1, Math.max(0, ((speed || 0) - SPEED_FLOOR) / (SPEED_FULL - SPEED_FLOOR)));
  const d = Math.min(1, Math.max(0, ((dist || 0) - 45) / 210));
  const gate = 0.70 + 0.30 * d;              // 거리는 '충분히 그었는가'의 문턱일 뿐
  /* v1.24 — 곡선을 조금 더 완만하게(s^1.05) 다듬어, 살짝 그은 스와이프가
   *  '세게' 쪽으로 튀지 않고 드롭·헤어핀 쪽에 머물게 했습니다. */
  return Math.min(1, Math.max(0.2, 0.20 + 0.74 * Math.pow(s, 1.05) * gate));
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
  /* v1.28.57 — 위 스와이프 '세게' 기준을 구역별로 분리: 전위(헤어핀↔언더)는 넉넉하게, 중위·후위(드롭↔클리어)는 보통 세기부터 클리어 */
  const frontZone = zone === 'front';
  /* v1.28.64 — 튜토리얼 모드(o.tutorial): 허용 오차를 넉넉히 완화한 별도 문턱을 씁니다 */
  const tut = !!o.tutorial;
  const upPower = tut ? (frontZone ? TUT_POWER_HAIRPIN : TUT_POWER_UP) : (frontZone ? POWER_STRONG_HAIRPIN : POWER_STRONG_UP);
  const upMinDist = tut ? (frontZone ? TUT_HAIRPIN_MIN_DIST : TUT_MIN_DIST) : (frontZone ? HAIRPIN_MIN_DIST : UP_MIN_DIST);
  /* v1.24 — '세게' 판정을 방향별로 (위=드롭이 살아나게 높게, 아래=스매시가 쉽게) */
  const strongMark = dir === 'down' ? (tut ? TUT_POWER_DOWN : POWER_STRONG_DOWN) : (dir === 'flat' ? (tut ? TUT_POWER_FLAT : POWER_STRONG_FLAT) : upPower);
  /* v1.28.57 — 위로 긋기만: 구역별 문턱 + 최소 스트로크 길이를 함께 봅니다(전위 0.78·210px / 중위·후위 0.62·133px — v1.28.64 1.4×) */
  const strongUp = power >= upPower && (o.dist == null || o.dist >= upMinDist);
  const strong = dir === 'up' ? strongUp : power >= strongMark;
  const cross = Math.abs(o.aim || 0) >= CROSS_AIM;
  /* v1.28.52 — 위로 향하는 성분이 있는 스와이프(dy < 0)인가 — 전위에서 대각 위 스와이프(↖↗)를 헤어핀/언더로 판정 */
  const upTilt = o.dy != null && o.dy < 0;
  /* (v1.21 — highContact 판정은 더 이상 구질을 바꾸지 않습니다. 타점 높이보다
     '스와이프 세기'가 드롭/클리어를 가릅니다.) */
  /* 스매시가 물리적으로 불가능한 낮은 타점 — 이 아래에서만 드라이브로 바뀝니다.
     (v1.14: 1.9 → 1.5 — 같은 힘으로 내리치면 타점이 조금 낮아도 스매시) */
  const smashFloor = 1.50;

  /* 체공 중(점프) — 타점이 높아 내리치는 각이 훨씬 가파릅니다.
     · 네트 앞에서 내리치면 푸시/공죽이기 (네트에 걸리지 않게 낮게 찍어 넣기)
     · 가운데·후위에서 강하게 내리치면 점프 스매시(대각이면 점프 컷)
     · 살짝 내리치면 점프 드롭 — 내려오면서 툭 떨어뜨리는 페이크
     v1.25 — 점프해서 '살살' 친 스와이프는 어느 방향이든 드라이브가 아닙니다.
      후위는 스매시·컷·드롭·클리어뿐이고, 가운데에서만 세게 수평일 때 드라이브입니다. */
  if (o.air) {
    if (zone === 'front') {
      if (dir === 'down') return strong ? 'kill' : 'push';
      if (dir === 'flat' && !upTilt) return strong ? 'push' : (cross ? 'crossHairpin' : 'hairpin');
      return strongUp ? 'under' : (cross ? 'crossHairpin' : 'hairpin');
    }
    if (dir === 'down') {
      if (strong) return cross ? 'jumpCut' : 'jumpSmash';
      return cross ? 'crossDrop' : 'jumpDrop';
    }
    if (dir === 'flat') {
      if (!strong) return cross ? 'crossDrop' : 'jumpDrop';
      if (zone === 'mid') return 'drive';
      return cross ? 'jumpCut' : 'jumpSmash';
    }
    /* 위로 올리기 — 세게 = 클리어, 살짝 = (점프) 드롭 */
    if (strong) return 'clear';
    return cross ? 'crossDrop' : 'jumpDrop';
  }

  if (zone === 'front') {
    /* 앞 — 드라이브 없음 */
    if (dir === 'down') return 'push';
    if (dir === 'flat' && !upTilt) {
      if (strong) return 'push';
      return cross ? 'crossHairpin' : 'hairpin';
    }
    /* 위로 그은 스와이프(수직 또는 완만한 대각): 세게+길게 = 언더, 그 외 = 헤어핀 */
    if (strongUp) return 'under';
    return cross ? 'crossHairpin' : 'hairpin';
  }

  if (zone === 'mid') {
    if (dir === 'down') {
      // v1.14 — 세게 내리치면 (타점 1.5m 이상이면) 스매시. 살짝이면 드롭.
      if (!strong) return 'drop';
      if (contactY < smashFloor) return 'drive';
      return 'smash';
    }
    if (dir === 'flat') return 'drive';
    /* v1.21 — 위로 살짝 = 드롭(대각이면 크로스 드롭). 타점이 높아도(오버헤드)
     *  손가락을 천천히 움직였으면 실제 선수처럼 살짝 떨구는 드롭입니다. */
    if (!strong) return cross ? 'crossDrop' : 'drop';
    return 'clear';
  }

  /* 뒤(후위) — 사용자가 정한 3구간 공식: 위로 세게 = 클리어, 위로 살짝 = 드롭.
     아래로 살짝(↓)·수평 살짝도 드롭·크로스 드롭입니다.
     v1.25 — 후위에서는 어떤 경우에도 드라이브가 나오지 않습니다.
      수평 강타·낮은 타점 강타는 모두 스매시로 보고, 살짝이면 드롭입니다. */
  if (dir === 'down') {
    if (!strong) return cross ? 'crossDrop' : 'drop';
    return 'smash';
  }
  if (dir === 'flat') {
    if (!strong) return cross ? 'crossDrop' : 'drop';
    return 'smash';
  }
  /* v1.21 — 예전엔 여기서 무조건 'clear'라 뒤에서 살살 올려도 클리어만 나왔습니다. */
  if (strong) return 'clear';
  return cross ? 'crossDrop' : 'drop';
}

/* ============================================================
 *  실전 페이크(디셉션) — 손가락 궤적에서 '꺾임'을 읽습니다
 *
 *  실제 배드민턴에 쓰이는 디셉션은 세 가지뿐입니다:
 *   ① cross : 크로스 전환 — 오른쪽(직선/대각) 치는 척하다 왼쪽으로 꺾기
 *             (크로스 드롭 · 크로스 헤어핀 · 크로스 드라이브 · 점프 컷)
 *   ② cut   : 컷 드롭 — 스매시/클리어 치는 척 강하게 올리거나 내리다가
 *             끝에서 짧게 힘을 빼며 꺾어 떨구기
 *   ③ hold  : 홀드 & 플릭 — 헤어핀/드롭 놓는 척 멈칫하다 끝에서 위로 튕기기
 *  그 밖(반대로 되돌리기·원을 그리기 등)은 페이크가 아니라 마지막 스와이프로 봅니다.
 * ============================================================ */
const _v = { x: 0, y: 0 };
const _u = (v) => {
  const l = Math.hypot(v.x, v.y) || 1;
  return { x: v.x / l, y: v.y / l };
};
const _dot = (a, b) => Math.max(-1, Math.min(1, a.x * b.x + a.y * b.y));

/* 궤적 전체 길이 */
export function pathLength(pts) {
  let L = 0;
  for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
  return L;
}

/* 호 길이 비율(u0~u1) 구간의 방향·길이·속도 */
function spanDir(pts, u0, u1, total) {
  const want0 = total * u0, want1 = total * u1;
  let acc = 0, a = null, b = null, ta = 0, tb = 0;
  for (let i = 1; i < pts.length; i++) {
    const seg = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
    if (a === null && acc + seg >= want0) {
      const k = seg > 0 ? (want0 - acc) / seg : 0;
      a = { x: pts[i - 1].x + (pts[i].x - pts[i - 1].x) * k, y: pts[i - 1].y + (pts[i].y - pts[i - 1].y) * k };
      ta = pts[i - 1].t + (pts[i].t - pts[i - 1].t) * k;
    }
    if (acc + seg >= want1) {
      const k = seg > 0 ? (want1 - acc) / seg : 0;
      b = { x: pts[i - 1].x + (pts[i].x - pts[i - 1].x) * k, y: pts[i - 1].y + (pts[i].y - pts[i - 1].y) * k };
      tb = pts[i - 1].t + (pts[i].t - pts[i - 1].t) * k;
      break;
    }
    acc += seg;
  }
  if (!a) a = pts[0];
  if (!b) { b = pts[pts.length - 1]; tb = b.t; }
  const v = { x: b.x - a.x, y: b.y - a.y };
  const len = Math.hypot(v.x, v.y);
  const dur = Math.max(1, tb - ta);
  return { dir: _u(v), len, speed: len / dur, dx: v.x, dy: v.y };
}

/**
 * @param {Array<{x:number,y:number,t:number}>} pts 실제 손가락 궤적
 * @returns {null | {kind:'cross'|'cut'|'hold', angle:number, side:number,
 *                   final:{dx:number,dy:number,len:number,speed:number,aim:number}}}
 */
export function detectDeception(pts) {
  if (!pts || pts.length < 6) return null;
  const total = pathLength(pts);
  if (total < 120) return null;                       // 너무 짧은 스트로크는 페이크가 아닙니다
  const first = pts[0], last = pts[pts.length - 1];
  const net = { x: last.x - first.x, y: last.y - first.y };
  if (Math.hypot(net.x, net.y) < 55) return null;     // 결국 제자리로 돌아온 획은 페이크 아님

  const s1 = spanDir(pts, 0.02, 0.30, total);
  const s2 = spanDir(pts, 0.72, 1.00, total);
  if (s1.len < 35 || s2.len < 42) return null;
  const ang = Math.acos(_dot(s1.dir, s2.dir));
  if (ang > 2.50) return null;                        // 143° 이상 = 되돌리기, 배드민턴 기술 아님

  const lateralFlip = s1.dir.x * s2.dir.x < 0
    && Math.abs(s1.dir.x) > 0.20 && Math.abs(s2.dir.x) > 0.28;
  const upFlick = s2.dir.y < -0.38;                   // 화면 위 = -

  let kind = null;
  if (lateralFlip && ang >= 0.85) kind = 'cross';
  // 컷 드롭 — 강하게 치는 척(빠른 초반) 끝에서 힘이 빠지며(후반 감속) 꺾어 떨구기
  else if (ang >= 0.55 && s1.speed >= 0.95 && s2.speed <= Math.max(0.82, s1.speed * 0.72)
    && Math.abs(s1.dir.y) >= 0.52) kind = 'cut';
  else if (ang < 0.85 && s1.speed <= 0.80 && s2.speed >= 1.00 && upFlick) kind = 'hold';
  if (!kind) return null;

  return {
    kind,
    angle: +ang.toFixed(2),
    side: Math.sign(s1.dir.x) || 1,
    final: {
      dx: s2.dx, dy: s2.dy, len: s2.len, speed: s2.speed,
      aim: Math.max(-1, Math.min(1, s2.dx / Math.max(22, s2.len))),
    },
    init: { dx: s1.dx, dy: s1.dy, len: s1.len, speed: s1.speed },
  };
}

/**
 * 페이크가 성립하는 '실전 기술'인지 — 아니면 null(평소 기술로 처리).
 * @param {string} baseType 마지막 유효 스와이프로 정해진 실제 구질
 * @param {string} kind 'cross' | 'cut' | 'hold'
 * @param {boolean} air 체공(점프) 중인가
 */
export function fakeLabel(baseType, kind, air) {
  if (!kind) return null;
  if (kind === 'cross') {
    // 크로스 전환 — 오른쪽으로 치는 척 왼쪽으로 꺾는 실전 디셉션
    if (baseType === 'smash' || baseType === 'kill') return air ? '페이크 점프 컷' : '페이크 크로스 스매시';
    if (baseType === 'jumpCut' || baseType === 'jumpSmash') return '페이크 점프 컷';
    if (baseType === 'drive') return '페이크 크로스 드라이브';
    if (baseType === 'push') return '페이크 크로스 드라이브';
    if (baseType === 'hairpin' || baseType === 'crossHairpin') return '페이크 크로스 헤어핀';
    if (baseType === 'drop' || baseType === 'net' || baseType === 'crossDrop' || baseType === 'jumpDrop') return '페이크 크로스 드롭';
    return null;                                  // 클리어·언더·리프트의 대각 궤적은 정상 기술
  }
  if (kind === 'cut') {
    // 컷 드롭 — 강하게 치는 척 끝에서 힘을 빼며 떨구기
    if (baseType === 'drop' || baseType === 'net' || baseType === 'crossDrop' || baseType === 'jumpDrop') return '페이크 컷 드롭';
    if (baseType === 'hairpin' || baseType === 'crossHairpin') return '페이크 컷 드롭';
    if (baseType === 'push') return '페이크 컷 드롭';
    return null;
  }
  if (kind === 'hold') {
    // 홀드 & 플릭 — 놓는 척하다 끝에서 위로 튕기기
    if (baseType === 'under' || baseType === 'lift' || baseType === 'clear' || baseType === 'push' || baseType === 'drive') return '페이크 홀드 & 플릭';
    return null;
  }
  return null;
}

/* 페이크 이름별 가족(잔상 색) */
export function fakeFamily(baseType, kind) {
  const fam = SHOT[baseType] ? SHOT[baseType].family : 'clear';
  if (kind === 'hold') return 'clear';
  return fam;
}
