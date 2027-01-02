/* ============================================================
 * store.js — 저장(localStorage) · 코인 · 🔑 열쇠 · 스탯 · 라켓 스킨 · 상자
 *  라켓 스킨 JSON 모양: { body, frame, string, grip, stencil, charm, effect, initial }
 * ============================================================ */
import {
  PARTS, SLOTS, BODIES, STAT, REWARD, KEY, statCost, freePart, partRow, partPrice, partName, TECHNIQUES,
  /* v1.29.24 — 등급별 통일 가격표(일반 1,000 · 고급 2,000 · 레어 5,000 · 에픽 10,000 · 레전드 20,000 G) */
  PART_PRICE_BY_GRADE, partPriceOfGrade,
  EVOLVE, evoStage, TACTICS, TACTIC_MAX, RANKS, COURT_SKINS, COURT_SKIN_IDS, courtCostOf, SKILLS, SKILL_MAX, LEVEL,
  ARENAS, arenaIndex, CHEST_TYPES, CHEST_SLOTS, PART_RARITY_ORDER, rarityAllowed,
  SLOT_BONUS_STATS, partBonusList, RACKET_BONUS_CAP, RACKET_SKINS, skinById, skinRarityPool, skinParts, TROPHY_ROAD,
  LEAGUE_PROMO, leagueCap,
  SKIN_PART_ORDER, SKIN_PART_LABEL, skinPieceId, skinPiecesOf, ALL_PIECES, pieceById, piecesOfGrade, PIECE_TOTAL,
  SKIN_GRADES, SKIN_GRADE_BY_KEY, SKIN_GRADE_BY_NUM, skinGradeOf, skinGradeNum,
  CHEST_GRADE_DROP, CHEST_GRADE_SKIN_PCT, CHEST_GRADE_BONUS, chestLegendOddsPct, CHEST_NOSKIN_BONUS,
  skinBonusLines, skinPassive,
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 */
  collectionTotals, collectionBonusOf,
  EMOTES, EMOTE_FREE_IDS, EMOTE_COST, EMOTE_DROP_CHANCE, emoteById,
  VICTORY_CELEBS, celebById,
  ATTENDANCE_DAYS, ATTENDANCE_SPECIAL_DAYS, attendanceRewardOf, ATTENDANCE_REWARDS, attendanceRewardFullText,
  PREMIUM_BOX_ORDER, PREMIUM_DROP_BY_ARENA, premiumDropTable, trophyRewardParts, trophyRewardFullText, trophyRewardShortText,
  /* v1.29.24 — ✨ 등급별 파편(중복 파츠 = 그 등급 파편 +1) · 파편 합성 · 발사기 일일 상한 · 트로피 5,000 상한 */
  FEEDER, TROPHY_MAX, DUP_SHARDS, DUP_GOLD, GRADE_SHARD_KEYS, GRADE_SHARD_NAME, SHARD_EVOLVE, shardEvolveTier, shardEvolveChance,
} from './config.js?v=1.29.28';

/* v1.28.52 — 브랜드 분리(코트 스매시)와 함께 저장 키도 새 이름으로 옮깁니다.
 *  예전 키(smashrally3d.save.v1)에 저장본이 있으면 처음 한 번 그대로 이어받아 새 키로 옮겨 저장합니다. */
const SAVE_KEY = 'courtsmash.save.v1';
const OLD_SAVE_KEY = 'smashrally3d.save.v1';
const DIFF_KEYS = ['rookie', 'mid', 'pro', 'elite'];
const STYLE_KEYS = ['defender', 'attacker', 'netter', 'allround'];
const TECH_IDS = TECHNIQUES.map((t) => t.id);
const SKILL_IDS = SKILLS.map((s) => s.id);

