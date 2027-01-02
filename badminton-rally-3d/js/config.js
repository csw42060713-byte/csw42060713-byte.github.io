/* ============================================================
 * config.js — 코트 규격 · 물리 · 난이도 · 파츠 카탈로그 · 스탯
 *  ※ 파츠 카탈로그는 이 게임 자체 내장 스킨(프레임·거트·그립·스텐실·참·효과)입니다.
 * ============================================================ */

export const COURT = {
  LEN: 13.4,
  HALF_L: 6.7,
  WIDTH: 6.1,          // 복식 사이드라인
  SINGLES: 5.18,       // 단식 사이드라인
  SX: 2.59,            // 단식 사이드라인 x (5.18 / 2)
  DX: 3.05,            // 복식 사이드라인 x
  SHORT_SERVICE: 1.98, // 네트에서 숏서비스라인
  LONG_SERVICE: 5.94,  // 백바운더리에서 0.76m 안쪽 (복식 롱서비스라인)
  NET_CENTER: 1.55,
  NET_POST: 1.524,
  POST_X: 3.05,
  MAT: { x: 3.65, z: 7.35 }, // 매트 여유
};

export const PHYS = {
  G: 9.81,
  DRAG: 0.227,   // 1/m — 종단속도 ≈ 6.6m/s (실제 셔틀콕 감속)
  FLOOR_Y: 0,
  CEIL: 11.6,    // 체육관 천장(실제 경기장 권장 12m) — 셔틀콕은 이 위로 올라가지 않습니다
  CEIL_BOUNCE: 0.22,
};

/* 난이도 — AI 이동/판단/샷 성향
 * perfectR/goodR: 내 스윙 판정 반경(m) — 라켓 리치(REACH) 안에서만 의미가 있고, 초보일수록 넓게 잡습니다
 * shuttle: AI 타구 속도 배율
 * v1.29.24 — AI 체력 현실화: staminaMax(65~130 계단식 · 내 선수 67~112와 같은 스케일 · 상위 난이도/보스는 115~130)
 *  · staminaRegen(0.9~1.9/s — 예전 5.0/s 고정에서 대폭 하향 · 가만히 있을 때만 회복) */
export const DIFF = {
  /* v1.28.61 — 초보(D조) 템포 정속 통일(사용자 확정: "1.0으로 통일해도"): tempo 0.82 → 1.0.
   *  중수·고수·선수와 같이 셔틀 시간이 1.0배 정속으로 흐르고,
   *  초보 배려는 그대로 유지합니다 — 반응 0.56초(reaction) · 목표 정확도 ↓(aimErr 0.88) ·
   *  스매시 3%(smashChance) · 판정 반경 넓게(perfectR 0.64 · goodR 1.16) · 네트 구제 0.95(netRescue)
   *  · AI 이동 3.45(aiSpeed 3.45 · aiAccel 10.0) · 타구 속도 배율 1.0(shuttle).
   *  v1.28.70 — 초보 난이도 소폭 완화(사용자 확정 "드롭 지금의 85퍼로 줄이자"):
   *  dropChance 0.42 → 0.36(85%) · reaction 0.45 → 0.56 · aiSpeed 3.85 → 3.45 · tempo 1.0 유지. */
  rookie: {
    key: 'rookie', name: '초보', tag: '동호인 D', short: '초보',
    /* v1.29.24 — D조 미세 조정(초보 봇 승률 85~95% 목표): aiSpeed 3.45→3.50 · reaction 0.56→0.53 · aimErr 0.88→0.84 · aiErrMul 1.0→0.96 · missBase 0.085→0.082 · read 0.12→0.16 */
    aiSpeed: 3.50, aiAccel: 10.0, reaction: 0.53, reach: 1.66,
    aimErr: 0.84, smashChance: 0.03, dropChance: 0.36, netAttack: 0.0,
    stamina: 0.85, staminaDrain: 1.25, staminaMax: 70, staminaRegen: 0.9, guide: 0.95, assist: 0.45,
    aggr: 0.25, lineMargin: 1.2, read: 0.16,
    perfectR: 0.64, goodR: 1.16, shuttle: 1.0, tempo: 1.0, aiErrMul: 0.96, netRescue: 0.95, missBase: 0.082,
  },
  mid: {
    key: 'mid', name: '중수', tag: 'B조', short: '중수',
    aiSpeed: 4.55, aiAccel: 12.4, reaction: 0.24, reach: 1.7,
    aimErr: 0.58, smashChance: 0.22, dropChance: 0.32, netAttack: 0.18,
    stamina: 1.0, staminaDrain: 1.0, staminaMax: 85, staminaRegen: 1.15, guide: 0.7, assist: 0.12,
    aggr: 0.55, lineMargin: 0.8, read: 0.42,
    perfectR: 0.5, goodR: 0.96, shuttle: 0.96, tempo: 1.0, aiErrMul: 1.0, netRescue: 0.92, missBase: 0.052,
  },
  pro: {
    key: 'pro', name: '고수', tag: '체전급', short: '고수',
    aiSpeed: 5.05, aiAccel: 15.8, reaction: 0.16, reach: 1.82,
    aimErr: 0.45, smashChance: 0.29, dropChance: 0.28, netAttack: 0.42,
    stamina: 1.15, staminaDrain: 0.85, staminaMax: 102, staminaRegen: 1.45, guide: 0.28, assist: 0.0,
    aggr: 0.85, lineMargin: 0.5, read: 0.72,
    perfectR: 0.38, goodR: 0.8, shuttle: 1.04, tempo: 1.0, aiErrMul: 0.9, netRescue: 0.85, missBase: 0.034,
  },
  /* v1.26 — 4단계 난이도 사다리의 마지막 칸. 전국 자강조(실업·전국대회 상위) 수준:
   *  반응 0.11초 · 코트 구석을 정확히 찌르고 · 높은 공은 거의 다 내려칩니다. */
  elite: {
    key: 'elite', name: '선수', tag: '전국 자강조', short: '선수',
    aiSpeed: 5.35, aiAccel: 18.6, reaction: 0.11, reach: 1.88,
    aimErr: 0.32, smashChance: 0.36, dropChance: 0.24, netAttack: 0.56,
    stamina: 1.3, staminaDrain: 0.72, staminaMax: 120, staminaRegen: 1.75, guide: 0.1, assist: 0.0,
    aggr: 0.95, lineMargin: 0.35, read: 0.9,
    perfectR: 0.32, goodR: 0.72, shuttle: 1.08, tempo: 1.0, aiErrMul: 0.78, netRescue: 0.8, missBase: 0.024,
  },
};

/* v1.26 — AI 난이도 선택에 따른 차등 보상 (승리·패배 골드·EXP 공통 배율).
 *  메뉴에서 난이도를 직접 고르고, 어려운 상대를 이기면 보상이 크게 올라갑니다. */
export const DIFF_ORDER = ['rookie', 'mid', 'pro', 'elite'];
export const DIFF_REWARD = {
  rookie: { mul: 1.0, label: '보상 ×1.0' },
  mid: { mul: 1.4, label: '보상 ×1.4' },
  pro: { mul: 1.85, label: '보상 ×1.85' },
  elite: { mul: 2.35, label: '보상 ×2.35' },
};

/* ---------------- 훈련장 (v1.26) ----------------
 *  골드를 내고 코스에 입장해, 랠리에서 공을 칠 때마다 골드·EXP를 받습니다.
 *  합격 타수(목표)를 채우면 입장료를 돌려받고 완주 보너스까지 받아,
 *  같은 타수를 일반 경기에서 버는 것보다 1.5배 이상 이득이 됩니다.
 *  NORMAL_PER_HIT: 일반 경기에서 타구 1회당 기대 수익(골드·EXP) — 1.5배 기준값.
 */
/* v1.26.1 — 골드 인플레이션 조정(사용자: "골드 너무 많이줘").
 *  한 판(21점 3판 2승) 기대 수입을 초보 90 · 중수 126 · 고수 166 · 선수 210 정도로
 *  낮추고, 스탯 1단계 비용을 90~510골드로 올려 '몇 판 모아서 한 칸' 리듬을 만듭니다.
 *  NORMAL_PER_HIT: 일반 경기 타구 1회당 기대 수익(골드) — 훈련장 1.5배 기준값. */
/* v1.28.36 — 코인 수급 하향(사용자: "코인 적게 주게") + 상자 우선 경제.
 *  일반 경기 타구 1회 기대 수익 3→2골드, 코스 순이익 135→90골드(일반 30타 60의 1.5배).
 *  훈련장 6구질 발사기도 이제 '1타 1G + 콤보당 +1G(최대 5G)' 기준입니다(FEEDER 참고). */
export const NORMAL_PER_HIT = { coin: 1, exp: 5 };
export const TRAINING_MULT = 1.5;
/* v1.28.52 — 훈련장 골드 약 33% 하향: 코스 순이익 90 → 60골드(초보 60−50+50 · 중수 90−60+30 · 고수 120−70+10).
 *  기준값(일반 타구 기대 수익)도 2→1골드로 낮춰 훈련장 우대(1.5배 이상)는 그대로 유지합니다. */
export const TRAINING = [
  {
    key: 'rookie', name: '초보 코스', tag: '기본기', icon: '🌱', aiDiff: 'rookie',
    fee: 50, target: 30, coin: 2, exp: 6, clearCoin: 50, clearExp: 25,
    line: '클리어·리프트를 정확히 — 천천히 오는 공으로 타점을 잡습니다',
  },
  {
    key: 'mid', name: '중수 코스', tag: '랠리', icon: '🌿', aiDiff: 'mid',
    fee: 60, target: 30, coin: 3, exp: 9, clearCoin: 30, clearExp: 45,
    line: '좌우로 흔드는 랠리 — 풋워크로 자리를 잡고 각도 있게 되돌립니다',
  },
  {
    key: 'pro', name: '고수 코스', tag: '실전', icon: '🔥', aiDiff: 'pro',
    fee: 70, target: 30, coin: 4, exp: 12, clearCoin: 10, clearExp: 65,
    line: '스매시·드롭이 섞인 실전 템포 — 수비 자세와 리커버리까지',
  },
];
export function trainingOf(key) { return TRAINING.find((t) => t.key === key) || TRAINING[0]; }

/* 라켓 리치 (v1.7) — 사람이 실제로 라켓을 뻗어 닿는 거리.
 * 이 범위 밖에서는 스와이프해도 타구가 성립하지 않고 헛스윙이 납니다.
 *  stand  : 서서 제자리에서 닿는 거리(손+라켓)
 *  lunge  : 런지·슬라이딩으로 몸을 던졌을 때
 *  bodyY  : 타점 기준 높이(가슴)
 *  low/high: 그 기준에서 아래/위로 라켓이 닿는 한계
 *  netSide: 셔틀콕은 이 z(내 코트 쪽)보다 앞에서만 칠 수 있습니다(오버 더 네트 반칙) */
export const REACH = {
  stand: 1.35,
  lunge: 1.65,
  step: 1.5,
  bodyY: 1.05,
  low: 1.0,
  high: 1.45,
  netSide: 0.02,   // v1.26 — 셔틀은 내 코트 쪽(z<0)에서만 칠 수 있음(오버 더 네트 폴트). 네트 두께만큼만 허용
  buffer: 0.34,
};

/* ---------------- 성장 · 진행 ----------------
 * v1.28.61 — 레벨 경험치 곡선 개편(사용자 승인): 기존 1120 × level^0.585 는 Lv.1→2 가
 *  1,120 EXP 라 초보 기준 12승 이상 걸려 초반 성장이 답답했습니다.
 *  새 곡선 expFor = 120 + 28 × level^1.65 —
 *   · Lv.1→2 = 148(일반 승리 1~2판) · Lv.2→3 = 208 · Lv.5 = 519 · Lv.10 = 1,371
 *   · Lv.20 = 4,045 · Lv.49 = 17,338 · Lv.1→50 총합 ≈ 332,907 EXP
 *  초반은 빠르게 오르고(1~2판에 한 레벨), 뒤로 갈수록 한 레벨의 무게가 커져
 *  하루 7판(≈600~1,000 EXP) 기준 Lv.10 ≈ 1주 · Lv.20 ≈ 1~1.5개월 · Lv.50 ≈ 1년 안팎입니다.
 *  v1.28.61 — 5레벨 마일스톤마다 🔑 열쇠 지급: 5·10·15…45 = 1개, 최고 레벨 50 = 3개. */
/* v1.28.69 — 레벨 MAX 50 → 100 + 쉬운 경험치 곡선(사용자 확정)
 *  expFor = 90 + 18 × level^1.38 → Lv.1→2 108 · Lv.10 522 · Lv.30 2,057 · Lv.50 4,070 · Lv.100 10,448
 *  스킬 해금 레벨(1 · 16 · 30 · 44)은 그대로 유지합니다.
 *  레벨업 보상: coinsFor = 150 + level×40 (Lv.2 230G · Lv.10 550G · Lv.50 2,150G · Lv.100 4,150G)
 *  스킬 조각 2~5장(레벨 구간 비례 · 해금된 스킬 풀에서만) · 5레벨마다 🔑 2개(Lv.100 만렙 🔑 10개)
 *  10레벨 마일스톤 상자: Lv.10 에픽 · Lv.20~30 마스터 · Lv.40~60 선수 · Lv.70~100 레전드 */
export const LEVEL = {
  MAX: 100,
  /* v1.29.24 — 무과금 2년 커브: 계수 18→58 (Lv1→100 누적 438,951→1,394,591 EXP · 하루 10판 ≈ 706일)
   *  v1.29.24 — 2년 실측 보정: 계수 58→64 (Lv1→100 누적 1,537,270 EXP · 하루 10판·승률 50% ≈ 724일) */
  expFor(level) { return Math.round(90 + 64 * Math.pow(Math.max(1, level), 1.38)); },
  coinsFor(level) { return 150 + (level | 0) * 40; },
  keyMilestoneEvery: 5,    // 5레벨마다 🔑 열쇠 마일스톤
  keysFor(level) {
    const lv = Math.max(1, Math.min(LEVEL.MAX, level | 0));
    if (lv === LEVEL.MAX) return 10;
    return lv % LEVEL.keyMilestoneEvery === 0 ? 2 : 0;
  },
  /* 현재 레벨 다음의 🔑 마일스톤 레벨(없으면 0 = 만렙) */
  nextKeyLevel(level) {
    const lv = Math.max(1, Math.min(LEVEL.MAX, level | 0));
    if (lv >= LEVEL.MAX) return 0;
    return Math.min(LEVEL.MAX, Math.ceil((lv + 1) / LEVEL.keyMilestoneEvery) * LEVEL.keyMilestoneEvery);
  },
  /* v1.28.69 — 레벨업 스킬 조각 2~5장(레벨 구간 비례) */
  shardsFor(level) {
    const lv = Math.max(1, Math.min(LEVEL.MAX, level | 0));
    if (lv >= 44) return 5;
    if (lv >= 30) return 4;
    if (lv >= 16) return 3;
    return 2;
  },
  /* v1.28.69 — 10레벨 마일스톤 상자 보상(없으면 null) */
  chestFor(level) {
    const lv = Math.max(1, Math.min(LEVEL.MAX, level | 0));
    if (lv % 10 !== 0) return null;
    if (lv === 10) return 'epic';
    if (lv <= 30) return 'master';
    if (lv <= 60) return 'pro';
    return 'legend';
  },
  tokenEvery: 1,           // 레벨업마다 무료 스탯 포인트
};

/* 성장 단계 — 메뉴·로드맵에서 "지금 어느 단계인지 / 다음 단계까지" 감각을 보여 줍니다. */
export const GROWTH_STAGES = [
  { id: 'rookie', name: '초보', from: 1, to: 9, days: 30, line: '약 1개월 · 기본기를 익히는 시기', color: '#7ecb1e' },
  { id: 'mid', name: '중수', from: 10, to: 23, days: 90, line: '약 3개월 · 랠리가 길어지고 스킬 2종', color: '#2fa8d6' },
  { id: 'pro', name: '고수', from: 24, to: 39, days: 180, line: '약 6개월 · 스매시·수비 완성, 스킬 3종', color: '#d99b1a' },
  { id: 'vet', name: '고인물', from: 40, to: 100, days: 365, line: '약 1년 · 모든 스킬·스탯 풀업', color: '#8a5bd6' },
];
export function growthStage(level) {
  const lv = Math.max(1, level | 0);
  return GROWTH_STAGES.find((s) => lv >= s.from && lv <= s.to) || GROWTH_STAGES[GROWTH_STAGES.length - 1];
}

/* 일일 미션 — 날마다 리셋 */
export const MISSIONS = [
  /* v1.26.1 — 일일 미션 보상도 한 판 보상(90~210)보다 크지 않게 낮췄습니다(하루 4개 합계 150). */
  /* v1.28.52 — 일일 미션 보상 약 28% 하향: 18/15/22/20 → 13/11/16/14 (합 75→54). */
  { id: 'smash', name: '스매시로 3점 뽑기', hint: '아래로 강하게 스와이프', target: 3, coin: 13, icon: '💥' },
  { id: 'rally', name: '8타 이상 랠리 2회', hint: '꾸준히 주고받기', target: 2, coin: 11, icon: '🔁' },
  { id: 'win', name: '시합 2승', hint: '오늘의 승리', target: 2, coin: 16, icon: '🏆' },
  { id: 'perfect', name: 'PERFECT 판정 12회', hint: '타이밍 정확히', target: 12, coin: 14, icon: '🎯' },
];

/* 업적 — 한 번 달성하면 영구 */
export const ACHIEVEMENTS = [
  { id: 'firstWin', name: '첫 승리', desc: '시합에서 처음 이겼다', coin: 50, icon: '🥇', check: (s) => s.record.wins >= 1 },
  { id: 'streak3', name: '3연승', desc: '3시합 연속 승리', coin: 100, icon: '🔥', check: (s) => (s.profile.bestStreak || 0) >= 3 },
  { id: 'rally15', name: '15타 랠리', desc: '한 랠리에서 15번 주고받기', coin: 75, icon: '🔁', check: (s) => (s.record.bestRally || 0) >= 15 },
  { id: 'smash50', name: '스매시 50회', desc: '스매시 누적 50회', coin: 75, icon: '💥', check: (s) => (s.profile.smashes || 0) >= 50 },
  { id: 'rival3', name: '도장 3개', desc: '라이벌 3명 격파', coin: 150, icon: '🎖', check: (s) => (s.rivals.cleared || []).length >= 3 },
  { id: 'codex50', name: '수집가', desc: '파츠 도감 50% 달성', coin: 125, icon: '🧩', check: (s, pct) => pct >= 50 },
  { id: 'level5', name: '레벨 5', desc: '선수 레벨 5 달성', coin: 100, icon: '⭐', check: (s) => (s.profile.level || 1) >= 5 },
];

/* 도장깨기 라이벌 사다리 — 순서대로 격파하면 다음 상대 해금 */
export const RIVALS = [
  { id: 'r1', name: '망포 체육관 신입', tag: 'D조 · 입문', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 25, line: '클리어만 올려 주는 순한 상대' },
  { id: 'r2', name: '철벽 수비수', tag: 'C조 · 수비', emoji: '🛡', style: 'defender', diff: 'mid', reward: 40, line: '코트를 넓게 쓰는 랠리형' },
  { id: 'r3', name: '네트 앞 장인', tag: 'C조 · 속공', emoji: '🎯', style: 'netter', diff: 'mid', reward: 55, line: '헤어핀과 푸시로 앞쪽을 흔든다' },
  { id: 'r4', name: '파워 스매셔', tag: 'B조 · 공격', emoji: '⚡', style: 'attacker', diff: 'mid', reward: 70, line: '높게 뜨면 반드시 내려친다' },
  { id: 'r5', name: '올라운드 에이스', tag: 'A조 · 종합', emoji: '🏅', style: 'allround', diff: 'mid', reward: 85, line: '빈 곳만 정확히 찌른다' },
  { id: 'r6', name: '체전급 챔피언', tag: '체전급 · 최종', emoji: '👑', style: 'allround', diff: 'pro', reward: 125, line: '이 게임의 마지막 관문' },
];

/* 시그니처 기술 — 레벨/코인으로 해금, 경기 중 버튼·피버로 발동 */
export const TECHNIQUES = [
  {
    id: 'netkill', name: '네트 킬', icon: '🎯', level: 1, cost: 0, cd: 7,
    desc: '네트 앞에서 셔틀을 아래로 찍어 내리는 킬 샷', tip: '네트 앞 낮은 공에서 발동',
  },
  {
    id: 'cutsmash', name: '대각 컷 스매시', icon: '⚡', level: 2, cost: 280, cd: 9,
    desc: '몸을 비틀어 반대 코트 대각으로 꽂는 컷 스매시', tip: '높은 공에서 발동',
  },
  {
    id: 'backhand', name: '기습 백핸드 드라이브', icon: '🌀', level: 3, cost: 420, cd: 9,
    desc: '손목 스냅으로 빈 코트에 꽂는 빠른 플랫 드라이브', tip: '어느 높이에서나 발동',
  },
  {
    id: 'fake', name: '페이크 드롭', icon: '🎭', level: 4, cost: 560, cd: 10,
    desc: '스매시 자세로 속인 뒤 살짝 떨어뜨리는 페이크', tip: '상대 타이밍을 뺏는다',
  },
];

/* 여기서부터 v1.28.2 — 스킬 해금 티어를 1년 커브에 맞춰 다시 잡았습니다.
 * 티어(플레이어 레벨) 해금: 질풍스텝 Lv.1 → 불꽃스매시 Lv.16 → 철벽수비 Lv.30 → 시간정지 Lv.44
 *  · 3개월(Lv.20)에 2종, 6개월(Lv.34)에 3종, 1년(Lv.44~50)에 4종 해금 — 위 LEVEL 곡선 기준.
 *  · SP 투자 비용도 레벨마다 올라(Lv.1→2: 1SP … Lv.4→5: 4SP, 스킬당 10SP) 네 스킬을 모두
 *    만렙으로 올리려면 40SP — 대략 9~10개월치 레벨업이 필요합니다.
 *  · cast: 버튼을 누른 뒤 실제 발동까지의 시전 시간(초) — 시전 중에도 이동은 그대로 가능합니다
 *  · dur(lv): 효과 지속 시간(초) · cd(lv): 쿨타임(초) */
export const SKILLS = [
  {
    id: 'gale_step', name: '질풍스텝', icon: '🌪️', unlockLevel: 1, color: '#1fa88c', flash: '#b8fff0',
    cast: 0.45,
    desc: '발밑에 바람이 솟아 이동 속도·가속이 크게 올라 코트를 빠르게 덮습니다',
    dur: (lv) => 3.5 + (lv - 1) * 0.375,          // 3.5 → 5.0초
    cd: (lv) => 12 - (lv - 1) * 0.75,              // 12 → 9초
    speed: (lv) => 1.35 + (lv - 1) * 0.05,         // 이동 속도 ×1.35 → ×1.55
    info: (lv) => '이동속도 ×' + (1.35 + (lv - 1) * 0.05).toFixed(2) + ' · ' + (3.5 + (lv - 1) * 0.375).toFixed(1) + '초',
  },
  {
    id: 'flame_smash', name: '불꽃스매시', icon: '🔥', unlockLevel: 16, color: '#e0562f', flash: '#ffb37a',
    cast: 0.5,
    desc: '라켓에 불꽃이 붙어 다음 공격 타구(스매시·드라이브)가 초고속 불꽃 궤적과 폭발로 터집니다',
    dur: (lv) => 6 + (lv - 1) * 0.5,               // 버프 유지 6.0 → 8.0초
    cd: (lv) => 15 - (lv - 1) * 1.0,               // 15 → 11초
    power: (lv) => 1.28 + (lv - 1) * 0.05,         // 타구 위력 ×1.28 → ×1.48
    info: (lv) => '공격 타구 위력 ×' + (1.28 + (lv - 1) * 0.05).toFixed(2) + ' · ' + (6 + (lv - 1) * 0.5).toFixed(1) + '초 유지',
  },
  {
    id: 'iron_defense', name: '철벽수비', icon: '🛡️', unlockLevel: 30, color: '#d99b1a', flash: '#ffe9a8',
    cast: 0.5,
    desc: '황금 방패 오라가 감싸며 강한 스매시·코트 구석 공도 자동으로 추적해 안정적으로 리턴합니다',
    dur: (lv) => 3.0 + (lv - 1) * 0.375,           // 3.0 → 4.5초
    cd: (lv) => 16 - (lv - 1) * 1.0,               // 16 → 12초
    speed: (lv) => 1.16 + (lv - 1) * 0.02,         // 자동 커버 이동 배율
    info: (lv) => '자동 수비 ' + (3.0 + (lv - 1) * 0.375).toFixed(1) + '초 · 강스매시·구석 공 커버',
  },
  {
    id: 'time_freeze', name: '시간정지', icon: '⏱️', unlockLevel: 44, color: '#5f6dff', flash: '#b3bcff',
    cast: 0.55,
    desc: '상대 이동·반응과 셔틀콕 비행을 0.35배 슬로우 모션으로 늦춥니다 (내 이동은 정상)',
    dur: (lv) => 2.2 + (lv - 1) * 0.3,             // 2.2 → 3.4초
    cd: (lv) => 20 - (lv - 1) * 1.25,              // 20 → 15초
    info: (lv) => '0.35배 감속 ' + (2.2 + (lv - 1) * 0.3).toFixed(1) + '초',
  },
];
export const SKILL_MAX = 5;
export const SKILL_SLOW = 0.35;   // 시간정지 슬로우 배율
/* v1.28.2 — 스킬 강화 1회 비용(SP) = 현재 스킬 레벨 (1·2·3·4 → 스킬당 10SP). */
export function skillUpCost(lv) { return Math.max(1, Math.min(4, lv | 0)); }
export function skillDef(id) { return SKILLS.find((s) => s.id === id) || null; }

