/* ============================================================
 * config.js — 코트 규격 · 물리 · 난이도 · 파츠 카탈로그 · 스탯
 *  ※ 셔틀릭스(js/racketcustom.js)의 파츠 id·색을 그대로 씁니다.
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
 * shuttle: AI 타구 속도 배율 */
export const DIFF = {
  /* v1.26.1 — "너무빨라 공이" · "처음하는 사람도 할수있게" 피드백.
   *  초보는 셔틀 시간을 0.82배로 늘려(tempo) 공 전체가 18% 느리게 흐르고,
   *  AI 이동 4.15 → 3.85, 반응 0.30 → 0.45초, 스매시 12% → 3%, 네트 속공 0%,
   *  목표 정확도 ↓(aimErr 0.88)로 처음 하는 사람도 공을 보고 이동해 받아넘길 수 있게 했습니다.
   *  타구 속도 배율(shuttle)은 1.0 — 속도를 줄이면 AI의 착지 계산이 어긋나 아웃·네트가 늘어
   *  가만히 있어도 점수를 얻는 이상한 경기가 됩니다. 그래서 궤적은 그대로 두고 시간만 늘립니다.
   *  (중수·고수·선수는 tempo 1.0 — 단계적으로 빨라지는 구도 유지) */
  rookie: {
    key: 'rookie', name: '초보', tag: '동호인 D', short: '초보',
    aiSpeed: 3.85, aiAccel: 10.0, reaction: 0.45, reach: 1.66,
    aimErr: 0.88, smashChance: 0.03, dropChance: 0.42, netAttack: 0.0,
    stamina: 0.85, staminaDrain: 1.25, guide: 0.95, assist: 0.45,
    aggr: 0.25, lineMargin: 1.2, read: 0.12,
    perfectR: 0.64, goodR: 1.16, shuttle: 1.0, tempo: 0.82, aiErrMul: 1.0, netRescue: 0.95,
  },
  mid: {
    key: 'mid', name: '중수', tag: 'B조', short: '중수',
    aiSpeed: 4.55, aiAccel: 12.4, reaction: 0.24, reach: 1.7,
    aimErr: 0.58, smashChance: 0.22, dropChance: 0.32, netAttack: 0.18,
    stamina: 1.0, staminaDrain: 1.0, guide: 0.7, assist: 0.12,
    aggr: 0.55, lineMargin: 0.8, read: 0.42,
    perfectR: 0.5, goodR: 0.96, shuttle: 0.96, tempo: 1.0, aiErrMul: 1.0, netRescue: 0.92,
  },
  pro: {
    key: 'pro', name: '고수', tag: '체전급', short: '고수',
    aiSpeed: 5.05, aiAccel: 15.8, reaction: 0.16, reach: 1.82,
    aimErr: 0.45, smashChance: 0.29, dropChance: 0.28, netAttack: 0.42,
    stamina: 1.15, staminaDrain: 0.85, guide: 0.28, assist: 0.0,
    aggr: 0.85, lineMargin: 0.5, read: 0.72,
    perfectR: 0.38, goodR: 0.8, shuttle: 1.04, tempo: 1.0, aiErrMul: 0.9, netRescue: 0.85,
  },
  /* v1.26 — 4단계 난이도 사다리의 마지막 칸. 전국 자강조(실업·전국대회 상위) 수준:
   *  반응 0.11초 · 코트 구석을 정확히 찌르고 · 높은 공은 거의 다 내려칩니다. */
  elite: {
    key: 'elite', name: '선수', tag: '전국 자강조', short: '선수',
    aiSpeed: 5.35, aiAccel: 18.6, reaction: 0.11, reach: 1.88,
    aimErr: 0.32, smashChance: 0.36, dropChance: 0.24, netAttack: 0.56,
    stamina: 1.3, staminaDrain: 0.72, guide: 0.1, assist: 0.0,
    aggr: 0.95, lineMargin: 0.35, read: 0.9,
    perfectR: 0.32, goodR: 0.72, shuttle: 1.08, tempo: 1.0, aiErrMul: 0.78, netRescue: 0.8,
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
export const NORMAL_PER_HIT = { coin: 2, exp: 5 };
export const TRAINING_MULT = 1.5;
/* v1.28.36 — 코스별 순이익 = 타수(30) × coin − fee + clearCoin = 90골드 (일반 30타 = 60의 1.5배). */
export const TRAINING = [
  {
    key: 'rookie', name: '초보 코스', tag: '기본기', icon: '🌱', aiDiff: 'rookie',
    fee: 60, target: 30, coin: 3, exp: 6, clearCoin: 60, clearExp: 25,
    line: '클리어·리프트를 정확히 — 천천히 오는 공으로 타점을 잡습니다',
  },
  {
    key: 'mid', name: '중수 코스', tag: '랠리', icon: '🌿', aiDiff: 'mid',
    fee: 70, target: 30, coin: 4, exp: 9, clearCoin: 40, clearExp: 45,
    line: '좌우로 흔드는 랠리 — 풋워크로 자리를 잡고 각도 있게 되돌립니다',
  },
  {
    key: 'pro', name: '고수 코스', tag: '실전', icon: '🔥', aiDiff: 'pro',
    fee: 80, target: 30, coin: 5, exp: 12, clearCoin: 20, clearExp: 65,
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
 * v1.28.2 — 1년 커브 재설계(사용자: "1개월 초보 · 3개월 중수 · 6개월 고수 · 1년 고인물").
 *  기준: 하루 5~10판(평균 7판, 판당 EXP 약 140) 꾸준히 —
 *   · Lv.10 ≈ 25일(1개월 초보) · Lv.20 ≈ 80일(3개월 중수)
 *   · Lv.34 ≈ 190일(6개월 고수) · Lv.50 ≈ 350일(1년 고인물 · 만렙)
 *  expFor 는 거듭제곱 곡선(1120 × level^0.585)이라 초반은 빠르고 후반은 완만하게
 *  늘어나, 레벨이 오를수록 '한 레벨'의 무게가 자연스럽게 커집니다. */
export const LEVEL = {
  MAX: 50,
  expFor(level) { return Math.round(1120 * Math.pow(Math.max(1, level), 0.585)); },
  coinsFor(level) { return 50 + level * 15; },
  tokenEvery: 1,           // 레벨업마다 무료 스탯 포인트
};

/* 성장 단계 — 메뉴·로드맵에서 "지금 어느 단계인지 / 다음 단계까지" 감각을 보여 줍니다. */
export const GROWTH_STAGES = [
  { id: 'rookie', name: '초보', from: 1, to: 9, days: 30, line: '약 1개월 · 기본기를 익히는 시기', color: '#7ecb1e' },
  { id: 'mid', name: '중수', from: 10, to: 23, days: 90, line: '약 3개월 · 랠리가 길어지고 스킬 2종', color: '#2fa8d6' },
  { id: 'pro', name: '고수', from: 24, to: 39, days: 180, line: '약 6개월 · 스매시·수비 완성, 스킬 3종', color: '#d99b1a' },
  { id: 'vet', name: '고인물', from: 40, to: 50, days: 365, line: '약 1년 · 모든 스킬·스탯 풀업', color: '#8a5bd6' },
];
export function growthStage(level) {
  const lv = Math.max(1, level | 0);
  return GROWTH_STAGES.find((s) => lv >= s.from && lv <= s.to) || GROWTH_STAGES[GROWTH_STAGES.length - 1];
}

/* 일일 미션 — 날마다 리셋 */
export const MISSIONS = [
  /* v1.26.1 — 일일 미션 보상도 한 판 보상(90~210)보다 크지 않게 낮췄습니다(하루 4개 합계 150). */
  { id: 'smash', name: '스매시로 3점 뽑기', hint: '아래로 강하게 스와이프', target: 3, coin: 18, icon: '💥' },
  { id: 'rally', name: '8타 이상 랠리 2회', hint: '꾸준히 주고받기', target: 2, coin: 15, icon: '🔁' },
  { id: 'win', name: '시합 2승', hint: '오늘의 승리', target: 2, coin: 22, icon: '🏆' },
  { id: 'perfect', name: 'PERFECT 판정 12회', hint: '타이밍 정확히', target: 12, coin: 20, icon: '🎯' },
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
 * 셔틀릭스에서 가져온 ?c= 스킨(프레임·거트·그립·스텐실·참·효과)은 그대로 두고 단계만 위에 얹힙니다.
 */
export const EVOLVE = [
  { id: 'normal', name: '일반', color: '#9aa6b0', cost: 0, aura: 1.0, rings: 1, sound: 0, angle: 0, speed: 1.0, glow: 0.16, note: '기본 라켓 · 오라 없음' },
  { id: 'rare', name: '레어', color: '#4aa3ff', cost: 900, aura: 1.22, rings: 2, sound: 1, angle: 1.4, speed: 1.03, glow: 0.26, note: '파란 오라 · 맑은 타구음 · 스매시 각 +1.4°' },
  { id: 'epic', name: '에픽', color: '#a678ff', cost: 2600, aura: 1.42, rings: 3, sound: 2, angle: 2.8, speed: 1.06, glow: 0.34, note: '보랏빛 이중 오라·결정 · 묵직한 타구음 · 각 +2.8°' },
  { id: 'master', name: '마스터', color: '#f2c14e', cost: 6500, aura: 1.62, rings: 4, sound: 3, angle: 4.2, speed: 1.09, glow: 0.44, note: '금빛 결정 오라 · 날카로운 타구음 · 각 +4.2° · 구속 +9%' },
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
    base: 380, step: 260,
    desc: (lv) => '각 +' + (lv * 0.9).toFixed(1) + '° · 구속 +' + (lv * 1.2).toFixed(1) + '%',
  },
  {
    id: 'slideReach', name: '슬라이딩 수비 리치', short: '슬라이딩 리치', icon: '🧤', color: '#4aa3ff',
    base: 340, step: 240,
    desc: (lv) => '슬라이딩 거리 +' + (lv * 7) + '% · 유지 +' + (lv * 6) + '%',
  },
  {
    id: 'crossHairpin', name: '크로스 헤어핀 각도', short: '크로스 헤어핀', icon: '✂️', color: '#a678ff',
    base: 360, step: 250,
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
    kit: { shirt: 0x1f6fd0, shorts: 0x10151f, accent: 0xd6ff4f, shoe: 0xf4f6f2, hair: 0x241a14 },
    perks: ['학교 체육관', '블루 유니폼', '스탯 포인트 +1'],
  },
  {
    id: 'c', name: 'C조', title: '지역 리그 유망주', need: 12, court: 'local', diff: 'mid', reward: 480, color: '#7fd8ff',
    tag: '지역 리그', courtName: '지역 리그 무대', kitName: '코발트', auraName: '하늘 오라',
    kit: { shirt: 0x1a5fb4, shorts: 0x0f1a24, accent: 0x7fd8ff, shoe: 0xf4f6f2, hair: 0x221810 },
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
 *  id: court.js 의 스킨 키 / swatch: 선택 칩 배경 그라데이션 / tag: 베타 표시 */
export const COURT_SKINS = [
  {
    id: 'gym', name: '실내 체육관', short: '체육관', tag: '기본',
    desc: '학교·리그·아레나 무대로 급수에 따라 바뀌는 실내 코트',
    swatch: 'linear-gradient(160deg,#1d7d52,#8fc7dd)',
  },
  {
    id: 'beach', name: '해변 코트', short: '해변', tag: 'NEW',
    desc: '모래사장·바다·야자수 — 야외 햇살 아래 랠리',
    swatch: 'linear-gradient(160deg,#2fa8b8,#f4e2b4)',
  },
  {
    id: 'neon', name: '나이트 네온', short: '네온', tag: 'NEW',
    desc: '야경 루프탑 — 네온 라인이 빛나는 어두운 코트',
    swatch: 'linear-gradient(160deg,#0b1230,#7a3cff)',
  },
];
export const COURT_SKIN_IDS = COURT_SKINS.map((s) => s.id);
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
  return 250 + 100 * n * n;
}

export function fx(s) {
  const lv = (k) => Math.max(STAT.MIN, Math.min(STAT.MAX, s[k] | 0));
  const sta = lv('stamina'), spd = lv('speed'), pow = lv('power');
  return {
    staminaMax: 72 + sta * 4,         // 92 → 152
    staminaDrain: 1.06 - sta * 0.028, // 0.92 → 0.5
    staminaRegen: 0.7 + sta * 0.045,
    setRecover: 0.3 + sta * 0.021,    // 세트 간 회복률 0.4 → 0.72
    moveSpeed: 3.45 + spd * 0.135,    // 4.13 → 6.15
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
  rally: 1,
  point: 1,
  perfect: 1,
  winner: 2,
  setWin: 8,
  matchWin: 25,
  matchLose: 12,
  quit: 5,
  start: 300, // v1.28.36 — 첫 시작 코인 420→300: 스탯 1칸(250) 또는 일반 상자(40) 여유
};

/* ---------------- 라켓 바디 (실제 규격 675mm) ---------------- */
export const BODIES = {
  power77: { id: 'power77', name: '파워 77', note: '헤드헤비 · 공격형', price: 0, rx: 0.0955, ry: 0.1205, hoop: 0.0104, shaftR: 0.0036, shaftLen: 0.236, gripLen: 0.198, gripR: 0.0136, tJoint: 0.024 },
  aero:    { id: 'aero', name: '스피드 에어로', note: '초경량 · 드라이브형', price: 260, rx: 0.0945, ry: 0.119, hoop: 0.0092, shaftR: 0.0034, shaftLen: 0.241, gripLen: 0.196, gripR: 0.0132, tJoint: 0.018 },
  control: { id: 'control', name: '컨트롤 아크', note: '올라운드 · 밸런스형', price: 260, rx: 0.0950, ry: 0.120, hoop: 0.0099, shaftR: 0.0035, shaftLen: 0.231, gripLen: 0.204, gripR: 0.0135, tJoint: 0.021 },
  smash:   { id: 'smash', name: '스매시 맥스', note: '콤팩트 헤드 · 극공격', price: 560, rx: 0.0925, ry: 0.118, hoop: 0.0112, shaftR: 0.0038, shaftLen: 0.245, gripLen: 0.194, gripR: 0.0139, tJoint: 0.028 },
};

/* ---------------- 파츠 (셔틀릭스 호환) ----------------
 * [id, 이름, 색, 색2, 가격, 등급]  c=common r=rare e=epic l=legend
 */
export const PARTS = {
  frame: [
    ['matte', '매트 블랙', '#23272b', '', 0, 'c'],
    ['carbon', '스텔스 카본', '#3e4a55', '', 150, 'r'],
    ['white', '아크 화이트', '#eef2f4', '', 150, 'r'],
    ['navy', '로열 네이비', '#22409f', '', 320, 'e'],
    ['red', '파이어 레드', '#e0433c', '', 320, 'e'],
    ['onyx', '오닉스 티타늄', '#1b1f26', '', 560, 'l'],
    ['gold', '챔피언 골드', '#e6b53c', '', 560, 'l'],
    ['ice', '글레이셔 블루', '#8fc9e6', '', 320, 'e'],
    ['emerald', '에메랄드 티탄', '#1f9d78', '', 320, 'e'],
    ['violet', '미드나잇 바이올렛', '#4a3aa8', '', 320, 'e'],
    ['rose', '로즈 쿼츠', '#d97d95', '', 320, 'e'],
    ['teal', '딥 틸 티탄', '#11697a', '', 560, 'l'],
    ['copper', '코퍼 브론즈', '#a8653a', '', 320, 'e'],
    ['silver', '매트 실버', '#b7bec6', '', 320, 'e'],
    ['celestia', '셀레스티얼 오팔', '#3c3f8e', '', 560, 'l'],
    /* 셔틀릭스 bm-v1.170.0 신규 프레임 — 짙은 숲빛 무광 카본(2❤ 레어). ?c= 스킨에 이 id 가 와도 빠지지 않게 */
    ['forest', '포레스트 카본', '#1e4d3b', '', 150, 'r'],
    /* v1.28.3 — 셔틀릭스 bm-v1.196.0 '코발트 카본' 동기화(짙은 코발트 무광 카본 · 3❤ 에픽).
     *  셔틀릭스에서 코발트 라켓을 입고 게임에 오면(?c=) 기본 매트 블랙으로 떨어지지 않습니다. */
    ['cobalt_carbon', '코발트 카본', '#1e4fa3', '', 320, 'e'],
    /* v1.28.7 — 셔틀릭스 bm-v1.204.0 '크림슨 카본' 프레임 동기화(짙은 크림슨 무광 카본 · 3❤ 에픽).
     *  셔틀릭스에서 크림슨 라켓을 입고 게임에 오면(?c=) 기본 매트 블랙으로 떨어지지 않습니다. */
    ['crimson_carbon', '크림슨 카본', '#9e1f24', '', 320, 'e'],
  ],
  string: [
    ['lime', '형광 라임', '#c6f24e', '', 0, 'c'],
    ['white', '화이트', '#f3f7ef', '', 60, 'c'],
    ['gold', '골드', '#f2c14e', '', 150, 'r'],
    ['cobalt', '코발트 블루', '#3f7cf2', '', 150, 'r'],
    ['pink', '핑크', '#ff7fb0', '', 150, 'r'],
    ['crimson', '크림슨', '#d63c3c', '', 150, 'r'],
    ['black', '미드나잇 블랙', '#2b3036', '', 150, 'r'],
    ['ice', '아이스 블루', '#a9e8ff', '', 150, 'r'],
    ['violet', '바이올렛', '#8f7bf2', '', 150, 'r'],
    ['emerald', '에메랄드', '#2fd6a5', '', 150, 'r'],
    ['aqua', '아쿠아', '#7ff0e6', '', 150, 'r'],
    ['copper', '코퍼', '#e08a4a', '', 150, 'r'],
    /* 셔틀릭스 bm-v1.139.0 신규 거트 — ?c= 스킨 연결에서 그대로 입히기 */
    ['titanium', '티타늄 그레이', '#b9c2cc', '', 150, 'r'],
    ['starlight', '스타라이트 프리즘', '#dbe6ff', '', 560, 'l'],
    /* v1.27.1 — 셔틀릭스 bm-v1.188.0 신규 거트 '에메랄드 나노' 동기화(짙은 에메랄드 고반발 나노 거트 · 2❤ 레어) */
    ['emerald_nano', '에메랄드 나노', '#28b884', '', 150, 'r'],
  ],
  grip: [
    ['black', '블랙', '#1d2124', '', 0, 'c'],
    ['neon', '네온 라임', '#c6f24e', '', 60, 'c'],
    ['mint', '파스텔 민트', '#a8e6cf', '', 60, 'c'],
    ['coral', '코랄 핑크', '#ff9a8b', '', 150, 'r'],
    ['purple', '퍼플', '#8f7bf2', '', 150, 'r'],
    ['towel', '타월 베이지', '#d9c6a5', '', 320, 'e'],
    ['twotone', '투톤 네온', '#c6f24e', '#20252b', 320, 'e'],
    ['gold', '골드', '#e8b93f', '', 150, 'r'],
    ['crimson', '크림슨', '#c9302c', '', 150, 'r'],
    ['ice', '아이스 블루', '#a9e8ff', '', 150, 'r'],
    ['emerald', '에메랄드', '#2fbf92', '', 150, 'r'],
    ['violet', '바이올렛', '#6f55d6', '', 320, 'e'],
    ['rose', '로즈 핑크', '#ffb0c6', '', 150, 'r'],
    ['white', '아크 화이트', '#eef2f4', '', 60, 'c'],
    ['sunset', '선셋 오렌지', '#ff8a5c', '', 150, 'r'],
    ['aqua', '아쿠아', '#63e0d6', '', 150, 'r'],
    ['copper', '코퍼', '#b97247', '', 150, 'r'],
    ['royalaurora', '로열 오로라', '#4b45b5', '', 560, 'l'],
    ['neon2tone', '네온 투톤', '#c6f24e', '#20252b', 150, 'r'],
    /* 셔틀릭스 bm-v1.164.0 신규 그립 — 말랑한 민트 논슬립 오버그립(2❤ 레어 · 타월 결) */
    ['mintcushion', '민트 쿠션', '#7fe3c4', '', 150, 'r'],
    /* v1.28.3 — 셔틀릭스 bm-v1.192.0 '코발트 타월' 그립 동기화(딥 코발트 타월 오버그립 · 2❤ 레어) */
    ['cobalt_towel', '코발트 타월', '#2356b8', '', 150, 'r'],
    /* v1.28.14 — 셔틀릭스 bm-v1.218.0 '크림슨 타월' 그립 동기화(딥 크림슨 타월 오버그립 #8e1e23 · 2❤ 레어).
     *  코발트 타월과 대칭 — 셔틀릭스 106품목과 1:1, ?c= 스킨에서 missing 으로 떨어지지 않습니다. */
    ['crimson_towel', '크림슨 타월', '#8e1e23', '', 150, 'r'],
    /* v1.28.32 — 셔틀릭스 bm-v1.226.0 '에메랄드 타월(emerald_towel)' 그립 동기화(딥 에메랄드 타월 오버그립 #17684a · 2❤ 레어).
     *  크림슨 타월·코발트 타월과 대칭 — 셔틀릭스 108품목과 1:1, ?c= 스킨에서 missing 으로 떨어지지 않습니다. */
    ['emerald_towel', '에메랄드 타월', '#17684a', '', 150, 'r'],
  ],
  stencil: [
    ['none', '없음', '', '', 0, 'c'],
    ['x', 'X자 셔틀', '#f2c14e', '', 150, 'r'],
    ['bolt', '번개', '#c6f24e', '', 150, 'r'],
    ['crown', '왕관', '#f2c14e', '', 320, 'e'],
    ['shuttle', '셔틀콕', '#eef2f4', '', 150, 'r'],
    ['star', '챔피언 스타', '#ffd84a', '', 320, 'e'],
    ['wing', '스피드 윙', '#e8c86a', '#dfe7ef', 150, 'r'],
    ['starcrown', '스타 크라운', '#efe6ff', '', 560, 'l'],
    /* 셔틀릭스 bm-v1.178.0 신규 스텐실 — 에메랄드 방패 판 + 화이트 V자 날개 아크(2❤ 레어) */
    ['emerald_crest', '에메랄드 크레스트', '#1e7f5c', '#e9fff6', 150, 'r'],
    /* v1.28.3 — 셔틀릭스 bm-v1.199.0 '코발트 크레스트' 동기화(코발트 방패 #1e4fa3 + 아이스 실버 #e8f3ff · 2❤ 레어).
     *  모양은 에메랄드 크레스트와 같은 방패·V자 날개 좌표를 쓰고 색만 코발트입니다. */
    ['cobalt_crest', '코발트 크레스트', '#1e4fa3', '#e8f3ff', 150, 'r'],
    /* v1.28.9 — 셔틀릭스 bm-v1.208.0 '크림슨 크레스트' 스텐실 동기화(크림슨 방패 #9e1f24 + 핑크 실버 #ffe4e6 · 2❤ 레어).
     *  모양은 에메랄드·코발트 크레스트와 같은 방패·V자 날개 좌표를 쓰고 색만 크림슨입니다. ?c= 스킨에서 빠지지 않습니다. */
    ['crimson_crest', '크림슨 크레스트', '#9e1f24', '#ffe4e6', 150, 'r'],
    /* v1.28.36 — 셔틀릭스 bm-v1.229.0 '바이올렛 크레스트' 스텐실 동기화(바이올렛 방패 #4a3aa8 + 연보라 실버 #ede8ff · 2❤ 레어).
     *  모양은 에메랄드·코발트·크림슨 크레스트와 같은 방패·V자 날개 좌표를 쓰고 색만 바이올렛입니다. ?c= 스킨에서 빠지지 않습니다. */
    ['violet_crest', '바이올렛 크레스트', '#4a3aa8', '#ede8ff', 150, 'r'],
  ],
  charm: [
    ['none', '없음', '', '', 0, 'c'],
    ['medal', '체전 메달', '#f2c14e', '', 320, 'e'],
    ['attend30', '30일 출석', '#c6f24e', '', 150, 'r'],
    ['streak', '연속 7일', '#ff9a8b', '', 150, 'r'],
    ['ace', '에이스', '#8fd0ff', '', 560, 'l'],
    ['pearl', '심해 진주', '#dff6ff', '', 320, 'e'],
    ['comet', '프리즘 코멧', '#bfe3ff', '', 560, 'l'],
    ['goldshuttle', '골드 셔틀 참', '#f2c14e', '', 320, 'e'],
    /* 셔틀릭스 bm-v1.146.0 — 번개 태그(골드 태그 + 라임 번개). ?c= 스킨에 이 id 가 와도 빠지지 않게 */
    ['bolt_tag', '번개 태그', '#f2c14e', '#c6f24e', 150, 'r'],
    /* 셔틀릭스 bm-v1.174.0 신규 참 — 에메랄드 메탈 태그에 화이트 깃털 날개(2❤ 레어) */
    ['wing_tag', '에메랄드 윙', '#1e7f5c', '#e9fff6', 150, 'r'],
    /* v1.28.5 — 셔틀릭스 bm-v1.201.0 '코발트 윙' 참 동기화(코발트 태그 #1e4fa3 + 아이스 실버 깃털 #e8f3ff · 2❤ 레어).
     *  모양은 에메랄드 윙과 같은 태그·깃 좌표를 쓰고 색만 코발트입니다. ?c= 스킨에서 빠지지 않습니다. */
    ['cobalt_wing', '코발트 윙', '#1e4fa3', '#e8f3ff', 150, 'r'],
    /* v1.28.11 — 셔틀릭스 bm-v1.214.0 '크림슨 윙' 참 동기화(크림슨 태그 #9e1f24 + 핑크 실버 깃털 #ffe4e6 · 2❤ 레어).
     *  모양은 에메랄드 윙·코발트 윙과 같은 태그·깃 좌표를 쓰고 색만 크림슨입니다. ?c= 스킨에서 빠지지 않습니다. */
    ['crimson_wing', '크림슨 윙', '#9e1f24', '#ffe4e6', 150, 'r'],
    /* v1.28.19 — 셔틀릭스 bm-v1.221.0 '에메랄드 윙(emerald_wing)' 참 동기화(에메랄드 태그 #1e7f5c + 화이트 깃털 #e9fff6 · 2❤ 레어).
     *  모양은 wing_tag·코발트 윙·크림슨 윙과 같은 태그·깃 좌표를 씁니다. 셔틀릭스 107품목과 1:1, ?c= 스킨에서 missing 으로 떨어지지 않습니다. */
    ['emerald_wing', '에메랄드 윙', '#1e7f5c', '#e9fff6', 150, 'r'],
  ],
  effect: [
    ['none', '없음', '', '', 0, 'c'],
    ['speed', '스피드 링', '#7fd8ff', '', 150, 'r'],
    ['spark', '스파크 전기', '#9fd8ff', '', 320, 'e'],
    ['blaze', '블레이즈 오라', '#ff8a2f', '', 320, 'e'],
    ['prism', '챔피언 프리즘', '#f2c14e', '', 560, 'l'],
    ['fire', '불꽃 스매시', '#ff7a2f', '', 320, 'e'],
    ['ice', '얼음 스매시', '#a9e8ff', '', 320, 'e'],
    ['thunder', '번개 셔틀', '#8fd0ff', '', 560, 'l'],
    ['goldbolt', '골드 번개', '#ffd84a', '', 320, 'e'],
    ['void', '보이드 스파크', '#8f6bff', '', 320, 'e'],
    ['wind', '에메랄드 윈드', '#45e0b0', '', 320, 'e'],
    ['blossom', '체리 블라썸', '#ff9ec4', '', 320, 'e'],
    ['snow', '스노우 스톰', '#dff3ff', '', 320, 'e'],
    ['aurora', '오로라', '#9be7ff', '', 560, 'l'],
    ['riptide', '아쿠아 리플', '#5ff0e6', '', 320, 'e'],
    ['ember', '용암 균열', '#ff8b3c', '', 320, 'e'],
    ['celestial', '셀레스티얼 프리즘', '#a9c9ff', '', 560, 'l'],
  ],
};

/* ---------------- v1.28.36 — 스킨 슬림화: 상점·상자 노출 '핵심 세트' ----------------
 *  PARTS(105) · BODIES(4) 전체는 ?c= 셔틀릭스 임포트·기존 보유 스킨 렌더링 호환을 위해 그대로 둡니다.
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
export const RARITY = { c: { name: '일반', color: '#9aa6b0' }, r: { name: '레어', color: '#4aa3ff' }, e: { name: '에픽', color: '#a678ff' }, l: { name: '레전드', color: '#f2c14e' } };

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
};

/* 프리셋 (셔틀릭스 기본 조합 느낌) */
export const PRESETS = [
  { name: '기본 카본', c: { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' } },
  { name: '네온 스트라이커', c: { body: 'aero', frame: 'onyx', string: 'lime', grip: 'neon2tone', stencil: 'bolt', charm: 'none', effect: 'wind', initial: 'SW' } },
  { name: '챔피언 골드', c: { body: 'control', frame: 'gold', string: 'gold', grip: 'gold', stencil: 'star', charm: 'medal', effect: 'prism', initial: 'ACE' } },
];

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
  { id: 'd', name: 'D조', sub: '브론즈', icon: '🥉', min: 0, max: 299, color: '#c07a3e',
    chests: { wood: 70, rare: 30 }, partMax: 'r', unlockText: '일반 · 레어 상자' },
  { id: 'c', name: 'C조', sub: '실버', icon: '🥈', min: 300, max: 699, color: '#8fa7bb',
    chests: { wood: 55, rare: 33, epic: 12 }, partMax: 'e', unlockText: '에픽 상자 · 스킨 해금' },
  { id: 'b', name: 'B~A조', sub: '골드', icon: '🥇', min: 700, max: 1199, color: '#d9a21c',
    chests: { wood: 45, rare: 35, epic: 20 }, partMax: 'l', unlockText: '전설 스킨 해금' },
  { id: 'm', name: '자강조', sub: '마스터', icon: '🏆', min: 1200, max: 1799, color: '#d17fa4',
    chests: { wood: 25, rare: 35, epic: 28, master: 12 }, partMax: 'l', unlockText: '마스터 상자 등장' },
  { id: 'p', name: '선수', sub: '최상위', icon: '👑', min: 1800, max: 999999, color: '#2f9c3a',
    chests: { wood: 15, rare: 30, epic: 32, master: 18, pro: 5 }, partMax: 'l', unlockText: '선수 상자 등장' },
];
/* v1.28.51 — 트로피 로드(구간 마일스톤 보상): 시작 화면 트로피 진행 바에서 달성한 구간을
 *  탭해서 받습니다. 절제된 보상 — 초반 10~20G · 중반 25~40G · 승급 구간은 상자(핵심 스킨은 상자 드롭 전용).
 *  중복 수령은 save.trophyRoad.claimed 로 영구 차단합니다. */
export const TROPHY_ROAD = [
  { id: 'tr100',  trophy: 100,  gold: 10 },
  { id: 'tr200',  trophy: 200,  gold: 15 },
  { id: 'tr300',  trophy: 300,  chest: 'wood' },     // C조 승급
  { id: 'tr400',  trophy: 400,  gold: 15 },
  { id: 'tr500',  trophy: 500,  gold: 20 },
  { id: 'tr600',  trophy: 600,  gold: 20 },
  { id: 'tr700',  trophy: 700,  chest: 'rare' },     // B~A조 승급
  { id: 'tr800',  trophy: 800,  gold: 20 },
  { id: 'tr1000', trophy: 1000, gold: 25 },
  { id: 'tr1200', trophy: 1200, chest: 'rare' },     // 자강조 승급
  { id: 'tr1400', trophy: 1400, gold: 25 },
  { id: 'tr1600', trophy: 1600, gold: 25 },
  { id: 'tr1800', trophy: 1800, chest: 'epic' },     // 선수 승급
  { id: 'tr2000', trophy: 2000, gold: 30 },
  { id: 'tr2400', trophy: 2400, gold: 30 },
  { id: 'tr3000', trophy: 3000, gold: 40 },
  { id: 'tr4000', trophy: 4000, gold: 40 },
  { id: 'tr5000', trophy: 5000, chest: 'master' },
];
export const TROPHY_MAX = 99999;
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

/* ---------------- 상자 (최대 4칸 · 1개씩 잠금 해제) ---------------- */
export const CHEST_SLOTS = 4;
export const CHEST_TYPES = {
  /* v1.28.36 — 상자 골드 즉시 열기 + 슬림 스킨 드롭.
   *  · instantCost: 잠긴 상자를 골드로 바로 열 때의 최대 비용(해금 대기 중이면 남은 시간 비례 할인).
   *  · minCost: 할인 바닥(즉시 열기 비용의 40%). 어떤 경우에도 coin 최대 반환 < 비용 불변식 유지
   *    (wood 16>14 · rare 40>32 · epic 88>66 · master 168>126 · pro 280>210).
   *  · skinChance: 개봉 시 스킨(핵심 풀) 등장 확률 · skinRarity: 스킨 등급 가중치(아레나 partMax 로 상한).
   *  · dupShards: 이미 보유한 스킨이 나오면 헛탕 없이 스킬 조각으로 전환(골드 반환 없음 — 무한 골드 차단).
   *  · v1.28.51 — 잠금해제 시간을 등급별 약 1.5~2배로 늘립니다(클래시 로얄식 템포):
   *    일반 10→20초 · 레어 60→120초 · 에픽 180→300초 · 마스터 420→720초 · 선수 900→1500초.
   *    즉시 열기 비용(instantCost)·바닥(minCost)은 그대로 — 최대 반환 코인 < 즉시 열기 바닥 불변식 유지. */
  wood:   { id: 'wood',   name: '나무 상자',   short: '일반', color: '#c98a4b', edge: '#8f5c2a', tier: 0, unlockSec: 20,   instantCost: 40,  minCost: 16,  coin: [8, 14],    shard: [1, 2],  skinChance: 0.15, skinRarity: { r: 1.0 },                 dupShards: [1, 2] },
  rare:   { id: 'rare',   name: '은 상자',     short: '레어', color: '#7fb6e0', edge: '#4a7fa8', tier: 1, unlockSec: 120,  instantCost: 100, minCost: 40,  coin: [18, 32],   shard: [2, 3],  skinChance: 0.35, skinRarity: { r: 0.75, e: 0.25 },         dupShards: [2, 3] },
  epic:   { id: 'epic',   name: '금 상자',     short: '에픽', color: '#ffc24b', edge: '#c28416', tier: 2, unlockSec: 300,  instantCost: 220, minCost: 88,  coin: [38, 66],   shard: [3, 5],  skinChance: 0.55, skinRarity: { r: 0.35, e: 0.50, l: 0.15 }, dupShards: [3, 5] },
  master: { id: 'master', name: '마스터 상자', short: '마스터', color: '#b78bff', edge: '#6f4fc0', tier: 3, unlockSec: 720,  instantCost: 420, minCost: 168, coin: [70, 126],  shard: [5, 7],  skinChance: 0.70, skinRarity: { e: 0.60, l: 0.40 },         dupShards: [5, 7] },
  pro:    { id: 'pro',    name: '선수 상자',   short: '선수', color: '#9be04a', edge: '#4c8a14', tier: 4, unlockSec: 1500, instantCost: 700, minCost: 280, coin: [110, 210], shard: [7, 10], skinChance: 0.85, skinRarity: { e: 0.35, l: 0.65 },         dupShards: [8, 12] },
};
/** v1.28.36 — 상자 골드 열기 비용(해금 대기 중이면 남은 시간 비례, minCost 바닥). */
export function chestGoldCost(type, state, endsAt, now) {
  const t = CHEST_TYPES[type];
  if (!t) return 0;
  if (state === 'locked') return t.instantCost;
  if (state === 'unlocking') {
    const remain = Math.max(0, ((endsAt || 0) - (now || Date.now())) / 1000);
    const ratio = Math.max(0, Math.min(1, remain / Math.max(1, t.unlockSec)));
    return Math.max(t.minCost, Math.min(t.instantCost, Math.ceil(t.instantCost * ratio)));
  }
  return 0;
}
export const CHEST_ORDER = ['wood', 'rare', 'epic', 'master', 'pro'];
export const PART_RARITY_ORDER = ['c', 'r', 'e', 'l'];
export function rarityAllowed(rarity, arenaIdx) {
  const max = (ARENAS[arenaIdx] || ARENAS[0]).partMax;
  return PART_RARITY_ORDER.indexOf(rarity) <= PART_RARITY_ORDER.indexOf(max);
}

/* ---------------- 스킬 조각 (카드) 레벨업 비용 ----------------
 *  lv 0→1: 조각 1 + 코인 120 …  lv 4→5: 조각 14 + 코인 1600 */
export const SKILL_SHARD_NEED = [1, 2, 4, 8, 14];
export const SKILL_COIN_COST = [120, 240, 480, 900, 1600];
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
export const COMBO_COINS = { 3: 2, 5: 5, 10: 12 };   // v1.28.36 코인 수급 하향(약 50%)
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
  comboGoldStep: 1,    // 콤보가 쌓일 때마다 +1골드 (1콤보 1G · 2콤보 2G · 3콤보 3G …)
  hitGoldCap: 5,       // 1타 최대 5골드(5콤보 이상은 5G 유지 — 인플레이션 상한)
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
  { id: 'three_pressure', name: '3구 압박', icon: '⚡', goal: 1, coin: 15, tier: 0, desc: '내 서브 후 3구 이내 득점' },
  { id: 'clean_three', name: '무범실 3연속', icon: '✨', goal: 3, coin: 20, tier: 0, desc: '범실 없이 연속 3득점' },
  { id: 'corner_shake', name: '코너 흔들기', icon: '🧭', goal: 1, coin: 22, tier: 1, desc: '서로 다른 코너 2곳을 찌른 뒤 대각 마무리' },
  { id: 'smash_course', name: '스매시 코스', icon: '🎯', goal: 2, coin: 25, tier: 2, desc: '직선·대각 스매시로 각각 1득점' },
  { id: 'net_dominate', name: '네트 제압', icon: '🪶', goal: 1, coin: 28, tier: 3, desc: '헤어핀으로 유도한 뒤 스매시 마무리' },
  { id: 'defend_counter', name: '수비→역습', icon: '🛡️', goal: 1, coin: 30, tier: 4, desc: '상대 스매시 2회를 받아낸 뒤 득점' },
];
export function tacticChallenge(id) { return TACTIC_CHALLENGES.find((c) => c.id === id) || null; }
/* 아레나 단계별 오늘의 도전 풀 — D조 3개 · C조 4개 · B~A조 5개 · 자강조 이상 6개 */
export function tacticPool(arenaIdx) {
  const idx = Math.max(0, Math.min(ARENAS.length - 1, arenaIdx | 0));
  const all = TACTIC_CHALLENGES.slice().sort((a, b) => (a.tier - b.tier) || (TACTIC_CHALLENGES.indexOf(a) - TACTIC_CHALLENGES.indexOf(b)));
  const allowed = all.filter((c) => c.tier <= idx);
  const fill = all.filter((c) => c.tier > idx);
  const take = Math.min(all.length, Math.max(3, idx + 3));
  return allowed.concat(fill).slice(0, take);
}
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