function defaultSave() {
  const owned = {};
  SLOTS.forEach((s) => {
    owned[s] = PARTS[s].filter((r) => r[4] === 0).map((r) => r[0]);
  });
  return {
    v: 2,
    coins: REWARD.start,
    earned: 0,
    /* v1.28.52 — 🔑 열쇠 (골드로 구매 · 상자 즉시 열기) · 보유 라켓 스킨 */
    keys: KEY.start,
    /* v1.28.91 — skins.pieces: 개별 보유 파츠 id(`${skinId}:${part}`) · equippedParts: 파츠별 장착 id · owned: 4/4 풀세트 스킨 */
    skins: { owned: [], pieces: [], equippedParts: {} },
    /* v1.29.24 — ✨ 스킨 파편(구버전 전용: v1.29.24 에서 등급별 파편 일반(n)으로 1회 무손실 이전 후 0 고정) */
    skinShards: 0,
    /* v1.29.24 — ✨ 등급별 파편(중복 파츠 1개 = 그 등급 파편 +1) · craftPity(합성 단계별 연속 실패 보정 횟수) */
    gradeShards: { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 },
    craftPity: {},
    /* v1.29.24 — 훈련장 6구질 발사기 일일 보상 누적(KST 날짜 · 하루 최대 500G · 200EXP) */
    feederDaily: { date: '', gold: 0, exp: 0 },
    /* v1.28.66 — 영구 해금한 코트 스킨(실내 체육관은 기본 보유, 해변·나이트 네온은 🔑 10개로 해금) */
    courtsOwned: ['gym'],
    equippedSkin: '',
    stats: { stamina: STAT.BASE, speed: STAT.BASE, power: STAT.BASE },
    racket: {
      body: 'power77', frame: 'matte', string: 'lime', grip: 'black',
      stencil: 'none', charm: 'none', effect: 'none', initial: '',
    },
    owned,
    bodies: ['power77'],
    imported: null,       // { at, name, missing[] }
    rating: 1000,
    flags: {},            // 첫 시합 · 온보딩 등
    record: { wins: 0, losses: 0, matches: 0, bestRally: 0, bestSpeedKmh: 0, bestSmashKmh: 0 },
    /* v1.28.57 — diff: null = 자동(트로피 조 기반). 예전 난이도 선택값은 별도 플래그가 있을 때만 씁니다. */
    settings: { muted: false, leftHand: false, diff: null, mode: 11, style: 'attacker', view3p: false, court: 'gym', emoteBlock: false, lobbyMode: '2d', gfxQuality: 'normal', lang: 'ko' },
    /* v1.28.57 — 내 캐릭터 성별('male' | 'female'). 가방 상단 토글로 바꾸고 저장됩니다. */
    playerGender: 'male',
    /* v1.28.76 — 시우·하린 2톱 기본 승격: 캐릭터는 'siwoo'(시우 3D) | 'harin'(하린 3D) 2종. 신규 기본은 siwoo
     *  (기존 'm'/'f' 저장본은 아래 마이그레이션에서 siwoo/harin 으로 자동 전환) */
    avatar: 'siwoo',
    // ---- 성장 ----
    profile: { level: 1, exp: 0, totalExp: 0, streak: 0, bestStreak: 0, smashes: 0, tokens: 0, nick: '' },
    daily: { date: '', c: { smash: 0, rally: 0, win: 0, perfect: 0 }, claimed: [] },
    ach: { unlocked: [], claimed: [] },
    rivals: { cleared: [], current: 0 },
    tech: { unlocked: ['netkill'], equipped: 'netkill' },
    dna: { last: null, count: 0 },
    // ---- v1.8 진화 · 전술 · 급수 ----
    evo: 0,                                                     // 라켓 진화 단계 0~3
    tactics: { jumpSmash: 0, slideReach: 0, crossHairpin: 0 },    // 전술 스킬 3칸 0~5
    promo: { tier: 0, pts: 0, wins: 0, losses: 0, cleared: [] },  // 급수(D→C→B→A→자강조) · 시합 포인트
    // ---- v1.26 훈련장 ----
    training: { runs: 0, hits: 0, coin: 0, exp: 0, best: 0, last: null },
    // ---- v1.28 액티브 스킬 (v1.28.19: 스킬 조각 + 코인으로 레벨업 · Lv.1~5 · 1개 장착) ----
    skills: { sp: 1, lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step', spent: 0 },
    // ---- v1.28.19 트로피 · 상자 4칸 ----
    trophy: 0,
    /* v1.28.57 — 정식 승급한 최고 조(0 D조 ~ 4 선수). 트로피는 이 조의 다음 커트라인에서 cap됩니다. */
    unlockedLeague: 0,
    /* v1.28.69 — inbox: 레벨업 마일스톤 상자 등 슬롯이 꽉 찼을 때 안전 보관함(빈 칸이 생기면 자동 입고) */
    chests: { slots: [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null], unlocking: -1, opened: 0, inbox: [] },
    // ---- v1.28.52 트로피 로드(구간 마일스톤 보상 수령 기록 — 중복 지급 차단) ----
    trophyRoad: { claimed: [] },
    /* v1.28.91 — 🔥 조 승급 보스전: cleared{'0'..'4'} 격파 기록 · retry(패배 직후 즉시 재도전 슬롯) · titles(보유 칭호·배지) */
    boss: { cleared: {}, retry: null, titles: [] },
    /* v1.28.70 — 📅 누적 출석(하루 1회 KST 날짜 기준 +1) · v1.29.24 — 30일 캘린더(claimed: 받은 날 번호 1~30 · claimDate: 마지막 수령 KST 날짜로 하루 1회 제한) */
    attendance: { last: '', days: 0, claimed: [], claimDate: '', month: '' },
    /* v1.29.24 — 📅 오늘의 상점 6칸 당일 고정 저장(무언가 사도 그날 구성이 바뀌지 않음 · 자정에 새 날짜로 교체) */
    dailyShop: { date: '', topGrade: '', offers: [] },
    emotes: { owned: ['fist'], equipped: 'fist' },
    celebs: { owned: [], equipped: '' },
    /* v1.28.91 — 첫 90초 온보딩: 상자에서 100% 확정 지급한 파츠(save.onboard.giftPieceId) — 3단계 가방 1탭 장착 안내용 */
    onboard: { giftPieceId: '', giftSkinId: '', at: 0 },
    // ---- v1.28.19 실전 전술 챌린지 (일일 3개) ----
    challenge: {
      date: '', arena: -1, ids: [], progress: {}, cleared: [],
      meta: { cleanStreak: 0, cleanBest: 0 },
      keyClaimed: false,
    },
  };
}

function clone(o) { return JSON.parse(JSON.stringify(o)); }

/** 기본값 병합 — 예전 저장본에 새 필드가 없어도 안전하게 채웁니다. */
function mergeDeep(base, extra) {
  if (!extra || typeof extra !== 'object') return base;
  const out = Array.isArray(base) ? base.slice() : Object.assign({}, base);
  Object.keys(extra).forEach((k) => {
    const b = base ? base[k] : undefined;
    const e = extra[k];
    if (e === null || e === undefined) return;              // 기본값 유지
    if (Array.isArray(e)) out[k] = e.slice();
    else if (typeof e === 'object' && b && typeof b === 'object' && !Array.isArray(b)) out[k] = mergeDeep(b, e);
    else out[k] = e;
  });
  return out;
}

export const save = (() => {
  let s = defaultSave();
  let hadSkills = false;
  /* v1.28.76 — 기존 세이브의 avatar('m'|'f')를 시우·하린으로 옮기는 마이그레이션 판별용(o0 = 저장된 원본) */
  let hadRaw = false;
  let hadTrophy = false;
  let hadChests = false;
  let o0 = null;
  try {
    let raw = localStorage.getItem(SAVE_KEY);
    if (!raw) {
      const old = localStorage.getItem(OLD_SAVE_KEY);
      if (old) { raw = old; try { localStorage.setItem(SAVE_KEY, old); } catch (e2) { /* 용량 초과 */ } }
    }
    if (raw) {
      const o = JSON.parse(raw);
      if (o && typeof o === 'object') {
        o0 = o;
        hadRaw = true;
        hadSkills = !!(o.skills && typeof o.skills === 'object' && !Array.isArray(o.skills));
        hadTrophy = typeof o.trophy === 'number' && isFinite(o.trophy);
        hadChests = !!(o.chests && typeof o.chests === 'object' && Array.isArray(o.chests.slots));
        s = mergeDeep(defaultSave(), o);
        s.stats = Object.assign({ stamina: 5, speed: 5, power: 5 }, o.stats || {});
        s.racket = Object.assign(clone(defaultSave().racket), o.racket || {});
        s.settings = Object.assign(clone(defaultSave().settings), o.settings || {});
        s.flags = Object.assign({}, o.flags || {});
        if (s.rating == null) s.rating = 1000;
        s.record = Object.assign(clone(defaultSave().record), o.record || {});
        s.owned = Object.assign(clone(defaultSave().owned), o.owned || {});
        s.bodies = Array.isArray(o.bodies) ? o.bodies.filter((b) => BODIES[b]) : ['power77'];
        if (s.coins == null || isNaN(s.coins)) s.coins = REWARD.start;
        if (!Array.isArray(s.rivals.cleared)) s.rivals.cleared = [];
        if (!Array.isArray(s.tech.unlocked) || !s.tech.unlocked.length) s.tech.unlocked = ['netkill'];
        if (!s.tech.equipped || s.tech.unlocked.indexOf(s.tech.equipped) < 0) s.tech.equipped = s.tech.unlocked[0];
        // v1 → v2: 조작 방향 수정과 함께 첫 사용자 난이도를 초보로 (한 번만 · 메뉴에서 변경 가능)
        if (o.v !== 2) {
          if ((o.record && o.record.matches || 0) < 6 && s.settings.diff === 'mid') {
            s.settings.diff = 'rookie';
            s.flags.diffMigrated = true;
          }
          s.v = 2;
        }
      }
    }
  } catch (e) { /* 저장이 깨져도 게임은 뜨도록 */ }
  // 숫자 필드 보정 — 예전·손상된 저장본도 안전하게
  const num = (v, d) => (typeof v === 'number' && isFinite(v) ? v : d);
  // ---- 구조 보정: 손상된 JSON(문자열·null·배열)에서도 절대 멈추지 않게 ----
  const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : null);
  const base0 = defaultSave();
  if (!obj(s.profile)) s.profile = clone(base0.profile);
  if (typeof s.profile.nick !== 'string') s.profile.nick = '';
  s.profile.nick = s.profile.nick.replace(/[^\w가-힣ㄱ-ㅎㅏ-ㅣ\-_. ]/g, '').slice(0, 10);
  if (!obj(s.record)) s.record = clone(base0.record);
  if (!obj(s.settings)) s.settings = clone(base0.settings);
  if (s.settings.lobbyMode !== '3d') s.settings.lobbyMode = '2d';   /* v1.28.91 — 로비 화면: 기본 2D 키아트 · 설정에서 3D 전환 */
  if (['normal', 'sharp', 'max'].indexOf(s.settings.gfxQuality) < 0) s.settings.gfxQuality = 'normal';   /* v1.28.91 — 그래픽 화질: 보통 1.75(기본·안전) / 선명 2.0 / 최고 2.25 — A25 WebGL OOM 방지 위해 기본 1.75 */
  if (s.settings.lang !== 'en' && s.settings.lang !== 'ko') s.settings.lang = 'ko';   /* v1.29.24 — 🌐 즉시 번역 언어('ko' | 'en') · i18n.js 가 localStorage('cs_lang') 와 함께 동기화 */
  if (s.playerGender !== 'female' && s.playerGender !== 'male') s.playerGender = 'male';   // v1.28.57 — 손상/구 저장본 보정
  /* v1.28.76 — 시우·하린 2톱 기본 승격 마이그레이션(멱등):
   *  · 신규 유저(localStorage 비어 있음) → defaultSave().avatar = 'siwoo'
   *  · 기존 세이브: 'm' 또는 avatar 미설정 → 'siwoo' · 'f' → 'harin' · 이미 'siwoo'/'harin' 이면 그대로 유지
   *  · playerGender 도 캐릭터에 맞춰 동기화(하린=female · 시우=male) */
  {
    const hasRaw = hadRaw && o0 && typeof o0 === 'object';
    const rawAv = hasRaw ? o0.avatar : null;
    const rawG = hasRaw ? o0.playerGender : null;
    const gHint = (rawG === 'female' || s.playerGender === 'female') ? 'female' : 'male';
    let av;
    if (rawAv === 'siwoo' || rawAv === 'harin') av = rawAv;
    else if (rawAv === 'f') av = 'harin';
    else if (rawAv === 'm') av = 'siwoo';
    else if (rawAv == null) av = gHint === 'female' ? 'harin' : 'siwoo';      // 아주 옛 저장본(avatar 없음)
    else av = gHint === 'female' ? 'harin' : 'siwoo';                       // 모르는 값
    s.avatar = av;
    s.playerGender = av === 'harin' ? 'female' : 'male';
    if (hasRaw && rawAv !== av) { s.flags = s.flags || {}; s.flags.avatar76Migrated = true; }
  }
  if (!obj(s.onboard)) s.onboard = { giftPieceId: '', giftSkinId: '', at: 0 };
  if (typeof s.onboard.giftPieceId !== 'string') s.onboard.giftPieceId = '';
  if (s.onboard.giftPieceId && !pieceById(s.onboard.giftPieceId)) s.onboard.giftPieceId = '';
  if (!obj(s.stats)) s.stats = { stamina: STAT.BASE, speed: STAT.BASE, power: STAT.BASE };
  if (!obj(s.daily)) s.daily = clone(base0.daily);
  if (!obj(s.daily.c)) s.daily.c = { smash: 0, rally: 0, win: 0, perfect: 0 };
  if (!Array.isArray(s.daily.claimed)) s.daily.claimed = [];
  if (!obj(s.ach)) s.ach = clone(base0.ach);
  if (!Array.isArray(s.ach.unlocked)) s.ach.unlocked = [];
  if (!Array.isArray(s.ach.claimed)) s.ach.claimed = [];
  if (!obj(s.rivals)) s.rivals = clone(base0.rivals);
  if (!Array.isArray(s.rivals.cleared)) s.rivals.cleared = [];
  if (!obj(s.tech)) s.tech = clone(base0.tech);
  if (!Array.isArray(s.tech.unlocked) || !s.tech.unlocked.length) s.tech.unlocked = ['netkill'];
  s.tech.unlocked = s.tech.unlocked.filter((id) => TECH_IDS.indexOf(id) >= 0);
  if (!s.tech.unlocked.length) s.tech.unlocked = ['netkill'];
  if (TECH_IDS.indexOf(s.tech.equipped) < 0) s.tech.equipped = s.tech.unlocked[0];
  if (!obj(s.dna)) s.dna = clone(base0.dna);
  // ---- v1.8: 진화 · 전술 · 급수 — 예전 저장본에는 없으므로 기본값으로 채웁니다 ----
  s.evo = Math.max(0, Math.min(EVOLVE.length - 1, Math.round(num(s.evo, 0))));
  if (!obj(s.tactics)) s.tactics = clone(base0.tactics);
  TACTICS.forEach((t) => {
    s.tactics[t.id] = Math.max(0, Math.min(TACTIC_MAX, Math.round(num(s.tactics[t.id], 0))));
  });
  if (!obj(s.promo)) s.promo = clone(base0.promo);
  s.promo.tier = Math.max(0, Math.min(RANKS.length - 1, Math.round(num(s.promo.tier, 0))));
  s.promo.pts = Math.max(0, Math.round(num(s.promo.pts, 0)));
  s.promo.wins = Math.max(0, Math.round(num(s.promo.wins, 0)));
  s.promo.losses = Math.max(0, Math.round(num(s.promo.losses, 0)));
  if (!Array.isArray(s.promo.cleared)) s.promo.cleared = [];
  s.promo.cleared = s.promo.cleared.filter((id) => RANKS.some((r) => r.id === id));
  if (s.promo.tier >= RANKS.length - 1) s.promo.pts = 0;
  // ---- v1.26 훈련장 기록 ----
  if (!obj(s.training)) s.training = clone(base0.training);
  ['runs', 'hits', 'coin', 'exp', 'best'].forEach((k) => {
    s.training[k] = Math.round(num(s.training[k], 0));
  });
  // ---- v1.28 액티브 스킬: 레벨업마다 SP 1 (누적 SP = 플레이어 레벨) · 기존 저장본은 소급 지급 ----
  if (!obj(s.skills)) s.skills = clone(base0.skills);
  if (!obj(s.skills.lv)) s.skills.lv = clone(base0.skills.lv);
  SKILL_IDS.forEach((id) => {
    s.skills.lv[id] = Math.max(0, Math.min(SKILL_MAX, Math.round(num(s.skills.lv[id], id === 'gale_step' ? 1 : 0))));
  });
  if (s.skills.lv.gale_step < 1) s.skills.lv.gale_step = 1;   // 질풍스텝은 Lv.1 기본 해금
  if (SKILL_IDS.indexOf(s.skills.equipped) < 0 || s.skills.lv[s.skills.equipped] < 1) s.skills.equipped = 'gale_step';
  if (!hadSkills) {
    /* v1.28 이전 저장본: 쌓인 레벨만큼 SP 를 소급 지급해 바로 원하는 스킬을 올릴 수 있게 합니다.
     * (Lv.1 = 기본 1SP + 레벨업마다 1SP → 누적 SP = 플레이어 레벨) */
    s.skills.sp = Math.max(1, s.profile.level);
    SKILL_IDS.forEach((id) => { if (id !== 'gale_step') s.skills.lv[id] = 0; });
    s.skills.lv.gale_step = 1;
    s.skills.equipped = 'gale_step';
    s.skills.spent = 0;
  } else {
    s.skills.sp = Math.max(0, Math.round(num(s.skills.sp, 0)));
    s.skills.spent = Math.max(0, Math.round(num(s.skills.spent, 0)));
  }
  /* ---- v1.28.19: 트로피 · 상자 · 스킬 조각 — 예전 저장본 안전 마이그레이션 ----
   *  · 예전 기량(rating, 1000 기준) → 트로피 구간으로 환산 (1000→100 D조, 1300→700 B~A조 …)
   *  · 스탯 토큰 → 코인으로 환산 (1개 = 250 코인 · 토큰 화폐 제거)
   *  · 남은 SP → 스킬 조각으로 환산 (1 SP = 2조각 · SP 화폐 제거) */
  if (!hadTrophy) {
    s.trophy = hadRaw ? Math.max(0, Math.min(3000, Math.round(((num(s.rating, 1000) - 950) * 2)))) : 0;
  }
  s.trophy = Math.max(0, Math.min(TROPHY_MAX, Math.round(num(s.trophy, 0))));   /* v1.29.24 — 트로피 상한 5,000 */
  if (!obj(s.skills.shards)) s.skills.shards = clone(base0.skills.shards);
  SKILL_IDS.forEach((id) => {
    s.skills.shards[id] = Math.max(0, Math.round(num(s.skills.shards[id], 0)));
  });
  if (!hadChests) {
    s.chests = clone(base0.chests);
    const tok = Math.max(0, Math.round(num(s.profile.tokens, 0)));
    if (tok > 0) { s.coins = Math.max(0, Math.round(num(s.coins, 0))) + tok * 250; s.profile.tokens = 0; }
    const sp = Math.max(0, Math.round(num(s.skills.sp, 0)));
    if (sp > 0) {
      const total = sp * 2;
      const each = Math.floor(total / SKILL_IDS.length);
      SKILL_IDS.forEach((id) => { s.skills.shards[id] += each; });
      s.skills.shards.gale_step += total - each * SKILL_IDS.length;
    }
  }
  s.skills.sp = 0;            // v1.28.19 — SP 화폐 제거 (조각으로 환산 완료)
  if (!obj(s.chests)) s.chests = clone(base0.chests);
  if (!Array.isArray(s.chests.slots)) s.chests.slots = [];
  s.chests.slots = s.chests.slots.slice(0, CHEST_SLOTS);
  while (s.chests.slots.length < CHEST_SLOTS) s.chests.slots.push(null);
  s.chests.slots = s.chests.slots.map((c) => {
    if (!c || typeof c !== 'object' || !CHEST_TYPES[c.type]) return null;
    const st = (c.state === 'unlocking' || c.state === 'ready' || c.state === 'locked') ? c.state : 'locked';
    return { type: c.type, state: st, endsAt: Math.max(0, Math.round(num(c.endsAt, 0))) };
  });
  s.chests.unlocking = s.chests.slots.findIndex((c) => c && c.state === 'unlocking');
  /* v1.29.24 — 손상된 보관함(inbox) 방어: 문자열·null·잘못된 상자 타입이면 빈 배열로 정리(열 때 예외 0) */
  if (!Array.isArray(s.chests.inbox)) s.chests.inbox = [];
  s.chests.inbox = s.chests.inbox.filter((t) => typeof t === 'string' && !!CHEST_TYPES[t]).slice(0, 60);
  s.chests.opened = Math.max(0, Math.round(num(s.chests.opened, 0)));
  if (!obj(s.owned)) s.owned = clone(base0.owned);
  if (!Array.isArray(s.bodies)) s.bodies = ['power77'];
  /* v1.28.52 — 🔑 열쇠 · 보유 라켓 스킨 마이그레이션.
   *  예전 저장본(skins 없음)은 지금까지 모은 파츠로 완성되는 스킨을 보유 처리합니다. */
  const hadSkinsField = !!(o0 && o0.skins && Array.isArray(o0.skins.owned));
  const hadUnlockedLeague = !!(o0 && typeof o0.unlockedLeague === 'number' && isFinite(o0.unlockedLeague));
  const hadTrophySmart = !!(o0 && typeof o0.trophy === 'number' && isFinite(o0.trophy));
  if (!hadSkinsField) {
    const ownList = [];
    RACKET_SKINS.forEach((sk) => {
      const parts = skinParts(sk);
      const okAll = parts.every((pt) => (pt.slot === 'body' ? (s.bodies || []).indexOf(pt.id) >= 0 : ((s.owned[pt.slot] || []).indexOf(pt.id) >= 0)));
      if (okAll) ownList.push(sk.id);
    });
    s.skins = { owned: ownList };
    s.equippedSkin = '';
  }
  if (!obj(s.skins)) s.skins = { owned: [], pieces: [], equippedParts: {} };
  if (!Array.isArray(s.skins.owned)) s.skins.owned = [];
  s.skins.owned = s.skins.owned.filter((id, i, arr) => !!skinById(id) && arr.indexOf(id) === i);
  /* v1.28.91 — 124피스 하위 호환 마이그레이션(멱등):
   *  · 이미 통세트(owned)로 갖던 스킨은 4/4 파츠 전부 보유로 자동 이전
   *  · pieces 배열이 없던 기존 세이브도 위 규칙으로 채워집니다 */
  if (!Array.isArray(s.skins.pieces)) s.skins.pieces = [];
  {
    const seen = {};
    const list = [];
    s.skins.pieces.forEach((id) => { if (pieceById(id) && !seen[id]) { seen[id] = 1; list.push(id); } });
    s.skins.owned.forEach((sid) => { skinPiecesOf(sid).forEach((id) => { if (!seen[id]) { seen[id] = 1; list.push(id); } }); });
    s.skins.pieces = list;
  }
  if (!obj(s.skins.equippedParts)) s.skins.equippedParts = {};
  Object.keys(s.skins.equippedParts).forEach((k) => {
    const id = s.skins.equippedParts[k];
    if (id === '') return;   /* v1.29.24 — '' = 사용자가 '내 파츠' 탭에서 해제한 슬롯 표시(유지) */
    if (SKIN_PART_ORDER.indexOf(k) < 0 || !pieceById(id) || s.skins.pieces.indexOf(id) < 0) delete s.skins.equippedParts[k];
  });
  /* v1.29.24 — ✨ 등급별 파편 · 합성 실패 보정 횟수(기존 저장본 호환)
   *  · 구버전 save.skinShards 는 버리지 않고 일반(n) 파편으로 1:1 무손실 이전 후 0으로 정리(재진입 중복 변환 0)
   *  · 구버전 evolvePity(단계별 실패 보정)는 craftPity 로 그대로 이어받습니다 */
  if (!obj(s.gradeShards)) s.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
  GRADE_SHARD_KEYS.forEach((k) => { s.gradeShards[k] = Math.max(0, Math.round(num(s.gradeShards[k], 0))); });
  {
    const legacyShards = Math.max(0, Math.round(num(s.skinShards, 0)));
    if (legacyShards > 0) {
      s.gradeShards.n = Math.max(0, Math.round(num(s.gradeShards.n, 0))) + legacyShards;
      s.flags = s.flags || {};
      s.flags.shardsMigrated = true;
    }
    s.skinShards = 0;
  }
  if (!obj(s.craftPity)) s.craftPity = {};
  {
    const oldPity = (o0 && obj(o0.evolvePity)) ? o0.evolvePity : null;
    SHARD_EVOLVE.forEach((t) => {
      const cur = (s.craftPity[t.key] == null && oldPity) ? num(oldPity[t.key], 0) : num(s.craftPity[t.key], 0);
      s.craftPity[t.key] = Math.max(0, Math.min(999, Math.round(cur)));
    });
  }
  if (s.evolvePity) delete s.evolvePity;
  if (!obj(s.feederDaily)) s.feederDaily = { date: '', gold: 0, exp: 0 };
  if (typeof s.feederDaily.date !== 'string') s.feederDaily.date = '';
  s.feederDaily.gold = Math.max(0, Math.round(num(s.feederDaily.gold, 0)));
  s.feederDaily.exp = Math.max(0, Math.round(num(s.feederDaily.exp, 0)));
  if (typeof s.equippedSkin !== 'string') s.equippedSkin = '';
  if (s.equippedSkin && s.skins.owned.indexOf(s.equippedSkin) < 0) s.equippedSkin = '';
  /* 장착 파츠가 비어 있으면(구 저장본) 장착 스킨의 4파츠로 채움 */
  if (s.equippedSkin && !Object.keys(s.skins.equippedParts).length) {
    SKIN_PART_ORDER.forEach((pt) => { s.skins.equippedParts[pt] = skinPieceId(s.equippedSkin, pt); });
  }
  /* v1.28.91 — equippedParts 가 save.racket 과 어긋난 저장본 동기화(파츠가 진실) */
  if (Object.keys(s.skins.equippedParts).length) {
    s.racket = s.racket || {};
    SKIN_PART_ORDER.forEach((pt) => {
      const pi2 = pieceById(s.skins.equippedParts[pt]);
      if (!pi2 || !pi2.skin || !pi2.skin.cfg) return;
      const c2 = pi2.skin.cfg;
      if (c2[pt] != null) s.racket[pt] = c2[pt];
      if (pt === 'string' && c2.stencil != null) s.racket.stencil = c2.stencil;
      if (pt === 'grip' && c2.charm != null) s.racket.charm = c2.charm;
      if (pt === 'body' && c2.effect != null) s.racket.effect = c2.effect;
    });
  }
  s.keys = Math.max(0, Math.min(KEY.maxStack, Math.round(num(s.keys, KEY.start))));
  s.coins = Math.max(0, Math.round(num(s.coins, REWARD.start)));
  s.earned = Math.max(0, Math.round(num(s.earned, 0)));
  s.rating = Math.max(0, num(s.rating, 1000));
  s.profile.level = Math.max(1, Math.min(LEVEL.MAX, Math.round(num(s.profile.level, 1))));   // v1.28.2 — 레벨 상한(50)까지 보존
  s.profile.exp = Math.max(0, Math.round(num(s.profile.exp, 0)));
  s.profile.totalExp = Math.max(0, Math.round(num(s.profile.totalExp, 0)));
  s.profile.tokens = Math.max(0, Math.round(num(s.profile.tokens, 0)));
  s.profile.streak = Math.max(0, Math.round(num(s.profile.streak, 0)));
  s.profile.bestStreak = Math.max(0, Math.round(num(s.profile.bestStreak, 0)));
  s.profile.smashes = Math.max(0, Math.round(num(s.profile.smashes, 0)));
  s.profile.level = Math.max(s.profile.level, 1);
  s.record.wins = Math.max(0, Math.round(num(s.record.wins, 0)));
  s.record.losses = Math.max(0, Math.round(num(s.record.losses, 0)));
  s.record.matches = Math.max(0, Math.round(num(s.record.matches, 0)));
  s.record.bestRally = Math.max(0, Math.round(num(s.record.bestRally, 0)));
  /* v1.28.19 — 시속 개인 최고 기록 (전광판 NEW RECORD · 인생 스매시 공유 카드) */
  s.record.bestSpeedKmh = Math.max(0, Math.round(num(s.record.bestSpeedKmh, 0)));
  s.record.bestSmashKmh = Math.max(0, Math.round(num(s.record.bestSmashKmh, 0)));
  /* v1.28.19 — 실전 전술 챌린지 저장 상태 (일일 3개 · 진행률 · 클리어) */
  if (!obj(s.challenge)) s.challenge = clone(base0.challenge);
  if (typeof s.challenge.date !== 'string') s.challenge.date = '';
  if (typeof s.challenge.arena !== 'number' || !isFinite(s.challenge.arena)) s.challenge.arena = -1;
  if (!Array.isArray(s.challenge.ids)) s.challenge.ids = [];
  if (!obj(s.challenge.progress)) s.challenge.progress = {};
  if (!Array.isArray(s.challenge.cleared)) s.challenge.cleared = [];
  if (!obj(s.challenge.meta)) s.challenge.meta = clone(base0.challenge.meta);
  s.challenge.meta.cleanStreak = Math.max(0, Math.round(num(s.challenge.meta.cleanStreak, 0)));
  s.challenge.meta.cleanBest = Math.max(s.challenge.meta.cleanStreak, Math.round(num(s.challenge.meta.cleanBest, 0)));
  s.challenge.keyClaimed = !!s.challenge.keyClaimed;
  /* v1.28.70 — 출석 · 감정표현 · 승리 세리머니 마이그레이션/보정
   *  v1.29.24 — 30일 출석 캘린더: claimed 는 '받은 날 번호(1~30)' 배열. 구 마일스톤 id(att5/att10/att30)는 해당 일자로 이전 */
  if (!obj(s.attendance)) s.attendance = clone(base0.attendance);
  if (typeof s.attendance.last !== 'string') s.attendance.last = '';
  if (typeof s.attendance.month !== 'string') s.attendance.month = '';   /* v1.29.24 — 월간 캘린더 사이클(KST YYYY-MM) */
  s.attendance.days = Math.max(0, Math.round(num(s.attendance.days, 0)));
  if (typeof s.attendance.claimDate !== 'string') s.attendance.claimDate = '';
  if (!Array.isArray(s.attendance.claimed)) s.attendance.claimed = [];
  {
    const LEGACY_ATT = { att5: 5, att10: 10, att30: 30 };
    const seenA = {};
    const listA = [];
    s.attendance.claimed.forEach((v) => {
      const d = LEGACY_ATT[v] || Math.round(Number(v));
      if (!(d >= 1 && d <= ATTENDANCE_DAYS) || seenA[d]) return;
      seenA[d] = 1; listA.push(d);
    });
    listA.sort((a, b) => a - b);
    s.attendance.claimed = listA;
  }
  if (!obj(s.emotes)) s.emotes = clone(base0.emotes);
  if (!Array.isArray(s.emotes.owned)) s.emotes.owned = EMOTE_FREE_IDS.slice();
  s.emotes.owned = s.emotes.owned.filter((id, i, arr) => !!emoteById(id) && arr.indexOf(id) === i);
  EMOTE_FREE_IDS.forEach((id) => { if (s.emotes.owned.indexOf(id) < 0) s.emotes.owned.push(id); });
  if (!emoteById(s.emotes.equipped) || s.emotes.owned.indexOf(s.emotes.equipped) < 0) s.emotes.equipped = (EMOTE_FREE_IDS[0] || 'fist');
  if (!obj(s.celebs)) s.celebs = clone(base0.celebs);
  if (!Array.isArray(s.celebs.owned)) s.celebs.owned = [];
  s.celebs.owned = s.celebs.owned.filter((id, i, arr) => !!celebById(id) && arr.indexOf(id) === i);
  if (typeof s.celebs.equipped !== 'string' || (s.celebs.equipped && s.celebs.owned.indexOf(s.celebs.equipped) < 0)) s.celebs.equipped = '';
  s.settings.emoteBlock = !!s.settings.emoteBlock;
  /* v1.28.57 — 난이도 4칸 삭제: 저장본에 예전 난이도 선택값이 남아 있어도 자동 매칭을 기본으로 합니다.
   *  (검증용으로 명시 설정한 경우 — save.settings.diffAutoOff 가 참일 때만 — 그 값을 씁니다) */
  if (!s.settings.diffAutoOff) s.settings.diff = null;
  if (s.settings.diff != null && !DIFF_KEYS.includes(s.settings.diff)) s.settings.diff = null;
  /* v1.28.57 — 기존 세이브 마이그레이션: unlockedLeague 가 없던 저장본은 현재 트로피에 해당하는
   *  하위 조들을 이미 승급 완료로 처리해 막히지 않게 합니다(예: trophy 520 → C조 승급 완료). */
  const unlRaw = Math.round(num(s.unlockedLeague, 0));
  if (!hadUnlockedLeague && hadTrophySmart) {
    s.unlockedLeague = Math.max(0, Math.min(ARENAS.length - 1, arenaIndex(s.trophy || 0)));
  } else {
    s.unlockedLeague = Math.max(0, Math.min(ARENAS.length - 1, unlRaw));
  }
  if (!hadUnlockedLeague && s.trophy >= 300) s.unlockedLeague = Math.max(s.unlockedLeague, arenaIndex(s.trophy));
  /* 승급 대기(cap)로 충당한 트로피가 커트라인을 넘겨 저장된 경우를 대비한 보정:
   *  unlockedLeague 보다 apex 조가 높으면? (구 버전 저장본 호환을 위해 여기서는 그대로 둡니다) */
  /* v1.28.91 — 🔥 보스전 저장 형태 보장(구 저장본 호환) */
  if (!s.boss || typeof s.boss !== 'object') s.boss = { cleared: {}, retry: null, titles: [] };
  if (!s.boss.cleared || typeof s.boss.cleared !== 'object') s.boss.cleared = {};
  if (s.boss.retry !== null && typeof s.boss.retry !== 'number') s.boss.retry = null;
  if (!Array.isArray(s.boss.titles)) s.boss.titles = [];
  s.settings.mode = 11;   // v1.28.33 — 11점 단 1세트 고정 (예전 21점 저장본도 11로 정리)
  if (!STYLE_KEYS.includes(s.settings.style)) s.settings.style = 'attacker';
  s.settings.muted = !!s.settings.muted;
  s.settings.leftHand = !!s.settings.leftHand;
  s.settings.view3p = !!s.settings.view3p;
  /* v1.26.2 — 코트 스킨 (실내 체육관·해변·나이트 네온) */
  if (!COURT_SKINS.some((k) => k.id === s.settings.court)) s.settings.court = 'gym';
  /* v1.28.66 — 코트 영구 해금(courtsOwned) 마이그레이션.
   *  · 없던 저장본: 예전에 자유롭게 고를 수 있던 코트를 이미 쓰고 있었으면 그 코트를 보유로 인정(기존 데이터 호환),
   *    아니면 ['gym'] 기본. · 어느 경우든 실내 체육관은 항상 보유. */
  const hadCourtsOwned = !!(o0 && Array.isArray(o0.courtsOwned));
  if (!hadCourtsOwned) {
    const prev = (o0 && typeof o0.settings === 'object' && o0.settings && o0.settings.court) || 'gym';
    s.courtsOwned = (prev !== 'gym' && COURT_SKIN_IDS.indexOf(prev) >= 0) ? ['gym', prev] : ['gym'];
  }
  s.courtsOwned = s.courtsOwned.filter((id, i, arr) => COURT_SKIN_IDS.indexOf(id) >= 0 && arr.indexOf(id) === i);
  if (s.courtsOwned.indexOf('gym') < 0) s.courtsOwned.unshift('gym');
  /* v1.29.27 — 무료 기본 코트(다크 아레나)는 저장본에 없어도 보유로 정리 */
  COURT_SKINS.forEach((c) => { if (!(c.cost > 0) && s.courtsOwned.indexOf(c.id) < 0) s.courtsOwned.push(c.id); });
  if (s.courtsOwned.indexOf(s.settings.court) < 0) s.settings.court = 'gym';
  s.rivals.current = Math.max(0, Math.min(5, Math.round(num(s.rivals.current, 0))));
  s.dna.count = Math.max(0, Math.round(num(s.dna.count, 0)));
  ['smash', 'rally', 'win', 'perfect'].forEach((k) => { s.daily.c[k] = Math.max(0, Math.round(num(s.daily.c[k], 0))); });
  ['stamina', 'speed', 'power'].forEach((k) => {
    s.stats[k] = Math.max(STAT.MIN, Math.min(STAT.MAX, Math.round(num(s.stats[k], STAT.BASE))));
  });
  // 무료 파츠는 항상 보유
  SLOTS.forEach((slot) => {
    if (!Array.isArray(s.owned[slot])) s.owned[slot] = [];
    s.owned[slot] = s.owned[slot].filter((id) => typeof id === 'string');
    PARTS[slot].forEach((r) => { if (r[4] === 0 && s.owned[slot].indexOf(r[0]) < 0) s.owned[slot].push(r[0]); });
  });
  s.bodies = s.bodies.filter((b) => typeof b === 'string' && BODIES[b]);
  if (s.bodies.indexOf('power77') < 0) s.bodies.push('power77');
  return s;
})();