/* 내 배드민턴 DNA — 플레이 성향 칭호 */
export const DNA_TITLES = [
  { id: 'bomber', name: '폭격기 스매셔', desc: '스매시 비율이 압도적인 공격 성향', color: '#ff8a2f' },
  { id: 'netking', name: '네트 앞 지배자', desc: '드롭·헤어핀으로 앞쪽을 장악', color: '#7fd8ff' },
  { id: 'wall', name: '철벽 수비수', desc: '클리어·리프트로 랠리를 버티는 수비형', color: '#8fe36a' },
  { id: 'engine', name: '드라이브 엔진', desc: '플랫 드라이브로 템포를 올리는 스타일', color: '#c6f24e' },
  { id: 'allround', name: '올라운드 지휘관', desc: '코스를 고루 쓰는 균형형', color: '#ffc24b' },
];

/* ---------------- 라켓 진화 (v1.8) ----------------
 * 일반 → 레어 → 에픽 → 마스터. 코인으로 승급하면
 *  · 헤드 주변 오라가 커지고 겹(이중 링·결정)이 붙습니다
 *  · 타구음에 단계별 배음이 얹힙니다
 *  · 스매시·점프 스매시 각도/구속이 실제로 조금씩 세집니다(angle: 내리꽂는 각 추가 도, speed: 구속 배율)
 * 내장 스킨(프레임·거트·그립·스텐실·참·효과)은 그대로 두고 진화 단계만 위에 얹힙니다.
 */
export const EVOLVE = [
  { id: 'normal', name: '일반', color: '#9aa6b0', cost: 0, aura: 1.0, rings: 1, sound: 0, angle: 0, speed: 1.0, glow: 0.16, note: '기본 라켓 · 오라 없음' },
  { id: 'rare', name: '레어', color: '#4aa3ff', cost: 3600, aura: 1.22, rings: 2, sound: 1, angle: 1.4, speed: 1.03, glow: 0.26, note: '파란 오라 · 맑은 타구음 · 스매시 각 +1.4°' },
  { id: 'epic', name: '에픽', color: '#a678ff', cost: 10400, aura: 1.42, rings: 3, sound: 2, angle: 2.8, speed: 1.06, glow: 0.34, note: '보랏빛 이중 오라·결정 · 묵직한 타구음 · 각 +2.8°' },
  { id: 'master', name: '마스터', color: '#f2c14e', cost: 26000, aura: 1.62, rings: 4, sound: 3, angle: 4.2, speed: 1.09, glow: 0.44, note: '금빛 결정 오라 · 날카로운 타구음 · 각 +4.2° · 구속 +9%' },
];
export function evoStage(n) {
  return EVOLVE[Math.max(0, Math.min(EVOLVE.length - 1, n | 0))];
}

/* ---------------- 전술 스킬 3칸 (v1.8) ----------------
 * 성장 화면을 복잡하게 만들지 않도록 3칸만 1~5레벨 원탭 강화합니다.
 *  · 점프 스매시 강화   : 체공 스매시 각도가 더 가팔라지고 구속이 오릅니다
 *  · 슬라이딩 수비 리치 : 풀푸시 슬라이딩 거리/유지 시간이 늘어 더 먼 공에 몸이 닿습니다
 *                         (라켓 판정 반경 자체는 v1.7 규칙 그대로 — 서서 1.35 / 런지 1.5 / 슬라이딩 1.65m)
 *  · 크로스 헤어핀 각도 : 네트 앞 대각 헤어핀의 벌림 각도가 커지고 실수가 줄어듭니다
 */
export const TACTICS = [
  {
    id: 'jumpSmash', name: '점프 스매시 강화', short: '점프 스매시', icon: '⚡', color: '#ff8a2f',
    base: 1520, step: 1040,
    desc: (lv) => '각 +' + (lv * 0.9).toFixed(1) + '° · 구속 +' + (lv * 1.2).toFixed(1) + '%',
  },
  {
    id: 'slideReach', name: '슬라이딩 수비 리치', short: '슬라이딩 리치', icon: '🧤', color: '#4aa3ff',
    base: 1360, step: 960,
    desc: (lv) => '슬라이딩 거리 +' + (lv * 7) + '% · 유지 +' + (lv * 6) + '%',
  },
  {
    id: 'crossHairpin', name: '크로스 헤어핀 각도', short: '크로스 헤어핀', icon: '✂️', color: '#a678ff',
    base: 1440, step: 1000,
    desc: (lv) => '대각 벌림 +' + (lv * 0.1).toFixed(1) + 'm · 실수 -' + (lv * 8) + '%',
  },
];
export const TACTIC_MAX = 5;
export function tacticCost(id, lv) {
  const t = TACTICS.find((x) => x.id === id);
  if (!t) return 0;
  if (lv >= TACTIC_MAX) return 0;
  return Math.round((t.base + t.step * lv) / 10) * 10;
}

/* ---------------- 급수 · 경기장 (v1.8) ----------------
 * 시합 포인트가 쌓이면 승급전이 열리고, 이기면 급수·칭호·유니폼·경기장 무대가 함께 올라갑니다.
 *  need: 승급전이 열리는 데 필요한 시합 포인트 (일반 시합 승 +3 · 패 +1)
 *  court: court.js 의 무대 단계 키
 *  kit: 내 유니폼 색 (급수마다 바뀝니다)
 */
/* v1.15 — 급수마다 '무엇이 해금되는지'를 미리 보여 주기 위한 이름표.
 *  courtName: 경기장 무대 / kitName: 유니폼 컬러 / auraName: 라켓·코트 오라 색
 *  perks: 승급 시 실제로 바뀌는 것들 (UI 미리보기·승급 축하 카드에 그대로 사용) */
export const RANKS = [
  {
    id: 'd', name: 'D조', title: '동네 체육관 새내기', need: 9, court: 'school', diff: 'rookie', reward: 260, color: '#9aa6b0',
    tag: '동네 D조', courtName: '학교 체육관', kitName: '블루', auraName: '실버 오라',
    kit: { shirt: 0x18a4f0, shorts: 0x1a2d5a, accent: 0xb4f034, shoe: 0xf4f8ff, hair: 0x24262b },
    perks: ['학교 체육관', '블루 유니폼', '스탯 포인트 +1'],
  },
  {
    id: 'c', name: 'C조', title: '지역 리그 유망주', need: 12, court: 'local', diff: 'mid', reward: 480, color: '#7fd8ff',
    tag: '지역 리그', courtName: '지역 리그 무대', kitName: '코발트', auraName: '하늘 오라',
    kit: { shirt: 0x0b7ad6, shorts: 0x16294f, accent: 0xc7ff4f, shoe: 0xf4f8ff, hair: 0x24262b },
    perks: ['지역 리그 무대', '코발트 유니폼', '스탯 포인트 +1'],
  },
  {
    id: 'b', name: 'B조', title: '시 대표 선수', need: 15, court: 'national', diff: 'mid', reward: 760, color: '#8fe36a',
    tag: '시 대표', courtName: '전국 대회 무대', kitName: '딥네이비 + 골드', auraName: '라임 오라',
    kit: { shirt: 0x123f7a, shorts: 0x101a2c, accent: 0xffc24b, shoe: 0xeef3f6, hair: 0x1b1410 },
    perks: ['전국 대회 무대', '딥네이비 유니폼', '스탯 포인트 +1'],
  },
  {
    id: 'a', name: 'A조', title: '전국 8강', need: 18, court: 'arena', diff: 'pro', reward: 1100, color: '#ffc24b',
    tag: '전국 무대', courtName: '아레나 나이트', kitName: '레드 + 골드', auraName: '골드 오라',
    kit: { shirt: 0x8c1f2e, shorts: 0x14141c, accent: 0xffd84a, shoe: 0xf6f7f4, hair: 0x171210 },
    perks: ['아레나 나이트 무대', '레드 유니폼', '스탯 포인트 +1'],
  },
  {
    id: 's', name: '자강조', title: '전국 자강조', need: 21, court: 'champ', diff: 'elite', reward: 0, color: '#f2c14e',
    tag: '전국 자강조', courtName: '체전 결승', kitName: '에메랄드 + 골드', auraName: '챔피언 오라',
    kit: { shirt: 0x0f4a3c, shorts: 0x0d1512, accent: 0xf2c14e, shoe: 0xf6f7f4, hair: 0x141010 },
    perks: ['체전 결승 무대', '에메랄드 유니폼', '스탯 포인트 +1'],
  },
];
/* v1.26.2 — 코트 스킨(배경 테마). 사용자가 메뉴에서 바로 바꿔 끼우는 경기장입니다.
 *  id: court.js 의 스킨 키 / swatch: 선택 칩 배경 그라데이션 / tag: 배지 문구
 *  v1.28.66 — 코트 영구 해금: 실내 체육관은 기본 무료, 해변 코트·나이트 네온은 🔑 열쇠 10개로 영구 해금.
 *  (사용자 확정: "코트 3개인데 난 열쇠 10개로 살수있게 어때.") cost = 0 이면 처음부터 보유. */
export const COURT_KEY_COST = 10;
export const COURT_SKINS = [
  {
    id: 'gym', name: '실내 체육관', short: '체육관', tag: '기본', icon: '🏟', cost: 0,
    desc: '학교·리그·아레나 무대로 급수에 따라 바뀌는 실내 코트',
    swatch: 'linear-gradient(160deg,#1d7d52,#8fc7dd)',
  },
  {
    id: 'beach', name: '해변 코트', short: '해변', tag: '🔑 10', icon: '🏖', cost: COURT_KEY_COST,
    desc: '맑은 하늘·반짝이는 바다·야자수와 해변 관중 — 햇살 아래 랠리',
    swatch: 'linear-gradient(160deg,#2fa8b8,#f4e2b4)',
  },
  {
    id: 'neon', name: '나이트 네온', short: '네온', tag: '🔑 10', icon: '🌃', cost: COURT_KEY_COST,
    desc: '도시 야경 루프탑 — 시안·마젠타·라임 네온 라인이 빛나는 어두운 코트',
    swatch: 'linear-gradient(160deg,#0b1230,#7a3cff)',
  },
  /* v1.28.76 — 새 코트 아레나 2종 (3 → 5종): 선셋 루프탑 · 스프링 블로섬 (둘 다 🔑 10 영구 해금) */
  {
    id: 'sunset', name: '선셋 루프탑', short: '선셋', tag: '🔑 10', icon: '🌇', cost: COURT_KEY_COST,
    desc: '노을 지는 도시 루프탑 — 웜 오렌지·딥틸 코트에 석양 반사가 번지는 저녁 경기',
    swatch: 'linear-gradient(160deg,#c8642c,#0f6469)',
  },
  {
    id: 'blossom', name: '스프링 블로섬', short: '블로섬', tag: '🔑 10', icon: '🌸', cost: COURT_KEY_COST,
    desc: '맑은 봄 하늘 아래 벚꽃잎이 흩날리는 산뜻한 세이지·크림 코트',
    swatch: 'linear-gradient(160deg,#8fbf9c,#fbf5e6)',
  },
  /* v1.29.27 — 🌌 다크 아레나(프로 대회 조명) — 무료 기본 선택(잠금 없음 · 열쇠 0) */
  {
    id: 'dark', name: '다크 아레나', short: '다크 아레나', tag: '무료', icon: '🌌', cost: 0,
    desc: '어두운 대회장에 핀조명이 꽂히는 블루·그린 투톤 코트 — LED 보드에 선명한 라인',
    swatch: 'linear-gradient(160deg,#0a1430,#12a678)',
  },
];
export const COURT_SKIN_IDS = COURT_SKINS.map((s) => s.id);
export function courtSkinOf(id) { return COURT_SKINS.find((s) => s.id === id) || null; }
export function courtCostOf(id) { const c = courtSkinOf(id); return c ? (c.cost || 0) : 0; }
/* 급수 승급 시 함께 오르는 '보이는' 것들 — 승급 미리보기에서 한 줄로 보여 줍니다 */export function rankUnlocks(next) {
  if (!next) return [];
  return [
    { icon: '🏟', label: next.courtName || '새 무대', kind: '무대' },
    { icon: '👕', label: (next.kitName || '새') + ' 유니폼', kind: '유니폼' },
    { icon: '🏅', label: '칭호 · ' + next.title, kind: '칭호' },
    { icon: '⭐', label: '스탯 포인트 +1', kind: '성장' },
    { icon: '✨', label: next.auraName || '급수 오라', kind: '오라' },
    { icon: '🪙', label: '코인 +' + (next.reward || 0), kind: '보상' },
  ];
}
export const PROMO_POINTS = { win: 3, lose: 1, failPenalty: 3 };
export function rankOf(i) { return RANKS[Math.max(0, Math.min(RANKS.length - 1, i | 0))]; }

/* v1.26 — 한눈에 보이는 승급 로드맵.
 *  각 칸은 급수 · 그 급수에 해당하는 AI 난이도 · 남은 시합 포인트 · 승급 보상을 함께 돌려줍니다.
 *  (메뉴 첫 화면의 로드맵 레일이 이 값을 그대로 그립니다) */
export function roadmapSteps(tier) {
  const t = Math.max(0, Math.min(RANKS.length - 1, tier | 0));
  return RANKS.map((r, i) => {
    const d = DIFF[r.diff] || DIFF.mid;
    return {
      id: r.id, name: r.name, title: r.title, tag: r.tag, color: r.color,
      stage: i, aiKey: d.key, aiName: d.name, aiPace: d.aiSpeed, aiReact: d.reaction,
      needIn: r.need, reward: r.reward, courtName: r.courtName, perks: r.perks || [],
      done: i < t, current: i === t, ahead: i > t,
      mul: (DIFF_REWARD[d.key] || { mul: 1 }).mul,
    };
  });
}

/* 스탯 */
export const STAT = { MIN: 5, MAX: 20, BASE: 5 };
/* v1.28.36 — 스와이프 조준 정확도(기술): 플레이어 레벨이 오를수록 '그은 곳에 그대로 꽂힐 확률'이 오릅니다.
 *  Lv.1(입문) 58% → Lv.9(초보 끝) 76% → Lv.10(중수) 79% → Lv.20 89% → Lv.40(고인물) 95% → Lv.50 96%.
 *  빗나갈 때의 산포 폭도 (1 − 정확도)에 비례해 함께 줄어듭니다(아웃 폭은 코트 안으로 제한). */
export function aimAccuracy(level) {
  const lv = Math.max(1, Math.min(LEVEL.MAX, level | 0 || 1));
  return Math.min(0.96, 0.58 + 0.38 * (1 - Math.exp(-(lv - 1) / 12)));
}
export const STAT_INFO = {
  stamina: { name: '체력', sub: 'STAMINA', color: '#3ee08b', desc: '게이지 소모 ↓ · 세트 간 회복 ↑' },
  speed: { name: '스피드', sub: 'SPEED', color: '#4aa3ff', desc: '풋워크 이동 속도 · 리치 ↑' },
  power: { name: '파워', sub: 'POWER', color: '#ff8a2f', desc: '스매시 속도 · 클리어 깊이 ↑' },
};

/* v1.28.2 — 스탯 강화 비용을 1년 커브에 맞춰 재설계(사용자: "1년 정도 열심히 해야 모든 걸 다").
 *  비용 = 250 + 100×n² (n = 현재 레벨 − 5).  한 스탯 만렙(5→20)까지 약 10.7만 골드,
 *  세 스탯 합계 약 32만 골드 — 하루 7판(≈1,000골드) 기준 1년차에 세 스탯을 거의 다 채웁니다.
 *  초반엔 250골드(두 판)라 손맛이 있고, 뒤로 갈수록 한 칸의 무게가 커집니다. */
export function statCost(level) {
  const n = Math.max(0, level - STAT.MIN);
  /* v1.29.24 — 무과금 2년 커브: 250+100n² → 250+120n²(1+0.4n) (한 스탯 105,250→654,750 · 3스탯 315,750→1,964,250G)
   *  v1.29.24 — 2년 실측 보정: 250+160n²(1+0.47n) (한 스탯 995,230 · 3스탯 2,985,690G · 하루 10판·승률 50% ≈ 739일) */
  return Math.round(250 + 160 * n * n * (1 + 0.47 * n));
}

export function fx(s) {
  const lv = (k) => Math.max(STAT.MIN, Math.min(STAT.MAX, s[k] | 0));
  const sta = lv('stamina'), spd = lv('speed'), pow = lv('power');
  return {
    /* v1.28.66 — 체력 밸런스 조정(사용자 피드백: 기존 92→152 체력량이 너무 많아 체력 강화 체감이 약함)
     *  max 52 + sta×3 (기본 sta5 = 67 · 만렙 sta20 = 112) · drain 1.25 − sta×0.032 (sta5 = 1.09 · sta20 = 0.61).
     *  → 같은 시간 랠리에서 게이지가 눈에 보이게 줄고, 체력 한 칸마다 최대치 +3·소모 −3.2% 체감이 살아납니다. */
    /* v1.28.67 — 실전형 체력 밸런스(사용자 확정: "실전형 체력올리는게 의미가있게") — main.js 소모·회복도 함께 상향
     *  sta5: max 67 · drain 1.09 · regen 0.95/s · 득점 회복 6.5 · sta20: max 112 · drain 0.61 · regen 2.3/s · 득점 회복 14
     *  → 12타 랠리 뒤 sta5 ≈ 30~40% · sta20 ≥ 75% 유지(체력 투자 가치) */
    staminaMax: 52 + sta * 3,          // 67 → 112
    staminaDrain: 1.25 - sta * 0.032,  // 1.09 → 0.61
    staminaRegen: 0.5 + sta * 0.09,    // 0.95 → 2.3
    staminaRecover: 4 + sta * 0.5,     // v1.28.67 — 득점 직후 회복: 6.5 → 14
    setRecover: 0.3 + sta * 0.021,    // 세트 간 회복률 0.4 → 0.72
    /* v1.28.61 — 초반 이동 속도 상향(사용자: "처음 스피드 좀 답답한데"): 3.45 + spd×0.135 →
     *  4.05 + spd×0.115. spd 5(기본) 4.13 → 4.63 m/s(+12%) · spd 20(만렙) 6.15 → 6.35 m/s(+3%).
     *  스피드 강화 성장 폭(4.63 → 6.35, +37%)은 그대로 유지합니다. */
    moveSpeed: 4.05 + spd * 0.115,    // 4.625 → 6.35
    reach: 1.4 + spd * 0.023,         // 1.51 → 1.86
    reachSpeed: 0.9 + spd * 0.02,
    smashSpeed: 44 + pow * 2.45,      // 56 → 93
    smashAngle: 7 + pow * 0.62,       // 내리꽂는 각
    clearDepth: 5.15 + pow * 0.075,   // 5.5 → 6.65
    dropTouch: 0.5 + pow * 0.012,
  };
}

/* 코인 보상 */
/* v1.26.1 — 경기 보상 하향. 이전 값(rally 8 · point 5 · winner 18 · matchWin 150 …)은
 *  21점 한 판에 500~700골드가 들어와 스탯이 두세 판 만에 만렙이 됐습니다.
 *  이제 한 판(초보 기준) ≈ 90골드, 난이도 배율을 곱해도 90~210골드입니다. */
export const REWARD = {
  /* v1.28.52 — 골드 수급 한 단계 더 축소(사용자: "그리고 골드 적게 주자"): 승리 25→18 · 패배 12→8 ·
   *  포기 5→3 · 세트승 8→6 · 위너 2→1 (포인트·퍼펙트·랠리 1G 는 최소 단위라 유지). */
  rally: 1,
  point: 1,
  perfect: 1,
  winner: 1,
  setWin: 6,
  matchWin: 18,
  matchLose: 8,
  quit: 3,
  start: 300, // v1.28.36 — 첫 시작 코인 420→300: 스탯 1칸(250) 또는 일반 상자(40) 여유
};

/* ============================================================
 * v1.29.24 — 💰 전 파츠 가격표 통일 (승우 님 확정: "일반 1000 / 고급 2000 / 레어 5000 / 에픽 10000 / 레전드 20000" + "ㄱㄴ당고")
 *   · 등급(등급키 n·a·r·e·l) 하나에 골드 가격 하나만 씁니다 — PARTS 각 줄의 가격 · 오늘의 상점 골드 가격 ·
 *     라켓 바디(등급 BODY_RARITY) · 획득 안내(SKIN_HOWTO)가 모두 이 표 하나를 따릅니다.
 *   · 기본 제공(무료) 파츠는 0G 그대로 유지합니다.
 *   · 히든(h)은 판매하지 않고 상자 전용이라 가격 안내도 없습니다(표에는 레전드와 같은 20,000G 로만 둡니다).
 * ============================================================ */
export const PART_PRICE_BY_GRADE = { c: 1000, n: 1000, a: 2000, r: 5000, e: 10000, l: 20000, h: 20000 };
export function partPriceOfGrade(rarity) { return PART_PRICE_BY_GRADE[rarity] != null ? PART_PRICE_BY_GRADE[rarity] : PART_PRICE_BY_GRADE.n; }

/* ---------------- 라켓 바디 (실제 규격 675mm) ---------------- */
export const BODIES = {
  power77: { id: 'power77', name: '파워 77', note: '헤드헤비 · 공격형', price: 0, rx: 0.0955, ry: 0.1205, hoop: 0.0104, shaftR: 0.0036, shaftLen: 0.236, gripLen: 0.198, gripR: 0.0136, tJoint: 0.024 },
  aero:    { id: 'aero', name: '스피드 에어로', note: '초경량 · 드라이브형', price: 5000, rx: 0.0945, ry: 0.119, hoop: 0.0092, shaftR: 0.0034, shaftLen: 0.241, gripLen: 0.196, gripR: 0.0132, tJoint: 0.018 },
  control: { id: 'control', name: '컨트롤 아크', note: '올라운드 · 밸런스형', price: 5000, rx: 0.0950, ry: 0.120, hoop: 0.0099, shaftR: 0.0035, shaftLen: 0.231, gripLen: 0.204, gripR: 0.0135, tJoint: 0.021 },
  smash:   { id: 'smash', name: '스매시 맥스', note: '콤팩트 헤드 · 극공격', price: 10000, rx: 0.0925, ry: 0.118, hoop: 0.0112, shaftR: 0.0038, shaftLen: 0.245, gripLen: 0.194, gripR: 0.0139, tJoint: 0.028 },
};

/* ---------------- 파츠 (자체 내장 스킨 카탈로그) ----------------
 * [id, 이름, 색, 색2, 가격, 등급]  c/n=일반 1,000 · a=고급 2,000 · r=레어 5,000 · e=에픽 10,000 · l=레전드 20,000 (기본 제공 0G)
 * v1.29.24 — 가격은 PART_PRICE_BY_GRADE 와 1:1 (등급별 통일 가격표)
 */
