/* ============================================================
 * ui.js — 메뉴 · HUD · 상점 · 결과 · 급수(레이팅)
 * ============================================================ */
import {
  BODIES, PARTS, SLOTS, SLOT_LABEL, STAT, STAT_INFO, RARITY, DIFF,
  DIFF_REWARD, DIFF_ORDER, TRAINING, NORMAL_PER_HIT, TRAINING_MULT, roadmapSteps, trainingOf,
  partRow, partColor, partColor2, statCost, PRESETS, partName, TECHNIQUES, ACHIEVEMENTS, fx as statFx,
  EVOLVE, evoStage, RANKS, TACTICS, TACTIC_MAX, tacticCost, rankUnlocks, COURT_SKINS,
  SKILLS, SKILL_MAX, GROWTH_STAGES, growthStage, LEVEL,
  ARENAS, arenaInfo, CHEST_TYPES, CHEST_ORDER, partBonusText, partBonusList, RARITY_PCT,
  TRAINING_SHOTS, feederShot, FEEDER, feederSpeedMult, feederHitGold, COMBO_COLORS, skillShardNeed, skillCoinCost, TROPHY_MAX,
  corePartRows, coreBodies, isCorePart, isCoreBody, BODY_RARITY, aimAccuracy,
  RACKET_SKINS, skinById, KEY, LEAGUE_CHALLENGE_GOLD, LEAGUE_PROMO, leagueCap, LEAGUE_AI_KEY, autoDiff,
  SKIN_GRADES, SKIN_GRADE_BY_KEY, skinGradeOf, skinGradeNum, CHEST_GRADE_DROP, CHEST_GRADE_SKIN_PCT,
  CHEST_NOSKIN_BONUS, chestTypeOdds, arenaChestOdds, FX_STYLE,
  ADMIN_AUTH, SKIN_EVOLUTION_LINES, SKIN_GRADE_VISUAL, skinEvoOf, skinVisualRank,
  skinBonusLines, skinStatText, skinPassiveText, skinPassive, skinStatBonus,
  EMOTES, VICTORY_CELEBS, emoteById, celebById, EMOTE_COST, ATTENDANCE_DAYS, ATTENDANCE_SPECIAL_DAYS, ATTENDANCE_REWARDS, attendanceRewardOf, attendanceRewardFullText,
  STREAK_KEY_EVERY, STREAK_KEY_REWARD, streakKeyRemain, KEY_SOURCES_TEXT, KEY_FUTURE_NOTE,
  /* v1.28.91 — 124피스(31종 × 4파츠) 개별 드롭·장착 */
  SKIN_PART_ORDER, SKIN_PART_LABEL, SKIN_PART_ICON, PIECE_TOTAL, ALL_PIECES, pieceById, piecesOfGrade, skinPiecesOf, skinPieceId,
  /* v1.28.91 — 🔥 조 승급 보스전 UI */
  BOSSES, bossOfSlot, bossRewardText, BOSS_FINAL_MIN,
  /* v1.29.24 — 🔓 리그별 해금 표 · 프리미엄 등급 박스 · 트로피 로드 5,000 */
  GRANDMASTER_LEAGUE, PREMIUM_BOX_ORDER, PREMIUM_DROP_BY_ARENA, premiumDropTable, TROPHY_ROAD, TROPHY_ROAD_MAX,
  trophyRewardParts, trophyRewardFullText, trophyRewardShortText,
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 */
  COLLECTION_BONUS, COLLECTION_ONLINE_CAP, COLLECTION_STAT_KEYS, COLLECTION_STAT_NAME, collectionBonusOf, collectionBonusText, collectionTotals, collectionTotalsText, collectionGradeRuleText, collPct,
  /* v1.29.24 — 🔓 미보유 획득 방법 1줄 · 튜토리얼 재화 안내 1줄 */
  skinHowToGet, OBTAIN_LINE,
  /* v1.29.24 — ✨ 등급별 파편 합성 */
  GRADE_SHARD_KEYS, GRADE_SHARD_NAME, shardEvolveTier,
} from './config.js?v=1.29.28';
import {
  save, persist, upgradeStat, refundStats, buy as buyPart, equip, owns,
  racket, evoInfo, evolveRacket,   /* v1.28.80 — 라켓 코드(가져오기/복사) UI 제거로 parseRacketInput·applyImported·exportCode 미사용 */
  racketBonus, racketGrade, chestSlots, startChestUnlock, openChestSlot, chestsTick,
  trophyRoadRows, claimTrophyRoad, keysCount, keyPrice, buyKey, skinOwned, ownedSkins, equipSkin,
  courtOwned, unlockCourt, courtsState, courtCost,
  promoReady, unlockedLeague, chestOddsTable, chestLegendOdds,
  attendanceState, attendanceTick, claimAttendance, emoteOwned, ownedEmotes, equippedEmote, unlockEmote, equipEmote,
  celebOwned, ownedCelebs, equippedCeleb, unlockCeleb, equipCeleb,
  /* v1.28.91 — 🛒 상점(상위 3등급 상자 열쇠 즉시 구매·개봉 10/25/40 · 오늘의 상점 6칸 · 상점 배지) */
  SHOP_CHEST_IDS, SHOP_CHEST_KEYS, shopOpenChest, dailyShopOffers, buyDailyOffer, shopBadgeCount,
  /* v1.28.91 — 파츠 보유·장착·현황 */
  ownedPieces, pieceOwned, ownedPieceCount, ownedPieceCountByGrade, skinPartCount, skinOwnedParts,
  equippedPieceOf, isPieceEquipped, grantSkinPiece, equipSkinPiece, unequipSkinPiece, equippedPartsCfg, DAILY_SHOP_PART_PRICE,
  /* v1.28.91 — 🔥 보스전 상태 */
  bossCleared, bossRetry, bossTitles,
  /* v1.29.24 — ✨ 등급별 파편·파편 합성 */
  gradeShardsSnapshot, gradeShardCount, gradeShardTotal, evolveInfo, evolveByShards,
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 상태 */
  collectionState,
} from './store.js?v=1.29.28';
import {
  expInfo, missionRows, claimMission, achRows, claimAch, codexInfo, rivalRows,
  techRows, unlockTech, equipTech, equippedTech, promoInfo, tacticRows, upgradeTactic,
  skillRows, upgradeSkill, equipSkill, skillPoints, equippedSkill, skillShards,
} from './progress.js?v=1.29.28';
import { drawRacket, renderResultCard, racketSpecText, drawDnaMap } from './card.js?v=1.29.28';
import { AI_STYLES } from './ai.js?v=1.29.28';

/* v1.28.83 — 닉네임 예약어/사칭 방지 + 이 기기 사용 이력 (비교는 대소문자·공백 무시 — ui.nickNorm)
 *  · 별도 DB 테이블(글로벌 유니크 제약) 없이 현재 구조에서 가능한 최대치:
 *    ① 예약어/사칭 금지 ② localStorage 사용 이력(내가 쓴 닉 · 1:1 에서 만난 상대 닉) ③ 1:1 매칭·대기실 실시간 상대 닉 대조 */
export const NICK_RESERVED_EXACT = ['ai', '나', '상대'];
export const NICK_RESERVED_PART = ['관리자', '운영자', 'admin', 'system', 'courtsmash', '코트스매시', 'shuttlix', '셔틀릭스'];
export const NICK_USED_KEY = 'courtsmash.nick.used.v1';

/* v1.28.79 — 상자 보상 스킨 등급 문구 1:1: 보상 객체(r.skin)의 rarity·gradeName 이 아니라
 *  스킨 도감(skinById(id).rarity)을 단일 기준으로 6등급 문구(일반/고급/레어/에픽/레전드/히든)를 뽑습니다.
 *  (v1.28.78 은 능력치 보너스는 도감 rarity 로(+6% 에픽), 카드 문구는 보상 객체 rarity 로 따로 그려
 *   둘이 어긋나면 '히든 라켓 스킨 획득!' + '에픽 +6%' 처럼 섞여 보였습니다 — 31종 전수 도감 기준) */
export function chestSkinGradeKey(sk) {
  if (!sk) return 'n';
  const cat = sk.id ? skinById(sk.id) : null;
  if (cat && SKIN_GRADE_BY_KEY[cat.rarity]) return cat.rarity;
  if (sk.rarity && SKIN_GRADE_BY_KEY[sk.rarity]) return sk.rarity;
  if (sk.gradeKey && SKIN_GRADE_BY_KEY[sk.gradeKey]) return sk.gradeKey;
  if (sk.gradeName) { for (let i = 0; i < SKIN_GRADES.length; i++) if (SKIN_GRADES[i].name === sk.gradeName) return SKIN_GRADES[i].key; }
  return 'n';
}

/* ============================================================
 * v1.29.24 — 파츠 아이콘 = 실제 BM.racket3d(Three.js) 모델을 카메라로 바짝 당겨 렌더한 3D 클로즈업 WebP 그대로!
 *   assets/parts/{skinId}_{part}.webp (160×160 · 투명 배경 · 오프라인 렌더)
 *     · frame  = 헤드 상단 테두리 사선 클로즈업 (프레임 색·재질·광택)
 *     · string = 스트링 베드 매크로 (거트 색·교차·스텐실)
 *     · grip   = 오버그립 나선·엔드캡 (그립 색·감김 결)
 *     · body   = T조인트·콘·샤프트 연결부 (샤프트 메탈릭 반사)
 *   · 평면 SVG 도형(막대사탕 샤프트·애벌레 그립·격자 원 거트) 폐기
 *   · 런타임 WebGL 렌더러 추가 0 — 정적 <img> 만 사용 (A25 렉·WebGL 컨텍스트 0)
 * ============================================================ */
export const PART_ICON_VER = '1.29.28';
export function partIconSrc(skinId, part) {
  if (!skinId || !part) return '';
  return './assets/parts/' + skinId + '_' + part + '.webp?v=' + PART_ICON_VER;
}
export function partIconImg(part, sk) {
  const sid = (typeof sk === 'string') ? sk : (sk && sk.id);
  if (!sid || !part) return '';
  return '<img class="psi psi-' + part + '" data-psi="' + part + '" src="' + partIconSrc(sid, part) + '" alt="" width="160" height="160" loading="lazy" decoding="async" draggable="false">';
}

/* v1.28.78 — 로비 좌/우 컴팩트 유리 칩용 화이트 라인 아이콘(외부 이미지 0 · 인라인 SVG) */
export const LC_SVG = {
  tactic: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.6"/><circle cx="12" cy="12" r="1.3" fill="currentColor" stroke="none"/><path d="M12 1.6v2.8M12 19.6v2.8M1.6 12h2.8M19.6 12h2.8"/></svg>',
  attend: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 3v4M16 3v4M3 10h18"/><path d="M8 14h2M14 14h2M8 17.2h2"/></svg>',
  tutorial: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 9l10-5 10 5-10 5-10-5z"/><path d="M6 11.3V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-4.7"/><path d="M22 9v5"/></svg>',
  streak: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.8c1.4 3 4.6 4.6 4.6 9.2a4.6 4.6 0 0 1-9.2 0c0-2 1-3.1 2-4 .2 1.4.9 2 1.9 2.5C11.4 8 11 5.4 12 2.8z"/><path d="M12 21.2c1.9 0 3.2-1.2 3.2-2.9"/></svg>',
};

export const GRADES = [
  { min: 0, name: 'D조', color: '#9aa6b0', sub: '입문' },
  { min: 1150, name: 'C조', color: '#7fd8ff', sub: '동호인' },
  { min: 1300, name: 'B조', color: '#8fe36a', sub: '클럽' },
  { min: 1450, name: 'A조', color: '#ffc24b', sub: '시군 대표' },
  { min: 1600, name: '자강조', color: '#ff9ec4', sub: '광역 대표' },
  { min: 1750, name: '체전급', color: '#f2c14e', sub: '전국' },
];
export function gradeOf(rating) {
  let g = GRADES[0];
  for (const x of GRADES) if (rating >= x.min) g = x;
  return g;
}
export function recommendDiff(rating) {
  if (rating < 1180) return 'rookie';
  if (rating < 1400) return 'mid';
  if (rating < 1560) return 'pro';
  return 'elite';
}
export function nextGrade(rating) {
  for (const x of GRADES) if (rating < x.min) return x;
  return null;
}

/* v1.28.19 — 트로피 구간 아레나(등급) — D조 → C조 → B~A조 → 자강조 → 선수 */
export function arenaOfTrophy(trophy) { return arenaInfo(trophy || 0); }
export function fmtTime(sec) {
  sec = Math.max(0, Math.round(sec || 0));
  const m = Math.floor(sec / 60), s2 = sec % 60;
  return m + ':' + String(s2).padStart(2, '0');
}

const $ = (s, r) => (r || document).querySelector(s);
const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));

function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html != null) e.innerHTML = html;
  return e;
}

let toastTimer = null;
export function toast(msg) {
  let t = $('#toast');
  if (!t) {
    t = el('div', 'toast', '');
    t.id = 'toast';
    document.body.appendChild(t);
  }
  // 시합 중에는 조이스틱 '이동' 라벨과 겹치지 않게 위로 올립니다(style.css 의 #toast.in-game)
  const hud = $('#hud');
  const inGame = !!hud && !hud.classList.contains('hidden');
  t.classList.toggle('in-game', inGame);
  /* v1.29.24 — 시합 중 토스트(상단 146px)와 힌트(150px)는 같은 자리라 겹치지 않게 서로 배타적으로 표시(토스트가 뜨면 힌트를 내림) */
  if (inGame) { const h0 = $('#hint'); if (h0 && h0.classList.contains('show')) h0.classList.remove('show'); }
  // v1.28.43 — 긴 안내(오프라인 1:1 안내 등)는 말줄임 대신 두 줄로 줄바꿈
  t.classList.toggle('wrap', String(msg).length > 24);
  t.textContent = msg;
  requestAnimationFrame(() => t.classList.add('show'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 1900);
}

/* v1.28.76 — 시우·하린 2톱 기본 승격: 캐릭터는 'siwoo'|'harin' 2종. save.avatar 가 단일 진실원 */
function curAvatarId() {
  const a = save.avatar;
  if (a === 'harin' || a === 'f') return 'harin';
  if (a === 'siwoo' || a === 'm') return 'siwoo';
  return save.playerGender === 'female' ? 'harin' : 'siwoo';
}
const AVATAR_NAME = { siwoo: '시우', harin: '하린' };
const AVATAR_ICON = { siwoo: '🧑', harin: '👩' };

export class UI {
  constructor(game) {
    this.game = game;
    this.shopTab = 'frame';
    this.menuTab = 'play';
    this.bagMainTab = 'racket';    /* v1.28.69 — 가방 장비함 4탭: 라켓 / 스킬 / 코트·의상 / 내 거트 */
    this.bagFilter = 'all';        /* v1.28.60 — 가방 스킨 6등급 필터(전체/일반/고급/레어/에픽/레전드/히든) */
    this.bagTab = 'owned';         /* v1.28.66 — 가방 기본 '보유 중' / '도감 전체' 전환 탭 */
    this.bagAuxOpen = false;       /* v1.28.67 — 도감 '속성 진화 5선 · 등급 안내' 접힘/펼침(기본 접힘) */
    this.bagPartFilter = 'all';    /* v1.29.24 — 내 파츠 탭 부위 필터(전체/프레임/거트/그립/샤프트) */
    this._bagFocusSkins = false;   /* v1.28.67 — 도감 탭을 열면 스킨 그리드부터 보이도록 1회 스크롤 */
    this._co = null;               /* v1.28.66 — 상자 개봉 3단계 연출 상태 */
    this._coChaining = false;      /* v1.29.24 — 연속 개봉 체인 중(닫힘 콜백 1회만) */
    this._chestMoreAt = 0;         /* v1.29.24 — 연속 개봉 더블탭 쿨다운(ms) */
    this._coLowFx = false;         /* v1.29.24 — prefers-reduced-motion / 배터리 절약 모드 */
    this._battSaver = false;
    this._shopBuyAt = {};          /* v1.29.24 — 상점 더블탭 구매 중복 방지 */
    this._tacticClaimAt = 0;
    this._daySeen = '';            /* v1.29.24 — KST 자정 넘김 감지(열려 있는 상점·출석 모달 즉시 갱신) */
    this._midTimer = null;         /* v1.29.24 — 출석·혜택 모달이 열려 있는 동안 1초마다 자정 경과 확인 */
    this._midBusy = false;
    this._initLowFxWatch();
    this._bnOpen = false;          /* v1.28.91 — 🎁 혜택 모달 열림 */
    this._bnTab = 'attend';        /* v1.28.91 — 혜택 탭: attend(출석) | tactic(전술 미션) */
    this._mm = null;               /* v1.28.91 — 3~5초 매칭 큐 상태 */
    this._ob = null;               /* v1.28.91 — 첫 90초 온보딩 상태 */
    this.bagSelSkin = '';          /* v1.28.91 — 가방에서 선택한 스킨(파츠 상세 열기) */
    this._bindStatic();
    this._buildShop();
    this.refreshMenu();
    /* v1.29.24 — 모달을 하나도 열지 않은 로비에서도 KST 자정을 넘기면 출석·상자 배지가 자동으로 새 날에 맞춰집니다 */
    this._dayTimer = null;
    this._armDayTimer();
  }
  /* v1.29.24 — 다음 KST 자정(+0.25s)에 한 번 깨는 타이머. 자정이 지나면 로비 출석/상자/전술 배지·오늘의 상점을 다시 맞추고 다음 날로 재장전 */
  _armDayTimer() {
    try {
      if (this._dayTimer) { clearTimeout(this._dayTimer); this._dayTimer = null; }
      const DAY = 86400000;
      const kst = Date.now() + 9 * 3600 * 1000;
      const rem = Math.max(0, DAY - (kst % DAY));
      const ms = Math.max(200, Math.min(DAY, rem + 250));
      this._dayTimer = setTimeout(() => {
        this._dayTimer = null;
        try { this._checkMidnight('dayTimer'); } catch (e) { /* 무시 */ }
        this._armDayTimer();
      }, ms);
      return ms;
    } catch (e) { return 0; }
  }

  /* v1.29.24 — 접근성·배터리 절약 감지: prefers-reduced-motion · Save-Data · 저배터리(20% 이하 & 충전 중 아님) */
  _initLowFxWatch() {
    try {
      const mq = (typeof window !== 'undefined' && window.matchMedia) ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
      const upd = () => { try { this._coLowFx = !!(mq && mq.matches); } catch (e) { /* 무시 */ } };
      if (mq) { if (mq.addEventListener) mq.addEventListener('change', upd); else if (mq.addListener) mq.addListener(upd); }
      upd();
      if (typeof navigator !== 'undefined' && typeof navigator.getBattery === 'function') {
        navigator.getBattery().then((b) => {
          this._batt = b;
          const u = () => { try { this._battSaver = !!(b && b.charging === false && b.level <= 0.2); } catch (e) { /* 무시 */ } };
          ['levelchange', 'chargingchange'].forEach((ev) => { try { b.addEventListener(ev, u); } catch (e) { /* 무시 */ } });
          u();
        }).catch(() => { /* 무시 */ });
      }
    } catch (e) { /* 무시 */ }
  }
  _coLite() {
    try {
      if (this._coLowFx || this._battSaver) return true;
      if (typeof navigator !== 'undefined' && navigator.connection && navigator.connection.saveData) return true;
      if (typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return true;
    } catch (e) { /* 무시 */ }
    return false;
  }

  /* ---------------- 메뉴 ---------------- */
  _bindStatic() {
    const g = this.game;
    /* v1.28.57 — 난이도 4칸 삭제: #diff-group 버튼이 없으므로 별도 난이도 선택 리스너도 없습니다 */
    $$('#mode-group .seg-btn').forEach((b) => {
      b.addEventListener('click', () => {
        save.settings.mode = Number(b.dataset.mode);
        persist();
        this.refreshMenu();
        g.sfx.ui();
      });
    });
    $('#hand-toggle').addEventListener('click', () => {
      save.settings.leftHand = !save.settings.leftHand;
      persist();
      this.refreshMenu();
      g.onHandChange();
      g.sfx.ui();
    });
    /* v1.28.66 — 스플래시 터치 관통(click-through) 가드: 스플래시가 닫힌 직후 450ms 안에
     *  들어온 신뢰 클릭(또는 방금 스플래시를 누른 손에서 파생된 클릭)은 시합 시작으로 넘기지 않습니다.
     *  (검증·초대용 프로그램 호출 window.__SR.start()·?room= 는 이 가드를 거치지 않습니다) */
    const bootGuard = (ev) => {
      if (ev && ev.__srBypass) return false;
      const now = performance.now();
      const until = window.__SR_INPUT_GUARD_UNTIL || 0;
      if (now < until) return true;
      const sp = window.__SPLASH;
      if (sp && sp.lastTapAt && now - sp.lastTapAt < 450) return true;
      if (window.__SR_BOOT_AT && now - window.__SR_BOOT_AT < 450) return true;
      return false;
    };
    $('#start-btn').addEventListener('click', (ev) => {
      if (bootGuard(ev)) return;
      g.sfx.unlock();
      /* v1.28.57 — 승급 도전 자격이 있으면 시작 버튼이 곧 '승급 도전전' */
      /* v1.28.91 — '시합 시작' 탭 → ⚡ 3~5초 매칭 큐 레이더 + 3D 웜업 (실유저 탐색 → 라이벌 매칭) */
      if (g.queueQuickMatch) { g.queueQuickMatch(g.leaguePromoReady && g.leaguePromoReady() ? { promo: true } : {}); return; }
      if (g.leaguePromoReady && g.leaguePromoReady() && g.startLeaguePromo) g.startLeaguePromo();
      else g.startMatch();
    });
    const pbm = $('#promo-banner');
    if (pbm) pbm.addEventListener('click', (ev) => { if (bootGuard(ev)) return; g.sfx.unlock(); if (g.startLeaguePromo) g.startLeaguePromo(); else g.startMatch(); });
    /* v1.28.62 — 실전 튜토리얼 진입 배너 · 설정의 다시 하기 · 건너뛰기 · 완료 확인 */
    const tutBanner = $('#tutorial-banner');
    if (tutBanner) tutBanner.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.tutorialStart) g.tutorialStart('menu'); });
    const setupTut = $('#setup-tutorial');
    if (setupTut) setupTut.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.closeSetup(); if (g.tutorialStart) g.tutorialStart('settings'); });
    /* v1.29.24 — 설정 '📖 튜토리얼 상세 가이드': 언제든 한눈에 보는 카드형 상세 안내 모달 */
    const setupTutGuide = $('#setup-tut-guide');
    if (setupTutGuide) setupTutGuide.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openTutGuide(); });
    /* v1.28.66 — 설정 '📊 상자 확률표' → 코드 상수(CHEST_TYPES·CHEST_GRADE_SKIN_PCT·ARENAS)에서 동적 생성 모달 */
    const setupOdds = $('#setup-odds');
    if (setupOdds) setupOdds.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openOddsSheet(); });
    const tutSkip = $('#tut-skip');
    if (tutSkip) tutSkip.addEventListener('click', () => { g.sfx.ui(); if (g.tutorialSkip) g.tutorialSkip(); });
    const tutEndOk = $('#tutend-ok');
    if (tutEndOk) tutEndOk.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.tutorialDoneOk) g.tutorialDoneOk(); });
    /* v1.28.62 — 관리자 모드: SHA-256 해시 인증 · 지급 버튼 */
    const adminLogin = $('#admin-login');
    if (adminLogin) adminLogin.addEventListener('click', () => { g.sfx.unlock(); this.adminLogin(); });
    const adminCode = $('#admin-code');
    if (adminCode) adminCode.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); this.adminLogin(); } });
    const adminPanel = $('#admin-panel');
    if (adminPanel) adminPanel.addEventListener('click', (e) => {
      const b = e.target.closest('[data-admin]');
      if (!b) return;
      g.sfx.unlock(); g.sfx.ui();
      const kind = b.dataset.admin;
      const r = g.adminGrant ? g.adminGrant(kind) : null;
      const msg = $('#admin-msg');
      if (r && r.ok) {
        const label = { gold: '골드 +10,000 G', keys: '열쇠 +10개', shards: '스킬 조각 전체 +5장', skins: '전체 라켓 스킨 해금', trophy: '트로피 +300', skills: '전체 스킬 해금 + 조각 +20장' }[kind] || kind;
        if (msg) { msg.className = 'admin-msg ok'; msg.textContent = '지급 완료 — ' + label; }
        toast(label + ' 지급 완료!');
        this.refreshAdminUi();
      }
    });
    const cb = $('#challenge-btn');
    if (cb) cb.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openChallengeSheet(); });
    const shopBtn = $('#shop-open');
    if (shopBtn) shopBtn.addEventListener('click', () => { g.sfx.unlock(); this.openShop(); });

    // 성장 화면 전환 (시작 ↔ 성장)
    const gb = $('#growth-btn');
    if (gb) gb.addEventListener('click', () => { g.sfx.ui(); this.showPane('grow'); });
    const gback = $('#grow-back');
    if (gback) gback.addEventListener('click', () => { g.sfx.ui(); this.showPane('play'); });

    // 경기 설정 시트
    const gear = $('#m-settings');
    if (gear) gear.addEventListener('click', () => { g.sfx.ui(); this.openSetup(); });
    /* ============ v1.28.91 — 🎁 혜택 모달(출석 + 전술 미션) · 로비 화면(2D/3D) 토글 ============ */
    const bnBtn = $('#benefit-btn');
    if (bnBtn) bnBtn.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openBenefit(); });
    /* v1.28.91 — 로비 좌우 상시 칩(🎯 전술 · 📅 출석 · 🔥 연승/🏆 승): 탭 → 혜택 모달 해당 탭 / 도전·전적 시트 */
    const lcTactic = $('#lc-tactic');
    if (lcTactic) lcTactic.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openBenefit('tactic'); });
    const lcAttend = $('#lc-attend');
    if (lcAttend) lcAttend.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openBenefit('attend'); });
    const lcStreak = $('#lc-streak');
    if (lcStreak) lcStreak.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openChallengeSheet(); });
    const bnOv = $('#benefit');
    if (bnOv) {
      bnOv.addEventListener('click', (e) => {
        if (e.target === bnOv) { this.closeBenefit(); return; }
        const tb = e.target.closest('[data-bntab]');
        if (tb) { g.sfx.ui(); this.setBenefitTab(tb.dataset.bntab); return; }
        const b = e.target.closest('[data-att-claim]');
        if (b) { g.sfx.unlock(); this.claimAttendanceTap(b.dataset.attClaim, b); this.renderBenefit(); return; }
      });
    }
    const bnClose = $('#benefit-close');
    if (bnClose) bnClose.addEventListener('click', () => { g.sfx.ui(); this.closeBenefit(); });
    const bnKeyGuide = $('#bn-keyguide');
    if (bnKeyGuide) bnKeyGuide.addEventListener('click', () => { g.sfx.ui(); this.closeBenefit(); this.openKeyInfo(); });
    const bnTClaim = $('#bn-tactic-claim');
    if (bnTClaim) bnTClaim.addEventListener('click', () => { g.sfx.unlock(); this._claimTacticKey(); this.renderBenefit(); });
    const bnTStart = $('#bn-tactic-start');
    if (bnTStart) bnTStart.addEventListener('click', () => { if (g.startTacticChallenge) { g.sfx.unlock(); this.closeBenefit(); g.startTacticChallenge(); } });
    const lmGroup = $('#lobby-mode-group');
    if (lmGroup) {
      lmGroup.addEventListener('click', (e) => {
        const b = e.target.closest('[data-lobby-mode]');
        if (!b) return;
        const mode = b.dataset.lobbyMode === '3d' ? '3d' : '2d';
        g.sfx.ui();
        save.settings.lobbyMode = mode; persist();
        this.syncLobbyMode();
        if (g.onLobbyModeChange) g.onLobbyModeChange(mode);
      });
    }
    /* v1.28.91 — 그래픽 화질 3단계: 보통(1.75) / 선명(2.0, 기본) / 최고(2.25) */
    const gfxGroup = $('#gfx-quality-group');
    if (gfxGroup) {
      gfxGroup.addEventListener('click', (e) => {
        const b = e.target.closest('[data-gfx-quality]');
        if (!b) return;
        const q = ['normal', 'sharp', 'max'].indexOf(b.dataset.gfxQuality) >= 0 ? b.dataset.gfxQuality : 'normal';
        g.sfx.ui();
        save.settings.gfxQuality = q; persist();
        this.syncGfxQuality();
        if (g.onGfxQualityChange) g.onGfxQualityChange(q);
        toast('그래픽 화질 · ' + (q === 'normal' ? '보통 (1.75 · 기본)' : (q === 'max' ? '최고 (2.25)' : '선명 (2.0 · 고화질)')));
      });
    }
    /* v1.29.24 — 🎓 2막·3막 스포트라이트 [건너뛰기] · 1막 [건너뛰기]는 #tut-skip (항상 노출) */
    const obSpSkip = $('#ob-sp-skip');
    if (obSpSkip) obSpSkip.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.onboardSkip) g.onboardSkip(); });
    /* v1.26.2 — 코트 스킨: 시작 화면 상단 칩 + 경기 설정 시트의 스킨 카드 */
    const mCourt = $('#m-court');
    if (mCourt) mCourt.addEventListener('click', () => { g.sfx.ui(); this.openSetup(); });
    /* v1.28.83 — 로비 좌상단 프로필(아바타/이름) 클릭 → 깔끔한 닉네임 편집 모달 */
    const _openNick = () => { try { g.sfx.unlock(); g.sfx.ui(); } catch (e) { /* 무시 */ } this.openNickModal(); };
    const _avaEl = $('#lobby-ava'), _nmEl = $('#lobby-name');
    if (_avaEl) {
      _avaEl.addEventListener('click', _openNick);
      _avaEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); _openNick(); } });
    }
    if (_nmEl) {
      _nmEl.addEventListener('click', _openNick);
      _nmEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); _openNick(); } });
    }
    const _nickOv = $('#nickmodal');
    if (_nickOv) {
      const _nin = $('#nick-input'), _nerr = $('#nick-err');
      const _nc = $('#nick-close'); if (_nc) _nc.addEventListener('click', () => this.closeNickModal());
      _nickOv.addEventListener('click', (e) => { if (e.target === _nickOv) this.closeNickModal(); });
      const _ns = $('#nick-save'); if (_ns) _ns.addEventListener('click', () => this.saveNickModal());
      const _nr = $('#nick-reset'); if (_nr) _nr.addEventListener('click', () => { try { g.sfx.ui(); } catch (e) { /* 무시 */ } this.resetNick(); });
      if (_nin) {
        _nin.addEventListener('input', () => {
          this._nickCount();
          if (_nerr) { _nerr.textContent = ''; _nerr.classList.remove('ok'); }
        });
        _nin.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') { e.preventDefault(); this.saveNickModal(); }
          else if (e.key === 'Escape') { this.closeNickModal(); }
        });
      }
    }
    /* v1.28.83 — 저장된 닉네임이 있으면 사용 이력에 시드(이전 버전에서 바꾼 닉도 중복 검사 대상) */
    try { const _sn = this.currentNick(); if (_sn) this.rememberNick(_sn); } catch (e) { /* 무시 */ }
    /* v1.28.83 — 창 폭이 바뀌면 VS 점수판 닉네임 맞춤(fitVsNick)을 다시 계산 */
    if (typeof window !== 'undefined' && !this._nickResizeBound) {
      this._nickResizeBound = true;
      window.addEventListener('resize', () => { try { this.fitVsNick(true); } catch (e) { /* 무시 */ } });
    }
    const skinBox = $('#skin-group');
    if (skinBox) {
      skinBox.addEventListener('click', (e) => {
        const b = e.target.closest('[data-skin]');
        if (!b) return;
        this.onCourtTap(b.dataset.skin, 'setup');
      });
    }
    this.refreshSkin();
    const sc = $('#setup-close');
    if (sc) sc.addEventListener('click', () => { g.sfx.ui(); this.closeSetup(); });
    const setup = $('#setup');
    if (setup) setup.addEventListener('click', (e) => { if (e.target === setup) this.closeSetup(); });
    $('#btn-mute').addEventListener('click', () => this.toggleMute());
    $('#resume-btn').addEventListener('click', () => g.pause(false));
    $('#quit-btn').addEventListener('click', () => g.quitToMenu());
    $('#rematch-btn').addEventListener('click', () => {
      if (g.isOnlineMatch && g.isOnlineMatch()) { g.rematch(); return; }
      this.hideResult(); g.rematch ? g.rematch() : g.startMatch();
    });
    $('#to-menu-btn').addEventListener('click', () => { this.hideResult(); g.toMenu(); });
    $('#serve-short').addEventListener('click', () => g.serve('short'));
    $('#serve-long').addEventListener('click', () => g.serve('long'));
    const fv = $('#fever-btn');
    if (fv) fv.addEventListener('click', () => g.fever());
    const tb = $('#tech-btn');
    if (tb) tb.addEventListener('click', () => g.tech());
    const jb = $('#jump-btn');
    if (jb) {
      // v1.8.1 — 실제 폰 터치에서도 반드시 발동하도록 여러 경로로 받습니다
      //  (pointerdown 이 어떤 환경에서 안 오거나, preventDefault 로 click 이 막히는 경우 대비)
      let last = 0;
      const fire = (e) => {
        const now = (window.performance || Date).now();
        if (now - last < 90) return;               // 같은 탭이 중복 발동하지 않게
        last = now;
        if (e && e.cancelable) e.preventDefault();
        g.sfx.unlock();
        if (g.jump) g.jump();
      };
      jb.addEventListener('pointerdown', fire);
      jb.addEventListener('touchstart', fire, { passive: false });
      jb.addEventListener('click', fire);
    }
    // v1.8 — 승급전 신청
    const pb = $('#promo-btn');
    if (pb) pb.addEventListener('click', () => {
      g.sfx.unlock();
      if (g.startPromo) g.startPromo(); else g.startMatch();
    });
    // v1.15 — 시작 화면 승급 스트립: 준비됐으면 바로 승급전, 아니면 성장 화면으로
    const ps = $('#promo-strip');
    if (ps) ps.addEventListener('click', () => {
      g.sfx.unlock(); g.sfx.ui();
      const info = promoInfo();
      if (info.ready && g.startPromo) g.startPromo();
      else this.showPane('grow');
    });
    // v1.26 — 훈련장
    const trOpen = $('#train-open');
    if (trOpen) trOpen.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openTrain(); });
    const trClose = $('#tr-close');
    if (trClose) trClose.addEventListener('click', () => { g.sfx.ui(); this.closeTrain(); });
    const train = $('#train');
    if (train) train.addEventListener('click', (e) => { if (e.target === train) this.closeTrain(); });
    const thEnd = $('#th-end');
    if (thEnd) thEnd.addEventListener('click', () => { g.sfx.ui(); if (g.trainingEnd) g.trainingEnd('quit'); });
    const teAgain = $('#te-again');
    if (teAgain) teAgain.addEventListener('click', () => { g.sfx.unlock(); if (g.trainingAgain) g.trainingAgain(); });
    const teMenu = $('#te-menu');
    if (teMenu) teMenu.addEventListener('click', () => { this.showTrainEnd(false); g.toMenu(); });

    /* v1.28 — 액티브 스킬: 메뉴 '스킬' 버튼 · 모달 닫기 · HUD 스킬 버튼 */
    const skOpen = $('#skill-open');
    if (skOpen) skOpen.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openSkills(); });
    const skClose = $('#sk-close');
    if (skClose) skClose.addEventListener('click', () => { g.sfx.ui(); this.closeSkills(); });
    const skBox = $('#skills');
    if (skBox) skBox.addEventListener('click', (e) => { if (e.target === skBox) this.closeSkills(); });
    const skBtn = $('#skill-btn');
    if (skBtn) skBtn.addEventListener('click', (e) => {
      if (e && e.cancelable) e.preventDefault();
      g.sfx.unlock();
      if (g.skill) g.skill();
    });

    /* v1.28.19 — 상자 4칸 · 결과 상세 접기 · 상자 열기 모달 · 강화 화면의 라켓 랩 버튼 */
    const chestRow = $('#chest-row');
    if (chestRow) chestRow.addEventListener('click', (e) => {
      const b = e.target.closest('.chest-slot');
      if (!b) return;
      const keyBadge = e.target.closest('.cs-key');
      if (keyBadge) { g.sfx.unlock(); g.sfx.ui(); this.askChestKey(Number(b.dataset.slot)); return; }
      g.sfx.unlock();
      this.onChestTap(Number(b.dataset.slot));
    });
    /* v1.28.52 — 하단 독(가방 · 열쇠/상자 · 시합) + 설정 '데이터 초기화' */
    const bagTab = $('#bag-tab');
    if (bagTab) bagTab.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.onboardBagTap && g.onboardBagTap()) return; this.showPane('bag'); });
    const glRetry = document.getElementById('gl-lost-retry');
    if (glRetry) glRetry.addEventListener('click', () => { try { g.sfx.ui(); } catch (e) { /* 무시 */ } try { location.reload(); } catch (e) { /* 무시 */ } });
    const bagBack = $('#bag-back');
    if (bagBack) bagBack.addEventListener('click', () => { g.sfx.ui(); this.showPane('play'); });
    /* v1.28.69 — 가방 헤더 '열쇠 사기' 버튼은 v1.28.70 에서 제거(골드 열쇠 구매 폐지) */
    const chestTab = $('#chest-tab');
    if (chestTab) chestTab.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openKeyChest(); });
    const homeTab = $('#home-tab');
    if (homeTab) homeTab.addEventListener('click', () => { g.sfx.ui(); this.showPane('play'); });
    const topKeys = $('#top-keys-chip');
    if (topKeys) topKeys.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openKeyInfo(); });
    /* v1.28.70 — 📅 출석 스트립 · 🔥 연승 배지 · 경기 설정/인게임 감정표현 차단 토글 · 인게임 감정표현 버튼 · 승리 세리머니 캡션 */
    /* v1.28.76 — 로비 좌/우 컴팩트 칩(전술 도전·출석·튜토리얼·연승): 탭하면 기존 시트가 그대로 열립니다 */
    const attendStrip = $('#attend-strip');
    if (attendStrip) {
      attendStrip.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openKeyInfo(); });
      attendStrip.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); g.sfx.unlock(); g.sfx.ui(); this.openKeyInfo(); } });
    }
    const streakBadge = $('#streak-badge');
    if (streakBadge) {
      streakBadge.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openKeyInfo(); });
      streakBadge.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); g.sfx.unlock(); g.sfx.ui(); this.openKeyInfo(); } });
    }
    const setupEb = $('#setup-emoteblock');
    if (setupEb) setupEb.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.toggleEmoteBlock(); });
    const hudEb = $('#emote-block-btn');
    if (hudEb) hudEb.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.toggleEmoteBlock(); });
    const emoteBtn = $('#emote-btn');
    if (emoteBtn) emoteBtn.addEventListener('click', (e) => { if (e && e.cancelable) e.preventDefault(); g.sfx.unlock(); if (g.emote) g.emote(); });
    const vicUi = $('#victory-ui');
    if (vicUi) vicUi.addEventListener('click', () => { if (g.victorySkip) g.victorySkip(); });
    const setupReset = $('#setup-reset');
    if (setupReset) setupReset.addEventListener('click', () => { g.sfx.ui(); this.askResetData(); });
    const bagBody = $('#bag-body');
    if (bagBody) bagBody.addEventListener('click', (e) => {
      /* v1.28.91 — 3D 캐릭터 히어로 캔버스 탭 → 톡! 반응 (하린 하트 / 시우 반응) */
      if (e.target && e.target.id === 'bag-char-cv') { this.triggerBagCharTalk(); return; }
      /* v1.28.69 — 장비함 4탭 전환 (라켓 / 스킬 / 코트·의상 / 내 거트) */
      const mtBtn = e.target.closest('[data-bagmain]');
      if (mtBtn) {
        const nt = mtBtn.dataset.bagmain;
        if (['racket', 'skill', 'court', 'gut', 'parts'].indexOf(nt) >= 0 && nt !== this.bagMainTab) {
          g.sfx.ui();
          this.bagMainTab = nt;
          this.bagSelSkin = ''; this._bagRevealSkin = '';
          this.renderBag({ resetScroll: true });
          /* v1.29.24 — 🎓 3막: 가방 탭을 직접 누르면 온보딩 스포트라이트를 다음 대상으로 넘깁니다 */
          if (g.onboardBagTab) { try { g.onboardBagTab(nt); } catch (e2) { /* 무시 */ } }
        }
        return;
      }
      /* v1.28.69 — 상단 장착 슬롯 칩(스킬 · 코트 · 캐릭터) → 해당 탭으로 즉시 이동 */
      const jpBtn = e.target.closest('[data-bagjump]');
      if (jpBtn) {
        g.sfx.ui();
        const raw = jpBtn.dataset.bagjump;
        const nt = raw === 'gender' ? 'court' : raw;
        this.bagMainTab = ['racket', 'skill', 'court', 'gut', 'parts'].indexOf(nt) >= 0 ? nt : 'racket';
        this.bagSelSkin = ''; this._bagRevealSkin = '';
        this.renderBag({ resetScroll: true });
        return;
      }
      /* v1.28.69 — 스킬 탭 인라인 레벨업/해금 · 장착 */
      const skAct = e.target.closest('[data-bagskill]');
      if (skAct) {
        const id = skAct.dataset.skillId;
        const row = skillRows().find((x) => x.id === id);
        if (!row) return;
        if (skAct.dataset.bagskill === 'eq') {
          if (!row.learned) return;
          const r = equipSkill(id);
          if (r.ok) {
            g.sfx.ui();
            toast(row.name + ' 장착! 경기 중에는 이 스킬 1개만 사용해요');
            this.refreshMenu();
            this.renderBag();
          }
          return;
        }
        if (skAct.dataset.bagskill === 'up') {
          const r = upgradeSkill(id);
          if (r.ok) {
            g.sfx.buy();
            toast(row.name + (r.unlocked ? ' 해금!' : ' Lv.' + r.level + ' 강화!') + '  (-🪙' + (r.cost || 0) + ')');
            this.refreshMenu();
            this.renderBag();
          } else if (r.reason === 'level') toast(row.name + '은(는) 플레이어 Lv.' + r.level + '에 해금돼요');
          else if (r.reason === 'shard') toast(row.name + ' 조각이 부족해요 · ' + r.shards + '/' + r.needTotal + ' (상자에서 획득)');
          else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
          else if (r.reason === 'max') toast(row.name + '은(는) 이미 최고 레벨이에요');
          return;
        }
        return;
      }
      /* v1.28.70 — 🎭 감정표현 · 🏆 승리 세리머니 장착/해금 */
      const emBtn = e.target.closest('[data-emote-eq]');
      if (emBtn) {
        const r = equipEmote(emBtn.dataset.emoteEq);
        if (r.ok) {
          g.sfx.buy();
          toast('🎭 ' + r.name + ' 장착! 인게임 감정표현 버튼으로 씁니다');
          this.refreshMenu(); this.renderBag();
        }
        return;
      }
      const cbBtn = e.target.closest('[data-celeb-eq]');
      if (cbBtn) {
        const id = cbBtn.dataset.celebEq;
        const cur = (save.celebs && save.celebs.equipped) || '';
        const r = equipCeleb(cur === id ? '' : id);
        if (r.ok) {
          g.sfx.buy();
          toast(r.id ? ('🏆 ' + r.name + ' 세리머니 장착! 이제 승리하면 코트에서 펼쳐요') : '승리 세리머니를 해제했어요');
          this.refreshMenu(); this.renderBag();
        }
        return;
      }
      const cosBtn = e.target.closest('[data-cosunlock]');
      if (cosBtn) { g.sfx.unlock(); this.openCosConfirm(cosBtn.dataset.cosunlock, cosBtn.dataset.cosid); return; }
      const avBtn = e.target.closest('[data-avatar], [data-gender]');
      if (avBtn) {
        /* v1.28.76 — 캐릭터 2종 카드: 시우(siwoo)·하린(harin). 구 [data-gender] 호출도 시우/하린으로 매핑 */
        const id = avBtn.dataset.avatar || (avBtn.dataset.gender === 'female' ? 'harin' : 'siwoo');
        g.sfx.ui();
        if (g.setAvatar) {
          const pr = g.setAvatar(id);
          this.renderBag();
          if (pr && pr.then) pr.then(() => { try { this.renderBag(); } catch (err) { /* 화면이 닫혔으면 무시 */ } });
        } else if (g.setGender) {
          g.setGender(id === 'harin' ? 'female' : 'male');
          this.renderBag();
        }
        return;
      }
      const aBtn = e.target.closest('[data-bagaux]');
      if (aBtn) {
        g.sfx.ui();
        this.bagAuxOpen = !this.bagAuxOpen;
        this.renderBag();
        return;
      }
      const fBtn = e.target.closest('[data-bagfilter]');
      if (fBtn) {
        g.sfx.ui();
        const wrap = fBtn.closest('.bag-filters');
        this._bagFilterScroll = wrap ? wrap.scrollLeft : 0;
        this._bagFilterCenter = true;
        this.bagFilter = fBtn.dataset.bagfilter || 'all';
        this.bagSelSkin = ''; this._bagRevealSkin = '';
        this.renderBag();
        return;
      }
      /* v1.28.66 — 가방 의상·코트 칸: 보유 코트 즉시 착용 / 잠긴 코트는 🔑 해금 시트 */
      const cBtn = e.target.closest('[data-court]');
      if (cBtn) { this.onCourtTap(cBtn.dataset.court, 'bag'); return; }
      /* v1.29.24 — ✨ 파편 합성 모달 열기 */
      const evOpen = e.target.closest('[data-evolve-open]');
      if (evOpen) { g.sfx.ui(); this.openEvolveSheet(); return; }
      /* v1.29.24 — ✨ 도감 보유효과 상세 모달 열기 */
      const colOpen = e.target.closest('[data-coll-open]');
      if (colOpen) { g.sfx.ui(); this.openCollectionSheet(); return; }
      /* v1.28.66 — 가방 '보유 중' / '도감 전체' 전환 탭 */
      const bTab = e.target.closest('[data-bagtab]');
      if (bTab) {
        g.sfx.ui();
        const nt = bTab.dataset.bagtab === 'codex' ? 'codex' : 'owned';
        this._bagFocusSkins = (nt === 'codex' && this.bagTab !== 'codex');
        this.bagTab = nt;
        if (this.bagTab === 'owned') this.bagFilter = 'all';
        this.bagSelSkin = ''; this._bagRevealSkin = '';
        this.renderBag();
        return;
      }
      /* v1.28.91 — 124피스: 파츠 1개 장착 · 풀세트 장착 · 스킨 3D 보기 */
      const pcEq = e.target.closest('[data-piece-eq]');
      if (pcEq) {
        const pid = pcEq.dataset.pieceEq;
        const r = equipSkinPiece(pid);
        if (r.ok) {
          g.sfx.buy();
          if (g.applyRacket) g.applyRacket();
          toast('🏸 ' + r.piece.name + ' 장착!' + (r.equippedSkin ? ' (' + r.piece.skinName + ' 4/4 풀세트)' : ''));
          this.refreshMenu(); this.renderBag();
          if (g.onPieceEquipped) g.onPieceEquipped(pid, r);
        }
        return;
      }
      const pcFull = e.target.closest('[data-piece-full]');
      if (pcFull) {
        const sid = pcFull.dataset.pieceFull;
        if (equipSkin(sid)) {
          g.sfx.buy();
          if (g.applyRacket) g.applyRacket();
          toast('✦ ' + (skinById(sid) || {}).name + ' 풀세트 장착!');
          this.refreshMenu(); this.renderBag();
          if (g.onPieceEquipped) g.onPieceEquipped(skinPieceId(sid, 'frame'), { fullSet: true, equippedSkin: sid });
        }
        return;
      }
      /* v1.29.24 — 내 파츠 탭: 부위 필터 · 카드 1탭 장착/해제 */
      const pfBtn = e.target.closest('[data-bagpartfilter]');
      if (pfBtn) {
        const k = pfBtn.dataset.bagpartfilter;
        if (k !== this.bagPartFilter) {
          g.sfx.ui();
          this.bagPartFilter = (k === 'all' || SKIN_PART_ORDER.indexOf(k) >= 0) ? k : 'all';
          this.renderBag();
        }
        return;
      }
      const pEq = e.target.closest('[data-partsequip]');
      if (pEq && !e.target.closest('[data-skin-view]')) {
        const pid = pEq.dataset.partsequip;
        const pi = pieceById(pid);
        if (!pi) return;
        if (isPieceEquipped(pid)) {
          const ru = unequipSkinPiece(pi.part);
          if (ru.ok) {
            g.sfx.ui();
            if (g.applyRacket) g.applyRacket();
            toast('🧩 ' + pi.name + ' 장착 해제 — ' + pi.label + ' 기본 파츠로 되돌렸어요');
            this.refreshMenu(); this.renderBag();
          }
        } else {
          const r = equipSkinPiece(pid);
          if (r.ok) {
            g.sfx.buy();
            if (g.applyRacket) g.applyRacket();
            toast('🏸 ' + r.piece.name + ' 장착!' + (r.equippedSkin ? ' (' + r.piece.skinName + ' 4/4 풀세트)' : ''));
            this.refreshMenu(); this.renderBag();
            if (g.onPieceEquipped) g.onPieceEquipped(pid, r);
          }
        }
        return;
      }
      const skView = e.target.closest('[data-skin-view]');
      if (skView) { g.sfx.unlock(); g.sfx.ui(); this.openSkinViewer(skView.dataset.skinView); return; }
      const act = e.target.closest('[data-bag]');
      if (act) {
        const a = act.dataset.bag;
        if (a === 'view-cur') { g.sfx.ui(); this.openCurrentRacketViewer(); return; }
        if (a === 'shop') { g.sfx.ui(); this.openShop(); return; }
        if (a === 'buykey') { this.buyKeyTap(1); return; }
        if (a === 'skills') { g.sfx.ui(); this.openSkills(); return; }
        if (a === 'grow') { g.sfx.ui(); this.showPane('grow'); return; }
        if (a === 'char-talk') { this.triggerBagCharTalk(); return; }
        if (a === 'char-change') {
          const cur = curAvatarId();
          const other = cur === 'harin' ? 'siwoo' : 'harin';
          g.sfx.ui();
          if (g.setAvatar) {
            const pr = g.setAvatar(other);
            this.renderBag();
            if (pr && pr.then) pr.then(() => { try { if (this.menuTab === 'bag') this.renderBag(); } catch (err) { /* 무시 */ } });
          }
          return;
        }
        return;
      }
      /* v1.29.24 — 파츠 상세 ✕ 닫기 버튼: 카드를 다시 탭하지 않아도 깔끔하게 접힘 */
      const skClose = e.target.closest('[data-skin-close]');
      if (skClose) {
        g.sfx.ui();
        this.bagSelSkin = '';
        this._bagRevealSkin = '';
        this.renderBag();
        return;
      }
      const skinEl = e.target.closest('[data-skin]');
      if (skinEl) {
        const id = skinEl.dataset.skin;
        g.sfx.unlock(); g.sfx.ui();
        /* v1.28.91 — 카드 탭 = 선택(파츠 상세 열기/접기) · 풀세트면 상세에서 바로 장착 */
        /* v1.29.24 — 파츠 상세는 이제 선택한 카드 바로 아래 인라인으로 펼쳐지고, 탭 직후 화면 안으로 바로 맞춰 줍니다 */
        const wasSel = this.bagSelSkin === id;
        this.bagSelSkin = wasSel ? '' : id;
        this._bagRevealSkin = wasSel ? '' : id;
        this.renderBag();
        return;
      }
    });
    const detailToggle = $('#res-detail-toggle');
    if (detailToggle) detailToggle.addEventListener('click', () => {
      const ov = $('#result');
      if (!ov) return;
      const on = !ov.classList.contains('detail-on');
      ov.classList.toggle('detail-on', on);
      detailToggle.setAttribute('aria-expanded', on ? 'true' : 'false');
      detailToggle.textContent = on ? '상세 닫기 ▴' : '상세 보기 ▾';
      g.sfx.ui();
    });
    const chestOk = $('#chest-ok');
    if (chestOk) chestOk.addEventListener('click', () => { g.sfx.ui(); this.closeChestReward(); });
    /* v1.29.24 — 결과 요약에서 바로 다음 상자 연속 개봉 */
    const chestMore = $('#chest-more');
    if (chestMore) chestMore.addEventListener('click', (e) => { if (e) e.stopPropagation(); try { g.sfx.ui(); } catch (er) { /* 무시 */ } this.chestOpenMore(); });
    /* v1.29.24 — 카드 등장 중 [⏩ 빨리 보기] — 남은 카드를 한 번에 펼치고 요약으로(더블탭 1회) */
    const chestSkip = $('#chest-skip');
    if (chestSkip) chestSkip.addEventListener('click', (e) => { if (e) e.stopPropagation(); try { g.sfx.ui(); } catch (er) { /* 무시 */ } this.chestSkipAll(); });
    /* v1.29.24 — 요약 화면 [상점에서 열쇠/상자 보기 ›] — 대기 상자는 있는데 열쇠가 부족할 때 상점으로 */
    const chestShopLink = $('#chest-shop-link');
    if (chestShopLink) chestShopLink.addEventListener('click', (e) => { if (e) e.stopPropagation(); this.chestShopLinkTap(); });
    /* v1.28.66 — 상자 개봉 3단계 연출: 화면(스테이지)을 탭하면 두근거림 → 뚜껑 팡! → 보상 카드 1장씩 톡! */
    const coTap = $('#chestopen');
    if (coTap) coTap.addEventListener('click', (e) => {
      if (e.target.closest('#chest-ok') || e.target.closest('#chest-view-btn') || e.target.closest('#chest-more') || e.target.closest('#chest-skip') || e.target.closest('#chest-shop-link')) return;
      this.chestTap();
    });
    /* v1.29.24 — 쫀득한 누름 반응: 손가락이 닿는 순간 상자가 살짝 눌렸다가 탭 애니메이션으로 튀어오름 */
    if (coTap) {
      const pressOn = (e) => { if (e.target.closest && (e.target.closest('#chest-ok') || e.target.closest('#chest-view-btn') || e.target.closest('#chest-more') || e.target.closest('#chest-skip') || e.target.closest('#chest-shop-link'))) return; const st = this._co; if (st && st.card && st.stage === 1) st.card.classList.add('press'); };
      const pressOff = () => { const st = this._co; if (st && st.card) st.card.classList.remove('press'); };
      coTap.addEventListener('pointerdown', pressOn);
      coTap.addEventListener('pointerup', pressOff);
      coTap.addEventListener('pointercancel', pressOff);
      coTap.addEventListener('pointerleave', pressOff);
    }
    /* v1.28.61 — 레벨업 축하 팝업 닫기(확인 버튼 · 바깥 탭) */
    const luOk = $('#lu-ok');
    if (luOk) luOk.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.hideLevelUp(); });
    const luOv = $('#levelup');
    if (luOv) luOv.addEventListener('click', (e) => { if (e.target === luOv) this.hideLevelUp(); });
    const upShop = $('#up-shop-btn');
    if (upShop) upShop.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); this.openShop(); });
    const tierChip = $('#tier-chip');
    if (tierChip) tierChip.addEventListener('click', () => {
      g.sfx.unlock(); g.sfx.ui();
      this.openTrophyRoad({ focus: 'here' });
    });
    /* v1.28.57 — 상단 트로피 로드 스트립 · 다음 보상 타일 → 세로 타임라인 모달 */
    const troStrip = $('#trophy-strip');
    if (troStrip) {
      const openTro = (focus) => { g.sfx.unlock(); g.sfx.ui(); this.openTrophyRoad({ focus }); };
      troStrip.addEventListener('click', (e) => {
        if (e.target.closest && e.target.closest('#tro-next')) return;   // 타일은 아래에서 처리
        openTro('here');
      });
      troStrip.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openTro('here'); }
      });
      const troNext = $('#tro-next');
      if (troNext) troNext.addEventListener('click', (e) => {
        e.stopPropagation();
        const claimables = trophyRoadRows().filter((m) => m.state === 'claimable');
        openTro(claimables.length ? 'claim' : 'here');
      });
    }

    /* v1.28.19 — 인생 스매시 리플레이 · 9:16 공유 카드 · 건너뛰기 */
    const replayBtn = $('#res-replay-btn');
    if (replayBtn) replayBtn.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.replayBest) g.replayBest(); });
    const resShareBtn = $('#res-share-btn');
    if (resShareBtn) resShareBtn.addEventListener('click', () => { g.sfx.unlock(); g.sfx.ui(); if (g.openShareCard) g.openShareCard(); });
    const rpSkip = $('#rp-skip');
    if (rpSkip) rpSkip.addEventListener('click', () => { g.sfx.ui(); if (g.skipReplay) g.skipReplay(); });
    const scClose = $('#sharecard-close');
    if (scClose) scClose.addEventListener('click', () => { g.sfx.ui(); this.closeShareCard(); });
    const scBox = $('#sharecard');
    if (scBox) scBox.addEventListener('click', (e) => { if (e.target === scBox) this.closeShareCard(); });
    const scSave = $('#sharecard-save');
    if (scSave) scSave.addEventListener('click', () => { g.sfx.ui(); this._downloadShareCard(); });
    const scShare = $('#sharecard-share');
    if (scShare) scShare.addEventListener('click', () => { g.sfx.ui(); this._shareShareCard(); });
  }

  /* ---------------- 액티브 스킬 모달 (v1.28) ---------------- */
  openSkills() {
    const box = $('#skills');
    if (!box) return;
    this.renderSkills();
    box.classList.remove('hidden');
  }
  closeSkills() { const b = $('#skills'); if (b) b.classList.add('hidden'); }

  renderSkills() {
    const box = $('#skills');
    if (!box) return;
    const plv = save.profile.level || 1;
    const sh = skillPoints();
    const lvEl = $('#sk-lv'); if (lvEl) lvEl.textContent = 'LV ' + plv;
    const spEl = $('#sk-sp'); if (spEl) spEl.textContent = String(sh);
    const list = $('#sk-list');
    if (!list) return;
    list.innerHTML = '';
    skillRows().forEach((s) => {
      const row = el('div', 'sk-row' + (s.learned ? ' learned' : '') + (s.equipped ? ' equipped' : '') +
        (s.locked ? ' locked' : '') + (s.max ? ' max' : ''));
      row.dataset.skill = s.id;
      row.style.setProperty('--sc', s.color);
      let pips = '<div class="sk-pips">';
      for (let i = 0; i < SKILL_MAX; i++) pips += '<i class="' + (i < s.level ? 'on' : '') + '"></i>';
      pips += '</div>';
      const statusTag = s.equipped ? '<span class="sk-tag eq">장착 중</span>'
        : (s.locked && !s.learned ? '<span class="sk-tag lock">🔒 ' + s.lockLabel + '</span>'
          : (s.learned ? '<span class="sk-tag learn">보유</span>'
            : '<span class="sk-tag ready">해금 가능</span>'));
      const cmp = s.nextEffect
        ? '<div class="sk-cmp"><b>' + s.effect + '</b><s>→</s><em>' + s.nextEffect + '</em></div>'
        : '<div class="sk-cmp"><b>' + s.effect + '</b></div>';
      /* v1.28.19 — 조각 게이지 (보유 / 필요) */
      const shardBar = s.max ? '<div class="sk-shards max"><b>MAX</b></div>'
        : '<div class="sk-shards"><span class="sh-bar"><i style="width:' + Math.round(Math.min(1, s.shards / Math.max(1, s.need)) * 100) + '%"></i></span><b>🧩 ' + s.shards + ' / ' + s.need + '</b></div>';
      let upInner;
      if (s.locked && !s.learned) upInner = '<b>' + s.lockLabel + '</b>';
      else if (s.max) upInner = '<b>MAX</b>';
      else if (!s.learned) upInner = '<b>해금</b><span>🧩' + s.need + ' · 🪙' + s.coinCost + '</span>';
      else if (!s.tierOk) upInner = '<b>' + s.lockLabel + '</b>';
      else if (s.canUp) upInner = '<b>+1 강화</b><span>🧩' + s.need + ' · 🪙' + s.coinCost + '</span>';
      else if (!s.shardOk) upInner = '<b>조각 부족</b><span>🧩' + s.shards + '/' + s.need + '</span>';
      else upInner = '<b>코인 부족</b><span>🪙' + s.coinCost + '</span>';
      row.innerHTML =
        '<div class="sk-ico-wrap">' + (s.learned ? s.icon : (s.locked ? '🔒' : s.icon)) + '</div>' +
        '<div class="sk-main">' +
          '<div class="sk-top-line"><b class="sk-title">' + s.name + '</b>' + statusTag +
            '<span class="sk-lvl">Lv ' + s.level + '<i>/' + SKILL_MAX + '</i></span></div>' +
          pips + cmp + shardBar +
          '<div class="sk-meta">시전 ' + s.cast.toFixed(2) + '초 · 쿨 ' + s.cdNow.toFixed(1) + '초' +
            (s.nextEffect ? ' → <em>' + s.cdNext.toFixed(1) + '초</em>' : '') + '</div>' +
        '</div>' +
        '<div class="sk-btns">' +
          '<button class="sk-up"' + (s.canUp || s.canUnlock ? '' : ' disabled') + '>' + upInner + '</button>' +
          '<button class="sk-eq' + (s.equipped ? ' on' : '') + '"' + (!s.learned ? ' disabled' : '') + '>' +
            (s.equipped ? '장착 중' : (s.learned ? '장착' : '잠김')) +
          '</button>' +
        '</div>';
      const upBtn = row.querySelector('.sk-up');
      upBtn.addEventListener('click', () => {
        const r = upgradeSkill(s.id);
        if (r.ok) {
          this.game.sfx.buy();
          toast(s.name + (r.unlocked ? ' 해금!' : ' Lv.' + r.level + ' 강화!') + '  (-🪙' + (r.cost || 0) + ')');
          row.classList.add('pop');
          setTimeout(() => row.classList.remove('pop'), 300);
          this.renderSkills();
          this.refreshMenu();
        } else if (r.reason === 'level') toast(s.name + '은(는) 플레이어 Lv.' + r.level + '에 해금돼요');
        else if (r.reason === 'shard') toast(s.name + ' 조각이 부족해요 · ' + r.shards + '/' + r.needTotal + ' (상자에서 획득)');
        else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
        else if (r.reason === 'max') toast(s.name + '은(는) 이미 최고 레벨이에요');
      });
      const eqBtn = row.querySelector('.sk-eq');
      eqBtn.addEventListener('click', () => {
        if (!s.learned) return;
        const r = equipSkill(s.id);
        if (r.ok) {
          this.game.sfx.ui();
          toast(s.name + ' 장착! 경기 중에는 이 스킬 1개만 사용해요');
          this.renderSkills();
          this.refreshMenu();
        }
      });
      list.appendChild(row);
    });
  }

  /* HUD 스킬 버튼 · 시전 게이지 · 비네트 */
  setSkill(t) {
    const b = $('#skill-btn');
    if (!b || !t) return;
    /* v1.28.23 — 매 프레임 문자열 키를 새로 만들지 않고 저장 필드와 비교해 조기 반환 */
    const kv = this._skV || (this._skV = {});
    if (kv.id === t.id && kv.icon === t.icon && kv.name === t.name && kv.mode === t.mode
      && kv.cdText === t.cdText && kv.fillPct === t.fillPct && kv.ready === !!t.ready) return;
    kv.id = t.id; kv.icon = t.icon; kv.name = t.name; kv.mode = t.mode; kv.cdText = t.cdText; kv.fillPct = t.fillPct; kv.ready = !!t.ready;
    const ico = $('#skill-ico'); if (ico) ico.textContent = t.icon || '🌪️';
    const nm = $('#skill-name'); if (nm) nm.textContent = t.name || '';
    const cd = $('#skill-cd'); if (cd) { cd.textContent = t.cdText || ''; cd.style.display = t.cdText ? 'block' : 'none'; }
    const fill = $('#skill-fill');
    if (fill) {
      fill.style.width = t.fillPct + '%';
      fill.style.background = t.mode === 'cool' ? 'rgba(23,44,56,.38)'
        : (t.mode === 'cast' ? 'linear-gradient(90deg,#ffd166,#ff8a2f)' : (t.color || '#e0562f'));
    }
    b.classList.toggle('cool', t.mode === 'cool');
    b.classList.toggle('casting', t.mode === 'cast');
    b.classList.toggle('active', t.mode === 'active');
    b.classList.toggle('ready', !!t.ready);
    b.setAttribute('aria-label', (t.name || '스킬') + (t.mode === 'cast' ? ' 시전 중' : (t.mode === 'cool' ? ' 쿨타임 ' + Math.ceil(t.cd) + '초' : ' 발동')));
  }

  setSkillCast(s) {
    const bar = $('#skill-cast');
    if (!bar) return;
    if (!s || !s.on) {
      if (this._scOn) { this._scOn = false; bar.classList.add('hidden'); }
      return;
    }
    if (!this._scOn) { this._scOn = true; bar.classList.remove('hidden'); }
    bar.classList.toggle('remote', !!s.remote);
    const key = (s.icon || '') + '|' + (s.text || '') + '|' + Math.round((s.frac || 0) * 100);
    if (this._scKey === key) return;
    this._scKey = key;
    const ico = $('#skill-cast-ico'); if (ico) ico.textContent = s.icon || '⏳';
    const txt = $('#skill-cast-txt'); if (txt) txt.textContent = s.text || '시전 중...';
    const f = $('#skill-cast-fill'); if (f) f.style.width = Math.round(Math.max(0, Math.min(1, s.frac || 0)) * 100) + '%';
  }

  setVignette(kind, strength) {
    const v = $('#skill-vignette');
    if (!v) return;
    const o = Math.max(0, Math.min(1, strength || 0));
    const mode = o > 0.02 ? (kind || 'freeze') : '';
    const key = mode + '|' + o.toFixed(2);
    if (this._vgKey === key) return;
    this._vgKey = key;
    v.classList.toggle('freeze', mode === 'freeze');
    v.style.opacity = String(o);
  }

  /* ---------------- 훈련장 6구질 3D 발사기 (v1.28.19) ---------------- */
  openTrain() {
    const box = $('#train');
    if (!box) return;
    const list = $('#tr-list');
    if (list) {
      list.innerHTML = '';
      TRAINING_SHOTS.forEach((sh) => {
        const card = el('button', 'tr-shot');
        card.type = 'button';
        card.dataset.shot = sh.key;
        card.innerHTML =
          '<div class="ts-ico">' + sh.icon + '</div>' +
          '<div class="ts-main"><div class="ts-top"><b>' + sh.name + '</b><span>반복 발사</span></div>' +
          '<div class="ts-desc">' + sh.desc + '</div></div>' +
          '<div class="ts-go">발사 ▶</div>';
        card.addEventListener('click', () => {
          this.game.sfx.unlock(); this.game.sfx.ui();
          this.closeTrain();
          if (this.game.feederOpen) this.game.feederOpen(sh.key);
        });
        list.appendChild(card);
      });
    }
    box.classList.remove('hidden');
  }
  closeTrain() { const b = $('#train'); if (b) b.classList.add('hidden'); }

  setTrainHud(t, course) {
    if (!t) return;
    const c = course || trainingOf(t.key);
    const n = $('#th-name'); if (n) n.textContent = c.icon + ' ' + t.name;
    const h = $('#th-hits'); if (h) h.textContent = t.hits + ' / ' + t.target + '타';
    const f = $('#th-fill'); if (f) f.style.width = Math.round(Math.min(1, t.hits / t.target) * 100) + '%';
    const netNow = t.coin - t.fee + (t.hits >= t.target ? c.clearCoin : 0);
    const co = $('#th-coin'); if (co) co.textContent = (netNow >= 0 ? '+' : '') + netNow;
    const ex = $('#th-exp'); if (ex) ex.textContent = '+' + t.exp;
  }
  showTrainHud(on) { const h = $('#train-hud'); if (h) h.classList.toggle('hidden', !on); }

  /* v1.28.19 — 발사기 훈련 HUD: 구질 · 성공/콤보 · 속도 게이지 · 누적 코인 · 목숨 */
  setFeederHud(t) {
    if (!t) return;
    const sh = t.shot || feederShot('drop');
    const n = $('#th-name'); if (n) n.textContent = sh.icon + ' ' + sh.name + ' 발사기';
    const h = $('#th-hits'); if (h) h.textContent = '성공 ' + (t.success || 0) + (t.combo >= 2 ? ' · ' + t.combo + '콤보' : '');
    const f = $('#th-fill'); if (f) f.style.width = Math.round(Math.min(1, (t.speedLv || 0) / FEEDER.maxSpeedLv) * 100) + '%';
    this._fhSpeedSig = this._fhSpeedSig || '';
    const co = $('#th-coin'); if (co) co.textContent = '+' + (t.coin || 0);
    /* v1.28.36 — 콤보 · 속도 배율 · 다음 타격 골드 표시 */
    const sp = $('#th-speed');
    if (sp) sp.textContent = '⚡x' + (t.speedMult || feederSpeedMult(t.combo || 0)).toFixed(2);
    const cb = $('#th-combo');
    if (cb) cb.textContent = (t.combo || 0) >= 2 ? ('🔥 ' + t.combo + '콤보 · +' + feederHitGold(t.combo) + 'G') : ('+1G' + ((t.combo || 0) === 1 ? ' · 다음 +2G' : ''));
    const lv = $('#th-lives'); if (lv) lv.textContent = '❤️'.repeat(Math.max(0, t.lives)) + '🖤'.repeat(Math.max(0, FEEDER.lives - t.lives));
    const endBtn = $('#th-end'); if (endBtn) endBtn.textContent = '훈련 종료';
  }
  showFeederHud(on) {
    const h = $('#train-hud'); if (h) h.classList.toggle('hidden', !on);
    const hud = $('#hud'); if (hud) hud.classList.toggle('feeder-on', !!on);
  }
  clearCallout() { const c = $('#callout'); if (c) c.classList.remove('show'); }

  /* v1.28.19 — 발사기 훈련 결과 1장 (성공 수 · 최다 콤보 · 최고 속도 · 획득 코인) */
  showFeederEnd(on, data) {
    const ov = $('#trainend');
    if (!ov) return;
    if (!on) { ov.classList.add('hidden'); return; }
    const d = data || {};
    const sh = d.shot || {};
    const k = $('#te-kicker'), t = $('#te-title'), g = $('#te-grid'), n = $('#te-note');
    if (k) k.textContent = d.reason === 'lives' ? '목숨 소진 · 훈련 종료' : '훈련 종료';
    if (t) t.textContent = (sh.icon || '🎯') + ' ' + (sh.name || '') + ' 발사기';
    if (g) {
      const cells = [
        ['성공 수', (d.success || 0) + '회', 'earn'],
        ['최다 콤보', (d.bestCombo || 0) + '콤보', 'bonus'],
        ['최고 구속', (d.maxSpeed || 0) + ' km/h', 'exp'],
        ['획득 코인', '+' + (d.coin || 0), 'net'],
      ];
      g.innerHTML = cells.map((c) => '<div class="te-cell ' + c[2] + '"><b>' + c[1] + '</b><span>' + c[0] + '</span></div>').join('');
    }
    if (n) n.textContent = '연속 성공할수록 발사 속도가 빨라지고 코인 배수가 올라갑니다 · 목숨 3개를 모두 잃으면 훈련이 끝납니다';
    ov.classList.remove('hidden');
  }

  showTrainEnd(on, data) {
    const ov = $('#trainend');
    if (!ov) return;
    if (!on) { ov.classList.add('hidden'); return; }
    const d = data || {};
    const k = $('#te-kicker'), t = $('#te-title'), g = $('#te-grid'), n = $('#te-note');
    if (k) k.textContent = d.reason === 'clear' ? '훈련 완주' : '훈련 중도 종료';
    if (t) t.textContent = (d.name || '') + ' · ' + d.hits + '/' + d.target + '타';
    if (g) {
      const cells = [
        ['타구 코인', '+' + d.coin, 'earn'],
        ['완주 보너스', '+' + d.bonusCoin, 'bonus'],
        ['입장료', '-' + d.fee, 'fee'],
        ['순수익 코인', (d.net >= 0 ? '+' : '') + d.net, 'net'],
        ['획득 EXP', '+' + (d.exp + d.bonusExp), 'exp'],
        ['일반 경기 대비', (d.ratio || 0).toFixed(1) + '배', 'ratio'],
      ];
      g.innerHTML = cells.map((c) => '<div class="te-cell ' + c[2] + '"><b>' + c[1] + '</b><span>' + c[0] + '</span></div>').join('');
    }
    if (n) {
      n.textContent = d.reason === 'clear'
        ? '입장료를 돌려받고 완주 보너스까지 받았습니다 · 같은 타수를 일반 경기에서 번 것보다 ' + (d.ratio || 0).toFixed(1) + '배 이득이에요'
        : '목표 ' + d.target + '타를 채우면 입장료 ' + d.fee + ' 환급 + 완주 보너스 🪙' + (d.course ? d.course.clearCoin : 0) + ' · 지금까지 순수익 ' + (d.net >= 0 ? '+' : '') + d.net;
    }
    ov.classList.remove('hidden');
  }

  /* ---------------- v1.28.62 — 실전 튜토리얼 가이드 · 완료 보상 ---------------- */
  refreshTutorialBanner() {
    const b = $('#tutorial-banner');
    if (!b) return;
    const done = !!(save.flags && save.flags.tutorialDone);
    b.classList.toggle('hidden', done);
  }
  /* v1.29.24 — 🎓 1막 가이드(.tw) 전면 재제작: 상단 1줄 진행 바 + 코트 위 반투명 스와이프 화살표 + ✅ 성공 배지 + 한 줄 힌트
   *  · 옛 떠다니는 손가락(👆)·다음 설명 박스(tip/obtain/pad/label/hintline)는 모두 제거
   *  · [건너뛰기]는 첫 설치(forced)든 재실행이든 항상 우상단에 노출합니다 */
  showTutorialGuide(on) {
    const el = $('#tut-guide');
    if (!el) return;
    el.classList.toggle('hidden', !on);
    /* v1.28.66 — 튜토리얼 중에는 상단 점수판을 숨겨(tut-on) 가이드 상단바가 최상단 여백에 뜨게 합니다 */
    const hud = $('#hud'); if (hud) hud.classList.toggle('tut-on', !!on);
    if (!on) {
      const h = $('#tw-hint'); if (h) h.classList.remove('show');
      const ok = $('#tw-ok'); if (ok) ok.classList.remove('show');
      clearTimeout(this._tutOkT); clearTimeout(this._tutHintT);
    }
  }
  setTutorialStep(st, idx, total) {
    const el = $('#tut-guide');
    if (!el) return;
    if (!st) { this.showTutorialGuide(false); return; }
    el.classList.remove('hidden');
    const hudOn = $('#hud'); if (hudOn) hudOn.classList.add('tut-on');
    /* 우상단 [건너뛰기] — 항상 노출(v1.29.24) */
    const sk = $('#tut-skip'); if (sk) sk.classList.remove('hidden');
    /* 진행 바: 5칸 중 지나간 단계=done · 지금 단계=cur */
    const prog = $('#tw-prog');
    if (prog) {
      const segs = prog.querySelectorAll('i');
      for (let i = 0; i < segs.length; i++) {
        segs[i].classList.toggle('done', i < idx);
        segs[i].classList.toggle('cur', i === idx);
      }
    }
    const no = $('#tut-no'); if (no) no.textContent = (idx + 1) + '/' + total;
    const ti = $('#tut-title'); if (ti) ti.textContent = st.title || '';
    const ki = $('#tut-kicker'); if (ki) ki.textContent = st.cue || '';
    /* 코트 위 부드러운 반투명 스와이프 화살표: 방향(up/down) × 세기(soft/strong) */
    const ar = $('#tw-arrow');
    if (ar) {
      const dir = (st.guide && st.guide.dir) || 'up';
      const pow = (st.guide && st.guide.power) || 'soft';
      ar.classList.toggle('down', dir === 'down');
      ar.classList.toggle('strong', pow === 'strong');
      ar.classList.toggle('soft', pow !== 'strong');
      ar.classList.toggle('impact', !!st.impact);
    }
    const h = $('#tw-hint'); if (h) h.classList.remove('show');
    this._tutStepNo = idx;
  }
  /* ✅ 성공 배지(짧은 글씨는 선택) · bad=true 면 아래 한 줄 힌트로 */
  tutorialPraise(text, bad) {
    if (bad) { this.tutorialHint(text); return; }
    const ok = $('#tw-ok');
    if (!ok) return;
    const tx = $('#tw-ok-txt'); if (tx) tx.textContent = text || '';
    ok.classList.remove('show');
    void ok.offsetWidth;
    ok.classList.add('show');
    clearTimeout(this._tutOkT);
    this._tutOkT = setTimeout(() => ok.classList.remove('show'), 980);
  }
  /* 한 줄 힌트(실패 안내) — 진행 바 바로 아래 1.4초 */
  tutorialHint(text) {
    const h = $('#tw-hint');
    if (!h) return;
    h.textContent = text || '';
    h.classList.toggle('show', !!text);
    clearTimeout(this._tutHintT);
    this._tutHintT = setTimeout(() => h.classList.remove('show'), 1600);
  }
  showTutEnd(on, data) {
    const ov = $('#tutend');
    if (!ov) return;
    if (!on) { ov.classList.add('hidden'); return; }
    /* v1.29.24 — 튜토리얼 종료 모달이 뜨는 순간 1막 가이드를 즉시 내립니다 */
    this.showTutorialGuide(false);
    const d = data || {};
    const rw = d.rewards || { keys: 0, coins: 0, first: false };
    const k = $('#tutend-kicker'), t = $('#tutend-title'), r = $('#tutend-rewards'), n = $('#tutend-note');
    if (k) k.textContent = rw.first ? '🎓 실전 튜토리얼 완료' : '🎓 실전 튜토리얼 다시 완주';
    if (t) t.textContent = rw.first ? ((d.total || 4) + '단계 모두 성공!') : ((d.total || 4) + '단계 다시 완주 성공!');
    if (r) {
      r.innerHTML = rw.first
        ? '<span class="key">🔑 열쇠 +' + rw.keys + '</span><span class="chest">🎁 일반 상자 +1</span><span>🪙 +' + rw.coins + ' G</span>' + ((rw.gradeShards && rw.gradeShards.n) ? '<span class="shard">✨ 일반 파편 +' + rw.gradeShards.n + '</span>' : '')
        : '<span>완료 보상은 이미 받은 튜토리얼</span>';
    }
    if (n) n.textContent = rw.first
      ? '보상이 바로 지급됐어요 — ✨ 일반 파편으로 첫 파편 합성도 바로 해 보고, 🔑 열쇠로 상자를 열어 파츠를 받아 봐요!'
      : '완료 보상(🔑 열쇠 1개 + 150 G + ✨ 일반 파편 8)은 처음 1회만 지급돼요. 연습은 몇 번이든 좋아요!';
    ov.classList.remove('hidden');
  }

  /* ---------------- v1.28.62 — 관리자 모드 (SHA-256 해시 인증) ---------------- */
  refreshAdminUi() {
    const panel = $('#admin-panel');
    const msg = $('#admin-msg');
    const un = !!(save.flags && save.flags.adminUnlocked);
    if (panel) panel.classList.toggle('hidden', !un);
    if (un && msg && (!msg.textContent || msg.classList.contains('admin-msg'))) {
      if (!msg.classList.contains('ok')) { msg.className = 'admin-msg ok'; msg.textContent = '인증됨 — 관리자 지급 버튼이 열려 있어요'; }
    }
  }
  /* v1.28.69 — 순수 JS SHA-256 폴백 (Android .apk WebView 등 crypto.subtle 이 없는 환경용) */
  _sha256Hex(str) {
    const s = String(str == null ? '' : str);
    let bytes;
    try { bytes = new TextEncoder().encode(s); }
    catch (e) { const u = unescape(encodeURIComponent(s)); bytes = new Uint8Array(u.length); for (let i = 0; i < u.length; i++) bytes[i] = u.charCodeAt(i); }
    const K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
    const H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    const l = bytes.length;
    const withPad = (((l + 9 + 63) >> 6) << 6);
    const M = new Uint8Array(withPad);
    M.set(bytes); M[l] = 0x80;
    const bitsHi = Math.floor((l * 8) / 0x100000000), bitsLo = (l * 8) >>> 0;
    M[withPad - 8] = (bitsHi >>> 24) & 255; M[withPad - 7] = (bitsHi >>> 16) & 255; M[withPad - 6] = (bitsHi >>> 8) & 255; M[withPad - 5] = bitsHi & 255;
    M[withPad - 4] = (bitsLo >>> 24) & 255; M[withPad - 3] = (bitsLo >>> 16) & 255; M[withPad - 2] = (bitsLo >>> 8) & 255; M[withPad - 1] = bitsLo & 255;
    const W = new Array(64);
    const rotr = (x, n) => (x >>> n) | (x << (32 - n));
    for (let off = 0; off < withPad; off += 64) {
      for (let i = 0; i < 16; i++) W[i] = ((M[off + i * 4] << 24) | (M[off + i * 4 + 1] << 16) | (M[off + i * 4 + 2] << 8) | M[off + i * 4 + 3]) | 0;
      for (let i = 16; i < 64; i++) {
        const s0 = rotr(W[i - 15], 7) ^ rotr(W[i - 15], 18) ^ (W[i - 15] >>> 3);
        const s1 = rotr(W[i - 2], 17) ^ rotr(W[i - 2], 19) ^ (W[i - 2] >>> 10);
        W[i] = (W[i - 16] + s0 + W[i - 7] + s1) | 0;
      }
      let a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (let i = 0; i < 64; i++) {
        const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        const ch = (e & f) ^ (~e & g);
        const t1 = (h + S1 + ch + K[i] + W[i]) | 0;
        const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        const maj = (a & b) ^ (a & c) ^ (b & c);
        const t2 = (S0 + maj) | 0;
        h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }
    return H.map((x) => (x >>> 0).toString(16).padStart(8, '0')).join('');
  }
  async _adminSha256(str) {
    try {
      if (typeof crypto !== 'undefined' && crypto && crypto.subtle && typeof crypto.subtle.digest === 'function') {
        const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
        return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('');
      }
    } catch (e) { /* crypto.subtle 미지원/실패(.apk WebView) → 순수 JS SHA-256 폴백 */ }
    return this._sha256Hex(str);
  }
  async adminLogin() {
    const inp = $('#admin-code');
    const msg = $('#admin-msg');
    const raw = String((inp && inp.value) || '').trim().toUpperCase();
    /* v1.28.69 — 공백·하이픈·긴 대시(– —)·언더바를 모두 무시한 정규화 코드 */
    const norm = raw.replace(/[\s\u2010-\u2015\u2212_-]+/g, '');
    if (!raw) { if (msg) { msg.className = 'admin-msg'; msg.textContent = '관리자 코드를 입력해 주세요'; } return false; }
    const hashes = [await this._adminSha256(raw)];
    if (norm && norm !== raw) hashes.push(await this._adminSha256(norm));
    /* 원문 해시(ADMIN_AUTH.hash) 또는 구분자 제거형 해시(ADMIN_AUTH.hashBare) 중 하나와 일치하면 인증 */
    const ok = hashes.some((h) => h && (h === ADMIN_AUTH.hash || h === ADMIN_AUTH.hashBare));
    if (ok) {
      if (this.game.adminAuthOk) this.game.adminAuthOk();
      if (inp) inp.value = '';
      if (msg) { msg.className = 'admin-msg ok'; msg.textContent = '인증 성공 — 관리자 지급 버튼이 열렸습니다'; }
      this.refreshAdminUi();
      try { this.game.sfx.buy(); } catch (e) { /* 무시 */ }
      return true;
    }
    if (msg) { msg.className = 'admin-msg'; msg.textContent = '관리자 코드가 올바르지 않아요'; }
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    return false;
  }

  /* 시작 화면 ↔ 성장 화면 */
  showPane(name) {
    /* v1.29.24 — 화면 전환 시 온보딩 스포트라이트 즉시 숨김 */
    try { if (this._obSpot) this.hideObSpot(); } catch (e) { /* 무시 */ }
    /* v1.28.52 — play(시합) · grow(강화) · bag(🎒 가방) 3개 화면 */
    const tab = (name === 'grow' || name === 'bag') ? name : 'play';
    /* v1.28.91 — 가방을 떠나면 히어로 3D 프리뷰 엔진 정지(WebGL 해제) */
    if (tab !== 'bag') { try { const v = this.viewer || (this.game && this.game.viewer); if (v && v.closeInline) v.closeInline(); if (v && v.closeCharInline) v.closeCharInline(); } catch (e) { /* 무시 */ } }
    this.menuTab = tab;
    /* v1.29.24 — 가방을 떠나면 펼쳐 둔 파츠 상세는 접어서 다시 열 때 목록 맑은 상태로 */
    if (tab !== 'bag') { this.bagSelSkin = ''; this._bagRevealSkin = ''; }
    $$('.menu-pane').forEach((p) => p.classList.toggle('hidden', p.dataset.pane !== this.menuTab));
    const menu = $('#menu');
    if (menu) menu.classList.toggle('grow-on', this.menuTab !== 'play');
    if (this.menuTab !== 'play') {
      const pane = $('.menu-pane[data-pane="' + this.menuTab + '"]');
      if (pane) pane.scrollTop = 0;
    }
    if (this.menuTab === 'bag') this.renderBag();
    this.refreshMenu();
  }

  openSetup() { const s = $('#setup'); if (s) s.classList.remove('hidden'); this.refreshAdminUi(); this.syncGfxQuality(); this.syncLobbyMode(); }
  closeSetup() { const s = $('#setup'); if (s) s.classList.add('hidden'); }

  /* v1.26.2 — 코트 스킨 카드 + 시작 화면 상단 칩 (v1.28.66 — 잠금/🔑10 해금/사용 중 상태) */
  refreshSkin() {
    const cur = (save.settings && save.settings.court) || 'gym';
    const box = $('#skin-group');
    if (box) {
      box.innerHTML = '';
      COURT_SKINS.forEach((sk) => {
        const owned = courtOwned(sk.id);
        const on = sk.id === cur && owned;
        const b = el('button', 'skin-opt' + (on ? ' on active' : '') + (owned ? ' owned' : ' locked'));
        b.dataset.skin = sk.id;
        b.type = 'button';
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        b.setAttribute('aria-label', sk.name + (on ? ' — 사용 중' : (owned ? ' — 착용하기' : ' — 잠김, 열쇠 ' + (sk.cost || 0) + '개로 해금')));
        const sw = el('i', 'sk-sw');
        sw.style.background = sk.swatch;
        const nm = el('b');
        nm.textContent = (owned ? (sk.icon || '') + ' ' : '🔒 ') + sk.name;
        const tg = el('span', 'sk-tag' + (on ? ' on' : (owned ? ' own' : ' lock')));
        tg.textContent = on ? '✓ 사용 중' : (owned ? (sk.id === 'gym' ? '기본 보유' : '탭해서 착용') : ('🔑 ' + (sk.cost || 0) + ' 해금'));
        b.append(sw, nm, tg);
        box.append(b);
      });
    }
    const desc = $('#skin-desc');
    const picked = COURT_SKINS.find((k) => k.id === cur) || COURT_SKINS[0];
    if (desc) desc.textContent = picked.desc + (courtOwned(picked.id) ? '' : (' · 잠김 — 🔑 열쇠 ' + (picked.cost || 0) + '개로 영구 해금'));
    const chipName = $('#m-court-name');
    if (chipName) chipName.textContent = picked.short || picked.name;
    const chipIco = $('#m-court-ico');
    if (chipIco) chipIco.textContent = picked.icon || (cur === 'beach' ? '🏖' : cur === 'neon' ? '🌃' : '🏟');
  }

  /* v1.28.66 — 코트 칸 탭: 보유 코트는 즉시 전환(확인 토스트), 잠긴 코트는 🔑 해금 시트를 엽니다 */
  onCourtTap(id, from) {
    const g = this.game;
    const def = COURT_SKINS.find((c) => c.id === id);
    if (!def) return { ok: false, reason: 'unknown' };
    g.sfx.ui();
    if (courtOwned(id)) {
      if (save.settings.court === id) {
        this.refreshSkin();
        if (from === 'bag') this.renderBag();
        toast(def.name + ' 코트를 쓰고 있어요');
        return { ok: true, same: true, id };
      }
      const got = g.setCourtSkin ? g.setCourtSkin(id) : id;
      this.refreshSkin();
      this.refreshMenu();
      if (from === 'bag') this.renderBag();
      if (got === id) toast((def.icon || '🏟') + ' ' + def.name + '로 바꿨어요');
      else toast('코트를 바꾸지 못했어요');
      return { ok: got === id, id, skin: got };
    }
    this.openCourtUnlock(id, from);
    return { ok: false, reason: 'locked', id, sheet: true };
  }

  /* v1.28.66 — 🔑 코트 해금 시트: 필요 🔑 10 / 보유 N · 부족하면 열쇠 획득 방법 안내 (v1.28.70 골드 구매 폐지) */
  openCourtUnlock(id, from) {
    const g = this.game;
    const def = COURT_SKINS.find((c) => c.id === id);
    if (!def) return false;
    let ov = $('#court-unlock');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'court-unlock';
      ov.innerHTML = '<div class="overlay-card narrow cu-card">' +
        '<div class="cu-kicker">🏟 코트 잠금 · 🔑 열쇠 해금</div>' +
        '<h2 id="cu-title">코트</h2>' +
        '<div class="cu-swatch" id="cu-swatch"></div>' +
        '<p class="cu-desc" id="cu-desc"></p>' +
        '<div class="cu-cost"><span>영구 해금</span><b id="cu-need">0</b></div>' +
        '<div class="cu-cost"><span>보유 열쇠</span><b id="cu-have">0</b></div>' +
        '<p class="cu-note" id="cu-note"></p>' +
        '<div class="ov-btns cu-btns"><button id="cu-ok" class="primary-btn small">🔑 열쇠로 해금</button>' +
        '<button id="cu-guide" class="ghost-btn">🔑 획득 방법</button>' +
        '<button id="cu-cancel" class="ghost-btn">닫기</button></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('#cu-cancel').addEventListener('click', () => { g.sfx.ui(); ov.classList.add('hidden'); });
      ov.addEventListener('click', (e) => { if (e.target === ov) ov.classList.add('hidden'); });
      ov.querySelector('#cu-ok').addEventListener('click', () => this.courtUnlockOk());
      /* v1.28.70 — 골드 열쇠 구매 폐지: 버튼 제거, 획득 방법 안내로 대체 */
      ov.querySelector('#cu-guide').addEventListener('click', () => { g.sfx.ui(); this.openKeyInfo(); });
    }
    this._courtUnlock = { id, from: from || 'setup' };
    const need = def.cost || 0;
    const have = keysCount();
    const short = Math.max(0, need - have);
    ov.dataset.court = id;
    ov.querySelector('#cu-title').textContent = (def.icon || '') + ' ' + def.name + ' — 잠김';
    ov.querySelector('#cu-swatch').style.background = def.swatch;
    ov.querySelector('#cu-desc').textContent = def.desc;
    ov.querySelector('#cu-need').textContent = '🔑 열쇠 ' + need + '개';
    ov.querySelector('#cu-have').textContent = '🔑 열쇠 ' + have + '개';
    ov.querySelector('#cu-note').innerHTML = short === 0
      ? ('필요 🔑 ' + need + ' / 보유 ' + have + ' — 열쇠 ' + need + '개를 쓰면 이 코트를 <b>영구 소유</b>하고 바로 적용해요.')
      : ('필요 🔑 ' + need + ' / 보유 ' + have + ' — 열쇠가 ' + short + '개 부족해요. <b>열쇠는 골드로 살 수 없고 플레이 보상으로만 획득해요</b> · ' + KEY_SOURCES_TEXT);
    const okBtn = ov.querySelector('#cu-ok');
    okBtn.disabled = short > 0;
    okBtn.textContent = short === 0 ? ('🔑 열쇠 ' + need + '개로 영구 해금') : ('열쇠 부족 — 필요 🔑 ' + need + ' / 보유 ' + have);
    ov.classList.remove('hidden');
    return true;
  }

  courtUnlockOk() {
    const g = this.game;
    const st = this._courtUnlock || {};
    const ov = $('#court-unlock');
    const def = COURT_SKINS.find((c) => c.id === st.id);
    if (!def) return { ok: false, reason: 'unknown' };
    const r = unlockCourt(def.id);
    if (r && r.ok) {
      if (g.setCourtSkin) g.setCourtSkin(def.id);
      try { g.sfx.buy(); } catch (e) { /* 무시 */ }
      if (ov) ov.classList.add('hidden');
      this.refreshSkin();
      this.refreshMenu();
      if (this.menuTab === 'bag') this.renderBag();
      toast((def.icon || '🏟') + ' ' + def.name + ' 해금! 🔑 ' + (def.cost || 0) + '개 사용 — 바로 적용했어요');
      return r;
    }
    g.sfx.ui();
    toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + (def.cost || 0) + ' / 보유 ' + keysCount());
    this.openCourtUnlock(def.id, st.from);
    return r || { ok: false, reason: 'key' };
  }

  /* ============================================================
   * v1.28.91 — 🔥 조 승급 보스전 UI
   *   · showBossIntro(boss, slot): "🔥 승급전 BOSS 등장!" 인트로 배너(1.85초)
   *   · _bossUi(): 현재 조·보스·격파/재도전/최종 관문 상태
   * ============================================================ */
  _bossUi() {
    const unl = unlockedLeague();
    const pr = promoReady();
    if (unl >= ARENAS.length - 1) {
      const def = bossOfSlot(4);
      const cleared = bossCleared(4);
      const ready = !cleared && (save.trophy || 0) >= BOSS_FINAL_MIN;
      return { unl, slot: 4, def, cleared, ready, final: true, retry: bossRetry(4) && !cleared, promo: !!pr };
    }
    const def = bossOfSlot(unl);
    const cleared = bossCleared(unl);
    const retry = bossRetry(unl) && !cleared;
    const ready = !cleared && (pr || retry);
    return { unl, slot: unl, def, cleared, ready, final: false, retry, promo: !!pr };
  }
  showBossIntro(boss, slot) {
    const ov = document.getElementById('boss-intro');
    if (!ov) return null;
    if (!boss) { ov.classList.add('hidden'); this._bossIntro = null; return null; }
    const k = document.getElementById('bi-kicker'), n = document.getElementById('bi-name'), tg = document.getElementById('bi-tag'), ic = document.getElementById('bi-icon');
    const wh = document.getElementById('bi-who'), ph = document.getElementById('bi-photo');
    if (k) k.textContent = (boss.final || slot === 4) ? '🏆 S조 최종 보스' : '🔥 승급전';
    if (ic) ic.textContent = boss.icon || '🔥';
    if (n) n.textContent = boss.name || 'BOSS';
    /* v1.29.27 — 👑 보스 고유 초상화(assets/boss_*.webp) + 이름(예린/아영/유키/세아/선우) */
    if (wh) { wh.textContent = boss.who || ''; wh.classList.toggle('hidden', !boss.who); }
    if (ph) {
      const src = boss.photo || (boss.vrm ? './assets/' + boss.vrm + '.webp' : '');
      if (src) { if (ph.getAttribute('src') !== src) ph.setAttribute('src', src); ph.alt = boss.who || boss.name || ''; }
      ph.classList.toggle('hidden', !src);
    }
    if (tg) tg.textContent = (boss.tag || '') + (boss.desc ? ' · ' + boss.desc : '');
    /* v1.29.28 — 🔥 BOSS VS 대기 오버레이: 내 캐릭터(이름·아이콘) vs 보스 + 준비 진행 바/점 */
    try {
      const g = this.game || {};
      const meNm = (g.playerName && g.playerName()) || '시우';
      const meEl = document.getElementById('bi-me-name'); if (meEl) meEl.textContent = meNm;
      const meSub = document.getElementById('bi-me-sub'); if (meSub) meSub.textContent = '내 선수 · 도전자';
      const meIco = document.getElementById('bi-me-ico'); if (meIco) meIco.textContent = meNm === '하린' ? '👩' : '🧑';
      const tt = document.getElementById('bi-title'); if (tt) tt.textContent = '';   /* v1.29.28 — 가운데 VS 마크 하나만 남김(중복 제거) */
      const pf = document.getElementById('bi-prog-fill'); if (pf) pf.style.width = '4%';
      const ptx = document.getElementById('bi-prog-txt'); if (ptx) ptx.textContent = '코트 입장 준비 중...';
      const pbar = document.getElementById('bi-prog-bar'); if (pbar) pbar.setAttribute('aria-valuenow', '0');
      const dots = document.querySelectorAll('#bi-dots i'); dots.forEach((d) => d.classList.remove('on'));
    } catch (e) { /* 무시 */ }
    ov.classList.remove('hidden', 'out');
    ov.dataset.bossWho = boss.who || '';
    ov.dataset.bossVrm = boss.vrm || '';
    /* 애니메이션 재시작 */
    ov.classList.remove('play'); void ov.offsetWidth; ov.classList.add('play');
    this._bossIntro = { name: boss.name, who: boss.who || '', photo: boss.photo || '', vrm: boss.vrm || '', tag: boss.tag || '', icon: boss.icon || '🔥', kicker: (boss.final || slot === 4) ? '🏆 S조 최종 보스' : '🔥 승급전', final: !!(boss.final || slot === 4), slot: slot | 0 };
    try { this.game.sfx.crowd(0.9); } catch (e) { /* 무시 */ }
    /* v1.29.24 — 보스 등장 웅장한 금관 코드 스팅어(최종 보스는 한 겹 더 두껍게) */
    try { if (this.game.sfx.bossIntro) this.game.sfx.bossIntro(!!(boss.final || slot === 4)); } catch (e) { /* 무시 */ }
    return this._bossIntro;
  }
  /* v1.29.28 — VS 대기 진행 바(doneSteps 0~4 · pct 0~1) */
  setBossVsProgress(p) {
    const ov = document.getElementById('boss-intro');
    if (!ov) return;
    const pct = Math.max(0, Math.min(1, p && p.pct != null ? p.pct : 0));
    const step = p && p.step != null ? p.step : 0;
    const fill = document.getElementById('bi-prog-fill'); if (fill) fill.style.width = Math.max(4, Math.round(pct * 100)) + '%';
    const bar = document.getElementById('bi-prog-bar'); if (bar) bar.setAttribute('aria-valuenow', String(Math.round(pct * 100)));
    const dots = document.querySelectorAll('#bi-dots i');
    for (let i = 0; i < dots.length; i++) dots[i].classList.toggle('on', i < step);
    const txt = document.getElementById('bi-prog-txt');
    if (txt) txt.textContent = (p && p.text) || '코트 입장 준비 중...';
    this._bossVs = { pct: +pct.toFixed(2), step: step | 0, text: (txt && txt.textContent) || '' };
  }
  hideBossVs() {
    const ov = document.getElementById('boss-intro');
    if (!ov) return;
    ov.classList.add('out');
    this._bossIntro = null;
    this._bossVs = null;
    /* 페이드아웃 후 숨김(연출 0.30초) — 즉시 숨김 값도 함께 보관(검증용) */
    const t = setTimeout(() => { try { ov.classList.add('hidden'); ov.classList.remove('out', 'play'); } catch (e) {} }, 320);
    this._bossVsHideT = t;
  }
  bossVsState() {
    const ov = document.getElementById('boss-intro');
    const fill = document.getElementById('bi-prog-fill');
    const dots = document.querySelectorAll('#bi-dots i');
    const ph = document.getElementById('bi-photo');
    return { visible: !!(ov && !ov.classList.contains('hidden') && !ov.classList.contains('out')), out: !!(ov && ov.classList.contains('out')),
      pct: fill ? parseFloat(fill.style.width) || 0 : 0, dotsOn: Array.prototype.filter.call(dots, (d) => d.classList.contains('on')).length,
      prog: this._bossVs || null, text: (document.getElementById('bi-prog-txt') || {}).textContent || '',
      meName: (document.getElementById('bi-me-name') || {}).textContent || '', bossWho: (document.getElementById('bi-who') || {}).textContent || '',
      bossName: (document.getElementById('bi-name') || {}).textContent || '', photoLoaded: !!(ph && ph.complete && ph.naturalWidth > 0),
      title: (document.getElementById('bi-title') || {}).textContent || '', vsMark: (ov && ov.querySelector('.bi-vs-mark')) ? ov.querySelector('.bi-vs-mark').textContent : '',
      nameCut: (() => { const b = document.querySelector('#boss-intro .bi-foe .bi-name-sm b'); return b ? (b.scrollWidth > b.clientWidth + 1) : null; })() };
  }
  bossIntroState() {
    const ov = document.getElementById('boss-intro');
    const ph = document.getElementById('bi-photo');
    const wh = document.getElementById('bi-who');
    const pr = ph ? ph.getBoundingClientRect() : null;
    return { visible: !!(ov && !ov.classList.contains('hidden')), info: this._bossIntro || null,
      photo: ph ? { src: ph.getAttribute('src') || '', loaded: !!(ph.complete && ph.naturalWidth > 0), nw: ph.naturalWidth || 0, rect: pr ? [Math.round(pr.left), Math.round(pr.top), Math.round(pr.right), Math.round(pr.bottom)] : null } : null,
      who: wh ? wh.textContent : '',
      text: ov ? ov.innerText.replace(/\s+/g, ' ').trim() : '' };
  }

  /* ---------------- 시작 화면 (v1.28.19 — 한눈에 들어오는 단순화 · v1.28.57 트로피 로드 스트립) ---------------- */
  /* ---------------- v1.28.57 — 조 기반 자동 매칭 · 승급 도전 배너 · 도전 시트 ---------------- */
  _refreshLeagueUi() {
    const ti = arenaInfo(save.trophy || 0);
    const a = ti.arena;
    const unl = unlockedLeague();
    const next = ARENAS[Math.min(ARENAS.length - 1, unl + 1)];
    const pr = promoReady();
    const bs = this._bossUi();
    const bReady = bs.ready;
    const mul = (DIFF_REWARD[autoDiff(save.trophy || 0).key] || { mul: 1 }).mul;
    const main = document.getElementById('start-main');
    const sub = document.getElementById('start-sub');
    const btn = document.getElementById('start-btn');
    /* v1.28.91 — 🔥 승급 보스전: 커트라인/재도전/최종 관문이면 시작 버튼이 BOSS 매치 */
    if (main) main.textContent = bReady
      ? (bs.final ? ('🏆 최종 BOSS · ' + (bs.def ? bs.def.name : '')) : ('🔥 승급 BOSS전! · ' + (bs.def ? bs.def.name : '')))
      : ('시합 시작 · ' + a.name + ' 매치');
    if (sub) sub.textContent = bReady
      ? (bs.final ? 'S조 최종 보스 격파 관문 · 이기면 황금 칭호 + 보상' : (next.name + ' 승급 BOSS 매치 · 이기면 정식 승급 + 🔑·상자'))
      : (a.name + ' AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×' + mul);
    if (btn) btn.classList.toggle('promo', bReady);
    const pb = document.getElementById('promo-banner');
    if (pb) {
      pb.classList.toggle('hidden', !bReady);
      const t = document.getElementById('promo-banner-title'), sm = document.getElementById('promo-banner-sub');
      /* v1.29.27 — 보스전 카드: 이름(예린 등) + 실제 초상화(assets/boss_*.webp) */
      if (t) t.textContent = bs.def && bs.def.who
        ? (bs.final ? ('🏆 최종 보스 ' + bs.def.who + ' · ' + bs.def.name + '!') : ('🔥 승급 BOSS ' + bs.def.who + ' · ' + bs.def.name + '!'))
        : (bs.final ? ('🏆 최종 보스 ' + (bs.def ? bs.def.name : '') + '!') : ('🔥 승급 BOSS ' + (bs.def ? bs.def.name : '') + '!'));
      if (bs.def) {
        if (sm) sm.textContent = (bs.final ? '최종 관문 · ' : '이기면 ' + next.name + ' 정식 승급 · ') + bossRewardText(bs.def) + ' + 🪙 ' + LEAGUE_PROMO.gold;
        pb.dataset.boss = bs.def.key;
        pb.dataset.bossWho = bs.def.who || '';
        const ph = document.getElementById('promo-banner-photo');
        if (ph) {
          const src = bs.def.photo || '';
          if (src && ph.getAttribute('src') !== src) ph.setAttribute('src', src);
          ph.alt = bs.def.who || bs.def.name || '';
        }
      }
    }
    const cs = document.getElementById('challenge-sub');
    if (cs) cs.textContent = (unl + 1) + '/5 조 도전';
    if (this._chOpen) this.renderChallengeSheet();
  }

  _ensureChallengeSheet() {
    let ov = document.getElementById('challenge');
    if (ov) return ov;
    ov = el('div', 'overlay hidden');
    ov.id = 'challenge';
    ov.innerHTML = '<div class="overlay-card ch-card">' +
      '<div class="ch-head"><div><div class="ch-kicker">🏆 조 도전</div><h2>도전 · 도장깨기</h2></div><button id="ch-close" class="ch-close" type="button" aria-label="닫기">✕</button></div>' +
      '<p class="ch-desc">아래 조는 친선 도전(트로피 변동 0 · 승리 시 🪙 소량) · 지금 내 조는 랭크전 · 위 조는 승급 도전으로 열려요</p>' +
      '<div class="ch-streak-banner" id="ch-streak-banner" aria-live="polite"></div>' +
      '<div class="ch-boss-box" id="ch-boss-box"></div>' +
      '<div class="ch-list" id="ch-list"></div>' +
      '<p class="ch-note" id="ch-note">트로피가 커트라인에 닿으면 🔥 승급 도전전이 열려요 · 승급하면 다음 조 커트라인까지 트로피를 더 올릴 수 있어요</p>' +
      '</div>';
    document.body.appendChild(ov);
    ov.querySelector('#ch-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeChallengeSheet(); });
    ov.addEventListener('click', (e) => { if (e.target === ov) this.closeChallengeSheet(); });
    ov.querySelector('#ch-list').addEventListener('click', (e) => {
      const b = e.target.closest('.ch-btn');
      if (!b || b.disabled) return;
      const act = b.dataset.act;
      try { this.game.sfx.unlock(); } catch (e2) { /* 무시 */ }
      if (act === 'go') { this.closeChallengeSheet(); if (this.game.startChallenge) this.game.startChallenge(Number(b.dataset.ch)); }
      else if (act === 'promo') { this.closeChallengeSheet(); if (this.game.startLeaguePromo) this.game.startLeaguePromo(); }
    });
    /* v1.29.27 — 🔁 보스 목록 [재도전] 버튼(위임): 이미 격파한 보스도 다시 대전 */
    ov.querySelector('#ch-boss-box').addEventListener('click', (e) => {
      const b = e.target.closest('.ch-btn');
      if (!b || b.disabled) return;
      if (b.dataset.act !== 'rematch') return;
      try { this.game.sfx.unlock(); this.game.sfx.ui(); } catch (e2) { /* 무시 */ }
      this.closeChallengeSheet();
      if (this.game.startBossRematch) this.game.startBossRematch(Number(b.dataset.slot));
    });
    return ov;
  }
  openChallengeSheet() { const ov = this._ensureChallengeSheet(); this._chOpen = true; ov.classList.remove('hidden'); this.renderChallengeSheet(); return ov; }
  closeChallengeSheet() { const ov = document.getElementById('challenge'); if (ov) ov.classList.add('hidden'); this._chOpen = false; }
  renderChallengeSheet() {
    const list = document.getElementById('ch-list');
    if (!list) return;
    /* v1.28.91 — 상단 연승 열쇠 배너: "🔥 현재 N연승 · 15연승까지 M승 남음 → 🔑 열쇠 +1" + 게이지 */
    try {
      const sbEl = document.getElementById('ch-streak-banner');
      if (sbEl) {
        const stN = Math.max(0, (save.profile && save.profile.streak) | 0);
        const every = STREAK_KEY_EVERY || 15;
        const rem = streakKeyRemain(stN);
        const pct = Math.max(0, Math.min(100, Math.round(((every - rem) / every) * 100)));
        sbEl.innerHTML = '<b class="csb-line" id="ch-streak-line">🔥 현재 ' + stN + '연승 · ' + every + '연승까지 ' + rem + '승 남음 → 🔑 열쇠 +1</b>' +
          '<span class="csb-bar"><i id="ch-streak-fill" style="width:' + pct + '%"></i></span>' +
          '<small class="csb-sub">15연승 달성 시마다 🔑 열쇠 +1! (연승이 끊기면 0부터 다시)</small>';
        sbEl.dataset.streak = String(stN); sbEl.dataset.remain = String(rem);
      }
    } catch (e) { /* 무시 */ }
    const ti = arenaInfo(save.trophy || 0);
    const unl = unlockedLeague();
    const pr = promoReady();
    const bsNow = this._bossUi();
    const nextA = ARENAS[Math.min(ARENAS.length - 1, unl + 1)];
    /* v1.28.91 — 🔥 조 승급 보스전 현황(5종) + 보유 칭호 */
    try {
      const bb = document.getElementById('ch-boss-box');
      if (bb) {
        const titles = bossTitles();
        let clearedN = 0;
        for (const b of BOSSES) if (bossCleared(b.slot)) clearedN += 1;
        const rows = BOSSES.map((b) => {
          const done = bossCleared(b.slot);
          let cls = 'ch-boss-row', stTxt = '🔒 잠김';
          let sub = (b.final ? 'S조 최종 관문 · ' : (b.slot === 0 ? 'D→C 승급전 · ' : (b.slot === 1 ? 'C→B 승급전 · ' : (b.slot === 2 ? 'B→A 승급전 · ' : 'A→S 승급전 · ')))) + (b.tag || '');
          if (done) { cls += ' done'; stTxt = '✓ 격파'; }
          else if (b.final) {
            if (unlockedLeague() >= ARENAS.length - 1) {
              if (bsNow.ready) { cls += ' cur'; stTxt = '🔥 최종 도전!'; }
              else { cls += ' locked'; stTxt = '🏆 ' + BOSS_FINAL_MIN + ' 도달'; }
            }
          } else if (b.slot < unlockedLeague()) { stTxt = '✓ 통과'; cls += ' done'; }
          else if (b.slot === unlockedLeague()) {
            if (bsNow.ready) { cls += ' cur'; stTxt = '🔥 도전!'; }
            else { cls += ' cur'; stTxt = '🏆 트로피 ' + ARENAS[Math.min(ARENAS.length - 1, b.slot + 1)].min + ' 도달'; }
          }
          const rw = done ? '재도전 · 첫 클리어 보상 수령 완료' : ('보상 ' + bossRewardText(b));
          /* v1.29.27 — 🔁 이미 격파한 보스도 [재도전] 버튼으로 다시 대전(첫 클리어 보상 중복 없음) */
          const rematchBtn = done ? ('<button type="button" class="ch-btn rematch" data-act="rematch" data-slot="' + b.slot + '" aria-label="' + (b.who || b.name) + ' 재도전">🔁 재도전</button>') : '';
          /* v1.29.27 — 보스 5인 목록 카드: 실제 초상화(assets/boss_*.webp) + 이름(예린/아영/유키/세아/선우) · 칭호 */
          const photo = b.photo || (b.vrm ? './assets/' + b.vrm + '.webp' : '');
          return '<div class="' + cls + '" data-boss="' + b.key + '" data-boss-who="' + (b.who || '') + '" data-boss-vrm="' + (b.vrm || '') + '" data-boss-slot="' + b.slot + '" data-boss-rematch="' + (done ? '1' : '0') + '">' +
            '<span class="cbr-photo"><img src="' + photo + '" alt="' + (b.who || b.name) + '" width="40" height="40" loading="lazy" draggable="false" /><i class="cbr-ico">' + (b.icon || '🔥') + '</i></span>' +
            '<div class="cbr-mid"><b>' + (b.who ? '<span class="cbr-who">' + b.who + '</span> ' : '') + b.name + ' <em style="font-style:normal;color:#ffb37a;font-size:9.5px">' + sub + '</em></b>' +
            '<small>' + (b.final ? 'S조 최강의 최종 관문 · ' : '') + rw + '</small></div>' +
            '<span class="cbr-act"><span class="cbr-st">' + stTxt + '</span>' + rematchBtn + '</span></div>';
        }).join('');
        const tch = titles.length
          ? '<div class="ch-boss-titles">' + titles.map((t) => '<span class="' + (t.gold ? 'gold' : '') + '">' + (t.icon || '🏅') + ' ' + t.name + '</span>').join('') + '</div>'
          : '';
        bb.innerHTML = '<div class="cbb-head"><b>🔥 조 승급 보스전</b><small>격파 ' + clearedN + '/5 · 칭호 ' + titles.length + '개</small></div>' +
          '<div class="ch-boss-list">' + rows + '</div>' + tch;
      }
    } catch (e) { /* 무시 */ }
    list.innerHTML = ARENAS.map((a, i) => {
      let cls = 'ch-row', badge = '', sub = '', btn = '';
      const pr2 = pr || (i === unl && bsNow.ready);
      if (i < unl) {
        cls += ' done'; badge = '✓ 통과';
        sub = '친선 도전 · 트로피 변동 0 · 승리 시 🪙 ' + LEAGUE_CHALLENGE_GOLD[i] + 'G';
        btn = '<button type="button" class="ch-btn go" data-act="go" data-ch="' + i + '">도전하기</button>';
      } else if (i === unl) {
        if (pr2) {
          cls += ' cur ready'; badge = bsNow.final ? '🏆 최종 BOSS' : '🔥 승급 BOSS';
          sub = bsNow.final
            ? ('S조 최종 보스 ' + (bsNow.def ? bsNow.def.name : '') + ' 격파 관문 · 이기면 ' + (bsNow.def ? bossRewardText(bsNow.def) : '') + ' + 🪙 ' + LEAGUE_PROMO.gold + 'G')
            : ('보스 ' + (bsNow.def ? bsNow.def.name : '') + ' 격파 → ' + nextA.name + ' 정식 승급 + ' + (bsNow.def ? bossRewardText(bsNow.def) : '') + ' + 🪙 ' + LEAGUE_PROMO.gold + 'G');
          btn = '<button type="button" class="ch-btn promo" data-act="promo">' + (bsNow.final ? '최종 보스 도전' : '보스 도전') + '</button>';
        } else {
          cls += ' cur'; badge = '랭크전';
          sub = '지금 내 조 · 시합 시작에서 자동 매칭 (🏆 ' + Math.round(ti.trophy) + ')';
          btn = '<span class="ch-chip rank">랭크전</span>';
        }
      } else if (i === unl + 1) {
        if (pr2) {
          cls += ' open'; badge = '🔥 승급 BOSS';
          sub = '보스 ' + (bsNow.def ? bsNow.def.name : '') + ' 격파 → 정식 승급 + 🪙 ' + LEAGUE_PROMO.gold + 'G';
          btn = '<button type="button" class="ch-btn promo" data-act="promo">보스 도전</button>';
        } else {
          cls += ' locked'; badge = '🔒 잠김';
          sub = '🔒 트로피 ' + a.min + ' 도달 + 🔥 보스 격파 필요';
          btn = '<span class="ch-chip lock">🔒 트로피 ' + a.min + ' 도달</span>';
        }
      } else {
        cls += ' locked'; badge = '🔒 잠김';
        sub = '🔒 트로피 ' + a.min + ' 도달 + 🔥 보스 격파 필요';
        btn = '<span class="ch-chip lock">🔒 트로피 ' + a.min + '</span>';
      }
      return '<div class="' + cls + '" data-ch="' + i + '">' +
        '<span class="ch-medal" style="--tc:' + a.color + '">' + a.icon + '</span>' +
        '<div class="ch-mid"><b>' + a.name + ' <em>' + (a.sub || '') + '</em><span class="ch-badge">' + badge + '</span></b>' +
        '<small>' + a.min + ' ~ ' + Math.min(a.max, TROPHY_MAX) + ' 🏆 · ' + sub + '</small></div>' +
        '<div class="ch-side">' + btn + '</div></div>';
    }).join('');
  }

  _updateTopBar() {
    const ti = arenaInfo(save.trophy || 0);
    const a = ti.arena;
    const setTxt = (id, txt) => { const e = document.getElementById(id); if (e) e.textContent = txt; };
    setTxt('tier-ico', a.icon);
    setTxt('tier-name', a.name);
    setTxt('tier-trophy', String(Math.round(ti.trophy)));
    setTxt('tro-big', String(Math.round(ti.trophy)));
    setTxt('tro-medal-ico', a.icon);
    const tc = $('#tier-chip'); if (tc) tc.style.setProperty('--tc', a.color);
    const strip = $('#trophy-strip'); if (strip) strip.style.setProperty('--tc', a.color);
    setTxt('top-coins', (save.coins || 0).toLocaleString());
    setTxt('top-keys', String(keysCount()));
    setTxt('bag-coins', (save.coins || 0).toLocaleString());
    setTxt('bag-keys', String(keysCount()));
    setTxt('key-sub', '열쇠 ' + keysCount());
    setTxt('bag-sub', '스킨 ' + ownedSkins().length);
    this._updateShopBadge();   /* v1.28.91 — 🛒 상점 탭 알림 배지 */
    this._updateBenefitBadge(); /* v1.28.91 — 🎁 혜택 통합 버튼 알림 배지 */
    this.syncLobbyMode();       /* v1.28.91 — 로비 화면(2D 키아트/3D) 토글 동기화 */
    this.syncGfxQuality();      /* v1.28.91 — 그래픽 화질(보통/선명/최고) 토글 동기화 */
    const fill = $('#tp-fill');
    if (fill) { fill.style.width = Math.round(ti.pct * 100) + '%'; fill.style.background = 'linear-gradient(90deg,#f0a93a,#ffd54d 55%,#c6f24e)'; }
    /* v1.28.57 — 좁은 폭(320)에서도 넘치지 않게 짧은 문구 */
    setTxt('tp-next', ti.next ? ('다음 ' + ti.next.name + '까지 ' + ti.toNext) : (Math.round(ti.trophy) >= TROPHY_MAX ? ('🏆 최대 ' + TROPHY_MAX.toLocaleString() + ' 달성!') : ('최고 등급 · ' + a.name)));
    const tstrip = $('#trophy-strip'); if (tstrip) tstrip.setAttribute('aria-label', '트로피 로드 열기 · 트로피 ' + Math.round(ti.trophy) + ' / ' + TROPHY_MAX.toLocaleString() + ' (상한)');
    setTxt('g-coins', (save.coins || 0).toLocaleString());
    /* v1.28.70 — 로비 상단 LV.N 배지 + 컴팩트 XP 게이지 바 */
    this.renderLobbyXp();
    /* v1.28.57 — 트로피 로드 스트립(보상 타일·배지·마커) 표시. 상승 연출 중에는 연출이 바를 직접 그립니다. */
    if (!this._tpAnimRun) this.renderTrophyRoad();
  }

  /* v1.28.70 — 로비 상단 LV.N + XP 게이지 (expInfo 실시간 연동 · 경기 후·레벨업 후 로비 복귀 시 즉시 갱신) */
  renderLobbyXp() {
    const box = document.getElementById('lobby-xp');
    if (!box) return;
    const e = expInfo();
    const lv = document.getElementById('lobby-lv');
    const fill = document.getElementById('lobby-xp-fill');
    const txt = document.getElementById('lobby-xp-txt');
    const frac = e.max ? 1 : Math.max(0, Math.min(1, e.frac || 0));
    if (lv) lv.textContent = 'LV.' + e.level;
    if (fill) fill.style.width = Math.round(frac * 100) + '%';
    /* v1.28.78 — 로비 아바타 옆 컴팩트 XP 바: 퍼센트만 표시(좁은 390/320에서도 줄바꿈·잘림 0) */
    if (txt) txt.textContent = e.max ? 'MAX' : (Math.round(frac * 100) + '%');
    /* v1.28.78 — 좌상단 실제 얼굴 아바타(시우/하린) + 이름 */
    const avId = (save.avatar === 'harin' || save.avatar === 'f' || save.playerGender === 'female' && save.avatar !== 'siwoo') ? 'harin' : 'siwoo';
    const avImg = document.getElementById('lobby-av');
    if (avImg) {
      const want = './assets/vrm/' + avId + '-thumb.jpg?v=1.29.28';
      if (avImg.getAttribute('src') !== want) avImg.setAttribute('src', want);
      avImg.alt = avId === 'harin' ? '하린' : '시우';
    }
    const avWrap = document.getElementById('lobby-ava');
    if (avWrap) avWrap.dataset.avatar = avId;
    const nmEl = document.getElementById('lobby-name');
    if (nmEl) {
      /* v1.28.83 — 내 닉네임(저장값) 우선 · 없으면 기본 표시(시우/하린) 유지 */
      const nick = String((save.profile && save.profile.nick) || '').trim();
      nmEl.textContent = nick || (avId === 'harin' ? '하린' : '시우');
      nmEl.title = '닉네임 변경';
    }
    box.classList.toggle('max', !!e.max);
    box.setAttribute('aria-label', '레벨 ' + e.level + ' · 경험치 ' + (e.max ? '최고 레벨' : ((e.exp | 0) + ' / ' + e.need)));
  }

  /* ---------------- v1.28.83 — 내 닉네임 변경 모달 ---------------- */
  defaultNick() {
    const avId = (save.avatar === 'harin' || save.avatar === 'f' || (save.playerGender === 'female' && save.avatar !== 'siwoo')) ? 'harin' : 'siwoo';
    return avId === 'harin' ? '하린' : '시우';
  }
  currentNick() { return String((save.profile && save.profile.nick) || '').trim(); }

  /* v1.28.83 — 닉네임 비교 정규화: NFC + 모든 공백 제거 + 소문자 ("Admin" = "a d m i n" = "ADMIN") */
  nickNorm(raw) {
    const t = String(raw == null ? '' : raw);
    let n = t;
    try { n = t.normalize('NFC'); } catch (e) { /* 구형 브라우저는 그대로 */ }
    return n.replace(/\s+/g, '').toLowerCase();
  }
  /* v1.28.83 — localStorage 닉네임 사용 이력: { mine: [내가 쓴 닉], others: [1:1 에서 만난 상대 닉] } (정규화 키) */
  _nickStore() {
    const arr = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === 'string' && x) : []);
    try {
      const o = JSON.parse(localStorage.getItem(NICK_USED_KEY) || '{}') || {};
      return { mine: arr(o.mine), others: arr(o.others) };
    } catch (e) { return { mine: [], others: [] }; }
  }
  _nickStoreSave(o) {
    try {
      o.mine = Array.from(new Set(o.mine)).slice(-40);
      o.others = Array.from(new Set(o.others)).slice(-60);
      localStorage.setItem(NICK_USED_KEY, JSON.stringify(o));
    } catch (e) { /* 무시 */ }
  }
  nickHistory() { return this._nickStore(); }
  /* 내가 실제로 저장한 닉네임만 이력에 기록(타이핑 중간값은 기록하지 않음) */
  rememberNick(raw) {
    const key = this.nickNorm(raw);
    if (!key) return false;
    const o = this._nickStore();
    if (o.mine.indexOf(key) < 0) { o.mine.push(key); this._nickStoreSave(o); }
    return true;
  }
  /* 1:1 대전에서 본 상대 닉네임을 이 기기 이력에 기록 → 같은 닉으로 바꾸는 것을 차단 */
  rememberPeerNick(raw) {
    const key = this.nickNorm(raw);
    if (!key || key.length < 2) return false;
    const o = this._nickStore();
    if (o.others.indexOf(key) < 0) { o.others.push(key); this._nickStoreSave(o); }
    return true;
  }

  /* 닉네임 검증 — { ok, value, msg }
   *  · 최대 10자(코드포인트 기준) · 공백만 불가 · 특수문자 과다(3개 이상) 불가 · 기본 금칙어 필터
   *  · 허용 문자(한글·영문·숫자·공백·- _ .) 외는 제거 후 검증
   *  · v1.28.83 — ① 예약어/사칭 금지 ② 이 기기 사용 이력(내 닉·1:1 상대 닉) 중복 금지 (대소문자·공백 무시) */
  validateNick(raw) {
    const NICK_BAD = ['시발', '씨발', 'ㅅㅂ', 'ㅆㅂ', '병신', 'ㅂㅅ', '개새끼', '개색기', '좆', '존나', '졸라', '미친놈', 'fuck', 'shit', 'bitch', 'asshole', 'nigger', 'cunt', 'porn'];
    let s = String(raw == null ? '' : raw).replace(/\s+/g, ' ').trim();
    if (!s) return { ok: false, value: '', msg: '닉네임을 입력해 주세요' };
    s = Array.from(s).slice(0, 10).join('');
    const hadDisallowed = /[^0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ _\-.]/.test(s);
    s = s.replace(/[^0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ _\-.]/g, '');
    s = s.replace(/\s+/g, ' ').trim();
    if (!s) return { ok: false, value: '', msg: '한글·영문·숫자로 입력해 주세요' };
    const special = (s.match(/[^0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ ]/g) || []).length;
    if (special > 2) return { ok: false, value: s, msg: '특수문자는 2개까지만 쓸 수 있어요' };
    const low = s.toLowerCase().replace(/\s+/g, '');
    if (NICK_BAD.some((w) => low.indexOf(w) >= 0)) return { ok: false, value: s, msg: '사용할 수 없는 단어가 들어 있어요' };
    /* ① 시스템 예약어·사칭 방지 — 대소문자·공백 무시 비교 */
    const key = this.nickNorm(s);
    if (NICK_RESERVED_EXACT.indexOf(key) >= 0) return { ok: false, value: s, msg: '사용할 수 없는 예약어예요' };
    if (NICK_RESERVED_PART.some((w) => key.indexOf(w) >= 0)) return { ok: false, value: s, msg: '운영자·게임 이름은 닉네임으로 쓸 수 없어요' };
    /* ② localStorage 사용 이력 — 기본 이름(시우/하린)과 지금 쓰는 닉네임은 통과 */
    const curKey = this.nickNorm(this.currentNick());
    if (key !== this.nickNorm('시우') && key !== this.nickNorm('하린') && key !== curKey) {
      const hist = this._nickStore();
      if (hist.mine.indexOf(key) >= 0) return { ok: false, value: s, msg: '이 기기에서 이미 사용한 닉네임이에요' };
      if (hist.others.indexOf(key) >= 0) return { ok: false, value: s, msg: '1:1 대전에서 만난 상대가 쓰던 닉네임이에요' };
    }
    if (hadDisallowed && !s) return { ok: false, value: '', msg: '한글·영문·숫자로 입력해 주세요' };
    return { ok: true, value: s, msg: '' };
  }
  _nickCount() {
    const inp = $('#nick-input'); const cnt = $('#nick-count');
    if (cnt) cnt.textContent = (inp ? Array.from(inp.value || '').length : 0) + '/10';
  }
  openNickModal() {
    const ov = $('#nickmodal');
    if (!ov) return null;
    const inp = $('#nick-input');
    if (inp) inp.value = this.currentNick() || this.defaultNick();
    const err = $('#nick-err'); if (err) { err.textContent = ''; err.classList.remove('ok'); }
    this._nickCount();
    ov.classList.remove('hidden');
    try { if (inp) { inp.focus(); if (inp.select) inp.select(); } } catch (e) { /* 무시 */ }
    return ov;
  }
  closeNickModal() { const ov = $('#nickmodal'); if (ov) ov.classList.add('hidden'); }
  /* 저장 — 즉시 로비 프로필 · VS 점수판 '나' 이름 · 1:1 온라인 페이로드 · localStorage 반영 */
  saveNickModal() {
    const inp = $('#nick-input'), err = $('#nick-err');
    const v = this.validateNick(inp ? inp.value : '');
    if (!v.ok) {
      if (err) { err.classList.remove('ok'); err.textContent = v.msg; }
      if (inp) { try { inp.focus(); } catch (e) { /* 무시 */ } }
      return v;
    }
    if (inp) inp.value = v.value;
    if (this.game.setNick) this.game.setNick(v.value);
    this.rememberNick(v.value);
    this.applyNickChange(v.value, v.value);
    if (err) { err.classList.add('ok'); err.textContent = '저장했어요'; }
    this.closeNickModal();
    toast('닉네임을 ' + v.value + '(으)로 바꿨어요');
    return { ok: true, value: v.value };
  }
  /* 기본 이름(시우/하린)으로 되돌리기 — 저장된 닉네임을 비웁니다 */
  resetNick() {
    if (this.game.setNick) this.game.setNick('');
    this.applyNickChange('', '');
    const inp = $('#nick-input'); if (inp) inp.value = this.defaultNick();
    this._nickCount();
    this.closeNickModal();
    toast('기본 이름 ' + this.defaultNick() + '(으)로 되돌렸어요');
    return { ok: true, value: this.defaultNick() };
  }
  /* 즉시 반영 — 로비 이름 · VS 점수판(나) · 1:1 온라인(대기실 이름/상대 화면 페이로드) */
  applyNickChange(stored, shown) {
    const pick = String(shown == null ? (stored || '') : shown).trim();
    this.renderLobbyXp();
    const myNameEl = $('#vs-my-name');
    if (myNameEl) { const my = pick || '나'; myNameEl.textContent = my; myNameEl.title = my; }
    this.fitVsNick(true);
    try { if (this.game.onNickChange) this.game.onNickChange(stored == null ? '' : stored); } catch (e) { /* 무시 */ }
    return pick;
  }

  /* v1.28.57 — 클래시 로얄식 트로피 로드: 스트립 + 세로 트랙 모달 ---------------- */
  _roadRewardIcon(m) { return m.chest ? ((CHEST_TYPES[m.chest] && CHEST_TYPES[m.chest].boxIcon) || '🎁') : (m.keys ? '🔑' : '🪙'); }

  /* 시작 화면 상단 스트립: 진행 바 마커 · 다음 보상 타일(미수령 배지) */
  renderTrophyRoad() {
    const marks = document.getElementById('tp-marks');
    const ti = arenaInfo(save.trophy || 0);
    const a = ti.arena;
    const rows = trophyRoadRows();
    const cur = rows.filter((m) => m.trophy >= a.min && (ti.next ? m.trophy < ti.next.min : true));
    if (marks) {
      marks.innerHTML = '';
      cur.forEach((m) => {
        const d = document.createElement('i');
        d.className = m.state === 'claimed' ? 'done' : (m.state === 'claimable' ? 'ready' : '');
        d.style.left = Math.max(2, Math.min(98, ((m.trophy - a.min) / Math.max(1, ti.span)) * 100)) + '%';
        marks.appendChild(d);
      });
    }
    /* 오른쪽 '다음 보상' 타일: 받을 보상이 있으면 가장 앞의 것 + 빨간 숫자 배지·글로우,
     * 없으면 다음 잠긴 구간의 보상을 미리 보여 줍니다. */
    const claimables = rows.filter((m) => m.state === 'claimable');
    const nextLocked = rows.find((m) => m.state === 'locked');
    const tile = document.getElementById('tro-next');
    const ico = document.getElementById('tro-next-ico');
    const txt = document.getElementById('tro-next-txt');
    const badge = document.getElementById('tro-badge');
    const target = claimables[0] || nextLocked || null;
    if (tile && ico && txt && badge) {
      if (target) {
        tile.dataset.tr = target.id;
        tile.dataset.target = String(target.trophy);
        ico.textContent = this._roadRewardIcon(target);
        txt.textContent = target.shortText || target.text;
        tile.classList.toggle('claim', claimables.length > 0);
        tile.classList.toggle('locked', claimables.length === 0);
        tile.setAttribute('aria-label', claimables.length
          ? ('미수령 트로피 보상 ' + claimables.length + '개 · 🏆' + target.trophy + ' ' + target.text + ' · 눌러서 트로피 로드 열기')
          : ('다음 보상 🏆' + target.trophy + ' ' + target.text + ' · 눌러서 트로피 로드 열기'));
      } else {
        tile.dataset.tr = ''; tile.dataset.target = '';
        ico.textContent = '🏆'; txt.textContent = '완료';
        tile.classList.remove('claim'); tile.classList.add('locked');
      }
      const n = claimables.length;
      badge.textContent = String(n);
      badge.classList.toggle('hidden', n < 1);
      const strip = document.getElementById('trophy-strip');
      if (strip) strip.classList.toggle('claim-glow', n > 0);
    }
    /* 모달이 열려 있으면 타임라인도 다시 그립니다 */
    if (this._trOpen) this.renderTrophyRoadTrack();
  }

  _ensureTrophyRoadModal() {
    let ov = document.getElementById('trophyroad');
    if (ov) return ov;
    ov = el('div', 'overlay hidden');
    ov.id = 'trophyroad';
    ov.innerHTML =
      '<div class="overlay-card tr-card">' +
        '<div class="tr-head">' +
          '<div><div class="tr-kicker">🏆 트로피 로드</div><h2>트로피 보상을 받아 보세요</h2></div>' +
          '<button class="tr-close" type="button" aria-label="닫기">✕</button>' +
        '</div>' +
        '<div class="tr-now">' +
          '<span class="tr-now-medal"><i id="tr-now-ico">🥉</i></span>' +
          '<span class="tr-now-txt"><small id="tr-now-arena">D조 · 브론즈</small><b>🏆 <i id="tr-now-trophy">0</i> <small class="tr-cap">/ ' + TROPHY_MAX.toLocaleString() + '</small></b></span>' +
          '<span class="tr-now-next" id="tr-now-next">다음 보상까지</span>' +
        '</div>' +
        '<div class="tr-track" id="tro-road" role="list" aria-label="트로피 로드 구간"></div>' +
        '<p class="tr-note">보상은 100~5,000 구간마다 한 번만 받을 수 있어요 · 트로피 상한 ' + TROPHY_MAX.toLocaleString() + ' (최대) · 스킨은 상자에서 획득 · 프리미엄 박스는 상점 비매품</p>' +
      '</div>';
    document.body.appendChild(ov);
    ov.querySelector('.tr-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeTrophyRoad(); });
    ov.addEventListener('click', (e) => { if (e.target === ov) this.closeTrophyRoad(); });
    ov.querySelector('#tro-road').addEventListener('click', (e) => {
      const b = e.target.closest('.tr-chip');
      if (!b || b.disabled || !b.classList.contains('claimable')) return;
      this.claimTrophyRoadTap(b.dataset.tr);
    });
    return ov;
  }

  /* 트로피 로드 모달 열기 — focus:'here' 현재 위치 핀 / focus:'claim' 첫 미수령 보상 */
  openTrophyRoad(opts) {
    const ov = this._ensureTrophyRoadModal();
    this._trOpen = true;
    this._trFocus = (opts && opts.focus) || 'here';
    ov.classList.remove('hidden');
    this.renderTrophyRoadTrack();
    const sc = () => this._scrollTrophyRoad();
    requestAnimationFrame(sc);
    setTimeout(sc, 70);
    return ov;
  }

  closeTrophyRoad() {
    const ov = document.getElementById('trophyroad');
    if (ov) ov.classList.add('hidden');
    this._trOpen = false;
  }

  _scrollTrophyRoad() {
    const track = document.getElementById('tro-road');
    if (!track || !this._trOpen) return;
    let target = null;
    if (this._trFocus === 'claim') target = track.querySelector('.tr-node.claimable');
    if (!target) target = track.querySelector('.tr-here');
    if (!target) target = track.querySelector('.tr-node.claimable');
    if (!target) return;
    const mid = this._trFocus === 'claim' ? 0.16 : 0.44;
    track.scrollTop = Math.max(0, Math.round(target.offsetTop - track.clientHeight * mid));
  }

  /* 세로 타임라인: 리그(아레나) 헤더 + 🔓 해금 상자·라켓 등급 배지 + 보상 노드(받기/완료/잠김) + ◀ 지금 여기 핀
   * v1.29.24 — 100~5,000 확장 · 그랜드 마스터 3,000~5,000 구간 헤더 · 복합 보상(상자/열쇠/골드/칭호) 표시 */
  renderTrophyRoadTrack() {
    const track = document.getElementById('tro-road');
    if (!track) return;
    const st0 = track.scrollTop;
    const ti = arenaInfo(save.trophy || 0);
    const rows = trophyRoadRows();
    const curAi = ti.index;
    const hereHtml = '<div class="tr-here" aria-label="지금 여기"><span class="tr-here-line"></span><span class="tr-here-pin">◀ 지금 여기 · 🏆 ' + Math.round(ti.trophy) + '</span></div>';
    let herePlaced = false;
    let html = '';
    const GM_MIN = GRANDMASTER_LEAGUE ? GRANDMASTER_LEAGUE.min : 3000;
    const unlockHtml = (u, id) => u ? ('<div class="tr-unlock" data-unlock="' + id + '">' +
      '<span class="tru-k">🔓 해금 상자 · 라켓 등급</span>' +
      '<span class="tru-b"><em>상자</em>' + u.boxes + '</span>' +
      '<span class="tru-b"><em>' + (u.skinsTag || '라켓') + '</em>' + u.skins + '</span>' +
      '<span class="tru-p"><em>🎁</em>' + u.premium + '</span></div>') : '';
    const nodeHtml = (m) => {
      const st = m.state;
      const stTxt = st === 'claimable' ? '받기!' : (st === 'claimed' ? '✓ 완료' : '🔒 잠김');
      const parts = (m.parts || []).map((p) => '<span class="tr-rp' + (p.premium ? ' prem' : '') + '" data-rp="' + (p.chest || p.icon) + '"><i>' + p.icon + '</i><b>' + p.text + '</b></span>').join('');
      return '<div class="tr-node ' + st + (m.premium ? ' is-prem' : '') + (m.trophy === TROPHY_ROAD_MAX ? ' is-max' : '') + '" data-node="' + m.id + '" role="listitem">' +
        '<span class="tr-dot" aria-hidden="true">' + (st === 'claimed' ? '✓' : (st === 'claimable' ? '🎁' : '🔒')) + '</span>' +
        '<div class="tr-card2">' +
          '<span class="tr-goal"><small>🏆</small><b>' + m.trophy + '</b>' + (m.trophy === TROPHY_ROAD_MAX ? '<em class="tr-max">MAX</em>' : '') + '</span>' +
          '<span class="tr-reward">' + parts + '</span>' +
          '<button type="button" class="tr-chip ' + st + '" data-tr="' + m.id + '"' + (st === 'claimable' ? '' : ' disabled') + '>' + stTxt + '</button>' +
        '</div>' +
      '</div>';
    };
    ARENAS.forEach((a, ai) => {
      const isLast = ai === ARENAS.length - 1;
      const nextMin = isLast ? GM_MIN : ARENAS[ai + 1].min;
      const ms = rows.filter((m) => m.trophy >= a.min && m.trophy < nextMin);
      if (!ms.length) return;
      const cur = ai === curAi;
      html += '<div class="tr-league' + (cur ? ' cur' : '') + '" data-league="' + a.id + '" style="--tc:' + a.color + '">' +
        '<span class="tr-lg-badge">' + a.icon + '</span>' +
        '<b>' + a.name + '</b><small>' + (a.sub || '') + '</small>' +
        '<em>' + a.min + ' – ' + (nextMin - 1) + (cur ? ' · 내 리그' : '') + '</em>' +
        '</div>' + unlockHtml(a.unlockChips, a.id);
      ms.forEach((m) => {
        if (!herePlaced && m.trophy > ti.trophy) { html += hereHtml; herePlaced = true; }
        html += nodeHtml(m);
      });
    });
    /* v1.29.24 — 그랜드 마스터 3,000~5,000 구간 헤더 + 해금 배지 */
    const gms = rows.filter((m) => m.trophy >= GM_MIN);
    if (gms.length && GRANDMASTER_LEAGUE) {
      const curGm = ti.index === ARENAS.length - 1 && ti.trophy >= GM_MIN;
      html += '<div class="tr-league tr-gm' + (curGm ? ' cur' : '') + '" data-league="gm" style="--tc:' + GRANDMASTER_LEAGUE.color + '">' +
        '<span class="tr-lg-badge">' + GRANDMASTER_LEAGUE.icon + '</span>' +
        '<b>' + GRANDMASTER_LEAGUE.name + '</b><small>' + GRANDMASTER_LEAGUE.sub + '</small>' +
        '<em>3,000 – 5,000' + (curGm ? ' · 내 리그' : '') + '</em></div>' + unlockHtml(GRANDMASTER_LEAGUE.unlockChips, 'gm');
      gms.forEach((m) => {
        if (!herePlaced && m.trophy > ti.trophy) { html += hereHtml; herePlaced = true; }
        html += nodeHtml(m);
      });
    }
    if (!herePlaced) html += hereHtml;
    track.innerHTML = html;
    track.scrollTop = st0;
    /* 요약 줄 */
    const ico = document.getElementById('tr-now-ico'); if (ico) ico.textContent = ti.arena.icon;
    const ar = document.getElementById('tr-now-arena'); if (ar) ar.textContent = ti.arena.name + ' · ' + ti.arena.sub;
    const tr = document.getElementById('tr-now-trophy'); if (tr) tr.textContent = String(Math.round(ti.trophy));
    const nx = document.getElementById('tr-now-next');
    if (nx) {
      const claimables = rows.filter((m) => m.state === 'claimable');
      const nextLocked = rows.find((m) => m.state === 'locked');
      nx.textContent = claimables.length ? ('미수령 보상 ' + claimables.length + '개!') : (nextLocked ? ('다음 보상까지 🏆 ' + (nextLocked.trophy - Math.round(ti.trophy))) : '모든 보상 완료!');
      nx.classList.toggle('hot', claimables.length > 0);
    }
  }

  claimTrophyRoadTap(id) {
    const r = claimTrophyRoad(id);
    if (r.ok) {
      if (this.game && this.game.sfx && this.game.sfx.buy) this.game.sfx.buy();
      toast('트로피 보상 획득! ' + (r.text || ''));
      /* v1.29.24 — 골드/열쇠는 상단 지갑으로 비행·카운트업, 칭호는 토스트 */
      const chipEl = document.querySelector('#tro-road .tr-chip[data-tr="' + id + '"]');
      if (r.gold > 0) { try { this.fxCoinFly(chipEl || null, r.gold, { kind: 'coin', from: r.goldBefore, to: r.coins }); } catch (e) { /* 무시 */ } }
      if (r.keys > 0) { try { this.fxCoinFly(chipEl || null, r.keys, { kind: 'key', from: r.keysBefore, to: r.keysAfter }); } catch (e) { /* 무시 */ } }
      if (r.title) toast('🏅 칭호 획득! ' + (r.title.icon || '') + ' ' + r.title.name);
      if (r.reward) {
        /* v1.28.80 — 트로피 로드 상자는 슬롯에 넣지 않고 받기 즉시 5단계 개봉 연출로 팡! 오픈
         *  (#chestopen 은 #app 안이라 body 레이어인 트로피 로드 모달을 먼저 닫아야 가려지지 않음) */
        this.closeTrophyRoad();
        this.renderChests();
        this._updateTopBar();
        this.showChestReward(r.reward);
        return r;
      }
      if (r.chest) this.renderChests();
      this._updateTopBar();
      if (this._trOpen) this.renderTrophyRoadTrack();
    } else if (r.reason === 'full') {
      toast('상자 칸이 가득 찼어요 — 하나 열고 받아요');
    }
    return r;
  }

  /* ============================================================
   * v1.28.91 — 🪙 골드 획득 비행/카운트업 공용 헬퍼 fxCoinFly(fromEl, amount, opts)
   *   · 반짝이는 금화들이 fromEl 에서 포물선을 그리며 상단 골드 알약/코인 타일로 날아가고,
   *     도착하면 숫자가 드르르르 올라가며 짤랑(chestCoin) 소리가 납니다.
   *   · 시합 승리 · 보스 클리어 · 출석 수령(kind:'key') · 전술 미션 수령(kind:'key') · 훈련장 콤보 골드
   *   · CSS transform/opacity(Web Animations)만 사용 → A25 렉 0 · DOM 노드는 끝나면 제거
   * ============================================================ */
  _coinLayer() {
    let l = document.getElementById('coin-fly');
    if (!l) { l = el('div', 'coin-fly'); l.id = 'coin-fly'; l.setAttribute('aria-hidden', 'true'); document.body.appendChild(l); }
    return l;
  }
  _coinTargetEl(kind) {
    const vis = (e) => { if (!e) return false; try { const r = e.getBoundingClientRect(); return r.width > 4 && r.height > 4 && e.offsetParent !== null; } catch (err) { return false; } };
    if (kind === 'key') {
      for (const id of ['top-keys', 'bag-keys']) {
        const e = document.getElementById(id);
        if (vis(e)) return { num: e, pill: e.closest('.top-keys, .gw-keys') || e, fmt: 'num' };
      }
      return null;
    }
    const th = document.getElementById('th-coin');
    if (vis(th)) return { num: th, pill: th.closest('.th-pill') || th, fmt: 'plus' };
    for (const id of ['top-coins', 'bag-coins', 'g-coins']) {
      const e = document.getElementById(id);
      if (vis(e)) return { num: e, pill: e.closest('.top-coins, .gw-coins, .g-coins') || e, fmt: 'num' };
    }
    return null;
  }
  fxCoinFly(fromEl, amount, opts) {
    opts = opts || {};
    amount = Math.round(Number(amount) || 0);
    if (!(amount > 0)) return 0;
    const layer = this._coinLayer();
    if (!layer) return 0;
    const kind = opts.kind === 'key' ? 'key' : 'coin';
    const icon = kind === 'key' ? '🔑' : '🪙';
    let tgt = opts.target || null;
    if (tgt && tgt.nodeType === 1) {
      /* 요소를 넘기면 숫자 요소(b/#res-xp/#th-coin 등)를 골라 textContent 로 덮어도 자식 구조가 안 깨지게 */
      const numEl = (tgt.children && tgt.children.length && tgt.querySelector('b')) ? tgt.querySelector('b') : tgt;
      tgt = { num: numEl, pill: tgt.closest('.res-tile, .th-pill, .top-coins, .top-keys') || tgt, fmt: opts.fmt || 'plus' };
    }
    if (!tgt) tgt = this._coinTargetEl(kind);
    const from = (fromEl && fromEl.getBoundingClientRect) ? fromEl.getBoundingClientRect() : null;
    const vw = (typeof window !== 'undefined' && window.innerWidth) || 390;
    const vh = (typeof window !== 'undefined' && window.innerHeight) || 844;
    const sx = from && from.width ? (from.left + from.width / 2) : vw / 2;
    const sy = from && from.height ? (from.top + from.height / 2) : vh * 0.5;
    const tr = (tgt && tgt.pill && tgt.pill.getBoundingClientRect) ? tgt.pill.getBoundingClientRect() : null;
    const tx = tr && tr.width ? (tr.left + tr.width / 2) : vw / 2;
    const ty = tr && tr.height ? (tr.top + tr.height / 2) : 26;
    const n = Math.max(5, Math.min(10, opts.n || (Math.ceil(amount / 12) + 4)));
    /* 호출별 타이머 배열 — 연달아 들어와도(콤보 등) 이전 비행/카운트업을 끊지 않습니다 */
    const myT = [];
    let made = 0;
    for (let i = 0; i < n; i++) {
      const sp = document.createElement('span');
      sp.className = 'cf-coin' + (kind === 'key' ? ' key' : '');
      sp.textContent = icon;
      const px = sx + (((i % 3) - 1) * 9) + (Math.random() * 6 - 3);
      const py = sy + ((i % 2) ? 7 : -5);
      const cx = (px + tx) / 2 + ((i % 2 ? 1 : -1) * (40 + (i % 4) * 16));
      const cy = Math.min(py, ty) - (70 + (i % 3) * 22);
      const dur = 520 + (i % 3) * 70, delay = 24 + i * 40;
      const frames = [
        { transform: 'translate(' + px.toFixed(1) + 'px,' + py.toFixed(1) + 'px) translate(-50%,-50%) scale(.35) rotate(-25deg)', opacity: 0, offset: 0 },
        { opacity: 1, offset: 0.14 },
        { transform: 'translate(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px) translate(-50%,-50%) scale(1.22) rotate(14deg)', opacity: 1, offset: 0.5 },
        { transform: 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) translate(-50%,-50%) scale(.4) rotate(40deg)', opacity: 0.92, offset: 1 },
      ];
      layer.appendChild(sp);
      let an = null;
      try { an = sp.animate ? sp.animate(frames, { duration: dur, delay: delay, easing: 'cubic-bezier(.3,.05,.5,1)', fill: 'both' }) : null; } catch (e) { an = null; }
      const popAt = delay + dur;
      const clean = () => {
        if (sp.parentNode) sp.remove();
        if (tgt && tgt.pill) { try { tgt.pill.classList.remove('cf-pop'); void tgt.pill.offsetWidth; tgt.pill.classList.add('cf-pop'); } catch (e) { /* 무시 */ } }
      };
      if (an) an.onfinish = clean; else myT.push(setTimeout(clean, popAt));
      myT.push(setTimeout(clean, popAt + 260));   // 안전 정리(백그라운드 탭 onfinish 누락 대비)
      made += 1;
    }
    const lastAt = 24 + (n - 1) * 40 + 520;
    try { this.game.sfx.chestCoin(); } catch (e) { /* 무시 */ }
    /* 도착 즈음 숫자 카운트업(드르르르) */
    if (tgt && tgt.num) {
      const numEl = tgt.num;
      const fmt = tgt.fmt || opts.fmt || 'num';
      const toV = (opts.to != null) ? Math.round(opts.to) : Math.round(save.coins || 0);
      const fromV = (opts.from != null) ? Math.round(opts.from) : Math.max(0, toV - amount);
      const show = (v) => { numEl.textContent = (fmt === 'plus' ? ('+' + v.toLocaleString()) : v.toLocaleString()); };
      show(fromV);
      this._coinCountShown = fromV;
      myT.push(setTimeout(() => {
        const t0 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
        const dur = 520;
        const step = () => {
          const k = Math.min(1, ((typeof performance !== 'undefined' ? performance.now() : Date.now()) - t0) / dur);
          const v = Math.round(fromV + (toV - fromV) * (1 - Math.pow(1 - k, 2.2)));
          show(v); this._coinCountShown = v;
          if (k < 1) this._cfRafT = setTimeout(step, 26);
          else { show(toV); this._coinCountShown = toV; this._coinFlyDone = (this._coinFlyDone || 0) + 1; }
        };
        step();
      }, Math.max(0, lastAt - 300)));
    }
    this._coinFlyN = (this._coinFlyN || 0) + made;
    this._coinFlyLastN = made;
    this._coinFlyAt = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    this._coinFlyKind = kind;
    return made;
  }
  coinFlyState() {
    const l = document.getElementById('coin-fly');
    return { alive: l ? l.children.length : 0, lastN: this._coinFlyLastN || 0, made: this._coinFlyN || 0, kind: this._coinFlyKind || '',
      at: Math.round(this._coinFlyAt || 0), countShown: this._coinCountShown != null ? this._coinCountShown : null, done: this._coinFlyDone || 0 };
  }
  /* ============================================================
   * v1.29.24 — 🔑 열쇠로 상위 파츠 확정 구매: 열쇠 감소 + 스파클 획득 피드백
   *   · fxCoinFly 대신 구매한 칸 자리에서 시안/보라/금빛 별가루가 사방으로 터지고,
   *     지갑 🔑 숫자가 keysFrom → keysTo 로 줄어들며 팝! (transform/opacity/scale 만 → A25 렉 0)
   * ============================================================ */
  fxKeySpark(fromEl, opts) {
    opts = opts || {};
    const layer = this._coinLayer();
    const r = (fromEl && fromEl.getBoundingClientRect) ? fromEl.getBoundingClientRect() : null;
    const cx = r && r.width ? (r.left + r.width / 2) : ((typeof window !== 'undefined' && window.innerWidth) || 390) / 2;
    const cy = r && r.height ? (r.top + r.height / 2) : ((typeof window !== 'undefined' && window.innerHeight) || 844) / 2;
    const colors = ['#9aeaff', '#c9b2ff', '#ffe27a', '#ffffff', '#7cf0b4'];
    const n = 14;
    let made = 0;
    const myT = [];
    for (let i = 0; i < n; i++) {
      const sp = document.createElement('span');
      sp.className = 'cf-spark';
      const ang = (Math.PI * 2 * i) / n + (Math.random() - 0.5) * 0.5;
      const dist = 34 + Math.random() * 46;
      const dx = Math.cos(ang) * dist, dy = Math.sin(ang) * dist;
      const size = 7 + (i % 3) * 3;
      sp.style.width = size + 'px'; sp.style.height = size + 'px'; sp.style.background = colors[i % colors.length];
      sp.style.left = cx.toFixed(1) + 'px'; sp.style.top = cy.toFixed(1) + 'px';
      if (layer) layer.appendChild(sp);
      let an = null;
      try {
        an = (sp.animate) ? sp.animate([
          { transform: 'translate(-50%,-50%) scale(.2) rotate(0deg)', opacity: 0, offset: 0 },
          { transform: 'translate(calc(-50% + ' + (dx * 0.55).toFixed(1) + 'px), calc(-50% + ' + (dy * 0.55).toFixed(1) + 'px)) scale(1.25) rotate(70deg)', opacity: 1, offset: 0.35 },
          { transform: 'translate(calc(-50% + ' + dx.toFixed(1) + 'px), calc(-50% + ' + (dy + 14).toFixed(1) + 'px)) scale(.35) rotate(150deg)', opacity: 0, offset: 1 },
        ], { duration: 560 + (i % 4) * 60, delay: 20 + (i % 5) * 26, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'both' }) : null;
      } catch (e) { an = null; }
      const clean = () => { if (sp.parentNode) sp.remove(); };
      if (an) an.onfinish = clean; else myT.push(setTimeout(clean, 900));
      myT.push(setTimeout(clean, 1150));
      made += 1;
    }
    /* 지갑 🔑 숫자 감소 + 팝 */
    try {
      const kEl = document.getElementById('kc-keys');
      if (kEl && opts.keysTo != null) {
        kEl.textContent = String(opts.keysTo);
        const pill = kEl.closest('.kc-w') || kEl;
        pill.classList.remove('cf-pop'); void pill.offsetWidth; pill.classList.add('cf-pop');
      }
    } catch (e) { /* 무시 */ }
    try { this.game.sfx.chestCoin(); } catch (e) { /* 무시 */ }
    this._keySparkN = (this._keySparkN || 0) + made;
    this._keySparkLast = { n: made, keysFrom: (opts.keysFrom != null ? opts.keysFrom : null), keysTo: (opts.keysTo != null ? opts.keysTo : null) };
    this._keySparkDone = (this._keySparkDone || 0) + 1;
    return made;
  }
  keySparkState() {
    return { total: this._keySparkN || 0, lastN: (this._keySparkLast || {}).n || 0, done: this._keySparkDone || 0,
      alive: document.querySelectorAll('#coin-fly .cf-spark').length, keysFrom: (this._keySparkLast || {}).keysFrom, keysTo: (this._keySparkLast || {}).keysTo };
  }
  /* v1.29.24 — 상점 지갑(🔑·🪙) 숫자만 즉시 갱신 */
  _updateShopWallet() {
    const ov = $('#keychest');
    if (!ov) return;
    const k = ov.querySelector('#kc-keys'); if (k) k.textContent = String(keysCount());
    const c = ov.querySelector('#kc-coins'); if (c) c.textContent = (save.coins || 0).toLocaleString();
  }

  /* v1.28.57 — 트로피 상승 연출 중단(외부 갱신·새 연출 시작 시) */
  cancelTrophyGain() {
    if (this._tpRaf) { cancelAnimationFrame(this._tpRaf); this._tpRaf = 0; }
    if (this._tpTimers) { this._tpTimers.forEach((t) => clearTimeout(t)); this._tpTimers = []; }
    this._tpAnimRun = false;
    const fl = document.getElementById('tp-float'), chip = document.getElementById('tier-chip'), tT = document.getElementById('tier-trophy'), big = document.getElementById('tro-big');
    if (fl) fl.classList.remove('show', 'down');
    if (chip) chip.classList.remove('tp-glow');
    if (tT) tT.style.color = '';
    if (big) big.style.color = '';
    const fill = document.getElementById('tp-fill');
    if (fill) fill.style.transition = '';
    const strip = document.getElementById('trophy-strip');
    if (strip) strip.classList.remove('claim-glow');
    const pop = document.getElementById('tro-pop');
    if (pop) { pop.classList.add('hidden'); pop.classList.remove('pop'); }
    const fly = document.getElementById('tro-fly');
    if (fly) fly.innerHTML = '';
    const tile = document.getElementById('tro-next');
    if (tile) tile.classList.remove('hit');
    const promo = document.getElementById('tp-promo');
    if (promo) promo.classList.add('hidden');
  }

  /* 플라잉 트로피: 화면 중앙/하단에서 스트립의 🏆 아이콘으로 포물선을 그리며 날아갑니다 */
  _spawnFlyingTrophies(n) {
    const layer = document.getElementById('tro-fly');
    const strip = document.getElementById('trophy-strip');
    if (!layer || !strip || !layer.animate) return 0;
    const menu = document.getElementById('menu');
    const mr = (menu || layer).getBoundingClientRect();
    const target = strip.querySelector('.tro-t-ico') || strip.querySelector('#tro-big');
    const tr = target ? target.getBoundingClientRect() : strip.getBoundingClientRect();
    const tx = tr.left + tr.width / 2 - mr.left, ty = tr.top + tr.height / 2 - mr.top;
    const W = mr.width, H = mr.height;
    layer.innerHTML = '';
    const starts = [[0.24, 0.66], [0.76, 0.62], [0.40, 0.78], [0.62, 0.74], [0.50, 0.58]];
    let made = 0;
    for (let i = 0; i < Math.min(n, starts.length); i++) {
      const s = document.createElement('span');
      s.className = 'tro-fly-i';
      s.textContent = '🏆';
      s.style.fontSize = (24 + (i % 3) * 6) + 'px';
      layer.appendChild(s);
      const sx = starts[i][0] * W + (i % 2 ? 8 : -8), sy = starts[i][1] * H;
      const cx = (sx + tx) / 2 + (i % 2 ? 64 : -64), cy = Math.min(sy, ty) - 84 - i * 10;
      const rot0 = (i % 2 ? 1 : -1) * (16 + i * 8), rot1 = (i % 2 ? -1 : 1) * 38;
      const delay = 60 + i * 95, dur = 600;
      const frames = [
        { transform: 'translate(' + sx.toFixed(1) + 'px,' + sy.toFixed(1) + 'px) translate(-50%,-50%) rotate(' + rot0 + 'deg) scale(.5)', opacity: 0, offset: 0 },
        { opacity: 1, offset: 0.16 },
        { transform: 'translate(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px) translate(-50%,-50%) rotate(' + (rot0 * 0.4).toFixed(1) + 'deg) scale(1.18)', opacity: 1, offset: 0.56 },
        { transform: 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) translate(-50%,-50%) rotate(' + rot1 + 'deg) scale(.42)', opacity: 0.95, offset: 1 },
      ];
      let a = null;
      try { a = s.animate(frames, { duration: dur, delay, easing: 'cubic-bezier(.35,.05,.45,1)', fill: 'both' }); } catch (e) { a = null; }
      if (a) {
        const kill = () => { this._trophyTargetPop(); if (s.parentNode) s.remove(); };
        a.onfinish = kill;
        this._tpTimers.push(setTimeout(kill, delay + dur + 220));   // 안전 정리(백그라운드 탭에서 onfinish 누락 대비)
      } else {
        this._tpTimers.push(setTimeout(() => { this._trophyTargetPop(); if (s.parentNode) s.remove(); }, delay + dur));
      }
      made++;
    }
    return made;
  }

  _trophyTargetPop() {
    const num = document.querySelector('#trophy-strip .tro-num');
    if (!num) return;
    num.classList.remove('pop'); void num.offsetWidth; num.classList.add('pop');
  }

  /* v1.28.57 — 경기 후 시작 화면 복귀 연출:
   *  ① 플라잉 트로피 3~5개가 화면 중앙/하단 → 스트립 트로피 수로 날아감(약 0.7~1.0초)
   *  ② 숫자 카운트업(380ms 뒤 시작 · 760ms) + 진행 바가 따라 채워짐
   *  ③ '+N 🏆' 배지 팝(트로피 수 옆) · ④ 보상 구간 돌파 시 보상 타일 확대·글로우 + '받기!' 팝
   *  ⑤ 승급 시 등급 메달 전환 + 승급 배너(#tp-promo) */
  playTrophyGain(anim) {
    if (!anim || !anim.delta) return false;
    const chip = document.getElementById('tier-chip'), fl = document.getElementById('tp-float');
    const fill = document.getElementById('tp-fill'), tT = document.getElementById('tier-trophy'), big = document.getElementById('tro-big');
    const promo = document.getElementById('tp-promo'), strip = document.getElementById('trophy-strip'), pop = document.getElementById('tro-pop');
    if (!fl || !fill || !big) return false;      // v1.28.83 — 슬림 1줄 트로피 바(tier-chip/tier-trophy 제거)에서도 연출 유지
    this.cancelTrophyGain();
    this._tpTimers = [];
    this._tpAnimRun = true;
    const before = anim.before, after = anim.after, delta = anim.delta;
    const up = delta > 0;
    const COUNT_DELAY = 380, COUNT_DUR = 760, TOTAL = COUNT_DELAY + COUNT_DUR;   // 1140ms
    const t0 = performance.now();
    const ti0 = arenaInfo(before), ti1 = arenaInfo(after);
    /* ① 시작 상태 */
    if (tT) tT.textContent = String(before);
    big.textContent = String(before);
    if (tT) tT.style.color = up ? '#c6ff5e' : '#ff8a7a';
    big.style.color = up ? '#c6ff5e' : '#ff8a7a';
    fill.style.transition = 'none';
    fill.style.width = Math.round(ti0.pct * 100) + '%';
    if (chip) { chip.classList.remove('tp-glow'); void chip.offsetWidth; chip.classList.add('tp-glow'); }
    fl.classList.remove('show', 'down'); void fl.offsetWidth;
    fl.textContent = (up ? '+' : '−') + Math.abs(delta) + ' 🏆';
    if (!up) fl.classList.add('down');
    fl.classList.add('show');
    if (pop) { pop.classList.add('hidden'); pop.classList.remove('pop'); }
    if (strip) strip.classList.remove('claim-glow');
    if (promo) {
      if (anim.arenaUp) {
        promo.classList.remove('hidden');
        promo.textContent = '🎉 승급! ' + ti1.arena.icon + ' ' + ti1.arena.name + (ti1.arena.sub ? ' · ' + ti1.arena.sub : '');
        promo.style.animation = 'none'; void promo.offsetWidth; promo.style.animation = '';
      } else promo.classList.add('hidden');
    }
    /* ② 플라잉 트로피 */
    const fx = this._tpFx = { flyCount: 0, hitIds: [], arenaUp: !!anim.arenaUp, done: false, before, after, delta, countDelay: COUNT_DELAY, countDur: COUNT_DUR, total: TOTAL };
    if (up) fx.flyCount = this._spawnFlyingTrophies(Math.max(3, Math.min(5, Math.round(Math.abs(delta) / 6))));
    /* ③ 카운트업 + 진행 바 + ④ 구간 돌파 */
    const hit = {};
    let prevCur = before;
    const step = (now) => {
      const k = Math.max(0, Math.min(1, (now - t0 - COUNT_DELAY) / COUNT_DUR));
      const e = 1 - Math.pow(1 - k, 3);
      const cur = Math.round(before + (after - before) * e);
      const ti = arenaInfo(cur);
      if (tT) tT.textContent = String(cur);
      big.textContent = String(cur);
      fill.style.width = Math.round(ti.pct * 100) + '%';
      const tiEl = document.getElementById('tier-ico'), tnEl = document.getElementById('tier-name'), mIco = document.getElementById('tro-medal-ico');
      if (tiEl) tiEl.textContent = ti.arena.icon;
      if (tnEl) tnEl.textContent = ti.arena.name;
      if (mIco) mIco.textContent = ti.arena.icon;
      if (chip) chip.style.setProperty('--tc', ti.arena.color);
      if (strip) strip.style.setProperty('--tc', ti.arena.color);
      if (up && cur > prevCur) {
        const rows = trophyRoadRows();
        rows.forEach((m) => {
          if (m.state === 'claimed' || hit[m.id]) return;
          if (m.trophy > prevCur && m.trophy <= cur) {
            hit[m.id] = true;
            fx.hitIds.push(m.id);
            const tile = document.getElementById('tro-next');
            if (tile) { tile.classList.remove('hit'); void tile.offsetWidth; tile.classList.add('hit'); }
            const ico = document.getElementById('tro-next-ico'), txt = document.getElementById('tro-next-txt'), badge = document.getElementById('tro-badge');
            if (ico) ico.textContent = this._roadRewardIcon(m);
            if (txt) txt.textContent = m.text;
            if (badge) { badge.textContent = String(rows.filter((r2) => r2.state === 'claimable' || hit[r2.id]).length); badge.classList.remove('hidden'); }
            if (strip) strip.classList.add('claim-glow');
            if (pop) { pop.textContent = '받기! ' + m.text; pop.classList.remove('hidden'); pop.classList.remove('pop'); void pop.offsetWidth; pop.classList.add('pop'); }
          }
        });
      }
      prevCur = cur;
      if (k < 1) { this._tpRaf = requestAnimationFrame(step); return; }
      this._tpRaf = 0; this._tpAnimRun = false; fx.done = true;
      if (tT) tT.style.color = '';
      big.style.color = '';
      fill.style.transition = '';
      fl.classList.remove('show', 'down');
      if (chip) chip.classList.remove('tp-glow');
      this._updateTopBar();
      const anyClaim = trophyRoadRows().some((m) => m.state === 'claimable');
      if (strip) strip.classList.toggle('claim-glow', anyClaim);
      if (pop && !pop.classList.contains('hidden')) {
        this._tpTimers.push(setTimeout(() => { pop.classList.add('hidden'); pop.classList.remove('pop'); }, 1500));
      }
      if (promo && anim.arenaUp) this._tpTimers.push(setTimeout(() => promo.classList.add('hidden'), 1700));
    };
    this._tpRaf = requestAnimationFrame(step);
    return true;
  }

  /* 0.4초마다 상자 타이머 갱신 — 잠금 해제 완료 시 '열기!' 로 */
  tickMenu(dt) {
    this._mt = (this._mt || 0) + dt;
    if (this._mt < 0.4) return;
    this._mt = 0;
    if (!save.chests) return;
    chestsTick();
    const sig = save.chests.slots.map((c) => (c ? c.state + ':' + (c.state === 'unlocking' ? Math.max(0, Math.ceil((c.endsAt - Date.now()) / 1000)) : '') : '-')).join(',');
    if (sig !== this._chestSig) {
      const before = this._chestSig || '';
      this._chestSig = sig;
      this.renderChests();
      if (before && sig.indexOf('ready') >= 0 && before.indexOf('ready') < 0) toast('상자 잠금 해제 완료! 탭해서 열어요');
    }
  }

  /* v1.28.19 — 상자 4칸 렌더 */
  renderChests() {
    const row = $('#chest-row');
    if (!row) return;
    const slots = chestSlots();
    this._chestSig = save.chests.slots.map((c) => (c ? c.state + ':' + (c.state === 'unlocking' ? Math.max(0, Math.ceil((c.endsAt - Date.now()) / 1000)) : '') : '-')).join(',');
    row.innerHTML = '';
    slots.forEach((sl) => {
      const b = el('button', 'chest-slot ' + (sl.empty ? 'empty' : sl.state) + (sl.empty ? '' : ' chest-' + sl.type));
      b.type = 'button';
      b.dataset.slot = String(sl.index);
      b.dataset.state = sl.empty ? 'empty' : sl.state;
      b.dataset.type = sl.empty ? '' : sl.type;
      if (sl.empty) {
        b.innerHTML = '<span class="cs-box"><i class="cs-plus">＋</i></span><small class="cs-name">빈 칸</small><em class="cs-state">&nbsp;</em>';
      } else {
        const def = sl.def;
        b.style.setProperty('--cc', def.color);
        b.style.setProperty('--ce', def.edge);
        b.classList.add('filled');
        const stateTxt = sl.state === 'locked' ? '탭해서 잠금해제' : (sl.state === 'unlocking' ? fmtTime(sl.remain) : '열기!');
        /* v1.28.66 — 상자 6종 디자인 #2 실사 이미지 + 🔑 열쇠 소모(keyCost) 배지: 부족하면 "필요 🔑 N / 보유 M" */
        const kc = sl.keyCost || 1;
        const keyBadge = sl.canKey ? '<span class="cs-key' + (sl.keyOk ? ' ok' : (sl.keyBuyOk ? '' : ' poor')) + '" data-key="' + sl.index + '" role="button" aria-label="열쇠로 바로 열기">' + (sl.keyOk ? ('🔑 ' + kc + '개') : ('필요 🔑 ' + kc + ' / 보유 ' + sl.keys)) + '</span>' : '';
        b.innerHTML =
          '<span class="cs-box"><img class="cs-img" src="' + (def.img || '') + '" alt="' + def.name + '" draggable="false">' +
            '<i class="cs-lock">' + (sl.state === 'locked' ? '🔒' : (sl.state === 'ready' ? '✨' : '⏳')) + '</i></span>' + keyBadge +
          '<small class="cs-name">' + def.short + '</small>' +
          (sl.state === 'unlocking' ? '<span class="cs-bar"><b style="width:' + Math.round(sl.pct * 100) + '%"></b></span>' : '') +
          '<em class="cs-state">' + stateTxt + '</em>';
        if (sl.state === 'ready') b.classList.add('glow');
      }
      row.appendChild(b);
    });
    this._updateShopBadge();   /* v1.28.91 — 상자 상태 변경 시 🛒 상점 배지 갱신 */
  }

  onChestTap(i) {
    if (this._co) return;    /* v1.29.24 — 개봉 모달이 이미 열려 있으면 중복 열기 차단 */
    /* v1.29.24 — 🎓 2막(첫 상자 열기 체험): 스포트라이트된 상자 슬롯 1탭 → 확인 모달 없이 바로 개봉 */
    if (this.game && this.game.onboardChestTap) { try { if (this.game.onboardChestTap(i)) return; } catch (e) { /* 무시 */ } }
    const slots = chestSlots();
    const sl = slots[i];
    if (!sl || sl.empty) { toast('빈 칸 — 시합에서 이기면 상자가 나와요'); return; }
    if (sl.state === 'locked' || sl.state === 'unlocking') {
      /* v1.28.67 — 잠긴 상자도 탭 즉시 타이머를 시작하지 않고 확인 모달(⏱ 시간 해금 시작 / 🔑 바로 열기 / 취소)을 먼저 띄웁니다 */
      this.askChestKey(i);
      return;
    }
    if (sl.state === 'ready') {
      const r = openChestSlot(i, {});
      if (r.ok) { this.showChestReward(r); this._afterChestReward(); }
    }
  }

  /* ============================================================
   * v1.28.52 — 🔑 열쇠 시스템 · 🎒 가방 · 🔍 3D 라켓 뷰어 · 🗑 데이터 초기화
   * ============================================================ */

  /* 상자 🔑 열쇠 즉시 열기 확인 시트 — v1.28.66: 상자마다 필요한 열쇠(keyCost 1·1·2·3·5·8)가 다릅니다.
   *  보유 열쇠가 모자라면 부족분만큼 골드로 사서 바로 열 수 있고, 부족하면 '필요 🔑 N / 보유 M' 을 보여 줍니다. */
  /* v1.28.67 — 상자 열기 단일 확인 모달 (잠긴 상자 탭 · 열쇠 배지 탭 · 해금 중 상자 열쇠 버튼 모두 이리로)
   *  · 상자 아트 + 이름 + 해금 시간 · 스킨 확률 · "🔑 열쇠 N개를 사용해서 바로 열까요?" · 보유 M개 → 개봉 후 (M-N)개
   *  · [⏱ 시간 해금 시작] (locked 만 · 다른 상자가 해금 중이면 비활성 + 안내) · [🔑 바로 열기] · [취소]
   *  · 이미 열 준비 완료(ready) 상자는 확인 없이 바로 3단계 개봉 연출로 (onChestTap) */
  askChestKey(i) {
    const sl = chestSlots()[i];
    if (!sl || sl.empty) return false;
    const C = CHEST_TYPES[sl.type] || {};
    let ov = $('#chest-confirm');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'chest-confirm';
      ov.innerHTML = '<div class="overlay-card narrow cc-card">' +
        '<div class="cc-artwrap"><img id="cc-art" class="cc-art" alt="" draggable="false"></div>' +
        '<div class="cc-kicker" id="cc-kicker">상자 · 확인</div>' +
        '<h2 id="cc-title">상자</h2>' +
        '<p class="cc-meta" id="cc-meta"></p>' +
        '<p class="cc-note" id="cc-note"></p>' +
        '<div class="cc-flow" id="cc-flow"></div>' +
        '<div class="cc-cost"><span>필요 / 보유</span><b id="cc-keys">0</b></div>' +
        '<div class="cc-guide" id="cc-guide"></div>' +
        '<div class="ov-btns cc-btns">' +
          '<button id="cc-timer" class="cc-timer-btn" type="button">⏱ 시간 해금 시작</button>' +
          '<button id="cc-ok" class="primary-btn small">🔑 바로 열기</button>' +
          '<button id="cc-cancel" class="ghost-btn">취소</button>' +
        '</div>' +
        '<p class="cc-hint" id="cc-hint"></p>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('#cc-cancel').addEventListener('click', () => { this.game.sfx.ui(); ov.classList.add('hidden'); });
      ov.addEventListener('click', (e) => { if (e.target === ov) ov.classList.add('hidden'); });
      ov.querySelector('#cc-ok').addEventListener('click', () => {
        const idx = Number(ov.dataset.slot);
        this._chestKeyOpen(idx, ov);
      });
      /* v1.28.67 — ⏱ 시간 해금 시작: 확인 모달에서만 시작 (다른 상자가 해금 중이면 비활성) */
      ov.querySelector('#cc-timer').addEventListener('click', () => {
        const idx = Number(ov.dataset.slot);
        const r = startChestUnlock(idx);
        if (r.ok) {
          this.game.sfx.buy();
          const s2 = chestSlots()[idx];
          toast((s2 && s2.def ? s2.def.name : '상자') + ' 시간 해금 시작! (' + fmtTime(r.unlockSec) + ')');
          ov.classList.add('hidden');
          this.renderChests();
          if (this._kcOpen) this.renderKeyChest();
        } else if (r.reason === 'busy') {
          this.game.sfx.ui();
          toast('이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요');
        } else {
          ov.classList.add('hidden');
          this.renderChests();
        }
      });
    }
    ov.dataset.slot = String(i);
    const kc = keysCount();
    const need = sl.keyCost || 1;
    const short = Math.max(0, need - kc);
    /* v1.28.70 — 골드(🪙)로 열쇠를 사는 길 폐지: 부족하면 열쇠 획득처만 안내하고 열쇠로만 열 수 있습니다 */
    const canBuy = false;
    const fmtLong = (sec) => (sec >= 3600 ? ((sec / 3600) + '시간') : (sec >= 60 ? ((sec / 60) + '분') : (sec + '초')));
    const art = ov.querySelector('#cc-art');
    if (art) { art.src = sl.def.img || ''; art.alt = sl.def.name || ''; }
    ov.querySelector('#cc-kicker').textContent = sl.state === 'locked' ? '상자 · 시간 해금 또는 🔑 열쇠로 바로 열기' : '상자 · 🔑 열쇠로 바로 열기';
    ov.querySelector('#cc-title').textContent = sl.def.name + (sl.state === 'unlocking' ? ' · ' + fmtTime(sl.remain) + ' 남음' : (sl.state === 'locked' ? ' · 잠김' : ' · 열 준비 완료'));
    const chance = C.skinChance != null ? Math.round(C.skinChance * (C.skinChance <= 1 ? 100 : 1)) : 0;
    ov.querySelector('#cc-meta').textContent = '⏱ ' + fmtLong(C.unlockSec || 0) + ' 해금 · 스킨 등장 ' + chance + '%';
    ov.querySelector('#cc-note').textContent = '🔑 열쇠 ' + need + '개를 사용해서 바로 열까요?' +
      (short > 0 ? (' · 열쇠가 ' + short + '개 부족해요 — ' + KEY_SOURCES_TEXT) : '');
    ov.querySelector('#cc-flow').textContent = kc >= need ? ('보유 ' + kc + '개 → 개봉 후 ' + (kc - need) + '개') : ('보유 ' + kc + '개 → 열쇠 ' + short + '개 부족');
    ov.querySelector('#cc-keys').textContent = '필요 🔑 ' + need + ' / 보유 ' + kc;
    const guideEl = ov.querySelector('#cc-guide');
    if (guideEl) guideEl.innerHTML = '<b>🔑 열쇠 획득 방법</b> · ' + KEY_SOURCES_TEXT + ' <i>(골드 구매 불가)</i>';
    const timerBtn = ov.querySelector('#cc-timer');
    const otherUnl = (save.chests && save.chests.unlocking >= 0 && save.chests.unlocking !== i) ? save.chests.unlocking : -1;
    const busy = otherUnl >= 0;
    const hintEl = ov.querySelector('#cc-hint');
    if (sl.state === 'locked') {
      timerBtn.style.display = '';
      timerBtn.disabled = busy;
      timerBtn.textContent = busy ? '⏱ 이미 다른 상자 해금 중이에요' : ('⏱ 시간 해금 시작 (' + fmtLong(C.unlockSec || 0) + ')');
      if (busy) { hintEl.textContent = '이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요'; hintEl.style.display = ''; }
      else { hintEl.textContent = ''; hintEl.style.display = 'none'; }
    } else {
      timerBtn.style.display = 'none';
      hintEl.textContent = '';
      hintEl.style.display = 'none';
    }
    const okBtn = ov.querySelector('#cc-ok');
    okBtn.disabled = short > 0;
    okBtn.textContent = short === 0
      ? ('🔑 바로 열기 (열쇠 ' + need + '개 · 보유 ' + kc + ')')
      : ('열쇠 부족 — 필요 🔑 ' + need + ' / 보유 ' + kc);
    ov.classList.remove('hidden');
    return true;
  }

  /* 확인 시트 OK → 열쇠 꽂아 즉시 열기 → 3단계 개봉 연출 (v1.28.70 — 골드로 열쇠를 사는 길 없음) */
  _chestKeyOpen(idx, ov) {
    const g = this.game;
    const sl = chestSlots()[idx];
    if (!sl || sl.empty) return { ok: false, reason: 'empty' };
    const need = sl.keyCost || 1;
    if (keysCount() < need) {
      g.sfx.ui();
      toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + need + ' / 보유 ' + keysCount() + ' — 열쇠 획득 방법을 확인하세요');
      return { ok: false, reason: 'key', need, have: keysCount() };
    }
    const r = openChestSlot(idx, { instant: true });
    if (ov) ov.classList.add('hidden');
    if (r.ok) {
      /* 보상 모달(#chestopen, #app 안)이 열쇠 시트(body 레이어)에 가리지 않게 시트를 잠시 숨김 */
      const sheet = $('#keychest');
      if (sheet) sheet.classList.add('hidden');
      this.showChestReward(r);
      this._afterChestReward();
    } else if (r.reason === 'key') {
      g.sfx.ui(); toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + (r.need || need) + ' / 보유 ' + (r.have != null ? r.have : keysCount()));
    } else if (r.reason === 'empty') this.renderChests();
    return r;
  }

  /* 🛒 상점 시트 (v1.29.24 — 100vw × 100dvh 엣지투엣지 완전 풀스크린)
   *   ⓪ 상단 고정 헤더(🛒 상점 · 닫기 ✕) + 배너(assets/shop-banner-ref.webp) + 보유 열쇠·골드·획득 방법 ›
   *   ① 상위 3등급 상자(4·5·6등급) 🔑 즉시 구매·개봉(10/25/40개 · 스킨 100% 확정) — 등급별 발광 후광·별가루 + 확률 보기 ›
   *   ② 오늘의 상점 6칸 — 3열 × 2줄 · 일반 파츠 500G · 스킬 조각 ×2 350G / ×4 600G · 상위(에픽 🔑15 / 전설 🔑35) 1칸
   *   ③ 내 상자 4칸(로비 4칸과 동일 상태) + 출석 · 🔑 열쇠는 골드 구매 불가(안내만) */
  openKeyChest() {
    let ov = $('#keychest');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'keychest';
      ov.innerHTML = '<div class="overlay-card kc-card">' +
        '<div class="kc-head"><div class="kc-head-tx"><div class="kc-kicker">🛒 상점</div><h2>상점</h2></div><button class="kc-close" aria-label="닫기">✕</button></div>' +
        '<div class="kc-banner" id="kc-banner">' +
          '<img id="kc-banner-img" src="assets/shop-banner-ref.webp" alt="지금이 바로! 성장의 기회! 다양한 아이템을 만나보세요!" draggable="false" />' +
        '</div>' +
        '<div class="kc-wallet">' +
          '<div class="kc-w"><span>보유 열쇠</span><b>🔑 <i id="kc-keys">0</i></b></div>' +
          '<div class="kc-w"><span>골드</span><b>🪙 <i id="kc-coins">0</i></b></div>' +
          '<button id="kc-guide-btn" class="kc-guide-btn" type="button">획득 방법 ›</button>' +
        '</div>' +
        '<section class="kc-sec kc-shop-top" aria-label="상위 3등급 상자 · 열쇠로 바로 열기">' +
          '<div class="kc-sec-head kc-sec-head-row"><div class="kc-sec-title"><b>🏆 상위 3등급 상자 · 열쇠로 바로 열기</b><small>기존 확률 구간 그대로 · 열쇠는 골드로 살 수 없어요</small></div><button id="kc-odds-btn" class="kc-odds-btn" type="button">확률 보기 ›</button></div>' +
          '<div id="kc-shop-chests" class="kc-shop-chests"></div>' +
        '</section>' +
        '<section class="kc-sec kc-daily" aria-label="오늘의 상점">' +
          '<div class="kc-sec-head kc-sec-head-row"><div class="kc-sec-title"><b>📅 오늘의 상점</b><small id="kc-daily-date">매일 자정 갱신 · 골드 / 🔑</small></div>' +
            '<span id="kc-daily-cd" class="kcd-cd" aria-live="off">⏱ 갱신까지 --:--:--</span></div>' +
          '<div id="kc-daily-grid" class="kc-daily-grid"></div>' +
        '</section>' +
        '<section class="kc-sec kc-mine" aria-label="내 상자 4칸">' +
          '<div class="kc-sec-head"><b>🎁 내 상자 4칸</b><small>시합 승리로 획득 · 탭해서 열기</small></div>' +
          '<div id="kc-chests" class="kc-chests"></div>' +
        '</section>' +
        '<div id="kc-attend" class="kc-attend"></div>' +
        '<p class="kc-note">상자마다 필요한 🔑 열쇠가 달라요 — 일반 1 · 레어 1 · 에픽 2 · 마스터 3 · 선수 5 · 레전드 8개. 열쇠를 꽂으면 잠금 시간을 기다리지 않고 바로 열립니다 · <b>열쇠는 골드로 살 수 없고 플레이 보상으로만 얻어요</b></p>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('.kc-close').addEventListener('click', () => { this.game.sfx.ui(); this.closeKeyChest(); });
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeKeyChest(); });
      ov.querySelector('#kc-guide-btn').addEventListener('click', () => { this.game.sfx.ui(); this.openShopGuide(); });
      ov.querySelector('#kc-odds-btn').addEventListener('click', () => { this.game.sfx.ui(); this.openOddsSheet(); });
      ov.querySelector('#kc-attend').addEventListener('click', (e) => {
        const b = e.target.closest('[data-att-claim]');
        if (b) { this.game.sfx.unlock(); this.claimAttendanceTap(b.dataset.attClaim, b); }
      });
      const kcMineBox = ov.querySelector('#kc-chests');
      kcMineBox.addEventListener('click', (e) => {
        const kb = e.target.closest('[data-kc-key]');
        if (kb) { this.game.sfx.unlock(); this.askChestKey(Number(kb.dataset.kcKey)); return; }
        const card = e.target.closest('[data-kc-slot]');
        if (card) { this.game.sfx.unlock(); this.onChestTap(Number(card.dataset.kcSlot)); this.renderKeyChest(); }
      });
      /* v1.29.24 — 접근성 3차: 키보드 Enter/Space 로 내 상자 카드 열기 */
      kcMineBox.addEventListener('keydown', (e) => {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        const card = e.target.closest('[data-kc-slot]');
        if (!card) return;
        e.preventDefault();
        this.game.sfx.unlock(); this.onChestTap(Number(card.dataset.kcSlot)); this.renderKeyChest();
      });
      /* v1.28.91 — ① 상위 3등급 상자 즉시 구매·개봉 */
      const kcShopTop = ov.querySelector('#kc-shop-chests');
      kcShopTop.addEventListener('click', (e) => {
        const b = e.target.closest('[data-shop-chest]');
        if (b) this.shopChestTap(b.dataset.shopChest);
      });
      /* v1.29.24 — 접근성 3차: 키보드 Enter/Space 로 상점 상자 카드 열기 */
      kcShopTop.addEventListener('keydown', (e) => {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        const b = e.target.closest('[data-shop-chest]');
        if (!b) return;
        e.preventDefault();
        this.shopChestTap(b.dataset.shopChest);
      });
      /* v1.29.24 — ② 오늘의 상점 6칸 구매(일반·조각 = 골드 / 에픽·전설 파츠 = 🔑 열쇠) */
      ov.querySelector('#kc-daily-grid').addEventListener('click', (e) => {
        const b = e.target.closest('[data-daily-buy]');
        if (!b) return;
        const idx = Number(b.dataset.dailyBuy);
        /* v1.29.24 — 상점 파츠는 바로 차감·구매하지 않고 '내 라켓 + 이 파츠' 3D 미리보기 모달을 먼저 띄웁니다
         *  (사용자: "상점에서 바로 구매 되는게 아니라 내파츠랑 미리 조합해볼수있게 3D화면뜨고 사게 하는거 어때?") */
        const day = dailyShopOffers();
        const off = day.offers[idx];
        if (off && off.kind === 'part' && !pieceOwned(off.pieceId) && this.openShopTryOn(idx)) return;
        this.dailyShopBuy(idx);
      });
    }
    this._kcOpen = true;
    ov.classList.remove('hidden');
    this.renderKeyChest();
    /* v1.29.24 — 자정 넘김 감시 시작(출석·상점 모달 공통) */
    this._ensureMidTimer();
    /* v1.28.91 — 오늘의 상점 자정 갱신 카운트다운(1초마다) */
    if (this._shopCdTimer) { clearInterval(this._shopCdTimer); this._shopCdTimer = null; }
    this._shopCdTimer = setInterval(() => { if (this._kcOpen) this._tickShopCountdown(); else { clearInterval(this._shopCdTimer); this._shopCdTimer = null; } }, 1000);
    this.game.sfx.ui();
  }
  /* v1.28.91 — 오늘의 상점 갱신 카운트다운: 다음 KST 자정(00:00)까지 남은 시간 HH:MM:SS */
  _tickShopCountdown() {
    const e = document.getElementById('kc-daily-cd');
    /* v1.29.24 — 상점을 열어 둔 채 자정을 넘겨도 즉시 새 날짜로 갱신 + 짧은 토스트 */
    try { this._checkMidnight('shopTick'); } catch (er) { /* 무시 */ }
    if (!e) return null;
    const DAY = 86400000;
    const kst = Date.now() + 9 * 3600 * 1000;
    const rem = Math.max(0, DAY - (kst % DAY));
    const s = Math.floor(rem / 1000);
    const hh = String(Math.floor(s / 3600)).padStart(2, '0');
    const mm = String(Math.floor((s % 3600) / 60)).padStart(2, '0');
    const ss = String(s % 60).padStart(2, '0');
    const txt = '⏱ 갱신까지 ' + hh + ':' + mm + ':' + ss;
    e.textContent = txt;
    return txt;
  }
  /* v1.29.24 — KST 자정 넘김: 열려 있는 상점·출석(혜택·열쇠 안내) 모달을 즉시 새 날짜로 갱신하고 짧은 토스트 안내 */
  _todayKst() {
    try { const a = attendanceState(); return (a && a.today) || ''; } catch (e) { return ''; }
  }
  _ensureMidTimer() {
    if (this._midTimer) return this._midTimer;
    this._daySeen = this._todayKst() || this._daySeen;
    this._midTimer = setInterval(() => {
      if (!(this._kcOpen || this._bnOpen || this._kiOpen)) { clearInterval(this._midTimer); this._midTimer = null; return; }
      this._checkMidnight('tick');
    }, 1000);
    return this._midTimer;
  }
  _stopMidTimerIfIdle() {
    if (this._kcOpen || this._bnOpen || this._kiOpen) return false;
    if (this._midTimer) { clearInterval(this._midTimer); this._midTimer = null; }
    return true;
  }
  _checkMidnight(why) {
    const today = this._todayKst();
    if (!today) return false;
    if (!this._daySeen) { this._daySeen = today; return false; }
    if (this._daySeen === today) return false;
    if (this._midBusy) return false;
    this._midBusy = true;
    this._daySeen = today;
    let refreshed = false;
    try {
      /* v1.29.24 — 새 날 첫 접속 출석일 +1(월 바뀌면 새 달력)을 먼저 반영한 뒤 열려 있는 모달을 다시 그립니다 */
      try { attendanceTick(); } catch (e) { /* 무시 */ }
      /* v1.29.24 — 모달을 안 연 로비에서도 자정 넘김 즉시: 상자 대기 타이머·출석/전술/연승 칩·혜택 배지·상단 지갑을 새 날 기준으로 다시 맞춥니다 */
      try { chestsTick(); } catch (e) { /* 무시 */ }
      try { this.renderChests(); } catch (e) { /* 무시 */ }
      try { this.renderAttendanceStrip(); } catch (e) { /* 무시 */ }
      try { this.renderStreakBadge(); } catch (e) { /* 무시 */ }
      try { if (this.game && this.game.challengeState) this.renderTacticStrip(this.game.challengeState()); } catch (e) { /* 무시 */ }
      try { this._updateBenefitBadge(); } catch (e) { /* 무시 */ }
      try { this._shopDay = ''; } catch (e) { /* 무시 */ }
      if (this._kcOpen) { try { this.renderKeyChest(); this._updateShopWallet(); } catch (e) { /* 무시 */ } refreshed = true; }
      if (this._bnOpen) { try { this.renderBenefit(); } catch (e) { /* 무시 */ } refreshed = true; }
      if (this._kiOpen) { try { this.renderKeyInfo(); } catch (e) { /* 무시 */ } refreshed = true; }
      if (this._chOpen) { try { this.renderChallengeSheet(); } catch (e) { /* 무시 */ } refreshed = true; }
      try { const cc = document.getElementById('chest-confirm'); if (cc && !cc.classList.contains('hidden') && cc.dataset.slot != null) this.askChestKey(Number(cc.dataset.slot)); } catch (e) { /* 무시 */ }
      try { this._updateTopBar(); } catch (e) { /* 무시 */ }
      refreshed = true;
      if (refreshed) { try { toast('🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요'); } catch (e) { /* 무시 */ } }
      return true;
    } finally { this._midBusy = false; }
  }
  /* v1.29.24 — 탭 복귀·포커스·온라인 복귀 시 상자 대기 타이머·상점 카운트다운을 즉시 정확한 남은 시간으로 재동기화 */
  resyncTimers(reason) {
    const out = { reason: reason || '', chests: false, shop: null, shopDay: '', dayRolled: false };
    try {
      if (save && save.chests) {
        chestsTick();
        const sig = save.chests.slots.map((c) => (c ? c.state + ':' + (c.state === 'unlocking' ? Math.max(0, Math.ceil((c.endsAt - Date.now()) / 1000)) : '') : '-')).join(',');
        this._mt = 0;
        if (sig !== this._chestSig) {
          const before = this._chestSig || '';
          this._chestSig = sig;
          this.renderChests();
          if (before && sig.indexOf('ready') >= 0 && before.indexOf('ready') < 0) toast('상자 잠금 해제 완료! 탭해서 열어요');
        }
        out.chests = true;
      }
    } catch (e) { /* 무시 */ }
    try {
      if (this._kcOpen) {
        if (this._shopCdTimer) { clearInterval(this._shopCdTimer); this._shopCdTimer = null; }
        this._shopCdTimer = setInterval(() => { if (this._kcOpen) this._tickShopCountdown(); else { clearInterval(this._shopCdTimer); this._shopCdTimer = null; } }, 1000);
        const day = dailyShopOffers();
        out.shopDay = day.date;
        if (this._shopDay && this._shopDay !== day.date) { this._shopDay = day.date; out.dayRolled = true; this.renderDailyShop(); this.renderShopChests(); }
        else this._shopDay = day.date;
        out.shop = this._tickShopCountdown();
      }
      /* v1.29.24 — 상점뿐 아니라 출석(혜택·열쇠 안내) 모달이 열려 있어도 자정 넘김을 즉시 갱신 + 토스트 */
      if (this._checkMidnight('resync')) { out.rolled = true; if (this._kcOpen) out.dayRolled = true; }
    } catch (e) { /* 무시 */ }
    /* 상자 확인 모달이 열려 있으면 남은 시간·열쇠 표기를 최신으로 */
    try {
      const cc = document.getElementById('chest-confirm');
      if (cc && !cc.classList.contains('hidden') && cc.dataset.slot != null) this.askChestKey(Number(cc.dataset.slot));
    } catch (e) { /* 무시 */ }
    return out;
  }
  /* v1.28.91 — 🛒 상점 ① 상위 3등급 상자(4등급 에픽 10🔑 · 5등급 전설 25🔑 · 6등급 히든 40🔑) — 카드 안팎 발광 후광 + 떠오르는 별가루 */
  renderShopChests() {
    const box = $('#kc-shop-chests');
    if (!box) return;
    const kc = keysCount();
    /* v1.28.91 — 등급별 발광 테마: 4등급 에픽 보라 · 5등급 전설 골드(+왕관) · 6등급 히든 시안-화이트 */
    const GRADE_THEME = {
      master: { cls: 'gr-epic', label: '◆ 4등급 · 에픽', crown: false },
      /* v1.28.91 — 5등급 전설 카드: 초록 선수 상자 그림 → 기존 chest-pro.png 를 황금빛으로 틴트한 chest-pro-gold.png 로 교체 */
      pro: { cls: 'gr-legend', label: '♛ 5등급 · 전설', crown: true, art: 'assets/chests/chest-pro-gold.png' },
      legend: { cls: 'gr-hidden', label: '✦ 6등급 · 히든', crown: false },
    };
    const STAR_POS = [[10, 26], [84, 20], [22, 80], [72, 86], [50, 6]];
    let h = '';
    SHOP_CHEST_IDS.forEach((id) => {
      const t = CHEST_TYPES[id];
      const cost = SHOP_CHEST_KEYS[id] || 0;
      const ok = kc >= cost;
      const chance = Math.round((t.skinChance || 0) * 100);
      const gt = GRADE_THEME[id] || { cls: '', label: '', crown: false };
      let stars = '';
      for (let i = 0; i < STAR_POS.length; i++) {
        stars += '<i style="--sx:' + STAR_POS[i][0] + '%;--sy:' + STAR_POS[i][1] + '%;--sd:' + (i * 0.42).toFixed(2) + 's;--ss:' + (3 + (i % 3)) + 'px"></i>';
      }
      const ariaShop = gt.label + ' ' + t.name + ' · 스킨 등장 ' + chance + '% · 🔑 ' + cost + ' 필요 · 보유 🔑 ' + kc + ' · ' + (ok ? '열쇠로 열기' : '열쇠 부족');
      h += '<div class="kcc-shop ' + gt.cls + ' chest-' + id + (ok ? '' : ' poor') + '" data-shop-chest="' + id + '" role="button" tabindex="0" aria-label="' + ariaShop + '" style="--cc:' + t.color + ';--ce:' + t.edge + '">' +
        '<i class="kcs-halo" aria-hidden="true"></i>' +
        '<span class="kcs-stars" aria-hidden="true">' + stars + '</span>' +
        '<em class="kcs-grade">' + (gt.crown ? '<i class="kcs-crown" aria-hidden="true">👑</i>' : '') + gt.label + '</em>' +
        '<span class="kcs-art"><img src="' + (gt.art || t.img || '') + '" alt="' + t.name + '" draggable="false"></span>' +
        '<b class="kcs-name">' + t.name + '</b>' +
        '<span class="kcs-meta">스킨 등장 ' + chance + '%</span>' +
        '<span class="kcs-buy' + (ok ? ' ok' : ' poor') + '">🔑 ' + cost + ' 필요</span>' +
        '<span class="kcs-have">보유 🔑 ' + kc + '</span>' +
        '</div>';
    });
    box.innerHTML = h;
  }
  /* v1.28.91 — 🛒 상점 ① 상자 탭 → 🔑 열쇠 차감 → 기존 3단계 개봉 연출(showChestReward) */
  shopChestTap(id) {
    const g = this.game;
    if (this._co) return { ok: false, reason: 'busy' };   /* v1.29.24 — 개봉 모달 중복 열기 차단 */
    const cost = SHOP_CHEST_KEYS[id] || 0;
    if (!cost || !CHEST_TYPES[id]) return { ok: false, reason: 'type' };
    const kc = keysCount();
    if (kc < cost) {
      g.sfx.ui();
      toast('🔑 열쇠가 부족해요 · ' + CHEST_TYPES[id].name + ' 필요 🔑 ' + cost + ' / 보유 ' + kc);
      return { ok: false, reason: 'key', need: cost, have: kc };
    }
    g.sfx.unlock();
    const r = shopOpenChest(id);
    if (!r.ok) {
      if (r.reason === 'key') toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + cost + ' / 보유 ' + keysCount());
      return r;
    }
    const sheet = $('#keychest');
    if (sheet) sheet.classList.add('hidden');
    this.showChestReward(r);
    this._afterChestReward();
    this.renderShopChests();
    this.renderDailyShop();
    return r;
  }
  /* v1.29.24 — 🛒 상점 ② 오늘의 상점 6칸 (3열 × 2줄 · KST 자정 갱신)
   *   일반 파츠 500G · 스킬 조각 ×2 350G / ×4 600G = 골드(🪙 노란 알약)
   *   상위 파츠(에픽 🔑15 · 전설 🔑35) 1칸 = 열쇠(🔑 시안/보라 알약 · 골드 구매 불가) */
  renderDailyShop() {
    const grid = $('#kc-daily-grid');
    if (!grid) return;
    const day = dailyShopOffers();
    const dlab = $('#kc-daily-date');
    if (dlab) dlab.textContent = day.date + ' 기준 · 매일 자정 갱신 · 골드 / 🔑';
    this._shopDay = day.date;   /* v1.29.24 — 자정 넘김 감지용(복귀 시 자동 재렌더) */
    this._tickShopCountdown();
    const coins = save.coins || 0;
    const kc = keysCount();
    /* v1.28.91 — HOT 빨간 배지: 스킬 조각 대표 1칸(없으면 첫 칸) */
    let hotAt = day.offers.findIndex((o) => o.kind === 'shards');
    if (hotAt < 0) hotAt = 0;
    let h = '';
    day.offers.forEach((o, i) => {
      const hot = i === hotAt ? '<em class="kcd-hot">HOT</em>' : '';
      if (o.kind === 'part') {
        const pi = pieceById(o.pieceId) || {};
        const owned = pieceOwned(o.pieceId);
        const gd = SKIN_GRADE_BY_KEY[pi.rarity || 'n'] || SKIN_GRADE_BY_KEY.n;
        const isKey = o.currency === 'key';
        const ok = !owned && (isKey ? kc >= o.price : coins >= o.price);
        const priceTxt = owned ? '보유 중' : (isKey ? ('🔑 ' + o.price) : ('🪙 ' + o.price.toLocaleString()));
        const ariaDaily = '오늘의 상점 ' + (pi.name || o.pieceId) + ' ' + gd.name + ' 파츠 · ' + priceTxt;
        h += '<button type="button" class="kcd-cell skin part' + (owned ? ' owned' : (ok ? '' : ' poor')) + (isKey ? ' cur-key' : '') + '" data-daily-buy="' + i + '" data-currency="' + (isKey ? 'key' : 'coin') + '" data-piece="' + o.pieceId + '" data-price="' + o.price + '" data-rarity="' + (pi.rarity || 'n') + '" aria-label="' + ariaDaily + '" style="--gc:' + gd.color + ';--sc:' + (pi.color || '#9aa6b0') + ';--sc2:' + (pi.color2 || '#c7d3dd') + '">' + hot +
          '<span class="kcd-ico' + (pi.part ? ' kcd-ico3d' : '') + '" aria-hidden="true" data-part="' + (pi.part || '') + '">' + (pi.part ? partIconImg(pi.part, pi.skin || pi.skinId || null) : (pi.icon || '🏸')) + '</span>' +
          '<em class="kcd-grade">' + gd.name + ' 파츠 1개</em>' +
          '<b class="kcd-name">' + (pi.name || o.pieceId) + '</b>' +
          '<span class="kcd-price' + (isKey ? ' cur-key' : '') + '">' + priceTxt + '</span>' +
          '</button>';
      } else if (o.kind === 'skin') {
        const sk = skinById(o.skinId) || {};
        const owned = skinOwned(o.skinId);
        const gd = SKIN_GRADE_BY_KEY[sk.rarity || 'n'] || SKIN_GRADE_BY_KEY.n;
        const ok = !owned && coins >= o.price;
        const ariaSkin = '오늘의 상점 ' + (sk.name || o.skinId) + ' ' + gd.name + ' 스킨 · ' + (owned ? '보유 중' : ('🪙 ' + o.price.toLocaleString()));
        h += '<button type="button" class="kcd-cell skin' + (owned ? ' owned' : (ok ? '' : ' poor')) + '" data-daily-buy="' + i + '" data-currency="coin" data-price="' + o.price + '" aria-label="' + ariaSkin + '" style="--gc:' + gd.color + ';--sc:' + (sk.color || '#9aa6b0') + ';--sc2:' + (sk.color2 || '#c7d3dd') + '">' + hot +
          '<span class="kcd-ico" aria-hidden="true">' + (sk.emoji || '🏸') + '</span>' +
          '<em class="kcd-grade">' + gd.name + ' 스킨</em>' +
          '<b class="kcd-name">' + (sk.name || o.skinId) + '</b>' +
          '<span class="kcd-price">' + (owned ? '보유 중' : ('🪙 ' + o.price.toLocaleString())) + '</span>' +
          '</button>';
      } else if (o.kind === 'shards') {
        const sk = SKILLS.find((x) => x.id === o.skillId) || { name: o.skillId, icon: '🧩' };
        const ok = coins >= o.price;
        const ariaSh = '오늘의 상점 ' + (sk.name || o.skillId) + ' 조각 ×' + o.n + ' · 🪙 ' + o.price.toLocaleString();
        h += '<button type="button" class="kcd-cell shards' + (ok ? '' : ' poor') + '" data-daily-buy="' + i + '" data-currency="coin" data-price="' + o.price + '" data-shards="' + o.n + '" aria-label="' + ariaSh + '">' + hot +
          '<span class="kcd-ico" aria-hidden="true">' + (sk.icon || '🧩') + '</span>' +
          '<em class="kcd-grade">스킬 조각</em>' +
          '<b class="kcd-name">' + sk.name + ' 조각 ×' + o.n + '</b>' +
          '<span class="kcd-price">🪙 ' + o.price.toLocaleString() + '</span>' +
          '</button>';
      }
    });
    grid.innerHTML = h;
  }
  /* v1.29.24 — 🛒 상점 ② 칸 구매 — 골드는 🪙 차감, 에픽/전설 파츠는 🔑 열쇠 차감 + 스파클 획득 피드백 */
  /* ============================================================
   * v1.29.24 — 🛒 상점 파츠 3D 미리 입어보기 모달 (#shop-tryon)
   *   · 내 현재 장착 라켓(racket()) + 상점 파츠 1개 → 3D 엔진(viewer.openTryOn)으로 즉시 표시
   *   · 360° 회전(드래그) · 스매시 테스트 · 현재 대비 스탯 변화(스매시/이속/체력) · 가격 · [구매하기]/[닫기]
   *   · 잔액 부족 → 구매 버튼 비활성 + 안내 · 구매 성공 → [바로 장착] 버튼으로 전환
   * ============================================================ */
  _ensureShopTryOn() {
    let ov = document.getElementById('shop-tryon');
    if (ov) return ov;
    ov = el('div', 'overlay hidden');
    ov.id = 'shop-tryon';
    ov.setAttribute('role', 'dialog');
    ov.setAttribute('aria-modal', 'true');
    ov.setAttribute('aria-labelledby', 'sty-title');
    ov.innerHTML =
      '<div class="overlay-card sty-card">' +
        '<button type="button" class="sty-x" id="sty-x" aria-label="닫기">✕</button>' +
        '<div class="sty-head">' +
          '<span class="sty-kicker" id="sty-kicker">🔍 3D 미리 입어보기</span>' +
          '<h2 id="sty-title">파츠</h2>' +
          '<p class="sty-sub" id="sty-sub"></p>' +
        '</div>' +
        '<div class="sty-stage" id="sty-stage">' +
          '<div class="sty-cv" id="sty-cv"><canvas class="rk3d__cv" aria-label="3D 라켓 미리보기"></canvas></div>' +
          '<span class="sty-hint" id="sty-hint">👆 드래그로 360° 회전</span>' +
          '<button type="button" class="sty-smash" id="sty-smash">🏸 스매시 테스트</button>' +
          '<button type="button" class="sty-reset" id="sty-reset">↺ 시점</button>' +
        '</div>' +
        '<div class="sty-stats" id="sty-stats"></div>' +
        '<div class="sty-buyrow"><span class="sty-price" id="sty-price"></span><span class="sty-note" id="sty-note"></span></div>' +
        '<div class="sty-btns"><button type="button" class="sty-buy" id="sty-buy">구매하기</button><button type="button" class="ghost-btn" id="sty-close">닫기</button></div>' +
      '</div>';
    document.body.appendChild(ov);
    const ui = this;
    ov.addEventListener('click', (e) => { if (e.target === ov) ui.closeShopTryOn(); });
    const bx = ov.querySelector('#sty-x'); if (bx) bx.addEventListener('click', () => { ui.game.sfx.ui(); ui.closeShopTryOn(); });
    const bc = ov.querySelector('#sty-close'); if (bc) bc.addEventListener('click', () => { ui.game.sfx.ui(); ui.closeShopTryOn(); });
    const bs = ov.querySelector('#sty-smash'); if (bs) bs.addEventListener('click', () => ui.shopTryOnSmash());
    const br = ov.querySelector('#sty-reset'); if (br) br.addEventListener('click', () => { const vw = ui.viewer || (ui.game && ui.game.viewer); if (vw && vw.tryOnReset) vw.tryOnReset(); ui.game.sfx.ui(); });
    const bb = ov.querySelector('#sty-buy'); if (bb) bb.addEventListener('click', () => ui.shopTryOnBuy());
    return ov;
  }
  /* 현재 장착 라켓 + 상점 파츠 1개 합성 cfg */
  _shopTryOnCfg(pi) {
    const cur = racket() || {};
    const cfg = Object.assign({}, cur);
    const sc = (pi.skin && pi.skin.cfg) || {};
    cfg[pi.part] = pi.value;
    if (pi.part === 'string' && sc.stencil != null) cfg.stencil = sc.stencil;
    if (pi.part === 'grip' && sc.charm != null) cfg.charm = sc.charm;
    if (pi.part === 'body' && sc.effect != null) cfg.effect = sc.effect;
    return cfg;
  }
  openShopTryOn(i) {
    const day = dailyShopOffers();
    const o = day.offers[i | 0];
    if (!o || o.kind !== 'part') return false;
    const pi = pieceById(o.pieceId);
    if (!pi) return false;
    const g = this.game;
    const ov = this._ensureShopTryOn();
    const curCfg = racket() || {};
    const tryCfg = this._shopTryOnCfg(pi);
    this._tryOn = { i: i | 0, offer: o, pieceId: o.pieceId, bought: false, curCfg, tryCfg, mounted: false };
    this._tryOnRender();
    ov.classList.remove('hidden');
    const vw = this.viewer || (this.game && this.game.viewer);
    const mount = () => {
      const st = this._tryOn;
      if (!st || ov.classList.contains('hidden')) return;
      const host = document.getElementById('sty-cv');
      if (host && vw && vw.openTryOn) {
        /* 엔진 dispose 가 캔버스를 제거하므로 열 때마다 .rk3d__cv 를 보장 */
        const oldCv = host.querySelector('.rk3d__cv');
        if (!oldCv || oldCv.width === 0 || oldCv.height === 0) {
          if (oldCv && oldCv.parentNode) oldCv.parentNode.removeChild(oldCv);
          const c = document.createElement('canvas');
          c.className = 'rk3d__cv'; c.setAttribute('aria-label', '3D 라켓 미리보기');
          host.appendChild(c);
        }
        let r = null;
        try { r = vw.openTryOn(host, { cfg: st.tryCfg }); } catch (e) { r = null; }
        st.mounted = !!r;
      }
    };
    if (this._tryOnRaf) { try { cancelAnimationFrame(this._tryOnRaf); } catch (e) { /* 무시 */ } }
    this._tryOnRaf = requestAnimationFrame(() => { this._tryOnRaf = 0; mount(); });
    g.sfx.ui();
    return true;
  }
  _tryOnRender() {
    const st = this._tryOn;
    if (!st) return;
    const pi = pieceById(st.pieceId) || {};
    const o = st.offer || {};
    const gd = SKIN_GRADE_BY_KEY[pi.rarity || 'n'] || SKIN_GRADE_BY_KEY.n;
    const isKey = o.currency === 'key';
    const coins = save.coins || 0;
    const kc = keysCount();
    const owned = st.bought || pieceOwned(st.pieceId);
    const have = isKey ? kc : coins;
    const enough = owned || have >= (o.price || 0);
    const setT = (id, txt) => { const e = document.getElementById(id); if (e) e.textContent = txt; };
    setT('sty-kicker', '🔍 3D 미리 입어보기 · 내 라켓 + 이 파츠');
    setT('sty-title', pi.name || '');
    setT('sty-sub', gd.name + ' ' + (pi.label || '파츠') + ' · 지금 장착한 라켓에 끼워 미리 봐요');
    const badges = document.getElementById('sty-stats');
    if (badges) {
      const curB = skinStatBonus(st.curCfg || {});
      const newB = skinStatBonus(st.tryCfg || {});
      const NAME = { smash: '스매시', speed: '이속', stamina: '체력' };
      const keys = ['smash', 'speed', 'stamina'].filter((k) => (curB[k] || 0) > 0 || (newB[k] || 0) > 0);
      const pct = (v) => { const n = Math.round((+v || 0) * 1000) / 10; return (n > 0 ? '+' : '') + n + '%'; };
      let h = '';
      if (!keys.length) h = '<span class="sty-st-none">능력치 변화 없음 · 외형 파츠</span>';
      keys.forEach((k) => {
        const c = curB[k] || 0, n = newB[k] || 0;
        const d = Math.round((n - c) * 1000) / 10;
        const dTxt = d > 0 ? ('▲ +' + d + '%') : (d < 0 ? ('▼ ' + d + '%') : '변화 없음');
        h += '<span class="sty-st' + (d > 0 ? ' up' : (d < 0 ? ' down' : ' same')) + '" data-stat="' + k + '" data-cur="' + Math.round(c * 1000) / 10 + '" data-new="' + Math.round(n * 1000) / 10 + '">' +
          '<em class="sty-st-k">' + NAME[k] + '</em><b class="sty-st-c">' + pct(c) + '</b><i class="sty-st-arrow" aria-hidden="true">→</i><b class="sty-st-n">' + pct(n) + '</b><i class="sty-st-d">' + dTxt + '</i></span>';
      });
      badges.innerHTML = h;
      badges.dataset.cur = JSON.stringify(curB);
      badges.dataset.new = JSON.stringify(newB);
    }
    const priceEl = document.getElementById('sty-price');
    if (priceEl) {
      priceEl.className = 'sty-price' + (isKey ? ' cur-key' : '') + (owned ? ' owned' : '');
      priceEl.textContent = owned ? '✓ 보유 중' : (isKey ? ('🔑 ' + o.price) : ('🪙 ' + (o.price || 0).toLocaleString()));
    }
    let note = '';
    if (!owned && !enough) note = isKey ? ('🔑 열쇠가 부족해요 · 필요 🔑 ' + o.price + ' / 보유 ' + kc) : ('🪙 골드가 부족해요 · 필요 ' + (o.price || 0).toLocaleString() + ' / 보유 ' + coins.toLocaleString());
    if (st.bought) note = '구매 완료! 바로 장착하거나 가방 > 내 파츠에서도 장착할 수 있어요';
    setT('sty-note', note);
    const btn = document.getElementById('sty-buy');
    if (btn) {
      btn.disabled = !owned && !enough;
      btn.className = 'sty-buy' + (st.bought ? ' equip' : '') + (btn.disabled ? ' off' : '');
      btn.textContent = st.bought ? '바로 장착' : (owned ? '이미 보유 중' : '구매하기');
      btn.setAttribute('aria-label', st.bought ? (pi.name || '') + ' 바로 장착' : (pi.name || '') + ' 구매하기 ' + (isKey ? '열쇠 ' + o.price : '골드 ' + o.price));
    }
  }
  shopTryOnSmash() {
    const g = this.game;
    const vw = this.viewer || (this.game && this.game.viewer);
    let ok = false;
    try { ok = !!(vw && vw.tryOnSmash && vw.tryOnSmash()); } catch (e) { ok = false; }
    if (ok) { try { g.sfx.unlock(); } catch (e) { /* 무시 */ } }
    return ok;
  }
  shopTryOnBuy() {
    const st = this._tryOn;
    if (!st) return { ok: false, reason: 'closed' };
    const g = this.game;
    const pi = pieceById(st.pieceId) || {};
    if (st.bought) {
      const r = equipSkinPiece(st.pieceId);
      if (r.ok) {
        g.sfx.buy();
        if (g.applyRacket) g.applyRacket();
        toast('🏸 ' + r.piece.name + ' 장착!' + (r.equippedSkin ? ' (' + r.piece.skinName + ' 4/4 풀세트)' : ''));
        this.refreshMenu();
        this.renderBag();
        this.closeShopTryOn();
      }
      return r;
    }
    const r = this.dailyShopBuy(st.i);
    if (r && r.ok) {
      st.bought = true; st.res = r;
      this._tryOnRender();
    }
    return r;
  }
  closeShopTryOn() {
    const ov = document.getElementById('shop-tryon');
    const vw = this.viewer || (this.game && this.game.viewer);
    if (this._tryOnRaf) { try { cancelAnimationFrame(this._tryOnRaf); } catch (e) { /* 무시 */ } this._tryOnRaf = 0; }
    if (vw && vw.closeTryOn) { try { vw.closeTryOn(); } catch (e) { /* 무시 */ } }
    /* 엔진이 남긴 0×0 캔버스를 비워 다음에 열 때 새 캔버스로 다시 그립니다 */
    { const host = document.getElementById('sty-cv'); if (host) host.innerHTML = ''; }
    if (ov) ov.classList.add('hidden');
    this._tryOn = null;
    return true;
  }
  tryOnState() {
    const st = this._tryOn;
    const ov = document.getElementById('shop-tryon');
    const vw = this.viewer || (this.game && this.game.viewer);
    let v = null;
    try { v = (vw && vw.tryOnState) ? vw.tryOnState() : null; } catch (e) { v = null; }
    if (!st) return { open: !!(ov && !ov.classList.contains('hidden')), active: false, vw: v };
    const btn = document.getElementById('sty-buy');
    const stEl = document.getElementById('sty-stats');
    return {
      open: !!(ov && !ov.classList.contains('hidden')), active: true, i: st.i, pieceId: st.pieceId, bought: !!st.bought, mounted: !!st.mounted,
      title: (document.getElementById('sty-title') || {}).textContent || '', sub: (document.getElementById('sty-sub') || {}).textContent || '',
      price: (document.getElementById('sty-price') || {}).textContent || '', note: (document.getElementById('sty-note') || {}).textContent || '',
      buyLabel: btn ? btn.textContent : '', buyDisabled: !!(btn && btn.disabled),
      stats: stEl ? [...stEl.querySelectorAll('.sty-st')].map((e) => ({ stat: e.dataset.stat, cur: +e.dataset.cur, next: +e.dataset.new, txt: e.textContent })) : [],
      curCfg: Object.assign({}, st.curCfg || {}), tryCfg: Object.assign({}, st.tryCfg || {}),
      coins: save.coins || 0, keys: keysCount(), vw: v,
    };
  }
  dailyShopBuy(i) {
    const g = this.game;
    /* v1.29.24 — 연타(더블탭)로 같은 칸을 두 번 사는 사고 방지: 같은 칸 280ms 쿨다운 */
    {
      const nowT = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      const bk = String(i | 0);
      this._shopBuyAt = this._shopBuyAt || {};
      if (this._shopBuyAt[bk] && nowT - this._shopBuyAt[bk] < 280) return { ok: false, reason: 'busy' };
      this._shopBuyAt[bk] = nowT;
    }
    const cell = document.querySelector('#kc-daily-grid [data-daily-buy="' + (i | 0) + '"]');
    const r = buyDailyOffer(i);
    if (r.ok) {
      g.sfx.unlock();
      if (r.kind === 'part') {
        if (r.currency === 'key') {
          try { this.fxKeySpark(cell, { keysFrom: r.keysBefore, keysTo: r.keys }); } catch (e) { /* 무시 */ }
          toast('🔑 ' + r.name + ' 파츠 확정 획득! 🔑 -' + r.price + (r.fullSet ? ' 🏆 4/4 풀세트 완성!' : '') + ' 🎒 가방에서 1탭 장착!');
        } else {
          toast('🛒 ' + r.name + ' 파츠 구매 완료!' + (r.fullSet ? ' 🏆 4/4 풀세트 완성!' : '') + ' 🎒 가방에서 1탭 장착!');
        }
      } else if (r.kind === 'skin') toast('🛒 ' + r.name + ' 스킨 구매 완료! 🎒 가방에서 장착할 수 있어요');
      else toast('🛒 ' + r.name + ' 조각 +' + r.n + '장 구매 완료!');
      this.renderDailyShop();
      this._updateShopWallet();
      this._updateTopBar();
      try { this.renderBag(); } catch (e) { /* 무시 */ }
    } else {
      g.sfx.ui();
      if (r.reason === 'coin') toast('🪙 골드가 부족해요 · 필요 ' + r.price + ' / 보유 ' + r.coins);
      else if (r.reason === 'key') toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + r.price + ' / 보유 ' + r.keys);
      else if (r.reason === 'owned') toast('이미 보유 중인 파츠예요');
      this.renderDailyShop();
    }
    return r;
  }
  /* v1.28.91 — 🛒 상점 탭 알림 배지: 지금 열 수 있는 상자 개수(해금 완료 + 열쇠로 바로 열 수 있는 상자) */
  _updateShopBadge() {
    const b = document.getElementById('shop-badge');
    if (!b) return 0;
    const n = shopBadgeCount();
    b.textContent = String(n);
    b.classList.toggle('hidden', n <= 0);
    return n;
  }
  closeKeyChest() { try { this.closeShopTryOn(); } catch (e) { /* 무시 */ } const ov = $('#keychest'); if (ov) ov.classList.add('hidden'); this._kcOpen = false; if (this._shopCdTimer) { clearInterval(this._shopCdTimer); this._shopCdTimer = null; } this._stopMidTimerIfIdle(); }

  /* ============================================================
   * v1.28.91 — 🛒 상점 '획득 방법 ›' 안내 모달 (열쇠·골드 실제 획득 경로 6가지)
   *   시합 승리 · 연승 보너스 · 출석 보상 · 전술 미션 · 훈련장 · 상자 개봉
   *   ※ 「열쇠는 골드로 살 수 있다」는 길은 없음 — 안내만 하고 이동 버튼·가짜 광고 없음.
   * ============================================================ */
  _ensureShopGuide() {
    let ov = $('#shop-guide');
    if (ov) return ov;
    ov = el('div', 'overlay hidden');
    ov.id = 'shop-guide';
    ov.innerHTML = '<div class="overlay-card sg-card" role="dialog" aria-modal="true" aria-labelledby="sg-title">' +
      '<div class="sg-head"><div><div class="sg-kicker">🔑🪙 획득 방법</div><h2 id="sg-title">열쇠·골드는 이렇게 모아요</h2></div><button class="sg-close" type="button" aria-label="닫기">✕</button></div>' +
      '<div class="sg-wallet"><span>보유 열쇠 <b>🔑 <i id="sg-keys">0</i></b></span><span>골드 <b>🪙 <i id="sg-coins">0</i></b></span></div>' +
      '<ul class="sg-list">' +
        '<li data-src="match"><i class="sg-ico" aria-hidden="true">🏆</i><div><b>시합 승리</b><small>시합에서 이기면 골드와 상자를 받아요 · 상자를 열면 골드·스킬 조각·스킨 파츠가 나와요</small></div><em>골드 · 상자</em></li>' +
        '<li data-src="streak" id="sg-streak-item"><i class="sg-ico" aria-hidden="true">🔥</i><div><b>연승 보너스</b><small><strong class="sg-hl">15연승 달성 시마다 🔑 열쇠 +1!</strong> · 연승이 길수록 트로피 보너스도 커져요</small></div><em>열쇠</em></li>' +
        '<li data-src="attend"><i class="sg-ico" aria-hidden="true">📅</i><div><b>출석 보상</b><small>5일 · 10일 · 30일 출석마다 열쇠를 받아요 (하루 첫 접속에 1일 누적)</small></div><em>열쇠</em></li>' +
        '<li data-src="tactic"><i class="sg-ico" aria-hidden="true">🎯</i><div><b>전술 미션</b><small>오늘의 전술 도전 3/3 을 모두 완료하면 매일 🔑 열쇠 +1</small></div><em>열쇠</em></li>' +
        '<li data-src="train"><i class="sg-ico" aria-hidden="true">🏸</i><div><b>훈련장</b><small>훈련 코스를 완료하면 골드와 스킬 조각을 받아요 (첫 클리어 보너스)</small></div><em>골드 · 조각</em></li>' +
        '<li data-src="chest"><i class="sg-ico" aria-hidden="true">🎁</i><div><b>상자 개봉</b><small>상자에서 골드·스킬 조각·라켓 스킨 파츠가 나와요 (스킨 미등장 시 골드 +50%)</small></div><em>골드 · 조각</em></li>' +
      '</ul>' +
      '<p class="sg-note">🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 모을 수 있고, 골드는 시합·훈련장·상자 개봉으로 모아요.</p>' +
      '<div class="ov-btns"><button id="sg-close-btn" class="ghost-btn" type="button">닫기</button></div>' +
      '</div>';
    document.body.appendChild(ov);
    ov.querySelector('.sg-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeShopGuide(); });
    ov.querySelector('#sg-close-btn').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeShopGuide(); });
    ov.addEventListener('click', (e) => { if (e.target === ov) this.closeShopGuide(); });
    return ov;
  }
  openShopGuide() {
    const ov = this._ensureShopGuide();
    const k = $('#sg-keys'); if (k) k.textContent = String(keysCount());
    const c = $('#sg-coins'); if (c) c.textContent = (save.coins || 0).toLocaleString();
    ov.classList.remove('hidden');
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    return true;
  }
  closeShopGuide() { const ov = $('#shop-guide'); if (ov) ov.classList.add('hidden'); }

  /* ============================================================
   * v1.28.66 — 설정(체육관) '📊 상자 확률표' 모달
   *   실제 코드 상수 CHEST_TYPES + CHEST_GRADE_SKIN_PCT + ARENAS 에서 매번 동적으로 생성합니다.
   *   (상수만 바꾸면 모달 숫자도 그대로 따라옵니다 — 하드코딩 숫자 0)
   * ============================================================ */
  openOddsSheet() {
    let ov = $('#odds-modal');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'odds-modal';
      ov.innerHTML = '<div class="overlay-card odds-card" role="dialog" aria-modal="true" aria-labelledby="odds-title">' +
        '<div class="od-head"><div><div class="od-kicker">확률 정보</div><h2 id="odds-title">📊 상자 확률표</h2></div><button class="od-close" type="button" aria-label="닫기">✕</button></div>' +
        '<div class="od-body" id="odds-body"></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('.od-close').addEventListener('click', () => { this.game.sfx.ui(); this.closeOddsSheet(); });
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeOddsSheet(); });
    }
    this.renderOddsSheet();
    ov.classList.remove('hidden');
    return true;
  }
  closeOddsSheet() { const ov = $('#odds-modal'); if (ov) ov.classList.add('hidden'); }
  renderOddsSheet() {
    const body = $('#odds-body');
    if (!body) return;
    const rows = chestTypeOdds();
    const arenas = arenaChestOdds();
    const fmt = (sec) => (sec >= 3600 ? ((sec / 3600) + '시간') : (sec >= 60 ? ((sec / 60) + '분') : (sec + '초')));
    const gm = SKIN_GRADE_BY_KEY;
    const col = (k) => ((gm[k] || {}).color || '#9aa6b0');
    let h = '<p class="od-lead">상자 6종 · 해금 시간 · 🔑 열쇠 · 스킨 등장 확률 · 등급별 스킨 확률(%) — <b>CHEST_TYPES · CHEST_GRADE_SKIN_PCT · ARENAS</b> 상수에서 실시간 생성</p>';
    h += '<div class="od-list">';
    rows.forEach((r) => {
      h += '<section class="od-row od-' + r.id + '" data-chest="' + r.id + '" style="--cc:' + r.color + ';--ce:' + r.edge + '">' +
        '<div class="od-top">' +
          '<span class="od-art"><img src="' + r.img + '" alt="' + r.name + '" draggable="false"></span>' +
          '<div class="od-namebox"><b class="od-name">' + r.name + '</b>' +
            '<span class="od-meta"><i>⏱ ' + fmt(r.unlockSec) + '</i><i>🔑 ' + r.keyCost + '개</i><i class="od-chance">스킨 ' + r.skinChance + '%</i></span></div>' +
        '</div>' +
        '<div class="od-pcts">' + r.skin.map((s) => '<span class="od-chip gr-' + s.key + '" style="--gc:' + col(s.key) + '"><em>' + s.name + '</em><b>' + s.pct + '%</b></span>').join('') +
          '<span class="od-chip od-zero" style="--gc:#5d7482"><em>에픽 이상</em><b>' + (r.epicPct + r.legendPct) + '%</b></span></div>' +
        '<div class="od-foot"><span>' + ((100 - r.skinChance) > 0 ? ('스킨 미등장 ' + (100 - r.skinChance) + '% → 골드 +50%') : '스킨 100% 확정 등장!') + '</span>' +
          '<span>중복 → 등급 파편 +' + r.bonus.shard + ' · 🪙+' + r.bonus.gold + '</span></div>' +
      '</section>';
    });
    h += '</div>';
    h += '<div class="od-arena"><b>조별 승리 상자 등장 확률(%)</b><table class="od-atable"><thead><tr><th>조</th>' + rows.map((r) => '<th>' + r.short + '</th>').join('') + '</tr></thead><tbody>' +
      arenas.map((a) => '<tr><th>' + a.icon + ' ' + a.name + '</th>' + rows.map((r) => { const x = a.rows.find((q) => q.id === r.id); return '<td>' + (x ? x.pct : 0) + '</td>'; }).join('') + '</tr>').join('') +
      '</tbody></table></div>';
    h += '<p class="od-note">보유·미보유 파츠 균등 추첨(중복 허용 · 중복은 그 등급 파편 +1 + 골드로 전환) · 상자 자체 등급의 스킨 등급 표만 사용 → <b>일반 상자에서 에픽/레전드/히든 = 0%</b></p>';
    body.innerHTML = h;
  }

  /* v1.28.66 — 상자 6종 확률표 (열쇠·상자 시트 안): CHEST_TYPES + CHEST_GRADE_SKIN_PCT 에서 동적 생성 */
  _oddsHtml() {
    const legs = chestOddsTable();
    const rows = chestTypeOdds();
    const gm = SKIN_GRADE_BY_KEY;
    const col = (k) => ((gm[k] || {}).color || '#9aa6b0');
    const fmt = (sec) => (sec >= 3600 ? ((sec / 3600) + '시간') : (sec >= 60 ? ((sec / 60) + '분') : (sec + '초')));
    let h = '<section class="kc-odds" id="kc-odds" aria-label="상자 확률표" data-legacy="' + legs.length + '">';
    const minChance = rows.length ? Math.min.apply(null, rows.map((r) => r.skinChance)) : 0;
    h += '<div class="ko-head"><b>📊 상자 확률표</b><span>상자 6종 · 스킨 등장 ' + minChance + '~100%</span></div>';
    h += '<table class="ko-table ko-types"><thead><tr><th>상자</th><th>해금</th><th>🔑</th><th>스킨</th><th>등급 확률(%)</th></tr></thead><tbody>';
    h += rows.map((r) => '<tr class="gr-' + r.skin[0].key + '" data-chest="' + r.id + '">' +
      '<th scope="row"><b>' + r.name + '</b></th>' +
      '<td>' + fmt(r.unlockSec) + '</td><td>' + r.keyCost + '</td><td class="ko-pct">' + r.skinChance + '%</td>' +
      '<td class="ko-skin">' + r.skin.map((s) => '<span class="ko-s gr-' + s.key + '" style="--gc:' + col(s.key) + '"><em>' + s.name + '</em>' + s.pct + '</span>').join('') + '</td></tr>').join('');
    h += '</tbody></table>';
    h += '<p class="ko-foot">일반 상자 → 에픽 0% · 레전드 0% · 히든 0% (일반 75% · 고급 25%)<br>스킨 미등장 시 골드 +50% · 중복 파츠는 그 등급 파편 +1 · 소량 골드로 전환</p>';
    h += '</section>';
    return h;
  }

  renderKeyChest() {
    const ov = $('#keychest');
    if (!ov) return;
    this.renderShopChests();
    this.renderDailyShop();
    const kc = keysCount();
    ov.querySelector('#kc-keys').textContent = String(kc);
    ov.querySelector('#kc-coins').textContent = (save.coins || 0).toLocaleString();
    const attBox = ov.querySelector('#kc-attend');
    if (attBox) attBox.innerHTML = this.attendanceHtml();
    const box = ov.querySelector('#kc-chests');
    box.innerHTML = '';
    chestSlots().forEach((sl) => {
      const c = el('div', 'kc-chest ' + (sl.empty ? 'empty' : sl.state) + (sl.empty ? '' : ' chest-' + sl.type) + (sl.empty ? '' : ' filled'));
      c.setAttribute('role', 'button'); c.setAttribute('tabindex', '0');
      c.dataset.kcSlot = String(sl.index);
      c.dataset.kcState = sl.empty ? 'empty' : sl.state;
      if (sl.empty) {
        c.setAttribute('aria-label', '빈 상자 칸 · 시합 승리로 상자 획득');
        c.innerHTML = '<div class="kcc-box"><span>＋</span></div><b class="kcc-name">빈 칸</b><em class="kcc-state">시합 승리로 상자 획득</em>';
      } else {
        c.style.setProperty('--cc', sl.def.color); c.style.setProperty('--ce', sl.def.edge);
        const stateTxt = sl.state === 'locked' ? '탭해서 잠금해제' : (sl.state === 'unlocking' ? fmtTime(sl.remain) + ' 남음' : '열 준비 완료!');
        const need = sl.keyCost || 1;
        const keyTxt = sl.canKey ? (sl.keyOk ? ('열쇠 ' + need + '개로 바로 열기 · 보유 🔑 ' + sl.keys) : ('필요 🔑 ' + need + ' / 보유 ' + sl.keys + ' · 부족')) : '탭해서 열기';
        c.setAttribute('aria-label', sl.def.name + ' · ' + stateTxt + ' · ' + keyTxt);
        /* v1.28.91 — 참조 사진 그대로: 하늘색 버튼 `열쇠 N개로 열기 🔑` (부족하면 필요/보유 안내) */
        const keyBtn = sl.canKey
          ? '<button class="kcc-key' + (sl.keyOk ? ' ok' : ' poor') + '" data-kc-key="' + sl.index + '">' +
            (sl.keyOk ? ('열쇠 ' + need + '개로 열기 🔑') : ('필요 🔑 ' + need + ' / 보유 ' + sl.keys + ' · 부족')) + '</button>'
          : '<span class="kcc-free">탭해서 열기</span>';
        c.innerHTML = '<div class="kcc-box"><img class="kcc-img" src="' + (sl.def.img || '') + '" alt="' + sl.def.name + '" draggable="false"></div>' +
          '<b class="kcc-name">' + sl.def.name + '</b>' +
          (sl.state === 'unlocking' ? '<span class="kcc-bar"><b style="width:' + Math.round(sl.pct * 100) + '%"></b></span>' : '') +
          '<em class="kcc-state">' + stateTxt + '</em>' + keyBtn;
      }
      box.appendChild(c);
    });
  }

  /* v1.28.70 — 골드로 🔑 열쇠 구매 폐지: 버튼·로직은 무슨 일이 있어도 코인을 건드리지 않고 획득 안내만 엽니다 */
  buyKeyTap(n) {
    const r = buyKey(n == null ? 1 : n);
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    toast('🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 획득해요');
    this.openKeyInfo();
    return r;
  }

  /* ============================================================
   * v1.28.70 — 📅 출석 이벤트 · 🔑 열쇠 획득 안내 시트 · 🔥 15연승 배지 · 🎭 감정표현 · 🏆 승리 세리머니
   * ============================================================ */
  attendanceHtml() {
    const a = attendanceState();
    const today = a.nextDay;
    const cells = a.cells.map((c) => {
      const st = c.state;
      const cls = 'att2-cell st-' + st + (c.special ? ' special' : '') + (c.milestone ? ' mile' : '') + (c.day === 30 ? ' final' : '');
      const img = c.chest ? ('<img class="att2-chest" src="./' + CHEST_TYPES[c.chest].img + '" alt="" draggable="false" loading="lazy">') : '<i class="att2-gold-ico" aria-hidden="true">🪙</i>';
      const keyBit = c.keys ? ('<i class="att2-key">🔑+' + c.keys + '</i>') : (c.gold && c.chest ? '<i class="att2-gold">' + c.gold + 'G</i>' : '');
      const shortTxt = c.chest ? c.short : '150G';
      return '<button type="button" class="' + cls + '" data-att-day="' + c.day + '" data-att-state="' + st + '"' +
        (st === 'today' ? ' data-att-claim="' + c.day + '"' : ' disabled') +
        ' aria-label="' + c.day + '일차 · ' + c.label + (st === 'claimed' ? ' · 받음' : (st === 'today' ? ' · 오늘 받기' : ' · 잠김')) + '">' +
        '<b class="att2-day">' + c.day + '</b>' + img + '<span class="att2-short">' + shortTxt + '</span>' + keyBit +
        (st === 'claimed' ? '<em class="att2-stamp" aria-hidden="true">✓</em>' : '') +
        '</button>';
    }).join('');
    let cta;
    if (a.done) cta = '<button type="button" class="att2-cta done" disabled>🎉 30일 완주 달성!</button>';
    else if (a.canClaimToday) cta = '<button type="button" class="att2-cta ready" data-att-claim="day">📅 오늘 ' + today + '일차 출석 받기 · ' + a.next.text + '</button>';
    else if (a.claimedToday) cta = '<button type="button" class="att2-cta wait" disabled>✓ ' + today + '일차 수령 완료 — 내일 이어서!</button>';
    else cta = '<button type="button" class="att2-cta lock" disabled>🔒 출석 ' + Math.max(0, today - a.days) + '일 더 받으면 ' + today + '일차 보상</button>';
    const headRight = a.done ? '30/30 완주!' : (a.claimedCount + '/30 · 다음 ' + today + '일차');
    const cycleTxt = (a.month || '').replace('-', '.') + (a.month ? ' · ' : '');
    return '<div class="att2-head"><b>📅 30일 출석 캘린더 · ' + a.days + '일째</b><small>' + cycleTxt + headRight + '</small></div>' +
      '<div class="att2-grid" role="group" aria-label="30일 출석 달력">' + cells + '</div>' +
      cta +
      '<p class="att-note">매일 1회(한국 시간 자정 기준) 한 칸씩 수령 · <b>매월 1일(KST) 새 달력으로 자동 리셋</b> · 5·10·15·20·25일은 특별 보상, 30일 완주는 <b>마스터 상자</b>! 출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요</p>';
  }
  renderAttendanceStrip() {
    const a = attendanceState();
    const pct = Math.round((a.claimedCount / ATTENDANCE_DAYS) * 100);
    const claim = a.canClaimToday;
    const labelHtml = '<b class="lc-lbl">출석 <em>' + a.claimedCount + '/30</em></b>';
    const box = $('#attend-strip');
    if (box) {
      box.classList.toggle('claim-ready', !!claim);
      box.setAttribute('aria-label', '출석 캘린더 ' + a.days + '일째 · ' + a.claimedCount + '/30' + (claim ? ' · ' + a.next.text + ' 받을 수 있어요' : ' · 눌러서 출석 달력 보기'));
      box.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.attend + '</i>' + labelHtml +
        '<span class="lc-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
        (claim ? '<i class="lc-badge" aria-hidden="true">!</i>' : '');
    }
    const lc = $('#lc-attend');
    if (lc) {
      lc.classList.toggle('claim-ready', !!claim);
      lc.setAttribute('aria-label', '📅 출석 ' + a.claimedCount + '/30' + (claim ? ' · ' + a.next.text + ' 받을 수 있어요' : ' · 눌러서 출석 달력 보기'));
      lc.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.attend + '</i>' + labelHtml +
        '<span class="lc-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
        (claim ? '<i class="lc-badge" aria-hidden="true">!</i>' : '');
    }
  }
  /* v1.28.76 — 로비 우측 컴팩트 칩(연승): 🔥 n연승 · 15연승까지 남은 승 · 10연승 이상이면 빨간 점 */
  /* v1.28.91 — 참조 사진 복구: 로비 우측 상시 칩(#lc-streak) = 🔥 연승 n / 🏆 w승 (실제 세이브 값) */
  renderStreakBadge() {
    const st = Math.max(0, (save.profile && save.profile.streak) | 0);
    const wins = Math.max(0, (save.record && save.record.wins) | 0);
    const remain = streakKeyRemain(st);
    const el2 = $('#streak-badge');
    if (el2) {
      el2.classList.toggle('zero', st === 0);
      el2.classList.toggle('hot', st >= 10);
      el2.setAttribute('aria-label', '연승 ' + st + ' · 15연승까지 ' + remain + '승 · 눌러서 열쇠 보기');
      el2.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.streak + '</i>' +
        '<b class="lc-lbl">연승 <em>' + st + '</em></b>' +
        '<em class="lc-sub">🔑' + remain + '승</em>' +
        (st >= 10 ? '<i class="lc-dot" aria-hidden="true"></i>' : '');
    }
    const lc = $('#lc-streak');
    if (lc) {
      lc.classList.toggle('zero', st === 0);
      lc.classList.toggle('hot', st >= 10);
      lc.setAttribute('aria-label', '🔥 연승 ' + st + ' · 🏆 ' + wins + '승 · 눌러서 도전/전적 보기');
      lc.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.streak + '</i>' +
        '<b class="lc-lbl">연승 <em>' + st + '</em></b>' +
        '<em class="lc-sub"><span class="lc-tro" aria-hidden="true">🏆</span><em class="lc-wins">' + wins + '</em>승</em>' +
        (st >= 10 ? '<i class="lc-dot" aria-hidden="true"></i>' : '');
    }
  }
  claimAttendanceTap(day, fromEl) {
    const r = claimAttendance(day);
    if (r.ok) {
      try { this.game.sfx.buy(); } catch (e) { /* 무시 */ }
      /* v1.29.24 — 골드/열쇠는 상단 지갑으로 비행·카운트업
       * v1.29.24 — 출석 상자는 수령 즉시 개봉(대기 0초·열쇠 0개 차감): #chestopen 5단계 개봉 연출로 바로 이어짐 */
      if (r.goldAdded > 0) { try { this.fxCoinFly(fromEl || null, r.goldAdded, { kind: 'coin', from: r.goldBefore, to: r.coins }); } catch (e) { /* 무시 */ } }
      if (r.keysAdded > 0) { try { this.fxCoinFly(fromEl || null, r.keysAdded, { kind: 'key', from: r.keysBefore, to: r.keys }); } catch (e) { /* 무시 */ } }
      toast('📅 ' + r.day + '일차 출석 보상! ' + r.text + (r.chest ? ' · 즉시 개봉!' : ''));
      this._updateTopBar();
      this.refreshMenu();
      if (this._kcOpen) this.renderKeyChest();
      if (this._kiOpen) this.renderKeyInfo();
      if (this._bnOpen) this.renderBenefit();
      if (r.opened) {
        try { this.closeBenefit(); this.closeKeyInfo(); } catch (e) { /* 무시 */ }
        /* 상점(#keychest) 시트에서 받았으면 보상 모달이 시트 뒤로 가리지 않게 잠시 숨김 — closeChestReward 가 시트를 다시 보여 줌 */
        const sheet0 = $('#keychest'); if (sheet0) sheet0.classList.add('hidden');
        this.showChestReward(r.opened);
        this._afterChestReward();
      } else if (r.chest) {
        this.renderChests();
      }
    } else if (r.reason === 'today') toast('오늘 출석 보상은 이미 받았어요 — 내일 이어서!');
    else if (r.reason === 'done') toast('🎉 30일 출석 완주! 모든 보상을 받았어요');
    else if (r.reason === 'claimed') toast('이미 받은 출석 보상이에요');
    else if (r.reason === 'locked') toast('📅 출석 ' + r.remain + '일 더 모으면 받을 수 있어요 (현재 ' + r.days + '일째)');
    else if (r.reason === 'order') toast('출석은 ' + r.nextDay + '일차부터 차례대로 받을 수 있어요');
    else toast('출석 보상을 받을 수 없어요');
    return r;
  }
  _ensureKeyInfo() {
    let ov = $('#key-info');
    if (ov) return ov;
    ov = el('div', 'overlay hidden');
    ov.id = 'key-info';
    ov.innerHTML = '<div class="overlay-card ki-card" role="dialog" aria-modal="true" aria-labelledby="ki-title">' +
      '<div class="ki-head"><div><div class="ki-kicker">🔑 열쇠 획득 방법</div><h2 id="ki-title">열쇠는 플레이 보상으로 모아요</h2></div><button class="ki-close" type="button" aria-label="닫기">✕</button></div>' +
      '<div class="ki-wallet"><span>보유 열쇠 <b>🔑 <i id="ki-keys">0</i></b></span><span>골드 <b>🪙 <i id="ki-coins">0</i></b></span></div>' +
      '<section class="ki-src"><b>🔑 열쇠 획득처</b><p id="ki-sources"></p><p class="ki-future" id="ki-future"></p></section>' +
      '<section class="ki-att" id="ki-att"></section>' +
      '<section class="ki-streak" id="ki-streak"></section>' +
      '<div class="ov-btns"><button id="ki-close-btn" class="ghost-btn" type="button">닫기</button></div>' +
      '</div>';
    document.body.appendChild(ov);
    ov.querySelector('.ki-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeKeyInfo(); });
    ov.querySelector('#ki-close-btn').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeKeyInfo(); });
    ov.addEventListener('click', (e) => {
      if (e.target === ov) { this.closeKeyInfo(); return; }
      const b = e.target.closest('[data-att-claim]');
      if (b) { try { this.game.sfx.unlock(); } catch (e2) { /* 무시 */ } this.claimAttendanceTap(b.dataset.attClaim, b); }
    });
    return ov;
  }
  openKeyInfo() {
    const ov = this._ensureKeyInfo();
    this._kiOpen = true;
    ov.classList.remove('hidden');
    this.renderKeyInfo();
    this._ensureMidTimer();
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    return ov;
  }
  closeKeyInfo() { const ov = $('#key-info'); if (ov) ov.classList.add('hidden'); this._kiOpen = false; this._stopMidTimerIfIdle(); }

  /* ============================================================
   * v1.28.91 — 🎁 혜택 모달 (출석 + 오늘의 전술 미션을 한 모달/탭으로 · 알림 배지)
   * ============================================================ */
  _benefitCount() {
    let n = 0;
    try { const a = attendanceState(); if (a.canClaimToday) n += 1; } catch (e) { /* 무시 */ }
    try { const st = this.game && this.game.challengeState ? this.game.challengeState() : null; if (st && st.keyReady) n += 1; } catch (e) { /* 무시 */ }
    return n;
  }
  _updateBenefitBadge() {
    const b = document.getElementById('benefit-badge');
    if (!b) return 0;
    const n = this._benefitCount();
    b.textContent = String(n);
    b.classList.toggle('hidden', n <= 0);
    return n;
  }
  openBenefit(tab) {
    const ov = $('#benefit');
    if (!ov) return false;
    this._bnOpen = true;
    ov.classList.remove('hidden');
    this.setBenefitTab(tab || this._bnTab || 'attend');
    this._ensureMidTimer();
    return true;
  }
  closeBenefit() { const ov = $('#benefit'); if (ov) ov.classList.add('hidden'); this._bnOpen = false; this._stopMidTimerIfIdle(); }
  setBenefitTab(tab) {
    const t = tab === 'tactic' ? 'tactic' : 'attend';
    this._bnTab = t;
    const ov = $('#benefit');
    if (ov) {
      ov.querySelectorAll('.bn-tab').forEach((b) => { const on = b.dataset.bntab === t; b.classList.toggle('active', on); b.setAttribute('aria-selected', on ? 'true' : 'false'); });
      ov.querySelectorAll('.bn-panel').forEach((p) => p.classList.toggle('hidden', p.dataset.bnpanel !== t));
    }
    this.renderBenefit();
  }
  renderBenefit() {
    const ov = $('#benefit');
    if (!ov) return null;
    this.renderAttendanceStrip();
    this.renderStreakBadge();
    if (this.game.challengeState) this.renderTacticStrip(this.game.challengeState());
    const att = $('#bn-attend');
    if (att) att.innerHTML = this.attendanceHtml();
    const tbody = $('#bn-tactic');
    const st = this.game && this.game.challengeState ? this.game.challengeState() : null;
    if (tbody && st) {
      tbody.innerHTML = st.list.map((x) => {
        const prog = Math.min(x.goal, x.progress || 0);
        const pct = Math.round((prog / Math.max(1, x.goal)) * 100);
        return '<div class="ts-item' + (x.done ? ' done' : '') + '" data-tactic="' + x.id + '">' +
          '<span class="tsi-ico">' + (x.done ? '✓' : (x.icon || '🎯')) + '</span>' +
          '<div class="tsi-mid"><b>' + x.name + '</b><small>' + x.desc + '</small>' +
          '<span class="tsi-bar"><i style="width:' + pct + '%"></i></span></div>' +
          '<div class="tsi-side"><b class="tsi-prog">' + prog + '/' + x.goal + '</b><em class="tsi-state">' + (x.done ? '완료' : '진행 중') + '</em></div>' +
          '</div>';
      }).join('') + '<p class="att-note">' + (st.keyClaimed ? '오늘 🔑 열쇠 수령 완료 — 내일 자정에 새 도전!' : (st.keyReady ? '3/3 완료! 🔑 열쇠 1개를 받을 수 있어요!' : '싱글 경기에서 오늘의 도전 3개를 모두 깨면 🔑 열쇠 1개!')) + '</p>';
    }
    const claim = $('#bn-tactic-claim');
    if (claim && st) {
      claim.disabled = !st.keyReady || !!st.keyClaimed;
      claim.textContent = st.keyClaimed ? '✓ 오늘 열쇠 수령 완료' : (st.keyReady ? '🔑 열쇠 1개 받기!' : '🔒 열쇠 1개 (3/3)');
    }
    this._updateBenefitBadge();
    return true;
  }
  /* v1.28.91 — 그래픽 화질(보통 1.75 / 선명 2.0 기본 / 최고 2.25) 토글 동기화 */
  syncGfxQuality() {
    const q = ['normal', 'sharp', 'max'].indexOf(save.settings && save.settings.gfxQuality) >= 0 ? save.settings.gfxQuality : 'normal';
    const g2 = $('#gfx-quality-group');
    if (g2) g2.querySelectorAll('[data-gfx-quality]').forEach((b) => { const on = b.dataset.gfxQuality === q; b.classList.toggle('active', on); b.setAttribute('aria-selected', on ? 'true' : 'false'); });
    return q;
  }
  /* 로비 화면 모드(2d 키아트 / 3d 캐릭터) */
  lobbyMode() { return (save.settings && save.settings.lobbyMode === '3d') ? '3d' : '2d'; }
  syncLobbyMode() {
    const mode = this.lobbyMode();
    const menu = $('#menu');
    if (menu) menu.classList.toggle('lobby3d', mode === '3d');
    const g2 = $('#lobby-mode-group');
    if (g2) g2.querySelectorAll('[data-lobby-mode]').forEach((b) => { const on = b.dataset.lobbyMode === mode; b.classList.toggle('active', on); b.setAttribute('aria-selected', on ? 'true' : 'false'); });
    return mode;
  }

  /* ============================================================
   * v1.28.91 — ⚡ 3~5초 매칭 큐 레이더 (3D 웜업 진행 표시)
   * ============================================================ */
  showMatchQueue(opt) {
    opt = opt || {};
    const ov = $('#matchmake');
    if (!ov) return false;
    const now = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    const st = { active: true, t0: now, dur: Math.max(300, opt.dur || 4000), me: opt.me || '나', pct: 0, stage: 'online',
      steps: { online: false, rival: false, shader: false }, lastPct: 0 };
    this._mm = st;
    ov.classList.remove('hidden');
    const meEl = $('#mm-ava-me'); if (meEl) meEl.textContent = st.me;
    st.boss = opt.boss || null;
    const aiEl = $('#mm-ava-ai'); if (aiEl) { aiEl.textContent = '?'; aiEl.classList.remove('found'); aiEl.classList.remove('photo'); }
    const bossEl = $('#mm-boss-card'); if (bossEl) bossEl.classList.add('hidden');
    const k = $('#mm-kicker'); if (k) k.textContent = opt.title || '🏸 시합 매칭';
    const t = $('#mm-title'); if (t) t.textContent = opt.headline || '상대를 찾는 중…';
    const bar = $('#mm-fill'); if (bar) bar.style.width = '0%';
    const stg = $('#mm-stage'); if (stg) stg.textContent = '실유저 온라인 매칭 탐색 중…';
    const tim = $('#mm-timer'); if (tim) tim.textContent = '0.0s';
    ov.querySelectorAll('.mm-steps span').forEach((s) => s.classList.remove('on', 'done'));
    this.updateMatchQueue(now);
    return true;
  }
  updateMatchQueue(now) {
    const st = this._mm;
    if (!st || !st.active) return null;
    const t = (now == null ? (typeof performance !== 'undefined' ? performance.now() : Date.now()) : now) - st.t0;
    const pct = Math.max(0, Math.min(100, (t / st.dur) * 100));
    st.pct = +pct.toFixed(1);
    const fill = $('#mm-fill'); if (fill) fill.style.width = pct.toFixed(1) + '%';
    const timer = $('#mm-timer'); if (timer) timer.textContent = (t / 1000).toFixed(1) + 's';
    const stage = pct < 34 ? 'online' : (pct < 72 ? 'rival' : 'shader');
    st.stage = stage;
    const stg = $('#mm-stage');
    if (stg) stg.textContent = stage === 'online' ? '실유저 온라인 매칭 탐색 중…' : (stage === 'rival' ? '트로피 근처 라이벌 매칭 중…' : '코트·상대 3D 첫 프레임 웜업 중…');
    const ov = $('#matchmake');
    if (ov) {
      ov.querySelectorAll('.mm-steps span').forEach((s) => {
        const k = s.dataset.mmstep; const ord = { online: 1, rival: 2, shader: 3 }[k] || 1;
        const cur = { online: 1, rival: 2, shader: 3 }[stage];
        s.classList.toggle('on', ord === cur); s.classList.toggle('done', ord < cur);
      });
    }
    return st;
  }
  hideMatchQueue() { const ov = $('#matchmake'); if (ov) ov.classList.add('hidden'); if (this._mm) this._mm.active = false; return true; }
  matchQueueState() {
    const st = this._mm;
    if (!st) return { active: false };
    const ov = $('#matchmake');
    return { active: !!st.active, visible: !!(ov && !ov.classList.contains('hidden')), dur: st.dur, pct: st.pct, stage: st.stage, steps: Object.assign({}, st.steps), me: st.me };
  }
  matchQueueFindRival(name, boss) {
    const st = this._mm; if (!st) return null;
    const b = boss || (st && st.boss) || null;
    const aiEl = $('#mm-ava-ai');
    if (aiEl) {
      /* v1.29.27 — 보스 승급 매칭이면 VS 레이더에 보스 고유 초상화 + 이름(예린 등) */
      if (b && b.photo) { aiEl.innerHTML = '<img src="' + b.photo + '" alt="' + (b.who || b.name || '') + '" width="30" height="30" draggable="false" />'; aiEl.classList.add('found', 'photo'); }
      else { aiEl.textContent = name || 'AI'; aiEl.classList.add('found'); aiEl.classList.remove('photo'); }
    }
    const bossEl = $('#mm-boss-card');
    if (bossEl) {
      if (b && b.photo) {
        bossEl.innerHTML = '<img src="' + b.photo + '" alt="" width="38" height="38" draggable="false" /><span><b>' + (b.who || b.name || 'BOSS') + '</b><em>' + (b.icon || '🔥') + ' ' + (b.name || '') + ' · ' + (b.tag || '') + '</em></span>';
        bossEl.classList.remove('hidden');
      } else bossEl.classList.add('hidden');
    }
    const t = $('#mm-title'); if (t) t.textContent = '매칭 완료!'; const s = $('#mm-stage'); if (s) s.textContent = (name || 'AI') + ' 와 시합 시작!'; const tim = $('#mm-timer'); if (tim) tim.textContent = st.dur ? (st.dur / 1000).toFixed(1) + 's' : '4.0s'; const fill = $('#mm-fill'); if (fill) fill.style.width = '100%';
    return true;
  }

  /* ============================================================
   * v1.29.24 — 🎓 2막·3막 스포트라이트(#ob-spot) — 떠다니는 손가락 이모지·rAF 추적 없음
   *   · target 요소 주위만 밝게 남기고 나머지는 어둡게(4장 패널) · 밝은 링 펄스 · 짧은 말풍선(위/아래 자동)
   *   · 0.2초 간격으로 위치만 맞춥니다(스크롤·리사이즈 대응). 숨기면 즉시 타이머 정리(누수 0)
   *   · pointer-events: none — 조작을 막지 않고 대상 버튼을 그대로 1탭할 수 있게
   * ============================================================ */
  showObSpot(opt) {
    opt = opt || {};
    const root = $('#ob-spot');
    if (!root) return false;
    this._obSpot = { active: true, target: opt.target || '', text: opt.text || '', kind: opt.kind || '', below: opt.below, pad: opt.pad, at: performance.now() };
    const tx = $('#ob-sp-text'); if (tx) tx.textContent = opt.text || '';
    const sk = $('#ob-sp-skip'); if (sk) sk.classList.toggle('hidden', !opt.skip);
    root.classList.remove('hidden');
    this._obSpotPlace();
    clearInterval(this._obSpotIv);
    this._obSpotIv = setInterval(() => this._obSpotPlace(), 200);
    return true;
  }
  hideObSpot() {
    this._obSpot = null;
    clearInterval(this._obSpotIv); this._obSpotIv = 0;
    const root = $('#ob-spot'); if (root) root.classList.add('hidden');
    const sk = $('#ob-sp-skip'); if (sk) sk.classList.add('hidden');
    return true;
  }
  _obSpotPlace() {
    const st = this._obSpot;
    if (!st || !st.active) return;
    const root = $('#ob-spot'); if (!root) return;
    const e = (typeof st.target === 'string') ? (st.target ? document.querySelector(st.target) : null) : st.target;
    const vw = window.innerWidth || 390, vh = window.innerHeight || 844;
    let r = null;
    if (e && e.isConnected) {
      const cs = getComputedStyle(e);
      const b = e.getBoundingClientRect();
      if (cs.display !== 'none' && cs.visibility !== 'hidden' && b.width > 2 && b.height > 2) r = b;
    }
    if (!r) { root.classList.add('hidden'); return; }
    root.classList.remove('hidden');
    const pad = st.pad != null ? st.pad : 6;
    const x0 = Math.max(0, Math.round(r.left - pad)), y0 = Math.max(0, Math.round(r.top - pad));
    const x1 = Math.min(vw, Math.round(r.right + pad)), y1 = Math.min(vh, Math.round(r.bottom + pad));
    const setBox = (el, x, y, w, h) => { if (!el) return; el.style.left = x + 'px'; el.style.top = y + 'px'; el.style.width = Math.max(0, w) + 'px'; el.style.height = Math.max(0, h) + 'px'; };
    setBox($('#ob-sp-t'), 0, 0, vw, y0);
    setBox($('#ob-sp-b'), 0, y1, vw, vh - y1);
    setBox($('#ob-sp-l'), 0, y0, x0, y1 - y0);
    setBox($('#ob-sp-r'), x1, y0, vw - x1, y1 - y0);
    setBox($('#ob-sp-ring'), x0, y0, x1 - x0, y1 - y0);
    /* v1.29.27 — 🩹 로비/가방 스포트라이트의 [건너뛰기]: 상단 재화 칩·헤더와 겹치지 않게
     *  말풍선 바로 위(공간이 없으면 아래) 오른쪽 정렬로 붙입니다. 화면 밖으로 나가지 않게 클램프. */
    const bub = $('#ob-sp-bubble');
    let bx = 8, by = 8, bw = 0, bh = 0;
    if (bub) {
      bub.style.maxWidth = Math.min(300, vw - 24) + 'px';
      bw = bub.offsetWidth || 200; bh = bub.offsetHeight || 40;
      const below = st.below != null ? !!st.below : (y0 - bh - 16 < 70);
      bub.classList.toggle('below', below); bub.classList.toggle('above', !below);
      const cx = (x0 + x1) / 2;
      bx = Math.max(8, Math.min(vw - bw - 8, Math.round(cx - bw / 2)));
      by = below ? Math.min(vh - bh - 8, y1 + 14) : Math.max(8, y0 - bh - 14);
      bub.style.left = bx + 'px';
      bub.style.top = Math.round(by) + 'px';
    }
    const skEl = $('#ob-sp-skip');
    if (skEl) {
      const sw = skEl.offsetWidth || 74, sh = skEl.offsetHeight || 36;
      let barBottom = 8;
      try {
        const bars = document.querySelectorAll('#menu .v78-top, #menu .lobby-head, #menu .bag-head');
        for (let i = 0; i < bars.length; i++) {
          const br = bars[i];
          if (!br || !br.getClientRects || !br.getClientRects().length) continue;
          const bb = br.getBoundingClientRect();
          if (bb.width > 10 && bb.height > 4 && bb.bottom > 0 && bb.bottom < vh * 0.45) barBottom = Math.max(barBottom, bb.bottom);
        }
      } catch (e) { /* 무시 */ }
      let sTop = Math.round(by - sh - 6);
      if (sTop < barBottom + 6) sTop = Math.round(by + bh + 6);
      if (sTop + sh > vh - 6) sTop = Math.max(barBottom + 6, Math.round(by - sh - 6));
      let sLeft = Math.round((bub ? (bx + bw) : vw - 10) - sw);
      sLeft = Math.max(8, Math.min(vw - sw - 8, sLeft));
      skEl.style.top = sTop + 'px';
      skEl.style.left = sLeft + 'px';
      skEl.style.right = 'auto';
    }
  }
  obSpotState() {
    const root = $('#ob-spot');
    const st = this._obSpot || null;
    const e = st ? ((typeof st.target === 'string') ? (st.target ? document.querySelector(st.target) : null) : st.target) : null;
    const tr = (e && e.isConnected) ? e.getBoundingClientRect() : null;
    const rg = $('#ob-sp-ring'); const rr = rg ? rg.getBoundingClientRect() : null;
    const bub = $('#ob-sp-bubble'); const br = bub ? bub.getBoundingClientRect() : null;
    const sk = $('#ob-sp-skip');
    const vis = !!(root && !root.classList.contains('hidden') && st && st.active);
    return { visible: vis, active: !!(st && st.active), kind: st ? st.kind : '', text: (st ? st.text : '') || '',
      target: tr ? [Math.round(tr.left), Math.round(tr.top), Math.round(tr.right), Math.round(tr.bottom)] : null,
      ring: rr ? [Math.round(rr.left), Math.round(rr.top), Math.round(rr.right), Math.round(rr.bottom)] : null,
      bubble: br ? [Math.round(br.left), Math.round(br.top), Math.round(br.right), Math.round(br.bottom)] : null,
      bubbleCls: bub ? bub.className : '', skip: !!(sk && !sk.classList.contains('hidden')),
      pe: root ? getComputedStyle(root).pointerEvents : '', iv: !!this._obSpotIv,
      docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth };
  }
  /* v1.28.91 — 🚨 WebGL 컨텍스트 크래시 배너: "그래픽을 다시 불러오는 중이에요…" + [다시 시작] */
  showGlLost(on) {
    const el2 = $('#gl-lost');
    if (!el2) return false;
    el2.classList.toggle('hidden', !on);
    return true;
  }
  glLostState() {
    const el2 = $('#gl-lost');
    const t = $('#gl-lost-title');
    const b = $('#gl-lost-retry');
    return { visible: !!(el2 && !el2.classList.contains('hidden')), title: t ? t.textContent : '', retry: b ? b.textContent : '' };
  }
  /* v1.29.24 — 온보딩 UI 상태 = 스포트라이트 상태(옛 하단 카드 #onboard 제거) */
  onboardState() { return this.obSpotState(); }
  renderKeyInfo() {
    const ov = $('#key-info');
    if (!ov) return;
    ov.querySelector('#ki-keys').textContent = String(keysCount());
    ov.querySelector('#ki-coins').textContent = (save.coins || 0).toLocaleString();
    ov.querySelector('#ki-sources').textContent = KEY_SOURCES_TEXT;
    ov.querySelector('#ki-future').textContent = KEY_FUTURE_NOTE;
    ov.querySelector('#ki-att').innerHTML = this.attendanceHtml();
    const st = Math.max(0, (save.profile && save.profile.streak) | 0);
    ov.querySelector('#ki-streak').innerHTML = '<div class="kis-head">🔥 <b>' + st + '연승</b> <span>(15연승까지 ' + streakKeyRemain(st) + '승 · 🔑+1)</span></div>' +
      '<small>내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만 인정 (하위 조 친선·도장깨기 제외) · 15 · 30 · 45…연승마다 자동 지급</small>';
  }
  toggleEmoteBlock(v) {
    save.settings.emoteBlock = v == null ? !save.settings.emoteBlock : !!v;
    persist();
    this.syncEmoteBlock();
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    toast(save.settings.emoteBlock ? '상대 감정표현·세리머니를 차단했어요' : '상대 감정표현을 다시 보여줘요');
    return save.settings.emoteBlock;
  }
  syncEmoteBlock() {
    const on = !!(save.settings && save.settings.emoteBlock);
    const sb = $('#setup-emoteblock');
    if (sb) {
      sb.setAttribute('aria-pressed', on ? 'true' : 'false');
      sb.classList.toggle('on', on);
      const b = sb.querySelector('b'); if (b) b.textContent = on ? '감정표현 차단 켜짐' : '감정표현 차단';
      const ic = sb.querySelector('.tgl-ico'); if (ic) ic.textContent = on ? '🔇' : '🔊';
    }
    const hb = $('#emote-block-btn');
    if (hb) { hb.setAttribute('aria-pressed', on ? 'true' : 'false'); hb.classList.toggle('on', on); hb.textContent = on ? '🔇' : '🙉'; }
    const eb = $('#emote-btn');
    const eq = equippedEmote();
    if (eb && eq) {
      const ico = $('#emote-btn-ico'); if (ico) ico.textContent = eq.icon || '✊';
      const nm = $('#emote-btn-name'); if (nm) nm.textContent = eq.name || '';
      eb.setAttribute('aria-label', '감정표현 발동 — ' + eq.name);
    }
  }
  _bagCosPanelHtml() {
    const eqE = equippedEmote();
    const eqC = equippedCeleb();
    let h = '<div class="bag-subhead"><span>🎭 감정표현</span><small>득점 직후·서브 대기·휴식 중 사용 · 기본 1종 + 희소 5종</small></div>';
    h += '<div class="cos-grid">';
    EMOTES.forEach((e) => {
      const own = emoteOwned(e.id);
      const on = !!(eqE && eqE.id === e.id);
      const state = on ? '✓ 장착 중' : (own ? '탭해서 장착' : ('🔒 🔑 ' + e.cost + ' 해금'));
      h += '<button type="button" class="cos-card emote' + (on ? ' on' : '') + (own ? ' owned' : ' locked') + '" data-cos="' + e.id + '"' +
        (own ? (' data-emote-eq="' + e.id + '"') : (' data-cosunlock="emote" data-cosid="' + e.id + '"')) +
        ' aria-label="' + e.name + ' — ' + state + '">' +
        '<i class="cos-ico">' + e.icon + '</i><b>' + e.name + '</b><span class="cos-sub">' + (e.free ? '기본 무료' : (own ? '보유' : '상자 2.5% · 🔑 ' + e.cost)) + '</span><small>' + state + '</small></button>';
    });
    h += '</div>';
    h += '<div class="bag-subhead"><span>🏆 승리 세리머니</span><small>매치 승리 순간 코트에서 3D로 재생 · 전설/히든급 희소</small></div>';
    h += '<div class="cos-grid celebs">';
    VICTORY_CELEBS.forEach((c) => {
      const own = celebOwned(c.id);
      const on = !!(eqC && eqC.id === c.id);
      const state = on ? '✓ 장착 중' : (own ? '탭해서 장착' : ('🔒 🔑 ' + c.cost + ' 해금'));
      h += '<button type="button" class="cos-card celeb' + (on ? ' on' : '') + (own ? ' owned' : ' locked') + '" data-cos="' + c.id + '"' +
        (own ? (' data-celeb-eq="' + c.id + '"') : (' data-cosunlock="celeb" data-cosid="' + c.id + '"')) +
        ' aria-label="' + c.name + ' — ' + state + '">' +
        '<i class="cos-ico">' + c.icon + '</i><b>' + c.name + '</b><span class="cos-sub">' + (own ? '보유' : ('레전드 상자 ' + c.dropPct + '% · 🔑 ' + c.cost)) + '</span><small>' + state + '</small></button>';
    });
    h += '</div>';
    h += '<p class="bag-note">🎭 감정표현은 에픽 이상 상자에서 2.5% 확률로도 나와요 · 🏆 승리 세리머니는 레전드 상자에서만(1.5 / 1.5 / 0.8%) · 중복 없음</p>';
    return h;
  }
  openCosConfirm(kind, id) {
    const def2 = kind === 'celeb' ? celebById(id) : emoteById(id);
    if (!def2) return null;
    const isCeleb = kind === 'celeb';
    let ov = $('#cos-confirm');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'cos-confirm';
      ov.innerHTML = '<div class="overlay-card narrow cos-card-modal" role="dialog" aria-modal="true">' +
        '<div class="cc-kicker" id="cos-kind">🎭 감정표현 해금</div>' +
        '<div class="cosm-ico" id="cos-ico">🎸</div>' +
        '<h2 id="cos-name">라켓 기타</h2>' +
        '<p class="cc-note" id="cos-desc"></p>' +
        '<div class="cc-cost"><span id="cos-cost-lbl">🔑 열쇠</span><b id="cos-cost">15개</b></div>' +
        '<div class="cc-cost"><span>보유 열쇠</span><b id="cos-have">0개</b></div>' +
        '<p class="cc-hint" id="cos-hint"></p>' +
        '<div class="ov-btns"><button id="cos-ok" class="primary-btn small" type="button">🔑 해금</button><button id="cos-cancel" class="ghost-btn" type="button">취소</button></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('#cos-cancel').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } ov.classList.add('hidden'); });
      ov.addEventListener('click', (e) => { if (e.target === ov) ov.classList.add('hidden'); });
      ov.querySelector('#cos-ok').addEventListener('click', () => {
        const k = ov.dataset.kind, cid = ov.dataset.id;
        const r = k === 'celeb' ? unlockCeleb(cid) : unlockEmote(cid);
        if (r.ok) {
          try { this.game.sfx.buy(); } catch (e) { /* 무시 */ }
          toast((k === 'celeb' ? '🏆 ' : '🎭 ') + (r.name || def2.name) + ' 해금! 🔑 -' + (r.spent || 0));
          ov.classList.add('hidden');
          this.refreshMenu();
          this.renderBag();
          this._updateTopBar();
        } else if (r.reason === 'key') {
          try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
          toast('🔑 열쇠가 부족해요 · 필요 ' + r.need + ' / 보유 ' + r.have);
        }
      });
    }
    ov.dataset.kind = kind; ov.dataset.id = id;
    const need = def2.cost || (isCeleb ? 25 : EMOTE_COST);
    const have = keysCount();
    ov.querySelector('#cos-kind').textContent = isCeleb ? '🏆 승리 세리머니 해금' : '🎭 감정표현 해금';
    ov.querySelector('#cos-ico').textContent = def2.icon;
    ov.querySelector('#cos-name').textContent = def2.name;
    ov.querySelector('#cos-desc').textContent = def2.desc;
    ov.querySelector('#cos-cost').textContent = need + '개';
    ov.querySelector('#cos-have').textContent = have + '개';
    const ok = ov.querySelector('#cos-ok');
    ok.disabled = have < need;
    ok.textContent = have >= need ? ('🔑 ' + need + '개로 해금') : ('🔑 열쇠 부족 (' + have + '/' + need + ')');
    ov.querySelector('#cos-hint').textContent = have >= need ? '해금하면 바로 장착됩니다' : KEY_SOURCES_TEXT;
    ov.classList.remove('hidden');
    return ov;
  }
  showVictory(def3) {
    const v = $('#victory-ui');
    if (!v) return;
    if (!def3) { v.classList.add('hidden'); return; }
    const t = $('#victory-title'); if (t) t.textContent = '🏆 승리!';
    const s = $('#victory-sub'); if (s) s.textContent = (def3.icon || '🏆') + ' ' + (def3.name || '');
    v.classList.remove('hidden');
    v.classList.remove('pop'); void v.offsetWidth; v.classList.add('pop');
  }
  /* v1.28.80 — 큰 만화 말풍선: 이모지 + 짧은 한 마디(도발) / 상대 머리 위 3D→2D 추적 */
  setEmoteBubble(who, icon, on, txt) {
    const b = document.getElementById('emote-bubble-' + who);
    if (!b) return;
    const key = (on ? '1' : '0') + '|' + (icon || '') + '|' + (txt || '');
    if (b.dataset.key === key) return;
    b.dataset.key = key;
    if (on) {
      b.innerHTML = '<span class="eb-emo">' + (icon || '💬') + '</span>' + (txt ? '<span class="eb-txt">' + txt + '</span>' : '');
      b.classList.toggle('has-txt', !!txt);
      b.classList.add('show');
    } else { b.classList.remove('show'); }
  }
  placeEmoteBubble(who, x, y) {
    const b = document.getElementById('emote-bubble-' + who);
    if (!b) return;
    const W = window.innerWidth || 390;
    const lx = Math.max(70, Math.min(W - 70, x));
    const ly = Math.max(78, y - 6);
    /* v1.28.91 — 같은 위치면 다시 쓰지 않음(매 프레임 style 쓰기 → 강제 리플로우 방지) */
    const sx = Math.round(lx), sy = Math.round(ly);
    if (this._ebPos && this._ebPos[who] === sx + ',' + sy) return;
    (this._ebPos || (this._ebPos = {}))[who] = sx + ',' + sy;
    b.style.left = sx + 'px';
    b.style.top = sy + 'px';
  }

  /* 🎒 가방 (v1.28.69 — 장비함 탭형 전면 리디자인)
   *   · 상단: '내 장착 세트' 로드아웃 쇼케이스 — 내 레벨 LV·EXP 게이지 · 라켓 · 슬롯 칩 3칸(스킬/코트/캐릭터) · 빠른 액션 2개
   *   · 하단: 4탭(라켓 / 스킬 / 코트·의상 / 내 거트) — 활성 탭 내용만 렌더해 무한 세로 스크롤을 분리 */
  _bagSetHtml(gNow, rk, curSkin, kc, price) {
    const avNow = curAvatarId();
    const ex = expInfo();
    const gKey = curSkin ? curSkin.rarity : (racketGrade() === 'c' ? 'n' : racketGrade());
    const curGd = skinGradeOf(gKey);
    const skName = curSkin ? (curSkin.emoji + ' ' + curSkin.name) : ((BODIES[rk.body] || {}).name || '내 라켓');
    const powLv = Math.max(1, ((save.stats && save.stats.power) | 0) || 1);
    const f = statFx(Object.assign({}, save.stats, { power: powLv }));
    const smashKmh = Math.round(f.smashSpeed * 3.6);
    const rb = racketBonus();
    const passTxt = curSkin
      ? skinBonusLines(curSkin.id).passive
      : (rb.any
        ? ('이속 +' + Math.round(rb.speed * 100) + '% · 스매시 +' + Math.round(rb.smash * 100) + '% · 체력 +' + Math.round(rb.stamina * 100) + '%')
        : '✦ 외형 전용');
    const eqSk = equippedSkill();
    const skLv = Math.max(0, (save.skills && save.skills.lv && save.skills.lv[eqSk.id]) | 0);
    const curCourt = (save.settings && save.settings.court) || 'gym';
    const cDef = COURT_SKINS.find((c) => c.id === curCourt) || COURT_SKINS[0];
    const xpPct = ex.max ? 100 : Math.max(0, Math.min(100, Math.round(ex.frac * 100)));
    const xpTxt = ex.max ? 'MAX' : (ex.exp + ' / ' + ex.need + ' EXP');
    const isCharHero = this.bagMainTab === 'court';
    const avName = AVATAR_NAME[avNow] || (avNow === 'harin' ? '하린' : '시우');
    let html = '<section class="bag-set" id="bag-set" style="--gc:' + curGd.color + '">';
    /* v1.28.91 — 상단 히어로 프리뷰: 활성 탭에 따라 1개만 렌더(A25 렉 0)
     *   · 라켓 탭 = 실제 3D 라켓(360° 회전 · 🔍 크게) · 코트·의상 탭 = 내 3D VRM 캐릭터(탭 → 하린 하트/시우 톡!) */
    html += '<div class="bag-3d' + (isCharHero ? ' char-mode' : '') + '" id="bag-3d" data-hero="' + (isCharHero ? 'char' : 'racket') + '" role="img" aria-label="' + (isCharHero ? (avName + ' 3D 캐릭터 미리보기 — 드래그로 360도 회전 · 탭하면 톡! 반응') : '현재 장착한 라켓 3D 미리보기 — 드래그로 360도 회전') + '">' +
      '<canvas class="rk3d__cv" id="bag-3d-cv" aria-label="장착 중인 라켓 3D"></canvas>' +
      '<canvas class="bag-char__cv" id="bag-char-cv" aria-label="' + avName + ' 3D 캐릭터"></canvas>' +
      '<span class="bag-3d-grade" id="bag-3d-grade" style="--gc:' + curGd.color + ';--gcs:' + curGd.glow + '"><i>👑</i><span id="bag-3d-grade-txt">' + (isCharHero ? (avName + ' 3D') : (this._gradeGlyph(curGd.key || gKey) + ' ' + curGd.name + ' ' + curGd.grade + '등급')) + '</span></span>' +
      '<span class="bag-3d-hint" id="bag-3d-hint" aria-hidden="true">' + (isCharHero ? '👆 탭=톡! · 드래그 회전' : '👆 드래그로 360° 회전') + '</span>' +
      '<button type="button" class="bag-3d-big" data-bag="view-cur" aria-label="장착 중인 라켓을 크게 3D로 보기">🔍 크게</button>' +
      '<div class="bag-char-btns">' +
        '<button type="button" class="chat" data-bag="char-talk" aria-label="' + avName + ' 톡! 반응">' + (avNow === 'harin' ? '💕 톡! 하트' : '💬 톡! 반응') + '</button>' +
        '<button type="button" data-bag="char-change" aria-label="다른 캐릭터로 바꾸기">🔄 ' + (avNow === 'harin' ? '시우' : '하린') + '</button>' +
      '</div>' +
      '<div class="bag-char-msg" id="bag-char-msg" aria-live="polite">' + (avNow === 'harin' ? '두근두근! 💕' : '쿨한 인사! 😎') + '</div>' +
      '<div class="bag-char-hearts" id="bag-char-hearts" aria-hidden="true"></div>' +
    '</div>';
    /* 1행 — 이름 · 등급 배지 · 파워(강화) · 패시브 1줄 */
    html += '<div class="bag-hero-line">' +
      '<b class="bag-hero-name" title="' + this._esc(skName) + '">' + skName + '</b>' +
      '<em class="bah-grade" style="--gc:' + curGd.color + '">' + this._gradeGlyph(curGd.key || gKey) + ' ' + curGd.name + ' ' + curGd.grade + '등급</em>' +
    '</div>' +
    '<button type="button" class="bset-pow" data-bag="grow" aria-label="강화 화면으로 이동">⚡ 파워 Lv.' + powLv + ' <i>·</i> 스매시 ' + smashKmh + ' km/h <u>강화 ›</u></button>' +
    '<span class="bag-hero-sub" title="' + this._esc(passTxt) + '">' + passTxt + '</span>';
    /* 2행 — 내 레벨 LV.N 배지 + 경험치 게이지 바 (cur / need EXP · Lv.100 만렙은 MAX) */
    html += '<div class="bset-xp' + (ex.max ? ' max' : '') + '" id="bag-xp" data-lv="' + ex.level + '" data-exp="' + ex.exp + '" data-need="' + ex.need + '" data-max="' + (ex.max ? '1' : '0') + '">' +
      '<span class="bset-lv" id="bag-lv">LV.<b>' + ex.level + '</b></span>' +
      '<span class="bset-xpbar" role="progressbar" aria-label="경험치 게이지" aria-valuemin="0" aria-valuemax="' + ex.need + '" aria-valuenow="' + (ex.max ? ex.need : ex.exp) + '"><i id="bag-xp-fill" style="width:' + xpPct + '%"></i></span>' +
      '<span class="bset-xptxt" id="bag-xp-txt">' + xpTxt + '</span>' +
    '</div>';
    /* 3행 — 슬롯 칩 3칸: 스킬 · 코트 · 캐릭터 (탭하면 해당 탭으로 즉시 이동) */
    html += '<div class="bset-slots" role="group" aria-label="장착 슬롯">' +
      '<button type="button" class="bset-slot" data-bagjump="skill" aria-label="스킬 슬롯 — 스킬 탭으로 이동">' +
        '<span class="bsl-top"><i>' + (eqSk.icon || '✦') + '</i><em>스킬</em><u>›</u></span>' +
        '<b>' + eqSk.name + '</b><small>' + (skLv >= 1 ? ('Lv.' + skLv + ' · 장착 중') : '아직 미해금') + '</small>' +
      '</button>' +
      '<button type="button" class="bset-slot" data-bagjump="court" aria-label="코트 슬롯 — 코트·의상 탭으로 이동">' +
        '<span class="bsl-top"><i>' + (cDef.icon || '🏟') + '</i><em>코트</em><u>›</u></span>' +
        '<b>' + cDef.short + '</b><small>사용 중</small>' +
      '</button>' +
      '<button type="button" class="bset-slot" data-bagjump="gender" aria-label="캐릭터 슬롯 — 코트·의상 탭으로 이동">' +
        '<span class="bsl-top"><i>' + AVATAR_ICON[avNow] + '</i><em>캐릭터</em><u>›</u></span>' +
        '<b>' + AVATAR_NAME[avNow] + '</b><small>3D · 변경</small>' +
      '</button>' +
    '</div>';
    /* 4행 — 빠른 액션 2개 */
    html += '<div class="bset-actions">' +
      '<button type="button" class="bset-btn primary" data-bag="view-cur">🔍 3D 보기</button>' +
      '<button type="button" class="bset-btn" data-bag="shop">🧪 라켓 랩</button>' +
    '</div>';
    html += '</section>';
    return html;
  }
  /* v1.29.24 — 🧩 내 파츠 탭: 내가 보유한 파츠만 한눈에 · 부위 필터 · 1탭 장착/해제 · 3D로 보기
   *   사용자: "내파츠가 뭐있고 선택하는창이 없다" → 가방 안에 보유 파츠 전용 선택 화면 추가 */
  _bagPartsPanel() {
    const all = ownedPieces().map((id) => pieceById(id)).filter(Boolean);
    const ownCount = all.length;
    const pf = (this.bagPartFilter === 'all' || SKIN_PART_ORDER.indexOf(this.bagPartFilter) >= 0) ? this.bagPartFilter : 'all';
    const counts = { all: ownCount };
    SKIN_PART_ORDER.forEach((pt) => { counts[pt] = all.filter((p) => p.part === pt).length; });
    const chips = [['all', '전체']].concat(SKIN_PART_ORDER.map((pt) => [pt, SKIN_PART_LABEL[pt]]));
    let html = '<section class="bag-sec bag-panel bag-parts-sec" id="bag-panel-parts" data-bagpanel="parts" role="tabpanel" aria-labelledby="bag-tab-parts">' +
      '<div class="bag-sec-head"><span>🧩 내 파츠</span><small id="bag-parts-count">보유 ' + ownCount + ' / ' + PIECE_TOTAL + '</small></div>' +
      '<div class="bag-parts-filter" role="tablist" aria-label="파츠 부위 필터">' +
      chips.map((c) => '<button type="button" class="bpf-chip' + (pf === c[0] ? ' active' : '') + '" role="tab" aria-selected="' + (pf === c[0]) + '" data-bagpartfilter="' + c[0] + '"><b>' + c[1] + '</b><i>' + (counts[c[0]] || 0) + '</i></button>').join('') +
      '</div>';
    if (!ownCount) {
      html += '<div class="bag-parts-empty" id="bag-parts-empty"><i aria-hidden="true">🧩</i><b>아직 보유한 파츠가 없어요</b><small>상자나 상점에서 파츠를 모아보세요!</small></div></section>';
      return html;
    }
    const list = (pf === 'all' ? all : all.filter((p) => p.part === pf)).slice()
      .sort((a, b) => ((a.id === this.bagGiftPiece ? 1 : 0) - (b.id === this.bagGiftPiece ? 1 : 0)) * -1
        || ((isPieceEquipped(b.id) ? 1 : 0) - (isPieceEquipped(a.id) ? 1 : 0)) || (skinGradeNum(b.rarity) - skinGradeNum(a.rarity)) || String(a.id).localeCompare(String(b.id)));
    /* v1.29.24 — 🎓 3막: 방금 상자에서 받은 파츠(bagGiftPiece) 카드를 맨 앞에 두고 시안 글로우로 강조 */
    const giftPid = this.bagGiftPiece || '';
    html += '<div class="bag-parts-grid" id="bag-parts-grid" data-partfilter="' + pf + '">';
    if (!list.length) html += '<p class="bag-parts-none" id="bag-parts-none">이 부위의 보유 파츠가 아직 없어요 — 상자나 상점에서 모아보세요!</p>';
    list.forEach((pi) => {
      const eq = isPieceEquipped(pi.id);
      const gd = SKIN_GRADE_BY_KEY[pi.rarity] || SKIN_GRADE_BY_KEY.n;
      const sk = pi.skin || skinById(pi.skinId) || { id: pi.skinId, rarity: pi.rarity };
      const bc = this._bagBonusCompact(sk);
      html += '<div class="bpc-card gr-' + pi.rarity + (eq ? ' equipped' : '') + (pi.id === giftPid ? ' ob-gift-pc' : '') + '" role="button" tabindex="0" data-partsequip="' + pi.id + '"' + (pi.id === giftPid ? ' data-ob-gift="1"' : '') + ' data-part="' + pi.part + '" data-rarity="' + pi.rarity + '" data-eq="' + (eq ? '1' : '0') + '" aria-pressed="' + eq + '" aria-label="' + pi.name + (eq ? ' — 장착 중, 탭하면 장착 해제' : ' — 탭하면 바로 장착') + '" style="--gc:' + gd.color + ';--sc:' + (pi.color || '#9aa6b0') + ';--sc2:' + (pi.color2 || '#c7d3dd') + '">' +
        '<span class="bpc-top"><em class="bpc-part">' + SKIN_PART_LABEL[pi.part] + '</em><em class="bpc-gbadge">' + this._gradeGlyph(pi.rarity) + ' ' + gd.name + '</em></span>' +
        '<span class="bpc-ico"><img src="' + partIconSrc(pi.skinId, pi.part) + '" alt="" width="120" height="120" loading="lazy" decoding="async" draggable="false"></span>' +
        '<b class="bpc-name">' + pi.name + '</b>' +
        '<span class="bpc-stat">' + bc.stat + '</span>' +
        '<span class="bpc-pass">' + bc.pass + '</span>' +
        '<span class="bpc-foot"><em class="bpc-eqtag">' + (eq ? '장착 중' : '장착하기') + '</em><button type="button" class="bpc-view" data-skin-view="' + pi.skinId + '">🔍 3D로 보기</button></span>' +
        '</div>';
    });
    html += '</div>';
    html += '<p class="bag-note">🧩 카드를 탭하면 바로 장착 · 장착 중인 카드를 다시 탭하면 해제(기본 파츠로) · 🔍 3D로 보기로 그 스킨 전체를 360° 확인</p>';
    html += '</section>';
    return html;
  }
  _bagTabsHtml(mainTab) {
    const tabs = [
      ['racket', '🏸', '라켓', 'bag-skins'],
      ['skill', '✦', '스킬', 'bag-panel-skill'],
      ['court', '👕', '코트·의상', 'bag-panel-court'],
      ['gut', '🧵', '내 거트', 'bag-panel-gut'],
      /* v1.29.24 — 내가 보유한 파츠만 모아 보고 1탭 장착하는 '내 파츠' 탭 (사용자: "내파츠가 뭐있고 선택하는창이 없다") */
      ['parts', '🧩', '내 파츠', 'bag-panel-parts'],
    ];
    return '<div class="bag-main-tabs" role="tablist" aria-label="가방 장비함 탭">' + tabs.map((t) =>
      '<button type="button" class="bmt' + (mainTab === t[0] ? ' active' : '') + '" data-bagmain="' + t[0] + '" role="tab" id="bag-tab-' + t[0] + '" aria-selected="' + (mainTab === t[0]) + '" aria-controls="' + t[3] + '">' +
        '<i aria-hidden="true">' + t[1] + '</i><b>' + t[2] + '</b></button>').join('') + '</div>';
  }
  _bagSkillPanel() {
    const rows = skillRows();
    const eq = equippedSkill();
    const eqRow = rows.find((r) => r.id === eq.id) || rows[0];
    let html = '<section class="bag-sec bag-panel bag-skill-sec" id="bag-panel-skill" data-bagpanel="skill" role="tabpanel" aria-labelledby="bag-tab-skill">' +
      '<div class="bag-sec-head"><span>✦ 액티브 스킬</span><button type="button" class="bag-more" data-bag="skills">스킬 카드 관리 ▸</button></div>';
    html += '<div class="bag-eqskill" style="--skc:' + (eqRow.color || '#c6f24e') + '">' +
      '<span class="beq-ico">' + (eqRow.learned ? eqRow.icon : '✦') + '</span>' +
      '<div class="beq-main"><small>현재 장착 스킬</small><b>' + eqRow.name + '<i>Lv.' + eqRow.level + '/' + SKILL_MAX + '</i></b><span>' + (eqRow.learned ? eqRow.effect : ('Lv.' + eqRow.unlockLevel + ' 해금 · ' + eqRow.effect)) + '</span></div>' +
      '<span class="beq-tag' + (eqRow.equipped ? ' on' : '') + '">' + (eqRow.equipped ? '장착 중' : (eqRow.learned ? '보유' : '미해금')) + '</span>' +
    '</div>';
    html += '<div class="bag-skill-list">';
    rows.forEach((s) => {
      const pct = s.max ? 100 : Math.round(Math.min(1, s.shards / Math.max(1, s.need)) * 100);
      const tag = s.equipped ? '<span class="bsk-tag eq">장착 중</span>'
        : (s.locked && !s.learned ? '<span class="bsk-tag lock">🔒 ' + s.lockLabel + '</span>'
          : (s.learned ? '<span class="bsk-tag learn">보유</span>' : '<span class="bsk-tag ready">해금 가능</span>'));
      let upInner;
      if (s.locked && !s.learned) upInner = '<b>' + s.lockLabel + '</b>';
      else if (s.max) upInner = '<b>MAX</b>';
      else if (!s.learned) upInner = '<b>해금</b><span>🧩' + s.need + ' · 🪙' + s.coinCost + '</span>';
      else if (!s.tierOk) upInner = '<b>' + s.lockLabel + '</b>';
      else if (s.canUp) upInner = '<b>+1 강화</b><span>🧩' + s.need + ' · 🪙' + s.coinCost + '</span>';
      else if (!s.shardOk) upInner = '<b>조각 부족</b><span>🧩' + s.shards + '/' + s.need + '</span>';
      else upInner = '<b>코인 부족</b><span>🪙' + s.coinCost + '</span>';
      html += '<div class="bsk-row' + (s.equipped ? ' equipped' : '') + (s.learned ? ' learned' : '') + (s.locked ? ' locked' : '') + '" data-skill-row="' + s.id + '" style="--skc:' + (s.color || '#c6f24e') + '">' +
        '<span class="bsk-ico" aria-hidden="true">' + (s.locked ? '🔒' : s.icon) + '</span>' +
        '<div class="bsk-main">' +
          '<div class="bsk-top"><b>' + s.name + '</b>' + tag + '<span class="bsk-lv">Lv.' + s.level + '<i>/' + SKILL_MAX + '</i></span></div>' +
          '<div class="bsk-cmp"><b>' + s.effect + '</b>' + (s.nextEffect ? '<s>→</s><em>' + s.nextEffect + '</em>' : '') + '</div>' +
          (s.max ? '<div class="bsk-shards max"><span class="sh-bar"><i style="width:100%"></i></span><b>MAX</b></div>'
            : '<div class="bsk-shards"><span class="sh-bar"><i style="width:' + pct + '%"></i></span><b>🧩 ' + s.shards + ' / ' + s.need + '</b></div>') +
          '<div class="bsk-meta">시전 ' + s.cast.toFixed(2) + '초 · 쿨 ' + s.cdNow.toFixed(1) + '초 · Lv.' + s.unlockLevel + ' 해금</div>' +
        '</div>' +
        '<div class="bsk-btns">' +
          '<button type="button" class="bsk-up' + ((s.canUp || s.canUnlock) ? ' on' : '') + '" data-bagskill="up" data-skill-id="' + s.id + '"' + ((s.canUp || s.canUnlock) ? '' : ' disabled') + '>' + upInner + '</button>' +
          '<button type="button" class="bsk-eq' + (s.equipped ? ' on' : '') + '" data-bagskill="eq" data-skill-id="' + s.id + '"' + ((!s.learned || s.equipped) ? ' disabled' : '') + '>' + (s.equipped ? '장착 중' : (s.learned ? '장착' : '잠김')) + '</button>' +
        '</div>' +
      '</div>';
    });
    html += '</div></section>';
    return html;
  }
  _bagCourtPanel(gNow, price) {
    const ti = arenaInfo(save.trophy || 0);
    const curCourt = (save.settings && save.settings.court) || 'gym';
    const rank = RANKS[Math.min(RANKS.length - 1, ti.index)] || RANKS[0];
    const nextRank = ti.next ? (RANKS[Math.min(RANKS.length - 1, ti.index + 1)] || null) : null;
    /* v1.28.76 — 캐릭터 2톱(시우·하린): 큰 썸네일 카드 2열. 구형 도형 캐릭터(남자/여자 기본)는 선택창에서 제거 */
    const avNow = curAvatarId();
    const vs = (this.game && this.game.vrmState) ? this.game.vrmState() : null;
    const vstat = vs ? vs.status : 'idle';
    const avTop = avNow === 'harin' ? '👩 하린 · 3D' : '🧑 시우 · 3D';
    const avHead = (avNow === 'harin' ? '하린' : '시우') + ' 3D · 내 라켓 연동';
    const avSub = (id) => {
      if (avNow !== id) return '탭해서 변경';
      if (vstat === 'loading') return '불러오는 중…';
      if (vstat === 'error') return '오프라인 · 기본 선수로 진행';
      return '✓ 사용 중';
    };
    let html = '<section class="bag-sec bag-panel bag-court-sec" id="bag-panel-court" data-bagpanel="court" role="tabpanel" aria-labelledby="bag-tab-court">' +
      '<div class="bag-sec-head"><span>👕 코트 · 의상</span><small>' + avHead + '</small></div>';
    /* v1.28.76 — 시우 · 하린 2종만 큰 썸네일 카드 2열로 노출 */
    html += '<div class="bag-gender-card bag-avatar-card"><div class="bgc-head"><b>🧍 캐릭터</b><small>' + avTop + '</small></div>' +
      '<div class="avatar-grid" role="group" aria-label="캐릭터 선택 — 시우 · 하린">' +
      ['siwoo', 'harin'].map((id) => {
        const on = avNow === id;
        const nm = AVATAR_NAME[id];
        return '<button type="button" class="av-card' + (on ? ' active' : '') + '" data-avatar="' + id + '" aria-pressed="' + on + '" aria-label="' + nm + ' 3D 캐릭터' + (on ? ' — 사용 중' : '') + '">' +
          '<span class="av-face av-img"><img src="./assets/vrm/' + id + '-thumb.jpg?v=1.29.28" alt="" width="256" height="256" loading="lazy"></span>' +
          '<span class="av-name"><b>' + nm + '</b>' + (id === 'siwoo' ? '<em>기본</em>' : '') + '</span>' +
          '<small>' + avSub(id) + '</small></button>';
      }).join('') +
      '</div><p class="av-hint">시우 ↔ 하린 — 상대 AI 는 크림슨/블랙 라이벌로 나와요</p></div>';
    /* 코트 스킨 5종 (v1.28.76) — 사용 중 / 탭해서 착용 / 🔒 🔑 10 해금 */
    html += '<div class="bag-subhead"><span>🏟 코트 스킨</span><small>' + COURT_SKINS.length + '종 · 열쇠 10개로 영구 해금</small></div>';
    html += '<div class="bag-outfits bag-courts3">';
    COURT_SKINS.forEach((c) => {
      const owned = courtOwned(c.id);
      const on = c.id === curCourt && owned;
      const stateTxt = on ? '✓ 사용 중' : (owned ? (c.id === 'gym' ? '기본 보유' : '탭해서 착용') : ('🔒 🔑 ' + (c.cost || 0) + ' 해금'));
      const aria = c.name + (on ? ' — 사용 중' : (owned ? ' — 착용하기' : ' — 잠김, 열쇠 ' + (c.cost || 0) + '개로 해금'));
      html += '<button type="button" class="bag-outfit court' + (on ? ' on' : '') + (owned ? ' owned' : ' locked') + '" data-court="' + c.id + '" aria-label="' + aria + '">' +
        '<i style="background:' + c.swatch + '"></i><b>' + (c.icon || '') + ' ' + c.short + '</b><small>' + stateTxt + '</small></button>';
    });
    html += '</div>';
    /* D조 유니폼 안내 — 현재 조 유니폼 + 다음 급수 승급 안내 */
    html += '<div class="bag-kit-card" style="--kc:' + (rank.color || '#9aa6b0') + '">' +
      '<i style="background:linear-gradient(160deg, ' + (rank.color || '#9aa6b0') + ', rgba(4,18,14,.92))"></i>' +
      '<div class="bkc-main"><b>👕 ' + rank.name + ' 유니폼 · ' + rank.kitName + '</b>' +
      '<small>' + (AVATAR_NAME[avNow] + ' 3D 캐릭터를 쓰는 중 — 라켓·포즈·표정 자동 연동') + '</small></div>' +
      '</div>';
    html += '<p class="bag-note">🎁 스킨은 상자에서만 획득 — 스킨 카드를 누르면 3D로 360° 돌려 볼 수 있어요<br>🧍 캐릭터는 시우·하린 2종 — 탭하면 바로 갈아입고 상대 AI 는 반대편 라이벌로 나와요 · 🏖 해변·🌃 네온·🌇 선셋·🌸 블로섬 코트는 🔑 열쇠 10개로 영구 해금 (체육관은 기본 무료) · 🔑 열쇠는 골드로 살 수 없고 플레이 보상으로만 얻어요</p>';
    /* v1.28.70 — 🎭 감정표현 장착 + 🏆 승리 세리머니 장착 */
    html += this._bagCosPanelHtml();
    html += '</section>';
    return html;
  }
  /* v1.28.70 — 가방 카드용 컴팩트 요약 (능력치 1줄 · 패시브 1줄) — 풀 설명은 3D 뷰어에서 */
  _bagBonusCompact(sk) {
    const b = skinStatBonus(sk.id);
    const nm = { speed: '이속', smash: '스매시', stamina: '체력' };
    const on = ['speed', 'smash', 'stamina'].filter((k) => b[k] > 0);
    let stat = '외형 전용';
    if (on.length) {
      const pcts = on.map((k) => Math.round(b[k] * 100));
      const same = pcts.every((p) => p === pcts[0]);
      stat = same ? (on.map((k) => nm[k]).join('·') + ' +' + pcts[0] + '%')
        : (on.map((k, i) => nm[k] + ' +' + pcts[i] + '%').join(' · '));
    }
    const p = skinPassive(sk.id) || {};
    const th = p.theme || 'light';
    let pass;
    if (th === 'fire') pass = '🔥 연속 스매시 +2%';
    else if (th === 'ice') pass = '❄ 강한 샷 적중 이속 -5%';
    else if (th === 'thunder') pass = '⚡ PERFECT 시 쿨 -0.4초';
    else if (th === 'water') pass = '💧 8타+ 랠리 체력 -10%';
    else if (th === 'wind') pass = '🌪 수비 첫 스텝 +7%';
    else if (th === 'hidden') pass = '👑 듀스+5% · 골드+20% · EXP+10%';
    else pass = '✨ EXP +' + Math.round((p.expPct || 0.05) * 100) + '%';
    return { stat, pass };
  }
  /* v1.28.91 — 가방 3D 캐릭터 히어로 탭/버튼 → 하린 두근두근! 💕 하트 / 시우 톡! 반응 */
  triggerBagCharTalk(kind) {
    const vw = this.viewer || (this.game && this.game.viewer);
    const av = curAvatarId();
    const isHarin = av === 'harin';
    const def = isHarin
      ? { id: 'wink_heart', msg: '두근두근! 💕', hearts: ['💕', '💗', '💖', '💓', '💞', '💕'] }
      : { id: 'fist_bump', msg: '파이팅! 💪', hearts: [] };
    let ok = false;
    try { if (vw && vw.charTalk) ok = vw.charTalk(kind || def.id); } catch (e) { ok = false; }
    const msg = document.getElementById('bag-char-msg');
    if (msg) { msg.textContent = def.msg; msg.classList.remove('show'); void msg.offsetWidth; msg.classList.add('show'); }
    const hb = document.getElementById('bag-char-hearts');
    if (hb) {
      hb.innerHTML = '';
      if (isHarin) {
        for (let i = 0; i < 6; i++) {
          const sp = document.createElement('span');
          sp.className = 'bch';
          sp.textContent = def.hearts[i % def.hearts.length];
          sp.style.left = (66 + (i - 2.5) * 7) + '%';
          sp.style.top = (30 + (i % 3) * 6) + '%';
          sp.style.animationDelay = (i * 60) + 'ms';
          sp.style.setProperty('--dx', ((i - 2.5) * 12) + 'px');
          sp.style.setProperty('--rot', ((i % 2 ? 1 : -1) * (8 + i * 3)) + 'deg');
          hb.appendChild(sp);
        }
      }
    }
    this._bagTalk = { at: (typeof performance !== 'undefined' ? performance.now() : Date.now()), id: def.id, avatar: av, msg: def.msg, hearts: isHarin ? 6 : 0, ok: !!ok, count: ((this._bagTalk && this._bagTalk.count) || 0) + 1 };
    try { this.game.sfx.ui(); } catch (e) { /* 무시 */ }
    return this._bagTalk;
  }
  bagCharTalkState() {
    const t = this._bagTalk || null;
    const msg = document.getElementById('bag-char-msg');
    const vw = this.viewer || (this.game && this.game.viewer);
    return { talk: t, msg: msg ? msg.textContent : '', msgShow: !!(msg && msg.classList.contains('show')),
      hearts: document.querySelectorAll('#bag-char-hearts .bch').length,
      char: vw && vw.charInlineState ? vw.charInlineState() : null };
  }
  /* v1.28.91 — 124피스: 선택한 스킨의 4파츠 목록과 1탭 장착 버튼 */
  _bagPieceDetailHtml(sk) {
    const gd = skinGradeOf(sk.rarity);
    const ownParts = skinOwnedParts(sk.id);
    const pc = ownParts.length;
    const full = pc >= SKIN_PART_ORDER.length;
    let h = '<div class="bag-skin-detail inline" id="bag-skin-detail" data-detail-skin="' + sk.id + '" style="--gc:' + gd.color + '">' +
      '<div class="bsd-head"><b>' + sk.emoji + ' ' + sk.name + '</b>' +
      (full ? '<span class="bsd-badge" id="bsd-full">🏆 4/4 풀세트 완성</span>' : '') +
      '<span class="bsd-count' + (full ? ' full' : '') + '" id="bsd-count">' + pc + '/4 파츠</span>' +
      '<button type="button" class="bsd-close" data-skin-close="1" aria-label="닫기">✕</button></div>' +
      /* v1.29.24 — ✨ 도감 보유효과 칩 (미완성=회색 안내 · 4/4 완성=밝은 금/시안 활성) */
      '<div class="bsd-coll' + (full ? ' on' : '') + '" id="bsd-coll" data-coll="' + (full ? '1' : '0') + '"><b>✨ 보유효과</b><span class="bsd-coll-txt">' + collectionBonusText(sk.id) + '</span><em class="bsd-coll-st">' + (full ? '활성' : '4/4 완성 시 활성') + '</em></div>' +
      /* v1.29.24 — 🔓 미보유·미완성 스킨: "이건 뭘 하면 얻을 수 있어요?" 1줄 획득 안내 */
      (full ? '' : '<div class="bsd-how" id="bsd-how"><b>🔓 획득 방법</b><span>' + skinHowToGet(sk.id) + '</span></div>' +
        /* v1.29.24 — 미보유 파츠가 있을 때 파편 합성 모달로 바로 가는 1탭 바로가기 */
        '<button type="button" class="bsd-craft" id="bsd-craft-link" data-evolve-open="1">✨ 파편 합성하러 가기 ›</button>') +
      '<div class="bag-pieces">';
    SKIN_PART_ORDER.forEach((part) => {
      const pid = skinPieceId(sk.id, part);
      const owned = ownParts.indexOf(part) >= 0;
      const eq = owned && equippedPieceOf(part) === pid;
      const isGiftPc = owned && this.bagGiftPiece === pid;
      h += '<div class="bag-piece-row' + (owned ? ' owned' : '') + (eq ? ' equipped' : '') + (isGiftPc ? ' ob-gift-row' : '') + '" data-piece="' + pid + '" data-owned="' + (owned ? '1' : '0') + '" data-eq="' + (eq ? '1' : '0') + '">' +
        '<span class="bpr-ico" aria-hidden="true" data-part="' + part + '">' + partIconImg(part, sk) + '</span>' +
        '<div class="bpr-main"><b>' + SKIN_PART_LABEL[part] + ' · ' + sk.name + (eq ? ' <em class="bpr-eqbadge" data-eq="1">✓ 장착 중</em>' : '') + '</b>' +
        '<small>' + gd.name + ' · ' + (owned ? (eq ? '지금 장착 중' : (isGiftPc ? '방금 받은 파츠 — 1탭 장착!' : '보유 중 — 1탭 장착')) : '아직 미보유 · 상자/상점에서 획득') + '</small></div>' +
        (owned ? '<button type="button" class="bpr-btn' + (eq ? ' eq' : '') + (isGiftPc ? ' ob-gift-btn' : '') + '" data-piece-eq="' + pid + '"' + (eq ? ' disabled' : '') + '>' + (eq ? '장착 중' : (isGiftPc ? '👆 1탭 장착' : '장착')) + '</button>'
          : '<button type="button" class="bpr-btn lock" disabled aria-label="미보유 파츠">🔒</button>') +
        '</div>';
    });
    h += '</div><div class="bsd-actions">' +
      '<button type="button" class="bsd-equip" data-piece-full="' + sk.id + '"' + (full ? '' : ' disabled') + '>' + (full ? '✦ 풀세트 장착' : '4/4 모으면 풀세트 장착') + '</button>' +
      '<button type="button" class="bsd-view" data-skin-view="' + sk.id + '">🔍 3D로 보기</button>' +
      '</div></div>';
    return h;
  }
  /* ============================================================
   * v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 상세 모달
   *   · 상단: 완성 X / 43세트 + 총합(스매시·이속·체력·골드)
   *   · 등급별 6행: 등급 · 완성 n/total · 세트당 효과 · 지금 합계
   *   · 하단: 장착과 무관 영구 적용 · 1:1 온라인 공정 캡(+5%) 안내
   * ============================================================ */
  openCollectionSheet() {
    let ov = document.getElementById('coll-modal');
    if (!ov) {
      ov = el('div', 'overlay');
      ov.id = 'coll-modal';
      ov.innerHTML = '<div class="overlay-card coll-card" role="dialog" aria-modal="true" aria-labelledby="coll-title">' +
        '<div class="coll-head"><div><div class="coll-kicker">✨ 4/4 세트 완성</div><h2 id="coll-title">✨ 도감 보유효과</h2></div><button class="coll-close" type="button" aria-label="닫기">✕</button></div>' +
        '<div class="coll-sum" id="coll-sum"></div>' +
        '<div class="coll-list" id="coll-list"></div>' +
        '<p class="coll-foot">4/4 세트를 완성하면 장착하지 않아도 보유효과가 영구 적용돼요.<br>1:1 온라인 대전은 공정 캡 — 전투 스탯(스매시·이속·체력) 보너스가 항목당 최대 +5%까지만 적용돼요. 골드 보너스는 보상에 그대로 적용!</p>' +
        '</div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeCollectionSheet(); });
      ov.querySelector('.coll-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeCollectionSheet(); });
    }
    this._collOpen = true;
    this.renderCollectionSheet();
    ov.classList.remove('hidden');
    try { if (window.I18N && window.I18N.applyDom) window.I18N.applyDom(ov); } catch (e) { /* 무시 */ }
    return true;
  }
  closeCollectionSheet() {
    this._collOpen = false;
    const ov = document.getElementById('coll-modal');
    if (ov) ov.classList.add('hidden');
  }
  renderCollectionSheet() {
    const sum = document.getElementById('coll-sum');
    const list = document.getElementById('coll-list');
    if (!sum || !list) return;
    const c = collectionState();
    sum.innerHTML = '<div class="coll-sets"><b id="coll-sets-n">' + c.sets + '</b>/' + c.total + '<small>세트 완성</small></div>' +
      '<div class="coll-tot" id="coll-tot">' + collectionTotalsText(c) + '</div>';
    list.innerHTML = SKIN_GRADES.map((gd) => {
      const g = c.byGrade[gd.key] || { sets: 0, total: 0 };
      const on = g.sets > 0;
      const bits = COLLECTION_STAT_KEYS.filter((k) => (g[k] || 0) > 0).map((k) => COLLECTION_STAT_NAME[k] + ' +' + collPct(g[k]) + '%');
      return '<div class="coll-row gr-' + gd.key + (on ? ' on' : '') + '" data-grade="' + gd.key + '" style="--gc:' + gd.color + '">' +
        '<div class="cr-l"><b class="cr-name">' + gd.name + '</b><span class="cr-sets">' + g.sets + '/' + g.total + '세트</span></div>' +
        '<div class="cr-rule">세트당 <b>' + collectionGradeRuleText(gd.key) + '</b></div>' +
        '<div class="cr-sum">' + (on ? ('합계 ' + bits.join(' · ')) : '아직 미완성') + '</div>' +
        '</div>';
    }).join('');
  }
  /* ============================================================
   * v1.29.24 — ✨ 등급별 파편 합성 모달
   *   일반→고급 2개 30%(+5%) · 고급→레어 3개 25%(+4%) · 레어→에픽 4개 20%(+3%)
   *   · 에픽→전설 5개 15%(+2%) · 전설→히든 6개 10%(+2%) — 보유 파츠는 절대 깨지지 않음!
   *   · 행마다: 내 보유 N / 필요 M · 현재 성공률 P% · 실패 시 +X% · 합성 버튼
   *   · 합성 탭(0.45~0.7초 가벼운 CSS/DOM 연출):
   *       성공 = 파편들이 가운데로 모여 번쩍 합체 → 새 3D 파츠 클로즈업 결과 팝업([바로 장착]/[확인])
   *       실패 = 파편이 쨍그랑 갈라져 부서지는 파티클 + "확률 +X% UP!" 배지가 위로
   * ============================================================ */
  _evolveGradeChipsHtml(gs) {
    return GRADE_SHARD_KEYS.map((k) => {
      const gd = SKIN_GRADE_BY_KEY[k] || {};
      return '<span class="ev-gs gr-' + k + '" data-grade="' + k + '" style="--gc:' + (gd.color || '#9aa6b0') + '"><i>' + (gd.name || GRADE_SHARD_NAME[k] || k) + '</i><b data-gs="' + k + '">' + (gs[k] || 0) + '</b></span>';
    }).join('');
  }
  openEvolveSheet() {
    let ov = document.getElementById('evolve-modal');
    if (!ov) {
      ov = el('div', 'overlay');
      ov.id = 'evolve-modal';
      ov.innerHTML = '<div class="overlay-card ev-card" role="dialog" aria-modal="true" aria-labelledby="ev-title">' +
        '<div class="ev-head"><div><div class="ev-kicker">✨ 등급별 파편</div><h2 id="ev-title">✨ 파편 합성</h2></div><button class="ev-close" type="button" aria-label="닫기">✕</button></div>' +
        '<div class="ev-sum" id="ev-sum"></div>' +
        '<div class="ev-note" id="ev-note">중복 파츠 1개 = 같은 등급 파편 1개 · 보유 파츠는 절대 사라지지 않아요</div>' +
        '<div class="ev-list" id="ev-list"></div>' +
        '<p class="ev-foot" id="ev-foot">중복으로 받은 파편을 모아 윗등급 새 파츠로 합성해요! 실패해도 기존 라켓은 안 사라지고, 다음 성공 확률이 올라가요.</p>' +
        '<div class="ev-stage" id="ev-stage" aria-hidden="true"></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeEvolveSheet(); });
      ov.querySelector('.ev-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeEvolveSheet(); });
      ov.querySelector('#ev-list').addEventListener('click', (e) => {
        const b = e.target.closest('[data-evolve-try]');
        if (!b) return;
        this.evolveTap(b.dataset.evolveTry);
      });
    }
    this._evolveOpen = true;
    /* v1.29.24 — 합성 모달이 화면을 덮는 동안 가방 3D 히어로(rAF·WebGL)를 잠시 내려 연출·탭 반응이 끊기지 않게(A25 렉 0) */
    try { const vw0 = this.viewer || (this.game && this.game.viewer); if (vw0) { if (vw0.closeInline) vw0.closeInline(); if (vw0.closeCharInline) vw0.closeCharInline(); } } catch (e) { /* 무시 */ }
    this.renderEvolveSheet();
    ov.classList.remove('hidden');
    try { if (window.I18N && window.I18N.applyDom) window.I18N.applyDom(ov); } catch (e) { /* 무시 */ }
    return true;
  }
  closeEvolveSheet() {
    this._evolveOpen = false;
    this._evolving = false;
    if (this._evTimer) { clearTimeout(this._evTimer); this._evTimer = 0; }
    if (this._evUpTimer) { clearTimeout(this._evUpTimer); this._evUpTimer = 0; }
    this.closeCraftResult();
    const stage = document.getElementById('ev-stage');
    if (stage) stage.innerHTML = '';
    const card = document.querySelector('#evolve-modal > .ev-card');
    if (card) card.classList.remove('ev-fail', 'ev-win', 'ev-busy');
    const ov = document.getElementById('evolve-modal');
    if (ov) ov.classList.add('hidden');
    /* 모달을 닫으면 가방 3D 히어로를 다시 올립니다(모달 열려 있는 동안은 내려 둠) */
    if (this.menuTab === 'bag') { try { this.renderBag(); } catch (e) { /* 무시 */ } }
  }
  renderEvolveSheet() {
    const list = document.getElementById('ev-list');
    if (!list) return;
    const info = evolveInfo();
    const gs = gradeShardsSnapshot();
    const sumEl = document.getElementById('ev-sum');
    if (sumEl) sumEl.innerHTML = this._evolveGradeChipsHtml(gs);
    const bb = document.getElementById('bag-shard-count');
    if (bb) bb.textContent = String(gradeShardTotal());
    list.innerHTML = info.map((t) => {
      const pct = Math.round(t.chance);
      const btnTxt = t.allOwned ? '완성' : (t.can ? '합성' : '파편 부족');
      const btnCls = 'ev-btn' + (t.can ? ' on' : (t.allOwned ? ' all' : ' poor'));
      const line2 = t.allOwned
        ? '<b class="ev-done" data-allown="1">모든 ' + t.toName + ' 파츠 완성!</b>'
        : '<span class="ev-have"><span class="ev-hv-l">내 보유</span> <b data-have="' + t.have + '">' + t.have + '</b> <span class="ev-hv-s">/ 필요</span> <b data-need="' + t.cost + '">' + t.cost + '</b></span>';
      const subTxt = t.toName + ' 파츠 ' + (t.total - t.left) + '/' + t.total + (t.pity ? ' · 실패 ' + t.pity + '회 보정' : '');
      return '<div class="ev-row' + (t.can ? ' ready' : ' poor') + (t.guaranteed ? ' guar' : '') + (t.allOwned ? ' allowned' : '') + '" data-ev="' + t.key + '" data-can="' + (t.can ? '1' : '0') + '" data-have="' + t.have + '" data-need="' + t.cost + '" data-left="' + t.left + '" data-chance="' + pct + '" style="--fc:' + t.fromColor + ';--tc:' + t.toColor + '">' +
        '<div class="ev-grades"><span class="ev-g from">' + t.fromName + '</span><i class="ev-arrow" aria-hidden="true">↓</i><span class="ev-g to">' + t.toName + '</span></div>' +
        '<div class="ev-mid">' +
          '<div class="ev-line1"><b class="ev-chance">성공률 ' + pct + '%</b>' + (t.guaranteed ? '<span class="ev-guar" data-guar="1">확정!</span>' : '<span class="ev-step">실패 시 +' + t.step + '%</span>') + '</div>' +
          '<div class="ev-line2">' + line2 + '</div>' +
          '<small class="ev-sub">' + subTxt + '</small>' +
        '</div>' +
        '<button type="button" class="' + btnCls + '" data-evolve-try="' + t.key + '"' + (t.can ? '' : ' aria-disabled="true"') + '>' + btnTxt + '</button>' +
        '</div>';
    }).join('');
  }
  /** v1.29.24 — 합성 연출 상태(검증용): 부서짐/합체 클래스·노드·UP 배지 */
  craftFxState() {
    const fx = Object.assign({}, this._craftFx || {});
    const stage = document.getElementById('ev-stage');
    const card = document.querySelector('#evolve-modal > .ev-card');
    fx.stageNodes = stage ? stage.children.length : 0;
    fx.shards = stage ? stage.querySelectorAll('.ev-sh').length : 0;
    fx.halves = stage ? stage.querySelectorAll('.ev-sh.half').length : 0;
    fx.sparks = stage ? stage.querySelectorAll('.ev-spark').length : 0;
    fx.up = stage && stage.querySelector('.ev-up') ? stage.querySelector('.ev-up').textContent : '';
    fx.flash = !!(stage && stage.querySelector('.ev-flash'));
    fx.winClass = !!(card && card.classList.contains('ev-win'));
    fx.failClass = !!(card && card.classList.contains('ev-fail'));
    fx.busyClass = !!(card && card.classList.contains('ev-busy'));
    fx.evolving = !!this._evolving;
    return fx;
  }
  /** v1.29.24 — 합성 연출 시작: 성공(합체 섬광) / 실패(쨍그랑 부서짐 + 확률 UP! 배지) */
  _craftFxStart(key, r) {
    const stage = document.getElementById('ev-stage');
    const card = document.querySelector('#evolve-modal > .ev-card');
    if (!stage || !card) return;
    if (this._evTimer) { clearTimeout(this._evTimer); this._evTimer = 0; }
    if (this._evUpTimer) { clearTimeout(this._evUpTimer); this._evUpTimer = 0; }
    stage.innerHTML = '';
    const sr = stage.getBoundingClientRect();
    const row = stage.parentNode ? stage.parentNode.querySelector('#ev-list .ev-row[data-ev="' + key + '"]') : null;
    const rr = row ? row.getBoundingClientRect() : sr;
    const ax = rr.left - sr.left + rr.width * 0.5;
    const ay = rr.top - sr.top + rr.height * 0.5;
    const cx = sr.width * 0.5, cy = sr.height * 0.46;
    const gd = SKIN_GRADE_BY_KEY[r.from] || {};
    const tc = SKIN_GRADE_BY_KEY[r.to] || {};
    const col = gd.color || '#ffe27a';
    const col2 = tc.color || '#ffd24a';
    const n = Math.max(2, Math.min(6, r.cost || 2));
    const mk = (cls) => { const s = document.createElement('span'); s.className = cls; s.style.setProperty('--sc', col); return s; };
    const anim = (elm, kf, opt) => { try { if (elm.animate) elm.animate(kf, opt); } catch (e) { /* 무시 */ } };
    card.classList.add('ev-busy');
    if (r.success) {
      /* 성공: 파편들이 가운데로 모여 번쩍 합체 */
      for (let i = 0; i < n; i++) {
        const a = (Math.PI * 2 * i) / n + 0.5;
        const rad = 34 + (i % 2) * 10;
        const sx = cx + Math.cos(a) * rad, sy = cy + Math.sin(a) * rad * 0.8;
        const el2 = mk('ev-sh');
        el2.innerHTML = '<i></i>';
        stage.appendChild(el2);
        anim(el2, [
          { transform: 'translate(' + sx + 'px,' + sy + 'px) rotate(' + (-40 + i * 24) + 'deg) scale(.72)', opacity: 0 },
          { opacity: 1, offset: 0.18 },
          { transform: 'translate(' + (cx + Math.cos(a) * 6) + 'px,' + (cy + Math.sin(a) * 6) + 'px) rotate(200deg) scale(.32)', opacity: 0.9, offset: 0.86 },
          { transform: 'translate(' + cx + 'px,' + cy + 'px) rotate(260deg) scale(.1)', opacity: 0 },
        ], { duration: 420, delay: i * 24, easing: 'cubic-bezier(.45,0,.2,1)', fill: 'both' });
      }
      const fl = document.createElement('span');
      fl.className = 'ev-flash';
      fl.style.left = cx + 'px'; fl.style.top = cy + 'px';
      fl.style.setProperty('--tc', col2);
      stage.appendChild(fl);
      anim(fl, [
        { transform: 'translate(-50%,-50%) scale(.25)', opacity: 0 },
        { transform: 'translate(-50%,-50%) scale(.9)', opacity: 1, offset: 0.35 },
        { transform: 'translate(-50%,-50%) scale(2.5)', opacity: 0 },
      ], { duration: 300, delay: 390, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'both' });
      const core = document.createElement('span');
      core.className = 'ev-core';
      core.style.left = cx + 'px'; core.style.top = cy + 'px'; core.style.setProperty('--tc', col2);
      if (r.piece) core.innerHTML = '<img src="' + partIconSrc(r.piece.skinId, r.piece.part) + '" alt="" width="160" height="160" draggable="false">';
      stage.appendChild(core);
      anim(core, [
        { transform: 'translate(-50%,-50%) scale(.2) rotate(-16deg)', opacity: 0 },
        { transform: 'translate(-50%,-50%) scale(1.12) rotate(0deg)', opacity: 1, offset: 0.55 },
        { transform: 'translate(-50%,-50%) scale(1) rotate(0deg)', opacity: 1 },
      ], { duration: 260, delay: 430, easing: 'cubic-bezier(.2,1.5,.4,1)', fill: 'both' });
      card.classList.remove('ev-fail'); card.classList.add('ev-win');
      this._craftFx = { key: r.key, result: 'success', phase: 'gather', running: true, at: Date.now(), nodes: n + 2, shards: n,
        step: r.step, chance: r.chance, nextChance: r.nextChance, delta: r.nextChance - r.chance, piece: r.piece ? r.piece.id : '', upTxt: '' };
      this._evTimer = setTimeout(() => {
        this._evTimer = 0;
        this._evolving = false;
        card.classList.remove('ev-busy');
        if (this._craftFx) { this._craftFx.running = false; this._craftFx.phase = 'done'; }
        this.openCraftResult(r);
        try { stage.innerHTML = ''; } catch (e) { /* 무시 */ }
      }, 640);
    } else {
      /* 실패: 파편이 쨍그랑 갈라져 부서지며 튀고 + 확률 UP! 배지가 위로 떠오름 */
      for (let i = 0; i < n; i++) {
        const a = (Math.PI * 2 * i) / n + 0.35;
        const dx = Math.cos(a), dy = Math.sin(a) - 0.25;
        const startX = ax + dx * 8, startY = ay + dy * 6;
        for (let h = 0; h < 2; h++) {
          const el2 = mk('ev-sh half ' + (h ? 'r' : 'l'));
          el2.innerHTML = '<i></i>';
          stage.appendChild(el2);
          anim(el2, [
            { transform: 'translate(' + startX + 'px,' + startY + 'px) rotate(0deg) scale(.8)', opacity: 0, offset: 0 },
            { opacity: 1, offset: 0.1 },
            { transform: 'translate(' + (startX + (h ? 2 : -2) + dx * 3) + 'px,' + (startY - 2) + 'px) rotate(' + (h ? 12 : -12) + 'deg) scale(.86)', opacity: 1, offset: 0.26 },
            { transform: 'translate(' + (ax + dx * (46 + i * 8) + (h ? 10 : -10)) + 'px,' + (ay + dy * (42 + i * 6) + 24) + 'px) rotate(' + (h ? 110 : -110) + 'deg) scale(.62)', opacity: 1, offset: 0.62 },
            { transform: 'translate(' + (ax + dx * (70 + i * 10) + (h ? 14 : -14)) + 'px,' + (ay + dy * (64 + i * 8) + 34) + 'px) rotate(' + (h ? 210 : -210) + 'deg) scale(.36)', opacity: 0, offset: 1 },
          ], { duration: 660, delay: 40 + i * 12, easing: 'linear', fill: 'both' });
        }
      }
      for (let i = 0; i < 6; i++) {
        const a = (Math.PI * 2 * i) / 6 + 0.2;
        const sp = document.createElement('span');
        sp.className = 'ev-spark';
        sp.style.setProperty('--sc', col);
        stage.appendChild(sp);
        anim(sp, [
          { transform: 'translate(' + (ax + Math.cos(a) * 6) + 'px,' + (ay + Math.sin(a) * 6) + 'px) scale(1)', opacity: 0 },
          { opacity: 1, offset: 0.2 },
          { transform: 'translate(' + (ax + Math.cos(a) * (70 + i * 5)) + 'px,' + (ay + Math.sin(a) * (62 + i * 4) + 26) + 'px) scale(.2)', opacity: 0 },
        ], { duration: 560, delay: 70, easing: 'ease-out', fill: 'both' });
      }
      const ring = document.createElement('span');
      ring.className = 'ev-burst';
      ring.style.left = Math.round(ax) + 'px'; ring.style.top = Math.round(ay) + 'px';
      ring.style.setProperty('--sc', col);
      stage.appendChild(ring);
      anim(ring, [
        { transform: 'translate(-50%,-50%) scale(.2)', opacity: 0 },
        { transform: 'translate(-50%,-50%) scale(.7)', opacity: .95, offset: .25 },
        { transform: 'translate(-50%,-50%) scale(1.8)', opacity: 0 },
      ], { duration: 400, delay: 60, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'both' });
      const up = document.createElement('span');
      up.className = 'ev-up';
      up.style.left = Math.round(ax) + 'px'; up.style.top = Math.round(ay - 6) + 'px';
      up.style.setProperty('--tc', col2);
      up.textContent = '확률 +' + (r.nextChance - r.chance) + '% UP!';
      stage.appendChild(up);
      anim(up, [
        { transform: 'translate(-50%,-40%) scale(.65)', opacity: 0, offset: 0 },
        { transform: 'translate(-50%,-110%) scale(1.14)', opacity: 1, offset: 0.16 },
        { transform: 'translate(-50%,-150%) scale(1)', opacity: 1, offset: 0.7 },
        { transform: 'translate(-50%,-230%) scale(.94)', opacity: 0, offset: 1 },
      ], { duration: 1150, delay: 70, easing: 'linear', fill: 'both' });
      card.classList.remove('ev-win'); void card.offsetWidth; card.classList.add('ev-fail');
      this._craftFx = { key: r.key, result: 'fail', phase: 'shatter', running: true, at: Date.now(), nodes: n * 2 + 8, shards: n * 2, halves: n * 2, sparks: 6,
        step: r.step, chance: r.chance, nextChance: r.nextChance, delta: r.nextChance - r.chance, upTxt: up.textContent, piece: '' };
      this._evTimer = setTimeout(() => {
        this._evTimer = 0;
        this._evolving = false;
        card.classList.remove('ev-busy', 'ev-fail');
        if (this._craftFx) { this._craftFx.running = false; this._craftFx.phase = 'done'; }
        try { stage.querySelectorAll(':scope > :not(.ev-up)').forEach((n) => n.remove()); } catch (e) { /* 무시 */ }
      }, 600);
      this._evUpTimer = setTimeout(() => {
        this._evUpTimer = 0;
        try { if (up.parentNode) up.parentNode.removeChild(up); } catch (e) { /* 무시 */ }
      }, 1350);
    }
  }
  evolveTap(key, opt) {
    const t = shardEvolveTier(key);
    if (!t) return { ok: false, reason: 'tier' };
    if (this._evolving) return { ok: false, reason: 'busy' };
    const g = this.game || {};
    const info = evolveInfo().find((x) => x.key === t.key);
    if (info && info.allOwned) {
      toast('모든 ' + info.toName + ' 파츠 완성!');
      return { ok: false, reason: 'full', allOwned: true, grade: t.from };
    }
    const rng = opt && typeof opt.rng === 'function' ? opt.rng : undefined;
    const r = evolveByShards(t.key, rng);
    if (!r.ok) {
      if (r.reason === 'shard') {
        const nm = (SKIN_GRADE_BY_KEY[t.from] || {}).name || t.from;
        toast('중복 ' + nm + ' 파츠를 얻으면 쌓여요!');
        try { g.sfx.ui(); } catch (e) { /* 무시 */ }
      }
      this.renderEvolveSheet();
      return r;
    }
    this._evolving = true;
    this._evolveOpen = true;
    this.renderEvolveSheet();
    try { this.renderBag(); } catch (e) { /* 무시 */ }
    this._craftFxStart(t.key, r);
    if (r.success) {
      try { g.sfx.unlock(); } catch (e) { /* 무시 */ }
    } else {
      try { g.sfx.lose && g.sfx.lose(); } catch (e) { /* 무시 */ }
      toast('😢 합성 실패… ' + r.fromName + ' 파편 ' + r.cost + '개 소모 · 다음 성공률 ' + Math.round(r.nextChance) + '% (+' + (r.nextChance - r.chance) + '% UP!)');
    }
    return r;
  }
  /* ============================================================
   * v1.29.24 — ✨ 합성 성공 결과 팝업: 새 3D 파츠 클로즈업 + [바로 장착] / [확인]
   *   · 파츠는 성공 즉시 가방에 자동 저장(evolveByShards 가 지급·persist 완료) — 잃어버릴 일 0
   *   · [바로 장착] = 그 파츠를 즉시 장착(equipSkinPiece + applyRacket) · [확인] = 가방에 보관하고 닫기
   * ============================================================ */
  openCraftResult(r) {
    const pc = r && r.piece;
    if (!pc) return false;
    const gd = SKIN_GRADE_BY_KEY[pc.rarity] || SKIN_GRADE_BY_KEY.n;
    const bl = skinBonusLines(pc.skinId);
    let ov = document.getElementById('craft-result');
    if (!ov) {
      ov = el('div', 'overlay craft-res hidden');
      ov.id = 'craft-result';
      ov.innerHTML = '<div class="overlay-card crs-card" role="dialog" aria-modal="true" aria-labelledby="crs-title"></div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', (e) => {
        const eq = e.target.closest('[data-craft-equip]');
        if (eq) { this.equipCraftResult(eq.dataset.craftEquip); return; }
        if (e.target.closest('[data-craft-ok]')) { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeCraftResult(); return; }
        if (e.target === ov) this.closeCraftResult();
      });
    }
    const card = ov.querySelector('.crs-card');
    card.style.setProperty('--gc', gd.color || '#ffd24a');
    card.dataset.piece = pc.id;
    card.dataset.grade = pc.rarity || 'n';
    card.innerHTML = '<div class="crs-head"><div class="crs-kicker">✨ 합성 성공!</div><span class="crs-gradebadge">' + this._gradeGlyph(pc.rarity || 'n') + ' ' + gd.name + ' ' + gd.grade + '등급</span></div>' +
      '<div class="crs-stage">' +
        '<span class="crs-ray" aria-hidden="true"></span>' +
        '<img class="crs-part" src="' + partIconSrc(pc.skinId, pc.part) + '" alt="" width="160" height="160" draggable="false">' +
        '<em class="crs-new">NEW!</em>' +
      '</div>' +
      '<h2 id="crs-title">' + pc.name + '</h2>' +
      '<div class="crs-sub"><span class="crs-count">' + (pc.owned || 0) + '/' + (pc.total || 4) + ' 파츠</span>' + (pc.fullSet ? '<span class="crs-full">🏆 4/4 풀세트 완성!</span>' : '') + '</div>' +
      '<div class="crs-lines"><em class="crs-l1">📊 ' + bl.stat + '</em><em class="crs-l2">✦ ' + bl.passive + '</em></div>' +
      '<p class="crs-saved">🎒 가방에 자동 저장됐어요</p>' +
      '<div class="crs-btns">' +
        '<button type="button" class="crs-btn equip" data-craft-equip="' + pc.id + '">바로 장착</button>' +
        '<button type="button" class="crs-btn ok" data-craft-ok="1">확인</button>' +
      '</div>';
    this._craftResult = { pieceId: pc.id, skinId: pc.skinId, skinName: pc.skinName, name: pc.name, part: pc.part, label: pc.label,
      rarity: pc.rarity, owned: pc.owned || 0, total: pc.total || SKIN_PART_ORDER.length, fullSet: !!pc.fullSet, equipped: false };
    this._crsOpen = true;
    ov.classList.remove('hidden');
    try { if (window.I18N && window.I18N.applyDom) window.I18N.applyDom(ov); } catch (e) { /* 무시 */ }
    return true;
  }
  closeCraftResult() {
    this._crsOpen = false;
    const ov = document.getElementById('craft-result');
    if (ov) ov.classList.add('hidden');
    return true;
  }
  craftResultState() {
    const ov = document.getElementById('craft-result');
    const open = !!(ov && !ov.classList.contains('hidden'));
    const card = ov ? ov.querySelector('.crs-card') : null;
    const img = card ? card.querySelector('.crs-part') : null;
    const eq = card ? card.querySelector('[data-craft-equip]') : null;
    const ok = card ? card.querySelector('[data-craft-ok]') : null;
    return { open, pieceId: (this._craftResult || {}).pieceId || '', piece: Object.assign({}, this._craftResult || {}),
      title: (document.getElementById('crs-title') || {}).textContent || '',
      img: img ? img.getAttribute('src') : '', imgLoaded: !!(img && img.complete && img.naturalWidth > 0),
      equipTxt: eq ? eq.textContent : '', okTxt: ok ? ok.textContent : '',
      txt: card ? card.textContent.replace(/\s+/g, ' ').trim() : '' };
  }
  equipCraftResult(pieceId) {
    const g = this.game || {};
    const r = equipSkinPiece(pieceId);
    if (!r || !r.ok) { toast('장착할 수 없어요'); return r || { ok: false }; }
    try { g.sfx.buy(); } catch (e) { /* 무시 */ }
    if (g.applyRacket) g.applyRacket();
    toast('🏸 ' + r.piece.name + ' 장착!' + (r.equippedSkin ? ' (' + r.piece.skinName + ' 4/4 풀세트)' : ''));
    try { this.refreshMenu(); this.renderBag(); if (this._evolveOpen) this.renderEvolveSheet(); } catch (e) { /* 무시 */ }
    if (g.onPieceEquipped) g.onPieceEquipped(pieceId, r);
    this._craftResult = Object.assign({}, this._craftResult || {}, { equipped: true });
    this.closeCraftResult();
    return r;
  }
  /* ============================================================
   * v1.29.24 — 📖 튜토리얼 상세 가이드 모달 (설정 → 튜토리얼 상세 가이드)
   *   ① 이동 & 기본 조작 ② 구질 5종(스와이프 3구간) ③ 성장 & 보상 루프 ④ 조 승급 & 보스전
   * ============================================================ */
  openTutGuide() {
    let ov = document.getElementById('tut-guide-modal');
    if (!ov) {
      const shots = [
        { k: 'clear', n: '클리어', c: '#4aa3ff', g: '↑', how: '뒤(후위)에서 위로 길고 세게 — 상대 뒷코트 깊숙이' },
        { k: 'drop', n: '드롭', c: '#5fe0a8', g: '↑', how: '뒤에서 위로 살살 — 네트 앞에 살짝 떨어뜨리기' },
        { k: 'under', n: '언더', c: '#ffd24a', g: '↑', how: '앞·가운데에서 위로 세게 — 높게 띄우는 수비 리프트' },
        { k: 'hairpin', n: '헤어핀', c: '#ff9ec4', g: '↑', how: '네트 앞에서 살살 — 네트에 바짝 붙여 흘리기' },
        { k: 'smash', n: '스매시', c: '#ff6b5a', g: '↓', how: '높이 뜬 공을 아래로 쫙 — 빠르게 내려꽂기' },
      ];
      const shotHtml = shots.map((s) =>
        '<div class="tg-shot" data-shot="' + s.k + '" style="--sc:' + s.c + '">' +
        '<span class="tg-badge"><i aria-hidden="true">' + s.g + '</i><b>' + s.n + '</b></span>' +
        '<small>' + s.how + '</small></div>').join('');
      const phoneSvg = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="2.6"/><path d="M10.5 18.5h3"/></svg>';
      const steps = [
        { c: '#4aa3ff', t: '이동 · 조이스틱', d: '왼쪽 조이스틱을 밀어 빛나는 원으로 — 이동이 풋워크의 시작!' },
        { c: '#5fe0a8', t: '서브', d: '위로 툭 ↑ — 한 번 그으면 서브 완성' },
        { c: '#ffd24a', t: '리시브', d: '느린 공을 아무 방향으로 1번만 넘기면 돼요' },
        { c: '#ff6b5a', t: '스매시', d: '높이 뜬 찬스 공을 아래로 쫙 ↓' },
        { c: '#a678ff', t: '점프 · 질풍스텝', d: '점프 버튼으로 공중 스매시 · 질풍스텝 스킬로 순간 가속' },
      ];
      const stepHtml = steps.map((s) =>
        '<div class="tg-step" style="--sc:' + s.c + '"><i class="tg-dot" aria-hidden="true"></i><b>' + s.t + '</b><small>' + s.d + '</small></div>').join('');
      ov = el('div', 'overlay');
      ov.id = 'tut-guide-modal';
      ov.innerHTML = '<div class="overlay-card tg-card" role="dialog" aria-modal="true" aria-labelledby="tg-title">' +
        '<div class="tg-head"><div><div class="tg-kicker">📖 가이드</div><h2 id="tg-title">튜토리얼 상세 가이드</h2></div>' +
        '<button class="tg-close" type="button" aria-label="닫기">✕</button></div>' +
        '<div class="tg-body" id="tg-body">' +
          '<section class="tg-sec" data-sec="control"><h3><span class="tg-no">1</span>이동 &amp; 기본 조작</h3>' +
            '<div class="tg-steps">' + stepHtml + '</div></section>' +
          '<section class="tg-sec" data-sec="shots"><h3><span class="tg-no">2</span>구질 5종 · 스와이프 3구간</h3>' +
            '<div class="tg-shots">' + shotHtml + '</div>' +
            '<p class="tg-note">세기는 스와이프 속도 — 천천히/짧게는 살살, 길고 빠르게는 세게!</p></section>' +
          '<section class="tg-sec" data-sec="growth"><h3><span class="tg-no">3</span>성장 &amp; 보상 루프</h3>' +
            '<div class="tg-flow">' +
              '<div class="tg-flow-row" data-flow="chest"><b>🎁 상자 개봉</b><small>기다리면 무료 · <b>🔑 열쇠 즉시</b> — 시합 승리마다 상자 100%!</small></div>' +
              '<div class="tg-flow-row" data-flow="bag"><b>🎒 가방 → 파츠 장착</b><small>프레임 · 거트 · 그립 · 샤프트 4파츠를 모아 장착</small></div>' +
              '<div class="tg-flow-row" data-flow="evolve"><b>✨ 중복 → 등급 파편 → 파편 합성</b><small>중복 파츠는 그 등급 파편 +1 · 실패해도 보유 파츠는 <b>파괴 X</b> · 실패마다 성공 확률 UP!</small></div>' +
              '<div class="tg-flow-row" data-flow="streak"><b>🔥 15연승 → 🔑 열쇠 +1</b><small>연승할수록 열쇠가 쌓여 상자를 더 빨리 열어요</small></div>' +
            '</div></section>' +
          '<section class="tg-sec" data-sec="league"><h3><span class="tg-no">4</span>조 승급 &amp; 보스전</h3>' +
            '<div class="tg-league">' +
              '<div class="tg-league-row" data-lg="promo"><b>🏅 조 승급</b><small>D조 → C조 → B~A조 → 자강조 → 선수 — 트로피를 쌓으면 승급 BOSS전이 열려요</small></div>' +
              '<div class="tg-league-row" data-lg="boss"><b>🔥 보스 5종</b><small>네트 마스터 · 철벽 리시버 · 스매시 헌터 · 코트 지배자 · 전설 챔피언</small></div>' +
              '<div class="tg-league-row" data-lg="premium"><b>👑 프리미엄 풀세트 박스</b><small>리그별 최대 1% 잭팟 드롭 — 4파츠 풀세트 100% 확정 (챌린저 · 프로 · 그랜드 마스터)</small></div>' +
            '</div></section>' +
        '</div>' +
        '<div class="tg-foot"><button class="tg-ok primary-btn small" type="button">확인</button></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeTutGuide(); });
      ov.querySelector('.tg-close').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeTutGuide(); });
      ov.querySelector('.tg-ok').addEventListener('click', () => { try { this.game.sfx.ui(); } catch (e) { /* 무시 */ } this.closeTutGuide(); });
    }
    this._tutGuideOpen = true;
    ov.classList.remove('hidden');
    const body = ov.querySelector('#tg-body'); if (body) body.scrollTop = 0;
    return true;
  }
  closeTutGuide() {
    this._tutGuideOpen = false;
    const ov = document.getElementById('tut-guide-modal');
    if (ov) ov.classList.add('hidden');
    return true;
  }
  tutGuideState() {
    const ov = document.getElementById('tut-guide-modal');
    if (!ov) return { exists: false, visible: false };
    const card = ov.querySelector('.tg-card');
    const b = card ? card.getBoundingClientRect() : null;
    return { exists: true, visible: !ov.classList.contains('hidden'), open: !!this._tutGuideOpen,
      title: (document.getElementById('tg-title') || {}).textContent || '',
      sections: [...ov.querySelectorAll('.tg-sec')].map((s) => s.dataset.sec),
      shots: [...ov.querySelectorAll('.tg-shot')].map((s) => s.dataset.shot),
      flow: [...ov.querySelectorAll('.tg-flow-row')].map((s) => s.dataset.flow),
      leagues: [...ov.querySelectorAll('.tg-league-row')].map((s) => s.dataset.lg),
      card: b ? [Math.round(b.width), Math.round(b.height)] : null,
      sw: ov.scrollWidth, cw: ov.clientWidth }; }
  renderBag(opt) {
    const body = $('#bag-body');
    if (!body) return;
    const pane = document.querySelector('.menu-pane[data-pane="bag"]');
    const keepTop = (pane && !(opt && opt.resetScroll)) ? pane.scrollTop : 0;
    const rk = racket();
    const curSkin = save.equippedSkin ? skinById(save.equippedSkin) : null;
    /* v1.28.70 — 상단 '내 장착 세트' 썬네일: 장착 스킨 cfg 로 라켓을 그립니다.
     *  v1.28.91 — 가방 히어로 3D 라켓도 예외 없이 equippedParts(프레임/거트/그립/샤프트 각각) 합성 cfg 를 사용 →
     *   파츠를 바꾸면 히어로가 즉시 그 조합으로 다시 그려집니다. */
    const rkBag = Object.assign({}, curSkin && curSkin.cfg ? equippedPartsCfg(curSkin.cfg) : rk, { evo: save.evo | 0 });
    const owned = ownedSkins();
    const kc = keysCount();
    const price = keyPrice();
    const gNow = save.playerGender === 'female' ? 'female' : 'male';
    const mainTab = ['racket', 'skill', 'court', 'gut', 'parts'].indexOf(this.bagMainTab) >= 0 ? this.bagMainTab : 'racket';
    this.bagMainTab = mainTab;
    let html = '';
    /* 0) v1.28.69 — 상단 '내 장착 세트' 쇼케이스 (LV·EXP · 라켓 · 슬롯 3칸 · 빠른 액션 2개) */
    html += this._bagSetHtml(gNow, rkBag, curSkin, kc, price);
    /* 0-1) 하단 4탭: 라켓 / 스킬 / 코트·의상 / 내 거트 */
    html += this._bagTabsHtml(mainTab);
    if (mainTab === 'racket') {
      /* 1) 라켓 스킨 컬렉션 — 기본 '보유 중' / '도감 전체 (31)' 탭에서 미보유·6등급 필터 */
      const tab = this.bagTab === 'codex' ? 'codex' : 'owned';
      const total = RACKET_SKINS.length;
      const ownedList = RACKET_SKINS.filter((sk) => owned.indexOf(sk.id) >= 0);
      const gradeCounts = SKIN_GRADES.map((gd) => {
        const list = RACKET_SKINS.filter((sk) => sk.rarity === gd.key);
        const ps = piecesOfGrade(gd.key).length;
        return { gd, total: list.length, own: list.filter((sk) => owned.indexOf(sk.id) >= 0).length, pieces: ps, ownP: ownedPieceCountByGrade(gd.key) };
      });
      const bf = (this.bagFilter === 'all' || SKIN_GRADE_BY_KEY[this.bagFilter]) ? this.bagFilter : 'all';
      /* v1.28.91 — 124피스: '보유 중' = 파츠 1개 이상 모은 스킨 · '도감 전체 (31)' = 31종 전체 */
      const ownedAnyList = RACKET_SKINS.filter((sk) => skinPartCount(sk.id) > 0).sort((a, b) => skinPartCount(b.id) - skinPartCount(a.id));
      const shownSkins = tab === 'owned'
        ? ownedAnyList
        : RACKET_SKINS.filter((sk) => bf === 'all' || sk.rarity === bf);
      const curGd2 = bf === 'all' ? null : SKIN_GRADE_BY_KEY[bf];
      const pieceNow = ownedPieceCount();
      const secCount = tab === 'owned'
        ? ('파츠 ' + pieceNow + '/' + PIECE_TOTAL + ' · 풀세트 ' + owned.length + '종')
        : (curGd2
          ? (curGd2.name + ' 파츠 ' + (gradeCounts.find((x) => x.gd.key === bf) || { ownP: 0 }).ownP + ' / ' + piecesOfGrade(bf).length + ' · 상자에서 획득')
          : ('파츠 ' + pieceNow + ' / ' + PIECE_TOTAL + ' · ' + total + '종 ' + PIECE_TOTAL + '피스'));
      html += '<section class="bag-sec bag-skins-sec bag-panel" id="bag-skins" data-bagpanel="racket" role="tabpanel" aria-labelledby="bag-tab-racket"><div class="bag-sec-head"><span>🏸 라켓 스킨 · ' + total + '종 ' + PIECE_TOTAL + '피스</span><small id="bag-skin-count">' + secCount + '</small></div>';
      html += '<div class="bag-tabs" role="tablist" aria-label="가방 스킨 보기">' +
        '<button type="button" class="bg-tab' + (tab === 'owned' ? ' active' : '') + '" role="tab" aria-selected="' + (tab === 'owned') + '" data-bagtab="owned"><b>보유 중</b><i>(' + ownedAnyList.length + ')</i></button>' +
        '<button type="button" class="bg-tab' + (tab === 'codex' ? ' active' : '') + '" role="tab" aria-selected="' + (tab === 'codex') + '" data-bagtab="codex"><b>도감 전체</b><i>(' + total + '종)</i></button>' +
        '</div>';
      /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 요약 바 (가방/도감 상단 · 탭하면 등급별 상세 모달) */
      const collNow = collectionState();
      html += '<button type="button" class="bag-coll' + (collNow.sets > 0 ? ' has' : '') + '" id="bag-coll-bar" data-coll-open="1" aria-label="도감 보유효과 상세 보기">' +
        '<span class="bcb-top"><i class="bcb-ico" aria-hidden="true">✨</i><b>도감 보유효과</b><em class="bcb-sets" id="bag-coll-sets">' + collNow.sets + '/' + collNow.total + '세트</em><i class="bcb-arrow" aria-hidden="true">›</i></span>' +
        '<span class="bcb-stats" id="bag-coll-stats">' + collectionTotalsText(collNow) + '</span>' +
        '</button>';
      /* v1.29.24 — ✨ 등급별 파편 보유량 + 파편 합성 모달 열기 (가방 스킨 상세/도감 어디서든) */
      const gsNow = gradeShardsSnapshot();
      const shardNow = gradeShardTotal();
      html += '<div class="bag-shard-bar" id="bag-shard-bar" data-shards="' + shardNow + '" data-grade-shards="' + GRADE_SHARD_KEYS.map((k) => k + ':' + (gsNow[k] || 0)).join(',') + '">' +
        '<span class="bsb-l"><i class="bsb-ico" aria-hidden="true">✨</i> <span class="bsb-txt">내 파편</span> <b id="bag-shard-count">' + shardNow + '</b></span>' +
        '<button type="button" class="bsb-btn" data-evolve-open="1">✨ 파편 합성 ›</button></div>';
      if (tab === 'codex') {
        html += '<div class="bag-filters" role="tablist" aria-label="스킨 등급 필터">' +
          '<button type="button" class="bf-tab' + (bf === 'all' ? ' active' : '') + '" role="tab" aria-selected="' + (bf === 'all') + '" data-bagfilter="all"><b>전체</b><i>' + pieceNow + '/' + PIECE_TOTAL + '</i></button>' +
          gradeCounts.map(({ gd, ownP, pieces }) =>
            '<button type="button" class="bf-tab gr-' + gd.key + (bf === gd.key ? ' active' : '') + '" role="tab" aria-selected="' + (bf === gd.key) + '" data-bagfilter="' + gd.key + '" style="--gc:' + gd.color + '"><b>' + gd.name + '</b><i>' + ownP + '/' + pieces + '</i></button>').join('') +
          '</div>';
        const auxOpen = !!this.bagAuxOpen;
        html += '<div class="bag-aux' + (auxOpen ? ' open' : '') + '" id="bag-aux">' +
          '<button type="button" class="bag-aux-toggle" data-bagaux aria-expanded="' + (auxOpen ? 'true' : 'false') + '" aria-controls="bag-aux-body">' +
            '<span class="bat-ico" aria-hidden="true">✦</span><b>속성 진화 5선 · 등급 안내</b><span class="bat-sub">' + (auxOpen ? '접기' : '펼치기') + '</span><i class="bat-arrow" aria-hidden="true">' + (auxOpen ? '▴' : '▾') + '</i>' +
          '</button>' +
          '<div class="bag-aux-body" id="bag-aux-body"' + (auxOpen ? '' : ' hidden') + '>' +
            '<div class="bag-tier-legend" id="bag-tier-legend">' +
            SKIN_GRADES.map((gd) => {
              const gv = SKIN_GRADE_VISUAL[gd.key] || {};
              return '<span class="btl gr-' + gd.key + '" data-tier="' + gd.key + '" style="--gc:' + gd.color + '" title="' + (gv.desc || '') + '"><i></i>' + gd.name + ' <em>' + (gv.style || '') + '</em></span>';
            }).join('') + '</div>' +
            '<div class="bag-evos" id="bag-evos">' +
            SKIN_EVOLUTION_LINES.map((ln) =>
              '<div class="bag-evo" data-evoline="' + ln.id + '" style="--ec:' + ln.color + '">' +
                '<span class="be-ico">' + ln.icon + '</span><b class="be-name">' + ln.name + '</b>' +
                '<span class="be-pips">' + ln.stageNames.map((nm, i) => '<i class="' + (owned.indexOf(ln.stages[i]) >= 0 ? 'on' : '') + '">' + nm + '</i>').join('<em>›</em>') + '</span>' +
              '</div>').join('') +
            '</div>' +
          '</div></div>';
      }
      html += '<div class="bag-skins ' + (tab === 'owned' ? 'owned-only' : 'codex-all') + '" data-bagview="' + tab + '">';
      /* v1.29.24 — 옛 온보딩(라켓 카드 → 파츠 상세 → 장착 버튼) 제거: 받은 파츠는 🧩 내 파츠 탭에서 1탭 장착 */
      const giftSkinId = '';
      /* v1.29.24 — 인라인 파츠 상세는 선택 카드가 있는 '그 줄' 바로 아래에 전체 폭으로 펼칩니다
       *  (2열 그리드라 왼쪽 카드를 눌렀을 때는 오른쪽 카드까지 그린 뒤에 -> 옆 칸에 빈 구멍이 안 생김) */
      let pendingDetailSk = null;
      shownSkins.forEach((sk, skIdx) => {
        const ownParts = skinOwnedParts(sk.id);
        const pc = ownParts.length;
        const fullSet = pc >= SKIN_PART_ORDER.length;
        const eq = save.equippedSkin === sk.id;
        const hidden = sk.hidden && pc === 0;
        const gd = skinGradeOf(sk.rarity);
        const sel = this.bagSelSkin === sk.id;
        const isGift = !!giftSkinId && sk.id === giftSkinId;
        /* v1.28.91 — 124피스 카드: 4파츠 칩(보유/장착) + N/4 수집 현황 + 4/4 풀세트 배지 */
        const chips = SKIN_PART_ORDER.map((part) => {
          const pid = skinPieceId(sk.id, part);
          const on = ownParts.indexOf(part) >= 0;
          const peq = on && equippedPieceOf(part) === pid;
          return '<span class="bsp' + (on ? ' on' : '') + (peq ? ' eq' : '') + '" data-part="' + part + '"' + (peq ? ' data-eq="1" aria-label="' + SKIN_PART_LABEL[part] + ' 장착 중"' : '') + '>' + (peq ? '✓ ' + SKIN_PART_LABEL[part] + ' 장착 중' : SKIN_PART_LABEL[part]) + '</span>';
        }).join('');
        const foot = eq ? '<span class="bs-eq">✓ 장착 중 · 풀세트</span>'
          : (fullSet ? '<span class="bs-equip">✦ 풀세트 장착하기</span>'
            : (pc > 0 ? '<span class="bs-equip">파츠 이어 모으기 · ' + pc + '/4</span>' : '<span class="bs-lock">🔒 상자에서 획득</span>'));
        html += '<button class="bag-skin rar-' + sk.rarity + ' gr-' + sk.rarity + (pc > 0 ? ' owned' : ' locked') + (eq ? ' equipped' : '') + (sel ? ' selected' : '') + (isGift ? ' ob-gift' : '') + '" data-skin="' + sk.id + '" data-grade="' + sk.rarity + '" data-grade-name="' + gd.name + '" data-parts="' + pc + '" data-fullset="' + (fullSet ? '1' : '0') + '" data-evo="' + (sk.evo || '') + '" data-evo-stage="' + (sk.evoStage || '') + '" data-visual-rank="' + skinVisualRank(sk.rarity) + '" style="--sc:' + sk.color + ';--sc2:' + sk.color2 + ';--gc:' + gd.color + '">' +
          '<span class="bs-top">' +
            '<span class="bs-swatch">' + (hidden ? '<i>❓</i>' : '<img class="bs-thumb" src="./assets/rackets/' + sk.id + '.webp?v=1.29.28" alt="" width="256" height="308" loading="lazy" decoding="async" draggable="false">') + '</span>' +
            '<span class="bs-main"><b class="bs-name">' + (hidden ? '??? 미보유' : sk.name) + '</b>' +
            '<span class="bs-sub"><b class="bs-grade">' + gd.name + '</b><span class="bs-count' + (fullSet ? ' full' : '') + '">' + (fullSet ? '🏆 4/4 풀세트' : pc + '/4') + '</span></span></span>' +
          '</span>' +
          '<span class="bs-parts" aria-label="파츠 ' + pc + '/4">' + chips + '</span>' +
          '<span class="bs-coll' + (fullSet ? ' on' : '') + '" data-coll="' + (fullSet ? '1' : '0') + '">✨ 보유효과: ' + collectionBonusText(sk.id) + '</span>' +
          '<span class="bs-foot">' + foot + '</span>' +
          '</button>';
        /* v1.29.24 — 선택한 스킨 카드 바로 아래에 파츠 상세(4파츠·장착·획득 방법·파편 합성 바로가기)를
         *  인라인으로 펼칩니다(grid 전체 폭) — 예전에는 그리드 맨 아래(수천 px 아래)에 그려서 탭해도 반응이 안 보였습니다 */
        if (pendingDetailSk) { html += this._bagPieceDetailHtml(pendingDetailSk); pendingDetailSk = null; }
        if (sel) {
          if (skIdx % 2 === 1 || skIdx >= shownSkins.length - 1) html += this._bagPieceDetailHtml(sk);
          else pendingDetailSk = sk;
        }
      });
      if (!shownSkins.length) html += (tab === 'owned'
        ? '<p class="bag-empty" id="bag-empty-owned">아직 모은 파츠가 없어요 — 상자에서 파츠를 획득해 보세요! (' + pieceNow + ' / ' + PIECE_TOTAL + '피스)</p>'
        : '<p class="bag-empty">이 등급의 스킨이 없어요</p>');
      html += '</div>';
      html += '</section>';
    } else if (mainTab === 'skill') {
      html += this._bagSkillPanel();
    } else if (mainTab === 'court') {
      html += this._bagCourtPanel(gNow, price);
    } else if (mainTab === 'parts') {
      html += this._bagPartsPanel();
    } else if (mainTab === 'gut') {
      html += '<div class="bag-panel bag-gut-panel" id="bag-panel-gut" data-bagpanel="gut" role="tabpanel" aria-labelledby="bag-tab-gut">';
      /* v1.28.69 — 내 진짜 라켓 거트 D-day 관리 카드 (localStorage 저장) */
      html += this._gutCardHtml();
      html += '</div>';
    }
    body.innerHTML = html;
    this._bindGut();
    /* v1.28.60 — 필터 전환 시 가로 스크롤 위치 유지 (라켓 탭 도감) */
    const fWrap = body.querySelector('.bag-filters');
    if (fWrap) {
      fWrap.scrollLeft = this._bagFilterScroll || 0;
      if (this._bagFilterCenter) {
        /* 고른 필터 탭이 스크롤 밖에 있으면 탭 바 안에서만 가운데로 보이게 끌어옵니다(페이지 가로 넘침 0) */
        const actTab = fWrap.querySelector('.bf-tab.active');
        if (actTab) fWrap.scrollLeft = Math.max(0, Math.min(fWrap.scrollWidth - fWrap.clientWidth, actTab.offsetLeft - (fWrap.clientWidth - actTab.offsetWidth) / 2));
        this._bagFilterCenter = false;
      }
    }
    /* v1.28.91 — 가방 상단 히어로 3D 프리뷰: 활성 탭에 따라 1개만 렌더(라켓 탭 = 3D 라켓 / 코트·의상 탭 = 내 3D VRM 캐릭터) */
    const vw = this.viewer || (this.game && this.game.viewer);
    try { if (vw && vw.closeInline) vw.closeInline(); } catch (e) { /* 무시 */ }
    try { if (vw && vw.closeCharInline) vw.closeCharInline(); } catch (e) { /* 무시 */ }
    /* v1.29.24 — 히어로 3D 뷰어 마운트를 다음 프레임으로 미루고, 같은 프레임에 renderBag 이 여러 번 오면
     *  마지막 1회만 마운트합니다. (장착 토글·탭 연타마다 WebGL 컨텍스트를 버리고 새로 만들어
     *  반복 조작 시 컨텍스트 로스트·GPU 렉 위험이 있던 것을 줄입니다) */
    if (this._heroMountRaf) { try { cancelAnimationFrame(this._heroMountRaf); } catch (e) { /* 무시 */ } this._heroMountRaf = 0; }
    const rvHost = body.querySelector('#bag-3d');
    if (rvHost && vw) {
      this._heroMountRaf = requestAnimationFrame(() => {
        this._heroMountRaf = 0;
        if (!rvHost.isConnected || this.menuTab !== 'bag' || this._evolveOpen) return;
        try {
          const gNow2 = save.playerGender === 'female' ? 'female' : 'male';
          if (mainTab === 'court' && vw.openCharInline) {
            rvHost.classList.add('char-mode');
            vw.openCharInline(rvHost, { avatar: curAvatarId(), cfg: rkBag, gender: gNow2 });
          } else if (vw.openInline) {
            rvHost.classList.remove('char-mode');
            vw.openInline(rvHost, { skinId: curSkin ? curSkin.id : null, cfg: rkBag });
          }
        } catch (e) { /* 무시 */ }
      });
    }
    /* 착용 중 라켓 미리보기(옛 2D 캔버스 — 히어로 3D 로 교체 후 없음) */
    const cv = body.querySelector('#bag-rk');
    if (cv) requestAnimationFrame(() => { try { drawRacket(cv, rkBag, { tilt: -0.10, studio: true }); } catch (e) { /* 무시 */ } });
    /* v1.28.80 — 스킨 카드 썸네일: 런타임 2D/3D 렌더링 대신 빌드 타임 실제 3D(racket3d.js) WebP 즉시 로드
     *  (assets/rackets/{id}.webp · 투명 배경 + 6등급 광채 카드 배경 → 3D 보기와 외형 100% 일치 · A25 렌더 0) */
    const coins = $('#bag-coins'); if (coins) coins.textContent = (save.coins || 0).toLocaleString();
    const keys = $('#bag-keys'); if (keys) keys.textContent = String(kc);
    /* v1.28.67 — 도감 탭 1회 스크롤 플래그 정리(탭 레이아웃에서는 패널이 바로 이어짐) */
    if (this._bagFocusSkins) this._bagFocusSkins = false;
    /* 상단 헤더 '열쇠 사기' 버튼 — v1.28.70 부터 없음(골드 열쇠 구매 폐지) */
    const bk = $('#bag-buykey');
    if (bk) bk.remove();
    /* v1.28.69 — 3D 뷰어·장착·코트 변경 후 돌아왔을 때 현재 탭·스크롤 위치 유지 (탭 전환은 resetScroll) */
    if (pane) pane.scrollTop = (opt && opt.resetScroll) ? 0 : keepTop;
    /* v1.29.24 — 파츠 상세 인라인 펼침 직후: 방금 탭한 카드 + 그 아래 상세(4파츠·장착 버튼·획득 방법·파편 합성)가
     *  화면 안에 한 번에 들어오도록 스크롤을 같은 프레임에서 바로 맞춥니다(스크롤 안 해도 바로 보임). */
    const revealId = this._bagRevealSkin || '';
    this._bagRevealSkin = '';
    if (revealId && this.bagSelSkin === revealId && pane) {
      const cardEl = body.querySelector('.bag-skin.selected');
      const detEl = body.querySelector('#bag-skin-detail');
      if (cardEl && detEl) {
        const pr = pane.getBoundingClientRect();
        const cr = cardEl.getBoundingClientRect();
        const dr = detEl.getBoundingClientRect();
        const headEl = pane.querySelector('.g-head');
        const headH = headEl ? headEl.getBoundingClientRect().height : 0;
        const visTop = pr.top + headH + 6;
        const visBot = pr.bottom - 10;
        const visH = Math.max(120, visBot - visTop);
        const span = dr.bottom - cr.top;
        let delta = 0;
        if (span <= visH) delta = cr.top - visTop;                                /* 카드 + 상세가 한 화면에 다 들어감 → 카드를 헤더 바로 아래로 */
        else if (dr.bottom > visBot) delta = Math.min(dr.bottom - visBot, dr.top - visTop);   /* 상세가 우선 보이게 */
        if (Math.abs(delta) > 1) {
          const maxTop = Math.max(0, pane.scrollHeight - pane.clientHeight);
          pane.scrollTop = Math.max(0, Math.min(maxTop, pane.scrollTop + delta));
        }
      }
    }
  }

  /* ============================================================
   * v1.28.69 — 내 진짜 라켓 거트 D-day 관리 카드 (localStorage: courtsmash.gut.v1)
   *   라켓 이름 · 거트 종류 · 장력 lbs · 교체일 · 교체 주기(30/45/60/90일) · D-day 자동 계산 & 상태 배지
   * ============================================================ */
  _todayStr() {
    const d = new Date(); const p = (n) => String(n).padStart(2, '0');
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
  }
  gutState() {
    let st = null;
    try {
      const raw = localStorage.getItem('courtsmash.gut.v1');
      if (raw) st = JSON.parse(raw);
    } catch (e) { st = null; }
    st = Object.assign({ name: '', str: 'BG65', tension: 26, date: '', cycle: 45 }, st || {});
    if (!st.date) st.date = this._todayStr();
    return st;
  }
  gutSave(patch) {
    const s = Object.assign(this.gutState(), patch || {});
    s.cycle = [30, 45, 60, 90].includes(Number(s.cycle)) ? Number(s.cycle) : 45;
    s.tension = Math.max(18, Math.min(35, Number(s.tension) || 26));
    try { localStorage.setItem('courtsmash.gut.v1', JSON.stringify(s)); } catch (e) { /* 무시 */ }
    return s;
  }
  gutDday(st) {
    st = st || this.gutState();
    const base = st.date ? new Date(st.date + 'T00:00:00') : new Date();
    if (isNaN(base.getTime())) return { days: 0, label: 'D-DAY', status: 'soon', due: '' };
    const cycle = Number(st.cycle) || 45;
    const due = new Date(base.getTime() + cycle * 86400000);
    const p = (n) => String(n).padStart(2, '0');
    const dueStr = due.getFullYear() + '-' + p(due.getMonth() + 1) + '-' + p(due.getDate());
    const today = new Date(); today.setHours(0, 0, 0, 0);
    const dueDay = new Date(due.getTime()); dueDay.setHours(0, 0, 0, 0);
    const days = Math.round((dueDay.getTime() - today.getTime()) / 86400000);
    const label = days > 0 ? ('D-' + days) : (days === 0 ? 'D-DAY' : ('D+' + (-days) + ' 초과'));
    const status = days < 0 ? 'over' : (days <= 7 ? 'soon' : 'ok');
    return { days, label, status, due: dueStr };
  }
  _gutCardHtml() {
    const st = this.gutState(); const dd = this.gutDday(st);
    const opt = (v) => '<option value="' + v + '"' + (Number(st.cycle) === v ? ' selected' : '') + '>' + v + '일</option>';
    const strs = ['BG65', 'BG66UM', 'BG80', 'EXBOLT 65', 'AEROBITE', '기타'];
    return '<section class="bag-sec bag-gut-sec" id="bag-gut"><div class="bag-sec-head"><span>🏸 내 라켓 거트 D-day</span>' +
      '<small class="gut-badge ' + dd.status + '" id="gut-badge">' + dd.label + '</small></div>' +
      '<div class="gut-card">' +
      '<label class="gut-f"><span>라켓</span><input id="gut-name" type="text" maxlength="18" value="' + this._esc(st.name) + '" placeholder="예: 아크세이버 11" /></label>' +
      '<label class="gut-f"><span>거트</span><select id="gut-str">' + strs.map((v) => '<option value="' + v + '"' + (st.str === v ? ' selected' : '') + '>' + v + '</option>').join('') + '</select></label>' +
      '<label class="gut-f"><span>장력(lbs)</span><input id="gut-tension" type="number" min="18" max="35" step="0.5" value="' + this._esc(st.tension) + '" /></label>' +
      '<label class="gut-f"><span>교체일</span><input id="gut-date" type="date" value="' + this._esc(st.date) + '" /></label>' +
      '<label class="gut-f"><span>주기</span><select id="gut-cycle">' + [30, 45, 60, 90].map(opt).join('') + '</select></label>' +
      '</div>' +
      '<div class="gut-foot"><span id="gut-due">다음 교체 예정일 <b>' + dd.due + '</b></span><span id="gut-sum">' + this._esc(st.str) + ' · ' + this._esc(st.tension) + 'lbs</span></div>' +
      '<div class="gut-actions">' +
        '<button type="button" class="gut-btn save" id="gut-save">💾 저장</button>' +
        '<button type="button" class="gut-btn del" id="gut-del">🗑 삭제</button>' +
        '<span class="gut-auto" id="gut-auto">바꾸면 자동 저장돼요</span>' +
      '</div></section>';
  }
  _esc(v) { return String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
  _bindGut() {
    const body = $('#bag-body'); if (!body) return;
    const sec = body.querySelector('#bag-gut'); if (!sec) return;
    const apply = () => {
      const patch = {
        name: (sec.querySelector('#gut-name') || {}).value || '',
        str: (sec.querySelector('#gut-str') || {}).value || 'BG65',
        tension: (sec.querySelector('#gut-tension') || {}).value,
        date: (sec.querySelector('#gut-date') || {}).value || '',
        cycle: (sec.querySelector('#gut-cycle') || {}).value,
      };
      const st = this.gutSave(patch); const dd = this.gutDday(st);
      const b = sec.querySelector('#gut-badge'); if (b) { b.textContent = dd.label; b.className = 'gut-badge ' + dd.status; }
      const due = sec.querySelector('#gut-due'); if (due) due.innerHTML = '다음 교체 예정일 <b>' + dd.due + '</b>';
      const sum = sec.querySelector('#gut-sum'); if (sum) sum.textContent = st.str + ' · ' + st.tension + 'lbs';
    };
    sec.addEventListener('change', apply);
    sec.addEventListener('input', apply);
    /* v1.28.77 — 💾 저장(명시 저장 + 토스트) · 🗑 삭제(기록 지우고 오늘 날짜·기본값으로) */
    const saveBtn = sec.querySelector('#gut-save');
    if (saveBtn) saveBtn.addEventListener('click', () => { apply(); try { this.game.sfx.ui(); } catch (e) {} toast('거트 D-day를 저장했어요'); });
    const delBtn = sec.querySelector('#gut-del');
    if (delBtn) delBtn.addEventListener('click', () => {
      try { localStorage.removeItem('courtsmash.gut.v1'); } catch (e) { /* 무시 */ }
      try { this.game.sfx.ui(); } catch (e) {}
      toast('거트 기록을 삭제했어요 — 처음부터 다시 적을 수 있어요');
      this.renderBag();
    });
  }

  equipSkinTap(id) {
    const ok = equipSkin(id);
    if (ok) {
      this.game.applyRacket();
      this.game.sfx.buy();
      toast((skinById(id) || {}).name + ' 스킨을 장착했어요');
      this.refreshMenu();
      this.renderBag();
    }
    return ok;
  }

  /* 스킨 id 로 3D 뷰어 열기 (보유 여부와 상관없이 감상 · 미보유는 잠금 표시) */
  openSkinViewer(id) {
    const sk = skinById(id);
    const v = this.viewer || (this.game && this.game.viewer);
    if (!sk || !v) return null;
    const own = skinOwned(id);
    const gd = skinGradeOf(sk.rarity);
    return v.openWith({
      skinId: id, name: own ? sk.name : '??? 미보유', rarity: sk.rarity, gradeName: gd.name, gradeNum: gd.grade, emoji: own ? sk.emoji : '🔒',
      color: sk.color, color2: sk.color2, tag: sk.tag,
      evo: sk.evo || null, evoStage: sk.evoStage || 0, evoName: sk.evoName || null, evoLine: sk.evoLine || null,
      desc: own ? ((sk.evo ? '✦ 속성 진화 ' + sk.evoLine + ' · ' + sk.evoStage + '/3 ' + sk.evoName + ' — ' : '') + sk.desc) : ('🔒 ' + sk.hint + ' — 상자에서 획득하면 장착할 수 있어요'),
      /* v1.28.91 — 3D 보기 팝업도 현재 장착 파츠 조합(equippedParts) 합성 cfg 로 즉시 반영 */
      cfg: equippedPartsCfg(sk.cfg), owned: own, equipped: save.equippedSkin === id,
    });
  }

  /* 현재 착용한 라켓(커스텀 포함)을 3D 뷰어로 */
  openCurrentRacketViewer() {
    const v = this.viewer || (this.game && this.game.viewer);
    if (!v) return null;
    const rk = racket();
    const sk = save.equippedSkin ? skinById(save.equippedSkin) : null;
    return v.openWith({
      skinId: sk ? sk.id : null, name: sk ? sk.name : ((BODIES[rk.body] || {}).name || '내 라켓'),
      /* v1.28.69 — 등급 1:1: 장착 스킨의 고유 rarity 우선 */
      rarity: sk ? sk.rarity : racketGrade(),
      emoji: sk ? sk.emoji : '🏸', color: sk ? sk.color : '#c6f24e', color2: sk ? sk.color2 : '#7fd8ff',
      desc: (BODIES[rk.body] || {}).note || '내가 조합한 커스텀 라켓', cfg: rk, owned: true, equipped: true,
    });
  }

  /* 🗑 데이터 초기화 확인 모달 → 확인 시 처음부터 다시 */
  askResetData() {
    let ov = $('#reset-confirm');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'reset-confirm';
      ov.innerHTML = '<div class="overlay-card narrow rc-card">' +
        '<div class="cc-kicker">⚠ 데이터 초기화</div>' +
        '<h2>정말 처음부터 다시 시작할까요?</h2>' +
        '<p class="cc-note">골드·트로피·스킨·열쇠·강화·기록이 <b>모두 지워지고</b> 처음 상태로 돌아갑니다. 이 기기의 저장만 비우며 되돌릴 수 없어요.</p>' +
        '<div class="ov-btns"><button id="rc-ok" class="danger-btn small">초기화하기</button><button id="rc-cancel" class="ghost-btn">취소</button></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('#rc-cancel').addEventListener('click', () => { this.game.sfx.ui(); ov.classList.add('hidden'); });
      ov.addEventListener('click', (e) => { if (e.target === ov) ov.classList.add('hidden'); });
      ov.querySelector('#rc-ok').addEventListener('click', () => {
        ov.classList.add('hidden');
        let r = null;
        try { r = this.game.resetData ? this.game.resetData() : null; } catch (e) { r = null; }
        try { this.game.sfx.buy(); } catch (e) { /* 무시 */ }
        toast('데이터를 초기화했어요 — 처음부터 다시 시작!');
        this.renderBag();
      });
    }
    this.game.sfx.ui();
    ov.classList.remove('hidden');
    return true;
  }

  _afterChestReward() {
    this.renderChests();
    this.refreshMenu();
  }
  /* v1.29.28 — 🎁 보스 승리 보상 상자 자동 개봉 큐(승우 님: "보스 이기면 상자는 바로 띄워주자")
   *   · 결과 화면 뒤에서 자동으로 첫 상자 팝업을 띄우고, [확인]을 누르면 남은 상자가 이어서 바로 열립니다.
   *   · 열쇠 0 · 해금 대기 0초(openChestFree) — 여러 개(예: 보스 보상 상자 + 프리미엄 박스 + 일반 승리 상자)면 차례대로. */
  openBossChestQueue() {
    if (this._co) return false;
    const g = this.game;
    const r = (g && g.nextBossChest) ? g.nextBossChest() : null;
    if (!r) { this._bossChestChain = false; return false; }
    this._bossChestChain = true;
    this._bossChestShown = (this._bossChestShown || 0) + 1;
    this.showChestReward(r);
    try { this._afterChestReward(); } catch (e) { /* 무시 */ }
    return true;
  }
  bossChestQueueState() {
    const st = this._co;
    return { chain: !!this._bossChestChain, shown: this._bossChestShown || 0, popupOpen: !!st,
      type: st && st.r ? (st.r.type || '') : '', cardIdx: st ? (st.cardIdx || 0) : 0, cardsTotal: st ? (st.cards || []).length : 0,
      summaryVisible: !!(st && st.summaryShown), bossFree: !!(st && st.r && st.r.bossFree) };
  }

  /* ============================================================
   * v1.28.66 — 상자 개봉 손맛 연출 (3단계 인터랙티브)
   *  ① 두근거림 + 탭해서 까기: 상자가 중앙에 크게 등장 · 탭할 때마다 흔들림 + 스쿼시&스트레치 + 틈새 빛줄기(2~3탭, 마지막 탭에서 오픈)
   *  ② 뚜껑 팡! + 파티클 버스트: 등급 색 플래시 · 광선 회전 · 파티클 폭발 + Web Audio (저음 두근거림 → 팡! 팡파레)
   *     전설/히든 스킨 당첨 시 황금/핑크 강한 플래시 + 줌인 임팩트
   *  ③ 보상 카드 1장씩 톡! 오픈: 탭할 때마다 골드 → 스킬 조각 → (당첨 시) 라켓 스킨 → 소진 보너스 카드 순서로 튀어나옴
   *     마지막 카드 뒤 '확인' 버튼 (우측에 '남은 N장' 칩)
   * ============================================================ */
  /* v1.28.91 — 상자 개봉 등급별 발광 테마: 일반 브론즈 · 고급 그린 · 레어 블루 · 에픽 보라 · 전설 골드 · 히든 시안-무지개 */
  chestGradeFx(grade) {
    const FX = {
      n: { a: '#ffd9a8', b: '#b5752f', glow: '#ffb86b' },
      a: { a: '#9df5c4', b: '#2fa565', glow: '#7cf0b4' },
      r: { a: '#a8d8ff', b: '#2f7fe8', glow: '#8fc9ff' },
      e: { a: '#d4bcff', b: '#7a45e8', glow: '#c9b2ff' },
      l: { a: '#ffe9a0', b: '#e0a01a', glow: '#ffd76a' },
      h: { a: '#b8f6ff', b: '#ff6bd6', glow: '#ff9be8' },
    };
    return FX[grade] || FX.n;
  }

  _chestRewardCards(r) {
    const items = [];
    /* v1.28.69 — 스킨 미등장 상자의 '스킨은 다음 기회에!' 카드(kind:'miss')는 숨기고
     *  골드(+보너스) · 스킬 조각(+보너스)만 깔끔하게 표시합니다. */
    const noSkin = r.skinKind === 'none';
    /* v1.29.24 — 프리미엄 박스(풀세트 확정)는 골드 0이면 골드 카드를 숨김 */
    /* v1.29.27 — 🔁 프리미엄 박스 소진(전 스킨 보유) 안내 한 줄 */
    const exNote = (r.premiumExhausted || r.exhausted) ? ' · 전 스킨 보유 · 대체 골드 지급' : '';
    if (r.coins > 0 || !r.premium) items.push({ cls: 'coins', icon: '🪙', main: '+' + r.coins, sub: '골드' + (r.bonusCoin ? ' · 보너스 +' + r.bonusCoin : '') + exNote, kind: 'gold', bonus: noSkin ? (r.bonusCoin || 0) : 0 });
    if (r.shards) items.push({ cls: 'shard', icon: r.shards.icon || '🧩', main: '+' + r.shards.n, sub: r.shards.name + ' 조각' + (noSkin && r.bonusShards ? ' · 보너스 +' + r.bonusShards : ''), kind: 'shard', bonus: noSkin ? (r.bonusShards || 0) : 0 });
    if (r.skin) {
      /* v1.28.79 — 등급 문구·테두리색은 스킨 도감 rarity 기준(능력치 보너스 skinBonusLines 와 같은 출처) */
      const gk = chestSkinGradeKey(r.skin);
      const gd = SKIN_GRADE_BY_KEY[gk] || SKIN_GRADE_BY_KEY.n;
      const rn = gd.name;
      if (r.exhausted || r.skin.exhausted) {
        items.push({ cls: 'part dup exhausted gr-' + gk, icon: '♻️', main: rn + ' 등급 소진 전환', sub: ((r.bonusShards || 0) > 0 ? '보너스 스킬 조각 +' + r.bonusShards + ' · ' : '') + '골드 +' + r.bonusCoin,
          gc: gd.color, kind: 'exhausted', rarity: gk });
      } else if (r.skin.dup) {
        const dgk = r.skin.dupShardGrade || gk;
        const dgn = (SKIN_GRADE_BY_KEY[dgk] || {}).name || rn;
        /* v1.29.24 — 중복 → 등급 파편 +1: 아쉬움 대신 ✨ +1 승격 배지로 깔끔하게 (카드 왼쪽 아이콘에 +N 배지) */
        items.push({ cls: 'part dup dupsh', icon: '✨', main: r.skin.name + ' ' + (r.skin.partLabel || ''),
          sub: dgn + ' 파편 +' + (r.skin.dupShards || 1) + ' · 🪙 +' + (r.skin.dupGold || 0) + ' 전환', kind: 'dup', rarity: gk,
          dupN: r.skin.dupShards || 1, dupGrade: dgk, dupGradeName: dgn, dupGold: r.skin.dupGold || 0 });
      } else {
        /* v1.28.69 — 스킨 획득 카드에 능력치 보너스 · 속성 패시브 두 줄
         * v1.28.91 — 124피스 개별 드롭: '스킨명 · 파츠명' 카드 + N/4 진행 + 4/4 풀세트 완성 표시 */
        const bl = r.skinBonus || skinBonusLines(r.skin.id);
        const isPiece = !!r.skin.pieceId;
        const gotN = Math.min(SKIN_PART_ORDER.length, isPiece ? Math.min(SKIN_PART_ORDER.length, (r.skin.ownedParts || 0) + 1) : SKIN_PART_ORDER.length);
        const fullSet = !!(isPiece && r.skin.fullSet);
        items.push({ cls: 'part skin gr-' + gk + ' rar-' + gk + (r.premium ? ' premfull' : ''), icon: isPiece ? (r.skin.partIcon || r.skin.emoji || '🏸') : (r.skin.emoji || '🏸'),
          main: isPiece ? (r.skin.pieceName || (r.skin.name + ' ' + r.skin.partLabel)) : r.skin.name,
          sub: isPiece ? (rn + ' 파츠 획득! ' + gotN + '/4' + (fullSet ? ' · 🎉 풀세트 완성!' : '')) : (r.premium ? (rn + ' 4파츠 풀세트 확정 획득! 🎉') : (rn + ' 라켓 스킨 획득!')),
          sc: r.skin.color || '#c6f24e', sc2: r.skin.color2 || '#7fd8ff', gc: gd.color,
          kind: 'skin', rarity: gk, skin: r.skin, skinId: r.skin.id || null, pieceId: r.skin.pieceId || null, fullSet, lines: bl });
      }
    }
    if (r.part) {
      const rn = (RARITY[r.part.rarity] || {}).name || r.part.rarity;
      items.push({ cls: 'part rar-' + r.part.rarity, icon: '🏸', main: r.part.name, sub: rn + ' ' + (SLOT_LABEL[r.part.slot] || '') + ' 획득!', kind: 'part' });
    }
    if (r.bonusCoin && r.skinKind !== 'none' && !(r.exhausted || (r.skin && r.skin.exhausted))) items.push({ cls: 'coins', icon: '🪙', main: '+' + r.bonusCoin, sub: '보너스 골드', kind: 'gold' });
    /* v1.28.70 — 희소 감정표현 · 승리 세리머니 드롭 카드 */
    if (r.emote) {
      const e = r.emote;
      items.push({ cls: 'emote gr-e', icon: e.icon || '🎭', main: e.name, sub: '🎭 감정표현 획득! · 가방 > 코트·의상에서 장착', kind: 'emote',
        gc: (SKIN_GRADE_BY_KEY[e.rarity || 'e'] || {}).color || '#a678ff', rarity: e.rarity || 'e' });
    }
    if (r.celeb) {
      const c = r.celeb;
      items.push({ cls: 'celeb gr-' + (c.rarity || 'l'), icon: c.icon || '🏆', main: c.name, sub: '🏆 승리 세리머니 획득! · 가방 > 코트·의상에서 장착', kind: 'celeb',
        gc: (SKIN_GRADE_BY_KEY[c.rarity || 'l'] || {}).color || '#f2c14e', rarity: c.rarity || 'l' });
    }
    /* v1.29.27 — ✨ 럭키 보너스 파츠 카드(10% 확률 추가 드롭) — 마지막 카드로 등장 */
    if (r.bonusPart) {
      const bp = r.bonusPart;
      const bg = SKIN_GRADE_BY_KEY[bp.gradeKey] || SKIN_GRADE_BY_KEY.n;
      if (bp.dup) {
        items.push({ cls: 'part dup bonuspart dupsh gr-' + bp.gradeKey, icon: '✨', main: bp.skinName + ' ' + bp.partLabel,
          sub: '✦ 럭키 보너스! · ' + bp.gradeName + ' 파편 +' + bp.dupShards + ' · 🪙 +' + bp.dupGold + ' 전환', kind: 'dup', rarity: bp.gradeKey,
          dupN: bp.dupShards || 1, dupGrade: bp.gradeKey, dupGradeName: bp.gradeName, dupGold: bp.dupGold || 0, lucky: true });
      } else {
        items.push({ cls: 'part skin bonuspart gr-' + bp.gradeKey + ' rar-' + bp.gradeKey, icon: bp.partIcon || '🏸',
          main: bp.pieceName || (bp.skinName + ' ' + bp.partLabel),
          sub: '✦ 럭키 보너스! ' + bp.gradeName + ' 파츠 +1' + (bp.fullSet ? ' · 🎉 풀세트 완성!' : ''),
          sc: bp.color || '#f2c14e', sc2: '#ffe9a8', gc: bg.color, kind: 'skin', rarity: bp.gradeKey, skin: null, skinId: bp.skinId || null, pieceId: bp.pieceId || null, fullSet: !!bp.fullSet, lines: null, lucky: true });
      }
    }
    return items;
  }

  showChestReward(r) {
    const ov = $('#chestopen');
    if (!ov) return;
    const def = r.def || CHEST_TYPES[r.type] || CHEST_TYPES.wood;
    const card = ov.querySelector('.chest-card');
    const img = $('#co-img');
    const title = $('#chest-title');
    const rew = $('#chest-rewards');
    const prompt = $('#co-prompt');
    const left = $('#co-left');
    const flash = $('#co-flash');
    const rays = $('#co-rays');
    const glow = $('#co-glow');
    const parts = $('#co-parts');
    const okBtn = $('#chest-ok');
    const moreBtn = $('#chest-more');
    const liveEl = $('#co-live');
    const lite = this._coLite();
    const newSkin = !!(r.skin && !r.skin.dup && !r.exhausted);
    const cards = this._chestRewardCards(r);
    /* v1.28.76 — 최상위 등급(스킨 > 감정표현 > 세리머니) 과 골드 총액 — 등급별 빛기둥·슬로우·히트스톱·진동
     * v1.28.79 — 스킨 등급은 도감 rarity 기준(chestSkinGradeKey)으로 통일 */
    const skinAvail = !!(r.skin && !r.skin.dup && !r.skin.exhausted && !r.exhausted);
    const skinGKey = skinAvail ? chestSkinGradeKey(r.skin) : null;
    /* v1.29.24 — 중복 파편 전환도 '그 파편 등급'을 상자 등급으로: 에픽/전설/히든 파편이면 승급 반전·등급 색이 진짜로 터집니다(거짓 승급 0) */
    const dupGKey = (r.skin && r.skin.dup && !r.exhausted) ? ((SKIN_GRADE_BY_KEY[r.skin.dupShardGrade] ? r.skin.dupShardGrade : chestSkinGradeKey(r.skin))) : null;
    const topDrop = skinGKey || dupGKey || (r.emote ? (r.emote.rarity || 'e') : r.celeb ? (r.celeb.rarity || 'l') : 'n');
    const grade = topDrop;
    const goldTotal = (r.coins || 0) + (r.bonusCoin || 0);
    const hi = !!(grade === 'l' || grade === 'h');
    const gc = (SKIN_GRADE_BY_KEY[skinGKey || dupGKey || (grade !== 'n' ? grade : 'n')] || {}).color || def.color;
    /* 등급 색 — 상자 기본색 / 스킨·감정표현·세리머니 등급 색 */
    const col = (skinGKey || dupGKey || grade !== 'n') ? gc : def.color;
    /* v1.28.91 — 등급별 발광 후광·별가루 테마 (일반 브론즈 · 고급 그린 · 레어 블루 · 에픽 보라 · 전설 골드 · 히든 시안-무지개) */
    const fx = this.chestGradeFx(grade);
    const taps = hi ? 3 : 2;                         /* 2~3탭 뒤 마지막 탭에서 오픈 */
    /* v1.29.24 — 상자 개봉 전면 리뉴얼: 등급 사다리 · 승급 반전(Fake-out) 등급 · 등급 티어 */
    const LADDER = ['n', 'a', 'r', 'e', 'l', 'h'];
    const gIdx = Math.max(0, LADDER.indexOf(grade));
    const upFlash = ['r', 'e', 'l', 'h'].indexOf(grade) >= 0;      /* 실제 등급이 레어 이상일 때만 승급 반전(거짓 승급 0) */
    const tier = grade === 'h' ? 3 : ((grade === 'l' || grade === 'e') ? 2 : 1);
    this._chestSnd = { tap: 0, burst: 0, coin: 0, fanfare: 0, tease: 0, wings: 0 };   /* v1.28.78 — 상자마다 사운드 싱크 카운터 초기화 */
    /* v1.28.78 — 5단계 개봉: 등급별 플래시 횟수(일반 1 · 레어 2 · 에픽 3 · 전설/히든 4) · 골드 카운트업 시작값 */
    const flashN = (grade === 'h' || grade === 'l') ? 4 : (grade === 'e' ? 3 : (grade === 'r' ? 2 : 1));
    const goldBefore = Math.max(0, (save.coins || 0) - goldTotal);
    /* v1.29.24 — 연속 개봉 누적 요약: [🔑 하나 더 열기] 체인으로 이어 열면 합산을 유지하고,
     *  단발 개봉(로비·상점·출석에서 바로 열기)이면 새로 시작합니다 */
    const joinChain = !!this._chainJoin; this._chainJoin = false;
    const prevChain = joinChain && this._chestChain ? this._chestChain : null;
    const chain = prevChain ? { n: prevChain.n + 1, gold: prevChain.gold, shard: prevChain.shard, part: prevChain.part } : { n: 1, gold: 0, shard: 0, part: 0 };
    chain.gold += goldTotal;
    if (r.skin && r.skin.dup && !r.exhausted) chain.shard += (r.skin.dupShards || 1);
    if (r.skin && !r.skin.dup && !r.skin.exhausted && !r.exhausted) chain.part += 1;
    if (r.part) chain.part += 1;
    this._chestChain = chain;
    const baseEl = $('#co-base'), baseImg = $('#co-base-img'), crackEl = $('#co-crack'), lootEl = $('#co-loot'), countEl = $('#co-count');
    const st = { r, def, cards, stage: 1, taps, tap: 0, cardIdx: 0, hi, col, card, img, title, rew, prompt, left, flash, rays, glow, parts, okBtn, newSkin, timers: [], shardCount: 0,
      baseEl, baseImg, crackEl, lootEl, countEl, grade, topDrop, goldTotal, looted: false, countTimer: 0, vib: 0, lastVib: null, crackLevel: 0, crackInfo: null,
      flashN, flashShown: 0, squashN: 0, hitstopMs: 0, pillarShown: 0, rainbow: false,
      goldFrom: goldBefore, goldTo: (save.coins || 0), goldShown: null, goldTimer: 0, flyN: 0, flyDone: false,
      summaryShown: false, summaryText: '', flow: 5,
      /* v1.29.24 — 전면 리뉴얼 상태: 티저 빛줄기 로그 · 승급 반전 · 셰이크/윙/오로라 · 스킵 */
      LADDER, gIdx, upFlash, tier, teaserLog: [], teaserKey: '', teaserPow: 0, fakeout: null, quakeN: 0, wingsShown: 0, auroraShown: 0,
      burstFired: false, revealTimer: 0, revealDelay: 0, dupshown: 0, skipped: 0, summaryItems: 0,
      /* v1.29.24 — 연속 개봉 후보 · 저사양 모드 */
      /* v1.29.24 — 연속 누적(chain) · [⏩ 빨리 보기](skips/skipBusy) */
      lite, more: null, moreBusy: false, chain, skips: 0, skipBusy: false, oneTime: !!r.direct, shopLink: null };
    this._co = st;
    if (card) {
      card.style.setProperty('--cc', def.color); card.style.setProperty('--ce', def.edge); card.style.setProperty('--gcol', col);
      card.classList.remove('open', 'burst', 'shake', 'keyopen', 'stage-1', 'stage-2', 'stage-3', 'hi', 'crack', 'shatter', 'hitstop', 'opened', 'looting', 'slowmo', 'slowmo-lite', 'grade-n', 'grade-a', 'grade-r', 'grade-e', 'grade-l', 'grade-h', 'rainbow', 'squash', 'premium',
        'tz', 'tzpulse', 'press', 'gradeflip', 'gradefinal');
      card.style.removeProperty('--amp');
      void card.offsetWidth;
      card.classList.add('stage-1');
      /* v1.29.24 — 프리미엄 박스는 원본 아트에 제목이 들어 있어 개봉 후에도 상단을 가리지 않는다(co-base 클립 해제) */
      if (def.premium) card.classList.add('premium');
      card.classList.add('grade-' + grade);
      card.dataset.grade = grade;
      if (r.keyUsed) card.classList.add('keyopen');
      if (hi) card.classList.add('hi');
    }
    ov.style.setProperty('--gcol', col);
    ov.style.setProperty('--fx1', fx.a);
    ov.style.setProperty('--fx2', fx.b);
    ov.dataset.grade = grade;
    if (img) { img.src = def.img || ''; img.alt = def.name; img.className = 'co-img chest-' + r.type; }
    if (baseImg) baseImg.src = def.img || '';
    if (lootEl) { lootEl.innerHTML = ''; lootEl.className = 'co-loot'; }
    if (countEl) { countEl.className = 'co-count'; countEl.textContent = ''; }
    /* v1.28.69 — 상자 파쇄 개봉: 실제 chest-*.png 를 오프스크린 캔버스로 15조각으로 쪼개 탭마다 빛 새는 균열 → 마지막 탭 파편 폭발(추가 이미지 0B) */
    this._buildChestShards(st, def.img || '');
    this._buildChestCrack(st);
    const shockEl = $('#co-shock');
    if (shockEl) shockEl.className = 'co-shock';
    if (title) title.textContent = def.name + (r.keyUsed ? ' · 🔑 열쇠로 열림!' : '');
    if (rew) rew.innerHTML = '';
    if (flash) flash.className = 'co-flash';
    if (rays) rays.className = 'co-rays';
    if (glow) glow.className = 'co-glow';
    if (parts) parts.innerHTML = '';
    /* v1.28.91 — 등급별 별가루 레이어: 개봉 전/중/카드 공개 순간까지 떠오르며 반짝임 (transform/opacity 만 사용) */
    const dustEl = $('#co-dust');
    if (dustEl) {
      let dh = '';
      const DN = 16;
      for (let i = 0; i < DN; i++) {
        const dxp = (i * 37 + 9) % 100;
        const dyp = (i * 53 + 14) % 100;
        const dsz = 6 + ((i * 5) % 8);
        const dcol = i % 6 === 0 ? '#ffffff' : (i % 3 === 0 ? fx.a : (i % 3 === 1 ? fx.glow : fx.b));
        dh += '<i class="co-star" style="--x:' + dxp + '%;--y:' + dyp + '%;--s:' + dsz + 'px;--c:' + dcol + ';--t:' + (1.9 + (i % 5) * 0.42).toFixed(2) + 's;--d:' + (i * 0.17).toFixed(2) + 's"></i>';
      }
      dustEl.innerHTML = dh;
      dustEl.className = 'co-dust show';
    }
    const auraEl = $('#co-aura');
    if (auraEl) auraEl.className = 'co-aura show' + (grade === 'h' ? ' rainbow' : '');
    const coreEl = $('#co-core'); if (coreEl) coreEl.className = 'co-core';
    /* v1.29.24 — 티저 빛줄기 · 오로라 · 승급 반전 섬광 · 골든 윙 초기화 */
    const teaserEl = $('#co-teaser'); if (teaserEl) { teaserEl.className = 'co-teaser'; teaserEl.style.removeProperty('--tcol'); teaserEl.style.removeProperty('--tpow'); }
    const auroraEl = $('#co-aurora'); if (auroraEl) auroraEl.className = 'co-aurora';
    const upflashEl = $('#co-upflash'); if (upflashEl) { upflashEl.className = 'co-upflash'; upflashEl.style.removeProperty('--ucol'); }
    const wingsEl = $('#co-wings'); if (wingsEl) wingsEl.className = 'co-wings';
    /* v1.29.24 — 요약 상자-소멸 모드·보상 히어로 초기화 */
    { const lh0 = document.getElementById('co-loothero'); if (lh0) { lh0.className = 'co-loothero'; lh0.innerHTML = ''; lh0.style.removeProperty('--lhcol'); } }
    ov.classList.remove('quake', 'co-sum-mode');
    ov.classList.toggle('co-lite', !!lite);     /* v1.29.24 — 모션 감소/저사양: 셰이크·플래시·파티클 축소 */
    const stageEl = ov.querySelector('.co-stage');
    if (stageEl) stageEl.querySelectorAll('.co-poprays').forEach((x) => x.remove());
    /* v1.28.78 — 5단계 개봉 새 요소 초기화: 빛기둥(beam) · 골드로 빨려드는 동전(fly) · 한 줄 요약(summary) · 상단 골드 칸 */
    const beamEl0 = $('#co-beam'); if (beamEl0) beamEl0.className = 'co-beam';
    const flyEl0 = $('#co-fly'); if (flyEl0) flyEl0.innerHTML = '';
    const sumEl0 = $('#co-summary'); if (sumEl0) { sumEl0.className = 'co-summary hidden'; sumEl0.innerHTML = ''; }
    const gEl0 = $('#co-gold'); if (gEl0) gEl0.classList.remove('count');
    const gnEl0 = $('#co-gold-n'); if (gnEl0) gnEl0.textContent = goldBefore.toLocaleString();
    if (okBtn) { okBtn.classList.add('hidden'); okBtn.disabled = true; }
    /* v1.29.24 — 연속 개봉 버튼·aria-live 초기화 */
    if (moreBtn) { moreBtn.classList.add('hidden'); moreBtn.disabled = false; }
    { const mt0 = $('#chest-more-t'); if (mt0) mt0.textContent = '🔑 하나 더 열기'; const ms0 = $('#chest-more-s'); if (ms0) ms0.textContent = ''; }
    /* v1.29.24 — [⏩ 빨리 보기]·등급 기호 배지 초기화(둘 다 hidden) */
    { const sk0 = $('#chest-skip'); if (sk0) { sk0.classList.add('hidden'); sk0.disabled = false; sk0.textContent = '⏩ 빨리 보기'; sk0.setAttribute('aria-label', '⏩ 빨리 보기'); } }
    /* v1.29.24 — 상점 링크는 요약 화면에서만(열 때 숨김 초기화) */
    { const sl0 = $('#chest-shop-link'); if (sl0) { sl0.classList.add('hidden'); sl0.disabled = false; } }
    { const gb0 = $('#co-gbadge'); if (gb0) { gb0.classList.add('hidden'); gb0.textContent = ''; gb0.style.removeProperty('--gc'); } }
    if (liveEl) liveEl.textContent = '';
    if (prompt) { prompt.textContent = '탭해서 상자를 까요! (남은 ' + taps + '번)'; prompt.classList.remove('hidden'); }
    if (left) left.textContent = '남은 ' + cards.length + '장';
    /* v1.28.91 — 남은 보상 개수 카운트 배지(3 → 2 → 1 → 완료) 초기화 */
    st.cdLeft = cards.length; st.flipLog = [];
    {
      const cdc = $('#co-countdown'); const cdn = $('#co-cd-num'); const cdtx = $('#co-cd-txt');
      if (cdc) { cdc.className = 'co-countdown hidden'; }   /* v1.29.28 — 옛 알약은 #co-rem-badge 와 중복이라 숨김(단일 표시) */
      if (cdn) cdn.textContent = String(cards.length);
      if (cdtx) cdtx.textContent = cards.length > 1 ? ('→ ' + Array.from({ length: cards.length - 1 }, (_, i) => cards.length - 1 - i).join(' → ')) : '보상 1장';
    }
    /* v1.29.27 — 오른쪽 위 '남은 보상' 배지(#co-rem-badge) 초기화 — 보너스 파츠 카드(+1)까지 포함한 총 개수 */
    st.remLeft = cards.length; st.remLog = [];
    {
      const rb0 = document.getElementById('co-rem-badge'); const rn0 = document.getElementById('co-rem-n'); const rl0 = document.getElementById('co-rem-lbl');
      if (rb0) rb0.className = 'co-rem-badge show';
      if (rn0) rn0.textContent = String(cards.length);
      if (rl0) rl0.textContent = '남은 보상';
      const lk0 = document.getElementById('co-lucky'); if (lk0) lk0.className = 'co-lucky';
    }
    ov.classList.remove('hidden');
    try { this.game.sfx.unlock(); } catch (e) { /* 무시 */ }
    this._lastChestReward = r;
    if (newSkin) this._pendingViewSkin = r.skin;
  }

  /* 상자 개봉 모달 탭 — v1.29.24 전면 리뉴얼
   *  ① 기대감 빌드업: 쫀득한 스쿼시&스트레치(탭마다 강도↑) → 흔들림↑ → 등급 티저 빛줄기(회색→파랑→보라→금빛→무지개)
   *     + 심장박동 진동 + 라이징 오디오
   *  ② 승급 반전(Fake-out): 약한 빛 → 한 박자 멈춤 → 팡! 실제 등급 색 승급 섬광 (레어/에픽/전설/히든만 · 거짓 승급 0)
   *  ③ 히트스톱 0.075초 → 미세 셰이크 → 뚜껑 폭발 + 방사형 파티클·스파클 → 등급 타격음·팡파르
   *  ④ 3D 파츠 카드 플립 등장 · 중복→등급 파편 +1 · 프리미엄 골든 윙
   *  ⑤ 빠른 리듬: 연출 중 탭 = 즉시 터뜨리기/카드 넘기기 */
  /* v1.29.24 — 스크린리더 안내(aria-live) · 다음 상자 후보 · 연속 개봉 */
  _chestLive(txt) {
    const el = document.getElementById('co-live');
    if (el) el.textContent = txt ? String(txt) : '';
    return txt || '';
  }
  /* 열 준비 완료(free) 우선 → 열쇠로 바로 열 수 있는 상자(열쇠 비용 낮은 순 → index) */
  chestNextCandidate() {
    let ready = null, keyOne = null;
    try {
      chestSlots().forEach((sl) => {
        if (!sl || sl.empty) return;
        if (sl.state === 'ready') { if (!ready) ready = sl; return; }
        if (sl.canKey && sl.keyOk) { if (!keyOne || (sl.keyCost || 1) < (keyOne.keyCost || 1)) keyOne = sl; }
      });
    } catch (e) { return null; }
    const pick = ready || keyOne;
    if (!pick) return null;
    return { index: pick.index, type: pick.type, state: pick.state, keyCost: pick.keyCost || 1, needKey: pick.state !== 'ready', name: (pick.def && pick.def.name) || '' };
  }
  _refreshChestMore(st) {
    const btn = document.getElementById('chest-more');
    if (!btn) return null;
    if (!st || this._co !== st) { btn.classList.add('hidden'); return null; }
    const cand = this.chestNextCandidate();
    st.more = cand;
    if (!cand) { btn.classList.add('hidden'); btn.disabled = false; this._refreshChestShopLink(st); return null; }
    { const t = document.getElementById('chest-more-t'); if (t) t.textContent = '🔑 하나 더 열기'; }
    { const s = document.getElementById('chest-more-s'); if (s) s.textContent = '다음 상자: ' + (cand.name || cand.type) + ' · ' + (cand.needKey ? ('🔑 ' + cand.keyCost + '개') : '무료'); }
    btn.setAttribute('aria-label', '🔑 하나 더 열기 · 다음 상자: ' + (cand.name || cand.type) + ' · ' + (cand.needKey ? ('🔑 ' + cand.keyCost + '개') : '무료'));
    btn.classList.remove('hidden'); btn.disabled = false;
    /* v1.29.24 — 다음 상자를 열 수 있으면 상점 링크는 숨김 */
    this._refreshChestShopLink(st);
    return cand;
  }
  /* v1.29.24 — 대기 중인 상자(잠김·해금 중) 중 보유 열쇠가 부족해 아직 못 여는 상자 수 */
  _chestWaitingShort() {
    let n = 0, need = 0, keys = 0;
    try {
      keys = keysCount();
      chestSlots().forEach((sl) => {
        if (!sl || sl.empty || sl.state === 'ready') return;
        const cost = sl.keyCost || 1;
        if (keys < cost) { n += 1; if (!need || cost < need) need = cost; }
      });
    } catch (e) { return { n: 0, need: 0, keys: keys || 0 }; }
    return { n, need, keys };
  }
  /* v1.29.24 — 연속 개봉 요약 [상점에서 열쇠/상자 보기 ›]
   *  · 다음 상자 후보(무료/열쇠로 열 수 있음)가 없고 · 대기 상자는 있는데 열쇠가 부족할 때만 노출
   *  · 1회성 출석 상자(직접 개봉 · r.direct) 요약에서는 숨김 */
  _refreshChestShopLink(st) {
    const btn = document.getElementById('chest-shop-link');
    if (!st || this._co !== st) { if (btn) btn.classList.add('hidden'); return null; }
    const wait = this._chestWaitingShort();
    const show = !!(btn && st.stage === 3 && st.summaryShown && !st.oneTime && !st.more && wait.n > 0);
    st.shopLink = show ? { n: wait.n, need: wait.need, keys: wait.keys } : null;
    if (!btn) return null;
    if (!show) { btn.classList.add('hidden'); btn.disabled = false; return null; }
    btn.disabled = false;
    btn.setAttribute('aria-label', '상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 ' + wait.n + '개 상자');
    btn.classList.remove('hidden');
    return st.shopLink;
  }
  /* v1.29.24 — 요약 화면 상점 링크 탭: 상자 모달을 닫고 상점(내 상자 4칸)으로 안내 */
  chestShopLinkTap() {
    const g = this.game || {};
    const st = this._co;
    if (!st || !st.summaryShown || !st.shopLink) return { ok: false, reason: 'none' };
    try { g.sfx.unlock(); g.sfx.ui(); } catch (e) { /* 무시 */ }
    try { this.closeChestReward(true); } catch (e) { /* 무시 */ }
    this.openKeyChest();
    const mine = document.querySelector('#keychest .kc-mine');
    if (mine && mine.scrollIntoView) {
      try { mine.scrollIntoView({ block: 'start', behavior: this._coLite() ? 'auto' : 'smooth' }); }
      catch (e) { try { mine.scrollIntoView(); } catch (e2) { /* 무시 */ } }
    }
    return { ok: true, shopOpen: true };
  }
  /* v1.29.24 — 등급 기호(색맹 대비: 색만으로 구분하지 않고 기호 + 등급명을 병기) */
  _gradeGlyph(key) { return ({ n: '●', a: '▲', r: '◆', e: '★', l: '♛', h: '✦' })[key] || '●'; }
  /* v1.29.24 — [⏩ 빨리 보기]: 카드가 2장 이상이고 아직 남아 있을 때만 노출(단발·1장·요약 후 숨김) */
  _refreshChestSkip(st) {
    const btn = document.getElementById('chest-skip');
    if (!btn) return null;
    if (!st || this._co !== st) { btn.classList.add('hidden'); return null; }
    const left = Math.max(0, (st.cards || []).length - (st.cardIdx || 0));
    const show = !!(st.stage === 3 && !st.summaryShown && (st.cards || []).length > 1 && left > 0);
    if (!show) { btn.classList.add('hidden'); btn.disabled = false; return null; }
    btn.textContent = '⏩ 빨리 보기 · 남은 ' + left + '장';
    btn.setAttribute('aria-label', '⏩ 빨리 보기 · 남은 ' + left + '장 한 번에 펼치기');
    btn.classList.remove('hidden'); btn.disabled = !!st.skipBusy;
    return left;
  }
  /* v1.29.24 — 남은 카드를 한 번에 펼치고 요약으로(더블탭 가드: skipBusy) */
  chestSkipAll() {
    const st = this._co;
    if (!st) return { ok: false, reason: 'closed' };
    if (st.skipBusy) return { ok: false, reason: 'busy' };
    const left = Math.max(0, (st.cards || []).length - (st.cardIdx || 0));
    if (st.stage !== 3 || st.summaryShown || !left) { this._refreshChestSkip(st); return { ok: false, reason: 'none' }; }
    st.skipBusy = true;
    st.skips = (st.skips || 0) + 1;
    let n = 0;
    while (this._co === st && st.cardIdx < st.cards.length && n++ < 24) this._chestRevealCard(st);
    st.skipBusy = false;
    st.skipped = (st.skipped || 0) + n;
    this._refreshChestSkip(st);
    return { ok: true, shown: n, cardIdx: st.cardIdx, total: st.cards.length };
  }
  /* 결과 요약 [🔑 하나 더 열기] — 로비 왕복 없이 다음 상자를 바로 개봉. 중복 차감·경합 방지 */
  chestOpenMore() {
    const g = this.game || {};
    const st = this._co;
    if (!st) return { ok: false, reason: 'closed' };
    if (st.moreBusy) return { ok: false, reason: 'busy' };
    const nowT = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    if (this._chestMoreAt && nowT - this._chestMoreAt < 280) return { ok: false, reason: 'cooldown' };
    const cand = st.more || this.chestNextCandidate();
    if (!cand) { this._refreshChestMore(st); return { ok: false, reason: 'none' }; }
    st.moreBusy = true;
    try {
      const r = openChestSlot(cand.index, cand.needKey ? { instant: true } : {});
      if (!r || !r.ok) {
        st.moreBusy = false;
        if (r && r.reason === 'key') {
          try { g.sfx.ui(); } catch (e) { /* 무시 */ }
          toast('🔑 열쇠가 부족해요 · 필요 🔑 ' + (r.need || cand.keyCost) + ' / 보유 ' + (r.have != null ? r.have : keysCount()));
        }
        this._refreshChestMore(st);
        return r || { ok: false, reason: 'none' };
      }
      this._chestMoreAt = nowT;
      st.moreBusy = false;
      /* 이전 모달 정리(닫힘 콜백은 체인 종료 후 한 번만) → 시트 재표시 없이 바로 다음 상자 연출 */
      this._coChaining = true;
      try { this.closeChestReward(true); } finally { this._coChaining = false; }
      const sheet = document.getElementById('keychest'); if (sheet) sheet.classList.add('hidden');
      try { g.sfx.unlock(); } catch (e) { /* 무시 */ }
      this._chainJoin = true;   /* v1.29.24 — 다음 상자를 연속 개봉 누적에 합산 */
      this.showChestReward(r);
      this._afterChestReward();
      return r;
    } catch (e) {
      st.moreBusy = false;
      return { ok: false, reason: 'error' };
    }
  }
  chestTap() {
    const st = this._co;
    if (!st) return null;
    const g = this.game;
    const ov = $('#chestopen');
    if (!ov || ov.classList.contains('hidden')) return null;
    const LADDER = st.LADDER || ['n', 'a', 'r', 'e', 'l', 'h'];
    const gIdx = Math.max(0, LADDER.indexOf(st.grade || 'n'));
    if (st.stage === 1) {
      st.tap += 1;
      st.card.classList.remove('shake', 'squash');
      void st.card.offsetWidth;
      /* v1.29.24 — 탭이 쌓일수록 스쿼시&스트레치·흔들림 강도 상승 (--amp 0.88 → 1.2 → 1.52) */
      st.card.style.setProperty('--amp', (0.72 + 0.16 * st.tap).toFixed(2));
      st.card.classList.add('shake', 'squash');
      st.squashN = (st.squashN || 0) + 1;
      st.timers.push(setTimeout(() => { if (this._co === st && st.card) st.card.classList.remove('squash'); }, 180));
      st.card.style.setProperty('--leak', String(Math.round((st.tap / st.taps) * 100)));
      st.card.classList.add('leak');
      st.charge = +(st.tap / st.taps).toFixed(2);
      /* v1.28.69 — 탭마다 빛 새는 균열이 번지고 조각이 조금씩 벌어짐 */
      st.card.style.setProperty('--crack', String(Math.round((st.tap / st.taps) * 100)));
      st.card.classList.add('crack');
      /* v1.29.24 — 탭마다 등급 사다리를 한 칸씩 올라가는 티저 빛줄기(회색→초록→파랑→보라→금빛→무지개 오로라) */
      let flipKey = 'n';
      {
        st.flipLog = st.flipLog || [];
        if (st.tap < st.taps) {
          /* 중간 탭: 카드가 회전하며 티저 빛이 등급 사다리 한 칸 승급 */
          const step = Math.max(0, st.taps - st.tap);
          flipKey = LADDER[Math.max(0, gIdx - step)] || 'n';
          const fcol = (SKIN_GRADE_BY_KEY[flipKey] || {}).color || '#5ed9ff';
          this._chestTeaser(st, flipKey, st.tap);
          st.card.dataset.g = flipKey;
          st.card.classList.remove('gradeflip'); void st.card.offsetWidth; st.card.classList.add('gradeflip');
          st.flipLog.push({ tap: st.tap, grade: flipKey, color: fcol });
          st.timers.push(setTimeout(() => { if (this._co === st && st.card) st.card.classList.remove('gradeflip'); }, 300));
          ov.style.setProperty('--gcol', fcol);
        } else {
          /* 마지막 탭(약한 빛): 승급 반전 등급은 실제 등급 색을 아직 숨기고 직전 티저 빛을 유지 —
           *  실제 등급 색·최대 빛줄기·오로라는 승급 섬광(_chestPang) 때 터집니다(거짓 승급 0) */
          flipKey = st.upFlash ? (st.teaserKey || LADDER[Math.max(0, gIdx - 1)] || 'n') : (st.grade || 'n');
          st.card.dataset.g = flipKey;
          ov.style.setProperty('--gcol', (SKIN_GRADE_BY_KEY[flipKey] || {}).color || '#5ed9ff');
        }
        const cdc = document.getElementById('co-countdown');
        if (cdc) { cdc.classList.remove('pop'); void cdc.offsetWidth; cdc.classList.add('pop'); }
      }
      /* v1.28.76 — 탭마다 금 균열이 뻗어 나감 + v1.29.24 심장박동 진동(루브-더브, 탭마다 강해짐) */
      this._drawChestCrack(st, st.tap);
      this._vibrateChest(st, st.tap >= st.taps
        ? (st.upFlash ? [18, 34, 60] : [16, 26, 46])
        : (st.tap === 1 ? [16, 70, 14] : [22, 54, 18, 54, 26]));
      this._chestSndInc('tap');
      try { g.sfx.chestTap(st.tap, st.taps, gIdx, flipKey); } catch (e) { /* 무시 */ }
      if (st.tap >= st.taps) {
        st.stage = 2;
        st.hitstopMs = 75;               /* v1.29.24 — 짧은 히트스톱 0.075초(0.06~0.09) */
        /* 마지막 탭 = 약한 빛: 승급 반전 등급(레어 이상)은 아직 실제 등급을 드러내지 않고 이전 티저 빛을 유지,
         *  일반/고급은 바로 최종 색으로 고정 — 실제 등급 색·최대 빛줄기는 승급 섬광(_chestPang) 때 터집니다 */
        {
          const fcol = (SKIN_GRADE_BY_KEY[st.grade || 'n'] || {}).color || st.col || '#5ed9ff';
          if (!st.upFlash) {
            st.card.classList.remove('gradeflip', 'gradefinal'); void st.card.offsetWidth; st.card.classList.add('gradefinal');
            st.flipLog.push({ tap: st.tap, grade: st.grade || 'n', color: fcol, final: true });
            st.timers.push(setTimeout(() => { if (this._co === st && st.card) st.card.classList.remove('gradefinal'); }, 260));
            this._chestTeaser(st, st.grade || 'n', st.taps);
            st.card.style.setProperty('--leak', '100%');
          } else {
            st.flipLog.push({ tap: st.tap, grade: st.teaserKey || 'n', color: (SKIN_GRADE_BY_KEY[st.teaserKey || 'n'] || {}).color || fcol, final: true, pre: true });
          }
        }
        this._drawChestCrack(st, st.taps);
        st.card.classList.add('crack', 'hitstop');
        this._chestFinaleStart(st);
      } else if (st.prompt) {
        st.prompt.textContent = '두근두근… 한 번 더! (남은 ' + (st.taps - st.tap) + '번)';
      }
      return { stage: st.stage, tap: st.tap, taps: st.taps };
    }
    if (st.stage === 2) {
      /* v1.29.24 — 빠른 리듬: 반전/히트스톱 중 탭하면 즉시 터뜨리고(stage 2→3), 폭발 직후 탭하면 카드를 바로 엽니다 */
      st.skipped = (st.skipped || 0) + 1;
      if (!st.burstFired) this._chestPang(st);
      this._chestSkipToCards(st);
      if (st.cardIdx < st.cards.length) { this._chestRevealCard(st); return { stage: 3, card: st.cardIdx, total: st.cards.length }; }
      return { stage: st.stage, tap: st.tap, taps: st.taps };
    }
    if (st.stage === 3) {
      if (st.cardIdx < st.cards.length) { this._chestRevealCard(st); return { stage: 3, card: st.cardIdx, total: st.cards.length }; }
      return { stage: 3, card: st.cardIdx, total: st.cards.length, done: true };
    }
    return { stage: st.stage };
  }

  /* v1.29.24 — 등급별 티저 빛줄기: 탭이 쌓일수록 등급 사다리 색(회색→파랑→보라→금빛→무지개 오로라)이
   *  상자 틈(--tcol · --tpow)과 틈새 빛(co-leak, --gcol)으로 새어 나옵니다. 히든('h')은 오로라 레이어 점등 */
  _chestTeaser(st, key, step) {
    const el = document.getElementById('co-teaser');
    const k = key || 'n';
    const tc = (SKIN_GRADE_BY_KEY[k] || {}).color || '#c7d3dd';
    const pow = Math.max(0.2, Math.min(1, (step || 1) / Math.max(1, st.taps || 2)));
    st.teaserKey = k; st.teaserPow = +pow.toFixed(2);
    this._chestSndInc('tease');
    st.teaserLog = st.teaserLog || [];
    st.teaserLog.push({ step: step || 0, key: k, color: tc, pow: st.teaserPow });
    if (el) {
      el.style.setProperty('--tcol', tc); el.style.setProperty('--tpow', String(st.teaserPow));
      el.classList.toggle('aurora', k === 'h');
    }
    const aur = document.getElementById('co-aurora');
    if (aur) aur.classList.toggle('hint', k === 'h');
    if (st.card) { st.card.classList.add('tz', 'tzpulse'); }
    st.timers.push(setTimeout(() => { if (this._co === st && st.card) st.card.classList.remove('tzpulse'); }, 250));
    const ov = document.getElementById('chestopen'); if (ov) ov.style.setProperty('--gcol', tc);
    /* v1.29.24 — 색맹 대비: 티저 등급을 기호+라벨로 병기(실제 등급 색 누출 0 — 티저 사다리 그대로) */
    const gb = document.getElementById('co-gbadge');
    if (gb) {
      const gn = (SKIN_GRADE_BY_KEY[k] || {}).name || '';
      gb.textContent = this._gradeGlyph(k) + ' ' + gn + ' 등급';
      gb.style.setProperty('--gc', tc);
      gb.classList.remove('hidden');
    }
    return { key: k, color: tc, pow: st.teaserPow };
  }

  /* v1.29.24 — 최종 탭 직후: 짧은 히트스톱(75ms) → (레어 이상) 약한 빛 → 한 박자 멈춤 → 팡! 승급 반전 → 폭발 */
  _chestFinaleStart(st) {
    const g = this.game;
    const card = st.card;
    const uf = document.getElementById('co-upflash');
    const up = !!st.upFlash;
    const LADDER = st.LADDER || ['n', 'a', 'r', 'e', 'l', 'h'];
    const gIdx = Math.max(0, LADDER.indexOf(st.grade || 'n'));
    const prevKey = up ? (LADDER[Math.max(0, gIdx - 1)] || 'n') : null;
    const holdMs = 105;
    st.fakeout = up
      ? { fired: true, from: prevKey, to: st.grade, phases: ['weak', 'hold', 'pang'], hitstopMs: st.hitstopMs, holdMs, holdStartMs: 0, pangAt: 0 }
      : { fired: false, from: null, to: st.grade, phases: [], hitstopMs: st.hitstopMs, holdMs: 0 };
    if (up) {
      /* ① 약한 빛 — 하위 등급 색으로 여리게 번쩍 */
      if (uf) { uf.style.setProperty('--ucol', (SKIN_GRADE_BY_KEY[prevKey] || {}).color || '#8fc9ff'); uf.className = 'co-upflash weak'; }
      try { if (g.sfx && g.sfx.chestFakeWeak) g.sfx.chestFakeWeak(gIdx - 1); } catch (e) { /* 무시 */ }
      this._vibrateChest(st, [12]);
    }
    st.timers.push(setTimeout(() => {
      if (this._co !== st || st.burstFired) return;
      card.classList.remove('hitstop');
      if (up) {
        /* ② 한 박자 멈춤 — 빛이 가는 선으로 오므라들며 숨 고르기 */
        if (uf) uf.className = 'co-upflash hold';
        st.fakeout.holdStartMs = st.hitstopMs;
        this._vibrateChest(st, [10]);
        st.timers.push(setTimeout(() => {
          if (this._co !== st || st.burstFired) return;
          this._chestPang(st);
        }, holdMs));
      } else {
        this._chestPang(st);
      }
    }, st.hitstopMs));
    return st.fakeout;
  }

  /* v1.29.24 — 팡! 승급 섬광 + 미세 셰이크 + 승급 화음 → 곧바로 뚜껑 폭발(_chestBurst) */
  _chestPang(st) {
    const g = this.game;
    const uf = document.getElementById('co-upflash');
    const ucol = (SKIN_GRADE_BY_KEY[st.grade] || {}).color || st.col || '#8fc9ff';
    /* v1.29.24 — 승급 반전의 '팡!': 승급 반전 등급은 이 순간에만 실제 등급 색으로 최고조(빛줄기 100% · 균열 100%)
     *  (일반/고급은 마지막 탭에서 이미 최종 색으로 고정했으므로 여기서 다시 쌓지 않음 — 티저 로그 1탭 1회) */
    if (st.card) {
      st.card.dataset.g = st.grade || 'n';
      if (st.upFlash) this._chestTeaser(st, st.grade || 'n', st.taps);
      st.card.style.setProperty('--leak', '100%');
    }
    if (uf) {
      uf.style.setProperty('--ucol', ucol);
      uf.className = 'co-upflash pang' + (st.grade === 'h' ? ' prism' : '');
      if (st.fakeout) st.fakeout.pangAt = 1;
    }
    this._chestQuake(st);
    if (st.upFlash) { try { if (g.sfx && g.sfx.chestUpgrade) g.sfx.chestUpgrade(Math.max(1, st.gIdx || 1)); } catch (e) { /* 무시 */ } }
    return this._chestBurst(st);
  }

  /* v1.29.24 — 미세 셰이크(0.19초). 모달(#chestopen)에 quake 클래스를 잠깐 붙입니다 */
  _chestQuake(st) {
    const ov = $('#chestopen');
    if (st.lite) { if (st.card) st.card.classList.remove('gradefinal'); return st.quakeN || 0; }   /* v1.29.24 — 모션 감소 시 화면 셰이크 생략 */
    st.quakeN = (st.quakeN || 0) + 1;
    if (st.card) st.card.classList.remove('gradefinal');
    if (ov) {
      ov.classList.remove('quake'); void ov.offsetWidth; ov.classList.add('quake');
      st.timers.push(setTimeout(() => { if (this._co === st && ov) ov.classList.remove('quake'); }, 220));
    }
    return st.quakeN;
  }

  /* v1.29.24 — 빠른 리듬: 예고 타이머를 끊고 곧바로 카드 단계로 */
  _chestSkipToCards(st) {
    if (this._co !== st) return false;
    if (st.revealTimer) { clearTimeout(st.revealTimer); st.revealTimer = 0; }
    if (st.card) { st.card.classList.remove('stage-1', 'stage-2', 'hitstop', 'gradefinal'); st.card.classList.add('stage-3'); }
    if (st.stage !== 3) st.skipped = (st.skipped || 0) + 1;
    st.stage = 3;
    return true;
  }

  /* v1.28.69 — 상자 파쇄 조각 15장(5×3): 실제 chest-*.png 를 오프스크린 캔버스로 잘라 조각 캔버스에 그립니다(추가 이미지 0B) */
  _buildChestShards(st, src) {
    const box = document.getElementById('co-shards');
    if (!box) return 0;
    box.innerHTML = '';
    /* v1.29.24 — 프리미엄 박스(원본 아트에 제목·장식이 들어간 포스터형)는 5×3 조각 겹침이
     *  '본체가 세로로 찢긴 슬라이스'처럼 보여서 분할하지 않고 한 장 그대로 보여 줍니다 */
    if (st.def && st.def.premium) { st.shardCount = 0; return 0; }
    const NCOLS = 5, NROWS = 3;
    const srcUrl = src || (st.img && st.img.src) || '';
    for (let r = 0; r < NROWS; r++) {
      for (let c = 0; c < NCOLS; c++) {
        const i = r * NCOLS + c;
        const sh = document.createElement('i');
        /* v1.28.76 — 행별 파편: 위(top)=뚜껑 터져 날아감 · 가운데(mid)=옆으로 튐 · 아래(low)=안으로 꺼지며 열린 몸통을 드러냄 */
        sh.className = 'co-shard ' + (r === 0 ? 'top' : (r === 1 ? 'mid' : 'low')); sh.dataset.i = String(i);
        sh.style.left = (c * 100 / NCOLS) + '%';
        sh.style.top = (r * 100 / NROWS) + '%';
        sh.style.width = (100 / NCOLS + 1.2) + '%';
        sh.style.height = (100 / NROWS + 1.2) + '%';
        if (srcUrl) {
          sh.style.backgroundImage = 'url("' + srcUrl + '")';
          sh.style.backgroundSize = (NCOLS * 100) + '% ' + (NROWS * 100) + '%';
          sh.style.backgroundPosition = (c / (NCOLS - 1) * 100) + '% ' + (r / (NROWS - 1) * 100) + '%';
        }
        /* 균열면이 빛나도록 조각 모양을 제각각 쐐기형으로 */
        sh.style.clipPath = ['polygon(0 0,100% 9%,93% 100%,4% 91%)', 'polygon(6% 0,100% 0,89% 94%,0 100%)', 'polygon(0 10%,94% 0,100% 88%,12% 100%)'][i % 3];
        sh.style.setProperty('--dx', Math.round((c - (NCOLS - 1) / 2) * (34 + (i % 3) * 12)) + 'px');
        sh.style.setProperty('--dy', Math.round((r - (NROWS - 1) / 2) * 46 - 26 - (i % 4) * 8) + 'px');
        sh.style.setProperty('--rot', (((i * 47) % 120) - 60) + 'deg');
        sh.style.setProperty('--dly', ((i % 5) * 12) + 'ms');
        const cv = document.createElement('canvas');
        cv.className = 'co-shard-cv'; cv.width = 64; cv.height = 64;
        sh.appendChild(cv);
        box.appendChild(sh);
      }
    }
    st.shardCount = NCOLS * NROWS;
    if (srcUrl && typeof Image !== 'undefined') {
      const im = new Image();
      im.onload = () => {
        if (this._co !== st) return;
        try {
          const srcCv = document.createElement('canvas');
          srcCv.width = im.naturalWidth || 256; srcCv.height = im.naturalHeight || 256;
          const sg = srcCv.getContext('2d'); sg.drawImage(im, 0, 0);
          const sw = srcCv.width / NCOLS, shh = srcCv.height / NROWS;
          box.querySelectorAll('.co-shard').forEach((sh) => {
            const idx = Number(sh.dataset.i) | 0; const c = idx % NCOLS, r = Math.floor(idx / NCOLS);
            const cv = sh.querySelector('canvas'); if (!cv) return;
            const g = cv.getContext('2d'); g.clearRect(0, 0, cv.width, cv.height);
            g.drawImage(srcCv, c * sw, r * shh, sw, shh, 0, 0, cv.width, cv.height);
            cv.dataset.drawn = '1';
          });
        } catch (e) { /* 캔버스 그리기 실패해도 CSS 배경 조각은 그대로 */ }
      };
      im.src = srcUrl;
    }
    return st.shardCount;
  }

  /* v1.28.76 — 균열 캔버스 준비(빈 캔버스) · 탭마다 금빛 균열을 다시 그립니다 */
  _buildChestCrack(st) {
    const host = st.crackEl || document.getElementById('co-crack');
    if (!host) return;
    host.innerHTML = '';
    const cv = document.createElement('canvas');
    cv.width = 304; cv.height = 284;
    host.appendChild(cv);
    st.crackCv = cv;
    st.crackLevel = 0;
  }
  _drawChestCrack(st, level) {
    const cv = st.crackCv;
    if (!cv) return null;
    const g = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    g.clearRect(0, 0, W, H);
    const frac = Math.min(1, level / Math.max(1, st.taps));
    const cx = W * 0.5, cy = H * 0.47;
    let seed = 91273;
    const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    const rays = 3 + level * 3;
    const maxLen = 30 + 50 * frac;
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (let i = 0; i < rays; i++) {
      const a = (Math.PI * 2 * i) / rays + (rnd() - 0.5) * 0.5;
      let x = cx, y = cy, dir = a;
      g.beginPath(); g.moveTo(x, y);
      const segs = 3 + Math.floor(rnd() * 2);
      for (let s = 0; s < segs; s++) {
        const len = (maxLen / segs) * (0.7 + rnd() * 0.6);
        dir += (rnd() - 0.5) * 0.9;
        x += Math.cos(dir) * len; y += Math.sin(dir) * len;
        g.lineTo(x, y);
      }
      g.strokeStyle = 'rgba(255,206,72,' + (0.55 + 0.45 * frac).toFixed(2) + ')';
      g.lineWidth = 5.2 + 1.6 * frac; g.stroke();
      g.strokeStyle = 'rgba(255,248,208,' + (0.80 + 0.20 * frac).toFixed(2) + ')';
      g.lineWidth = 2.0 + 0.7 * frac; g.stroke();
    }
    g.fillStyle = 'rgba(255,244,190,' + (0.5 + 0.5 * frac).toFixed(2) + ')';
    g.beginPath(); g.arc(cx, cy, 4 + 9 * frac, 0, Math.PI * 2); g.fill();
    st.crackLevel = level;
    st.crackInfo = { level, rays, maxLen: Math.round(maxLen), frac: +frac.toFixed(2) };
    return st.crackInfo;
  }

  /* v1.28.76 — 진동(햅틱): 지원 기기에서만 조용히 호출, 호출 횟수/패턴은 검증용으로 기록 */
  _vibrateChest(st, pattern) {
    try {
      if (st) { st.vib = (st.vib || 0) + 1; st.lastVib = pattern; }
      this._vibCalls = (this._vibCalls || 0) + 1; this._lastVib = pattern;
      if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') navigator.vibrate(pattern);
    } catch (e) { /* 무시 */ }
    return pattern;
  }

  /* v1.28.76 — 실제 재화가 열린 상자 입구(50%, 47%)에서 뿅! 팡! 솟구쳐 나옴
   *   · 골드: 동전 아이콘 6~10개가 좌우 포물선 분수처럼 튕겨 올라갔다 떨어짐 + 카운터 0→N
   *   · 스킬 조각: 조각 카드가 상자 안쪽에서 3D 플립(앞면 공개)으로 솟아오름
   *   · 스킨·감정표현·세리머니: 등급 색 빛기둥이 상자 안에서 뿜어져 나온 뒤 카드 공개 */
  _chestLoot(st) {
    const loot = st.lootEl;
    if (!loot) return null;
    const r = st.r;
    loot.innerHTML = '';
    loot.className = 'co-loot';
    const gold = (r.coins || 0) + (r.bonusCoin || 0);
    const info = { coins: gold, coinEls: 0, shard: !!r.shards, top: null, topGrade: null, pillar: false };
    /* 순서: 빛기둥(뒤) → 카드 → 동전(맨 앞, 카드 위로 지나가며 분수처럼 튐) */
    if (r.shards) {
      const el = document.createElement('div');
      el.className = 'co-lootcard shard';
      el.style.setProperty('--gc', '#4fc3f7');
      el.innerHTML = '<span class="co-ring"></span><span>' + (r.shards.icon || '🧩') + '</span><b>×' + r.shards.n + '</b>';
      loot.appendChild(el);
      info.shard = true;
    }
    const skinDrop = (r.skin && !r.skin.dup && !r.exhausted) ? r.skin : null;
    const skinDropKey = skinDrop ? chestSkinGradeKey(skinDrop) : null;   /* v1.28.79 — 도감 rarity 기준 */
    const top = skinDropKey ? { icon: skinDrop.emoji || '🏸', grade: skinDropKey, gc: (SKIN_GRADE_BY_KEY[skinDropKey] || {}).color || '#c6f24e' }
      : r.emote ? { icon: r.emote.icon || '🎭', grade: r.emote.rarity || 'e', gc: (SKIN_GRADE_BY_KEY[r.emote.rarity || 'e'] || {}).color || '#a678ff' }
      : r.celeb ? { icon: r.celeb.icon || '🏆', grade: r.celeb.rarity || 'l', gc: (SKIN_GRADE_BY_KEY[r.celeb.rarity || 'l'] || {}).color || '#f2c14e' } : null;
    if (top) {
      const isTop = top.grade === 'l' || top.grade === 'h';
      const pil = document.createElement('div');
      pil.className = 'co-pillar' + (isTop ? ' hi' : '');
      pil.style.setProperty('--gcol', top.gc);
      loot.insertBefore(pil, loot.firstChild);
      const el = document.createElement('div');
      el.className = 'co-lootcard top' + (isTop ? ' hi' : '');
      el.style.setProperty('--gc', top.gc);
      el.innerHTML = '<span class="co-ring"></span><span>' + top.icon + '</span>';
      loot.appendChild(el);
      info.top = true; info.topGrade = top.grade; info.pillar = true;
    }
    if (gold > 0) {
      const n = Math.max(6, Math.min(10, Math.ceil(gold / 4)));
      for (let i = 0; i < n; i++) {
        const side = i % 2 === 0 ? -1 : 1;
        const k = Math.floor(i / 2);
        const cx = side * (18 + k * 15 + (i % 3) * 5);
        const up = 50 + ((i * 17) % 40);
        const rot = (i % 2 ? 1 : -1) * (240 + (i * 37) % 300);
        const el = document.createElement('i');
        el.className = 'co-coin'; el.textContent = '🪙';
        el.style.setProperty('--cx', cx + 'px'); el.style.setProperty('--up', up + 'px');
        el.style.setProperty('--rot', rot + 'deg'); el.style.setProperty('--sz', (15 + (i % 3) * 2) + 'px');
        el.style.setProperty('--dly', Math.round((i % 4) * 26) + 'ms');
        loot.appendChild(el);
        info.coinEls += 1;
      }
    }
    void loot.offsetWidth;
    loot.querySelectorAll('.co-lootcard').forEach((el) => el.classList.add('show'));
    loot.querySelectorAll('.co-pillar').forEach((el) => el.classList.add('show'));
    st.looted = true;
    /* 골드 카운터 0 → N */
    if (st.countEl && gold > 0) {
      const el = st.countEl; el.className = 'co-count show'; el.textContent = '🪙 +0';
      const dur = 640, t0 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      const tick = () => {
        if (this._co !== st) return;
        const nowMs = (typeof performance !== 'undefined' ? performance.now() : Date.now());
        const k = Math.min(1, (nowMs - t0) / dur);
        const v = Math.round(gold * (1 - Math.pow(1 - k, 2.2)));
        el.textContent = '🪙 +' + v;
        if (k < 1) st.countTimer = setTimeout(tick, 24);
        else { el.textContent = '🪙 +' + gold; st.countShown = gold; }
      };
      tick();
    }
    return info;
  }

  _chestBurst(st) {
    if (this._co !== st || st.burstFired) return st.stage;
    const g = this.game;
    const card = st.card;
    st.burstFired = true;
    st.stage = 3;
    card.classList.remove('stage-1', 'hitstop', 'gradefinal'); card.classList.add('stage-2');
    /* v1.29.24 — 폭발 직후 짧은 잔진동 정적(0.065초) */
    card.classList.add('hitstop');
    st.timers.push(setTimeout(() => { if (this._co === st && card) card.classList.remove('hitstop'); }, 65));
    /* v1.28.91 — 묵직한 타격 사운드(저음 썸 + 노이즈 임팩트) + 진동 */
    try { if (g.sfx && g.sfx.chestImpact) g.sfx.chestImpact(st.tier || (st.hi ? 2 : 1)); } catch (e) { /* 무시 */ }
    /* v1.28.76 — 열린 상자 입구에서 실제 재화(동전·조각·카드)가 솟구쳐 나옴 + 등급별 진동 */
    st.lootInfo = this._chestLoot(st);
    this._vibrateChest(st, st.hi ? [30, 40, 80, 160] : (st.grade === 'e' ? [24, 30, 70] : [26, 46]));
    /* v1.28.78 — 2단계 등급별 플래시: 일반 1회 · 레어 2회 · 에픽 3회 · 전설/히든 4회(+무지개 테두리 & 세로 빛기둥) */
    this._chestFlashSeq(st);
    if (st.rays) { st.rays.className = 'co-rays show' + (st.hi ? ' hi' : ''); }
    if (st.glow) { st.glow.className = 'co-glow show' + (st.hi ? ' hi' : ''); }
    const beamEl = document.getElementById('co-beam');
    if (beamEl && st.hi) {
      beamEl.className = 'co-beam show' + (st.grade === 'h' ? ' prism' : '');
      st.pillarShown = (st.pillarShown || 0) + 1;
    }
    /* v1.29.24 — 히든 등급: 무지개 오로라가 한 바퀴 돌며 터짐 */
    const aurEl = document.getElementById('co-aurora');
    if (aurEl && st.grade === 'h') { aurEl.classList.remove('hint'); aurEl.className = 'co-aurora show'; st.auroraShown = (st.auroraShown || 0) + 1; }
    /* v1.29.24 — 프리미엄 박스 3종(챌린저/프로/그랜드마스터): 금빛 날개 플래시 + 전용 윙 사운드 */
    if (st.def && st.def.premium) {
      const wg = document.getElementById('co-wings');
      if (wg) { wg.className = 'co-wings show'; st.wingsShown = (st.wingsShown || 0) + 1; }
      this._chestSndInc('wings');
      try { if (g.sfx && g.sfx.chestWings) g.sfx.chestWings(st.def.id === 'grandmaster' ? 3 : (st.def.id === 'probox' ? 2 : 1)); } catch (e) { /* 무시 */ }
    }
    /* 파티클 버스트 — 등급 색 방사형 조각 18~30개 + 스파클(4각 별) 9~14개 + 전설/히든은 골드/핑크 추가 */
    if (st.parts) {
      /* v1.29.24 — 모션 감소/저사양(co-lite)에서는 파티클·스파클 수를 줄여 부담 최소화 */
      const n = st.lite ? (st.hi ? 8 : 5) : (st.hi ? 30 : 18);
      let h = '';
      for (let i = 0; i < n; i++) {
        const a = Math.round((360 / n) * i + (i % 3) * 7);
        const dist = 54 + ((i * 37) % 52) + (st.hi ? 22 : 0);
        const sz = 6 + ((i * 13) % 9) + (st.hi ? 4 : 0);
        const c = i % 4 === 0 ? (st.hi ? '#ff6bd6' : '#ffffff') : (i % 3 === 0 ? '#ffe07a' : st.col);
        h += '<i class="co-pt' + (i % 2 ? ' round' : '') + '" style="--a:' + a + 'deg;--d:' + dist + 'px;--s:' + sz + 'px;--c:' + c + ';animation-delay:' + (i % 5) * 12 + 'ms"></i>';
      }
      const ns = st.lite ? (st.hi ? 4 : 2) : (st.hi ? 14 : 9);
      const spc = st.grade === 'h' ? ['#ff6bd6', '#ffe07a', '#6dff8a', '#5fe6ff'] : ['#ffffff', st.col];
      for (let i = 0; i < ns; i++) {
        const a = Math.round((360 / ns) * i + (i % 2) * 13 + 5);
        const dist = 62 + ((i * 29) % 44) + (st.hi ? 16 : 0);
        const sz = 9 + ((i * 7) % 8) + (st.hi ? 3 : 0);
        const c = spc[i % spc.length];
        h += '<i class="co-spk" style="--a:' + a + 'deg;--d:' + dist + 'px;--s:' + sz + 'px;--c:' + c + ';animation-delay:' + (i % 4) * 18 + 'ms"></i>';
      }
      st.parts.innerHTML = h;
      st.parts.className = 'co-parts show';
    }
    /* v1.28.78 — 4단계 사운드 싱크: 파열음 + (전설/히든 팡파르) + 동전 짤랑임
     * v1.29.24 — 프리미엄 박스(챌린저/프로/그랜드 마스터)는 등급과 무관하게 전용 장조 팡파르 */
    this._chestSndInc('burst');
    try { g.sfx.chestBurst(st.tier || (st.hi ? 2 : 1)); } catch (e) { /* 무시 */ }
    if (st.def && st.def.premium && g.sfx.premiumFanfare) {
      this._chestSndInc('fanfare');
      try { g.sfx.premiumFanfare(st.def.id === 'grandmaster' ? 3 : (st.def.id === 'probox' ? 2 : 1)); } catch (e) { /* 무시 */ }
    } else if (st.hi) {
      this._chestSndInc('fanfare'); try { g.sfx.chestFanfare(st.grade === 'h'); } catch (e) { /* 무시 */ }
    }
    /* v1.29.24 — 1.25초 뒤 파열 이펙트 레이어 정리(카드/요약 단계에 잔상 0) */
    st.timers.push(setTimeout(() => {
      if (this._co !== st) return;
      if (st.rays) st.rays.className = 'co-rays';
      if (st.glow) st.glow.className = 'co-glow';
      if (st.flash) st.flash.className = 'co-flash';
      const shEl = document.getElementById('co-shock'); if (shEl) shEl.className = 'co-shock';
      const bmEl = document.getElementById('co-beam'); if (bmEl) bmEl.className = 'co-beam';
      if (st.parts) { st.parts.className = 'co-parts'; st.parts.innerHTML = ''; }
      const shs = document.getElementById('co-shards'); if (shs) shs.innerHTML = '';
    }, 1250));
    /* v1.28.78 — 3단계 포물선 분출 → 상단 골드 칸으로 빨려 들어가며 숫자 카운트업 */
    st.timers.push(setTimeout(() => { if (this._co === st) this._chestCoinArc(st); }, 220));
    if (st.prompt) { st.prompt.textContent = st.hi ? '⚡ 전설급 스킨의 기운이!! 탭해서 보상 확인' : '팡! 탭해서 보상 카드 열기'; }
    this._chestLive('상자 열림! 보상 ' + (st.cards || []).length + '장');
    /* v1.29.24 — 템포 쫀쫀하게: 폭발 뒤 0.47~0.78초면 첫 카드 등장 · 그 전에 탭하면 즉시 카드 단계로 스킵 */
    const revealDelay = st.hi ? 780 : (st.grade === 'e' ? 580 : 470);
    st.revealDelay = revealDelay;
    st.revealTimer = setTimeout(() => {
      st.revealTimer = 0;
      if (this._co !== st) return;
      if (st.cardIdx === 0) {
        if (st.card) { st.card.classList.remove('stage-2'); st.card.classList.add('stage-3'); }
        st.stage = 3;
        this._chestRevealCard(st);
      }
    }, revealDelay);
    st.timers.push(st.revealTimer);
    return st.stage;
  }

  /* v1.28.78 — 사운드 싱크 카운터(검증용) */
  _chestSndInc(k) {
    this._chestSnd = this._chestSnd || { tap: 0, burst: 0, coin: 0, fanfare: 0 };
    this._chestSnd[k] = (this._chestSnd[k] || 0) + 1;
    return this._chestSnd[k];
  }

  /* v1.28.78 — 2단계 등급별 플래시 연쇄: 일반 1 · 레어 2 · 에픽 3 · 전설/히든 4회 (등급 색은 --gcol) */
  _chestFlashSeq(st) {
    const fl = st.flash;
    if (!fl) return 0;
    const n = st.lite ? 1 : Math.max(1, st.flashN || 1);   /* v1.29.24 — 모션 감소 시 플래시 1회만 */
    const fire = (i) => {
      if (this._co !== st) return;
      fl.className = 'co-flash';
      void fl.offsetWidth;
      fl.className = 'co-flash show' + (st.hi ? ' hi' : '');
      st.flashShown = i + 1;
    };
    fire(0);
    for (let i = 1; i < n; i++) {
      st.timers.push(setTimeout(() => fire(i), 140 * i));
    }
    return n;
  }

  /* v1.28.78 — 3단계: 동전이 상자에서 포물선으로 튀어 상단 골드 칸으로 빨려 들어가며 숫자 카운트업 */
  _chestCoinArc(st) {
    const fly = document.getElementById('co-fly');
    const goldEl = document.getElementById('co-gold');
    const gn = document.getElementById('co-gold-n');
    if (!fly || !goldEl || !gn) return 0;
    fly.innerHTML = '';
    const fr = fly.getBoundingClientRect();
    const gr = goldEl.getBoundingClientRect();
    const stageEl = st.card ? st.card.querySelector('.co-stage') : null;
    const sr = stageEl ? stageEl.getBoundingClientRect() : null;
    const sx = sr ? (sr.left + sr.width / 2 - fr.left) : 160;
    const sy = sr ? (sr.top + sr.height * 0.47 - fr.top) : 110;
    const gx = gr.left + gr.width / 2 - fr.left;
    const gy = gr.top + gr.height / 2 - fr.top;
    const gold = Math.max(0, (st.goldTo || 0) - (st.goldFrom || 0));
    const n = gold > 0 ? Math.max(4, Math.min(7, Math.ceil(gold / 18))) : 0;
    st.flyN = n;
    st.flyDone = false;
    if (n === 0) {
      gn.textContent = (st.goldTo || 0).toLocaleString();
      st.goldShown = st.goldTo || 0; st.flyDone = true;
      return 0;
    }
    for (let i = 0; i < n; i++) {
      const c = document.createElement('i');
      c.className = 'co-flycoin'; c.textContent = '🪙';
      c.style.left = (sx + ((i % 3) - 1) * 8) + 'px';
      c.style.top = (sy + ((i % 2) ? 6 : -4)) + 'px';
      c.style.setProperty('--dx', ((gx - sx) + ((i % 3) - 1) * 6) + 'px');
      c.style.setProperty('--dy', ((gy - sy) + ((i % 2) ? 4 : -4)) + 'px');
      c.style.setProperty('--dly', (i * 55) + 'ms');
      fly.appendChild(c);
    }
    this._chestSndInc('coin');
    try { this.game.sfx.chestCoin(); } catch (e) { /* 무시 */ }
    /* 동전이 골드 칸에 닿기 시작하면 숫자 카운트업 + 골드 칸 팝 */
    st.timers.push(setTimeout(() => {
      if (this._co !== st) return;
      goldEl.classList.add('count');
      const dur = 520, t0 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      const from = st.goldFrom || 0, to = st.goldTo || 0;
      const tick = () => {
        if (this._co !== st) return;
        const nowMs = (typeof performance !== 'undefined' ? performance.now() : Date.now());
        const k = Math.min(1, (nowMs - t0) / dur);
        const v = Math.round(from + (to - from) * (1 - Math.pow(1 - k, 2.2)));
        gn.textContent = v.toLocaleString();
        st.goldShown = v;
        if (k < 1) st.goldTimer = setTimeout(tick, 26);
        else { gn.textContent = to.toLocaleString(); st.goldShown = to; st.flyDone = true; }
      };
      tick();
    }, 40 + n * 55 + 300));
    return n;
  }

  /* v1.29.24 — 상자 개봉 완료 → 상자 소멸 + '상자 안에서 나오는 것처럼' 그 자리에서 보상 아이템이 크게 솟아오릅니다.
   *   (사용자: "상자 까면 상자 사라지고 상자안에서 나오는것처럼 상자위치에 템이떠야해")
   *   · #chestopen.co-sum-mode → .co-stage 자식(상자·빛·윙·별가루…)은 CSS 로 페이드아웃
   *   · #co-loothero 는 .co-stage 정중앙(상자가 있던 바로 그 자리)에서 스케일 바운스 + 등급 후광으로 표시
   *   · 우선순위: 파츠/스킨(3D 클로즈업·라켓) > 감정표현/세리머니 > 파편 > 조각 > 골드 */
  _chestShowLootHero(st) {
    const ov = document.getElementById('chestopen');
    const el = document.getElementById('co-loothero');
    const cards = (st && st.cards) || [];
    if (!ov || !el || !cards.length) return null;
    const pick = cards.find((c) => c.kind === 'skin' || c.kind === 'emote' || c.kind === 'celeb')
      || cards.find((c) => c.kind === 'dup')
      || cards.find((c) => c.kind === 'shard')
      || cards[0];
    let inner = '', mult = '';
    const name = String(pick.main || '').replace(/\s+/g, ' ');
    const col = pick.gc || st.col || '#ffd24a';
    if (pick.kind === 'skin' && pick.skinId) {
      const part = pick.pieceId ? String(pick.pieceId).split(':')[1] : '';
      inner = part
        ? '<img class="clh-img clh-part" id="co-hero-img" src="' + partIconSrc(pick.skinId, part) + '" alt="" width="176" height="176" draggable="false">'
        : '<img class="clh-img clh-racket" id="co-hero-img" src="./assets/rackets/' + pick.skinId + '.webp?v=' + PART_ICON_VER + '" alt="" width="140" height="180" draggable="false">';
    } else if (pick.kind === 'dup') {
      inner = '<i class="clh-emoji" id="co-hero-emo" aria-hidden="true">✨</i>';
      mult = '+' + (pick.dupN || 1);
    } else if (pick.kind === 'shard') {
      inner = '<i class="clh-emoji" id="co-hero-emo" aria-hidden="true">' + (pick.icon || '🧩') + '</i>';
      mult = String(pick.main || '');
    } else if (pick.kind === 'gold') {
      inner = '<i class="clh-emoji" id="co-hero-emo" aria-hidden="true">🪙</i>';
      mult = String(pick.main || '');
    } else if (pick.kind === 'emote' || pick.kind === 'celeb') {
      inner = '<i class="clh-emoji" id="co-hero-emo" aria-hidden="true">' + (pick.icon || '🎭') + '</i>';
    } else {
      inner = '<i class="clh-emoji" id="co-hero-emo" aria-hidden="true">' + (pick.icon || '🎁') + '</i>';
    }
    el.style.setProperty('--lhcol', col);
    el.className = 'co-loothero show k-' + (pick.kind || 'item');
    el.innerHTML = '<i class="clh-rays" aria-hidden="true"></i><i class="clh-halo" aria-hidden="true"></i>' + inner
      + (mult ? '<b class="clh-mult" id="co-hero-mult">' + mult + '</b>' : '')
      + (name ? '<em class="clh-name" id="co-hero-name">' + name + '</em>' : '');
    /* 상자·윙 폭발 연출(프리미엄 금빛 윙 포함)이 끝난 뒤에 상자를 페이드아웃 — 0.48초 뒤 co-sum-mode */
    st.summaryMode = false;
    const showHero = () => {
      if (this._co !== st) return;
      ov.classList.add('co-sum-mode');
      st.summaryMode = true;
    };
    if (st.timers) st.timers.push(setTimeout(showHero, 480));
    else showHero();
    const im = el.querySelector('img');
    st.lootHero = { kind: pick.kind || '', main: name, img: im ? (im.getAttribute('src') || '') : '', mult };
    return st.lootHero;
  }
  /* v1.29.24 — 결과 요약: 획득 골드 · 파츠 · 파편을 그룹별로 한눈에 (카드 1장 = .cos-item 1개 유지) */
  _chestShowSummary(st) {
    const el = document.getElementById('co-summary');
    if (!el) return '';
    const cards = st.cards || [];
    const groups = { gold: [], skill: [], gshard: [], part: [] };
    let itemN = 0;
    const chip = (cls, icon, main, label) => {
      itemN += 1;
      return '<span class="cos-item ' + cls + '"><i>' + (icon || '🎁') + '</i><b>' + (main == null ? '' : main) + '</b>' + (label ? '<span class="cos-l">' + label + '</span>' : '') + '</span>';
    };
    cards.forEach((c) => {
      const kind = c.kind || '';
      if (kind === 'gold') {
        groups.gold.push(chip('gold' + (c.bonus ? ' bonus' : ''), c.icon || '🪙', c.main, c.bonus ? '보너스 골드' : ''));
      } else if (kind === 'shard') {
        groups.skill.push(chip('rd-skill', c.icon || '🧩', c.main, c.sub || '스킬 조각'));
      } else if (kind === 'dup') {
        /* 중복 → 등급 파편 +1: 아쉬움 대신 파편 승격으로 표시 */
        groups.gshard.push(chip('rd-shard', '✨', '+' + (c.dupN || 1), (c.dupGradeName || '') + ' 파편'));
      } else {
        const cls = kind === 'emote' ? 'rd-emote' : (kind === 'celeb' ? 'rd-celeb' : (kind === 'skin' || kind === 'part' ? 'rd-part' : 'rd-part'));
        groups.part.push(chip(cls, c.icon || '🏸', c.main, ''));
      }
    });
    const rows = [];
    if (groups.gold.length) rows.push('<div class="cos-row cos-gold"><span class="cos-k"><i>🪙</i>골드</span><span class="cos-v">' + groups.gold.join('') + '</span></div>');
    if (groups.skill.length) rows.push('<div class="cos-row cos-skill"><span class="cos-k"><i>🧩</i>스킬 조각</span><span class="cos-v">' + groups.skill.join('') + '</span></div>');
    if (groups.gshard.length) rows.push('<div class="cos-row cos-gshard"><span class="cos-k"><i>✨</i>파편</span><span class="cos-v">' + groups.gshard.join('') + '</span></div>');
    if (groups.part.length) rows.push('<div class="cos-row cos-part"><span class="cos-k"><i>🏸</i>파츠</span><span class="cos-v">' + groups.part.join('') + '</span></div>');
    /* v1.29.24 — 연속 개봉 누적 요약(2회 이상 이어 열었을 때만 · 단발 개봉은 숨김) */
    let chainHtml = '';
    const ch = st.chain || this._chestChain;
    if (ch && ch.n >= 2) {
      const bits = ['<em class="cc-gold">🪙 +' + Number(ch.gold || 0).toLocaleString() + '</em>'];
      if (ch.shard > 0) bits.push('<em class="cc-shard">✨ 파편 +' + ch.shard + '</em>');
      if (ch.part > 0) bits.push('<em class="cc-part">🏸 새 파츠 +' + ch.part + '</em>');
      st.chainText = '연속 개봉 ' + ch.n + '회 · 누적 🪙 +' + Number(ch.gold || 0).toLocaleString() + (ch.shard > 0 ? ' · ✨ 파편 +' + ch.shard : '') + (ch.part > 0 ? ' · 🏸 새 파츠 +' + ch.part : '');
      /* v1.29.24 — 연속 요약 aria-label(스크린리더가 깔끔한 한 문장으로 읽도록 내부 시각 요소는 aria-hidden) */
      chainHtml = '<div class="cos-chain" id="co-chain" data-n="' + ch.n + '" role="group" aria-label="' + st.chainText.replace(/"/g, '&quot;') + '"><b class="cos-chain-h" aria-hidden="true">🔁 연속 개봉 ' + ch.n + '회</b><span class="cos-chain-v" aria-hidden="true"><i class="cos-chain-k">누적</i>' + bits.join('') + '</span></div>';
    } else {
      st.chainText = '';
    }
    el.innerHTML = '<div class="cos-head">획득 보상</div>' + rows.join('') + chainHtml;
    el.className = 'co-summary show co-sum2';
    st.summaryShown = true;
    st.summaryItems = itemN;
    st.summaryText = itemN + '종: ' + cards.map((c) => String(c.main || '').replace(/\s+/g, ' ') + (c.kind === 'dup' ? ' → ' + (c.dupGradeName || '') + ' 파편 +' + (c.dupN || 1) : '')).join(' · ');
    /* v1.29.24 — 상자 소멸 + 같은 자리에서 보상 아이템이 솟아오르는 히어로 */
    this._chestShowLootHero(st);
    /* v1.29.24 — 결과 요약 아래 [🔑 하나 더 열기] 를 먼저 갱신(버튼 표시로 스크롤 영역 높이가 줄어든 뒤 측정) → 최소한만 부드럽게 스크롤 */
    this._refreshChestMore(st);
    this._refreshChestSkip(st);
    this._chestScrollTo(el, st);
    try { requestAnimationFrame(() => { if (this._co === st) this._chestScrollTo(el, st); }); } catch (e) { /* 무시 */ }
    this._chestLive('보상 ' + itemN + '종 확인 완료' + ((st.chain && st.chain.n >= 2) ? (' · 연속 개봉 ' + st.chain.n + '회') : ''));
    return st.summaryText;
  }

  /* v1.29.24 — 상자 모달 스크롤: 새 카드/요약이 스크롤 영역 밖으로 나갈 때만 최소한으로 부드럽게 이동(점프 최소화) */
  _chestScrollTo(el, st) {
    const scr = document.getElementById('co-scroll');
    if (!scr || !el) return false;
    const top = el.offsetTop;
    const bottom = top + el.offsetHeight;
    const viewTop = scr.scrollTop, viewBot = viewTop + scr.clientHeight;
    if (top >= viewTop - 2 && bottom <= viewBot + 2) return false;   /* 이미 다 보이면 스크롤 0 */
    const maxTop = Math.max(0, scr.scrollHeight - scr.clientHeight);
    /* v1.29.24 — 새 카드/요약의 아래끝이 보이도록 최소 이동(요약이 잘리지 않게 bottom 정렬)
     * v1.29.24 — 14px 미만의 미세 스크롤이면 움직이지 않음(첫 보상 카드 윗부분이 살짝 잘리던 것 방지) */
    const target = Math.max(0, Math.min(maxTop, bottom - scr.clientHeight));
    if (target < 30) return false;
    const smooth = !(st && st.lite);
    try { if (smooth && scr.scrollTo) scr.scrollTo({ top: target, behavior: 'smooth' }); else scr.scrollTop = target; }
    catch (e) { scr.scrollTop = target; }
    return true;
  }

  /* v1.28.70 — 깨진 상자 한가운데 빛 코어에서 보상이 튀어나오는 연결 연출 */
  _chestCorePop(st) {
    const stage = st.card ? st.card.querySelector('.co-stage') : null;
    if (!stage) return;
    const rays = document.createElement('div');
    rays.className = 'co-poprays';
    rays.style.setProperty('--gcol', st.col || '#ffd24a');
    stage.appendChild(rays);
    void rays.offsetWidth;
    rays.classList.add('show');
    st.timers.push(setTimeout(() => { if (rays.parentNode) rays.parentNode.removeChild(rays); }, 640));
  }

  _chestRevealCard(st) {
    if (this._co !== st) return;
    const g = this.game;
    const c = st.cards[st.cardIdx];
    if (!c) return;
    /* v1.29.24 — 카드 단계로 들어가면 티저 등급 기호 배지는 숨김 */
    { const gbH = document.getElementById('co-gbadge'); if (gbH) gbH.classList.add('hidden'); }
    st.cardIdx += 1;
    if (!st.rew) return;
    const elc = document.createElement('div');
    /* v1.29.24 — 히어로 카드(파츠·스킨): 3D 파츠 클로즈업 WebP 크게 + 등급 글로우 · 중복 카드: ✨+1 승격 배지 */
    const isHero = (c.kind === 'skin' || c.kind === 'part');
    const rarCls = c.rarity === 'e' ? ' rar-e' : (c.rarity === 'l' ? ' rar-l' : (c.rarity === 'h' ? ' rar-h' : ''));
    elc.className = 'cr-item cr-card ' + c.cls + (isHero ? ' hero' : '') + (c.kind === 'dup' ? ' dupsh' : '') + rarCls;
    elc.dataset.kind = c.kind || '';
    if (c.rarity) elc.dataset.rarity = c.rarity;
    elc.style.setProperty('--rc', c.gc || '#9aa6b0');
    if (c.gc) elc.style.setProperty('--gc', c.gc);
    if (c.sc) elc.style.setProperty('--sc', c.sc);
    if (c.sc2) elc.style.setProperty('--sc2', c.sc2);
    /* v1.28.80 — 스킨 보상 카드도 실제 3D 썸네일(assets/rackets/{id}.webp)을 즉시 로드 */
    /* v1.29.24 — 파츠 획득 카드는 그 파츠의 3D 클로즈업(assets/parts) · 풀세트/스킨 카드는 3D 라켓 풀샷(assets/rackets) */
    const piecePart = (c.kind === 'skin' && c.pieceId) ? String(c.pieceId).split(':')[1] : '';
    const icoHtml = (c.kind === 'dup')
      ? '<i class="cr-ico cr-ico-dup"><em>' + (c.icon || '✨') + '</em><b>+' + (c.dupN || 1) + '</b></i>'
      : ((c.kind === 'skin' && c.skinId && piecePart)
        ? '<i class="cr-ico cr-ico-piece"><img src="' + partIconSrc(c.skinId, piecePart) + '" alt="" width="160" height="160" draggable="false"></i>'
        : ((c.kind === 'skin' && c.skinId)
          ? '<i class="cr-ico cr-ico-skin"><img src="./assets/rackets/' + c.skinId + '.webp?v=1.29.28" alt="" width="256" height="308" draggable="false"></i>'
          : '<i class="cr-ico">' + c.icon + '</i>'));
    if (c.kind === 'dup') st.dupshown = (st.dupshown || 0) + 1;
    st.flipIdx = (st.flipIdx || 0) + 1;
    /* v1.29.24 — 색맹 대비: 등급 배지에 기호(● ▲ ◆ ★ ♛ ✦) + 등급명 병기 */
    const gKeyC = c.dupGrade || c.rarity || '';
    const gdC = SKIN_GRADE_BY_KEY[gKeyC] || null;
    const gChip = gdC ? ('<em class="cr-gbadge" style="--rc:' + (c.gc || gdC.color) + '">' + this._gradeGlyph(gKeyC) + ' ' + gdC.name + '</em>') : '';
    elc.innerHTML = icoHtml + '<div class="cr-main"><b>' + c.main + gChip + '</b><span>' + c.sub + '</span>' +
      (c.lines ? '<span class="cr-lines"><em class="cr-l1">📊 ' + c.lines.stat + '</em><em class="cr-l2">✦ ' + c.lines.passive + '</em></span>' : '') +
      '</div>' + (c.kind === 'skin' ? '<em class="cr-new">NEW!</em>' : '');
    st.rew.appendChild(elc);
    /* v1.29.24 — 새 카드가 스크롤 영역 밖일 때만 최소한으로 이동(매 카드 scrollHeight 점프 없음) */
    {
      const scr = document.getElementById('co-scroll');
      if (scr) st.timers.push(setTimeout(() => { if (this._co === st && !st.summaryShown) this._chestScrollTo(elc, st); }, 30));
    }
    /* v1.28.79 — 카드가 열리기 시작하면 상자 아래 남아 있던 카운터 알약(co-count)은 사라집니다(상자 아래 잔상 제거) */
    if (st.countTimer) { clearTimeout(st.countTimer); st.countTimer = 0; }
    if (st.countEl) st.countEl.className = 'co-count';
    /* v1.28.70 — 스티어링: 보상 카드가 따로 뜨지 않고 깨진 상자 한가운데(빛 코어)에서 작은 크기로 튀어나와 커지며 카드가 됩니다 */
    let pop = false;
    const core = document.getElementById('co-core');
    if (core && st.rew.offsetParent !== null) {
      const sr = core.getBoundingClientRect(), cr = elc.getBoundingClientRect();
      if (sr.width > 0 && cr.width > 0) {
        const fx = Math.round((sr.left + sr.width / 2) - (cr.left + cr.width / 2));
        const fy = Math.round((sr.top + sr.height / 2) - (cr.top + cr.height / 2));
        elc.style.setProperty('--fx', fx + 'px');
        elc.style.setProperty('--fy', fy + 'px');
        pop = true;
      }
    }
    void elc.offsetWidth;
    elc.classList.add('show');
    /* v1.28.76 — 보상 카드가 상자 입구에서 튀어나오는 순간, 입구의 재화 카드/빛기둥은 카드로 자리이동(제거)하고
     *  동전은 남은 궤적을 마저 그리고 사라집니다 */
    if (st.lootEl && st.looted) {
      st.lootEl.querySelectorAll('.co-lootcard, .co-pillar').forEach((x) => x.remove());
      st.timers.push(setTimeout(() => { if (this._co === st && st.lootEl) st.lootEl.innerHTML = ''; }, 1250));
    }
    if (pop) {
      elc.classList.add('popout');
      this._chestCorePop(st);
      st.card.classList.remove('core-open'); void st.card.offsetWidth; st.card.classList.add('core-open');
      st.timers.push(setTimeout(() => { if (this._co === st && st.card) st.card.classList.remove('core-open'); }, 420));
    }
    try { g.sfx.chestCard(st.cardIdx - 1); } catch (e) { /* 무시 */ }
    if (c.kind === 'skin') {
      const vb = document.createElement('button');
      vb.id = 'chest-view-btn'; vb.className = 'chest-view-btn'; vb.type = 'button'; vb.textContent = '🔍 3D로 360° 보기';
      vb.addEventListener('click', (e) => { e.stopPropagation(); try { g.sfx.ui(); } catch (er) { /* 무시 */ } this.viewFromChest(); });
      st.rew.appendChild(vb);
      st.rew.querySelectorAll('.chest-view-btn').forEach((b) => { if (b !== vb) b.remove(); });
    }
    if (st.left) st.left.textContent = '남은 ' + Math.max(0, st.cards.length - st.cardIdx) + '장';
    /* v1.28.91 — 남은 보상 개수 카운트 배지: 카드가 열릴 때마다 3 → 2 → 1 → 완료 */
    {
      const leftN = Math.max(0, st.cards.length - st.cardIdx);
      st.cdLeft = leftN;
      const cdc = document.getElementById('co-countdown'); const cdn = document.getElementById('co-cd-num'); const cdtx = document.getElementById('co-cd-txt');
      if (cdn) cdn.textContent = String(leftN);
      if (cdc) { cdc.classList.remove('pop', 'show'); cdc.classList.add('hidden'); }   /* v1.29.28 — 중복 알약 비표시(숫자·문구만 상태용으로 갱신) */
      if (cdtx) cdtx.textContent = leftN <= 0 ? '획득 완료!' : (leftN === 1 ? '마지막 보상!' : ('→ ' + Array.from({ length: leftN - 1 }, (_, i) => leftN - 1 - i).join(' → ')));
    }
    /* v1.29.27 — 오른쪽 위 '남은 보상' 배지: 1개씩 열릴 때마다 숫자가 톡! 바운스하며 줄고 0 이 되면 부드럽게 사라짐 */
    {
      const remN = Math.max(0, st.cards.length - st.cardIdx);
      st.remLeft = remN;
      const rb = document.getElementById('co-rem-badge'); const rn = document.getElementById('co-rem-n');
      if (rn) rn.textContent = String(remN);
      if (rb) {
        rb.classList.remove('bump', 'zero', 'gone'); void rb.offsetWidth;
        rb.classList.add('show');
        if (remN <= 0) {
          rb.classList.add('zero');
          st.timers.push(setTimeout(() => { if (this._co === st) { rb.classList.add('gone'); } }, 520));
          st.timers.push(setTimeout(() => { if (this._co === st) { rb.classList.add('hidden'); } }, 900));
        } else {
          rb.classList.add('bump');
        }
      }
      (st.remLog = st.remLog || []).push(remN);
    }
    /* v1.29.27 — ✨ 럭키 보너스 카드 등장: 황금 배지 팝 + 반짝이 12개 */
    if (c.lucky) {
      st.luckyShown = (st.luckyShown || 0) + 1;
      const lk = document.getElementById('co-lucky');
      if (lk) { lk.className = 'co-lucky'; void lk.offsetWidth; lk.classList.add('show'); }
      try {
        for (let i = 0; i < 12; i++) {
          const sp = document.createElement('i');
          sp.className = 'co-spark';
          const ang = (i / 12) * Math.PI * 2, rr2 = 58 + (i % 3) * 22;
          sp.style.setProperty('--sx', Math.round(Math.cos(ang) * rr2) + 'px');
          sp.style.setProperty('--sy', Math.round(Math.sin(ang) * rr2) + 'px');
          sp.style.animationDelay = (i * 18) + 'ms';
          elc.appendChild(sp);
          st.timers.push(setTimeout(() => { try { sp.remove(); } catch (e) { /* 무시 */ } }, 1200 + i * 18));
        }
      } catch (e) { /* 무시 */ }
      try { g.sfx.combo && g.sfx.combo(2); } catch (e) { /* 무시 */ }
    }
    if (st.prompt) st.prompt.textContent = st.cardIdx < st.cards.length ? '탭해서 다음 보상 카드!' : (st.hi ? '✨ 전설급 보상 획득!' : '보상 모두 확인!');
    /* v1.29.24 — aria-live: 보상 카드 공개 안내 (카드 N/M · 이름 · 부제) */
    this._chestLive('보상 카드 ' + st.cardIdx + '/' + st.cards.length + ' · ' + String(c.main || '').replace(/\s+/g, ' ') + (c.sub ? ' · ' + String(c.sub).replace(/\s+/g, ' ') : ''));
    if (st.okBtn) {
      if (st.cardIdx >= st.cards.length) {
        st.okBtn.classList.remove('hidden'); st.okBtn.disabled = false;
        if (st.left) st.left.textContent = '남은 0장';
        /* v1.28.78 — 5단계 한 줄 정렬 요약 */
        this._chestShowSummary(st);
      } else {
        st.okBtn.classList.add('hidden'); st.okBtn.disabled = true;
      }
    }
    this._refreshChestSkip(st);   /* v1.29.24 — 남은 카드가 있으면 [⏩ 빨리 보기] 노출, 마지막 카드면 숨김 */
    return st.cardIdx;
  }

  /* v1.28.78 — 상자 5단계 개봉 연출 상태(검증용) */
  chestState() {
    const st = this._co;
    if (!st) return { open: false };
    const card = st.card || {};
    const sumEl = document.getElementById('co-summary');
    const beamEl = document.getElementById('co-beam');
    return {
      open: true, stage: st.stage, flow: st.flow || 5, tap: st.tap, taps: st.taps, grade: st.grade, hi: !!st.hi,
      squashN: st.squashN || 0, charge: st.charge == null ? 0 : st.charge,
      leak: card.style ? (card.style.getPropertyValue('--leak') || '') : '', crack: st.crackLevel || 0,
      hitstopMs: st.hitstopMs || 0, flashN: st.flashN || 0, flashShown: st.flashShown || 0,
      /* v1.28.91 — 상자 손맛 검증용: 카운트다운 배지 · 등급 승급 탭 반전 기록 */
      cdLeft: st.cdLeft == null ? null : st.cdLeft, cdText: (document.getElementById('co-cd-num') || {}).textContent || '', cdShown: !!(document.getElementById('co-countdown') && document.getElementById('co-countdown').classList.contains('show')),
      cdClass: (document.getElementById('co-countdown') || {}).className || '', cdTxt: (document.getElementById('co-cd-txt') || {}).textContent || '',
      /* v1.29.27 — 오른쪽 위 '남은 보상' 배지 · 럭키 보너스 */
      remLeft: st.remLeft == null ? null : st.remLeft, remText: (document.getElementById('co-rem-n') || {}).textContent || '',
      remClass: (document.getElementById('co-rem-badge') || {}).className || '',
      remRect: (() => { const e = document.getElementById('co-rem-badge'); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; })(),
      cardRect: (() => { const e = document.getElementById('co-card'); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; })(),
      remLog: (st.remLog || []).slice(), luckyShown: st.luckyShown || 0, luckyClass: (document.getElementById('co-lucky') || {}).className || '',
      bonusPart: st.r && st.r.bonusPart ? Object.assign({}, st.r.bonusPart) : null, bonusCards: (st.cards || []).filter((c) => c.lucky).length,
      flipLog: (st.flipLog || []).slice(), hitstopOn: !!(card.classList && card.classList.contains('hitstop')), gradeNow: card.dataset ? (card.dataset.g || '') : '',
      rainbow: !!(card.classList && card.classList.contains('rainbow')),
      beamShown: st.pillarShown || 0, beamClass: beamEl ? beamEl.className : '',
      flyN: st.flyN || 0, flyDone: !!st.flyDone, coinEls: document.querySelectorAll('#co-fly .co-flycoin').length,
      goldFrom: st.goldFrom == null ? 0 : st.goldFrom, goldTo: st.goldTo == null ? 0 : st.goldTo, goldShown: st.goldShown == null ? null : st.goldShown,
      goldText: (document.getElementById('co-gold-n') || {}).textContent || '',
      cardIdx: st.cardIdx || 0, cardsTotal: (st.cards || []).length,
      summaryShown: !!st.summaryShown, summaryItems: sumEl ? sumEl.querySelectorAll('.cos-item').length : 0,
      summaryVisible: !!(sumEl && !sumEl.classList.contains('hidden') && sumEl.classList.contains('show')),
      summaryText: st.summaryText || '',
      /* v1.29.24 — 상자 소멸 + 보상 히어로 상태 */
      summaryMode: !!(document.getElementById('chestopen') && document.getElementById('chestopen').classList.contains('co-sum-mode')),
      lootHero: (() => { const h = document.getElementById('co-loothero'); if (!h) return null; const im = h.querySelector('img'); const hb = h.getBoundingClientRect(); const an = im || h.querySelector('.clh-emoji');
        return { cls: h.className, name: (document.getElementById('co-hero-name') || {}).textContent || '', mult: (document.getElementById('co-hero-mult') || {}).textContent || '',
          img: im ? im.getAttribute('src') : '', imgLoaded: !!(im && im.complete && im.naturalWidth > 0), emoji: (document.getElementById('co-hero-emo') || {}).textContent || '',
          opacity: +getComputedStyle(h).opacity, anim: an ? getComputedStyle(an).animationName : '', box: [Math.round(hb.left), Math.round(hb.top), Math.round(hb.width), Math.round(hb.height)] }; })(),
      sound: Object.assign({ tap: 0, burst: 0, coin: 0, fanfare: 0, tease: 0, wings: 0 }, this._chestSnd || {}),
      vibN: st.vib || 0,
      /* v1.28.91 — 등급별 발광 후광·별가루 상태(검증용) */
      gradeAttr: card.dataset ? (card.dataset.grade || '') : '',
      auraClass: (document.getElementById('co-aura') || {}).className || '',
      dustClass: (document.getElementById('co-dust') || {}).className || '',
      dustN: document.querySelectorAll('#co-dust .co-star').length,
      fx1: (document.getElementById('chestopen') || { style: {} }).style.getPropertyValue('--fx1') || '',
      fx2: (document.getElementById('chestopen') || { style: {} }).style.getPropertyValue('--fx2') || '',
      /* v1.29.24 — 상자 개봉 전면 리뉴얼 검증용: 티저 빛줄기 · 승급 반전 · 셰이크 · 스파클 · 윙 · 오로라 */
      teaserKey: st.teaserKey || '', teaserPow: st.teaserPow || 0, teaserLog: (st.teaserLog || []).slice(),
      teaserClass: (document.getElementById('co-teaser') || {}).className || '',
      teaserColor: (document.getElementById('co-teaser') && document.getElementById('co-teaser').style.getPropertyValue('--tcol')) || '',
      upFlash: !!st.upFlash, upFlashClass: (document.getElementById('co-upflash') || {}).className || '',
      fakeout: st.fakeout ? Object.assign({}, st.fakeout) : null,
      quakeN: st.quakeN || 0, quakeOn: !!(document.getElementById('chestopen') && document.getElementById('chestopen').classList.contains('quake')),
      wingsShown: st.wingsShown || 0, wingsClass: (document.getElementById('co-wings') || {}).className || '',
      auroraShown: st.auroraShown || 0, auroraClass: (document.getElementById('co-aurora') || {}).className || '',
      burstFired: !!st.burstFired, revealPending: !!st.revealTimer, revealDelay: st.revealDelay || 0, skipped: st.skipped || 0,
      tier: st.tier || 1, sparks: document.querySelectorAll('#co-parts .co-spk').length, dots: document.querySelectorAll('#co-parts .co-pt').length,
      dupshown: st.dupshown || 0, flipIdx: st.flipIdx || 0, summaryItems2: st.summaryItems || 0,
      cardAnim: (card.className || ''), ampVar: card.style ? (card.style.getPropertyValue('--amp') || '') : '',
      pressOn: !!(card.classList && card.classList.contains('press')),
      /* v1.29.24 — 연속 개봉 버튼 · 저사양 모드 · aria-live */
      lite: !!st.lite, liteClass: !!(document.getElementById('chestopen') && document.getElementById('chestopen').classList.contains('co-lite')),
      moreShown: !!(document.getElementById('chest-more') && !document.getElementById('chest-more').classList.contains('hidden')),
      moreText: (document.getElementById('chest-more-t') || {}).textContent || '',
      moreSub: (document.getElementById('chest-more-s') || {}).textContent || '',
      moreDisabled: !!(document.getElementById('chest-more') && document.getElementById('chest-more').disabled),
      moreCandidate: st.more ? Object.assign({}, st.more) : null,
      live: (document.getElementById('co-live') || {}).textContent || '',
      /* v1.29.24 — 연속 개봉 누적 · [⏩ 빨리 보기] · 등급 기호 배지 · 프리미엄 무분할 */
      chainN: st.chain ? st.chain.n : 0, chainGold: st.chain ? st.chain.gold : 0, chainShard: st.chain ? st.chain.shard : 0, chainPart: st.chain ? st.chain.part : 0,
      chainText: st.chainText || '', chainDom: document.querySelectorAll('#co-summary .cos-chain').length,
      skipShown: !!(document.getElementById('chest-skip') && !document.getElementById('chest-skip').classList.contains('hidden')),
      skipText: (document.getElementById('chest-skip') || {}).textContent || '',
      skipDisabled: !!(document.getElementById('chest-skip') && document.getElementById('chest-skip').disabled),
      skips: st.skips || 0, skippedN: st.skipped || 0,
      gbadge: (document.getElementById('co-gbadge') || {}).textContent || '', gbadgeHidden: !!(document.getElementById('co-gbadge') && document.getElementById('co-gbadge').classList.contains('hidden')),
      shardsN: document.querySelectorAll('#co-shards .co-shard').length, gChips: document.querySelectorAll('#chest-rewards .cr-gbadge').length,
      /* v1.29.24 — 요약 상점 링크 · 1회성 출석 상자 · aria-label 계측 */
      oneTime: !!st.oneTime, shopLinkShown: !!(document.getElementById('chest-shop-link') && !document.getElementById('chest-shop-link').classList.contains('hidden')),
      shopLinkText: (document.getElementById('chest-shop-link') || {}).textContent || '', shopLinkAria: (document.getElementById('chest-shop-link') || {}).getAttribute ? (document.getElementById('chest-shop-link').getAttribute('aria-label') || '') : '',
      shopLink: st.shopLink ? Object.assign({}, st.shopLink) : null,
      skipAria: (document.getElementById('chest-skip') || {}).getAttribute ? (document.getElementById('chest-skip').getAttribute('aria-label') || '') : '',
      moreAria: (document.getElementById('chest-more') || {}).getAttribute ? (document.getElementById('chest-more').getAttribute('aria-label') || '') : '',
      chainAria: (document.getElementById('co-chain') || {}).getAttribute ? (document.getElementById('co-chain').getAttribute('aria-label') || '') : '',
      chainRole: (document.getElementById('co-chain') || {}).getAttribute ? (document.getElementById('co-chain').getAttribute('role') || '') : '',
    };
  }

  /* 상자 보상 모달에서 '3D로 보기' 또는 확인 닫기 → 새 라켓 스킨이면 3D 뷰어로 */
  viewFromChest() {
    const ov = $('#chestopen');
    if (ov) ov.classList.add('hidden');
    const sk = this._pendingViewSkin;
    this._pendingViewSkin = null;
    this.closeChestReward(true);
    if (sk) {
      const v = this.viewer || (this.game && this.game.viewer);
      if (v) v.openWith({ skinId: sk.id, name: sk.name, rarity: sk.rarity, emoji: sk.emoji, color: sk.color, color2: sk.color2, desc: sk.desc, cfg: sk.cfg, owned: true, equipped: false });
    }
  }

  closeChestReward(silent) {
    const ov = $('#chestopen');
    const st = this._co;
    if (st && st.timers) st.timers.forEach((t) => clearTimeout(t));
    if (st && st.revealTimer) clearTimeout(st.revealTimer);
    if (st && st.countTimer) clearTimeout(st.countTimer);
    if (st && st.goldTimer) clearTimeout(st.goldTimer);
    if (st) { st.timers = []; st.revealTimer = 0; }
    this._co = null;
    if (ov) { ov.classList.add('hidden'); ov.classList.remove('quake', 'co-sum-mode'); }
    { const lhC = document.getElementById('co-loothero'); if (lhC) { lhC.className = 'co-loothero'; lhC.innerHTML = ''; lhC.style.removeProperty('--lhcol'); } }
    const card = ov && ov.querySelector('.chest-card');
    if (card) { card.classList.remove('open', 'shake', 'burst', 'keyopen', 'leak', 'squash', 'stage-1', 'stage-2', 'stage-3', 'hi', 'crack', 'shatter', 'hitstop', 'core-open', 'opened', 'looting', 'slowmo', 'slowmo-lite', 'grade-n', 'grade-a', 'grade-r', 'grade-e', 'grade-l', 'grade-h', 'rainbow', 'premium', 'tz', 'tzpulse', 'press', 'gradeflip', 'gradefinal'); delete card.dataset.grade; card.style.removeProperty('--amp'); }
    /* v1.29.24 — 티저 빛줄기 · 승급 반전 섬광 · 오로라 · 골든 윙 초기화 */
    const teaserElC = $('#co-teaser'); if (teaserElC) { teaserElC.className = 'co-teaser'; teaserElC.style.removeProperty('--tcol'); teaserElC.style.removeProperty('--tpow'); }
    const auroraElC2 = $('#co-aurora'); if (auroraElC2) auroraElC2.className = 'co-aurora';
    const upflashElC = $('#co-upflash'); if (upflashElC) { upflashElC.className = 'co-upflash'; upflashElC.style.removeProperty('--ucol'); }
    const wingsElC = $('#co-wings'); if (wingsElC) wingsElC.className = 'co-wings';
    if (ov) { delete ov.dataset.grade; ov.style.removeProperty('--fx1'); ov.style.removeProperty('--fx2'); }
    const dustElC = $('#co-dust'); if (dustElC) { dustElC.className = 'co-dust'; dustElC.innerHTML = ''; }
    const auraElC = $('#co-aura'); if (auraElC) auraElC.className = 'co-aura';
    const shardsEl = $('#co-shards'); if (shardsEl) shardsEl.innerHTML = '';
    const flyElC = $('#co-fly'); if (flyElC) flyElC.innerHTML = '';
    const beamElC = $('#co-beam'); if (beamElC) beamElC.className = 'co-beam';
    const sumElC = $('#co-summary'); if (sumElC) { sumElC.className = 'co-summary hidden'; sumElC.innerHTML = ''; }
    const gElC = $('#co-gold'); if (gElC) gElC.classList.remove('count');
    const crackEl = $('#co-crack'); if (crackEl) crackEl.innerHTML = '';
    const lootEl = $('#co-loot'); if (lootEl) { lootEl.innerHTML = ''; lootEl.className = 'co-loot'; }
    const countEl = $('#co-count'); if (countEl) { countEl.className = 'co-count'; countEl.textContent = ''; }
    ov && ov.querySelectorAll('.co-poprays').forEach((x) => x.remove());
    if (ov) ov.classList.remove('co-lite', 'quake');
    const moreBtnC = $('#chest-more'); if (moreBtnC) { moreBtnC.classList.add('hidden'); moreBtnC.disabled = false; }
    { const mtC = $('#chest-more-t'); if (mtC) mtC.textContent = '🔑 하나 더 열기'; const msC = $('#chest-more-s'); if (msC) msC.textContent = ''; }
    /* v1.29.24 — [⏩ 빨리 보기]·등급 기호 배지 초기화 · 체인이 끝났으면 누적 상태도 정리 */
    { const skC = $('#chest-skip'); if (skC) { skC.classList.add('hidden'); skC.disabled = false; skC.textContent = '⏩ 빨리 보기'; skC.setAttribute('aria-label', '⏩ 빨리 보기'); } }
    { const slC = $('#chest-shop-link'); if (slC) { slC.classList.add('hidden'); slC.disabled = false; } }
    { const gbC = $('#co-gbadge'); if (gbC) { gbC.classList.add('hidden'); gbC.textContent = ''; gbC.style.removeProperty('--gc'); } }
    if (!this._coChaining) { this._chestChain = null; this._chainJoin = false; }
    const liveC = $('#co-live'); if (liveC) liveC.textContent = '';
    const coreEl = $('#co-core'); if (coreEl) coreEl.className = 'co-core';
    const shockEl = $('#co-shock'); if (shockEl) shockEl.className = 'co-shock';
    const cdcEl = $('#co-countdown'); if (cdcEl) cdcEl.className = 'co-countdown';
    const crbEl = $('#co-rem-badge'); if (crbEl) crbEl.className = 'co-rem-badge hidden';
    const clkEl = $('#co-lucky'); if (clkEl) clkEl.className = 'co-lucky';
    this.refreshMenu();
    /* 열쇠 시트에서 열었으면 보상 모달이 닫힌 뒤 시트를 다시 보여 줍니다 */
    if (this._kcOpen) {
      const sheet = $('#keychest');
      if (sheet) { sheet.classList.remove('hidden'); this.renderKeyChest(); }
    }
    if (!silent && this._pendingViewSkin) {
      const sk = this._pendingViewSkin;
      this._pendingViewSkin = null;
      const v = this.viewer || (this.game && this.game.viewer);
      if (v) v.openWith({ skinId: sk.id, name: sk.name, rarity: sk.rarity, emoji: sk.emoji, color: sk.color, color2: sk.color2, desc: sk.desc, cfg: sk.cfg, owned: true, equipped: false });
    } else if (silent) this._pendingViewSkin = null;
    /* v1.28.91 — 상자 보상 닫힘 → 첫 90초 온보딩 다음 단계(가방 1탭 장착) 연결
     * v1.29.24 — 연속 개봉 체인 중간에는 넘기지 않고 체인이 끝났을 때 1회만 */
    if (!this._coChaining) { try { if (this.game && this.game.onChestRewardClosed) this.game.onChestRewardClosed(); } catch (e) { /* 무시 */ } }
    /* v1.29.28 — 🎁 보스 보상 상자 연속 개봉: [확인]으로 닫는 순간 남은 상자가 있으면 0.14초 뒤 바로 이어서 팝업 */
    if (this._bossChestChain && !this._co) {
      const g2 = this.game;
      clearTimeout(this._bossChestNextT);
      this._bossChestNextT = setTimeout(() => {
        if (this._co) return;
        const nx = (g2 && g2.nextBossChest) ? g2.nextBossChest() : null;
        if (nx) {
          this._bossChestShown = (this._bossChestShown || 0) + 1;
          try { this.showChestReward(nx); this._afterChestReward(); } catch (e) { /* 무시 */ }
        } else {
          this._bossChestChain = false;
        }
      }, 140);
    }
  }

  /* v1.28.19 — 콤보 3/5/10 버스트 연출 */
  comboBurst(tier, color) {
    const b = $('#combo-burst');
    if (!b) return;
    b.style.setProperty('--cb', color || '#c6f24e');
    b.innerHTML = '<span class="cb-ring"></span><span class="cb-ring r2"></span><b>' + tier + '<small>COMBO!</small></b>';
    b.classList.remove('show');
    void b.offsetWidth;
    b.classList.add('show');
    clearTimeout(this._cbT);
    this._cbT = setTimeout(() => b.classList.remove('show'), 1000);
  }

  refreshMenu() {
    /* v1.28.52 — 진행 중인 트로피 상승 연출이 있으면 정지(외부에서 메뉴 상태를 다시 그릴 때 값이 우선) */
    this.cancelTrophyGain();
    const s = save;
    $$('#diff-group button[data-diff]').forEach((b) => b.classList.toggle('active', b.dataset.diff === s.settings.diff));
    $$('#diff-group .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.diff === s.settings.diff));
    $$('#mode-group .seg-btn').forEach((b) => b.classList.toggle('active', Number(b.dataset.mode) === s.settings.mode));
    const ht = $('#hand-toggle');
    if (ht) {
      ht.setAttribute('aria-pressed', s.settings.leftHand ? 'true' : 'false');
      ht.querySelector('b').textContent = s.settings.leftHand ? '왼손' : '오른손';
      ht.querySelector('.tgl-ico').textContent = s.settings.leftHand ? '🤚' : '✋';
    }
    /* v1.28.57 — 난이도 4칸 삭제 → 내 트로피 조 자동 매칭 · 승급 도전 배너/CTA */
    this.refreshSkin();
    this._refreshLeagueUi();

    /* 경기 설정 시트 — 상대 스타일 칩 */
    const wrap = $('#style-group');
    if (wrap) {
      wrap.innerHTML = '';
      Object.values(AI_STYLES).forEach((st) => {
        const b = el('button', 'style-chip' + ((save.settings.style || 'attacker') === st.key ? ' active' : ''));
        b.innerHTML = '<b>' + st.name + '</b><small>' + st.tag + '</small>';
        b.addEventListener('click', () => { save.settings.style = st.key; persist(); this.refreshMenu(); this.game.sfx.ui(); });
        wrap.appendChild(b);
      });
      const desc = $('#style-desc');
      if (desc) desc.textContent = AI_STYLES[save.settings.style || 'attacker'].desc;
    }

    this._updateTopBar();
    this.renderChests();
    this.renderAttendanceStrip();
    this.renderStreakBadge();
    this.syncEmoteBlock();
    /* v1.28.62 — 로비 튜토리얼 배너 표시 · 관리자 패널 표시 갱신 */
    this.refreshTutorialBanner();
    this.refreshAdminUi();
    /* v1.28.19 — 오늘의 실전 전술 도전 3개 스트립 */
    if (this.game.challengeState) this.renderTacticStrip(this.game.challengeState());
    /* v1.28.91 — 🎁 혜택 배지 · 열려 있으면 혜택 모달 내용도 갱신 */
    this._updateBenefitBadge();
    if (this._bnOpen) this.renderBenefit();

    const rl = $('#record-line');
    if (rl) rl.textContent = '전적 ' + s.record.wins + '승 ' + s.record.losses + '패 · 최장 랠리 ' + (s.record.bestRally || 0) + '타';
    const shopBtn = $('#shop-open');
    if (shopBtn) {
      const sc = shopBtn.querySelector('small');
      if (sc) sc.textContent = (BODIES[racket().body] || {}).name || '라켓';
    }
    const gsub = $('#growth-sub');
    if (gsub) gsub.textContent = 'Lv ' + (save.profile.level || 1);
    this.renderRivals();
    this.renderGrowth();
  }

  /* ---------------- 성장 패널 ---------------- */
  renderProfile() { this._updateTopBar(); }

  /* ---------------- 급수 · 승급전 (v1.8) ---------------- */
  setRank(info) {
    this._rank = info;
    const chip = $('#rank-chip');
    if (chip && info && info.rank) {
      const r = info.rank;
      chip.innerHTML = '<b style="color:' + (r.color || '#9aa6b0') + '">' + r.name + '</b><span>' + (r.title || '') + '</span>';
      chip.classList.remove('ready');
    }
    this._updateTopBar();
  }

  renderPromo(info) {
    info = info || promoInfo();
    const box = $('#promo-box');
    if (!box) return;
    const r = info.rank;
    const nx = info.next;
    const rankEl = $('#g-rank');
    if (rankEl) {
      rankEl.textContent = r.name + ' · ' + r.title;
      rankEl.style.color = r.color || '#9aa6b0';
    }
    box.classList.toggle('ready', !!info.ready);
    box.classList.toggle('max', !!info.max);
    const banner = $('#gp-banner');
    if (banner) {
      banner.classList.toggle('show', !!info.ready);
      banner.textContent = info.max ? '' : '🔥 승급전 가능!';
    }
    const fill = $('#gp-fill');
    if (fill) {
      fill.style.width = Math.round((info.max ? 1 : info.pct) * 100) + '%';
      fill.style.background = info.ready ? 'linear-gradient(90deg,#f2c14e,#fff0a8)' : 'linear-gradient(90deg,#4aa3ff,#8fe1ff)';
    }
    const pts = $('#gp-pts');
    if (pts) {
      pts.textContent = info.max
        ? '최고 급수 · 체전 무대'
        : '시합 포인트 ' + info.pts + ' / ' + info.need + '  (승 +3 · 패 +1)';
    }
    const sub = $('#gp-next');
    if (sub) sub.textContent = info.max ? '모든 승급전을 마쳤어요' : '다음 급수 ' + nx.name + ' · ' + nx.title;
    // v1.15 — 승급하면 열리는 보상 미리보기
    const unl = $('#gp-unlocks');
    if (unl) {
      const list = info.max ? (r.perks || []) : (info.unlocks || rankUnlocks(nx));
      unl.innerHTML = list.map((u) => {
        const icon = u.icon || '•';
        const label = u.label || u;
        return '<span class="gp-unlock"><i>' + icon + '</i>' + label + '</span>';
      }).join('');
    }
    const btn = $('#promo-btn');
    if (btn) {
      btn.disabled = !info.ready;
      btn.textContent = info.max
        ? '최고 급수'
        : (info.ready ? '🔥 승급전 신청 · 11점 단판' : '포인트 ' + Math.max(0, info.need - info.pts) + '점 더 필요');
    }
  }

  /* v1.15 — 시작 화면의 승급 목표 스트립 (다음 급수까지 남은 점수 + 해금 보상) */
  renderPromoStrip(info) {
    info = info || promoInfo();
    const box = $('#promo-strip');
    if (!box) return;
    const r = info.rank, nx = info.next;
    const cur = $('#ps-cur'), nxt = $('#ps-next'), pts = $('#ps-pts'), fill = $('#ps-fill');
    if (cur) { cur.textContent = r.name; cur.style.color = r.color || '#9aa6b0'; }
    if (nxt) nxt.textContent = nx ? nx.name : '체전급';
    if (pts) {
      pts.textContent = info.max
        ? '최고 급수'
        : (info.ready ? '승급전 준비 완료' : info.pts + ' / ' + info.need);
      pts.style.color = info.ready ? '#ffe08a' : '';
    }
    if (fill) {
      fill.style.width = Math.round((info.max ? 1 : info.pct) * 100) + '%';
      fill.style.background = info.ready ? 'linear-gradient(90deg,#f2c14e,#fff0a8)' : 'linear-gradient(90deg,#3f8fd0,#7fd8ff)';
    }
    const unl = $('#ps-unlocks');
    if (unl) {
      const list = (info.max ? (r.perks || []) : (info.unlocks || rankUnlocks(nx))).slice(0, 3);
      unl.innerHTML = list.map((u) => '<span><i>' + (u.icon || '•') + '</i>' + (u.label || u) + '</span>').join('');
    }
    const cta = $('#ps-cta');
    if (cta) {
      const remain = Math.max(0, info.need - info.pts);
      cta.textContent = info.max
        ? '체전 무대 · 최고 급수'
        : (info.ready ? '🔥 승급전 가능! · 지금 도전'
          : '승리 +3점 · ' + nx.name + '까지 ' + remain + '점 (약 ' + Math.ceil(remain / 3) + '승)');
    }
    box.classList.toggle('ready', !!info.ready);
    box.classList.toggle('max', !!info.max);
  }

  _renderTactics(root) {
    if (!root) return;
    root.innerHTML = '';
    tacticRows().forEach((t) => {
      const card = el('div', 'uc-card tac');
      card.dataset.tactic = t.id;
      let pips = '<div class="uc-pips">';
      for (let i = 0; i < TACTIC_MAX; i++) {
        pips += '<i class="' + (i < t.level ? 'on' : '') + '"' +
          (i < t.level ? ' style="background:' + t.color + ';box-shadow:0 0 8px ' + t.color + '88"' : '') + '></i>';
      }
      pips += '</div>';
      card.innerHTML =
        '<div class="uc-ico" style="color:' + t.color + '">' + t.icon + '</div>' +
        '<div class="uc-body">' +
          '<div class="uc-top"><b>' + t.name + '</b><span class="uc-lv">Lv ' + t.level + '<i>/' + TACTIC_MAX + '</i></span></div>' +
          pips +
          '<div class="uc-cmp tac-cmp"><b>' + (t.level ? t.effect : '없음') + '</b>' +
            (t.max ? '' : '<s>→</s><em>' + t.nextEffect + '</em>') + '</div>' +
        '</div>' +
        '<button class="uc-btn"' + (t.max || !t.afford ? ' disabled' : '') + '>' +
          (t.max ? '<b>MAX</b>' : '<b>+1</b><span>🪙' + t.cost + '</span>') +
        '</button>';
      card.querySelector('.uc-btn').addEventListener('click', () => {
        const r = upgradeTactic(t.id);
        if (r.ok) {
          this.game.sfx.buy();
          toast(t.name + ' Lv.' + r.level + '  (-' + r.cost + ' 코인)');
          card.classList.add('pop');
          setTimeout(() => card.classList.remove('pop'), 320);
        } else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
        this._renderTactics(root);
        this._syncCoins();
        this.renderGrowth();
      });
      root.appendChild(card);
    });
  }

  renderRivals() {
    const box = $('#rival-list');
    if (!box) return;
    const rows = rivalRows();
    const cleared = rows.filter((r) => r.cleared).length;
    const cnt = $('#rival-count');
    if (cnt) cnt.textContent = cleared + ' / ' + rows.length + '  격파';
    box.innerHTML = '';
    rows.forEach((r) => {
      const item = el('div', 'rival-item' + (r.cleared ? ' cleared' : '') + (r.current ? ' current' : '') + (r.unlocked ? '' : ' locked'));
      const left = el('div', 'ri-emoji', r.cleared ? '👑' : r.emoji);
      const mid = el('div', '');
      mid.innerHTML = '<div class="ri-name">' + r.name + (r.cleared ? '<small>격파</small>' : '') + '</div>' +
        '<div class="ri-line">' + r.tag + ' · ' + r.line + '</div>';
      const btn = el('button', 'ri-btn' + (r.cleared ? ' again' : ''), r.cleared ? '재도전' : (r.unlocked ? '도전' : '잠김'));
      btn.disabled = !r.unlocked;
      btn.addEventListener('click', () => {
        if (!r.unlocked) return;
        this.game.sfx.unlock();
        this.game.startRival(r);
      });
      item.appendChild(left); item.appendChild(mid); item.appendChild(btn);
      box.appendChild(item);
    });
  }

  /* v1.28.19 — 강화 화면: 능력치 · 스킬(조각/코인) · 라켓 스킨 등급 보너스 */
  renderGrowth() {
    const x = expInfo();
    const badge = $('#lv-badge');
    if (badge) {
      badge.textContent = 'LV ' + x.level;
      const fill = $('#lv-fill');
      if (fill) fill.style.width = Math.round(x.frac * 100) + '%';
      const meta = $('#lv-meta');
      if (meta) meta.textContent = x.max ? '최고 레벨 · EXP ' + x.exp : 'EXP ' + x.exp + ' / ' + x.need;
      /* v1.28.61 — 레벨 진행 바 아래 다음 🔑 마일스톤 한 줄 */
      const kh = $('#lv-key-hint');
      if (kh) {
        kh.textContent = x.max ? '최고 레벨 달성 · 🔑 열쇠 보상 완료'
          : '다음 🔑 열쇠 보상: LV ' + x.nextKey + ' · ' + Math.max(1, x.nextKey - x.level) + '레벨 남음';
      }
      const st = $('#lv-streak');
      if (st) {
        const streak = save.profile.streak || 0;
        st.textContent = streak > 1 ? streak + '연승 · 최고 ' + (save.profile.bestStreak || 0) : '연승 ' + streak;
      }
      const ti = arenaInfo(save.trophy || 0);
      const ge = $('#g-grade');
      if (ge) {
        ge.textContent = ti.arena.icon + ' ' + ti.arena.name + ' · 🏆 ' + ti.trophy + ' / ' + TROPHY_MAX.toLocaleString();
        ge.style.color = ti.arena.color;
        ge.style.background = ti.arena.color + '1c';
      }
    }

    this._renderStatPanel($('#up-stats'));
    this._renderAimAcc();
    this.renderUpSkills();
    this.renderUpSkins();

    /* 미션 (접힘) */
    const ml = $('#mission-list');
    if (ml) {
      ml.innerHTML = '';
      const rows = missionRows();
      const mc = $('#m-count');
      if (mc) mc.textContent = rows.filter((m) => m.claimed).length + ' / ' + rows.length;
      rows.forEach((m) => {
        const row = el('div', 'mission-row');
        row.innerHTML = '<div><div class="mr-name">' + m.name + '</div>' +
          '<div class="mr-bar"><i style="width:' + Math.round((m.val / m.target) * 100) + '%"></i></div>' +
          '<div class="mr-meta">' + m.val + ' / ' + m.target + ' · +' + m.coin + ' 코인</div></div>';
        const b = el('button', 'mr-btn' + (m.claimed ? ' done' : ''), m.claimed ? '완료' : (m.done ? '+' + m.coin + ' 받기' : '진행 중'));
        b.disabled = m.claimed || !m.done;
        b.addEventListener('click', () => {
          const r = claimMission(m.id);
          if (r.ok) { toast('미션 완료! +' + r.coin + ' 코인'); this.game.sfx.buy(); this.refreshMenu(); }
        });
        row.appendChild(b);
        ml.appendChild(row);
      });
    }

    /* 도감 (접힘) */
    const cx = codexInfo();
    const pct = $('#codex-pct');
    if (pct) pct.textContent = cx.pct + '%';
    const cf = $('#codex-fill');
    if (cf) cf.style.width = cx.pct + '%';
    const cs = $('#codex-slots');
    if (cs) {
      cs.innerHTML = '';
      [['body', '바디'], ['frame', '프레임'], ['string', '거트'], ['grip', '그립'], ['stencil', '스텐실'], ['charm', '참'], ['effect', '효과']].forEach(([k, label]) => {
        const s2 = cx.slots[k];
        const c = el('span', 'codex-chip', label + ' <b>' + s2.owned + '/' + s2.total + '</b>');
        cs.appendChild(c);
      });
    }
    this.renderRivals();
  }

  /* 강화 화면의 스킬 카드 (조각 게이지 + 코인 강화 + 장착) */
  renderUpSkills() {
    const box = $('#up-skills');
    if (!box) return;
    box.innerHTML = '';
    skillRows().forEach((s) => {
      const card = el('div', 'us-card' + (s.equipped ? ' eq' : '') + (s.locked ? ' locked' : '') + (s.max ? ' max' : ''));
      card.dataset.skill = s.id;
      card.style.setProperty('--sc', s.color);
      let pips = '<div class="us-pips">';
      for (let i = 0; i < SKILL_MAX; i++) pips += '<i class="' + (i < s.level ? 'on' : '') + '"></i>';
      pips += '</div>';
      const btnLabel = (s.locked && !s.learned) ? s.lockLabel
        : (s.max ? 'MAX' : (!s.tierOk ? s.lockLabel : (s.canUp || s.canUnlock ? (s.learned ? '+1 강화' : '해금') : (s.shardOk ? '코인 부족' : '조각 부족'))));
      const costTxt = (s.max || (s.locked && !s.learned)) ? '' : '<span>🧩' + s.shards + '/' + s.need + ' · 🪙' + s.coinCost + '</span>';
      card.innerHTML =
        '<div class="us-ico">' + (s.learned ? s.icon : (s.locked ? '🔒' : s.icon)) + '</div>' +
        '<div class="us-main">' +
          '<div class="us-top"><b class="us-name">' + s.name + '</b>' + (s.equipped ? '<span class="us-tag">장착</span>' : '') + '<span class="us-lv">Lv ' + s.level + '</span></div>' +
          pips +
          '<div class="us-eff">' + s.effect + '</div>' +
        '</div>' +
        '<div class="us-btns">' +
          '<button class="us-btn"' + (s.canUp || s.canUnlock ? '' : ' disabled') + '><b>' + btnLabel + '</b>' + costTxt + '</button>' +
          '<button class="us-eq"' + (!s.learned ? ' disabled' : '') + '>' + (s.equipped ? '장착중' : (s.learned ? '장착' : '잠김')) + '</button>' +
        '</div>';
      card.querySelector('.us-btn').addEventListener('click', () => {
        const r = upgradeSkill(s.id);
        if (r.ok) {
          this.game.sfx.buy();
          toast(s.name + (r.unlocked ? ' 해금!' : ' Lv.' + r.level + ' 강화!') + '  (-🪙' + (r.cost || 0) + ')');
          card.classList.add('pop');
          setTimeout(() => card.classList.remove('pop'), 320);
          this.refreshMenu();
        } else if (r.reason === 'level') toast(s.name + '은(는) 플레이어 Lv.' + r.level + '에 해금돼요');
        else if (r.reason === 'shard') toast(s.name + ' 조각이 부족해요 · ' + r.shards + '/' + r.needTotal + ' (상자에서 획득)');
        else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
      });
      card.querySelector('.us-eq').addEventListener('click', () => {
        if (!s.learned) return;
        const r = equipSkill(s.id);
        if (r.ok) { this.game.sfx.ui(); toast(s.name + ' 장착!'); this.refreshMenu(); }
      });
      box.appendChild(card);
    });
  }

  /* 강화 화면의 장착 라켓 스킨 6부위 — 등급 테두리 + 1줄 효과 배지 */
  renderUpSkins() {
    const box = $('#up-skins');
    const rb = racketBonus();
    const line = $('#up-skin-bonus');
    if (line) line.textContent = '보너스 · 이속 +' + Math.round(rb.speed * 100) + '% · 스매시 +' + Math.round(rb.smash * 100) + '% · 체력 +' + Math.round(rb.stamina * 100) + '%';
    if (!box) return;
    box.innerHTML = '';
    const rk = racket();
    SLOTS.forEach((slot) => {
      const row = partRow(slot, rk[slot]);
      if (!row) return;
      const [id, name, , , , rarity] = row;
      const item = el('div', 'uskin rar-' + rarity + (RARITY_PCT[rarity] ? '' : ' none'));
      item.style.setProperty('--rc', (RARITY[rarity] || {}).color || '#9aa6b0');
      item.innerHTML = '<span class="uskin-slot">' + SLOT_LABEL[slot] + '</span>' +
        '<b class="uskin-name">' + name + '</b>' +
        '<span class="uskin-rar">' + ((RARITY[rarity] || {}).name || '') + '</span>' +
        '<span class="uskin-eff">' + (RARITY_PCT[rarity] ? partBonusText(slot, rarity) : '보너스 없음') + '</span>';
      box.appendChild(item);
    });
  }

  /* 스탯 — 한 줄에 이름 · 레벨 · 효과 · 원탭 강화 버튼 */
  _statEffect(k, lv) {
    const f = statFx(Object.assign({}, save.stats, { [k]: lv }));
    if (k === 'speed') return '이동 ' + f.moveSpeed.toFixed(2) + ' m/s';
    if (k === 'power') return '스매시 ' + Math.round(f.smashSpeed * 3.6) + ' km/h';
    return '체력 ' + Math.round(f.staminaMax);
  }

  _statValue(k, lv) {
    const f = statFx(Object.assign({}, save.stats, { [k]: lv }));
    if (k === 'speed') return f.moveSpeed.toFixed(2);
    if (k === 'power') return String(Math.round(f.smashSpeed * 3.6));
    return String(Math.round(f.staminaMax));
  }

  _statUnit(k) {
    if (k === 'speed') return 'm/s 이동';
    if (k === 'power') return 'km/h 스매시';
    return '';
  }

  _segBar(cur, max, segs, cls) {
    let out = '<div class="uc-seg' + (cls ? ' ' + cls : '') + '">';
    for (let i = 0; i < segs; i++) {
      const on = cur * segs >= (i + 1) * max * 0.999;
      const next = !on && (cur + 1) * segs >= (i + 1) * max * 0.999;
      out += '<i class="' + (on ? 'on' : (next ? 'next' : '')) + '"></i>';
    }
    return out + '</div>';
  }

  /* v1.15 — 스탯 업그레이드가 실제 코트에서 무엇을 바꾸는지 한 줄로 */
  _statLive(k, lv) {
    const pct = Math.round(((lv - STAT.BASE) / (STAT.MAX - STAT.BASE)) * 100);
    if (k === 'speed') {
      const f = statFx(Object.assign({}, save.stats, { speed: lv }));
      return '코트 · 대시 잔상 ' + Math.round(pct * 0.9) + '% · 풋워크 ' + f.moveSpeed.toFixed(2) + ' m/s';
    }
    if (k === 'power') {
      const f = statFx(Object.assign({}, save.stats, { power: lv }));
      return '코트 · 임팩트 충격파 +' + Math.round(pct * 0.42) + '% · 스매시 ' + Math.round(f.smashSpeed * 3.6) + ' km/h';
    }
    const f = statFx(Object.assign({}, save.stats, { stamina: lv }));
    return '코트 · 체력 게이지 ' + Math.round(f.staminaMax) + ' · 회복 ↑';
  }

  /* v1.28.36 — 기술(플레이어 레벨) 1줄 표시: '그은 곳 정확도 XX%' (스탯 3칸 바깥, 강화 화면 상단) */
  _renderAimAcc() {
    const host = $('#up-stats');
    if (!host || !host.parentNode) return;
    let acc = $('#up-aim-acc');
    if (!acc) {
      acc = el('div', 'uc-card uc-acc');
      acc.id = 'up-aim-acc';
      host.parentNode.insertBefore(acc, host.nextSibling);
    }
    const plv = save.profile.level || 1;
    const val = Math.round(aimAccuracy(plv) * 100);
    acc.innerHTML =
      '<div class="uc-ico">🎯</div>' +
      '<div class="uc-body"><div class="uc-top"><b>샷 정확도</b><span class="uc-lv">Lv ' + plv + '<i>/50</i></span></div>' +
      '<div class="uc-live">그은 곳 정확도 <b>' + val + '%</b> · 스와이프한 코스에 그대로 꽂힐 확률 (플레이어 레벨이 오를수록 ↑)</div></div>';
  }

  /* v1.9 — 모바일 스포츠 게임식 업그레이드 카드 */
  _renderStatPanel(root) {
    if (!root) return;
    const s = save;
    root.innerHTML = '';
    const ICON = { speed: '⚡️', power: '🔥', stamina: '🫀' };  // v1.28.2 — VS16를 붙여 이모지 폭으로(5px로 찌그러져 잘리던 문제)
    ['speed', 'power', 'stamina'].forEach((k) => {
      const info = STAT_INFO[k];
      const lv = s.stats[k] || STAT.BASE;
      const cost = statCost(lv);
      const tokens = s.profile.tokens || 0;
      const max = lv >= STAT.MAX;
      const free = !max && tokens > 0;
      const cur = this._statValue(k, lv);
      const nxt = max ? cur : this._statValue(k, lv + 1);
      const card = el('div', 'uc-card');
      card.dataset.stat = k;
      card.innerHTML =
        '<div class="uc-ico">' + (ICON[k] || '•') + '</div>' +
        '<div class="uc-body">' +
          '<div class="uc-top"><b>' + info.name + '</b>' +
            '<span class="uc-lv">Lv ' + lv + '<i>/' + STAT.MAX + '</i></span></div>' +
          this._segBar(lv, STAT.MAX, 10, 'st-' + k) +
          '<div class="uc-cmp"><b>' + cur + '</b><s>→</s><em>' + (max ? 'MAX' : nxt) + '</em>' +
            '<span class="uc-unit">' + this._statUnit(k) + '</span></div>' +
          '<div class="uc-live">' + this._statLive(k, max ? lv : lv + 1) + '</div>' +
        '</div>' +
        '<button class="uc-btn"' + (max || (!free && s.coins < cost) ? ' disabled' : '') + '>' +
          (max ? '<b>MAX</b>' : '<b>+1</b><span>' + (free ? '무료' : '🪙' + cost) + '</span>') +
        '</button>';
      const btn = card.querySelector('.uc-btn');
      btn.addEventListener('click', () => {
        const r = upgradeStat(k);
        if (r.ok) {
          this.game.sfx.buy();
          toast(info.name + ' +1 → Lv ' + r.level + (r.token ? '  (무료 강화)' : '  (-' + r.cost + ' 코인)'));
          card.classList.add('pop');
          setTimeout(() => card.classList.remove('pop'), 320);
        } else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
        this._renderStatPanel(root);
        this._syncCoins();
        this.renderGrowth();
        if (this.game.onStatsChanged) this.game.onStatsChanged();
      });
      root.appendChild(card);
    });
    const foot = el('div', 'sp-foot');
    const rs = el('button', 'sp-reset', '스탯 초기화');
    rs.addEventListener('click', () => {
      const back = refundStats();
      toast(back ? '스탯을 되돌렸어요 (+' + back + ' 코인)' : '되돌릴 스탯이 없어요');
      this._renderStatPanel(root);
      this._syncCoins();
      this.renderGrowth();
      this.game.onStatsChanged();
    });
    foot.appendChild(rs);
    root.appendChild(foot);
  }

  /* v1.15 — 라켓 진화 미리보기: 지금 단계 vs 다음 단계 + 코트에서 달라지는 것 */
  _renderEvoPanel(root) {
    if (!root) return;
    const info = evoInfo();
    const cfg = racket();
    const stage = info.stage, nxt = info.next;
    const rings = stage.rings || 1;
    const nextRings = nxt ? (nxt.rings || rings) : rings;
    const tier = (save.promo && save.promo.tier) || 0;
    const swing = Math.round(info.level * 22 + tier * 5);
    const swingN = nxt ? Math.round((info.level + 1) * 22 + tier * 5) : swing;
    const imp = info.level * 6, impN = nxt ? (info.level + 1) * 6 : imp;
    const spd = Math.round(((stage.speed || 1) - 1) * 100);
    const spdN = nxt ? Math.round(((nxt.speed || 1) - 1) * 100) : spd;
    const halos = (n) => {
      let h = '';
      for (let i = 0; i < n; i++) h += '<b style="--i:' + i + '"></b>';
      return h;
    };
    root.innerHTML = '';
    const card = el('div', 'evo-prev');
    card.innerHTML =
      '<div class="ep-row">' +
        '<div class="ep-side cur" style="--c:' + stage.color + '">' +
          '<div class="ep-halo" style="--c:' + stage.color + '">' + halos(rings) + '</div>' +
          '<canvas class="ep-canvas" width="86" height="118"></canvas>' +
          '<b style="color:' + stage.color + '">' + stage.name + '</b><span>지금 내 라켓</span>' +
        '</div>' +
        '<div class="ep-mid"><i>→</i><small>' + (nxt ? '진화 후' : '최고') + '</small></div>' +
        '<div class="ep-side next' + (nxt ? '' : ' empty') + '" style="--c:' + (nxt ? nxt.color : stage.color) + '">' +
          (nxt
            ? '<div class="ep-halo" style="--c:' + nxt.color + '">' + halos(nextRings) + '</div>' +
              '<canvas class="ep-canvas" width="86" height="118"></canvas>' +
              '<b style="color:' + nxt.color + '">' + nxt.name + '</b><span>코트에서 더 화려하게</span>'
            : '<b class="ep-max">MAX</b><span>마스터 단계</span>') +
        '</div>' +
      '</div>' +
      '<div class="ep-steps">' + info.frames.map((f, i) =>
        '<span class="' + (f.reached ? 'on' : '') + (f.current ? ' cur' : '') + '" style="--c:' + f.color + '"><i></i>' + f.name + '</span>').join('') + '</div>' +
      '<div class="ep-cmp">' +
        '<div><span>오라</span><b>' + rings + '겹</b><s>→</s><em style="color:' + (nxt ? nxt.color : stage.color) + '">' + nextRings + '겹</em></div>' +
        '<div><span>스윙 잔상</span><b>+' + swing + '%</b><s>→</s><em>+' + swingN + '%</em></div>' +
        '<div><span>임팩트</span><b>+' + imp + '%</b><s>→</s><em>+' + impN + '%</em></div>' +
        '<div><span>구속·각</span><b>+' + spd + '%</b><s>→</s><em>+' + spdN + '%</em></div>' +
      '</div>' +
      '<button class="ep-btn"' + (info.max || !info.afford ? ' disabled' : '') + '>' +
        (info.max ? '마스터 · 최고 단계' : (nxt.name + '로 진화  🪙 ' + info.cost)) +
      '</button>' +
      '<div class="ep-note">지금 코트에서: 오라 ' + rings + '겹 · 스윙 잔상 +' + swing + '% · 임팩트 +' + imp + '% — 진화하면 바로 이어집니다.</div>';
    root.appendChild(card);
    const cvs = card.querySelectorAll('.ep-canvas');
    if (cvs[0]) drawRacket(cvs[0], cfg, { w: 86, h: 118, tilt: -0.14 });
    if (cvs[1] && nxt) drawRacket(cvs[1], Object.assign({}, cfg, { evo: info.level + 1 }), { w: 86, h: 118, tilt: -0.14 });
    const btn = card.querySelector('.ep-btn');
    if (btn) btn.addEventListener('click', () => {
      if (!info.afford) { toast('코인이 부족해요 (🪙' + info.cost + ' 필요)'); return; }
      const r = evolveRacket();
      if (!r.ok) return;
      if (this.game.applyRacket) this.game.applyRacket();
      this.game.sfx.buy();
      toast('라켓 진화! ' + r.stage.name + ' (-' + r.cost + ' 코인)');
      card.classList.add('pop');
      setTimeout(() => card.classList.remove('pop'), 340);
      this._syncCoins();
      this._renderStatPanel($('[data-stat-panel]'));
      this.renderGrowth();
    });
  }

  _syncCoins() {
    const c = $('.g-coins b');
    if (c) c.textContent = save.coins.toLocaleString();
    const sc = $('.shop-coins');
    if (sc) sc.textContent = '🪙 ' + save.coins.toLocaleString();
    this._updateTopBar();
  }

  toggleMute() {
    save.settings.muted = !save.settings.muted;
    persist();
    this.game.sfx.setMuted(save.settings.muted);
    $('#btn-mute').textContent = save.settings.muted ? '🔇' : '🔊';
  }

  syncMute() { $('#btn-mute').textContent = save.settings.muted ? '🔇' : '🔊'; }

  /* ---------------- HUD ---------------- */
  updateHud(m) {
    /* v1.28.52 — 득점 숫자 팝: 점수가 바뀐 쪽에 .pop 클래스를 다시 붙입니다 */
    const pop = (el, val) => {
      if (!el) return;
      const t = String(val);
      if (el.textContent !== t) {
        el.textContent = t;
        el.classList.remove('pop'); void el.offsetWidth; el.classList.add('pop');
      }
    };
    pop($('#me-score'), m.points.me);
    pop($('#ai-score'), m.points.ai);
    $('#set-label').textContent = '1세트';   // v1.28.33 — 11점 단 1세트
    /* v1.28.50 — 11점제 듀스·게임포인트 안내
     *  규칙(rules.js): 10:10 부터 2점 차 · 14:14 면 다음 1점(15점) 선취로 끝납니다.
     *  그런데 HUD 가 늘 '1세트' 만 보여 줘, 11:10·12:11 에 왜 안 끝나는지 알 수 없었습니다. */
    const lab = $('#set-label');
    if (lab) {
      const sit = (typeof m.situation === 'function') ? m.situation() : null;
      let txt = '1세트', mode = '';
      if (sit && !m.ended) {
        if (sit.deuce) { txt = (sit.hi >= sit.capAt - 1) ? (sit.capAt + '점 선취') : '듀스'; mode = 'deuce'; }
        else if (sit.atPoint) { txt = '게임 포인트'; mode = 'gpoint'; }
      }
      lab.textContent = txt;
      lab.classList.toggle('deuce', mode === 'deuce');
      lab.classList.toggle('gpoint', mode === 'gpoint');
    }
    const total = 1;
    const dots = (n) => {
      let s = '';
      for (let i = 0; i < total; i++) s += '<i class="' + (i < n ? 'on' : '') + '"></i>';
      return s;
    };
    $('#me-sets').innerHTML = dots(m.sets.me);
    $('#ai-sets').innerHTML = dots(m.sets.ai);
    $('#serve-me').classList.toggle('on', m.server === 'me');
    $('#serve-ai').classList.toggle('on', m.server === 'ai');
    const nameEl = $('#ai-name');
    if (nameEl && this.game.opponentName) {
      const nm = this.game.opponentName();
      if (nameEl.textContent !== nm) { nameEl.textContent = nm; nameEl.title = nm; }
    }
    /* v1.28.67 — VS 점수판: 내 이름·트로피(🏆) + 상대 트로피(🏆) */
    const myNameEl = $('#vs-my-name');
    if (myNameEl) {
      const my = (this.game.nick && this.game.nick()) || '나';
      if (myNameEl.textContent !== my) { myNameEl.textContent = my; myNameEl.title = my; }
    }
    /* v1.28.78 — VS 점수판 양옆 실제 시우/하린 얼굴 원형 아바타 (파랑=내 쪽 · 빨강=상대 쪽) */
    const meAvId = (save.avatar === 'harin' || save.avatar === 'f' || (save.playerGender === 'female' && save.avatar !== 'siwoo')) ? 'harin' : 'siwoo';
    const oppAvId = meAvId === 'harin' ? 'siwoo' : 'harin';
    const myAvEl = document.getElementById('vs-my-ava');
    if (myAvEl) {
      const want = './assets/vrm/' + meAvId + '-thumb.jpg?v=1.29.28';
      if (myAvEl.getAttribute('src') !== want) myAvEl.setAttribute('src', want);
      myAvEl.alt = meAvId === 'harin' ? '하린' : '시우';
    }
    const oppAvEl = document.getElementById('vs-ai-ava');
    const bossPhoto = (this.game.bossPhoto ? this.game.bossPhoto() : null);
    const bossWrap = document.getElementById('vs-ai-ava-wrap');
    if (bossWrap) bossWrap.classList.toggle('boss', !!bossPhoto);
    if (oppAvEl) {
      /* v1.29.27 — 보스전이면 상대 얼굴을 보스 고유 초상화(assets/boss_*.webp)로 */
      const want = bossPhoto || ('./assets/vrm/' + oppAvId + '-thumb.jpg?v=1.29.28');
      if (oppAvEl.getAttribute('src') !== want) oppAvEl.setAttribute('src', want);
      oppAvEl.alt = bossPhoto ? (this.game.bossWho ? (this.game.bossWho() || 'BOSS') : 'BOSS') : (oppAvId === 'harin' ? '하린' : '시우');
    }
    const myTroEl = $('#vs-my-trophy');
    if (myTroEl) {
      const ti2 = arenaInfo(save.trophy || 0);
      const tv = String(Math.round(ti2.trophy != null ? ti2.trophy : (save.trophy || 0)));
      if (myTroEl.textContent !== tv) myTroEl.textContent = tv;
    }
    const oppTroEl = $('#vs-ai-trophy');
    if (oppTroEl) {
      const ot = this.game.opponentTrophy ? this.game.opponentTrophy() : null;
      const tv = (ot == null) ? '–' : String(Math.round(ot));
      if (oppTroEl.textContent !== tv) oppTroEl.textContent = tv;
    }
    const dk = this.game.diffKey ? this.game.diffKey() : save.settings.diff;
    const onl = !!(this.game.isOnlineMatch && this.game.isOnlineMatch());
    const btag = this.game.bossTag ? this.game.bossTag() : null;   /* v1.28.91 — 🔥 보스 매치 태그 */
    const dlEl = $('#diff-label');
    if (dlEl) {
      dlEl.textContent = onl
        ? '1:1 온라인'
        : (btag ? btag : ((DIFF[dk] || DIFF.mid).short + ' · ' + (AI_STYLES[(this.game.styleKey && this.game.styleKey()) || save.settings.style || 'attacker'] || AI_STYLES.attacker).tag));
      dlEl.classList.toggle('boss', !onl && !!btag);
    }
    this.fitVsNick();
  }

  /* v1.28.83 — VS 점수판 닉네임이 이름 줄 폭을 넘으면 폰트를 줄여 최대 10자까지 온전히 보이게 합니다.
   *  (v1.28.83 은 이름 칸이 13px 로 눌려 "승우짱" → "승." 으로 잘렸습니다.)
   *  · 이름·이름 줄 폭(점수 두자리·중앙 라벨 변화 포함)·뷰포트가 그대로면 다시 계산하지 않습니다. */
  fitVsNick(force) {
    if (typeof document === 'undefined') return;
    const els = [document.getElementById('vs-my-name'), document.getElementById('ai-name')];
    const vw = (typeof window !== 'undefined' && window.innerWidth) || 0;
    for (let i = 0; i < els.length; i++) {
      const el = els[i];
      if (!el) continue;
      const row = el.parentElement;
      const avail = row && row.getBoundingClientRect ? row.getBoundingClientRect().width : 0;
      if (!(avail > 0)) continue;
      const key = (el.textContent || '') + '|' + Math.round(avail * 10) + '|' + vw;
      if (!force && el.dataset.fitKey === key) continue;
      el.dataset.fitKey = key;
      el.style.fontSize = '';
      /* 브라우저는 소수 폰트 크기를 정수 px 로 반올림해 그립니다(8.6→9 · 9.5→10) — 실제 그려지는 정수 크기로 계산 */
      const baseFs = parseFloat(getComputedStyle(el).fontSize) || 10;
      const effBase = Math.max(1, Math.round(baseFs));
      let need = el.scrollWidth;
      try { const rg = document.createRange(); rg.selectNodeContents(el); const rw = rg.getBoundingClientRect().width; if (rw > 0) need = rw; } catch (e) { /* 무시 */ }
      if (need > avail - 0.25) {   /* 0.25px 여유 — 소수점 반올림으로 말줄임(…)이 뜨지 않게 */
        const per = need / effBase;                    /* 글자 크기 1px 당 실제 폭 */
        const fit = Math.max(6, Math.floor((avail - 0.75) / per));
        if (fit < effBase) el.style.fontSize = fit + 'px';
      }
    }
  }
  setRally(n) {
    const e = $('#rally-count');
    if (!e) return;
    if (this._rally === n) return;
    this._rally = n;
    e.textContent = n;
  }

  /* v1.28.67 — 체력 게이지를 상단 VS 점수판(양 팀)으로 이동
   *  초록(>50%) / 노랑(25~50%) / 빨강(<25%) — 해변·네온 코트에서도 항상 읽히는 바 안 팀 컬러 패널 */
  setStamina(frac, val, oppFrac) {
    const setBar = (fillId, wrapId, f) => {
      const fEl = document.getElementById(fillId);
      const wEl = document.getElementById(wrapId);
      if (!fEl) return;
      const k = Math.max(0, Math.min(1, isFinite(f) ? f : 1));
      const pct = Math.round(k * 100);
      if (fEl.dataset.pct !== String(pct)) { fEl.dataset.pct = String(pct); fEl.style.width = pct + '%'; }
      const lv = k > 0.5 ? 'hi' : (k > 0.25 ? 'mid' : 'low');
      if (wEl && wEl.dataset.lv !== lv) {
        wEl.dataset.lv = lv;
        wEl.classList.toggle('mid', lv === 'mid');
        wEl.classList.toggle('low', lv === 'low');
      }
    };
    setBar('vs-my-sta-fill', 'vs-my-sta', frac);
    setBar('vs-ai-sta-fill', 'vs-ai-sta', oppFrac == null ? 1 : oppFrac);
    this._stNum = Math.round(val);
  }

  setChips(f) {
    $('#chip-sta').textContent = save.stats.stamina;
    $('#chip-spd').textContent = save.stats.speed;
    $('#chip-pow').textContent = save.stats.power;
  }

  /* ---------------- 피버 · 콤보 · 기술 ---------------- */
  setFever(frac, ready, armed) {
    const b = $('#fever-btn');
    if (!b) return;
    const pct = Math.round(Math.max(0, Math.min(1, frac)) * 100);
    if (this._fvPct !== pct) {
      this._fvPct = pct;
      const f = $('#fever-fill');
      if (f) f.style.height = pct + '%';
      const t = $('#fever-txt');
      if (t) t.textContent = armed ? 'ON' : (ready ? 'GO!' : (pct >= 100 ? 'GO!' : pct + '%'));
    }
    if (this._fvReady !== !!ready || this._fvArmed !== !!armed) {
      this._fvReady = !!ready; this._fvArmed = !!armed;
      b.classList.toggle('ready', !!ready && !armed);
      b.classList.toggle('armed', !!armed);
      const t = $('#fever-txt');
      if (t) t.textContent = armed ? 'ON' : (ready ? 'GO!' : (pct >= 100 ? 'GO!' : pct + '%'));
    }
  }

  /* 점프 버튼 — 체공 중이면 밝게, 쿨다운이면 흐리게 */
  setJump(air, cd, show) {
    const b = $('#jump-btn');
    if (!b) return;
    const key = (air ? 'a' : '') + '|' + (cd > 0 ? Math.ceil(cd * 10) : 0) + '|' + (show ? 1 : 0);
    if (this._jumpKey === key) return;
    this._jumpKey = key;
    b.classList.toggle('air', !!air);
    b.classList.toggle('cool', !air && cd > 0.05);
    b.classList.toggle('hidden', !show);
    const c = $('#jump-cd');
    if (c) c.textContent = !air && cd > 0.1 ? String(Math.ceil(cd * 10) / 10) : '';
  }

  setCombo(n) {
    const p = $('#combo-pill');
    if (!p) return;
    if (!n) { p.classList.remove('show', 'hot'); this._combo = 0; return; }
    if (this._combo === n) return;
    this._combo = n;
    $('#combo-num').textContent = n;
    p.classList.add('show');
    p.classList.toggle('hot', n >= 10);
  }

  setTech(t, unlocked, armed, cd) {
    const b = $('#tech-btn');
    if (!b || !t) return;
    const has = (unlocked || []).indexOf(t.id) >= 0;
    const cool = cd > 0 && !armed;
    const tv = this._techV || (this._techV = {});
    const cdN = cool ? Math.ceil(cd) : 0;
    if (tv.id === t.id && tv.armed === !!armed && tv.cd === cdN && tv.has === has) return;
    tv.id = t.id; tv.armed = !!armed; tv.cd = cdN; tv.has = has;
    $('#tech-icon').textContent = has ? t.icon : '🔒';
    b.classList.toggle('armed', !!armed);
    b.classList.toggle('cool', !!cool || !has);
    const c = $('#tech-cd');
    if (c) c.textContent = cool ? Math.ceil(cd) : '';
    b.setAttribute('aria-label', t.name + (armed ? ' 장전됨' : ''));
  }

  callout(text, cls, dur) {
    const c = $('#callout');
    c.className = 'callout ' + (cls || '');
    c.textContent = text;
    c.classList.add('show');
    /* v1.29.24 — callout 타이머는 this._coT: 상자 개봉 상태(this._co)와 이름 충돌해 closeChestReward 가
     *  "Cannot create property 'timers' on number" 로 죽던 버그 수정(콜아웃 뒤 상자 모달 닫기 안전) */
    clearTimeout(this._coT);
    this._coT = setTimeout(() => { c.classList.remove('show'); }, dur || 900);
  }
  hitTag(text, family) {
    /* v1.28.91 — 구질 라벨: 구질 계열 색(스매시 레드/골드 · 드롭/헤어핀 민트/시안 · 클리어/언더 스카이 · 드라이브 퍼플) + 팝 인 */
    const t = $('#hit-tag');
    if (!t) return;
    const fam = ['smash', 'clear', 'drop', 'drive', 'push'].indexOf(family) >= 0 ? family : '';
    const txt = text || '';
    const nextCls = 'hit-tag' + (fam ? ' fam-' + fam : '') + (txt ? ' show pop' : '');
    if (t.textContent !== txt) t.textContent = txt;
    if (t.className !== nextCls) {
      t.className = 'hit-tag' + (fam ? ' fam-' + fam : '');
      if (txt) { void t.offsetWidth; t.classList.add('show', 'pop'); }
    }
    clearTimeout(this._ht);
    if (txt) this._ht = setTimeout(() => t.classList.remove('show', 'pop'), 1150);
  }
  setOpenSpace(x, on) {
    const o = $('#open-space');
    o.classList.toggle('show', !!on);
    const label = o.querySelector('span');
    if (label) {
      // 열린 코트 방향으로 라벨을 옮깁니다 (월드 +x = 화면 왼쪽)
      const pct = x > 0 ? 30 : (x < 0 ? 70 : 50);
      label.style.left = pct + '%';
    }
  }

  /* ---------------- v1.28.19 — 시속 전광판 · 실전 전술 챌린지 HUD ---------------- */
  speedBadge(kmh, label, isRecord) {
    const b = $('#speed-badge');
    if (!b) return;
    const v = $('#speed-val'); if (v) v.textContent = String(kmh);
    const s = $('#speed-shot'); if (s) s.textContent = label || '스매시';
    b.classList.toggle('record', !!isRecord);
    b.classList.remove('show');
    void b.offsetWidth;
    b.classList.add('show');
  }
  hideSpeedBadge() {
    const b = $('#speed-badge');
    if (b) b.classList.remove('show');
  }
  showTacticHud(on) {
    const h = $('#tactic-hud');
    if (h) h.classList.toggle('hidden', !on);
    if (!on) this.hideTacticClear();
  }
  setTacticHud(st) {
    const h = $('#tactic-hud');
    if (!h || !st) return;
    const ico = $('#tactic-hud-ico'), name = $('#tactic-hud-name'), prog = $('#tactic-hud-prog');
    h.classList.remove('cleared');
    if (st.keyReady) {
      h.classList.add('all-done');
      if (ico) ico.textContent = '🔑';
      if (name) name.textContent = '오늘의 도전 3/3 완료!';
      if (prog) prog.textContent = '열쇠 받기!';
    } else if (st.allDone) {
      h.classList.add('all-done');
      if (ico) ico.textContent = '🏅';
      if (name) name.textContent = '오늘의 전술 미션 완료!';
      if (prog) prog.textContent = '✓';
    } else if (st.active) {
      h.classList.remove('all-done');
      if (ico) ico.textContent = st.active.icon;
      if (name) name.textContent = st.active.name;
      if (prog) prog.textContent = (st.active.progress || 0) + '/' + st.active.goal;
    }
  }
  /* v1.28.57 — 개별 항목 완료: 코인 대신 3/3 완료 후 🔑 열쇠 1개로 통합 */
  tacticClear(def, st) {
    if (!def) return;
    const c = $('#tactic-clear');
    if (c) {
      const tail = (st && st.allDone) ? ' <b>3/3 완료! 🔑 열쇠 1개 준비!</b>' : (st ? (' <b>' + st.doneCount + '/' + st.total + '</b>') : '');
      c.innerHTML = '✓ ' + (def.icon || '🎯') + ' ' + def.name + ' 완료!' + tail;
      c.classList.remove('show');
      void c.offsetWidth;
      c.classList.add('show');
    }
    const h = $('#tactic-hud');
    if (h) {
      h.classList.remove('all-done');
      h.classList.add('cleared');
      const ico = $('#tactic-hud-ico'), name = $('#tactic-hud-name'), prog = $('#tactic-hud-prog');
      if (ico) ico.textContent = '✅';
      if (name) name.textContent = def.name;
      if (prog) prog.textContent = '✓';
    }
  }
  hideTacticClear() {
    const c = $('#tactic-clear');
    if (c) c.classList.remove('show');
  }
  /* v1.28.76 — 로비 좌측 컴팩트 칩(전술 도전): 오늘 진행 n/3 · 3/3 완료(🔑 받기 가능)면 빨간 배지 '!' · 탭 → 전술 도전 시트 */
  /* v1.28.91 — 참조 사진 복구: 혜택 모달 안(#tactic-strip) + 로비 좌측 상시 칩(#lc-tactic) 둘 다 갱신 */
  renderTacticStrip(st) {
    if (!st) return;
    const pct = Math.round((st.doneCount / Math.max(1, st.total)) * 100);
    const box = $('#tactic-strip');
    if (box) {
      box.classList.toggle('all-done', !!st.allDone);
      box.classList.toggle('key-ready', !!st.keyReady);
      box.classList.toggle('done-today', !!st.keyClaimed);
      box.setAttribute('role', 'button');
      box.setAttribute('tabindex', '0');
      box.setAttribute('aria-label', '오늘의 전술 도전 ' + st.doneCount + '/' + st.total + ' · 눌러서 도전 보기' + (st.keyReady ? ' · 🔑 열쇠 받을 수 있어요' : ''));
      box.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.tactic + '</i>' +
        '<b class="lc-lbl">전술 <em>' + st.doneCount + '/' + st.total + '</em></b>' +
        '<span class="lc-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
        (st.keyReady ? '<i class="lc-badge" aria-hidden="true">!</i>' : (st.keyClaimed ? '' : '<i class="lc-dot" aria-hidden="true"></i>'));
      box.onclick = () => { if (this.game && this.game.sfx) this.game.sfx.ui(); this.openTacticSheet(); };
      box.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); box.onclick(); } };
    }
    const lc = $('#lc-tactic');
    if (lc) {
      lc.classList.toggle('all-done', !!st.allDone);
      lc.classList.toggle('key-ready', !!st.keyReady);
      lc.classList.toggle('done-today', !!st.keyClaimed);
      lc.setAttribute('aria-label', '오늘의 전술 도전 ' + st.doneCount + '/' + st.total + ' · 눌러서 전술 미션 보기' + (st.keyReady ? ' · 🔑 열쇠 받을 수 있어요' : ''));
      lc.innerHTML = '<i class="lc-ico" aria-hidden="true">' + LC_SVG.tactic + '</i>' +
        '<b class="lc-lbl">전술 <em>' + st.doneCount + '/' + st.total + '</em></b>' +
        '<span class="lc-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
        (st.keyReady ? '<i class="lc-badge" aria-hidden="true">!</i>' : (st.keyClaimed ? '' : '<i class="lc-dot" aria-hidden="true"></i>'));
    }
  }
  _claimTacticKey() {
    /* v1.29.24 — 연타로 수령 토스트가 '이미 받았어요'로 덮이지 않게 350ms 쿨다운 */
    const nowT = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    if (this._tacticClaimAt && nowT - this._tacticClaimAt < 350) return null;
    this._tacticClaimAt = nowT;
    const r = this.game && this.game.claimTacticKey ? this.game.claimTacticKey() : null;
    if (!r) return null;
    if (r.ok) {
      /* v1.28.91 — 전술 미션 수령: 획득 열쇠가 위쪽 열쇠 알약까지 날아가며 카운트업 */
      try { const btn = document.getElementById('bn-tactic-claim') || document.getElementById('ts-claim'); this.fxCoinFly(btn, (r.keysAdded || 0), { kind: 'key', from: (r.keys || 0) - (r.keysAdded || 0), to: r.keys }); } catch (e) { /* 무시 */ }
      toast('🔑 열쇠 ' + r.keysAdded + '개 획득! (보유 ' + r.keys + ')'); this._updateTopBar(); this._updateBenefitBadge();
    }
    else if (r.reason === 'claimed') toast('오늘의 열쇠 보상은 이미 받았어요');
    else toast('도전 ' + (r.done || 0) + '/' + (r.total || 3) + ' — 3개 모두 완료하면 열쇠를 받아요');
    this.refreshTacticSheet();
    return r;
  }

  /** v1.28.57 — 오늘의 전술 도전 3개 시트(진행률 바 · 3/3 완료 시 🔑 열쇠 1개 받기) */
  openTacticSheet() {
    const st = this.game && this.game.challengeState ? this.game.challengeState() : null;
    if (!st) return false;
    let ov = $('#tactic-sheet');
    if (!ov) {
      ov = el('div', 'overlay hidden');
      ov.id = 'tactic-sheet';
      ov.innerHTML = '<div class="overlay-card wide ts-card">' +
        '<div class="ts-head"><div><div class="ts-kicker">오늘의 실전 전술 도전</div><h2 id="ts-title">오늘의 도전 3</h2></div><b id="ts-count" class="ts-count">0/3</b></div>' +
        '<p class="ts-desc" id="ts-desc">오늘의 랠리 미션 3개 — 싱글 경기에서 누적 달성하면 자동 완료! 3개를 모두 깨면 <b>🔑 열쇠 1개</b>를 받아요 (하루 1한도 · 자정 리셋).</p>' +
        '<div class="ts-prog" id="ts-prog"><span class="tsp-lbl"><b id="ts-prog-txt">진행 0/3</b><small id="ts-prog-sub">3/3 완료 시 🔑 열쇠 1개 받기</small></span><span class="tsi-bar"><i id="ts-prog-bar" style="width:0%"></i></span></div>' +
        '<div class="ts-list" id="ts-list"></div>' +
        '<div class="ts-reward" id="ts-reward"><span class="tsr-ico">🔑</span><span class="tsr-txt"><b>오늘의 보상 · 열쇠 1개</b><small id="ts-reward-sub">3개 모두 완료하면 받을 수 있어요</small></span></div>' +
        '<div class="ov-btns"><button id="ts-claim" class="primary-btn small" type="button">🔑 열쇠 1개 받기!</button><button id="ts-start" class="primary-btn small" type="button">도전 시작 · 싱글</button><button id="ts-close" class="ghost-btn" type="button">닫기</button></div>' +
        '</div>';
      document.body.appendChild(ov);
      ov.querySelector('#ts-close').addEventListener('click', () => { this.game.sfx.ui(); this.closeTacticSheet(); });
      ov.addEventListener('click', (e) => { if (e.target === ov) this.closeTacticSheet(); });
      ov.querySelector('#ts-start').addEventListener('click', () => {
        if (this.game && this.game.startTacticChallenge) { this.game.sfx.unlock(); this.game.startTacticChallenge(); }
      });
      ov.querySelector('#ts-claim').addEventListener('click', () => this._claimTacticKey());
    }
    ov.classList.remove('hidden');
    this._tsOpen = true;
    this.refreshTacticSheet(st);
    return true;
  }
  refreshTacticSheet(st) {
    const ov = $('#tactic-sheet');
    if (!ov) return;
    st = st || (this.game && this.game.challengeState ? this.game.challengeState() : null);
    if (!st) return;
    ov.querySelector('#ts-title').textContent = '오늘의 도전 ' + st.total + '개';
    ov.querySelector('#ts-count').textContent = st.doneCount + '/' + st.total;
    const list = ov.querySelector('#ts-list');
    list.innerHTML = st.list.map((x) => {
      const prog = Math.min(x.goal, x.progress || 0);
      const pct = Math.round((prog / Math.max(1, x.goal)) * 100);
      return '<div class="ts-item' + (x.done ? ' done' : '') + '" data-tactic="' + x.id + '">' +
        '<span class="tsi-ico">' + (x.done ? '✓' : (x.icon || '🎯')) + '</span>' +
        '<div class="tsi-mid"><b>' + x.name + '</b><small>' + x.desc + '</small>' +
        '<span class="tsi-bar"><i style="width:' + pct + '%"></i></span></div>' +
        '<div class="tsi-side"><b class="tsi-prog">' + prog + '/' + x.goal + '</b><em class="tsi-state">' + (x.done ? '완료' : '진행 중') + '</em></div>' +
        '</div>';
    }).join('');
    const btn = ov.querySelector('#ts-claim');
    const sub = ov.querySelector('#ts-reward-sub');
    const rw = ov.querySelector('#ts-reward');
    const pg = ov.querySelector('#ts-prog');
    const pctAll = Math.round((st.doneCount / Math.max(1, st.total)) * 100);
    if (pg) {
      pg.classList.toggle('ready', !!st.keyReady);
      pg.classList.toggle('done', !!st.keyClaimed);
      const pt = ov.querySelector('#ts-prog-txt'), pb = ov.querySelector('#ts-prog-bar'), ps = ov.querySelector('#ts-prog-sub');
      if (pt) pt.textContent = '진행 ' + st.doneCount + '/' + st.total + ' (게이지 ' + pctAll + '%)';
      if (pb) pb.style.width = pctAll + '%';
      if (ps) ps.textContent = st.keyClaimed ? '오늘 🔑 열쇠 수령 완료' : (st.keyReady ? '3/3 완료! 🔑 열쇠 1개 받을 수 있어요!' : '3/3 완료 시 🔑 열쇠 1개 받기');
    }
    rw.classList.toggle('ready', !!st.keyReady);
    rw.classList.toggle('done', !!st.keyClaimed);
    if (st.keyClaimed) {
      btn.disabled = true; btn.textContent = '✓ 오늘 열쇠 수령 완료';
      sub.textContent = '내일 자정에 새 도전과 함께 다시 열려요';
    } else if (st.keyReady) {
      btn.disabled = false; btn.textContent = '🔑 열쇠 1개 받기!';
      sub.textContent = '3/3 완료! 지금 받을 수 있어요';
    } else {
      btn.disabled = true; btn.textContent = '🔒 열쇠 1개 (3/3 완료 시)';
      sub.textContent = '남은 도전 ' + (st.total - st.doneCount) + '개 — 3개 모두 완료하면 받을 수 있어요';
    }
  }
  closeTacticSheet() {
    const ov = $('#tactic-sheet');
    if (ov) ov.classList.add('hidden');
    this._tsOpen = false;
  }

  /* ---------------- v1.28.19 — 슬로모션 리플레이 UI · 9:16 공유 카드 ---------------- */
  showReplay(on, info) {
    const el2 = $('#replay-ui');
    if (!el2) return;
    el2.classList.toggle('hidden', !on);
    if (on) {
      const k = $('#rp-kmh'); if (k) k.textContent = String((info && info.kmh) || 0);
      const s = $('#rp-sub'); if (s) s.textContent = (info && info.sub) || '';
      const box = $('#rp-kmh-box'); if (box) { box.classList.remove('hit', 'show'); }
      const f = $('#rp-fill'); if (f) f.style.width = '0%';
    }
  }
  replayHit(info) {
    const box = $('#rp-kmh-box');
    if (box) { box.classList.remove('hit'); void box.offsetWidth; box.classList.add('hit', 'show'); }
    const k = $('#rp-kmh'); if (k && info) k.textContent = String(info.kmh);
  }
  setReplayProgress(frac) {
    const f = $('#rp-fill');
    if (f) f.style.width = Math.round(Math.max(0, Math.min(1, frac)) * 100) + '%';
  }
  reopenResult() {
    const ov = $('#result');
    if (!ov) return;
    ov.classList.remove('hidden');
    const sc = ov.querySelector('.overlay-card');
    if (sc) sc.scrollTop = 0;
  }
  openShareCard(canvas, data) {
    const box = $('#sharecard');
    const prev = $('#sharecard-preview');
    if (!box || !prev) return;
    this._shareCanvas = canvas;
    this._shareData = data || {};
    prev.innerHTML = '';
    prev.appendChild(canvas);
    box.classList.remove('hidden');
  }
  closeShareCard() {
    const box = $('#sharecard');
    if (box) box.classList.add('hidden');
  }
  _downloadShareCard() {
    const canvas = this._shareCanvas;
    if (!canvas) return;
    canvas.toBlob((blob) => {
      if (!blob) return;
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'court-smash-story-' + Date.now() + '.png';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1500);
      toast('9:16 공유 카드를 저장했어요');
    }, 'image/png');
  }
  async _shareShareCard() {
    const canvas = this._shareCanvas;
    if (!canvas) return;
    const d = this._shareData || {};
    try {
      const blob = await new Promise((res) => canvas.toBlob(res, 'image/png'));
      const file = new File([blob], 'court-smash-story.png', { type: 'image/png' });
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        await navigator.share({ files: [file], title: 'COURT SMASH', text: (d.kmh || 0) + ' km/h 인생 스매시 · 코트 스매시' });
      } else {
        this._downloadShareCard();
      }
    } catch (e) { toast('공유를 취소했어요'); }
  }
  hint(text, dur) {
    const h = $('#hint');
    if (!text) { h.classList.remove('show'); return; }
    /* v1.29.24 — 시합 중 힌트(150px)가 뜨면 같은 자리의 인게임 토스트(146px)를 즉시 내려 배지·힌트 겹침 0 */
    const t0 = $('#toast');
    const hud0 = $('#hud');
    if (t0 && t0.classList.contains('show') && t0.classList.contains('in-game') && hud0 && !hud0.classList.contains('hidden')) t0.classList.remove('show');
    h.textContent = text;
    h.classList.add('show');
    clearTimeout(this._hin);
    if (dur) this._hin = setTimeout(() => h.classList.remove('show'), dur);
  }
  showServe(on) { $('#serve-ui').classList.toggle('hidden', !on); }
  showHud(on) { $('#hud').classList.toggle('hidden', !on); }
  showMenu(on) {
    $('#menu').classList.toggle('hidden', !on);
    /* v1.28.57 — 로비(시작 화면)에서는 3D 캔버스를 숨겨 밝은 경기장 배경이 시원하게 살아나게 함 */
    const app = $('#app'); if (app) app.classList.toggle('menu-on', !!on);
  }
  showBoot(on) { $('#boot').classList.toggle('hidden', !on); }
  showPause(on) { $('#pause').classList.toggle('hidden', !on); }
  showSetBreak(on) { $('#setbreak').classList.toggle('hidden', !on); }

  setSetBreak(info) {
    $('#sb-kicker').textContent = info.matchEnded ? '시합 종료' : (info.interval ? '인터벌 · 숨 고르기' : '세트 종료');
    $('#sb-title').textContent = info.matchEnded ? '' : (info.interval ? '6점 인터벌' : info.title);
    $('#sb-scores').textContent = info.score;
    $('#sb-note').textContent = info.note;
    $('#sb-dots').innerHTML = info.dots;
  }

  /* ---------------- 결과 (v1.28.19 — 승패·점수·트로피·보상만 크게, 상세는 접힘) ---------------- */
  /* v1.28.91 — 결과 화면 한 줄 분석 팁 (실제 경기 스탯 기반) */
  _buildResultTip(data) {
    if (!data) return null;
    const dna = data.dna || {}; const r = dna.ratio || {};
    const smashR = r.smash || 0;
    const total = dna.total || 0;
    const perfect = data.perfect || 0, miss = data.miss || 0, winners = data.winners || 0, rally = data.bestRally || 0;
    const kmh = (data.smash && data.smash.kmh) || 0;
    if (data.win) {
      if (smashR >= 0.22 || kmh >= 220) return { kind: 'win-smash', main: '강력한 스매시가 승리를 이끌었어요!', sub: (kmh ? '인생 스매시 ' + kmh + ' km/h — ' : '') + '이 흐름 그대로 다음 판도!' };
      if (perfect >= 70) return { kind: 'win-perfect', main: '정확한 타구로 승리를 가져왔어요!', sub: '정타율 ' + perfect + '% — 빠른 드라이브로 상대를 흔들어 보세요' };
      if (winners >= 5) return { kind: 'win-winner', main: '위닝샷 ' + winners + '개! 결정력이 좋았어요', sub: '최장 랠리 ' + rally + '타 — 드롭으로 상대 체력을 빼는 것도 좋아요' };
      return { kind: 'win', main: '차분한 랠리 운영이 통했어요!', sub: '최장 랠리 ' + rally + '타 · 다음 판엔 스매시 한 방 더!' };
    }
    if (total >= 3) {
      if (smashR < 0.16 && kmh < 220) return { kind: 'lose-smash', main: '상대에 비해 스매시가 부족했어요!', sub: '더 강한 스매시 연습을 해보세요' };
      if (miss >= 3) return { kind: 'lose-miss', main: '헛스윙이 ' + miss + '번 — 타이밍이 아쉬웠어요!', sub: '공이 내려오는 순간에 강하게 스와이프해 보세요' };
      if (perfect < 55) return { kind: 'lose-perfect', main: '정타율 ' + perfect + '% — 정확도가 부족했어요!', sub: '스윙 방향을 3구간(앞·가운데·뒤)에 맞춰 보세요' };
    }
    if (miss >= 3) return { kind: 'lose-miss', main: '헛스윙이 ' + miss + '번 — 타이밍이 아쉬웠어요!', sub: '공이 내려오는 순간에 강하게 스와이프해 보세요' };
    return { kind: 'lose-short', main: '랠리가 짧게 끝났어요!', sub: '드롭·클리어로 랠리를 늘려 보세요' };
  }
  showResult(data) {
    const ov = $('#result');
    this._lastResultData = data;
    ov.classList.remove('hidden');
    ov.classList.remove('detail-on');
    ov.classList.toggle('win', !!data.win);
    ov.classList.toggle('lose', !data.win);
    const sc = ov.querySelector('.overlay-card');
    if (sc) sc.scrollTop = 0;
    const dt = $('#res-detail-toggle');
    if (dt) { dt.setAttribute('aria-expanded', 'false'); dt.textContent = '상세 보기 ▾'; }

    $('#res-kicker').textContent = data.online
      ? (data.win ? '1:1 대전 · 승리' : '1:1 대전 · 패배')
      : (data.win ? '시합 승리' : '시합 패배');
    const title = $('#res-title');
    if (title) title.textContent = data.win ? '승리!' : '패배';
    /* v1.28.91 — 🔥 보스전 결과: 문구 교체 */
    if (data.boss) {
      const bk = $('#res-kicker');
      if (bk) bk.textContent = data.boss.final ? (data.win ? '🏆 S조 최종 보스 격파!' : '🏆 S조 최종 보스 · 패배') : (data.win ? '🔥 승급 BOSS 격파!' : '🔥 승급 BOSS · 패배');
      if (title) title.textContent = data.win ? (data.boss.final ? '최종 보스 격파!' : 'BOSS 격파!') : '패배';
    }
    const sets = data.sets || [];
    const last = sets[sets.length - 1] || { me: 0, ai: 0 };
    const scoreEl = $('#res-score');
    if (scoreEl) scoreEl.textContent = last.me + ' : ' + last.ai;
    const oppEl = $('#res-opp');
    if (oppEl) oppEl.textContent = 'vs ' + data.opponent;
    /* v1.28.91 — 한 줄 분석 팁 (실제 경기 스탯 기반) */
    {
      const tip = this._buildResultTip(data);
      const tipBox = $('#res-tip');
      this._lastTip = tip;
      if (tipBox) {
        if (tip) {
          tipBox.classList.remove('hidden');
          const tm = $('#res-tip-main'), ts = $('#res-tip-sub');
          if (tm) tm.textContent = tip.main; if (ts) ts.textContent = tip.sub;
          tipBox.dataset.kind = tip.kind;
        } else tipBox.classList.add('hidden');
      }
    }
    const setsEl = $('#res-sets');
    if (setsEl) setsEl.textContent = '';   // v1.28.33 — 11점 단 1세트: 결과 점수는 위 #res-score 한 줄로 표시

    /* ---- 기본 화면: 트로피 · 상자 · 코인 ---- */
    const tr = data.trophy || null;
    const tDelta = $('#res-trophy-delta');
    const tTotal = $('#res-trophy-total');
    const tArena = $('#res-arena');
    const tBox = $('#res-trophy');
    const arAfter = data.arenaAfter || (data.arena && data.arena.arena) || null;
    if (tDelta) {
      const d = tr ? tr.delta : (data.ratingDelta || 0);
      tDelta.textContent = (d >= 0 ? '+' : '') + d;
      tDelta.className = d >= 0 ? 'up' : 'down';
    }
    if (tTotal) tTotal.textContent = String(tr ? tr.after : Math.round(save.trophy || 0));
    if (tArena) tArena.textContent = (arAfter ? arAfter.icon + ' ' + arAfter.name : '');
    if (tBox) tBox.classList.toggle('arena-up', !!data.arenaUp);
    const chestEl = $('#res-chest');
    if (chestEl) {
      if (data.chest && data.chest.ok) {
        const cd = data.chest.def || CHEST_TYPES[data.chest.type] || {};
        chestEl.className = 'res-chest res-tile t-chest got chest-' + data.chest.type;
        chestEl.style.setProperty('--cc', cd.color || '#c98a4b');
        chestEl.style.setProperty('--ce', cd.edge || '#8f5c2a');
        /* v1.28.91 — 결과 화면 상자 획득 카드에도 등급별 발광 후광·반짝이 별가루 (1~6등급 → 일반·고급·레어·에픽·전설·히든) */
        const rgKey = ['n', 'a', 'r', 'e', 'l', 'h'][Math.max(0, Math.min(5, ((cd.grade || 1) | 0) - 1))];
        chestEl.dataset.grade = rgKey;
        let rstars = '';
        const RP = [[10, 24], [80, 28], [24, 78], [66, 82], [46, 8], [90, 62]];
        for (let i = 0; i < RP.length; i++) rstars += '<i style="--x:' + RP[i][0] + '%;--y:' + RP[i][1] + '%;--d:' + (i * 0.42).toFixed(2) + 's"></i>';
        /* v1.28.66 — 결과 화면 상자 획득 카드: 상자 6종 디자인 #2 실사 이미지 */
        chestEl.innerHTML = '<span class="rc-glow" aria-hidden="true"></span><span class="rc-stars" aria-hidden="true">' + rstars + '</span><span class="rc-box"><img class="rc-img" src="' + (cd.img || '') + '" alt="' + (cd.name || '상자') + '" draggable="false"></span><div class="rc-txt"><b>' + (cd.name || '상자') + ' 획득!</b><small>' + (data.online ? '친선전' : '🔑 ' + (cd.keyCost || 1) + '개로 바로 열기 · ' + (cd.unlockSec >= 3600 ? ((cd.unlockSec / 3600) + '시간') : (cd.unlockSec / 60) + '분') + ' 기다리기') + '</small></div>';
      } else if (data.chest && data.chest.reason === 'full') {
        delete chestEl.dataset.grade;
        chestEl.className = 'res-chest res-tile t-chest full';
        chestEl.innerHTML = '<span class="rc-box full"></span><div class="rc-txt"><b>상자 슬롯 가득 참</b><small>상자를 먼저 열어 주세요 (4/4)</small></div>';
      } else if (data.win) {
        delete chestEl.dataset.grade;
        chestEl.className = 'res-chest res-tile t-chest none';
        chestEl.innerHTML = '<div class="rc-txt"><b>상자 없음</b><small>1:1 친선전은 보상이 없어요</small></div>';
      } else {
        delete chestEl.dataset.grade;
        chestEl.className = 'res-chest res-tile t-chest none';
        chestEl.innerHTML = '<div class="rc-txt"><b>상자 없음</b><small>승리하면 상자를 받아요</small></div>';
      }
    }
    $('#res-xp').textContent = '+' + (data.coins || 0);
    /* v1.28.91 — 🪙 시합 승리·보스 클리어 골드 비행/카운트업(결과 타일로 날아가 +0 → +N) */
    if ((data.coins || 0) > 0) {
      const fEl = document.getElementById('res-cup') || document.getElementById('res-chest');
      const tile = document.getElementById('res-xp');
      const dRef = data;
      setTimeout(() => {
        if (this._lastResultData !== dRef) return;
        const ov = document.getElementById('result');
        if (!ov || ov.classList.contains('hidden')) return;
        try { this.fxCoinFly(fEl, dRef.coins, { target: tile, fmt: 'plus', from: 0, to: dRef.coins }); } catch (e) { /* 무시 */ }
      }, 320);
    }
    const rexp = $('#res-exp'); if (rexp) rexp.textContent = '+' + (data.expGain || 0);
    const rkeys = $('#res-keys');
    if (rkeys) {
      const lvKeysR = (data.levelUps || []).reduce((a, x) => a + (x.keys || 0), 0);
      const stKeysR = Math.max(0, data.streakKey || 0);
      const totKeysR = lvKeysR + stKeysR;
      rkeys.textContent = '+' + totKeysR;
      const kt = rkeys.closest('.t-key'); if (kt) { kt.classList.toggle('zero', totKeysR <= 0); kt.classList.toggle('streak-hit', stKeysR > 0); }
    }
    /* v1.28.70 — 🔥 연승 배지 (15연승까지 M승 · 🔑+1) + 달성 시 🔑 보상 강조 */
    const rsEl = $('#res-streak');
    if (rsEl) {
      if (data.streak != null) {
        const stN = Math.max(0, data.streak | 0);
        const rem = streakKeyRemain(stN);
        rsEl.classList.remove('hidden');
        rsEl.classList.toggle('key-hit', (data.streakKey || 0) > 0);
        rsEl.classList.toggle('zero', stN === 0);
        rsEl.classList.toggle('tr-hit', (data.streakTrophy || 0) > 0);
        rsEl.innerHTML = '🔥 <b>' + stN + '연승</b> <span>(15연승까지 ' + rem + '승 · 🔑+1)</span>' +
          ((data.streakKey || 0) > 0 ? '<em>🔑 +' + data.streakKey + ' 달성!</em>' : '') +
          ((data.streakTrophy || 0) > 0 ? '<em class="st-tr">🔥 ' + stN + '연승 보너스 🏆 +' + data.streakTrophy + '</em>' : '');
      } else rsEl.classList.add('hidden');
    }
    /* v1.28.91 — 🔥 보스전 결과 배너(격파 보상 · 패배 시 바로 재도전 안내) */
    const rbEl = $('#res-boss');
    if (rbEl) {
      const b = data.boss, pl = data.promoLeague;
      if (b) {
        rbEl.classList.remove('hidden');
        if (data.win && pl && pl.ok) {
          rbEl.classList.remove('fail');
          const bits = [];
          if (pl.final) bits.push('S조 최종 보스 격파 · 모든 관문 통과!');
          else if (pl.promoted && pl.league) bits.push('🏅 ' + pl.league.name + ' 정식 승급!');
          if (pl.gold) bits.push('🪙 +' + pl.gold);
          if (pl.keys) bits.push('🔑 +' + pl.keys);
          if (pl.chest && pl.chest.def) bits.push((pl.chest.def.name || '상자') + (pl.chest.ok ? (pl.chest.inbox ? ' +1 (보관함)' : ' +1') : ''));
          if (pl.premium && pl.premium.def) bits.push((pl.premium.def.boxIcon || '🎁') + ' ' + pl.premium.def.name + (pl.premium.ok ? (pl.premium.opened ? ' 즉시 개봉!' : ' +1') : ''));
          /* v1.29.24 — EN 완역: ' · ' 로 이어 붙인 보상 조각을 각각 <span> 으로 분리(숫자만 있는 조각이 섞여도 전체 번역이 막히지 않게) */
          rbEl.innerHTML = '<b class="rb-line">' + (b.icon || '🔥') + ' ' + (b.who ? (b.who + ' · ') : '') + b.name + ' 격파!</b>' +
            '<small class="rb-sub">' + bits.map((x) => '<span>' + x + '</span>').join(' · ') + '</small>' +
            (pl.title ? '<span class="rb-title' + (pl.title.gold ? ' gold' : '') + '">' + (pl.title.icon || '🏅') + ' ' + (pl.title.gold ? '황금 칭호 · ' : (pl.title.kind === 'badge' ? '' : '칭호 · ')) + pl.title.name + ' 획득!</span>' : '');
        } else {
          rbEl.classList.add('fail');
          const dl = (pl && pl.lossDrop) ? pl.lossDrop : 0;
          rbEl.innerHTML = '<b class="rb-line">' + (b.icon || '🔥') + ' ' + (b.who ? (b.who + ' · ') : '') + b.name + '에게 패배…</b>' +
            '<small class="rb-sub">' + (dl ? ('트로피 -' + dl + ' · ') : '') + '바로 다시 도전할 수 있어요! [다시 하기]로 같은 보스와 재전</small>';
        }
      } else {
        rbEl.classList.add('hidden');
        rbEl.innerHTML = '';
      }
    }
    /* v1.29.24 — 🎁 비매품 프리미엄 등급 박스 잭팟 드롭 배너(리그별 0.6~1.0%) — 빈 칸이면 저장, 4칸 꽉 참이면 즉시 개봉 */
    const rpEl = $('#res-premium');
    if (rpEl) {
      const pr = data.premium;
      if (pr && pr.ok && pr.def) {
        rpEl.classList.remove('hidden');
        rpEl.dataset.premium = pr.id;
        const opened = pr.opened && pr.reward ? pr.reward : null;
        const sk = opened && opened.skin ? opened.skin : null;
        const sub = opened
          ? (opened.exhausted ? ('상자 칸 가득 → 즉시 개봉! 소진 전환 · ' + ((opened.bonusShards || 0) > 0 ? (opened.bonusShards || 0) + ' 조각 + ' : '') + (opened.coins || 0) + 'G')
            : ('상자 칸 가득 → 즉시 개봉! ' + (sk ? ((sk.gradeName || '') + ' 4파츠 풀세트 · ' + sk.name) : '보상 획득')))
          : ('상자 칸에 넣었어요! ' + pr.pct + '% 잭팟 · ' + (pr.def.keyCost || 1) + '🔑 또는 시간 해금으로 열기');
        rpEl.innerHTML = '<img class="rp-img" src="./' + (pr.def.img || '') + '" alt="" draggable="false">' +
          '<div class="rp-txt"><b class="rp-title">🎉 잭팟! ' + (pr.def.boxIcon || '🎁') + ' ' + pr.def.name + ' 획득!</b>' +
          '<small class="rp-sub">' + sub + '</small></div>' +
          (opened ? '<button type="button" class="rp-btn" data-res-premium-open="1">🎁 열어보기</button>' : '');
        const pb = rpEl.querySelector('[data-res-premium-open]');
        if (pb) pb.addEventListener('click', (e) => { e.stopPropagation(); if (opened) { try { this.game.sfx.unlock(); } catch (er) { /* 무시 */ } this.showChestReward(opened); } });
      } else {
        rpEl.classList.add('hidden');
        rpEl.innerHTML = '';
        delete rpEl.dataset.premium;
      }
    }

    /* v1.28.69 — 결과 화면에 스킨 보너스 수치 별도 표기(히든 골드 +20% · EXP +10% / 빛 EXP +5~10%) */
    const sbEl = $('#res-skinbonus');
    if (sbEl) {
      const sb = data.skinBonus;
      if (sb && (sb.expPct > 0 || sb.goldPct > 0)) {
        sbEl.classList.remove('hidden');
        sbEl.innerHTML = '<span class="rsb-name">🏸 ' + (data.skinName || '스킨') + '</span><b class="rsb-k">스킨 보너스</b>' +
          (sb.goldPct > 0 ? '<em class="rsb-g">골드 +' + (sb.gold || 0).toLocaleString() + ' <i>(+' + Math.round(sb.goldPct * 100) + '%)</i></em>' : '') +
          (sb.expPct > 0 ? '<em class="rsb-e">EXP +' + (sb.exp || 0) + ' <i>(+' + Math.round(sb.expPct * 100) + '%)</i></em>' : '');
      } else sbEl.classList.add('hidden');
    }

    /* v1.28.19 — 인생 스매시(시속) · 슬로모션 리플레이 · 9:16 공유 카드 */
    const sm = data.smash || null;
    const smBox = $('#res-smash');
    if (smBox) {
      if (sm && sm.kmh > 0) {
        smBox.classList.remove('hidden');
        const sk = $('#res-smash-kmh'); if (sk) sk.textContent = String(sm.kmh);
        const ss = $('#res-smash-sub');
        /* v1.28.50 — 라벨이 이미 '내 최고 기록'이면 ' · 개인 최고'를 덧붙이지 않습니다 (중복 문구 제거) */
        if (ss) ss.textContent = (sm.label || '스매시') + (sm.comboMax ? ' · 최고 콤보 ' + sm.comboMax : '')
          + ((sm.matchBest || sm.label === '내 최고 기록') ? '' : ' · 개인 최고');
        const rb = $('#res-replay-btn');
        if (rb) { rb.disabled = !sm.hasReplay; rb.textContent = sm.hasReplay ? '▶ 리플레이' : '리플레이 없음'; }
      } else {
        smBox.classList.add('hidden');
      }
    }

    /* ---- 상세 보기 접힘 안쪽: 기존 리포트 전부 ---- */
    const rk = $('#res-rank');
    if (rk) {
      const rr = (data.rank && data.rank.rank) || null;
      const up = (data.ratingDelta || 0) >= 0;
      rk.innerHTML =
        (rr ? '<span class="res-chip">급수 <b>' + rr.name + '</b></span>' : '') +
        '<span class="res-chip ' + (up ? 'up' : 'down') + '">기량 <b>' + (data.rating || '') + '</b><em>' + (up ? '+' : '') + data.ratingDelta + '</em></span>' +
        '<span class="res-chip">정타율 <b>' + data.perfect + '%</b></span>' +
        (data.comboMax ? '<span class="res-chip">최고 콤보 <b>' + data.comboMax + '</b></span>' : '');
    }

    const pbox = $('#res-promo');
    const celeb = $('#promo-celeb');
    if (celeb) { celeb.innerHTML = ''; celeb.classList.add('hidden'); celeb.classList.remove('show'); }
    if (pbox) {
      const pr2 = data.promo;
      const info = data.rank || null;
      if (pr2 && pr2.ok && pr2.win) {
        pbox.className = 'res-promo hidden';
        pbox.innerHTML = '';
        if (celeb) {
          const b = pr2.before || {}, a = pr2.after || {};
          const unlocks = pr2.unlocks || rankUnlocks(a);
          celeb.className = 'promo-celeb';
          celeb.innerHTML =
            '<div class="pc-rays"></div>' +
            '<div class="pc-kicker">승급</div>' +
            '<div class="pc-badge">' +
              '<span style="color:' + (b.color || '#9aa6b0') + '">' + (b.name || '') + '</span><i>→</i>' +
              '<b style="color:' + (a.color || '#f2c14e') + '">' + (a.name || '') + '</b>' +
            '</div>' +
            '<div class="pc-title" style="color:' + (a.color || '#f2c14e') + '">승급! ' + (a.name || '') + '</div>' +
            '<div class="pc-sub">' + (a.title || '') + '</div>' +
            '<div class="pc-unlocks">' + unlocks.map((u) =>
              '<span><i>' + (u.icon || '•') + '</i>' + (u.label || u) + '</span>').join('') + '</div>' +
            '<div class="pc-reward"><span>🪙 +' + (pr2.reward || 0) + '</span>' + (pr2.token ? ' · <span>스탯 포인트 +' + pr2.token + '</span>' : '') + '</div>' +
            '<div class="pc-note">새 무대·유니폼·칭호가 바로 적용됐어요.</div>';
          celeb.classList.remove('hidden');
          requestAnimationFrame(() => celeb.classList.add('show'));
          setTimeout(() => { try { this.game.sfx.combo(4); } catch (e) {} }, 380);
        }
      } else if (pr2 && pr2.ok) {
        pbox.className = 'res-promo fail';
        const pi = (pr2.info || info || {});
        pbox.innerHTML = '<b>승급전 실패</b><span>시합 포인트 -' + (pr2.penalty || 3) + ' · ' +
          (pi.pts != null ? pi.pts + ' / ' + pi.need + ' — ' : '') + '다시 도전할 수 있어요</span>';
      } else {
        pbox.className = 'res-promo hidden';
        pbox.innerHTML = '';
      }
    }

    // 내 배드민턴 DNA
    const dna = data.dna || {};
    const dt2 = $('#dna-title');
    if (dt2) {
      dt2.textContent = dna.title || '올라운드 지휘관';
      dt2.style.color = dna.titleColor || '#d6ff4f';
    }
    const dc = $('#dna-map');
    if (dc) drawDnaMap(dc, dna, { w: 108, h: 108 });
    const db = $('#dna-bars');
    if (db) {
      const r = dna.ratio || {};
      const rows = [
        ['스매시·공죽이기', r.smash || 0, '#ff8a2f'],
        ['드롭·헤어핀', (r.drop || 0) + (r.net || 0), '#7fd8ff'],
        ['클리어·언더', (r.clear || 0) + (r.lift || 0), '#8fe36a'],
        ['드라이브·푸시', r.drive || 0, '#c6f24e'],
      ];
      db.innerHTML = rows.map((x) =>
        '<div class="dna-bar-row"><span>' + x[0] + '</span><span class="db-bar"><i style="width:' + Math.round(Math.min(1, x[1]) * 100) + '%;background:' + x[2] + '"></i></span><b>' + Math.round(x[1] * 100) + '%</b></div>'
      ).join('');
    }
    const dn = $('#dna-note');
    if (dn) {
      dn.textContent = (dna.titleDesc || '') + '  ·  최고 시속 ' + (dna.smashMax || 0) + 'km/h  ·  타구 ' + (dna.total || 0) + '개';
    }

    // 성장 요약
    const pr = $('#res-progress');
    if (pr) {
      const bits = [];
      bits.push('EXP <b>+' + (data.expGain || 0) + '</b>');
      bits.push('LV <b>' + (data.level || 1) + '</b>');
      if (data.streak > 1) bits.push('<b>' + data.streak + '연승</b> 중');
      if (data.bonus) bits.push('보너스 <b>+' + data.bonus + ' 코인</b>');
      if (data.levelUps && data.levelUps.length) bits.push('<b>레벨업!</b> 스킬 조각 +' + data.levelUps.length);
      const lvKeys = (data.levelUps || []).reduce((a, x) => a + (x.keys || 0), 0);
      if (lvKeys > 0) bits.push('🔑 열쇠 <b>+' + lvKeys + '</b>');
      if (data.streakKey > 0) bits.push('🔥 ' + data.streak + '연승 보상 🔑 <b>+' + data.streakKey + '</b>');
      if (data.streakTrophy > 0) bits.push('🔥 ' + data.streak + '연승 보너스 🏆 <b>+' + data.streakTrophy + '</b>');
      if (data.missionsDone) bits.push('받을 미션 <b>' + data.missionsDone + '</b>');
      if (data.tactics && data.tactics.coins) bits.push('🎯 전술 미션 <b>' + (data.tactics.cleared.length) + '개 · +' + data.tactics.coins + ' 코인</b>');
      if (data.rivalClear) bits.push('<b>' + data.rivalClear.name + ' 격파</b> +' + data.rivalClear.coin);
      pr.innerHTML = bits.map((b) => '<span>' + b + '</span>').join('');
    }

    // 리포트
    const rep = $('#res-report');
    if (rep) {
      rep.innerHTML =
        '<div class="rep-grid">' +
        '<div><b>' + data.perfect + '%</b><span>정타율</span></div>' +
        '<div><b>' + data.bestRally + '</b><span>최장 랠리</span></div>' +
        '<div><b>' + data.winners + '</b><span>위닝샷</span></div>' +
        '<div><b>' + data.miss + '</b><span>헛스윙</span></div>' +
        '</div>';
    }

    const statRoot = $('.res-stat');
    this._renderStatPanel(statRoot);

    // 카드
    const card = renderResultCard(data);
    const img = $('#res-card');
    img.src = card.toDataURL('image/jpeg', 0.9);
    this._cardBlob = null;
    const saveBtn = $('#card-save');
    saveBtn.onclick = () => {
      const a = document.createElement('a');
      a.href = card.toDataURL('image/png');
      a.download = 'court-smash-' + Date.now() + '.png';
      a.click();
      toast('결과 카드를 저장했어요');
    };
    const shareBtn = $('#card-share');
    shareBtn.onclick = async () => {
      try {
        if (!this._cardBlob) {
          this._cardBlob = await new Promise((res) => card.toBlob(b => res(b), 'image/png'));
        }
        const file = new File([this._cardBlob], 'court-smash.png', { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], title: 'COURT SMASH', text: data.shareText || '코트 스매시 경기 결과' });
        } else {
          saveBtn.click();
        }
      } catch (e) { toast('공유를 취소했어요'); }
    };
    this.game.sfx.point(data.win, 1);
    /* v1.28.61 — 레벨업 축하 팝업: 결과 화면 위에 모달로 보상(골드 총합·스킬 조각·🔑 열쇠)을 강조 */
    if (data.levelUps && data.levelUps.length) this.showLevelUp(data.levelUps);
    else this.hideLevelUp();
  }
  /* v1.28.61 — 레벨업 축하 팝업 · v1.28.69 — 골드(+150+LV×40) · 스킬 조각 2~5장 · 5레벨 🔑2개(LV100 🔑10개) · 10레벨 상자 보상 */
  showLevelUp(levelUps) {
    const ov = $('#levelup');
    if (!ov || !levelUps || !levelUps.length) return false;
    const from = Math.max(1, (levelUps[0].level || 2) - 1);
    const to = levelUps[levelUps.length - 1].level || from + 1;
    const totalCoin = levelUps.reduce((a, x) => a + (x.coin || 0), 0);
    const totalKeys = levelUps.reduce((a, x) => a + (x.keys || 0), 0);
    const lvEl = $('#lu-lv');
    if (lvEl) lvEl.innerHTML = '<span class="lu-old">LV ' + from + '</span><i>→</i><b class="lu-new">LV ' + to + '</b>';
    /* 스킬 조각 — 레벨업마다 2~5장 · 같은 조각은 이름·개수로 묶습니다 */
    const order = [], cnt = {};
    let totalShards = 0;
    levelUps.forEach((x) => {
      const list = Array.isArray(x.shards) ? x.shards : [x.shard || 'gale_step'];
      list.forEach((id) => { if (!cnt[id]) { cnt[id] = 0; order.push(id); } cnt[id] += 1; totalShards += 1; });
    });
    const shardHtml = order.map((id) => {
      const sk = SKILLS.find((s) => s.id === id) || { icon: '🧩', name: '스킬 조각' };
      return '<span class="lu-shard"><i>' + sk.icon + '</i>' + sk.name + ' <em>×' + cnt[id] + '</em></span>';
    }).join('');
    const rw = [];
    rw.push('<div class="lu-rw lu-rw-coin"><span class="lu-ico">🪙</span><div class="lu-rw-body"><span class="lu-rw-k">골드</span><b class="lu-rw-v" id="lu-coin">+' + totalCoin.toLocaleString() + '</b></div></div>');
    rw.push('<div class="lu-rw lu-rw-shard"><span class="lu-ico">🧩</span><div class="lu-rw-body"><span class="lu-rw-k">스킬 조각 +' + totalShards + '장</span><div class="lu-shard-list" id="lu-shards">' + shardHtml + '</div></div></div>');
    if (totalKeys > 0) {
      const top = levelUps.some((x) => x.level >= LEVEL.MAX);
      const miles = levelUps.filter((x) => (x.keys || 0) > 0).map((x) => 'LV ' + x.level + ' · 🔑' + x.keys).join(' / ');
      rw.push('<div class="lu-rw lu-rw-key" id="lu-key"><span class="lu-ico">🔑</span><div class="lu-rw-body"><span class="lu-rw-k">' + (top ? 'LV 100 만렙 달성 보상' : '5레벨 마일스톤 열쇠') + '</span><b class="lu-rw-v">' + miles + '</b></div><span class="lu-key-badge" id="lu-key-badge">+' + totalKeys + '</span></div>');
    }
    /* v1.28.69 — 10레벨 마일스톤 상자 보상(빈 슬롯 또는 보관함 inbox 로 안전 지급) */
    const chests = levelUps.map((x) => x.chest).filter(Boolean);
    if (chests.length) {
      const chHtml = chests.map((c) => {
        const cd = CHEST_TYPES[c.type] || { name: c.name || '상자', color: '#c98a4b', img: '' };
        return '<span class="lu-chest-item" data-chest="' + c.type + '" style="--cc:' + (cd.color || '#c98a4b') + '"><i>' + (cd.img ? '<img src="' + cd.img + '" alt="" />' : '🎁') + '</i><b>' + (cd.name || c.name || '상자') + '</b><small>' + (c.inbox ? '보관함 입고' : '상자 슬롯 지급') + '</small></span>';
      }).join('');
      rw.push('<div class="lu-rw lu-rw-chest" id="lu-chest"><span class="lu-ico">🎁</span><div class="lu-rw-body"><span class="lu-rw-k">10레벨 마일스톤 상자</span><div class="lu-chest-list" id="lu-chests">' + chHtml + '</div></div></div>');
    }
    const box = $('#lu-rewards');
    if (box) box.innerHTML = rw.join('');
    const nx = $('#lu-next');
    if (nx) {
      const nextLv = LEVEL.nextKeyLevel(to);
      const nextChest = (Math.floor(to / 10) + 1) * 10;
      const chestTip = nextChest <= LEVEL.MAX ? (' · 🎁 LV ' + nextChest + ' ' + ((CHEST_TYPES[LEVEL.chestFor(nextChest) || ''] || {}).short || '') + ' 상자') : '';
      if (!nextLv) nx.innerHTML = '최고 레벨 LV ' + LEVEL.MAX + ' 달성! 🔑 10개 + 🎁 레전드 상자 보상을 모두 받았어요';
      else nx.innerHTML = '다음 🔑 열쇠 보상: <b>LV ' + nextLv + '</b> · ' + (nextLv - to) + '레벨 남음' + chestTip;
    }
    ov.classList.remove('hidden');
    return true;
  }
  hideLevelUp() { const ov = $('#levelup'); if (ov) ov.classList.add('hidden'); }
  hideResult() { $('#result').classList.add('hidden'); this.hideLevelUp(); }

  /* ---------------- 상점 ---------------- */
  _buildShop() {
    const ov = el('div', 'overlay shop-overlay hidden');
    ov.id = 'shop';
    ov.innerHTML = `
      <div class="shop-card">
        <div class="shop-head">
          <h2>🏸 라켓 랩 · 스킨 컬렉션</h2>
          <div style="display:flex;align-items:center;gap:6px">
            <span class="shop-coins">🪙 0</span>
            <button class="shop-3d" id="shop-3d" type="button" aria-label="지금 조합한 라켓을 3D로 보기">🔍 3D</button>
            <button class="shop-close" aria-label="닫기">✕</button>
          </div>
        </div>
        <div class="shop-tabs"></div>
        <div class="current-line">착용 중 · <b class="cur-name"></b></div>
        <div class="shop-hint">🎁 스킨은 <b>상자에서만</b> 획득 · 골드는 <b>상자 열기</b>와 <b>업그레이드</b>에만 써요</div>
        <div class="shop-body"></div>
      </div>`;
    document.body.appendChild(ov);
    ov.querySelector('.shop-close').addEventListener('click', () => this.closeShop());
    const s3d = ov.querySelector('#shop-3d');
    if (s3d) s3d.addEventListener('click', () => { this.game.sfx.ui(); this.openCurrentRacketViewer(); });
    const tabs = ov.querySelector('.shop-tabs');
    /* v1.28.80 — '라켓 코드'(JSON 가져오기) 탭 제거: 사용자 "그리고 라캣 가져오기는 왜있어?" → "빼야지" (탭 10→9개) */
    const order = [['preset', '프리셋'], ['evolve', '진화'], ['body', '바디'], ['frame', '프레임'], ['string', '거트'], ['grip', '그립'], ['stencil', '스텐실'], ['charm', '참'], ['effect', '효과']];
    order.forEach(([k, label]) => {
      const b = el('button', 'shop-tab' + (k === this.shopTab ? ' active' : ''), label);
      b.dataset.tab = k;
      b.addEventListener('click', () => { this.shopTab = k; this._renderShop(); const sb = ov.querySelector('.shop-body'); if (sb) sb.scrollTop = 0; });
      tabs.appendChild(b);
    });
    ov.addEventListener('click', (e) => { if (e.target === ov) this.closeShop(); });
  }

  openShop(tab) {
    if (tab) this.shopTab = tab;
    $('#shop').classList.remove('hidden');
    this._renderShop();
    this.game.sfx.ui();
  }
  closeShop() { $('#shop').classList.add('hidden'); this.refreshMenu(); }

  _renderShop() {
    const ov = $('#shop');
    if (!ov) return;
    $$('.shop-tab', ov).forEach((b) => b.classList.toggle('active', b.dataset.tab === this.shopTab));
    ov.querySelector('.shop-coins').textContent = '🪙 ' + save.coins.toLocaleString();
    const rk = racket();
    ov.querySelector('.cur-name').textContent = (BODIES[rk.body] || {}).name + ' · ' + racketSpecText(rk);
    const body = ov.querySelector('.shop-body');
    body.innerHTML = '';
    if (this.shopTab === 'import') this.shopTab = 'preset';   // v1.28.80 — 제거된 탭으로 열려 있으면 프리셋으로
    if (this.shopTab === 'evolve') { this._renderEvolve(body); return; }
    if (this.shopTab === 'preset') {
      const wrap = el('div', 'shop-presets');
      /* v1.28.83 — 프리셋 카드 3D WebP 썸네일 통일 — 구형 작은 2D 캔버스(막대사탕) 아이콘 대신
       *  가방 31종과 같은 실제 racket3d.js 렌더(assets/rackets/preset*.webp) 를 즉시 로드 */
      const PRESET_THUMB = ['presetBasic', 'presetNeon', 'presetChampion'];
      PRESETS.forEach((p, pi) => {
        const b = el('button', 'preset-btn');
        const pid = PRESET_THUMB[pi] || 'presetBasic';
        b.dataset.preset = pid;
        const im = document.createElement('img');
        im.className = 'preset-thumb';
        im.src = './assets/rackets/' + pid + '.webp?v=1.29.28';
        im.width = 256; im.height = 308; im.alt = '';
        im.draggable = false; im.loading = 'lazy'; im.decoding = 'async';
        b.appendChild(im);
        b.appendChild(el('span', 'preset-name', p.name));
        b.addEventListener('click', () => {
          /* v1.28.36 — 프리셋은 '보유한 스킨'만 입힙니다(미보유 스킨은 기본값 유지). 스킨은 상자에서 획득. */
          const cfg = Object.assign({}, p.c);
          let miss = 0;
          if (cfg.body && !owns('body', cfg.body)) { cfg.body = save.racket.body || 'power77'; miss += 1; }
          SLOTS.forEach((sl) => {
            if (cfg[sl] && partRow(sl, cfg[sl]) && !owns(sl, cfg[sl])) {
              cfg[sl] = partRow(sl, cfg[sl]) && partRow(sl, cfg[sl])[4] === 0 ? cfg[sl] : 'none';
              if (sl === 'frame' || sl === 'string' || sl === 'grip') cfg[sl] = PARTS[sl].find((r) => r[4] === 0)[0];
              miss += 1;
            }
          });
          save.racket = Object.assign({}, save.racket, cfg);
          persist();
          this.game.applyRacket();
          this._renderShop();
          toast(miss ? (p.name + ' — 미보유 스킨은 상자에서 얻으면 입어져요') : (p.name + ' 스킨을 입었어요'));
        });
        wrap.appendChild(b);
      });
      body.appendChild(wrap);
      const note = el('div', 'import-note', '프리셋은 보유한 스킨만 입혀요. 아직 없는 스킨은 상자에서 획득하면 바로 입을 수 있어요.');
      body.appendChild(note);
      return;
    }
    if (this.shopTab === 'body') {
      const grid = el('div', 'shop-grid');
      /* v1.28.36 — 슬림 진열: 핵심 바디(파워 77·스피드 에어로·스매시 맥스) + 이미 보유한 바디 */
      const listB = coreBodies().concat(Object.values(BODIES).filter((b) => !isCoreBody(b.id) && owns('body', b.id)));
      listB.forEach((b) => grid.appendChild(this._bodyCard(b)));
      body.appendChild(grid);
      return;
    }
    /* v1.28.36 — 슬림 진열: 핵심 세트 + 이미 보유한 파츠만 표시, 나머지는 보유 시에만 노출 */
    const list = corePartRows(this.shopTab).concat((PARTS[this.shopTab] || []).filter((r) => !isCorePart(this.shopTab, r[0]) && owns(this.shopTab, r[0])));
    const grid = el('div', 'shop-grid');
    list.forEach((row) => grid.appendChild(this._partCard(this.shopTab, row)));
    body.appendChild(grid);
  }

  /* v1.8 — 라켓 진화: 일반 → 레어 → 에픽 → 마스터 */
  _renderEvolve(root) {
    const info = evoInfo();
    const box = el('div', 'evo-box');
    box.innerHTML =
      '<div class="evo-cur">' +
      '<div class="evo-cur-top"><span>내 라켓 진화</span><b style="color:' + info.stage.color + '">' + info.stage.name + '</b></div>' +
      '<div class="evo-steps">' + info.frames.map((f, i) =>
        '<div class="evo-step' + (f.reached ? ' on' : '') + (f.current ? ' cur' : '') + '" style="--c:' + f.color + '">' +
        '<i></i><b>' + f.name + '</b></div>').join('') + '</div>' +
      '<div class="evo-note">' + (info.stage.note || '') + '</div>' +
      '<button class="evo-btn"' + (info.max || !info.afford ? ' disabled' : '') + '>' +
      (info.max ? '마스터 · 최고 단계' : info.next.name + '로 진화  🪙 ' + info.cost) + '</button>' +
      '<div class="evo-hint">코인으로 진화하면 오라·타구음이 화려해지고, 점프 스매시 각도와 구속이 실제로 조금씩 세집니다. 장착한 스킨 외형은 그대로 유지됩니다.</div>' +
      '</div>';
    root.appendChild(box);
    const btn = box.querySelector('.evo-btn');
    if (btn) btn.addEventListener('click', () => {
      const r = evolveRacket();
      if (r.ok) {
        this.game.applyRacket();
        this.game.sfx.buy();
        toast('라켓 진화! ' + r.stage.name + ' (-' + r.cost + ' 코인)');
      } else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
      this._renderShop();
      this._syncCoins();
    });
    const note = el('div', 'import-note', '프레임·거트·그립·스텐실·참·효과 같은 외형은 [프리셋]·[부위별] 탭과 🎒 가방의 라켓 스킨에서 바꿀 수 있어요. 진화 단계는 그 위에 얹힙니다.');
    root.appendChild(note);
  }

  _bodyCard(b) {
    const card = el('div', 'shop-item' + (owns('body', b.id) ? ' owned' : '') + (save.racket.body === b.id ? ' equipped' : ''));
    const cv = document.createElement('canvas');
    card.appendChild(cv);
    requestAnimationFrame(() => drawRacket(cv, Object.assign({}, racket(), { body: b.id }), { tilt: -0.12, studio: true }));
    const equipment = save.racket.body === b.id;
    card.appendChild(el('div', 'si-name', b.name));
    card.appendChild(el('div', 'si-note', b.note));
    const row = el('div', 'si-row');
    /* v1.28.36 — 골드 구매 제거: 미보유 스킨은 '상자에서 획득' 안내만 */
    const haveB = owns('body', b.id);
    row.appendChild(el('span', 'si-price' + (haveB ? '' : ' lock'), haveB ? '보유' : '🎁 상자'));
    const btn = el('button', 'si-btn' + (equipment ? ' eq' : '') + (haveB ? '' : ' lock'), equipment ? '착용중' : (haveB ? '장착' : '상자에서 획득'));
    if (!haveB) btn.disabled = true;
    btn.addEventListener('click', () => {
      if (!haveB) return;
      equip('body', b.id);
      this.game.applyRacket();
      this._renderShop(); this._syncCoins();
    });
    row.appendChild(btn);
    card.appendChild(row);
    return card;
  }

  _partCard(slot, row) {
    const [id, name, color, color2, price, rarity] = row;
    const have = owns(slot, id);
    const isOn = save.racket[slot] === id;
    const card = el('div', 'shop-item rar-' + rarity + (have ? ' owned' : '') + (isOn ? ' equipped' : ''));
    card.style.setProperty('--rc', (RARITY[rarity] || {}).color || '#9aa6b0');
    /* v1.28.37 — 등급 배지: 레전드·에픽·레어 모두 밝은 카드 위에서 또렷하게(대비 ≥ 4.5:1 · 잘림 0).
     *  v1.28.36은 LEGEND 만 붙였고 미리보기 캔버스(opacity:0.96 → 자체 스태킹 컨텍스트)가
     *  배지 위를 덮어 글자가 반쯤 가렸습니다. 이제 z-index 로 캔버스 위에 올립니다. */
    if (RARITY[rarity] && rarity !== 'c') {
      card.appendChild(el('div', 'si-badge sb-' + rarity, rarity === 'l' ? 'LEGEND' : (rarity === 'e' ? 'EPIC' : 'RARE')));
    }
    const cv = document.createElement('canvas');
    card.appendChild(cv);
    requestAnimationFrame(() => {
      cv.style.width = '100%'; cv.style.height = '54px';
      drawPartPreview(cv, slot, id, color, true);
    });
    card.appendChild(el('div', 'si-name', name));
    card.appendChild(el('div', 'si-note', (RARITY[rarity] || {}).name + (id === 'none' ? '' : ' · ' + SLOT_LABEL[slot])));
    /* v1.28.19 — 등급별 능력치 보너스 1줄 배지 */
    card.appendChild(el('div', 'si-bonus' + (RARITY_PCT[rarity] ? '' : ' none'), RARITY_PCT[rarity] ? partBonusText(slot, rarity) : '보너스 없음'));
    /* v1.28.36 — 골드 구매 제거: 미보유 스킨은 모양·등급은 보이고 '상자에서 획득' 안내만 */
    const r = el('div', 'si-row');
    r.appendChild(el('span', 'si-price' + (have ? '' : ' lock'), have ? (price ? '보유' : '기본') : '🎁 상자'));
    const b = el('button', 'si-btn' + (isOn ? ' eq' : '') + (have ? '' : ' lock'), isOn ? '착용중' : (have ? '장착' : '상자에서 획득'));
    if (!have) b.disabled = true;
    b.addEventListener('click', () => {
      if (!have) return;
      equip(slot, id);
      this.game.applyRacket();
      this._renderShop(); this._syncCoins();
    });
    r.appendChild(b);
    card.appendChild(r);
    return card;
  }

}

function goodParts(c) {
  const out = [];
  if (c.body && BODIES[c.body]) out.push({ slot: 'body', id: c.body });
  SLOTS.forEach((s) => { if (c[s] && partRow(s, c[s])) out.push({ slot: s, id: c[s] }); });
  return out;
}

/* 파츠 미리보기 (프레임/거트/그립은 라켓, 나머지는 색 아이콘) */
export function drawPartPreview(cv, slot, id, color, light) {
  const rk = Object.assign({}, racket());
  rk[slot] = id;
  if (slot === 'frame' || slot === 'string') {
    drawRacket(cv, rk, { tilt: -0.12, icon: true, studio: !!light });
    return;
  }
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = cv.clientWidth || 140, h = cv.clientHeight || 54;
  cv.width = w * dpr; cv.height = h * dpr;
  const g = cv.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  if (slot === 'grip') {
    // 그립 미리보기 — 감김 띠·투톤 색을 실제 그립처럼 세로 바로
    const c1 = color || '#1d2124';
    const c2 = partColor2('grip', id);
    const bw = Math.min(30, w * 0.24);
    const bh = h * 0.84;
    const bx = w / 2 - bw / 2, by = (h - bh) / 2;
    const grd = g.createLinearGradient(bx, 0, bx + bw, 0);
    grd.addColorStop(0, c1);
    grd.addColorStop(1, c2 || c1);
    g.fillStyle = grd;
    g.beginPath();
    if (g.roundRect) g.roundRect(bx, by, bw, bh, 5); else g.rect(bx, by, bw, bh);
    g.fill();
    if (c2 && id === 'twotone') {
      g.fillStyle = c2;
      for (let y = by; y < by + bh; y += 12) g.fillRect(bx, y, bw, 6);
    } else if (c2 && id === 'neon2tone') {
      g.save();
      g.beginPath(); if (g.roundRect) g.roundRect(bx, by, bw, bh, 5); else g.rect(bx, by, bw, bh); g.clip();
      g.strokeStyle = c2; g.lineWidth = 4;
      for (let i = -bh; i < bw + bh; i += 9) { g.beginPath(); g.moveTo(bx + i, by); g.lineTo(bx + i + bh * 0.5, by + bh); g.stroke(); }
      g.restore();
    } else {
      g.strokeStyle = 'rgba(0,0,0,0.28)';
      g.lineWidth = 1.2;
      for (let y = by + 4; y < by + bh; y += 5) { g.beginPath(); g.moveTo(bx, y); g.lineTo(bx + bw, y + 2); g.stroke(); }
    }
    g.strokeStyle = 'rgba(255,255,255,0.16)';
    g.lineWidth = 1;
    g.beginPath(); if (g.roundRect) g.roundRect(bx + 0.5, by + 0.5, bw - 1, bh - 1, 5); else g.rect(bx, by, bw, bh); g.stroke();
    return;
  }
  if (slot === 'stencil') {
    const rk2 = Object.assign({}, racket(), { stencil: id, frame: 'matte', string: 'black' });
    drawRacket(cv, rk2, { tilt: -0.12, icon: true, studio: !!light });
    return;
  }
  if (slot === 'effect') {
    const grd = g.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, h * 0.8);
    grd.addColorStop(0, '#ffffff');
    grd.addColorStop(0.35, color || '#ffffff');
    grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd;
    g.beginPath(); g.arc(w / 2, h / 2, h * 0.6, 0, Math.PI * 2); g.fill();
    g.strokeStyle = color || '#fff';
    g.lineWidth = 1.4;
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      g.beginPath();
      g.moveTo(w / 2 + Math.cos(a) * h * 0.22, h / 2 + Math.sin(a) * h * 0.22);
      g.lineTo(w / 2 + Math.cos(a) * h * 0.45, h / 2 + Math.sin(a) * h * 0.45);
      g.stroke();
    }
    return;
  }
  if (slot === 'charm') {
    g.fillStyle = color || '#fff';
    g.beginPath(); g.arc(w / 2, h / 2, h * 0.2, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1;
    g.beginPath(); g.moveTo(w / 2, 4); g.lineTo(w / 2, h * 0.3); g.stroke();
    return;
  }
  g.fillStyle = color || '#fff';
  g.beginPath(); g.arc(w / 2, h / 2, h * 0.3, 0, Math.PI * 2); g.fill();
}
