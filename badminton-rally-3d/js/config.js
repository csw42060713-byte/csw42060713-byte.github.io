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
  rookie: {
    key: 'rookie', name: '초보', tag: '동호인 D', short: '초보',
    aiSpeed: 4.15, aiAccel: 11.0, reaction: 0.3, reach: 1.66,
    aimErr: 0.72, smashChance: 0.12, dropChance: 0.34, netAttack: 0.06,
    stamina: 0.85, staminaDrain: 1.25, guide: 0.95, assist: 0.4,
    aggr: 0.35, lineMargin: 1.0,
    perfectR: 0.62, goodR: 1.12, shuttle: 0.94, aiErrMul: 1.0, netRescue: 0.95,
  },
  mid: {
    key: 'mid', name: '중급', tag: 'B조', short: '중급',
    aiSpeed: 4.55, aiAccel: 12.4, reaction: 0.24, reach: 1.7,
    aimErr: 0.58, smashChance: 0.22, dropChance: 0.32, netAttack: 0.18,
    stamina: 1.0, staminaDrain: 1.0, guide: 0.7, assist: 0.12,
    aggr: 0.55, lineMargin: 0.8,
    perfectR: 0.5, goodR: 0.96, shuttle: 0.96, aiErrMul: 1.0, netRescue: 0.92,
  },
  pro: {
    key: 'pro', name: '고수', tag: '체전급', short: '고수',
    aiSpeed: 5.05, aiAccel: 15.8, reaction: 0.16, reach: 1.82,
    aimErr: 0.45, smashChance: 0.29, dropChance: 0.28, netAttack: 0.42,
    stamina: 1.15, staminaDrain: 0.85, guide: 0.28, assist: 0.0,
    aggr: 0.85, lineMargin: 0.5,
    perfectR: 0.38, goodR: 0.8, shuttle: 1.04, aiErrMul: 0.9, netRescue: 0.85,
  },
};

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
  netSide: 0.18,
  buffer: 0.34,
};

/* ---------------- 성장 · 진행 ---------------- */
export const LEVEL = {
  MAX: 30,
  expFor(level) { return 120 + (level - 1) * 60; },
  coinsFor(level) { return 160 + level * 40; },
  tokenEvery: 1,           // 레벨업마다 무료 스탯 포인트
};

/* 일일 미션 — 날마다 리셋 */
export const MISSIONS = [
  { id: 'smash', name: '스매시로 3점 뽑기', hint: '아래로 강하게 스와이프', target: 3, coin: 80, icon: '💥' },
  { id: 'rally', name: '8타 이상 랠리 2회', hint: '꾸준히 주고받기', target: 2, coin: 70, icon: '🔁' },
  { id: 'win', name: '시합 2승', hint: '오늘의 승리', target: 2, coin: 100, icon: '🏆' },
  { id: 'perfect', name: 'PERFECT 판정 12회', hint: '타이밍 정확히', target: 12, coin: 90, icon: '🎯' },
];

/* 업적 — 한 번 달성하면 영구 */
export const ACHIEVEMENTS = [
  { id: 'firstWin', name: '첫 승리', desc: '시합에서 처음 이겼다', coin: 100, icon: '🥇', check: (s) => s.record.wins >= 1 },
  { id: 'streak3', name: '3연승', desc: '3시합 연속 승리', coin: 200, icon: '🔥', check: (s) => (s.profile.bestStreak || 0) >= 3 },
  { id: 'rally15', name: '15타 랠리', desc: '한 랠리에서 15번 주고받기', coin: 150, icon: '🔁', check: (s) => (s.record.bestRally || 0) >= 15 },
  { id: 'smash50', name: '스매시 50회', desc: '스매시 누적 50회', coin: 150, icon: '💥', check: (s) => (s.profile.smashes || 0) >= 50 },
  { id: 'rival3', name: '도장 3개', desc: '라이벌 3명 격파', coin: 300, icon: '🎖', check: (s) => (s.rivals.cleared || []).length >= 3 },
  { id: 'codex50', name: '수집가', desc: '파츠 도감 50% 달성', coin: 250, icon: '🧩', check: (s, pct) => pct >= 50 },
  { id: 'level5', name: '레벨 5', desc: '선수 레벨 5 달성', coin: 200, icon: '⭐', check: (s) => (s.profile.level || 1) >= 5 },
];

/* 도장깨기 라이벌 사다리 — 순서대로 격파하면 다음 상대 해금 */
export const RIVALS = [
  { id: 'r1', name: '망포 체육관 신입', tag: 'D조 · 입문', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 90, line: '클리어만 올려 주는 순한 상대' },
  { id: 'r2', name: '철벽 수비수', tag: 'C조 · 수비', emoji: '🛡', style: 'defender', diff: 'mid', reward: 150, line: '코트를 넓게 쓰는 랠리형' },
  { id: 'r3', name: '네트 앞 장인', tag: 'C조 · 속공', emoji: '🎯', style: 'netter', diff: 'mid', reward: 200, line: '헤어핀과 푸시로 앞쪽을 흔든다' },
  { id: 'r4', name: '파워 스매셔', tag: 'B조 · 공격', emoji: '⚡', style: 'attacker', diff: 'mid', reward: 260, line: '높게 뜨면 반드시 내려친다' },
  { id: 'r5', name: '올라운드 에이스', tag: 'A조 · 종합', emoji: '🏅', style: 'allround', diff: 'mid', reward: 320, line: '빈 곳만 정확히 찌른다' },
  { id: 'r6', name: '체전급 챔피언', tag: '체전급 · 최종', emoji: '👑', style: 'allround', diff: 'pro', reward: 500, line: '이 게임의 마지막 관문' },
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

/* 내 배드민턴 DNA — 플레이 성향 칭호 */
export const DNA_TITLES = [
  { id: 'bomber', name: '폭격기 스매셔', desc: '스매시 비율이 압도적인 공격 성향', color: '#ff8a2f' },
  { id: 'netking', name: '네트 앞 지배자', desc: '드롭·헤어핀으로 앞쪽을 장악', color: '#7fd8ff' },
  { id: 'wall', name: '철벽 수비수', desc: '클리어·리프트로 랠리를 버티는 수비형', color: '#8fe36a' },
  { id: 'engine', name: '드라이브 엔진', desc: '플랫 드라이브로 템포를 올리는 스타일', color: '#c6f24e' },
  { id: 'allround', name: '올라운드 지휘관', desc: '코스를 고루 쓰는 균형형', color: '#ffc24b' },
];

/* 스탯 */
export const STAT = { MIN: 5, MAX: 20, BASE: 5 };
export const STAT_INFO = {
  stamina: { name: '체력', sub: 'STAMINA', color: '#3ee08b', desc: '게이지 소모 ↓ · 세트 간 회복 ↑' },
  speed: { name: '스피드', sub: 'SPEED', color: '#4aa3ff', desc: '풋워크 이동 속도 · 리치 ↑' },
  power: { name: '파워', sub: 'POWER', color: '#ff8a2f', desc: '스매시 속도 · 클리어 깊이 ↑' },
};

export function statCost(level) {
  // 5→6: 60, 6→7: 80 ... 19→20: 340
  return 60 + (level - STAT.MIN) * 20;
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
export const REWARD = {
  rally: 8,
  point: 5,
  perfect: 3,
  winner: 18,
  setWin: 50,
  matchWin: 150,
  matchLose: 70,
  quit: 25,
  start: 120, // 첫 시작 코인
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