export function persist() {
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* 용량 초과 등 */ }
}

/** v1.28.52 — 데이터 초기화(처음부터 다시): 새 저장본으로 되돌리고 예전 키도 함께 비웁니다. */
export function resetAll() {
  const fresh = defaultSave();
  Object.keys(save).forEach((k) => delete save[k]);
  Object.assign(save, fresh);
  try { localStorage.removeItem(OLD_SAVE_KEY); } catch (e) { /* 무시 */ }
  persist();
  return save;
}

/* ---------------- v1.28.52 — 🔑 열쇠 ---------------- */
export function keysCount() { return Math.max(0, Math.round(save.keys || 0)); }
export function keyPrice() { return KEY.price; }
/** v1.28.70 — 골드(🪙) 열쇠 구매 완전 폐지: 골드 = 스탯·스킬·라켓 강화 전용.
 *  예전 호출부/구버전 호환이 위해 함수는 남기되 항상 거부하고 코인·열쇠를 건드리지 않습니다. */
export function buyKey(n) {
  return { ok: false, reason: 'disabled', n: 0, cost: 0, keys: keysCount(), coins: save.coins || 0, price: KEY.price };
}
export function addKeys(n) {
  n = Math.max(0, Math.round(n || 0));
  if (!n) return keysCount();
  save.keys = Math.min(KEY.maxStack, keysCount() + n);
  persist();
  return save.keys;
}

/* ---------------- v1.28.70 — 📅 출석 (하루 1회 접속 +1 · KST YYYY-MM-DD 중복 방지) ----------------
 * v1.29.24 — 30일 출석 캘린더: 1~30일 격자 · 하루 1회(KST) 수령 · 30일 완주 = 마스터 상자 */
/** KST(UTC+9) 기준 오늘 날짜 YYYY-MM-DD — 기기 시간대와 무관하게 한국 날짜로 셉니다 */
export function kstDateStr(ms) {
  const d = new Date((typeof ms === 'number' ? ms : Date.now()) + 9 * 3600 * 1000);
  const p = (n) => String(n).padStart(2, '0');
  return d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate());
}
/** v1.29.24 — KST 월 키(YYYY-MM): 30일 출석 캘린더는 달마다 새 사이클로 자동 리셋됩니다 */
export function kstMonthStr(ms) { return kstDateStr(ms).slice(0, 7); }
function _attNorm() {
  const a = save.attendance || (save.attendance = { last: '', days: 0, claimed: [], claimDate: '', month: '' });
  if (!Array.isArray(a.claimed)) a.claimed = [];
  if (typeof a.claimDate !== 'string') a.claimDate = '';
  if (typeof a.month !== 'string') a.month = '';
  return a;
}
/** v1.29.24 — 달(KST YYYY-MM)이 바뀌면 출석 캘린더를 새 사이클로 리셋(1일차부터 다시)
 *  v1.29.24 — 시계를 이전 달로 되돌려도(날짜 조작) 달이 다시 열리지 않도록 '앞으로 간 달'에만 리셋합니다. */
function _attMonth(ms) {
  const a = _attNorm();
  const m = kstMonthStr(ms);
  if (!a.month) { a.month = m; persist(); return a; }
  if (m > a.month) {
    a.days = 0; a.claimed = []; a.claimDate = ''; a.last = '';
    a.month = m;
    persist();
  }
  return a;
}
/** 접속 출석 체크 — 오늘(KST) 첫 접속이면 누적 출석일 +1 (하루 한 번만).
 *  v1.29.24 — 오늘 > 마지막 날짜일 때만 누적합니다(예전에는 날짜가 다르기만 하면 늘어나서
 *  기기 시계를 어제↔오늘로 오가게 하면 하루에 여러 일차 보상을 연속 수령할 수 있었습니다). */
export function attendanceTick(ms) {
  const today = kstDateStr(ms);
  const a = _attMonth(ms);
  if (a.last && today <= a.last) return { changed: false, days: a.days, today };
  a.last = today;
  a.days = Math.max(0, (a.days | 0)) + 1;
  persist();
  return { changed: true, days: a.days, today };
}
/** 다음에 받을 일차(1~30) — 30일 완주면 null */
export function attendanceNextDay() {
  const a = _attNorm();
  for (let d = 1; d <= ATTENDANCE_DAYS; d++) if (a.claimed.indexOf(d) < 0) return d;
  return null;
}
/** 30일 출석 캘린더 상태 — { days, today, cells[30], nextDay, nextReward, canClaimToday, claimable, done, ... } */
export function attendanceState(ms) {
  const today = kstDateStr(ms);
  const a = _attMonth(ms);
  const days = Math.max(0, a.days | 0);
  const claimed = a.claimed.filter((d) => d >= 1 && d <= ATTENDANCE_DAYS).slice().sort((x, y) => x - y);
  const nextDay = attendanceNextDay();
  /* v1.29.24 — 수령일보다 오늘이 같거나 이전(시계 되돌림)이면 오늘 이미 받은 것으로 간주 */
  const claimedToday = !!a.claimDate && today <= a.claimDate;
  const done = nextDay == null;
  const canClaimToday = !!nextDay && !claimedToday && days >= nextDay;
  const cells = ATTENDANCE_REWARDS.map((rw) => {
    const isClaimed = claimed.indexOf(rw.day) >= 0;
    const isNext = rw.day === nextDay;
    let state = 'locked';
    if (isClaimed) state = 'claimed';
    else if (isNext) state = canClaimToday ? 'today' : (claimedToday ? 'cooldown' : (days >= rw.day ? 'today' : 'locked'));
    return {
      day: rw.day, state, isNext, special: !!rw.special, milestone: ATTENDANCE_SPECIAL_DAYS.indexOf(rw.day) >= 0,
      chest: rw.chest || null, keys: rw.keys || 0, gold: rw.gold || 0, icon: rw.icon, short: rw.short,
      label: attendanceRewardFullText(rw), reward: rw,
    };
  });
  const nextReward = nextDay ? attendanceRewardOf(nextDay) : null;
  const next = nextDay ? {
    day: nextDay, label: nextDay + '일차', icon: nextReward.icon, text: attendanceRewardFullText(nextReward),
    reward: nextReward, remain: Math.max(0, nextDay - days), chest: nextReward.chest || null, keys: nextReward.keys || 0, gold: nextReward.gold || 0,
    state: canClaimToday ? 'claimable' : (claimedToday ? 'cooldown' : 'locked'),
  } : null;
  return {
    days, today, last: a.last || '', claimDate: a.claimDate || '', claimed, claimedCount: claimed.length, total: ATTENDANCE_DAYS,
    nextDay, nextReward, next, cells, done, claimedToday, canClaimToday, claimable: canClaimToday ? 1 : 0,
    month: a.month || '', cycle: a.month || '',   /* v1.29.24 — 월간 캘린더 사이클(KST YYYY-MM) */
  };
}
/** 30일 출석 캘린더 1일 수령 — 하루 1회(KST) · 다음 일차만 · 누적 출석일 이상일 때만
 *  · 평소: 💰150G / 일반 상자 / 레어 상자 번갈아 · 5·15·25일: 에픽 상자 + 🔑1 · 10·20일: 에픽 상자 + 300G · 30일: 마스터 상자 + 🔑2 + 500G
 *  · ⛔ 선수·레전드·프리미엄 박스는 절대 지급하지 않음
 *  · v1.29.24 — 출석 보상 상자는 슬롯·대기 시간·열쇠 없이 수령 즉시 개봉(openChestDirect):
 *    내 상자 4칸과 무관하게 슬롯을 쓰지 않고 바로 추첨·지급, 열쇠 차감 0 (사용자: "출석보상 상자는 바로까져야해" "시간기다리지 않고") */
export function claimAttendance(day, ms) {
  const today = kstDateStr(ms);
  const a = _attMonth(ms);
  const days = Math.max(0, a.days | 0);
  const nextDay = attendanceNextDay();
  if (nextDay == null) return { ok: false, reason: 'done', day: ATTENDANCE_DAYS, days, claimedCount: a.claimed.length };
  if (day == null || day === 'day' || day === 'today') day = nextDay;
  day = Math.round(Number(day));
  if (!(day >= 1 && day <= ATTENDANCE_DAYS)) return { ok: false, reason: 'day', day, days };
  if (a.claimed.indexOf(day) >= 0) return { ok: false, reason: 'claimed', day, days, keys: keysCount() };
  /* v1.29.24 — 오늘이 마지막 수령일과 같거나 이전이면 거부(시계를 되돌려 하루에 여러 일차를 받는 구멍 차단) */
  if (a.claimDate && today <= a.claimDate) return { ok: false, reason: 'today', day, days, claimedToday: true, nextDay, keys: keysCount() };
  if (day !== nextDay) return { ok: false, reason: 'order', day, nextDay, days };
  if (days < day) return { ok: false, reason: 'locked', day, days, remain: day - days, nextDay, keys: keysCount() };
  const rw = attendanceRewardOf(day);
  const keysBefore = keysCount();
  const coinsBefore = save.coins || 0;
  let keysAfter = keysBefore, coinsAfter = coinsBefore;
  if (rw.keys) keysAfter = addKeys(rw.keys);
  if (rw.gold) { save.coins = (save.coins || 0) + rw.gold; save.earned = (save.earned || 0) + rw.gold; coinsAfter = save.coins; }
  /* v1.29.24 — 출석 상자는 내 상자 4칸을 쓰지 않고(빈 칸이어도·꽉 차 있어도) 수령 즉시 개봉:
   *  · 먼저 수령 기록(claimed/claimDate)을 확정·persist 해 중복 수령을 원천 차단한 뒤 openChestDirect 로 추첨·지급
   *  · 대기 시간 0초 · 🔑 열쇠 차감 0 (openChestDirect 는 keys/slots 를 건드리지 않음) */
  a.claimed.push(day);
  a.claimed.sort((x, y) => x - y);
  a.claimDate = today;
  persist();
  let opened = null, inbox = false;
  if (rw.chest) {
    const rr = openChestDirect(rw.chest);
    if (rr && rr.ok) opened = rr; else inbox = !!grantChestSafe(rw.chest).inbox;
  }
  persist();
  return {
    ok: true, day, days, reward: rw, text: attendanceRewardFullText(rw), label: rw.label, icon: rw.icon,
    keysAdded: rw.keys || 0, keysBefore, keys: keysCount(), goldAdded: rw.gold || 0, goldBefore: coinsBefore, coins: coinsAfter,
    chest: rw.chest || null, chestDef: rw.chest ? CHEST_TYPES[rw.chest] : null, placed: false, slot: -1, inbox, direct: !!opened, opened,
    claimedCount: a.claimed.length, today, final: day === ATTENDANCE_DAYS,
  };
}

/* ---------------- v1.28.70 — 🎭 감정표현 · 🏆 승리 세리머니 (희소 해금 · 중복 없음) ---------------- */
export function emoteOwned(id) { return !!(save.emotes && Array.isArray(save.emotes.owned) && save.emotes.owned.indexOf(id) >= 0); }
export function ownedEmotes() { return (save.emotes && Array.isArray(save.emotes.owned)) ? save.emotes.owned.slice() : EMOTE_FREE_IDS.slice(); }
export function equippedEmote() {
  const id = save.emotes && save.emotes.equipped;
  const def = emoteById(id);
  return def && emoteOwned(id) ? def : (emoteById((EMOTE_FREE_IDS[0] || 'fist')) || EMOTES[0]);
}
export function grantEmote(id) {
  const def = emoteById(id);
  if (!def) return false;
  save.emotes = save.emotes || { owned: ['fist'], equipped: 'fist' };
  if (!Array.isArray(save.emotes.owned)) save.emotes.owned = EMOTE_FREE_IDS.slice();
  if (save.emotes.owned.indexOf(id) >= 0) return false;
  save.emotes.owned.push(id);
  persist();
  return true;
}
export function equipEmote(id) {
  const def = emoteById(id);
  if (!def) return { ok: false, reason: 'unknown' };
  if (!emoteOwned(id)) return { ok: false, reason: 'locked', id, need: def.cost || EMOTE_COST };
  save.emotes.equipped = id;
  persist();
  return { ok: true, id, name: def.name };
}
/** 🔑 열쇠로 감정표현 영구 해금(1종 15개) — 이미 보유면 { ok:true, already:true } */
export function unlockEmote(id) {
  const def = emoteById(id);
  if (!def) return { ok: false, reason: 'unknown', id };
  if (emoteOwned(id)) return { ok: true, already: true, id, keys: keysCount() };
  const need = def.cost || EMOTE_COST;
  const have = keysCount();
  if (have < need) return { ok: false, reason: 'key', id, need, have, keys: have };
  save.keys = have - need;
  grantEmote(id);
  save.emotes.equipped = id;
  persist();
  return { ok: true, already: false, id, spent: need, keys: keysCount(), name: def.name };
}

export function celebOwned(id) { return !!(save.celebs && Array.isArray(save.celebs.owned) && save.celebs.owned.indexOf(id) >= 0); }
export function ownedCelebs() { return (save.celebs && Array.isArray(save.celebs.owned)) ? save.celebs.owned.slice() : []; }
export function equippedCeleb() {
  const id = save.celebs && save.celebs.equipped;
  const def = celebById(id);
  return def && celebOwned(id) ? def : null;
}
export function grantCeleb(id) {
  const def = celebById(id);
  if (!def) return false;
  save.celebs = save.celebs || { owned: [], equipped: '' };
  if (!Array.isArray(save.celebs.owned)) save.celebs.owned = [];
  if (save.celebs.owned.indexOf(id) >= 0) return false;
  save.celebs.owned.push(id);
  persist();
  return true;
}
export function equipCeleb(id) {
  if (!id) { save.celebs.equipped = ''; persist(); return { ok: true, id: '', name: '없음' }; }
  const def = celebById(id);
  if (!def) return { ok: false, reason: 'unknown' };
  if (!celebOwned(id)) return { ok: false, reason: 'locked', id, need: def.cost || 25 };
  save.celebs.equipped = id;
  persist();
  return { ok: true, id, name: def.name };
}
/** 🔑 열쇠로 승리 세리머니 영구 해금 (25 / 25 / 30개) */
export function unlockCeleb(id) {
  const def = celebById(id);
  if (!def) return { ok: false, reason: 'unknown', id };
  if (celebOwned(id)) return { ok: true, already: true, id, keys: keysCount() };
  const need = def.cost || 25;
  const have = keysCount();
  if (have < need) return { ok: false, reason: 'key', id, need, have, keys: have };
  save.keys = have - need;
  grantCeleb(id);
  save.celebs.equipped = id;
  persist();
  return { ok: true, already: false, id, spent: need, keys: keysCount(), name: def.name };
}