export const PARTS = {
  frame: [
    ['matte', '매트 블랙', '#23272b', '', 0, 'c'],
    ['carbon', '스텔스 카본', '#3e4a55', '', 5000, 'r'],
    ['white', '아크 화이트', '#eef2f4', '', 5000, 'r'],
    ['navy', '로열 네이비', '#22409f', '', 10000, 'e'],
    ['red', '파이어 레드', '#e0433c', '', 10000, 'e'],
    ['onyx', '오닉스 티타늄', '#1b1f26', '', 20000, 'l'],
    ['gold', '챔피언 골드', '#e6b53c', '', 20000, 'l'],
    ['ice', '글레이셔 블루', '#8fc9e6', '', 10000, 'e'],
    ['emerald', '에메랄드 티탄', '#1f9d78', '', 10000, 'e'],
    ['violet', '미드나잇 바이올렛', '#4a3aa8', '', 10000, 'e'],
    ['rose', '로즈 쿼츠', '#d97d95', '', 10000, 'e'],
    ['teal', '딥 틸 티탄', '#11697a', '', 20000, 'l'],
    ['copper', '코퍼 브론즈', '#a8653a', '', 10000, 'e'],
    ['silver', '매트 실버', '#b7bec6', '', 10000, 'e'],
    ['celestia', '셀레스티얼 오팔', '#3c3f8e', '', 20000, 'l'],
    /* 포레스트 카본 — 짙은 숲빛 무광 카본(레어) */
    ['forest', '포레스트 카본', '#1e4d3b', '', 5000, 'r'],
    /* 코발트 카본 — 짙은 코발트 무광 카본(에픽) */
    ['cobalt_carbon', '코발트 카본', '#1e4fa3', '', 10000, 'e'],
    /* 크림슨 카본 — 짙은 크림슨 무광 카본(에픽) */
    ['crimson_carbon', '크림슨 카본', '#9e1f24', '', 10000, 'e'],
    /* v1.28.62 — 스카이 블루: 맑은 하늘빛 메탈 프레임(에픽 · 스카이 클라우드 스킨) */
    ['sky', '스카이 블루', '#4fa8e8', '', 10000, 'e'],
  ],
  string: [
    ['lime', '형광 라임', '#c6f24e', '', 0, 'c'],
    ['white', '화이트', '#f3f7ef', '', 1000, 'c'],
    ['gold', '골드', '#f2c14e', '', 5000, 'r'],
    ['cobalt', '코발트 블루', '#3f7cf2', '', 5000, 'r'],
    ['pink', '핑크', '#ff7fb0', '', 5000, 'r'],
    ['crimson', '크림슨', '#d63c3c', '', 5000, 'r'],
    ['black', '미드나잇 블랙', '#2b3036', '', 5000, 'r'],
    ['ice', '아이스 블루', '#a9e8ff', '', 5000, 'r'],
    ['violet', '바이올렛', '#8f7bf2', '', 5000, 'r'],
    ['emerald', '에메랄드', '#2fd6a5', '', 5000, 'r'],
    ['aqua', '아쿠아', '#7ff0e6', '', 5000, 'r'],
    ['copper', '코퍼', '#e08a4a', '', 5000, 'r'],
    /* 티타늄 그레이 — 메탈릭 은회색 고반발 거트(레어) */
    ['titanium', '티타늄 그레이', '#b9c2cc', '', 5000, 'r'],
    /* 네온 오렌지 — 다크·메탈 프레임과 대비가 큰 형광 오렌지 고반발 거트(레어) */
    ['orange', '네온 오렌지', '#ff7a1a', '', 5000, 'r'],
    ['starlight', '스타라이트 프리즘', '#dbe6ff', '', 20000, 'l'],
    /* 에메랄드 나노 — 짙은 에메랄드 고반발 나노 거트(레어) */
    ['emerald_nano', '에메랄드 나노', '#28b884', '', 5000, 'r'],
    /* v1.28.62 — 클라우드 화이트: 구름처럼 밝은 화이트 스카이 거트(레어 · 스카이 클라우드 스킨) */
    ['cloud', '클라우드 화이트', '#eaf7ff', '', 5000, 'r'],
  ],
  grip: [
    ['black', '블랙', '#1d2124', '', 0, 'c'],
    ['neon', '네온 라임', '#c6f24e', '', 1000, 'c'],
    ['mint', '파스텔 민트', '#a8e6cf', '', 1000, 'c'],
    ['coral', '코랄 핑크', '#ff9a8b', '', 5000, 'r'],
    ['purple', '퍼플', '#8f7bf2', '', 5000, 'r'],
    ['towel', '타월 베이지', '#d9c6a5', '', 10000, 'e'],
    ['twotone', '투톤 네온', '#c6f24e', '#20252b', 10000, 'e'],
    ['gold', '골드', '#e8b93f', '', 5000, 'r'],
    ['crimson', '크림슨', '#c9302c', '', 5000, 'r'],
    ['ice', '아이스 블루', '#a9e8ff', '', 5000, 'r'],
    ['emerald', '에메랄드', '#2fbf92', '', 5000, 'r'],
    ['violet', '바이올렛', '#6f55d6', '', 10000, 'e'],
    ['rose', '로즈 핑크', '#ffb0c6', '', 5000, 'r'],
    ['white', '아크 화이트', '#eef2f4', '', 1000, 'c'],
    ['sunset', '선셋 오렌지', '#ff8a5c', '', 5000, 'r'],
    ['aqua', '아쿠아', '#63e0d6', '', 5000, 'r'],
    ['copper', '코퍼', '#b97247', '', 5000, 'r'],
    ['royalaurora', '로열 오로라', '#4b45b5', '', 20000, 'l'],
    ['neon2tone', '네온 투톤', '#c6f24e', '#20252b', 5000, 'r'],
    /* 민트 쿠션 — 말랑한 민트 논슬립 오버그립(레어 · 타월 결) */
    ['mintcushion', '민트 쿠션', '#7fe3c4', '', 5000, 'r'],
    /* 코발트 타월 — 딥 코발트 타월 오버그립(레어) */
    ['cobalt_towel', '코발트 타월', '#2356b8', '', 5000, 'r'],
    /* 크림슨 타월 — 딥 크림슨 타월 오버그립 #8e1e23(레어) */
    ['crimson_towel', '크림슨 타월', '#8e1e23', '', 5000, 'r'],
    /* 에메랄드 타월 — 딥 에메랄드 타월 오버그립 #17684a(레어) */
    ['emerald_towel', '에메랄드 타월', '#17684a', '', 5000, 'r'],
    /* v1.28.62 — 스카이 블루 그립: 하늘빛 소프트 퍼포 그립(레어 · 스카이 클라우드 스킨) */
    ['sky', '스카이 블루', '#7cc4f0', '', 5000, 'r'],
  ],
  stencil: [
    ['none', '없음', '', '', 0, 'c'],
    ['x', 'X자 셔틀', '#f2c14e', '', 5000, 'r'],
    ['bolt', '번개', '#c6f24e', '', 5000, 'r'],
    ['crown', '왕관', '#f2c14e', '', 10000, 'e'],
    ['shuttle', '셔틀콕', '#eef2f4', '', 5000, 'r'],
    ['star', '챔피언 스타', '#ffd84a', '', 10000, 'e'],
    ['wing', '스피드 윙', '#e8c86a', '#dfe7ef', 5000, 'r'],
    /* 깃털 아크 — 셔틀 깃털 곡선을 본뜬 화이트·라임 헤드 마크(레어) */
    ['feather', '깃털 아크', '#f3f7ef', '#c6f24e', 5000, 'r'],
    ['starcrown', '스타 크라운', '#efe6ff', '', 20000, 'l'],
    /* 에메랄드 크레스트 — 에메랄드 방패 판 + 화이트 V자 날개 아크(레어) */
    ['emerald_crest', '에메랄드 크레스트', '#1e7f5c', '#e9fff6', 5000, 'r'],
    /* 코발트 크레스트 — 코발트 방패 #1e4fa3 + 아이스 실버 #e8f3ff(레어) */
    ['cobalt_crest', '코발트 크레스트', '#1e4fa3', '#e8f3ff', 5000, 'r'],
    /* 크림슨 크레스트 — 크림슨 방패 #9e1f24 + 핑크 실버 #ffe4e6(레어) */
    ['crimson_crest', '크림슨 크레스트', '#9e1f24', '#ffe4e6', 5000, 'r'],
    /* 바이올렛 크레스트 — 바이올렛 방패 #4a3aa8 + 연보라 실버 #ede8ff(레어) */
    ['violet_crest', '바이올렛 크레스트', '#4a3aa8', '#ede8ff', 5000, 'r'],
    /* v1.28.62 — 클라우드 크레스트: 화이트 구름 문양 + 스카이블루 테두리(레어 · 구름/바람 테마) */
    ['cloud', '클라우드 크레스트', '#ffffff', '#9fd4ff', 5000, 'r'],
  ],
  charm: [
    ['none', '없음', '', '', 0, 'c'],
    ['medal', '체전 메달', '#f2c14e', '', 10000, 'e'],
    ['attend30', '30일 출석', '#c6f24e', '', 5000, 'r'],
    ['streak', '연속 7일', '#ff9a8b', '', 5000, 'r'],
    ['ace', '에이스', '#8fd0ff', '', 20000, 'l'],
    ['pearl', '심해 진주', '#dff6ff', '', 10000, 'e'],
    ['comet', '프리즘 코멧', '#bfe3ff', '', 20000, 'l'],
    ['goldshuttle', '골드 셔틀 참', '#f2c14e', '', 10000, 'e'],
    /* 번개 태그 — 골드 태그 + 라임 번개(레어) */
    ['bolt_tag', '번개 태그', '#f2c14e', '#c6f24e', 5000, 'r'],
    /* 윙 태그 — 에메랄드 메탈 태그에 화이트 깃털 날개(레어) */
    ['wing_tag', '에메랄드 윙', '#1e7f5c', '#e9fff6', 5000, 'r'],
    /* 코발트 윙 — 코발트 태그 #1e4fa3 + 아이스 실버 깃털 #e8f3ff(레어) */
    ['cobalt_wing', '코발트 윙', '#1e4fa3', '#e8f3ff', 5000, 'r'],
    /* 크림슨 윙 — 크림슨 태그 #9e1f24 + 핑크 실버 깃털 #ffe4e6(레어) */
    ['crimson_wing', '크림슨 윙', '#9e1f24', '#ffe4e6', 5000, 'r'],
    /* 에메랄드 윙 — 에메랄드 태그 #1e7f5c + 화이트 깃털 #e9fff6(레어) */
    ['emerald_wing', '에메랄드 윙', '#1e7f5c', '#e9fff6', 5000, 'r'],
    /* v1.28.62 — 구름 참: 구름 솜사탕 참 + 스카이블루 고리(레어 · 구름/바람 테마) */
    ['cloud_puff', '구름 참', '#ffffff', '#bfe6ff', 5000, 'r'],
  ],
  effect: [
    ['none', '없음', '', '', 0, 'c'],
    ['speed', '스피드 링', '#7fd8ff', '', 5000, 'r'],
    ['spark', '스파크 전기', '#9fd8ff', '', 10000, 'e'],
    ['blaze', '블레이즈 오라', '#ff8a2f', '', 10000, 'e'],
    ['prism', '챔피언 프리즘', '#f2c14e', '', 20000, 'l'],
    ['fire', '불꽃 스매시', '#ff7a2f', '', 10000, 'e'],
    ['ice', '얼음 스매시', '#a9e8ff', '', 10000, 'e'],
    ['thunder', '번개 셔틀', '#8fd0ff', '', 20000, 'l'],
    ['goldbolt', '골드 번개', '#ffd84a', '', 10000, 'e'],
    ['void', '보이드 스파크', '#8f6bff', '', 10000, 'e'],
    ['wind', '에메랄드 윈드', '#45e0b0', '', 10000, 'e'],
    ['blossom', '체리 블라썸', '#ff9ec4', '', 10000, 'e'],
    ['snow', '스노우 스톰', '#dff3ff', '', 10000, 'e'],
    ['aurora', '오로라', '#9be7ff', '', 20000, 'l'],
    ['riptide', '아쿠아 리플', '#5ff0e6', '', 10000, 'e'],
    ['ember', '용암 균열', '#ff8b3c', '', 10000, 'e'],
    ['celestial', '셀레스티얼 프리즘', '#a9c9ff', '', 20000, 'l'],
    /* v1.28.62 — 스카이 클라우드: 구름·바람 테마 오라(에픽) */
    ['cloud', '스카이 클라우드', '#cfeaff', '', 10000, 'e'],
  ],
};

/* ---------------- v1.28.36 — 스킨 슬림화: 상점·상자 노출 '핵심 세트' ----------------
 *  PARTS · BODIES 전체는 내장 스킨 카탈로그로, 기존 보유 스킨의 장착·렌더링 호환을 위해 그대로 둡니다.
 *  상점 진열과 상자 드롭에는 3D에서 확실히 구분되는 핵심(시그니처) 스킨만 노출합니다.
 *  (보유 중인 비핵심 파츠는 상점에 '보유'로 계속 보여 재장착 가능) */
export const CORE_PARTS = {
  frame: ['matte', 'carbon', 'white', 'navy', 'red', 'onyx', 'gold', 'celestia'],
  string: ['lime', 'white', 'gold', 'cobalt', 'crimson', 'emerald', 'starlight'],
  grip: ['black', 'neon', 'coral', 'towel', 'twotone', 'royalaurora'],
  stencil: ['none', 'bolt', 'crown', 'shuttle', 'star', 'starcrown'],
  charm: ['none', 'medal', 'streak', 'ace', 'comet'],
  effect: ['none', 'speed', 'spark', 'blaze', 'prism', 'celestial'],
};
export const CORE_BODIES = ['power77', 'aero', 'smash'];
export const BODY_RARITY = { power77: 'c', aero: 'r', control: 'r', smash: 'e' };
export function isCorePart(slot, id) {
  return !!(CORE_PARTS[slot] && CORE_PARTS[slot].indexOf(id) >= 0);
}
export function isCoreBody(id) { return CORE_BODIES.indexOf(id) >= 0; }
export function corePartRows(slot) {
  const ids = CORE_PARTS[slot] || [];
  return (PARTS[slot] || []).filter((r) => ids.indexOf(r[0]) >= 0);
}
export function coreBodies() {
  return CORE_BODIES.map((id) => BODIES[id]).filter(Boolean);
}
export function coreSkinPool() {
  /* 상자 드롭 풀: 핵심 파츠 중 유료 등급(r/e/l)만 + 핵심 바디(무료 power77 제외) */
  const pool = [];
  SLOTS.forEach((slot) => {
    (PARTS[slot] || []).forEach((row) => {
      if (CORE_PARTS[slot].indexOf(row[0]) >= 0 && row[5] !== 'c') pool.push({ slot, id: row[0], name: row[1], rarity: row[5] });
    });
  });
  CORE_BODIES.forEach((id) => {
    const b = BODIES[id];
    if (b && BODY_RARITY[id] !== 'c') pool.push({ slot: 'body', id, name: b.name, rarity: BODY_RARITY[id] });
  });
  return pool;
}

export const SLOTS = ['frame', 'string', 'grip', 'stencil', 'charm', 'effect'];
export const SLOT_LABEL = { frame: '프레임', string: '거트', grip: '그립', stencil: '스텐실', charm: '참', effect: '효과' };
export const RARITY = { c: { name: '일반', color: '#9aa6b0' }, n: { name: '일반', color: '#9aa6b0' }, a: { name: '고급', color: '#4fd08b' }, r: { name: '레어', color: '#4aa3ff' }, e: { name: '에픽', color: '#a678ff' }, l: { name: '레전드', color: '#f2c14e' }, h: { name: '히든', color: '#ff6bd6' } };

/* ============================================================
 * v1.28.60 — 스킨 6등급 체계 ("좀더 등급 나눠서 볼수있게")
 *   1 일반(n) · 2 고급(a) · 3 레어(r) · 4 에픽(e) · 5 레전드(l) · 6 히든(h)
 *   등급별 고유 배지색·테두리색을 스킨 카드·뷰어·상자 확률표가 함께 씁니다.
 * ============================================================ */
export const SKIN_GRADES = [
  { key: 'n', grade: 1, name: '일반',   color: '#9aa6b0', edge: 'rgba(154,166,176,.55)', glow: '#c7d3dd' },
  { key: 'a', grade: 2, name: '고급',   color: '#4fd08b', edge: 'rgba(79,208,139,.60)',  glow: '#7cf0b4' },
  { key: 'r', grade: 3, name: '레어',   color: '#4aa3ff', edge: 'rgba(74,163,255,.65)', glow: '#8fc9ff' },
  { key: 'e', grade: 4, name: '에픽',   color: '#a678ff', edge: 'rgba(166,120,255,.70)', glow: '#c9b2ff' },
  { key: 'l', grade: 5, name: '레전드', color: '#f2c14e', edge: 'rgba(242,193,78,.75)',  glow: '#ffd76a' },
  { key: 'h', grade: 6, name: '히든',   color: '#ff6bd6', edge: 'rgba(255,107,214,.78)', glow: '#ff9be8' },
];
export const SKIN_GRADE_BY_KEY = SKIN_GRADES.reduce((m, g) => { m[g.key] = g; return m; }, {});
export const SKIN_GRADE_BY_NUM = SKIN_GRADES.reduce((m, g) => { m[g.grade] = g; return m; }, {});
export function skinGradeOf(key) { return SKIN_GRADE_BY_KEY[key] || SKIN_GRADE_BY_KEY.n; }
export function skinGradeNum(key) { return skinGradeOf(key).grade; }

/* ============================================================
 * v1.28.60 — 6등급 상자 확률표 (사용자 확정 수치 — 변경 금지!)
 *   ① 상자 등급 드롭 확률 합계 정확히 100%: 50 / 20 / 12 / 10 / 7 / 1
 *   ② 등급별 스킨 등급 확률(%): 각 행 합계 100 · 전설/히든 획득 확률
 *      4등급 10% (8+2) · 5등급 25% (20+5) · 6등급 100% (40+60)
 *      → 판당 기대값 = 0.10×0.10 + 0.07×0.25 + 0.01×1.00 = 3.75%
 *   ③ 해당 등급 스킨을 전부 보유하면(소진) 보너스 스킬 조각 + 골드로 자동 전환
 * ============================================================ */
export const CHEST_GRADE_DROP = [
  { grade: 1, key: 'n', name: '일반',   pct: 50 },
  { grade: 2, key: 'a', name: '고급',   pct: 20 },
  { grade: 3, key: 'r', name: '레어',   pct: 12 },
  { grade: 4, key: 'e', name: '에픽',   pct: 10 },
  { grade: 5, key: 'l', name: '레전드', pct: 7 },
  { grade: 6, key: 'h', name: '히든',   pct: 1 },
];
export const CHEST_GRADE_SKIN_PCT = {
  1: { 1: 75, 2: 25 },
  2: { 1: 40, 2: 50, 3: 10 },
  3: { 2: 25, 3: 55, 4: 20 },
  4: { 3: 25, 4: 65, 5: 8, 6: 2 },
  5: { 4: 75, 5: 20, 6: 5 },
  6: { 5: 40, 6: 60 },
};
/* v1.29.24 — 중복 파츠 자동 전환 보너스: 그 등급 파편 +1개(파편 1개 = 중복 파츠 1개 · 사용자 확정) + 소량 골드 (6등급 모두 +1) */
export const CHEST_GRADE_BONUS = {
  1: { shard: 1,  gold: 6 },
  2: { shard: 1,  gold: 12 },
  3: { shard: 1,  gold: 20 },
  4: { shard: 1,  gold: 35 },
  5: { shard: 1,  gold: 60 },
  6: { shard: 1,  gold: 120 },
};
/* v1.29.24 — ✨ 등급별 파편 재화 키(일반 n · 고급 a · 레어 r · 에픽 e · 전설 l · 히든 h) */
export const GRADE_SHARD_KEYS = ['n', 'a', 'r', 'e', 'l', 'h'];
export const GRADE_SHARD_NAME = { n: '일반', a: '고급', r: '레어', e: '에픽', l: '레전드', h: '히든' };
/* v1.29.24 — 등급 키별 중복 전환 파편·골드 (rollChestSkin·검증 공용): 파편 1개 = 중복 파츠 1개 */
export const DUP_SHARDS = { n: 1, a: 1, r: 1, e: 1, l: 1, h: 1 };
export const DUP_GOLD = { n: 6, a: 12, r: 20, e: 35, l: 60, h: 120 };
/* v1.29.24 — ✨ 등급별 파편 합성 5단계 (사용자 확정: "아래등급은 2개로 합성 30프로 확률 / 점점 여러개 필요하고 확률줄게"
 *   · "5퍼4퍼3퍼2퍼1퍼씩 올리자" → 전설→히든만 +2% 완화):
 *   일반→고급 2개 30% (+5%/실패) · 고급→레어 3개 25% (+4%) · 레어→에픽 4개 20% (+3%)
 *   · 에픽→전설 5개 15% (+2%) · 전설→히든 6개 10% (+2%)
 *   실패해도 보유 중인 파츠는 절대 사라지지 않고 그 등급 파편만 소모 · 실패마다 보정 누적(100% 천장 보장) */
export const SHARD_EVOLVE = [
  { key: 'n2a', from: 'n', to: 'a', cost: 2, base: 30, step: 5 },
  { key: 'a2r', from: 'a', to: 'r', cost: 3, base: 25, step: 4 },
  { key: 'r2e', from: 'r', to: 'e', cost: 4, base: 20, step: 3 },
  { key: 'e2l', from: 'e', to: 'l', cost: 5, base: 15, step: 2 },
  { key: 'l2h', from: 'l', to: 'h', cost: 6, base: 10, step: 2 },
];
export function shardEvolveTier(key) { return SHARD_EVOLVE.find((t) => t.key === key || t.from === key) || null; }
export function shardEvolveChance(tier, pity) {
  if (!tier) return 0;
  return Math.min(100, tier.base + tier.step * Math.max(0, Math.round(pity || 0)));
}
/* 판당 전설/히든 스킨 기대 확률(%) — 확률표·검증 공용 */
export function chestLegendOddsPct() {
  const h = (g) => (CHEST_GRADE_SKIN_PCT[g][5] || 0) + (CHEST_GRADE_SKIN_PCT[g][6] || 0);
  return CHEST_GRADE_DROP.reduce((s, d) => s + d.pct * h(d.grade) / 100, 0);
}

export function partRow(slot, id) {
  const list = PARTS[slot] || [];
  for (const r of list) if (r[0] === id) return r;
  return null;
}
export function partColor(slot, id) {
  const r = partRow(slot, id);
  return r ? r[2] : (slot === 'frame' ? '#23272b' : '#c6f24e');
}
export function partColor2(slot, id) {
  const r = partRow(slot, id);
  return r ? r[3] : '';
}
export function partName(slot, id) {
  const r = partRow(slot, id);
  return r ? r[1] : String(id || '');
}
export function partPrice(slot, id) {
  const r = partRow(slot, id);
  return r ? r[4] : 0;
}
export function freePart(slot) {
  const list = PARTS[slot] || [];
  for (const r of list) if (r[4] === 0) return r[0];
  return list[0] ? list[0][0] : 'none';
}

/* 스매시 이펙트 스타일 */
export const FX_STYLE = {
  none: null,
  speed: { style: 'ring', c: '#7fd8ff' },
  spark: { style: 'spark', c: '#9fd8ff' },
  blaze: { style: 'flame', c: '#ff8a2f' },
  prism: { style: 'shard', c: '#f2c14e' },
  fire: { style: 'flame', c: '#ff7a2f' },
  ice: { style: 'shard', c: '#a9e8ff' },
  thunder: { style: 'bolt', c: '#8fd0ff' },
  goldbolt: { style: 'bolt', c: '#ffd84a' },
  void: { style: 'spark', c: '#8f6bff' },
  wind: { style: 'ring', c: '#45e0b0' },
  blossom: { style: 'petal', c: '#ff9ec4' },
  snow: { style: 'petal', c: '#dff3ff' },
  aurora: { style: 'ring', c: '#9be7ff' },
  riptide: { style: 'ring', c: '#5ff0e6' },
  ember: { style: 'flame', c: '#ff8b3c' },
  celestial: { style: 'shard', c: '#a9c9ff' },
  /* v1.28.62 — 구름/바람 테마: 흰 구름 솜털과 하늘빛 바람 링 */
  cloud: { style: 'petal', c: '#cfeaff' },
};