/* ---------------- v1.28.66 — 🏟 코트 스킨 영구 해금 (🔑 열쇠 10개) ---------------- */
export function courtOwned(id) {
  if (id === 'gym') return true;
  /* v1.29.27 — 무료 코트(다크 아레나 · cost 0)는 잠금 없이 항상 보유 */
  const freeDef = COURT_SKINS.find((c) => c.id === id);
  if (freeDef && !(freeDef.cost > 0)) return true;
  return Array.isArray(save.courtsOwned) && save.courtsOwned.indexOf(id) >= 0;
}
export function courtCost(id) { return courtCostOf(id); }
/** 코트 해금 상태 목록 — [{ id, owned, cost, current }] (UI·검증 공용) */
export function courtsState() {
  return COURT_SKINS.map((c) => ({ id: c.id, name: c.name, owned: courtOwned(c.id), cost: c.cost || 0, current: save.settings.court === c.id }));
}
/** 🔑 열쇠로 코트 영구 해금. 이미 보유면 { ok:true, already:true }, 열쇠 부족이면 { ok:false, reason:'key', need, have } */
export function unlockCourt(id) {
  const def = COURT_SKINS.find((c) => c.id === id);
  if (!def) return { ok: false, reason: 'unknown', id };
  if (courtOwned(id)) return { ok: true, already: true, id, keys: keysCount(), owned: save.courtsOwned.slice() };
  const need = def.cost || 0;
  const have = keysCount();
  if (have < need) return { ok: false, reason: 'key', id, need, have, price: KEY.price, cost: KEY.price };
  save.keys = have - need;
  save.courtsOwned = (save.courtsOwned || ['gym']).concat([id]);
  persist();
  return { ok: true, already: false, id, spent: need, keys: save.keys, owned: save.courtsOwned.slice() };
}

/* ---------------- 코인 ---------------- */
export function addCoins(n) {
  n = Math.max(0, Math.round(n));
  if (!n) return 0;
  save.coins += n;
  save.earned += n;
  persist();
  return n;
}
export function canAfford(n) { return save.coins >= n; }
export function spend(n) {
  /* v1.29.24 — NaN·음수·0 방어(예전에는 NaN 이면 비교가 false 라 save.coins -= NaN → 재화가 NaN 으로 깨짐) */
  n = Math.round(Number(n) || 0);
  if (!(n > 0)) return false;
  if (save.coins < n) return false;
  save.coins -= n;
  persist();
  return true;
}

/* ---------------- 스탯 ---------------- */
export function statUpCost(stat) { return statCost(save.stats[stat] || STAT.BASE); }
/* v1.28.19 — 재화는 코인 하나로 통일 (스탯 토큰 제거) */
export function upgradeStat(stat) {
  const lv = save.stats[stat] || STAT.BASE;
  if (lv >= STAT.MAX) return { ok: false, reason: 'max' };
  const cost = statCost(lv);
  if (save.coins < cost) return { ok: false, reason: 'coin', cost };
  save.coins -= cost;
  save.stats[stat] = lv + 1;
  persist();
  return { ok: true, cost, level: lv + 1 };
}
export function refundStats() {
  let back = 0;
  Object.keys(save.stats).forEach((k) => {
    back += refundFor(save.stats[k] || STAT.BASE);
    save.stats[k] = STAT.BASE;
  });
  save.coins += back;
  persist();
  return back;
}
function refundFor(level) {
  let sum = 0;
  for (let l = STAT.BASE; l < level; l++) sum += statCost(l);
  return Math.round(sum * 0.8); // 재분배 수수료 20%
}

/* ---------------- 라켓 ---------------- */
/* ---------------- 라켓 진화 (v1.8) ---------------- */
export function evoInfo() {
  const lv = Math.max(0, Math.min(EVOLVE.length - 1, save.evo | 0));
  const stage = evoStage(lv);
  const next = lv < EVOLVE.length - 1 ? EVOLVE[lv + 1] : null;
  return {
    level: lv, stage, next,
    max: !next,
    cost: next ? next.cost : 0,
    afford: !!next && save.coins >= next.cost,
    frames: EVOLVE.map((e, i) => ({ ...e, reached: i <= lv, current: i === lv })),
  };
}

/** 코인으로 라켓을 한 단계 진화시킵니다. 외형 파츠(장착 스킨 포함)는 그대로 유지됩니다. */
export function evolveRacket() {
  const lv = Math.max(0, Math.min(EVOLVE.length - 1, save.evo | 0));
  if (lv >= EVOLVE.length - 1) return { ok: false, reason: 'max' };
  const next = EVOLVE[lv + 1];
  if (save.coins < next.cost) return { ok: false, reason: 'coin', cost: next.cost };
  save.coins -= next.cost;
  save.evo = lv + 1;
  persist();
  return { ok: true, level: lv + 1, stage: next, cost: next.cost };
}

export function owns(slot, id) {
  if (slot === 'body') return save.bodies.indexOf(id) >= 0;
  const r = partRow(slot, id);
  if (!r) return false;
  if (r[4] === 0) return true;
  return (save.owned[slot] || []).indexOf(id) >= 0;
}

/* v1.28.36 — 골드 사용처 단일화(사용자: "골드로는 상자랑 업그레이드만"):
 *  스킨(파츠·라켓 바디)은 골드로 살 수 없습니다. 상자 개봉에서만 획득합니다.
 *  (보유 스킨의 장착·렌더링은 equip·owns 그대로 유지) */
export function buy(slot, id) {
  if (owns(slot, id)) return { ok: false, reason: 'owned' };
  return { ok: false, reason: 'chest_only' };
}

export function equip(slot, id) {
  if (slot === 'body') {
    if (!owns('body', id)) return false;
    save.racket.body = id;
  } else {
    if (!owns(slot, id)) return false;
    save.racket[slot] = id;
  }
  persist();
  return true;
}

export function setInitial(txt) {
  save.racket.initial = String(txt || '').slice(0, 6).toUpperCase();
  persist();
}

/* v1.28.91 — 개별 파츠(equippedParts) 합성: 프레임/거트/그립/샤프트 각각의 스킨 색·소재·효과를 하나의 라켓 cfg 로 합칩니다.
 *   · frame  → 프레임 색·소재
 *   · string → 거트 색 + 스텐실(무늬)
 *   · grip   → 그립 색 + 참(장식)
 *   · body   → 샤프트(바디 모델) + 오라 이펙트
 *  baseCfg 위에 덮어쓰며, 원본 cfg 는 건드리지 않습니다. */
export function equippedPartsCfg(baseCfg) {
  const cfg = Object.assign({}, baseCfg || {});
  const ep = (save.skins && save.skins.equippedParts) || {};
  SKIN_PART_ORDER.forEach((part) => {
    const pid = ep[part];
    const pi = pid ? pieceById(pid) : null;
    if (!pi || !pi.skin || !pi.skin.cfg) return;
    const c = pi.skin.cfg;
    if (c[part] != null) cfg[part] = c[part];
    if (part === 'string' && c.stencil != null) cfg.stencil = c.stencil;
    if (part === 'grip' && c.charm != null) cfg.charm = c.charm;
    if (part === 'body' && c.effect != null) cfg.effect = c.effect;
  });
  return cfg;
}
export function racket() {
  const r = clone(save.racket);
  /* v1.28.91 — 장착 파츠 조합을 항상 반영(구형 save.racket 이 파츠와 어긋나 있어도 파츠가 이김) */
  const ep = (save.skins && save.skins.equippedParts) || {};
  if (Object.keys(ep).length) Object.assign(r, equippedPartsCfg(r));
  if (!BODIES[r.body]) r.body = 'power77';
  SLOTS.forEach((slot) => {
    const row = partRow(slot, r[slot]);
    if (!row) r[slot] = freePart(slot);
  });
  return r;
}

/* ---------------- 라켓 스킨 코드(자체 형식) 가져오기/내보내기 ---------------- */
function textToJson(txt) {
  if (!txt) return null;
  let s = String(txt).trim();
  // 1) 그냥 JSON
  try { return JSON.parse(s); } catch (e) { /* next */ }
  // 2) base64 / base64url
  try {
    const b = s.replace(/-/g, '+').replace(/_/g, '/');
    const pad = b + '='.repeat((4 - (b.length % 4)) % 4);
    const dec = decodeURIComponent(escape(atob(pad)));
    return JSON.parse(dec);
  } catch (e) { /* next */ }
  // 3) URL 인코딩된 JSON
  try { return JSON.parse(decodeURIComponent(s)); } catch (e) { /* next */ }
  // 4) "racket=..." 같은 파라미터 문자열
  try {
    const m = s.match(/(?:racket|c|skin|code)=([^&\s]+)/);
    if (m) return textToJson(m[1]);
  } catch (e) { /* next */ }
  return null;
}

/**
 * 커스텀 라켓 JSON(또는 그 문자열)을 게임 라켓으로 변환.
 * 모르는 파츠 id 는 기본 파츠로 바꾸고 missing 에 남깁니다.
 */
export function parseRacketInput(input) {
  let o = typeof input === 'string' ? textToJson(input) : input;
  if (typeof o === 'string') o = textToJson(o);
  if (!o || typeof o !== 'object') return { ok: false, error: 'JSON 을 읽을 수 없어요' };
  if (!o.frame && o.theme && o.theme.gear && o.theme.gear.custom) o = o.theme.gear.custom;
  if (o.custom && typeof o.custom === 'object' && !o.frame) o = o.custom;
  if (!o.frame && !o.body) return { ok: false, error: '라켓 정보(frame/body)가 없어요' };

  const missing = [];
  // 적힌 슬롯만 바꾸고, 빠진 슬롯은 지금 쓰는 파츠를 유지합니다 (부분 코드 붙여넣기 안전)
  const out = { body: BODIES[save.racket.body] ? save.racket.body : 'power77', initial: String(o.initial || '').slice(0, 6) };
  if (BODIES[o.body]) out.body = o.body;
  else if (o.body) missing.push('body:' + o.body);
  SLOTS.forEach((slot) => {
    const id = String(o[slot] == null ? '' : o[slot]).trim();
    if (id && partRow(slot, id)) out[slot] = id;
    else {
      if (id) missing.push(slot + ':' + id);
      out[slot] = partRow(slot, save.racket[slot]) ? save.racket[slot] : freePart(slot);
    }
  });
  return { ok: true, config: out, missing, name: o.name || '' };
}

/** 가져온 라켓을 내 라켓으로 (가져온 파츠는 이 게임에서 입을 수 있게 보유 처리) */
export function applyImported(config, meta) {
  if (BODIES[config.body] && save.bodies.indexOf(config.body) < 0) save.bodies.push(config.body);
  SLOTS.forEach((slot) => {
    const id = config[slot];
    if (!partRow(slot, id)) return;
    save.owned[slot] = save.owned[slot] || [];
    if (save.owned[slot].indexOf(id) < 0) save.owned[slot].push(id);
  });
  save.racket = {
    body: config.body, frame: config.frame, string: config.string, grip: config.grip,
    stencil: config.stencil, charm: config.charm, effect: config.effect, initial: config.initial || '',
  };
  save.imported = { at: Date.now(), name: (meta && meta.name) || '', missing: (meta && meta.missing) || [] };
  persist();
  return save.racket;
}

export function clearImported() { save.imported = null; persist(); }

export function exportCode() {
  const c = racket();
  const o = {
    body: c.body, frame: c.frame, string: c.string, grip: c.grip,
    stencil: c.stencil, charm: c.charm, effect: c.effect, initial: c.initial || '',
  };
  return JSON.stringify(o);
}
export function partLabel(slot, id) {
  if (slot === 'body') return (BODIES[id] && BODIES[id].name) || id;
  return partName(slot, id);
}
export { partPrice, partRow };

/* ============================================================
 * v1.28.19 — 스킬 조각 · 상자 4칸 · 트로피 · 라켓 스킨 등급 보너스
 * ============================================================ */

/* ---------------- 스킬 조각 ---------------- */
export function addShards(id, n) {
  n = Math.max(0, Math.round(n));
  if (!n || !save.skills.shards) return 0;
  save.skills.shards[id] = (save.skills.shards[id] || 0) + n;
  persist();
  return save.skills.shards[id];
}
export function shardsOf(id) { return Math.max(0, (save.skills && save.skills.shards && save.skills.shards[id]) || 0); }
export function spendShards(id, n) {
  if (shardsOf(id) < n) return false;
  save.skills.shards[id] -= n;
  persist();
  return true;
}

/* ---------------- 트로피 ---------------- */
/* v1.28.80 — 🔥 연승 트로피 보너스: 연승 중 승리하면 현재 구간만큼 트로피를 더 줍니다.
 *   3~4연승 +2 · 5~9연승 +4 · 10~14연승 +6 · 15연승 이상 +8
 *   (하위 조 친선 도전·도장깨기·1:1 친선·훈련은 연승 정산 대상이 아니라 보너스도 없음 · 기존 15연승 🔑+1 유지) */
export function streakTrophyBonus(streak) {
  /* v1.29.24 — 연승 트로피 보너스 축소: 2/4/6/8 → 최대 +1 (트로피 5,000 상한과 함께 초보 친화적) */
  const st = Math.max(0, Math.floor(Number(streak) || 0));
  return st >= 3 ? 1 : 0;
}
/* v1.28.57 — 승급 도전 대기 상태: 아직 정식 승급하지 않은 다음 조 커트라인에 트로피가 닿은 상태 */
export function promoReady() {
  const unl = Math.max(0, Math.min(ARENAS.length - 1, save.unlockedLeague | 0));
  const cap = leagueCap(unl);
  return cap != null && (save.trophy || 0) >= cap;
}
export function unlockedLeague() {
  return Math.max(0, Math.min(ARENAS.length - 1, save.unlockedLeague | 0));
}
export function addTrophy(delta) {
  const before = save.trophy || 0;
  let after = Math.max(0, Math.min(TROPHY_MAX, Math.round(before + (delta || 0))));   /* v1.29.24 — 트로피 상한 5,000 */
  const unl = unlockedLeague();
  const cap = leagueCap(unl);
  /* v1.28.57 — 상위 조 승급전을 통과하기 전에는 커트라인에서 트로피가 cap 됩니다 */
  if (cap != null && after > before) after = Math.max(before >= cap ? before : Math.min(before, cap), Math.min(after, cap));
  if (cap != null && before > cap) after = before;   // 비정상적으로 이미 커트라인을 넘긴 저장본은 깎지 않음
  save.trophy = after;
  persist();
  return { before, after, delta: after - before, arenaBefore: arenaIndex(before), arenaAfter: arenaIndex(after), unlockedLeague: unl, promoReady: promoReady(), capped: after !== Math.round(before + (delta || 0)) };
}
/** v1.28.57 — 승급 도전전 승리: 다음 조로 정식 승급 + 트로피 상한 해제. 보너스 골드/트로피는 호출부에서 지급 */
export function promoteLeague() {
  const unl = unlockedLeague();
  const cap = leagueCap(unl);
  if (cap == null) return { ok: false, reason: 'max', unlockedLeague: unl };
  if ((save.trophy || 0) < cap) return { ok: false, reason: 'locked', unlockedLeague: unl };
  save.unlockedLeague = unl + 1;
  persist();
  return { ok: true, from: ARENAS[unl], league: ARENAS[unl + 1], unlockedLeague: save.unlockedLeague };
}
/** v1.28.57 — 승급 도전전 패배: 트로피가 커트라인 -15 로 내려가 재도전까지 1~2판 필요 */
export function dropForPromoLoss() {
  const unl = unlockedLeague();
  const cap = leagueCap(unl);
  if (cap == null) return null;
  const before = save.trophy || 0;
  const after = Math.max(ARENAS[unl].min, Math.min(before, cap - LEAGUE_PROMO.lossDrop));
  save.trophy = after;
  persist();
  return { before, after, delta: after - before, arenaBefore: arenaIndex(before), arenaAfter: arenaIndex(after) };
}
/** v1.28.57 — 디버그/마이그레이션용: 트로피에 맞는 하위 조를 승급 완료로 맞춥니다 */
export function syncUnlockedToTrophy(n) {
  const t = (typeof n === 'number') ? n : (save.trophy || 0);
  save.unlockedLeague = Math.max(0, Math.min(ARENAS.length - 1, arenaIndex(Math.max(0, t))));
  persist();
  return save.unlockedLeague;
}
/* ---------------- v1.28.91 — 🔥 조 승급 보스전 상태 ---------------- */
export function bossCleared(slot) { return !!(save.boss && save.boss.cleared && save.boss.cleared[String(slot | 0)]); }
export function bossRetry(slot) { return !!(save.boss && save.boss.retry === (slot | 0)); }
export function markBossCleared(slot) {
  if (!save.boss) save.boss = { cleared: {}, retry: null, titles: [] };
  save.boss.cleared[String(slot | 0)] = true;
  if (save.boss.retry === (slot | 0)) save.boss.retry = null;
  persist();
  return true;
}
export function setBossRetry(slot) {
  if (!save.boss) save.boss = { cleared: {}, retry: null, titles: [] };
  save.boss.retry = slot | 0;
  persist();
  return save.boss.retry;
}
export function clearBossRetry() { if (save.boss) { save.boss.retry = null; persist(); } return true; }
export function bossTitles() { return (save.boss && Array.isArray(save.boss.titles)) ? save.boss.titles : []; }
export function addBossTitle(t) {
  if (!t || !t.id) return null;
  if (!save.boss) save.boss = { cleared: {}, retry: null, titles: [] };
  if (!Array.isArray(save.boss.titles)) save.boss.titles = [];
  if (!save.boss.titles.some((x) => x && x.id === t.id)) save.boss.titles.push({ id: t.id, name: t.name, icon: t.icon || '🏅', gold: !!t.gold, kind: t.kind || 'title' });
  persist();
  return t;
}
export function setBossState(b) {
  save.boss = Object.assign({ cleared: {}, retry: null, titles: [] }, b || {});
  persist();
  return save.boss;
}

export function setUnlockedLeague(i) {
  save.unlockedLeague = Math.max(0, Math.min(ARENAS.length - 1, i | 0));
  persist();
  return save.unlockedLeague;
}

/* ---------------- 트로피 로드(구간 마일스톤 보상) ---------------- */
export function trophyRoadClaimed() {
  if (!save.trophyRoad || !Array.isArray(save.trophyRoad.claimed)) save.trophyRoad = { claimed: [] };
  return save.trophyRoad.claimed;
}
export function rewardText(m) {
  return trophyRewardFullText(m);
}
/** 현재 트로피 기준 각 마일스톤 상태: claimed | claimable | locked (v1.29.24 — 100~5,000 · 상자/열쇠/골드/칭호 복합 보상) */
export function trophyRoadRows() {
  const t = save.trophy || 0;
  const claimed = trophyRoadClaimed();
  return TROPHY_ROAD.map((m) => ({
    id: m.id, trophy: m.trophy, gold: m.gold || 0, keys: m.keys || 0, chest: m.chest || null, title: m.title || null,
    premium: !!(m.chest && CHEST_TYPES[m.chest] && CHEST_TYPES[m.chest].premium),
    parts: trophyRewardParts(m), text: rewardText(m), shortText: trophyRewardShortText(m),
    state: claimed.indexOf(m.id) >= 0 ? 'claimed' : (t >= m.trophy ? 'claimable' : 'locked'),
  }));
}
/** 마일스톤 수령 — 달성 + 미수령일 때만 지급(상자·열쇠·골드·칭호) · 상자는 슬롯 없이 즉시 개봉(유실 0) */
export function claimTrophyRoad(id) {
  const m = TROPHY_ROAD.find((x) => x.id === id);
  if (!m) return { ok: false, reason: 'unknown' };
  if (trophyRoadClaimed().indexOf(id) >= 0) return { ok: false, reason: 'claimed' };
  if ((save.trophy || 0) < m.trophy) return { ok: false, reason: 'locked' };
  let reward = null;
  if (m.chest) {
    /* v1.28.80 — 트로피 로드 보상 상자는 슬롯에 넣지 않고 '받기!' 즉시 열어 버립니다(5단계 개봉 연출로 팡!)
     *  사용자: "그리고 트로피보상 상자는 바로 열리게" · 슬롯 4칸이 차 있어도 그대로 받아서 바로 개봉 */
    const rr = openChestDirect(m.chest);
    if (!rr.ok) return { ok: false, reason: rr.reason || 'type', chest: m.chest };
    reward = rr;
  }
  const gold = m.gold || 0;
  const keys = m.keys || 0;
  const goldBefore = save.coins || 0;
  const keysBefore = keysCount();
  if (keys) addKeys(keys);
  if (gold) { save.coins = (save.coins || 0) + gold; save.earned = (save.earned || 0) + gold; }
  let title = null;
  if (m.title) {
    if (!save.boss) save.boss = { cleared: {}, retry: null, titles: [] };
    if (!Array.isArray(save.boss.titles)) save.boss.titles = [];
    if (!save.boss.titles.some((x) => x && x.id === m.title.id)) save.boss.titles.push({ id: m.title.id, name: m.title.name, icon: m.title.icon || '🏅', gold: !!m.title.gold, kind: m.title.kind || 'title' });
    title = m.title;
  }
  save.trophyRoad.claimed.push(id);
  persist();
  return { ok: true, id, gold, goldBefore, coins: save.coins || 0, keys, keysBefore, keysAfter: keysCount(),
    chest: m.chest || null, direct: !!m.chest, reward, title, premium: !!(m.chest && CHEST_TYPES[m.chest] && CHEST_TYPES[m.chest].premium),
    text: rewardText(m), shortText: trophyRewardShortText(m) };
}

/* ---------------- 상자 ---------------- */
function randInt(a, b) { return Math.floor(a + Math.random() * (b - a + 1)); }
function pickWeighted(map) {
  const keys = Object.keys(map || {});
  let total = 0;
  keys.forEach((k) => { total += map[k]; });
  if (!keys.length || total <= 0) return 'wood';
  let roll = Math.random() * total;
  for (const k of keys) { roll -= map[k]; if (roll < 0) return k; }
  return keys[keys.length - 1];
}

/** 현재 아레나(트로피 구간) 기준으로 승리 상자 종류를 뽑습니다 */
export function rollChestForArena(idx) {
  const ar = ARENAS[Math.max(0, Math.min(ARENAS.length - 1, idx == null ? arenaIndex(save.trophy || 0) : idx | 0))] || ARENAS[0];
  return pickWeighted(ar.chests);
}

/** 빈 칸(최대 4칸)에 상자 지급 — 꽉 차 있으면 { ok:false, reason:'full' } */
export function grantChest(type) {
  if (!CHEST_TYPES[type]) return { ok: false, reason: 'type' };
  const idx = save.chests.slots.findIndex((c) => !c);
  if (idx < 0) return { ok: false, reason: 'full' };
  save.chests.slots[idx] = { type, state: 'locked', endsAt: 0 };
  persist();
  return { ok: true, slot: idx, type, def: CHEST_TYPES[type] };
}

/** v1.28.69 — 안전 상자 지급: 빈 칸이 있으면 바로 넣고, 슬롯이 꽉 찼으면 보관함(inbox)에 쌓아 두었다가
 *  빈 칸이 생기면 chestsTick 이 자동 입고합니다(기존 타이머 슬롯 1칸 제한·4칸 제한을 깨지 않음). */
export function grantChestSafe(type) {
  if (!CHEST_TYPES[type]) return { ok: false, reason: 'type' };
  const idx = save.chests.slots.findIndex((c) => !c);
  if (idx >= 0) {
    save.chests.slots[idx] = { type, state: 'locked', endsAt: 0 };
    persist();
    return { ok: true, slot: idx, type, def: CHEST_TYPES[type], inbox: false };
  }
  /* v1.29.24 — 손상된 저장본(inbox 비배열)에서도 예외 없이 보관 */
  if (!Array.isArray(save.chests.inbox)) save.chests.inbox = [];
  save.chests.inbox.push(type);
  persist();
  return { ok: true, slot: -1, type, def: CHEST_TYPES[type], inbox: true, pending: save.chests.inbox.length };
}

/** 잠금 해제 타이머 확인 — 끝난 상자는 'ready' 로 + 보관함 상자 자동 입고 */
export function chestsTick(now) {
  now = now || Date.now();
  let changed = false;
  save.chests.slots.forEach((c, i) => {
    if (c && c.state === 'unlocking' && now >= c.endsAt) {
      c.state = 'ready';
      if (save.chests.unlocking === i) save.chests.unlocking = -1;
      changed = true;
    }
  });
  /* v1.28.69 — 보관함(inbox)에 대기 중인 상자를 빈 칸으로 입고 */
  if (Array.isArray(save.chests.inbox) && save.chests.inbox.length) {
    for (let k = 0; k < save.chests.inbox.length;) {
      const t = save.chests.inbox[k];
      const idx = save.chests.slots.findIndex((c) => !c);
      if (idx < 0 || !CHEST_TYPES[t]) break;
      save.chests.slots[idx] = { type: t, state: 'locked', endsAt: 0 };
      save.chests.inbox.splice(k, 1);
      changed = true;
    }
  }
  if (changed) persist();
  return changed;
}

export function chestSlots(now) {
  now = now || Date.now();
  chestsTick(now);
  const kc = keysCount();
  return save.chests.slots.map((c, i) => {
    if (!c) return { index: i, empty: true };
    const t = CHEST_TYPES[c.type];
    const remain = c.state === 'unlocking' ? Math.max(0, Math.ceil((c.endsAt - now) / 1000)) : 0;
    /* v1.28.66 — 상자 6종: 상자마다 🔑 열쇠 소모(keyCost 1·1·2·3·5·8)가 다릅니다. 보유 열쇠가 keyCost 이상일 때만 즉시 열기 가능 */
    const canKey = c.state !== 'ready';
    const keyCost = t.keyCost || 1;
    return {
      index: i, empty: false, type: c.type, def: t, state: c.state, endsAt: c.endsAt, remain,
      pct: c.state === 'unlocking' ? Math.max(0, Math.min(1, 1 - remain / Math.max(1, t.unlockSec))) : (c.state === 'ready' ? 1 : 0),
      canKey, keyCost, keys: kc, keyPrice: KEY.price,
      keyOk: canKey && kc >= keyCost, keysShort: Math.max(0, keyCost - kc),
      /* v1.28.70 — 골드로 열쇠를 사서 여는 길 폐지: 부족하면 열쇠를 모아야 합니다 */
      keyBuyOk: false, canGold: false, goldCost: 0, goldOk: false,
    };
  });
}

/** 상자 잠금 해제 시작 — 한 번에 1개만 */
export function startChestUnlock(i) {
  chestsTick();
  const c = save.chests.slots[i];
  if (!c) return { ok: false, reason: 'empty' };
  if (c.state !== 'locked') return { ok: false, reason: c.state };
  if (save.chests.unlocking >= 0 && save.chests.unlocking !== i) return { ok: false, reason: 'busy', index: save.chests.unlocking };
  const t = CHEST_TYPES[c.type];
  c.state = 'unlocking';
  c.endsAt = Date.now() + t.unlockSec * 1000;
  save.chests.unlocking = i;
  persist();
  return { ok: true, index: i, type: c.type, unlockSec: t.unlockSec, endsAt: c.endsAt };
}

/* ============================================================
 * v1.28.60 — 6등급 상자 추첨 (사용자 확정 수치)
 *   ① 상자 등급 50 / 20 / 12 / 10 / 7 / 1 %  (합계 100%)
 *   ② 등급별 스킨 등급 확률표(CHEST_GRADE_SKIN_PCT) → 전설/히든 4등급 10% · 5등급 25% · 6등급 100% (판당 3.75%)
 *   ③ 아직 없는 스킨에서만 추첨(중복 방지) · 해당 등급 스킨이 전부 보유(소진)면 보너스 스킬 조각 + 골드로 자동 전환
 * ============================================================ */
/** 0~1 난수(rng)로 확률표를 추첨 — map: { 키/등급: 퍼센트 }. 합계가 100이 아니어도 가중치로 동작 */
function rollPctMap(map, rng) {
  const rnd = typeof rng === 'function' ? rng : Math.random;
  const keys = Object.keys(map || {});
  let total = 0;
  keys.forEach((k) => { total += map[k]; });
  if (!keys.length || total <= 0) return keys[0] || 1;
  let roll = rnd() * total;
  for (const k of keys) { if (roll < map[k]) return k; roll -= map[k]; }
  return keys[keys.length - 1];
}
/** ① 상자 드롭 등급(1~6) — 50/20/12/10/7/1% */
export function rollChestDropGrade(rng) {
  const map = {};
  CHEST_GRADE_DROP.forEach((d) => { map[d.grade] = d.pct; });
  return Number(rollPctMap(map, rng));
}
/** ② 드롭 등급 안에서 스킨 등급(1~6)을 확률표로 추첨 */
export function rollSkinGradeForChest(dropGrade, rng) {
  const row = CHEST_GRADE_SKIN_PCT[dropGrade] || CHEST_GRADE_SKIN_PCT[1];
  return Number(rollPctMap(row, rng));
}
/** ③ 6등급 확률표 요약(UI·검증 공용) */
export function chestOddsTable() {
  return CHEST_GRADE_DROP.map((d) => {
    const row = CHEST_GRADE_SKIN_PCT[d.grade] || {};
    const skin = Object.keys(row).map((g) => ({ grade: Number(g), key: (SKIN_GRADE_BY_NUM[g] || {}).key || 'n', name: (SKIN_GRADE_BY_NUM[g] || {}).name || '', pct: row[g] }));
    const legendPct = (row[5] || 0) + (row[6] || 0);
    const bonus = CHEST_GRADE_BONUS[d.grade] || CHEST_GRADE_BONUS[1];
    const totalSkins = RACKET_SKINS.filter((sk) => sk.rarity === d.key).length;
    return { grade: d.grade, key: d.key, name: d.name, pct: d.pct, skin, legendPct, bonus, totalSkins };
  });
}
/** 판당 기대 전설/히든 확률(%) — 3.75 */
export function chestLegendOdds() { return +chestLegendOddsPct().toFixed(4); }

/** v1.28.66 — 상자 스킨 추첨 (버그 2건 수정):
 *  ① def.skinChance 를 실제로 뽑습니다 — (1 - skinChance) 확률이면 스킨 없음 { kind:'none' }.
 *  ② 상자 자체 등급(def.grade 1~6)을 그대로 사용해 CHEST_GRADE_SKIN_PCT[grade] 표로 스킨 등급을 뽑습니다.
 *     (일반 상자는 grade 1 → 일반 75% · 고급 25% 뿐 → 에픽/레전드/히든 0%)
 *  해당 등급 스킨을 전부 보유(소진)하면 { kind:'exhausted', bonusShard, bonusGold } 로 자동 전환. */
export function rollChestSkin(def, arenaIdx, rng, opt) {
  const rnd = typeof rng === 'function' ? rng : Math.random;
  const d = def || CHEST_TYPES.wood;
  const chestGrade = Math.max(1, Math.min(6, d.grade || 1));
  const chance = d.skinChance == null ? 1 : d.skinChance;
  /* v1.28.91 — opt.guaranteePiece(온보딩 첫 상자): 스킨 등장 추첨을 통과시켜 파츠 1개를 확정 지급 */
  const skinRoll = (opt && opt.guaranteePiece) ? 0 : rnd();
  if (skinRoll >= chance) {
    return { kind: 'none', skin: null, dropGrade: chestGrade, dropName: d.short || d.name || '', roll: skinRoll, chance };
  }
  const skinGrade = rollSkinGradeForChest(chestGrade, rnd);
  const gDef = SKIN_GRADE_BY_NUM[skinGrade] || SKIN_GRADE_BY_NUM[1];
  /* v1.29.24 — 중복 허용: 그 등급 스킨들의 4파츠(프레임·거트·그립·샤프트) 중 하나를 균등 추첨합니다.
   *  · v1.29.24 — 이미 보유한 파츠가 다시 당첨되면 '그 등급 파편 +1개'(DUP_SHARDS=1) + 소량 골드(DUP_GOLD)로 자동 전환!
   *  · opt.guaranteePiece(온보딩 첫 상자)만 미보유 파츠 1개 100% 확정 지급. */
  const pool = piecesOfGrade(gDef.key);
  const ownedPiecesNow = (save.skins && Array.isArray(save.skins.pieces)) ? save.skins.pieces : [];
  const dupShards = DUP_SHARDS[gDef.key] || 1;
  const dupGold = DUP_GOLD[gDef.key] || 6;
  let pc = null, isDup = false;
  if (opt && opt.guaranteePiece) {
    let fresh = pool.filter((p) => ownedPiecesNow.indexOf(p.id) < 0);
    if (!fresh.length) fresh = ALL_PIECES.filter((p) => ownedPiecesNow.indexOf(p.id) < 0);
    if (fresh.length) pc = fresh[Math.floor(rnd() * fresh.length) % fresh.length];
    else { pc = pool[Math.floor(rnd() * pool.length) % pool.length]; isDup = true; }
  } else {
    pc = pool[Math.floor(rnd() * pool.length) % pool.length];
    isDup = ownedPiecesNow.indexOf(pc.id) >= 0;
  }
  const gDef2 = (pc.rarity && SKIN_GRADE_BY_KEY[pc.rarity]) || gDef;
  const sk = skinById(pc.skinId);
  const ownedOfSkin = skinPiecesOf(pc.skinId).filter((id) => ownedPiecesNow.indexOf(id) >= 0).length;
  const fullSet = !isDup && ownedOfSkin === SKIN_PART_ORDER.length - 1;     // 이 파츠까지 받으면 4/4 풀세트 완성
  const base = { slot: 'skin', id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity,
    grade: (SKIN_GRADE_BY_KEY[pc.rarity] || {}).grade || skinGrade, gradeKey: gDef2.key, gradeName: gDef2.name, dropGrade: chestGrade, dropName: d.short || d.name || '',
    color: sk.color, color2: sk.color2, tag: sk.tag, desc: sk.desc, cfg: sk.cfg, exhausted: false, roll: skinRoll, chance,
    piece: pc, pieceId: pc.id, part: pc.part, partLabel: pc.label, partIcon: pc.icon, pieceName: pc.name,
    pieceValue: pc.value, fullSet, ownedParts: ownedOfSkin, totalParts: SKIN_PART_ORDER.length };
  if (isDup) {
    return Object.assign(base, { kind: 'dup', owned: true, dup: true, dupShards, dupGold, dupShardGrade: gDef2.key, dupShardName: GRADE_SHARD_NAME[gDef2.key] || gDef2.name, dupName: sk.name + ' ' + pc.label });
  }
  return Object.assign(base, { kind: 'racket', owned: false, dup: false, dupShards: 0, dupGold: 0, dupShardGrade: '', dupShardName: '' });
}

/* ---------------- v1.28.70 — 상자 희소 코스메틱 드롭 추첨 ---------------- */
/** 감정표현 드롭 — 에픽(grade 3) 이상 상자에서 2.5%, 미보유 희소 5종 중 하나(중복 없음) */
export function rollEmoteDrop(def, rng) {
  const rnd = typeof rng === 'function' ? rng : Math.random;
  if (!def || (def.grade || 1) < 3) return null;
  const owned = ownedEmotes();
  const pool = EMOTES.filter((e) => !e.free && owned.indexOf(e.id) < 0);
  if (!pool.length) return null;
  const roll = rnd();
  if (roll >= EMOTE_DROP_CHANCE) return null;
  const pick = pool[Math.floor(rnd() * pool.length) % pool.length];
  return { id: pick.id, name: pick.name, icon: pick.icon, rarity: pick.rarity, roll, chance: EMOTE_DROP_CHANCE };
}
/** 승리 세리머니 드롭 — 레전드 상자에서만(미보유만 · floor_roar 1.5% · knee_roar 1.5% · racket_toss 0.8%) */
export function rollCelebDrop(def, rng) {
  const rnd = typeof rng === 'function' ? rng : Math.random;
  if (!def || def.id !== 'legend') return null;
  const owned = ownedCelebs();
  const pool = VICTORY_CELEBS.filter((c) => owned.indexOf(c.id) < 0);
  if (!pool.length) return null;
  const total = pool.reduce((s, c) => s + (c.dropPct || 0), 0) / 100;
  const roll = rnd();
  if (roll >= total) return null;
  let r = rnd() * total;
  for (const c of pool) {
    r -= (c.dropPct || 0) / 100;
    if (r < 0) return { id: c.id, name: c.name, icon: c.icon, rarity: c.rarity, roll, chance: total };
  }
  const c = pool[pool.length - 1];
  return { id: c.id, name: c.name, icon: c.icon, rarity: c.rarity, roll, chance: total };
}
/* ---------------- v1.28.52 — 라켓 스킨 보유 · 장착 ---------------- */
export function skinOwned(id) { return !!(save.skins && Array.isArray(save.skins.owned) && save.skins.owned.indexOf(id) >= 0); }
export function ownedSkins() { return (save.skins && save.skins.owned ? save.skins.owned.slice() : []); }