/* 프리셋 (기본 조합 카탈로그) */
export const PRESETS = [
  { name: '기본 카본', c: { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { name: '네온 스트라이커', c: { body: 'aero', frame: 'onyx', string: 'lime', grip: 'neon2tone', stencil: 'bolt', charm: 'none', effect: 'wind', initial: 'SW' } },
  { name: '챔피언 골드', c: { body: 'control', frame: 'gold', string: 'gold', grip: 'gold', stencil: 'star', charm: 'medal', effect: 'prism', initial: 'ACE' } },
];

/* ============================================================
 * v1.28.62 — 내장 '라켓 스킨' 카탈로그 (기존 16종 순서 유지 + 신규 5종 = 21종 · 6등급)
 *   프레임·거트·그립·스텐실·참·효과 조합을 한 벌의 라켓 스킨으로 묶었습니다.
 *   · 공개 6종 + 히든 10종(보유 전에는 ??? 로 보이고 힌트만 보여 줍니다)
 *   · 스킨은 상자에서만 획득합니다(골드 구매 불가). 처음 얻으면 구성 파츠·바디가 함께 해금됩니다.
 *   · rarity = 6등급 키 (v1.28.62 신규 5종 포함): n 일반 3 · a 고급 3 · r 레어 6 · e 에픽 5 · l 레전드 2 · h 히든 2 = 21종
 *     (6등급 상자 확률표 CHEST_GRADE_DROP / CHEST_GRADE_SKIN_PCT 합계 100% 는 그대로 유지)
 * ============================================================ */
export const RACKET_SKINS = [
  /* ---------- 공개 6종 ---------- */
  { id: 'thunderGold', name: '썬더 골드', emoji: '⚡', hidden: false, rarity: 'l', color: '#ffd200', color2: '#fff6c2',
    tag: '금빛 낙뢰', hint: '챔피언 골드 프레임 · 골드 거트·그립 · 번개·골드 번개',
    desc: '금빛 프레임에 골드 거트·그립, 번개 스텐실과 골드 번개 오라가 어울리는 우승자 스킨',
    cfg: { body: 'power77', frame: 'gold', string: 'gold', grip: 'gold', stencil: 'bolt', charm: 'none', effect: 'goldbolt', initial: '' } },
  { id: 'blazeRed', name: '블레이즈 레드', emoji: '🔥', hidden: false, rarity: 'a', color: '#ff5a2f', color2: '#ffc36b',
    tag: '불꽃 투톤 라인', hint: '파이어 레드 프레임 · 크림슨 거트 · 코랄 그립 · 스피드 윙 라인',
    desc: '붉은 프레임과 크림슨 거트, 코랄 그립에 스피드 윙 라인을 얹은 고급 투톤 스킨',
    /* v1.28.66 — 고급(a)은 투톤 + 얇은 라인 스텐실까지(전용 오라 이펙트는 에픽 이상으로 절제) */
    cfg: { body: 'smash', frame: 'red', string: 'crimson', grip: 'coral', stencil: 'wing', charm: 'none', effect: 'none', initial: '' } },
  { id: 'frostIce', name: '프로스트 아이스', emoji: '❄', hidden: false, rarity: 'r', color: '#a9e8ff', color2: '#e6f6ff',
    tag: '서리 오라', hint: '아크 화이트 프레임 · 아이스 블루 거트 · 스카이 블루 그립 · 깃털 아크',
    desc: '아크 화이트 프레임에 아이스 블루 거트와 깃털 아크가 서리처럼 내려앉은 스킨',
    cfg: { body: 'aero', frame: 'white', string: 'ice', grip: 'sky', stencil: 'feather', charm: 'none', effect: 'none', initial: '' } },
  { id: 'darkOnyx', name: '다크 오닉스', emoji: '🌑', hidden: false, rarity: 'r', color: '#8a6cff', color2: '#d9ccff',
    tag: '어둠 스파크', hint: '오닉스 티타늄 프레임 · 미드나잇 블랙 거트·그립 · 보이드 스파크',
    desc: '검은 티타늄 프레임과 미드나잇 블랙 거트, 보랏빛 보이드 스파크가 감도는 스킨',
    cfg: { body: 'power77', frame: 'onyx', string: 'black', grip: 'black', stencil: 'x', charm: 'none', effect: 'void', initial: '' } },
  { id: 'aquaRipple', name: '아쿠아 리프', emoji: '💧', hidden: false, rarity: 'e', color: '#4ad9e6', color2: '#cdfbff',
    tag: '물결 파문', hint: '딥 틸 티탄 프레임 · 아쿠아 거트·그립 · 아쿠아 리플',
    desc: '깊은 바다빛 틸 프레임에 아쿠아 거트·그립, 물결 파문 오라가 퍼지는 스킨',
    cfg: { body: 'aero', frame: 'teal', string: 'aqua', grip: 'aqua', stencil: 'shuttle', charm: 'none', effect: 'riptide', initial: '' } },
  { id: 'copperForge', name: '코퍼 포지', emoji: '🔥', hidden: false, rarity: 'n', color: '#e2743a', color2: '#ffd9a0',
    tag: '매트 코퍼', hint: '코퍼 브론즈 프레임 · 코퍼 거트·그립 — 장식 없는 매트 단색',
    desc: '구리빛 프레임과 코퍼 거트·그립만으로 승부하는 일반 등급 매트 단색 스킨',
    /* v1.28.66 — 6등급 비주얼 계단: 일반(n)은 매트 단색(이펙트·스텐실 없음)으로 절제 */
    cfg: { body: 'power77', frame: 'copper', string: 'copper', grip: 'copper', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  /* ---------- 히든 10종 ---------- */
  { id: 'phantom', name: '팬텀 라이트닝', emoji: '🌩', hidden: true, rarity: 'e', color: '#a487ff', color2: '#efe6ff',
    tag: '보랏빛 낙뢰', hint: '오닉스 티타늄 프레임 · 미드나잇 블랙 거트 · 바이올렛 그립 · 번개 셔틀 오라',
    desc: '보랏빛 번개가 어둠 속에서 라켓으로 떨어지는 히든 스킨',
    cfg: { body: 'power77', frame: 'onyx', string: 'black', grip: 'violet', stencil: 'bolt', charm: 'none', effect: 'thunder', initial: '' } },
  { id: 'blizzard', name: '블리자드', emoji: '🌨', hidden: true, rarity: 'a', color: '#d5f0ff', color2: '#9ed8ff',
    tag: '절대영도 눈보라', hint: '글레이셔 블루 프레임 · 화이트 거트·그립 · 깃털 아크 · 심해 진주 · 스노우 스톰',
    desc: '쇼룸 전체에 눈보라가 몰아치고 바닥이 얼어붙는 히든 스킨',
    cfg: { body: 'control', frame: 'ice', string: 'white', grip: 'white', stencil: 'feather', charm: 'pearl', effect: 'snow', initial: '' } },
  { id: 'phoenix', name: '불사조', emoji: '🔥', hidden: true, rarity: 'a', color: '#ff8a2f', color2: '#ffd166',
    tag: '불꽃 기둥', hint: '파이어 레드 프레임 · 크림슨 거트·그립 · 왕관 스텐실 · 불꽃 스매시',
    desc: '바닥에서 불꽃 기둥이 솟아오르고 불티가 흩날리는 히든 스킨',
    cfg: { body: 'smash', frame: 'red', string: 'crimson', grip: 'crimson', stencil: 'crown', charm: 'streak', effect: 'fire', initial: '' } },
  { id: 'cyclone', name: '사이클론', emoji: '🌪', hidden: true, rarity: 'n', color: '#45e0b0', color2: '#c6ffe9',
    tag: '태풍 소용돌이', hint: '에메랄드 티탄 프레임·그립 · 형광 라임 거트 · 에메랄드 윈드',
    desc: '라켓 둘레로 바람 링이 돌고 초록 소용돌이가 솟는 히든 스킨',
    cfg: { body: 'aero', frame: 'emerald', string: 'lime', grip: 'emerald', stencil: 'shuttle', charm: 'none', effect: 'wind', initial: '' } },
  { id: 'champion', name: '챔피언 골드', emoji: '🏆', hidden: true, rarity: 'h', color: '#ffd166', color2: '#fff3c4',
    tag: '금가루 컨페티', hint: '아크 화이트 프레임 · 골드 거트·그립 · 챔피언 스타 · 체전 메달 · 챔피언 프리즘',
    desc: '금가루가 눈처럼 내리고 챔피언 메달이 빛나는 히든 스킨',
    cfg: { body: 'control', frame: 'white', string: 'gold', grip: 'gold', stencil: 'star', charm: 'medal', effect: 'prism', initial: '' } },
  { id: 'cyber', name: '네온 사이버', emoji: '🟩', hidden: true, rarity: 'n', color: '#7cffd4', color2: '#c6f24e',
    tag: '네온 그리드', hint: '스텔스 카본 프레임 · 형광 라임 거트 · 파스텔 민트 그립 · 번개 · 스피드 링',
    desc: '스텔스 카본 프레임에 라임 거트와 민트 그립, 스피드 링이 도는 히든 스킨',
    cfg: { body: 'aero', frame: 'carbon', string: 'lime', grip: 'mint', stencil: 'bolt', charm: 'none', effect: 'speed', initial: '' } },
  { id: 'aurora', name: '프리즘 오로라', emoji: '🌌', hidden: true, rarity: 'e', color: '#9be7ff', color2: '#b48cff',
    tag: '오로라 커튼', hint: '미드나잇 바이올렛 프레임·거트 · 로열 오로라 그립 · 오로라',
    desc: '라켓 뒤로 초록·보라 오로라 커튼이 흐르는 히든 스킨',
    cfg: { body: 'control', frame: 'violet', string: 'violet', grip: 'royalaurora', stencil: 'none', charm: 'comet', effect: 'aurora', initial: '' } },
  { id: 'abyss', name: '심연의 왕관', emoji: '🌊', hidden: true, rarity: 'l', color: '#1f9fc4', color2: '#a9f0ff',
    tag: '심해의 물결', hint: '딥 틸 티탄 프레임 · 아쿠아 거트 · 코발트 타월 그립 · 심해 진주 · 아쿠아 리플',
    desc: '라켓 아래로 물결이 번지고 진주빛 물방울이 떠오르는 히든 스킨',
    cfg: { body: 'power77', frame: 'teal', string: 'aqua', grip: 'cobalt_towel', stencil: 'shuttle', charm: 'pearl', effect: 'riptide', initial: '' } },
  { id: 'magmaCore', name: '마그마 코어', emoji: '🌋', hidden: true, rarity: 'r', color: '#ff7a2f', color2: '#ffcf8a',
    tag: '갈라진 용암', hint: '코퍼 브론즈 프레임·거트 · 크림슨 타월 그립 · 용암 균열',
    desc: '바닥이 갈라지고 용암 불티가 라켓을 감싸는 히든 스킨',
    cfg: { body: 'smash', frame: 'copper', string: 'copper', grip: 'crimson_towel', stencil: 'bolt', charm: 'none', effect: 'ember', initial: '' } },
  { id: 'celestialCrown', name: '셀레스티얼 크라운', emoji: '👑', hidden: true, rarity: 'h', color: '#a9c9ff', color2: '#e8eeff',
    tag: '별빛 왕관', hint: '셀레스티얼 오팔 프레임 · 스타라이트 거트 · 로열 오로라 그립 · 스타 크라운 · 셀레스티얼 프리즘',
    desc: '라켓을 감싸 올라가는 별빛 리본이 왕관처럼 빛나는 최상위 히든 스킨',
    cfg: { body: 'control', frame: 'celestia', string: 'starlight', grip: 'royalaurora', stencil: 'starcrown', charm: 'comet', effect: 'celestial', initial: '' } },
  /* ---------- v1.28.62 — 신규 5종 (기존 16종 뒤에 추가 · 기존 순서 불변) ---------- */
  { id: 'emeraldWing', name: '에메랄드 윙', emoji: '🪶', hidden: true, rarity: 'r', color: '#1e7f5c', color2: '#e9fff6',
    tag: '에메랄드 깃털', hint: '에메랄드 티탄 프레임 · 에메랄드 나노 거트 · 에메랄드 타월 그립 · 에메랄드 크레스트 · 에메랄드 윙 · 에메랄드 윈드',
    desc: '에메랄드 프레임과 크레스트·윙 참을 한 벌로 맞춘 깃털 스킨',
    cfg: { body: 'aero', frame: 'emerald', string: 'emerald_nano', grip: 'emerald_towel', stencil: 'emerald_crest', charm: 'emerald_wing', effect: 'wind', initial: '' } },
  { id: 'cobaltWing', name: '코발트 윙', emoji: '🪶', hidden: true, rarity: 'r', color: '#1e4fa3', color2: '#e8f3ff',
    tag: '코발트 깃털', hint: '코발트 카본 프레임 · 코발트 블루 거트 · 코발트 타월 그립 · 코발트 크레스트 · 코발트 윙 · 스피드 링',
    desc: '짙은 코발트 카본에 아이스 실버 깃털 참이 시원하게 얹힌 스킨',
    cfg: { body: 'aero', frame: 'cobalt_carbon', string: 'cobalt', grip: 'cobalt_towel', stencil: 'cobalt_crest', charm: 'cobalt_wing', effect: 'speed', initial: '' } },
  { id: 'crimsonWing', name: '크림슨 윙', emoji: '🪶', hidden: true, rarity: 'r', color: '#9e1f24', color2: '#ffe4e6',
    tag: '크림슨 깃털', hint: '크림슨 카본 프레임 · 크림슨 거트 · 크림슨 타월 그립 · 크림슨 크레스트 · 크림슨 윙 · 블레이즈 오라',
    desc: '크림슨 카본과 핑크 실버 깃털이 타오르는 공격형 스킨',
    cfg: { body: 'smash', frame: 'crimson_carbon', string: 'crimson', grip: 'crimson_towel', stencil: 'crimson_crest', charm: 'crimson_wing', effect: 'blaze', initial: '' } },
  { id: 'violetCrest', name: '바이올렛 크레스트', emoji: '🛡️', hidden: true, rarity: 'e', color: '#4a3aa8', color2: '#ede8ff',
    tag: '보랏빛 방패', hint: '미드나잇 바이올렛 프레임 · 바이올렛 거트·그립 · 바이올렛 크레스트 · 프리즘 코멧 · 오로라',
    desc: '바이올렛 방패 문장과 연보라 오로라가 감도는 에픽 스킨',
    cfg: { body: 'control', frame: 'violet', string: 'violet', grip: 'violet', stencil: 'violet_crest', charm: 'comet', effect: 'aurora', initial: '' } },
  { id: 'skyCloud', name: '스카이 클라우드', emoji: '☁️', hidden: false, rarity: 'e', color: '#7cc4f0', color2: '#eaf7ff',
    tag: '구름과 바람', hint: '스카이 블루 프레임 · 클라우드 화이트 거트 · 스카이 그립 · 클라우드 크레스트 · 구름 참 · 스카이 클라우드',
    desc: '맑은 하늘빛 프레임 위로 구름 솜털과 바람 링이 맴도는 구름·바람 테마 스킨',
    cfg: { body: 'aero', frame: 'sky', string: 'cloud', grip: 'sky', stencil: 'cloud', charm: 'cloud_puff', effect: 'cloud', initial: '' } },
  /* ---------- v1.28.66 — 신규 10종(일반 +5 · 고급 +5 · 총 31종) — 6등급 비주얼 계단 · 속성 진화 라인 1·2단계 ---------- */
  /* [일반 n] 매트 단색 — 이펙트·참·스텐실 없이 색과 촉감만 (속성 진화 1단계) */
  { id: 'emberSpark', name: '불씨', emoji: '🔥', hidden: false, rarity: 'n', color: '#c96a3a', color2: '#ffc27a',
    tag: '은은한 불씨', hint: '코퍼 프레임 · 코퍼 거트 · 블랙 그립 — 장식 없는 매트 단색',
    desc: '이제 막 피어나는 불씨처럼 구리빛 한 줄기만 남긴 일반 등급 매트 스킨',
    evo: { line: 'fire', stage: 1 },
    cfg: { body: 'power77', frame: 'copper', string: 'copper', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'dewDrop', name: '이슬방울', emoji: '💧', hidden: false, rarity: 'n', color: '#3f9fd0', color2: '#d7f5ff',
    tag: '맑은 이슬', hint: '로열 네이비 프레임 · 아쿠아 거트 · 아이스 블루 그립 — 매트 단색',
    desc: '이슬 맺힌 아침처럼 짙은 네이비 위에 아쿠아 거트 한 줌 — 물 속성 진화의 시작',
    evo: { line: 'water', stage: 1 },
    cfg: { body: 'control', frame: 'navy', string: 'aqua', grip: 'ice', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'iceShard', name: '성에', emoji: '❄', hidden: false, rarity: 'n', color: '#bfe7f7', color2: '#f2fbff',
    tag: '창가의 성에', hint: '아크 화이트 프레임 · 아이스 블루 거트 · 민트 쿠션 그립 — 매트 단색',
    desc: '추운 아침 창가에 낀 성에처럼 흰 프레임과 아이스 거트만으로 맑게 번지는 스킨',
    evo: { line: 'ice', stage: 1 },
    cfg: { body: 'aero', frame: 'white', string: 'ice', grip: 'mintcushion', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'leafWind', name: '산들바람', emoji: '🌿', hidden: false, rarity: 'n', color: '#5fae72', color2: '#d9ffd0',
    tag: '솔솔 산들바람', hint: '스텔스 카본 프레임 · 형광 라임 거트 · 에메랄드 그립 — 매트 단색',
    desc: '코트 위로 스치는 산들바람처럼 검은 카본에 라임 거트 하나만 얹은 스킨',
    evo: { line: 'wind', stage: 1 },
    cfg: { body: 'aero', frame: 'carbon', string: 'lime', grip: 'emerald', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'moonSilver', name: '달빛', emoji: '🌙', hidden: false, rarity: 'n', color: '#c7d3e6', color2: '#eef3ff',
    tag: '고요한 달빛', hint: '스텔스 카본 프레임 · 화이트 거트 · 화이트 그립 — 매트 단색',
    desc: '밤하늘 달빛처럼 검은 프레임에 화이트 거트·그립을 담백하게 올린 스킨',
    evo: { line: 'light', stage: 1 },
    cfg: { body: 'control', frame: 'carbon', string: 'white', grip: 'white', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  /* [고급 a] 투톤 + 얇은 라인 스텐실 — 오라 이펙트 없이 색 대비와 라인으로 (속성 진화 2단계) */
  { id: 'flameStripe', name: '화염 라인', emoji: '🔥', hidden: false, rarity: 'a', color: '#ff6a3a', color2: '#ffb347',
    tag: '타오르는 두 색', hint: '크림슨 카본 프레임 · 네온 오렌지 거트 · 크림슨 그립 · 스피드 윙 라인',
    desc: '붉은 프레임과 주황 거트의 투톤 대비, 헤드의 윙 라인이 불꽃처럼 번지는 고급 스킨',
    evo: { line: 'fire', stage: 2 },
    cfg: { body: 'smash', frame: 'crimson_carbon', string: 'orange', grip: 'crimson', stencil: 'wing', charm: 'none', effect: 'none', initial: '' } },
  { id: 'waveLine', name: '파도 라인', emoji: '🌊', hidden: false, rarity: 'a', color: '#3fc7d6', color2: '#d9fbff',
    tag: '밀려오는 두 색', hint: '딥 틸 티탄 프레임 · 아쿠아 거트 · 아이스 블루 그립 · 깃털 아크 라인',
    desc: '깊은 틸 프레임과 아쿠아 거트가 파도처럼 겹치고 깃털 아크가 물결을 그리는 고급 스킨',
    evo: { line: 'water', stage: 2 },
    cfg: { body: 'aero', frame: 'teal', string: 'aqua', grip: 'ice', stencil: 'feather', charm: 'none', effect: 'none', initial: '' } },
  { id: 'frostBloom', name: '서리꽃', emoji: '❄', hidden: false, rarity: 'a', color: '#9bd8f0', color2: '#d9f3ff',
    tag: '피어나는 서리', hint: '글레이셔 블루 프레임 · 아이스 블루 거트 · 민트 쿠션 그립 · 깃털 아크 라인',
    desc: '얼음빛 프레임 위에 서리 결정 같은 깃털 아크 라인이 핀 고급 스킨',
    evo: { line: 'ice', stage: 2 },
    cfg: { body: 'control', frame: 'ice', string: 'ice', grip: 'mintcushion', stencil: 'feather', charm: 'none', effect: 'none', initial: '' } },
  { id: 'galeLine', name: '돌풍 라인', emoji: '🌪', hidden: false, rarity: 'a', color: '#2fbf92', color2: '#a8ff8a',
    tag: '몰아치는 두 색', hint: '에메랄드 티탄 프레임 · 에메랄드 거트 · 네온 투톤 그립 · 스피드 윙 라인',
    desc: '에메랄드 프레임과 네온 투톤 그립이 돌풍처럼 맞물리는 고급 스킨',
    evo: { line: 'wind', stage: 2 },
    cfg: { body: 'aero', frame: 'emerald', string: 'emerald', grip: 'neon2tone', stencil: 'wing', charm: 'none', effect: 'none', initial: '' } },
  { id: 'dawnLine', name: '여명 라인', emoji: '🌅', hidden: false, rarity: 'a', color: '#ffb15c', color2: '#ffe9b0',
    tag: '해 뜨는 두 색', hint: '코퍼 브론즈 프레임 · 골드 거트 · 선셋 그립 · 스피드 윙 라인',
    desc: '해가 막 떠오를 때의 구리·금·주황 세 겹이 한 줄기 윙 라인으로 이어지는 고급 스킨',
    evo: { line: 'light', stage: 2 },
    cfg: { body: 'power77', frame: 'copper', string: 'gold', grip: 'sunset', stencil: 'wing', charm: 'none', effect: 'none', initial: '' } },
  /* ---------- v1.29.24 — 신규 12종(일반 +5 · 고급 +5 · 레어 +2 · 총 43종) — 배드민턴 실전 배색 · 과한 네온·오라 절제 ---------- */
  /* [일반 n] 매트 단색 — 이펙트·참·스텐실 없이 색과 촉감만 */
  { id: 'navyMat', name: '네이비 매트', emoji: '🌑', hidden: false, rarity: 'n', color: '#22409f', color2: '#dbe7ff',
    tag: '짙은 네이비 매트', hint: '로열 네이비 프레임 · 화이트 거트 · 퍼플 그립 — 장식 없는 매트 단색',
    desc: '짙은 네이비 프레임에 화이트 거트 한 줄 — 가장 차분한 일반 등급 매트 스킨',
    cfg: { body: 'control', frame: 'navy', string: 'white', grip: 'purple', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'ivoryPearl', name: '아이보리 펄', emoji: '🤍', hidden: false, rarity: 'n', color: '#efe8d6', color2: '#fffaee',
    tag: '부드러운 아이보리', hint: '아크 화이트 프레임 · 클라우드 화이트 거트 · 타월 베이지 그립 — 매트 단색',
    desc: '아이보리처럼 부드러운 흰 프레임과 클라우드 거트가 담백하게 어울리는 일반 등급 스킨',
    cfg: { body: 'aero', frame: 'white', string: 'cloud', grip: 'towel', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'sageMint', name: '세이지 민트', emoji: '🌿', hidden: false, rarity: 'n', color: '#7fbfa0', color2: '#e6fff2',
    tag: '은은한 민트', hint: '포레스트 카본 프레임 · 에메랄드 거트 · 파스텔 민트 그립 — 매트 단색',
    desc: '깊은 숲빛 카본 위에 세이지빛 에메랄드 거트와 민트 그립이 은은하게 얹힌 스킨',
    cfg: { body: 'aero', frame: 'forest', string: 'emerald', grip: 'mint', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'cobaltSteel', name: '코발트 스틸', emoji: '🔷', hidden: false, rarity: 'n', color: '#2f4f8f', color2: '#c9d6e8',
    tag: '차가운 강철빛', hint: '코발트 카본 프레임 · 티타늄 그레이 거트 · 투톤 네온 그립 — 매트 단색',
    desc: '짙은 코발트 카본에 티타늄 그레이 거트를 맞춘 강철 같은 일반 등급 스킨',
    cfg: { body: 'power77', frame: 'cobalt_carbon', string: 'titanium', grip: 'twotone', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { id: 'forestPine', name: '포레스트 파인', emoji: '🌲', hidden: false, rarity: 'n', color: '#1e4d3b', color2: '#c6f0dc',
    tag: '깊은 숲빛', hint: '포레스트 카본 프레임 · 에메랄드 나노 거트 · 에메랄드 타월 그립 — 매트 단색',
    desc: '깊은 숲빛 포레스트 카본과 에메랄드 나노 거트가 차분하게 이어지는 스킨',
    cfg: { body: 'control', frame: 'forest', string: 'emerald_nano', grip: 'emerald_towel', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  /* [고급 a] 투톤 + 얇은 라인 스텐실 — 오라 이펙트 없이 색 대비와 라인으로 */
  { id: 'warmSand', name: '웜 샌드', emoji: '🏖', hidden: false, rarity: 'a', color: '#d9b98a', color2: '#fff4dc',
    tag: '따뜻한 모래빛', hint: '매트 실버 프레임 · 코퍼 거트 · 타월 베이지 그립 · 깃털 아크 라인',
    desc: '모래빛 실버 프레임과 코퍼 거트, 타월 그립이 따뜻하게 맞물리는 고급 스킨',
    cfg: { body: 'control', frame: 'silver', string: 'copper', grip: 'towel', stencil: 'feather', charm: 'none', effect: 'none', initial: '' } },
  { id: 'slateStorm', name: '슬레이트 스톰', emoji: '🌩', hidden: false, rarity: 'a', color: '#5c6b7a', color2: '#d7e1ea',
    tag: '먹구름 두 색', hint: '스텔스 카본 프레임 · 티타늄 그레이 거트 · 투톤 네온 그립 · 번개 라인',
    desc: '짙은 슬레이트 카본과 티타늄 거트의 대비, 번개 라인이 번개의 인상을 더하는 고급 스킨',
    cfg: { body: 'smash', frame: 'carbon', string: 'titanium', grip: 'twotone', stencil: 'bolt', charm: 'none', effect: 'none', initial: '' } },
  { id: 'sunsetPeach', name: '선셋 피치', emoji: '🌅', hidden: false, rarity: 'a', color: '#ff9a76', color2: '#ffe2cc',
    tag: '노을빛 두 색', hint: '로즈 쿼츠 프레임 · 네온 오렌지 거트 · 선셋 오렌지 그립 · 스피드 윙 라인',
    desc: '노을진 하늘처럼 로즈·오렌지가 겹치고 윙 라인이 부드럽게 흐르는 고급 스킨',
    cfg: { body: 'aero', frame: 'rose', string: 'orange', grip: 'sunset', stencil: 'wing', charm: 'none', effect: 'none', initial: '' } },
  { id: 'silverFrost', name: '실버 프로스트', emoji: '❄', hidden: false, rarity: 'a', color: '#c9d6e2', color2: '#f4f8fc',
    tag: '서리 낀 실버', hint: '매트 실버 프레임 · 아이스 블루 거트 · 아쿠아 그립 · 깃털 아크 라인',
    desc: '실버 프레임 위에 아이스 거트와 깃털 아크가 서리처럼 내려앉은 고급 스킨',
    cfg: { body: 'control', frame: 'silver', string: 'ice', grip: 'aqua', stencil: 'feather', charm: 'none', effect: 'none', initial: '' } },
  { id: 'cherryBlossom', name: '체리 블라썸', emoji: '🌸', hidden: false, rarity: 'a', color: '#ff9ec4', color2: '#ffe6ef',
    tag: '벚꽃 두 색', hint: '로즈 쿼츠 프레임 · 핑크 거트 · 로즈 핑크 그립 · 셔틀콕 라인',
    desc: '봄 벚꽃처럼 분홍빛이 겹겹이 번지고 셔틀콕 라인이 얹힌 고급 스킨',
    cfg: { body: 'control', frame: 'rose', string: 'pink', grip: 'rose', stencil: 'shuttle', charm: 'none', effect: 'none', initial: '' } },
  /* [레어 r] 메탈릭 프레임 + 깔끔한 포인트 글린트 */
  { id: 'cobaltGlint', name: '코발트 글린트', emoji: '💠', hidden: false, rarity: 'r', color: '#2f6fd0', color2: '#cfe3ff',
    tag: '코발트 한 줄기', hint: '코발트 카본 프레임 · 코발트 블루 거트 · 네온 라임 그립 · 깃털 아크 · 스피드 링',
    desc: '짙은 코발트 카본에 아이스 실버 깃털 라인과 스피드 링이 깔끔하게 도는 레어 스킨',
    cfg: { body: 'aero', frame: 'cobalt_carbon', string: 'cobalt', grip: 'neon', stencil: 'feather', charm: 'none', effect: 'speed', initial: '' } },
  { id: 'roseGlint', name: '로즈 글린트', emoji: '🌷', hidden: false, rarity: 'r', color: '#e58aa3', color2: '#ffe1ea',
    tag: '로즈 한 줄기', hint: '로즈 쿼츠 프레임 · 핑크 거트 · 퍼플 그립 · 스피드 윙 라인 · 꽃잎 오라',
    desc: '로즈 쿼츠 프레임에 핑크 거트, 꽃잎 오라가 잔잔하게 번지는 레어 스킨',
    cfg: { body: 'control', frame: 'rose', string: 'pink', grip: 'purple', stencil: 'wing', charm: 'none', effect: 'blossom', initial: '' } },
];
export const SKIN_ORDER = RACKET_SKINS.map((k) => k.id);

/* ============================================================
 * v1.28.91 — 스킨 124피스(31종 × 4파츠) 개별 드롭 체계
 *   기존 31종 스킨을 4개 파츠로 분리: 프레임 · 거트 · 그립 · 샤프트(라켓 바디 = cfg.body)
 *   · 파츠 하나하나가 상자에서 개별 드롭되며(중복 없음), 각 파츠를 따로 장착할 수 있습니다.
 *   · 4/4 를 모두 모으면 그 스킨 풀세트 완성(기존 '스킨 보유'와 동일 · 외형 전용 원칙 유지).
 *   · 파츠 id = `${skinId}:${part}` — v1.29.24 신규 12종(+48피스) → 총 43종 × 4 = 172피스
 * ============================================================ */
export const SKIN_PART_ORDER = ['frame', 'string', 'grip', 'body'];
export const SKIN_PART_LABEL = { frame: '프레임', string: '거트', grip: '그립', body: '샤프트' };
export const SKIN_PART_ICON = { frame: '🪢', string: '🕸️', grip: '✊', body: '⚙️' };
export const SKIN_PART_DESC = {
  frame: '라켓 헤드 테두리 색·재질',
  string: '라켓 줄(거트) 색',
  grip: '손잡이 그립 색·패턴',
  body: '라켓 바디(샤프트) 형태',
};
export function skinPieceId(skinId, part) { return String(skinId) + ':' + String(part); }
export function skinPiecesOf(skinId) { return SKIN_PART_ORDER.map((p) => skinPieceId(skinId, p)); }
export const ALL_PIECES = (() => {
  const out = [];
  RACKET_SKINS.forEach((sk) => {
    SKIN_PART_ORDER.forEach((part) => {
      const raw = sk.cfg ? sk.cfg[part] : null;
      out.push({
        id: sk.id + ':' + part, skinId: sk.id, part, label: SKIN_PART_LABEL[part], icon: SKIN_PART_ICON[part],
        name: sk.name + ' ' + SKIN_PART_LABEL[part], skinName: sk.name, rarity: sk.rarity, grade: skinGradeNum(sk.rarity),
        value: raw, color: sk.color, color2: sk.color2, emoji: sk.emoji, thumb: sk.id,
      });
    });
  });
  return out;
})();
export const PIECE_TOTAL = ALL_PIECES.length;   // 172 (v1.29.24 — 43종 × 4파츠)
export function pieceById(id) {
  if (!id) return null;
  const s = String(id);
  const i = s.indexOf(':');
  if (i < 0) return null;
  const skin = skinById(s.slice(0, i));
  const part = s.slice(i + 1);
  if (!skin || SKIN_PART_ORDER.indexOf(part) < 0) return null;
  return { id: s, skinId: skin.id, part, label: SKIN_PART_LABEL[part], icon: SKIN_PART_ICON[part],
    name: skin.name + ' ' + SKIN_PART_LABEL[part], skinName: skin.name, rarity: skin.rarity, grade: skinGradeNum(skin.rarity),
    value: skin.cfg[part], color: skin.color, color2: skin.color2, emoji: skin.emoji, thumb: skin.id, skin };
}
export function piecesOfGrade(gradeKey) { return ALL_PIECES.filter((p) => p.rarity === gradeKey); }

/* ============================================================
 * v1.28.66 — 6등급 비주얼 계단 + 속성 진화 라인
 *   n 매트 단색 → a 투톤·라인 → r 메탈릭·포인트 → e 부분 발광·무늬 → l 풀 이펙트·전용 오라 → h 프리즘·홀로그램
 *   속성 라인: 불 → 화염 → 용암 · 물 → 파도 → 해일 · 얼음 → 서리 → 빙하 · 바람 → 돌풍 → 태풍 · 빛 → 여명 → 오로라
 * ============================================================ */
export const SKIN_GRADE_VISUAL = {
  n: { key: 'n', rank: 1, style: '매트 단색', desc: '심플 단색·매트 — 이펙트·장식 없음' },
  a: { key: 'a', rank: 2, style: '투톤·라인', desc: '투톤 배색 + 얇은 라인 스텐실' },
  r: { key: 'r', rank: 3, style: '메탈릭·포인트', desc: '메탈릭 프레임 + 포인트 글린트' },
  e: { key: 'e', rank: 4, style: '부분 발광·무늬', desc: '은은한 발광 오라 + 무늬·참' },
  l: { key: 'l', rank: 5, style: '풀 이펙트·전용 오라', desc: '전용 오라 + 참·스텐실 풀 세트' },
  h: { key: 'h', rank: 6, style: '프리즘·홀로그램', desc: '프리즘·홀로그램 최고급 연출' },
};
/* 속성 진화 라인 — 각 라인의 1→2→3단계 스킨 id (등급도 n→a→r/e/l 로 상승) */
export const SKIN_EVOLUTION_LINES = [
  { id: 'fire', name: '불 → 화염 → 용암', icon: '🔥', color: '#ff7a2f', stageNames: ['불', '화염', '용암'], stages: ['emberSpark', 'flameStripe', 'magmaCore'] },
  { id: 'water', name: '물 → 파도 → 해일', icon: '💧', color: '#4ad9e6', stageNames: ['물', '파도', '해일'], stages: ['dewDrop', 'waveLine', 'aquaRipple'] },
  { id: 'ice', name: '얼음 → 서리 → 빙하', icon: '❄', color: '#a9e8ff', stageNames: ['얼음', '서리', '빙하'], stages: ['iceShard', 'frostBloom', 'frostIce'] },
  { id: 'wind', name: '바람 → 돌풍 → 천둥폭풍', icon: '🌪', color: '#45e0b0', stageNames: ['바람', '돌풍', '천둥폭풍'], stages: ['leafWind', 'galeLine', 'thunderGold'] },
  { id: 'light', name: '빛 → 여명 → 오로라', icon: '🌌', color: '#ffd45e', stageNames: ['빛', '여명', '오로라'], stages: ['moonSilver', 'dawnLine', 'aurora'] },
];
export function skinEvoOf(id) {
  for (const ln of SKIN_EVOLUTION_LINES) {
    const i = ln.stages.indexOf(id);
    if (i >= 0) {
      return { line: ln.id, name: ln.name, icon: ln.icon, color: ln.color, stage: i + 1, total: ln.stages.length, stageName: ln.stageNames[i], stages: ln.stages.slice() };
    }
  }
  return null;
}
RACKET_SKINS.forEach((sk) => {
  const e = skinEvoOf(sk.id);
  if (e) { sk.evo = e.line; sk.evoStage = e.stage; sk.evoName = e.stageName; sk.evoLine = e.name; }
});
/** 등급별 비주얼 계단 순위(1~6) — 2D 카드·검증 공용 */
export function skinVisualRank(key) { return (SKIN_GRADE_VISUAL[key] || SKIN_GRADE_VISUAL.n).rank; }
export function skinById(id) { return RACKET_SKINS.find((k) => k.id === id) || null; }
export function skinRarityPool(rarity) { return RACKET_SKINS.filter((k) => k.rarity === rarity); }
/** 스킨 구성 파츠 목록 — [{slot, id}] (body 포함) */
export function skinParts(skin) {
  if (!skin || !skin.cfg) return [];
  const out = [{ slot: 'body', id: skin.cfg.body }];
  SLOTS.forEach((slot) => { if (skin.cfg[slot] && skin.cfg[slot] !== 'none') out.push({ slot, id: skin.cfg[slot] }); });
  return out;
}

/* ============================================================
 * v1.28.19 — 클래시 로얄식 트로피 · 아레나(등급) · 상자 4칸 · 스킬 조각 · 스킨 등급 보너스
 *   · 콤보 발동 효과 · 훈련장 6구질 3D 발사기
 * ============================================================ */

/* ---------------- 아레나 (트로피 구간 · 등급) ----------------
 *  0~299 D조(브론즈) · 300~699 C조(실버) · 700~1199 B~A조(골드)
 *  1200~1799 자강조(마스터) · 1800+ '선수'(최상위)
 *  chests: 이 구간 승리 상자에서 나오는 상자 종류의 가중치
 *  partMax: 이 구간 상자에서 나올 수 있는 최고 파츠 등급 (c < r < e < l)
 *  unlockText: 상자 화면에 보여 줄 해금 안내 */
export const ARENAS = [
  /* v1.29.24 — 리그별 승리 상자 가중치 밸런스: 고아레나일수록 일반·레어 상자 비중을 줄이고
   *  상위 상자(에픽·마스터·선수·전설)로 옮겨 스킨 172피스 2년 커브에 맞춥니다 (합계 100 · D조는 유지) */
  { id: 'd', name: 'D조', sub: '브론즈', icon: '🥉', min: 0, max: 299, color: '#c07a3e',
    chests: { wood: 70, rare: 30 }, partMax: 'r', unlockText: '일반 · 레어 상자',
    unlockChips: { boxes: '일반 · 레어 상자', skins: '일반 · 고급 · 레어 스킨', premium: '프리미엄 박스 🔒 0%' } },
  { id: 'c', name: 'C조', sub: '실버', icon: '🥈', min: 300, max: 699, color: '#8fa7bb',
    chests: { wood: 45, rare: 30, epic: 20, master: 5 }, partMax: 'e', unlockText: '에픽 · 마스터 상자 · 스킨 해금',
    unlockChips: { boxes: '에픽 상자 해금', skins: '레어 · 에픽 스킨 해금', premium: '챌린저 박스 0.6%' } },
  { id: 'b', name: 'B~A조', sub: '골드', icon: '🥇', min: 700, max: 1199, color: '#d9a21c',
    chests: { wood: 24, rare: 24, epic: 28, master: 18, pro: 5, legend: 1 }, partMax: 'l', unlockText: '전설 스킨 해금 · 선수·레전드 상자 소량',
    unlockChips: { boxes: '마스터 상자 해금', skins: '전설 스킨 해금', premium: '프로 박스 0.3%' } },
  { id: 'm', name: '자강조', sub: '마스터', icon: '🏆', min: 1200, max: 1799, color: '#d17fa4',
    chests: { wood: 8, rare: 14, epic: 30, master: 26, pro: 15, legend: 7 }, partMax: 'l', unlockText: '마스터·선수 상자 · 레전드 상자 등장',
    unlockChips: { boxes: '선수 · 레전드 상자 해금', skins: '히든 스킨 해금', premium: '그랜드 마스터 박스 0.1%' } },
  { id: 'p', name: '선수', sub: '최상위', icon: '👑', min: 1800, max: 999999, color: '#2f9c3a',
    chests: { wood: 4, rare: 10, epic: 28, master: 27, pro: 19, legend: 12 }, partMax: 'l', unlockText: '선수·레전드 상자 중심',
    unlockChips: { boxes: '선수 · 레전드 상자', skins: '히든 스킨', premium: '그랜드 마스터 박스 0.1%' } },
];
/* v1.29.24 — 트로피 로드 최상단 '그랜드 마스터 3,000~5,000' 전용 구간 헤더(리그 해금 표에 함께 표시)
 * v1.29.24 — 칩 태그 '라켓'이 아니라 칭호 배지(👑)로 — "👑 최종 황금 칭호" */
export const GRANDMASTER_LEAGUE = {
  id: 'gm', name: '그랜드 마스터', sub: '3,000~5,000', icon: '👑', min: 3000, max: 5000, color: '#ffd24a',
  unlockChips: { boxes: '마스터 · 선수 · 레전드 상자', skinsTag: '👑', skins: '최종 황금 칭호', premium: '잭팟 합계 1.0%' },
};
/* v1.28.52 — 트로피 로드(구간 마일스톤 보상): 시작 화면 트로피 진행 바에서 달성한 구간을
 *  탭해서 받습니다. 절제된 보상 — 초반 10~20G · 중반 25~40G · 승급 구간은 상자(핵심 스킨은 상자 드롭 전용).
 *  중복 수령은 save.trophyRoad.claimed 로 영구 차단합니다. */
export const TROPHY_ROAD = [
  { id: 'tr100',  trophy: 100,  gold: 100 },
  { id: 'tr200',  trophy: 200,  gold: 150 },
  { id: 'tr300',  trophy: 300,  chest: 'rare' },              // C조 해금 — 에픽 상자 · 레어/에픽 스킨 · 챌린저 0.6%
  { id: 'tr400',  trophy: 400,  gold: 150 },
  { id: 'tr500',  trophy: 500,  gold: 200 },
  { id: 'tr600',  trophy: 600,  chest: 'challenger' },          // 🥉 챌린저 박스
  { id: 'tr700',  trophy: 700,  chest: 'epic', keys: 1 },       // B~A조 해금 — 마스터 상자 · 전설 스킨 · 프로 0.3%
  { id: 'tr800',  trophy: 800,  gold: 250 },
  { id: 'tr1000', trophy: 1000, gold: 300 },
  { id: 'tr1200', trophy: 1200, chest: 'probox', keys: 1 },     // 자강조 해금 — 선수/레전드 상자 · 히든 스킨 · 그랜드마스터 0.1%
  { id: 'tr1400', trophy: 1400, gold: 400 },
  { id: 'tr1600', trophy: 1600, gold: 500 },
  { id: 'tr1800', trophy: 1800, chest: 'pro', keys: 2 },        // 선수 승급
  { id: 'tr2000', trophy: 2000, chest: 'legend', keys: 2 },
  { id: 'tr2500', trophy: 2500, gold: 600, chest: 'pro' },
  { id: 'tr3000', trophy: 3000, chest: 'grandmaster', keys: 3, title: { id: 'title_grandmaster', name: '그랜드 마스터', icon: '👑', gold: false, kind: 'title' } },
  { id: 'tr3500', trophy: 3500, gold: 800, chest: 'epic' },
  { id: 'tr4000', trophy: 4000, chest: 'probox', keys: 3 },
  { id: 'tr4500', trophy: 4500, gold: 1000, chest: 'legend' },
  { id: 'tr5000', trophy: 5000, chest: 'grandmaster', keys: 5, gold: 2000, title: { id: 'title_final_gold', name: '최종 황금 칭호', icon: '🏆', gold: true, kind: 'title' } },
];
export const TROPHY_ROAD_MAX = 5000;
export const TROPHY_MAX = 5000;   // v1.29.24 — 트로피 상한 5,000 (트로피 로드 MAX와 동일)
export function arenaIndex(trophy) {
  const t = Math.max(0, Math.min(TROPHY_MAX, Math.round(trophy || 0)));
  let idx = 0;
  for (let i = 0; i < ARENAS.length; i++) if (t >= ARENAS[i].min) idx = i;
  return idx;
}
export function arenaOf(trophy) { return ARENAS[arenaIndex(trophy)]; }
export function arenaInfo(trophy) {
  const t = Math.max(0, Math.min(TROPHY_MAX, Math.round(trophy || 0)));
  const idx = arenaIndex(t);
  const arena = ARENAS[idx];
  const next = ARENAS[idx + 1] || null;
  const span = next ? (next.min - arena.min) : 1;
  const into = t - arena.min;
  return {
    trophy: t, index: idx, arena, next,
    into, span,
    pct: next ? Math.max(0, Math.min(1, into / span)) : 1,
    toNext: next ? Math.max(0, next.min - t) : 0,
  };
}
/* 시합 결과 트로피 증감 — 승리 +, 패배 소폭 -. 패배해도 현재 아레나 아래로는 떨어지지 않음 */
export const TROPHY_GAIN = { rookie: 24, mid: 32, pro: 40, elite: 48 };
export const TROPHY_LOSS = { rookie: 10, mid: 12, pro: 14, elite: 16 };
export const TROPHY_STYLE_BONUS = { defender: 0, attacker: 2, netter: 2, allround: 4 };

/* ============================================================
 * v1.28.57 — 난이도 4칸 삭제 → 트로피 조(리그) 기반 자동 AI 매칭 + 승급 도전 + 하위 조 도전
 *  · 시합 시작 버튼은 내 조를 표시하고, AI 실력은 내 트로피에 맞춰 4단계 파라미터를 곡선으로 보간합니다.
 *  · 승급 커트라인(D조 300 · C조 700 · B~A조 1200 · 자강 1800)에 닿으면 트로피가 cap되고
 *    '승급 도전전'이 해금됩니다. 승리해야 다음 조로 정식 승급 + 트로피 상한 해제.
 * ============================================================ */
/* 조별 기본 AI (도전 시 상대 난이도 · 승급전 상대 난이도) */
export const LEAGUE_AI_KEY = ['rookie', 'mid', 'pro', 'pro', 'elite'];
/* 하위 조 도전(도장깨기) 보상 — 친선 경기라 트로피 변동 0, 승리 시 소량 골드 */
export const LEAGUE_CHALLENGE_GOLD = [16, 28, 44, 64, 90];
/* 조별 도전 상대 스타일 */
export const LEAGUE_CHALLENGE_STYLE = ['defender', 'netter', 'attacker', 'allround', 'allround'];
/* 승급전 보상 골드·트로피 */
export const LEAGUE_PROMO = { gold: 180, trophy: 12, lossDrop: 15 };

/* ============================================================
 * v1.28.91 — 🔥 조 승급 보스전 (D→C · C→B · B→A · A→S · S조 최종 챔피언 보스)
 *   · 각 조 승급 커트라인(또는 승급 패배 직후 재도전)에 닿으면 일반 AI 대신 'BOSS 매치'가 열립니다.
 *   · 완전 오리지널 보스 5종(실존 선수 이름 금지) · 승리 시 정식 승급 + 보스 보상(🔑·상자·칭호).
 *   · ⚠️ 치트 금지: 순간이동·무한 스태미나 없음 — AI 와 같은 이동·체력·판정 코드 위에서
 *     난이도 파라미터(반응·이동·정확도)만 조정합니다. 지면 트로피 손실은 작고(BOSS_LOSS_DROP) 바로 재도전!
 * ============================================================ */
export const BOSS_LOSS_DROP = 8;                 // 보스전 패배 시 트로피 소폭 하락(15 → 8)
export const BOSS_FINAL_MIN = 1800;              // S조(선수) 최종 보스 관문 트로피
const BOSS_BASE = {
  netmaster: {
    key: 'boss_netmaster', name: '네트 마스터', who: '예린', whoEn: 'Yerin', vrm: 'boss_yerin', photo: './assets/boss_yerin.webp', tag: '전위 스페셜리스트', icon: '🎯', style: 'netter', slot: 0, promo: true,
    desc: '앞코트에서 헤어핀·푸시로 발을 묶는 네트플레이어 — 초보도 2~3판이면 넘을 수 있어요',
    line: '네트 앞을 지배한다… 짧은 공을 조심해!',
    diff: Object.assign({}, DIFF.rookie, {
      key: 'boss0', name: '네트 마스터', tag: '🔥 승급 BOSS', short: 'BOSS',
      /* v1.29.24 — 초보 밸런스: aiSpeed 3.75→3.62 · reaction 0.44→0.46 · reach 1.70→1.68 · aimErr 0.80→0.88 · read 0.20→0.16 · shuttle 1.0→0.95(느린 공) · aiErrMul 1.0→1.03 · missBase 0.085→0.090 · 나머지 체력/보조 유지 */
      aiSpeed: 3.62, aiAccel: 11.0, reaction: 0.46, reach: 1.68,
      aimErr: 0.88, smashChance: 0.03, dropChance: 0.46, netAttack: 0.62,
      stamina: 0.92, staminaDrain: 1.20, staminaMax: 75, staminaRegen: 0.9, guide: 0.85, assist: 0.30, aggr: 0.38, lineMargin: 1.10, read: 0.16,
      perfectR: 0.62, goodR: 1.12, shuttle: 0.95, tempo: 1.0, aiErrMul: 1.03, netRescue: 0.93, missBase: 0.090,
    }),
    kit: { shirt: 0x147a5a, shorts: 0x0c1a14, accent: 0x9dff5e, shoe: 0xf4f8ff, hair: 0x1d241c },
    aura: 0x4dffb0,
    reward: { keys: 1, chest: null, premium: 'challenger', title: { id: 'badge_promo', name: '승급 배지', icon: '🎖', gold: false, kind: 'badge' } },
  },
  wall: {
    key: 'boss_wall', name: '철벽 리시버', who: '아영', whoEn: 'Ayoung', vrm: 'boss_ayoung', photo: './assets/boss_ayoung.webp', tag: '지치지 않는 수비수', icon: '🧱', style: 'defender', slot: 1, promo: true,
    desc: '긴 랠리 · 하이클리어 · 드롭으로 코트를 넓게 씁니다 — 빈 곳을 흔들어 체력을 빼세요',
    line: '내 코트에 빈 곳은 없다… 계속 받아내 드리겠다!',
    diff: Object.assign({}, DIFF.mid, {
      key: 'boss1', name: '철벽 리시버', tag: '🔥 승급 BOSS', short: 'BOSS',
      /* v1.29.24 — 초보/중수 밸런스: aiSpeed 4.35→4.43 · reaction 0.28→0.285 · reach 1.75→1.83 · aimErr 0.60→0.70 · read 0.42→0.34 · shuttle 0.97→0.908 · aiErrMul 0.95→1.01 · missBase 0.052→0.066 · 플레이어 보조(perfectR 0.58·goodR 1.07·guide 0.80·assist 0.28·netRescue 0.95) */
      aiSpeed: 4.43, aiAccel: 13.5, reaction: 0.285, reach: 1.83,
      aimErr: 0.70, smashChance: 0.07, dropChance: 0.28, netAttack: 0.12,
      stamina: 1.15, staminaDrain: 0.90, staminaMax: 90, staminaRegen: 1.2, guide: 0.80, assist: 0.28, aggr: 0.34, lineMargin: 0.90, read: 0.34,
      perfectR: 0.58, goodR: 1.07, shuttle: 0.908, tempo: 1.0, aiErrMul: 1.01, netRescue: 0.95, missBase: 0.066,
    }),
    kit: { shirt: 0x1c4f66, shorts: 0x10161c, accent: 0x7fe8ff, shoe: 0xf2f6f8, hair: 0x2a1e15 },
    aura: 0x5fd8ff,
    reward: { keys: 1, chest: 'rare', title: null },
  },
  smasher: {
    key: 'boss_smasher', name: '스매시 헌터', who: '선우', whoEn: 'Seonwoo', vrm: 'boss_yuki', photo: './assets/boss_yuki.webp', tag: '파워 히터', icon: '💥', style: 'attacker', slot: 2, promo: true,
    desc: '조금이라도 뜨면 점프 스매시를 연사합니다 — 낮게 깔고 수비로 받아넘기세요',
    line: '높게 뜨는 순간이 너의 마지막이야!',
    diff: Object.assign({}, DIFF.pro, {
      key: 'boss2', name: '스매시 헌터', tag: '🔥 승급 BOSS', short: 'BOSS',
      /* v1.29.27 — 🩹 실기기 제보("야 나템 다있는데 유키 못깨는데 맞아?") 밸런스 긴급 수정:
       *  v1.29.24 오버튜닝 값이 5번 최종 보스 선우보다도 흉악했습니다(초능력급) → 3번 보스 정상 계단(아영 < 유키 < 세아 < 선우)으로 완화.
       *  aiSpeed 5.60→5.05 · aiAccel 21.0→16.5 · reaction 0.09→0.17 · read 0.90→0.68 · aimErr 0.24→0.42
       *  · aiErrMul 0.62→0.85 · missBase 0.015→0.032 · shuttle 1.06→1.00 · staminaDrain 0.66→0.82 · smashChance 0.50→0.42
       *  (파워 히터 정체성: smashChance 0.42 는 세아 0.34·선우 0.38 보다 높게 유지 · recov 1 공격형 스타일 유지) */
      recov: 1,
      aiSpeed: 5.05, aiAccel: 16.5, reaction: 0.17, reach: 1.88,
      aimErr: 0.42, smashChance: 0.42, dropChance: 0.16, netAttack: 0.30,
      stamina: 1.15, staminaDrain: 0.82, staminaMax: 109, staminaRegen: 1.75, guide: 0.60, assist: 0.12, aggr: 0.90, lineMargin: 0.60, read: 0.68,
      perfectR: 0.49, goodR: 0.95, shuttle: 1.00, tempo: 1.0, aiErrMul: 0.85, netRescue: 0.91, missBase: 0.032,
    }),
    kit: { shirt: 0xd92d3a, shorts: 0x15161a, accent: 0xff8a2f, shoe: 0xf4f4f2, hair: 0x2b2018 },
    aura: 0xff7a3c,
    reward: { keys: 2, chest: 'epic', premium: 'probox', title: null },
  },
  ruler: {
    key: 'boss_ruler', name: '코트 지배자', who: '세아', whoEn: 'Seah', vrm: 'boss_seah', photo: './assets/boss_seah.webp', tag: '전후위 올라운더', icon: '👑', style: 'allround', slot: 3, promo: true,
    desc: '전위·후위를 자유롭게 오가며 빈 곳을 찌릅니다 — 코너를 넓게 쓰고 리듬을 빼앗으세요',
    line: '이 코트의 주인은 나다… 어디로 보낼지 보여 보아라!',
    diff: Object.assign({}, DIFF.pro, {
      key: 'boss3', name: '코트 지배자', tag: '🔥 승급 BOSS', short: 'BOSS',
      /* v1.29.24 — 후반 보스 실전 밸런스(풀스택 유저): 풀스택 pro 봇 10/10(11-3.3) → 20판 12승(60% · 11-9·12-10·10-12 접전 다수).
       *  리커버리 recov 1 + aiSpeed 4.85→5.25 · aiAccel 14.2→17.0 · reaction 0.225→0.13 · reach 1.81→1.85 · aimErr 0.56→0.41
       *  + read 0.56→0.77 · aiErrMul 0.97→0.82 · missBase 0.039→0.026 · shuttle 0.995→1.03 · stamina 1.20/0.94/1.48/108 → 1.18/0.70/1.72/110 */
      recov: 1,
      aiSpeed: 5.25, aiAccel: 17.0, reaction: 0.13, reach: 1.85,
      aimErr: 0.41, smashChance: 0.34, dropChance: 0.30, netAttack: 0.50,
      stamina: 1.18, staminaDrain: 0.70, staminaMax: 110, staminaRegen: 1.72, guide: 0.54, assist: 0.07, aggr: 0.85, lineMargin: 0.50, read: 0.77,
      perfectR: 0.49, goodR: 0.95, shuttle: 1.03, tempo: 1.0, aiErrMul: 0.82, netRescue: 0.91, missBase: 0.026,
    }),
    kit: { shirt: 0x3b3f8f, shorts: 0x0d1017, accent: 0xf2c14e, shoe: 0xf2f2ee, hair: 0x100d0b },
    aura: 0xc9a2ff,
    reward: { keys: 3, chest: 'legend', title: { id: 'title_court_ruler', name: '코트 지배자', icon: '👑', gold: false, kind: 'title' } },
  },
  legend: {
    key: 'boss_legend', name: '전설 챔피언', who: '유키', whoEn: 'Yuki', vrm: 'boss_seonwoo', photo: './assets/boss_seonwoo.webp', tag: 'S조 최종 챔피언', icon: '🏆', style: 'allround', slot: 4, promo: false, final: true,
    desc: 'S조 최강의 최종 관문 — 반응속도·빈 공간 공략·심리전을 모두 쏟아부어야 합니다',
    line: '전설의 벽은 이렇게 높다… 모두 걸어 봐라!',
    diff: Object.assign({}, DIFF.elite, {
      key: 'boss4', name: '전설 챔피언', tag: '🔥 최종 BOSS', short: 'BOSS',
      /* v1.29.27 — 🔥 실기기 확정("방금 유키가 딱 최종 보스야" → "밸런스 딱맞아"): 5번 최종 보스 선우 = 구 유키(smasher)의 흉악 스펙 이식.
       *  reaction 0.11→0.09 · aiSpeed 5.42→5.60 · aiAccel 19.5→21.0 · read 0.85→0.90 · aimErr 0.35→0.24
       *  · aiErrMul 0.75→0.62 · missBase 0.021→0.015 · shuttle 1.0→1.06 · staminaDrain 0.72→0.66 · recov 1 유지.
       *  선우 정체성(올라운더/최종 챔피언) 유지: netAttack 0.58 · smashChance 0.38 · dropChance 0.28 · 스태미나 130 · 칭호/보상 그대로.
       *  계단: 1 예린 < 2 아영 < 3 유키(완화) < 4 세아 < 5 선우(=구 유키급) */
      recov: 1,
      aiSpeed: 5.60, aiAccel: 21.0, reaction: 0.09, reach: 1.88,
      aimErr: 0.24, smashChance: 0.38, dropChance: 0.28, netAttack: 0.58,
      stamina: 1.30, staminaDrain: 0.66, staminaMax: 130, staminaRegen: 1.72, guide: 0.56, assist: 0.10, aggr: 0.95, lineMargin: 0.35, read: 0.90,
      perfectR: 0.49, goodR: 0.95, shuttle: 1.06, tempo: 1.0, aiErrMul: 0.62, netRescue: 0.90, missBase: 0.015,
    }),
    kit: { shirt: 0x1a1a24, shorts: 0x0c0c12, accent: 0xffd24a, shoe: 0xffe9a8, hair: 0x1c1610 },
    aura: 0xffd24a,
    reward: { keys: 3, chest: 'legend', premium: 'grandmaster', title: { id: 'title_legend_gold', name: '전설 챔피언', icon: '🏆', gold: true, kind: 'title' } },
  },
};
/* 슬롯(0 D→C · 1 C→B · 2 B~A · 3 자강→선수 · 4 S조 최종) → 보스 정의 */
export const BOSSES = [BOSS_BASE.netmaster, BOSS_BASE.wall, BOSS_BASE.smasher, BOSS_BASE.ruler, BOSS_BASE.legend];
export function bossOfSlot(slot) { const i = slot | 0; return (i >= 0 && i < BOSSES.length) ? BOSSES[i] : null; }
/* v1.29.27 — 보스 5인방 고유 VRM·초상화. 표시 이름은 사용자 확정으로 맞교환됨: 3번 선우 = boss_yuki/seonwoo.vrm(검은 장발+네이비 재킷) · 5번 유키 = boss_seonwoo/yuki.vrm(흑발+빨간 눈) — 파일명은 그대로, 표시 이름만 교환 */
export const BOSS_VRM_IDS = ['boss_yerin', 'boss_ayoung', 'boss_yuki', 'boss_seah', 'boss_seonwoo'];
export function bossVrmId(slot) { const i = slot | 0; return (i >= 0 && i < BOSS_VRM_IDS.length) ? BOSS_VRM_IDS[i] : null; }
export function bossLabel(b) { return b ? ((b.who ? b.who + ' · ' : '') + b.name) : ''; }
export function bossRewardText(b) {
  const r = (b && b.reward) || {};
  const bits = [];
  if (r.keys) bits.push('🔑 +' + r.keys);
  if (r.chest && CHEST_TYPES[r.chest]) bits.push(CHEST_TYPES[r.chest].name + ' +1');
  if (r.premium && CHEST_TYPES[r.premium]) bits.push((CHEST_TYPES[r.premium].boxIcon || '🎁') + ' ' + CHEST_TYPES[r.premium].name + ' +1');
  if (r.title) bits.push((r.title.gold ? '황금 칭호 ' : '칭호 ') + r.title.name);
  return bits.join(' · ');
}

const DIFF_NUM_KEYS = ['aiSpeed', 'aiAccel', 'reaction', 'reach', 'aimErr', 'smashChance', 'dropChance', 'netAttack',
  'stamina', 'staminaDrain', 'staminaMax', 'staminaRegen', 'guide', 'assist', 'aggr', 'lineMargin', 'read', 'perfectR', 'goodR', 'shuttle', 'tempo', 'aiErrMul', 'netRescue', 'missBase'];
function lerpDiff(a, b, k) {
  const out = { key: k < 0.5 ? a.key : b.key, name: b.name, tag: b.tag, short: b.short };
  DIFF_NUM_KEYS.forEach((n) => { out[n] = a[n] + (b[n] - a[n]) * k; });
  return out;
}
/* 트로피에 따른 자동 AI 난이도 — D조 rookie → C조 mid → B~A조 mid~pro → 자강 pro → 선수 elite 곡선 */
/* v1.28.91 — 매 프레임 activeDiff()→autoDiff() 가 lerpDiff 객체·pts 배열을 새로 만들던 것(GC) 캐시로 제거 */
const _autoDiffCache = new Map();
export function autoDiff(trophy) {
  const t = Math.max(0, Math.min(TROPHY_MAX, Math.round(trophy || 0)));
  const cached = _autoDiffCache.get(t);
  if (cached) return cached;
  const pts = [
    [0, DIFF.rookie],
    [300, DIFF.mid],
    [700, lerpDiff(DIFF.mid, DIFF.pro, 0.55)],
    [1200, DIFF.pro],
    [1800, DIFF.elite],
  ];
  let d;
  if (t <= pts[0][0]) d = pts[0][1];
  else if (t >= pts[pts.length - 1][0]) d = pts[pts.length - 1][1];
  else {
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      if (t >= a[0] && t <= b[0]) { d = lerpDiff(a[1], b[1], (t - a[0]) / (b[0] - a[0])); break; }
    }
  }
  const key = t < 300 ? 'rookie' : (t < 700 ? 'mid' : (t < 1800 ? 'pro' : 'elite'));
  const arena = ARENAS[arenaIndex(t)];
  const out = Object.assign({}, d, { key, auto: true, name: arena.name + ' AI', short: DIFF[key].short, tag: arena.name + ' 매치' });
  if (_autoDiffCache.size > 64) _autoDiffCache.clear();
  _autoDiffCache.set(t, out);
  return out;
}
/* 다음 조 승급 커트라인 (최상위 조면 null) */
export function leagueCap(unlockedLeague) {
  const unl = Math.max(0, Math.min(ARENAS.length - 1, unlockedLeague | 0));
  return unl < ARENAS.length - 1 ? ARENAS[unl + 1].min : null;
}
export function leagueDiffKey(unlockedLeague) {
  return LEAGUE_AI_KEY[Math.max(0, Math.min(ARENAS.length - 1, unlockedLeague | 0))];
}

/* ---------------- 상자 (최대 4칸 · 1개씩 잠금 해제) ---------------- */
export const CHEST_SLOTS = 4;
/* v1.28.52 — 기존 '골드 즉시 열기'를 🔑 열쇠 시스템으로 통합했습니다.
 *  · 열쇠 1개 가격은 고정 400G (골드로 구매: buyKey). 어떤 상자든 열쇠 1개를 꽂으면 기다리지 않고 바로 열립니다.
 *  · 불변식: 열쇠 가격(400G) > 최대 반환 코인(선수 상자 150G) · > 몇 판 승리 골드(초보 승리 ≈ 45~50G → 8판 안팎).
 *  · 상자는 여전히 상자에서만 스킨이 나옵니다(스킨 골드 구매 불가 · 핵심 스킨 = 상자 드롭 전용).
 *  · v1.28.52 — 상자 반환 코인도 약 28% 하향: 8~14/18~32/38~66/70~126/110~210 → 6~10/13~23/27~47/50~90/80~150.
 *  · 잠금해제 시간(v1.28.52): 20/120/300/720/1500초 그대로. */
export const KEY = {
  price: 400,        // 골드로 사는 🔑 열쇠 1개 가격 (고정)
  start: 0,
  maxStack: 99,
};
/* v1.28.66 — 상자 6종 체계 (사용자 확정 수치 — 그대로 구현)
 *   · grade = 상자 자체 등급(1~6) → 스킨 등급 확률표 CHEST_GRADE_SKIN_PCT[grade] 를 그대로 사용합니다.
 *     (일반 상자 grade 1 → 일반 75% · 고급 25% 뿐이라 에픽/레전드/히든 = 0%)
 *   · keyCost = 즉시 열 때 필요한 🔑 열쇠 개수(1 · 1 · 2 · 3 · 5 · 8)
 *   · unlockSec = 잠금 해제 시간(60 · 600 · 1800 · 7200 · 21600 · 43200초 = 1분·10분·30분·2시간·6시간·12시간)
 *   · skinChance = 상자 1개를 열 때 스킨(파츠)이 나올 확률 — v1.29.24 사용자 확정: 일반 40 · 레어 60 · 에픽 80 · 마스터/선수/레전드 100% 확정!
 *     (부족한 확률만큼은 골드+스킬 조각 · 등급별 비율표 CHEST_GRADE_SKIN_PCT 는 그대로 유지)
 *   · img = 상자 6종 디자인 #2 아트(assets/chests/chest-{id}.png · 투명 PNG 256×256) */
export const CHEST_TYPES = {
  wood:   { id: 'wood',   name: '일반 상자',   short: '일반', grade: 1, color: '#c98a4b', edge: '#8f5c2a', tier: 0, unlockSec: 60,    keyCost: 1, coin: [6, 10],    shard: [0, 0],  skinChance: 0.40, img: 'assets/chests/chest-wood.png',   dupShards: [1, 2] },
  rare:   { id: 'rare',   name: '레어 상자',   short: '레어', grade: 2, color: '#7fb6e0', edge: '#4a7fa8', tier: 1, unlockSec: 600,   keyCost: 1, coin: [13, 23],   shard: [0, 0],  skinChance: 0.60, img: 'assets/chests/chest-rare.png',   dupShards: [2, 3] },
  epic:   { id: 'epic',   name: '에픽 상자',   short: '에픽', grade: 3, color: '#ffc24b', edge: '#c28416', tier: 2, unlockSec: 1800,  keyCost: 2, coin: [27, 47],   shard: [0, 0],  skinChance: 0.80, img: 'assets/chests/chest-epic.png',   dupShards: [3, 5] },
  master: { id: 'master', name: '마스터 상자', short: '마스터', grade: 4, color: '#b78bff', edge: '#6f4fc0', tier: 3, unlockSec: 7200,  keyCost: 3, coin: [50, 90],   shard: [0, 0],  skinChance: 1.00, img: 'assets/chests/chest-master.png', dupShards: [5, 7] },
  pro:    { id: 'pro',    name: '선수 상자',   short: '선수', grade: 5, color: '#9be04a', edge: '#4c8a14', tier: 4, unlockSec: 21600, keyCost: 5, coin: [80, 150],  shard: [0, 0],  skinChance: 1.00, img: 'assets/chests/chest-pro.png',    dupShards: [8, 12] },
  legend: { id: 'legend', name: '레전드 상자', short: '레전드', grade: 6, color: '#ffd24a', edge: '#a86a10', tier: 5, unlockSec: 43200, keyCost: 8, coin: [140, 240], shard: [0, 0],  skinChance: 1.00, img: 'assets/chests/chest-legend.png', dupShards: [12, 16] },
  /* v1.29.24 — 비매품 프리미엄 등급 박스 3종 (상점 판매 절대 X · 사다 못 하고 드롭/보스/트로피 보상 전용)
   *   · premium:true — 열면 '미보유 4파츠 풀세트 1벌'이 100% 확정 지급(grades 확률로 등급 선택, 미보유 우선)
   *   · 해당 등급 풀세트를 다 보유하면 exhausted 대량 스킬 조각 + 골드로 자동 전환
   *   · CHEST_ORDER(상자 6종 확률표·상점 3상자)에는 넣지 않습니다 — 상점 비매품!
   *   · img = 사용자 원본 크롭 아트(assets/chests/box-*.webp) 그대로
   *   · grades = 박스 등급 확률(%), 합계 정확히 100 */
  challenger:  { id: 'challenger',  name: '챌린저 박스',      short: '챌린저',  premium: true, boxIcon: '🥉', grade: 3, color: '#3f9bff', edge: '#124a94', tier: 6, unlockSec: 1800, keyCost: 1, coin: [0, 0], shard: [0, 0], skinChance: 1, img: 'assets/chests/box-challenger.webp',  dupShards: [0, 0], grades: { a: 50, r: 40, e: 10 }, exhausted: { shard: 0, gold: 10000 } },
  probox:      { id: 'probox',      name: '프로 박스',        short: '프로', premium: true, boxIcon: '🥈', grade: 4, color: '#ffb347', edge: '#a85e0a', tier: 6, unlockSec: 1800, keyCost: 1, coin: [0, 0], shard: [0, 0], skinChance: 1, img: 'assets/chests/box-pro.webp',       dupShards: [0, 0], grades: { a: 20, r: 50, e: 25, l: 5 }, exhausted: { shard: 0, gold: 20000 } },
  grandmaster: { id: 'grandmaster', name: '그랜드 마스터 박스', short: '그랜드', premium: true, boxIcon: '👑', grade: 6, color: '#b06bff', edge: '#5a1fa8', tier: 6, unlockSec: 1800, keyCost: 1, coin: [0, 0], shard: [0, 0], skinChance: 1, img: 'assets/chests/box-grandmaster.webp', dupShards: [0, 0], grades: { e: 50, l: 30, h: 20 }, exhausted: { shard: 0, gold: 40000 } },
};
export const CHEST_ORDER = ['wood', 'rare', 'epic', 'master', 'pro', 'legend'];
export const PREMIUM_BOX_ORDER = ['challenger', 'probox', 'grandmaster'];
/* v1.29.24 — 리그별 프리미엄 박스 잭팟 드롭(시합 승리 시) — D조 0%(잠김) · C조 0.6% · B~A조 0.9% · 자강조~선수 1.0% */
export const PREMIUM_DROP_BY_ARENA = [
  { arena: 'd', label: 'D조',      totalPct: 0,   rows: [] },
  { arena: 'c', label: 'C조',      totalPct: 0.6, rows: [{ id: 'challenger', pct: 0.6 }] },
  { arena: 'b', label: 'B~A조',    totalPct: 0.9, rows: [{ id: 'challenger', pct: 0.6 }, { id: 'probox', pct: 0.3 }] },
  { arena: 'm', label: '자강조',   totalPct: 1.0, rows: [{ id: 'challenger', pct: 0.6 }, { id: 'probox', pct: 0.3 }, { id: 'grandmaster', pct: 0.1 }] },
  { arena: 'p', label: '선수',     totalPct: 1.0, rows: [{ id: 'challenger', pct: 0.6 }, { id: 'probox', pct: 0.3 }, { id: 'grandmaster', pct: 0.1 }] },
];
export function premiumDropTable(arenaIdx) {
  const i = Math.max(0, Math.min(PREMIUM_DROP_BY_ARENA.length - 1, arenaIdx == null ? 0 : arenaIdx | 0));
  const t = PREMIUM_DROP_BY_ARENA[i];
  return { arena: t.arena, label: t.label, totalPct: t.totalPct, rows: t.rows.map((r) => Object.assign({}, r, { name: CHEST_TYPES[r.id].name, img: CHEST_TYPES[r.id].img })) };
}
/* v1.28.66 — 스킨 미등장(운 없음) 시 알짜 보상: 골드 +50% · 스킬 조각 +1장 */
/* v1.29.24 — 스킨 미등장 시 골드 +50%만 (스킬 조각 +1 제거 — 조각은 레벨업에서만) */
export const CHEST_NOSKIN_BONUS = { coinMul: 1.5, shardAdd: 0 };
/* v1.28.66 — 설정 '📊 상자 확률표' · 검증 공용: CHEST_TYPES + CHEST_GRADE_SKIN_PCT 로 동적 생성 */
export function chestTypeOdds() {
  return CHEST_ORDER.map((id) => {
    const t = CHEST_TYPES[id];
    const row = CHEST_GRADE_SKIN_PCT[t.grade] || {};
    const skin = Object.keys(row).map((g) => {
      const gd = SKIN_GRADE_BY_NUM[g] || { key: 'n', name: '', color: '#9aa6b0' };
      return { grade: Number(g), key: gd.key, name: gd.name, color: gd.color, pct: row[g] };
    });
    const bonus = CHEST_GRADE_BONUS[t.grade] || CHEST_GRADE_BONUS[1];
    return {
      id: t.id, name: t.name, short: t.short, grade: t.grade, color: t.color, edge: t.edge, img: t.img,
      unlockSec: t.unlockSec, keyCost: t.keyCost, skinChance: Math.round(t.skinChance * 100), skin,
      bonus, coin: t.coin, shard: t.shard, dupShards: t.dupShards,
      epicPct: row[4] || 0, legendPct: (row[5] || 0) + (row[6] || 0),
    };
  });
}
/* v1.28.66 — 아레나별 승리 상자 드롭 가중치 표(확률표 모달용) */
export function arenaChestOdds() {
  return ARENAS.map((a) => {
    const keys = Object.keys(a.chests || {});
    const total = keys.reduce((s, k) => s + a.chests[k], 0) || 1;
    return { id: a.id, name: a.name, sub: a.sub, icon: a.icon, rows: keys.map((k) => ({ id: k, name: (CHEST_TYPES[k] || {}).name || k, w: a.chests[k], pct: Math.round((a.chests[k] / total) * 1000) / 10 })) };
  });
}
export const PART_RARITY_ORDER = ['c', 'r', 'e', 'l'];
export function rarityAllowed(rarity, arenaIdx) {
  const max = (ARENAS[arenaIdx] || ARENAS[0]).partMax;
  return PART_RARITY_ORDER.indexOf(rarity) <= PART_RARITY_ORDER.indexOf(max);
}

/* ---------------- 스킬 조각 (카드) 레벨업 비용 ----------------
 *  lv 0→1: 조각 1 + 코인 120 …  lv 4→5: 조각 14 + 코인 1600 */
/* v1.29.24 — 스킬 조각 과잉 제거: 116→400장(스킬당 100장 · Lv44 131장 → 400장은 Lv.99) · 코인 비용 ×5 (13,360→66,800G)
 *  v1.29.24 — 2년 실측 보정: [2,5,12,26,55](스킬당 100장·총 400장) → [2,4,10,18,36](스킬당 70장·총 280장)
 *   · 실제 레벨업 조각은 해금 순서때문에 Lv100 까지 gale 138 · flame 113 · iron 89 · time_freeze 71 장 배분
 *   · → 후반 해금 스킬(time_freeze)도 레벨업만으로 만렙 가능(70장 = Lv≈99) · 완료 시점 ≈ 715~724일 */
export const SKILL_SHARD_NEED = [2, 4, 10, 18, 36];
export const SKILL_COIN_COST = [600, 1200, 2400, 4500, 8000];
export function skillShardNeed(lv) { return SKILL_SHARD_NEED[Math.max(0, Math.min(SKILL_MAX - 1, lv | 0))]; }
export function skillCoinCost(lv) { return SKILL_COIN_COST[Math.max(0, Math.min(SKILL_MAX - 1, lv | 0))]; }

/* ---------------- 라켓 스킨 등급 보너스 ----------------
 *  일반 0 · 레어 주옵션 +3% · 에픽 주+보조 +5% · 전설 주+보조+나머지 +8%
 *  장착 파츠 전체를 합산하되 능력치별 상한 +10% (밸런스 붕괴 방지) */
export const SLOT_BONUS_STATS = {
  frame: ['speed', 'smash'], string: ['smash', 'speed'], grip: ['stamina', 'speed'],
  stencil: ['smash', 'stamina'], charm: ['stamina', 'smash'], effect: ['smash', 'speed'],
};
export const RARITY_PCT = { c: 0, r: 0.03, e: 0.05, l: 0.08 };
export const RACKET_BONUS_CAP = 0.10;
export const BONUS_STAT_NAME = { speed: '이속', smash: '스매시', stamina: '체력' };
export function partBonusList(slot, rarity) {
  const pct = RARITY_PCT[rarity] || 0;
  if (!pct) return [];
  const pair = SLOT_BONUS_STATS[slot] || ['speed', 'smash'];
  if (rarity === 'r') return [{ stat: pair[0], pct }];
  if (rarity === 'e') return [{ stat: pair[0], pct }, { stat: pair[1], pct }];
  return [{ stat: 'speed', pct }, { stat: 'smash', pct }, { stat: 'stamina', pct }];
}
export function partBonusText(slot, rarity) {
  const list = partBonusList(slot, rarity);
  if (!list.length) return '능력치 보너스 없음';
  return list.map((b) => BONUS_STAT_NAME[b.stat] + ' +' + Math.round(b.pct * 100) + '%').join(' · ');
}

/* ---------------- 콤보 발동 (3 · 5 · 10) ----------------
 *  시각·타격 효과 + 코인 보너스 + 짧은 리듬 버프(이동·스매시) */
export const COMBO_STEPS = [3, 5, 10];
export const COMBO_COINS = { 3: 1, 5: 4, 10: 8 };    // v1.28.52 코인 수급 추가 하향(2/5/12 → 1/4/8)
export const COMBO_BUFF = { 3: 0.02, 5: 0.04, 10: 0.07 };
export const COMBO_COLORS = { c: '#c6f24e', r: '#4aa3ff', e: '#a678ff', l: '#ffd24a' };

/* ---------------- 훈련장 6구질 3D 발사기 ---------------- */
export const TRAINING_SHOTS = [
  { key: 'drop',    name: '드롭',    icon: '🪶', kind: 'drop',  angle: 14,  z: -2.0, spread: 0.6,  desc: '네트 앞으로 살짝 떨어지는 공' },
  { key: 'smash',   name: '스매시',  icon: '💥', kind: 'smash', angle: -18, z: -2.7, spread: 0.5,  desc: '높은 타점에서 내려꽂는 강타' },
  { key: 'under',   name: '언더',    icon: '🌈', kind: 'clear', angle: 50,  z: -4.0, spread: 0.8,  desc: '깊게 높이 띄우는 수비 리프트' },
  { key: 'hairpin', name: '헤어핀',  icon: '🪡', kind: 'net',   angle: 12,  z: -1.4, spread: 0.3,  desc: '네트에 바짝 붙여 흘리는 공' },
  { key: 'drive',   name: '드라이브', icon: '➡️', kind: 'drive', angle: 5,   z: -3.2, spread: 0.7,  desc: '낮고 빠른 플랫 드라이브' },
  { key: 'push',    name: '푸시',    icon: '⚡', kind: 'drive', angle: 2,   z: -1.9, spread: 0.45, desc: '네트 앞으로 밀어 넣는 속공' },
];
export function feederShot(key) { return TRAINING_SHOTS.find((s) => s.key === key) || TRAINING_SHOTS[0]; }
export const FEEDER = {
  lives: 3,
  hitGold: 1,          // v1.28.36 — 정상 타구 1회 기본 1골드
  comboGoldStep: 1,    // 콤보가 쌓일 때마다 +1골드 (1콤보 1G · 2콤보 2G …)
  hitGoldCap: 2,       // v1.29.24 — 1타 최대 4→2골드 (콤보 상한 축소 · 파밍 차단)
  hitExp: 1,           // v1.29.24 — 타당 EXP 2→1
  dailyGoldCap: 500,   // v1.29.24 — 일일 보상 상한(하루 최대 500G)
  dailyExpCap: 200,    // v1.29.24 — 일일 보상 상한(하루 최대 200EXP) · 상한 후에도 연습은 무료 계속
  baseDelay: 1.35, minDelay: 0.62,   // 발사 간격(초)
  speedStep: 0.035,                  // 콤보 1당 구속 +3.5%
  maxSpeedMult: 1.5,                 // 최대 x1.5
  delayStep: 0.045,                  // 콤보 1당 발사 간격 -0.045초
  maxSpeedLv: 16,                    // 속도·간격 상승 상한 콤보 구간(HUD 게이지 기준)
  every: 2, perfectBonus: 0, comboCoin: 0,
};
/** v1.28.36 — 콤보 연동 타격 골드: min(5, 1 + (combo-1)) = min(5, combo). */
export function feederHitGold(combo) {
  return Math.min(FEEDER.hitGoldCap, FEEDER.hitGold + FEEDER.comboGoldStep * Math.max(0, (combo | 0) - 1));
}
/** v1.28.36 — 콤보가 오를수록 공이 빨라집니다(1콤보 x1.00 → 상한 x1.50). */
export function feederSpeedMult(combo) {
  return 1 + Math.min(FEEDER.maxSpeedMult - 1, FEEDER.speedStep * Math.max(0, (combo | 0) - 1));
}
/** v1.28.36 — 미스: 목숨 -1 · 콤보/속도 단계 초기화(공 빨라짐·골드 보너스 원복) */
export function feederMissReset(t) {
  if (!t) return t;
  t.lives -= 1;
  t.combo = 0;
  t.speedLv = 0;
  t.speedMult = 1;
  return t;
}
/** v1.28.36 — 콤보가 오를수록 발사 간격이 짧아집니다(1.35초 → 0.62초). */
export function feederDelay(combo) {
  return Math.max(FEEDER.minDelay, FEEDER.baseDelay - FEEDER.delayStep * Math.max(0, (combo | 0) - 1));
}

/* ============================================================
 * v1.28.19 — 시그니처 2종
 *   A. 시속 전광판(km/h) · 인생 스매시 슬로모션 리플레이 · 9:16 공유 카드
 *   B. 실전 전술 챌린지 (일일 3개 · 아레나 티어별 도전 단계)
 * ============================================================ */

/* 시속 전광판을 띄우는 구질 — 스매시 계열 + 드라이브 (물리 속도 × 3.6 = km/h) */
export const SPEED_BADGE = {
  shots: ['smash', 'jumpSmash', 'jumpCut', 'kill', 'drive'],
  smashShots: ['smash', 'jumpSmash', 'jumpCut', 'kill'],
  holdMs: 1500,
};

/* 실전 전술 챌린지 — 실제 배드민턴 전술 미션 (일반 전술 용어만 · 실존 선수 이름 없음)
 *  tier: 이 아레나 단계부터 오늘의 도전 풀에 들어옵니다 (0 D조 → 4 선수)
 *  goal: 클리어에 필요한 달성 횟수 (smash_course 는 직선 1 + 대각 1 = 2) */
export const TACTIC_CHALLENGES = [
  /* v1.28.57 — 보상을 '오늘 3개 모두 완료 → 🔑 열쇠 1개'(하루 1한도 · 400G 가치)로 통합하고,
   *  목표 수치를 오래 걸리는 누적형(스매시 50회 등)으로 상향했습니다. */
  { id: 't_smash50', name: '스매시 50회', icon: '💥', goal: 50, tier: 0, desc: '싱글 경기에서 스매시·점프 스매시·점프 컷 성공 누적' },
  { id: 't_drop15', name: '드롭·헤어핀 15득점', icon: '🪶', goal: 15, tier: 0, desc: '드롭·헤어핀·크로스로 점수 내기' },
  { id: 't_clean5', name: '무범실 5연속', icon: '✨', goal: 5, tier: 0, desc: '범실 없이 연속 5득점 달성' },
  { id: 't_rankwin5', name: '랭크 시합 5승', icon: '🏆', goal: 5, tier: 0, desc: '랭크 시합(자동 매칭·승급전) 5승' },
  { id: 't_three15', name: '3구 압박 15회', icon: '⚡', goal: 15, tier: 1, desc: '내 서브 후 3구 이내 득점' },
  { id: 't_corner20', name: '코너 흔들기 20회', icon: '🧭', goal: 20, tier: 1, desc: '서로 다른 코너 2곳을 찌른 뒤 대각 마무리' },
  { id: 't_defend10', name: '수비→역습 10회', icon: '🛡️', goal: 10, tier: 2, desc: '상대 스매시 2회를 받아낸 뒤 득점' },
];
export function tacticChallenge(id) { return TACTIC_CHALLENGES.find((c) => c.id === id) || null; }
/* 아레나 단계별 오늘의 도전 풀 — D조 4개(그중 3개 뽑기) · C조 5개 · B~A조 6개 · 자강조 이상 7개 */
export function tacticPool(arenaIdx) {
  const idx = Math.max(0, Math.min(ARENAS.length - 1, arenaIdx | 0));
  const all = TACTIC_CHALLENGES.slice().sort((a, b) => (a.tier - b.tier) || (TACTIC_CHALLENGES.indexOf(a) - TACTIC_CHALLENGES.indexOf(b)));
  const allowed = all.filter((c) => c.tier <= idx);
  const fill = all.filter((c) => c.tier > idx);
  const take = Math.min(all.length, Math.max(4, idx + 4));
  return allowed.concat(fill).slice(0, take);
}
/* 오늘의 전술 도전 3개를 모두 완료하면 받는 보상 — 🔑 열쇠 1개 (하루 1한도) */
export const TACTIC_KEY_REWARD = 1;
function dayHash(s) { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; }
/* 날짜·아레나 단계로 정해지는 오늘의 전술 도전 3개 (같은 날 같은 단계면 항상 같은 3개) */
export function dailyTacticIds(dateStr, arenaIdx) {
  const pool = tacticPool(arenaIdx);
  const n = pool.length;
  const start = dayHash(String(dateStr || '')) % n;
  const ids = [];
  for (let i = 0; i < 3; i++) {
    const c = pool[(start + i) % n];
    if (ids.indexOf(c.id) < 0) ids.push(c.id);
  }
  return ids;
}

/* 9:16 인스타 스토리 공유 카드 */
export const SHARE_CARD = { w: 1080, h: 1920 };

/* ============================================================
 * v1.28.62 — 피더 공 4단계 인터랙티브 실전 튜토리얼
 *   · 1 이동 → 2 서브 → 3 클리어 → 4 드롭 → 5 헤어핀 → 6 드라이브 → 7 푸시 → 8 스매시 → 9 수비 커트
 *   · 각 단계: 실제로 공을 한 번 쳐 보고(이동은 착지 링 진입) 성공하면 다음 단계로
 *   · guide.dir: 'up'|'down'|'flat'|'move', guide.power: 'strong'|'soft'
 *   · expect: 이번 스와이프로 나와야 하는 실제 구질 키(SHOT)
 *   · incoming: 피딩 머신이 띄울 공(종류 kind · 각도 angle · 착지 목표 tx/tz · 상대 타구 표기 shotType)
 * ============================================================ */
export const TUTORIAL_REWARD = { keys: 1, coins: 150, chest: 'wood', gradeShards: { n: 8 } };   /* v1.28.91 — 완료 보상: 일반 상자 1개 + 🔑 열쇠 1개 (+150 G) · v1.29.24 — ✨ 일반 파편 +8 (첫 합성 체험) */
/* v1.28.66 — 튜토리얼 3대 교정 (사용자 실기기 피드백):
 *  · "너무빨라" → 피더 공 속도 0.65× (0.60~0.70 범위) · 발사 전 준비 여유 1.0초(0.8~1.2초) + 시각 신호
 *  · "가려서 안보이고" → 가이드는 오른쪽 빈 코트 여백 · 문구/라벨은 상단/하단 여백(style.css v1.28.66)
 *  · "그어지는대로 하는데 잘안되는거 같아" → tutorial 모드 판정 완화(shotmap TUT_*) + 원인별 한 줄 힌트 */
export const TUTORIAL_SHUTTLE_SLOW = 0.65;
export const TUTORIAL_READY_SEC = 1.0;
/* v1.29.24 — 미보유 스킨·파츠를 탭했을 때 "이건 뭘 하면 얻을 수 있어요?" 1줄 안내 (등급별 · 상자 확률표 CHEST_GRADE_SKIN_PCT 기준) */
export const SKIN_HOWTO = {
  /* v1.29.24 — 오늘의 상점·가격 안내를 등급별 통일 가격표(PART_PRICE_BY_GRADE)와 동기화: 일반 1,000G · 고급 2,000G · 레어 5,000G · 에픽 10,000G · 레전드 20,000G */
  n: '일반·레어 상자 · 오늘의 상점(1,000G) · 파편 합성',
  a: '일반·레어·에픽 상자 · 오늘의 상점(2,000G) · 파편 합성',
  r: '레어·에픽·마스터 상자 · 오늘의 상점(5,000G) · 파편 합성',
  e: '에픽·마스터·선수 상자 · 오늘의 상점(🔑15 · 10,000G) · 파편 합성',
  l: '마스터(8%)·선수(20%)·레전드(40%) 상자 · 오늘의 상점(🔑35 · 20,000G) · 파편 합성 · 프리미엄 박스',
  h: '레전드 상자(60%) · 마스터(2%)·선수(5%) 상자 · 그랜드마스터 박스 · 파편 합성',
};
export function skinHowToGet(skinId) {
  const sk = skinById(skinId);
  const k = sk ? (sk.rarity || 'n') : 'n';
  return SKIN_HOWTO[k] || SKIN_HOWTO.n;
}
/* v1.29.24 — 튜토리얼·온보딩에서 핵심 재화를 소개하는 1줄: "이건 ○○하면 얻을 수 있어요!" */
export const OBTAIN_LINE = '🎁 상자·💰 골드 = 이기면 받아요! · 🔑 열쇠 = 출석·15연승·보스에서 받아요! · 🎒 파츠 = 상자·상점에서 받아요!';

/* ============================================================
 * v1.29.24 — 🎓 튜토리얼 전면 재제작 (승우 님: "튜토리얼 잘좀해봐" · "개이상해" · "1번 튜토리얼좀 잘깍아봐")
 *   1막 · 5구질 코트 실습: 1/5 서브 → 2/5 클리어 → 3/5 드롭 → 4/5 언더 → 5/5 스매시
 *     · 각 단계는 '1회 성공 즉시 통과' (✅ + 경쾌한 차임) · 공은 느리고 친절하게(단계별 slow)
 *     · 상단 1줄 진행 바(1/5 서브 · 위로 쓱!) + 코트 위 부드러운 반투명 스와이프 화살표 + 우상단 [건너뛰기] 항상 노출
 *     · 옛 떠다니는 손가락(👆)·다중 설명 박스·조이스틱 이동 단계는 제거
 *   2막 · 상자 열기 체험(로비 일반 상자 슬롯 스포트라이트 → 1탭 개봉) · 3막 · 가방 장착 체험(가방 → 내 파츠 탭 → 파츠 카드 1탭 장착)
 *   · guide.dir: 'up'|'down' · guide.power: 'strong'|'soft' (화살표 길이·굵기·색)
 *   · cue: 진행 바에 붙는 한 줄 지시 · expect: 이번 스와이프로 나와야 하는 구질 키(SHOT)
 *   · incoming: 피딩 머신이 띄울 공(종류 kind · 각도 angle · 착지 목표 tx/tz)
 * ============================================================ */
export const TUTORIAL_STEPS = [
  { id: 'serve', no: 1, title: '서브', cue: '위로 쓱!',
    guide: { dir: 'up', power: 'soft' }, expect: ['serveLong'], slow: 0.65,
    px: 0, pz: -2.2, timeLimit: 14 },
  { id: 'clear', no: 2, title: '클리어', cue: '위로 깊게 쭉!',
    guide: { dir: 'up', power: 'strong' }, expect: ['clear'], slow: 0.52,
    /* v1.29.27 — 🦶 후위에서 오버헤드로: 후위(tz -5.0)로 높고 여유 있게(58° · slow 0.52) */
    px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 58, tx: 0, tz: -5.0 }, timeLimit: 16 },
  { id: 'drop', no: 3, title: '드롭', cue: '앞으로 살살 톡!',
    guide: { dir: 'up', power: 'soft' }, expect: ['drop', 'crossDrop', 'net'], slow: 0.46,
    /* v1.29.27 — 드롭도 뒤에서: 후위(tz -4.9)로 높게(60°) 띄워 후위 오버헤드에서 살살 */
    px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 60, tx: 0, tz: -4.9 }, timeLimit: 16 },
  { id: 'under', no: 4, title: '언더', cue: '낮은 공, 아래에서 위로!',
    guide: { dir: 'up', power: 'strong' }, expect: ['under'], slow: 0.55,
    /* v1.29.27 — 언더는 전위(네트 앞)로 낮고 짧게(22° · tz -1.65) */
    px: 0, pz: -1.5, incoming: { kind: 'net', angle: 22, tx: 0, tz: -1.65 }, timeLimit: 16 },
  { id: 'smash', no: 5, title: '스매시', cue: '높이 뜬 찬스볼, 아래로 팍!',
    guide: { dir: 'down', power: 'strong' }, expect: ['smash'], slow: 0.42, impact: true,
    /* v1.29.27 — 🎓 5/5 스매시: 후위(tz -4.9)로 높고(62°) 느리게(slow 0.42) 띄워 머리 위에서 여유 있게.
     *  (기존: tz -3.0 중위·55°·slow 0.50 → 타점 창이 짧고 1.5m 아래면 drive, 비스듬한 ↓는 flat→drive) */
    px: 0, pz: -4.3, incoming: { kind: 'clear', angle: 62, tx: 0, tz: -4.9 }, timeLimit: 16 },
];

/* v1.28.62 — 관리자 모드 인증: 평문 코드를 JS 에 두지 않고 SHA-256 해시만 비교합니다.
 *  v1.28.69 — 공백·하이픈·긴 대시(– —)·언더바를 무시한 정규화 코드도 허용:
 *   정규화 전 원문 해시(hash) 또는 구분자 제거형 해시(hashBare) 중 하나와 일치하면 인증 성공. */
export const ADMIN_AUTH = {
  hash: '05123483e9163c062cc6f7acb664bb1ade4ae0d16af6c7fa8a45ebd93a09fd0b',
  hashBare: '76cc85dbdfe707b44f9d2eb91828fff42712843b50d7f3ee3367733ce80ad468',
  grants: { gold: 10000, keys: 10, shards: 5, trophy: 300, skills: { lv: 1, shards: 20 } },
};

/* ============================================================
 * v1.28.69 — 스킨 속성 패시브 + 성장형 EXP/골드 보너스 (사용자 확정)
 *   · 기본 스탯 보너스 상한 +10% 는 그대로 (skinStatBonus 가 RACKET_BONUS_CAP 적용)
 *   · 속성/테마별 조건부·소폭 패시브:
 *       fire    🔥 연속 스매시 구속 +2% (최대 +6%)
 *       ice     ❄ 강한 샷(스매시·드라이브·푸시) 적중 시 상대 이속 -5% (0.5초)
 *       thunder ⚡ PERFECT 판정 시 스킬 쿨타임 -0.4초 추가 단축
 *       water   💧 8타 이상 랠리에서 매 샷 체력 소모 -10%
 *       wind    🌪 수비 첫 스텝 이속 +7% (0.4초)
 *       light   ✨ EXP +5~10% (파밍용)
 *       hidden  👑 듀스·매치포인트 전 능력치 +5% · 골드 +20% · EXP +10%
 *   · 상자 획득 카드 · 가방 스킨 카드 · 3D 뷰어에 이 두 줄(능력치 · 패시브)을 그대로 노출합니다.
 * ============================================================ */
export const SKIN_PASSIVE_THEMES = {
  fire:    { icon: '🔥', name: '불꽃', text: '연속 스매시 구속 +2%(최대 +6%)' },
  ice:     { icon: '❄', name: '서리', text: '강한 샷 적중 시 상대 이속 -5%(0.5초)' },
  thunder: { icon: '⚡', name: '번개', text: 'PERFECT 판정 시 스킬 쿨타임 -0.4초' },
  water:   { icon: '💧', name: '물결', text: '8타 이상 랠리에서 매 샷 체력 소모 -10%' },
  wind:    { icon: '🌪', name: '바람', text: '수비 첫 스텝 이속 +7%(0.4초)' },
  light:   { icon: '✨', name: '빛',   text: 'EXP 파밍 보너스' },
  hidden:  { icon: '👑', name: '히든', text: '듀스·매치포인트 전 능력치 +5% · 골드 +20% · EXP +10%' },
};
/* 31종 전수 속성 테마 */
export const SKIN_THEME_BY_ID = {
  /* 공개 6종 */
  thunderGold: 'thunder', blazeRed: 'fire', frostIce: 'ice', darkOnyx: 'thunder', aquaRipple: 'water', copperForge: 'fire',
  /* 히든 10종 */
  phantom: 'thunder', blizzard: 'ice', phoenix: 'fire', cyclone: 'wind', champion: 'hidden', cyber: 'thunder',
  aurora: 'light', abyss: 'water', magmaCore: 'fire', celestialCrown: 'hidden',
  /* 신규 5종 */
  emeraldWing: 'wind', cobaltWing: 'wind', crimsonWing: 'fire', violetCrest: 'light', skyCloud: 'wind',
  /* v1.28.66 신규 10종 */
  emberSpark: 'fire', dewDrop: 'water', iceShard: 'ice', leafWind: 'wind', moonSilver: 'light',
  flameStripe: 'fire', waveLine: 'water', frostBloom: 'ice', galeLine: 'wind', dawnLine: 'light',
  /* v1.29.24 신규 12종 */
  navyMat: 'water', ivoryPearl: 'light', sageMint: 'wind', cobaltSteel: 'thunder', forestPine: 'wind',
  warmSand: 'light', slateStorm: 'thunder', sunsetPeach: 'fire', silverFrost: 'ice', cherryBlossom: 'light',
  cobaltGlint: 'thunder', roseGlint: 'light',
};
/* 빛/구름 계열 EXP +5~10% · 히든 골드 +20% · EXP +10% */
export const SKIN_EXP_BY_ID = {
  moonSilver: 0.05, dawnLine: 0.08, violetCrest: 0.08, aurora: 0.10, skyCloud: 0.06,
  champion: 0.10, celestialCrown: 0.10,
  ivoryPearl: 0.05, warmSand: 0.06, cherryBlossom: 0.06, roseGlint: 0.08,
};
export const SKIN_GOLD_BY_ID = { champion: 0.20, celestialCrown: 0.20 };
export const SKIN_AURA_NAME = {
  none: '', speed: '스피드 링', spark: '스파크', blaze: '불꽃 오라', prism: '프리즘 오라', fire: '불꽃 오라',
  ice: '서리 오라', thunder: '번개 오라', goldbolt: '골드 번개 오라', void: '보이드 스파크', wind: '바람 링',
  blossom: '꽃잎 오라', snow: '눈보라', aurora: '오로라 커튼', riptide: '물결 파문', ember: '용암 균열',
  celestial: '셀레스티얼 프리즘', cloud: '구름 오라',
};
/* 스킨의 패시브 정보 — { id, theme, icon, name, text, expPct, goldPct, aura } */
export function skinPassive(id) {
  const sk = skinById(id);
  if (!sk) return null;
  const theme = SKIN_THEME_BY_ID[id] || 'light';
  const th = SKIN_PASSIVE_THEMES[theme] || SKIN_PASSIVE_THEMES.light;
  const expPct = SKIN_EXP_BY_ID[id] || 0;
  const goldPct = SKIN_GOLD_BY_ID[id] || 0;
  const aura = SKIN_AURA_NAME[(sk.cfg && sk.cfg.effect) || 'none'] || '';
  let text;
  if (theme === 'hidden') text = th.text;
  else {
    text = th.text;
    if (theme === 'light' && expPct > 0) text = 'EXP +' + Math.round(expPct * 100) + '% (파밍 보너스)';
    if (expPct > 0 && theme !== 'light') text += ' · EXP +' + Math.round(expPct * 100) + '%';
  }
  if (aura && theme !== 'hidden') text += ' · ' + aura;
  else if (aura && theme === 'hidden') text += ' · ' + aura;
  return { id, theme, icon: th.icon, name: th.name, base: th.text, text, expPct, goldPct, aura };
}
export function skinPassiveText(id) {
  const p = skinPassive(id);
  return p ? (p.icon + ' ' + p.text) : '외형 전용';
}
/* v1.28.69 — 스킨 능력치 보너스: 내부 파츠 색 등급 합산(프리즘 오로라가 +10% 상한을 꽉 채우던 밸런스 버그)을 폐기하고
 *   스킨 자체 6등급(sk.rarity) 기준 깔끔한 계단으로 산출합니다.
 *     n 일반 0%(외형 전용) · a 고급 +2%(주력 1개) · r 레어 +4%(주력 2개)
 *     · e 에픽 +6%(3개 모두) · l 레전드 +8%(3개 모두) · h 히든 +10%(3개 모두 + 골드 +20% · EXP +10%)
 *   주력 스탯(테마별): 불/번개=smash · 바람=speed · 물/얼음=stamina · 빛=speed
 *   특정 스킨 ID/스킨 객체가 아닌 순수 수동 커스텀 cfg 만 기존 파츠 합산(RACKET_BONUS_CAP 0.10) fallback */
export const SKIN_GRADE_STAT_PCT = { n: 0, a: 0.02, r: 0.04, e: 0.06, l: 0.08, h: 0.10 };
export const SKIN_THEME_STATS = {
  fire: ['smash', 'speed'], thunder: ['smash', 'speed'], wind: ['speed', 'stamina'],
  water: ['stamina', 'speed'], ice: ['stamina', 'smash'], light: ['speed', 'smash'], hidden: ['speed', 'smash'],
};
function skinOfInput(idOrCfg) {
  if (typeof idOrCfg === 'string') return skinById(idOrCfg) || null;
  if (!idOrCfg || typeof idOrCfg !== 'object') return null;
  if (idOrCfg.id && skinById(idOrCfg.id)) return skinById(idOrCfg.id);
  if (idOrCfg.cfg && typeof idOrCfg.cfg === 'object') return skinOfInput(idOrCfg.cfg);
  for (let i = 0; i < RACKET_SKINS.length; i++) {
    const sk = RACKET_SKINS[i]; const a = sk.cfg; const b = idOrCfg;
    if (!a || !b) continue;
    if (a === b) return sk;
    if (a.body === b.body && a.frame === b.frame && a.string === b.string && a.grip === b.grip
      && a.stencil === b.stencil && a.charm === b.charm && a.effect === b.effect) return sk;
  }
  return null;
}
export function skinStatBonus(idOrCfg) {
  const sk = skinOfInput(idOrCfg);
  const out = { speed: 0, smash: 0, stamina: 0 };
  if (sk) {
    const pct = SKIN_GRADE_STAT_PCT[sk.rarity] || 0;
    if (pct > 0) {
      const theme = SKIN_THEME_BY_ID[sk.id] || 'light';
      const pair = SKIN_THEME_STATS[theme] || SKIN_THEME_STATS.light;
      if (sk.rarity === 'a') out[pair[0]] = pct;
      else if (sk.rarity === 'r') { out[pair[0]] = pct; out[pair[1]] = pct; }
      else { out.speed = pct; out.smash = pct; out.stamina = pct; }
    }
    return Object.assign(out, { any: (out.speed + out.smash + out.stamina) > 0, grade: sk.rarity, skinId: sk.id });
  }
  /* 스킨이 아닌 순수 커스텀 라켓 cfg — 기존 파츠 등급 합산 fallback */
  const cfg = typeof idOrCfg === 'string' ? null : idOrCfg;
  if (!cfg) return { speed: 0, smash: 0, stamina: 0, any: false };
  const totals = { speed: 0, smash: 0, stamina: 0 };
  SLOTS.forEach((slot) => {
    const row = partRow(slot, cfg[slot]);
    if (!row) return;
    partBonusList(slot, row[5]).forEach((b) => { totals[b.stat] += b.pct; });
  });
  let any = false;
  ['speed', 'smash', 'stamina'].forEach((k) => {
    const v = Math.min(RACKET_BONUS_CAP, +totals[k].toFixed(4));
    out[k] = v; if (v > 0) any = true;
  });
  return Object.assign(out, { any });
}
export function skinStatText(idOrCfg) {
  const b = skinStatBonus(idOrCfg);
  if (!b.any) return '외형 전용';
  return ['speed', 'smash', 'stamina'].filter((k) => b[k] > 0).map((k) => BONUS_STAT_NAME[k] + ' +' + Math.round(b[k] * 100) + '%').join(' · ');
}
/* 가방 · 뷰어 · 상자 카드 공용 — 스킨 능력치 + 패시브 두 줄 */
export function skinBonusLines(id) {
  return { stat: skinStatText(id), passive: skinPassiveText(id) };
}

/* ============================================================
 * v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 (Collection Bonus)
 *   · 43종 스킨의 4파츠(프레임·거트·그립·샤프트)를 모두 모아 4/4 세트를 완성할 때마다
 *     등급별 보너스가 영구 누적됩니다. (장착하지 않아도 적용 · "필요 없는 것도 다 모으는" 동기)
 *   · 등급 계단 · 43종 전부 완성(무과금 2년 700일대) 시 합계:
 *       일반 n ×13  골드 +0.8%              → 골드 +10.4%
 *       고급 a ×13  체력 +0.6%              → 체력 +7.8%
 *       레어 r ×8   이속 +0.7%              → 이속 +5.6%
 *       에픽 e ×5   스매시 +1%               → 스매시 +5.0%
 *       전설 l ×2   스매시 +2% · 체력 +1.5%   → 스매시 +4.0% · 체력 +3.0%
 *       히든 h ×2   스매시·이속·체력 +1.5% · 골드 +2% → 각 +3.0% · 골드 +4.0%
 *     합계 = 스매시 +12.0% · 이속 +8.6% · 체력 +13.8% · 골드 +14.4%
 *       (목표 밴드: 스매시 10~12% · 이속 8~10% · 체력 12~14% · 골드 12~15%)
 *   · 1:1 온라인 대전은 공정 캡 — 전투 스탯(스매시/이속/체력) 보유효과를 항목당 최대 +5%까지만 적용합니다.
 *     (골드 보너스는 보상 계산에 그대로 적용)
 * ============================================================ */
export const COLLECTION_BONUS = {
  n: { gold: 0.008 },
  a: { stamina: 0.006 },
  r: { speed: 0.007 },
  e: { smash: 0.01 },
  l: { smash: 0.02, stamina: 0.015 },
  h: { smash: 0.015, speed: 0.015, stamina: 0.015, gold: 0.02 },
};
export const COLLECTION_ONLINE_CAP = 0.05;      // 1:1 온라인 공정 캡 — 전투 스탯 항목당 최대 +5%
export const COLLECTION_STAT_KEYS = ['smash', 'speed', 'stamina', 'gold'];
export const COLLECTION_STAT_NAME = { smash: '스매시', speed: '이속', stamina: '체력', gold: '골드' };
/** 퍼센트 표기(소수점 한 자리 · 0.008 → '0.8' · 0.01 → '1') */
export function collPct(v) {
  const n = Math.round((+v || 0) * 1000) / 10;
  return String(n);
}
/** 스킨 1종의 도감 보유효과 — { smash, speed, stamina, gold, any } */
export function collectionBonusOf(skinId) {
  const sk = skinById(typeof skinId === 'string' ? skinId : (skinId && skinId.id));
  const out = { smash: 0, speed: 0, stamina: 0, gold: 0 };
  if (!sk) return Object.assign(out, { any: false });
  const row = COLLECTION_BONUS[sk.rarity] || {};
  let any = false;
  for (let i = 0; i < COLLECTION_STAT_KEYS.length; i++) {
    const k = COLLECTION_STAT_KEYS[i];
    const v = row[k] || 0;
    out[k] = v;
    if (v > 0) any = true;
  }
  return Object.assign(out, { any, rarity: sk.rarity, skinId: sk.id });
}
/** '스매시 +1% · 체력 +1.5%' — 스킨 1종 보유효과 한 줄 */
export function collectionBonusText(skinId) {
  const b = collectionBonusOf(skinId);
  if (!b.any) return '없음';
  return COLLECTION_STAT_KEYS.filter((k) => b[k] > 0)
    .map((k) => COLLECTION_STAT_NAME[k] + ' +' + collPct(b[k]) + '%').join(' · ');
}
/** 등급 1세트의 보유효과 한 줄 (상세 모달용) */
export function collectionGradeRuleText(gradeKey) {
  const row = COLLECTION_BONUS[gradeKey] || {};
  const bits = COLLECTION_STAT_KEYS.filter((k) => (row[k] || 0) > 0)
    .map((k) => COLLECTION_STAT_NAME[k] + ' +' + collPct(row[k]) + '%');
  return bits.length ? bits.join(' · ') : '없음';
}
/** 완성한 세트(스킨 id[]) → 도감 보유효과 합계 + 등급별 현황 */
export function collectionTotals(ownedIds) {
  const ids = Array.isArray(ownedIds) ? ownedIds : [];
  const byGrade = {};
  SKIN_GRADES.forEach((gd) => {
    byGrade[gd.key] = { key: gd.key, name: gd.name, color: gd.color, sets: 0, total: 0, smash: 0, speed: 0, stamina: 0, gold: 0 };
  });
  const out = { sets: 0, total: RACKET_SKINS.length, smash: 0, speed: 0, stamina: 0, gold: 0, byGrade };
  RACKET_SKINS.forEach((sk) => {
    const g = byGrade[sk.rarity];
    if (g) g.total += 1;
    if (ids.indexOf(sk.id) < 0) return;
    const b = collectionBonusOf(sk.id);
    out.sets += 1;
    for (let i = 0; i < COLLECTION_STAT_KEYS.length; i++) {
      const k = COLLECTION_STAT_KEYS[i];
      out[k] += b[k];
      if (g) g[k] += b[k];
    }
    if (g) g.sets += 1;
  });
  for (let i = 0; i < COLLECTION_STAT_KEYS.length; i++) {
    const k = COLLECTION_STAT_KEYS[i];
    out[k] = Math.round(out[k] * 10000) / 10000;
    Object.keys(byGrade).forEach((gk) => { byGrade[gk][k] = Math.round(byGrade[gk][k] * 10000) / 10000; });
  }
  return out;
}
/** 합계 한 줄 — '스매시 +12% · 이속 +8.6% · 체력 +13.8% · 골드 +14.4%' (0 이어도 표기) */
export function collectionTotalsText(t) {
  const tt = t || {};
  return COLLECTION_STAT_KEYS.map((k) => COLLECTION_STAT_NAME[k] + ' +' + collPct(tt[k] || 0) + '%').join(' · ');
}

/* ============================================================
 * v1.29.24 — 🔓 리그별 해금 표(트로피 로드 헤더 배지) + 프리미엄 박스 보스 보상 연계
 * ============================================================ */
/* 트로피 로드 보상 분해 — UI 카드·토스트·검증 공용 [{ icon, text }] */
export function trophyRewardParts(m) {
  if (!m) return [];
  const out = [];
  if (m.chest && CHEST_TYPES[m.chest]) {
    const c = CHEST_TYPES[m.chest];
    out.push({ icon: c.boxIcon || '🎁', text: c.name, chest: m.chest, premium: !!c.premium });
  }
  if (m.keys) out.push({ icon: '🔑', text: '+' + m.keys });
  if (m.gold) out.push({ icon: '🪙', text: '+' + Number(m.gold).toLocaleString('en-US') + 'G' });
  if (m.title) out.push({ icon: m.title.icon || '🏅', text: m.title.name });
  return out;
}
/* 트로피 로드 한 줄 요약 텍스트 */
export function trophyRewardFullText(m) {
  return trophyRewardParts(m).map((p) => (p.icon === '🪙' ? p.text : (p.text.charAt(0) === '+' ? (p.icon + p.text) : p.text))).join(' + ');
}
/* 로비 상단 보상 타일용 짧은 텍스트 */
export function trophyRewardShortText(m) {
  if (!m) return '';
  if (m.chest && CHEST_TYPES[m.chest]) {
    const c = CHEST_TYPES[m.chest];
    return c.short || c.name;
  }
  if (m.gold) return '+' + Number(m.gold).toLocaleString('en-US') + 'G';
  if (m.keys) return '🔑+' + m.keys;
  if (m.title) return m.title.name;
  return '';
}
/* ============================================================
 * v1.28.70 — 🔑 열쇠 희소성 경제 · 📅 출석 마일스톤 · 🔥 15연승 열쇠
 *   · 골드(🪙) = 스탯·스킬·라켓 강화 전용. 열쇠는 골드로 구매하는 길을 완전히 닫고
 *     플레이 성과(전술 도전 3/3 · 출석 5/15/25·30일 · 15연승 · 5레벨마다 · 트로피 로드 · 튜토리얼)로만 얻습니다.
 *   · 매일 무료 출석 열쇠는 없습니다(하루 1개는 오직 오늘의 전술 도전 3/3 올클리어).
 * ============================================================ */
export const KEY_SOURCES_TEXT = '매일 전술 도전 3/3 (🔑+1) · 출석 5·15·25일 (🔑+1) · 출석 30일 (🔑+2) · 15연승 (🔑+1) · 레벨업 (5레벨마다 🔑+2) · 트로피 로드 · 튜토리얼';
export const KEY_FUTURE_NOTE = '+ 출시 후 광고/인앱결제 예정 — 열쇠를 더 얻을 수 있는 방법을 준비 중이에요 · 열쇠는 골드(🪙)로 살 수 없어요';
/* ============================================================
 * v1.29.24 — 📅 30일 출석 캘린더 (1~30일 격자 · 하루 1회 KST 수령 · 사용자 확정 보상)
 *   · 평소 하루: 💰 150 G · 일반 상자 · 레어 상자 번갈아 지급
 *   · 5·15·25일: 에픽 상자 + 🔑 +1  ·  10·20일: 에픽 상자 + 💰 300 G
 *   · 30일 완주: 마스터 상자 + 🔑 +2 + 💰 500 G
 *   · ⛔ 선수(pro) · 레전드(legend) · 프리미엄 박스는 출석 보상으로 절대 지급하지 않습니다!
 * ============================================================ */
export const ATTENDANCE_DAYS = 30;
export const ATTENDANCE_SPECIAL_DAYS = [5, 10, 15, 20, 25, 30];
const ATTENDANCE_PATTERN = [{ gold: 150 }, { chest: 'wood' }, { chest: 'rare' }];
export function attendanceRewardOf(day) {
  const d = Math.max(1, Math.min(ATTENDANCE_DAYS, Math.round(Number(day) || 1)));
  if (d === 30) return { day: 30, chest: 'master', keys: 2, gold: 500, special: 'final', label: '마스터 상자 + 🔑2 + 500 G', short: '마스터', icon: '👑' };
  if (d === 10 || d === 20) return { day: d, chest: 'epic', keys: 0, gold: 300, special: 'gold', label: '에픽 상자 + 300 G', short: '에픽', icon: '🎁' };
  if (d === 5 || d === 15 || d === 25) return { day: d, chest: 'epic', keys: 1, gold: 0, special: 'key', label: '에픽 상자 + 🔑1', short: '에픽', icon: '🎁' };
  let idx = 0;
  for (let i = 1; i < d; i++) if (ATTENDANCE_SPECIAL_DAYS.indexOf(i) < 0) idx += 1;
  const base = ATTENDANCE_PATTERN[idx % ATTENDANCE_PATTERN.length];
  if (base.gold) return { day: d, chest: null, keys: 0, gold: base.gold, special: '', label: '150 G', short: '150G', icon: '🪙' };
  return { day: d, chest: base.chest, keys: 0, gold: 0, special: '', label: (base.chest === 'wood' ? '일반 상자' : '레어 상자'), short: (base.chest === 'wood' ? '일반' : '레어'), icon: '🎁' };
}
export const ATTENDANCE_REWARDS = Array.from({ length: ATTENDANCE_DAYS }, (_, i) => attendanceRewardOf(i + 1));
export function attendanceRewardFullText(r) {
  if (!r) return '';
  const bits = [];
  if (r.chest && CHEST_TYPES[r.chest]) bits.push(CHEST_TYPES[r.chest].name);
  if (r.keys) bits.push('🔑 +' + r.keys);
  if (r.gold) bits.push('💰 ' + r.gold + ' G');
  return bits.join(' + ');
}
/* 🔥 15연승마다 🔑 +1 — 내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만 인정(하위 조 친선·도장깨기·훈련 제외) */
export const STREAK_KEY_EVERY = 15;
export const STREAK_KEY_REWARD = 1;
export function streakKeyRemain(streak) {
  const s = Math.max(0, streak | 0);
  const r = s % STREAK_KEY_EVERY;
  return r === 0 ? STREAK_KEY_EVERY : (STREAK_KEY_EVERY - r);
}

/* 🎭 감정표현 6종 — 기본 무료 1종(주먹 불끈) + 희소 해금 5종(에픽 이상 상자 2.5% 드롭 또는 🔑 15개 영구 해금 · 중복 없음) */
export const EMOTE_COST = 15;
export const EMOTE_DROP_CHANCE = 0.025;
export const EMOTES = [
  { id: 'fist', name: '주먹 불끈', icon: '✊', bubble: '✊', rarity: 'n', free: true, cost: 0, dur: 1.25,
    desc: '라켓을 든 주먹을 불끈 쥐며 기세를 올립니다' },
  { id: 'smirk_sip', name: '물 마시며 씩 웃기', icon: '😏', bubble: '😏💧', rarity: 'e', free: false, cost: EMOTE_COST, dur: 1.7,
    desc: '물병을 한 모금 마시고 여유롭게 씩 웃어 보입니다' },
  { id: 'guitar', name: '라켓 기타', icon: '🎸', bubble: '🎸🎶', rarity: 'e', free: false, cost: EMOTE_COST, dur: 1.7,
    desc: '라켓을 기타처럼 안고 신나게 뜯어 봅니다' },
  { id: 'yawn', name: '하품 손짓', icon: '🥱', bubble: '🥱💤', rarity: 'e', free: false, cost: EMOTE_COST, dur: 1.7,
    desc: '크게 하품하며 손으로 입을 가립니다' },
  { id: 'salute', name: '땀 닦고 경례', icon: '🫡', bubble: '🫡', rarity: 'e', free: false, cost: EMOTE_COST, dur: 1.9,
    desc: '이마의 땀을 닦고 씩씩하게 경례합니다' },
  { id: 'polish_trophy', name: '트로피 닦기', icon: '🏆', bubble: '🏆✨', rarity: 'e', free: false, cost: EMOTE_COST, dur: 1.9,
    desc: '작은 트로피를 꺼내 반짝반짝 닦아 봅니다' },
];
export function emoteById(id) { return EMOTES.find((e) => e.id === id) || null; }
export const EMOTE_FREE_IDS = EMOTES.filter((e) => e.free).map((e) => e.id);

/* 🏆 승리 전용 세리머니 3종 (전설/히든급 희소) — 레전드 상자에서만 극소 확률 드롭(또는 🔑 영구 해금)
 *   floor_roar 1.5% · knee_roar 1.5% · racket_toss 0.8% (레전드 상자 1개 기준 · 미보유만) */
export const VICTORY_CELEBS = [
  { id: 'floor_roar', name: '바닥에 라켓 놓고 포효', icon: '😤', bubble: '🔥', rarity: 'l', cost: 25, dropPct: 1.5, dur: 2.2,
    desc: '라켓을 바닥에 내려놓고 양 주먹을 쥔 채 포효합니다' },
  { id: 'knee_roar', name: '무릎 꿇고 두 팔 벌리기', icon: '🙌', bubble: '🙌', rarity: 'l', cost: 25, dropPct: 1.5, dur: 2.2,
    desc: '무릎을 꿇고 두 팔을 활짝 벌리며 환호합니다' },
  { id: 'racket_toss', name: '라켓 하늘로 던지기', icon: '🏸', bubble: '🏸✨', rarity: 'h', cost: 30, dropPct: 0.8, dur: 2.2,
    desc: '라켓을 하늘 높이 던졌다가 다시 받아내는 최종 자랑 세리머니' },
];
export function celebById(id) { return VICTORY_CELEBS.find((c) => c.id === id) || null; }

/* ============================================================
 * v1.28.78 — @zun_it_ 게임 손맛 4종 상수
 *   ① 히트 플래시: 스매시·강타 임팩트 순간 0.08초 셔틀/라켓 백색 번쩍
 *   ② 타구음 피치: 같은 타구음 연속 재생 시 0.93 ~ 1.07배 랜덤
 *   ③ 입력 버퍼: 착지 직전 점프 탭 · 스윙 직전 스와이프를 0.12초 기억 → 즉시 실행
 *   ④ 상대 강타 예고(링/광채) + 강도 제곱(k*k) 스크린 셰이크
 * ============================================================ */
export const FEEL = {
  HIT_FLASH_S: 0.08,
  PITCH_MIN: 0.93,
  PITCH_MAX: 1.07,
  INPUT_BUFFER_S: 0.12,
  SHAKE_EXP: 2,
  TELEGRAPH_S: 0.16,
};