/* ---------------- v1.28.91 — 124피스 개별 파츠 보유 · 장착 ---------------- */
export function ownedPieces() { return (save.skins && Array.isArray(save.skins.pieces)) ? save.skins.pieces.slice() : []; }
export function pieceOwned(pieceId) { return ownedPieces().indexOf(pieceId) >= 0; }
export function ownedPieceCount() { return ownedPieces().length; }
export function ownedPieceCountByGrade(gradeKey) { const own = ownedPieces(); return piecesOfGrade(gradeKey).filter((p) => own.indexOf(p.id) >= 0).length; }
/** 그 스킨에서 보유한 파츠 개수(0~4) */
export function skinPartCount(skinId) { const own = ownedPieces(); return skinPiecesOf(skinId).filter((id) => own.indexOf(id) >= 0).length; }
export function skinOwnedParts(skinId) { const own = ownedPieces(); return skinPiecesOf(skinId).filter((id) => own.indexOf(id) >= 0).map((id) => id.slice(skinId.length + 1)); }
export function equippedPieceOf(part) { const m = (save.skins && save.skins.equippedParts) || {}; return m[part] || ''; }
export function isPieceEquipped(pieceId) {
  const pi = pieceById(pieceId);
  if (!pi) return false;
  /* v1.29.24 — equippedParts 에 그 부위 키가 있으면(해제 표시 '' 포함) 그것이 기준입니다.
   *  (해제 후 기본값과 같은 값을 쓰는 파츠가 '장착 중'으로 되살아나지 않게) */
  const epm = (save.skins && save.skins.equippedParts) || {};
  if (Object.prototype.hasOwnProperty.call(epm, pi.part)) return epm[pi.part] === pieceId;
  const eq = equippedPieceOf(pi.part);
  if (eq) return eq === pieceId;
  const rk = save.racket || {};
  return rk[pi.part] === pi.value;
}
/** 내부: 파츠 1개 지급(persist 없음) — 4/4 가 되면 풀세트(owned) 등록 */
function _grantPieceRaw(pieceId) {
  const pi = pieceById(pieceId);
  if (!pi) return { ok: false, reason: 'piece' };
  save.skins = save.skins || { owned: [], pieces: [], equippedParts: {} };
  if (!Array.isArray(save.skins.pieces)) save.skins.pieces = [];
  if (!Array.isArray(save.skins.owned)) save.skins.owned = [];
  if (save.skins.pieces.indexOf(pieceId) >= 0) return { ok: false, reason: 'owned', piece: pi };
  save.skins.pieces.push(pieceId);
  grantSkinParts(skinById(pi.skinId));
  const have = skinPiecesOf(pi.skinId).filter((id) => save.skins.pieces.indexOf(id) >= 0).length;
  let fullSet = false;
  if (have >= SKIN_PART_ORDER.length && save.skins.owned.indexOf(pi.skinId) < 0) {
    save.skins.owned.push(pi.skinId); fullSet = true;
    /* v1.29.24 — 새 4/4 세트 완성 → 보유효과 활성화 축하 토스트 큐(어느 경로로 완성했든 1회) */
    _collToastQ.push({ skinId: pi.skinId, name: (skinById(pi.skinId) || {}).name || pi.skinName || pi.skinId });
  }
  return { ok: true, piece: pi, owned: have, total: SKIN_PART_ORDER.length, fullSet };
}

/* ============================================================
 * v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 (Collection Bonus) 상태
 *   · '보유효과'는 4/4 파츠를 모두 보유(=save.skins.owned 풀세트)한 스킨마다 영구 적용됩니다.
 *   · 장착(equip)과 무관 — 장착을 해제해도 그대로 유지됩니다.
 * ============================================================ */
export function collectionOwnedIds() {
  const own = ownedPieces();
  return RACKET_SKINS.filter((sk) => skinPiecesOf(sk.id).every((pid) => own.indexOf(pid) >= 0)).map((sk) => sk.id);
}
export function collectionState() {
  const ids = collectionOwnedIds();
  const t = collectionTotals(ids);
  t.ownedIds = ids;
  return t;
}
/* 4/4 완성 축하 토스트 큐 (모듈 메모리 — 새로고침 시 초기화) */
let _collToastQ = [];
export function takeCollectionToast() { return _collToastQ.length ? _collToastQ.shift() : null; }
export function collectionToastQueue() { return _collToastQ.map((x) => Object.assign({}, x)); }
/** 파츠 1개 지급(공개) — 이미 보유면 { ok:false, reason:'owned' } */
export function grantSkinPiece(pieceId) {
  const r = _grantPieceRaw(pieceId);
  if (r.ok) persist();
  return r;
}
/** 파츠 1개 장착 — 해당 슬롯만 바꾸고, 4파츠가 모두 같은 스킨이면 장착 스킨으로 표시 */
/** v1.29.24 — 파츠 장착 해제: 그 슬롯을 기본 라켓 파츠로 되돌리고 장착 기록을 지웁니다 (내 파츠 탭 1탭 토글용) */
export function unequipSkinPiece(part) {
  if (SKIN_PART_ORDER.indexOf(part) < 0) return { ok: false, reason: 'part' };
  save.skins = save.skins || { owned: [], pieces: [], equippedParts: {} };
  if (!save.skins.equippedParts) save.skins.equippedParts = {};
  const ep = save.skins.equippedParts;
  save.racket = save.racket || {};
  const DEF = { frame: 'matte', string: 'lime', grip: 'black', body: 'power77' };
  save.racket[part] = DEF[part];
  if (part === 'string') save.racket.stencil = 'none';
  if (part === 'grip') save.racket.charm = 'none';
  if (part === 'body') save.racket.effect = 'none';
  ep[part] = '';            /* '' = 해제됨(기본 파츠) — isPieceEquipped 가 되살아나지 않게 키를 남깁니다 */
  save.equippedSkin = '';
  persist();
  return { ok: true, part };
}
export function equipSkinPiece(pieceId) {
  const pi = pieceById(pieceId);
  if (!pi || !pieceOwned(pieceId)) return { ok: false, reason: 'not-owned' };
  save.racket = save.racket || {};
  save.racket[pi.part] = pi.value;
  /* v1.28.91 — 파츠별 효과 필드도 함께 합성: 거트=스텐실 · 그립=참 · 샤프트=오라 이펙트 */
  const c = (pi.skin && pi.skin.cfg) || {};
  if (pi.part === 'string' && c.stencil != null) save.racket.stencil = c.stencil;
  if (pi.part === 'grip' && c.charm != null) save.racket.charm = c.charm;
  if (pi.part === 'body' && c.effect != null) save.racket.effect = c.effect;
  save.skins.equippedParts = save.skins.equippedParts || {};
  save.skins.equippedParts[pi.part] = pieceId;
  const all = SKIN_PART_ORDER.map((pt) => save.skins.equippedParts[pt]);
  const same = all.every((id) => { const q = pieceById(id); return !!q && q.skinId === pi.skinId; });
  save.equippedSkin = same ? pi.skinId : '';
  persist();
  return { ok: true, piece: pi, equippedSkin: save.equippedSkin, racket: Object.assign({}, save.racket) };
}
/** 스킨 구성 파츠·바디를 보유 처리 (상자에서 스킨을 처음 얻었을 때) */
export function grantSkinParts(skin) {
  if (!skin || !skin.cfg) return;
  const cfg = skin.cfg;
  if (BODIES[cfg.body] && save.bodies.indexOf(cfg.body) < 0) save.bodies.push(cfg.body);
  SLOTS.forEach((slot) => {
    const id = cfg[slot];
    if (!id || id === 'none' || !partRow(slot, id)) return;
    save.owned[slot] = save.owned[slot] || [];
    if (save.owned[slot].indexOf(id) < 0) save.owned[slot].push(id);
  });
}
/** 스킨 지급(4/4 파츠 전부 + 보유 등록 + 구성 파츠 해금). 이미 보유 중이면 false */
export function grantSkin(id) {
  const sk = skinById(id);
  if (!sk) return false;
  save.skins = save.skins || { owned: [], pieces: [], equippedParts: {} };
  if (!Array.isArray(save.skins.owned)) save.skins.owned = [];
  if (!Array.isArray(save.skins.pieces)) save.skins.pieces = [];
  if (save.skins.owned.indexOf(id) >= 0) return false;
  save.skins.owned.push(id);
  skinPiecesOf(id).forEach((pid) => { if (save.skins.pieces.indexOf(pid) < 0) save.skins.pieces.push(pid); });
  grantSkinParts(sk);
  persist();
  return true;
}
/** 보유 스킨 장착 — 라켓을 스킨 구성으로 바꾸고 4파츠 모두 이 스킨으로 표시 */
export function equipSkin(id) {
  const sk = skinById(id);
  if (!sk || !skinOwned(id)) return false;
  const c = sk.cfg;
  save.racket = { body: c.body, frame: c.frame, string: c.string, grip: c.grip, stencil: c.stencil, charm: c.charm, effect: c.effect, initial: c.initial || '' };
  save.racket.body = c.body;
  save.equippedSkin = id;
  save.skins.equippedParts = save.skins.equippedParts || {};
  SKIN_PART_ORDER.forEach((pt) => { save.skins.equippedParts[pt] = skinPieceId(id, pt); });
  persist();
  return true;
}

/* ============================================================
 * v1.29.24 — ✨ 등급별 파편 & 파편 합성
 *   · 파편 1개 = 중복 파츠 1개 — 중복 당첨 시 그 파츠 등급의 파편 +1개 (save.gradeShards { n, a, r, e, l, h })
 *   · 등급별 합성 5단계: 일반→고급 2개 30%(+5%) · 고급→레어 3개 25%(+4%) · 레어→에픽 4개 20%(+3%)
 *     · 에픽→전설 5개 15%(+2%) · 전설→히든 6개 10%(+2%) — 보유 파츠는 절대 깨지지 않음!
 *   · 실패: 그 등급 파편만 소모 + craftPity[tier] += 1 (다음 확률 +step% · 100% 천장)
 *   · 성공: 상위 등급(t.to)의 '미보유 파츠 1개' 랜덤 지급(즉시 가방 자동 저장) + 천장 0 리셋
 *   · 상위 등급 파츠를 전부 보유한 단계는 차감 없이 막힘({ ok:false, reason:'full' }) — "모든 [등급] 파츠 완성!"
 * ============================================================ */
export function gradeShardsSnapshot() {
  const out = {};
  GRADE_SHARD_KEYS.forEach((k) => { const v = save.gradeShards ? Number(save.gradeShards[k]) : 0; out[k] = Math.max(0, Math.round(isFinite(v) ? v : 0)); });
  return out;
}
export function gradeShardCount(key) {
  if (GRADE_SHARD_KEYS.indexOf(key) < 0) return 0;
  const v = save.gradeShards ? Number(save.gradeShards[key]) : 0;
  return Math.max(0, Math.round(isFinite(v) ? v : 0));
}
export function gradeShardTotal() {
  return GRADE_SHARD_KEYS.reduce((s, k) => s + gradeShardCount(k), 0);
}
/** 등급 파편 추가(저장) — key: 'n'|'a'|'r'|'e'|'l'|'h' */
export function addGradeShard(key, n) {
  const d = Math.round(Number(n) || 0);
  if (GRADE_SHARD_KEYS.indexOf(key) < 0) return 0;
  if (!save.gradeShards || typeof save.gradeShards !== 'object') save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
  save.gradeShards[key] = Math.max(0, gradeShardCount(key) + d);
  if (d) persist();
  return save.gradeShards[key];
}
/** 등급 파편 묶음 추가 — { n: 8 } · persist 1회 */
export function addGradeShards(map) {
  if (!map || typeof map !== 'object') return gradeShardsSnapshot();
  if (!save.gradeShards || typeof save.gradeShards !== 'object') save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
  let any = 0;
  GRADE_SHARD_KEYS.forEach((k) => {
    const d = Math.round(Number(map[k]) || 0);
    if (!d) return;
    save.gradeShards[k] = Math.max(0, gradeShardCount(k) + d);
    any += d;
  });
  if (any) persist();
  return gradeShardsSnapshot();
}
export function craftPityOf(key) {
  const t = shardEvolveTier(key);
  if (!t) return 0;
  const v = save.craftPity ? Number(save.craftPity[t.key]) : 0;
  return Math.max(0, Math.round(isFinite(v) ? v : 0));
}
/** 등급별 파편 합성 5단계 현황 — UI·검증 공용 (보유 N / 필요 M · 현재 성공률 · 실패 시 +X%) */
export function evolveInfo() {
  const gs = gradeShardsSnapshot();
  return SHARD_EVOLVE.map((t) => {
    const fg = SKIN_GRADE_BY_KEY[t.from] || {};
    const tg = SKIN_GRADE_BY_KEY[t.to] || {};
    const pity = craftPityOf(t.key);
    const chance = shardEvolveChance(t, pity);
    const pool = piecesOfGrade(t.to);
    const owned = pool.filter((p) => pieceOwned(p.id)).length;
    const left = pool.length - owned;
    const have = gs[t.from] || 0;
    const allOwned = left <= 0;
    return { key: t.key, from: t.from, to: t.to, fromName: fg.name || GRADE_SHARD_NAME[t.from] || t.from, toName: tg.name || GRADE_SHARD_NAME[t.to] || t.to,
      fromColor: fg.color || '#9aa6b0', toColor: tg.color || '#9aa6b0',
      cost: t.cost, need: t.cost, base: t.base, step: t.step, pity, chance, guaranteed: chance >= 100,
      nextToMax: chance >= 100 ? 0 : Math.max(1, Math.ceil((100 - chance) / t.step)),
      have, shards: have, gradeShards: gs, allOwned, can: have >= t.cost && !allOwned,
      owned, left, total: pool.length };
  });
}
/** ✨ 등급별 파편 합성 1회 시도 — 그 등급 파편만 소모, 보유 파츠는 절대 깨지지 않음
 *  · 상위 등급 미보유 파츠가 없으면 { ok:false, reason:'full' } — 차감 0
 *  · 성공: 상위 등급(t.to)의 미보유 파츠 1개 랜덤 지급(가방 자동 저장) + craftPity[t.key] = 0 리셋
 *  · 실패: craftPity[t.key] += 1 (다음 확률 +step%)
 *  · rng: 0~1 난수 함수(검증용) — 없으면 Math.random (1번째 호출 = 성공 판정 · 2번째 = 파츠 추첨) */
export function evolveByShards(key, rng) {
  const t = shardEvolveTier(key);
  if (!t) return { ok: false, reason: 'tier' };
  const rnd = typeof rng === 'function' ? rng : Math.random;
  const pool = piecesOfGrade(t.to);
  const fresh = pool.filter((p) => !pieceOwned(p.id));
  if (!fresh.length) return { ok: false, reason: 'full', key: t.key, from: t.from, to: t.to, grade: t.from, allOwned: true, gradeShards: gradeShardsSnapshot() };
  const have = gradeShardCount(t.from);
  if (have < t.cost) return { ok: false, reason: 'shard', need: t.cost - have, cost: t.cost, shards: have, grade: t.from, key: t.key };
  const pityBefore = craftPityOf(t.key);
  const chance = shardEvolveChance(t, pityBefore);
  save.gradeShards = save.gradeShards || { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
  save.gradeShards[t.from] = have - t.cost;
  if (!save.craftPity || typeof save.craftPity !== 'object') save.craftPity = {};
  const roll = Math.max(0, Math.min(0.999999, Number(rnd()) || 0)) * 100;
  const success = chance >= 100 ? true : roll < chance;
  const fg2 = SKIN_GRADE_BY_KEY[t.from] || {};
  const tg2 = SKIN_GRADE_BY_KEY[t.to] || {};
  if (!success) {
    save.craftPity[t.key] = Math.min(999, pityBefore + 1);
    persist();
    return { ok: true, success: false, key: t.key, from: t.from, to: t.to, grade: t.from,
      fromName: fg2.name || t.from, toName: tg2.name || t.to, fromColor: fg2.color || '#9aa6b0', toColor: tg2.color || '#9aa6b0',
      chance, roll: +roll.toFixed(2), cost: t.cost, shards: gradeShardCount(t.from), gradeShards: gradeShardsSnapshot(),
      pity: save.craftPity[t.key], step: t.step, nextChance: shardEvolveChance(t, save.craftPity[t.key]), piece: null, full: false };
  }
  save.craftPity[t.key] = 0;
  const pc = fresh[Math.floor(rnd() * fresh.length) % fresh.length];
  const gr = _grantPieceRaw(pc.id);
  persist();
  return { ok: true, success: true, key: t.key, from: t.from, to: t.to, grade: t.from,
    fromName: fg2.name || t.from, toName: tg2.name || t.to, fromColor: fg2.color || '#9aa6b0', toColor: tg2.color || '#9aa6b0',
    chance, roll: +roll.toFixed(2), cost: t.cost, shards: gradeShardCount(t.from), gradeShards: gradeShardsSnapshot(),
    pity: 0, step: t.step, nextChance: shardEvolveChance(t, 0), full: false,
    piece: { id: pc.id, skinId: pc.skinId, name: pc.name, part: pc.part, label: pc.label, icon: pc.icon, rarity: pc.rarity,
      skinName: pc.skinName, color: pc.color, color2: pc.color2, owned: gr.owned, total: gr.total, fullSet: !!gr.fullSet } };
}

/* ============================================================
 * v1.29.24 — 훈련장 6구질 발사기 일일 보상 상한 (하루 최대 500G · 200EXP · KST 자정 리셋)
 *   · 상한을 넘으면 보상만 0으로 멈추고, 연습은 무료로 계속할 수 있습니다.
 * ============================================================ */
export function feederDailyState(ms) {
  const date = kstDateStr(ms);
  if (!save.feederDaily || typeof save.feederDaily !== 'object') save.feederDaily = { date: '', gold: 0, exp: 0 };
  const f = save.feederDaily;
  /* v1.29.24 — 날짜를 되돌려도(시계 조작) 상한이 초기화되지 않게 '앞으로 간 날짜'일 때만 리셋 */
  if (!f.date || date > f.date) { f.date = date; f.gold = 0; f.exp = 0; }
  f.gold = Math.max(0, Math.round(Number(f.gold) || 0));
  f.exp = Math.max(0, Math.round(Number(f.exp) || 0));
  return f;
}
export function feederDailyGrant(wantGold, wantExp, ms) {
  const f = feederDailyState(ms);
  const capG = FEEDER.dailyGoldCap, capE = FEEDER.dailyExpCap;
  const gold = Math.max(0, Math.min(Math.round(Number(wantGold) || 0), capG - f.gold));
  const exp = Math.max(0, Math.min(Math.round(Number(wantExp) || 0), capE - f.exp));
  f.gold += gold; f.exp += exp;
  persist();
  return { gold, exp, goldUsed: f.gold, expUsed: f.exp, goldCap: capG, expCap: capE,
    goldCapReached: f.gold >= capG, expCapReached: f.exp >= capE, capReached: f.gold >= capG && f.exp >= capE };
}

/* ============================================================
 * v1.29.24 — 비매품 프리미엄 등급 박스 3종 (사용자 원본 아트 · 4파츠 풀세트 100% 확정)
 *   · 박스 grades 확률(합계 100%)로 등급을 뽑고, 그 등급의 '미보유 풀세트' 하나를 4파츠 통째로 지급
 *   · 뽑은 등급에 미보유가 없으면 박스에 포함된 다른 등급의 미보유 풀세트를 지급(재정규화)
 *   · 박스에 포함된 등급 풀세트를 모두 보유(소진)하면 대량 스킬 조각 + 골드로 자동 전환
 * ============================================================ */
/** 프리미엄 박스 등급 확률표(UI·검증 공용) — [{key,name,grade,pct,color,skins}] */
export function premiumBoxOdds(type) {
  const def = CHEST_TYPES[type];
  if (!def || !def.premium) return null;
  const grades = def.grades || {};
  return Object.keys(grades).map((k) => {
    const gd = SKIN_GRADE_BY_KEY[k] || {};
    return { key: k, name: gd.name || k, grade: gd.grade || 1, pct: grades[k], color: gd.color || '#9aa6b0', skins: RACKET_SKINS.filter((sk) => sk.rarity === k).length };
  });
}
function _pickShardSkill(rnd) {
  const plvPool = (save.profile && save.profile.level) || 1;
  const lvPool = (save.skills && save.skills.lv) || {};
  const skPool = SKILLS.filter((s) => plvPool >= s.unlockLevel || (lvPool[s.id] | 0) >= 1).map((s) => s.id);
  const ids = skPool.length ? skPool : [SKILLS[0].id];
  return ids[Math.floor(rnd() * ids.length) % ids.length];
}
function _rollPremiumReward(type, opt) {
  opt = opt || {};
  const rnd = typeof opt.rng === 'function' ? opt.rng : Math.random;
  const def = CHEST_TYPES[type];
  if (!def || !def.premium) return { ok: false, reason: 'type' };
  const grades = def.grades || {};
  const keysG = Object.keys(grades);
  const owned = (save.skins && Array.isArray(save.skins.owned)) ? save.skins.owned : [];
  const unownedBy = {};
  keysG.forEach((k) => { unownedBy[k] = RACKET_SKINS.filter((sk) => sk.rarity === k && owned.indexOf(sk.id) < 0); });
  const avail = keysG.filter((k) => unownedBy[k].length > 0);
  const totalAvail = avail.reduce((s, k) => s + (grades[k] || 0), 0);
  const gradeRoll = rnd();
  let pickKey = null, pickSkin = null;
  if (avail.length && totalAvail > 0) {
    let roll = gradeRoll * totalAvail;
    for (const k of keysG) {
      if (!unownedBy[k] || !unownedBy[k].length) continue;
      if (roll < (grades[k] || 0)) { pickKey = k; break; }
      roll -= (grades[k] || 0);
    }
    if (!pickKey) pickKey = avail[avail.length - 1];
    const pool = unownedBy[pickKey];
    pickSkin = pool[Math.floor(rnd() * pool.length) % pool.length];
  }
  if (pickSkin) {
    grantSkin(pickSkin.id);   /* 4파츠 전부 + 풀세트(owned) 등록 + persist */
    const gr = SKIN_GRADE_BY_KEY[pickSkin.rarity] || SKIN_GRADE_BY_KEY.n;
    save.chests.opened = (save.chests.opened || 0) + 1;
    persist();
    const sk = Object.assign({}, pickSkin, {
      fullSet: true, owned: true, pieceId: null, ownedParts: SKIN_PART_ORDER.length, totalParts: SKIN_PART_ORDER.length,
      grade: gr.grade, gradeKey: gr.key, gradeName: gr.name, dup: false, dupShards: 0, exhausted: false,
    });
    return {
      ok: true, index: -1, type, def, premium: true, premiumGradeKey: pickKey, gradeRoll,
      coins: 0, baseCoin: 0, bonusCoin: 0, bonusShards: 0, exhausted: false, skinKind: 'premium',
      drop: { grade: def.grade, name: def.short }, grade: { grade: gr.grade, key: gr.key, name: gr.name },
      skinChance: 1, skinRoll: gradeRoll, chestGrade: def.grade, shards: null, skin: sk, piece: null, part: null,
      instant: false, cost: 0, keyUsed: 0, keyCost: 0, emote: null, celeb: null,
      skinBonus: skinBonusLines(sk.id), skinPassive: skinPassive(sk.id),
    };
  }
  /* 소진 — v1.29.24 밸런스: 스킬 조각은 레벨업에서만! 프리미엄 박스 소진은 골드만 지급 */
  const ex = def.exhausted || { shard: 0, gold: 500 };
  const shId = _pickShardSkill(rnd);
  const skDef = SKILLS.find((x) => x.id === shId) || { name: shId, icon: '🧩' };
  if (ex.shard > 0) save.skills.shards[shId] = (save.skills.shards[shId] || 0) + ex.shard;
  save.coins = (save.coins || 0) + ex.gold;
  save.earned = (save.earned || 0) + ex.gold;
  save.chests.opened = (save.chests.opened || 0) + 1;
  persist();
  return {
    ok: true, index: -1, type, def, premium: true, premiumExhausted: true, gradeRoll,
    coins: ex.gold, baseCoin: ex.gold, bonusCoin: 0, bonusShards: ex.shard || 0, exhausted: true, skinKind: 'premium-exhausted',
    drop: { grade: def.grade, name: def.short }, grade: null, skinChance: 1, skinRoll: gradeRoll, chestGrade: def.grade,
    shards: ex.shard > 0 ? { id: shId, n: ex.shard, name: skDef.name || shId, icon: skDef.icon || '🧩' } : null, skin: null, piece: null, part: null,
    instant: false, cost: 0, keyUsed: 0, keyCost: 0, emote: null, celeb: null, skinBonus: null, skinPassive: null,
  };
}
/** 리그(아레나 idx)별 시합 승리 프리미엄 박스 잭팟 추첨 — D 0%(잠김) · C 0.6% · B~A 0.9% · 자강~선수 1.0% */
export function rollPremiumDrop(arenaIdx, rng) {
  const rnd = typeof rng === 'function' ? rng : Math.random;
  const tbl = premiumDropTable(arenaIdx);
  const roll = rnd() * 100;
  let acc = 0;
  for (const row of tbl.rows) {
    acc += row.pct;
    if (roll < acc) return { hit: true, id: row.id, pct: row.pct, totalPct: tbl.totalPct, roll, arena: tbl.arena, name: row.name };
  }
  return { hit: false, id: null, pct: 0, totalPct: tbl.totalPct, roll, arena: tbl.arena };
}
/** 프리미엄 박스 지급(안전): 빈 상자 칸이 있으면 저장 · 4칸 꽉 찼으면 날아가지 않게 즉시 개봉 */
export function awardPremiumChest(type, opt) {
  const def = CHEST_TYPES[type];
  if (!def || !def.premium) return { ok: false, reason: 'type' };
  const idx = save.chests.slots.findIndex((c) => !c);
  if (idx >= 0) {
    save.chests.slots[idx] = { type, state: 'locked', endsAt: 0 };
    persist();
    return { ok: true, type, def, placed: true, slot: idx, opened: false, rewarded: false, reward: null };
  }
  const r = openChestDirect(type, Object.assign({ rng: Math.random }, opt || {}));
  if (!r.ok) return { ok: false, reason: r.reason || 'full', type, def };
  return { ok: true, type, def, placed: false, slot: -1, opened: true, rewarded: true, reward: r };
}

/** 상자 열기 — v1.28.52: 잠겨 있거나 해금 중인 상자는 🔑 열쇠 1개를 꽂아 즉시 엽니다(opt.instant).
 *  열쇠가 없거나 부족하면 { ok:false, reason:'key' } — 골드로는 바로 열지 않습니다(열쇠 구매 → 사용).
 *  골드 차감(열쇠 소모)·코인/조각/스킨 지급·슬롯 비움을 한 번에 반영하고 persist 1회(원자적).
 *  이미 비워진 슬롯은 { ok:false, reason:'empty' } → 연타·재개봉 중복 지급 차단. */
/* v1.28.80 — 상자 보상 추첨·지급 코어(슬롯/열쇠 처리 없음)
 *  · openChestSlot(슬롯 상자)과 openChestDirect(트로피 로드 보상 즉시 개봉)가 함께 씁니다.
 *  v1.29.24 — premium 박스(챌린저/프로/그랜드 마스터)는 전용 _rollPremiumReward 로 분기 */
/* ============================================================
 * v1.29.27 — ✨ 럭키 보너스: 상자 개봉 시 10% 확률로 '보너스 파츠 1개' 추가 드롭 (사용자 요청 "막 10퍼확률로 파츠 한개더 뜨게")
 *   · 등급은 그 상자의 기존 등급 확률표를 그대로 따릅니다(일반 상자 = rollSkinGradeForChest(def.grade) · 프리미엄 박스 = def.grades)
 *   · 미보유 파츠를 우선 뽑고, 전부 보유 중이면(이미 보유) 기존 중복 규칙대로 그 등급 파편(+DUP_SHARDS) + 소량 골드(DUP_GOLD)로 자동 전환
 *   · opt.noBonus = 추첨 안 함(온보딩 첫 상자 등) · opt.forceBonus = 확률 무시(검증용)
 * ============================================================ */
export const CHEST_BONUS_PART_CHANCE = 0.10;
function _rollBonusPart(def, rnd, opt) {
  opt = opt || {};
  if (!def || opt.noBonus) return null;
  const roll = rnd();
  if (!opt.forceBonus && roll >= CHEST_BONUS_PART_CHANCE) return null;
  let gKey = 'n';
  if (def.premium) {
    const grades = def.grades || {};
    const keysG = Object.keys(grades);
    const total = keysG.reduce((s, k) => s + (grades[k] || 0), 0) || 1;
    let rr = rnd() * total;
    gKey = keysG[keysG.length - 1] || 'a';
    for (const k of keysG) { if (rr < (grades[k] || 0)) { gKey = k; break; } rr -= (grades[k] || 0); }
  } else {
    const gr = rollSkinGradeForChest(Math.max(1, Math.min(6, def.grade || 1)), rnd);
    gKey = (SKIN_GRADE_BY_NUM[gr] || SKIN_GRADE_BY_NUM[1]).key;
  }
  const gDef = SKIN_GRADE_BY_KEY[gKey] || SKIN_GRADE_BY_KEY.n;
  const pool = piecesOfGrade(gKey);
  if (!pool || !pool.length) return null;
  const ownedNow = (save.skins && Array.isArray(save.skins.pieces)) ? save.skins.pieces : [];
  let cand = pool.filter((p) => ownedNow.indexOf(p.id) < 0);
  if (!cand.length) cand = pool;
  const pc = cand[Math.floor(rnd() * cand.length) % cand.length];
  const sk = skinById(pc.skinId) || {};
  const isDup = ownedNow.indexOf(pc.id) >= 0;
  let dupShards = 0, dupGold = 0, fullSet = false;
  if (isDup) {
    dupShards = DUP_SHARDS[gKey] || 1;
    dupGold = DUP_GOLD[gKey] || 6;
    save.gradeShards = save.gradeShards || { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
    save.gradeShards[gKey] = Math.max(0, Math.round(Number(save.gradeShards[gKey]) || 0)) + dupShards;
    save.coins = (save.coins || 0) + dupGold;
    save.earned = (save.earned || 0) + dupGold;
  } else {
    const gr2 = _grantPieceRaw(pc.id);
    fullSet = !!(gr2 && gr2.fullSet);
  }
  return { pieceId: pc.id, skinId: pc.skinId, skinName: sk.name || '', emoji: sk.emoji || '🧩', rarity: pc.rarity || gKey,
    grade: gDef.grade, gradeKey: gKey, gradeName: gDef.name, color: gDef.color || '#f2c14e',
    partLabel: pc.label, pieceName: pc.name, partIcon: pc.icon, dup: isDup, dupShards, dupGold,
    dupShardName: GRADE_SHARD_NAME[gKey] || gDef.name, fullSet, roll };
}

function _rollChestReward(type, opt) {
  opt = opt || {};
  const rnd = typeof opt.rng === 'function' ? opt.rng : Math.random;
  const rint = (a, b) => a + Math.floor(rnd() * (b - a + 1));
  const def = CHEST_TYPES[type];
  if (!def) return { ok: false, reason: 'type' };
  if (def.premium) {
    const pr = _rollPremiumReward(type, opt);
    if (pr && pr.ok) {
      const bp = _rollBonusPart(def, rnd, opt);
      pr.bonusPart = bp || null;
      if (bp) persist();
    }
    return pr;
  }
  const arenaIdx = arenaIndex(save.trophy || 0);
  const coinDef = def.coin || [6, 10];
  const coin = rint(coinDef[0], coinDef[1]);
  const shDef = def.shard || [1, 1];
  let nSh = rint(shDef[0], shDef[1]);
  /* v1.28.67 — 잠긴 스킬(레벨 제한 불꽃스매시 Lv.16 · 철벽수비 Lv.30 · 시간정지 Lv.44) 조각이 나오지 않도록
   *  해금된 스킬 풀(playerLevel >= unlockLevel || save.skills.lv[id] >= 1) 에서만 뽑습니다 */
  const plvPool = (save.profile && save.profile.level) || 1;
  const lvPool = (save.skills && save.skills.lv) || {};
  const skPool = SKILLS.filter((s) => plvPool >= s.unlockLevel || (lvPool[s.id] | 0) >= 1).map((s) => s.id);
  const skPoolIds = skPool.length ? skPool : [SKILLS[0].id];
  const shId = skPoolIds[Math.floor(rnd() * skPoolIds.length) % skPoolIds.length];
  const sk = SKILLS.find((x) => x.id === shId) || { name: shId, icon: '🧩' };
  /* v1.28.66 — 상자 스킨 추첨: skinChance 를 실제로 뽑고 · 상자 자체 등급(def.grade) 확률표만 사용 */
  const rolled = rollChestSkin(def, arenaIdx, rnd, { guaranteePiece: !!opt.guaranteePiece });
  const skinKind = rolled.kind || 'none';
  /* v1.28.70 — 🎭 감정표현(에픽 이상 상자 2.5%) · 🏆 승리 세리머니(레전드 상자 1.5/1.5/0.8%) 희소 드롭 — 미보유만 */
  const emRoll = rollEmoteDrop(def, rnd);
  const ceRoll = rollCelebDrop(def, rnd);
  const emote = emRoll ? { id: emRoll.id, name: emRoll.name, icon: emRoll.icon, rarity: emRoll.rarity, roll: emRoll.roll, chance: emRoll.chance } : null;
  const celeb = ceRoll ? { id: ceRoll.id, name: ceRoll.name, icon: ceRoll.icon, rarity: ceRoll.rarity, roll: ceRoll.roll, chance: ceRoll.chance } : null;
  let skin = null;
  let bonusCoin = 0, bonusShards = 0;
  if (skinKind === 'none') {
    /* 스킨 미등장 — 골드 +50% (v1.29.24 — 스킬 조각 +1장 보너스 제거: 조각은 레벨업에서만) */
    bonusCoin = Math.round(coin * ((CHEST_NOSKIN_BONUS.coinMul || 1.5) - 1));
    bonusShards = CHEST_NOSKIN_BONUS.shardAdd || 0;
    nSh += bonusShards;
    skin = null;
  } else if (skinKind === 'exhausted') {
    bonusShards = rolled.bonusShard || 0;
    bonusCoin = rolled.bonusGold || 0;
    nSh += bonusShards;
    skin = Object.assign({}, rolled, { dup: false, dupShards: 0 });
  } else if (skinKind === 'dup') {
    /* v1.29.24 — 중복 파츠 당첨: 그 등급 파편 +1개(파편 1개 = 중복 파츠 1개) + 소량 골드 자동 전환(파츠는 그대로 보유) */
    bonusCoin = rolled.dupGold || 0;
    bonusShards = 0;
    const dGrade = (rolled.gradeKey && GRADE_SHARD_NAME[rolled.gradeKey]) ? rolled.gradeKey : 'n';
    save.gradeShards = save.gradeShards || { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
    save.gradeShards[dGrade] = Math.max(0, Math.round(Number(save.gradeShards[dGrade]) || 0)) + (rolled.dupShards || 1);
    skin = Object.assign({}, rolled, { dup: true, dupShards: rolled.dupShards || 1, dupShardGrade: dGrade, dupGold: rolled.dupGold || 0 });
  } else {
    /* v1.28.91 — 파츠 1개 개별 지급(4/4 가 되면 풀세트 완성 → skin.fullSet = true) */
    const gr = _grantPieceRaw(rolled.pieceId);
    skin = Object.assign({}, rolled, { dup: false, dupShards: 0, fullSet: !!(gr && gr.fullSet) });
  }
  /* ---- 원자적 반영: 보상 지급 → persist 1회 (열쇠·슬롯 정리는 호출부) ---- */
  if (emote) { save.emotes = save.emotes || { owned: ['fist'], equipped: 'fist' }; save.emotes.owned.push(emote.id); }
  if (celeb) { save.celebs = save.celebs || { owned: [], equipped: '' }; save.celebs.owned.push(celeb.id); }
  save.coins = (save.coins || 0) + coin + bonusCoin;
  save.earned = (save.earned || 0) + coin + bonusCoin;
  save.skills.shards[shId] = (save.skills.shards[shId] || 0) + nSh;
  save.chests.opened = (save.chests.opened || 0) + 1;
  /* v1.29.27 — ✨ 럭키 보너스 파츠 10% 추가 드롭 */
  const bonusPart = _rollBonusPart(def, rnd, opt);
  persist();
  return {
    ok: true, index: -1, type, def, coins: coin, baseCoin: coin, bonusCoin, bonusShards, exhausted: skinKind === 'exhausted', skinKind, bonusPart,
    drop: { grade: rolled.dropGrade, name: rolled.dropName },
    grade: skin ? { grade: rolled.grade, key: rolled.gradeKey, name: rolled.gradeName } : null,
    skinChance: def.skinChance, skinRoll: rolled.roll, chestGrade: def.grade,
    shards: nSh > 0 ? { id: shId, n: nSh, name: sk.name || shId, icon: sk.icon || '🧩' } : null,
    skin,
    /* v1.29.24 — 중복 전환(등급별 파편 +1) 정보 · 현재 등급별 파편 보유량 */
    dupShards: (skin && skin.dup) ? (skin.dupShards || 0) : 0,
    dupGold: (skin && skin.dup) ? (skin.dupGold || 0) : 0,
    dupShardGrade: (skin && skin.dup) ? (skin.dupShardGrade || 'n') : '',
    dupShardName: (skin && skin.dup) ? (GRADE_SHARD_NAME[skin.dupShardGrade || 'n'] || '') : '',
    gradeShards: gradeShardsSnapshot(),
    piece: (skin && skin.pieceId) ? { id: skin.pieceId, skinId: skin.id, part: skin.part, label: skin.partLabel, name: skin.pieceName, icon: skin.partIcon, rarity: skin.rarity, fullSet: !!skin.fullSet, ownedParts: skin.ownedParts, totalParts: skin.totalParts } : null,
    part: null, instant: false, cost: 0, keyUsed: 0, keyCost: 0,
    /* v1.28.70 — 희소 감정표현 · 승리 세리머니 드롭 */
    emote, celeb,
    /* v1.28.69 — 스킨 획득 카드용 능력치 보너스 · 속성 패시브 두 줄 */
    skinBonus: skin && skin.id ? skinBonusLines(skin.id) : null,
    skinPassive: skin && skin.id ? skinPassive(skin.id) : null,
  };
}

export function openChestSlot(i, opt) {
  opt = opt || {};
  chestsTick();
  const c = save.chests.slots[i];
  if (!c) return { ok: false, reason: 'empty' };
  const def = CHEST_TYPES[c.type];
  if (!def) return { ok: false, reason: 'type' };
  const keyCost = Math.max(1, def.keyCost || 1);
  let paidKey = 0;
  if (c.state !== 'ready') {
    if (!opt.instant) return { ok: false, reason: c.state };
    if (keysCount() < keyCost) return { ok: false, reason: 'key', need: keyCost, have: keysCount(), cost: KEY.price };
    paidKey = keyCost;
  }
  /* ---- 원자적 반영: 열쇠 소모 → 보상 → 슬롯 비움 → persist ---- */
  if (paidKey > 0) save.keys = Math.max(0, keysCount() - paidKey);
  save.chests.slots[i] = null;
  if (save.chests.unlocking === i) save.chests.unlocking = -1;
  const r = _rollChestReward(c.type, opt);
  if (!r.ok) { persist(); return r; }
  r.index = i; r.instant = paidKey > 0; r.cost = 0; r.keyUsed = paidKey; r.keyCost = keyCost;
  persist();
  return r;
}

/** v1.29.28 — 🎁 보스 승리 보상 상자 '무료 즉시 개봉': 슬롯에 들어 있는 상자를 열쇠 0 · 해금 대기 0초로 바로 엽니다.
 *  (보스 최초 클리어 / 재도전 승리 보상 상자를 승리 결과에서 곧바로 개봉 팝업으로 띄우기 위한 전용 경로) */
export function openChestFree(i, opt) {
  chestsTick();
  const c = save.chests.slots[i];
  if (!c) return { ok: false, reason: 'empty' };
  const def = CHEST_TYPES[c.type];
  if (!def) return { ok: false, reason: 'type' };
  save.chests.slots[i] = null;
  if (save.chests.unlocking === i) save.chests.unlocking = -1;
  const r = _rollChestReward(c.type, Object.assign({ rng: Math.random }, opt || {}));
  if (!r.ok) { persist(); return r; }
  r.index = i; r.instant = true; r.bossFree = true; r.cost = 0; r.keyUsed = 0; r.keyCost = 0;
  persist();
  return r;
}

/** v1.28.80 — 트로피 로드 보상 상자 즉시 개봉: 슬롯·열쇠 없이 바로 추첨·지급 (받기 클릭 → 5단계 개봉 연출) */
export function openChestDirect(type, opt) {
  const def = CHEST_TYPES[type];
  if (!def) return { ok: false, reason: 'type' };
  const r = _rollChestReward(type, Object.assign({ rng: Math.random }, opt || {}));
  if (!r.ok) return r;
  r.index = -1; r.instant = false; r.cost = 0; r.keyUsed = 0; r.keyCost = 0; r.direct = true;
  persist();
  return r;
}

/* ============================================================
 * v1.28.91 — 🛒 상점 (하단 독 맨 왼쪽)
 *   ① 상위 3등급 상자(4등급 마스터 · 5등급 선수 · 6등급 레전드) 열쇠 즉시 구매·개봉
 *      가격은 사용자 확정 10 / 25 / 40 🔑 — 기존 드롭 상자 타이머·확률표(keyCost·unlockSec)는 그대로!
 *      ※ 🔑 열쇠는 골드(🪙)로 절대 살 수 없습니다(골드→열쇠 판매 금지).
 *   ② 오늘의 상점 6칸 — KST 자정(00:00) 기준 날짜 시드로 매일 새 6개(골드 구매 전용)
 *      구성: 일반 등급 스킨 2종(1,200G) + 해금된 스킬의 스킬 조각 팩 4종(2장 260G · 4장 440G)
 *      ※ [광고 보고 새로고침] 버튼은 1차 심사 통과 후 AdMob 연동 때 활성화(v1.28.91 미노출).
 * ============================================================ */
export const SHOP_CHEST_IDS = ['master', 'pro', 'legend'];
export const SHOP_CHEST_KEYS = { master: 10, pro: 25, legend: 40 };
export function shopChestKeyCost(id) { return SHOP_CHEST_KEYS[id] || 0; }

/** 상점 상위 3등급 상자 — 🔑 열쇠로 즉시 구매·개봉 (열쇠 차감 → 보상 추첨·지급 → persist) */
export function shopOpenChest(type, opt) {
  const def = CHEST_TYPES[type];
  const cost = SHOP_CHEST_KEYS[type];
  if (!def || !cost) return { ok: false, reason: 'type' };
  const have = keysCount();
  if (have < cost) return { ok: false, reason: 'key', need: cost, have, type };
  save.keys = Math.max(0, have - cost);
  const r = _rollChestReward(type, Object.assign({ rng: Math.random }, opt || {}));
  if (!r.ok) { persist(); return r; }
  r.index = -1; r.instant = true; r.cost = 0; r.keyUsed = cost; r.keyCost = cost; r.shop = true;
  persist();
  return r;
}

function _shopHash(s) { let h = 2166136261 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; }
function _shopRng(seed) { let st = (seed >>> 0) || 1; return () => { st = (Math.imul(st, 1664525) + 1013904223) >>> 0; return st / 4294967296; }; }
export const DAILY_SHOP_SKIN_PRICE = 1200;
/* v1.29.24 — 오늘의 상점 새 가격표 (사용자 확정: "그럼 500골드로 하고 에픽 전설같은건 열쇠로 사게" · "확정 구매는 랜덤 상자보다 비싸게")
 *   · 일반(n) 파츠 1개 = 1,000 G (골드 전용 · v1.29.24 통일 가격표 PART_PRICE_BY_GRADE.n)
 *   · 스킬 조각 ×2 = 350 G · ×4 = 600 G (골드 전용)
 *   · 상위 파츠 1칸(매일 날짜 시드로 에픽 또는 전설 1칸) = 🔑 열쇠 전용(골드 구매 불가)
 *       에픽(e) 🔑 15 (마스터 상자 🔑10 의 1.5배) · 전설(l) 🔑 35 (선수 상자 🔑25 의 1.4배) — 확정 구매는 랜덤 상자보다 비쌉니다
 *   · 히든(h) 파츠는 레전드 상자(🔑 40) 전용 — 오늘의 상점에 나오지 않음(희소성 보호) */
/* v1.29.24 — 골드 구매 가격을 등급별 통일 가격표에 맞춥니다: 일반(n) 파츠 1개 = 1,000 G (500G → 1,000G) */
export const DAILY_SHOP_PART_PRICE = PART_PRICE_BY_GRADE.n;
export const DAILY_SHOP_PART_COUNT = 2;
export const DAILY_SHOP_SHARD_PACKS = [{ n: 2, price: 3500 }, { n: 4, price: 6000 }];   /* v1.29.24 — 조각팩 350/600→3,500/6,000G */
export const DAILY_SHOP_KEY_PRICE = { e: 15, l: 35 };
export const DAILY_SHOP_KEY_GRADES = ['e', 'l'];
/* v1.29.24 — 오늘의 상점 저장본 가격표 버전 (옛 500G 저장본 자동 갱신) */
export const DAILY_SHOP_VER = 2;

/** 오늘(KST)의 상점 6칸 — 날짜 문자열 시드로 결정적이라 같은 날에는 항상 같은 6개, 자정에 갱신
 *  v1.29.24 구성: [상위 파츠 1칸(에픽 🔑15 또는 전설 🔑35)] + [일반 파츠 1칸(1,000G)] + [스킬 조각 4칸(2종 × ×2 3,500G · ×4 6,000G)]
 *  → 해금 스킬이 1종뿐인 초반에는 모자란 칸을 일반 파츠(1,000G)로 채워 항상 6칸 유지 */
export function dailyShopOffers(ms) {
  const date = kstDateStr(ms);
  const rnd = _shopRng(_shopHash('court-smash-daily-shop:' + date));
  const pick = (arr, n) => {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = a[i]; a[i] = a[j]; a[j] = t; }
    return a.slice(0, n);
  };
  const plv = (save.profile && save.profile.level) || 1;
  const lvMap = (save.skills && save.skills.lv) || {};
  let skPool = SKILLS.filter((sk) => plv >= sk.unlockLevel || (lvMap[sk.id] | 0) >= 1).map((sk) => sk.id);
  if (!skPool.length) skPool = [SKILLS[0].id];
  const ownP = ownedPieces();
  /* 일반(n) 파츠 — 미보유 파츠 우선(결정적 날짜 시드) */
  const nPieces = piecesOfGrade('n').map((p) => p.id);
  const freshP = nPieces.filter((id) => ownP.indexOf(id) < 0);
  const partOrder = pick(freshP, freshP.length).concat(pick(nPieces, nPieces.length));
  const usedP = {};
  const nextPart = () => {
    for (let i = 0; i < partOrder.length; i++) { const id = partOrder[i]; if (!usedP[id]) { usedP[id] = 1; return id; } }
    return nPieces[0];
  };
  /* v1.29.24 — 상위 파츠 1칸: 날짜 시드로 에픽(e) 또는 전설(l) 1종(히든 h 는 제외) · 미보유 파츠 우선 */
  const topGrade = DAILY_SHOP_KEY_GRADES[Math.floor(rnd() * DAILY_SHOP_KEY_GRADES.length) % DAILY_SHOP_KEY_GRADES.length];
  const topAll = piecesOfGrade(topGrade).map((p) => p.id);
  const topFresh = topAll.filter((id) => ownP.indexOf(id) < 0);
  const topPool = topFresh.length ? topFresh : topAll;
  const topPiece = topPool[Math.floor(rnd() * topPool.length) % topPool.length] || topAll[0];
  const offers = [];
  offers.push({ kind: 'part', pieceId: topPiece, price: DAILY_SHOP_KEY_PRICE[topGrade], currency: 'key', rarity: topGrade });
  /* 일반 파츠 1칸 — 1,000G (골드 전용 · v1.29.24 통일 가격표) */
  offers.push({ kind: 'part', pieceId: nextPart(), price: DAILY_SHOP_PART_PRICE, currency: 'coin', rarity: 'n' });
  const skillIds = pick(skPool, Math.min(2, skPool.length));
  skillIds.forEach((id) => DAILY_SHOP_SHARD_PACKS.forEach((pk) => offers.push({ kind: 'shards', skillId: id, n: pk.n, price: pk.price, currency: 'coin' })));
  /* 해금 스킬이 1개뿐인 초반에도 항상 6칸이 차도록 남는 칸은 일반 등급 파츠(1,000G)로 채움 */
  while (offers.length < 6) offers.push({ kind: 'part', pieceId: nextPart(), price: DAILY_SHOP_PART_PRICE, currency: 'coin', rarity: 'n' });
  offers.length = 6;
  /* 6칸 순서도 날짜 시드로 섞어 매일 다르게 */
  for (let i = offers.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = offers[i]; offers[i] = offers[j]; offers[j] = t; }
  /* v1.29.24 — 오늘(ms 없음)의 상점은 저장본에 고정: 오늘의 상점에서 뭐 하나 사도 소유 목록이 바뀌며 6칸 구성이 바뀌지 않게 */
  if (ms == null) {
    try {
      const st = save.dailyShop;
      /* v1.29.24 — 손상된 dailyShop(문자열·null·잘못된 칸) 방어: 6칸 구조·가격·통화·파츠가 온전할 때만 재사용 */
      const okOffer = (o) => {
        if (!o || typeof o !== 'object' || Array.isArray(o)) return false;
        if (o.kind === 'part') return typeof o.pieceId === 'string' && !!pieceById(o.pieceId) && typeof o.price === 'number' && isFinite(o.price) && o.price > 0 && (o.currency === 'coin' || o.currency === 'key');
        if (o.kind === 'shards') return typeof o.skillId === 'string' && SKILL_IDS.indexOf(o.skillId) >= 0 && (o.n === 2 || o.n === 4) && typeof o.price === 'number' && isFinite(o.price) && o.price > 0 && o.currency === 'coin';
        return false;
      };
      /* v1.29.24 — 저장된 상점이 옛 가격표(일반 500G)로 굳어 있지 않게 가격표 버전(v)까지 확인합니다 */
      if (st && typeof st === 'object' && st.date === date && st.v === DAILY_SHOP_VER && Array.isArray(st.offers) && st.offers.length === 6 && st.offers.every(okOffer)) {
        return { date, topGrade: st.topGrade || topGrade, offers: st.offers.map((o) => Object.assign({}, o)), stored: true };
      }
      save.dailyShop = { date, topGrade, offers: offers.map((o) => Object.assign({}, o)), v: DAILY_SHOP_VER };
      persist();
    } catch (e) { /* 저장 실패해도 계산값은 그대로 사용 */ }
  }
  return { date, topGrade, offers };
}

/** 오늘의 상점 k번째 칸 구매 — 일반·조각은 골드(🪙) 전용, 에픽/전설 파츠는 🔑 열쇠 전용(골드 구매 불가). */
export function buyDailyOffer(index, ms) {
  const day = dailyShopOffers(ms);
  const o = day.offers[index | 0];
  if (!o) return { ok: false, reason: 'index' };
  const coins = save.coins || 0;
  if (o.kind === 'part') {
    const pi = pieceById(o.pieceId);
    if (!pi) return { ok: false, reason: 'piece' };
    if (pieceOwned(o.pieceId)) return { ok: false, reason: 'owned', pieceId: o.pieceId, name: pi.name };
    /* v1.29.24 — 에픽/전설 파츠 = 🔑 열쇠 전용(골드로 못 삼) */
    if (o.currency === 'key') {
      const have = keysCount();
      if (have < o.price) return { ok: false, reason: 'key', price: o.price, keys: have, pieceId: o.pieceId, name: pi.name };
      save.keys = Math.max(0, have - o.price);
      const gr = _grantPieceRaw(o.pieceId);
      persist();
      return { ok: true, kind: 'part', currency: 'key', pieceId: o.pieceId, name: pi.name, label: pi.label, skinName: pi.skinName, rarity: pi.rarity,
        fullSet: !!(gr && gr.fullSet), owned: gr && gr.owned, total: SKIN_PART_ORDER.length, price: o.price, keysBefore: have, keys: save.keys, date: day.date };
    }
    if (coins < o.price) return { ok: false, reason: 'coin', price: o.price, coins };
    save.coins = coins - o.price;
    const gr = _grantPieceRaw(o.pieceId);
    persist();
    return { ok: true, kind: 'part', currency: 'coin', pieceId: o.pieceId, name: pi.name, label: pi.label, skinName: pi.skinName, rarity: pi.rarity,
      fullSet: !!(gr && gr.fullSet), owned: gr && gr.owned, total: SKIN_PART_ORDER.length, price: o.price, coins: save.coins, date: day.date };
  }
  if (o.kind === 'skin') {
    if (skinOwned(o.skinId)) return { ok: false, reason: 'owned', skinId: o.skinId };
    if (coins < o.price) return { ok: false, reason: 'coin', price: o.price, coins };
    save.coins = coins - o.price;
    grantSkin(o.skinId);
    persist();
    const sk = skinById(o.skinId) || {};
    return { ok: true, kind: 'skin', skinId: o.skinId, name: sk.name || o.skinId, emoji: sk.emoji || '🏸', price: o.price, coins: save.coins, date: day.date };
  }
  if (o.kind === 'shards') {
    if (coins < o.price) return { ok: false, reason: 'coin', price: o.price, coins };
    save.coins = coins - o.price;
    const sk = SKILLS.find((x) => x.id === o.skillId) || { name: o.skillId, icon: '🧩' };
    addShards(o.skillId, o.n);
    persist();
    return { ok: true, kind: 'shards', skillId: o.skillId, n: o.n, name: sk.name, icon: sk.icon || '🧩', price: o.price, coins: save.coins, date: day.date };
  }
  return { ok: false, reason: 'kind' };
}

/** 🛒 상점 탭 알림 배지 — 지금 열 수 있는 상자 개수(해금 완료 + 열쇠로 바로 열 수 있는 상자) */
export function shopBadgeCount(now) {
  try {
    return chestSlots(now).filter((sl) => !sl.empty && (sl.state === 'ready' || sl.keyOk)).length;
  } catch (e) { return 0; }
}

/* ---------------- 라켓 스킨 등급 보너스 ---------------- */
export function racketBonus() {
  const r = save.racket || {};
  const totals = { speed: 0, smash: 0, stamina: 0 };
  const per = [];
  SLOTS.forEach((slot) => {
    const row = partRow(slot, r[slot]);
    if (!row) return;
    const list = partBonusList(slot, row[5]);
    list.forEach((b) => { totals[b.stat] += b.pct; });
    if (list.length) per.push({ slot, id: row[0], name: row[1], rarity: row[5], list });
  });
  const out = {};
  let any = false;
  ['speed', 'smash', 'stamina'].forEach((k) => {
    const v = Math.min(RACKET_BONUS_CAP, +totals[k].toFixed(4));
    out[k] = v;
    if (v > 0) any = true;
  });
  return { speed: out.speed, smash: out.smash, stamina: out.stamina, any, per };
}

/** 장착 파츠 중 가장 높은 등급 (콤보 이펙트 색 연동) */
export function racketGrade() {
  let best = 0;
  SLOTS.forEach((slot) => {
    const row = partRow(slot, (save.racket || {})[slot]);
    if (row) best = Math.max(best, PART_RARITY_ORDER.indexOf(row[5]));
  });
  return PART_RARITY_ORDER[Math.max(0, best)] || 'c';
}
