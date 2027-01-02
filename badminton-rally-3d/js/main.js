/* ============================================================
 * main.js — 코트 스매시 (COURT SMASH) 게임 엔진
 *  1인칭/3인칭 · 서브 · 랠리 · 판정 · 스탯/체력 · AI 코스 공략 · 육성
 * ============================================================ */
import * as THREE from 'three';
import { lobbyTapList } from './athlete.js?v=1.29.28';   /* v1.28.80 — 로비 톡! 목록(시우/하린) */
import { COURT, DIFF, DIFF_REWARD, DIFF_ORDER, REACH, REWARD, fx as statFx, BODIES, statCost, STAT, RIVALS, TECHNIQUES, DNA_TITLES, EVOLVE, evoStage, RANKS, rankOf, TACTICS, TACTIC_MAX, TRAINING, trainingOf, NORMAL_PER_HIT, TRAINING_MULT, roadmapSteps, COURT_SKINS, SKILLS, SKILL_MAX, SKILL_SLOW, skillDef,
  ARENAS, arenaInfo, arenaIndex, arenaOf, TROPHY_GAIN, TROPHY_LOSS, TROPHY_STYLE_BONUS,
  autoDiff, LEAGUE_AI_KEY, LEAGUE_CHALLENGE_GOLD, LEAGUE_CHALLENGE_STYLE, LEAGUE_PROMO, leagueCap,
  CHEST_TYPES, TRAINING_SHOTS, feederShot, FEEDER, feederHitGold, feederSpeedMult, feederDelay, feederMissReset, COMBO_COINS, COMBO_BUFF, COMBO_COLORS,
  CORE_PARTS, CORE_BODIES, corePartRows, coreBodies, coreSkinPool, isCorePart, isCoreBody, BODY_RARITY,
  /* v1.29.24 — 💰 등급별 통일 가격표 · 획득 안내(검증 훅) */
  PARTS, partRow, partPrice, PART_PRICE_BY_GRADE, partPriceOfGrade, SKIN_HOWTO, skinHowToGet,
  SPEED_BADGE, TACTIC_CHALLENGES, tacticChallenge, tacticPool, dailyTacticIds, SHARE_CARD, aimAccuracy, TACTIC_KEY_REWARD,
  KEY, RACKET_SKINS, skinById, skinParts, skinRarityPool, MISSIONS,
  SKIN_GRADES, SKIN_GRADE_BY_KEY, SKIN_GRADE_BY_NUM, skinGradeOf, skinGradeNum,
  CHEST_GRADE_DROP, CHEST_GRADE_SKIN_PCT, CHEST_GRADE_BONUS, chestLegendOddsPct,
  TUTORIAL_STEPS, TUTORIAL_REWARD, TUTORIAL_SHUTTLE_SLOW, TUTORIAL_READY_SEC, ADMIN_AUTH,
  SKIN_EVOLUTION_LINES, SKIN_GRADE_VISUAL, skinEvoOf, skinVisualRank, skinPassive, skinStatBonus, skinPassiveText, skinStatText,
  EMOTES, VICTORY_CELEBS, emoteById, celebById, ATTENDANCE_DAYS, attendanceRewardOf, attendanceRewardFullText, ATTENDANCE_REWARDS, STREAK_KEY_EVERY, STREAK_KEY_REWARD, streakKeyRemain, KEY_SOURCES_TEXT, FEEL,
  /* v1.28.91 — 124피스 파츠 */
  SKIN_PART_ORDER, SKIN_PART_LABEL, PIECE_TOTAL, ALL_PIECES, pieceById, skinPieceId, skinPiecesOf,
  /* v1.29.24 — 🔓 리그별 해금 표 · 프리미엄 등급 박스 3종 · 30일 출석 캘린더 */
  BOSSES, bossOfSlot, bossRewardText, BOSS_LOSS_DROP, BOSS_FINAL_MIN, bossVrmId, bossLabel,
  PREMIUM_BOX_ORDER, PREMIUM_DROP_BY_ARENA, premiumDropTable, GRANDMASTER_LEAGUE, TROPHY_ROAD, TROPHY_ROAD_MAX, TROPHY_MAX,
  /* v1.29.24 — 2년 밸런스 수치 · 등급별 파편 재화(검증 훅) */
  LEVEL, SKILL_SHARD_NEED, SKILL_COIN_COST, SHARD_EVOLVE, DUP_SHARDS, DUP_GOLD, GRADE_SHARD_KEYS, GRADE_SHARD_NAME, shardEvolveChance,
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 */
  COLLECTION_BONUS, COLLECTION_ONLINE_CAP, COLLECTION_STAT_KEYS, COLLECTION_STAT_NAME, collectionBonusOf, collectionBonusText, collectionTotals, collectionTotalsText, collectionGradeRuleText, collPct,
} from './config.js?v=1.29.28';
import {
  streakTrophyBonus,   /* v1.28.80 — 연승 트로피 보너스 */
  save, persist, racket, addCoins, spend, parseRacketInput, applyImported, exportCode, evoInfo, evolveRacket,
  racketBonus, racketGrade, addTrophy, grantChest, rollChestForArena, chestSlots, startChestUnlock, openChestSlot, openChestDirect, openChestFree, chestsTick, addShards, buy as buySkin,
  trophyRoadRows, claimTrophyRoad,
  keysCount, keyPrice, buyKey, addKeys, courtOwned, unlockCourt, courtsState, courtCost, skinOwned, ownedSkins, grantSkin, equipSkin, resetAll,
  promoReady, promoteLeague, dropForPromoLoss, unlockedLeague, syncUnlockedToTrophy, setUnlockedLeague,
  chestOddsTable, chestLegendOdds, rollChestDropGrade, rollSkinGradeForChest, rollChestSkin,
  equippedEmote, ownedEmotes, emoteOwned, unlockEmote, equipEmote, grantEmote, equippedCeleb, ownedCelebs, celebOwned, unlockCeleb, equipCeleb, grantCeleb,
  attendanceTick, attendanceState, claimAttendance, attendanceNextDay,
  dailyShopOffers, buyDailyOffer, SHOP_CHEST_KEYS, shopBadgeCount, DAILY_SHOP_PART_PRICE, DAILY_SHOP_KEY_PRICE, DAILY_SHOP_SHARD_PACKS,   /* v1.28.91 — 🛒 상점 검증용 (v1.29.24 buyDailyOffer·가격 통일 훅 추가) */
  /* v1.29.24 — 프리미엄 박스 잭팟 드롭 · 안전 지급(슬롯 꽉 차면 즉시 개봉) */
  rollPremiumDrop, awardPremiumChest, premiumBoxOdds,
  /* v1.28.91 — 상자 지급(안전) · 파츠 보유/장착 */
  grantChestSafe, ownedPieces, ownedPieceCount, pieceOwned, skinPartCount, equippedPieceOf, isPieceEquipped, equipSkinPiece, grantSkinPiece,
  /* v1.28.91 — 🔥 보스전 상태 */
  bossCleared, bossRetry, markBossCleared, setBossRetry, bossTitles, addBossTitle,
  /* v1.29.24 — ✨ 등급별 파편·파편 합성 · 발사기 일일 보상 상한 */
  gradeShardsSnapshot, gradeShardCount, gradeShardTotal, addGradeShard, addGradeShards, craftPityOf, evolveInfo, evolveByShards, feederDailyState, feederDailyGrant,
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 상태·축하 토스트 큐 */
  collectionState, collectionOwnedIds, takeCollectionToast, collectionToastQueue,
} from './store.js?v=1.29.28';
import {
  settleMatch, clearRival, equippedTech, dnaTitle, expInfo, missionRows, codexInfo, rivalRows, techRows, addExp,
  promoInfo, addPromoPoints, promoConfig, settlePromo, tacticRows, upgradeTactic, tacticLevel,
  skillLevel, equippedSkill, skillRows, upgradeSkill, equipSkill, skillPoints, skillShards, todayKey,
} from './progress.js?v=1.29.28';
import { buildGym, paintDeferredAtMost, DEFERRED_TEX, DEFERRED_TEX_TOTAL } from './court.js?v=1.29.28';
import { repaintCanvasTextures, canvasRepaintCount, canvasRepaintState } from './canvasreg.js?v=1.29.28';
import { mergeStaticScene } from './merge.js?v=1.29.28';
import { RacketRig, RacketTrail, buildRacketModel } from './racket.js?v=1.29.28';
import { Athlete } from './athlete.js?v=1.29.28';
import { Opponent, AI_STYLES } from './ai.js?v=1.29.28';
import { ShuttleView } from './shuttle.js?v=1.29.28';
import { RestView } from './restview.js?v=1.29.28';
import { Effects, fxPalette, fxTier, fxSig, SkidMarks, SpeedTrail, SkillAura } from './effects.js?v=1.29.28';
import { Input } from './input.js?v=1.29.28';
import { SwipeTrail } from './swipetrail.js?v=1.29.28';
import { Match, LINE, faultLabel, SERVE_HEIGHT_MAX } from './rules.js?v=1.29.28';
import { sfx } from './audio.js?v=1.29.28';
import { solveShot, simulate, advance, settleShot, makeShuttle, netTopAt, setTempo } from './physics.js?v=1.29.28';
import { UI, gradeOf, recommendDiff, toast, partIconImg } from './ui.js?v=1.29.28';
import { SHOT, shotZone, classifyShot, swipePower, fakeLabel, detectDeception } from './shotmap.js?v=1.29.28';
import { OnlineNet } from './online.js?v=1.29.28';
import { racketSpecText, renderShareCard } from './card.js?v=1.29.28';
import { RacketViewer } from './viewer.js?v=1.29.28';

const APP_VER = '1.29.28';
/* v1.29.24 — 서브 스윙 임팩트 프레임까지의 시간(초). 스윙 hitP 도달 시각과 발사 시각을 맞춥니다 */
const SERVE_IMPACT_S = 0.07;
/* v1.29.24 — 🌐 결과·공유 카드 날짜/공유 문구도 영문 모드에 맞춥니다 */
const cardDateStr = () => new Date().toLocaleDateString((window.I18N && window.I18N.getLang && window.I18N.getLang() === 'en') ? 'en-US' : 'ko-KR');
const cardTr = (s) => { try { return (window.I18N && window.I18N.getLang && window.I18N.getLang() === 'en') ? window.I18N.translateText(s) : s; } catch (e) { return s; } };
/* v1.28.76 — 시우·하린 2톱 기본 승격: 캐릭터는 시우(siwoo)·하린(harin) 2종뿐입니다.
 *  절차형 Athlete 몸은 네트워크/오프라인/VRM 로드 실패 시의 숨김 폴백 전용(선택창 비노출).
 *  구 저장/외부 호출 호환: 'm' → 시우 · 'f' → 하린 */
const AVATAR_IDS = ['siwoo', 'harin'];
const isVrmAvatar = (id) => id === 'siwoo' || id === 'harin';
const normalizeAvatarId = (id) => ((id === 'harin' || id === 'f') ? 'harin' : 'siwoo');
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
/* v1.26.1 — 카메라·시선 배율의 계단 현상(하이클리어 때 뚝 끊김)을 없애는 부드러운 경계 */
const smoothstep = (e0, e1, x) => { const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
/* v1.28.57 — 난이도 4칸 삭제: 훈련장/도전/승급전은 지정된 난이도, 랭크전은 내 트로피 조에 맞춘 자동 AI */
const activeDiff = () => {
  if (G.training && G.training.aiDiff) return DIFF[G.training.aiDiff] || DIFF.mid;
  if (G.rival && G.rival.diffObj) return G.rival.diffObj;   /* v1.28.91 — 보스 전용 난이도(치트 없는 파라미터 조정) */
  if (G.rival && G.rival.diff) return DIFF[G.rival.diff] || DIFF.mid;
  if (save.settings.diff && DIFF[save.settings.diff]) return DIFF[save.settings.diff];
  return autoDiff(save.trophy || 0);
};
/* v1.28.66 — 1인칭 넓은 화각(사용자: 사이드라인과 높은 공이 더 잘 보이게):
 *  가로 64→72° · 세로 74→76°. 피치 고정(-0.15)과 함께 써도 어지럽지 않은 선에서
 *  390×844 실측으로 양 사이드라인·코트 뒤쪽·높은 클리어가 화면 안에 들어오는 값을 고릅니다. */
const fov1p = () => (window.innerWidth > window.innerHeight ? 72 : 76);

/* ---------------- 렌더러 · 씬 ---------------- */
const canvas = document.getElementById('scene');
const QS = new URLSearchParams(location.search);
const PERF = QS.has('perf');
const TESTMODE = QS.has('test');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !PERF, powerPreference: 'high-performance', preserveDrawingBuffer: TESTMODE });
/* v1.28.83 — 부팅 멈춤 수정: 프로덕션(TESTMODE 아님)에서는 three 의 셰이더 에러 검사(gl.getShaderInfoLog/getProgramInfoLog 동기 호출)를 끕니다.
 *  소프트웨어 GL(SwiftShader)·저가 GPU 드라이버에서 이 호출이 셰이더 컴파일 완료까지 메인 스레드를 수십 초 블로킹했습니다(원격 브라우저 3초 무응답의 원인). */
if (!TESTMODE) { try { renderer.debug.checkShaderErrors = false; } catch (e) { /* 무시 */ } }
/* v1.28.91 — 3D 화질: 인게임 기본 픽셀비 상한 1.75(보통·안전) · 설정 '그래픽 화질'에서 보통 1.75 / 선명 2.0(고화질) / 최고 2.25
 *  · ★ Galaxy A25 WebGL 컨텍스트 크래시(흰 화면) 대응: 기본 1.75 로 GPU 메모리 여유를 남기고 고화질은 사용자가 선택
 *  · 하드웨어 DPR 이 상한보다 낮으면 기기 DPR 그대로(Math.min) — 과확대 없음
 *  · 로비(3D 모드)·가방 히어로는 기존 고화질 상한 2.5 유지
 *  v1.28.76 — Galaxy A25 초반 렉 완화: 모바일 픽셀비 상한 2.0 → 1.75 · v1.28.91 — 기본 2.0 복귀 + 그래픽 옵션 */
const GFX_DPR = { normal: 1.75, sharp: 2.0, max: 2.25 };
const gfxQualityKey = () => ((save && save.settings && GFX_DPR[save.settings.gfxQuality]) ? save.settings.gfxQuality : 'normal');
const gfxDprCap = () => GFX_DPR[gfxQualityKey()];
const DPR_LOBBY_CAP = 2.5;
let DPR_LOBBY_ON = false;
const dprCap = () => (PERF ? 1 : Math.min(window.devicePixelRatio || 1, DPR_LOBBY_ON ? DPR_LOBBY_CAP : gfxDprCap()));
renderer.setPixelRatio(dprCap());   // v1.28.91 — 셰이더 컴파일·첫 프레임 전에 선택한 화질 상한(기본 2.0) 적용
renderer.shadowMap.enabled = !PERF;
/* v1.26.1 — PCFSoft → PCF: 모바일에서 그림자 필터 비용을 절반 이하로 */
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.28;   // v1.28.91 — 전체 화사한 밝기 업: 1.20→1.28(+7%) · 흰 라인 대비 ≥3.0:1 유지
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xe6f3fb);
/* v1.28.91 — 로비 한정 얇은 림 라이트(머리카락·어깨 뒤 은은한 시안/화이트 테두리) — 드로우콜 0.
 *  ※ light 개수(visible)를 토글하면 셰이더 재컴파일이 일어나므로 항상 visible 로 두고 강도(intensity)만 바꿉니다. */
/* v1.28.91 — 로비 화사함: 카메라 쪽(로비 선수 정면 = world -Z)에서 얼굴·후드를 밝히는 소프트 필(L) + 오른쪽 뒤 림(R) */
const lobbyRimL = new THREE.DirectionalLight(0xfff6e6, 0);
lobbyRimL.position.set(-2.2, 2.5, -4.6);
const lobbyRimR = new THREE.DirectionalLight(0xcfeaff, 0);
lobbyRimR.position.set(2.6, 2.4, 1.8);
scene.add(lobbyRimL); scene.add(lobbyRimR);
let _lobbyRimOn = false;
function setLobbyRim(on) {
  on = !!on;
  if (on === _lobbyRimOn) return;
  _lobbyRimOn = on;
  lobbyRimL.intensity = on ? 0.95 : 0; lobbyRimR.intensity = on ? 0.80 : 0;
}
function setLobbyDpr(on) {
  on = !!on;
  if (on === DPR_LOBBY_ON) return;
  DPR_LOBBY_ON = on;
  if (TESTMODE || PERF) return;
  const v = dprCap();
  DPR_BASE = v; dprNow = v;
  if (typeof resetAdaptive === 'function') resetAdaptive();
  renderer.setPixelRatio(v); G.dpr = v;
  renderer.setSize(window.innerWidth, window.innerHeight, false);
}
scene.fog = new THREE.FogExp2(0xe4f1fa, 0.0034);
const camera = new THREE.PerspectiveCamera(62, window.innerWidth / window.innerHeight, 0.05, 90);
scene.add(camera);

const gym = buildGym(scene, renderer);
/* v1.28.91 — 투명 · 양면(DoubleSide) 머티리얼 단일패스 고정(forceSinglePass=true).
 *  three.js 는 transparent+DoubleSide 머티리얼을 매 프레임 Back/Front 2패스로 나눠 그리며
 *  renderObject 안에서 material.needsUpdate=true 를 두 번 켭니다 → 다음 드로우콜마다
 *  getParameters(수백 필드 객체) + getProgramCacheKey(배열.join) 를 새로 할당 = 모바일 GC 스파이크의 주범.
 *  단일패스(DoubleSide 한 번)는 같은 프래그먼트를 한 드로우콜로 그려 화면은 사실상 동일하고
 *  프레임당 할당과 드로우콜이 모두 줄어듭니다. */
/* ============================================================
 * v1.28.91 — 🚨 WebGL 컨텍스트 크래시(흰 화면 + 😵) 안전망
 *   · Galaxy A25: 가방 3D 히어로/뷰어 등 보조 렌더러가 남아 컨텍스트가 쌓이면 메인 컨텍스트가 죽습니다.
 *   · ① 보조 렌더러는 닫을 때 forceContextLoss() 로 즉시 반납(viewer.releaseAll) · 시합 진입 전 무조건 정리
 *   · ② 메인 캔버스 webglcontextlost → preventDefault + 안내 배너("그래픽을 다시 불러오는 중이에요…" / [다시 시작])
 *   · ③ webglcontextrestored → 머티리얼·텍스처 needsUpdate 재바인딩 후 자동 복귀
 * ============================================================ */
let _glLostCount = 0, _glLostAt = 0, _glRestoredAt = 0, _glRepaintN = 0;
function _refreshAfterContextRestore(root) {
  try {
    root.traverse((o) => {
      const m = o.material;
      if (m) {
        const ms = Array.isArray(m) ? m : [m];
        for (let i = 0; i < ms.length; i++) {
          const mm = ms[i];
          if (!mm) continue;
          if (mm.needsUpdate !== undefined) mm.needsUpdate = true;
          for (const k in mm) { const t = mm[k]; if (t && t.isTexture && t.needsUpdate !== undefined) t.needsUpdate = true; }
        }
      }
      if (o.isSkinnedMesh && o.skeleton && o.skeleton.boneTexture) o.skeleton.boneTexture.needsUpdate = true;
      if (o.isInstancedMesh && o.instanceMatrix) o.instanceMatrix.needsUpdate = true;
    });
  } catch (e) { /* 무시 */ }
}
function _onGlLost(e) {
  try { if (e && e.preventDefault) e.preventDefault(); } catch (e2) { /* 무시 */ }
  _glLostCount += 1; _glLostAt = performance.now();
  G.glLost = true;
  try { ui.showGlLost(true); } catch (err) { /* 무시 */ }
  try { console.warn('[gl] context lost — 자동 복구 대기', _glLostCount); } catch (err) { /* 무시 */ }
}
function _onGlRestored() {
  _glRestoredAt = performance.now();
  G.glLost = false;
  /* v1.28.91 — 🚨 검은 코트·하늘·하린 의상 근본 수정: GPU 컨텍스트가 끊겼다 복구되면 Chrome 이
   *  가속 2D 캔버스의 내용을 비워 버려, 빈 캔버스가 그대로 텍스처로 재업로드됩니다.
   *  → 복구 직후 모든 캔버스 텍스처(코트 매트·하늘·관중석·점수판·유니폼·VRM 재채색·이펙트)를 다시 그립니다. */
  let rp = 0;
  try { rp += repaintCanvasTextures(); } catch (err) { /* 무시 */ }
  try { if (vrmModRef && vrmModRef.repaintVrmCanvasTextures) rp += vrmModRef.repaintVrmCanvasTextures(); } catch (err) { /* 무시 */ }
  _glRepaintN = rp;
  try { _refreshAfterContextRestore(scene); } catch (err) { /* 무시 */ }
  try { renderer.shadowMap.needsUpdate = true; renderer.setPixelRatio(dprNow); } catch (err) { /* 무시 */ }
  try { ui.showGlLost(false); } catch (err) { /* 무시 */ }
  try { toast('그래픽을 다시 불러왔어요'); } catch (err) { /* 무시 */ }
}
try {
  canvas.addEventListener('webglcontextlost', _onGlLost, false);
  canvas.addEventListener('webglcontextrestored', _onGlRestored, false);
} catch (e) { /* 무시 */ }
function glState() {
  let ctxLost = false;
  try { const gl = renderer.getContext && renderer.getContext(); ctxLost = !!(gl && gl.isContextLost && gl.isContextLost()); } catch (e) { /* 무시 */ }
  return { glLost: !!G.glLost, ctxLost, lostCount: _glLostCount, lostAt: Math.round(_glLostAt), restoredAt: Math.round(_glRestoredAt), repaintN: _glRepaintN, repaint: (function () { try { return Object.assign({}, canvasRepaintState(), { count: canvasRepaintCount() }); } catch (e) { return null; } })(), ui: (function () { try { return ui.glLostState(); } catch (e) { return null; } })(), activeHelper: (function () { try { return viewer ? { open: !!viewer.open, inline: !!(viewer.inline), charInline: !!(viewer.charInline) } : null; } catch (e) { return null; } })() };
}

const _spStats = { forced: 0, passes: 0 };
function sweepForceSinglePass(root) {
  let forced = 0;
  const walk = (o) => {
    const m = o.material;
    if (m) {
      const ms = Array.isArray(m) ? m : [m];
      for (let i = 0; i < ms.length; i++) {
        const mm = ms[i];
        if (mm && mm.transparent === true && mm.side === THREE.DoubleSide && mm.forceSinglePass !== true) {
          mm.forceSinglePass = true; forced++;
        }
      }
    }
    const ch = o.children;
    for (let i = 0; i < ch.length; i++) walk(ch[i]);
  };
  if (root) walk(root);
  _spStats.forced += forced; _spStats.passes += 1;
  return forced;
}
/* v1.28.2 — 정적 배경(관중석·벽·구조물)을 머티리얼별로 병합해 드로우콜을 줄입니다(모바일 CPU 절감). */
const _mergeOff = /[?&]nomerge=1/.test(location.search);
const _mergedCount = _mergeOff ? 0 : mergeStaticScene(gym.root);
const fx = new Effects(scene, camera);
const _dustV = new THREE.Vector3();   // v1.15 — 발밑 먼지 좌표 재사용 버퍼
const skid = new SkidMarks(scene, 12);
/* v1.15 — 스피드 업그레이드가 경기 중에 눈에 보이는 대시 잔상 */
const speedTrail = new SpeedTrail(scene, 9);
/* v1.28 — 액티브 스킬 시전(충전)·발동 오라 (플레이어 / 상대) */
const skillAuraMe = new SkillAura(scene);
const skillAuraOpp = new SkillAura(scene);

/* ---------------- 엔티티 ---------------- */
let rig = new RacketRig(camera, racket(), save.settings.leftHand);
const trail = new RacketTrail(scene, '#e9fbff');
/* v1.28.57 — 3인칭 스윙 리본 트레일: 라켓 헤드 궤적을 스킨 시그니처 색의 가늘고 날카로운 빛 리본으로 남깁니다 */
const trail3 = new RacketTrail(scene, '#c6f24e');
trail3.maxAge = 0.17;
trail3.widthScale = 0.74;
/* v1.20 — 셔틀콕 시인성: 좁은 화면(320px)에서는 콕을 12% 키워 보이게 합니다 */
const shScale = () => (typeof window !== 'undefined' && window.innerWidth < 370 ? 1.50 : 1.36);
const shuttleView = new ShuttleView(scene);
const restView = new RestView(camera);

const playerBody = new Athlete({
  kit: { shirt: 0x18a4f0, shorts: 0x1a2d5a, accent: 0xb4f034, shoe: 0xf4f8ff, hair: 0x24262b },
  /* v1.28.57 — 내 캐릭터 성별(저장값 playerGender) · 여자면 네이비+민트 키트·스커트·포니테일 */
  /* v1.28.76 — save.avatar('siwoo'|'harin') 기준: 하린은 여자, 시우는 남자 기본 몸(폴백용) */
  gender: (avatarId() === 'harin') ? 'female' : 'male',
  femaleKit: true,
  racket: racket(),
  onFootstep: (v) => sfx.footstep(v * 0.8),
});
playerBody.root.position.set(0, 0, -2.6);
scene.add(playerBody.root);

/* v1.28.76 — VRM 아바타 상태(기본 캐릭터 시우 + 하린).
 *  기본 캐릭터가 시우로 승격되어 부팅 직후 1회 시우 VRM 을 불러옵니다.
 *  네트워크/오프라인/VRM 로드 실패 시에만 내부적으로 기존 절차형 Athlete 가 조용히 폴백(선택창 UI 비노출). */
let vrmCtl = null;
let vrmModP = null;
let vrmModRef = null;
let vrmLoadSeq = 0;
let vrmLoadP = null;
let vrmLoadId = null;
let vrmStatus = 'idle';   // idle | loading | ready | error
let vrmError = '';
let vrmWarmInfo = null;   // v1.28.76 — VRM 텍스처 GPU 업로드 분산 결과(검증용)

/* v1.28.76 — AI 상대 라이벌 VRM 상태: 내가 시우→AI 하린 / 하린→AI 시우(반대 모델 재사용 · 추가 에셋 0바이트)
 *  상의 크림슨(#d93b44) · 하의/신발 다크 차콜 틴트로 네트 건너편에 세웁니다. 기본 m·f 는 VRM 요청 0건. */
let rivalVrmCtl = null;
let rivalVrmId = null;
let rivalVrmStatus = 'idle';   // idle | loading | ready | error
let rivalVrmError = '';
let rivalVrmSeq = 0;
let rivalVrmWarmInfo = null;
const RIVAL_RACKET = { body: 'aero', frame: 'carbon', string: 'white', grip: 'black', stencil: 'none', charm: 'none', effect: 'none' };

const opponent = new Opponent(scene, { style: save.settings.style || 'attacker', racket: RIVAL_RACKET });

/* v1.15 — 급수 오라: 승급할수록 발밑 링 색과 밝기가 바뀝니다(경기 중 눈에 보이는 승급 보상) */
const rankRing = new THREE.Mesh(
  new THREE.RingGeometry(0.38, 0.52, 40),
  new THREE.MeshBasicMaterial({ color: 0x9aa6b0, transparent: true, opacity: 0.14, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })
);
rankRing.rotation.x = -Math.PI / 2;
rankRing.position.y = 0.022;
rankRing.visible = false;
rankRing.renderOrder = 2;
scene.add(rankRing);
/* v1.28.91 — 🔥 보스 아우라: 보스 매치에서 상대 발밑에 보스 포인트 컬러 링이 맥동합니다 */
const bossAura = new THREE.Mesh(
  new THREE.RingGeometry(0.46, 0.86, 44),
  new THREE.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })
);
bossAura.rotation.x = -Math.PI / 2;
bossAura.position.y = 0.028;
bossAura.visible = false;
bossAura.renderOrder = 2;
scene.add(bossAura);

/* v1.28.19 — 훈련장 6구질 3D 피딩 머신 (코트 반대편에서 선택 구질만 반복 발사) */
const machine = (() => {
  const g = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0x1b2a33, roughness: 0.55, metalness: 0.45 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.46, 0.54), bodyMat); body.position.y = 0.62; g.add(body);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.25, 0.14, 18), new THREE.MeshStandardMaterial({ color: 0x2e4a5a, roughness: 0.4, metalness: 0.5 }));
  cap.position.y = 0.92; g.add(cap);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.15, 0.56, 16), new THREE.MeshStandardMaterial({ color: 0x3a6a7c, roughness: 0.35, metalness: 0.5 }));
  tube.rotation.x = Math.PI / 2.35; tube.position.set(0, 1.14, -0.22); g.add(tube);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.032, 10, 24), new THREE.MeshStandardMaterial({ color: 0xc6f24e, emissive: 0x9be04a, emissiveIntensity: 0.8, roughness: 0.3 }));
  ring.position.set(0, 1.32, -0.45); ring.rotation.x = -0.72; g.add(ring);
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x0d161c, roughness: 0.8 });
  for (let i = 0; i < 4; i++) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.07, 14), wheelMat);
    w.rotation.z = Math.PI / 2; w.position.set(i < 2 ? -0.32 : 0.32, 0.11, i % 2 ? -0.17 : 0.17); g.add(w);
  }
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.055, 12, 10), new THREE.MeshStandardMaterial({ color: 0xffd24a, emissive: 0xffb020, emissiveIntensity: 1.2 }));
  lamp.position.set(0, 1.02, 0.29); g.add(lamp);
  g.position.set(0, 0, 4.6);
  g.visible = false;
  scene.add(g);
  return { group: g, tube, ring, lamp };
})();

const input = new Input(canvas, { stick: document.getElementById('stick'), knob: document.getElementById('stick-knob') });
/* 손가락 스와이프 잔상 선 + 방향 화살표 + 구질 배지 (v1.14.0) */
const swipeTrail = new SwipeTrail(document.getElementById('swipe-trail-canvas'), document.getElementById('swipe-badge'));

/* ---------------- 게임 상태 ---------------- */
const P = {
  x: 0, z: -2.6, vx: 0, vz: 0,
  stamina: 100, maxStamina: 100,
  speedNow: 0, swingT: 0, pending: null, swingCool: 0,
  bobPhase: 0, fatigue: 0, breathe: 0, lunge: 0, bodyJump: 0, bjT: 0, bjH: 0, recoverT: 0,
  // --- v1.6 점프 · 슬라이딩 ---
  jy: 0, jvy: 0, air: false, jumpCd: 0, land: 0, landT: -1, landImpact: 0, jumps: 0, lastJumpAt: -9,
  slide: null, slideCd: 0, slidePose: 0, slideLead: 1, slideN: 0, slideT: 0,
  // --- v1.7 의도 기반 슬라이딩 · 입력 스무딩 ---
  stickMag: 0, fullPush: 0, flickAt: 0, smx: 0, smz: 0,
  slideIntent: 0, slideIdleViolations: 0, slideInputMag: 0,
};
const G = {
  phase: 'menu',
  view: '3p',
  match: null,
  sh: makeShuttle(),
  rally: 0,
  incoming: null,
  lastHit: null,
  pointTimer: 0,
  pause: false,
  stats: null,
  timeScale: 1,
  shake: 0,
  kick: 0,
  punch: 0,
  lungeT: 0,
  camPos: new THREE.Vector3(),
  camLook: new THREE.Vector3(),
  matchStats: null,
  guide: { x: 0, z: 0, on: false, in: true },
  combo: 0,
  comboBest: 0,
  openSpace: 0,
  openSide: 0,
  interval: false,
  rallyTime: 0,
  menuT: 0,
  serveDelay: 0,
  servePend: null,
  bounceT: 0,
  lastCallout: '',
  hist: [],
  busy: false,
  rival: null,
  fever: 0,
  feverArmed: false,
  feverDecay: 0,
  techArmed: null,
  techCd: 0,
  bodyYaw: 0,
  comboTier: 0,
  online: null,
  /* v1.28 — 액티브 스킬 상태 (startMatch 에서 초기화) */
  skill: null,
  shFx: null,
  /* v1.28.19 — 콤보 버프 · 훈련장 발사기 */
  comboBuff: 0,
  feeder: null,
  /* v1.28.19 — 시속 전광판 · 인생 스매시 리플레이 · 실전 전술 챌린지 */
  replay: null,
  replayPending: null,
  rallyTrack: null,
  lastAiShotType: null,
  /* v1.28.69 — 로비 라이브 3D 배경(궤도 패닝) · 스킨 속성 패시브 상태 */
  lobbyT: 0, lobbyPaused: false, lobbyFrames: 0, lobbyRenders: 0, lobbySkin: 'gym',
  lobbyCam: { x: 0, y: 3.6, z: -11, lx: 0, ly: 1.2, lz: 0, yaw: 0, dist: 11 },
  skinId: '', skinPass: null,
  smashStreak: 0, iceSlowT: 0, defStepT: 0, passiveProc: { fire: 0, ice: 0, thunder: 0, water: 0, wind: 0, hidden: 0 },
};

/* 게임 시간 · 예약 작업 (브라우저 타이머 대신 프레임 기반 — 일시정지/재시작에 안전) */
G.now = 0;
G.timers = [];
function after(sec, fn) { G.timers.push({ t: sec, fn }); }
function runTimers(dt) {
  // 실행 중에 타이머가 추가/해제(clearTimers)돼도 안전하게 — 목록을 복사해 돌립니다
  const list = G.timers.slice();
  for (const tm of list) {
    const idx = G.timers.indexOf(tm);
    if (idx < 0) continue;                       // 이미 지워진 타이머(시합 종료 등)
    tm.t -= dt;
    if (tm.t <= 0) {
      G.timers.splice(idx, 1);
      try { tm.fn(); } catch (e) { console.error(e); }
    }
    if (!G.timers.length) break;
  }
}
function clearTimers() { G.timers.length = 0; }

/* v1.28.76 — 일반 랭크전 상대 트로피: 내 트로피 기준 ±60 범위(5단위 · 최소 0)에서 "매판" 결정론적으로 산출
 *  · G.matchNo(시합마다 +1)와 save.trophy 를 섞은 해시 → 같은 경기 중에는 값이 바뀌지 않고, 새 경기마다 자연스럽게 달라집니다
 *  · 예) 트로피 500 → 440~560 사이 5단위 값 · 승급 도전전/하위 조 친선/라이벌전은 기존 태그 기준값 유지 */
function matchOpponentTrophy() {
  const my = Math.max(0, Math.round(save.trophy || 0));
  const no = Math.max(1, G.matchNo | 0);
  const key = my + ':' + no;
  if (G.oppTrophy && G.oppTrophy.key === key) return G.oppTrophy.value;
  let h = (Math.imul(no, 2654435761) ^ Math.imul(my + 17, 40503)) >>> 0;
  h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; h ^= h >>> 13; h = Math.imul(h, 3266489917) >>> 0; h ^= h >>> 16; h >>>= 0;
  const raw = my - 60 + (h % 25) * 5;
  const v = Math.max(0, Math.round(Math.max(0, raw) / 5) * 5);
  G.oppTrophy = { key, value: v };
  return v;
}

/* UI */
/* v1.28.70 — 📅 접속 출석 체크(하루 1회 · KST)를 UI 생성 전에! 로비 출석 스트립이 첫 화면부터 바로 맞게 */
attendanceTick();
const ui = new UI({
  sfx,
  startMatch,
  startRival,
  startPromo,
  rematch,
  fever: feverTap,
  tech: techTap,
  skill: skillTap,
  emote: () => emoteTap(),
  victorySkip: () => finishVictory(true),
  diffKey: () => activeDiff().key,
  diffInfo: () => activeDiff(),
  leaguePromoReady: () => promoReady(),
  startLeaguePromo: () => startLeaguePromo(),
  startBossRematch: (slot) => startBossRematch(slot),
  /* v1.28.91 — ⚡ 3~5초 매칭 큐 · 로비 화면 모드 · 첫 90초 온보딩 */
  queueQuickMatch: (o) => queueQuickMatch(o),
  onLobbyModeChange: (m) => onLobbyModeChange(m),
  onboardSkip: () => onboardSkip(),
  onboardBagTap: () => onboardBagTap(),
  onboardBagTab: (nt) => onboardBagTab(nt),
  onboardChestTap: (i) => onboardChestTap(i),
  onGfxQualityChange: (key) => applyGfxQuality(key),
  onPieceEquipped: (pid, r) => onPieceEquipped(pid, r),
  onChestRewardClosed: () => onboardAfterChest(),
  nextBossChest: () => takeBossChestReward(),   /* v1.29.28 — 🎁 보스 승리 보상 상자 연속 자동 개봉 */
  startChallenge: (i) => startChallenge(i),
  styleKey: () => (G.rival && G.rival.style) || save.settings.style,
  /* v1.28.83 — 내 닉네임 변경(로비 프로필 모달): 저장·영구 유지 + 즉시 반영
   *  · 닉네임은 save.profile.nick(courtsmash.save.v1) 에 저장 · 비우면 기본 표시(시우/하린/나)
   *  · 1:1 대전 중이면 상대 화면 페이로드(hello/announce)에 새 닉네임을 즉시 전파 */
  nick: () => save.profile.nick || '',
  playerName: () => _playerDisplayName(),   /* v1.29.28 — 보스 VS 대기 화면 '내 선수' 이름 */
  setNick: (n) => {
    const v = String(n == null ? '' : n).replace(/\s+/g, ' ').trim().slice(0, 10);
    save.profile.nick = v;
    persist();
    return v;
  },
  onNickChange: (n) => {
    try {
      if (typeof online !== 'undefined' && online) {
        if (online.el && online.el.nick) online.el.nick.value = n || '';
        if (online.el && online.el.meName) online.el.meName.textContent = n || '나';
        if (online.room) online.room.announce(n || '', online.game.racketCfg());
        if (online.recheckNick) online.recheckNick();
      }
    } catch (e) { /* 무시 */ }
    return true;
  },
  opponentName: () => (isOnline() ? G.online.peerNick : (G.rival ? ((G.rival.boss && G.rival.boss.who) ? G.rival.boss.who : G.rival.name) : 'AI')),
  /* v1.29.27 — 👑 보스 5인방 고유 초상화(assets/boss_*.webp) · 이름(예린/아영/유키/세아/선우) — 점수판·도전 시트·인트로 공용 */
  bossPhoto: () => ((G.rival && G.rival.boss && G.rival.boss.photo) ? G.rival.boss.photo : null),
  bossWho: () => ((G.rival && G.rival.boss) ? (G.rival.boss.who || '') : ''),
  bossLabel: () => ((G.rival && G.rival.boss) ? bossLabel(G.rival.boss) : ''),
  /* v1.28.91 — 🔥 보스 매치 태그(VS 점수판 라벨) */
  bossTag: () => ((G.rival && G.rival.boss) ? ((G.rival.final ? '🏆 최종 BOSS · ' : '🔥 BOSS · ') + (G.rival.boss.tag || '')) : null),
  /* v1.28.76 — VS 점수판 상대 트로피(🏆): 라이벌·급수 도전 태그의 조, 일반 랭크전은 내 트로피 ±60 범위(매판 결정론). 온라인은 미표시(null)
   *  수정 전(v1.28.67)에는 일반 시합에서 save.settings.diff('rookie' 고정)를 보고 120 을 반환해
   *  내 트로피가 500 이어도 상대가 120 으로 혔습니다. */
  opponentTrophy: () => {
    if (isOnline()) return null;
    const r = G.rival;
    if (r && r.tag) {
      const tag = String(r.tag);
      for (const [k, v] of [['체전급', 1450], ['자강조', 1450], ['B~A조', 850], ['A조', 1050], ['B조', 850], ['C조', 420], ['D조', 120]]) {
        if (tag.indexOf(k) >= 0) return v;
      }
    }
    return matchOpponentTrophy();
  },
  pause: (on) => setPause(on),
  quitToMenu,
  serve,
  jump,
  applyRacket,
  onHandChange: () => { rig.setLeftHand(save.settings.leftHand); },
  onStatsChanged: () => { syncStats(); },
  isOnlineMatch: () => isOnline(),
  toMenu: () => { ui.hideResult(); ui.showTrainEnd(false); quitToMenu(); },
  setCourtSkin: (id) => applyCourtSkinPersist(id),
  courtSkin: () => (gym && gym.skin ? gym.skin() : 'gym'),
  /* v1.28.57 — 🎒 가방 상단 남/여 토글: 저장(playerGender) + 3인치 캐릭터 즉시 전환 */
  setGender: (g) => applyGenderPersist(g),
  gender: () => (save.playerGender === 'female' ? 'female' : 'male'),
  /* v1.28.76 — 가방 캐릭터 4종(남자·여자·시우·하린) 선택 + 지연 로딩 VRM 상태 */
  setAvatar: (id, opt) => applyAvatarPersist(id, opt),
  avatar: () => avatarId(),
  vrmState: () => ({
    avatar: avatarId(), status: vrmStatus, error: vrmError, loaded: !!vrmCtl, loading: vrmStatus === 'loading',
    bodyVisible: playerBody.body.visible, rootVisible: playerBody.root.visible,
    ctl: vrmCtl ? vrmCtl.state() : null,
    warm: vrmWarmInfo,
    bootVrmDone: _bootVrmDone,
    /* v1.28.76 — AI 상대 라이벌 VRM 상태(반대 모델 · 크림슨 틴트) */
    rival: {
      want: currentRivalVrmWant(), id: rivalVrmId, status: rivalVrmStatus, error: rivalVrmError, loaded: !!rivalVrmCtl,
      attached: !!(rivalVrmCtl && rivalVrmCtl.attached), bodyVisible: opponent.athlete.body.visible, warm: rivalVrmWarmInfo,
      ctl: rivalVrmCtl ? rivalVrmCtl.state() : null,
      boss: !!(G.rival && G.rival.boss), bossSlot: (G.rival && G.rival.boss) ? (G.rival.bossSlot | 0) : -1,
      bossWho: (G.rival && G.rival.boss) ? (G.rival.boss.who || '') : '', photo: (G.rival && G.rival.boss) ? (G.rival.boss.photo || '') : '',
    },
  }),
  trainingOpen: (key) => startTraining(key),
  feederOpen: (type) => startFeeder(type),
  /* v1.29.24 — 신규 설치 온보딩·첫 튜토리얼 중 우회 차단 확인용 */
  onboardBlocked: () => !!onboard || !!(G.tutorial && G.tutorial.forced),
  trainingEnd: (why) => finishTraining(why || 'quit'),
  /* v1.28.62 — 실전 튜토리얼 · 관리자 모드 */
  tutorialStart: (from) => startTutorial(from || 'menu'),
  tutorialSkip: () => { if (G.tutorial && !G.tutorial.done) return finishTutorial('skip'); return onboardSkip(); },
  tutorialDoneOk: () => { ui.showTutEnd(false); quitToMenu(); },
  adminUnlocked: () => !!(save.flags && save.flags.adminUnlocked),
  adminGrant: (kind) => adminGrant(kind),
  adminAuthOk: () => setAdminUnlocked(),
  trainingAgain: () => {
    const last = (save.training && save.training.last) || null;
    ui.showTrainEnd(false); ui.showFeederEnd(false);
    if (last && last.feeder) startFeeder(last.type);
    else startTraining(last ? last.key : 'rookie');
  },
  /* v1.28.19 — 인생 스매시 리플레이 · 9:16 공유 카드 · 전술 챌린지 */
  replayBest: () => playBestSmashReplay(),
  skipReplay: () => skipReplay(),
  openShareCard: () => openShareCard(),
  challengeState: () => challengeState(),
  startTacticChallenge: () => { ui.closeTacticSheet(); ui.hideResult(); startMatch(null); return true; },
  claimTacticKey: () => claimTacticKey(),
  resetData: () => resetGameData(),
});

/* v1.28.52 — 고퀄 3D 라켓 360° 뷰어 (상자에서 새 스킨을 뽑았거나 가방에서 라켓을 누르면 엽니다).
 *  뷰어가 열려 있는 동안에만 자체 rAF 를 돌리고, 경기장 캔버스는 잠시 숨깁니다. */
const viewer = new RacketViewer({
  onEquip: (id) => {
    if (!equipSkin(id)) return false;
    applyRacket();
    ui.refreshMenu();
    try { sfx.buy(); } catch (e) { /* 무시 */ }
    toast((skinById(id) || {}).name + ' 스킨을 장착했어요');
    return true;
  },
  onClose: () => { if (ui.menuTab === 'bag') ui.renderBag(); },
});
ui.game.viewer = viewer;
ui.viewer = viewer;

/* ---------------- 1:1 온라인 대전 연결 (v1.5) ---------------- */
const isOnline = () => !!(G.online && G.online.active);

const online = new OnlineNet({
  nick: () => save.profile.nick || '',
  setNick: (n) => { save.profile.nick = n; persist(); },
  /* v1.28.83 — 1:1 로비 닉네임도 프로필 모달과 같은 검증(예약어·이력·금칙어)을 거칩니다 */
  validateNick: (n) => (ui && ui.validateNick ? ui.validateNick(n) : { ok: true, value: String(n == null ? '' : n).trim(), msg: '' }),
  rememberNick: (n) => (ui && ui.rememberNick ? ui.rememberNick(n) : false),
  rememberPeerNick: (n) => (ui && ui.rememberPeerNick ? ui.rememberPeerNick(n) : false),
  racketCfg: () => racket(),
  racketLabel: () => racketSpecText(racket()),
  sfx: () => sfx.ui(),
  sfxPeer: () => sfx.ui(),
  /* v1.29.24 — 신규 설치 온보딩·첫 튜토리얼 중 1:1 로비 열기 차단 */
  onboardBlocked: () => !!onboard || !!(G.tutorial && G.tutorial.forced),
  sfxCount: () => sfx.ui(),
  sfxGo: () => { sfx.combo(2); ui.callout('시합 시작!', 'perfect', 760); },
  toast: (m) => toast(m),
  toMenu: () => quitToMenu(),
  startOnline: (cfg) => startOnline(cfg),
  peerPos: (s) => applyPeerPos(s),
  peerHit: (h) => applyPeerHit(h),
  peerSwing: (k) => applyPeerSwing(k),
  peerSkill: (s) => applyPeerSkill(s),
  peerEmote: (p) => applyPeerEmote(p),
  peerVictory: (p) => applyPeerVictory(p),
  applyPeerPoint: (p) => applyPeerPoint(p),
  applyPeerState: (p) => applyPeerState(p),
  peerLeftMatch: () => onPeerLeftMatch(),
  peerBack: () => onPeerBack(),
  avatarId: () => avatarId(),
  setPeerAvatar: (av) => setPeerAvatar(av),
  onlinePrewarm: (av) => onlinePrewarm(av),
  peerLand: (info) => {
    if (!G.online || G.online.role !== 'host') return;
    G.online.peerLand = { x: info.x, z: info.z, net: !!info.net, at: Date.now() };
  },
  onClock: (off, rtt) => {
    if (!G.online) return;
    G.online.clockOff = off;
    G.online.rtt = rtt;
  },
  sendFullState: (why) => sendFullState(why),
  /* v1.26.3 — 상대가 새 판을 시작했을 때: 내 옛 판을 결과 화면 없이 접습니다 */
  abandonRound: () => abandonRound(),
  phase: () => G.phase,
  hudOnline: (on) => { const h = document.getElementById('hud'); if (h) h.classList.toggle('online', !!on); },
  /* v1.28.69 — 20초 트로피 매칭 큐: 내 트로피 · 바로 AI 전환 */
  trophy: () => Math.round(save.trophy || 0),
  startAI: () => { ui.hideResult(); startMatch(null); return true; },
});

function syncStats() {
  const base = statFx(save.stats);
  /* v1.28.19 — 라켓 스킨 등급 보너스(이동·스매시·체력 · 능력치별 상한 +10%) 합산 */
  const rb = racketBonus();
  G.racketBonus = rb;
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과(장착과 무관 · 4/4 모은 스킨 등급별 누적)
   *   · 1:1 온라인 대전은 공정 캡 — 전투 스탯(스매시/이속/체력) 보유효과를 항목당 최대 +5%까지만 적용 */
  const coll = collectionState();
  const onlNow = isOnline();
  const cc = (k) => (onlNow ? Math.min(coll[k] || 0, COLLECTION_ONLINE_CAP) : (coll[k] || 0));
  const collApplied = { smash: cc('smash'), speed: cc('speed'), stamina: cc('stamina'), gold: coll.gold || 0, capped: onlNow };
  G.collection = coll;
  G.collectionApplied = collApplied;
  /* v1.28.69 — 장착 스킨의 속성 패시브 · 성장형 EXP/골드 보너스(가방·뷰어 표시와 같은 계산) */
  G.skinId = save.equippedSkin || '';
  G.skinPass = G.skinId ? skinPassive(G.skinId) : null;
  G.skinStats = G.skinId ? skinStatBonus(G.skinId) : null;
  G.stats = Object.assign({}, base, {
    moveSpeed: base.moveSpeed * (1 + rb.speed + collApplied.speed),
    smashSpeed: base.smashSpeed * (1 + rb.smash + collApplied.smash),
    staminaMax: base.staminaMax * (1 + rb.stamina + collApplied.stamina),
  });
  P.maxStamina = G.stats.staminaMax;
  if (!P.stamina || P.stamina > P.maxStamina) P.stamina = P.maxStamina;
  // v1.15 — 업그레이드가 경기 중에 '눈에 보이게': 스피드→대시 잔상, 파워→임팩트 충격파
  const lv = (k) => Math.max(STAT.BASE, Math.min(STAT.MAX, (save.stats && save.stats[k]) || STAT.BASE));
  G.stepK = (lv('speed') - STAT.BASE) / (STAT.MAX - STAT.BASE);
  G.powerK = 1 + (lv('power') - STAT.BASE) * 0.028;      // 1.00 ~ 1.42
  G.stamK = (lv('stamina') - STAT.BASE) / (STAT.MAX - STAT.BASE);
  ui.setChips();
}

/* ============================================================
 * v1.28.69 — 스킨 속성 패시브 (조건부·소폭 · 밸런스 유지)
 *   fire 연속 스매시 구속 +2%(최대 +6%) · ice 강한 샷 상대 -5%(0.5초) · thunder PERFECT 쿨 -0.4초
 *   water 8타+ 랠리 체력 소모 -10% · wind 수비 첫 스텝 +7%(0.4초) · hidden 듀스·매치포인트 전 능력치 +5%
 * ============================================================ */
function skinTheme() { return G.skinPass ? G.skinPass.theme : ''; }
function atPressure() {
  if (!G.match || G.training) return false;
  try { const s = G.match.situation(); return !!(s && (s.deuce || s.atPoint)); } catch (e) { return false; }
}
function pressureK() {
  if (skinTheme() !== 'hidden') return 1;
  return atPressure() ? 1.05 : 1;
}
function oppSlowK() {
  const th = skinTheme();
  let k = 0;
  if (th === 'fire') k = Math.max(k, Math.min(0.06, 0.02 * (G.smashStreak || 0)));
  if (th === 'ice' && G.iceSlowT > 0) k = Math.max(k, 0.05);
  return Math.min(0.06, k);
}
function waterDrainK() { return (skinTheme() === 'water' && (G.rallyShots || 0) >= 8) ? 0.9 : 1; }
function windSpeedK() {
  if (skinTheme() !== 'wind') return 1;
  return (P.defendTarget > 0.22 && (G.defStepT || 0) <= 0.4) ? 1.07 : 1;
}

/* 첫 진입 마이그레이션 */
(function initMigration() {
  // v1.7 — 기본 시점을 안정적인 3인칭 코트 뷰로 바꿉니다(기존 저장본도 한 번만 적용)
  if (!save.flags.v17cam) {
    save.flags.v17cam = true;
    save.settings.view3p = true;
    persist();
  }
  if (save.flags && save.flags.diffMigrated) {
    save.flags.diffMigrated = false;
    persist();
    setTimeout(() => toast('조작 방향을 고치고 난이도를 초보로 맞춰 뒀어요'), 1100);
  }
  /* v1.29.24 — 구버전 ✨ 스킨 파편 → 일반(n) 등급 파편 1:1 이전을 저장본에 즉시 반영(재진입 중복 변환 0) */
  if (save.flags && save.flags.shardsMigrated) {
    save.flags.shardsMigrated = false;
    persist();
  }
})();

function applyRacket() {
  // v1.8 — 진화 단계는 외형 파츠(장착 스킨 포함) 위에 얹히기만 합니다(파츠는 그대로)
  const cfg = Object.assign(racket(), { evo: save.evo | 0 });
  rig.setConfig(cfg);
  rig.setLeftHand(save.settings.leftHand);
  playerBody.setRacket(cfg);
  if (vrmCtl) { try { vrmCtl.setRacket(cfg); } catch (e) { /* VRM 라켓 갱신 실패는 무시 */ } }
  const pal = fxPalette(cfg.effect);
  const st = evoStage(cfg.evo);
  trail.setColor(cfg.evo ? new THREE.Color(pal.ring).lerp(new THREE.Color(st.color), 0.4).getStyle() : pal.ring);
  // v1.15 — 진화·급수가 오르면 스윙 궤적(잔상)이 굵고 길게 남습니다
  const tier = (save.promo && save.promo.tier) || 0;
  trail.widthScale = 1 + cfg.evo * 0.22 + tier * 0.06;
  /* v1.28.57 — 스킨 등급·시그니처별 스윙 리본: 전설/에픽은 고유 색·더 길고 날카롭게 */
  const skTier = fxTier(cfg.effect);
  const sigCol = fxSig(cfg.effect);
  trail3.setColor(skTier === 'l' ? (pal.core || sigCol) : sigCol);
  trail3.widthScale = 0.74 + cfg.evo * 0.08 + (skTier === 'l' ? 0.34 : (skTier === 'e' ? 0.18 : 0));
  trail3.maxAge = skTier === 'l' ? 0.21 : (skTier === 'e' ? 0.185 : 0.16);
  if (fxTier(cfg.effect) !== 'c') trail.setColor(new THREE.Color(sigCol).lerp(new THREE.Color(pal.core || '#ffffff'), 0.3).getStyle());
  G.racketCfg = cfg;
  G.evo = cfg.evo;
  /* v1.28.19 — 장착 스킨이 바뀌면 등급 보너스(이동·스매시·체력)를 즉시 반영 */
  if (G.stats) syncStats();
}

/* v1.8 — 급수(경기장 무대 · 유니폼 · 칭호)를 현재 저장 상태에 맞춰 적용
 *  v1.28.19 — 아레나(트로피 구간)가 등급을 결정: D조 → C조 → B~A조 → 자강조 → '선수' */
function arenaRank(tierIdx) {
  const i = Math.max(0, Math.min(4, tierIdx | 0));
  const base = RANKS[Math.min(RANKS.length - 1, i)] || RANKS[0];
  if (i >= 4) {
    return Object.assign({}, base, {
      id: 'p', name: '선수', title: '최상위 티어 · 선수', tag: '선수', color: '#2f9c3a',
      courtName: '체전 결승', kitName: '에메랄드 + 골드', auraName: '선수 오라',
      perks: ['선수 상자', '최고 상자 확률', '선수 오라'],
    });
  }
  return base;
}
function applyRankVisuals() {
  const ti = arenaInfo(save.trophy || 0);
  const tier = ti.index;
  const rank = arenaRank(tier);
  if (gym && gym.setStage) gym.setStage(rank.court);
  playerBody.setKit(rank.kit);
  // v1.15 — 급수 오라 색·세기 (D조는 은은하게, 선수는 진하게)
  rankRing.material.color.set(rank.color || '#9aa6b0');
  rankRing.userData.tier = tier;
  rankRing.userData.base = 0.10 + tier * 0.035;
  ui.setRank({ tier, rank, arena: ti.arena, info: ti });
  G.rankTier = tier;
  G.accentHex = (rank.kit && rank.kit.accent) || 0xc6f24e;
  applyRacket();          // 급수 오라 → 스윙 잔상 굵기에도 반영
  return { tier, rank, info: ti };
}

/* v1.26.2 — 코트 스킨 전환 (실내 체육관 · 해변 · 나이트 네온)
 *  배경·바닥·조명·안개가 즉시 바뀌고, 선택값은 save.settings.court 에 남아 다음에 열어도 유지됩니다.
 *  v1.28.66 — 잠긴 코트(미보유)는 적용하지 않고 실내 체육관으로 엻니다. */
function applyCourtSkin(id) {
  const want = courtOwned(id) ? id : 'gym';
  const next = gym && gym.setSkin ? gym.setSkin(want) : 'gym';
  save.settings.court = next;
  if (typeof sweepForceSinglePass === 'function' && scene) sweepForceSinglePass(scene);
  if (shuttleView && shuttleView.setShadeBoost) {
    shuttleView.setShadeBoost(gym && gym.shadeBoost ? gym.shadeBoost() : 1);
  }
  if (shuttleView && shuttleView.setRingBoost) {
    shuttleView.setRingBoost(gym && gym.ringBoost ? gym.ringBoost() : 1);
  }
  /* v1.29.24 — 코트별 궤적 예고선 색·세기(나이트 네온은 골드 #ffd45a·0.86배) */
  if (shuttleView && shuttleView.setArcStyle) {
    shuttleView.setArcStyle(gym && gym.arcStyle ? gym.arcStyle() : null);
  }
  return next;
}
/* v1.28.57 — 남/여 캐릭터 전환(저장 + 인게임 3인칭 즉시 반영) */
/* v1.28.76 — 이제 save.avatar가 단일 진실원. v1.28.76 — 구 setGender 호출도 시우/하린으로 매핑. */
function applyGenderPersist(g) {
  applyAvatarPersist(g === 'female' ? 'harin' : 'siwoo');
  return save.playerGender;
}

/* v1.28.76 — 현재 저장된 캐릭터 id ('siwoo'|'harin'). 구 'm'/'f' 저장본은 시우/하린으로 이어받고 기본은 시우 */
function avatarId() {
  const a = save.avatar;
  if (a === 'harin' || a === 'f') return 'harin';
  if (a === 'siwoo' || a === 'm') return 'siwoo';
  return save.playerGender === 'female' ? 'harin' : 'siwoo';
}

function detachVrm() {
  if (vrmCtl) {
    try { vrmCtl.detach(playerBody); } catch (e) { /* 무시 */ }
    vrmCtl = null;
  }
  playerBody.onAfterUpdate = null;
  playerBody.body.visible = true;
  _mfr.age = 99;                    // v1.28.76 — 캐릭터 변경 시 로비 프레이밍 즉시 재계산
}

/* v1.28.76 — VRM 텍스처 GPU 업로드 분산: 한 프레임에 512×512 상당 면적까지만 renderer.initTexture 로 올려
 *  첫 렌더 프레임 스파이크(앨범·첫 등장 스터터링)를 줄입니다. 검증(TESTMODE)·숨김 탭에서는 즉시 동기 업로드. */
function warmVrmGpu(av, cancelled) {
  const list = [];
  const seen = new Set();
  try {
    const obj = av.holder || av.model;
    if (obj && obj.traverse) obj.traverse((o) => {
      const m = o.material; if (!m) return;
      const arr = Array.isArray(m) ? m : [m];
      for (const mm of arr) {
        const t = mm && mm.map;
        if (t && t.isTexture && !seen.has(t)) { seen.add(t); list.push(t); }
      }
    });
  } catch (e) { /* 무시 */ }
  const t0 = performance.now();
  const info = { n: list.length, frames: 0, ms: 0, mode: (TESTMODE || (typeof document !== 'undefined' && document.hidden)) ? 'sync' : 'spread' };
  const upload = (t) => { try { renderer.initTexture(t); } catch (e) { /* 무시 */ } };
  if (!list.length) return Promise.resolve(info);
  if (info.mode === 'sync' || typeof requestAnimationFrame !== 'function') {
    list.forEach(upload);
    info.ms = +(performance.now() - t0).toFixed(1);
    return Promise.resolve(info);
  }
  return new Promise((resolve) => {
    let i = 0;
    const step = () => {
      if (cancelled && cancelled()) { info.ms = +(performance.now() - t0).toFixed(1); resolve(info); return; }
      let budget = 0;
      while (i < list.length) {
        const img = list[i].image || {};
        const area = (img.width || 256) * (img.height || 256);
        if (budget > 0 && budget + area > 540000) break;     // ≈ 512×512×2 한 프레임 예산
        upload(list[i++]); budget += area;
      }
      info.frames++;
      if (i >= list.length) { info.ms = +(performance.now() - t0).toFixed(1); resolve(info); return; }
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

/* v1.28.76 — 가방 캐릭터 선택(시우·하린 2종): 저장 → 즉시 반영.
 *  VRM 로드 성공 시 라켓까지 장착, 실패(오프라인·네트워크) 시에만 절차형 Athlete 로 조용히 폴백. */
function applyAvatarPersist(id, opt) {
  opt = opt || {};
  const next = AVATAR_IDS.indexOf(id) >= 0 ? id : normalizeAvatarId(id);
  save.avatar = next;
  const g = next === 'harin' ? 'female' : 'male';
  save.playerGender = g;
  if (playerBody.setGender) playerBody.setGender(g);
  applyRankVisuals();          // 여자: 네이비+민트 키트 / 남자: 급수 키트 복원
  persist();
  detachVrm();
  detachRivalVrm();            // v1.28.76 — 캐릭터를 바꾸면 라이벌 VRM 도 새 반대 모델로 다시 맞춥니다
  vrmStatus = 'idle'; vrmError = '';
  if (!isVrmAvatar(next)) return Promise.resolve(next);
  playerBody.body.visible = false;   // v1.28.83 — 새 VRM 이 붙기 전까지 구형 도형 숨김
  return loadAndAttachVrm(next, opt);
}

/* v1.28.83 — VRM 얼굴·눈 텍스처 비등방성 필터 상한(렌더러 최대치, 최대 8) */
function vrmMaxAniso() {
  try { return Math.max(1, Math.min(8, renderer.capabilities.getMaxAnisotropy ? renderer.capabilities.getMaxAnisotropy() : 4)); } catch (e) { return 4; }
}
function loadAndAttachVrm(id, opt) {
  /* v1.28.83 — VRM 로딩·파싱이 끝나기 전에는 구형 절차형 도형 메시를 절대 보이지 않게 숨깁니다
   *  (실기기 제보: "깔고 처음에 기본캐릭터도 되는데? 그러다가 바뀌어" — 지연 로딩 중 도형이 잠깐 빙하기)
   *  · 성공: attach 가 body 를 숨긴 상태 그대로 VRM 이 등장 · 실패/타임아웃: catch 에서만 body.visible = true 로 폴백 */
  playerBody.body.visible = false;
  /* 같은 캐릭터 로딩이 이미 진행 중이면 그 약속을 재사용 */
  if (vrmLoadP && vrmLoadId === id) return vrmLoadP;
  const seq = ++vrmLoadSeq;
  vrmStatus = 'loading'; vrmError = '';
  const p = (async () => {
    try {
      if (!vrmModP) {
        vrmModP = import('./vrm-avatar.js?v=' + APP_VER).catch((err) => { vrmModP = null; throw err; });
      }
      const mod = await vrmModP; vrmModRef = mod;
      const cfgNow = G.racketCfg || Object.assign(racket(), { evo: save.evo | 0 });
      const av = await mod.loadVrmAvatar(id, { ver: APP_VER, makeRacket: (cfg) => buildRacketModel(cfg), racket: cfgNow, maxAniso: vrmMaxAniso() });
      /* v1.28.76 — 텍스처 업로드를 프레임 분산(warmVrmGpu) 후 부착 → 첫 등장 프레임 스파이크 완화 */
      vrmWarmInfo = await warmVrmGpu(av, () => seq !== vrmLoadSeq || avatarId() !== id || !isVrmAvatar(avatarId()));
      if (seq !== vrmLoadSeq || avatarId() !== id || !isVrmAvatar(avatarId())) {
        /* 그 사이 다른 캐릭터로 바뀜 — 받아온 자원만 조용히 해제 */
        try { av.detach(null); } catch (e) { /* 무시 */ }
        return id;
      }
      av.attach(playerBody);
      vrmCtl = av;
      try { sweepForceSinglePass(scene); } catch (e) { /* 무시 */ }
      playerBody.onAfterUpdate = (ath, dt) => { if (vrmCtl === av) av.sync(ath, dt); };
      vrmStatus = 'ready';
      _mfr.age = 99;                  // v1.28.76 — VRM 부착 직후 로비 프레이밍 재계산
      try { av.sync(playerBody, 0.016); } catch (e) { /* 첫 동기화 실패는 다음 프레임에 복구 */ }
      if (window.__SR_PERF && !window.__SR_PERF.vrmReadyAt) window.__SR_PERF.vrmReadyAt = Math.round(performance.now());
      /* v1.28.83 — VRM 머티리얼 셰이더도 비동기 컴파일(렌더 보류 → 완료 후 표시).
       *  예전에는 renderer.compile(scene, camera) 를 동기 호출해 이 순간 메인 스레드가 ~18초 멈췄습니다.
       *  v1.28.91 — 컴파일·첫 VRM 프레임을 스플래시 웜업 'vrm-frame' 태스크가 마무리합니다
       *  (gym 프라임 1프레임 + VRM 프레임 1프레임으로 나눠 한 프레임이 너무 길어지지 않게). */
      if (!TESTMODE) {
        if (av.holder) av.holder.visible = false;
        _bootVrmCompiled = false;
        const _vcT = performance.now();
        compileSceneAsync(12000).then(() => {
          if (vrmCtl !== av) return;
          _bootVrmCompiled = true;
          if (window.__SR_PERF && !window.__SR_PERF.vrmVisibleAt) window.__SR_PERF.vrmVisibleAt = Math.round(performance.now());
          if (opt.boot && !window.__SR_WARM_DONE) {
            /* v1.28.91 — 부팅 중이면 표시는 스플래시 웰업 'vrm-frame' 태스크가 담당(holder.visible=true 후 VRM 프레임을 그림).
             *  여기서 바로 보이게 두면 gym 프라임 프레임에 VRM 이 섞여 한 프레임이 길어집니다. */
          } else if (av.holder) {
            av.holder.visible = true;
          }
        });
      } else { _bootVrmCompiled = true; }
      if (opt.toast !== false) toast('✨ ' + av.def.name + ' 3D 캐릭터 장착! 내 라켓 그대로 챙겨요');
    } catch (err) {
      if (seq === vrmLoadSeq) {
        vrmStatus = 'error';
        vrmError = String((err && err.message) || err).slice(0, 120);
        playerBody.body.visible = true;       // VRM 이 실제로 실패했을 때만 기본 선수로 폴백
        if (opt.toast !== false) toast('⚠ ' + (id === 'siwoo' ? '시우' : '하린') + ' 3D를 불러오지 못해 기본 선수로 진행할게요');
      }
    } finally {
      if (vrmLoadP === p) { vrmLoadP = null; vrmLoadId = null; }
    }
    return id;
  })();
  vrmLoadP = p; vrmLoadId = id;
  return p;
}

/* ============================================================
 * v1.28.76 — AI 상대 라이벌 VRM (시우 ↔ 하린 반대 모델 재사용 · 상의 크림슨 / 다크 차콜 틴트)
 *   · 내가 시우를 쓰면 AI 는 하린, 하린을 쓰면 AI 는 시우 — 이미 배포된 경량 .vrm 을 그대로 재사용(추가 용량 0바이트)
 *   · v1.28.76 — 기본 캐릭터가 시우라 기본 대전에서도 시우 ↔ 하린 크림슨/블랙 라이벌이 즉시 등장합니다.
 *   · 로딩 실패·오프라인 → 조용히 기존 절차형 AI 로 폴백(게임 진행은 항상 보호)
 * ============================================================ */
function rivalAvatarIdFor(id) {
  if (id === 'siwoo') return 'harin';
  if (id === 'harin') return 'siwoo';
  return null;
}
/* ============================================================
 * v1.29.27 — 👑 보스 5인방 고유 VRM 지연 로딩 규칙
 *   · 일반 로비·일반 랭크전: 기존처럼 반대 성별(시우↔하린) 라이벌만 사용 — 보스 VRM 은 한 바이트도 안 받습니다.
 *   · 보스전(G.rival.boss) 입장/대기 시점에만 해당 보스 1명(boss_vrmId, 슬롯 0~4)을 로드+캐시(HTTP·SW 런타임 캐시).
 *   · 승우 님 추가 요청(즉시 반영): 튜토리얼(1~5구질 코트 실습) 상대 진영 = 보스 3번 '세아'(boss5_h.vrm 압축본) —
 *     튜토리얼 진입 순간에만 로드(지연), 일반 로비(?noTut=1 등) 진입은 그대로 0바이트.
 *   · 로드 실패·오프라인: loadRivalVrm catch 에서 절차형 AI(body.visible=true)로 조용히 폴백 — 경기 진행은 항상 보호.
 * ============================================================ */
function tutorialOppOn() { return !!(G.tutorial || (G.training && G.training.tutorial)); }
function bossVrmIdFor(bossOrSlot) {
  if (bossOrSlot && typeof bossOrSlot === 'object') return bossOrSlot.vrm || bossVrmId(bossOrSlot.slot | 0);
  return bossVrmId(bossOrSlot == null ? currentBossSlot() : (bossOrSlot | 0));
}
function currentRivalVrmWant() {
  if (tutorialOppOn()) return 'boss_seah';        /* v1.29.27 — 튜토리얼 상대 진영 = 보스 3번 세아(boss5_h.vrm) */
  if (G.training || G.tutorial) return null;
  if (G.rival && G.rival.boss) return bossVrmIdFor(G.rival.boss);
  if (isOnline()) return onlinePeerAvatar();
  return rivalAvatarIdFor(avatarId());
}
function detachRivalVrm() {
  rivalVrmSeq++;
  if (rivalVrmCtl) {
    try { rivalVrmCtl.detach(opponent.athlete); } catch (e) { /* 무시 */ }
    rivalVrmCtl = null;
  }
  opponent.athlete.onAfterUpdate = null;
  opponent.athlete.body.visible = true;
  rivalVrmId = null;
  rivalVrmStatus = 'idle';
  rivalVrmError = '';
}
/* v1.28.91 — 1:1 온라인 상대 캐릭터 ID 정규화(siwoo/harin · 구형 m/f 자동 이전) */
function normalizePeerAvatar(v) {
  const s = String(v == null ? '' : v).toLowerCase();
  if (s === 'harin' || s === 'f') return 'harin';
  if (s === 'siwoo' || s === 'm') return 'siwoo';
  return '';
}
function onlinePeerAvatar() {
  const p = G.online && G.online.peerAvatar;
  if (p === 'siwoo' || p === 'harin') return p;
  return avatarId() === 'siwoo' ? 'harin' : 'siwoo';
}
/* v1.28.91 — 1:1 진입 시 내 캐릭터: 빈 값/구형('m'/'f') → siwoo/harin 자동 마이그레이션 + VRM 로드 보장 */
function ensureMyAvatarVrm() {
  const raw = save.avatar;
  const want = (raw === 'harin' || raw === 'f' || ((raw == null || raw === '') && save.playerGender === 'female')) ? 'harin' : 'siwoo';
  if (save.avatar !== want) { save.avatar = want; save.playerGender = want === 'harin' ? 'female' : 'male'; persist(); }
  const ok = !!(vrmCtl && vrmCtl.attached && vrmStatus === 'ready' && vrmCtl.def && vrmCtl.def.id === want);
  if (!ok) {
    playerBody.body.visible = false;      // VRM 준비 중 구형 도형 노출 방지
    if (!(vrmStatus === 'loading' && vrmLoadId === want)) { try { loadAndAttachVrm(want, { toast: false }); } catch (e) { /* 무시 */ } }
  }
  return want;
}
/* v1.28.91 — 1:1 진입 전(카운트다운) 상대 VRM·셰이더 사전 웜업 */
function onlinePrewarm(peerAv) {
  const me = ensureMyAvatarVrm();
  const pv = normalizePeerAvatar(peerAv) || rivalAvatarIdFor(me) || 'harin';
  try { syncRivalVrm(pv); } catch (e) { /* 무시 */ }
  try { sweepForceSinglePass(scene); } catch (e) { /* 무시 */ }
  return { me, peer: pv };
}
/* v1.28.91 — 온라인 hello/start/state 로 받은 상대 캐릭터 ID 반영 → 상대 VRM 부착 */
function setPeerAvatar(av) {
  const a = normalizePeerAvatar(av);
  if (!a) return false;
  if (G.online) G.online.peerAvatar = a;
  try { syncRivalVrm(a); } catch (e) { /* 무시 */ }
  return true;
}
function syncRivalVrm(forceAvatar) {
  const forced = normalizePeerAvatar(forceAvatar);
  /* v1.29.27 — 보스전이면 보스 고유 VRM(boss_*), 튜토리얼이면 세아(boss_seah), 아니면 기존 반대 성별(시우↔하린)·온라인 상대 */
  const want = ((!G.training && !G.tutorial) || tutorialOppOn()) ? (forced || currentRivalVrmWant()) : null;
  if (!want) { if (rivalVrmCtl || rivalVrmStatus === 'loading') detachRivalVrm(); return; }
  if (rivalVrmCtl && rivalVrmId === want) {
    if (!rivalVrmCtl.attached) { rivalVrmCtl.attach(opponent.athlete); try { sweepForceSinglePass(scene); } catch (e) { /* 무시 */ } }
    opponent.athlete.body.visible = false;
    rivalVrmStatus = 'ready'; rivalVrmError = '';
    return;
  }
  if (rivalVrmStatus === 'loading' && rivalVrmId === want) return;      // 이미 받는 중
  loadRivalVrm(want);
}
function loadRivalVrm(id) {
  const seq = ++rivalVrmSeq;
  rivalVrmId = id; rivalVrmStatus = 'loading'; rivalVrmError = '';
  if (rivalVrmCtl) { try { rivalVrmCtl.detach(opponent.athlete); } catch (e) { /* 무시 */ } rivalVrmCtl = null; }
  opponent.athlete.onAfterUpdate = null;
  /* v1.28.83 — 라이벌 VRM 로딩 중에는 절차형 AI 도형을 숨긴 상태(투명)로 두고, 로드 완료되면 페이드인 */
  opponent.athlete.body.visible = false;
  const p = (async () => {
    try {
      if (!vrmModP) vrmModP = import('./vrm-avatar.js?v=' + APP_VER).catch((err) => { vrmModP = null; throw err; });
      const mod = await vrmModP; vrmModRef = mod;
      /* v1.29.27 — 🎓 신규 방문자 유휴 프리로드(세아 boss_seah)가 이미 끝났으면 그 아바타를 그대로 재사용(파싱·업로드 0ms) */
      let av = null;
      if (id === 'boss_seah' && tutVrmPre) {
        if (tutVrmPre.status === 'loading' && tutVrmPre.p) { try { av = await tutVrmPre.p; } catch (e) { av = null; } }
        else if (tutVrmPre.status === 'ready') av = tutVrmPre.av;
        if (av && seq !== rivalVrmSeq) { tutVrmPre = null; return id; }
        if (av) { tutVrmPre = null; rivalVrmWarmInfo = { n: 0, frames: 0, ms: 0, mode: 'preloaded' }; if (window.__SR_PERF) window.__SR_PERF.tutPreloadReused = 1; }
      }
      if (!av) {
        /* v1.29.27 — 보스 고유 VRM 은 원본 의상·색을 그대로 살립니다(rival:false → 크림슨 재채색 안 함) */
        const isBossVrm = /^boss_/.test(String(id));
        av = await mod.loadVrmAvatar(id, { ver: APP_VER, rival: !isBossVrm, boss: isBossVrm, makeRacket: (cfg) => buildRacketModel(cfg), racket: RIVAL_RACKET, maxAniso: vrmMaxAniso() });
        rivalVrmWarmInfo = await warmVrmGpu(av, () => seq !== rivalVrmSeq);
      }
      if (seq !== rivalVrmSeq) { try { av.detach(null); } catch (e) { /* 무시 */ } return id; }
      av.attach(opponent.athlete);
      rivalVrmCtl = av;
      try { sweepForceSinglePass(scene); } catch (e) { /* 무시 */ }
      opponent.athlete.onAfterUpdate = (ath, dt) => { if (rivalVrmCtl === av) av.sync(ath, dt); };
      rivalVrmStatus = 'ready';
      try { av.sync(opponent.athlete, 0.016); } catch (e) { /* 첫 동기화 실패는 다음 프레임에 복구 */ }
      /* v1.28.83 — 라이벌 VRM 셰이더도 비동기 컴파일(동기 compile 로 인한 프레임 멈춤 제거) */
      if (!TESTMODE) {
        if (av.holder) av.holder.visible = false;
        compileSceneAsync(12000).then(() => {
          if (rivalVrmCtl === av && av.holder) av.holder.visible = true;
          if (window.__SR_PERF && rivalVrmCtl === av && !window.__SR_PERF.rivalVisibleAt) window.__SR_PERF.rivalVisibleAt = Math.round(performance.now());
        });
      }
      if (av.startFade) av.startFade(0.22);
    } catch (err) {
      if (seq === rivalVrmSeq) {
        rivalVrmStatus = 'error';
        rivalVrmError = String((err && err.message) || err).slice(0, 120);
        opponent.athlete.onAfterUpdate = null;
        opponent.athlete.body.visible = true;      // VRM 이 실제로 실패했을 때만 절차형 AI 로 폴백
        rivalVrmCtl = null;
      }
    }
    return id;
  })();
  return p;
}

/* ============================================================
 * v1.29.27 — 🎓 튜토리얼 첫 진입 랙 제거 (실기기 제보 "튜토리얼 처음에 랙은 잡아줘 바로 나가겠다")
 *   · v1.29.25 에서 튜토리얼 상대 진영에 세아(boss_seah.vrm 3.33MB) 지연 로딩을 붙이자,
 *     첫 진입 프레임에 VRM 파싱 + 텍스처 업로드 + 셰이더 컴파일이 한꺼번에 터져 멈칫했습니다.
 *   · 해결: ① 튜토리얼 미완료("신규") 방문자에 한해 첫 화면 유휴 시간에 세아 VRM 을 미리 받고·파싱·업로드해 둡니다.
 *            (loadRivalVrm 이 이 프리로드 아바타를 그대로 재사용 → 진입 순간엔 attach 만)
 *            → 일반 로비 0바이트 검증과 충돌하지 않게: ?noTut=1 이면 끔 · 이미 tutorialDone 이면 0바이트 · TESTMODE 에선 ?tutPre=1 일 때만
 *            ② 텍스처 업로드는 warmVrmGpu 가 rAF 프레임 예산(≈512×512×2)으로 분산(프로덕션)
 *            ③ 진입 직후 짧은 '코트 준비 중...' 전환으로 안정화(첫 1~2프레임)를 가립니다
 * ============================================================ */
let tutVrmPre = null;
try { window.__SR_TUTPRE = window.__SR_TUTPRE || []; } catch (e) { /* 무시 */ }
function tutorialVrmPreloadWanted() {
  try {
    if (/[?&]noTut=1/.test(location.search)) return false;
    if (TESTMODE && !QS.has('tutPre')) return false;      // 기존 헤드리스 0바이트 검증(verify-v12925 A)과 충돌 방지
    if (save.flags && save.flags.tutorialDone) return false;
    if (G.tutorial || G.training) return false;
  } catch (e) { return false; }
  return true;
}
function preloadTutorialRivalVrm() {
  if (tutVrmPre && (tutVrmPre.status === 'loading' || tutVrmPre.status === 'ready')) return tutVrmPre.p;
  const st = { status: 'loading', av: null, p: null, t0: Math.round(performance.now()) };
  tutVrmPre = st;
  if (window.__SR_PERF) window.__SR_PERF.tutPreloadStart = st.t0;
  if (window.__SR_TUTPRE) window.__SR_TUTPRE.push({ ev: 'start', t: st.t0 });
  st.p = (async () => {
    try {
      if (!vrmModP) vrmModP = import('./vrm-avatar.js?v=' + APP_VER).catch((err) => { vrmModP = null; throw err; });
      const mod = await vrmModP; vrmModRef = mod;
      const av = await mod.loadVrmAvatar('boss_seah', { ver: APP_VER, rival: false, boss: true, makeRacket: (cfg) => buildRacketModel(cfg), racket: RIVAL_RACKET, maxAniso: vrmMaxAniso() });
      if (tutVrmPre !== st) { try { av.detach(null); } catch (e) { /* 무시 */ } return null; }
      await warmVrmGpu(av, () => tutVrmPre !== st);
      if (tutVrmPre !== st) return null;
      st.av = av; st.status = 'ready'; st.t1 = Math.round(performance.now());
      if (window.__SR_PERF) window.__SR_PERF.tutPreloadAt = st.t1;
      if (window.__SR_TUTPRE) window.__SR_TUTPRE.push({ ev: 'ready', t: st.t1 });
      return av;
    } catch (e) { st.status = 'error'; if (window.__SR_TUTPRE) window.__SR_TUTPRE.push({ ev: 'error', t: Math.round(performance.now()) }); return null; }
  })();
  return st.p;
}
function scheduleTutorialVrmPreload() {
  if (!tutorialVrmPreloadWanted()) return false;
  const go = () => { if (tutorialVrmPreloadWanted()) { try { preloadTutorialRivalVrm(); } catch (e) { /* 무시 */ } } };
  const delay = TESTMODE ? 200 : 1400;
  setTimeout(() => {
    try {
      if (typeof window.requestIdleCallback === 'function') window.requestIdleCallback(() => go(), { timeout: 2600 });
      else go();
    } catch (e) { go(); }
  }, delay);
  return true;
}

function applyCourtSkinPersist(id) {
  /* v1.28.66 — 미보유 코트는 바꾸지 않음(해금은 unlockCourt 로 먼저 해야 합니다) */
  if (!courtOwned(id)) { save.settings.court = save.settings.court || 'gym'; return save.settings.court; }
  const r = applyCourtSkin(id);
  persist();
  return r;
}
applyRacket();
applyRankVisuals();
/* v1.26.2 — 저장된 코트 스킨 복원 (실내 체육관 · 해변 · 나이트 네온) */
applyCourtSkin(save.settings.court);
syncStats();
P.stamina = P.maxStamina;
ui.syncMute();
sfx.setMuted(!!save.settings.muted);
/* v1.29.24 — 🌐 한국어/English 즉시 번역 연결(javascript i18n.js · save.settings.lang + localStorage 'cs_lang') */
try { if (window.I18N) window.I18N.attach(save, persist); } catch (e) { /* i18n 없으면 그대로 한국어 */ }

/* ---------------- 뷰포트 ---------------- */
function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = G.view === '3p' ? 60 : fov1p();
  G.fovS = null;                 // v1.15 — 회전·리사이즈 후에도 FOV 스무딩이 새 화면에서 다시 시작
  camera.updateProjectionMatrix();
  rig.setAspectScale(w <= h);
}
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 120));
resize();

/* ---------------- 코트 이동 경계 ----------------
 * v1.27.1 — 서브 대기 중에는 서버·리시버 모두 '자기 서비스 박스' 안에서만 이동합니다.
 *  · 내가 서브할 때: 내 서비스 코트(짝/홀) 안 · 숏서비스라인 뒤
 *  · 상대가 서브할 때(내가 리시브): 상대가 넣어야 하는 대각 서비스 박스 안
 *  → 서브 착지점과 리시버 위치가 같은 박스 안에 있어, 유효 서브만 나오면 반드시 받을 수 있습니다. */
function serveBoxLim() {
  return {
    xMin: 0.18,
    xMax: LINE.SINGLES_SIDE - 0.14,          // 단식 사이드라인 안쪽 14cm
    zMin: LINE.SHORT_SERVICE + 0.12,         // 숏서비스라인 너머 12cm
    zMax: LINE.SINGLES_LONG - 0.14,          // 백바운더리 안쪽 14cm
  };
}
function courtBounds() {
  let minX = -COURT.DX - 0.35, maxX = COURT.DX + 0.35;
  let minZ = -COURT.HALF_L - 0.25, maxZ = -0.42;
  if (G.phase === 'serve' && G.match && G.match.server === 'ai') {
    const sign = G.match.serveTargetSign();
    const lim = serveBoxLim();
    if (sign > 0) { minX = lim.xMin; maxX = lim.xMax; }
    else { minX = -lim.xMax; maxX = -lim.xMin; }
    minZ = -lim.zMax; maxZ = -lim.zMin;
  }
  /* v1.26 — 내 서브 차례에는 내 서비스 코트 안(짝수=오른쪽 / 홀수=왼쪽)에서만 서게 합니다.
   *  실제 규정상 서버가 숏서비스라인 앞이나 반대 코트에서 치면 폴트이므로,
   *  서브 버튼을 누르기 전에 합법 위치로 묶어 두고 서브 높이·위치를 검사합니다. */
  if (G.phase === 'serve' && G.match && G.match.server === 'me') {
    const sign = G.match.serveCourtSign('me');
    const lim = serveBoxLim();
    if (sign > 0) { minX = Math.max(minX, lim.xMin); maxX = Math.min(maxX, lim.xMax); }
    else { minX = Math.max(minX, -lim.xMax); maxX = Math.min(maxX, -lim.xMin); }
    minZ = Math.max(minZ, -lim.zMax);
    maxZ = Math.min(maxZ, -LINE.SHORT_SERVICE - 0.06);
  }
  return { minX, maxX, minZ, maxZ };
}

/* ---------------- 서버 위치 (국제 규정 서비스 코트) ---------------- */
function servicePos(who) {
  const sign = G.match.serveCourtSign(who);
  // 실제 규칙: 서버는 숏서비스라인(네트에서 1.98m) 뒤에서 친다 → 라인 22cm 뒤
  if (who === 'me') return { x: sign * 1.05, z: -2.2 };
  return { x: sign * 1.05, z: 2.2 };
}

function placeForServe() {
  const m = G.match;
  const sp = servicePos(m.server);
  G.camSnap = true;                                   // v1.28.50 — 서브 자리 순간이동: 1인칭 시선도 새 구도로 바로
  if (m.server === 'me') {
    P.x = sp.x;
    P.z = sp.z;
    // 상대도 추적을 멈추고 리시브 자리로 — 지난 랠리에서 깊은 곳에 남아 있으면 서브 에이스가 남발됩니다
    opponent.phase = 'idle';
    opponent.predicted = null;
    opponent.swinging = false;
    opponent.hitDone = true;
    playerBody.root.position.set(P.x, 0, P.z);
    P.vx = P.vz = 0;
    /* v1.28.36 — 서브 자리로 순간이동할 때 이전 랠리의 스텝·런지·스윙 잔재를 지우고
     *  IK 발을 새 서브 스탠스 홈에 다시 심습니다(다리 관절은 0.3초 정착 보간). */
    P.stepT = 0; P.stepHold = 0; P.stepFromX = P.stepToX = null; P.recoverT = 0;
    P.slide = null; P.lunge = 0; P.lungeHold = 0; P.splitT = 0;
    playerBody.resetForServe(false);
    // 1인칭에서도 손에 든 셔틀이 화면 안에 보이도록 가슴 높이로 올립니다
    // (라켓 든 손 반대쪽 — 왼손 모드에서는 화면 오른쪽에 셔틀을 듭니다)
    const serveHandSide = save.settings.leftHand ? -1 : 1;
    G.sh.x = P.x + serveHandSide * 0.2; G.sh.y = 1.3; G.sh.z = P.z + 0.14;
    G.sh.vx = G.sh.vy = G.sh.vz = 0;
    G.sh.landed = false; G.sh.net = false; G.sh.letCord = false;
    G.sh.serveHold = true;
    shuttleView.show(G.sh, shScale());
    ui.showServe(true);
    ui.hint('숏 서브는 네트 앞 · 롱 서브는 뒤 깊게', 2600);
  } else {
    /* v1.24 — 온라인에서는 상대 위치가 네트워크로만 정해집니다. 여기서 서브 자리로
     *  순간이동시키면 상대 아바타가 1~2m 튀어 '끊김'으로 보였습니다. */
    if (!isOnline()) {
      opponent.x = sp.x; opponent.z = sp.z;
      opponent.vx = 0; opponent.vz = 0;          // v1.28.80 — 서브 자리로 갈 때 이전 랠리 이동 속도 잔재 제거
      /* v1.28.36 — AI 도 서브 자리로 순간이동할 때 같은 정착 리셋(서브 스탠스 홈) */
      if (opponent.athlete && opponent.athlete.resetForServe) {
        opponent.athlete.root.position.set(sp.x, 0, sp.z);
        opponent.athlete.resetForServe(false);
      }
    }
    opponent.predicted = null; opponent.swinging = false; opponent.phase = 'idle';
    const rSign = m.serveTargetSign();
    P.x = rSign * 1.15;
    P.z = -3.3;
    P.vx = P.vz = 0;
    P.stepT = 0; P.stepHold = 0; P.stepFromX = P.stepToX = null; P.recoverT = 0;
    P.slide = null; P.lunge = 0; P.lungeHold = 0; P.splitT = 0;
    playerBody.root.position.set(P.x, 0, P.z);
    /* v1.28.36 — 내가 리시브할 때도 같은 정착 리셋(리시브 스탠스 홈) */
    playerBody.resetForServe(true);
    G.sh.x = sp.x + 0.2;
    G.sh.y = 1.0;
    G.sh.z = sp.z - 0.12;
    G.sh.vx = G.sh.vy = G.sh.vz = 0;
    G.sh.landed = false; G.sh.net = false; G.sh.letCord = false;
    G.sh.serveHold = true;
    shuttleView.show(G.sh, shScale());
    ui.showServe(false);
    G.serveDelay = 1.25 + Math.random() * 0.5;
  }
  P.stamina = Math.min(P.maxStamina, P.stamina + 4);
}

/* v1.25.1 — 서브 준비 중에는 셔틀콕을 실제로 든 손(비라켓 손)에 붙여 둡니다.
 *  v1.25까지는 손에서 20~40cm 떨어진 허공에 떠 있어 '손끝으로 쥐고 라켓면 앞에 댄다'로
 *  보이지 않았습니다. 자세가 바뀌는 동안에도 매 프레임 손을 따라갑니다. */
const _holdV = new THREE.Vector3();
function handHoldPoint(body) {
  _holdV.set(0, -0.055, 0.02);          // 손목에서 손끝 쪽으로
  return body.armR.hand.localToWorld(_holdV);
}
function holdShuttleInHand() {
  if (!G.sh || !G.sh.serveHold || !G.match) return;
  const body = G.match.server === 'me' ? playerBody : (opponent && opponent.athlete);
  if (!body || !body.armR || !body.armR.hand) return;
  const v = handHoldPoint(body);
  G.sh.x = v.x; G.sh.y = v.y; G.sh.z = v.z;
  G.sh.vx = G.sh.vy = G.sh.vz = 0;
  G.sh.serveHold = true;
}

function beginServe() {
  G.phase = 'serve';
  if (G.online) G.online.grace = null;   // v1.28.2 — 지난 랠리 유예가 남지 않게
  G.rally = 0;
  G.rallyShots = 0;
  G.rallyTrack = freshRallyTrack();       // v1.28.19 — 랠리별 전술 미션 추적 초기화
  G.incoming = null;
  G.guide.on = false;
  ui.setRally(0);
  ui.updateHud(G.match);
  G.sh = makeShuttle();
  G.serveTaken = false;
  G.serveShown = false;
  G.servePend = null;
  shuttleView.hide();
  placeForServe();
}

/* ---------------- 서브 실행 ---------------- */
/* v1.27.1 — 서브 착지 목표를 유효 대각 단식 서비스 박스 안으로 클램프하고,
 *  실제 게임과 같은 고정 스텝(settleShot)으로 착지를 재현해 박스 안에 여유 있게
 *  떨어지는 해가 나올 때까지 후보 목표를 바꿔가며 구합니다.
 *  → 서브 버튼/스와이프로 넣는 정상 서브는 절대 폴트가 되지 않습니다. */
function clampServeTarget(tx, tz, server) {
  const lim = serveBoxLim();
  const xSign = -G.match.serveCourtSign(server);
  const zSign = server === 'me' ? 1 : -1;
  return {
    x: xSign * clamp(tx * xSign, lim.xMin, lim.xMax),
    z: zSign * clamp(tz * zSign, lim.zMin, lim.zMax),
  };
}
/* v1.28.14 — 온라인 sendMyHit 은 위치 3자리·속도 2자리로 반올림한 값을 양쪽 시뮬레이션에
 *  다시 앉힙니다. 서브 해 검증을 반올림 전 값으로 하면, 네트 테이프를 간신히 넘는 경계 해가
 *  반올림 후 테이프에 맞아 숏폴트(또는 반대로 되돌아옴)로 바뀔 수 있었습니다.
 *  검증과 발사를 모두 전송 반올림 값 그대로 맞춰 "유효 서브 보장"을 지켜 냅니다. */
const qServeFrom = (p) => ({ x: +p.x.toFixed(3), y: +p.y.toFixed(3), z: +p.z.toFixed(3) });
const qServeVel = (v) => ({ vx: +v.vx.toFixed(2), vy: +v.vy.toFixed(2), vz: +v.vz.toFixed(2) });
function serveTargetCheck(from, vel, server) {
  const lim = serveBoxLim();
  const xSign = -G.match.serveCourtSign(server);
  const zSign = server === 'me' ? 1 : -1;
  const r = settleShot(from, vel, { dt: 1 / 120, maxT: 6 });
  const code = r.landed ? G.match.serveLandingFault(r.landX, r.landZ, server) : 'short';
  const ax = r.landX * xSign, az = r.landZ * zSign;
  const margin = Math.min(ax - lim.xMin, lim.xMax - ax, az - lim.zMin, lim.zMax - az);
  return { r, code, margin, clean: r.landed && !r.hitNet && !r.tape && code === null && margin >= 0.05 };
}
function solveServeGuaranteed(from, server, short, preferred) {
  const lim = serveBoxLim();
  const xSign = -G.match.serveCourtSign(server);
  const zSign = server === 'me' ? 1 : -1;
  const cands = [];
  if (preferred) cands.push(clampServeTarget(preferred.x, preferred.z, server));
  // 박스 안 여러 지점을 순서대로 시도 — 첫 후보가 어쩌다 폴트 조건이면 다음 후보로
  const xs = short ? [1.05, 1.45, 0.75, 1.85, 2.2] : [1.15, 1.55, 0.9, 1.95, 2.25];
  const zs = short ? [lim.zMin + 0.24, lim.zMin + 0.5, lim.zMin + 0.8, lim.zMin + 1.15]
    : [4.95, 5.35, 4.6, 5.8, 6.2];
  for (const zz of zs) for (const xx of xs) {
    cands.push({ x: xSign * clamp(xx, lim.xMin, lim.xMax), z: zSign * clamp(zz, lim.zMin, lim.zMax) });
  }
  let best = null;
  for (const t of cands) {
    const sol = solveShot(from, t, short ? 'serveShort' : 'serveLong', {});
    const vel = qServeVel(sol.vel);
    const chk = serveTargetCheck(from, vel, server);
    const err = chk.r.landed ? Math.hypot(chk.r.landX - t.x, chk.r.landZ - t.z) : 99;
    const score = (chk.clean ? 0 : 100) + (chk.code ? 10 : 0) + Math.max(0, 0.05 - chk.margin) * 40 + err;
    const cand = { target: t, vel, landing: { x: chk.r.landX, z: chk.r.landZ }, code: chk.code, margin: chk.margin, clean: chk.clean, score, apex: sol.apex, err };
    if (!best || score < best.score) best = cand;
    if (chk.clean) return cand;
  }
  return best;
}
function serve(type) {
  if (G.phase !== 'serve' || G.match.server !== 'me') return;
  if (G.serveTaken) return;  /* v1.26 — 서브 동작 규정 검사: 타구 높이 1.15m 이하 · 숏서비스라인 뒤 · 자기 서비스 코트 안.
   *  (폰에서는 자동으로 합법 위치에 서므로 실제로는 높이 위반만 방어선입니다) */
  holdShuttleInHand();
  const mFault = G.match.serveMotionFault({ server: 'me', contactY: G.sh.y, x: P.x, z: P.z });
  if (mFault) {
    G.match.rules.serveFaults += 1;
    G.match.rules.motionFaults = (G.match.rules.motionFaults || 0) + 1;
    G.faultLabel = faultLabel(mFault);
    ui.callout(G.faultLabel, 'bad small', 900);
    placeForServe();
    return;
  }
  G.match.rules.served += 1;
  G.serveTaken = true;
  ui.showServe(false);
  const sign = G.match.serveTargetSign();
  const short = type === 'short';
  /* v1.27.1 — 목표점을 박스 안에서만 고릅니다(예전처럼 지터를 나중에 더해 밖으로 나가지 않게) */
  const wantX = short ? (0.55 + Math.random() * 0.6) : (0.9 + Math.random() * 1.1);
  const wantZ = short ? (2.35 + Math.random() * 0.75) : (4.7 + Math.random() * 0.9);
  const from = qServeFrom({ x: G.sh.x, y: G.sh.y, z: G.sh.z });
  const res = solveServeGuaranteed(from, 'me', short, { x: sign * wantX, z: wantZ });
  G.rallyShots = 0;
  G.rallyTrack = freshRallyTrack();
  G.rallyTrack.serveMe = true;
  rig.swing('serve', { onContact: null });
  playerBody.swing(short ? 'serve' : 'lift', { impactAt: SERVE_IMPACT_S });   // v1.28.91 — 서브 임팩트를 발사 순간에
  /* v1.29.24 — [스윙-타격 싱크] 서브도 라켓이 임팩트 프레임(hitP)에 닿는 바로 그 순간(hitAt 뒤) 발사합니다.
   *   이전에는 launch 가 즉시 일어나고 스윙은 0.07초 뒤 임팩트 자세를 취해, 공이 떠난 뒤 라켓이 따라오는
   *   한 박자 밀림이 있었습니다. 0.07초 동안은 셔틀을 타점에 그대로 둔 뒤 스윙과 동시에 발사합니다. */
  G.sh.serveHold = false; G.sh.vx = G.sh.vy = G.sh.vz = 0;
  G.servePend = { at: G.now + SERVE_IMPACT_S, who: 'me', from, vel: res.vel, short, sign };
  ui.hint('');
}

function aiServe() {
  if (G.phase !== 'serve' || G.match.server !== 'ai') return;
  G.match.rules.served += 1;
  const sign = G.match.serveTargetSign();
  const short = Math.random() < 0.45;
  /* v1.26.1 — 초보 AI는 서브도 앞쪽으로 살짝 짧게(받기 쉬운 위치) — 다만 유효 서비스 박스 안에서만 */
  const svd = activeDiff().shuttle || 1;
  const shortZ = svd < 1 ? 2.32 + Math.random() * 0.38 : 2.25 + Math.random() * 0.55;
  const longZ = svd < 1 ? 3.95 + Math.random() * 0.5 : 4.9 + Math.random() * 0.7;
  const wantX = short ? (0.8 + Math.random() * 0.45) : (1.25 + Math.random() * 0.55);
  const preferred = { x: sign * wantX, z: -(short ? shortZ : longZ) };
  const from = qServeFrom({ x: G.sh.x, y: G.sh.y, z: G.sh.z });
  const res = solveServeGuaranteed(from, 'ai', short, preferred);
  let vel = res.vel;
  /* v1.27.1 — 초보 감속 보정: 예전에는 해를 구한 뒤 속도를 곱해(0.78) 궤적을 망가뜨려
   *  숏서비스라인 앞에 떨어지거나 박스 밖으로 나갔습니다. 이제는 감속한 속도로
   *  실제 착지점을 다시 계산해, 박스 안에 충분한 여유(12cm 이상)로 들어갈 때만 적용합니다. */
  const svMul = activeDiff().shuttle || 1;
  if (svMul < 1) {
    const slow = qServeVel({ vx: vel.vx * svMul, vy: vel.vy * (0.6 + 0.4 * svMul), vz: vel.vz * svMul });
    const chk = serveTargetCheck(from, slow, 'ai');
    if (chk.clean && chk.margin >= 0.12) vel = slow;
  }
  /* v1.25.1 — AI도 나와 같은 백핸드 숏서브 궤적으로: 숏은 톡 밀어내고 롱은 언더로 띄움 */
  opponent.athlete.swing(short ? 'serve' : 'lift', { impactAt: SERVE_IMPACT_S });   // v1.28.91 — AI 서브도 발사 순간 임팩트
  G.rallyShots = 0;
  G.sh.serveHold = false; G.sh.vx = G.sh.vy = G.sh.vz = 0;
  /* v1.29.24 — [스윙-타격 싱크] AI 서브도 임팩트 프레임에 맞춰 발사(즉시 발사 + 늦은 스윙 제거) */
  G.servePend = { at: G.now + SERVE_IMPACT_S, who: 'ai', from, vel, target: res.target, sign };
  G.serveDelay = 1e9;             // 발사 전까지 aiServe 재진입 금지
}

/* v1.29.24 — 서브 발사 예약 처리: 스윙 임팩트 프레임과 같은 시각에 공을 띄웁니다 */
function pumpServePend() {
  const sp = G.servePend;
  if (!sp || G.now < sp.at) return;
  G.servePend = null;
  if (sp.who === 'me') {
    launch(sp.from, sp.vel, 'me', sp.short ? '서브' : '롱서브', 'serve');
    G.phase = 'rally';
    G.lastHit = 'me';
    G.sh.serve = true;
    G.sh.serveTargetSign = sp.sign;
    onMyHitPrediction();
    ui.setRally(G.rallyShots);
    if (isOnline()) sendMyHit({ kind: 'serve', q: 'good', serve: true });
    if (save.flags && !save.flags.served) { save.flags.served = true; persist(); }
    if (G.tutorial) tutorialServe(sp.short ? 'short' : 'long');
  } else {
    launch(sp.from, sp.vel, 'ai', '서브', 'serve');
    G.sh.serve = true;
    G.sh.serveTargetSign = sp.sign;
    G.phase = 'rally';
    G.lastHit = 'ai';
    sfx.hit('serve', 0.9);
    onAiHitPrediction(sp.target);
    ui.setRally(G.rallyShots);
  }
}

function addCoinsLater(n) {
  n = Math.round(n || 0);
  if (!n) return;
  G.coinsEarned = (G.coinsEarned || 0) + n;
  if (G.matchStats) G.matchStats.coins = (G.matchStats.coins || 0) + n;
}
/* v1.29.24 — 골드 폭주 차단: 랠리 5/10/15타 보너스·피버 보너스는 DIFF_REWARD 배율 밖 '후가산'
 *  (종료 정산 때 배율을 곱하지 않고 그대로 더합니다) — 108~707G → ~69~243G */
function addPostCoins(n) {
  n = Math.round(n || 0);
  if (!n) return;
  G.coinsPost = (G.coinsPost || 0) + n;
  if (G.matchStats) G.matchStats.coins = (G.matchStats.coins || 0) + n;
}

/* v1.28.19 — 콤보 3·5·10 도달: 바닥 링·스파크 버스트 + 화면 번쩍임 + 타격음 상승 + 코인 보너스
 *  콤보 유지 중에는 이동·스매시 리듬 버프(2/4/7%)가 붙고, 이펙트 색은 장착 스킨 최고 등급을 따릅니다. */
function comboReach(tier, pos, vel) {
  const color = COMBO_COLORS[racketGrade()] || '#c6f24e';
  G.comboBuff = tier;
  const p = new THREE.Vector3(pos.x, pos.y, pos.z);
  const d = vel ? new THREE.Vector3(vel.vx, vel.vy, vel.vz).normalize() : new THREE.Vector3(0, 1, 0);
  fx.smash(p, racket().effect, 1.25 + tier * 0.07, d, { evo: G.evo || 0, style: 'burst' });
  fx.aura(p, color, 1.15 + tier * 0.05);
  screenFlash(color, tier >= 10 ? 0.42 : (tier >= 5 ? 0.3 : 0.2));
  G.shake = Math.max(G.shake || 0, 0.008 + tier * 0.002);
  ui.comboBurst(tier, color);
  ui.callout(tier + ' COMBO!', 'perfect', 950);
  sfx.combo(tier >= 10 ? 6 : (tier >= 5 ? 4 : 3));
  addCoinsLater(COMBO_COINS[tier] || 0);
  if (G.matchStats) G.matchStats.comboBonus = (G.matchStats.comboBonus || 0) + (COMBO_COINS[tier] || 0);
  if (G.matchStats) G.matchStats.comboMax = Math.max(G.matchStats.comboMax || 0, tier);
}
function comboBuffPct() { return G.comboBuff ? (COMBO_BUFF[G.comboBuff] || 0) : 0; }

/* ============================================================
 * v1.28.19 — 시그니처 2종
 *  A. 시속 전광판(km/h) · 인생 스매시 슬로모션 리플레이 · 9:16 공유 카드
 *  B. 실전 전술 챌린지 (일일 3개 · 아레나 티어별 도전 단계)
 * ============================================================ */

/* ---------------- A1. 시속 전광판 + 인생 스매시 리플레이 녹화 ---------------- */
const REPLAY_CFG = { pre: 30, post: 60, stride: 24, cap: 180, slow: 0.35 };
const replayRing = new Float32Array(REPLAY_CFG.cap * REPLAY_CFG.stride);
let replayHead = 0;
let replayCount = 0;

function initReplayForMatch() {
  replayHead = 0; replayCount = 0;
  G.replayPending = null;
  G.replay = { best: null, keep: null, playing: null, buf: null };
}

/* 매 프레임 가벼운 좌표·회전 스냅샷만 링버퍼에 기록 (새 객체 할당 없음 · GC 방지) */
function recordReplayFrame() {
  const s = G.sh;
  const o = replayHead * REPLAY_CFG.stride;
  replayRing[o] = s.x; replayRing[o + 1] = s.y; replayRing[o + 2] = s.z;
  replayRing[o + 3] = s.vx; replayRing[o + 4] = s.vy; replayRing[o + 5] = s.vz;
  replayRing[o + 6] = s.landed ? 1 : 0;
  replayRing[o + 7] = P.x; replayRing[o + 8] = P.z; replayRing[o + 9] = P.jy || 0; replayRing[o + 10] = G.bodyYaw || 0;
  replayRing[o + 11] = opponent.x || 0; replayRing[o + 12] = opponent.z || 0;
  replayRing[o + 13] = camera.position.x; replayRing[o + 14] = camera.position.y; replayRing[o + 15] = camera.position.z;
  replayRing[o + 16] = G.camLook.x; replayRing[o + 17] = G.camLook.y; replayRing[o + 18] = G.camLook.z;
  replayRing[o + 19] = P.air ? 1 : 0;
  replayHead = (replayHead + 1) % REPLAY_CFG.cap;
  if (replayCount < REPLAY_CFG.cap) replayCount += 1;

  const rp = G.replay;
  if (!rp) return;
  if (G.replayPending) {
    startReplayCapture(G.replayPending);
    G.replayPending = null;
  } else if (rp.keep && rp.keep.n < rp.keep.total) {
    appendReplayCapture();
  }
}

function startReplayCapture(info) {
  const rp = G.replay;
  if (!rp) return;
  const pre = REPLAY_CFG.pre, post = REPLAY_CFG.post, stride = REPLAY_CFG.stride, cap = REPLAY_CFG.cap;
  const total = pre + 1 + post;
  if (!rp.buf) rp.buf = new Float32Array(total * stride);
  const buf = rp.buf;
  // 바로 앞 pre 프레임 + 현재(히트) 프레임을 복사
  const avail = Math.min(pre + 1, replayCount || 1);
  for (let j = 0; j < avail; j++) {
    const srcIdx = (replayHead - avail + j + cap * 2) % cap;
    const so = srcIdx * stride, dOff = j * stride;
    for (let k = 0; k < stride; k++) buf[dOff + k] = replayRing[so + k];
  }
  const hitIndex = avail - 1;
  rp.keep = { info, buf, n: avail, hitIndex, total: hitIndex + 1 + post };
  rp.best = Object.assign({}, info, { buf, n: avail, hitIndex });
}

function appendReplayCapture() {
  const rp = G.replay;
  const keep = rp && rp.keep;
  if (!keep) return;
  const stride = REPLAY_CFG.stride;
  const srcIdx = (replayHead - 1 + REPLAY_CFG.cap) % REPLAY_CFG.cap;
  const so = srcIdx * stride, dOff = keep.n * stride;
  for (let k = 0; k < stride; k++) keep.buf[dOff + k] = replayRing[so + k];
  keep.n += 1;
  rp.best = Object.assign({}, keep.info, { buf: keep.buf, n: keep.n, hitIndex: keep.hitIndex });
  if (keep.n >= keep.total) rp.keep = null;
}

function finalizeReplayCapture() {
  const rp = G.replay;
  if (!rp) return;
  if (rp.keep && rp.keep.n > rp.keep.hitIndex + 2) {
    rp.best = Object.assign({}, rp.keep.info, { buf: rp.keep.buf, n: rp.keep.n, hitIndex: rp.keep.hitIndex });
  }
  rp.keep = null;
}

function replayInfo() {
  const rp = G.replay;
  if (!rp || !rp.best) return null;
  const b = rp.best;
  return { kmh: b.kmh, type: b.type, label: b.label, n: b.n, hitIndex: b.hitIndex, dur: +(b.n / 60 / REPLAY_CFG.slow).toFixed(2) };
}

/* 내 스매시 계열 타격 — 물리 속도 × 3.6 = km/h · 전광판 배지 · 개인 기록 갱신 */
function speedBoardOnHit(type, kmh, contact, vel, targetX, targetZ) {
  if (kmh <= 0) return;
  const smash = SPEED_BADGE.smashShots.indexOf(type) >= 0;
  const prev = save.record.bestSpeedKmh || 0;
  const isRecord = kmh > prev;
  if (isRecord) {
    save.record.bestSpeedKmh = kmh;
    if (smash) save.record.bestSmashKmh = Math.max(save.record.bestSmashKmh || 0, kmh);
    persist();
  }
  ui.speedBadge(kmh, shotLabel(type), isRecord);
  G.speedBadgeUntil = (G.now || 0) + 1.5;   // 게임 시간 기준 1.5초 뒤 숨김
  if (!smash) return;
  // 경기 최고 스매시 1샷 → 리플레이 저장 트리거
  const ms = G.matchStats || (G.matchStats = {});
  if (kmh > (ms.bestSmashKmh || 0)) {
    ms.bestSmashKmh = kmh;
    ms.bestSmash = { kmh, type, label: shotLabel(type), q: G.sh.hitQuality || '', contact: { x: contact.x, y: contact.y, z: contact.z }, vel: { vx: vel.vx, vy: vel.vy, vz: vel.vz }, targetX, targetZ };
    G.replayPending = { kmh, type, label: shotLabel(type), combo: G.combo || 0 };
  }
}

/* ---------------- A2. 슬로모션 3D 리플레이 재생 ---------------- */
function playBestSmashReplay() {
  const rp = G.replay;
  if (!rp || !rp.best || !rp.best.buf || rp.best.n < 8) { toast('아직 인생 스매시 기록이 없어요'); return false; }
  finalizeReplayCapture();
  const b = rp.best;
  rp.playing = { t: 0, n: b.n, hitIndex: b.hitIndex, info: b, shownHit: false };
  ui.hideResult();
  ui.showHud(false);
  ui.showTacticHud(false);
  ui.hint('');
  ui.clearCallout();
  shuttleView.setLanding(0, 0, true, 0);
  ui.showReplay(true, { kmh: b.kmh, label: b.label, sub: b.label + (G.matchStats && G.matchStats.comboMax ? ' · 최고 콤보 ' + G.matchStats.comboMax : '') });
  // 리플레이에서는 내 선수가 화면에 보이도록 (1인칭 시점이어도)
  rig.setVisible(false);
  playerBody.root.visible = true;
  return true;
}

function skipReplay() {
  if (G.replay && G.replay.playing) stopReplay();
}

function stopReplay() {
  const rp = G.replay;
  if (!rp || !rp.playing) return;
  rp.playing = null;
  ui.showReplay(false);
  applyView();                        // 원래 시점·아바타 보이기 복원
  if (G.phase === 'over') ui.reopenResult();
}

const _rpSh = { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, landed: false, letCord: false };
const _rpCam = new THREE.Vector3();
const _rpLook = new THREE.Vector3();
function updateReplay(rawDt) {
  const rp = G.replay;
  const pl = rp && rp.playing;
  if (!pl) return;
  const stride = REPLAY_CFG.stride;
  const b = pl.info;
  const buf = b.buf;
  pl.t += rawDt * REPLAY_CFG.slow;          // 슬로모션 배속 (0.35× — 천천히 재생)
  const f = Math.min(b.n - 1, pl.t * 60);
  const i0 = Math.floor(f), i1 = Math.min(b.n - 1, i0 + 1), fr = f - i0;
  const o0 = i0 * stride, o1 = i1 * stride;
  const L = (k) => buf[o0 + k] + (buf[o1 + k] - buf[o0 + k]) * fr;

  // 셔틀콕
  _rpSh.x = L(0); _rpSh.y = L(1); _rpSh.z = L(2);
  _rpSh.vx = L(3); _rpSh.vy = L(4); _rpSh.vz = L(5);
  _rpSh.landed = buf[o0 + 6] > 0.5;
  _rpSh.letCord = false;
  shuttleView.update(rawDt * REPLAY_CFG.slow, _rpSh);

  // 선수 · 상대
  playerBody.root.position.set(L(7), L(9), L(8));
  playerBody.root.rotation.y = L(10);
  playerBody.update(rawDt * REPLAY_CFG.slow, { speed: 0, faceYaw: L(10), ready: 1, crouch: 0.34, jump: Math.max(0, L(9)) });
  opponent.athlete.root.position.set(L(11), 0, L(12));
  opponent.athlete.root.visible = true;

  // 히트 순간 — 스윙 자세 + 임팩트 연출 + km/h 등장
  if (!pl.shownHit && i0 >= b.hitIndex) {
    pl.shownHit = true;
    const poseType = b.type === 'jumpSmash' || b.type === 'jumpCut' ? 'jumpSmash' : (b.type === 'kill' ? 'kill' : 'smash');
    playerBody.swing(poseType, { impactAt: 0.05 });
    ui.replayHit({ kmh: b.kmh, label: b.label });
    try { sfx.hit('smash', 1.1); } catch (e) { /* 무음 */ }
    screenFlash('#ffd24a', 0.22);
  }

  // 시네마틱 카메라 — 방송 리플레이풍 옆 시점: 타점 옆에서 셔틀 궤적을 따라 상대 코트로 팬
  const h0 = b.hitIndex * stride;
  const cx = buf[h0], cy = buf[h0 + 1], cz = buf[h0 + 2];
  const prog = Math.min(1, f / Math.max(1, b.n - 1));
  const sideX = cx > 0.4 ? -1 : 1;
  _rpCam.set(cx + sideX * (0.85 - prog * 0.2), 2.6 + prog * 0.1, cz - 5.0 + prog * 0.9);
  _rpLook.set(cx * 0.5 + _rpSh.x * 0.18, 1.65 + prog * 0.1, cz + 3.0);
  camera.position.copy(_rpCam);
  camera.lookAt(_rpLook);
  camera.fov = 60 - prog * 4;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();

  ui.setReplayProgress(Math.min(1, f / Math.max(1, b.n - 1)));
  if (f >= b.n - 1) stopReplay();
}

/* ---------------- A3. 9:16 공유 카드 ---------------- */
function shareCardData() {
  const ms = G.matchStats || {};
  const best = ms.bestSmash || null;
  const m = G.match;
  const win = m && m.winner ? m.winner === 'me' : null;
  /* v1.28.33 — 경기 종료 뒤에는 points 가 0:0 으로 초기화되므로 마지막 세트 기록을 먼저 읽습니다 */
  const lastSet = m ? (m.setHistory && m.setHistory.length ? m.setHistory[m.setHistory.length - 1] : m.points) : null;
  const sets = lastSet ? (lastSet.me + ' : ' + lastSet.ai) : '';
  const arena = arenaOf(save.trophy || 0);
  return {
    kmh: best ? best.kmh : (save.record.bestSmashKmh || 0),
    shotLabel: best ? best.label : '스매시',
    comboMax: ms.comboMax || G.comboBest || 0,
    arenaName: arena.name,
    trophy: save.trophy || 0,
    win,
    score: sets,
    racket: racket(),
    racketName: (BODIES[racket().body] || {}).name || '내 라켓',
    level: (save.profile && save.profile.level) || 1,
    date: cardDateStr(),
    url: 'csw42060713-byte.github.io/badminton-rally-3d',
  };
}

function openShareCard() {
  const data = shareCardData();
  const canvas = renderShareCard(data);
  canvas.id = 'sharecard-canvas';
  ui.openShareCard(canvas, data);
  return { ok: true, w: canvas.width, h: canvas.height, data };
}

/* ---------------- B. 실전 전술 챌린지 (일일 3개 · 아레나 티어별) ---------------- */
function freshRallyTrack() {
  return { serveMe: false, shots: [], defendedSmash: 0, oppLastType: null };
}

/* v1.28.57 — 오늘의 전술 도전: 누적형 장기 목표 3개(매일 랜덤) · 3/3 완료 시 🔑 열쇠 1개 수령 */
function tacticFreshMeta(sameDay, prev) {
  const m = (sameDay && prev && typeof prev === 'object') ? prev : {};
  return {
    cleanStreak: Math.max(0, m.cleanStreak | 0),
    cleanBest: Math.max(0, m.cleanBest | 0),
  };
}
function ensureTacticChallenges() {
  const c = save.challenge || (save.challenge = { date: '', arena: -1, ids: [], progress: {}, cleared: [], meta: {}, keyClaimed: false });
  const date = todayKey();
  const okIds = Array.isArray(c.ids) && c.ids.length >= 1 && c.ids.length <= 3 && c.ids.every((id) => !!tacticChallenge(id));
  if (c.date !== date || !okIds) {
    const sameDay = c.date === date;
    const prevProg = (sameDay && c.progress && typeof c.progress === 'object') ? c.progress : {};
    const ids = dailyTacticIds(date, arenaIndex(save.trophy || 0));
    const progress = {};
    const cleared = [];
    ids.forEach((id) => {
      const def = tacticChallenge(id);
      const p = sameDay ? Math.min(def.goal, Math.max(0, Math.round(prevProg[id] || 0))) : 0;
      progress[id] = p;
      if (p >= def.goal) cleared.push(id);
    });
    save.challenge = { date, arena: arenaIndex(save.trophy || 0), ids, progress, cleared, meta: tacticFreshMeta(sameDay, c.meta), keyClaimed: !!(sameDay && c.keyClaimed) && sameDay && c.date === date ? !!c.keyClaimed : false };
    persist();
  }
  if (!c.meta || typeof c.meta !== 'object') c.meta = { cleanStreak: 0, cleanBest: 0 };
  if (c.meta.cleanBest == null) c.meta.cleanBest = 0;
  if (typeof c.keyClaimed !== 'boolean') c.keyClaimed = false;
  return save.challenge;
}

function challengeState() {
  const c = ensureTacticChallenges();
  const list = c.ids.map((id) => {
    const def = tacticChallenge(id);
    const p = Math.min(def.goal, Math.max(0, c.progress[id] || 0));
    const done = c.cleared.indexOf(id) >= 0 || p >= def.goal;
    return { id, name: def.name, icon: def.icon, desc: def.desc, goal: def.goal, tier: def.tier, progress: p, done, coin: 0 };
  });
  const active = list.find((x) => !x.done) || null;
  const doneCount = list.filter((x) => x.done).length;
  const allDone = doneCount >= list.length && list.length > 0;
  return { date: c.date, ids: c.ids.slice(), cleared: c.cleared.slice(), list, active, doneCount, total: list.length, allDone,
    keyClaimed: !!c.keyClaimed, keyReady: allDone && !c.keyClaimed, keyReward: TACTIC_KEY_REWARD };
}

/** 오늘의 전술 도전 항목 진행률 +n — 목표 도달 시 완료 처리(보상은 3/3 완료 후 열쇠로 한 번에) */
function bumpTactic(id, n, opt) {
  if (G.training || !G.match || isOnline()) return false;
  const c = ensureTacticChallenges();
  if ((c.ids || []).indexOf(id) < 0) return false;
  if (c.cleared.indexOf(id) >= 0) return false;
  const def = tacticChallenge(id);
  const before = Math.min(def.goal, Math.max(0, c.progress[id] || 0));
  const after = Math.min(def.goal, before + (n == null ? 1 : n));
  c.progress[id] = after;
  if (after >= def.goal) {
    c.cleared.push(id);
    if (opt !== 'silent') {
      ui.tacticClear(def, challengeState());
      G.tacticClearUntil = (G.now || 0) + 1.8;
      screenFlash('#ffd24a', 0.26);
      try { sfx.combo(5); if (sfx.clap) sfx.clap(0.6); } catch (e) { /* 무음 */ }
      if (G.matchStats) (G.matchStats.tacticCleared || (G.matchStats.tacticCleared = [])).push({ id, name: def.name, icon: def.icon, coin: 0 });
    }
    persist();
    refreshTacticHud();
    return true;
  }
  persist();
  refreshTacticHud();
  return false;
}

/** 3/3 완료 후 '🔑 열쇠 1개 받기!' — 하루 1한도 · 중복 수령 차단 · 자정 리셋(ensure 에서 새 날로) */
function claimTacticKey() {
  const c = ensureTacticChallenges();
  const st = challengeState();
  if (c.keyClaimed) return { ok: false, reason: 'claimed', keys: keysCount() };
  if (!st.allDone) return { ok: false, reason: 'progress', done: st.doneCount, total: st.total, keys: keysCount() };
  c.keyClaimed = true;
  const k = addKeys(TACTIC_KEY_REWARD);
  persist();
  refreshTacticHud();
  try { ui._updateTopBar(); } catch (e) { /* 무시 */ }
  try { sfx.buy(); } catch (e) { /* 무음 */ }
  return { ok: true, keysAdded: TACTIC_KEY_REWARD, keys: keysCount(), keyTotal: k };
}

function refreshTacticHud() {
  const st = challengeState();
  if (G.match && G.phase !== 'menu' && !G.training && !G.feeder && !isOnline()) {
    ui.showTacticHud(true);
    ui.setTacticHud(st);
  } else {
    ui.showTacticHud(false);
  }
  ui.renderTacticStrip(st);
  if (ui._tsOpen) ui.refreshTacticSheet && ui.refreshTacticSheet(st);
  return st;
}

/* 내 타격을 랠리 기록에 남김 — 모든 미션 판정의 근거 */
function trackMyHit(type, targetX, targetZ, contact) {
  if (G.training || !G.match) return;
  const t = G.rallyTrack || (G.rallyTrack = freshRallyTrack());
  if (t.oppLastType && SPEED_BADGE.smashShots.indexOf(t.oppLastType) >= 0) t.defendedSmash += 1;
  t.oppLastType = null;
  t.shots.push({ type, tx: targetX, tz: targetZ, cx: contact.x });
  if (t.shots.length > 24) t.shots.shift();
  /* v1.28.57 — '스매시 50회': 스매시 계열(점프 스매시·점프 컷 포함) 타구 성공마다 누적 */
  if (SPEED_BADGE.smashShots.indexOf(type) >= 0) bumpTactic('t_smash50', 1);
}

/* 한 랠리가 끝나 득점이 확정된 순간 미션 진행률 판정 */
function tacticOnPoint(who, reason) {
  if (!G.match || G.training || isOnline()) return;
  const c = ensureTacticChallenges();
  const t = G.rallyTrack || freshRallyTrack();
  const shots = t.shots || [];
  const last = shots.length ? shots[shots.length - 1] : null;
  const lastType = (G.lastHit === 'me' && G.lastShotType) ? G.lastShotType : (last ? last.type : null);
  const won = who === 'me';
  const cleanWin = won && (reason === 'IN' || reason === '서브 에이스');

  // 무범실 연속 득점 스트릭 (실점하면 리셋 · 날짜가 바뀌면 ensure 에서 새로 시작)
  const streak = won ? ((c.meta.cleanStreak || 0) + 1) : 0;
  c.meta.cleanStreak = streak;
  if (streak > (c.meta.cleanBest || 0)) c.meta.cleanBest = streak;

  const ids = c.ids || [];
  const add = (id, n) => { if (ids.indexOf(id) >= 0 && c.cleared.indexOf(id) < 0) bumpTactic(id, n); };
  if (ids.indexOf('t_clean5') >= 0 && c.cleared.indexOf('t_clean5') < 0) bumpTactic('t_clean5', Math.max(0, Math.min(5, (c.meta.cleanBest || 0)) - (c.progress.t_clean5 || 0)));
  if (cleanWin && lastType && ['drop', 'crossDrop', 'jumpDrop', 'hairpin', 'crossHairpin', 'net'].indexOf(lastType) >= 0) add('t_drop15', 1);
  if (cleanWin && t.serveMe && (G.rallyShots || 0) <= 3 && lastType && ['push', 'drive', 'smash', 'jumpSmash', 'jumpCut', 'kill'].indexOf(lastType) >= 0) add('t_three15', 1);
  if (cleanWin && shots.length >= 3) {
    const prev = shots.slice(0, -1);
    const corners = {};
    prev.forEach((s) => { if (Math.abs(s.tx) >= 0.75) corners[(s.tx >= 0 ? 'L' : 'R') + (s.tz < 2.9 ? 'F' : 'B')] = 1; });
    const before = shots[shots.length - 2];
    const diag = lastType === 'crossDrop' || lastType === 'crossHairpin' || lastType === 'jumpCut'
      || (SPEED_BADGE.smashShots.indexOf(lastType) >= 0 && before && Math.sign(last.tx) !== Math.sign(before.tx) && Math.abs(last.tx) >= 1.1);
    if (Object.keys(corners).length >= 2 && diag) add('t_corner20', 1);
  }
  if (cleanWin && (t.defendedSmash || 0) >= 2 && lastType && ['clear', 'drive', 'push', 'smash', 'jumpSmash', 'jumpCut', 'kill', 'cut'].indexOf(lastType) >= 0) add('t_defend10', 1);
  persist();
  refreshTacticHud();
}

function launch(from, vel, who, label, sound) {
  const s = G.sh;
  s.x = from.x; s.y = from.y; s.z = from.z;
  s.vx = vel.vx; s.vy = vel.vy; s.vz = vel.vz;
  s.t = 0; s.landed = false; s.net = false; s.letCord = false; s.caught = false;
  s.serveHold = false; s.serve = false;
  G.shFx = null;
  shuttleView.show(s, shScale());
  G.lastHit = who;
  G.lastHitAt = G.now;
  G.lastShotKind = label;
  G.netFault = false;
  G.rallyShots = (G.rallyShots || 0) + 1;
  G.rally = G.rallyShots;
  if (sound !== 'none') sfx.hit(sound || 'clear', 1);
}

/* ---------------- 점프 · 슬라이딩 (v1.6) ----------------
 *  점프: 실제 포물선(중력 9.8)으로 체공해 1인칭 시선·3인칭 몸이 함께 올라가고,
 *        체공 중 ↓ 스와이프는 타점이 높아진 진짜 점프 스매시가 됩니다.
 *  슬라이딩: 착지 지점이 멀고 시간이 없을 때 앞발을 뻗어 코트를 미끄러지는
 *            런지 슬라이드 — 바닥 자국·먼지·복귀 동작이 따라붙습니다.
 */
const JUMP_V0 = 3.78;          // 최고 높이 ≈ 0.68m · 체공 ≈ 0.92s (꼭대기에서 중력이 약해지는 체공감)
const JUMP_G = 9.8;
const JUMP_HANG_MIN = 0.46;    // 꼭대기에서 남는 중력 비율 — 작을수록 오래 떠 있습니다
/* v1.28.37 — 착지 흡수 곡선: 닿은 직후 0.07초는 빠르게 압축(충격 비례)하고
 *  이후 0.40초에 걸쳐 smoothstep 으로 부드럽게 풀립니다. 예전의 선형 0.30초 감쇠는
 *  압축이 늦게 정점을 찍고(0.12초) 회복이 일정해 '퉁통 튕기는' 느낌이었습니다. */
const LAND_DOWN = 0.07, LAND_UP = 0.40;
function landCurve(t, impact) {
  const amp = 0.66 + 0.34 * Math.max(0, Math.min(1, impact == null ? 1 : impact));
  if (t <= LAND_DOWN) return amp * Math.sin(Math.max(0, t / LAND_DOWN) * Math.PI * 0.5);
  const u = Math.max(0, Math.min(1, (t - LAND_DOWN) / LAND_UP));
  return amp * (1 - u * u * (3 - 2 * u));
}

function canJump() {
  if (G.pause) return false;
  if (G.phase !== 'rally') return false;
  if (P.air || P.jy > 0.02) return false;
  if (P.jumpCd > 0.12) return false;   // 착지 직후 짧은 쿨다운만 — 연타로 이어 뛸 수 있게
  if (P.stamina < 4) return false;
  return true;
}

function jump() {
  if (G.phase !== 'rally') { P.jumpBlock = 'phase'; return false; }
  if (P.air || P.jy > 0.02) {
    // 체공 중 누름 → 착지 직전 0.12초 입력 버퍼에 기억(연타 씹힘 방지)
    P.jumpQueuedAt = G.now;
    P.jumpBufferSaved = (P.jumpBufferSaved || 0) + 1;
    P.jumpBlock = 'air';
    return false;
  }
  if (P.jumpCd > 0.12) {
    P.jumpQueuedAt = G.now;
    P.jumpBufferSaved = (P.jumpBufferSaved || 0) + 1;
    P.jumpBlock = 'cool';
    return false;
  }
  if (P.stamina < 4) { P.jumpBlock = 'stamina'; ui.callout('체력 부족', 'late small', 620); return false; }
  if (G.pause) { P.jumpBlock = 'pause'; return false; }
  // 슬라이딩 중이면 점프로 전환(미끄러지다 튀어오르기)
  if (P.slide) { P.slide = null; P.slideCd = Math.max(P.slideCd || 0, 0.2); }
  P.jumpBlock = null;
  P.jumpQueuedAt = 0;
  /* v1.29.27 — 🦶 후위 포핸드 코너 '차이나 점프': 양발 도약 → 양발 동시 착지(가위차기 대신).
   *  후위 백핸드는 기존 가위차기(라운드 더 헤드) 그대로. */
  P.jumpCorner = (P.corner && G.now - (P.cornerAt || -9) < 2.2) ? P.corner.key : footCornerOf(P.x, P.z).key;
  P.jumpTwoFoot = P.jumpCorner === 'rearFH' ? 1 : 0;
  P.air = true;
  P.jy = 0.001;
  P.jvy = JUMP_V0;
  P.jumpCd = 0.30;
  P.jumpWind = 1;                 // 도약 직전 웅크렸다가 풀리는 동작
  P.land = 0;
  P.landT = -1;                   // v1.28.37 — 새 도약이 시작되면 이전 착지 흡수 곡선을 끝냄
  P.jumps = (P.jumps || 0) + 1;
  P.lastJumpAt = G.now;
  P.stamina = Math.max(0, P.stamina - 5.6 * G.stats.staminaDrain);   // v1.28.67 — 점프 소모 3.0→5.6
  P.stepT = 0; P.stepHold = 0; P.recoverT = 0;
  sfx.jump();
  fx.dust(_dustV.set(P.x, 0.06, P.z), '#c6d6cc');
  ui.callout('점프!', 'good small', 380);
  return true;
}

function updateJump(dt) {
  if (P.jumpCd > 0) P.jumpCd = Math.max(0, P.jumpCd - dt);
  if (P.jumpWind > 0) P.jumpWind = Math.max(0, P.jumpWind - dt / 0.10);
  /* v1.28.37 — 착지 흡수: 닿은 순간부터 landCurve 로 압축→회복(미끄러짐 착지는 기존 선형 감쇠 유지) */
  if (P.landT >= 0) {
    P.landT += dt;
    if (P.landT >= LAND_DOWN + LAND_UP) { P.landT = -1; P.land = 0; }
    else P.land = landCurve(P.landT, P.landImpact);
  } else if (P.land > 0) P.land = Math.max(0, P.land - dt / 0.30);
  // 착지 바운스 — 1인칭 눈높이가 살짝 가라앉았다 튀어오릅니다
  P.camDipV = P.camDipV || 0;
  if (P.camDip) {
    P.camDipV += (-P.camDip) * 210 * dt;
    P.camDipV *= Math.pow(0.02, dt);
    P.camDip += P.camDipV * dt;
    if (Math.abs(P.camDip) < 0.0005 && Math.abs(P.camDipV) < 0.002) { P.camDip = 0; P.camDipV = 0; }
  }
  if (!P.air) return;
  // 꼭대기에서는 중력이 약해져 살짝 떠 있는 체공감, 내려올 때는 다시 무거워집니다
  const hang = Math.min(1, Math.abs(P.jvy) / 1.45);
  const g = JUMP_G * (JUMP_HANG_MIN + (1 - JUMP_HANG_MIN) * hang);
  P.jvy -= g * dt;
  P.jy += P.jvy * dt;
  if (P.jy <= 0) {
    const impact = Math.min(1, Math.abs(P.jvy) / 4.2);
    P.jy = 0;
    P.air = false;
    P.jvy = 0;
    P.land = 0;
    P.landT = 0;                   // v1.28.37 — 착지 흡수 곡선 시작
    P.landImpact = impact;
    P.landT0 = G.now;
    P.camDip = -0.10 * impact;     // 1인칭 착지 바운스
    P.recoverT = Math.max(P.recoverT, 0.2);
    anchorStep();
    sfx.landHeavy();
    fx.dust(_dustV.set(P.x, 0.06, P.z), '#c6d6cc');
    /* v1.28.78 — 입력 버퍼(0.12초): 착지 직전 0.12초 안의 점프 탭은 기억했다가 착지 "즉시" 실행(지연 0·씹힘 0) */
    if (P.jumpQueuedAt && G.now - P.jumpQueuedAt < FEEL.INPUT_BUFFER_S) {
      P.jumpQueuedAt = 0;
      P.jumpCd = 0;
      if (G.phase === 'rally' && jump()) P.jumpBufferHits = (P.jumpBufferHits || 0) + 1;
    }
  }
}

/* v1.29.24 — 🦶 부드러운 스텝(연속 이동) 상수.
 *  v1.29.24 까지는 한 걸음마다 `lerp(from,to,e(k))` 로 위치를 다시 계산해
 *  걸음 경계마다 속도가 0 → 5m/s 스파이크 → 0 으로 톱니처럼 출렁였고(1프레임 완전 정지 포함),
 *  손을 놓으면 그 프레임에 속도가 즉시 0으로 끊겼습니다. 이제 걸음 "리듬"(stepKind·stepT·footPhase)은
 *  그대로 두고 루트 이동만 연속 속도로 적분합니다. */
const STEP_ACCEL_TAU = 0.048;   // 출발·방향 전환: 속도가 목표로 차오르는 지수 시간상수(s)
const STEP_STOP_TAU = 0.034;    // 입력 해제: 관성 감속 시간상수(s) — 즉시 0 정지 대신 부드럽게 선 뒤 멈춤
const STEP_RECOV_SPD = 1.26;    // 홈 복귀 스텝 기준 속도(m/s) — 기존 0.32m/0.20s 사다리꼴 이징 실측 등속
/* v1.29.24 한 걸음 이징의 "평균 속도"를 그대로 재현 — 걸음마다 같은 실제 이동 속도(m/s)를 유지합니다.
 *  (v1.29.24: N=ceil(stepDur/dt)프레임 주기, 마지막 프레임 k=(N-1)dt/stepDur 의 e(k)·stepLen 만큼 이동) */
function stepCruise(stepLen, stepDur, dt) {
  const N = Math.max(1, Math.ceil(stepDur / dt - 1e-6));
  const q = Math.min(1, Math.max(0, ((N - 1) * dt) / Math.max(0.01, stepDur)));
  const eOld = q < 0.18 ? (q * q) / (0.36 * 0.91) : (q - 0.09) / 0.91;
  return Math.max(0.1, Math.min(1, eOld) * stepLen / (N * dt));
}

/* 스텝 보간 기준점을 지금 위치로 고정 — 런지·점프·슬라이딩 뒤 리커버리에서
   이전 스텝의 옛 좌표(또는 undefined)를 쓰지 않게 합니다 */
function anchorStep() {
  P.stepFromX = P.x; P.stepToX = P.x;
  P.stepFromZ = P.z; P.stepToZ = P.z;
  P.stepDur = 0.22; P.stepT = 0;
}

/** 슬라이딩 시작 — 착지 지점까지 등감속으로 미끄러져 공 앞에서 멈춥니다 */
function startSlide(tx, tz, ttl, forced) {
  const dx = tx - P.x, dz = tz - P.z;
  const d = Math.hypot(dx, dz);
  if (d < 0.35) return false;
  // 의도 검증 — 풀푸시(0.85 이상) 없이 출발한 슬라이딩은 위반으로 기록합니다
  P.slideInputMag = Math.min(1, Math.hypot(input.move.x, input.move.y));
  if (!forced) {
    P.slideIntent = (P.slideIntent || 0) + 1;
    if (P.slideInputMag < 0.8) P.slideIdleViolations = (P.slideIdleViolations || 0) + 1;
  }
  const stop = clamp(d * 0.14, 0.24, Math.max(0.22, 0.7 - tacticLevel('slideReach') * 0.06));
  const travel = Math.max(0.25, d - stop);
  const dur = clamp((ttl == null ? 0.45 : ttl) * 0.94 * (1 + tacticLevel('slideReach') * 0.06), 0.2, 0.64);
  P.slide = {
    t: 0, dur,
    x0: P.x, z0: P.z,
    dx: (dx / d) * travel, dz: (dz / d) * travel,
    ux: dx / d, uz: dz / d,
    v0: (2 * travel) / dur,
    markT: 0,
  };
  P.slideLead = Math.abs(dx) > Math.abs(dz) * 0.8 ? Math.sign(dx) || 1 : 1;
  P.slideN = (P.slideN || 0) + 1;
  P.slideT = 0;
  P.stepT = 0; P.stepHold = 0; P.recoverT = 0; P.lunge = 0.25;
  P.stamina = Math.max(0, P.stamina - 4.2 * G.stats.staminaDrain);   // v1.28.67 — 슬라이드/런지 2.2→4.2
  sfx.skid(dur);
  return true;
}

function updateSlide(dt) {
  const s = P.slide;
  if (!s) return false;
  s.t += dt;
  const k = Math.min(1, s.t / s.dur);
  const e = 1 - (1 - k) * (1 - k);      // 일정 마찰 감속(등감속)
  const b = courtBounds();
  P.x = clamp(s.x0 + s.dx * e, b.minX, b.maxX);
  P.z = clamp(s.z0 + s.dz * e, b.minZ, b.maxZ);
  P.slideT = k;
  P.footPhase = k;
  s.markT -= dt;
  if (s.markT <= 0) {
    s.markT = 0.06;
    skid.spawn(P.x - s.ux * 0.3, P.z - s.uz * 0.3, s.ux, s.uz, 0.95);
    if (Math.random() < 0.45) fx.dust(_dustV.set(P.x - s.ux * 0.3, 0.05, P.z - s.uz * 0.3), '#b9cbc0');
  }
  if (k >= 1) {
    P.slide = null;
    P.slideCd = 0.42;
    P.recoverT = 0.5;
    P.land = 0.9;
    P.landT = -1;
    anchorStep();
    sfx.skid(0.12);
  }
  return true;
}

/* ---------------- 슬라이딩 의도 판단 (v1.7) ----------------
 * v1.6의 '착지점이 멀면 자동 슬라이딩'은 제거했습니다.
 *  조이스틱을 0.85 이상 끝까지 밀고, 그 방향이 공 쪽이며, 걸어서는 닿지 않을 때만
 *  몸을 던져 미끄러집니다. 가만히 있거나 천천히 움직일 때는 절대 발동하지 않습니다.
 */
/* 지금 들어오는 공의 착지 예상점 — 가이드 UI 상태와 별개로 항상 계산합니다
 *  v1.27.1 — 같은 프레임에 수비·사이드 수비 판단이 이 값을 두 번 불러 매번 전체 궤적을
 *  재시뮬레이션했습니다. 40ms 캐시 + 재사용 객체로 바꿉니다(프레임당 simulate 2회 → 0.5회). */
const _landOut = { x: 0, z: 0, t: 0, in: true };
const _landCache = { at: -1e9, t: -1, ok: false };
function incomingLanding() {
  if (G.guide.on && G.guide.t != null) {
    _landCache.ok = false;
    _landOut.x = G.guide.x; _landOut.z = G.guide.z; _landOut.t = G.guide.t; _landOut.in = G.guide.in;
    return _landOut;
  }
  const s = G.sh;
  if (!s || s.landed || s.serveHold || G.phase !== 'rally') { _landCache.ok = false; return null; }
  if (_landCache.ok && G.now - _landCache.at < 0.04 && s.t >= _landCache.t) return _landOut;
  const r = simulate({ x: s.x, y: s.y, z: s.z }, s, { dt: 1 / 120 });
  _landOut.x = r.landX; _landOut.z = r.landZ; _landOut.t = r.t;
  _landOut.in = Math.abs(r.landX) <= COURT.SX && Math.abs(r.landZ) <= COURT.HALF_L;
  _landCache.at = G.now; _landCache.t = s.t; _landCache.ok = true;
  return _landOut;
}

function updateSlideIntent(dt, ix, iz, mag, maxSpeed) {
  const full = mag >= 0.85;
  if (full) {
    if (!(P.fullPush > 0)) P.flickAt = G.now;
    P.fullPush += dt;
  } else {
    P.fullPush = 0;
    P.flickAt = 0;
  }
  if (P.slide || P.air || P.pending) return;
  if (G.phase !== 'rally' || P.slideCd > 0 || P.stamina < 12) return;
  if (!full) return;                     // 핵심: 풀푸시가 아니면 판단 자체를 하지 않습니다
  const land = incomingLanding();
  if (!land || land.in === false) return;
  const gx = land.x - P.x, gz = land.z - P.z;
  const gd = Math.hypot(gx, gz);
  if (gd < 1.0 || gd > 3.2 * (1 + tacticLevel('slideReach') * 0.07)) return;   // 코앞이거나 너무 먼 공은 슬라이딩 대상이 아님 (전술 스킬이면 더 먼 공까지)
  if (land.t > 0.85) return;              // 아직 시간이 넉넉하면 그냥 뛰어갑니다
  if (Math.abs(land.z) >= COURT.HALF_L - 0.1) return;
  const im = Math.hypot(ix, iz) || 1;
  const dot = (ix * gx + iz * gz) / (im * gd);
  if (dot < 0.5) return;                  // 공 반대 방향으로 밀고 있으면 슬라이딩 아님
  const need = gd / Math.max(0.12, land.t);
  if (need <= maxSpeed * 1.08) return;    // 걸어서 닿으면 뛰기만 합니다
  startSlide(land.x, land.z, land.t);
}

/* ---------------- 내 스윙 ---------------- */
const SWING_INFO = {
  smash: { delay: 0.15, contactY: 2.25, label: '스매시' },
  jumpSmash: { delay: 0.12, contactY: 2.80, label: '점프 스매시' },
  jumpCut: { delay: 0.12, contactY: 2.65, label: '점프 컷' },
  jumpDrop: { delay: 0.14, contactY: 2.45, label: '점프 드롭' },
  kill: { delay: 0.15, contactY: 2.05, label: '공죽이기' },
  clear: { delay: 0.17, contactY: 2.15, label: '클리어' },
  under: { delay: 0.18, contactY: 1.05, label: '언더' },
  drop: { delay: 0.16, contactY: 1.95, label: '드롭' },
  hairpin: { delay: 0.16, contactY: 1.20, label: '헤어핀' },
  crossDrop: { delay: 0.16, contactY: 1.95, label: '크로스 드롭' },
  crossHairpin: { delay: 0.17, contactY: 1.20, label: '크로스 헤어핀' },
  push: { delay: 0.14, contactY: 1.55, label: '푸시' },
  drive: { delay: 0.14, contactY: 1.45, label: '드라이브' },
  lift: { delay: 0.17, contactY: 1.00, label: '리프트' },
  cut: { delay: 0.16, contactY: 1.05, label: '수비 커트' },   // v1.28.36 — 상대 스매시 수비 커트
};

/* 크로스 계열은 기존 직선 구질의 스윙 모션을 재사용합니다 */
const POSE_OF = { crossDrop: 'drop', crossHairpin: 'hairpin', jumpSmash: 'smash', jumpCut: 'smash', jumpDrop: 'drop', cut: 'lift' };   // v1.28.36 — 수비 커트는 낮은 수비 자세(lift 스윙) 재사용

const shotLabel = (t) => (SHOT[t] ? SHOT[t].label : t);

/* v1.28.66 — 셔틀 시간 배율: 온라인 1 · 싱글은 난이도 tempo × (튜토리얼이면 TUTORIAL_SHUTTLE_SLOW 0.65) */
function shuttleRate() {
  if (isOnline()) return 1;
  /* v1.28.91 — 초간단 튜토리얼: 단계별 배율(st.slow — 리시브 0.42 · 스매시 0.5) 로 더 느리고 높게 */
  const tutSlow = G.tutorial ? (G.tutorial.slow != null ? G.tutorial.slow : TUTORIAL_SHUTTLE_SLOW) : 1;
  return (activeDiff().tempo || 1) * tutSlow;
}
function predictAt(dtSec) {
  const s = Object.assign({}, G.sh);
  let t = 0;
  const step = 1 / 120;
  const rate = shuttleRate();
  while (t < dtSec) {
    advance(s, step);
    t += step * rate;
    if (s.landed || s.caught) break;
  }
  return s;
}

/* ---------------- 라켓 리치 (v1.7) ----------------
 * 셔틀콕과 내 몸(타점) 사이의 실제 3D 거리로 타구 성립을 판정합니다.
 *  · 서 있을 때 1.35m · 앞으로 런지하면 1.5m · 슬라이딩으로 던지면 1.65m
 *  · 타점 높이: 가슴(1.05m) 기준 아래 1.0m ~ 위 1.45m (+ 점프한 높이만큼 상승)
 *  · 내 코트 쪽(z ≤ 0.18)에서만. 이 범위 밖에서는 스와이프해도 헛스윙입니다.
 */
function racketReach() {
  if (P.slide) return REACH.lunge;
  if ((P.lunge || 0) > 0.6) return REACH.step;
  return REACH.stand;
}

/* 타점 중심 — 몸에서 살짝 앞(네트 쪽)으로 실리는 것을 반영 */
function contactOrigin() {
  return { x: P.x, y: REACH.bodyY + (P.jy || 0), z: P.z + 0.1 };
}
function reachInfo(pt) {
  const o = contactOrigin();
  const hd = Math.hypot(pt.x - o.x, pt.z - o.z);
  const dy = pt.y - o.y;
  return { hd, dy, reach: racketReach(), o };
}
function inRacketReach(pt) {
  if (!pt) return false;
  if (pt.landed || pt.caught) return false;
  if (pt.z > REACH.netSide) return false;            // 상대 코트의 공은 칠 수 없습니다
  if (pt.y < 0.28 || pt.y > 3.35) return false;
  const r = reachInfo(pt);
  if (r.hd > r.reach) return false;
  if (r.dy > REACH.high + (P.air ? 0.15 : 0)) return false;
  if (r.dy < -REACH.low) return false;
  return true;
}

/* 지금부터 maxT 안에 라켓이 닿는 첫 순간 — 너무 이른 스와이프도 짧게 기다렸다 맞습니다 */
function findContact(maxT) {
  const s = Object.assign({}, G.sh);
  const step = 1 / 120;
  const n = Math.ceil((maxT || REACH.buffer) / step);
  for (let i = 0; i <= n; i++) {
    if (i > 0) advance(s, step);
    if (s.landed || s.caught) return null;
    if (inRacketReach(s)) {
      /* v1.26.1 — 초보(tempo<1)·튜토리얼(0.65×)에서는 셔틀이 느리게 흐르므로, 같은 궤적 위의 도달 시각도
       *  같은 비율로 늘려 줍니다(안 하면 스윙이 공보다 먼저 나가 타구가 튀어 보입니다). */
      const tp = shuttleRate();
      return { t: (i * step) / tp, y: s.y, z: s.z, x: s.x, hd: reachInfo(s).hd };
    }
  }
  return null;
}

/* 전력으로 공 쪽으로 달리며 먼 공에 스와이프 — 그때만 런지 슬라이드 타구 */
function tryDiveForSwing(type, aim, power) {
  if (P.air || P.slide || P.slideCd > 0) return false;
  const mag = Math.hypot(input.move.x, input.move.y);
  if (mag < 0.85) return false;                        // 조이스틱을 끝까지 밀었을 때만
  const land = incomingLanding();
  if (!land || land.in === false) return false;
  const gx = land.x - P.x, gz = land.z - P.z;
  const gd = Math.hypot(gx, gz);
  const ix = -input.move.x, iz = -input.move.y;        // 화면 → 월드
  const im = Math.hypot(ix, iz) || 1;
  const dot = (ix * gx + iz * gz) / (im * (gd || 1));
  if (gd < 0.7 || gd > 2.8 * (1 + tacticLevel('slideReach') * 0.07) || dot < 0.45 || land.t > 1.0) return false;
  if (P.stamina < 12) return false;
  const ttl = Math.max(0.24, Math.min(0.55, land.t));
  if (!startSlide(land.x, land.z, ttl)) return false;
  P.pending = {
    type, quality: 'late', aim: aim || 0, power: power || 0.6,
    at: G.now + clamp(ttl * 0.72, 0.1, 0.4),
    contactY: G.sh.y, tech: null, jump: 0, air: false, dive: true,
  };
  P.swingCool = 0.3;
  P.stamina = Math.max(0, P.stamina - 4.8 * G.stats.staminaDrain);   // v1.28.67 — 다이브 수비 2.6→4.8
  rig.swing(POSE_OF[type] || type, {});
  playerBody.swing(type === 'jumpSmash' || type === 'jumpCut' ? type : (POSE_OF[type] || type), { impactAt: clamp(ttl * 0.72, 0.1, 0.4) });
  if (isOnline()) online.sendSwing(type);
  G.sh.target = null;
  return true;
}

function onSwing(sw) {
  if (G.pause || G.phase === 'menu' || G.phase === 'over') return;
  if (G.phase === 'serve') {
    if (G.match.server === 'me') {
      const short = sw.gesture ? sw.gesture.dir === 'down' : sw.type === 'drop';
      serve(short ? 'short' : 'long');
    }
    return;
  }
  if (G.phase !== 'rally') return;
  if (P.pending || P.swingCool > 0) {
    /* v1.28.78 — 입력 버퍼(0.12초): 직전 스윙·쿨다운이 끝나기 직전의 스와이프를 기억했다가 즉시 실행 */
    P.swingBuf = { sw, at: G.now };
    P.swingBufSaved = (P.swingBufSaved || 0) + 1;
    return;
  }
  // 네트에 걸려 죽은 공은 다시 칠 수 없습니다 (계속 쳐서 랠리가 끝나지 않던 문제)
  if (G.netFault || G.sh.caught || G.sh.landed) return;

  // 스와이프 방향·세기 + 내 코트 구역 → 구질 (앞/가운데/뒤)
  const air = P.air || P.jy > 0.12;
  const info0 = SWING_INFO[sw.type] || SWING_INFO.clear;
  const pred0 = predictAt(info0.delay);
  let type = sw.type;
  if (sw.gesture) {
    type = classifyShot({
      zone: shotZone(pred0.z),
      dir: sw.gesture.dir,
      power: sw.power,
      dist: sw.gesture.dist,
      dy: sw.gesture.dy,
      aim: sw.gesture.aim != null ? sw.gesture.aim : (sw.aim || 0),
      contactY: pred0.y,
      air,
      tutorial: !!G.tutorial,
    });
  }
  const aim = sw.aim || 0;
  const power = sw.power || 0.6;

  // 실제 접촉 지점 — 지금부터 0.34초 안에 라켓이 닿는 첫 순간을 찾습니다
  const contact = findContact(REACH.buffer);
  if (!contact) {
    // 전력으로 공 쪽에 달리며 스와이프한 경우만 런지 슬라이드로 살립니다
    if (tryDiveForSwing(type, aim, power)) return;
    whiff(sw, pred0, Math.hypot(G.sh.x - P.x, G.sh.z - P.z));
    return;
  }

  // 접촉 지점 기준으로 구역·타점을 다시 보정
  if (sw.gesture) {
    type = classifyShot({
      zone: shotZone(contact.z),
      dir: sw.gesture.dir,
      power: sw.power,
      dist: sw.gesture.dist,
      dy: sw.gesture.dy,
      aim: sw.gesture.aim != null ? sw.gesture.aim : aim,
      contactY: contact.y,
      air,
      tutorial: !!G.tutorial,
    });
  }
  /* v1.28.66 — 튜토리얼 원인별 힌트용: 방금 스와이프의 방향·세기·길이와 판정된 구질 */
  if (G.tutorial && sw.gesture) {
    G.lastSwing = { dir: sw.gesture.dir, power: sw.power, dist: sw.gesture.dist == null ? null : sw.gesture.dist, aim: aim || 0, zone: shotZone(contact.z), type };
  }

  /* v1.14 — 실전 페이크(디셉션)
   *  마지막 유효 스와이프로 정해진 실제 구질(base)에 '실제 배드민턴 기술'만 인정합니다.
   *  공은 이미 마지막 구간의 방향·세기로 정해졌고, 여기서는 스윙 연출·배지 이름만 얹습니다. */
  const fake0 = sw.gesture && sw.gesture.fake ? sw.gesture.fake : null;
  const fake = (fake0 && fakeLabel(type, fake0.kind, air)) ? fake0 : null;
  // 백핸드 — 라켓 손(월드 -x) 반대쪽(월드 +x)으로 공이 오면 몸을 가로질러 칩니다
  const backhand = (contact.x - P.x) > 0.22;
  const dcfg = activeDiff();
  const hd = contact.hd;
  const behind = contact.z < P.z - 0.45;
  let quality = 'late';
  if (hd <= dcfg.perfectR && !behind) quality = 'perfect';
  else if (hd <= dcfg.goodR) quality = 'good';
  if (behind && quality === 'perfect') quality = 'good';

  // 시그니처 기술 — 버튼으로 장전해 둔 기술을 이번 스윙에 실어 보냅니다
  let tech = null;
  if (G.techArmed) {
    const t = TECHNIQUES.find((x) => x.id === G.techArmed);
    if (t && G.techCd <= 0) {
      tech = t.id;
      G.techArmed = null;
      G.techCd = t.cd || 9;
      ui.callout(t.name, 'tech small', 620);
      sfx.ui && sfx.ui();
    } else {
      G.techArmed = null;
    }
  }

  const hitAt = Math.max(0.05, contact.t);
  /* v1.29.27 — 🦶 스윙 순간의 코너: 전위 코너 런지(발끝 셔틀 쪽) · 후위 백핸드 라운드 더 헤드 */
  const cornerSwing = footCornerOf(P.x, P.z);
  if (cornerSwing.zone === 'front' && cornerSwing.side !== 0) { P.cornerFront = cornerSwing.side; P.cornerAt = G.now; }
  const rhSwing = cornerSwing.key === 'rearBH' || (backhand && P.z < -4.0);
  P.pending = {
    type, quality, aim, power,
    at: G.now + hitAt,
    contactY: contact.y,
    tech,
    jump: air ? P.jy : 0,
    air,
    badge: !!sw.gesture,   // 스와이프 잔상 배지를 띄웠는지
    fake: fake ? { kind: fake.kind, side: fake.side } : null,
    backhand,
  };
  P.swingCool = 0.18;
  P.stamina = Math.max(0, P.stamina - (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut' ? 5.0 : 3.0) * G.stats.staminaDrain * waterDrainK());   // v1.28.67 — 스윙 소모 2.6/1.4→5.0/3.0 · v1.28.69 물결 패시브 −10%

  /* v1.28.91 — [스윙 싱크] 임팩트 프레임(라켓 헤드가 공을 통과하는 정점)이 타격 시각(hitAt)과 정확히 겹치게 */
  const swingOpt = { fake: P.pending.fake, backhand, impactAt: hitAt, rh: rhSwing, cornerFront: P.cornerFront || 0 };
  rig.swing(POSE_OF[type] || type, swingOpt);
  playerBody.swing(type === 'jumpSmash' || type === 'jumpCut' ? type : (POSE_OF[type] || type), swingOpt);
  if (isOnline()) online.sendSwing(type);
  if (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') P.kick = 0.06;
  G.sh.target = null;

  // 스와이프 잔상 끝점에 방향 화살표 + 구질 배지 — 왜 공이 그쪽으로 갔는지 바로 보이게
  //  페이크가 성립하면 '페이크 크로스 드롭'처럼 실제 기술 이름으로 뜨고,
  //  잔상 선은 손가락이 꺾인 궤적을 그대로 보여 줍니다(선이 꺾입니다).
  if (sw.gesture) {
    const fl = fake ? fakeLabel(type, fake.kind, air) : null;
    swipeTrail.hit(fl || (SHOT[type] ? SHOT[type].label : type), (SHOT[type] && SHOT[type].family) || 'clear');
  }
}

function whiff(sw, pred, hd) {
  P.swingCool = 0.17;
  rig.swing(sw.type, {});
  playerBody.swing(sw.type);
  sfx.whiff();
  G.matchStats.miss += 1;
  G.combo = 0; G.comboBuff = 0;
  // 상대 코트의 먼 공에 미리 스윙한 경우는 조용히 넘어갑니다(헛스윙 도배 방지)
  if (hd <= 2.6 && pred && pred.z <= REACH.netSide + 0.4) ui.callout('헛스윙', 'bad small', 620);
  ui.hitTag('');
  P.stamina = Math.max(0, P.stamina - 1.5 * G.stats.staminaDrain);   // v1.28.67 — 헛스윙 0.8→1.5
}

function resolvePlayerHit(now) {
  const pend = P.pending;
  if (!pend) return;
  if (now < pend.at) return;
  P.pending = null;
  const s = G.sh;
  if (s.landed || s.caught) return;
  // v1.7 — 실제 라켓 리치 밖이면 타구 불성립(헛스윙).
  //  예측이 빗나갔을 때 플레이어를 공 쪽으로 끌어당기던 보정은 제거했습니다.
  if (!inRacketReach(s)) {
    sfx.whiff();
    G.matchStats.miss += 1;
    G.combo = 0; G.comboBuff = 0;
    ui.hitTag('');
    return;
  }
  const contact = { x: s.x, y: Math.max(0.35, s.y), z: s.z };
  /* v1.26 — 더블히트(국제 규정 15.3): 같은 선수가 셔틀을 두 번 연속으로 칠 수 없습니다.
   *  마지막 타자가 나인데 공이 아직 내 코트(z<0)에 있으면 = 내 타구를 내가 또 치는 것.
   *  (네트에 걸린 공·상대가 친 공은 여기 들어오지 않습니다) */
  if (G.lastHit === 'me' && s.z < -0.05 && (G.rallyShots || 0) > 0 && (G.now - (G.lastHitAt || 0)) > 0.22) {
    G.match.rules.doubleHits = (G.match.rules.doubleHits || 0) + 1;
    G.matchStats.miss += 1;
    ui.callout('더블히트', 'bad small', 760);
    awardPoint('ai', '더블히트');
    return;
  }
  // 검증용: 성립한 타구의 최대 거리(리치 한계 확인)
  const _ri = reachInfo(s);
  G.lastHitHd = +_ri.hd.toFixed(3);
  G.lastHitReach = +_ri.reach.toFixed(3);
  if (_ri.hd > (G.maxHitHd || 0)) G.maxHitHd = +_ri.hd.toFixed(3);
  const q = pend.quality;
  const face = G.racketCfg;
  const cfg = G.stats;

  // 타점 높이에 따른 구질 보정 — 낮은 공은 '스매시'가 아니라 밀어치기/리프트
  let type = pend.type;
  let lowContact = contact.y < 1.55;
  const airH = pend.air ? Math.max(0, P.jy) : 0;   // 접촉 시점의 실제 체공 높이
  // 점프 스매시·점프 컷은 높은 타점에서만 — 낮은 공을 향해 뛰었으면 평소 공격으로
  if (type === 'jumpSmash' || type === 'jumpCut') {
    if (airH < 0.08 || contact.y < 1.9) {
      type = contact.z < -3.6 ? (contact.y >= 1.6 ? 'smash' : 'clear') : (contact.y >= 1.7 ? 'kill' : 'drive');
    }
  }
  if (type === 'jumpDrop' && (airH < 0.08 || contact.y < 1.6)) type = 'drop';
  // v1.14 — 같은 힘으로 내리치면 같은 공: 드라이브로 바뀌는 것은 실제로 스매시가
  //  불가능한 낮은 타점(1.5m 아래)뿐입니다. (예전 1.9m 기준이 드롭↔스매시 혼란의 원인)
  if (type === 'smash' && contact.y < 1.5) { type = 'drive'; lowContact = true; }
  if (type === 'kill' && contact.y < 1.5) { type = 'drive'; lowContact = true; }
  /* v1.28.36 — 상대 스매시 수비 분기("상대가 스매시 때렸을때 커트가 없어" · "다 리프트야"):
   *  지금까지는 상대 스매시를 낮게 받아내면 타점 보정이 헤어핀·드롭·푸시·드라이브를 전부 lift 로 덮어
   *  반구가 '전부 리프트'로 나갔습니다. 상대 스매시/점프 스매시/킬 샷을 받아내는 순간에만:
   *   · 살살 위/앞/대각 스와이프(전위를 뺀 중·후위) → 수비 커트(cut): 낮게 네트를 넘겨 상대 전위에 뚝
   *   · 세게 위로 → 기존대로 높은 리프트/클리어(under/clear)
   *   · 빠르게 수평/아래/앞으로 밀기 → 드라이브 카운터(drive, 낮은 타점 보정으로 lift 덮임 방지) */
  const oppSmash = G.lastHit === 'ai' && ['smash', 'jumpSmash', 'jumpCut', 'kill'].indexOf(G.lastShotType) >= 0;
  let cutDrive = false;
  if (oppSmash && !pend.fake) {
    const gentleDef = (type === 'drop' || type === 'net' || type === 'crossDrop' || type === 'hairpin' || type === 'crossHairpin');
    if (gentleDef && contact.z <= -0.6) type = 'cut';
    else if (type === 'drive' && contact.y < 1.8) cutDrive = true;
  }
  /* v1.28.80 — 헤어핀 저점 기준 0.85→0.42m: 낮은 헤어핀이 자꾸 리프트로 강제 변환되던 문제 완화 (극저점만 lift) */
  if (type === 'hairpin' && contact.y < 0.42) type = 'lift';
  if (type === 'crossHairpin' && contact.y < 0.42) type = 'lift';
  /* v1.21 — 살짝 노린 드롭이 낮은 타점에서 리프트로 덮이지 않게 바닥을 조금 더 내렸습니다.
   *  (실제로 드롭이 불가능한 코트에 닿을 만큼 낮은 공에서만 리프트·네트드롭)
   *  v1.24 — 크로스 드롭 기준을 1.05 → 0.95로 더 내려 평소 손높이 드롭이
   *  리프트로 덮이지 않게 했습니다. */
  if (type === 'crossDrop' && contact.y < 0.95) type = 'lift';
  if (type === 'push' && contact.y < 0.95) type = 'lift';
  if (type === 'drop' && contact.y < 1.05) type = 'net';
  if ((type === 'drop' || type === 'net') && contact.y < 0.82) type = 'lift';
  // 뒤에서 낮은 공을 드라이브/푸시로 밀면 실제로는 네트에 걸립니다 → 리프트로
  if (type === 'drive' && contact.y < 1.8 && contact.z < -3.0 && !cutDrive) type = 'lift';
  if (type === 'push' && contact.z < -3.0) type = 'lift';
  // 타점 보정으로 실제 구질이 바뀌었으면 잔상 배지 글자도 실제 구질로 맞춥니다
  if (pend.badge) {
    const fl = pend.fake ? fakeLabel(type, pend.fake.kind, pend.air) : null;
    swipeTrail.relabel(fl || (SHOT[type] ? SHOT[type].label : type), SHOT[type] ? SHOT[type].family : null);
  }
  if (pend.fake && !fakeLabel(type, pend.fake.kind, pend.air)) pend.fake = null;

  const qp = q === 'perfect' ? 1 : q === 'good' ? 0.85 : 0.6;
  const pow = (pend.power || 0.6);
  const aim = clamp(pend.aim, -1, 1);
  let targetX = -aim * 2.1;
  let targetZ;

  const statPow = (cfg.smashSpeed - 44) / (2.45 * 15); // 0..1
  if (type === 'smash') {
    targetZ = 1.95 + pow * 2.9 + statPow * 0.3;
    targetX = -aim * 1.95;
  } else if (type === 'jumpSmash') {
    // 체공 점프 스매시 — 더 깊고 더 가파르게 내리꽂습니다
    targetZ = 3.0 + pow * 2.7 + statPow * 0.35;
    targetX = -aim * 1.8;
  } else if (type === 'jumpCut') {
    // 점프 컷 — 몸을 비틀어 대각으로 꽂는 각도
    targetZ = 2.0 + pow * 2.2;
    targetX = -Math.sign(aim || 1) * (1.85 + pow * 0.45);
  } else if (type === 'jumpDrop') {
    // 체공 페이크 드롭 — 내려오면서 네트 앞으로 툭
    targetZ = 1.15 + pow * 0.95;
    targetX = -aim * 1.55;
  } else if (type === 'kill') {
    // 중위에서 내리꽂는 공죽이기 — 깊게 보내지 않고 상대 발밑/빈 곳으로
    targetZ = 1.45 + pow * 1.95;
    targetX = -aim * 1.65;
  } else if (type === 'under') {
    // 전위에서 세게 밀어 올리는 언더 — 상대 백코트까지 깊게
    targetZ = Math.min(COURT.HALF_L - 0.35, cfg.clearDepth + 0.35) - (1 - qp) * 1.1;
    targetX = -aim * 1.35;
  } else if (type === 'clear') {
    // 세기로 깊이를 조절 — 짧게~엔드라인 바로 앞까지
    targetZ = 4.6 + pow * 1.75 + Math.max(0, (cfg.clearDepth - 5.5)) * 0.6 - (1 - qp) * 1.15;
    targetX = -aim * 1.7;
  } else if (type === 'hairpin') {
    // v1.28.80 — 거꾸로 된 (1 - pow) 교정: 살살(낮은 pow) = 네트 바짝(0.82m) · 세게(높은 pow) = 조금 더 길게(+0.55m)
    targetZ = 0.82 + pow * 0.55 + (q === 'late' ? 0.45 : 0);
    targetX = -aim * 1.25;
  } else if (type === 'push') {
    // 네트 앞에서 빠르게 밀어넣는 푸시(네트 킬)
    targetZ = 1.55 + pow * 1.75;
    targetX = -aim * 1.7;
  } else if (type === 'drop' || type === 'net') {
    targetZ = 0.98 + pow * 0.85 + (q === 'late' ? 0.5 : 0);
    targetX = -aim * 1.5;
  } else if (type === 'crossDrop') {
    // 대각으로 살짝 — 반대 코트 앞쪽 구석으로 예리하게 떨어지는 크로스 드롭
    targetZ = 1.35 + pow * 0.95 + (q === 'late' ? 0.55 : 0);
    targetX = -Math.sign(aim || 1) * (1.95 + pow * 0.38);
  } else if (type === 'crossHairpin') {
    // 네트 앞에서 대각으로 살짝 — 반대쪽 네트 앞으로 흘리는 크로스 헤어핀
    //  (네트에 가까울수록 옆으로 벌리는 폭을 줄여 실제로 넘길 수 있는 각을 만듭니다)
    //  v1.8 전술 스킬 '크로스 헤어핀 각도' — 레벨마다 벌림 폭이 커지고 더 짧게 떨어집니다
    const tacX = tacticLevel('crossHairpin');
    const lat = Math.min(2.3, Math.max(0.98, Math.abs(contact.z) * 0.82 + 0.18 + pow * 0.1) + tacX * 0.1);
    targetZ = 0.76 + pow * 0.34 + (q === 'late' ? 0.45 : 0) - tacX * 0.02;   // v1.28.80 — 살살=네트 바짝 · 세게=더 길게
    targetX = -Math.sign(aim || 1) * lat;
  } else if (type === 'cut') {
    /* v1.28.36 — 수비 커트: 네트를 낮게 넘겨 상대 전위(서비스라인 앞)에 뚝 떨어지는 깎은 수비 */
    targetZ = 1.0 + pow * 0.85 + (q === 'late' ? 0.4 : 0);
    targetX = -aim * 1.75;
  } else if (type === 'lift') {
    targetZ = 4.85 + pow * 1.45;
    targetX = -aim * 1.35;
  } else {
    targetZ = 3.1 + pow * 2.2;
    targetX = -aim * 1.85;
  }

  // ---- 코트 밖으로 나가지 않게 목표 지점 제한 ----
  //  (강한 클리어·리프트도 베이스라인 안쪽에 떨어지도록. 사이드라인도 넘지 않게)
  targetX = clamp(targetX, -(COURT.SX - 0.12), COURT.SX - 0.12);
  targetZ = clamp(targetZ, 0.55, COURT.HALF_L - 0.25);

  // ---- 시그니처 기술 보정 ----
  let techUsed = null;
  let techNote = '';
  if (pend.tech) {
    const T = TECHNIQUES.find((x) => x.id === pend.tech);
    if (T) {
      techUsed = T;
      const crossSide = -Math.sign(P.x || 1) || -1;
      if (T.id === 'netkill') {
        if (contact.y < 2.1 && contact.z < 2.6) {
          type = 'smash'; targetZ = 1.05 + pow * 0.35; targetX = -aim * 1.25;
        } else techNote = '타점이 높아 킬 샷이 안 됐어요';
      } else if (T.id === 'cutsmash') {
        if (contact.y > 1.55) {
          type = 'smash'; targetX = crossSide * 2.45; targetZ = 3.9; techNote = '대각으로 꽂혔어요';
        } else techNote = '타점이 낮아 컷이 안 됐어요';
      } else if (T.id === 'backhand') {
        type = 'drive'; targetX = crossSide * 2.25; targetZ = 4.9; techNote = '빈 코트로 꽂혔어요';
      } else if (T.id === 'fake') {
        type = 'drop'; targetZ = 1.35 + (1 - pow) * 0.45; targetX = -aim * 1.7;
        if (opponent) { opponent.offBalance = Math.max(opponent.offBalance, 1.15); }
        techNote = '상대 타이밍을 뺏었어요';
      }
    }
  }
  if (techNote) ui.callout(techNote, 'late small', 900);

  // 실수(에러) — 타이밍·피로·과한 스와이프 (좋은 타이밍은 좌우가 정밀하게 붙습니다)
  const errBase0 = q === 'perfect' ? 0.1 : q === 'good' ? 0.3 : 0.95;
  const tacCrossErr = type === 'crossHairpin' ? 1 - tacticLevel('crossHairpin') * 0.08 : 1;
  let errBase = errBase0 * tacCrossErr;
  if (techUsed) errBase *= 0.55;
  /* v1.28 — 철벽수비 자동 리턴은 실수가 거의 없이 안정적으로 안쪽으로 돌려놉니다 */
  if (pend.iron) errBase *= 0.18;
  const fatigueErr = P.fatigue * 0.9;
  const overSwipe = pow > 0.85 ? (pow - 0.85) * (1.6 + (q === 'perfect' ? 0 : 1.2)) : 0;
  const err = (errBase + fatigueErr) * (0.7 + Math.random() * 0.6) + overSwipe;
  targetX += (Math.random() - 0.5) * 2 * err * 0.42;
  targetZ += (Math.random() - 0.5) * 2 * err * 0.75;
  if (q === 'late') {
    targetZ = Math.min(targetZ, 3.6);
  }
  // 코트 안 보정 — 정확한 타구는 사이드라인 안으로 붙여 랠리가 이어지게
  // (LATE·과한 파워는 그대로 두어 실수와 아웃이 실제로 납니다)
  if (q !== 'late' && pow < 0.92) {
    const inside = COURT.SX - 0.18;
    targetX = clamp(targetX, -inside, inside);
    targetZ = Math.min(targetZ, COURT.HALF_L - 0.25);
  } else {
    targetX = clamp(targetX, -3.3, 3.3);
  }

  /* v1.28.36 — 스와이프 조준 정확도(기술): 그은 방향(targetX)으로 날아가되 플레이어 레벨이 낮으면 산포가 붙고,
   *  높을수록 '정확 명중(오차 0)' 확률이 오릅니다. 산포 폭도 정확도에 반비례하며 코트 라인 안으로 제한됩니다. */
  const aimAcc = aimAccuracy(save.profile.level || 1);
  let aimErrX = 0;
  if (!G.aimNoScatter) {
    if (Math.random() >= aimAcc) {
      const errSpan = 0.22 + 0.78 * (1 - aimAcc);          // 정확도 58% → ±0.55m, 95% → ±0.26m
      aimErrX = (Math.random() * 2 - 1) * errSpan;
    }
    targetX = clamp(targetX + aimErrX, -(COURT.SX - 0.12), COURT.SX - 0.12);
  }

  const kind = (type === 'net' || type === 'hairpin' || type === 'crossDrop' || type === 'crossHairpin' || type === 'jumpDrop' || type === 'cut') ? 'drop'
    : (type === 'under' ? 'clear' : (type === 'push' ? 'drive' : (type === 'kill' ? 'smash' : (type === 'jumpSmash' || type === 'jumpCut' ? 'smash' : type))));
  // v1.8 — 라켓 진화(각·구속)와 전술 스킬(점프 스매시 강화) 보정
  const evoT = evoStage(save.evo | 0);
  const evoAng = evoT.angle;
  const tacJump = tacticLevel('jumpSmash');
  let angle;
  if (techUsed && techUsed.id === 'netkill') angle = -26;
  else if (techUsed && techUsed.id === 'cutsmash') angle = -14;
  else if (techUsed && techUsed.id === 'backhand') angle = 1.5;
  else if (techUsed && techUsed.id === 'fake') angle = 6;
  else if (type === 'smash') angle = -cfg.smashAngle * (0.85 + statPow * 0.3) - evoAng * 0.55;
  else if (type === 'jumpSmash') angle = -(cfg.smashAngle + 15) * (0.9 + statPow * 0.25) - evoAng * 0.8 - tacJump * 0.9;
  else if (type === 'jumpCut') angle = -(cfg.smashAngle + 10) * (0.9 + statPow * 0.25) - evoAng * 0.6 - tacJump * 0.6;
  else if (type === 'jumpDrop') angle = 3;
  else if (type === 'kill') angle = -19;
  else if (type === 'push') angle = -7;
  else if (type === 'drive') angle = 4;
  else if (type === 'clear') angle = 47;
  else if (type === 'under') angle = 53;
  else if (type === 'hairpin') angle = 9;
  else if (type === 'cut') angle = 5;   // v1.28.36 — 수비 커트: 낮게 깎아 넘기는 각
  else if (type === 'crossDrop') angle = -3;
  else if (type === 'crossHairpin') angle = 7;
  else if (type === 'lift') angle = 52;
  else angle = 0;

  G.lastShotInfo = { type, targetX: +targetX.toFixed(2), targetZ: +targetZ.toFixed(2), q, pow: +pow.toFixed(2), aim: +aim.toFixed(2), contactY: +contact.y.toFixed(2), kind, ang: +angle.toFixed(1), aimAcc: +aimAcc.toFixed(3), aimErrX: +aimErrX.toFixed(3), aimPerfect: aimErrX === 0, aimWantX: +(targetX - aimErrX).toFixed(2) };
  const sol = solveShot(contact, { x: targetX, z: targetZ }, kind, type === 'cut' ? { angle, passNeed: 0.14, pick: 'clearance' } : { angle });
  let vel = sol.vel;
  if (!sol.ok) {
    // 방향대로 직접 강타 (거리 부족 시)
    const dx = targetX - contact.x, dz = targetZ - contact.z;
    const d = Math.hypot(dx, dz) || 1;
    const sp = (type === 'smash' || type === 'kill') ? cfg.smashSpeed * qp * (1 - 0.15 * (P.lowK || 0)) * pressureK() : 18;
    const dy = (type === 'smash' || type === 'kill') ? -0.22 : 0.1;
    vel = { vx: (dx / d) * sp, vy: sp * dy, vz: (dz / d) * sp };
  }
  // 스매시·공죽이기에 파워 스탯 · 진화 · 전술 스킬 반영
  if (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') {
    const sp = Math.hypot(vel.vx, vel.vy, vel.vz) || 1;
    let boost = (cfg.smashSpeed / 62) * qp * pressureK();
    if (techUsed) boost *= 1.12;
    if (type === 'jumpSmash' || type === 'jumpCut') boost *= 1.18;   // 체공 타구는 구속이 더 붙습니다
    boost *= evoT.speed;                                            // 라켓 진화 — 단계별 구속 상승
    if (type === 'jumpSmash' || type === 'jumpCut') boost *= 1 + tacJump * 0.012;  // 전술 — 점프 스매시 강화
    boost *= 1 + comboBuffPct() * 0.6;                              // v1.28.19 — 콤보 리듬 버프(스매시)
    boost *= 1 - 0.15 * (P.lowK || 0);                               // v1.28.67 — 저체력(<25%) 스매시 파워 -15%
    vel.vx *= boost; vel.vy *= boost; vel.vz *= boost;
  }

  // ---- 피버 스매시 (게이지 100% → 점프 스매시) ----
  const isFever = G.feverArmed && (type === 'smash' || type === 'kill' || type === 'drive');
  if (isFever) {
    G.feverArmed = false;
    G.fever = 0;
    ui.setFever(0, false, false);
    vel.vx *= 1.32; vel.vy *= 1.32; vel.vz *= 1.32;
    startBodyHop(0.32);
    playerBody.lungeTo(0.5);
    addPostCoins(4);   /* v1.29.24 — 피버 보너스 14→4 · 배율 밖 후가산 */
  }

  // ---- 코트를 벗어나지 않는 선에서 구속을 끌어올리는 공통 처리 ----
  //  (점프 스매시 · 네트 앞 공죽이기는 '정확히 목표에 떨어지는' 최소 속도보다
  //   빠르게 찍어 내려야 손맛이 삽니다)
  function pushFaster(base, ks, cap) {
    for (const k of ks) {
      const cand = { vx: base.vx * k, vy: base.vy * k, vz: base.vz * k };
      const r = simulate(contact, cand, { dt: 1 / 120, maxT: 6 });
      if (r.hitNet || r.tape) continue;
      if (Math.abs(r.landX) > COURT.SX - 0.12 || r.landZ > COURT.HALF_L - 0.2) continue;
      if (r.landZ < 0.45) continue;
      return cand;
    }
    return base;
  }

  // ---- 점프 스매시는 구속을 한 번 더 끌어올립니다 (코트를 벗어나지 않는 선에서) ----
  if (type === 'jumpSmash' || type === 'jumpCut') {
    // 진화·전술 스킬이 오르면 상한도 함께 올라 실제 구속이 더 빨라집니다
    const spdCap = 80 * (1 + (evoT.speed - 1) + tacJump * 0.004);
    vel = pushFaster(vel, pow >= 0.85 ? [1.68, 1.52, 1.36, 1.2, 1.06] : [1.36, 1.22, 1.1, 1.0], spdCap);
    const spd0 = Math.hypot(vel.vx, vel.vy, vel.vz);
    if (spd0 > spdCap) { const f2 = spdCap / spd0; vel.vx *= f2; vel.vy *= f2; vel.vz *= f2; }
  } else if (type === 'kill') {
    // 네트 앞 공죽이기 — 짧고 빠르게. 코트를 벗어나지 않는 가장 빠른 궤적
    vel = pushFaster(vel, pow >= 0.8 ? [2.1, 1.85, 1.6, 1.35, 1.12] : [1.5, 1.3, 1.12, 1.0], 52);
    const spdK = Math.hypot(vel.vx, vel.vy, vel.vz);
    if (spdK > 52) { const f3 = 52 / spdK; vel.vx *= f3; vel.vy *= f3; vel.vz *= f3; }
  }

  // ---- 억울한 네트 방지: 네트에 걸릴 궤적이면 한 번 더 구제(리프트) ----
  {
    const soft = (type === 'drop' || type === 'net' || type === 'hairpin' || type === 'crossHairpin' || type === 'cut');
    const chk = simulate(contact, vel, { dt: 1 / 120, maxT: 6 });
    if (chk.hitNet || chk.tape || (chk.net && chk.net.y < chk.net.top + 0.10)) {
      /* v1.24 — 드롭·헤어핀은 리프트로 바꾸지 않습니다. 살짝 노린 공이 리프트로
       *  바뀌면 “드롭이 안 나간다”가 되기 때문입니다. 같은 드롭을 네트를 확실히
       *  넘는 각도(여유 26cm)로 다시 풀고, 그것도 안 되면에만 리프트로 구제합니다. */
      if (soft) {
        const near = Math.max(0.85, Math.min(2.5, (targetZ || 1.2) * 0.92));
        const retry = solveShot(contact, { x: targetX * 0.85, z: near }, type === 'hairpin' || type === 'crossHairpin' ? 'net' : 'drop', {});
        if (retry.ok) vel = retry.vel;
        else {
          const safe = solveShot(contact, { x: targetX * 0.8, z: Math.max(3.9, targetZ) }, 'clear', { angle: 52 });
          if (safe.ok) { vel = safe.vel; type = 'lift'; ui.callout('리프트', 'good small', 480); }
        }
      } else if (cutDrive) {
        /* v1.28.36 — 수비 드라이브 카운터: 네트에 걸리면 낮은 타점에서도 넘는 높은 각(14~18°)으로 다시 풀고,
         *  그래도 안 되면 그때만 리프트로 구제합니다(예전엔 드라이브가 전부 리프트로 변했습니다). */
        let okD = false;
        for (const angD of [14, 18, 22]) {
          const d2 = solveShot(contact, { x: targetX, z: Math.max(3.0, targetZ * 0.8) }, 'drive', { angle: angD });
          if (!d2.ok) continue;
          const c2 = simulate(contact, d2.vel, { dt: 1 / 120, maxT: 6 });
          if (c2.hitNet || c2.tape || (c2.net && c2.net.y < c2.net.top + 0.12)) continue;
          vel = d2.vel; okD = true; break;
        }
        if (!okD) {
          const safe = solveShot(contact, { x: targetX * 0.75, z: Math.max(3.8, targetZ) }, 'clear', { angle: 52 });
          if (safe.ok) { vel = safe.vel; type = 'lift'; ui.callout('리프트', 'good small', 480); }
        }
      } else {
        const base = activeDiff().netRescue != null ? activeDiff().netRescue : 0.8;
        const chance = base * (q === 'late' ? 0.4 : 1);
        if (Math.random() < chance) {
          const safe = solveShot(contact, { x: targetX * 0.75, z: Math.max(3.8, targetZ) }, 'clear', { angle: 52 });
          if (safe.ok) {
            vel = safe.vel;
            type = 'lift';
            ui.callout('리프트', 'good small', 480);
          }
        }
      }
    }
  }

  if (G.lastShotInfo) G.lastShotInfo.speed = +Math.hypot(vel.vx, vel.vy, vel.vz).toFixed(1);
  const launchLabel = techUsed ? techUsed.name : shotLabel(type);
  /* v1.28 — 불꽃스매시: 장전된 다음 공격 타구(스매시·드라이브 계열)가 초고속 불꽃 궤적으로 발사 */
  let skillFlamed = false;
  if (G.skill && G.skill.active && G.skill.active.id === 'flame_smash' &&
      (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut' || type === 'drive' || type === 'push')) {
    const fdef = skillDef('flame_smash');
    const fboost = fdef.power(G.skill.active.lv);
    const base = { vx: vel.vx, vy: vel.vy, vz: vel.vz };
    let chosen = null, chosenK = 1;
    for (const k of [fboost, fboost * 0.92, fboost * 0.84, fboost * 0.76, fboost * 0.68, 1.0]) {
      const cand = { vx: base.vx * k, vy: base.vy * k, vz: base.vz * k };
      const rr = simulate(contact, cand, { dt: 1 / 120, maxT: 6 });
      if (rr.hitNet || rr.tape) continue;
      if (Math.abs(rr.landX) > COURT.SX - 0.08 || rr.landZ > COURT.HALF_L - 0.12 || rr.landZ < 0.45) continue;
      chosen = cand; chosenK = k; break;
    }
    if (chosen) {
      vel = chosen; skillFlamed = true; G.lastFlameK = +chosenK.toFixed(3);
      const cp = new THREE.Vector3(contact.x, contact.y, contact.z);
      const dv = new THREE.Vector3(vel.vx, vel.vy, vel.vz).normalize();
      fx.smash(cp, 'fire', 1.9 * (G.powerK || 1), dv, { evo: G.evo || 0, style: 'burst' });
      screenFlash('#ff9a3c', 0.46);
      ui.callout('🔥 불꽃 스매시!', 'perfect', 1000);
      sfx.skill('flame_smash', 'burst');
      G.shake = Math.max(G.shake || 0, 0.02 * Math.sqrt(G.powerK || 1));
      G.matchStats.flame = (G.matchStats.flame || 0) + 1;
      G.matchStats.skillUses = (G.matchStats.skillUses || 0) + 1;
      G.skill.active = null;          // 장전된 불꽃 1회 소모
    }
  }
  // 타구음은 아래에서 판정(power=qp)에 맞춰 한 번만 냅니다 (이중 재생 방지)
  if (G.lastShotInfo) G.lastShotInfo.speed = +Math.hypot(vel.vx, vel.vy, vel.vz).toFixed(1);
  if (G.lastShotInfo && skillFlamed) G.lastShotInfo.flame = true;
  /* v1.28.19 — 시속 전광판(km/h) + 인생 스매시 리플레이 저장 트리거 */
  if (SPEED_BADGE.shots.indexOf(type) >= 0) {
    const kmh = Math.round(Math.hypot(vel.vx, vel.vy, vel.vz) * 3.6);
    speedBoardOnHit(type, kmh, contact, vel, targetX, targetZ);
  }
  launch(contact, vel, 'me', launchLabel, 'none');
  G.shFx = skillFlamed ? 'flame' : null;
  G.sh.hitQuality = q;
  if (isOnline()) sendMyHit({ kind: type, q, serve: false, fx: skillFlamed ? 'flame' : '' });
  G.lastHit = 'me';
  G.lastShotType = type;
  /* v1.28.69 — 스킨 속성 패시브 발동 (연속 스매시 · 서리 · 번개 · 물결) */
  {
    const th = skinTheme();
    const isSmash = (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut');
    const strong = isSmash || type === 'drive' || type === 'push';
    if (q !== 'late' && isSmash) {
      G.smashStreak = Math.min(3, (G.smashStreak || 0) + 1);
      if (th === 'fire') G.passiveProc.fire = (G.passiveProc.fire || 0) + 1;
    } else if (type !== 'serve' && type !== 'serveLong') G.smashStreak = 0;
    if (th === 'ice' && strong && q !== 'late') { G.iceSlowT = 0.5; G.passiveProc.ice = (G.passiveProc.ice || 0) + 1; }
    if (th === 'thunder' && q === 'perfect' && G.skill && G.skill.cd > 0) { G.skill.cd = Math.max(0, G.skill.cd - 0.4); G.passiveProc.thunder = (G.passiveProc.thunder || 0) + 1; }
    if (th === 'water' && (G.rallyShots || 0) >= 8) G.passiveProc.water = (G.passiveProc.water || 0) + 1;
    if (th === 'hidden' && atPressure()) G.passiveProc.hidden = (G.passiveProc.hidden || 0) + 1;
  }
  trackMyHit(type, targetX, targetZ, contact);   // v1.28.19 — 전술 챌린지 랠리 기록
  shuttleView.setShot(type);
  /* v1.28.78 — 왁스 코트 광택 위 스매시/셔틀 잔상 트레일: 강타 순간 궤적을 더 굵고 길게(잔상 1.22배) */
  if (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') {
    G.smashGhostT = 0.22; G.smashGhostN = (G.smashGhostN || 0) + 1;
    shuttleView.trail.maxAge += 0.10;
    shuttleView.trail.widthScale *= 1.22;
  }
  G.rally = G.rallyShots;
  ui.setRally(G.rally);
  G.matchStats.hits += 1;
  if (G.training) trainingHit();
  // 랠리 콤보 — 5타·10타·15타마다 보너스 코인
  const tier = G.rallyShots >= 15 ? 15 : (G.rallyShots >= 10 ? 10 : (G.rallyShots >= 5 ? 5 : 0));
  if (tier > (G.comboTier || 0)) {
    G.comboTier = tier;
    ui.setCombo(tier);
    addPostCoins(tier === 5 ? 2 : (tier === 10 ? 4 : 8));   /* v1.29.24 — 랠리 5/10/15타 6/14/24→2/4/8 · 배율 밖 후가산 */
    /* v1.28.43 — 긴 랠리 고조: 10타·15타마다 관중 함성이 단계적으로 커집니다 */
    if (tier >= 10) {
      sfx.cheer(tier >= 15 ? 0.62 : 0.42);
      /* v1.28.76 — 장랠리 관중 환호 파도: 10·15타에 3D 관중이 일어나 팔을 흔들고(1차), 0.42초 뒤 2차 파도가
       *  이어집니다. 무대 LED 보드도 crowdCheer 에 비례해 번쩍입니다. */
      if (gym && gym.cheer) {
        gym.cheer(tier >= 15 ? 0.85 : 0.55);
        G.crowdWaveAt = G.now + 0.42;
        G.crowdWaveV = tier >= 15 ? 0.8 : 0.5;
        G.crowdWaveN = (G.crowdWaveN || 0) + 1;
      }
    }
  }
  recordDna(type, targetX, targetZ, vel, q, techUsed ? techUsed.id : null, isFever);
  // 풋워크 연출 — 앞발 런지 + (스매시면) 점프
  P.lunge = (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') ? 1 : 0.85;
  P.recoverT = 0.75;
  /* v1.29.27 — 🦶 6코너 복귀: 전위 코너에서 쳤으면 '역순 백스텝'으로 센터로 물러납니다. */
  P.hitCorner = footCornerOf(P.x, P.z).key;
  P.recoverBack = footCornerOf(P.x, P.z).zone === 'front' ? 1 : 0;
  if ((type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') && !isFever && !pend.air) startBodyHop(0.22);
  // 피버 게이지 — 정확한 타구를 이어가면 차오릅니다
  G.feverDecay = 0;
  if (q === 'perfect') G.fever = Math.min(100, G.fever + 24);
  else if (q === 'good') G.fever = Math.min(100, G.fever + 9);
  else G.fever = Math.max(0, G.fever - 5);
  if (isFever) {
    ui.callout('FEVER SMASH', 'perfect', 1100);
    G.matchStats.fever = (G.matchStats.fever || 0) + 1;
    sfx.combo(4);
  }
  if (q === 'perfect') {
    G.matchStats.perfect += 1;
    G.combo += 1;
    G.comboBest = Math.max(G.comboBest, G.combo);
    ui.callout(G.combo >= 3 ? 'PERFECT x' + G.combo : 'PERFECT', 'perfect', 620);
    G.punch = Math.max(G.punch || 0, 0.5);
    G.kick = Math.max(G.kick || 0, 0.12);
    addCoinsLater(REWARD.perfect);
    sfx.combo(G.combo);
    /* v1.28.19 — 3·5·10 콤보 도달: 시각·타격 효과 + 코인 보너스 + 리듬 버프 */
    if (COMBO_COINS[G.combo]) comboReach(G.combo, contact, vel);
  } else if (q === 'good') {
    G.matchStats.good += 1;
    G.combo = 0; G.comboBuff = 0;
    ui.callout('GOOD', 'good small', 480);
  } else {
    G.matchStats.late += 1;
    G.combo = 0; G.comboBuff = 0;
    ui.callout('LATE', 'late small', 520);
  }
  /* v1.29.24 — 구질 이름 배너(hit-tag: 크로스 드롭 · 점프 컷 · 스매시 …) 제거: 깨끗한 코트 시야를 위해 표시하지 않습니다(타이밍 콜아웃 PERFECT/GOOD/찬스! 등은 그대로). */
  ui.hitTag('');
  if (type === 'cut') ui.callout('커트!', 'good small', 640);   // v1.28.36 — 수비 커트 콜아웃
  /* v1.28.52 — 주스감: 스매시·킬 임팩트에 짧은 히트스톱(kill/jumpCut 38ms · 그 외 스매시 28ms) + 미세 카메라 킥 */
  if ((type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') && q !== 'late' && !G.training && !isOnline()) {
    G.hitstopT = Math.max(G.hitstopT || 0, (type === 'kill' || type === 'jumpCut') ? 0.038 : 0.028);
    G.kick = Math.max(G.kick || 0, (type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') ? 0.22 : 0.16);
  }

  // 임팩트 연출 — v1.8: 장착 라켓 effect(내장 스킨 오라)가 타점·궤적에 터집니다
  const hitPos = new THREE.Vector3(contact.x, contact.y, contact.z);
  const pal = fxPalette(face.effect);
  const dirV = new THREE.Vector3(vel.vx, vel.vy, vel.vz).normalize();
  const fxEvo = G.evo || 0;
  // v1.15 — 파워 스탯 업그레이드가 타격 연출을 키웁니다 (충격파·섬광·지진 울림)
  const powK = G.powerK || 1;
  /* v1.28.37 — 수비 커트는 전용 'slice' 임팩트(얇은 칼날 빛줄기), 나머지 잔손질은 soft 유지 */
  const fxStyle = (type === 'cut') ? 'slice'
    : ((type === 'hairpin' || type === 'crossHairpin' || type === 'drop' || type === 'crossDrop' || type === 'net' || type === 'jumpDrop') ? 'soft'
      : ((type === 'drive' || type === 'push') ? 'line' : ((type === 'clear' || type === 'under' || type === 'lift' || type === 'serve' || type === 'serveLong') ? 'arc' : 'burst')));
  G.lastFxStyle = (isFever || type === 'jumpSmash' || type === 'jumpCut' || type === 'smash' || type === 'kill') ? 'burst'
    : (fxStyle === 'burst' ? 'arc' : fxStyle);
  if (isFever) {
    fx.smash(hitPos, face.effect, (2.05 + fxEvo * 0.06) * powK, dirV, { evo: fxEvo, style: 'burst' });
    G.lastImpactRing = fx.impactRing(hitPos, 1.25 + 0.3 * qp); G.impactRingN = (G.impactRingN || 0) + 1;
    G.shake = Math.max(G.shake || 0, 0.025 * Math.sqrt(powK));
    G.kick = Math.max(G.kick || 0, 0.2);
    G.punch = Math.max(G.punch || 0, 1);
    screenFlash(pal.hot, 0.5);
  } else if (type === 'jumpSmash' || type === 'jumpCut') {
    fx.smash(hitPos, face.effect, (1.55 + qp * 0.5) * powK, dirV, { evo: fxEvo, style: 'burst' });
    /* v1.29.27 — 💥 노란 임팩트 링: 점프 스매시 임팩트 순간 공 위치에 선명한 옐로 확장 링(0.22초) */
    if (type === 'jumpSmash' && q !== 'late') { G.lastImpactRing = fx.impactRing(hitPos, 1.15 + 0.35 * qp); G.impactRingN = (G.impactRingN || 0) + 1; }
    G.shake = Math.max(G.shake || 0, 0.013 * Math.sqrt(powK));
    /* v1.28.76 — 아래 대입이 위 히트스톱 블록의 kick(0.22)을 더 작은 값으로 덮어쓰던 것 수정(Math.max) */
    G.kick = Math.max(G.kick || 0, 0.14);
    G.punch = Math.max(G.punch || 0, 0.78);
    screenFlash(pal.hot, 0.32);
    ui.callout(type === 'jumpCut' ? 'JUMP CUT' : 'JUMP SMASH', 'perfect', 900);
    G.matchStats.jumpSmash = (G.matchStats.jumpSmash || 0) + 1;
  } else if (type === 'smash' || type === 'kill') {
    fx.smash(hitPos, face.effect, (1.05 + qp * 0.5) * powK, dirV, { evo: fxEvo, style: 'burst' });
    /* v1.29.27 — 💥 노란 임팩트 링: 지면 스매시 임팩트 순간 공 위치에 선명한 옐로 확장 링(0.22초) */
    if (type === 'smash' && q !== 'late') { G.lastImpactRing = fx.impactRing(hitPos, 0.9 + 0.3 * qp); G.impactRingN = (G.impactRingN || 0) + 1; }
    G.kick = Math.max(G.kick || 0, 0.1 * qp);
    G.shake = Math.max(G.shake || 0, 0.009 * qp * Math.sqrt(powK));   // v1.28.76 — 일반 스매시에도 미세 카메라 셰이크
    G.punch = Math.max(G.punch || 0, 0.38 * qp);
    screenFlash(pal.hot, 0.34);
  } else if (type === 'cut') {
    /* v1.28.37 — 수비 커트: 판정과 무관하게 깎아내는 전용 slice 임팩트(얇은 칼날 빛줄기 + 충격링) */
    fx.smash(hitPos, face.effect, (0.64 + qp * 0.3) * powK, dirV, { evo: fxEvo, style: 'slice' });
    G.punch = Math.max(G.punch, 0.16);
    screenFlash(pal.ring, 0.14);
  } else if (type === 'hairpin' || type === 'crossHairpin') {
    /* v1.28.37 — 헤어핀: 네트 앞에서 떠받치는 섬세한 톡 — 판정과 무관하게 작은 soft 임팩트(드롭과 다른 음색은 sfx.hit('hairpin')) */
    fx.smash(hitPos, face.effect, (0.52 + qp * 0.24) * powK, dirV, { evo: fxEvo, style: 'soft' });
  } else if ((type === 'drive' || type === 'clear' || type === 'under' || type === 'push') && pow >= 0.86 && q !== 'late') {
    // 강타 — 세게 밀어친 드라이브·클리어도 임팩트가 터집니다(스매시보다 작게)
    fx.smash(hitPos, face.effect, (0.8 + qp * 0.3) * powK, dirV, { evo: fxEvo, style: fxStyle === 'burst' ? 'arc' : fxStyle });
    G.punch = Math.max(G.punch, 0.18);
    screenFlash(pal.ring, 0.16);
  } else if (q === 'perfect') {
    fx.smash(hitPos, face.effect, 0.5 * powK, dirV, { evo: fxEvo, style: fxStyle });
    screenFlash(pal.ring, 0.16);
  }
  /* v1.28.78 — ① 히트 플래시(@zun_it_): 스매시·강타 임팩트 순간 0.08초 셔틀/라켓 백색 번쩍 */
  {
    const strongHit = (isFever || type === 'jumpSmash' || type === 'jumpCut' || type === 'smash' || type === 'kill'
      || ((type === 'drive' || type === 'clear' || type === 'under' || type === 'push') && pow >= 0.86 && q !== 'late'));
    if (strongHit && q !== 'late') {
      const hf = fx.hitFlashAt(hitPos, isFever ? 1.2 : qp, FEEL.HIT_FLASH_S);
      G.lastHitFlash = hf; G.hitFlashT = FEEL.HIT_FLASH_S;
      G.hitFlashN = (G.hitFlashN || 0) + 1;
    }
  }
  /* v1.28.78 — ④ 스크린 셰이크 세기 제곱(k*k): 약한 공은 잔잔, 스매시는 묵직하게 */
  {
    const k0 = Math.max(0, Math.min(1.4, isFever ? 1.15 : qp * (type === 'jumpSmash' || type === 'jumpCut' || type === 'kill' ? 1.0 : 0.85)));
    if (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut' || isFever) {
      G.shake = Math.max(G.shake || 0, 0.03 * Math.pow(k0, FEEL.SHAKE_EXP));
      G.lastShakeK = +k0.toFixed(3); G.shakeSq = +(k0 * k0).toFixed(3);
    }
  }
  /* v1.28.37 — 샷별 타구음 구분: 스매시 · 클리어 · 드롭 · 헤어핀 · 커트 · 드라이브 */
  /* v1.28.69 — 샷별 타구음 차별화: 클리어·드롭·헤어핀·드라이브·푸시·스매시·점프스매시·킬·서브 ... */
  const hitSfxKind = (type === 'jumpSmash' || type === 'jumpCut') ? 'jumpSmash'
    : (type === 'smash') ? 'smash'
    : (type === 'kill') ? 'kill'
    : (type === 'clear' || type === 'serveLong') ? 'clear'
    : (type === 'under' || type === 'lift') ? 'lift'
    : (type === 'cut') ? 'cut'
    : (type === 'hairpin' || type === 'crossHairpin' || type === 'net') ? 'hairpin'
    : (type === 'crossDrop') ? 'crossDrop'
    : (type === 'jumpDrop') ? 'jumpDrop'
    : (type === 'drop') ? 'drop'
    : (type === 'push') ? 'push' : 'drive';
  sfx.hit(hitSfxKind, (type === 'jumpSmash' || type === 'jumpCut') ? Math.min(1.35, qp * 1.15) : qp, fxEvo);
  G.lastHitSfx = hitSfxKind;
  /* v1.28.43 — 상황별 오디오: 내 스매시·강타가 제대로 꽂히면(q≠late) 관중이 짧게 '오–' (1.4초 간격 제한) */
  if ((type === 'smash' || type === 'jumpSmash' || type === 'kill' || type === 'jumpCut') && q !== 'late' && G.now - (G.crowdOohAt || -9) > 1.4) {
    G.crowdOohAt = G.now;
    sfx.ooh(type === 'jumpSmash' || type === 'jumpCut' ? 0.85 : 0.7);
  }
  // 진동 피드백 (지원하는 기기에서만)
  try {
    if (navigator.vibrate) {
      if (isFever || type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') navigator.vibrate(isFever ? [26, 30, 42] : (type === 'jumpSmash' ? 30 : 22));
      else if (q === 'perfect') navigator.vibrate(14);
    }
  } catch (e) { /* 무시 */ }

  // 상대 반응
  onMyHitPrediction();
  P.stamina = Math.max(0, P.stamina - ((type === 'smash' || type === 'kill') ? 1.8 : 0.9));
}

function onMyHitPrediction() {
  const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120 });
  G.incoming = { landing: { x: r.landX, z: r.landZ }, t: r.t, at: G.now };
  if (G.feeder) return;          // v1.28.19 — 발사기 훈련: 상대 AI 가 받아치지 않습니다
  if (isOnline()) {
    // 온라인에서는 상대를 AI 가 움직이지 않습니다 — 네트워크 위치를 그대로 씁니다
    if (opponent.athlete) opponent.athlete.splitStep(0.55);
    return;
  }
  const diff = activeDiff();
  /* v1.28.43 — 내 구종 습관 기록 → AI 대기 베이스(habitZ)와 이번 공 기대 반응(antic) */
  const habitKind = (G.sh && G.sh.serve) ? null : (G.lastShotType || 'clear');
  if (habitKind) aiHabitRecord(habitKind);
  const habit = aiHabitEval(diff);
  opponent.habitZ = habit.habitZ;
  G.aiHabitZ = habit.habitZ;
  /* v1.29.24 — 같은 코너 연속 공격 읽기: 유저 착지 좌우가 같은 쪽으로 연속되면 그 쪽으로 미리 붙습니다(read 비례).
   *  서브는 패턴에서 제외(습관 기록과 같은 규칙). */
  const corner = aiCornerEval(diff, (G.sh && G.sh.serve) ? null : r.landX);
  opponent.anticX = corner.anticX;
  G.aiCornerX = corner.anticX;
  G.aiCorner = corner;
  opponent.onIncoming({ x: r.landX, z: r.landZ }, r.t, diff, {
    quality: G.sh.hitQuality || 'good',
    kind: G.lastShotType || 'clear',
    corner: Math.abs(r.landX) > 1.85 || Math.abs(r.landZ) > 5.5,
    rally: G.rallyShots || 0,
    antic: habitKind ? habit.anticFor(habitKind) : 0,
    anticSide: corner.hitSide ? corner.anticSide : 0,
    iron: !!(G.skill && G.skill.ai && G.skill.ai.active && G.skill.ai.active.id === 'iron_defense'),
  });
  if (opponent.athlete) opponent.athlete.splitStep(0.9);
  // 찬스존: 상대가 늦게 도착할 것 같으면 열린 코트 표시
  const dist = Math.hypot(r.landX - opponent.x, r.landZ - opponent.z);
  const can = diff.aiSpeed * opponent.style.speed * Math.max(0.1, r.t - diff.reaction);
  if (dist > can * 1.05) {
    // 내 타구가 떨어질 그 지점이 곧 비어 있는 코트 (화면 기준 좌/우 표시)
    G.openSide = Math.sign(r.landX || 1);
    G.openSpace = 3.2;
  }
}

/* v1.29.27 — 🦶 단식 6코너 분류(내 코트 시점 · 네트 z=0).
 *  전위(네트~숏서비스 라인) / 중위 / 후위(롱서비스 라인 뒤) × 좌우(월드 -x = 포핸드 · +x = 백핸드) */
function footCornerOf(x, z) {
  const ax = Math.abs(x);
  const ss = x < 0 ? -1 : 1;
  if (z > -2.05) return { zone: 'front', key: ax < 0.80 ? 'frontC' : (ss < 0 ? 'frontFH' : 'frontBH'), side: ax < 0.80 ? 0 : ss };
  if (z < -4.60) return { zone: 'rear', key: ax < 0.80 ? 'rearC' : (ss < 0 ? 'rearFH' : 'rearBH'), side: ax < 0.80 ? 0 : ss };
  return { zone: 'mid', key: ax < 1.10 ? 'midC' : (ss < 0 ? 'midFH' : 'midBH'), side: ax < 1.10 ? 0 : ss };
}

function onAiHitPrediction(target) {
  const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120 });
  G.incoming = { landing: { x: r.landX, z: r.landZ }, t: r.t, at: G.now };
  /* v1.29.27 — 🦶 단식 6코너 풋워크: 착지 지점으로 코너를 분류하고,
   *  그 방향으로 '방향성 스플릿 스텝'을 걷습니다(전위 FH/BH · 중위 좌우 · 후위 FH/BH). */
  const cn = footCornerOf(r.landX, r.landZ);
  P.corner = cn; P.cornerAt = G.now;
  P.cornerFront = cn.zone === 'front' ? cn.side : 0;
  P.splitDirX = r.landX - P.x; P.splitDirZ = r.landZ - P.z;
  // 상대가 칠 때마다 스플릿 스텝으로 리듬을 탑니다
  playerBody.splitStep(0.85, P.splitDirX, P.splitDirZ);
  /* v1.29.24 — 스플릿 스텝 뒤 첫 걸음 보정(P.splitT)을 실제로 켭니다: 전에는 감소·사용만 되고 세팅하는 곳이 없어
   *  스플릿 동작만 나오고 첫 걸음(짧고 천천히 디딤)에는 반영되지 않았습니다. */
  P.splitT = 0.34;
  const inCourt = Math.abs(r.landX) <= COURT.SX && Math.abs(r.landZ) <= COURT.HALF_L;
  G.guide.in = inCourt;
  G.guide.x = r.landX;
  G.guide.z = r.landZ;
  G.guide.on = true;
  G.guide.t = r.t;
}

/* ---------------- AI 타구 ---------------- */
/* v1.28.78 — ④ 상대 강타 예고 강화: AI 가 스매시를 준비하는 순간 라켓 위로 짧은 광채 링(텔레그래프) */
opponent.onSwingStart = (kind) => {
  if (G.phase !== 'rally' || isOnline()) return;
  if (kind !== 'smash') return;
  const p = new THREE.Vector3(opponent.x, 1.95 + (opponent.jump || 0) * 0.5, opponent.z);
  G.aiTelegraph = fx.telegraph(p, '#ffd233', FEEL.TELEGRAPH_S);
  G.aiTelegraphN = (G.aiTelegraphN || 0) + 1;
  G.aiTelegraphAt = +G.now.toFixed(3);
};
opponent.onHit = (hit) => {
  if (G.phase !== 'rally' || G.lastHit !== 'me') return;
  if (!hit) return;
  if (G.feeder) return;           // v1.28.19 — 발사기 훈련 중에는 상대가 치지 않습니다
  aiReturn(hit);
};

/* ---------------- v1.28.43 — AI 구종 습관 대응 ----------------
 *  유저가 최근에 친 구종(스매시/드롭/헤어핀/클리어 + 기타)을 최근 12타 창으로 기억합니다.
 *   · 드롭·헤어핀이 잦으면 → AI 대기 베이스를 네트 쪽으로 반 걸음 당겨 대기(habitZ < 0)
 *   · 스매시·클리어가 잦으면 → 수비 베이스를 반 걸음 뒤로 잡음(habitZ > 0)
 *   · 습관대로 공이 오면 반응·예측이 조금 빨라집니다(antic 0~1)
 *  난이도 read(rookie .12 · mid .42 · pro .72 · elite .9)가 높을수록 진하게 읽고, 초보는 거의 읽지 않습니다.
 *  새 경기 시작(startMatch)에서 초기화됩니다. */
const AI_HABIT_WIN = 12;
const AI_HABIT_GROUP = {
  smash: 'smash', jumpSmash: 'smash', kill: 'smash', jumpCut: 'smash',
  drop: 'drop', crossDrop: 'drop', jumpDrop: 'drop', net: 'drop',
  hairpin: 'hairpin', crossHairpin: 'hairpin',
  clear: 'clear', under: 'clear', lift: 'clear',
  drive: 'other', push: 'other', cut: 'other',
};
function aiHabitRecord(type) {
  const g = AI_HABIT_GROUP[type];
  if (!g) return null;                       // 서브 · 미분류는 습관에서 제외
  const h = G.aiHabit || (G.aiHabit = { hist: [] });
  h.hist.push(g);
  if (h.hist.length > AI_HABIT_WIN) h.hist.shift();
  return g;
}
/* v1.29.24 — 같은 코너 연속 공격 읽기(좌우 패턴 대응)
 *  유저 타구의 착지 좌우(x 부호)가 같은 쪽으로 연속되면 기록합니다.
 *  streak 1 → 0 · 2 → 0.33 · 3 → 0.67 · 4 이상 → 1.0 의 강도로, AI 는 난이도 read 에 비례해 그 쪽으로 미리 이동합니다:
 *    anticX = side × 강도 × read × 0.18m   (초보/보스0 ±0.03 · 중수 ±0.08 · 고수 ±0.13 · 선수/보스2~4 ±0.14~0.15)
 *  v1.29.24 밸런스 보호: 보스 0~4·선수(풀스택 pro 봇 20판) 실측에서 승률 변화가 노이즈(±11%p) 안이 되도록
 *  이동 폭을 0.40m → 0.18m, 반응 이득을 −10% → −5% 로 낮춰 잡았습니다(초보 D조는 ±3cm 로 사실상 무변화).
 *  같은 쪽으로 이어지면 반응도 최대 −5% 빠릅니다(anticSide = 강도 × read).
 *  반대 코너로 패턴을 깨면 anticX 가 그 쪽으로 바뀌므로(치트 없이) 자연스럽게 빈 곳이 열립니다. */
function aiCornerRecord(landX) {
  const sd = landX >= 0 ? 1 : -1;
  const c = G.aiCornerHist || (G.aiCornerHist = { side: 0, streak: 0, hist: [] });
  if (c.side === sd) c.streak = Math.min(8, c.streak + 1);
  else { c.side = sd; c.streak = 1; }
  c.hist.push(sd);
  if (c.hist.length > 8) c.hist.shift();
  return c;
}
/* 검증 훅용 — 문자열 키(DIFF 4단계 · 보스 diff.key 'boss0'~'boss4') 또는 diff 객체 */
function aiCornerDiff(k) {
  if (k && typeof k === 'object') return k;
  if (k && DIFF[k]) return DIFF[k];
  const b = k ? BOSSES.find((x) => x.diff && x.diff.key === k) : null;
  return (b && b.diff) || activeDiff();
}
function aiCornerEval(diff, landX) {
  if (landX != null && isFinite(landX)) aiCornerRecord(landX);
  const c = G.aiCornerHist || { side: 0, streak: 0, hist: [] };
  const read = Math.max(0, Math.min(1, diff && diff.read != null ? diff.read : 0.42));
  const strength = Math.max(0, Math.min(1, ((c.streak || 0) - 1) / 3));
  const anticSide = +(strength * read).toFixed(3);
  const hitSide = !!(c.side && landX != null && Math.sign(landX || 1) === c.side);
  return { side: c.side, streak: c.streak || 0, strength: +strength.toFixed(3), read: +read.toFixed(3),
    anticX: +(c.side * strength * read * 0.18).toFixed(3), anticSide, hitSide,
    hist: (c.hist || []).slice() };
}
function aiHabitEval(diff) {
  const hist = (G.aiHabit && G.aiHabit.hist) || [];
  const n = hist.length;
  const c = { smash: 0, drop: 0, hairpin: 0, clear: 0, other: 0 };
  for (let i = 0; i < n; i++) c[hist[i]] = (c[hist[i]] || 0) + 1;
  const r = (k) => (n ? c[k] / n : 0);
  const read = Math.max(0, Math.min(1, diff && diff.read != null ? diff.read : 0.42));
  const frontRate = r('drop') + r('hairpin');
  const backRate = r('smash') + r('clear');
  const ok = n >= 4;                          // 최소 4타부터 습관으로 인정
  const frontW = ok ? Math.max(0, Math.min(1, (frontRate - 0.42) / 0.4)) * read : 0;
  const backW = ok ? Math.max(0, Math.min(1, (backRate - 0.55) / 0.35)) * read : 0;
  const habitZ = +((backW - frontW) * 0.5).toFixed(3);      // ±0.5m · read 비례(초보 ±0.06 · 선수 ±0.45)
  const anticFront = ok ? Math.max(0, Math.min(1, (frontRate - 0.5) / 0.3)) * read : 0;
  const anticBack = ok ? Math.max(0, Math.min(1, (backRate - 0.6) / 0.3)) * read : 0;
  const anticFor = (kind) => {
    const g = AI_HABIT_GROUP[kind];
    if (g === 'drop' || g === 'hairpin') return +anticFront.toFixed(3);
    if (g === 'smash' || g === 'clear') return +anticBack.toFixed(3);
    return 0;
  };
  return { n, read, frontRate, backRate, frontW: +frontW.toFixed(3), backW: +backW.toFixed(3), habitZ,
    anticFront: +anticFront.toFixed(3), anticBack: +anticBack.toFixed(3), anticFor,
    smashRate: r('smash'), dropRate: r('drop'), hairpinRate: r('hairpin'), clearRate: r('clear'), otherRate: r('other') };
}

function aiReturn(hit) {
  const diff = activeDiff();
  // 상대 스타일은 도장깨기 상대의 스타일까지 포함해 opponent 기준으로 씁니다
  const style = opponent.style || AI_STYLES[save.settings.style || 'attacker'];
  const q = hit.quality;
  const qp = q === 'perfect' ? 1 : q === 'good' ? 0.84 : 0.6;
  const contact = { x: G.sh.x, y: Math.max(0.3, G.sh.y), z: G.sh.z };
  const kind = hit.kind || 'clear';
  let type = kind;
  /* v1.29.24 — 같은 구질 반복 읽기(토요일 밸런스 감사): 이번 공의 패턴을 AI 가 얼마나 읽었는지(0~read) */
  const anticK = Math.max(0, Math.min(1, +opponent.lastAntic || 0));
  if (type === 'smash' && contact.y < 1.95) type = 'drive';
  // 낮은 타점에서 네트앞 드롭/푸시는 실패가 잦다 → 수비형 리프트로 전환 (실제 플레이 선택)
  if (contact.y < 1.3 && (type === 'drop' || type === 'net')) type = 'lift';
  if (contact.y < 1.0 && type === 'drive') type = 'lift';
  /* v1.29.24 — 패턴을 읽은 AI 는 네트 앞에서 무리한 클리어·드라이브·네트 대신 안전한 리프트로 되돌립니다
   *  (감사 실측: 반복 드롭·헤어핀에서 AI 의 네트 앞 드라이브·클리어·어설픈 네트가 아웃·네트로 실점하던 것을 정리) */
  if (anticK >= 0.3 && type !== 'smash' && type !== 'cut' && contact.z < 2.4) type = 'lift';
  const errBase = diff.aimErr * style.err * (q === 'perfect' ? 0.5 : q === 'good' ? 0.85 : 1.5);
  const staminaF = 1 + (1 - opponent.stamina / opponent.maxStamina) * 0.9;
  /* v1.29.24 — 같은 구질 반복 읽기: AI 가 이번 공의 패턴을 예측했으면
   *  되돌려 치는 타구의 조준 산포(아웃·네트로 흘리는 원인)도 최대 −80%×antic 줄어듭니다.
   *  올 드롭·올 헤어핀처럼 한 가지만 반복하면 AI 가 그 길목을 읽고 덜 틀리게 됩니다 — 섞어 치는 플레이(antic 0)는 기존과 동일. */
  const err = errBase * staminaF * (0.5 + Math.random() * 0.7) * (1 - 0.80 * anticK);

  // ---- 코트 운영 (정상급 단식 패턴) ----
  //  ① 하이 클리어를 좌우 코너로 번갈아 보내 뒤로 밀기
  //  ② 상대가 뒤에 있으면 네트 앞으로 드롭/헤어핀 유도
  //  ③ 상대가 앞에 있으면 대각 깊은 리프트로 다시 뒤로
  //  ④ 높게 뜬 공은 대각 스매시, 친 뒤엔 네트로 전진
  const mySide = Math.sign(P.x || 1);
  const crossSide = -mySide;
  const iRear = P.z < -3.5;
  const iFront = P.z > -1.9;
  const pat = G.aiPattern || (G.aiPattern = { i: 0, side: mySide || 1, last: '' });
  let tx, tz;
  if (type === 'smash') {
    tx = (Math.random() < 0.62 ? crossSide : mySide) * (0.8 + Math.random() * 1.15);
    tz = -3.2 - Math.random() * 1.7;
  } else if (type === 'drop' || type === 'net') {
    tx = (iRear ? crossSide : mySide) * (0.55 + Math.random() * 1.15);
    tz = -1.35 - Math.random() * 0.75;
  } else if (type === 'cut') {
    /* v1.29.27 — AI 수비 커트: 낮게 네트를 넘겨 상대 전위~서비스라인 앞에 뚝 떨어지는 짧은 블록 */
    tx = (Math.random() < 0.55 ? crossSide : mySide) * (0.5 + Math.random() * 1.1);
    tz = -1.5 - Math.random() * 0.95;
  } else if (type === 'drive') {
    tx = (Math.random() < 0.6 ? crossSide : mySide) * (1.2 + Math.random() * 1.1);
    tz = -2.9 - Math.random() * 2.2;
  } else if (type === 'lift') {
    // 수비 후 대각 깊은 리프트 — 코트를 넓게 쓰는 단식의 기본
    tx = crossSide * (1.15 + Math.random() * 0.9);
    tz = -(4.55 + Math.random() * 1.35);
  } else {
    // 하이 클리어 — 두 뒤 코너를 번갈아
    pat.side = -pat.side;
    const corner = (P.z < -4.2 || Math.abs(P.x) < 0.9) ? pat.side : crossSide;
    tx = corner * (1.45 + Math.random() * 0.8);
    tz = -(5.15 + Math.random() * 0.85);
  }
  // 상대가 뒤에 있으면 앞으로, 앞에 있으면 뒤로 (전후 흔들기)
  if (type !== 'smash' && type !== 'cut') {
    if (P.z < -4.6) tz = Math.max(tz, -2.6);
    if (P.z > -2.2) tz = Math.min(tz, -3.9);
  }
  /* v1.28.38 — 빈 공간 공격 판단(난이도 read) + 유저 친우침 패턴 대응:
   *  · 상대가 한쪽으로 치우쳐 있으면(offK) 반대 코트가 열려 있습니다. read 가 높을수록 그 쪽 코너로 보냅니다.
   *  · 상대가 최근 몇 타 동안 같은 쪽에 머물렀으면(pat.pxEma — 친우침 패턴) 반대를 더 확실히 노립니다.
   *  · 초보(read 0.12)는 거의 노리지 않고, 고수·선수(0.72·0.9)는 상대 위치를 읽어 빈 곳을 찌릅니다. */
  const readK = Math.max(0, Math.min(1, diff.read == null ? 0.42 : diff.read)) * (q === 'perfect' ? 1 : 0.86);
  const pSide = Math.sign(P.x || 0);
  const offK = Math.max(0, Math.min(1, (Math.abs(P.x) - 0.45) / 1.7));
  pat.pxEma = pat.pxEma == null ? P.x : pat.pxEma + (P.x - pat.pxEma) * 0.35;
  const campSide = Math.abs(pat.pxEma) > 1.05 ? Math.sign(pat.pxEma) : 0;
  /* 유저가 최근 몇 타 동안 같은 쏙에 머물렀으면(campSide) 지금 잠시 가운데에 있어도 반대를 더 노립니다(+0.22) */
  const campBoost = (campSide !== 0 && campSide === pSide) ? 0.22 : 0;
  let openW = 0;
  if (pSide !== 0 && (offK > 0.02 || campBoost > 0)) {
    const span = type === 'smash' ? [1.9, 2.7] : (type === 'drive' ? [1.6, 2.4]
      : ((type === 'drop' || type === 'net' || type === 'cut') ? [0.85, 1.5] : [1.8, 2.6]));
    const wantX = -pSide * (span[0] + Math.random() * (span[1] - span[0]));
    openW = Math.min(0.92, readK * Math.min(1, offK + campBoost));
    tx = tx * (1 - openW) + wantX * openW;
  }
  // 전후 빈 공간: 상대가 깊게 서 있으면 앞으로(드롭·푸시는 더 짧게), 앞에 서 있으면 뒤로 깊게
  let depthW = 0;
  if (type !== 'smash' && type !== 'cut' && readK > 0.05) {
    if (P.z < -4.2) {
      const wantZ = (type === 'drop' || type === 'net') ? -(1.0 + Math.random() * 0.5) : -(1.25 + Math.random() * 0.65);
      depthW = Math.min(0.8, readK * 0.85);
      tz = tz * (1 - depthW) + wantZ * depthW;
    } else if (P.z > -2.0) {
      const wantZ = -(4.9 + Math.random() * 1.1);
      depthW = Math.min(0.8, readK * 0.85);
      tz = tz * (1 - depthW) + wantZ * depthW;
    }
  }
  /* 앞으로 유도한 드롭 뒤엔 네트로 전진해 압박 (상대가 리프트하면 다음은 공격) */
  if (type === 'drop' || type === 'net' || type === 'cut') opponent.advanceT = 1.6;
  if (type === 'smash') opponent.advanceT = 1.2;
  /* 검증용 — 이번 AI 타구의 타깃과 빈 공간 판단 값 (v1.28.43: 구종 습관 값 포함) */
  const habit = aiHabitEval(diff);
  opponent.habitZ = habit.habitZ;
  G.aiHabitZ = habit.habitZ;
  G.aiTarget = { type, tx: +tx.toFixed(2), tz: +tz.toFixed(2), readK: +readK.toFixed(2), offK: +offK.toFixed(2), openW: +openW.toFixed(2), depthW: +depthW.toFixed(2), camp: campSide, pxEma: +pat.pxEma.toFixed(2), diff: diff.key,
    habitZ: habit.habitZ, habitN: habit.n, frontRate: +habit.frontRate.toFixed(2), backRate: +habit.backRate.toFixed(2), antic: +(opponent.lastAntic || 0).toFixed(2) };
  pat.last = type;
  pat.i += 1;
  tx += (Math.random() - 0.5) * 2 * err;
  tz += (Math.random() - 0.5) * 2 * err * 0.8;
  tx = clamp(tx, -3.2, 3.2);
  /* v1.29.24 — 패턴을 읽은 AI 의 드라이브는 사이드라인 안쪽으로 안전하게(반복 공격을 읽고 실수로 아웃하지 않도록) */
  if (anticK >= 0.3 && type === 'drive') tx = clamp(tx, -(COURT.SX - 0.34), COURT.SX - 0.34);

  // 받아내기 실패(난이도·피로·압박) — 네트에 걸리거나 아웃으로 흘립니다
  /* v1.28 — AI 철벽수비 중에는 실패 없이 안쪽으로 안정적으로 돌려놉니다 */
  const aiAct = (G.skill && G.skill.ai && G.skill.ai.active) || null;
  const aiIron = !!(aiAct && aiAct.id === 'iron_defense');
  const aiFlameOn = !!(aiAct && aiAct.id === 'flame_smash');
  if (aiIron) {
    tx = clamp(tx, -2.85, 2.85);
    tz = clamp(tz, -6.1, -1.2);
  }
  if (hit && hit.err && !aiIron) {
    if (Math.random() < 0.58) { type = 'drop'; tz = 0.35; tx = tx * 0.35; }   // 네트 걸림
    else { type = 'clear'; tz = COURT.HALF_L + 0.7 + Math.random() * 1.1; }     // 백아웃
  }
  /* v1.28.46 — 클리어 연속 공방에서 공격 전환한 타구(스매시·드롭·드라이브)의 실패 확률:
   *  깊은 위치에서 무리한 공격은 일정 확률로 네트·백아웃으로 흘립니다(난이도 read 비례, 초보는 거의 없음). */
  const atkRisk = (!aiIron && opponent.attackRisk) ? opponent.attackRisk : 0;
  if (atkRisk > 0.005 && Math.random() < atkRisk) {
    if (Math.random() < 0.56) { type = 'drop'; tz = 0.35; tx = tx * 0.35; }       // 네트 걸림
    else { type = 'clear'; tz = COURT.HALF_L + 0.7 + Math.random() * 1.1; }        // 백아웃
  }

  let angle = type === 'smash' ? -(9 + Math.random() * 5) : (type === 'clear' || type === 'lift' ? 50 : (type === 'drive' ? 3 : (type === 'cut' ? 5 : 0)));
  let sol = solveShot(contact, { x: tx, z: tz }, (type === 'net' || type === 'cut') ? 'drop' : (type === 'lift' ? 'lift' : type),
    type === 'cut' ? { angle, passNeed: 0.14, pick: 'clearance' } : { angle });
  /* v1.29.27 — AI 수비 커트가 풀리지 않으면(낮은 타점) 네트를 확실히 넘는 각으로 한 번 더 */
  if (!sol.ok && type === 'cut') {
    const solC = solveShot(contact, { x: tx * 0.8, z: -(1.7 + Math.random() * 0.6) }, 'drop', { angle: 26 });
    if (solC.ok) sol = solC;
  }
  /* v1.29.24 — 같은 구질 반복 읽기: 낮은 타점에서 목표가 너무 짧으면(네트 앞에 뜴 드롭) 솔버가 되돌아올 수 있는
   *  궤도를 찾지 못해 폴백(직선 16m/s)이 네트에 걸립니다(감사 실측: 반복 드롭·헤어핀에서 AI NET 오류의 주원인).
   *  패턴을 읽은 상태(anticK≥0.3)에서는 깊은 클리어로 안전하게 넘깁니다. */
  if (!sol.ok && anticK >= 0.3 && (type === 'lift' || type === 'clear') && tz > -4.4) {
    const tzD = -(COURT.HALF_L - 0.55);
    const solD = solveShot(contact, { x: tx * 0.7, z: tzD }, 'clear', { angle: 50 });
    if (solD.ok) { sol = solD; tz = tzD; }
  }
  let vel = sol.vel;
  if (!sol.ok) {
    const dx = tx - contact.x, dz = tz - contact.z;
    const d = Math.hypot(dx, dz) || 1;
    const sp = type === 'smash' ? 34 : 16;
    vel = { vx: (dx / d) * sp, vy: type === 'smash' ? -sp * 0.2 : sp * 0.6, vz: (dz / d) * sp };
  }
  if (type === 'smash') {
    const sp = Math.hypot(vel.vx, vel.vy, vel.vz) || 1;
    /* v1.29.24 — 지친 AI는 스매시도 조금 힘이 빠집니다(체력 0% 에서 −16%) */
    const fatK = Math.max(0, Math.min(1, 1 - opponent.stamina / Math.max(1, opponent.maxStamina)));
    const boost = (0.72 + diff.aiSpeed * 0.06) * qp * (diff.shuttle || 1) * (1 - fatK * 0.16);
    vel.vx *= boost; vel.vy *= boost; vel.vz *= boost;
  }
  /* v1.29.24 — 지친 AI의 짧은 공: 체력이 절반 아래로 떨어지면 클리어·리프트·드라이브의 수평 속도가 줄어
   *  상대(나)에게 공격 찬스가 열립니다(신선 0% · 최대 −26%). */
  {
    const fatK = Math.max(0, Math.min(1, 1 - opponent.stamina / Math.max(1, opponent.maxStamina)));
    if (fatK > 0.45 && (type === 'clear' || type === 'lift' || type === 'drive')) {
      const kShort = 1 - Math.min(0.26, (fatK - 0.45) * 0.5);
      vel.vx *= kShort; vel.vz *= kShort;
      G.aiShortK = +(1 - kShort).toFixed(3);
    } else if (G.aiShortK) G.aiShortK = 0;
  }
  /* v1.26.1 — 초보 난이도는 '높고 느린' 공.
   *  예전에는 속도를 통째로(수직까지) 줄여서 클리어의 탄도가 납작해지고 오히려 빨리 떨어졌습니다.
   *  이제 수평 성분만 줄이고(vx·vz) 수직은 조금만 줄여, 공은 높이 뜬 채 천천히 날아와
   *  착지 지점도 앞쪽(중코트)이 됩니다. */
  if (diff.shuttle && diff.shuttle < 1) {
    const sMul = diff.shuttle;
    vel.vx *= sMul; vel.vz *= sMul;
    vel.vy *= 0.5 + 0.5 * sMul;
    vel.vx += -contact.x * 0.06;
  }
  /* v1.28 — AI 불꽃스매시: 공격 타구가 초고속 불꽃 궤적으로 발사 (코트 안에 들어오는 선에서) */
  let aiFlamed = false;
  if (aiFlameOn && (type === 'smash' || type === 'drive')) {
    const fdef = skillDef('flame_smash');
    const fboost = fdef.power(aiAct.lv);
    const base = { vx: vel.vx, vy: vel.vy, vz: vel.vz };
    for (const k of [fboost, fboost * 0.9, fboost * 0.8, fboost * 0.7, 1.0]) {
      const cand = { vx: base.vx * k, vy: base.vy * k, vz: base.vz * k };
      const rr = simulate(contact, cand, { dt: 1 / 120, maxT: 6 });
      if (rr.hitNet || rr.tape) continue;
      if (Math.abs(rr.landX) > COURT.SX - 0.06 || rr.landZ < -(COURT.HALF_L - 0.1) || rr.landZ > -0.45) continue;
      vel = cand; aiFlamed = true; break;
    }
    if (aiFlamed) {
      const cp = new THREE.Vector3(contact.x, contact.y, contact.z);
      const dv = new THREE.Vector3(vel.vx, vel.vy, vel.vz).normalize();
      fx.smash(cp, 'fire', 1.6, dv, { evo: 0, style: 'burst' });
      screenFlash('#ff9a3c', 0.34);
      ui.callout('상대 🔥 불꽃 스매시!', 'late', 950);
      sfx.skill('flame_smash', 'burst');
      if (G.skill.ai) G.skill.ai.active = null;
    }
  }
  launch(contact, vel, 'ai', 'AI ' + type, type === 'smash' ? 'smash' : (type === 'clear' ? 'clear' : (type === 'drive' ? 'drive' : 'drop')));
  /* v1.28.78 — 상대 스매시·강타 임팩트에도 히트 플래시 0.08초 + 세기 제곱(k*k) 셰이크 */
  if (type === 'smash' || (type === 'drive' && q !== 'late')) {
    const hpA = new THREE.Vector3(contact.x, contact.y, contact.z);
    /* v1.29.27 — AI 스매시 임팩트에도 같은 노란 확장 링(0.22초) */
    if (type === 'smash') { G.lastImpactRing = fx.impactRing(hpA, 0.95 + 0.25 * qp); G.impactRingN = (G.impactRingN || 0) + 1; }
    const hfA = fx.hitFlashAt(hpA, type === 'smash' ? qp : 0.7, FEEL.HIT_FLASH_S);
    G.lastHitFlash = hfA; G.hitFlashN = (G.hitFlashN || 0) + 1;
    if (type === 'smash') {
      const kA = Math.max(0, Math.min(1.2, qp));
      G.shake = Math.max(G.shake || 0, 0.022 * Math.pow(kA, FEEL.SHAKE_EXP));
      G.aiShakeK = +kA.toFixed(3); G.aiShakeSq = +(kA * kA).toFixed(3);
    }
  }
  G.shFx = aiFlamed ? 'flame' : null;
  shuttleView.setShot(type);
  G.lastAiShotType = type;
  /* v1.28.43 — 상대 스매시가 코트에 꽂히면 관중이 짧게 '오–' (내 스매시와 같은 간격 제한 공유) */
  if (type === 'smash' && q !== 'late' && G.now - (G.crowdOohAt || -9) > 1.4) {
    G.crowdOohAt = G.now;
    sfx.ooh(0.58);
  }
  if (G.rallyTrack) G.rallyTrack.oppLastType = type;   // v1.28.19 — 수비→역습 미션 추적
  G.lastHit = 'ai';
  G.rally = G.rallyShots;
  ui.setRally(G.rally);
  if (q === 'late') {
    // 늦게 걷어올린 수비 — 다음 샷 찬스
    G.openSide = -Math.sign(opponent.x || 1);
    G.openSpace = 3.0;
    ui.callout('찬스!', 'good small', 700);
  }
  onAiHitPrediction(null);
  opponent.offBalance = q === 'late' ? 1.2 : 0.35;
  if (opponent.stamina < opponent.maxStamina * 0.25) opponent.offBalance += 0.5;
}

/* ---------------- 1:1 온라인 대전 (v1.5 · v1.24 보간 개편) --------------
 *  각자 자기 코트(z<0)에서 플레이하고, 상대의 좌표·속도는 코트 중심으로
 *  180° 돌려(x→-x, z→-z, vx→-vx, vz→-vz) 그립니다.
 *  타구는 친 쪽이 결과 상태를 보내고, 점수·서브권은 방장이 최종 결정합니다.
 *
 *  v1.24 — 부드러움(smoothness) 개편
 *   · 위치는 받은 즉시 따라가지 않고 [수신 버퍼]에 쌓아 두고, 약 90ms 과거 시점을
 *     두 스냅샷 사이 보간으로 그립니다(스냅샷 보간). 패킷이 몰리거나 늦어도
 *     상대 아바타가 60fps 곡선으로 미끄러지듯 움직입니다(끊김·순간이동 제거).
 *   · 타구(hit)는 보낸 시각(t)을 함께 받아, 도착까지 흐른 시간만큼 셔틀을
 *     미리 굴려(데드레커닝) 상대 화면과 같은 위치에서 이어집니다.
 *   · 시계 차이는 핑(p/q)으로 맞춘 오프셋을 씁니다.
 */

/* 네트워크로 온 라켓 설정 검증 — 모르는 파츠는 지금 입은 파츠로 떨어뜨립니다 */
function cleanRacket(cfg) {
  if (!cfg || typeof cfg !== 'object') return null;
  try {
    const p = parseRacketInput(cfg);
    return p && p.ok ? p.config : null;
  } catch (e) { return null; }
}

function startOnline(cfg) {
  if (onboard) return { ok: false, reason: 'onboard' };   /* v1.29.24 — 첫 온보딩 중 우회 차단 */
  startMatch(null, cfg || {});
}

/* v1.26.3 — 상대가 새 판을 시작했는데 내 화면은 아직 옛 판을 하고 있을 때,
 *  옛 판을 조용히 접습니다(결과 화면·기권 처리 없이). 바로 뒤에 카운트다운이 이어집니다. */
function abandonRound() {
  clearTimers();
  G.endScheduled = false;
  G.peerOver = false;
  clearTimeout(G.peerOverT);
  G.online = null;
  G.phase = 'menu';
  G.pause = false;
  ui.hideResult();
  ui.showSetBreak(false);
  ui.showHud(false);
  ui.showServe(false);
  ui.showPause(false);
  shuttleView.hide();
}

/* 상대 위치 스냅샷 받기 — 바로 그리지 않고 [보간 버퍼]에 쌓습니다 (v1.24)
 *  v1.28.91 — 송신 18Hz(55ms 간격)에 맞춰 보간 기본 지연 0.10초로 */
const PEER_BUF = 0.10;         // 보간 기본 지연(초)
const PEER_BUF_MAX = 0.24;

function peerNowMs() {
  return Date.now() + ((G.online && G.online.clockOff) || 0);
}

function applyPeerPos(s) {
  if (!isOnline() || !G.online) return;
  const now = Date.now();
  const buf = G.online.snaps || (G.online.snaps = []);
  const tPeer = typeof s.t === 'number' && isFinite(s.t) ? s.t : (peerNowMs() - 45);
  const prev = buf[buf.length - 1];
  if (prev) {
    /* 도착 간격과 보낸 간격의 차이(지터)를 재서 보간 지연을 자동으로 맞춥니다 */
    const arr = now - prev.r;
    const gap = tPeer - prev.t;
    const dev = Math.abs(arr - gap);
    G.online.jit = (G.online.jit || 0) + (Math.min(160, dev) - (G.online.jit || 0)) * 0.12;
    G.online.interpDelay = Math.max(PEER_BUF, Math.min(PEER_BUF_MAX, PEER_BUF + (G.online.jit || 0) / 1000 * 1.15));
    if (tPeer <= prev.t) return;         // 늦게 도착한 예전 패킷은 버립니다
  }
  const dp = (typeof s.dp === 'number' && isFinite(s.dp)) ? (s.dp | 0) : null;
  /* v1.28.69 — 1바이트 수비 자세(dp: df 0~9 + sd 0~9×10 + dir 0..2×100) 우선 · 이전 패킷(df/sdf 없음 → 0) 호환 */
  const dfD = dp != null ? (dp % 10) / 9 : Math.max(0, Math.min(1, +s.df || 0));
  const sdfD = dp != null ? (Math.floor(dp / 10) % 10) / 9 : Math.max(0, Math.min(1, +s.sdf || 0));
  const sdfdD = dp != null ? (((dp / 100) | 0) - 1) : (s.sdfd | 0);
  buf.push({
    t: tPeer, r: now, x: s.x, z: s.z, yaw: s.yaw, mv: s.mv, st: s.st, jp: s.jp, hold: !!s.hold,
    df: dfD, sdf: sdfD, sdfd: sdfdD, dp: dp == null ? undefined : dp, sl: s.sl, sll: s.sll,
  });
  while (buf.length > 40) buf.shift();
  while (buf.length > 2 && now - buf[0].r > 1600) buf.shift();
  G.online.lastPeerAt = now;
  G.online.posCount = (G.online.posCount || 0) + 1;
}

/* 버퍼에서 '지금 보여 줄' 상대 자세를 꺼냅니다 — 패킷 사이를 선형 보간,
 *  마지막 패킷 뒤로는 60ms까지만 짧게 예측합니다.
 *  v1.28.91 — 매 프레임 새 객체/스프레드 할당 제거(모듈 스크래치 재사용 · GC 스파이크 0) */
const _smpOut = { first: false, fresh: false, pred: false, x: 0, z: 0, yaw: 0, mv: 0, st: 0.14, jp: 0, hold: false, df: 0, sdf: 0, sdfd: 0, sl: 0, sll: 0, vx: 0, vz: 0 };
function samplePeer(now) {
  const o = G.online;
  const buf = o && o.snaps;
  if (!buf || !buf.length) return null;
  const out = _smpOut;
  out.first = false; out.fresh = false; out.pred = false; out.vx = 0; out.vz = 0;
  if (buf.length === 1) {
    const a = buf[0];
    out.x = a.x; out.z = a.z; out.yaw = a.yaw || 0; out.mv = a.mv || 0; out.st = a.st == null ? 0.14 : a.st; out.jp = a.jp || 0;
    out.hold = !!a.hold; out.df = a.df || 0; out.sdf = a.sdf || 0; out.sdfd = a.sdfd || 0; out.sl = a.sl || 0; out.sll = a.sll || 0;
    out.first = true;
    return out;
  }
  /* v1.24 — 보간 축은 '도착 시각(r)'을 씁니다. 두 브라우저의 시계 차이(clock offset)에
   *  기대면 오프셋이 조금만 틀어져도 항상 마지막 패킷보다 미래를 예측하게 되어
   *  패킷마다 50~70cm씩 튀는 계단이 생깁니다. 도착 시각 기준이면 그런 문제가 없습니다. */
  const delay = o.interpDelay || PEER_BUF;
  const rt = now - delay * 1000;
  const first = buf[0];
  if (rt <= first.r) {
    out.x = first.x; out.z = first.z; out.yaw = first.yaw || 0; out.mv = first.mv || 0; out.st = first.st == null ? 0.14 : first.st; out.jp = first.jp || 0;
    out.hold = !!first.hold; out.df = first.df || 0; out.sdf = first.sdf || 0; out.sdfd = first.sdfd || 0; out.sl = first.sl || 0; out.sll = first.sll || 0;
    out.fresh = true;
    return out;
  }
  const last = buf[buf.length - 1];
  if (rt >= last.r) {
    /* 마지막 패킷보다 더 과거를 그려야 할 때(패킷이 늦거나 끊김) — 마지막 두 패킷의
     *  속도로 최대 60ms만 짧게 예측합니다. */
    const p = buf[buf.length - 2];
    const span = Math.max(1, last.r - p.r) / 1000;
    const dt2 = Math.min(0.06, (rt - last.r) / 1000);
    out.x = last.x + ((last.x - p.x) / span) * dt2;
    out.z = last.z + ((last.z - p.z) / span) * dt2;
    out.yaw = last.yaw || 0; out.mv = last.mv || 0; out.st = last.st == null ? 0.14 : last.st; out.jp = last.jp || 0;
    out.hold = !!last.hold; out.df = last.df || 0; out.sdf = last.sdf || 0; out.sdfd = last.sdfd || 0; out.sl = last.sl || 0; out.sll = last.sll || 0;
    out.pred = true;
    return out;
  }
  let a = first, b = buf[1];
  for (let i = buf.length - 1; i > 0; i--) {
    if (buf[i - 1].r <= rt) { a = buf[i - 1]; b = buf[i]; break; }
  }
  const span = Math.max(1, b.r - a.r);
  const u = Math.max(0, Math.min(1, (rt - a.r) / span));
  let dy = (b.yaw || 0) - (a.yaw || 0);
  while (dy > Math.PI) dy -= Math.PI * 2;
  while (dy < -Math.PI) dy += Math.PI * 2;
  out.x = a.x + (b.x - a.x) * u; out.z = a.z + (b.z - a.z) * u;
  out.yaw = (a.yaw || 0) + dy * u;
  out.mv = (a.mv || 0) + ((b.mv || 0) - (a.mv || 0)) * u;
  out.st = (a.st == null ? 0.14 : a.st) + ((b.st == null ? 0.14 : b.st) - (a.st == null ? 0.14 : a.st)) * u;
  out.jp = (a.jp || 0) + ((b.jp || 0) - (a.jp || 0)) * u;
  out.df = (a.df || 0) + ((b.df || 0) - (a.df || 0)) * u;
  out.sdf = (a.sdf || 0) + ((b.sdf || 0) - (a.sdf || 0)) * u;
  out.sdfd = u < 0.5 ? a.sdfd : b.sdfd;
  out.sl = u < 0.5 ? a.sl : b.sl;
  out.sll = u < 0.5 ? a.sll : b.sll;
  out.hold = u < 0.5 ? a.hold : b.hold;
  /* 애니메이션용 속도(m/s) — 패킷 사이 실제 이동량 */
  out.vx = (b.x - a.x) / (span / 1000); out.vz = (b.z - a.z) / (span / 1000);
  return out;
}

/* 내 위치를 보낼 모양으로 */
const _snapOut = { t: 0, x: 0, z: 0, yaw: 0, mv: 0, st: 0, jp: 0, hold: false, df: 0, sdf: 0, sdfd: 0, sl: 0, sll: 0 };
function onlineSnap() {
  if (!isOnline()) return null;
  const live = G.phase === 'rally' || G.phase === 'serve' || G.phase === 'point';
  /* v1.27.1 — 매 프레임 새 객체 대신 재사용(온라인 대전 GC 끊김 감소) */
  const o = _snapOut;
  o.t = Date.now();
  o.x = P.x; o.z = P.z; o.yaw = G.bodyYaw || 0;
  o.mv = live ? Math.min(9, P.speedNow || 0) : 0;
  o.st = G.phase === 'rally' ? 0.3 : 0.12;
  o.jp = Math.max(0, (P.bodyJump || 0) + (P.jy || 0));
  o.hold = !!(G.phase === 'serve' && G.match && G.match.server === 'me' && G.sh && G.sh.serveHold);
  /* v1.20 — 상대 화면의 아바타도 수비·사이드 수비·슬라이딩 자세를 그대로 쓰도록
   *  자세 상태를 함께 보냅니다(예전엔 기본 자세로 굳었습니다). */
  o.df = +(P.defendTarget || 0).toFixed(2);
  o.sdf = +(P.sideDefPose || 0).toFixed(2);
  o.sdfd = P.sideDefDirPose | 0;
  o.sl = P.slide ? 1 : 0;
  o.sll = P.slideLead || 0;
  return o;
}

/* 상대 아바타 — 보간된 스냅샷 곡선을 따라갑니다 (v1.28.91 — 재사용 버퍼로 매 프레임 객체 할당 0) */
const _peerApply = { x: 0, z: 0, yaw: 0, mv: 0, st: 0.14, jp: 0, hold: false, df: 0, sdf: 0, sdfd: 0, sl: 0, sll: 0, ivx: 0, ivz: 0, fresh: false, first: false };
function updateRemoteOpponent(dt) {
  const smp = samplePeer(Date.now());
  if (!smp) { opponent.applyRemote(dt, null, G.phase); return; }
  const a = _peerApply;
  a.x = -smp.x; a.z = -smp.z; a.yaw = Math.PI + (smp.yaw || 0);
  a.mv = smp.mv; a.st = smp.st; a.jp = smp.jp; a.hold = !!smp.hold;
  /* v1.20 — 자세 상태(수비·사이드·슬라이딩)도 함께 따라갑니다 */
  a.df = smp.df; a.sdf = smp.sdf; a.sdfd = smp.sdfd; a.sl = smp.sl; a.sll = smp.sll;
  /* 보간 구간의 실제 속도 — 발 디딤 애니메이션이 끊기지 않게 */
  a.ivx = -(smp.vx || 0); a.ivz = -(smp.vz || 0);
  a.fresh = !!smp.fresh; a.first = !!smp.first;
  opponent.applyRemote(dt, a, G.phase);
}

function applyPeerSwing(kind) {
  if (!isOnline()) return;
  opponent.remoteSwing(kind || 'clear');
}

/* 상대 타구 → 내 화면에 반영 (좌우·전후 반전 + 속도 반전) */
function applyPeerHit(hit) {
  if (!isOnline() || !hit || !hit.sh) return;
  const s = G.sh;
  if (G.phase === 'serve') {
    // 상대가 서브를 넣었습니다
    G.phase = 'rally';
    G.serveTaken = false;
    G.rallyShots = 0;
    ui.showServe(false);
  } else if (G.phase === 'point') {
    /* v1.13.1 — 이미 판정(득점/실점)이 끝난 랠리의 늦은 타구는 버립니다.
     *  예전에는 이 타구로 랠리를 되살려서, 판정이 끝난 같은 랠리가 한 번 더 살아나
     *  양쪽 점수가 어긋났습니다(한쪽만 한 점 더). 새 랠리는 반드시 서브로 시작하므로
     *  판정 직후 도착한 '서브가 아닌' 타구는 이전 랠리의 잔여 타구입니다. */
    if (!hit.serve) {
      if (G.online) G.online.lateHits = (G.online.lateHits || 0) + 1;
      /* v1.27.2 — 판정 직후에 도착한 '마지막 타구'(랠리 타수 = 방금 판정한 타수 + 1)는
       *  점수에는 넣지 않되 최장 랠리 기록에는 반영합니다. 예전에는 그대로 버려서,
       *  그 랠리가 최장이면 두 사람의 결과 화면 '최장 랠리'가 1타씩 달랐습니다. */
      const lateRally = hit.rally | 0;
      if (G.matchStats && lateRally === (G.judgedRally || 0) + 1) {
        G.matchStats.rallyBest = Math.max(G.matchStats.rallyBest || 0, lateRally);
        G.judgedRally = lateRally;
      }
      return;
    }
    clearTimers();
    G.phase = 'rally';
    G.rallyShots = 0;
    ui.showServe(false);
    ui.showSetBreak(false);
  } else if (G.phase === 'judging') {
    // 판정 대기 중에 상대 타구가 먼저 도착(양쪽 타이밍 차) — 반 박자 늦은 타구는 이어받습니다
    clearTimers();
    G.phase = 'rally';
    if (G.online) { G.online.grace = null; G.online.earlyPoint = null; }   // v1.28.2 — 유예 취소
    G.rallyShots = 0;
    ui.showServe(false);
    ui.showSetBreak(false);
  }
  if (G.phase !== 'rally') return;
  s.x = -hit.sh.x; s.y = hit.sh.y; s.z = -hit.sh.z;
  s.vx = -hit.sh.vx; s.vy = hit.sh.vy; s.vz = -hit.sh.vz;
  s.t = 0; s.landed = false; s.net = false; s.letCord = false; s.caught = false; s.ceiling = false;
  s.serveHold = false;
  s.serve = !!hit.serve;
  /* v1.28 — 상대 불꽃스매시 타구: 내 화면에서도 불꽃 궤적·폭발 연출 */
  G.shFx = hit.fx === 'flame' ? 'flame' : null;
  if (G.shFx === 'flame') {
    fx.smash(new THREE.Vector3(s.x, s.y, s.z), 'fire', 1.5, new THREE.Vector3(s.vx, s.vy, s.vz).normalize(), { evo: 0, style: 'burst' });
    screenFlash('#ff9a3c', 0.28);
    sfx.skill('flame_smash', 'burst');
  }
  // 서비스 코트 부호도 좌우가 뒤집힙니다 (상대 화면 기준 → 내 화면 기준)
  if (s.serve) s.serveTargetSign = hit.targetSign === -1 ? 1 : -1;
  G.shAcc = 0;
  /* v1.24 — 데드레커닝: 상대가 칠 때 찍은 시각(hit.t)과 지금의 차이만큼 셔틀을
   *  미리 굴려 둡니다. 예전에는 도착한 순간부터 궤적이 시작돼, 늦게 도착한 만큼
   *  공이 뒤에 있거나(반 박자 늦은 타구) 다음 타구 때 튀었습니다.
   *  두 브라우저 시계 차이를 믿지 않고, 측정한 왕복 지연의 절반(한쪽 지연)을 씁니다. */
  /* v1.28.2 — 실제 1:1에서 게스트 화면 셔틀이 호스트보다 0.15~0.2초 뒤처져,
   *  방장이 이미 '서브 에이스'로 판정한 뒤에야 공이 도착해 리턴이 불가능했습니다.
   *  이제 핑 교환으로 재 둔 두 기기 시계 오프셋(clockOff = 상대시계 - 내시계)과
   *  패킷의 상대 시각(hit.t)을 함께 써서 '상대가 친 뒤 실제로 흐른 시간'을
   *  계산합니다. 오프셋이 아직 없으면 기존 rtt/2 로 물러갑니다. */
  const rttMs = (G.online && G.online.rtt) || 60;
  const offMs = (G.online && isFinite(G.online.clockOff)) ? G.online.clockOff : null;
  let lagSec = rttMs / 2000;
  if (offMs != null && hit.t) {
    const elapsed = (Date.now() + offMs - hit.t) / 1000;
    if (isFinite(elapsed) && elapsed > -0.2 && elapsed < 1.2) lagSec = elapsed;
  }
  /* 도착~적용 사이 한 프레임(약 16ms)과 틱 뭉침을 감안해 20ms 더 굴립니다. */
  const lag = Math.max(0, Math.min(0.32, lagSec + 0.02));
  if (lag > 0.001) {
    const STP = 1 / 120;
    let acc = lag, guard = 0;
    while (acc >= STP && guard < 48) {
      guard += 1;
      const ev = advance(s, STP);
      acc -= STP;
      if (ev.land || s.landed) break;
    }
  }
  if (G.online) { G.online.hitLag = Math.round(lag * 1000); G.online.peerLand = null; }
  shuttleView.showWarp(s, shScale(), 90);
  G.lastHit = 'ai';
  G.lastShotType = hit.kind || 'clear';
  G.lastShotKind = hit.kind || '';
  G.netFault = false;
  G.rallyShots = Math.max(1, Math.min(999, hit.rally || (G.rallyShots || 0) + 1));
  G.rally = G.rallyShots;
  ui.setRally(G.rally);
  sfx.hit(hit.kind === 'jumpSmash' || hit.kind === 'jumpCut' ? 'jumpSmash'
    : (hit.kind === 'smash' || hit.kind === 'kill') ? hit.kind
    : (hit.kind === 'clear' || hit.kind === 'serveLong') ? 'clear'
    : (hit.kind === 'lift' || hit.kind === 'under') ? 'lift'
    : (hit.kind === 'cut') ? 'cut'
    : (hit.kind === 'hairpin' || hit.kind === 'crossHairpin' || hit.kind === 'net') ? 'hairpin'
    : (hit.kind === 'crossDrop') ? 'crossDrop'
    : (hit.kind === 'jumpDrop') ? 'jumpDrop'
    : (hit.kind === 'drop') ? 'drop'
    : (hit.kind === 'push') ? 'push' : 'drive', hit.q === 'perfect' ? 1 : 0.8);
  onAiHitPrediction(null);
  opponent.remoteSwing(hit.kind || 'clear');
  /* 데드레커닝 중에 이미 떨어졌으면(짧은 드롭·서브) 그 자리에서 착지 처리 */
  if (s.landed) onBallLanded();
}

/* 내 타구 결과를 상대에게 — 보낸 값을 그대로 내 시뮬레이션에도 다시 앉혀
   양쪽 궤적이 같은 숫자에서 출발하게 합니다. */
function sendMyHit(opts) {
  if (!isOnline() || !G.online) return;
  const s = G.sh;
  const r = {
    x: +s.x.toFixed(3), y: +s.y.toFixed(3), z: +s.z.toFixed(3),
    vx: +s.vx.toFixed(2), vy: +s.vy.toFixed(2), vz: +s.vz.toFixed(2),
  };
  s.x = r.x; s.y = r.y; s.z = r.z;
  s.vx = r.vx; s.vy = r.vy; s.vz = r.vz;
  s.t = 0;
  online.sendHit({
    sh: r,
    kind: opts.kind || s.hitQuality || 'clear',
    q: opts.q || 'good',
    rally: G.rallyShots,
    serve: !!opts.serve,
    targetSign: s.serveTargetSign === -1 ? -1 : 1,
    fx: opts.fx || '',
  });
}

/* 방장 → 게스트: 득점 직후의 권위 있는 경기 상태 */
function sendPointState(who, reason, res) {
  if (!isOnline() || G.online.role !== 'host' || !G.match) return;
  const m = G.match;
  const toHost = (v) => (v === 'me' ? 'host' : 'guest');
  /* v1.26.0 — 판정 메시지 순서 보호용 일련번호. 브로드캐스트가 순서를 바꿔 도착해도
   *  예전 판정(작은 번호)이 최신 점수를 덮어쓰지 않게 게스트가 무시합니다. */
  online.pointSeq = (online.pointSeq || 0) + 1;
  online.sendPoint({
    n: online.pointSeq,
    w: toHost(who),
    r: String(reason || '').slice(0, 12),
    p: [m.points.me, m.points.ai],
    s: [m.sets.me, m.sets.ai],
    si: m.setIndex,
    srv: toHost(m.server),
    end: m.ended ? 1 : 0,
    win: m.winner ? toHost(m.winner) : '',
    hist: m.setHistory.map((x) => [x.me, x.ai]),
    fl: {
      se: res && res.setEnded ? 1 : 0,
      iv: res && res.interval ? 1 : 0,
      sw: res && res.setWinner ? toHost(res.setWinner) : '',
      sum: res && res.summary ? [res.summary.setIndex, res.summary.me, res.summary.ai] : null,
    },
  });
}

/* 방장의 판정을 그대로 받아 내 스코어보드를 맞춥니다 (연출은 이미 내 쪽에서 끝남) */
function applyPeerPoint(p, silent) {
  if (!isOnline() || G.online.role !== 'guest' || !G.match || !p) return;
  const m = G.match;
  if (G.phase === 'over') return;
  if (!Array.isArray(p.p) || p.p.length < 2) return;
  /* v1.26.0 — 늦게 도착한 예전 판정은 버립니다(순서 뒤바뀜 방지). */
  if (typeof p.n === 'number' && isFinite(p.n)) {
    if (p.n <= (online.pointSeq || 0)) return;
    online.pointSeq = p.n;
  }
  /* v1.13.1 — 방장 판정은 최종입니다. 내 화면이 아직 랠리 중(늦은 타구로 랠리가 살아난 경우 등)이어도
   *  그 판정을 그대로 받아 랠리를 끝냅니다. 예전에는 조용히 점수만 맞추고 랠리를 계속 둬서,
   *  내 셔틀이 착지할 때 로컬 판정이 한 점을 더 얹어 점수가 어긋났습니다. */
  const presenting = !silent && (G.phase === 'judging' || G.phase === 'rally');
  G.online.pointSeen = true;
  if (!presenting && !silent && G.phase === 'rally') {
    // 내 착지 판정 전에 방장 판정이 먼저 도착 — 버리지 않고 보관합니다
    try { Object.defineProperty(p, '__at', { value: Date.now(), enumerable: false }); } catch (e) { /* 무시 */ }
    G.online.earlyPoint = p;
  }
  const num = (v, d) => (typeof v === 'number' && isFinite(v) ? Math.max(0, Math.min(999, v | 0)) : d);
  const me = num(p.p[1], m.points.me), ai = num(p.p[0], m.points.ai);
  const sMe = num(p.s ? p.s[1] : null, m.sets.me), sAi = num(p.s ? p.s[0] : null, m.sets.ai);
  const changed = me !== m.points.me || ai !== m.points.ai || sMe !== m.sets.me || sAi !== m.sets.ai;
  m.points.me = me; m.points.ai = ai;
  m.sets.me = sMe; m.sets.ai = sAi;
  if (p.si) m.setIndex = num(p.si, m.setIndex);
  if (p.srv) m.server = p.srv === 'host' ? 'ai' : 'me';
  // 승자·종료 판정도 방장이 최종입니다
  if (p.end != null) m.ended = !!p.end;
  if (p.win) m.winner = p.win === 'host' ? 'ai' : 'me';
  else if (p.end === 0) m.winner = null;
  if (Array.isArray(p.hist)) {
    m.setHistory = p.hist.filter((x) => Array.isArray(x) && x.length >= 2).map((x, i) => ({
      setIndex: i + 1, me: num(x[1], 0), ai: num(x[0], 0), winner: num(x[0], 0) > num(x[1], 0) ? 'ai' : 'me',
    }));
  }
  ui.updateHud(m);
  if (presenting) {
    // 방장의 판정으로 이번 랠리를 마무리합니다 (연출·코인·서브 전환은 일반 득점과 같게)
    const whoLocal = p.w === 'host' ? 'ai' : 'me';
    const reason = String(p.r || 'IN').slice(0, 12);
    const res = {
      setEnded: !!(p.fl && p.fl.se),
      interval: !!(p.fl && p.fl.iv),
      ended: !!p.end,
      winner: p.win ? (p.win === 'host' ? 'ai' : 'me') : null,
      summary: p.fl && p.fl.sum ? {
        setIndex: p.fl.sum[0], me: p.fl.sum[2], ai: p.fl.sum[1],
        winner: p.fl.sw === 'host' ? 'ai' : 'me',
      } : null,
    };
    G.judgeWho = whoLocal;
    if (whoLocal === 'me' && (reason === 'IN' || reason === '서브 에이스')) {
      G.matchStats.winners += 1;
      G.winnerTypes = G.winnerTypes || {};
      const wt = G.lastShotType || '?';
      G.winnerTypes[wt] = (G.winnerTypes[wt] || 0) + 1;
      /* v1.28.50 — 점프 스매시·점프 컷도 '스매시'로 셉니다(일일 미션 '스매시로 3점 뽑기'가 점프 스매시를 놓치던 불일치) */
      if (SPEED_BADGE.smashShots.indexOf(G.lastShotType) >= 0) G.matchStats.smashWinners = (G.matchStats.smashWinners || 0) + 1;
      addCoinsLater(REWARD.winner);
    }
    awardPoint(whoLocal, reason, { remote: true, res });
    return;
  }
  if (changed) {
    // 판정이 엇갈렸다면 호스트 쪽으로 조용히 맞춥니다
    ui.callout('판정 동기화', 'good small', 800);
  }
  if (m.ended && G.phase !== 'over') {
    if (!G.endScheduled) {
      G.endScheduled = true;
      after(0.9, () => { G.endScheduled = false; endMatch(); });
    }
  }
}

/* 재접속 등으로 전체 상태를 다시 받을 때 */
function applyPeerState(p) {
  if (!isOnline() || G.online.role !== 'guest' || !G.match || !p) return;
  if (p.av) setPeerAvatar(p.av);   /* v1.28.91 — state 에 실린 상대 캐릭터 ID 로 상대 VRM 보장 */
  applyPeerPoint(p, true);
}

function sendFullState(why) {
  if (!isOnline() || G.online.role !== 'host' || !G.match) return;
  const m = G.match;
  const toHost = (v) => (v === 'me' ? 'host' : 'guest');
  online.sendState({
    p: [m.points.me, m.points.ai], s: [m.sets.me, m.sets.ai], si: m.setIndex,
    srv: toHost(m.server), end: m.ended ? 1 : 0,
    win: m.winner ? toHost(m.winner) : '',
    hist: m.setHistory.map((x) => [x.me, x.ai]),
    why: String(why || '').slice(0, 10),
    av: avatarId(),
  });
}

/* 상대가 나갔을 때 — 기권승으로 정리하고, 그 외에는 배너만 띄워 무한 대기를 막습니다. */
function onPeerLeftMatch() {
  if (!isOnline() || G.phase === 'over') return;
  if (G.peerOver) return;
  // 카운트다운 중(경기 시작 전)에 나가면 기권승 대신 카운트만 닫습니다
  if (G.phase === 'menu' || G.phase === 'serve' && !G.match) {
    if (online.state === 'countdown') online.state = 'over';
    return;
  }
  G.peerOver = true;
  /* v1.22 — 어느 쪽 서브든 상대가 나가면 경기가 영원히 멈춰 있었습니다(배너만 뜨고 진행 불가).
   *  2초 뒤 기권승으로 정리해 결과 화면까지 이어집니다.
   *  v1.24 — 그 2초 안에 상대가 다시 붙으면(재접속) 경기를 계속합니다. */
  clearTimeout(G.peerOverT);
  G.peerOverT = setTimeout(() => {
    if (G.phase === 'over' || !G.match || !isOnline() || !G.peerOver) return;
    G.peerOver = false;
    G.match.ended = true;
    G.match.winner = 'me';
    G.match.sets = { me: Math.max(1, G.match.sets.me), ai: G.match.sets.ai };
    ui.callout('상대 기권', 'good', 1400);
    endMatch();
  }, 2000);
}

/* 상대가 다시 돌아오면 기권 처리를 취소 */
function onPeerBack() {
  if (!G.peerOver) return;
  G.peerOver = false;
  clearTimeout(G.peerOverT);
}

/* ---------------- 셔틀 업데이트 ---------------- */
/* v1.28.76 — 네트 물리 흔들림(출렁!): 셔틀이 네트·테이프를 치거나 스칠 때 네트 상단·그물이 감쇠 사인파로 출렁 */
function netSway(amp, ev, s) {
  if (!gym || !gym.netWave) return;
  try { gym.netWave(amp, ev && ev.netX != null ? ev.netX : (s ? s.x : 0), s && s.vz < 0 ? -1 : 1); } catch (e) { /* 무시 */ }
}
function updateShuttle(dt) {
  const s = G.sh;
  if (s.serveHold || G.phase !== 'rally') return;
  if (s.landed) return;
  /* v1.28 — 시간정지: 셔틀콕 비행이 0.35배 슬로우 모션 (싱글·온라인 양쪽 같은 고정 스텝에 배율) */
  const shSlow = (G.skill && G.skill.freezeShuttle > 0) ? SKILL_SLOW : 1;
  if (isOnline()) {
    // 온라인은 고정 1/120 스텝 — 양쪽 브라우저가 정확히 같은 궤적을 계산합니다
    const STEP = 1 / 120;
    G.shAcc = (G.shAcc || 0) + Math.min(0.1, dt) * shSlow;
    let guard = 0;
    while (G.shAcc >= STEP && guard < 24) {
      guard += 1;
      const ev = advance(s, STEP);
      G.shAcc -= STEP;
      if (ev.tape) { sfx.tape(); ui.callout('NET TAPE', 'late small', 520); netSway(0.20, ev, s); }
      if (ev.hitNet) { sfx.net(); ui.callout('NET', 'bad small', 620); G.netFault = true; netSway(0.26, ev, s); }
      else if (ev.cross != null && ev.cross < 0.20) netSway(0.035 + (0.20 - ev.cross) * 0.42, ev, s);
      if (ev.land) { G.bounceT = 0.05; break; }
    }
    if (s.landed) onBallLanded();
    return;
  }
  /* v1.26.1 — 싱글도 고정 1/120 스텝. 예전에는 프레임 dt의 1/3로 3번 굴려서
   *  프레임이 튀는 순간(긴 dt) 공 시간이 잘리고(0.02초 상한), 다음 프레임에
   *  몰아서 진행돼 공이 '끊겨' 보였습니다. 이제 온라인과 같은 누적기로 돌립니다. */
  /* v1.28.61 — 초보(D조) 템포 정속 통일(tempo 1.0 · 중수·고수·선수와 동일).
   *  난이도별 tempo 값은 남아 있어(1.0) 궤적(어디로 떨어지나)과 비행 시간이 모든 난이도에서 같습니다.
   *  1:1 온라인은 두 기기 궤적이 같아야 하므로 tempo 를 쓰지 않습니다. */
  /* v1.28.66 — 튜토리얼 피더 공은 0.65× 속도로 천천히 (shuttleRate 에 포함) */
  const tempo = shuttleRate();
  G.shAcc = (G.shAcc || 0) + Math.min(0.1, dt) * tempo * shSlow;
  const STEP2 = 1 / 120;
  let guard2 = 0;
  while (G.shAcc >= STEP2 && guard2 < 30) {
    guard2 += 1;
    const ev = advance(s, STEP2);
    G.shAcc -= STEP2;
    if (ev.tape) {
      sfx.tape();
      ui.callout('NET TAPE', 'late small', 520);
      netSway(0.20, ev, s);
    }
    if (ev.hitNet) {
      sfx.net();
      ui.callout('NET', 'bad small', 620);
      G.netFault = true;
      netSway(0.26, ev, s);
    } else if (ev.cross != null && ev.cross < 0.20) {
      /* v1.28.76 — 테이프를 아슬아슬하게 넘은 공: 네트가 살짝 출렁 */
      netSway(0.035 + (0.20 - ev.cross) * 0.42, ev, s);
    }
    if (ev.land) {
      G.bounceT = 0.05;
      break;
    }
  }
  if (s.landed) onBallLanded();
}

function onBallLanded() {
  if (G.phase !== 'rally') return;
  /* v1.28 — 불꽃스매시 타구가 떨어지는 순간 불꽃 폭발 */
  if (G.shFx === 'flame') {
    G.shFx = null;
    fx.smash(new THREE.Vector3(G.sh.x, Math.max(0.15, G.sh.y), G.sh.z), 'fire', 1.55 * (G.powerK || 1), new THREE.Vector3(0, 1, 0), { evo: G.evo || 0, style: 'burst' });
    screenFlash('#ff9a3c', 0.28);
    sfx.skill('flame_smash', 'burst');
  }
  if (isOnline() && G.online.role === 'guest') {
    // 게스트는 스스로 점수를 확정하지 않습니다 — 방장에게 알리고 판정을 받습니다
    //  (양쪽이 동시에 세면 같은 랠리가 두 번 더해지는 문제를 막습니다)
    const ep = G.online.earlyPoint;
    G.online.earlyPoint = null;
    G.phase = 'judging';
    G.judgeAt = G.now + 2.2;
    G.online.pointSeen = false;
    G.online.landSent = true;
    sfx.land();
    if (ep && Date.now() - (ep.__at || 0) < 1500) {
      // 내 화면이 반 박자 늦게 착지한 경우 — 이미 받은 방장 판정으로 바로 마무리
      applyPeerPoint(ep, false);
      return;
    }
    online.sendLand({ x: G.sh.x, z: G.sh.z, net: !!G.netFault, rally: G.rallyShots || 0 });
    return;
  }
  judgeLocal();
}

function judgeLocal() {
  if (G.phase !== 'rally' && G.phase !== 'judging') return;
  const s = G.sh;
  const x = s.x, z = s.z;
  sfx.land();
  const inCourt = Math.abs(x) <= COURT.SX && Math.abs(z) <= COURT.HALF_L;
  const mySide = z < 0;
  const last = G.lastHit;
  let pointTo = null;
  let reason = '';

  if (G.netFault) {
    pointTo = last === 'me' ? 'ai' : 'me';
    reason = 'NET';
  } else if (s.serve) {
    /* v1.26 — 서브는 상대의 '대각' 서비스 코트(숏서비스라인~단식 롱서비스라인·단식 사이드라인)에
     *  떨어져야 합니다. 어느 선을 벗어났는지까지 구분해 폴트 사유를 남깁니다. */
    const code = G.match.serveLandingFault(x, z, last);
    G.match.rules.serveIn += 1;
    if (code) {
      G.match.rules.serveFaults += 1;
      G.match.rules.boxFaults[code] = (G.match.rules.boxFaults[code] || 0) + 1;
      G.faultLabel = faultLabel(code);
      pointTo = last === 'me' ? 'ai' : 'me';
      reason = '서브 폴트';
    } else {
      G.faultLabel = null;
      pointTo = last; // 서브가 유효하게 들어가 리시버가 못 넘김 → 서버 득점
      reason = '서브 에이스';
    }
  } else if (!inCourt) {
    pointTo = last === 'me' ? 'ai' : 'me';
    reason = 'OUT';
  } else {
    // 랠리 중 — 공이 떨어진 코트의 주인이 마지막 타자와 같으면 그 타자의 실점
    // (네트 테이프를 맞고 자기 코트로 되돌아온 공도 여기서 바로잡힙니다)
    const landedSide = z < 0 ? 'me' : 'ai';
    if (last === landedSide) {
      pointTo = landedSide === 'me' ? 'ai' : 'me';
      reason = '자기 코트';
    } else {
      pointTo = last;
      reason = 'IN';
    }
  }

  // 서브가 상대 코트에 들어갔는데 리시버가 못 받음 → 서버 득점 (위 로직 유지)

  /* v1.28.76 — 스매시 결정구 착지 임팩트: 상대 코트에 꽂히는 순간 코트 바닥 충격파·먼지·미세 셰이크.
   *  (fx 풀을 재사용하므로 드로우콜 증가 없음 · 일반 랠리 착지에는 발동하지 않음) */
  if (!G.netFault && pointTo === 'me' && reason === 'IN' &&
      (G.lastShotType === 'smash' || G.lastShotType === 'kill' || G.lastShotType === 'jumpSmash' || G.lastShotType === 'jumpCut')) {
    const lpx = new THREE.Vector3(x, 0.03, z);
    fx.smash(lpx, racket().effect, 0.9 * (G.powerK || 1), new THREE.Vector3(0, 1, 0), { evo: G.evo || 0, style: 'burst' });
    fx.dust(lpx, '#e8fff4', 14);
    screenFlash(fxPalette(racket().effect).hot, 0.2);
    G.shake = Math.max(G.shake || 0, 0.014);
    G.landImpact = (G.landImpact || 0) + 1;
    try { sfx.landHeavy(); } catch (e) { /* 무음 */ }
  }

  if (pointTo === 'me' && !G.netFault && reason === 'IN') {
    G.matchStats.winners += 1;
    G.winnerTypes = G.winnerTypes || {};
    const wt = G.lastShotType || '?';
    G.winnerTypes[wt] = (G.winnerTypes[wt] || 0) + 1;
    /* v1.28.50 — 점프 스매시·점프 컷 포함(위 온라인 판정과 같은 기준) */
    if (SPEED_BADGE.smashShots.indexOf(G.lastShotType) >= 0) G.matchStats.smashWinners = (G.matchStats.smashWinners || 0) + 1;
    addCoinsLater(REWARD.winner);
  }
  /* v1.28.2 — 1:1 방장: 상대가 못 받아 내 타구가 상대 코트에 떨어진 경우(서브 에이스·IN)는
   *  즉시 확정하지 않고 짧게 유예합니다. 상대의 리턴 패킷이 늦게 도착하는 만큼(실측 0.15~0.2초)
   *  기다려 주지 않으면 실제로 칠 수 있는 공도 매번 에이스가 됩니다. */
  if (isOnline() && G.online && G.online.role === 'host' && pointTo === last && !G.netFault
      && (reason === '서브 에이스' || reason === 'IN')) {
    G.online.grace = { who: pointTo, reason, rally: G.rallyShots || 0, at: performance.now(), ms: 200 };
    G.phase = 'judging';
    G.judgeAt = G.now + 3;
    return;
  }
  awardPoint(pointTo, reason);
}

/* ---------------- 득점 처리 ---------------- */
function awardPoint(who, reason, opt) {
  const remote = !!(opt && opt.remote);
  if (G.phase !== 'rally' && G.phase !== 'judging') return;
  /* v1.26 — 훈련장: 점수·세트 없이 다음 공을 공급합니다 (입력한 골드·EXP만 적립) */
  if (G.training) { trainingBallEnd(who, reason); return; }
  G.phase = 'point';
  /* v1.28.69 — 랠리 종료 시 스킨 패시브 연속 카운트/타이머 초기화 */
  G.smashStreak = 0; G.iceSlowT = 0; G.defStepT = 0;
  G.judgedRally = G.rallyShots || 0;          // v1.13.1 — 판정이 확정된 랠리 타수(늦은 타구 판별용)
  G.log = G.log || [];
  G.log.push({ who, reason, rally: G.rallyShots || 0, q: G.sh.hitQuality || '', x: +G.sh.x.toFixed(2), z: +G.sh.z.toFixed(2), kind: G.sh.serve ? 'serve' : (G.lastShotKind || ''), shot: G.lastShotType || '', net: !!G.sh.caught });
  const m = G.match;
  const win = who === 'me';
  G.matchStats.rallyBest = Math.max(G.matchStats.rallyBest, G.rallyShots || 1);
  if (G.rallyShots >= 6) addCoinsLater(REWARD.rally);
  addCoinsLater(REWARD.point * 1);
  if (win) { save.record.bestRally = Math.max(save.record.bestRally || 0, G.rallyShots || 0); }

  // 원격 판정은 이미 방장이 계산한 상태를 그대로 받아 씁니다 (중복 합산 금지)
  const res = remote ? (opt.res || {}) : m.addPoint(who);
  // 방장이 최종 판정 — 득점할 때마다 권위 있는 상태를 함께 보냅니다
  if (!remote && isOnline() && G.online.role === 'host') sendPointState(who, reason, res);
  /* v1.28.19 — 실전 전술 챌린지 판정 (득점 확정 순간 · 랠리 기록은 아직 남아 있음) */
  if (!remote && !G.training && !isOnline()) tacticOnPoint(who, reason);
  ui.updateHud(m);
  /* v1.28.43 — 코트사이드 전자 점수판 갱신 + 관중 반응(득점은 크게·실점은 작게) */
  if (gym && gym.setScore) gym.setScore(m.points.me, m.points.ai);
  if (gym && gym.cheer) gym.cheer(win ? (res.setEnded ? 1 : 0.86) : 0.42);
  ui.setRally(G.rallyShots || 0);
  ui.callout(win ? 'POINT' : '실점', win ? 'point' : 'lose', 1000);
  ui.hitTag(reason === 'OUT' ? '아웃' : (reason === 'NET' ? '네트' : (reason === '서브 폴트' ? (G.faultLabel || '서브 폴트') : (reason === '자기 코트' ? '자기 코트' : (reason === '더블히트' ? '더블히트' : '')))));
  sfx.point(win, res.setEnded ? 1 : 0.4);
  // v1.13 — 득점·실점 순간의 짧은 심판 큐 + 관중 박수 (음소거면 전부 무음)
  sfx.refCue(win);
  /* v1.28.43 — 득점 환호는 랠리 길이에 비례(2타 0.47 → 12타 이상 0.92 · 세트 종료 0.95) */
  if (win) {
    const cs = res.setEnded ? 0.95 : Math.max(0.4, Math.min(0.92, 0.38 + Math.min(12, G.rallyShots || 0) * 0.045));
    sfx.clap(cs);
    sfx.cheer(cs);
  }
  if (!win) sfx.lose();

  // v1.12 — 득점/실점 리액션: 이긴 쪽은 주먹을 불끈, 진 쪽은 고개를 숙입니다 (짧게, 서브 템포 유지)
  try {
    if (playerBody && playerBody.react) playerBody.react(win ? 'win' : 'lose');
    if (opponent && opponent.athlete && opponent.athlete.react) opponent.athlete.react(win ? 'lose' : 'win');
  } catch (e) { /* 연출 실패가 경기 진행을 막지 않게 */ }

  // v1.12 — 득점 사이 숨 고르기(실제 경기처럼 랠리 사이 짧은 회복). 빈 체력바로 경기가
  //  굳는 것을 막고, 긴 랠리를 뛰는 대가(체력 관리)는 그대로 남깁니다.
  /* v1.28.67 — 득점 직후 회복(체력 스탯 비례 6.5→14) · 서브 대기 회복은 위 자연 회복이 담당 */
  P.stamina = Math.min(P.maxStamina, P.stamina + (G.stats.staminaRecover != null ? G.stats.staminaRecover : 5));
  /* v1.29.24 — AI도 득점 사이 짧게 숨 고르기(최대 체력의 11% — 내 선수 회복량과 같은 비율 · 방전된 채 굳지 않게) */
  if (opponent && opponent.maxStamina) opponent.stamina = Math.min(opponent.maxStamina, opponent.stamina + opponent.maxStamina * 0.11);

  // 서브 처리
  G.serveTaken = false;
  G.servePend = null;
  shuttleView.hide();
  G.incoming = null;
  G.guide.on = false;
  P.pending = null;
  G.comboTier = 0;
  G.lastShotType = null;
  ui.setCombo(0);

  if (res.ended) {
    after(0.9, () => endMatch());
    return;
  }
  if (res.setEnded) {
    after(1.1, () => showSetBreak(res, () => beginServe()));
    return;
  }
  if (res.interval) {
    after(1.0, () => showInterval(() => beginServe()));
    return;
  }
  after(1.35, () => { if (G.phase === 'point') beginServe(); });
}

function showSetBreak(res, next) {
  G.phase = 'setbreak';
  ui.showServe(false);   /* v1.29.24 — 세트브레이크 중 하단 서버 패널 숨김 */
  const s = res.summary;
  P.stamina = Math.min(P.maxStamina, P.stamina + P.maxStamina * G.stats.setRecover);
  startRest('drink');
  const cc = G.match.takeCourtChange();
  ui.setSetBreak({
    title: s.setIndex + '세트 종료',
    score: s.me + ' : ' + s.ai,
    note: (cc ? '코트 교대 · 반대편으로 이동합니다 · ' : '') + '체력 ' + Math.round(G.stats.setRecover * 100) + '% 회복',
    dots: setDots(),
    matchEnded: false,
  });
  ui.showSetBreak(true);
  sfx.buy();
  after(2.6, () => {
    ui.showSetBreak(false);
    G.phase = 'serve';
    beginServe();
  });
}

function showInterval(next) {
  G.phase = 'setbreak';
  P.stamina = Math.min(P.maxStamina, P.stamina + P.maxStamina * 0.2);
  opponent.stamina = Math.min(opponent.maxStamina, opponent.stamina + opponent.maxStamina * 0.2);   /* v1.29.24 — 22 고정 → 최대 체력의 20% */
  /* v1.29.24 — 인터벌 연출 중에는 하단 🏸서버 패널·감정 말풍선을 잠시 숨깁니다(선수 얼굴·물병·수건을 가리지 않게) */
  ui.showServe(false);
  G.emoteFxSelf = null;
  try { ui.setEmoteBubble('me', '', false); ui.setEmoteBubble('ai', '', false); } catch (e) { /* 무시 */ }
  // v1.14 — 실제 경기처럼 1단계 물 마시기 → 2단계 수건으로 땀 닦기 순서로
  //  두 동작이 화면에 또렷하게 차례대로 나온 뒤 다음 랠리를 시작합니다.
  const score = G.match.points.me + ' : ' + G.match.points.ai;
  const dots = setDots();
  /* v1.28.33 — 11점 단 1세트: 세트·코트 교대 없음, 6점 인터벌만 진행합니다. */
  const kicker = document.getElementById('sb-kicker');
  const note = document.getElementById('sb-note');
  const ov = document.getElementById('setbreak');
  const steps = document.getElementById('sb-steps');
  const markStep = (n) => {
    if (!steps) return;
    steps.querySelectorAll('b').forEach((el, i) => el.classList.toggle('on', i === n));
  };
  // 동작이 화면에 또렷하게 보이도록 전체를 가리는 오버레이 대신 위쪽 배너만 남깁니다
  if (ov) ov.classList.add('interval-lite');
  const stage = (n) => {
    if (n === 0) {
      startRest('drink', 2.5, { noTaunt: true });
      /* v1.29.24 — 인터벌 중에는 AI 도발 말풍선(트로피 닦는 중 등)을 띄우지 않고 물만 마십니다 */
      if (!isOnline() && opponent && opponent.athlete) opponent.athlete.rest('drink');
      markStep(0);
      if (kicker) kicker.textContent = 'INTERVAL 1/2 · 물 마시기';
      /* v1.29.24 — 슬림 배너용 짧은 문구(점수판 바로 아래 1~2줄) */
      if (note) note.textContent = '체력 20% 회복 · 숨 고르기';
      ui.setSetBreak({ kicker: 'INTERVAL', title: '6점 인터벌', score, note: '체력 20% 회복 · 숨 고르기', dots });
      if (kicker) kicker.textContent = 'INTERVAL 1/2 · 물 마시기';
    } else {
      // 물병을 내려놓고 수건으로 땀을 닦는 두 번째 동작
      if (G.rest) { G.rest = null; P.restLean = 0; if (G.view === '1p') rig.setVisible(true); }
      startRest('wipe', 2.3);
      if (!isOnline() && opponent && opponent.athlete && !opponent.athlete.emoteA && !opponent.athlete.victA) {
        if (opponent.athlete.restA && opponent.athlete.restA.kind === 'drink') opponent.athlete.restA = null;
        opponent.athlete.rest('wipe');
      }
      markStep(1);
      ui.setSetBreak({ kicker: 'INTERVAL', title: '6점 인터벌', score, note: '체력 20% 회복 · 곧 다음 랠리', dots });
      if (kicker) kicker.textContent = 'INTERVAL 2/2 · 땀 닦기';
    }
  };
  /* v1.29.24 — 인터벌 카메라: 카메라가 네트(z=0) 앞 내 진영 안에만 머물게 고정합니다.
   *  v1.29.24 은 a:-0.30 d:2.65 → 카메라 z≈P.z+2.53 이 네트(z=0) 안에 들어가 흰 그물·배너가 화면 위 70%를 덮었습니다.
   *  → 카메라 z 를 NAV(=-0.45) 보다 뒤(우리 쪽)로 제한하고, 선수가 네트에 바짝 붙었을 때는 측면으로 비켜 잡습니다.
   *  → 3개 코트(실내·해변·네온) 모두 같은 네트 평면이라 어느 코트에서도 장애물 0. */
  if (G.view === '3p') {
    const NAV = -0.45;
    let ang = -0.30, cd = 2.65, dz = 0;
    const room = (NAV - P.z) / Math.cos(0.30);
    if (room >= 1.55) {
      cd = Math.min(2.65, room);
    } else {
      /* 네트에 가까울수록 측면으로 비켜 잡고, 시선을 물병 든 손 쪽(+z)으로 살짝 옮겨 얼굴·물병이 함께 프레임에 들어오게 */
      ang = -1.15; dz = 0.22;
      const r2 = (NAV - P.z - dz) / Math.cos(1.15);
      if (r2 >= 1.8) cd = Math.min(2.3, r2);
      else { ang = -1.55; dz = 0.05; cd = Math.max(0.9, Math.min(2.4, (NAV - P.z - dz) / Math.cos(1.55))); }
    }
    G.camOrbit = { a: ang, d: cd, h: 1.50, lookY: 1.30, fov: 46, maxZ: NAV, tz: P.z + dz };
  }
  G.restSeq = true;
  stage(0);
  ui.showSetBreak(true);
  sfx.buy();
  after(2.75, () => { if (G.phase !== 'setbreak') return; stage(1); });
  after(5.45, () => {
    if (G.phase !== 'setbreak') return;
    ui.showSetBreak(false);
    if (G.emoteFxSelf) { G.emoteFxSelf = null; try { ui.setEmoteBubble('me', '', false); ui.setEmoteBubble('ai', '', false); } catch (e) { /* 무시 */ } }
    if (ov) ov.classList.remove('interval-lite');
    if (G.camOrbit) G.camOrbit = null;
    G.restSeq = false;
    G.rest = null;
    P.restLean = 0;
    if (G.view === '1p') rig.setVisible(true);
    restView.hide();
    G.restCool = 14; G.restNext = G.now + 16;   // 인터벌 직후 또 물을 꺼내지 않게
    G.phase = 'serve';
    if (next) next();
  });
}

/* ---------------- 휴식 연출 (물 마시기 · 땀 닦기) ---------------- */
/* v1.28.80 — AI 도발: 상대 머리 위 큰 만화 말풍선(이모지 + 한 마디) + 감정표현 모션.
 *   · AI 는 물 마실 때 가끔 '물 마시며 씩 웃기(smirk_sip)' 등 도발 감정표현을 씁니다 (인게임 전용)
 *   · 감정표현 차단 설정(save.settings.emoteBlock) 이면 표시하지 않습니다. */
const AI_TAUNT_POOL = ['smirk_sip', 'yawn', 'fist', 'salute', 'guitar', 'polish_trophy'];
function aiTaunt(id) {
  if (G.training || G.feeder || G.tutorial || !G.match) return { ok: false, reason: 'mode' };
  if (save.settings && save.settings.emoteBlock) { G.emoteBlocked = (G.emoteBlocked || 0) + 1; return { ok: false, blocked: true }; }
  if (!opponent || !opponent.athlete) return { ok: false, reason: 'none' };
  const def = id ? emoteById(id) : emoteById(AI_TAUNT_POOL[Math.floor(Math.random() * AI_TAUNT_POOL.length)]);
  if (!def) return { ok: false, reason: 'id' };
  const ok = opponent.athlete.emote(def.id);
  if (!ok) return { ok: false, reason: 'busy', id: def.id };
  showEmoteBubble('ai', def);
  return { ok: true, id: def.id, name: def.name, line: emoteLine(def), bubble: def.bubble || def.icon };
}
function startRest(kind, dur, opt) {
  if (G.rest) return false;
  const k = kind === 'wipe' ? 'wipe' : 'drink';
  const d = dur || (k === 'drink' ? 2.8 : 2.3);
  G.rest = { kind: k, t: 0, dur: d };
  P.restLean = 0;
  playerBody.rest(k);
  if (G.view === '1p') { restView.play(k); rig.setVisible(false); }
  /* v1.28.80 — 내가 물 마실 때 AI 도발도 가끔 (상대 이모티콘이 살아 있게) · 인터벌은 stage(0) 에서 따로 처리 */
  if (k === 'drink' && !(opt && opt.noTaunt) && !isOnline() && !G.training && !G.feeder && G.match && Math.random() < 0.55) {
    aiTaunt(Math.random() < 0.6 ? 'smirk_sip' : undefined);
  }
  return true;
}

function updateRest(dt) {
  if (G.view === '3p' && restView.active) restView.hide();
  restView.update(dt);
  if (!G.rest) {
    // 서브 기다림·인터벌에서 가끔 물을 마시거나 땀을 닦습니다
    //  (인터벌 연출 중에는 단계별 동작만 보이도록 임의 휴식은 쉼니다)
    const ok = (G.phase === 'serve' || (G.phase === 'setbreak' && !G.restSeq)) && !G.pause && !P.pending && !(G.phase === 'serve' && G.sh.serveHold);
    G.restCool = Math.max(0, (G.restCool || 0) - dt);
    if (ok && G.restCool <= 0 && G.now > (G.restNext || 0)) {
      G.restCount = (G.restCount || 0) + 1;
      startRest(G.restCount % 2 ? 'drink' : 'wipe');
      G.restCool = 10 + Math.random() * 7;
    }
    return;
  }
  G.rest.t += dt;
  // 1인칭은 팔이 화면에 올라오므로 시선을 살짝 내립니다
  P.restLean = Math.min(1, G.rest.t / 0.4) * (G.rest.kind === 'drink' ? 0.85 : 0.6);
  if (G.rest.t >= G.rest.dur) {
    G.rest = null;
    P.restLean = 0;
    if (restView.active) restView.hide();
    if (G.view === '1p') rig.setVisible(true);
  }
}

/* ============================================================
 * v1.28.70 — 🎭 감정표현(득점 직후·서브 대기·휴식 중) · 상대 차단 토글 · 🏆 승리 세리머니
 * ============================================================ */
function emoteAllowed() {
  if (!G.match || G.training || G.feeder) return false;
  return G.phase === 'serve' || G.phase === 'point' || G.phase === 'setbreak' || G.phase === 'rally';
}
function emoteTap() {
  if (!emoteAllowed()) { toast('감정표현은 득점 직후 · 서브 대기 · 휴식 중에 쓸 수 있어요'); return { ok: false, reason: 'phase' }; }
  const eq = equippedEmote();
  if (!eq) return { ok: false, reason: 'none' };
  const ok = playerBody.emote(eq.id);
  if (!ok) return { ok: false, reason: 'busy', id: eq.id };
  showEmoteBubble('me', eq);
  if (isOnline()) online.sendEmote(eq.id);
  try { sfx.ui(); } catch (e) { /* 무음 */ }
  return { ok: true, id: eq.id, name: eq.name };
}
function applyPeerEmote(p) {
  if (!G.online || !p) return { blocked: false };
  if (save.settings.emoteBlock) { G.emoteBlocked = (G.emoteBlocked || 0) + 1; return { blocked: true }; }
  const def = emoteById(p.id);
  if (!def) return { blocked: false, ignored: true };
  if (opponent && opponent.athlete) opponent.athlete.emote(def.id);
  showEmoteBubble('ai', def);
  return { blocked: false, id: def.id };
}
function applyPeerVictory(p) {
  if (!G.online || !p) return false;
  if (save.settings.emoteBlock) { G.emoteBlocked = (G.emoteBlocked || 0) + 1; return false; }
  const def = celebById(p.id);
  if (!def) return false;
  if (opponent && opponent.athlete) opponent.athlete.victory(def.id);
  showEmoteBubble('ai', def);
  return true;
}
function toggleEmoteBlock(v) {
  save.settings.emoteBlock = v == null ? !save.settings.emoteBlock : !!v;
  persist();
  try { ui.syncEmoteBlock(); } catch (e) { /* 무시 */ }
  toast(save.settings.emoteBlock ? '상대 감정표현·세리머니를 차단했어요' : '상대 감정표현을 다시 보여줘요');
  return save.settings.emoteBlock;
}
/* v1.28.80 — 도발 한 마디(말풍선 문구): 이모지 + 짧은 한 마디가 큰 만화 말풍선에 함께 보입니다 */
const EMOTE_LINES = {
  fist: '한 판 더?', smirk_sip: '여유롭지?', guitar: '분위기 좋은데?', yawn: '심심한데?',
  salute: '잘 받아 봐', polish_trophy: '트로피 닦는 중',
  floor_roar: '끝이다!', knee_roar: '승리는 내 거!', racket_toss: '이게 실력이야!',
};
function emoteLine(def) {
  if (!def) return '';
  if (def.line) return def.line;
  if (def.id && EMOTE_LINES[def.id]) return EMOTE_LINES[def.id];
  return def.name || '';
}
function showEmoteBubble(who, def) {
  const box = G.emoteFxSelf || (G.emoteFxSelf = { me: 0, ai: 0, meIcon: '', aiIcon: '', meTxt: '', aiTxt: '' });
  box[who] = performance.now() + 2300;
  box[who + 'Icon'] = (def && (def.bubble || def.icon)) || '💬';
  box[who + 'Txt'] = emoteLine(def);
  try { ui.setEmoteBubble(who, box[who + 'Icon'], true, box[who + 'Txt']); } catch (e) { /* 무시 */ }
}
const _emV = new THREE.Vector3();
function updateEmoteBubbles() {
  const fx = G.emoteFxSelf;
  /* v1.29.24 — 6점 인터벌(setbreak) 중에는 말풍선을 잠시 숨깁니다(선수 얼굴·물병·수건 가림 0) */
  if (G.restSeq || G.phase === 'setbreak') {
    if (fx) { G.emoteFxSelf = null; try { ui.setEmoteBubble('me', '', false); ui.setEmoteBubble('ai', '', false); } catch (e) { /* 무시 */ } }
    return;
  }
  if (!fx) return;
  const now = performance.now();
  const one = (who, ath) => {
    const on = fx[who] > now;
    ui.setEmoteBubble(who, fx[who + 'Icon'], on, fx[who + 'Txt']);
    if (!on || !ath || !ath.head) return;
    try {
      ath.root.updateMatrixWorld(true);
      _emV.set(0, 0.40, 0);        // v1.28.80 — 머리카락 위로 (큰 말풍선이 얼굴을 가리지 않게)
      ath.head.localToWorld(_emV);
      _emV.project(camera);
      const x = (_emV.x * 0.5 + 0.5) * window.innerWidth;
      const y = (-_emV.y * 0.5 + 0.5) * window.innerHeight;
      ui.placeEmoteBubble(who, x, y);
    } catch (e) { /* 무시 */ }
  };
  one('me', playerBody);
  one('ai', opponent && opponent.athlete);
}

/* 🏆 승리 세리머니 — 결과 화면 진입 전 1.8~2.4초 3인칭 코트 연출 */
function startVictoryCeleb(def, data) {
  clearTimers();
  G.phase = 'victory';
  G.victory = { id: def.id, t: 0, dur: def.dur || 2.2, data };
  G.victoryData = data;
  G.pause = false;
  G.view = '3p';
  /* v1.28.70 — 세리머니 카메라: 네트(z=0) 앞 내 진영 안에서 선수 정면을 잡는 3/4 구도(maxZ 로 네트 너머 이탈 방지).
   *  · 바닥/무릎 포효는 카메라를 낮추어 바닥과 상반신이 보이게 · 라켓 던지기는 하늘(3.8m)까지 올려다보게 */
  if (def.id === 'knee_roar') G.camOrbit = { a: 0.22, d: 2.5, h: 1.12, lookY: 0.78, fov: 62, maxZ: -0.45 };
  else if (def.id === 'floor_roar') G.camOrbit = { a: 0.24, d: 2.7, h: 1.32, lookY: 1.12, fov: 60, maxZ: -0.45 };
  else G.camOrbit = { a: 0.20, d: 2.9, h: 1.50, lookY: 2.05, fov: 66, maxZ: -0.45, keepTop: true };
  try { playerBody.victory(def.id); } catch (e) { /* 무시 */ }
  showEmoteBubble('me', def);
  ui.showHud(false);
  ui.showServe(false);
  ui.showVictory(def);
  try { sfx.combo(4); } catch (e) { /* 무음 */ }
  if (isOnline()) online.sendVictory(def.id);
  return true;
}
function updateVictory(dt) {
  const v = G.victory;
  if (!v) { finishVictory(true); return; }
  v.t += dt;
  updatePlayerBody(dt, 0);
  if (v.t >= v.dur) finishVictory(false);
}
function finishVictory(skipped) {
  const v = G.victory;
  if (!v) return false;
  G.victory = null;
  G.camOrbit = null;
  G.phase = 'over';
  try { if (playerBody.victA) { playerBody.victA = null; playerBody._restoreRacket(); } } catch (e) { /* 무시 */ }
  ui.showVictory(null);
  const data = v.data || G.victoryData;
  G.victoryData = null;
  ui.showResult(data);
  maybeAutoOpenBossChests();   /* v1.29.28 — 보스 승리 보상 상자 자동 개봉 */
  ui.showHud(false);
  ui.showTacticHud(false);
  ui.hideSpeedBadge(); ui.hideTacticClear();
  ui.renderTacticStrip(challengeState());
  sfx.crowd(1);
  if (isOnline()) online.matchEnded();
  return { ok: true, skipped: !!skipped, id: v.id };
}

function setDots() {
  let s = '';
  const total = 1;   // v1.28.33 — 11점 단 1세트
  for (let i = 0; i < total; i++) s += '<i class="' + (i < G.match.sets.me ? 'on' : '') + '"></i>';
  s += '<span style="width:10px"></span>';
  for (let i = 0; i < total; i++) s += '<i class="' + (i < G.match.sets.ai ? 'on' : '') + '"></i>';
  return s;
}

/* ---------------- 시합 시작/종료 ---------------- */
function startMatch(rival, onlineCfg, training) {
  /* v1.29.24 — 첫 온보딩 중에는 튜토리얼(내부 training 인자) 외 일반 시합 시작 차단 */
  if (onboard && !training && !onlineCfg) return { ok: false, reason: 'onboard' };
  // 이전 시합에서 예약된 서브·세트 브레이크 타이머가 새 시합에 끼어들지 않게 정리
  clearTimers();
  /* v1.28.91 — 🚨 시합 진입 전 보조 WebGL 렌더러(가방 히어로 · 3D 보기 팝업 · 캐릭터 히어로) 무조건 강제 해제
   *  → Galaxy A25 에서 WebGL 컨텍스트가 쌓여 메인 캔버스가 죽는(흰 화면 + 😵) 사고 원천 차단 */
  try { if (viewer && viewer.releaseAll) viewer.releaseAll(); } catch (e) { /* 무시 */ }
  try { if (vrmCtl && vrmCtl.holder && !vrmCtl.attached) vrmCtl.dispose(); } catch (e) { /* 무시 */ }
  /* v1.28.62 — 일반 시합/훈련을 시작하면 진행 중이던 튜토리얼 가이드는 정리됩니다 */
  if (G.tutorial && G.tutorial !== training) { G.tutorial = null; ui.showTutorialGuide(false); }
  /* v1.28.52 — 지난 경기의 트로피 상승 연출 예약은 새 시합을 시작하면 폐기 */
  G.trophyAnim = null;
  /* v1.28.76 — 새 시합마다 상대 트로피(±60)를 새로 뽑습니다 */
  G.matchNo = (G.matchNo || 0) + 1;
  G.oppTrophy = null;
  /* v1.28.19 — 발사기 훈련 상태 정리 */
  G.feeder = null;
  if (machine) machine.group.visible = false;
  if (opponent && opponent.athlete && opponent.athlete.root) opponent.athlete.root.visible = true;
  G.training = training || null;
  /* v1.28.57 — 랭크전 자동 매칭: 커트라인에 닿아 승급 도전이 해금됐으면 시작 버튼이 곧 '승급 도전전' */
  if (!training && !onlineCfg) {
    if (rival && rival.boss && !rival.bossRematch && !bossReadyNow()) rival = null;   // v1.29.27 — 🔁 재도전(bossRematch)은 이미 격파했어도 유지 · 그 외 격파/재도전 불가 → 일반 랭크전
    if (!rival && bossReadyNow()) rival = leaguePromoRival();   // v1.28.91 — 승급 커트라인/최종 관문 → BOSS 매치
  }
  G.rival = rival || null;
  G.peerOver = false;
  G.online = onlineCfg ? {
    active: true,
    role: onlineCfg.role === 'guest' ? 'guest' : 'host',
    peerNick: (onlineCfg.peer && onlineCfg.peer.nick) || '상대',
    peerRacket: cleanRacket(onlineCfg.peer && onlineCfg.peer.racket),
    peerAvatar: normalizePeerAvatar(onlineCfg.peer && onlineCfg.peer.avatar) || (avatarId() === 'siwoo' ? 'harin' : 'siwoo'),
    snap: null,
    snaps: [],
    clockOff: 0,
    interpDelay: PEER_BUF,
    lastPeerAt: 0,
    peerSwingT: 0,
    serveSent: false,
  } : null;
  syncStats();
  /* v1.24 — 1:1 온라인도 싱글과 같은 셔틀 속도(1.0배)로 돌립니다.
   *  v1.21의 온라인 0.88배 감속은 '공이 느리다'는 제보의 원인이었습니다. */
  setTempo(1);
  applyRankVisuals();
  P.stamina = P.maxStamina;
  P.x = 0; P.z = -2.6; P.vx = P.vz = 0;
  // 이전 시합에서 남은 동작·연출 상태를 모두 걷어냅니다 (재시작 시 잔존 버그 방지)
  P.jy = 0; P.jvy = 0; P.air = false; P.jumpCd = 0; P.land = 0; P.landT = -1; P.landImpact = 0; P.jumps = 0;
  P.slide = null; P.slideCd = 0; P.slidePose = 0; P.slideT = 0; P.camCrouch = 0;
  P.smx = 0; P.smz = 0; P.intentMag = 0; P.fullPush = 0; P.flickAt = 0;
  P.slideIntent = 0; P.slideIdleViolations = 0; P.slideInputMag = 0; P.autoSlides = 0;
  G.punch = 0;
  P.pending = null; P.swingCool = 0; P.stepT = 0; P.stepHold = 0; P.stepKind = 'idle';
  P.footPhase = 1; P.lunge = 0; P.recoverT = 0; P.bodyJump = 0; P.fatigue = 0; P.breathe = 0;
  P.pivotK = 0;
  P.restLean = 0; P.splitT = 0;
  /* v1.29.27 — 🦶 6코너 풋워크 상태 초기화 */
  P.corner = null; P.cornerAt = null; P.cornerFront = 0; P.jumpTwoFoot = 0; P.jumpCorner = null; P.recoverBack = 0; P.hitCorner = null; P.centerSplitN = 0; P.splitDirX = 0; P.splitDirZ = 0;
  G.hitstop = 0; G.shake = 0; G.kick = 0; G.timeScale = 1; G.feverDecay = 0;
  G.crowdWaveAt = 0; G.crowdWaveV = 0; G.crowdWaveN = 0; G.crowdWave2N = 0; G.landImpact = 0;
  G.rest = null; G.restNext = G.now + 4;
  G.restSeq = false;
  G.camOrbit = null;
  G.victory = null;
  try { ui.showVictory(null); } catch (e) { /* 무시 */ }
  const sbOv = document.getElementById('setbreak');
  if (sbOv) sbOv.classList.remove('interval-lite');   // 인터벌 중 재시작해도 배너 모드가 남지 않게
  G.comboTier = 0;
  G.smashStreak = 0; G.iceSlowT = 0; G.defStepT = 0;
  G.passiveProc = { fire: 0, ice: 0, thunder: 0, water: 0, wind: 0, hidden: 0 };
  skid.clear();
  if (restView.active) restView.hide();
  opponent.setStyle(training ? 'defender' : (rival ? rival.style : (save.settings.style || 'attacker')));
  /* v1.29.24 — AI 체력 현실화: 난이도·보스별 체력 프로필(maxStamina 65~130 · regen 0.9~1.9/s)을 매치 시작 때 적용 */
  opponent.setStaminaProfile(activeDiff());
  /* v1.28.91 — 🔥 보스 전용 유니폼 포인트 컬러 & 아우라 */
  G.bossAura = (rival && rival.boss) ? { color: rival.boss.aura || 0xffd24a, slot: rival.bossSlot | 0 } : null;
  if (rival && rival.boss) {
    try { opponent.athlete.setKit(rival.boss.kit); } catch (e) { /* 무시 */ }
    try { bossAura.material.color.setHex(rival.boss.aura || 0xffd24a); bossAura.visible = true; bossAura.position.set(0, 0.028, 3.05); } catch (e) { /* 무시 */ }
  } else {
    try { bossAura.visible = false; } catch (e) { /* 무시 */ }
  }
  /* v1.28.57 — 트로피 조 매칭 AI 상대: 남/여가 번갈아 등장(키트 색은 스타일 그대로 유지) */
  if (opponent.athlete && opponent.athlete.setGender) {
    G.aiGenderSerial = (G.aiGenderSerial || 0) + (training ? 0 : 1);
    const tierIdx = (arenaInfo(save.trophy || 0) || {}).index | 0;
    const femAI = !training && !onlineCfg && ((G.aiGenderSerial + tierIdx) % 2 === 0);   // 첫 대전 남 → 다음 여 번갈아
    opponent.athlete.setGender(femAI ? 'female' : 'male');
    G.aiGender = femAI ? 'female' : 'male';
  }
  /* v1.28.76 — 내가 시우/하린 VRM 이면 AI 상대도 반대 모델 라이벌 VRM(크림슨 틴트)으로 지연 로딩
   *  v1.28.91 — 1:1 온라인: 내 캐릭터(빈 값/구형 → siwoo·harin) + 상대가 보낸 캐릭터 ID 로 상대 VRM 부착 */
  if (onlineCfg) ensureMyAvatarVrm();
  syncRivalVrm();
  opponent.reset();
  if (onlineCfg) {
    // 상대 아바타는 온라인 상대 전용 색으로 — 내 파란 유니폼과 구분
    opponent.athlete.setKit({ shirt: 0xb03a2e, shorts: 0x14161c, accent: 0xffc24b, hair: 0x120e0c });
    if (G.online.peerRacket) opponent.setRacket(G.online.peerRacket);
  }
  /* v1.28.33 — 모든 경기 11점 단 1세트 (싱글 AI · 1:1 온라인 · 도장깨기 · 훈련장) */
  G.match = new Match(11, true);
  if (onlineCfg) {
    G.match.server = onlineCfg.firstServer === 'ai' ? 'ai' : 'me';
    G.match.serverFirst = G.match.server;
  }
  G.matchStats = {
    hits: 0, perfect: 0, good: 0, late: 0, miss: 0, winners: 0, rallyBest: 0, coins: 0,
    /* v1.28.69 — 스킨 패시브 랠리 상태 초기화 */
    smashStreak: 0, iceSlowT: 0, defStepT: 0, passiveProc: { fire: 0, ice: 0, thunder: 0, water: 0, wind: 0, hidden: 0 },
    smashWinners: 0, smashCount: 0, fever: 0, flame: 0, ironSaves: 0, skillUses: 0, dna: emptyDna(),
    /* v1.28.19 — 인생 스매시 · 전술 챌린지 */
    bestSmashKmh: 0, bestSmash: null, tacticCoins: 0, tacticCleared: [],
  };
  G.coinsEarned = 0;
  G.coinsPost = 0;
  G.log = [];
  G.phase = 'serve';
  G.serveTaken = false;
  G.combo = 0; G.comboBest = 0;
  G.comboBuff = 0;
  G.comboTier = 0;
  G.fever = 0; G.feverArmed = false; G.techArmed = null; G.techCd = 0;
  /* v1.28 — 새 시합(재대결 포함): 스킬 쿨타임·시전·발동·감속 상태를 모두 초기화 */
  G.skill = freshSkillState();
  G.shFx = null; G.ironLand = null; G.lastFlameK = 0;
  G.speedBadgeUntil = 0; G.tacticClearUntil = 0;
  ui.hideSpeedBadge(); ui.hideTacticClear();
  /* v1.28.19 — 리플레이 녹화 버퍼 · 랠리 전술 추적 초기화 */
  initReplayForMatch();
  G.rallyTrack = freshRallyTrack();
  G.lastAiShotType = null;
  G.aiPattern = null;            // v1.28.38 — 새 경기마다 AI 코트 운영·친우침 패턴(pxEma) 초기화
  G.aiTarget = null;
  G.aiHabit = null;              // v1.28.43 — 새 경기마다 유저 구종 습관 학습 초기화
  G.aiHabitZ = 0;
  G.aiCornerHist = null;         // v1.29.24 — 새 경기마다 같은 코너 연속 패턴 초기화
  G.aiCornerX = 0;
  G.aiCorner = null;
  skillAuraMe.hide(); skillAuraOpp.hide();
  ui.setSkillCast(null);
  ui.setVignette('freeze', 0);
  G.openSpace = 0;
  ui.setOpenSpace(0, false);
  G.pause = false;
  G.timeScale = 1;
  G.sh = makeShuttle();
  G.incoming = null;
  G.guide.on = false;
  shuttleView.hide();
  ui.hideResult();
  ui.showMenu(false);
  ui.showHud(true);
  ui.setChips();
  ui.updateHud(G.match);
  /* v1.28.43 — 새 경기: 전자 점수판 0:0 · 관중 환호 초기화 */
  if (gym && gym.setScore) gym.setScore(G.match.points.me, G.match.points.ai);
  if (gym && gym.cheer) gym.cheer(0);
  ui.showServe(false);
  ui.showPause(false);
  /* v1.28.19 — 오늘의 전술 챌린지 준비 + 상단 미션 배지 (싱글 시합에서만) */
  ensureTacticChallenges();
  refreshTacticHud();

  // 첫 시합엔 상대 서브로 시작해 바로 랠리를 느끼게 (온라인은 방장이 서브권을 정합니다)
  if (!onlineCfg && (!save.flags || !save.flags.played)) {
    save.flags = save.flags || {};
    save.flags.played = true;
    G.match.server = 'ai';
    G.match.serverFirst = 'ai';
    persist();
    after(0.7, () => toast('첫 랠리 — 화면을 스와이프해 받아치세요!'));
  }
  G.view = save.settings.view3p ? '3p' : '1p';
  resize();
  applyView();
  sweepForceSinglePass(scene);
  beginServe();
  /* v1.28.91 — 🔥 승급전 BOSS 등장 인트로 배너(1.85초 · 어두운 붉은/골드 스포트라이트) · 그동안 경기 일시정지 */
  if (rival && rival.boss) {
    G.bossIntro = { boss: rival.boss, slot: rival.bossSlot | 0, final: !!rival.final, t0: (typeof performance !== 'undefined' ? performance.now() : Date.now()),
      vsPhase: 'vrm', vsWait: 0, vsStable: 0, vsMs: {}, vsReady: false };   /* v1.29.28 — VS 대기 + 워밍 단계 */
    G.pause = true;
    try { ui.showServe(false); ui.showBossIntro(rival.boss, rival.bossSlot | 0); } catch (e) { /* 무시 */ }
  } else {
    G.bossIntro = null;
    try { ui.showBossIntro(null); } catch (e) { /* 무시 */ }
  }
  if (rival) {
    const rtag = rival.boss
      ? ('🔥 승급전 BOSS · ' + (rival.boss.who ? (rival.boss.who + ' (' + rival.name + ')') : rival.name))
      : (rival.challenge ? ('🏆 도전 · ' + rival.name) : ('도장깨기 · ' + rival.name));
    const dly = (rival && rival.boss) ? 2.05 : 0.5;   // 보스는 인트로 배너가 끝난 뒤 토스트·힌트
    after(dly, () => toast(rtag));
    after(dly + 0.9, () => ui.hint(rival.line, 3400));
  }
  ui.setFever(0, false, false);
  ui.setCombo(0);
  if (onlineCfg) {
    // 1:1 온라인 — 상대 정보를 먼저 보여 주고 바로 시작
    after(0.4, () => toast('1:1 온라인 · ' + (G.online.peerNick || '상대')));
    after(1.1, () => ui.hint(G.match.server === 'me' ? '내 서브로 시작 — 서브 버튼을 누르세요' : '상대 서브를 기다리는 중…', 3200));
    return;
  }
  // 온보딩 힌트
  const crossHint = () => ui.hint('뒤 대각 살짝 내리면 크로스 드롭 · 앞 대각 = 크로스 헤어핀', 4600);
  if (!save.flags || !save.flags.onboarded) {
    save.flags = save.flags || {};
    save.flags.onboarded = true;
    save.flags.crosshint = true;
    persist();
    after(1.2, () => ui.hint('왼쪽 조이스틱 = 이동 · 화면 아무 데나 스와이프 = 스윙', 4200));
    after(5.6, () => ui.hint('뒤: ↑올리면 클리어 · ↓살짝 드롭 · ↓세게 스매시', 4400));
    after(10.0, () => ui.hint('앞: ↑살짝 헤어핀 · ↑세게 언더 · ↓푸시', 4400));
    after(14.4, crossHint);
  } else if (!save.flags.crosshint) {
    // 새 구질(크로스)을 한 번만 안내 — 이미 해본 사람에게도 한 번은 보입니다
    save.flags.crosshint = true;
    persist();
    after(2.6, crossHint);
  }
  if (G.match.server === 'me') after(0.6, () => ui.hint('서브 버튼을 눌러 랠리 시작', 3000));
}

function endMatch() {
  if (G.phase === 'over') return;
  if (G.online) { G.online.earlyPoint = null; G.online.landSent = false; }
  clearTimers();
  G.phase = 'over';
  const m = G.match;
  const win = m.winner === 'me';
  const diff = activeDiff();
  const style = AI_STYLES[(G.rival && G.rival.style) || save.settings.style || 'attacker'];
  const swings = Math.max(1, G.matchStats.hits + G.matchStats.miss);
  const perfectRate = Math.round((G.matchStats.perfect / swings) * 100);

  // 레이팅 — 온라인·하위 조 도전(친선) 경기는 급수(레이팅)를 건드리지 않습니다
  const onl = isOnline();
  const chInfo = (G.rival && G.rival.challenge) ? G.rival : null;
  const lpInfo = (G.rival && G.rival.leaguePromo) ? G.rival : null;
  const friendly = onl || !!chInfo;
  const base = { rookie: 16, mid: 30, pro: 48 }[diff.key] || 30;
  const styleMul = { defender: 1.0, attacker: 1.05, netter: 1.05, allround: 1.15 }[style.key] || 1;
  let delta = win ? base * styleMul : -base * 0.55 * styleMul;
  delta += ((perfectRate / 100) - 0.35) * 26;
  delta += G.matchStats.winners * 0.5;
  delta -= G.matchStats.miss * 1.1;
  delta = Math.round(clamp(delta, -50, 70));
  if (friendly) delta = 0;
  else save.rating = Math.max(700, Math.round((save.rating || 1000) + delta));
  /* v1.28.19 — 트로피 & 아레나(등급): 승리 상승 · 패배 소폭 하락(현재 아레나 아래로는 내려가지 않음)
   * v1.28.57 — 승급 도전전(leaguePromo) 승리: 정식 승급 + 상한 해제 + 보너스 / 패배: 커트라인-15
   *            하위 조 도전(challenge): 친선 — 트로피·레이팅 변동 0, 승리 시 소량 골드 */
  let trophyRes;
  let promoLeagueRes = null;
  let challengeGold = 0;
  if (onl) {
    const t0 = save.trophy || 0;
    trophyRes = { before: t0, after: t0, delta: 0, arenaBefore: arenaIndex(t0), arenaAfter: arenaIndex(t0) };
  } else if (chInfo) {
    const t0 = save.trophy || 0;
    trophyRes = { before: t0, after: t0, delta: 0, arenaBefore: arenaIndex(t0), arenaAfter: arenaIndex(t0) };
    if (win) challengeGold = LEAGUE_CHALLENGE_GOLD[chInfo.leagueIdx | 0] || 16;
    promoLeagueRes = { ok: true, friendly: true, gold: challengeGold, leagueIdx: chInfo.leagueIdx | 0 };
  } else if (lpInfo) {
    /* v1.28.91 — 🔥 승급전 BOSS 매치: 승리 = 정식 승급(또는 최종 보스 격파) + 🔑·상자·칭호 / 패배 = 소폭 트로피 손실 + 바로 재도전 */
    const bossDef = G.rival.boss || null;
    const bslot = G.rival.bossSlot | 0;
    const bossRematch = !!G.rival.bossRematch;   /* v1.29.27 — 🔁 이미 격파한 보스 재도전 */
    if (bossRematch) {
      /* v1.29.27 — 🔁 재도전: 첫 클리어 보상(프리미엄 박스·열쇠·칭호·승급) 중복 0 · 일반 1판 수준(코인·EXP·일반 상자·트로피 상승)만 */
      if (win) {
        const gain = (TROPHY_GAIN[diff.key] || 24) + (TROPHY_STYLE_BONUS[style.key] || 0) + (perfectRate >= 55 ? 2 : 0);
        trophyRes = addTrophy(gain);
        promoLeagueRes = { ok: true, rematch: true, promoted: false, final: !!G.rival.final, boss: bossDef, bossSlot: bslot,
          gold: BOSS_REMATCH_GOLD, trophyBonus: trophyRes.delta, keys: 0, chest: null, premium: null, title: null };
      } else {
        const t0 = save.trophy || 0;
        trophyRes = { before: t0, after: t0, delta: 0, arenaBefore: arenaIndex(t0), arenaAfter: arenaIndex(t0) };
        promoLeagueRes = { ok: false, failed: true, rematch: true, lossDrop: 0, boss: bossDef, bossSlot: bslot, retry: false };
      }
    } else if (win) {
      let pr = { ok: false };
      if (!G.rival.final) {
        /* 재도전(패배 후 -8) 상태에서도 커트라인에 닿도록 부족분을 먼저 채워 승급이 막히지 않게 */
        const capNow = leagueCap(unlockedLeague());
        if (capNow != null && (save.trophy || 0) < capNow) addTrophy(capNow - (save.trophy || 0));
        pr = promoteLeague();
      } else {
        addTrophy(24);   // 최종 보스 격파 보너스 트로피
      }
      const rB = addTrophy(LEAGUE_PROMO.trophy);
      trophyRes = { before: rB.before, after: rB.after, delta: rB.delta, arenaBefore: rB.arenaBefore, arenaAfter: rB.arenaAfter, unlockedLeague: unlockedLeague() };
      const bossRew = grantBossReward(bossDef, bslot);
      promoLeagueRes = {
        ok: true, promoted: G.rival.final ? false : !!pr.ok, final: !!G.rival.final, boss: bossDef, bossSlot: bslot,
        league: pr.league || null, from: pr.from || null, gold: LEAGUE_PROMO.gold, trophyBonus: rB.delta,
        keys: bossRew.keys, chest: bossRew.chest, premium: bossRew.premium, title: bossRew.title,
      };
      if (pr.ok || G.rival.final) { G.trophyAnim = null; }
    } else {
      const r = dropForBossLoss(bslot, !!G.rival.final) || { before: save.trophy || 0, after: save.trophy || 0, delta: 0 };
      trophyRes = { before: r.before, after: r.after, delta: r.delta, arenaBefore: arenaIndex(r.before), arenaAfter: arenaIndex(r.after) };
      promoLeagueRes = { ok: false, failed: true, lossDrop: Math.abs(r.delta || 0), boss: bossDef, bossSlot: bslot, retry: true };
    }
  } else if (win) {
    const gain = (TROPHY_GAIN[diff.key] || 24) + (TROPHY_STYLE_BONUS[style.key] || 0) + (perfectRate >= 55 ? 2 : 0);
    trophyRes = addTrophy(gain);
  } else {
    const curAr = arenaOf(save.trophy || 0);
    const loss = Math.min(TROPHY_LOSS[diff.key] || 10, Math.max(0, (save.trophy || 0) - curAr.min));
    trophyRes = addTrophy(-loss);
  }
  /* v1.28.52 — 경기 후 시작 화면에서 트로피 상승을 연출할 재료(세션 한정 — 새로고침/재진입 시 재발동 없음) */
  const leagueUp = !!(promoLeagueRes && promoLeagueRes.ok && promoLeagueRes.promoted);
  if (!friendly && trophyRes && (trophyRes.delta !== 0 || leagueUp)) {
    G.trophyAnim = { before: trophyRes.before, after: trophyRes.after, delta: trophyRes.delta, arenaUp: leagueUp || trophyRes.arenaAfter > trophyRes.arenaBefore, leagueUp };
  } else {
    G.trophyAnim = null;
  }
  /* v1.28.19 — 승리 시 빈 상자 칸(최대 4칸)에 상자 1개 지급. 꽉 차면 '상자 슬롯 가득 참' */
  let chestDrop = null;
  if (win && !friendly) {
    const ctype = rollChestForArena(arenaIndex(save.trophy || 0));
    const g = grantChest(ctype);
    chestDrop = g.ok ? { ok: true, type: ctype, def: CHEST_TYPES[ctype], slot: g.slot }
      : { ok: false, reason: 'full' };
  } else if (win && onl) {
    chestDrop = { ok: false, reason: 'online' };
  }
  /* v1.29.24 — 시합 승리 시 리그별 프리미엄 박스 잭팟 드롭 (D 0% 잠김 · C 0.6% · B~A 0.9% · 자강~선수 1.0%)
   *  · 빈 상자 칸이 있으면 박스 저장 · 4칸 꽉 찼으면 날아가지 않게 즉시 개봉 */
  const premiumDrop = (win && !friendly && !G.training && !G.feeder && !(lpInfo && lpInfo.bossRematch)) ? premiumWinDrop() : null;
  /* v1.29.28 — 🎁 보스 승리 보상 상자는 결과 화면에서 '바로' 자동 개봉(열쇠 0 · 해금 대기 0초 · 여러 개면 차례대로).
   *  · 최초 클리어: 보스 보상 상자 → 프리미엄 박스 → 일반 승리 상자 순
   *  · 재도전: 일반 승리 상자만(첫 클리어 보상 중복 지급 규칙 그대로 — 열쇠·칭호·프리미엄 0) */
  G.bossChestQueue = []; G.bossChestOpened = [];
  if (win && lpInfo && promoLeagueRes && promoLeagueRes.ok) {
    const addQ = (slot, src) => { if (slot != null && slot >= 0 && !G.bossChestQueue.some((q) => q.slot === slot)) G.bossChestQueue.push({ slot: slot | 0, source: src }); };
    if (!promoLeagueRes.rematch) {
      if (promoLeagueRes.chest && promoLeagueRes.chest.ok) addQ(promoLeagueRes.chest.slot, 'boss');
      if (promoLeagueRes.premium && promoLeagueRes.premium.ok && promoLeagueRes.premium.placed) addQ(promoLeagueRes.premium.slot, 'premium');
    }
    if (chestDrop && chestDrop.ok) addQ(chestDrop.slot, 'win');
  }
  save.record.matches += 1;
  if (win) save.record.wins += 1; else save.record.losses += 1;
  save.record.bestRally = Math.max(save.record.bestRally || 0, G.matchStats.rallyBest);
  save.record.lastReport = {
    at: Date.now(), perfectRate, bestRally: G.matchStats.rallyBest,
    winners: G.matchStats.winners, miss: G.matchStats.miss, win,
  };
  persist();

  /* v1.26 — AI 난이도별 차등 보상: 트로피 조가 높을수록 경기 골드·EXP가 커집니다
   *  (자동 매칭 diff.key 기준 rookie ×1.0 · mid ×1.4 · pro ×1.85 · elite ×2.35). 온라인·도전은 배율 없음. */
  const recMul = friendly ? 1 : ((DIFF_REWARD[diff.key] || { mul: 1 }).mul);
  /* v1.29.24 — 랠리·피버 보너스(G.coinsPost)는 배율 밖 후가산 */
  const postCoins = Math.round(G.coinsPost || 0);
  const coins = Math.round((G.coinsEarned + (win ? REWARD.matchWin : REWARD.matchLose) + (win ? REWARD.setWin * m.sets.me : 0)) * recMul) + postCoins;
  addCoins(coins);
  /* v1.28.57 — 승급 도전전 보너스 골드 · 하위 조 도전 승리 소량 골드 */
  const leagueBonusGold = (promoLeagueRes && promoLeagueRes.ok) ? (promoLeagueRes.gold || 0) : 0;
  if (leagueBonusGold) addCoins(leagueBonusGold);
  G.coinsEarned = 0;
  G.coinsPost = 0;

  // 성장 정산 — EXP·연승·미션·업적 (+ v1.28.69 스킨 성장형 EXP/골드 보너스)
  /* v1.28.70 — 🔥 연승 인정 범위: 내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만.
   *  하위 조 친선 도전(challenge)·도장깨기(rival)·훈련은 연승 카운트와 초기화에서 모두 제외 */
  const streakEligible = onl || !!lpInfo || (!G.training && !G.rival);
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과: 골드 보너스는 보상 계산에 그대로 적용(온라인 포함 · 스탯만 공정 캡) */
  const collGoldPct = (collectionState().gold) || 0;
  const prog = settleMatch({
    win, perfect: G.matchStats.perfect, bestRally: G.matchStats.rallyBest,
    winners: G.matchStats.winners, smashWinners: G.matchStats.smashWinners,
    smashes: G.matchStats.smashCount, rival: !!G.rival, mul: recMul,
    matchCoins: coins,
    streakEligible,
    skinExpPct: (G.skinPass && G.skinPass.expPct) || 0,
    skinGoldPct: (G.skinPass && G.skinPass.goldPct) || 0,
    collectionGoldPct: collGoldPct,
  });
  /* v1.28.80 — 🔥 연승 트로피 보너스: 랭크 승리(내 조 AI 매치 · 승급 도전 승리)에서 현재 연승 구간만큼 트로피 추가
   *  · 3~4연승 +2 · 5~9연승 +4 · 10~14연승 +6 · 15연승 이상 +8
   *  · 하위 조 친선 도전(challenge)·도장깨기(rival)·1:1 온라인(친선)·훈련은 제외 (streakEligible && !friendly)
   *  · 기존 15연승마다 🔑+1 은 settleMatch 그대로 유지 */
  let streakTrophy = 0;
  if (win && streakEligible && !friendly) streakTrophy = streakTrophyBonus(prog.streak || 0);
  if (streakTrophy > 0) {
    const rSt = addTrophy(streakTrophy);
    trophyRes = Object.assign({}, rSt, {
      delta: (trophyRes.delta || 0) + rSt.delta,
      arenaBefore: trophyRes.arenaBefore, arenaAfter: rSt.arenaAfter,
      streakTrophy, streak: prog.streak || 0,
    });
    if (!friendly && (trophyRes.delta !== 0 || leagueUp)) {
      G.trophyAnim = { before: trophyRes.before, after: trophyRes.after, delta: trophyRes.delta, arenaUp: leagueUp || trophyRes.arenaAfter > trophyRes.arenaBefore, leagueUp };
    }
  }
  let rivalClear = null;
  const isPromo = !!(G.rival && G.rival.promo);
  if (win && G.rival && !isPromo && !G.rival.leaguePromo && !G.rival.challenge) {
    rivalClear = clearRival(G.rival.id);
  }
  // v1.8 — 급수: 일반 시합은 시합 포인트 적립, 승급전은 급수 상승/재도전
  const promoRes = isPromo ? settlePromo(win) : null;
  const promoGain = (!onl && !isPromo) ? addPromoPoints(win) : null;
  /* v1.28.57 — '랭크 시합 5승' 전술 도전: 온라인·하위 조 도전(친선)을 뺀 랭크 승리만 누적 */
  if (win && !onl && !chInfo && !G.training) bumpTactic('t_rankwin5', 1);
  if (isPromo && win) applyRankVisuals();

  // 내 배드민턴 DNA
  const dna = dnaSummary(G.matchStats.dna);
  const dnaT = dnaTitle(dna);
  dna.title = dnaT.name;
  dna.titleDesc = dnaT.desc;
  dna.titleColor = dnaT.color;
  save.dna.last = dna;
  save.dna.count = (save.dna.count || 0) + 1;
  persist();

  const grade = gradeOf(save.rating);
  const exp = expInfo();
  // 결과 화면에는 이번 시합으로 실제 들어온 코인 총액(연승·도장·레벨업 포함)을 보여 줍니다
  const levelCoins = prog.levelUps.reduce((a, x) => a + (x.coin || 0), 0);
  const totalCoins = coins + (prog.streakBonus || 0) + (rivalClear && rivalClear.ok ? rivalClear.coin : 0) + levelCoins
    + (promoRes && promoRes.ok && promoRes.reward ? promoRes.reward : 0) + (G.matchStats.tacticCoins || 0) + (leagueBonusGold || 0)
    + ((prog.skinBonus && prog.skinBonus.gold) || 0) + ((prog.collectionBonus && prog.collectionBonus.gold) || 0);
  /* v1.28.19 — 인생 스매시 리플레이 캡처 마무리 (리플레이 가능 여부 확정) */
  finalizeReplayCapture();
  const data = {
    win,
    online: onl,
    sets: m.setHistory.length ? m.setHistory : [{ me: m.points.me, ai: m.points.ai }],
    opponent: onl ? G.online.peerNick : (G.rival ? G.rival.name : style.name),
    diff: onl ? '1:1 온라인' : diff.name,
    rewardMul: recMul,
    perfect: perfectRate,
    bestRally: G.matchStats.rallyBest,
    winners: G.matchStats.winners,
    miss: G.matchStats.miss,
    coins: totalCoins,
    matchCoins: coins,
    bonus: prog.streakBonus + (rivalClear && rivalClear.ok ? rivalClear.coin : 0),
    grade,
    gradeName: grade.name,
    rating: save.rating,
    ratingDelta: delta,
    racket: racket(),
    racketName: (BODIES[racket().body] || {}).name || '',
    date: cardDateStr(),
    url: 'csw42060713-byte.github.io/badminton-rally-3d',
    shareText: cardTr('코트 스매시 · ' + grade.name + ' · ' + dnaT.name),
    dna,
    level: exp.level,
    levelFrac: exp.frac,
    expGain: prog.expGain,
    /* v1.28.69 — 결과 화면 스킨 보너스 별도 표기용 */
    skinBonus: prog.skinBonus || null,
    /* v1.29.24 — ✨ 도감 보유효과 골드 보너스(결과 화면 표기용) */
    collectionBonus: prog.collectionBonus || null,
    collectionStats: G.collectionApplied ? { smash: +G.collectionApplied.smash.toFixed(4), speed: +G.collectionApplied.speed.toFixed(4), stamina: +G.collectionApplied.stamina.toFixed(4), gold: +(G.collectionApplied.gold || 0).toFixed(4), capped: !!G.collectionApplied.capped } : null,
    skinName: G.skinId ? (((skinById(G.skinId) || {}).name) || G.skinId) : null,
    passiveProc: Object.assign({}, G.passiveProc),
    levelUps: prog.levelUps,
    streak: prog.streak,
    streakKey: prog.streakKey || 0,
    streakTrophy,   /* v1.28.80 — 🔥 N연승 보너스 트로피 +X */
    streakRemain: prog.streakRemain,
    streakEligible: prog.streakEligible,
    missionsDone: prog.missionsDone.length,
    rivalClear: rivalClear && rivalClear.ok ? rivalClear : null,
    rivalNext: rivalClear && rivalClear.ok ? rivalClear.next : null,
    promo: promoRes,
    promoOpen: !!(promoGain && promoGain.opened),
    promoGain: promoGain ? promoGain.gain : 0,
    rank: promoInfo(),
    /* v1.28.19 — 트로피·아레나·상자·콤보 */
    trophy: trophyRes,
    promoLeague: promoLeagueRes,
    /* v1.28.91 — 🔥 보스 매치 정보(결과 화면 보스 배너용) */
    boss: (G.rival && G.rival.boss) ? { id: G.rival.boss.key, name: G.rival.boss.name, icon: G.rival.boss.icon || '🔥', title: G.rival.boss.tag || '', slot: G.rival.bossSlot | 0, final: !!G.rival.final, desc: G.rival.boss.desc || '', rewardText: bossRewardText(G.rival.boss) } : null,
    challenge: chInfo ? { ok: !!win, leagueIdx: chInfo.leagueIdx | 0, gold: challengeGold, trophyDelta: 0 } : null,
    arena: arenaInfo(save.trophy || 0),
    arenaBefore: ARENAS[trophyRes.arenaBefore],
    arenaAfter: ARENAS[trophyRes.arenaAfter],
    arenaUp: leagueUp || trophyRes.arenaAfter > trophyRes.arenaBefore,
    leagueUp,
    promoReady: promoReady(),
    chest: chestDrop,
    premium: premiumDrop,
    comboMax: G.matchStats.comboMax || 0,
    comboBonus: G.matchStats.comboBonus || 0,
    /* v1.28.19 — 인생 스매시 · 전술 챌린지 */
    smash: (() => {
      const b = G.matchStats.bestSmash;
      const kmh = (b && b.kmh) || save.record.bestSmashKmh || 0;
      const hasReplay = !!(G.replay && G.replay.best && G.replay.best.n >= 8);
      return { kmh, matchBest: (b && b.kmh) || 0, label: b ? b.label : '내 최고 기록', type: b ? b.type : '', comboMax: G.matchStats.comboMax || 0, hasReplay };
    })(),
    tactics: {
      cleared: (G.matchStats.tacticCleared || []).slice(),
      coins: G.matchStats.tacticCoins || 0,
      doneToday: challengeState().doneCount,
      total: 3,
    },
  };
  /* v1.28.70 — 승리 시 장착한 🏆 승리 세리머니를 1.8~2.4초 먼저 재생한 뒤 결과 화면으로 */
  const vcDef = win ? equippedCeleb() : null;
  if (vcDef && !G.training && !G.feeder) {
    data.victory = { id: vcDef.id, name: vcDef.name, icon: vcDef.icon };
    startVictoryCeleb(vcDef, data);
    return;
  }
  ui.showResult(data);
  maybeAutoOpenBossChests();   /* v1.29.28 — 보스 승리 보상 상자 자동 개봉 */
  ui.showHud(false);
  ui.showTacticHud(false);
  ui.hideSpeedBadge(); ui.hideTacticClear();
  ui.renderTacticStrip(challengeState());
  sfx.crowd(win ? 1 : 0.2);
  if (onl) online.matchEnded();
}

/* ---------------- DNA 집계 ---------------- */
function emptyDna() {
  return { byType: {}, zone: [0, 0, 0, 0, 0, 0, 0, 0, 0], total: 0, smashMax: 0, front: 0, back: 0, left: 0, right: 0, tech: 0 };
}

function recordDna(type, tx, tz, vel, q, techId, fever) {
  const m = G.matchStats;
  if (!m) return;
  const d = m.dna || (m.dna = emptyDna());
  const kind = type === 'net' ? 'net' : type;
  d.byType[kind] = (d.byType[kind] || 0) + 1;
  d.total += 1;
  // 상대 코트를 3×3 으로 — 화면 기준 왼쪽 = 월드 +x
  const col = tx > 0.77 ? 0 : (tx < -0.77 ? 2 : 1);
  const row = tz < 2.9 ? 0 : (tz < 4.9 ? 1 : 2);
  d.zone[row * 3 + col] += 1;
  if (tz < 3.0) d.front += 1; else d.back += 1;
  if (tx > 0.4) d.left += 1; else if (tx < -0.4) d.right += 1;
  const kmh = Math.hypot(vel.vx, vel.vy, vel.vz) * 3.6 * (fever ? 1 : 1);
  if (kmh > d.smashMax) d.smashMax = kmh;
  if (type === 'smash' || type === 'kill' || type === 'jumpSmash' || type === 'jumpCut') m.smashCount = (m.smashCount || 0) + 1;
}

function dnaSummary(d) {
  d = d || emptyDna();
  const total = d.total || 1;
  const raw = {};
  Object.keys(d.byType).forEach((k) => { raw[k] = d.byType[k] / total; });
  // 앞·가운데·뒤 샷 이름(헤어핀·언더·푸시·공죽이기)을 기존 4분류로 묶어
  // DNA 제목·결과 카드가 같은 체계로 읽히게 합니다.
  const ratio = {
    smash: (raw.smash || 0) + (raw.kill || 0) + (raw.jumpSmash || 0) + (raw.jumpCut || 0),
    drop: (raw.drop || 0) + (raw.net || 0) + (raw.hairpin || 0) + (raw.crossDrop || 0) + (raw.crossHairpin || 0) + (raw.jumpDrop || 0),
    clear: (raw.clear || 0) + (raw.lift || 0) + (raw.under || 0),
    drive: (raw.drive || 0) + (raw.push || 0),
  };
  Object.keys(raw).forEach((k) => { if (ratio[k] == null) ratio[k] = raw[k]; });
  return {
    total: d.total,
    byType: Object.assign({}, d.byType),
    ratio,
    zone: d.zone.slice(),
    smashMax: Math.round(d.smashMax || 0),
    front: d.front, back: d.back, left: d.left, right: d.right,
    tech: d.tech,
  };
}

function quitToMenu() {
  if (isOnline()) online.leave('1:1 대전을 나갔습니다');
  /* v1.28.62 — 튜토리얼 중 나가도 보상 없이 바로 메뉴로(잔여 타이머·가이드 정리) */
  if (G.tutorial && !G.tutorial.done) { finishTutorial('quit'); ui.showPause(false); return; }
  /* v1.28.36 — 발사기 훈련 중 포기해도 세션 골드를 1회 정산(finishFeeder)한 뒤 종료합니다. */
  if (G.feeder && !G.feeder.done) { finishFeeder('quit'); ui.showPause(false); return; }
  if (G.phase === 'over' || G.phase === 'menu') { ui.showPause(false); goMenu(); return; }
  // 진행 중 포기 — 지금까지 번 코인 + 포기 위로금은 항상 준다
  addCoins((G.coinsEarned || 0) + (G.coinsPost || 0) + REWARD.quit);
  G.coinsEarned = 0;
  G.coinsPost = 0;
  save.record.matches += 1;
  save.record.losses += 1;
  persist();
  ui.showPause(false);
  ui.showHud(false);
  goMenu();
}

/* ============================================================
 * v1.28.91 — 로비 화면 모드(2d 키아트 / 3d 캐릭터) · ⚡ 3~5초 매칭 큐 · 🎓 첫 90초 온보딩
 * ============================================================ */
function lobbyMode() { return (save.settings && save.settings.lobbyMode === '3d') ? '3d' : '2d'; }
function isLobby2D() { return G.phase === 'menu' && lobbyMode() === '2d'; }
function onLobbyModeChange(mode) {
  try { ui.syncLobbyMode(); ui.refreshMenu(); } catch (e) { /* 무시 */ }
  if (mode === '3d') {
    /* 3D 캐릭터 로비 복원: 즉시 카메라 프레이밍 + 한 프레임 렌더 */
    _mfr.age = 99;
    try { updateMenuCam(0); if (!viewer.open) renderer.render(scene, camera); } catch (e) { /* 무시 */ }
  } else {
    /* v1.28.91 — 2D 키아트로 돌아가면 3D 로비 톡! 반응·말풍선 잔상 제거(2D 로비는 깔끔 유지) */
    try {
      if (playerBody) playerBody.lobbyA = null;
      const b = document.getElementById('lobby-bubble'); if (b) { b.classList.remove('show'); b.style.opacity = '0'; }
      const h = document.getElementById('lobby-hearts'); if (h) h.innerHTML = '';
      G.lobbyTapUntil = 0; G.lobbyBubbleOn = false;
    } catch (e) { /* 무시 */ }
  }
  return mode;
}
function _playerDisplayName() {
  const n = String((save.profile && save.profile.nick) || '').trim();
  if (n) return n;
  return avatarId() === 'harin' ? '하린' : '시우';
}

/* ---------- ⚡ 3~5초 매칭 큐 ---------- */
let _mmState = null;
function _mmPickDuration() {
  try { const m = /[?&]mm=([0-9.]+)/.exec(location.search); if (m) return Math.max(0.3, Math.min(10, parseFloat(m[1]) || 4)); } catch (e) { /* 무시 */ }
  return 3.0 + Math.random() * 2.0;
}
function _mmWarm() {
  /* 상대 VRM · 코트 셰이더 · 첫 프레임 텍스처 동시 웜업 */
  const info = { rivalVrm: null, shader: null, env: null };
  try { const want = rivalAvatarIdFor(avatarId()); if (want) { syncRivalVrm(); info.rivalVrm = 'kick'; } } catch (e) { info.rivalVrm = 'err'; }
  try { if (gym && gym.ensureEnv) { gym.ensureEnv(); info.env = 'ok'; } } catch (e) { info.env = 'err'; }
  try {
    /* v1.28.91 — compileAsync 폴링은 머티리얼 교체 시 uncaught TypeError(isReady) → 웜업은 동기 compile 로 */
    renderer.compile(scene, camera); info.shader = 'sync';
  } catch (e) { info.shader = 'err'; }
  try { if (gym && gym.warmSkins) gym.warmSkins(); } catch (e) { /* 무시 */ }
  return info;
}
function queueQuickMatch(opt) {
  opt = opt || {};
  if (G.tutorial) return { ok: false, reason: 'tutorial' };
  if (onboard) return { ok: false, reason: 'onboard' };   /* v1.29.24 — 첫 온보딩 중 시합 시작 우회 차단 */
  if (_mmState && _mmState.active) return { ok: false, reason: 'busy' };
  if (isOnline()) return { ok: false, reason: 'online' };
  ui.hideResult();
  const dur = opt.dur != null ? Math.max(300, Math.round(opt.dur)) : Math.round(_mmPickDuration() * 1000);
  const promo = promoReady();
  const rival = promo ? leaguePromoRival() : null;
  /* v1.29.27 — 보스 승급 매칭이면 레이더 VS 카드에 보스 이름(예린 등)과 실제 초상화를 띄웁니다 */
  const bossNow = (rival && rival.boss) ? rival.boss : null;
  const oppName = bossNow ? (bossNow.who || rival.name) : (rival ? rival.name : (arenaInfo(save.trophy || 0).arena.name + ' 리그 라이벌'));
  ui.showMatchQueue({ dur, me: _playerDisplayName(), title: promo ? '🔥 승급 도전 매칭' : '🏸 시합 매칭', headline: '상대를 찾는 중…', boss: bossNow });
  const warm = _mmWarm();
  const st = { active: true, t0: performance.now(), dur, rival, promo, warm, done: false, cancelled: false };
  _mmState = st;
  st.timer = setTimeout(() => {
    if (!st.active) return;
    st.active = false; st.done = true;
    try { ui.matchQueueFindRival(oppName, bossNow); } catch (e) { /* 무시 */ }
    st.timer2 = setTimeout(() => {
      try { ui.hideMatchQueue(); } catch (e) { /* 무시 */ }
      if (st.cancelled) return;
      startMatch(rival);
    }, 240);
  }, dur);
  return { ok: true, dur, queued: true, promo, warm };
}
function cancelMatchQueue() {
  const st = _mmState;
  if (!st) { try { ui.hideMatchQueue(); } catch (e) { /* 무시 */ } return false; }
  if (!st.active) return false;
  st.active = false; st.cancelled = true;
  clearTimeout(st.timer); clearTimeout(st.timer2);
  try { ui.hideMatchQueue(); } catch (e) { /* 무시 */ }
  return true;
}

/* ---------- 🎓 v1.29.24 첫 튜토리얼 3막 온보딩: 5구질 실습 → 상자 1탭 개봉 → 가방 내 파츠 1탭 장착 ----------
 *   · 1막: startTutorial('onboard') — 서브·클리어·드롭·언더·스매시 (성공 즉시 통과 · 우상단 [건너뛰기] 항상 노출)
 *   · 2막: 완료 보상 지급 후 로비로 → 받은 일반 상자 슬롯만 스포트라이트 + 말풍선 → 실제 버튼 1탭 개봉(기존 히어로 연출)
 *   · 3막: 상자 개봉 닫으면 하단 🎒 가방 버튼 → 🧩 내 파츠 탭 → 받은 파츠 카드 1탭 장착 → "준비 완료! 이제 D조 매치에 도전해 보세요!"
 *   · 완료/건너뛰기 모두 save.flags.tutorialDone(+onboardDone) 저장 → 재방문·새로고침 후 0건 재등장
 * -------------------------------------------------------------------------------------------------------------- */
let onboard = null;
function onboardIsNewbie() {
  if (TESTMODE) return false;
  try { if (/[?&]onboard=0/.test(location.search) && /[?&]test=1/.test(location.search)) return false; } catch (e) { /* 무시 */ }
  const f = save.flags || {};
  if (f.onboardDone && f.tutorialDone) return false;
  return true;
}
function _maybeOnboard(force) {
  if (!force && !onboardIsNewbie()) return false;
  if (onboard) return false;
  if (G.phase !== 'menu') return false;
  onboard = { step: 'tutorial', startedAt: performance.now(), chestSlot: -1, pieceId: null, tutorial: true };
  save.flags = save.flags || {};
  save.flags.onboardStarted = true;
  persist();
  G.onboardStep = 'tutorial';
  ui.hideObSpot();
  startTutorial('onboard');
  return true;
}
function _onboardChestSlot() {
  try {
    const slots = save.chests.slots || [];
    for (let i = 0; i < slots.length; i++) { const c = slots[i]; if (c && c.state !== 'ready' && c.type === 'wood') return i; }
    for (let i = 0; i < slots.length; i++) { const c = slots[i]; if (c && c.state !== 'ready') return i; }
  } catch (e) { /* 무시 */ }
  return -1;
}
/* 3막 보상 파츠 100% 보장(save.onboard.giftPieceId) */
function _onboardPickFreshPiece() {
  const own = ownedPieces();
  let pick = '';
  for (let i = 0; i < ALL_PIECES.length; i++) { const p = ALL_PIECES[i]; if (p.rarity === 'n' && own.indexOf(p.id) < 0) { pick = p.id; break; } }
  if (!pick) for (let i = 0; i < ALL_PIECES.length; i++) { const p = ALL_PIECES[i]; if (own.indexOf(p.id) < 0) { pick = p.id; break; } }
  return pick;
}
function _saveOnboardGift(pid) {
  const pi = pid ? pieceById(pid) : null;
  save.onboard = Object.assign({ giftPieceId: '', giftSkinId: '', at: 0 }, save.onboard || {}, { giftPieceId: pid || '', giftSkinId: pi ? pi.skinId : '', at: Date.now() });
  persist();
  return pid || '';
}
function _ensureOnboardGiftPiece(preferId) {
  /* giftPieceId 가 저장·보유되어 있으면 그대로, 없으면 자동 지급(폴백) — 영구 막힘(soft-lock) 방지 */
  const cand = [preferId, onboard && onboard.pieceId, save.onboard && save.onboard.giftPieceId];
  for (let i = 0; i < cand.length; i++) {
    const id = cand[i];
    if (id && pieceById(id) && pieceOwned(id)) {
      if (!(save.onboard && save.onboard.giftPieceId === id)) _saveOnboardGift(id);
      if (onboard) onboard.pieceId = id;
      return id;
    }
  }
  let pick = _onboardPickFreshPiece();
  if (pick) { try { grantSkinPiece(pick); } catch (e) { /* 무시 */ } }
  if (!pick || !pieceOwned(pick)) {
    const own = ownedPieces();
    pick = own.length ? own[own.length - 1] : '';
  }
  if (pick) { _saveOnboardGift(pick); if (onboard) onboard.pieceId = pick; }
  return pick || '';
}

/* ---- 2막 · 상자 열기 체험: 받은 일반 상자 슬롯만 밝게 스포트라이트 ---- */
function _onboardSpotChest() {
  if (!onboard) return false;
  const slot = onboard.chestSlot;
  if (slot < 0) return false;
  return ui.showObSpot({ target: '#chest-row .chest-slot[data-slot="' + slot + '"]', text: '방금 받은 상자를 눌러 열어 보세요!', kind: 'chest', skip: true, pad: 8 });
}
function onboardAfterTutorial(reward) {
  if (!onboard) return false;
  onboard.step = 'chest'; G.onboardStep = 'chest';
  ui.showTutEnd(false);
  goMenu();
  try { ui.showPane('play'); } catch (e) { /* 무시 */ }
  const slot = _onboardChestSlot();
  onboard.chestSlot = slot;
  if (slot < 0) { finishOnboard(false); return false; }
  /* 로비 상자 줄이 다시 그려진 뒤에 스포트라이트 */
  _onboardSpotChest();
  setTimeout(() => { try { if (onboard && onboard.step === 'chest') _onboardSpotChest(); } catch (e) { /* 무시 */ } }, 260);
  return true;
}
/* 상자 슬롯을 '직접' 탭했을 때만 — 확인 모달 없이 바로 개봉 */
function onboardChestTap(i) {
  if (!onboard || onboard.step !== 'chest') return false;
  const slot = onboard.chestSlot >= 0 ? onboard.chestSlot : _onboardChestSlot();
  if (slot < 0 || (i | 0) !== slot) return false;
  onboardOpenChest();
  return true;
}
function onboardOpenChest() {
  if (!onboard) return { ok: false, reason: 'none' };
  const slot = onboard.chestSlot >= 0 ? onboard.chestSlot : _onboardChestSlot();
  if (slot < 0) { finishOnboard(false); return { ok: false, reason: 'noslot' }; }
  onboard.chestSlot = slot;
  const r = openChestSlot(slot, { instant: true, guaranteePiece: true });
  if (!r.ok) {
    if (r.reason === 'key') toast('🔑 열쇠가 부족해요 — 보유 🔑 ' + keysCount());
    /* 안전망: 상자를 열 수 없어도(열쇠 부족 등) 온보딩이 막히지 않게 파츠 1개를 확정 지급하고 가방 장착 단계로 */
    const fb = _ensureOnboardGiftPiece(null);
    if (fb) { onboard.step = 'bag'; G.onboardStep = 'bag'; ui.bagGiftPiece = fb; _onboardSpotBag(); }
    else finishOnboard(false);
    return r;
  }
  /* 일반 상자에서 신규 파츠 1개 100% 확정 지급: r.skin.pieceId → save.onboard.giftPieceId 저장 */
  let pid = '';
  if (r.skin && r.skin.pieceId) pid = r.skin.pieceId;
  else if (r.piece && r.piece.id) pid = r.piece.id;
  if (!pid || !pieceById(pid) || !pieceOwned(pid)) {
    let fresh = _onboardPickFreshPiece();
    if (fresh) { try { grantSkinPiece(fresh); } catch (e) { /* 무시 */ } pid = fresh; }
  }
  pid = _ensureOnboardGiftPiece(pid);
  onboard.pieceId = pid;
  onboard.step = 'opening'; G.onboardStep = 'opening';
  ui.hideObSpot();
  ui.showChestReward(r);
  ui._pendingViewSkin = null;          /* 온보딩: 3D 뷰어 대신 바로 가방 1탭 장착으로 연결 */
  ui._afterChestReward();
  return r;
}

/* ---- 3막 · 가방 장착 체험: 가방 버튼 → 내 파츠 탭 → 받은 파츠 카드 1탭 장착 ---- */
function _onboardSpotBag() {
  return ui.showObSpot({ target: '#bag-tab', text: '🎒 가방에서 받은 파츠를 장착해 보세요!', kind: 'bag', skip: true, pad: 8 });
}
function _onboardSpotPartsTab() {
  return ui.showObSpot({ target: '.bag-main-tabs .bmt[data-bagmain="parts"]', text: '🧩 내 파츠 탭을 눌러요!', kind: 'parts', skip: true, pad: 5 });
}
function _onboardSpotPieceCard(scroll) {
  if (!onboard) return false;
  const pid = onboard.pieceId || '';
  const sel = pid ? '.bpc-card[data-partsequip="' + pid + '"]' : '.bpc-card';
  const el = document.querySelector(sel) || document.querySelector('.bpc-card');
  if (scroll) {
    const bring = () => { try { const c = document.querySelector(sel) || document.querySelector('.bpc-card'); const p = c ? c.closest('.menu-pane') || c.parentElement : null; if (c && c.scrollIntoView) c.scrollIntoView({ block: 'center' }); if (p && p.scrollTop != null) { const cr = c.getBoundingClientRect(), pr = p.getBoundingClientRect(); if (cr.top < pr.top + 60 || cr.bottom > pr.bottom - 60) p.scrollTop += (cr.top - pr.top) - 130; } } catch (e) { /* 무시 */ } };
    setTimeout(bring, 60); setTimeout(bring, 320);
  }
  return ui.showObSpot({ target: el || sel, text: '👆 받은 파츠를 눌러 바로 장착!', kind: 'card', skip: true, pad: 6 });
}
function onboardAfterChest() {
  if (!onboard || onboard.step !== 'opening') return false;
  onboard.step = 'bag'; G.onboardStep = 'bag';
  const gid = _ensureOnboardGiftPiece(onboard.pieceId || null);
  onboard.pieceId = gid;
  ui.bagGiftPiece = gid;                 /* 3막: 내 파츠 목록 맨 앞 + 시안 글로우 */
  if (!gid || !pieceById(gid)) { finishOnboard(false); return false; }
  _onboardSpotBag();
  return true;
}
/* 하단 🎒 가방 버튼을 직접 탭 → 가방 열고 🧩 내 파츠 탭을 스포트라이트 */
function onboardBagTap() {
  if (!onboard) return false;
  if (onboard.step !== 'bag') return false;
  ui.showPane('bag');
  ui.bagMainTab = 'racket'; ui.bagTab = 'owned'; ui.bagFilter = 'all'; ui.bagSelSkin = '';
  ui.bagPartFilter = 'all';
  ui.renderBag({ resetScroll: true });
  onboard.step = 'bag-parts'; G.onboardStep = 'bag-parts';
  _onboardSpotPartsTab();
  return true;
}
/* 🧩 내 파츠 탭을 직접 탭 → 받은 파츠 카드로 스포트라이트 이동 */
function onboardBagTab(nt) {
  if (!onboard) return false;
  if (onboard.step !== 'bag-parts') return false;
  if (nt !== 'parts') return false;
  onboard.step = 'bag-card'; G.onboardStep = 'bag-card';
  _onboardSpotPieceCard(true);
  return true;
}
/* 받은 파츠 카드 1탭 장착 → 짧은 완료 축하 + 자유 플레이 전환 */
function onPieceEquipped(pieceId, r) {
  if (!onboard) return null;
  if (onboard.step === 'bag-card' || onboard.step === 'bag-parts' || onboard.step === 'bag') {
    onboard.step = 'done'; G.onboardStep = 'done';
    ui.hideObSpot();
    finishOnboard(true);
    return { step: 'done' };
  }
  return null;
}

function finishOnboard(byEquip, reason) {
  if (!onboard) return null;
  const dur = Math.round(performance.now() - onboard.startedAt);
  save.flags = save.flags || {}; save.flags.onboardDone = true;
  try { ui.bagGiftPiece = ''; } catch (e) { /* 무시 */ }
  if (save.onboard) { save.onboard.giftPieceId = ''; save.onboard.giftSkinId = ''; save.onboard.at = 0; }
  persist();
  const info = { done: true, byEquip: !!byEquip, reason: reason || 'done', dur, totalSec: +(dur / 1000).toFixed(1), chestSlot: onboard.chestSlot, pieceId: onboard.pieceId };
  G.onboardInfo = info; G.onboardStep = 'done';
  onboard = null;
  ui.hideObSpot();
  if (ui.menuTab === 'bag') { try { ui.bagSelSkin = ''; ui.renderBag(); } catch (e) { /* 무시 */ } }
  ui.showPane('play');
  if (byEquip) toast('🎉 준비 완료! 이제 D조 매치에 도전해 보세요!');
  else if (reason === 'skip') toast(TUTORIAL_SKIP_TEXT);
  else toast('🎉 첫 튜토리얼 완료! 이제 시험해 보세요!');
  try { sfx.combo(4); } catch (e) { /* 무시 */ }
  return info;
}
/* 우상단 [건너뛰기] — 1막(튜토리얼)이면 finishTutorial('skip'), 2·3막이면 온보딩만 종료 */
function onboardSkip() {
  if (G.tutorial && !G.tutorial.done) return finishTutorial('skip');
  if (!onboard) return { done: false, skipped: false };
  const step = onboard.step;
  const info = finishOnboard(false, 'skip');
  return { done: true, skipped: true, step, info };
}

/* ---------- ⚡ 3~5초 매칭 큐 ---------- */
function goMenu() {
  bindLobbyTap();   // v1.28.80 — 로비 캐릭터 톡! 클릭 바인딩(1회)
  /* v1.29.24 — 🐛 v1.28.87 리팩터에서 clearTimers(); 가 앞 줄 주석 꼬리에 흡수돼 사라졌던 것 복원
   *  (같은 사고: v1.29.01 JUMP_G). 이게 없으면 경기 종료 0.9초 뒤로 예약된 endMatch()·안내·힌트
   *  타이머가 로비로 나온 뒤에 그대로 발동해, 포기하고 나온 판의 결과 화면이 로비 위에 뒤늦게
   *  뜨고 보상이 한 번 더 정산될 수 있습니다. G.endScheduled 도 함께 초기화합니다. */
  clearTimers();
  G.endScheduled = false;
  setTempo(1);
  G.phase = 'menu';
  if (G.victory) { G.victory = null; try { ui.showVictory(null); } catch (e) { /* 무시 */ } }
  /* v1.28.70 — 메뉴로 돌아가면 감정표현 말풍선도 함께 닦음 */
  G.emoteFxSelf = null;
  try { ui.setEmoteBubble('me', '', false); ui.setEmoteBubble('ai', '', false); } catch (e) { /* 무시 */ }
  G.camOrbit = null;
  G.rival = null;
  G.online = null;
  G.fever = 0; G.feverArmed = false; G.techArmed = null; G.techCd = 0; G.comboTier = 0; G.comboBuff = 0;
  G.skill = null; G.shFx = null; G.ironLand = null;
  /* v1.28.19 — 리플레이·전술 배지·공유 카드 정리 */
  if (G.replay && G.replay.playing) { G.replay.playing = null; ui.showReplay(false); }
  G.replayPending = null; G.rallyTrack = null;
  G.speedBadgeUntil = 0; G.tacticClearUntil = 0;
  ui.showTacticHud(false);
  ui.hideSpeedBadge(); ui.hideTacticClear();
  ui.closeShareCard();
  if (G.feeder) { G.feeder = null; G.training = null; }
  G.tutorial = null;
  ui.showTutorialGuide(false);
  ui.showTutEnd(false);
  if (machine) machine.group.visible = false;
  if (opponent && opponent.athlete && opponent.athlete.root) opponent.athlete.root.visible = true;
  ui.showFeederHud(false);
  skillAuraMe.hide(); skillAuraOpp.hide();
  ui.setSkillCast(null);
  ui.setVignette('freeze', 0);
  ui.setFever(0, false, false);
  ui.setCombo(0);
  ui.hideResult();
  G.pause = false;
  /* v1.28.91 — 🔥 로비로 돌아오면 보스 인트로/오라 정리 */
  G.bossIntro = null; G.bossAura = null;
  try { bossAura.visible = false; ui.showBossIntro(null); } catch (e) { /* 무시 */ }
  ui.setOpenSpace(0, false);
  ui.showHud(false);
  ui.showMenu(true);
  ui.showPause(false);
  ui.showSetBreak(false);
  ui.showServe(false);
  shuttleView.hide();
  G.guide.on = false;
  G.incoming = null;
  P.x = 0; P.z = -2.6;
  P.air = false; P.jy = 0; P.jvy = 0; P.land = 0; P.landT = -1; P.landImpact = 0; P.jumpCd = 0; P.slide = null; P.slideCd = 0; P.camCrouch = 0;
  G.hitstop = 0; G.timeScale = 1;
  skid.clear();
  playerBody.root.position.set(P.x, 0, P.z);
  opponent.reset();
  applyRankVisuals();
  ui.refreshMenu();
  ui.setChips();
  _mfr.age = 99;   // v1.28.76 — 로비 레이아웃(머리·하단 패널 높이)이 바뀌면 주인공 프레이밍을 다시 풀이
  /* v1.28.52 — 시작 화면 복귀 즉시 '정면 히어로' 구도를 고정합니다.
   *  (v1.28.52 은 경기 중 카메라·선수 방향이 남은 채 다음 rAF 프레임까지 측면으로 보였습니다) */
  updatePlayerBody(0, 0);
  updateMenuCam(0);
  if (!viewer.open && !window.__SR_BOOT_DEFER_RENDER) renderer.render(scene, camera);
  /* v1.28.52 — 경기 후 시작 화면 복귀: 직전 매치 트로피 변화를 칩·진행 바·+N 플로팅으로 올립니다 */
  if (G.trophyAnim) { try { ui.playTrophyGain(G.trophyAnim); } catch (e) {} G.trophyAnim = null; }
}

function setPause(on) {
  if (G.phase === 'menu' || G.phase === 'over') return;
  if (isOnline()) {
    // 온라인은 잠시 멈출 수 없어요 — 확인 창만 띄우고 경기는 그대로 흐릅니다
    const h2 = document.querySelector('#pause h2');
    const qb = document.getElementById('quit-btn');
    if (h2) h2.textContent = on ? '1:1 대전 중' : '일시정지';
    if (qb) qb.textContent = on ? '기권하고 나가기' : '시합 포기하고 메뉴로';
    G.pause = false;
    ui.showPause(!!on);
    return;
  }
  const h2 = document.querySelector('#pause h2');
  const qb = document.getElementById('quit-btn');
  if (h2) h2.textContent = '일시정지';
  if (qb) qb.textContent = '시합 포기하고 메뉴로';
  G.pause = !!on;
  ui.showPause(G.pause);
  if (G.pause) ui.showServe(false);
  else if (G.phase === 'serve' && G.match.server === 'me') ui.showServe(true);
}

/* ---------------- 뷰 전환 ---------------- */
function applyView() {
  const b = document.getElementById('view-btn');
  if (b) b.textContent = G.view === '3p' ? '3인칭' : '1인칭';
  const is3p = G.view === '3p';
  rig.setVisible(!is3p);
  playerBody.root.visible = is3p;
  // 휴식 연출 — 3인칭은 아바타, 1인칭은 손·물병이 화면에 보이도록 전환
  if (is3p) { if (restView.active) restView.hide(); }
  else if (G.rest) restView.play(G.rest.kind);
  camera.fov = is3p ? 60 : fov1p();
  camera.updateProjectionMatrix();
  // 시점을 바꾸면 그 자리에서 바로 새 구도로 앉힙니다(보간으로 화면이 휙 도는 것 방지)
  if (is3p) {
    camera.position.set(P.x * 0.82 + 0.3, 3.05, P.z - 5.3);
    G.camLook.set(P.x * 0.9 + 0.05, 1.0, P.z + 6.6);
  } else {
    /* v1.28.66 — 1인칭 초기 구도: 피치 고정(-0.15 rad) 과 같은 시선으로 바로 맞춥니다 */
    camera.position.set(P.x, 1.62 + (P.jy || 0) * 0.92, P.z - 0.55);
    G.camLook.set(P.x, 1.62 + Math.sin(-0.15) * 6.0, P.z - 0.55 + Math.cos(-0.15) * 6.0);
  }
  camera.lookAt(G.camLook);
  // v1.15 — 시점 전환 순간에는 스무딩 상태를 비워 새 구도로 즉시 앉힙니다
  G.camPosS = null;
  G.fovS = null;
}
function toggleView() {
  G.view = G.view === '3p' ? '1p' : '3p';
  save.settings.view3p = G.view === '3p';
  persist();
  applyView();
  ui.callout(G.view === '3p' ? '3인칭 시점' : '1인칭 시점', 'good small', 700);
}

/* ---------------- 매 프레임 ---------------- */
const clock = new THREE.Clock();
let acc = 0;
/* v1.15 — 프레임 페이싱 · 적응 해상도
 *  rawDt 를 그대로 쓰면 한 번 튄 프레임(GC·셰이더 컴파일)이 화면 전체를 한 칸 건너뛰게 만듭니다.
 *  ① 33ms 를 넘는 프레임은 잘라 큰 점프를 막고 ② 남은 지터는 지수 스무딩으로 흡수합니다.
 *  ③ 평균 프레임이 21.5ms 를 넘으면 렌더 픽셀 비율을 한 단계씩 낮춰 60fps 를 지킵니다. */
let dtSmooth = 1 / 60;
let frameMs = 16.7;
let qCount = 0, qSlow = 0, qFast = 0, shadowOff = false;
/* v1.28.91 — 자동 적응형 해상도 보호(Adaptive DPR)
 *  · 최근 프레임 평균이 45fps 미만으로 1.2초 이상 지속 → DPR 한 단계 하향 (2.0→1.75→1.5 · 최저 1.5)
 *  · 55fps 이상이 4초 이상 유지 → 설정한 목표 DPR 로 0.25씩 부드럽게 복구
 *  · 버퍼 재생성(setPixelRatio→setSize)은 140ms 디바운스 — 잦은 버퍼 재생성 금지
 *  · 그래도 최저 DPR 에서 느리면 그림자 맵을 잠시 끕니다(복구 시 다시 켜짐) */
const ADAPT = { lowMs: 1200, highMs: 4000, lowFps: 45, highFps: 55, step: 0.25, floor: 1.5, debounceMs: 140 };
let adMs = 16.7, adLow = 0, adHigh = 0, adTimer = 0, adEnabled = true, adChanges = 0, adLastDir = '';
let DPR_BASE = dprCap();
let dprNow = DPR_BASE;
G.dpr = dprNow;
G.dprTarget = DPR_BASE;

function resetAdaptive() { adMs = 16.7; adLow = 0; adHigh = 0; G.dprTarget = DPR_BASE; }
function _adFloor() { return Math.min(DPR_BASE, DPR_LOBBY_ON ? 1.75 : ADAPT.floor); }
function _adApplyNow() {
  if (adTimer) { clearTimeout(adTimer); adTimer = 0; }
  if (Math.abs(renderer.getPixelRatio() - dprNow) > 1e-4) renderer.setPixelRatio(dprNow);
  G.dpr = dprNow; G.dprTarget = DPR_BASE;
}
function _adSchedule() {
  if (adTimer) clearTimeout(adTimer);
  adTimer = setTimeout(() => { adTimer = 0; _adApplyNow(); }, ADAPT.debounceMs);
}
function adaptiveFeed(rawSec) {
  if (!adEnabled) return;
  const ms = Math.min(400, Math.max(2, rawSec * 1000));
  adMs += (ms - adMs) * 0.12;
  const fps = 1000 / adMs;
  const floor = _adFloor();
  if (fps < ADAPT.lowFps) { adLow += ms; adHigh = 0; }
  else if (fps >= ADAPT.highFps) { adHigh += ms; adLow = 0; }
  else { adLow = 0; adHigh = 0; }
  if (adLow >= ADAPT.lowMs) {
    adLow = 0;
    if (dprNow > floor + 0.001) {
      dprNow = Math.max(floor, +(dprNow - ADAPT.step).toFixed(3));
      adChanges++; adLastDir = 'down'; _adSchedule();
    } else if (!shadowOff && renderer.shadowMap.enabled) {
      shadowOff = true; renderer.shadowMap.enabled = false; G.shadowOff = true;
    }
  } else if (adHigh >= ADAPT.highMs) {
    adHigh = 0;
    if (dprNow < DPR_BASE - 0.001) {
      dprNow = Math.min(DPR_BASE, +(dprNow + ADAPT.step).toFixed(3));
      adChanges++; adLastDir = 'up'; _adSchedule();
    } else if (shadowOff) {
      shadowOff = false; renderer.shadowMap.enabled = true; G.shadowOff = false;
    }
  }
}
function adaptQuality(raw) {
  if (TESTMODE || PERF) return;
  const ms = Math.min(0.4, Math.max(0.001, raw)) * 1000;
  frameMs += (ms - frameMs) * 0.06;
  adaptiveFeed(raw);
}
function adaptiveState() {
  return { enabled: adEnabled, dpr: +dprNow.toFixed(3), applied: +renderer.getPixelRatio().toFixed(3), target: +DPR_BASE.toFixed(3),
    gfx: gfxQualityKey(), cap: gfxDprCap(), deviceDpr: +(window.devicePixelRatio || 1).toFixed(2),
    emaMs: +adMs.toFixed(2), fps: +(1000 / adMs).toFixed(1), lowMs: Math.round(adLow), highMs: Math.round(adHigh),
    changes: adChanges, lastDir: adLastDir, floor: +_adFloor().toFixed(2), shadowOff: !!shadowOff, pending: !!adTimer };
}
function adaptiveSim(fps, sec, apply) {
  /* 검증용 시뮬레이션: 실제 적응 로직에 합성 프레임(fps·sec)을 주입합니다. apply===false 면 버퍼 재할당 없이 값만 갱신 */
  adEnabled = true;
  const n = Math.max(1, Math.round(sec * fps));
  for (let i = 0; i < n; i++) adaptiveFeed(1 / fps);
  if (apply === false) { if (adTimer) { clearTimeout(adTimer); adTimer = 0; } G.dprTarget = DPR_BASE; }
  else _adApplyNow();
  return adaptiveState();
}
/* v1.28.91 — 그래픽 화질 설정 적용(보통 1.75 / 선명 2.0 / 최고 2.25) */
function gfxState() {
  return { quality: gfxQualityKey(), cap: gfxDprCap(), options: Object.assign({}, GFX_DPR), deviceDpr: +(window.devicePixelRatio || 1).toFixed(2),
    dpr: +renderer.getPixelRatio().toFixed(3), buffer: [canvas.width, canvas.height], css: [canvas.clientWidth, canvas.clientHeight], adaptive: adaptiveState() };
}
function applyGfxQuality(key) {
  const k = GFX_DPR[key] ? key : 'normal';
  save.settings.gfxQuality = k;
  persist();
  DPR_BASE = dprCap();
  dprNow = DPR_BASE;
  if (shadowOff) { shadowOff = false; if (!PERF) { renderer.shadowMap.enabled = true; G.shadowOff = false; } }
  resetAdaptive();
  if (adTimer) { clearTimeout(adTimer); adTimer = 0; }
  renderer.setPixelRatio(dprNow);
  G.dpr = dprNow; G.dprTarget = DPR_BASE;
  return gfxState();
}

function stepGame(rawDt) {
  G.frames = (G.frames || 0) + 1;
  G.now += rawDt;
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 축하 토스트(상자·상점·진화 등 어느 경로로 완성했든 1회) */
  {
    const _ct = takeCollectionToast();
    if (_ct) { try { toast('🏆 ' + _ct.name + ' 4/4 완성! 보유효과 활성화!'); } catch (e) { /* 무시 */ } }
  }
  // v1.7 — 히트스탑·슬로모(timeScale) 제거: 게임 시간은 항상 정속으로 흐릅니다
  const dt = rawDt;
  G.hitstop = 0;
  G.timeScale = 1;
  G.menuT += rawDt;
  /* v1.29.28 — 🔥 BOSS VS 대기 오버레이: 뒤에서 ① 보스 VRM 로드 → ② 텍스처 분산 업로드 → ③ FX·씬 사전 컴파일 →
   *  ④ 최소 2프레임 안정화 렌더 가 모두 끝나고 + 최소 연출(BOSS_VS_MIN_MS 1.2초) 경과해야 페이드아웃 → 서브 시작.
   *  (승우 님: "보스 시작전 대기시간 만들어서 초반렉 최소화") */
  if (G.bossIntro) {
    const nowP = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    const w = bossVsWarmStep(G.bossIntro, nowP);
    try { ui.setBossVsProgress(w); } catch (e) { /* 무시 */ }
    const el = nowP - G.bossIntro.t0;
    if ((el >= BOSS_VS_MIN_MS && w.ready) || el >= BOSS_VS_MAX_MS) {
      G.bossIntro = null;
      try { ui.hideBossVs(); } catch (e) { /* 무시 */ }
      if (G.pause && G.phase !== 'menu' && G.phase !== 'over') {
        G.pause = false;
        if (G.phase === 'serve' && G.match && G.match.server === 'me') ui.showServe(true);
      }
    }
  }
  /* v1.29.28 — 첫 랠리 전 전투 FX 사전 컴파일: 서브 대기 첫 몇 프레임에 1회(화면 변화 0 — compile 만 하고 되돌림) */
  if (G.phase === 'serve' && !G.pause && !G.bossIntro && !_combatFxWarmed) {
    G.serveWarmN = (G.serveWarmN || 0) + 1;
    if (G.serveWarmN >= 3) { G.serveWarmN = 0; try { prewarmCombatFx(); } catch (e) { /* 무시 */ } }
  } else if (G.phase !== 'serve') G.serveWarmN = 0;
  if (ui._mm && ui._mm.active) ui.updateMatchQueue();   /* v1.28.91 — 매칭 큐 레이더 진행 */
  /* v1.28.52 — 주스감: 스매시·킬 임팩트 직후 짧은 히트스톱(25~40ms). 게임 시간만 잠깐 멈춥니다. */
  if (G.hitstopT > 0) {
    G.hitstopT = Math.max(0, G.hitstopT - rawDt);
    if (G.shake > 0) G.shake *= Math.pow(0.01, rawDt);
    updateCamera(rawDt);
    return;
  }

  if (G.phase !== 'menu') { setLobbyDpr(false); setLobbyRim(false); }
  if (G.phase === 'menu') {
    /* v1.28.69 — 로비 라이브 3D 배경: 선수·상대 아바타는 숨기고 실제 3D 코트 + 관중석 + 채광창/하늘을
     *  천천히 원형(오빗) 패닝. 탭이 숨겨지면 패닝·UI 틱을 멈춰 배터리/발열을 보호합니다. */
    G.lobbyFrames = (G.lobbyFrames || 0) + 1;
    if (!document.hidden && !viewer.open) {
      if (isLobby2D()) {
        /* v1.28.91 — 2D 키아트 로비: 3D 선수·카메라 갱신과 렌더를 쉬어 A25 발열·렉을 줄입니다 */
        G.lobbyT = (G.lobbyT || 0) + rawDt;
        G.lobbyPaused = false;
      } else {
        updateMenuCam(rawDt);
      }
      ui.tickMenu(rawDt);            // v1.28.19 — 상자 잠금 해제 타이머 갱신
    } else {
      G.lobbyPaused = true;
    }
    opponent.update(rawDt * 0.6, { diff: 'mid', shuttle: null, playerX: 0, phase: 'menu' });
    /* v1.28.76 — 로비에서는 상대가 숨겨지므로 상대 접지 그림자도 꺼 둡니다(내 주인공 그림자는 updateMenuCam 이 갱신) */
    if (gym && gym.contact) gym.contact(1, 0, 8, 0);
    shuttleView.hide();
  } else if (G.replay && G.replay.playing) {
    /* v1.28.19 — 인생 스매시 슬로모션 3D 리플레이 (기록된 스냅샷만 재생) */
    updateReplay(rawDt);
    rig.update(rawDt);
    fx.update(rawDt);
    if (gym && gym.updateStage) gym.updateStage(rawDt);
    skid.update(rawDt);
    speedTrail.update(rawDt);
    if (G.replay && G.replay.playing) {
      updateTrail(rawDt);
      if (G.shake > 0) G.shake *= Math.pow(0.01, rawDt);
    }
    return;
  } else if (!G.pause) {
    updateGame(dt);
  } else {
    updatePlayerBody(0, 0);
  }

  if (G.phase === 'menu') shuttleView.hide();
  else if (G.phase === 'rally' || G.sh.serveHold) { holdShuttleInHand(); shuttleView.update(rawDt, G.sh); }
  /* v1.28.80 — 로비 전용 '찰싹' 접지 그림자는 로비 밖에서는 끕니다 */
  if (G.phase !== 'menu' && G._lobbyContactOn) { G._lobbyContactOn = 0; if (gym && gym.lobbyContact) gym.lobbyContact(false); }
  else shuttleView.update(rawDt, G.sh.landed ? G.sh : null);
  if (online.state !== 'idle') online.tick(rawDt, onlineSnap());
  rig.update(rawDt);
  fx.update(rawDt);
  if (gym && gym.updateStage) gym.updateStage(rawDt);
  skid.update(rawDt);
  speedTrail.update(rawDt);
  ui.setJump(P.air, P.jumpCd, G.phase === 'rally' && !G.pause);
  updateTrail(rawDt);
  updateRest(rawDt);
  updateCamera(rawDt);
  updateEmoteBubbles();
  /* v1.28.19 — 경기 중 스냅샷 링버퍼 기록 (리플레이용 · 새 객체 할당 없음) */
  if (G.match && !G.training && G.phase !== 'menu' && G.phase !== 'over') recordReplayFrame();
}

let _frameNo = 0;
function frame() {
  /* v1.28.69 — 배터리/발열 보호: 탭이 숨겨진 동안 프레임 완전 정지 */
  if (typeof document !== 'undefined' && document.hidden) { clock.getDelta(); return; }
  if (window.__SR_PERF && !window.__SR_PERF.firstFrameAt) window.__SR_PERF.firstFrameAt = Math.round(performance.now());
  const raw = clock.getDelta();
  // v1.15 — 프레임 페이싱 (스파이크 억제 + 지터 스무딩)
  let dt = raw;
  if (!isFinite(dt) || dt <= 0) dt = 1 / 60;
  if (dt > 1 / 30) dt = 1 / 30;
  dtSmooth += (dt - dtSmooth) * (dt > 0.03 ? 0.55 : 0.16);
  dtSmooth = clamp(dtSmooth, 1 / 240, 1 / 30);
  stepGame(dtSmooth);
  /* v1.26.1 — 모바일 렉 완화: 그림자 맵을 매 프레임 다시 그리지 않고 격프레임으로.
   *  (움직이는 것은 선수·셔틀뿐이라 2프레임 지연은 눈에 띄지 않는다. 그림자 패스 비용이 절반) */
  if (!PERF && renderer.shadowMap.enabled !== false) {
    _frameNo += 1;
    renderer.shadowMap.autoUpdate = (_frameNo % 2) === 0;
  }
  if (!viewer.open) {
    /* v1.28.80 — 로비 30fps 강제 캡 해제 → 인게임과 같은 60fps (사용자: "가운데 캐릭이 툭툭 끊겨")
     *  · 예전: performance.now() 경과 >= 33ms 일 때만 renderer.render → 로비 캐릭터가 30fps 로 툭툭 끊김
     *  · 탭 숨김(frame 첫 줄 document.hidden early-return)·3D 뷰어 열림(viewer.open) 시 일시정지는 그대로 유지
     *  v1.28.91 — 2D 키아트 로비(기본)에서는 3D 렌더를 생략 → 배터리·렉 절약(설정에서 3D 캐릭터 로비 선택 가능) */
    if (G.phase === 'menu' && isLobby2D()) {
      G.lobbyRendersPaused = (G.lobbyRendersPaused || 0) + 1;
    } else {
      if (G.phase === 'menu') { G.lobbyRenders = (G.lobbyRenders || 0) + 1; G._lastLobbyRender = performance.now(); }
      renderer.render(scene, camera);
    }
  }
  adaptQuality(raw);
}
/* v1.28.69 — 탭 가시성: 숨김 동안 패닝·렌더 정지, 복귀 즉시 재개 */
document.addEventListener('visibilitychange', () => {
  G.lobbyPaused = document.hidden;
  if (!document.hidden) { G._lastLobbyRender = 0; try { clock.getDelta(); } catch (e) { /* 무시 */ } }
});
/* v1.29.24 — 탭 복귀·포커스·오프라인→온라인 복귀: 상자 대기 타이머·상점 카운트다운을 즉시 정확한 남은 시간으로 재동기화 + 온라인 복귀 안내 */
(function initTimerResync() {
  const sync = (why) => { try { if (ui && ui.resyncTimers) ui.resyncTimers(why); } catch (e) { /* 무시 */ } };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) sync('visibility'); });
  window.addEventListener('focus', () => sync('focus'));
  window.addEventListener('pageshow', () => sync('pageshow'));
  window.addEventListener('online', () => {
    sync('online');
    try { toast('🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요'); } catch (e) { /* 무시 */ }
  });
  window.addEventListener('offline', () => sync('offline'));
})();

/* ============================================================
 * v1.28.50 — 메인 메뉴 로비 카메라: '보이는 띠'에 맞춘 자동 프레이밍
 *  상단(단계 진행 + 오늘의 전술 도전 카드)과 하단 시트(.m-body) 사이의 빈 띠에
 *  내 선수의 얼굴·상체·라켓이 정면으로 꽉 차게 들어오도록, 화면 높이에 맞춰
 *  카메라 거리(d)·높이(cy)·시선높이(ly)를 계산합니다(원근 투영 식을 그대로 품).
 *  · 390×844: 띠가 넉넉해 전신(머리~신발)이 340px 안팎으로 서고
 *  · 320×568처럼 짧은 화면: 띠 높이에 따라 상반신(머리~가슴)까지 당겨 얼굴이 또렷합니다.
 *  (v1.27~49 은 선수를 (-1.5,0,-6)에 세우려 했지만 바로 뒤 updatePlayerBody 가 P(0,-2.6)으로
 *   덮어써, 실제 화면은 9m 밖 작은 뒷모습 + 320 에서는 하단 패널에 얼굴만 겨우 보였습니다.)
 * ============================================================ */
const MENU_FACE_YAW = Math.PI;   /* v1.28.91 — 로비 기본 자세: 카메라 정면 0°(양 어깨·양 눈 좌우 대칭) */
const MENU_SPANS = [
  /* part: 화면 아래 끝에 두는 신체 부위 / cy: 카메라 높이(m) / minPx: 이 배율(px per m) 이상이면 채택 */
  { id: 'full',  part: 'foot',  cy: 1.02, minPx: 115 },   // 머리~신발 전신
  { id: 'hip',   part: 'hip',   cy: 1.30, minPx: 120 },   // 머리~골반
  { id: 'chest', part: 'chest', cy: 1.40, minPx: 120 },   // 머리~가슴(얼굴·라켓이 주인공)
];
let _mfr = { key: '', age: 99, top: 0, bottom: 0, d: 4.2, cy: 1.1, ly: 1.0, span: 'full', pxPerM: 180 };
const _mfProj = new THREE.Vector3();

function menuBandPx() {
  /* v1.28.76 — 로비 3단 구조: 머리(.lobby-head — 엠블렘·트로피 스트립) 아래 ~ 하단 패널(.m-body) 위 사이의 '보이는 띠'.
   *  좌/우 컴팩트 칩은 가장자리(폭 56px)만 쓰므로 가운데 주인공 띠 계산에는 들어가지 않습니다. */
  const menu = document.getElementById('menu');
  if (!menu) return { top: 90, bottom: Math.round(innerHeight * 0.55) };
  const H = innerHeight;
  const rect = (sel) => {
    const e = menu.querySelector(sel); if (!e) return null;
    const cs = getComputedStyle(e); if (cs.display === 'none') return null;
    const r = e.getBoundingClientRect(); return (r && r.height > 0) ? r : null;
  };
  const tops = [rect('.sb-top'), rect('#lobby-xp'), rect('.lobby-head')].filter(Boolean);
  const body = rect('.m-body');
  /* v1.28.76 — 머리 위 여유 10px(기존 6px): 시우·하린 호흡(±3~5px) 중에도 머리카락이 상단 패널에 닿지 않게 */
  const top = (tops.length ? Math.max.apply(null, tops.map((r) => r.bottom)) : 44) + 10;
  const bottom = body ? body.top : H;
  return { top: Math.round(top), bottom: Math.round(bottom - 10) };
}

/* 지금 자세 그대로의 머리끝·라켓끝·발·골반·가슴 월드 좌표 (드물게만 계산) */
function menuAnchors() {
  playerBody.root.updateMatrixWorld(true);
  /* v1.28.76 — 로비 주인공이 시우·하린 VRM 이면 실제 VRM 본에서 앵커를 꺼냅니다.
   *  절차형 Athlete 앵커(같은 키 가정)로 프레이밍하면 하린이 12% 작고 위로 떠 보였습니다. */
  if (vrmCtl && vrmCtl.attached && vrmStatus === 'ready' && vrmCtl.menuAnchors) {
    try { return vrmCtl.menuAnchors(); } catch (e) { /* 무시 — 절차형 앵커로 폴백 */ }
  }
  const w = (obj, x, y, z) => { const v = new THREE.Vector3(x, y, z); obj.localToWorld(v); return v; };
  const topOf = (obj) => {
    const b = new THREE.Box3().setFromObject(obj);
    const c = b.getCenter(new THREE.Vector3());
    return new THREE.Vector3(c.x, b.max.y, c.z);       // 화면에서 가장 높은 점
  };
  const headTop = topOf(playerBody.head);
  const rackTop = topOf(playerBody.racketHead.parent);
  const top = headTop.y >= rackTop.y ? headTop : rackTop;
  return {
    top, headTop, rackTop,
    foot: new THREE.Vector3(playerBody.root.position.x, 0.0, playerBody.root.position.z),
    hip: playerBody.hips.getWorldPosition(new THREE.Vector3()),
    chest: w(playerBody.torso, 0, 0.30, 0),
  };
}

/* 실제 카메라 투영으로 풉니다: 머리(또는 라켓) 끝을 띠 위 끝에, 고른 부위를 띠 아래 끝에 맞추는
 * (d 거리, ly 시선높이)를 이분 탐색으로 구합니다. 머리가 카메라 쪽으로 기운 만큼의 원근 오차까지 반영됩니다. */
function solveMenuFrame(band, A, px, pz) {
  const H = innerHeight;
  const yAt = (pt, d, ly, cy) => {
    camera.position.set(px, cy, pz - d);
    camera.lookAt(px, ly, pz);
    camera.updateMatrixWorld(true);
    _mfProj.copy(pt).project(camera);
    return (-_mfProj.y * 0.5 + 0.5) * H;
  };
  const fit = (part, cy) => {
    const lyFor = (d) => {          // ly 를 올리면 화면이 위로(물체는 아래로) → y 증가
      let a = cy - 1.8, b = cy + 3.2;
      for (let i = 0; i < 30; i++) {
        const m = (a + b) / 2;
        if (yAt(A.top, d, m, cy) < topLim) a = m; else b = m;
      }
      return (a + b) / 2;
    };
    let lo = 1.2, hi = 16;
    for (let i = 0; i < 26; i++) {
      const d = (lo + hi) / 2; const ly = lyFor(d);
      if (yAt(A[part], d, ly, cy) > band.bottom) lo = d; else hi = d;   // 아래 끝이 넘치면 더 멀리
    }
    const d = (lo + hi) / 2; const ly = lyFor(d);
    return { d, cy, ly };
  };
  const bandH = Math.max(60, band.bottom - band.top);
  /* v1.28.91 — 머리 위 여유(헤드룸): 정수리 위 오버헤드 하트·말풍선이 상단 HUD에 가리지 않고 얼굴이 화면 중앙~상단에 시원하게 보이도록 */
  const headroom = Math.round(Math.min(142, Math.max(76, bandH * 0.26)));
  const topLim = band.top + headroom;
  let pick = MENU_SPANS[MENU_SPANS.length - 1];
  let pxPerM = 0;
  for (let i = 0; i < MENU_SPANS.length; i++) {
    const s = MENU_SPANS[i];
    const span = Math.max(0.2, A.top.y - A[s.part].y);
    const k = bandH / span;
    if (k >= s.minPx) { pick = s; pxPerM = k; break; }
    if (i === MENU_SPANS.length - 1) pxPerM = k;
  }
  const f = fit(pick.part, pick.cy);
  return { d: +f.d.toFixed(3), cy: +f.cy.toFixed(3), ly: +f.ly.toFixed(3), span: pick.id, pxPerM: +pxPerM.toFixed(1), headroom };
}

function menuFrame(px, pz) {
  /* v1.28.76 — 캐릭터가 바뀌면(시우↔하린↔절차형) 즉시 다시 프레이밍: 키에 주인공을 포함 */
  const who = (vrmCtl && vrmCtl.attached) ? ('vrm:' + vrmCtl.def.id) : ('av:' + avatarId());
  const key = innerWidth + 'x' + innerHeight + ':' + camera.fov + ':' + who;
  if (_mfr.key !== key || _mfr.age > 10) {
    const band = menuBandPx();
    const f = solveMenuFrame(band, menuAnchors(), px, pz);
    _mfr = { key, age: 0, top: band.top, bottom: band.bottom, d: f.d, cy: f.cy, ly: f.ly, span: f.span, pxPerM: f.pxPerM };
  } else _mfr.age++;
  return _mfr;
}

/* v1.28.80 — 로비 캐릭터 톡! (시우/하린 남·여 분리 · 무료 기본 인사/포즈만, 인게임 전용 도발·세리머니는 로비에 없음) */
const _lobbyS = { speed: 0, faceYaw: 0, ready: 0.30, lobby: true, gaze: null };
const _lbV = new THREE.Vector3();
function lobbyHeadScreen() {
  if (!playerBody || !playerBody.head) return { x: (window.innerWidth || 390) / 2, y: 250 };
  try {
    playerBody.root.updateMatrixWorld(true);
    _lbV.set(0, 0.34, 0);
    playerBody.head.localToWorld(_lbV);
    _lbV.project(camera);
    return { x: (_lbV.x * 0.5 + 0.5) * window.innerWidth, y: (-_lbV.y * 0.5 + 0.5) * window.innerHeight };
  } catch (e) { return { x: (window.innerWidth || 390) / 2, y: 250 }; }
}
function spawnLobbyHearts(x, y) {
  /* v1.28.91 — 하린 핑크 하트 💕 팝업: 벽시계 대신 '게임 시간(G.lobbyT)'으로 진행해 느린 기기·캡처에서도
   *  반응(포즈)과 같은 리듬으로 보입니다. 정수리 양옆·위(0.34m 위 앵커 hs.y 기준)에서 피어올라 머리 주변에 머묾 */
  const box = document.getElementById('lobby-hearts');
  if (!box) return 0;
  try { box.innerHTML = ''; } catch (e) { /* 무시 */ }
  const glyphs = ['💕', '💗', '💖', '💓', '💞', '💕'];
  const items = [];
  const W = window.innerWidth || 390;
  const baseY = Math.max(116, y - 24);
  for (let i = 0; i < 6; i++) {
    const sp = document.createElement('span');
    sp.className = 'lh';
    sp.textContent = glyphs[i % glyphs.length];
    const ox = (i - 2.5) * 30 + (((i * 37) % 17) - 8);
    sp.style.left = Math.round(Math.max(22, Math.min(W - 22, x + ox))) + 'px';
    sp.style.top = Math.round(baseY + ((i % 3) - 1) * 9) + 'px';
    sp.style.fontSize = (20 + (i % 3) * 6) + 'px';
    sp.style.opacity = '0';
    sp.style.transform = 'translate(-50%, -50%) scale(.6)';
    box.appendChild(sp);
    items.push({ el: sp, delay: i * 0.05, dur: 1.32, rise: 44 + (i % 3) * 15, rot: (i % 2 ? 1 : -1) * (8 + i * 2), sway: ((i % 2) ? 1 : -1) * (10 + (i % 3) * 6) });
  }
  box._items = items; box._t0 = G.lobbyT || 0;
  return items.length;
}
function updateLobbyHearts() {
  const box = document.getElementById('lobby-hearts');
  if (!box || !box._items) return;
  const t = (G.lobbyT || 0) - box._t0;
  let alive = 0;
  for (const it of box._items) {
    const k = (t - it.delay) / it.dur;
    if (k >= 1) { it.el.style.opacity = '0'; continue; }
    alive++;
    const u = Math.max(0, k);
    const op = u < 0.14 ? u / 0.14 : (u < 0.62 ? 1 : Math.max(0, 1 - (u - 0.62) / 0.38));
    const ease = 1 - (1 - u) * (1 - u);
    const sc = u < 0.14 ? 0.45 + (u / 0.14) * 0.75 : 1.2 - (u - 0.14) * 0.24;
    const dx = it.sway * Math.sin(u * Math.PI);
    it.el.style.opacity = op.toFixed(2);
    it.el.style.transform = 'translate(calc(-50% + ' + dx.toFixed(1) + 'px), calc(-50% - ' + (it.rise * ease).toFixed(1) + 'px)) scale(' + sc.toFixed(2) + ') rotate(' + (it.rot * u).toFixed(1) + 'deg)';
  }
  if (!alive && t > 1.5) { try { box.innerHTML = ''; } catch (e) { /* 무시 */ } box._items = null; }
}
function lobbyBubbleTopY() {
  /* v1.28.91 — 말풍선을 정수리 위로: 실제 정수리 픽셀 y 기준 + 오버헤드 하트 손끝 위로 올려 얼굴·손을 가리지 않음 */
  let yTop = null;
  try {
    const v = new THREE.Vector3();
    if (vrmCtl && vrmCtl.attached && vrmCtl.menuAnchors) {
      v.copy(vrmCtl.menuAnchors().headTop);
    } else {
      playerBody.root.updateMatrixWorld(true);
      v.set(0, 0.30, 0); playerBody.head.localToWorld(v);
    }
    v.project(camera);
    yTop = (-v.y * 0.5 + 0.5) * window.innerHeight;
  } catch (e) { yTop = null; }
  const bub = document.getElementById('lobby-bubble');
  const bh = (bub && bub.offsetHeight) || 58;
  if (yTop == null) return Math.max(104, lobbyHeadScreen().y - 86);
  return Math.round(Math.max(102 + bh, yTop - 34));
}
function lobbyTap(id) {
  if (G.phase !== 'menu' || !playerBody) return { ok: false, reason: 'phase' };
  if (isLobby2D()) return { ok: false, reason: 'lobby2d' };   /* v1.28.91 — 2D 키아트 로비에서는 3D 톡! 반응은 가방 3D 캐릭터 히어로/시합 세리머니에서 */
  const female = playerBody._isFemale === true;
  const list = lobbyTapList(female);
  const seq = G.lobbyTapSeq || 0;
  const def = id ? list.find((x) => x.id === id) : list[seq % list.length];
  if (!def) return { ok: false, reason: 'id' };
  const ok = playerBody.lobbyTap(def.id);
  if (!ok) return { ok: false, reason: 'busy' };
  if (!id) G.lobbyTapSeq = seq + 1;
  const hs = lobbyHeadScreen();
  G.lobbyTap = { at: performance.now(), id: def.id, name: def.name, icon: def.icon, line: def.line, hearts: !!def.hearts, female, n: (G.lobbyTapSeq || 1) };
  /* v1.28.91 — 말풍선도 포즈 지속 시간(def.dur)에 맞춰 함께 유지 */
  G.lobbyTapUntil = G.lobbyTap.at + Math.round(def.dur * 1000) + 100;
  const bub = document.getElementById('lobby-bubble');
  if (bub) {
    bub.innerHTML = '<span class="lb-emo">' + def.icon + '</span><span class="lb-txt">' + def.line + '</span>';
    bub.classList.toggle('heart', !!def.hearts);
    bub.classList.add('show');
    bub.style.left = Math.round(Math.max(84, Math.min((window.innerWidth || 390) - 84, hs.x))) + 'px';
    bub.style.top = lobbyBubbleTopY() + 'px';
  }
  if (def.hearts) G.lobbyHearts = spawnLobbyHearts(hs.x, hs.y);
  try { sfx.ui(); } catch (e) { /* 무시 */ }
  return { ok: true, id: def.id, name: def.name, icon: def.icon, line: def.line, hearts: !!def.hearts, female, n: G.lobbyTap.n };
}
function updateLobbyBubble() {
  const bub = document.getElementById('lobby-bubble');
  updateLobbyHearts();
  /* v1.28.91 — 말풍선 표시 시간을 벽시계 대신 게임 시간 반응(lobbyA)에 동기 → 느린 기기에서도 포즈와 함께 유지 */
  const bodyAct = !!(playerBody && playerBody.lobbyA);
  const until = G.lobbyTapUntil || 0;
  const now = performance.now();
  if ((!bodyAct && now > until) || !bodyAct) {
    if (bub && bub.classList.contains('show')) bub.classList.remove('show');
    return;
  }
  if (!bub) return;
  const hs = lobbyHeadScreen();
  bub.style.left = Math.round(Math.max(84, Math.min((window.innerWidth || 390) - 84, hs.x))) + 'px';
  bub.style.top = lobbyBubbleTopY() + 'px';
}
function bindLobbyTap() {
  const mc = document.querySelector('#menu .menu-center');
  if (!mc || mc.__srTap) return;
  mc.__srTap = true;
  mc.addEventListener('click', (ev) => {
    if (ev.target && ev.target.closest && ev.target.closest('button, a, .lc-chip, input, select')) return;
    if (G.phase !== 'menu') return;
    if (window.__SR_INPUT_GUARD_UNTIL && performance.now() < window.__SR_INPUT_GUARD_UNTIL) return;
    lobbyTap();
  });
  mc.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); if (G.phase === 'menu') lobbyTap(); }
  });
}

function updateMenuCam(dt) {
  /* v1.28.76 — 로비 = 라이브 3D 코트 + 주인공(시우·하린 VRM 또는 남·여 선수) 쇼케이스:
   *   · 상단 머리(재화·XP·엠블렘·트로피)와 하단 패널 사이의 '넓게 빈 띠'에 주인공이 크게 들어오도록 자동 프레이밍(menuFrame)
   *   · 카메라가 좌우로 아주 천천히 흔들려(±0.52m) 코트·관중석이 살아 있게 보입니다(라이브 3D) · 탭 숨김·뷰어 열림 → 정지
   *   · 착용 코트 스킨(체육관/해변/네온/선셋/블로섬) 그대로 · __MC/__MP 검증용 고정 카메라 오버라이드 유지 */
  const mc = window.__MC;
  const mp = window.__MP;
  G.lobbyPaused = document.hidden || !!viewer.open;
  if (dt > 0 && !G.lobbyPaused) G.lobbyT = (G.lobbyT || 0) + dt;
  const t = G.lobbyT || 0;
  const skin = (gym && gym.skin ? gym.skin() : (save.settings && save.settings.court) || 'gym');
  G.lobbySkin = skin;
  const px = mp ? mp[0] : 0, pz = mp ? mp[1] : P.z;
  const yaw = mp ? mp[2] : MENU_FACE_YAW;
  /* ① 주인공 표시 + 히어로 자세(절차형·VRM 둘 다 playerBody.update 경로로 동기화) */
  rig.setVisible(false);
  playerBody.root.visible = true;
  if (opponent && opponent.athlete && opponent.athlete.root) opponent.athlete.root.visible = false;
  playerBody.root.position.set(px, 0, pz);
  playerBody.root.rotation.y = yaw;
  /* v1.28.80 — 로비 전용 귀여운 대기 포즈(발 바닥 고정 · 붕붕 뜨는 바운스 0 · 시우/하린 남·여 포즈) */
  _lobbyS.faceYaw = yaw;
  playerBody.update(dt, _lobbyS);
  if (gym && gym.contact) { gym.contact(0, px, pz, 0.98); gym.contact(1, 0, 8, 0); }
  /* v1.28.80 — 발밑 '찰싹' 전용 접지 그림자(더 진하고 촘촘 · 로비에서만) */
  if (gym && gym.lobbyContact) {
    const femL = playerBody._isFemale === true;
    gym.lobbyContact(true, px, pz + 0.02, femL ? 0.80 : 0.92, femL ? 0.50 : 0.60);
    G._lobbyContactOn = 1;
  }
  updateLobbyBubble();
  if (camera.fov !== 56) { camera.fov = 56; camera.updateProjectionMatrix(); }
  let fr = _mfr;
  if (mc) {
    camera.position.set(mc[0], mc[1], mc[2]);
    camera.lookAt(mc[3], mc[4], mc[5]);
  } else {
    fr = menuFrame(px, pz);
    /* v1.28.91 — 로비 정면 0° 고정: 카메라를 주인공 바로 앞(px)에 두어 양 어깨·양 눈이 좌우 대칭으로 보이게(좌우 흔들림 제거) */
    const lift = Math.sin(t * 0.33 + 0.7) * 0.028;
    camera.position.set(px, fr.cy + lift, pz - fr.d);
    camera.lookAt(px, fr.ly, pz);
  }
  setLobbyDpr(true);
  setLobbyRim(true);
  G.lobbyCam = {
    x: +camera.position.x.toFixed(2), y: +camera.position.y.toFixed(2), z: +camera.position.z.toFixed(2),
    lx: +px, ly: +(fr ? fr.ly : 1.35).toFixed(2), lz: +pz,
    yaw: +(Math.asin(Math.max(-1, Math.min(1, (camera.position.x - px) / Math.max(0.5, pz - camera.position.z))))).toFixed(3),
    dist: +(fr ? fr.d : 4).toFixed(2), skin, t: +t.toFixed(2), paused: !!G.lobbyPaused,
    hero: true, heroVisible: playerBody.root.visible, oppVisible: !!(opponent && opponent.athlete && opponent.athlete.root.visible),
    span: fr ? fr.span : 'full', pxPerM: fr ? fr.pxPerM : 0, band: fr ? { top: fr.top, bottom: fr.bottom } : null,
  };
}

/* v1.28.14 — 가위차기(지상 스매시) 몸 홉 궤적.
 *  기존 지수 감쇠(0.02^dt)는 0.22m 홉이 0.04m 아래로 내려가도 0.4초 넘게 꼬리를 끌어,
 *  임팩트 45~50f 뒤에도 양발이 13~14cm 떠 있었습니다. 이제 임팩트 직후 정점(0.22m)에서
 *  0.42초 포물선(일정 중력)으로 묵직하게 내려와 제때 착지합니다. 최대 높이에 비례해
 *  체공 시간이 조금 늘어납니다(0.32m 피버 홉 ≈ 0.51초). */
const BODY_HOP_T = 0.42;              // 0.22m 홉의 지면 도달 시간(s)
function startBodyHop(h) {
  P.bodyJump = h;
  P.bjH = h;
  P.bjT = 0;
}
function updateBodyHop(dt) {
  const bj = P.bodyJump || 0;
  if (!(bj > 0)) { P.bodyJump = 0; P.bjT = 0; P.bjH = 0; return; }
  /* 테스트·외부에서 P.bodyJump 를 직접 넣은 경우에도 같은 포물선을 씁니다. */
  if (!(P.bjH > 0)) { P.bjH = bj; P.bjT = 0; }
  P.bjT = (P.bjT || 0) + dt;
  const T = BODY_HOP_T * Math.sqrt(P.bjH / 0.22);
  const u = Math.min(1, P.bjT / T);
  P.bodyJump = u >= 1 ? 0 : P.bjH * (1 - u * u);
  if (u >= 1) { P.bjT = 0; P.bjH = 0; }
}

/* v1.28.23 — athlete.update 로 넘기는 상태 버퍼(매 프레임 재사용) */
const _bodyGaze = { yaw: 0, pitch: 0 };
/* v1.28.30 — 수비 자세 가중치 표(매 프레임 객체 리터럴 생성 제거) */
const _DEFEND_W = {
  smash: 1, jumpSmash: 1, kill: 1, jumpCut: 1, drive: 0.9,
  drop: 0.75, crossDrop: 0.75, jumpDrop: 0.75, clear: 0.45,
};
const _bodyS = { foot: { kind: 'idle', phase: 1, dx: 0, dz: 0, alt: 0, mag: 0, plant: 0, back: 0 }, gaze: null, overhead: 0, cornerFront: 0, jumpTwoFoot: 0 };
function updatePlayerBody(dt, speed) {
  playerBody.root.position.set(P.x, 0, P.z);
  const live = G.phase === 'rally' || G.phase === 'serve' || G.phase === 'point';
  const vx = live ? (P.footVx || 0) : 0;
  const vz = live ? (P.footVz || 0) : 0;
  const spd = live ? Math.max(speed || 0, Math.hypot(vx, vz)) : 0;
  const moving = Math.hypot(vx, vz);
  // v1.8.1 — 뒤로 물러설 때는 몸을 돌리지 않고 코트를 본 채로 사이드/백 스텝
  const yawT = Math.atan2(vx, Math.abs(vz) * 0.9 + 0.85) * 0.72;
  const wantYaw = moving > 0.30 ? clamp(yawT, -0.62, 0.62) : 0;
  G.bodyYaw = lerpAngle(G.bodyYaw || 0, wantYaw, 1 - Math.exp(-6 * dt));
  updateBodyHop(dt);
  // 발이 땅에 닿는 순간의 충격 — 한 걸음마다 몸이 살짝 가라앉았다 올라옵니다
  const footPhase = P.stepT > 0 ? P.footPhase : 1;
  const plant = P.stepT > 0 ? Math.max(0, 1 - footPhase * 2.2) : 0;
  // v1.8.1 — 상대 코트에서 공이 올라오면 미리 라켓을 세우는 테이크백(0..1)
  let prep = 0;
  if (live && !G.pause) {
    const sh = G.sh;
    if (!sh.landed && !sh.serveHold) {
      const near = clamp(1 - Math.abs(sh.z - P.z) / 4.2, 0, 1);
      const high = clamp((sh.y - 1.25) / 1.5, 0, 1);
      prep = near * (0.35 + 0.65 * high);
      if (sh.z > 0.4) prep *= 0.75;              // 상대 코트의 공은 살짝만
    }
  }
  /* v1.17 — 단식 수비 자세 판단
   *  상대가 스매시·빠른 드롭·공격적인 드라이브/클리어를 내 코트 중·후위로 빠르게
   *  보내면 일반 준비자세보다 훨씬 넓고 낮은 수비 자세로 자동 전환합니다.
   *  내가 타구하는 순간(lastHit='me') 바로 풀립니다. */
  let defend = 0;
  P.defendTarget = 0;                    // v1.17 검증용 — 목표 수비 강도
  /* v1.28.62 — 오버헤드 스매시 준비 판정(실기기 제보: "스매시 때릴건데 언더 자세로 있고"):
   *  상대가 띄운 높은 공이 내 머리 위로 떨어질 때는 낮은 수비·언더 자세를 억제하고
   *  오버헤드 트로피 준비 자세로 섭니다. 낮은 공·먼 공은 기존 수비 자세 그대로. */
  let overhead = 0;
  if (live && !G.pause && G.lastHit === 'ai' && !G.sh.landed && !G.sh.serveHold && G.sh.z < 1.3) {
    const highK = clamp((G.sh.y - 1.70) / 0.65, 0, 1);
    if (highK > 0) {
      const land0 = incomingLanding();
      if (land0 && land0.in !== false) {
        const d0 = Math.hypot(land0.x - P.x, land0.z - P.z);
        const nearK = clamp(1 - (d0 - 1.05) / 0.95, 0, 1);
        const sideK = clamp((1.2 - G.sh.z) / 0.6, 0, 1);
        overhead = highK * nearK * sideK;
      }
    }
  }
  P.overheadTarget = overhead;
  if (live && !G.pause && G.lastHit === 'ai' && !G.sh.landed && !G.sh.serveHold && G.sh.z < 1.4) {
    const kindW = _DEFEND_W[G.lastShotType] || 0;
    const shSpd = Math.hypot(G.sh.vx || 0, G.sh.vy || 0, G.sh.vz || 0);
    const fast = Math.max(0, Math.min(1, (shSpd - 8) / 16));
    const land = incomingLanding();
    const zone = land ? Math.max(0, Math.min(1, (-land.z - 1.0) / 2.2)) : 0.6;
    defend = Math.max(0, Math.min(1, kindW * (0.70 + 0.30 * zone) * (0.80 + 0.20 * fast) * 1.15));
    defend *= (1 - overhead);
  } else if (live && !G.pause && G.lastHit === 'me' && !G.sh.landed && !G.sh.serveHold
    && G.sh.z > 0.8 && (G.lastShotType === 'lift' || G.lastShotType === 'under' || G.lastShotType === 'clear')) {
    /* v1.17 — 내가 깊게 띄운 뒤에는 상대가 스매시를 칠 확률이 높습니다.
     *  실제 선수처럼 공이 상대 코트로 넘어가는 동안 미리 수비 베이스로 내려갑니다. */
    defend = 0.45;
  }
  P.defendTarget = defend;
  /* v1.18 — 사이드 수비: 수비 중 셔틀이 몸 옆으로 떨어지거나 옆으로 빠르게
   *  움직일 때 그 쪽으로 다리를 벌려 앉습니다. +1이 라켓 쪽(포핸드, 월드 -x),
   *  -1이 백핸드(+x)입니다. */
  let sideDef = 0, sideDefDir = 0, sideDefHigh = 0;
  /* v1.29.27 — 풀 리치 사이드 수비 런지 발동 조건(승우 님 현장 조건):
   *  "몸쪽으로 올때는 그대로 수비하면 될거같아" · "사이드로 확 갈때만 이렇게 받게" ·
   *  "수비 바로 앞에 오는데 런지 해버리면 안되는거 알지?"
   *  → 양쪽 끝(포핸드 끝 / 백핸드 끝)으로 크게 빠진 공(|착지x − 내x| ≥ 0.85m)일 때만 켭니다.
   *    몸쪽·정면 코앞(0.85m 미만)으로 오는 스매시·드라이브는 기존 수비 자세(defend) 그대로 —
   *    풀 리치 런지 0. 측면 급이동(drift)도 같은 쪽으로 1.8m/s 이상 날아갈 때만 보조로 더합니다. */
  if (defend > 0.22 && !G.sh.serveHold) {
    const land = incomingLanding();
    const off = land ? land.x - P.x : 0;          // + 백핸드 / - 포핸드
    const FAR_SIDE = 0.85, FAR_SPAN = 0.35;
    const reach = Math.max(0, Math.min(1, (Math.abs(off) - FAR_SIDE) / FAR_SPAN));
    const latV = -vx * Math.cos(G.bodyYaw || 0) + vz * Math.sin(G.bodyYaw || 0);
    const towardBall = off === 0 ? 0 : (((latV > 0) === (off < 0)) ? 1 : 0);
    const drift = Math.abs(off) > 0.60 ? Math.max(0, Math.min(1, (Math.abs(latV) - 1.8) / 1.2)) * towardBall : 0;
    /* v1.29.28 — 승우 님 발동 조건 확정: "상대가 오른쪽 왼쪽 구석으로 스매시 때렸을 때 사이드로 가면 저렇게 치게"
     *  → 상대 샷이 스매시(점프·킬 포함) 또는 '강타 드라이브'일 때만. 높은 클리어·드롭(상대 샷 종류)에서는 절대 켜지지 않습니다. */
    const _shSpd = Math.hypot(G.sh.vx || 0, G.sh.vy || 0, G.sh.vz || 0);
    const _sdShot = G.lastShotType;
    const sdKindK = (_sdShot === 'smash' || _sdShot === 'jumpSmash' || _sdShot === 'kill' || _sdShot === 'jumpCut') ? 1
      : (_sdShot === 'drive' ? clamp((_shSpd - 18) / 8, 0, 1) : 0);   /* 실측 드라이브 런치 18~45m/s → 약한 드라이브(≈19m/s 이하)는 제외, 26m/s+ 는 강타로 발동 */
    sideDef = Math.max(0, Math.min(1, Math.max(reach, drift) * Math.min(1, defend * 1.45) * sdKindK));
    if (sideDef > 0.02) {
      sideDefDir = Math.abs(off) > 0.08 ? (off < 0 ? 1 : -1) : (latV > 0 ? 1 : -1);
      /* v1.29.28 — 낮은 스매시 수비가 기본: 셔틀이 내 옆에 가까이 왔을 때 실제로 높은 공(>1.45m)일 때만 팔을 올립니다 */
      if (G.sh && Math.abs(G.sh.z - P.z) < 1.9 && G.sh.z < 0.5) sideDefHigh = clamp((G.sh.y - 1.45) / 0.55, 0, 1);
    }
  }
  P.sideDefHigh = sideDefHigh;
  /* v1.20 — 온라인 상대 아바타에 같은 자세를 재현하도록 값을 보관합니다 */
  P.sideDefPose = sideDef;
  P.sideDefDirPose = sideDefDir;
  /* v1.19 — 시선: 셔틀을 몸 기준 좌우/상하 각도로 넘깁니다 */
  /* v1.28.23 — 매 프레임 상태 객체·gaze·foot 리터럴 3개를 새로 만들던 것을 재사용 버퍼로 */
  const bs = _bodyS;
  bs.speed = spd;
  bs.vx = vx; bs.vz = vz;
  bs.faceYaw = G.bodyYaw;
  bs.prep = prep;
  bs.ready = G.phase === 'rally' || G.phase === 'serve' ? 1 : 0.35;
  // v1.16 — 전위(네트 앞)에서는 더 앉기고 라켓을 앞에 세웁니다(푸시·헤어핀 준비)
  //  v1.22 — z 부호가 반대로 들어가 후위(깊은 코트)에서 전위 자세가 나오던 것을 바로잡았습니다.
  bs.front = live ? clamp((P.z + 2.0) / 1.5, 0, 1) : 0;
  bs.defend = defend;
  bs.overhead = overhead;
  bs.sideDef = sideDef; bs.sideDefDir = sideDefDir; bs.sideDefHigh = sideDefHigh;   /* v1.29.28 — 라켓 높이 연동 */
  /* v1.29.27 — 🦶 단식 6코너 실전 풋워크 상태(전위 코너 런지 · 차이나 점프 · 백스텝 복귀) */
  if (P.cornerAt != null && G.now - P.cornerAt > 2.6 && P.cornerFront) P.cornerFront = 0;
  bs.cornerFront = P.cornerFront || 0;
  bs.jumpTwoFoot = P.jumpTwoFoot ? 1 : 0;
  if (P.jumpTwoFoot && !P.air && P.jy < 0.01 && (G.now - (P.landT0 == null ? -9 : P.landT0)) > 0.42) P.jumpTwoFoot = 0;
  bs.crouch = (G.phase === 'rally' ? 0.34 : 0.14) + plant * 0.16 + (P.restCrouch || 0) + (P.slide ? 0.2 : 0) + (P.pivotK || 0);
  bs.lunge = Math.max(P.lunge || 0, P.stepKind === 'lunge' && P.stepT > 0 ? 0.75 : 0);
  bs.jump = P.bodyJump + P.jy;
  bs.jumpVy = P.jvy || 0;
  bs.jumpWind = P.jumpWind || 0;
  bs.land = P.land;
  bs.landImpact = P.landImpact == null ? 0 : P.landImpact;
  bs.slide = P.slide ? 1 : 0;
  bs.slideLead = P.slideLead;
  bs.serveHold = G.phase === 'serve' && G.match && G.match.server === 'me' && !!G.sh.serveHold;
  bs.recv = G.phase === 'serve' && G.match && G.match.server === 'ai' ? 1 : 0;
  bs.restLean = P.restLean || 0;
  const bf = bs.foot;
  bf.kind = P.stepT > 0 ? P.stepKind : 'idle';
  bf.phase = P.stepT > 0 ? P.footPhase : 1;
  bf.dx = P.stepDirX || 0; bf.dz = P.stepDirZ || 0;
  bf.alt = (P.stepIndex || 0) & 1;     // v1.21 — 걸음마다 앞으로 나가는 발이 바뀜
  bf.mag = Math.min(1, spd / 3.4);
  bf.plant = plant;
  bf.back = P.recoverBack ? 1 : 0;   /* v1.29.27 — 전위 코너 런지 뒤 역순 백스텝 복귀 */
  if (G.sh && !G.sh.landed) {
    const gdx = G.sh.x - P.x, gdz = G.sh.z - P.z;
    const gd = Math.max(0.35, Math.hypot(gdx, gdz));
    _bodyGaze.yaw = Math.atan2(gdx, gdz) - (G.bodyYaw || 0);
    _bodyGaze.pitch = Math.atan2((G.sh.y || 0) - 1.42, gd);
    bs.gaze = _bodyGaze;
  } else {
    bs.gaze = null;
  }
  playerBody.update(dt, bs);
  /* v1.28.76 — 접지 그림자: 내 선수 발밑 그림자가 이동·점프 높이를 따라갑니다 */
  if (gym && gym.contact) gym.contact(0, P.x, P.z, 0.98 - 0.24 * Math.min(1, ((P.bodyJump || 0) + (P.jy || 0)) * 2.2));
  /* v1.25 — 런지 2단 리커버리.
   *  1단: 딛은 자리에서 곰을 유지하다가 체중을 빠르게 올립니다(앞무릎이 펴지기 시작).
   *  2단: 남은 굽힘은 리커버리 스텝과 함께 천천히 정착합니다.
   *  (v1.24까지는 dt*1.9로 한 번에 빠지고, 스텝이 끝나면 곰 값이 0이라 런지가
   *   화면에 남지 않았습니다.) */
  if (P.stepKind === 'lunge' && P.stepT > 0) {
    P.lunge = Math.max(P.lunge || 0, 0.60);
  } else if ((P.lungeHold || 0) > 0) {
    P.lungeHold = Math.max(0, P.lungeHold - dt);
  } else if ((P.lunge || 0) > 0.5) {
    P.lunge = Math.max(0.5, (P.lunge || 0) - dt * 1.7);
  } else {
    P.lunge = Math.max(0, (P.lunge || 0) - dt * 1.15);
  }
  P.pivotK = Math.max(0, (P.pivotK || 0) - dt * 1.5);

  /* v1.15 — 스피드 업그레이드가 경기 중에 보이는 대시 잔상
   *  이동이 충분히 빠를 때만, 발이 딛는 자리보다 살짝 뒤에 남깁니다.
   *  등급이 낮으면 거의 안 보이고, 스피드가 오를수록 진하고 길어집니다. */
  const stepK = G.stepK || 0;
  if (live && stepK > 0.04 && spd > 2.0 && !P.slide) {
    P.ghostT = Math.max(0, (P.ghostT || 0) - dt);
    if (P.ghostT <= 0) {
      P.ghostT = 0.12 - stepK * 0.055;
      const gx = P.x - (vx || 0) * 0.035;
      const gz = P.z - (vz || 0) * 0.035;
      const col = G.accentHex || 0xc6f24e;
      speedTrail.spawn(gx, gz, vx, vz, stepK * Math.min(1, spd / 4.2) * (0.6 + (G.evo || 0) * 0.12), col);
    }
  }

  /* v1.15 — 급수 오라 링: 발밑에서 승급 단계 색으로 은은하게 깔립니다 */
  const ringOn = live && !P.air && G.phase !== 'menu';
  rankRing.visible = ringOn;
  if (ringOn) {
    const tier = rankRing.userData.tier || 0;
    const pulse = 0.86 + Math.sin(G.now * 2.4) * 0.10 + (P.speedNow || 0) * 0.012;
    rankRing.position.set(P.x, 0.022, P.z);
    rankRing.scale.setScalar(0.92 + tier * 0.05 + pulse * 0.05);
    rankRing.material.opacity = (rankRing.userData.base || 0.12) * (0.75 + pulse * 0.25);
  }
  /* v1.28.91 — 🔥 보스 오라 링: 상대 발밑에서 보스 컬러로 맥동 */
  {
    const onB = !!(G.bossAura && G.phase !== 'menu' && G.phase !== 'over');
    bossAura.visible = onB;
    if (onB) {
      bossAura.position.set(opponent.x || 0, 0.028, opponent.z || 0);
      const pl = 0.8 + Math.sin(G.now * 4.2) * 0.2;
      bossAura.scale.setScalar(0.95 + pl * 0.10);
      bossAura.material.opacity = 0.42 + pl * 0.20;
    }
  }
}

function lerpAngle(a, b, t) {
  let d = b - a;
  while (d > Math.PI) d -= Math.PI * 2;
  while (d < -Math.PI) d += Math.PI * 2;
  return a + d * t;
}

function updateGame(dt) {
  const now = G.now;
  /* v1.28.19 — 시속 전광판 배지·전술 클리어 배너 수명 (게임 시간 기준) */
  if (G.speedBadgeUntil && now >= G.speedBadgeUntil) { G.speedBadgeUntil = 0; ui.hideSpeedBadge(); }
  if (G.tacticClearUntil && now >= G.tacticClearUntil) { G.tacticClearUntil = 0; ui.hideTacticClear(); }
  runTimers(dt);
  /* v1.28.76 — 장랠리 관중 환호 파도 2차(10·15타 때 예약된 0.42초 뒤 물결) */
  if (G.crowdWaveAt && now >= G.crowdWaveAt) {
    const wv = G.crowdWaveV || 0.5;
    G.crowdWaveAt = 0;
    if (gym && gym.cheer) gym.cheer(wv);
    G.crowdWave2N = (G.crowdWave2N || 0) + 1;
  }
  /* v1.28.70 — 승리 세리머니 재생 중 */
  if (G.phase === 'victory') { updateVictory(dt); return; }
  /* v1.28.2 — 방장 리시브 판정 유예: 상대 코트에 공이 떨어진 순간 바로 점수를 확정하지
   *  않고 170ms(실시간) 기다립니다. 네트워크로 늦게 도착하는 리턴(hit)이 그 안에 오면
   *  랠리를 이어가고, 오지 않을 때만 득점을 확정합니다. */
  if (isOnline() && G.online && G.online.grace) {
    const g = G.online.grace;
    if (performance.now() - g.at >= g.ms) {
      G.online.grace = null;
      awardPoint(g.who, g.reason);
      return;
    }
  }
  /* v1.28 — 액티브 스킬: 쿨타임·시전·발동·감속 타이머 + 오라/UI */
  updateSkills(dt);

  // 게스트 판정 대기 — 방장 응답이 늦으면 로컬 판정으로 넘어가 멈추지 않습니다
  if (G.phase === 'judging') {
    /* v1.24 — 판정을 기다리는 동안에도 상대 아바타는 계속 부드럽게 움직입니다.
     *  (v1.23까지는 이 0.3~2.2초 동안 화면이 통째로 멈춰 '끊김'으로 보였습니다) */
    if (isOnline()) updateRemoteOpponent(dt);
    if (now > G.judgeAt) {
      if (G.online && G.online.pointSeen) {
        // 방장 판정은 이미 반영됨 — 연출만 건너뛰고 다음 서브로 넘어갑니다
        G.phase = 'point';
        after(0.8, () => { if (G.phase === 'point') beginServe(); });
      } else if (isOnline() && G.online && G.online.role === 'guest') {
        /* v1.28.14 — 게스트는 스스로 점수를 더하지 않습니다(방장 권위).
         *  방장의 point 패킷이 유실·지연되면 예전엔 2.2초 뒤 로컬 judgeLocal 이 게스트
         *  점수판에 임의로 1점을 더해, 주기 상태가 도착할 때까지 양쪽 점수가 서로
         *  반대 방향으로 어긋났습니다(daily1272 2.4 실패: host [7,1] / guest [1,8]).
         *  이제는 착지 정보만 다시 알리고, 방장의 판정(또는 2초 주기 상태)을 기다립니다. */
        G.judgeAt = now + 0.5;
        if (!G.online.landRetryAt || now - G.online.landRetryAt > 1.0) {
          G.online.landRetryAt = now;
          ui.callout('판정 확인 중', 'late small', 600);
          online.sendLand({ x: G.sh.x, z: G.sh.z, net: !!G.netFault, rally: G.rallyShots || 0 });
        }
      } else {
        ui.callout('판정 지연', 'late small', 700);
        G.phase = 'rally';
        judgeLocal();
      }
    }
    return;
  }

  const px0 = P.x, pz0 = P.z;

  // --- 시간/체력 ---
  // (v1.7: timeScale 감속 없음 — 항상 1.0)

  // --- 이동 (배드민턴 풋워크: 한 걸음씩 딛고 · 스플릿 스텝 · 런지 · 리커버리) ---
  const km = input.keyboardMove();
  let mx = input.move.x + km.x;
  let my = input.move.y + km.y;
  let mm = Math.hypot(mx, my);
  if (mm > 1) { mx /= mm; my /= mm; }
  /* v1.28.67 — 체력 <25% 구간에선 이동 추가 페널티(최대 -18%)가 분명히 체감 */
  const fatigueFactor = (1 - 0.3 * P.fatigue) * (1 - 0.18 * (P.lowK || 0));
  /* v1.28 — 액티브 스킬 이동 보정: 질풍스텝(가속) · 철벽수비 자동 커버 · 시간정지 감속 */
  let skillSpd = 1;
  if (G.skill) {
    if (G.skill.active && G.skill.active.id === 'gale_step') skillSpd *= skillDef('gale_step').speed(G.skill.active.lv);
    if (G.skill.active && G.skill.active.id === 'iron_defense') skillSpd *= skillDef('iron_defense').speed(G.skill.active.lv);
    if (G.skill.slowMe > 0) skillSpd *= SKILL_SLOW;
  }
  const maxSpeed = G.stats.moveSpeed * fatigueFactor * skillSpd * (1 + comboBuffPct()) * pressureK() * windSpeedK();
  // 화면 기준: 오른쪽 드래그 = 화면 오른쪽 · 위쪽 드래그 = 네트 쪽 전진
  // (카메라가 +z 를 바라보므로 화면 오른쪽은 월드 -x 입니다)
  let inX = -mx, inZ = -my;
  let inMag = Math.min(1, Math.hypot(inX, inZ));
  /* 철벽수비: 공이 떨어질 자리로 자동으로 발을 뻗어 이동합니다 (기존 풋워크 스텝 모델 그대로 사용) */
  const ironDir = ironMoveDir();
  if (ironDir) {
    inX = ironDir.x; inZ = ironDir.z; inMag = 1;
    mx = -inX; my = -inZ; mm = 1;
    P.smx = inX; P.smz = inZ;
  }
  // v1.7 — 입력 스무딩: 조이스틱 방향이 급하게 꺾이거나 손을 놓을 때 몸이 튀지 않게
  P.intentMag = inMag;                       // 슬라이딩 의도 판단에는 '실제' 입력 세기를 씁니다
  /* v1.20 — 손가락에 몸이 붙는 느낌: 누를 때는 조금 더 빨리 따라가고(24/s),
   *  놓을 때는 조금 천천히 풀립니다(20/s). 예전엔 놓는 쪽이 더 빨라 뚝 끊겼습니다. */
  const smK = 1 - Math.exp(-(inMag > 0.05 ? 24 : 20) * dt);
  P.smx = (P.smx || 0) + (inX - (P.smx || 0)) * smK;
  P.smz = (P.smz || 0) + (inZ - (P.smz || 0)) * smK;
  inX = P.smx; inZ = P.smz;
  P.stepT = Math.max(0, (P.stepT || 0) - dt);
  P.stepHold = Math.max(0, (P.stepHold || 0) - dt);
  P.splitT = Math.max(0, (P.splitT || 0) - dt);

  // --- 점프 · 슬라이딩 상태 ---
  updateJump(dt);
  if (P.slideCd > 0) P.slideCd = Math.max(0, P.slideCd - dt);

  // 슬라이딩은 조이스틱을 끝까지 밀어 '공 쪽으로 달리려는 의도'가 분명할 때만 —
  //  가만히 서 있거나 천천히 움직일 때는 절대 발동하지 않습니다(v1.7)
  updateSlideIntent(dt, inX, inZ, P.intentMag, maxSpeed);

  if (P.slide) {
    updateSlide(dt);
  } else if (P.air) {
    // 체공 중 — 걸음 대신 부드러운 공중 이동(입력의 80%만 먹습니다)
    if (inMag > 0.05) {
      const sp = maxSpeed * 0.8 * inMag;
      P.x += inX * sp * dt;
      P.z += inZ * sp * dt;
    }
    P.footPhase = 1;
  } else if (inMag > 0.055) {
    /* v1.20 — 방향 전환 판정에 45ms 히스테리시스.
     *  엄지가 조금 흔들려도 매 프레임 'turned'가 켜져 걸음이 계속 끊기던 문제를 막습니다. */
    const dotDir = P.stepDirX == null ? 1 : (inX * P.stepDirX + inZ * P.stepDirZ);
    P.turnLowT = dotDir < 0.34 ? (P.turnLowT || 0) + dt : 0;
    const turned = P.stepDirX == null || P.turnLowT >= 0.045;
    // v1.10 — 달리는 중 급방향 전환은 '피벗 스텝': 짧게 디디고 몸을 돌려 미끄러짐을 줄입니다
    const hardTurn = turned && P.stepDirX != null && (P.speedNow || 0) > 2.1 && P.stepT > 0;
    if ((P.stepT <= 0 && P.stepHold <= 0) || turned) {
      const spd = Math.max(0.25, inMag);
      const back = inZ < -0.45;               // 뒤로 → 크로스/백 스텝
      const lateral = Math.abs(inX) > Math.abs(inZ) * 1.15;
      /* v1.21 — 전진을 무조건 '런지'로 만들지 않습니다.
       *  v1.20까지는 inZ > 0.45이면 매 걸음이 앞발 런지(lunge 0.85)로 걸려,
       *  뒤·중위에서 앞으로 나갈 때도 골반이 낮게 깔린 채 끌려 다녔습니다.
       *  실제 배드민턴은 후위·중위에서 전진할 때 달리기/체이스 스텝을 밟고,
       *  셔틀이 가까이 떨어지거나 네트 앞에 다다랐을 때만 앞발을 길게 내딛는
       *  런지가 나옵니다. */
      const gd = (G.guide && G.guide.on && !G.sh.landed && G.sh.z < 2.2)
        ? Math.hypot(G.guide.x - P.x, G.guide.z - P.z) : 99;
      const nearBall = inZ > 0.15 && gd < 1.30;     // 떨어질 곳이 바로 앞 — 들어가며 런지
      const frontZone = inZ > 0.35 && P.z > -1.95;  // 이미 네트 앞 — 앞발로 디디며 런지 (v1.22 z 부호 수정)
      /* v1.25 — 대각선 전위 런지. v1.24까지는 `!lateral`이라 정면으로만 런지가
       *  나왔고, 옆으로 빠지면서 앞으로 들어가는 실제 전위 풋워크(대각 런지)는
       *  막혀 있었습니다. 이제 앞으로 가는 성분이 충분하면(0.32 이상) 옆으로
       *  기울어도 앞발을 길게 내딛는 런지 스텝을 밟습니다. */
      const fwdFrac = inZ / (Math.hypot(inX, inZ) || 1);
      const lungeStep = inZ > 0.10 && fwdFrac > 0.32 && (nearBall || frontZone);
      const kind = hardTurn ? 'pivot'
        : (lungeStep ? 'lunge' : (lateral ? 'side' : (back ? 'back' : 'chase')));
      let stepLen = (0.42 + 0.36 * spd) * Math.min(1.6, maxSpeed / 4.35) * (P.splitT > 0 ? 0.88 : 1);
      stepLen *= kind === 'lunge' ? 1.45 : (kind === 'side' ? 1.05 : (kind === 'back' ? 1.08 : 1.12));
      if (hardTurn) stepLen *= 0.65;          // 피벗은 발을 크게 내딛지 않고 몸만 돌립니다
      P.stepFromX = P.x; P.stepFromZ = P.z;
      const b = courtBounds();
      P.stepToX = clamp(P.x + inX * stepLen, b.minX, b.maxX);
      P.stepToZ = clamp(P.z + inZ * stepLen, b.minZ, b.maxZ);
      /* v1.23 — 한 걸음 보폭(0.65~0.85m)과 시간(0.16~0.20s)을 스탯 이동 속도(maxSpeed)에
       *  맞춰 경쾌하게 회복했습니다. (v1.22는 stepLen이 짧고 보간식이 0.89에서 끝나 느렸음) */
      /* v1.28 — 시간정지 감속 시엔 바닥 속도도 같이 낮춰(0.35배) 걸음이 쪼아지지 않고
       *  천천히 무거운 스텝으로 이어지게 합니다. 평소 속도에는 영향 없음 */
      const spFloor = 2.2 * Math.min(1, maxSpeed / 4.13);
      const targetSpd = Math.max(spFloor, maxSpeed * (0.38 + 0.62 * spd));
      /* v1.25 — 런지 스텝은 더 긴 시간을 잡아 깊게 디뎝니다(실제 런지 청동).
       *  발이 코트에 심긴 채 몸이 그 위를 지나가므로(바로 미그러짐) 실루엣이 또렷해집니다. */
      P.stepDur = clamp(stepLen / targetSpd, 0.125, kind === 'lunge' ? 0.34 : 0.21);
      if (P.splitT > 0) P.stepDur *= 1.08;
      if (hardTurn) P.stepDur *= 0.80;
      /* v1.29.24 — 이 걸음의 연속 이동 기준 속도(기존 이징과 같은 실제 m/s). */
      P.stepCruise = stepCruise(stepLen, P.stepDur, dt);
      P.stepT = P.stepDur;
      P.stepKind = kind;
      P.stepStill = 0;
      P.stepIndex = (P.stepIndex || 0) + 1;
      P.stepDirX = inX / (Math.hypot(inX, inZ) || 1);
      P.stepDirZ = inZ / (Math.hypot(inX, inZ) || 1);
      if (lungeStep) {
        // 셔틀이 가까울수록 깊게 앉아 앞발로 받습니다
        P.lunge = Math.max(P.lunge || 0, nearBall ? 0.62 + 0.34 * Math.max(0, Math.min(1, (1.30 - gd) / 1.30)) : 0.58);
        P.lungeHold = 0.14;        // v1.25 — 딛고 난 뒤 곰만 잠시 유지하고 일어섭니다
      }
      if (hardTurn) {
        P.pivotK = 0.20;                      // 무릎을 살짝 앉겨 발을 박는 순간
        fx.dust(_dustV.set(P.x, 0.05, P.z), '#c3d4c9', 14);
        // v1.14 — 신발 삐걱임(squeak) 완전 제거: 피벗 때도 마찰음은 내지 않습니다
      }
    }
    /* v1.29.24 — 연속 속도 적분(스텝 톱니 제거).
     *  · 목표 속도 = 입력 방향 × 이 걸음의 기준 속도(stepCruise, v1.29.24 과 같은 실제 m/s)
     *  · 현재 속도(P.vx/P.vz, 지난 프레임 실제 이동)에서 목표로 지수 블렌드(STEP_ACCEL_TAU)
     *    → 걸음이 바뀌어도 속도가 0으로 떨어지거나 스파이크 치지 않고 이어집니다(경계 1프레임 정지 0).
     *  · 좌우 급전환은 반대 방향 속도가 지수적으로 0을 지나 새 방향으로 차오릅니다(피벗 리듬 유지). */
    const dirMag = Math.hypot(inX, inZ) || 1;
    const ux = inX / dirMag, uz = inZ / dirMag;
    const cruise = P.stepCruise || 3.4;
    const bl = 1 - Math.exp(-dt / STEP_ACCEL_TAU);
    const curVx = P.vx || 0, curVz = P.vz || 0;
    P.x += (curVx + (ux * cruise - curVx) * bl) * dt;
    P.z += (curVz + (uz * cruise - curVz) * bl) * dt;
    P.footPhase = 1 - Math.max(0, P.stepT) / Math.max(0.01, P.stepDur);
  } else if (P.recoverT > 0 && !G.tutorial) {
    // 홈 포지션 리커버리 — 작은 스텝으로 중앙으로 돌아옵니다 (v1.28.66: 튜토리얼은 지정 위치 고정)
    // v1.29.24 — 복귀 스텝도 같은 연속 속도 모델(걸음 경계 톱니 0). 홈에 가까우면 감속해 섭니다.
    if (P.stepFromX == null) anchorStep();
    const bx = -P.x, bz = -2.6 - P.z;
    const bd = Math.hypot(bx, bz);
    if (bd > 0.05) {
      if (P.stepT <= 0 && P.stepHold <= 0) {
        const l = Math.min(bd, 0.32);
        P.stepFromX = P.x; P.stepFromZ = P.z;
        const b = courtBounds();
        P.stepToX = clamp(P.x + (bx / bd) * l, b.minX, b.maxX);
        P.stepToZ = clamp(P.z + (bz / bd) * l, b.minZ, b.maxZ);
        P.stepDur = 0.20; P.stepT = 0.20; P.stepKind = 'recover'; P.footPhase = 0;
        P.stepCruise = STEP_RECOV_SPD;
        P.stepIndex = (P.stepIndex || 0) + 1;
        P.stepDirX = bx / bd; P.stepDirZ = bz / bd;
      }
      const ux = bx / bd, uz = bz / bd;
      // 홈에 0.30m 안으로 들어오면 목표 속도를 줄여 부드럽게 섭니다(최대 1.26 m/s)
      const spdT = Math.min(STEP_RECOV_SPD, Math.max(0, (bd - 0.03) * 5.2));
      const bl2 = 1 - Math.exp(-dt / STEP_ACCEL_TAU);
      const cvx = P.vx || 0, cvz = P.vz || 0;
      const mvx = cvx + (ux * spdT - cvx) * bl2, mvz = cvz + (uz * spdT - cvz) * bl2;
      P.x += mvx * dt;
      P.z += mvz * dt;
      /* v1.29.24 — 복귀 예산은 v1.29.24 과 같은 '이동 거리 비례'로 소모합니다.
       *  (v1.29.24 은 `recoverT -= 0.030` 이 걸음 완료 프레임 뒤에서 실행되는 바람에 실제로는 줄지 않아
       *   홈에 도달할 때까지 계속 걸었습니다 — 그 동작을 그대로 유지: 0.32m 당 0.030 = 최대 약 8m) */
      P.recoverT = Math.max(0, (P.recoverT || 0) - Math.hypot(mvx, mvz) * dt * (0.030 / 0.32));
      P.footPhase = 1 - Math.max(0, P.stepT) / Math.max(0.01, P.stepDur);
    } else {
      P.recoverT = 0; P.stepT = 0; P.recoverBack = 0;
    }
  } else if (Math.hypot(P.vx || 0, P.vz || 0) > 0.08) {
    /* v1.29.24 — 입력 해제 뒤 관성 감속: v1.29.24 은 손을 놓은 그 프레임에 속도가 0으로 끊겼습니다.
     *  STEP_STOP_TAU(0.034s)로 감속해 ~0.13m 만에 부드럽게 섭니다. */
    const dec = Math.exp(-dt / STEP_STOP_TAU);
    const dvx = (P.vx || 0) * dec, dvz = (P.vz || 0) * dec;
    P.x += dvx * dt;
    P.z += dvz * dt;
    if (Math.hypot(dvx, dvz) < 0.08) P.stepT = 0;
    P.footPhase = (P.footPhase || 1);
  } else {
    P.stepT = 0;
    P.footPhase = (P.footPhase || 1);
  }
  /* v1.29.27 — 🦶 센터 복귀 완료 순간: 무릎 굽힌 탄성 '센터 스플릿 스텝'으로 다음 타구를 맞이합니다.
   *  (recoverT 가 0 이 되거나 홈에 닿아 복귀가 끝난 첫 프레임) */
  {
    const recNow = P.recoverT > 0;
    if (P._recPrev && !recNow && !G.tutorial && !P.air && !P.slide) {
      P.recDoneN = (P.recDoneN || 0) + 1;
      /* 직전 방향성 스플릿(상대 타구 때)의 쿨다운이 남아 있으면 비워 주고 센터 스플릿을 켭니다 */
      if (playerBody.splitCool <= 0.30) {
        playerBody.splitCool = 0; playerBody.splitStep(0.5, 0, 0); P.centerSplitN = (P.centerSplitN || 0) + 1;
      }
      P.recoverBack = 0;
    }
    P._recPrev = recNow;
  }
  const b = courtBounds();
  P.x = clamp(P.x, b.minX, b.maxX);
  P.z = clamp(P.z, b.minZ, b.maxZ);
  P.vx = (P.x - px0) / Math.max(1e-4, dt);
  P.vz = (P.z - pz0) / Math.max(1e-4, dt);
  P.speedNow = Math.hypot(P.vx, P.vz);
  // 급정지·방향 전환 순간 발밑 먼지 (점프·착지 외의 손맛)
  if (P._prevSpd > 2.6 && P.speedNow < P._prevSpd - 1.6 && G.now - (P._lastDustAt || 0) > 0.34) {
    P._lastDustAt = G.now;
    fx.dust(_dustV.set(P.x, 0.05, P.z), '#bed3c6');
    // v1.14 — 급정지 마찰음(squeak)도 제거. 움직일 때 삐걱이는 소리는 들리지 않습니다
  }
  P._prevSpd = P.speedNow;

  // --- 초보 보조: 손을 놓았을 때 아주 가까운 착지점 쪽으로만 살짝 발을 옮깁니다 ---
  const dcfg = activeDiff();
  if (dcfg.assist > 0 && G.phase === 'rally' && G.guide.on && G.sh.z < 2.2 && mm < 0.1) {
    const ax = G.guide.x - P.x, az = G.guide.z - P.z;
    const ad = Math.hypot(ax, az);
    if (ad > 0.12 && ad < 1.5) {
      const stp = dcfg.assist * 0.85 * dt;
      P.x += (ax / ad) * Math.min(stp, ad);
      P.z += (az / ad) * Math.min(stp, ad) * 0.7;
      P.z = clamp(P.z, -COURT.HALF_L - 0.25, -0.42);
    }
  }
  // --- 홈 포지션 복귀 스텝은 위 스텝 모델 안에서 처리 (다른 입력이 들어오면 즉시 해제) ---
  if (mm > 0.1) P.recoverT = 0;

  // --- 피버 게이지 ---
  if (G.fever > 0 && !G.feverArmed) {
    G.feverDecay += dt;
    if (G.feverDecay > 2.5) G.fever = Math.max(0, G.fever - dt * 2.0);
  }
  ui.setFever(G.fever / 100, G.fever >= 100, G.feverArmed);
  if (G.techCd > 0) G.techCd = Math.max(0, G.techCd - dt);
  ui.setTech(equippedTech(), save.tech.unlocked, G.techArmed, G.techCd);

  // 체력
  const moving = P.speedNow / Math.max(1, maxSpeed);
  if (G.phase === 'rally' || G.phase === 'serve') {
    // v1.12 — 랠리가 길어지면 1레벨 기준 80초 만에 체력이 0이 되어 대부분의 경기를
    //  '빈 체력바'로 뛰던 문제를 완화했습니다(달리기 소모 -22%, 가만히 있을 때 회복 +30%).
    P.stamina -= (moving * 2.3 + 0.08) * G.stats.staminaDrain * waterDrainK() * dt;   // v1.28.67 — 이동 소모 상향(0.82/0.18→2.3/0.08) · v1.28.69 물결 패시브 −10%
    /* v1.28.67 — 랠리 중 자연 회복은 55%로 축소 · 서브 대기(득점 후)에는 전속 회복 */
    if (moving < 0.15) P.stamina += G.stats.staminaRegen * (G.phase === 'rally' ? 0.55 : 1.0) * dt;
  }
  P.stamina = clamp(P.stamina, 0, P.maxStamina);
  P.fatigue = 1 - P.stamina / P.maxStamina;
  /* v1.28.67 — 저체력(<25%) 페널티 계수 0→1 (이동 -18% · 스매시 파워 -15%) */
  P.lowK = clamp((0.25 - P.stamina / P.maxStamina) / 0.25, 0, 1);
  P.breathe = clamp((P.fatigue - 0.45) / 0.55, 0, 1) * 0.6 + clamp((G.rallyShots - 8) / 10, 0, 1) * 0.4;
  ui.setStamina(P.stamina / P.maxStamina, P.stamina, opponent && opponent.maxStamina ? opponent.stamina / opponent.maxStamina : 1);

  if (P.swingCool > 0) P.swingCool -= dt;
  /* v1.28.69 — 스킨 패시브 타이머(서리 0.5초 · 바람 수비 첫 스텝 0.4초) */
  if (G.iceSlowT > 0) G.iceSlowT = Math.max(0, G.iceSlowT - dt);
  G.defStepT = (G.lastHit === 'ai' && P.defendTarget > 0.22) ? (G.defStepT || 0) + dt : 0;

  // --- 스윙 해결 ---
  if (P.pending && now >= P.pending.at) resolvePlayerHit(now);
  /* v1.28.78 — 입력 버퍼(0.12초) 소비: 직전 스윙이 끝난 직후 버퍼에 남은 스와이프를 즉시 실행 */
  if (P.swingBuf) {
    if (now - P.swingBuf.at > FEEL.INPUT_BUFFER_S || P.pending || P.swingCool > 0) {
      if (now - P.swingBuf.at > FEEL.INPUT_BUFFER_S) P.swingBuf = null;
    } else if (G.phase === 'rally' && !G.netFault && !G.sh.caught && !G.sh.landed) {
      const bsw = P.swingBuf.sw;
      P.swingBuf = null;
      P.swingBufHits = (P.swingBufHits || 0) + 1;
      onSwing(bsw);
    }
  }

  // --- 서브 임팩트 예약 발사 (스윙 임팩트 프레임과 동시) ---
  pumpServePend();

  // --- 셔틀 ---
  if (G.phase === 'rally') updateShuttle(dt);
  if (G.phase === 'serve' && G.match.server === 'ai' && !isOnline()) {
    G.serveDelay -= dt;
    if (G.serveDelay <= 0) aiServe();
  }

  // --- 상대 ---
  if (isOnline()) {
    updateRemoteOpponent(dt);
    /* v1.24 — 장치 수정: 게스트가 “공이 떨어졌다”고 보낸 착지 정보(peerLand)를
     *  방장이 실제로 받아 판정하도록 연결했습니다. v1.23까지는 메시지는 오지만
     *  읽는 곳이 없어, 두 화면의 시뮬레이션이 어긋나면 방장 화면에서 랠리가 끝나지 않고
     *  공만 계속 날거나 판정이 늦어졌습니다(끊김처럼 느껴지던 원인 중 하나).
     *  게스트가 본 착지점(좌우·전후 반전)을 그대로 써서 즉시 판정합니다. */
    if (G.online.role === 'host' && G.phase === 'rally' && G.online.peerLand && !G.sh.landed) {
      const pl = G.online.peerLand;
      if (now - pl.at > 0.30) {
        G.online.peerLand = null;
        G.sh.x = -pl.x; G.sh.z = -pl.z; G.sh.y = 0;
        G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 0;
        G.sh.landed = true;
        if (pl.net) G.netFault = true;
        onBallLanded();
      }
    }
  } else {
    if (!G.feeder) opponent.update(dt, {
      diff: activeDiff(),   /* v1.29.24 — 보스 diffObj 포함 실제 난이도 객체(문자열 키 'bossN' → DIFF.mid 폴백 버그 수정) */
      shuttle: G.sh,
      playerX: P.x,
      phase: G.phase,
      serverIsAI: G.phase === 'serve' && G.match.server === 'ai',
      // 내가 서브할 때 상대는 내 서브가 떨어지는 '대각' 서비스 박스 안으로 복귀합니다(v1.27.1 부호 수정)
      receiveSpot: G.phase === 'serve' && G.match.server === 'me'
        ? { x: -servicePos('me').x, z: 2.85 } : null,
      /* v1.28.80 — AI 서브 자리: 자기 서비스 코트(짝수=오른쪽/홀수=왼쪽 · 숏서비스라인 22cm 뒤)에 서서 서브 */
      serveSpot: G.phase === 'serve' && G.match.server === 'ai'
        ? { x: servicePos('ai').x, z: servicePos('ai').z } : null,
      // v1.17 — 상대의 수비 자세 판단에 내 마지막 구질을 넘깁니다
      shotKind: G.lastHit === 'me' ? G.lastShotType : null,
      /* v1.28 — 시간정지 감속(상대 0.35배) · AI 불꽃스매시 준비 · v1.28.69 스킨 패시브 구속(불 연속 스매시 / 서리 -5%) */
      slow: ((G.skill && G.skill.freezeOpp > 0) ? SKILL_SLOW : 1) * (1 - oppSlowK()),
      flame: !!(G.skill && G.skill.ai && G.skill.ai.active && G.skill.ai.active.id === 'flame_smash'),
    });
    /* v1.28.76 — 상대 발밑 접지 그림자 추적 */
    if (gym && gym.contact) gym.contact(1, opponent.x, opponent.z, 0.98 - 0.24 * Math.min(1, (opponent.jump || 0) * 1.6));
  }

  // --- 찬스존 ---
  if (G.openSpace > 0) {
    G.openSpace -= dt;
    ui.setOpenSpace(G.openSide, G.openSpace > 0);
    if (G.openSpace <= 0) ui.setOpenSpace(0, false);
  }

  // --- 착지 가이드 ---
  const guideStrength = activeDiff().guide * (1 - P.fatigue * 0.25);
  if (G.guide.on && G.phase === 'rally' && G.sh.z < 0.2 && !G.sh.landed && !G.sh.serveHold) {
    if (!G.guideLive || now - G.guideLive > 0.08) {
      G.guideLive = now;
      const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120 });
      G.guide.x = r.landX; G.guide.z = r.landZ; G.guide.t = r.t;
      G.guide.in = Math.abs(r.landX) <= COURT.SX && Math.abs(r.landZ) <= COURT.HALF_L;
    }
    const gd = Math.hypot(G.guide.x - P.x, G.guide.z - (P.z - 0.55));
    shuttleView.setLanding(G.guide.x, G.guide.z, G.guide.in, guideStrength, G.guide.t, gd);
    /* v1.28.37 — 예상 궤적 예고선: 지금 셔틀 위치 → 낙하점까지 실제 물리 경로를 은은한 점선 아크로.
     *  가이드 ON(난이도별 강도)일 때만 · 남은 비행이 짧아(보통 0.5~1.2초) 매 프레임 계산해도 가볍습니다. */
    if (guideStrength > 0.05) {
      const gp = G.guidePath || (G.guidePath = []);
      /* v1.29.24 — 얇은 노란 포물선(연속선)용으로 쒨쒨하게(0.04→0.015초 간격): 점선 사이 각진 구간을 없앱니다 */
      simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120, maxT: 2.4, path: gp, pathStep: 0.015 });
      shuttleView.setGuideArc(gp, guideStrength, G.guide.in);
    } else shuttleView.setGuideArc(null, 0);
  } else {
    shuttleView.setLanding(0, 0, true, 0);
    shuttleView.setGuideArc(null, 0);
  }

  // --- 점프 · 슬라이딩에 따른 카메라 높이(부드럽게) ---
  {
    const crouchTarget = P.slide ? 0.4 : 0;
    P.camCrouch = (P.camCrouch || 0) + (crouchTarget - (P.camCrouch || 0)) * (1 - Math.exp(-(P.slide ? 15 : 6) * dt));
  }

  // --- 몸/카메라 ---
  /* v1.28.31 — 발 속도를 실제 이동 범위(±8m/s)로 제한. 순간이동·재배치(테스트 봇 pos·스텝 모델
   *  엣지)로 한 프레임에 P.x 가 크게 뛰면 s.vx 가 200m/s대가 되어 몸통 기울기(side*0.035)가
   *  2rad 넘게 튀는 자세 붕괴가 있었습니다(3인칭 랠리 20초 관찰에서 torso.z −3.7rad 확인). */
  P.footVx = clamp((P.x - px0) / Math.max(1e-4, dt), -8, 8);
  P.footVz = clamp((P.z - pz0) / Math.max(1e-4, dt), -8, 8);
  const speedF = Math.min(1, P.speedNow / 3);
  P.bobPhase += dt * (4 + speedF * 8);
  updatePlayerBody(dt, P.speedNow);
  /* v1.28.76 — 타격 임펄스 감쇠: kick(FOV 펀치) · shake(미세 흔들림) · punch(롤/줌 잔상)가 모두 0으로 돌아갑니다.
   *  이전에는 G.punch 가 감쇠 없이 남아 첫 타격 뒤 FOV(+3°)·롤 진동이 시합 내내 굳어 있었습니다. */
  if (G.kick > 0) G.kick = G.kick < 0.002 ? 0 : G.kick * Math.pow(0.02, dt);
  if (G.shake > 0) G.shake = G.shake < 0.0004 ? 0 : G.shake * Math.pow(0.01, dt);
  if (G.punch > 0) G.punch = G.punch < 0.004 ? 0 : G.punch * Math.pow(0.004, dt);

  // --- HUD 힌트 (피로/랠리) ---
  if (G.tutorial) tutorialUpdate(dt);
  if (G.phase === 'rally' && G.rallyShots >= 1) ui.setRally(G.rallyShots);
}

/* ---------------- 카메라 ---------------- */
/* v1.15 — 매 프레임 새 객체를 만들지 않도록 재사용 버퍼 (모바일 GC 끊김 감소) */
const _camT = new THREE.Vector3();
const _lookT = new THREE.Vector3();
const _relT = new THREE.Vector3();

/* FOV 도 부드럽게 — 프레임마다 튀는 줌을 막고, 변화가 없으면 행렬 계산을 건너뜁니다 */
function applyFov(v, dt) {
  G.fovS = G.fovS == null ? v : G.fovS + (v - G.fovS) * (1 - Math.exp(-14 * dt));
  if (Math.abs((camera.fov || 0) - G.fovS) > 0.02) {
    camera.fov = G.fovS;
    camera.updateProjectionMatrix();
  }
}

function updateCamera(dt) {
  if (G.phase === 'menu' || (typeof window !== 'undefined' && window.__SR_FREECAM)) return;   // 검증용 고정 카메라
  const sh = G.sh;
  const eyeY = 1.60 + P.jy * 1.0 - (P.camCrouch || 0) - P.land * 0.015 + (P.camDip || 0);
  if (G.view === '1p') {
    const bob = Math.sin(P.bobPhase) * 0.016 * Math.min(1, P.speedNow / 3);
    const breathe = P.breathe * 0.02;
    // v1.15 — 머리 위치는 지수 스프링으로 따라갑니다: 발걸음·점프의 미세한 떨림만 걸러내고
    //  이동 반응은 그대로(시간상수 ~33ms). 큰 순간이동(서브 위치·시점 전환)은 바로 앉힙니다.
    _camT.set(P.x, eyeY - (P.restLean || 0) * 0.07 + bob + Math.sin(G.menuT * 3.4) * breathe, P.z - 0.55);
    /* v1.28.50 — 1인칭 카메라가 자리를 순간이동(서브 재배치 등)하면 시선 목표점(camLook)도 같은 만큼
     *  옮겨 시점 '방향'은 그대로 유지하고, 그 다음부터 새 구도로 부드럽게 팬합니다.
     *  예전에는 카메라만 3~4m 옮겨가고 camLook 이 옛 자리를 향한 채 8/s 로 따라와, 득점→서브
     *  재배치 때마다 첫 프레임 31°, 이어서 5.3→4.3→3.5°/f(약 0.25초) 화면이 휙 돌았습니다.
     *  posSnap: 0 없음 · 1 위치 스냅(방향 유지) · 2 초기화(구도 재설정) */
    const pvx = camera.position.x, pvy = camera.position.y, pvz = camera.position.z;
    let posSnap = 0;
    if (!G.camPosS) { G.camPosS = new THREE.Vector3().copy(_camT); posSnap = 2; }
    else if (G.camSnap || G.camPosS.distanceToSquared(_camT) > 4.0) { G.camPosS.copy(_camT); posSnap = 1; }
    else G.camPosS.lerp(_camT, 1 - Math.exp(-30 * dt));
    camera.position.copy(G.camPosS);
    const sdx = camera.position.x - pvx, sdy = camera.position.y - pvy, sdz = camera.position.z - pvz;

    /* --- 고개 들기: 높이 뜬 셔틀콕을 따라 시선(pitch)을 부드럽게 올립니다 --- */
    const ex = camera.position.x, ey = camera.position.y, ez = camera.position.z;
    const dxs = sh.x - ex, dzs = sh.z - ez;
    /* v1.28.66 — 1인칭 카메라 상하 피치 고정(사용자: "카메라가 위로 따라올리면 조작이 어려울 듯").
     *  높은 클리어·로브를 따라 고개를 들던 자동 피치 틸트, 착지점 내려다보기, 서브 숙임을 모두 제거하고
     *  수평각(yaw)만 셔틀 쪽으로 살짝 따라갑니다. 시선 피치는 항상 PITCH_1P(-0.15 rad ≈ -8.6°) 로 고정되어
     *  화면이 위아래로 흔들리지 않고 스와이프 방향 감각이 일정합니다. 높은 공은 상단 셔틀 마커(#shuttle-top)와
     *  바닥 착지 링이 알려 줍니다. */
    const PITCH_1P = -0.15;
    const pitch = PITCH_1P;
    const yaw = clamp(Math.atan2(dxs, Math.max(0.7, dzs)), -0.32, 0.32) * 0.42;
    const L = 6.0;
    const lookAt = _lookT.set(
      ex + Math.sin(yaw) * Math.cos(pitch) * L,
      ey + Math.sin(pitch) * L,
      ez + Math.cos(yaw) * Math.cos(pitch) * L
    );
    /* v1.28.76 — 1인칭에도 미세 셰이크 롤(결정론적 사인) */
    const roll = -P.vx * 0.0018 + (G.punch || 0) * 0.002 + Math.sin(G.now * 137.0 + 1.1) * (G.shake || 0) * 0.5;
    if (posSnap === 2) {
      G.camLook.copy(lookAt);                       // v1.28.50 — 초기화는 새 구도로 바로
    } else {
      /* v1.28.50 — 위치 스냅 프레임: 카메라가 옮겨간 만큼 camLook 도 같이 옮겨 시선 방향 유지 */
      if (posSnap === 1) { G.camLook.x += sdx; G.camLook.z += sdz; }
      G.camLook.x += (lookAt.x - G.camLook.x) * (1 - Math.exp(-8 * dt));
      G.camLook.z += (lookAt.z - G.camLook.z) * (1 - Math.exp(-8 * dt));
      /* 상하 각도는 고정 — camLook.y 를 항상 카메라 높이 기준 sin(PITCH_1P) 로 되돌립니다 */
      G.camLook.y = ey + Math.sin(PITCH_1P) * L;
    }
    camera.lookAt(G.camLook);
    camera.rotateZ(roll + (P.camCrouch || 0) * 0.03);
    applyFov(fov1p() + P.breathe * 2.2 + (G.kick || 0) * 8 + (G.shake || 0) * 36 + (P.slide ? 3.5 : 0)
      + Math.min(1, P.jy / 0.65) * 3.2 - Math.max(0, -(P.camDip || 0)) * 9, dt);
  } else {
    /* v1.7 — 클래식 3D 배드민턴 카메라
     *  내 등 뒤·머리 위 높이에서 네트·양쪽 코트·상대·셔틀콕 궤적이 한눈에 들어오는 구도.
     *  위치도 지수 감쇠로 따라가 이동할 때 화면이 튀지 않고, 랜덤 흔들림은 없습니다. */
    const farK = clamp((Math.abs(sh.z - P.z) - 4.5) / 6, 0, 1);
    P.farKS = (P.farKS || 0) + (farK - (P.farKS || 0)) * (1 - Math.exp(-3 * dt));
    // v1.12 — 세로 화면(390×844)에서도 코트 양 사이드라인과 코트 밖 소품(심판석·벤치)이
    //  함께 보이도록 시야를 조금 넓혔습니다(64→70°). 선수 크기는 8% 정도만 줄어듭니다.
    const CT = G.camTune || { h: 3.6, d: 6.6, pitch: -0.245, look: 10.8, fov: 70, off: -0.45 };
    const camY = CT.h + Math.min(0.3, P.fatigue * 0.25) + P.jy * 0.8 - (P.camCrouch || 0) * 0.55 - P.land * 0.02 + (P.camDip || 0) * 0.5;
    const tgtX = P.x * 0.82 + CT.off;
    const tgtZ = clamp(P.z - CT.d - (P.farKS || 0) * 0.8, -12.2, -2.3);
    const kxz = 1 - Math.exp(-9 * dt);
    const ky = 1 - Math.exp(-7 * dt);
    camera.position.x += (tgtX - camera.position.x) * kxz;
    camera.position.y += (camY - camera.position.y) * ky;
    camera.position.z += (tgtZ - camera.position.z) * kxz;

    const cx = camera.position.x, cz = camera.position.z;
    const hd3 = Math.max(2.5, Math.hypot(sh.x - cx, sh.z - cz));
    // 공이 높이 뜨면 완만하게 고개를 들되, 홈 포지션·코트가 화면에 남도록 제한
    let track3 = clamp((sh.y - 1.6) / 3.2, 0, 1);
    /* v1.26.1 — 3인칭도 같은 이유로 경계(네트 넘김·착지)에서 시선 배율이 계단처럼
     *  바뀌지 않게 smoothstep 으로 이어 줍니다. */
    track3 *= 1 - 0.30 * smoothstep(1.2, 2.4, sh.z);
    track3 *= 1 - 0.65 * (G.sh.landed || G.sh.serveHold ? 1 : 0);
    const shPitch3 = Math.atan2(sh.y - camY, hd3);
    // 시선은 '지면 쪽으로 내려다보는 각'을 유지합니다 — 높은 공에 카메라가 하늘로 솟지 않게
    let pitch3 = lerp(CT.pitch, clamp(shPitch3, -0.30, CT.pitch * 0.25), track3 * 0.6);
    // 서브 준비 중에는 내 손과 서비스 코트를 함께 보이게 살짝 더 내려다봅니다
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.pause) pitch3 = lerp(pitch3, -0.27, 0.7);
    const lookX = clamp(lerp(P.x * 0.9 + 0.05, sh.x, 0.22 * track3), -3.4, 3.4);
    const lookZ = P.z + 6.6;
    const lookAt = _lookT.set(lookX, camY + Math.tan(pitch3) * CT.look, lookZ);
    const kl = 1 - Math.exp(-8 * dt);
    G.camLook.x += (lookAt.x - G.camLook.x) * kl;
    G.camLook.y += (lookAt.y - G.camLook.y) * (1 - Math.exp(-6 * dt));
    G.camLook.z += (lookAt.z - G.camLook.z) * kl;
    camera.lookAt(G.camLook);
    camera.rotateZ((G.punch || 0) * 0.003 * Math.sin(G.now * 46));
    /* v1.28.76 — 3인칭 타격 카메라: 스매시·강타 순간의 FOV 펀치(kick)와 미세 카메라 셰이크(shake)를
     *  실제로 적용합니다. 그동안 G.kick·G.shake 는 값만 계산되고 3인칭 카메라에서는 쓰이지 않았습니다.
     *  결정론적 사인 합성(프레임 난수 없음) — 잔상은 감쇠로 0.15초 안에 잦아듭니다. */
    const shk3 = G.shake || 0;
    if (shk3 > 0.0004) {
      const ts3 = G.now;
      const jdx = Math.sin(ts3 * 91.0) * shk3 * 0.9, jdy = Math.sin(ts3 * 113.0 + 0.7) * shk3 * 1.3, jrz = Math.sin(ts3 * 137.0 + 1.1) * shk3 * 0.55;
      camera.position.x += jdx;
      camera.position.y += jdy;
      camera.rotateZ(jrz);
      G.camJit = { dx: +jdx.toFixed(4), dy: +jdy.toFixed(4), rz: +jrz.toFixed(4) };
    } else G.camJit = null;
    G.camBaseFov = CT.fov + P.breathe * 1.6 + (P.slide ? 2 : 0) + track3 * 2;
    applyFov(G.camBaseFov + (G.punch || 0) * 3 + (G.kick || 0) * 4.5, dt);
  }
  // 시점 전환 직후에는 보간 없이 바로 앉히도록 applyView 에서 카메라를 재설정합니다
  G.camSnap = false;                                  // v1.28.50 — 스냅 요청은 이 프레임에서 소비
  if (G.camOrbit) {
    const o = G.camOrbit;
    const a = o.a || 0;
    const d0 = o.d || 3.2;
    let d = d0;
    const h = o.h == null ? 1.2 : o.h;
    let lookY = o.lookY == null ? 1.0 : o.lookY;
    let fovEff = o.fov || 40;
    /* v1.28.70 — maxZ: 세리머니 카메라가 네트(z=0) 너머로 넘어가 네트에 가리지 않게 내 진영 안으로 제한.
     *  keepTop: 거리가 줄어도 라켓 정점이 프레임 밖으로 나가지 않게 시선을 올리고 화각을 넓힘(선수 상반신도 함께 남김) */
    if (o.maxZ != null) {
      const cz0 = P.z + Math.cos(a) * d;
      if (cz0 > o.maxZ) {
        d = Math.max(1.35, (o.maxZ - P.z) / Math.max(0.25, Math.cos(a)));
        if (o.keepTop) {
          const k = d0 - d;
          lookY += k * Math.tan(fovEff * Math.PI / 360) * 0.80;
          fovEff = Math.min(80, fovEff + k * 10);
        }
      }
    }
    /* v1.28.76 — 검증용 오빗 기준점(tx·tz): VRM 몸 쏠림(체중 이동) 컷을 캐릭터 중심으로 잡을 때 사용. 평소엔 P 그대로 */
    const ox = o.tx != null ? o.tx : P.x, oz = o.tz != null ? o.tz : P.z;
    camera.position.set(ox + Math.sin(a) * d, h, oz + Math.cos(a) * d);
    camera.lookAt(ox, lookY, oz);
    camera.fov = fovEff;
    camera.updateProjectionMatrix();
  }
  camera.updateMatrixWorld();
  updateShuttleIndicator();
}

/* 셔틀콕이 화면 밖으로 나가면 화면 가장자리에 방향 화살표 + 거리(m)를,
   착지 지점이 시야 밖이면 착지 인디케이터를 띄웁니다 (1인칭 높은 공 대응) */
const _spv = new THREE.Vector3();
const _lpv = new THREE.Vector3();
let _siEl = null, _siAlt = null, _siArrow = null;
let _liEl = null, _liAlt = null, _liArrow = null;
/* v1.28.66 — 상단 셔틀 위치 마커(높은 클리어·로브가 화면 위로 벗어날 때) */
let _stEl = null, _stH = null, _stD = null;
let _stShow = false;

/* NDC → 화면 가장자리 위치·바깥 방향 각도 */
function edgePlace(ndc, mBIn, out, mXIn) {
  const w = window.innerWidth, h = window.innerHeight;
  const px = ((ndc.x + 1) / 2) * w;
  const py = ((1 - ndc.y) / 2) * h;
  const mX = mXIn || 38, mT = 84, mB = mBIn || 214;   // 아래쪽은 점프 버튼·조이스틱을 피해 띄웁니다 (mXIn: 칩 너비가 큰 인디케이터용 좌우 여백)
  const cx = clamp(px, mX, Math.max(mX, w - mX));
  const cy = clamp(py, mT, Math.max(mT, h - mB));
  let ang;
  if (Math.abs(px - cx) > 0.5 || Math.abs(py - cy) > 0.5) ang = Math.atan2(py - cy, px - cx);
  else ang = Math.atan2(py - h / 2, px - w / 2);   // 아주 가까이 벗어난 경우 화면 중심 기준
  const o = out || { x: 0, y: 0, deg: 0 };
  o.x = cx; o.y = cy; o.deg = (ang * 180) / Math.PI + 90;  // ▲(위) 기준 회전
  return o;
}

/* v1.27.1 — 매 프레임 새 객체·불필요한 classList 변경을 피하는 재사용 버퍼 */
const _siN = { x: 0, y: 0 };
const _siP = { x: 0, y: 0, deg: 0 };
const _siShow = { on: false, land: false };
function updateShuttleIndicator() {
  if (!_siEl) {
    _siEl = document.getElementById('shuttle-ind');
    _siAlt = document.getElementById('si-alt');
    _siArrow = document.getElementById('si-arrow');
    _stEl = document.getElementById('shuttle-top');
    _stH = document.getElementById('st-height');
    _stD = document.getElementById('st-dist');
    if (!_siEl) return;
  }
  const setSi = (on) => { if (_siShow.on !== on) { _siShow.on = on; _siEl.classList.toggle('show', on); } };
  const setLi = (on) => { if (_liEl && _siShow.land !== on) { _siShow.land = on; _liEl.classList.toggle('show', on); } };
  const setSt = (on) => { if (_stEl && _stShow !== on) { _stShow = on; _stEl.classList.toggle('show', on); } };
  const active = G.phase === 'rally' || G.phase === 'serve';
  if (!active || G.pause || G.camOrbit) {
    setSi(false); setLi(false); setSt(false);
    return;
  }

  // --- 셔틀콕 인디케이터 ---
  _spv.set(G.sh.x, G.sh.y, G.sh.z).project(camera);
  const visible = _spv.z < 1 && Math.abs(_spv.x) < 0.9 && Math.abs(_spv.y) < 0.86 && !G.sh.landed;
  /* v1.28.66 — 화면 위쪽으로 벗어남(높은 클리어·로브): 상단 마커에 ↓ 화살표 + 높이/거리 표시 */
  const aboveTop = _spv.z < 1 && _spv.y >= 0.86 && !G.sh.landed;
  setSt(aboveTop);
  if (aboveTop && _stEl) {
    const wpx = window.innerWidth;
    const pxS = ((_spv.x + 1) / 2) * wpx;
    const lxT = clamp(pxS, 76, Math.max(76, wpx - 76)).toFixed(1) + 'px';   // 마커 폭(~140px) 절반만큼 안쪽으로 — 좌우에서 잘리지 않게
    if (_stEl.style.left !== lxT) _stEl.style.left = lxT;
    const htTx = G.sh.y.toFixed(1) + 'm';
    if (_stH && _stH.textContent !== htTx) _stH.textContent = htTx;
    const distS = Math.hypot(G.sh.x - camera.position.x, G.sh.y - camera.position.y, G.sh.z - camera.position.z);
    const dtTx = distS.toFixed(1) + 'm';
    if (_stD && _stD.textContent !== dtTx) _stD.textContent = dtTx;
  }
  if (!visible && !aboveTop) {
    _siN.x = _spv.z > 1 ? -_spv.x : _spv.x; _siN.y = _spv.z > 1 ? -_spv.y : _spv.y;
    if (_spv.z > 1) _siN.y = Math.max(_siN.y, 0.95);   // 등 뒤로 간 공은 위쪽 화살표로
    const p = edgePlace(_siN, 0, _siP);
    const lx = p.x.toFixed(1) + 'px', ly = p.y.toFixed(1) + 'px';
    if (_siEl.style.left !== lx) _siEl.style.left = lx;
    if (_siEl.style.top !== ly) _siEl.style.top = ly;
    if (_siArrow) { const tr = 'rotate(' + p.deg.toFixed(0) + 'deg)'; if (_siArrow.style.transform !== tr) _siArrow.style.transform = tr; }
    const dist = Math.hypot(G.sh.x - camera.position.x, G.sh.y - camera.position.y, G.sh.z - camera.position.z);
    /* v1.26.1 — 같은 값을 매 프레임 다시 쓰지 않게(레이아웃·리페인트 스래싱 방지) */
    if (_siAlt) { const tx = dist.toFixed(1) + 'm'; if (_siAlt.textContent !== tx) _siAlt.textContent = tx; }
    setSi(true);
  } else {
    setSi(false);
  }

  /* v1.29.24 — 아웃 예상/착지 가장자리 칩(#land-ind) 완전 제거: DOM 자체를 없애고 여기서는 아무것도 표시하지 않습니다. */
  setLi(false);

}

/* ---------------- 트레일 ---------------- */
const _hp = new THREE.Vector3();
function updateTrail(dt) {
  if (G.phase === 'menu' || G.pause) return;
  // 1인칭 라켓 헤드 궤적
  if (G.view === '1p') {
    if (rig.justSwung) { trail.reset(); rig.justSwung = false; }
    rig.headWorld(_hp);
    trail.push(_hp, G.now, 1);
    trail.update(G.now);
  } else {
    /* v1.28.57 — 3인칭에서도 스윙 중 라켓 헤드 궤적을 리본으로 */
    const sw = playerBody.swingState;
    if (sw && playerBody.racketHead) {
      playerBody.racketHead.getWorldPosition(_hp);
      trail3.push(_hp, G.now, 1);
    }
    trail.update(G.now);
    trail3.update(G.now);
  }
}

/* ---------------- 화면 플래시 ---------------- */
let flashEl = null, flashT = 0;
function screenFlash(color, strength) {
  if (!flashEl) {
    flashEl = document.createElement('div');
    flashEl.id = 'hitflash';
    flashEl.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:12;opacity:0;transition:opacity .09s ease-out;';
    document.getElementById('app').appendChild(flashEl);
  }
  flashEl.style.background = 'radial-gradient(circle at 50% 42%, ' + color + ' 0%, rgba(0,0,0,0) 62%)';
  flashEl.style.opacity = String(Math.min(0.5, strength || 0.4));
  clearTimeout(flashEl._t);
  flashEl._t = setTimeout(() => { flashEl.style.opacity = '0'; }, 60);
}

/* ---------------- HUD 액션 ---------------- */
document.getElementById('btn-pause').addEventListener('click', () => setPause(true));
const vb = document.getElementById('view-btn');
if (vb) vb.addEventListener('click', toggleView);

window.addEventListener('keydown', (e) => {
  const t = e.target;
  if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;
  if (e.key === 'p' || e.key === 'Escape') {
    /* v1.29.24 — 모달이 열려 있으면 Escape 는 모달 레이어(ModalA11y)가 먼저 처리(강제 튜토리얼 잠금 유지) */
    if (e.__csModalEsc || e.defaultPrevented) return;
    if (e.key === 'Escape') { const top = _topModalId(); if (G.phase !== 'menu' && (!top || top === 'pause')) setPause(!G.pause); }
    else if (G.phase !== 'menu') setPause(!G.pause);
  }
  if (e.key === 'v') toggleView();
});

/* ---------------- 피버 · 시그니처 기술 ---------------- */
function feverTap() {
  if (G.phase !== 'rally' && G.phase !== 'serve') return;
  if (G.fever < 100 || G.feverArmed) return;
  G.feverArmed = true;
  ui.setFever(1, true, true);
  ui.callout('FEVER READY', 'good small', 950);
  ui.hint('이제 스매시를 내리치면 피버 점프 스매시!', 2600);
  sfx.combo(2);
}

function techTap() {
  if (G.phase !== 'rally') return;
  const t = equippedTech();
  if ((save.tech.unlocked || []).indexOf(t.id) < 0) return;
  if (G.techCd > 0 && !G.techArmed) {
    ui.callout('재사용 대기 ' + Math.ceil(G.techCd) + 's', 'late small', 700);
    return;
  }
  G.techArmed = G.techArmed === t.id ? null : t.id;
  ui.setTech(t, save.tech.unlocked, G.techArmed, G.techCd);
  if (G.techArmed) { ui.callout(t.name + ' 장전!', 'tech small', 900); sfx.ui(); }
}

/* ---------------- 액티브 스킬 시스템 (v1.28) ----------------
 *  · 버튼을 누르면 즉시 발동이 아니라 시전 시간(0.45~0.55초) 동안 기를 모읍니다(충전 오라 + 시전 게이지).
 *    시전 중에도 이동·스윙은 그대로 가능하고, 시전이 끝나면 실제 스킬 효과가 발동합니다.
 *  · 1:1 온라인: 시전 시작(cast) → 발동(active) 패킷을 상대에게 보내 상대 화면에도 충전 오라·시전 게이지·
 *    발동 배너·시간정지 감속이 공정하게 반영됩니다.
 *  · 싱글 AI: 초보는 사용 안 함 · 중수=불꽃스매시 · 고수=철벽수비 · 선수=시간정지
 */
const SKILL_COLOR = { gale_step: '#1fa88c', flame_smash: '#e0562f', iron_defense: '#d99b1a', time_freeze: '#5f6dff' };
const SKILL_CHARGE_COLOR = '#ffd166';
const AI_SKILLS = { mid: { id: 'flame_smash', lv: 2 }, pro: { id: 'iron_defense', lv: 3 }, elite: { id: 'time_freeze', lv: 4 } };

function freshSkillState() {
  const eq = equippedSkill();
  const lv = Math.max(1, skillLevel(eq.id));
  const st = {
    id: eq.id, lv,
    cd: 0, cdMax: eq.cd(lv),
    cast: null, active: null,
    freezeOpp: 0, freezeShuttle: 0, slowMe: 0,
    castSeq: 0,
    remote: null, remoteActive: null, remoteLast: { n: 0, phase: '' },
    ai: null, fxT: 0, trailT: 0, trailT2: 0, trailT3: 0,
  };
  if (!isOnline() && !G.training) {
    const cfg = AI_SKILLS[activeDiff().key];
    if (cfg) st.ai = { id: cfg.id, lv: cfg.lv, cd: 6 + Math.random() * 3, cast: null, active: null, uses: 0 };
  }
  return st;
}

function skillTap() {
  if (G.pause) return false;
  const sk = G.skill;
  if (!sk) return false;
  if (G.phase !== 'rally') {
    if (G.phase === 'serve') ui.callout('랠리 중에 사용할 수 있어요', 'late small', 700);
    return false;
  }
  if (sk.cast) return false;
  const eq = equippedSkill();
  const lv = Math.max(1, skillLevel(eq.id));
  if (lv < 1) return false;
  if (sk.cd > 0) { ui.callout('재사용 대기 ' + Math.ceil(sk.cd) + 's', 'late small', 700); return false; }
  sk.id = eq.id; sk.lv = lv; sk.cdMax = eq.cd(lv);
  const dur = eq.cast || 0.5;
  sk.cast = { id: eq.id, lv, t: 0, dur };
  sk.castSeq += 1;
  ui.callout(eq.icon + ' ' + eq.name + ' 시전!', 'tech small', 700);
  sfx.skill(eq.id, 'cast');
  if (isOnline()) online.sendSkill({ n: sk.castSeq, id: eq.id, lv, phase: 'cast', cast: dur, dur: eq.dur(lv) });
  updateSkillFx(0);
  updateSkillHud();
  return true;
}

function finishSkillCast() {
  const sk = G.skill;
  if (!sk || !sk.cast) return null;
  const c = sk.cast;
  const def = skillDef(c.id);
  sk.cast = null;
  if (!def) return null;
  const lv = clamp(c.lv | 0, 1, SKILL_MAX);
  const dur = def.dur(lv);
  sk.cdMax = def.cd(lv);
  sk.cd = sk.cdMax;
  sk.active = { id: c.id, lv, t: dur, dur };
  sk.fxT = 0; sk.trailT = 0;
  if (c.id === 'time_freeze') {
    if (!isOnline()) sk.freezeOpp = Math.max(sk.freezeOpp, dur);
    sk.freezeShuttle = Math.max(sk.freezeShuttle, dur);
  }
  if (G.matchStats) G.matchStats.skillUses = (G.matchStats.skillUses || 0) + 1;
  ui.callout(def.icon + ' ' + def.name + ' 발동!', 'perfect', 950);
  sfx.skill(c.id, 'active');
  screenFlash(def.flash, 0.3);
  if (c.id === 'flame_smash' || c.id === 'iron_defense') {
    fx.smash(new THREE.Vector3(P.x, 1.25, P.z + 0.2), c.id === 'flame_smash' ? 'fire' : 'goldbolt', 1.0,
      new THREE.Vector3(0, 0.35, 1), { evo: G.evo || 0, style: 'arc' });
  } else if (c.id === 'gale_step') {
    fx.dust(_dustV.set(P.x, 0.05, P.z), '#9ffff0', 16);
  } else if (c.id === 'time_freeze') {
    fx.smash(new THREE.Vector3(P.x, 1.15, P.z + 0.2), 'ice', 0.9, new THREE.Vector3(0, 0.2, 1), { evo: 0, style: 'ring' });
  }
  if (isOnline()) {
    const seq = sk.castSeq;
    online.sendSkill({ n: seq, id: c.id, lv, phase: 'active', cast: def.cast, dur });
    /* 브로드캐스트 유실 대비 0.4초 뒤 한 번 더 — 상대는 같은 n·phase 중복을 무시합니다 */
    const skRef = sk;
    after(0.4, () => {
      if (isOnline() && G.skill === skRef && skRef.castSeq === seq && G.phase !== 'over') {
        online.sendSkill({ n: seq, id: c.id, lv, phase: 'active', cast: def.cast, dur });
      }
    });
  }
  return def;
}

/* 온라인 상대의 스킬 패킷 수신 */
function applyPeerSkill(s) {
  if (!isOnline() || !G.skill || !s) return;
  const def = skillDef(s.id);
  if (!def) return;
  if (G.phase === 'over' || G.phase === 'menu') return;
  const sk = G.skill;
  const lv = clamp(s.lv | 0, 1, SKILL_MAX);
  const n = s.n | 0;
  const last = sk.remoteLast || (sk.remoteLast = { n: 0, phase: '' });
  if (n && n < last.n) return;
  if (n && n === last.n && last.phase === s.phase) return;
  if (n && n === last.n && last.phase === 'active' && s.phase === 'cast') return;
  if (n) { last.n = Math.max(last.n, n); last.phase = s.phase; }
  if (s.phase === 'cast') {
    const cast = clamp(s.cast || def.cast, 0.2, 1.6);
    sk.remote = { n, id: s.id, lv, t: 0, dur: cast };
    ui.callout('상대 ' + def.icon + ' ' + def.name + ' 시전!', 'late small', 850);
    sfx.skill(s.id, 'castRemote');
    return;
  }
  sk.remote = null;
  const dur = clamp(s.dur || def.dur(lv), 0.4, 12);
  sk.remoteActive = { n, id: s.id, lv, t: dur, dur };
  if (s.id === 'time_freeze') {
    sk.slowMe = Math.max(sk.slowMe, dur);
    sk.freezeShuttle = Math.max(sk.freezeShuttle, dur);
    screenFlash(def.flash, 0.28);
  }
  ui.callout('상대 ' + def.icon + ' ' + def.name + '!', 'late', 1000);
  sfx.skill(s.id, 'activeRemote');
}

function updateAiSkill(dt) {
  const sk = G.skill;
  if (!sk) return;
  const ai = sk.ai;
  if (!ai) return;
  const def = skillDef(ai.id);
  if (!def) return;
  if (G.phase === 'over' || G.phase === 'menu') return;
  if (ai.cd > 0) ai.cd = Math.max(0, ai.cd - dt);
  if (ai.cast) {
    if (G.phase === 'rally') {
      ai.cast.t += dt;
      if (ai.cast.t >= ai.cast.dur) {
        ai.cast = null;
        const dur = def.dur(ai.lv);
        ai.active = { id: ai.id, lv: ai.lv, t: dur, dur };
        ai.cd = def.cd(ai.lv);
        ai.uses = (ai.uses || 0) + 1;
        if (ai.id === 'time_freeze') {
          sk.slowMe = Math.max(sk.slowMe, dur);
          sk.freezeShuttle = Math.max(sk.freezeShuttle, dur);
          screenFlash(def.flash, 0.26);
        }
        if (ai.id === 'iron_defense' && opponent) {
          opponent.willMiss = false; opponent.skipBall = false;
          if (opponent.predicted && G.sh && !G.sh.landed) {
            const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120 });
            opponent.predicted.x = r.landX; opponent.predicted.z = r.landZ;
          }
        }
        ui.callout('상대 ' + def.icon + ' ' + def.name + ' 발동!', 'late', 950);
        sfx.skill(ai.id, 'activeRemote');
      }
    } else if (G.phase !== 'serve') {
      ai.cast = null;
    }
    return;
  }
  if (ai.active) {
    ai.active.t -= dt;
    if (ai.active.t <= 0) ai.active = null;
    return;
  }
  if (ai.cd <= 0 && G.phase === 'rally' && G.lastHit === 'me' && (G.rallyShots || 0) >= 1) {
    const rate = ai.id === 'iron_defense' ? 2.6 : 1.5;
    if (Math.random() < Math.min(1, dt * rate)) {
      ai.cast = { id: ai.id, lv: ai.lv, t: 0, dur: def.cast };
      ui.callout('상대 ' + def.icon + ' ' + def.name + ' 시전!', 'late small', 800);
      sfx.skill(ai.id, 'castRemote');
    }
  }
}

/* 철벽수비: 떨어질 자리로 자동으로 발을 뻗어 이동 (기존 풋워크 스텝 모델을 그대로 타므로 자세가 유지됩니다) */
function ironMoveDir() {
  const sk = G.skill;
  if (!sk || !sk.active || sk.active.id !== 'iron_defense') return null;
  if (G.phase !== 'rally' || G.lastHit !== 'ai' || !G.sh || G.sh.landed || G.sh.serveHold) return null;
  const s = G.sh;
  if (s.z > 0.35 || s.vz > -0.4 || s.y > 3.4) return null;
  const now = G.now;
  let L = G.ironLand;
  if (!L || L.hitAt !== G.lastHitAt || now - L.at > 0.05) {
    const r = simulate({ x: s.x, y: s.y, z: s.z }, s, { dt: 1 / 120 });
    L = G.ironLand = { x: r.landX, z: r.landZ, t: r.t, at: now, hitAt: G.lastHitAt };
  }
  const b = courtBounds();
  const tx = clamp(L.x, b.minX, b.maxX), tz = clamp(L.z, b.minZ, b.maxZ);
  const dx = tx - P.x, dz = tz - P.z;
  const d = Math.hypot(dx, dz);
  if (d < 0.14) return null;
  return { x: dx / d, z: dz / d };
}

function updateIronDefense() {
  const sk = G.skill;
  if (!sk || !sk.active || sk.active.id !== 'iron_defense') return;
  if (G.phase !== 'rally' || G.lastHit !== 'ai' || !G.sh || G.sh.landed || G.sh.serveHold) return;
  const s = G.sh;
  if (s.z > 0.22 || s.y < 0.26 || s.y > 3.2) return;   // 내 코트 쪽으로 들어온 공만
  if (P.pending || P.swingCool > 0) return;
  const hd = Math.hypot(s.x - P.x, s.z - P.z);
  if (hd > racketReach() + 1.1) return;
  const contact = findContact(REACH.buffer + 0.14);
  if (!contact) return;
  const type = contact.y >= 1.5 ? 'clear' : 'lift';
  const ironHitAt = Math.max(0.05, contact.t);
  P.pending = {
    type, quality: 'good', aim: 0, power: 0.78,
    at: G.now + ironHitAt, contactY: contact.y,
    tech: null, jump: 0, air: false, iron: true, badge: false,
  };
  P.swingCool = 0.24;
  rig.swing(POSE_OF[type] || type, {});
  playerBody.swing(type, { impactAt: ironHitAt });
  if (isOnline()) online.sendSwing(type);
  G.sh.target = null;
  G.matchStats.ironSaves = (G.matchStats.ironSaves || 0) + 1;
  G.matchStats.skillUses = (G.matchStats.skillUses || 0) + 1;
  ui.callout('🛡️ 철벽수비!', 'good small', 650);
  sfx.skill('iron_defense', 'block');
}

const _fxAuraV = new THREE.Vector3();   // v1.28.19 — 스킬 오라 좌표 재사용 버퍼(GC 방지)
function updateSkillFx(dt) {
  const sk = G.skill;
  if (!sk || G.phase === 'over') { skillAuraMe.hide(); skillAuraOpp.hide(); ui.setVignette('freeze', 0); return; }
  const t = G.now;
  /* --- 3D 오라: 시전 중 = 금빛 충전 고리 / 발동 중 = 스킬 색 오라 --- */
  if (sk.cast) {
    skillAuraMe.set(P.x, P.z, SKILL_CHARGE_COLOR, 'charge', Math.min(1, sk.cast.t / sk.cast.dur), t);
  } else if (sk.active) {
    skillAuraMe.set(P.x, P.z, SKILL_COLOR[sk.active.id] || '#ffffff', 'active', 1, t);
  } else {
    skillAuraMe.hide();
  }
  const ai = sk.ai;
  if (isOnline()) {
    if (sk.remote) skillAuraOpp.set(opponent.x, opponent.z, SKILL_CHARGE_COLOR, 'charge', Math.min(1, sk.remote.t / sk.remote.dur), t);
    else if (sk.remoteActive) skillAuraOpp.set(opponent.x, opponent.z, SKILL_COLOR[sk.remoteActive.id] || '#ffffff', 'active', 1, t);
    else skillAuraOpp.hide();
  } else if (ai) {
    if (ai.cast) skillAuraOpp.set(opponent.x, opponent.z, SKILL_CHARGE_COLOR, 'charge', Math.min(1, ai.cast.t / ai.cast.dur), t);
    else if (ai.active) skillAuraOpp.set(opponent.x, opponent.z, SKILL_COLOR[ai.active.id] || '#ffffff', 'active', 1, t);
    else skillAuraOpp.hide();
  } else {
    skillAuraOpp.hide();
  }
  /* --- 주기적 파티클 --- */
  /* v1.28.19 — 스킬 지속 중 매 틱(0.07s)마다 Vector3 를 새로 만들던 GC 부담 제거:
   *  재사용 버퍼(_fxAuraV) 하나를 좌표만 바꿔 씁니다(fx.aura 는 값을 복사). */
  sk.fxT = (sk.fxT || 0) - dt;
  const burst = sk.fxT <= 0;
  if (burst) sk.fxT = 0.07;
  if (burst && G.phase !== 'menu') {
    if (sk.cast) fx.aura(_fxAuraV.set(P.x, 0.9, P.z), SKILL_CHARGE_COLOR, 0.75);
    if (isOnline() && sk.remote) fx.aura(_fxAuraV.set(opponent.x, 0.9, opponent.z), SKILL_CHARGE_COLOR, 0.7);
    if (!isOnline() && ai && ai.cast) fx.aura(_fxAuraV.set(opponent.x, 0.9, opponent.z), SKILL_CHARGE_COLOR, 0.7);
    if (sk.active) {
      if (sk.active.id === 'flame_smash') fx.aura(_fxAuraV.set(P.x, 1.35, P.z + 0.25), '#ff8a2f', 0.9);
      else if (sk.active.id === 'iron_defense') fx.aura(_fxAuraV.set(P.x, 1.1, P.z), '#ffd24a', 0.85);
      else if (sk.active.id === 'time_freeze') fx.aura(_fxAuraV.set(P.x, 1.2, P.z), '#8f9bff', 0.8);
    }
    if (sk.remoteActive) {
      const col = SKILL_COLOR[sk.remoteActive.id] || '#ffffff';
      fx.aura(_fxAuraV.set(opponent.x, 1.25, opponent.z), col, 0.8);
    }
    if (!isOnline() && ai && ai.active) {
      const col = SKILL_COLOR[ai.active.id] || '#ffffff';
      fx.aura(_fxAuraV.set(opponent.x, 1.25, opponent.z), col, 0.8);
    }
  }
  /* --- 질풍스텝: 발밑 바람 잔상 --- */
  if (sk.active && sk.active.id === 'gale_step' && G.phase === 'rally') {
    sk.trailT = (sk.trailT || 0) - dt;
    if (sk.trailT <= 0) {
      sk.trailT = 0.07;
      speedTrail.spawn(P.x, P.z, P.vx || 0, P.vz || 0, 0.9, 0x45e0b0);
    }
  }
  /* --- 불꽃스매시 타구 불꽃 궤적 --- */
  if (G.shFx === 'flame' && G.phase === 'rally' && !G.sh.landed) {
    sk.trailT2 = (sk.trailT2 || 0) - dt;
    if (sk.trailT2 <= 0) {
      sk.trailT2 = 0.035;
      _fxAuraV.set(G.sh.x, G.sh.y, G.sh.z);
      fx.aura(_fxAuraV, '#ff8a2f', 0.95);
      fx.aura(_fxAuraV, '#ffd24a', 0.65);
    }
  }
  /* --- 시간정지: 셔틀콕 잔상 파티클 --- */
  if (sk.freezeShuttle > 0 && G.phase === 'rally' && !G.sh.landed) {
    sk.trailT3 = (sk.trailT3 || 0) - dt;
    if (sk.trailT3 <= 0) {
      sk.trailT3 = 0.055;
      fx.aura(_fxAuraV.set(G.sh.x, G.sh.y, G.sh.z), '#8f9bff', 0.85);
    }
  }
  /* --- 시간정지 푸른/보라 시계 비네트 --- */
  const frz = Math.max(sk.freezeShuttle || 0, sk.slowMe || 0, sk.freezeOpp || 0);
  ui.setVignette('freeze', frz > 0 ? Math.min(1, 0.35 + Math.min(1, frz) * 0.45) : 0);
}

function updateSkillHud() {
  const sk = G.skill;
  if (!sk) { ui.setSkillCast(null); return; }
  const eq = equippedSkill();
  const lv = Math.max(1, skillLevel(eq.id));
  const def = skillDef(eq.id) || eq;
  const maxCd = sk.cdMax || def.cd(lv);
  let mode = 'ready', fill = 100, cdText = '', ready = true;
  if (sk.cast) {
    mode = 'cast'; ready = false;
    fill = Math.round(Math.min(1, sk.cast.t / sk.cast.dur) * 100);
  } else if (sk.active) {
    mode = 'active'; ready = false;
    fill = Math.round(Math.max(0, Math.min(1, sk.active.t / sk.active.dur)) * 100);
  } else if (sk.cd > 0) {
    mode = 'cool'; ready = false;
    cdText = String(Math.ceil(sk.cd));
    fill = Math.round(Math.max(0, Math.min(1, 1 - sk.cd / Math.max(0.01, maxCd))) * 100);
  }
  ui.setSkill({ id: eq.id, name: eq.name, icon: eq.icon, color: SKILL_COLOR[eq.id] || '#e0562f',
    mode, cd: sk.cd, cdText, fillPct: fill, ready });
  if (sk.cast) {
    ui.setSkillCast({ on: true, remote: false, icon: def.icon, frac: Math.min(1, sk.cast.t / sk.cast.dur), text: def.name + ' 시전 중...' });
  } else if (sk.remote) {
    const rd = skillDef(sk.remote.id) || {};
    ui.setSkillCast({ on: true, remote: true, icon: rd.icon || '⏳', frac: Math.min(1, sk.remote.t / sk.remote.dur), text: '상대 ' + (rd.name || '스킬') + ' 시전 중...' });
  } else if (!isOnline() && sk.ai && sk.ai.cast) {
    const ad = skillDef(sk.ai.cast.id) || {};
    ui.setSkillCast({ on: true, remote: true, icon: ad.icon || '⏳', frac: Math.min(1, sk.ai.cast.t / sk.ai.cast.dur), text: '상대 ' + (ad.name || '스킬') + ' 시전 중...' });
  } else {
    ui.setSkillCast(null);
  }
}

function updateSkills(dt) {
  const sk = G.skill;
  if (!sk) { ui.setSkillCast(null); return; }
  if (sk.cd > 0) sk.cd = Math.max(0, sk.cd - dt);
  if (sk.cast) {
    if (G.phase === 'rally') {
      sk.cast.t += dt;
      if (sk.cast.t >= sk.cast.dur) finishSkillCast();
    } else if (G.phase !== 'serve') {
      sk.cast = null;          // 랠리가 끝나면 시전 취소(쿨타임 소모 없음)
    }
  }
  if (sk.active) {
    sk.active.t -= dt;
    if (sk.active.t <= 0) sk.active = null;
  }
  if (sk.freezeOpp > 0) sk.freezeOpp = Math.max(0, sk.freezeOpp - dt);
  if (sk.freezeShuttle > 0) sk.freezeShuttle = Math.max(0, sk.freezeShuttle - dt);
  if (sk.slowMe > 0) sk.slowMe = Math.max(0, sk.slowMe - dt);
  if (sk.remote) {
    sk.remote.t += dt;
    if (sk.remote.t >= sk.remote.dur + 0.8) sk.remote = null;
  }
  if (sk.remoteActive) {
    sk.remoteActive.t -= dt;
    if (sk.remoteActive.t <= 0) sk.remoteActive = null;
  }
  updateAiSkill(dt);
  if (G.phase === 'rally' && sk.active && sk.active.id === 'iron_defense') updateIronDefense();
  updateSkillFx(dt);
  updateSkillHud();
}

function skillDebugState() {
  const sk = G.skill || {};
  const skEl = document.getElementById('skill-btn');
  const castEl = document.getElementById('skill-cast');
  const vg = document.getElementById('skill-vignette');
  return {
    id: sk.id || null, lv: sk.lv || 0, cd: +(sk.cd || 0).toFixed(2), cdMax: +(sk.cdMax || 0).toFixed(2),
    cast: sk.cast ? { id: sk.cast.id, t: +sk.cast.t.toFixed(3), dur: sk.cast.dur, frac: +(sk.cast.t / sk.cast.dur).toFixed(2) } : null,
    active: sk.active ? { id: sk.active.id, lv: sk.active.lv, t: +sk.active.t.toFixed(2), dur: sk.active.dur } : null,
    freezeOpp: +(sk.freezeOpp || 0).toFixed(2), freezeShuttle: +(sk.freezeShuttle || 0).toFixed(2), slowMe: +(sk.slowMe || 0).toFixed(2),
    remote: sk.remote ? { id: sk.remote.id, t: +sk.remote.t.toFixed(2), dur: sk.remote.dur, frac: +Math.min(1, sk.remote.t / sk.remote.dur).toFixed(2) } : null,
    remoteActive: sk.remoteActive ? { id: sk.remoteActive.id, t: +sk.remoteActive.t.toFixed(2), dur: sk.remoteActive.dur } : null,
    ai: sk.ai ? { id: sk.ai.id, lv: sk.ai.lv, cd: +(sk.ai.cd || 0).toFixed(2),
      cast: sk.ai.cast ? { t: +sk.ai.cast.t.toFixed(2), dur: sk.ai.cast.dur } : null,
      active: sk.ai.active ? { id: sk.ai.active.id, t: +sk.ai.active.t.toFixed(2) } : null, uses: sk.ai.uses || 0 } : null,
    auraMe: skillAuraMe.group.visible, auraOpp: skillAuraOpp.group.visible,
    auraMeColor: skillAuraMe.group.visible ? '#' + skillAuraMe.ground.material.color.getHexString() : null,
    auraOppColor: skillAuraOpp.group.visible ? '#' + skillAuraOpp.ground.material.color.getHexString() : null,
    auraMeMode: skillAuraMe.mode, auraOppMode: skillAuraOpp.mode,
    shFx: G.shFx || '', flameUsed: G.matchStats ? (G.matchStats.flame || 0) : 0,
    ironSaves: G.matchStats ? (G.matchStats.ironSaves || 0) : 0,
    skillUses: G.matchStats ? (G.matchStats.skillUses || 0) : 0,
    lastFlameK: G.lastFlameK || 0,
    castBar: !!(castEl && !castEl.classList.contains('hidden')),
    castBarText: (document.getElementById('skill-cast-txt') || {}).textContent || '',
    castBarRemote: !!(castEl && castEl.classList.contains('remote')),
    vignette: +(parseFloat(vg && vg.style.opacity) || 0).toFixed(2),
    btnClass: skEl ? skEl.className : '',
    btnCd: (document.getElementById('skill-cd') || {}).textContent || '',
    sp: save.skills ? save.skills.sp : 0,
    shards: save.skills && save.skills.shards ? Object.assign({}, save.skills.shards) : {},
    level: save.profile.level || 1,
    equipped: save.skills ? save.skills.equipped : '',
    lvMap: save.skills ? Object.assign({}, save.skills.lv) : {},
    coins: save.coins || 0,
  };
}

/* ---------------- v1.28.19 — 훈련장 6구질 3D 발사기 ----------------
 *  · 코트 반대편 피딩 머신이 고른 구질(드롭/스매시/언더/헤어핀/드라이브/푸시)만 반복 발사
 *  · 연속 성공할수록 구속·발사 속도가 단계적으로 상승 (최대 speedLv 8) — 놓치면 콤보·속도 리셋
 *  · 성공할 때마다 코인 즉시 적립 (+ PERFECT 타깃 링 정타 보너스 · 3/5/10 콤보 보너스)
 *  · 목숨 3개 — 0이 되면 결과 화면 (성공 수 · 최다 콤보 · 최고 속도 · 획득 코인) */
function startFeeder(key) {
  const shot = feederShot(key);
  if (onboard) return { ok: false, reason: 'onboard' };   /* v1.29.24 — 첫 온보딩 중 우회 차단 */
  if (G.training) return { ok: false, reason: 'busy' };
  const t = {
    key: 'feeder:' + shot.key, shot, feeder: true, aiDiff: 'rookie', name: shot.name + ' 발사기',
    lives: FEEDER.lives, success: 0, combo: 0, bestCombo: 0, coin: 0, exp: 0,
    speedLv: 0, speedMult: 1, paid: false, maxSpeed: 0, lastSpeed: 0, lastGain: 0, launches: 0,
    t0: performance.now ? performance.now() : Date.now(), done: false,
  };
  ui.showTrainEnd(false);
  ui.showFeederEnd(false);
  startMatch(null, null, t);
  /* 서브 상태를 끄고 발사기 대기로 */
  G.phase = 'point';
  ui.showServe(false);
  shuttleView.hide();
  G.sh = makeShuttle();
  G.sh.landed = true;
  G.feeder = t;
  machine.group.visible = true;
  machine.group.position.set(0, 0, 4.6);
  machine.ring.material.emissiveIntensity = 0.8;
  if (opponent && opponent.athlete && opponent.athlete.root) { opponent.athlete.root.visible = false; }
  ui.showTrainHud(false);
  ui.clearCallout();
  ui.setFeederHud(t);
  ui.showFeederHud(true);
  after(1.1, () => { if (G.feeder && !G.feeder.done) launchFeederBall(); });
  after(0.35, () => ui.hint(shot.icon + ' ' + shot.name + ' · ' + shot.desc, 3400));
  return { ok: true, shot, training: t };
}

function feederRandomTarget(t) {
  const shot = t.shot;
  const px = clamp(P.x, -1.9, 1.9);
  const tx = clamp(px + (Math.random() * 2 - 1) * (0.8 + shot.spread), -2.15, 2.15);
  let tz = shot.z;
  if (shot.key === 'smash' || shot.key === 'drop' || shot.key === 'hairpin' || shot.key === 'push') {
    tz = clamp(P.z + (Math.random() * 2 - 1) * 0.45, -3.6, -0.95);
  }
  tz = clamp(tz + (Math.random() * 2 - 1) * shot.spread, -5.4, -0.75);
  return { x: tx, z: tz };
}

function launchFeederBall() {
  const t = G.feeder;
  if (!t || t.done) return false;
  const shot = t.shot;
  const from = { x: (Math.random() * 2 - 1) * 0.6, y: 1.62, z: 4.35 };
  const tgt = feederRandomTarget(t);
  t.target = tgt;
  /* 구질별 궤적 후보 — 첫 해가 네트에 걸리거나 코트를 벗어나면 더 완만한 각으로 다시 찾습니다 */
  const tries = [{ kind: shot.kind, angle: shot.angle }];
  if (shot.kind === 'smash') tries.push({ kind: 'smash', angle: 0 }, { kind: 'smash', angle: 8 }, { kind: 'clear', angle: 40 });
  else if (shot.kind === 'drive') tries.push({ kind: 'drive', angle: 8 }, { kind: 'clear', angle: 36 });
  else if (shot.kind === 'drop' || shot.kind === 'net') tries.push({ kind: shot.kind, angle: 26 }, { kind: shot.kind, angle: 40 }, { kind: 'clear', angle: 38 });
  else tries.push({ kind: 'clear', angle: 44 });
  /* v1.28.36 — 콤보가 오를수록 발사 구속이 빨라집니다(1콤보 x1.00 → 상한 x1.50). 코트를 벗어나지 않는 선에서 상승 */
  const kWant = feederSpeedMult(t.combo);
  t.speedMult = kWant;
  t.speedLv = Math.min(FEEDER.maxSpeedLv, Math.max(0, t.combo - 1));
  const valid = (v) => {
    const r = simulate(from, v, { dt: 1 / 120, maxT: 7 });
    if (r.hitNet) return null;
    if (r.net && r.net.y < r.net.top + 0.14) return null;   // 테이프 생략
    if (r.landZ > -0.55 || r.landZ < -COURT.HALF_L + 0.05 || Math.abs(r.landX) > COURT.SX - 0.05) return null;
    return { landX: r.landX, landZ: r.landZ, t: r.t };
  };
  let best = null;
  for (const tr of tries) {
    const sol = solveShot(from, tgt, tr.kind, { angle: tr.angle });
    if (!sol.ok || !isFinite(sol.vel.vx)) continue;
    for (let i = 0; i <= 20; i++) {
      const k = 1 + (kWant - 1) * (i / 20);
      const cand = { vx: sol.vel.vx * k, vy: sol.vel.vy * k, vz: sol.vel.vz * k };
      const v = valid(cand);
      if (!v) break;
      best = Object.assign({ vel: cand, k }, v);
    }
    if (best) break;
  }
  if (!best) {
    // 최후 안전 발사: 완만한 클리어 각으로 내 코트 중앙에
    const sol = solveShot(from, { x: 0, z: -2.4 }, 'clear', { angle: 46 });
    const v = valid(sol.vel);
    best = Object.assign({ vel: sol.vel, k: 1 }, v || { landX: 0, landZ: -2.4, t: 2 });
  }
  G.phase = 'rally';
  G.rallyShots = 0;
  G.netFault = false;
  launch({ x: from.x, y: from.y, z: from.z }, best.vel, 'ai', shot.name, 'none');
  G.lastShotType = shot.kind;
  G.lastShotKind = shot.name;
  t.launches += 1;
  const spdKmh = Math.round(Math.hypot(best.vel.vx, best.vel.vy, best.vel.vz) * 3.6);
  t.lastSpeed = spdKmh;
  t.maxSpeed = Math.max(t.maxSpeed || 0, spdKmh);
  t.lastLand = { x: +best.landX.toFixed(2), z: +best.landZ.toFixed(2) };
  G.guide.x = best.landX; G.guide.z = best.landZ; G.guide.in = true; G.guide.t = best.t; G.guide.on = true;
  G.guideLive = 0;
  machine.tube.rotation.x = Math.PI / 2.35 - 0.1;
  machine.ring.material.emissiveIntensity = 2.4;
  sfx.hit('serve', 0.8);
  ui.setFeederHud(t);
  return true;
}

function feederHit() {
  const t = G.feeder;
  if (!t || t.done) return;
  if (t.tutorial) { tutorialHit(); return; }
  t.success += 1;
  t.combo += 1;
  t.bestCombo = Math.max(t.bestCombo || 0, t.combo);
  t.speedLv = Math.min(FEEDER.maxSpeedLv, Math.max(0, t.combo - 1));
  t.speedMult = feederSpeedMult(t.combo);
  const q = (G.sh && G.sh.hitQuality) || 'good';
  /* v1.28.36 — 타격 골드: 기본 1G + 콤보당 +1G … (v1.29.24 — 콤보 상한 2G · EXP 1 · 일일 상한 500G/200EXP)
   *  세션 동안 t.coin 에만 누적하고, 종료(finishFeeder) 때 1회만 플레이어 골드에 반영합니다. */
  const wantGain = feederHitGold(t.combo);
  const grant = feederDailyGrant(wantGain, FEEDER.hitExp || 1);
  const gain = grant.gold;
  t.coin += gain;
  t.lastGain = gain;
  if (grant.exp > 0) { t.exp += grant.exp; addExp(grant.exp); }
  if (grant.gold === 0 && grant.exp === 0 && !t.capNoted) {
    t.capNoted = true;
    ui.hint('오늘 발사기 보상 상한 도달 (' + grant.goldCap + 'G · ' + grant.expCap + ' EXP) — 보상 없이 연습은 무료로 계속!', 3200);
  }
  const tierHit = (t.combo === 3 || t.combo === 5 || t.combo === 10 || (t.combo > 10 && t.combo % 5 === 0));
  if (tierHit) {
    const color = COMBO_COLORS[racketGrade()] || '#c6f24e';
    const p = new THREE.Vector3(G.sh.x, Math.max(0.25, G.sh.y), G.sh.z);
    fx.aura(p, color, 1.1 + Math.min(0.6, t.combo * 0.04));
    screenFlash(color, t.combo >= 10 ? 0.42 : 0.24);
    ui.comboBurst(t.combo, color);
    sfx.combo(t.combo >= 10 ? 6 : (t.combo >= 5 ? 4 : 3));
  }
  /* +NG 표시 — 타격 배지와 콤보 캡(1콤보부터 콤보·속도 배율 표시) */
  ui.hitTag((q === 'perfect' ? 'PERFECT' : (q === 'good' ? 'GOOD' : 'LATE')) + ' +' + gain + ' G' + (t.combo >= 2 ? ' · ' + t.combo + '콤보' : ''));
  if (t.combo >= 2) ui.callout('+' + gain + ' G · ' + t.combo + '콤보', 'good small', 620);
  ui.setFeederHud(t);
  /* v1.28.91 — 🪙 훈련장 콤보 골드: 금화가 상단 골드 알약(th-pill)으로 포물선 비행 + 숫자 카운트업 + 짤랑 */
  try { ui.fxCoinFly(document.getElementById('th-combo') || document.getElementById('th-coin'), gain, { target: document.getElementById('th-coin'), fmt: 'plus', from: t.coin - gain, to: t.coin }); } catch (e) { /* 무시 */ }
}

function feederBallEnd(who, reason) {
  const t = G.feeder;
  if (!t || t.done) return;
  if (t.tutorial) { tutorialBallEnd(who, reason); return; }
  G.phase = 'point';
  G.incoming = null; G.guide.on = false;
  P.pending = null; G.comboTier = 0;
  shuttleView.hide();
  if (who === 'ai') {
    feederMissReset(t);   // v1.28.36 — 미스: 목숨 -1 · 콤보/속도(골드 보너스) 리셋
    ui.callout(t.lives > 0 ? 'MISS · 목숨 -1' : 'GAME OVER', 'bad', 900);
    sfx.lose();
    ui.setFeederHud(t);
    if (t.lives <= 0) { finishFeeder('lives'); return; }
  }
  /* v1.28.36 — 다음 공 발사 간격도 콤보에 비례해 짧아집니다(미스 시 combo=0 → 1.35초 기본으로 복귀). */
  after(feederDelay(t.combo), () => {
    if (G.feeder && !G.feeder.done) launchFeederBall();
  });
}

function finishFeeder(reason) {
  const t = G.feeder;
  if (!t || t.done) return;
  if (t.tutorial) return finishTutorial(reason || 'quit');
  t.done = true;
  /* v1.28.36 — 세션 누적 골드를 종료 시 정확히 1회만 원자적으로 반영(t.paid 가드). */
  if (!t.paid) {
    t.paid = true;
    if (t.coin > 0) addCoins(t.coin);
  }
  save.training = save.training || { runs: 0, hits: 0, coin: 0, exp: 0, best: 0, last: null };
  save.training.runs = (save.training.runs || 0) + 1;
  save.training.hits = (save.training.hits || 0) + t.success;
  save.training.coin = (save.training.coin || 0) + t.coin;
  save.training.exp = (save.training.exp || 0) + t.exp;
  save.training.best = Math.max(save.training.best || 0, t.success);
  save.training.last = { key: t.key, type: t.shot.key, feeder: true, hits: t.success, coin: t.coin, at: Date.now() };
  persist();
  G.feeder = null;
  if (machine) machine.group.visible = false;
  G.training = null;
  G.phase = 'over';
  clearTimers();
  ui.showHud(false);
  ui.showFeederHud(false);
  ui.showServe(false);
  ui.showFeederEnd(true, {
    shot: t.shot, reason, success: t.success, bestCombo: t.bestCombo,
    maxSpeed: Math.round(t.maxSpeed || 0), coin: t.coin, exp: t.exp, launches: t.launches,
  });
  sfx.crowd(t.success >= 10 ? 0.8 : 0.3);
}

/* ============================================================
 * v1.29.24 — 🎓 튜토리얼 전면 재제작 (5구질 → 상자 열기 → 가방 장착)
 *   1막 · 5구질 코트 실습: 1/5 서브 → 2/5 클리어 → 3/5 드롭 → 4/5 언더 → 5/5 스매시
 *     · 공은 느리고 친절하게(단계별 slow) · 1회 성공 즉시 통과(✅ + 경쾌한 차임)
 *     · 실패는 한 줄 힌트 + 더 느린 공으로 한 번 더 · 3회 연속 빗나가면 막히지 않게 부드럽게 다음 구질로
 *   2막 · 완료 보상(일반 상자 + 🔑1 + 🪙150 + ✨ 일반 파편 8) → 로비 일반 상자 슬롯 스포트라이트 → 1탭 개봉
 *   3막 · 가방 버튼 → 🧩 내 파츠 탭 → 받은 파츠 카드 1탭 장착 → "준비 완료! 이제 D조 매치에 도전해 보세요!"
 *   · 우상단 [건너뛰기] 항상 노출 — 건너뛰어도 save.flags.tutorialDone 저장(재방문·새로고침 후 0건 재등장)
 * ============================================================ */
const TUTORIAL_AUTO_PASS_MISS = 3;
const TUTORIAL_SKIP_TEXT = '튜토리얼을 건너뛰었어요 — 로비에서 자유롭게 플레이해요!';

function tutorialRefreshUi() {
  const t = G.tutorial;
  if (!t) { ui.showTutorialGuide(false); return; }
  const steps = TUTORIAL_STEPS;
  const st = steps[t.step] || steps[0];
  ui.setTutorialStep(st, t.step, steps.length);
}

function tutorialEnterStep(idx) {
  const t = G.tutorial;
  if (!t || t.done) return;
  const steps = TUTORIAL_STEPS;
  if (idx >= steps.length) { finishTutorial('clear'); return; }
  clearTimers();
  t.step = idx;
  t.busy = false;
  t.lastResult = null;
  t.stepMiss = 0; t.stepT0 = G.now; t.stepAttempts = 0; t.launchesPending = 0;
  const st = steps[idx];
  t.slow = st.slow != null ? st.slow : TUTORIAL_SHUTTLE_SLOW;
  /* v1.29.27 — 🎓 5/5 스매시 단계에서만 아래 스와이프 완화(비스듬하거나 짧아도 스매시) */
  input.smashAssist = (st.id === 'smash');
  t.stepStartX = 0; t.stepStartZ = 0;
  G.incoming = null; G.netFault = false;
  P.pending = null; P.swingCool = 0; P.lunge = 0; P.lungeHold = 0; P.air = false; P.jy = 0; P.jvy = 0;
  P.smx = 0; P.smz = 0; P.stepT = 0; P.stepHold = 0; P.stepKind = 'idle'; P.footPhase = 1; P.recoverT = 0;
  G.guide.on = false; G.lastShotType = null; G.lastShotKind = null;
  shuttleView.hide();
  ui.showTrainHud(false);
  ui.showFeederHud(false);
  G.lastSwing = null; t.lastHint = null; t.pendingLaunch = false;
  ui.hint('');
  if (st.id === 'serve') {
    P.x = 0; P.z = -2.2; P.vx = 0; P.vz = 0;
    playerBody.root.position.set(P.x, 0, P.z);
    G.match.server = 'me';
    beginServe();
  } else {
    G.phase = 'rally';
    P.x = st.px != null ? st.px : 0;
    P.z = st.pz != null ? st.pz : -2.6;
    P.vx = 0; P.vz = 0;
    t.stepStartX = P.x; t.stepStartZ = P.z;
    playerBody.root.position.set(P.x, 0, P.z);
    if (playerBody.resetForServe) playerBody.resetForServe(false);
    ui.showServe(false);
    /* 발사 전 준비 여유(1.0초) + '준비…' 신호 뒤 느린 공이 날아옵니다 */
    scheduleTutorialBall(t, st);
  }
  tutorialRefreshUi();
  return st;
}

/* 피딩 준비 여유: 머신이 켜지고 반짝이며 '준비…' 신호(1.0초) 뒤 공을 띄웁니다 */
function scheduleTutorialBall(t, st) {
  const wait = TUTORIAL_READY_SEC;
  if (wait <= 0) { t.pendingLaunch = false; launchTutorialBall(st); return false; }
  t.pendingLaunch = true;
  t.readyAt = G.now + wait;
  t.launchesPending = (t.launchesPending || 0) + 1;
  G.guide.on = false; G.incoming = null;
  if (G.sh) G.sh.landed = true;
  shuttleView.hide();
  machine.group.visible = true;
  machine.group.position.set(0, 0, 4.6);
  machine.ring.material.emissiveIntensity = 1.1 + (t.launchesPending % 2) * 0.5;
  ui.callout('준비…', 'late small', Math.round(wait * 1000));
  sfx.ui && sfx.ui();
  return true;
}

function launchTutorialBall(st) {
  const t = G.tutorial;
  if (!t || t.done) return false;
  const inc = st.incoming || { kind: 'clear', angle: 40, tx: st.px || 0, tz: st.pz || -2.6 };
  const from = { x: 0, y: 1.62, z: 4.35 };
  const tgt = { x: inc.tx != null ? inc.tx : (st.px || 0), z: inc.tz != null ? inc.tz : (st.pz || -2.6) };
  const tries = [{ kind: inc.kind, angle: inc.angle }];
  if (inc.kind === 'clear') tries.push({ kind: 'clear', angle: 46 }, { kind: 'clear', angle: 50 });
  else if (inc.kind === 'net') tries.push({ kind: 'net', angle: 22 }, { kind: 'clear', angle: 42 });
  else if (inc.kind === 'drive') tries.push({ kind: 'drive', angle: 10 }, { kind: 'clear', angle: 36 });
  else if (inc.kind === 'smash') tries.push({ kind: 'smash', angle: -10 }, { kind: 'smash', angle: 0 }, { kind: 'clear', angle: 36 });
  else tries.push({ kind: 'clear', angle: 44 });
  const valid = (v) => {
    const r = simulate(from, v, { dt: 1 / 120, maxT: 7 });
    if (r.hitNet) return null;
    if (r.net && r.net.y < r.net.top + 0.12) return null;
    if (r.landZ > -0.45 || r.landZ < -COURT.HALF_L + 0.10 || Math.abs(r.landX) > COURT.SX - 0.10) return null;
    return { landX: r.landX, landZ: r.landZ, t: r.t };
  };
  let best = null;
  for (const tr of tries) {
    const sol = solveShot(from, tgt, tr.kind, { angle: tr.angle });
    if (!sol.ok || !isFinite(sol.vel.vx)) continue;
    const v = valid(sol.vel);
    if (v) { best = Object.assign({ vel: sol.vel }, v); break; }
  }
  if (!best) {
    for (const ang of [48, 52, 56]) {
      const sol = solveShot(from, { x: 0, z: -2.6 }, 'clear', { angle: ang });
      if (!sol.ok) continue;
      const v = valid(sol.vel);
      if (v) { best = Object.assign({ vel: sol.vel }, v); break; }
    }
  }
  if (!best) return false;
  G.phase = 'rally';
  G.rallyShots = 0;
  G.rally = 0;
  G.netFault = false;
  /* 준비 여유(1.0s) 동안 자동 복귀 스텝으로 선수가 밀리지 않게, 발사 직전에 단계 지정 위치로 고정 */
  P.x = st.px != null ? st.px : 0;
  P.z = st.pz != null ? st.pz : -2.6;
  P.vx = 0; P.vz = 0; P.smx = 0; P.smz = 0; P.stepT = 0; P.stepHold = 0; P.recoverT = 0; P.pending = null; P.swingCool = 0;
  playerBody.root.position.set(P.x, 0, P.z);
  launch({ x: from.x, y: from.y, z: from.z }, best.vel, 'ai', st.title, 'none');
  G.lastShotType = inc.shotType || (inc.kind === 'net' ? 'drop' : (inc.kind === 'drive' ? 'drive' : (inc.kind === 'smash' ? 'smash' : 'clear')));
  G.lastShotKind = st.title;
  t.launches = (t.launches || 0) + 1;
  /* 검증용: 이 공의 정상 속도 비행 시간(best.t)과 실제 발사 시각(G.now) */
  t.flightExpect = +best.t.toFixed(3); t.flightStart = G.now;
  G.guide.x = best.landX; G.guide.z = best.landZ; G.guide.t = best.t; G.guide.in = true; G.guide.on = true;
  G.guideLive = 0;
  machine.group.visible = true;
  machine.group.position.set(0, 0, 4.6);
  machine.ring.material.emissiveIntensity = 2.0;
  sfx.hit('serve', 0.65);
  ui.hint('');
  tutorialRefreshUi();
  return true;
}

function retryTutorialStep() {
  const t = G.tutorial;
  if (!t || t.done) return;
  const st = TUTORIAL_STEPS[t.step];
  if (!st) return;
  G.incoming = null; G.netFault = false; P.pending = null; P.swingCool = 0;
  G.guide.on = false;
  shuttleView.hide();
  P.x = st.px != null ? st.px : 0;
  P.z = st.pz != null ? st.pz : -2.6;
  P.vx = 0; P.vz = 0; P.smx = 0; P.smz = 0; P.stepT = 0; P.stepHold = 0; P.air = false; P.jy = 0; P.jvy = 0;
  playerBody.root.position.set(P.x, 0, P.z);
  G.lastSwing = null; t.lastHint = null; t.pendingLaunch = false;
  ui.hint('');
  if (st.id === 'serve') {
    G.match.server = 'me';
    beginServe();
  } else {
    G.phase = 'rally';
    scheduleTutorialBall(t, st);
  }
}

function tutorialPraise(text) { ui.tutorialPraise(text || '', false); }
function tutorialHint(text) { ui.tutorialHint(text || ''); }

/* ✅ 1회 성공 즉시 통과 — 성공 배지 + 경쾌한 차임 → 잠깐 보여 주고 바로 다음 구질 */
function tutorialClearStep(t, idx, st) {
  const tok = t.token;
  const smash = st.id === 'smash';
  tutorialPraise(smash ? '쾅!' : '');
  try { sfx.chime(idx + (smash ? 3 : 0)); } catch (e) { /* 무음 */ }
  if (smash) { try { ui.callout('스매시 성공!', 'perfect', 760); sfx.combo(6); } catch (e) { /* 무시 */ } }
  after(smash ? 0.95 : 0.72, () => { if (G.tutorial === t && t.token === tok && t.step === idx && !t.done) tutorialEnterStep(idx + 1); });
}

/* 막힘 방지: 3회 연속 빗나감·시간 초과 → 부드럽게 '좋아요! 다음으로!' */
function tutorialPass(text, delay) {
  const t = G.tutorial;
  if (!t || t.done || t.busy) return false;
  const idx = t.step, tok = t.token;
  t.busy = true;
  t.cleared = Math.max(t.cleared || 0, idx + 1);
  t.lastResult = { step: (TUTORIAL_STEPS[idx] || {}).id, type: 'pass', ok: true, gentle: true };
  tutorialPraise('');
  tutorialHint(text || '좋아요! 다음으로!');
  after(delay == null ? 0.7 : delay, () => { if (G.tutorial === t && t.token === tok && t.step === idx && !t.done) tutorialEnterStep(idx + 1); });
  return true;
}

function tutorialHit() {
  const t = G.tutorial;
  if (!t || t.done || t.busy) return;
  const st = TUTORIAL_STEPS[t.step];
  if (!st || !st.expect) return;
  const type = G.lastShotType || '';
  const ok = st.expect.indexOf(type) >= 0;
  t.attempts = (t.attempts || 0) + 1; t.stepAttempts = (t.stepAttempts || 0) + 1;
  t.lastResult = { step: st.id, type, ok };
  t.busy = true;
  const tok = t.token, idx = t.step;
  if (ok) {
    t.success = (t.success || 0) + 1;
    t.cleared = Math.max(t.cleared || 0, idx + 1);
    tutorialClearStep(t, idx, st);
  } else {
    t.stepMiss = (t.stepMiss || 0) + 1;
    const hint = tutorialFailHint(st, type, G.lastSwing || {});
    t.lastHint = hint;
    t.lastResult = { step: st.id, type, ok, hint };
    if (t.stepMiss >= TUTORIAL_AUTO_PASS_MISS) { t.busy = false; tutorialPass('좋아요! 다음으로!', 0.7); return; }
    tutorialHint(hint);
    try { sfx.lose(); } catch (e) { /* 무음 */ }
    t.slow = Math.max(0.34, (t.slow != null ? t.slow : TUTORIAL_SHUTTLE_SLOW) * 0.88);
    after(1.05, () => { if (G.tutorial === t && t.token === tok && t.step === idx && !t.done) { t.busy = false; retryTutorialStep(); } });
  }
}

/* 오구질 원인별 한 줄 힌트 */
function tutorialFailHint(st, got, gs) {
  const expect = (st.expect || [])[0] || '';
  const dir = (gs && gs.dir) || '';
  const tooStrong = got === 'clear' || got === 'under' || got === 'smash' || got === 'jumpSmash' || got === 'kill' || got === 'drive';
  if (expect === 'serveLong') return '↑ 위로 길게 그어요!';
  if (expect === 'clear') return (dir && dir !== 'up') ? '아래에서 위로 크게 그어요!' : '조금 더 세게, 길게!';
  if (expect === 'drop') return tooStrong ? '살살! 힘 빼고 톡!' : '살살 위로 톡!';
  if (expect === 'under') return (dir && dir !== 'up') ? '아래에서 위로 길게!' : '조금만 더 세게, 길게!';
  if (expect === 'smash') return got === 'drive' ? '↓ 아래로 세게!' : (got === 'drop' ? '조금 더 세게!' : '↓ 아래로 쾅!');
  return '한 번 더! ' + (st.title || '');
}

function tutorialServe(type) {
  const t = G.tutorial;
  if (!t || t.done || t.busy) return;
  const st = TUTORIAL_STEPS[t.step];
  if (!st || st.id !== 'serve') return;
  t.attempts = (t.attempts || 0) + 1; t.stepAttempts = (t.stepAttempts || 0) + 1;
  const ok = type === 'long';
  t.lastResult = { step: 'serve', type: type === 'short' ? 'serveShort' : 'serveLong', ok };
  t.busy = true;
  const tok = t.token, idx = t.step;
  if (ok) {
    t.success = (t.success || 0) + 1;
    t.cleared = Math.max(t.cleared || 0, idx + 1);
    tutorialClearStep(t, idx, st);
  } else {
    t.stepMiss = (t.stepMiss || 0) + 1;
    t.lastResult = { step: 'serve', type: 'serveShort', ok: false, hint: '↑ 위로 길게 그어요!' };
    if (t.stepMiss >= TUTORIAL_AUTO_PASS_MISS) { t.busy = false; tutorialPass('좋아요! 다음으로!', 0.7); return; }
    tutorialHint('↑ 위로 길게 그어요!');
    try { sfx.lose(); } catch (e) { /* 무음 */ }
    after(1.0, () => { if (G.tutorial === t && t.token === tok && t.step === idx && !t.done) { t.busy = false; retryTutorialStep(); } });
  }
}

function tutorialBallEnd(who, reason) {
  const t = G.tutorial;
  if (!t || t.done || t.busy) return;
  const st = TUTORIAL_STEPS[t.step];
  if (!st) return;
  G.incoming = null; G.guide.on = false;
  shuttleView.hide();
  P.pending = null;
  const tok = t.token, idx = t.step;
  /* 미스 — 더 느린 공으로 한 번 더 · 3회째는 막지 않고 부드럽게 다음 구질로 */
  t.stepMiss = (t.stepMiss || 0) + 1;
  t.misses = (t.misses || 0) + 1;
  if (t.stepMiss >= TUTORIAL_AUTO_PASS_MISS) { t.busy = true; tutorialPass('좋아요! 다음으로!', 0.7); return; }
  t.busy = true;
  t.slow = Math.max(0.34, (t.slow != null ? t.slow : TUTORIAL_SHUTTLE_SLOW) * 0.88);
  tutorialHint('괜찮아요, 더 느린 공으로 한 번 더!');
  after(0.9, () => { if (G.tutorial === t && t.token === tok && t.step === idx && !t.done) { t.busy = false; retryTutorialStep(); } });
}

function tutorialUpdate(dt) {
  const t = G.tutorial;
  /* v1.29.27 — 튜토리얼 상대 진영(세아 VRM): 튜토리얼에서는 opponent.update 가 쉬므로(공은 발사기가 공급)
   *  여기서 상대 VRM 포즈·페이드 인을 매 프레임 동기화합니다. (VRM 없음→절차형 아바타 그대로) */
  if (rivalVrmCtl && rivalVrmCtl.attached && opponent && opponent.athlete) {
    try { rivalVrmCtl.sync(opponent.athlete, dt); } catch (e) { /* 무시 */ }
  }
  if (!t || t.done || t.busy) return;
  const st = TUTORIAL_STEPS[t.step];
  if (!st) return;
  /* 준비 여유(1.0초)가 끝나면 그때 공을 띄웁니다 */
  if (t.pendingLaunch) {
    if (G.now >= t.readyAt) { t.pendingLaunch = false; launchTutorialBall(st); }
    return;
  }
  /* 시간이 지나도 막히지 않게: 단계별 제한 시간 경과 → '좋아요! 다음으로!' */
  const lim = st.timeLimit || 14;
  if (t.stepT0 != null && G.now - t.stepT0 >= lim) tutorialPass('좋아요! 다음으로!', 0.6);
}

function startTutorial(from) {
  if (G.training) return { ok: false, reason: 'busy' };
  /* 신규 설치 온보딩 중에는 다른 경로(배너·설정)로 튜토리얼을 다시 시작할 수 없습니다 */
  if (onboard && from !== 'onboard') return { ok: false, reason: 'onboard' };
  if (G.tutorial) finishTutorial('restart');
  if (!save.flags) save.flags = {};
  save.flags.played = true;      // 첫 랠리 안내 토스트가 튜토리얼 서브 단계와 겹치지 않게
  persist();
  const forcedTut = !!(from === 'onboard' || (onboard && (onboard.step === 'tutorial' || onboard.step === 'intro')) || (G.tutorial && G.tutorial.forced));
  const t = {
    key: 'tutorial', tutorial: true, feeder: true, aiDiff: 'rookie', name: '실전 튜토리얼', forced: forcedTut,
    step: 0, cleared: 0, attempts: 0, success: 0, misses: 0, launches: 0,
    token: (G.tutorialToken || 0) + 1, busy: false, done: false,
    t0: performance.now ? performance.now() : Date.now(), from: from || 'menu', lastResult: null,
    pendingLaunch: false, readyAt: 0, lastHint: null, launchesPending: 0, slow: TUTORIAL_SHUTTLE_SLOW, readySec: TUTORIAL_READY_SEC,
    stepMiss: 0, stepT0: 0, stepAttempts: 0, stepStartX: 0, stepStartZ: 0,
  };
  G.lastSwing = null;
  G.tutorialToken = t.token;
  ui.showTutEnd(false);
  ui.showTrainEnd(false);
  ui.showFeederEnd(false);
  ui.hideResult();
  startMatch(null, null, t);
  G.tutorial = t;
  G.feeder = t;
  G.phase = 'rally';
  ui.showHud(true);
  ui.showTrainHud(false);
  ui.showFeederHud(false);
  ui.clearCallout();
  /* v1.29.27 — 세아 VRM 부착·첫 프레임 안정화(1~2프레임)를 가리는 짧은 전환 */
  try { ui.callout('코트 준비 중...', 'late small', 620); } catch (e) { /* 무시 */ }
  tutorialEnterStep(0);
  return { ok: true, step: 0, total: TUTORIAL_STEPS.length };
}

function finishTutorial(reason) {
  const t = G.tutorial;
  if (!t || t.done) return { ok: false, reason: 'none' };
  t.done = true;
  input.smashAssist = false;
  const completed = reason === 'clear';
  let reward = null;
  if (completed) {
    const first = !(save.flags && save.flags.tutorialDone);
    if (first) {
      save.flags = save.flags || {};
      save.flags.tutorialDone = true;
      addCoins(TUTORIAL_REWARD.coins);
      addKeys(TUTORIAL_REWARD.keys);
      /* 일반 파편 +8 (일반→고급 합성 비용 2개) */
      if (TUTORIAL_REWARD.gradeShards) addGradeShards(TUTORIAL_REWARD.gradeShards);
      /* 완료 보상: 일반 상자 1개 + 🔑 열쇠 1개 */
      let chestGrant = null;
      try { chestGrant = grantChestSafe('wood'); } catch (e) { chestGrant = null; }
      persist();
      reward = { keys: TUTORIAL_REWARD.keys, coins: TUTORIAL_REWARD.coins, chest: 'wood', chestGrant, gradeShards: Object.assign({}, TUTORIAL_REWARD.gradeShards || {}), first: true };
    } else {
      reward = { keys: 0, coins: 0, first: false };
    }
  } else if (reason === 'skip') {
    /* v1.29.24 — 건너뛰기 허용: tutorialDone 저장 → 재방문·새로고침 후 0건 재등장 (보상은 완주 시에만) */
    save.flags = save.flags || {};
    save.flags.tutorialSkipped = true;
    save.flags.tutorialDone = true;
    persist();
  }
  clearTimers();
  G.tutorial = null;
  G.feeder = null;
  G.training = null;
  if (machine) machine.group.visible = false;
  if (opponent && opponent.athlete && opponent.athlete.root) opponent.athlete.root.visible = true;
  G.phase = 'over';
  ui.showTutorialGuide(false);
  ui.showHud(false);
  ui.showServe(false);
  ui.showFeederHud(false);
  ui.showPause(false);
  if (completed) {
    sfx.crowd(0.8);
    /* v1.29.24 — 첫 튜토리얼(온보딩)은 완료 모달 대신 2막(로비 상자 스포트라이트)으로 이어집니다 */
    if (onboard) { onboardAfterTutorial(reward); return { ok: true, reason, reward }; }
    ui.showTutEnd(true, { rewards: reward, total: TUTORIAL_STEPS.length, already: !reward.first });
  } else if (reason === 'restart') {
    /* 같은 자리에서 새 튜토리얼 객체로 교체 — 메뉴로 나가지 않습니다 */
  } else if (reason === 'quit' && onboard) {
    /* 일시정지 → 그만두기: 온보딩이 막히지 않게 첫 구질부터 다시 시작 */
    goMenu();
    setTimeout(() => { try { if (onboard && onboard.step === 'tutorial' && !G.tutorial && G.phase === 'menu') startTutorial('onboard'); } catch (e) { /* 무시 */ } }, 80);
  } else {
    goMenu();
    if (reason === 'skip' && onboard) finishOnboard(false, 'skip');
  }
  return { ok: true, reason, reward };
}

/* ---------------- v1.28.62 — 관리자 모드 (SHA-256 해시 인증 · 설정 맨 아래) ---------------- */
function setAdminUnlocked() {
  save.flags = save.flags || {};
  save.flags.adminUnlocked = true;
  persist();
  return true;
}
function adminGrant(kind) {
  if (!(save.flags && save.flags.adminUnlocked)) return { ok: false, reason: 'locked' };
  const gr = ADMIN_AUTH.grants;
  let res = null;
  if (kind === 'gold') {
    addCoins(gr.gold);
    res = { ok: true, gold: gr.gold, coins: save.coins };
  } else if (kind === 'keys') {
    addKeys(gr.keys);
    res = { ok: true, keys: gr.keys, total: save.keys };
  } else if (kind === 'shards') {
    save.skills = save.skills || {};
    save.skills.shards = save.skills.shards || {};
    SKILLS.forEach((s) => { save.skills.shards[s.id] = (save.skills.shards[s.id] || 0) + gr.shards; });
    persist();
    res = { ok: true, shards: gr.shards, totals: Object.assign({}, save.skills.shards) };
  } else if (kind === 'skills') {
    /* v1.28.67 — 관리자용 전체 스킬 해금: 4개 스킬 lv 를 최소 1 로 열어 레벨 제한과 무관하게 즉시 장착·사용 + 조각 +20장씩 */
    const gs = gr.skills || { lv: 1, shards: 20 };
    save.skills = save.skills || {};
    save.skills.lv = save.skills.lv || {};
    save.skills.shards = save.skills.shards || {};
    let opened = 0;
    SKILLS.forEach((s) => {
      const cur = save.skills.lv[s.id] | 0;
      if (cur < 1) { save.skills.lv[s.id] = Math.max(1, gs.lv | 0); opened += 1; }
      save.skills.shards[s.id] = (save.skills.shards[s.id] || 0) + gs.shards;
    });
    if (!save.skills.equipped || (save.skills.lv[save.skills.equipped] | 0) < 1) save.skills.equipped = SKILLS[0].id;
    persist();
    res = { ok: true, unlocked: opened, total: SKILLS.length, shards: gs.shards, equipped: save.skills.equipped };
  } else if (kind === 'skins') {
    let n = 0;
    RACKET_SKINS.forEach((sk) => { if (grantSkin(sk.id)) n += 1; });
    res = { ok: true, unlocked: n, total: ownedSkins().length };
  } else if (kind === 'trophy') {
    save.trophy = Math.max(0, Math.min(TROPHY_MAX, Math.round((save.trophy || 0) + gr.trophy)));
    persist();
    res = { ok: true, trophy: gr.trophy, total: save.trophy };
  } else {
    return { ok: false, reason: 'kind' };
  }
  ui.refreshMenu();
  return res;
}

/* v1.26 — 훈련장 모드
 *  골드 입장료를 내고 초보/중수/고수 코스에서 랠리를 돌리며,
 *  공을 칠 때마다 골드와 EXP를 받습니다. 목표 타수를 채우면 입장료를 돌려받고
 *  완주 보너스가 더해져 같은 타수를 일반 경기에서 버는 것보다 1.5배 이상 이득입니다.
 *  점수·세트는 없고 공이 떨어지면 다음 공이 계속 공급됩니다. */
function startTraining(key) {
  const course = trainingOf(key);
  if (onboard) return { ok: false, reason: 'onboard' };   /* v1.29.24 — 첫 온보딩 중 우회 차단 */
  if (G.training) return { ok: false, reason: 'busy' };
  if (save.coins < course.fee) {
    toast('골드가 부족해요 · 입장료 ' + course.fee);
    return { ok: false, reason: 'coin', fee: course.fee, coins: save.coins };
  }
  /* v1.29.24 — 입장료 실제 차감: 예전 addCoins(-course.fee) 는 addCoins 가 음수를 0 으로 클램프해
   *  입장료가 한 번도 빠지지 않았습니다(완주 보너스와 합쳐져 훈련장이 무한 골드 파밍이 되던 버그). */
  spend(course.fee);
  save.training = save.training || { runs: 0, hits: 0, coin: 0, exp: 0, best: 0, last: null };
  save.training.runs = (save.training.runs || 0) + 1;
  persist();
  const t = {
    key: course.key, name: course.name, fee: course.fee, aiDiff: course.aiDiff,
    hits: 0, coin: 0, exp: 0, target: course.target, t0: performance.now ? performance.now() : Date.now(),
    done: false, bal: 0, levels: 0,
  };
  ui.showTrainEnd(false);
  startMatch(null, null, t);
  ui.setTrainHud(t, course);
  ui.showTrainHud(true);
  after(0.6, () => ui.hint(course.name + ' · ' + course.line, 4200));
  after(1.4, () => ui.hint('공을 칠 때마다 골드 +' + course.coin + ' · EXP +' + course.exp, 3800));
  return { ok: true, course, training: t };
}

/** 타구 1회 적립 — 실제로 공을 맞혔을 때만 */
function trainingHit() {
  const t = G.training;
  if (!t || t.done) return;
  if (t.feeder) return feederHit();
  const c = trainingOf(t.key);
  t.hits += 1;
  t.coin += c.coin;
  t.exp += c.exp;
  addCoins(c.coin);
  const e = addExp(c.exp);
  t.levels = (t.levels || 0) + e.levelUps.length;
  ui.setTrainHud(t, c);
  if (t.hits === Math.ceil(t.target * 0.5)) ui.callout('HALF · ' + t.hits + '타', 'good small', 900);
  if (t.hits >= t.target) finishTraining('clear');
}

/** 훈련 세션 종료 — 목표 달성(clear) 또는 중도 종료(quit). 입장료 회수+보너스는 완주에만 */
function finishTraining(reason) {
  if (G.feeder) { finishFeeder(reason || 'quit'); return; }
  const t = G.training;
  if (!t || t.done) return;
  t.done = true;
  const c = trainingOf(t.key);
  const clear = reason === 'clear';
  const bonusCoin = clear ? c.clearCoin : 0;
  const bonusExp = clear ? c.clearExp : 0;
  if (bonusCoin) addCoins(bonusCoin);
  let levels = 0;
  if (bonusExp) levels = (addExp(bonusExp).levelUps || []).length;
  const earnedCoin = t.coin + bonusCoin;
  const net = earnedCoin - t.fee;
  const normalCoin = t.hits * NORMAL_PER_HIT.coin;
  save.training = save.training || { runs: 0, hits: 0, coin: 0, exp: 0, best: 0, last: null };
  save.training.hits = (save.training.hits || 0) + t.hits;
  save.training.coin = (save.training.coin || 0) + net;
  save.training.exp = (save.training.exp || 0) + t.exp + bonusExp;
  save.training.best = Math.max(save.training.best || 0, t.hits);
  save.training.last = { key: t.key, hits: t.hits, net, at: Date.now() };
  persist();
  G.training = null;
  G.phase = 'over';
  clearTimers();
  ui.showHud(false);
  ui.showTrainHud(false);
  ui.showServe(false);
  ui.showTrainEnd(true, {
    course: c, name: t.name, reason, hits: t.hits, target: t.target,
    coin: t.coin, exp: t.exp, bonusCoin, bonusExp, earnedCoin, fee: t.fee, net,
    normalCoin, ratio: normalCoin ? net / normalCoin : 0,
    levels: (t.levels || 0) + levels, mult: TRAINING_MULT, normal: NORMAL_PER_HIT,
  });
  sfx.crowd(clear ? 0.8 : 0.2);
}

/** 훈련장에서 공이 떨어졌을 때 — 점수 없이 다음 공을 바로 공급 */
function trainingBallEnd(who, reason) {
  const t = G.training;
  if (!t) return;
  if (t.feeder) { feederBallEnd(who, reason); return; }
  G.phase = 'point';
  G.match.server = who === 'me' ? 'me' : 'ai';
  shuttleView.hide();
  G.incoming = null; G.guide.on = false;
  P.pending = null; G.comboTier = 0;
  if (G.phase === 'point' && !t.done) after(t.hits >= t.target ? 0.2 : 1.05, () => { if (G.training && !G.training.done) beginServe(); });
  return reason;
}

function startRival(r) {
  startMatch(r);
}

/* ============================================================
 * v1.28.57 — 트로피 조(리그) 기반 자동 AI 매칭 · 승급 도전전 · 하위 조 도전
 * ============================================================ */
/* ============================================================
 * v1.28.91 — 🔥 조 승급 BOSS전
 *   · D→C '네트 마스터' · C→B '철벽 리시버' · B→A '스매시 헌터' · A→S '코트 지배자' · S조 최종 '전설 챔피언'
 *   · 승급 커트라인 도달(또는 보스 패배 직후 재도전 플래그) → 일반 AI 대신 보스 매치
 *   · S조(선수조)에서는 최종 보스 '전설 챔피언'을 격파하기 전까지 시작 버튼이 최종 보스전
 *   · ⚠️ 치트 없음: 같은 이동·체력·판정 코드 + 난이도 파라미터만 조정
 * ============================================================ */
const BOSS_INTRO_MS = 1850;   // (v1.29.28 이전) 인트로 배너 유지 — VS 대기에서는 아래 최소 시간으로 대체
/* v1.29.28 — 🔥 BOSS VS 대기 오버레이 최소 연출(1.2초) · 최대 안전 상한 */
const BOSS_VS_MIN_MS = 1200;
const BOSS_VS_MAX_MS = 7000;

/* ============================================================
 * v1.29.28 — 전투 FX 사전 컴파일·텍스처 업로드 (성능: 랠리 중간 렉 제거)
 *   · three 의 renderer.compile 은 '보이는(visible)' 오브젝트만 컴파일합니다.
 *     임팩트 링·스매시 이펙트·파티클·궤적·스킬 오라처럼 랠리 중 처음 켜지는 이펙트는
 *     첫 타격 순간에야 셰이더 컴파일 + 텍스처 업로드가 몰려 20~1375ms 프레임 튐이 났습니다(실측).
 *   · 해결: 평소 invisible 로 숨은 1단계 씬 자식(이펙트 그룹)들을 잠깐 visible 로 켜서 compile →
 *     모든 머티리얼 맵을 renderer.initTexture 로 미리 업로드 → visible 원복.
 *     compile 만 하고 draw 는 하지 않으므로 화면에는 아무것도 보이지 않습니다.
 * ============================================================ */
let _combatFxWarmed = false;
function prewarmCombatFx() {
  if (_combatFxWarmed) return G._fxWarmInfo || { ok: true, cached: true };
  const t0 = performance.now();
  const flip = [];
  let nObj = 0, nMaps = 0, nMat = 0;
  try {
    /* 최상위 자식뿐 아니라 그룹 안에 숨은 중첩 자식(이펙트 링·잔상·궤적 등)까지 모두 잠깐 보이게 해야
     *  traverseVisible(compile)이 빠짐없이 셰이더를 컴파일합니다. */
    scene.traverse((o) => { if (o && o.visible === false) { flip.push(o); o.visible = true; } });
    try { renderer.compile(scene, camera); } catch (e) { /* 일부 구형 환경 무시 */ }
    const seenMat = new Set(), seenTex = new Set();
    scene.traverse((o) => {
      if (!(o.isMesh || o.isSprite || o.isPoints || o.isLine || o.isLineSegments || o.isInstancedMesh)) return;
      nObj++;
      const ms = Array.isArray(o.material) ? o.material : (o.material ? [o.material] : []);
      for (let k = 0; k < ms.length; k++) {
        const m = ms[k];
        if (!m || seenMat.has(m.uuid)) continue;
        seenMat.add(m.uuid); nMat++;
        const maps = [m.map, m.emissiveMap, m.alphaMap, m.bumpMap, m.normalMap, m.roughnessMap, m.metalnessMap, m.aoMap, m.lightMap];
        for (let q = 0; q < maps.length; q++) {
          const tx = maps[q];
          if (tx && !seenTex.has(tx.uuid)) {
            seenTex.add(tx.uuid);
            try { if (renderer.initTexture) { renderer.initTexture(tx); nMaps++; } } catch (e) { /* 무시 */ }
          }
        }
      }
    });
  } catch (e) { /* 워밍 실패가 게임을 막지 않게 */ }
  for (let i = 0; i < flip.length; i++) flip[i].visible = false;
  _combatFxWarmed = true;
  const ms = +(performance.now() - t0).toFixed(1);
  G._fxWarmInfo = { ok: true, objects: nObj, materials: nMat, maps: nMaps, flipped: flip.length, ms: ms };
  if (window.__SR_PERF) window.__SR_PERF.combatFxWarm = G._fxWarmInfo;
  return G._fxWarmInfo;
}

/* v1.29.28 — 🔥 BOSS VS 대기 중 워밍 단계(프레임마다 1스텝):
 *   ① 보스 VRM 로드 대기(rivalVrmStatus ready/error 또는 3.6초)
 *   ② 남은 지연 텍스처를 프레임당 예산으로 분산 페인트(paintDeferredAtMost)
 *   ③ 전투 FX 사전 컴파일 + renderer.compile(scene, camera)
 *   ④ 컴파일 뒤 최소 2프레임 렌더(안정화) → ready */
function bossVsWarmStep(bi, nowP) {
  const waitMs = (nowP - bi.t0) | 0;
  if (bi.vsPhase === 'vrm') {
    bi.vsWait = (bi.vsWait || 0) + 1;
    const st = rivalVrmStatus;   // idle | loading | ready | error
    if (st === 'ready' || st === 'error' || (st !== 'loading' && bi.vsWait > 20) || waitMs > 3600) {
      bi.vsMs.vrm = waitMs; bi.vsPhase = 'tex';
    }
    return { step: 1, pct: 0.18, text: '보스 선수 입장 준비 중...', ready: false };
  }
  if (bi.vsPhase === 'tex') {
    if (DEFERRED_TEX.length) {
      try { paintDeferredAtMost(4); } catch (e) { /* 무시 */ }
      if (DEFERRED_TEX.length) return { step: 2, pct: 0.42, text: '코트 텍스처 준비 중...', ready: false };
    }
    bi.vsMs.tex = waitMs; bi.vsPhase = 'compile';
  }
  if (bi.vsPhase === 'compile') {
    try { prewarmCombatFx(); } catch (e) { /* 무시 */ }
    try { renderer.compile(scene, camera); } catch (e) { /* 무시 */ }
    bi.vsMs.compile = waitMs; bi.vsPhase = 'stable'; bi.vsStable = 0;
    return { step: 3, pct: 0.78, text: '선수·이펙트 마무리 중...', ready: false };
  }
  if (bi.vsPhase === 'stable') {
    bi.vsStable = (bi.vsStable || 0) + 1;
    if (bi.vsStable >= 2) {
      bi.vsPhase = 'done'; bi.vsReady = true; bi.vsMs.stable = waitMs;
      return { step: 4, pct: 1, text: '입장 완료! 곧 서브 시작...', ready: true };
    }
    return { step: 3, pct: 0.88 + bi.vsStable * 0.05, text: '코트 안정화 중...', ready: false };
  }
  return { step: 4, pct: 1, text: '입장 완료! 곧 서브 시작...', ready: true };
}
const BOSS_REMATCH_GOLD = 80;  // v1.29.27 — 🔁 재도전 승리 보너스 골드(첫 클리어 보상 대신 일반 1판 수준 + 소량)
function finalBossOpen() {
  return unlockedLeague() >= ARENAS.length - 1 && !bossCleared(4) && (save.trophy || 0) >= BOSS_FINAL_MIN;
}
function bossReadyNow() {
  const unl = unlockedLeague();
  if (unl >= ARENAS.length - 1) return finalBossOpen();
  if (bossCleared(unl)) return false;
  return promoReady() || bossRetry(unl);
}
function currentBossSlot() {
  const unl = unlockedLeague();
  return unl >= ARENAS.length - 1 ? 4 : unl;
}
function bossRivalOf(slot) {
  const b = bossOfSlot(slot == null ? currentBossSlot() : slot);
  if (!b) return null;
  return {
    id: 'boss-' + b.key, name: b.name, tag: '🔥 ' + b.tag, emoji: b.icon,
    style: b.style, diffObj: b.diff, diff: b.diff.key,
    boss: b, bossSlot: b.slot, leaguePromo: true, final: !!b.final,   /* v1.28.91 — 최종 보스도 endMatch 보스 경로(lpInfo)를 타야 승격 처리·보상·결과 배너가 맞습니다 */
    reward: LEAGUE_PROMO.gold, line: b.line,
    leagueIdx: Math.min(ARENAS.length - 1, b.slot + 1),
  };
}
/** 상위 조 승급 BOSS 상대 구성 */
function leaguePromoRival() { return bossRivalOf(currentBossSlot()); }
/** v1.29.24 — 시합 승리 프리미엄 박스 잭팟: 리그 확률 추첨 → 빈 칸 저장 / 4칸 꽉 참이면 즉시 개봉 */
function premiumWinDrop(rng) {
  const pdr = rollPremiumDrop(arenaIndex(save.trophy || 0), rng);
  if (!pdr || !pdr.hit) return null;
  const aw = awardPremiumChest(pdr.id, rng ? { rng } : undefined);
  if (!aw || !aw.ok) return null;
  return { ok: true, id: pdr.id, type: pdr.id, def: CHEST_TYPES[pdr.id], pct: pdr.pct, totalPct: pdr.totalPct,
    placed: !!aw.placed, slot: aw.slot, opened: !!aw.opened, reward: aw.reward || null };
}
/** 보스 승리 보상 지급 — 🔑 · 상자 · 칭호(배지) + 격파 기록 */
function grantBossReward(boss, slot) {
  const out = { keys: 0, chest: null, premium: null, title: null };
  const rw = (boss && boss.reward) || {};
  try { if (rw.keys) { addKeys(rw.keys); out.keys = rw.keys; } } catch (e) { /* 무시 */ }
  try {
    if (rw.chest && CHEST_TYPES[rw.chest]) {
      const g = grantChestSafe(rw.chest);
      out.chest = (g && g.ok)
        ? { ok: true, type: rw.chest, def: CHEST_TYPES[rw.chest], slot: g.slot, inbox: !!g.inbox }
        : { ok: false, reason: (g && g.reason) || 'full', type: rw.chest, def: CHEST_TYPES[rw.chest] };
    }
  } catch (e) { /* 무시 */ }
  /* v1.29.24 — 승급 보스 보상 연계: 비매품 프리미엄 박스(챌린저/프로/그랜드 마스터) — 슬롯 없으면 저장 · 꽉 차면 즉시 개봉 */
  try {
    if (rw.premium && CHEST_TYPES[rw.premium] && CHEST_TYPES[rw.premium].premium) {
      const g = awardPremiumChest(rw.premium);
      out.premium = (g && g.ok)
        ? { ok: true, type: rw.premium, def: CHEST_TYPES[rw.premium], placed: !!g.placed, slot: g.slot, opened: !!g.opened, reward: g.reward || null }
        : { ok: false, reason: (g && g.reason) || 'full', type: rw.premium, def: CHEST_TYPES[rw.premium] };
    }
  } catch (e) { /* 무시 */ }
  try { if (rw.title) { addBossTitle(rw.title); out.title = rw.title; } } catch (e) { /* 무시 */ }
  try { markBossCleared(slot | 0); } catch (e) { /* 무시 */ }
  return out;
}
/** v1.29.28 — 🎁 보스 승리 보상 상자 자동 개봉 큐: 다음 상자 1개를 무료(열쇠 0 · 대기 0초)로 열어 보상 객체 반환 */
function takeBossChestReward() {
  const q = G.bossChestQueue || [];
  while (q.length) {
    const it = q.shift();
    const r = openChestFree(it.slot, {});
    if (r && r.ok) {
      G.bossChestOpened = (G.bossChestOpened || []).concat([{ ok: true, slot: it.slot, source: it.source, type: r.type, keyUsed: r.keyUsed || 0, bossFree: true, reward: r }]);
      return r;
    }
    G.bossChestOpened = (G.bossChestOpened || []).concat([{ ok: false, slot: it.slot, source: it.source, reason: (r && r.reason) || 'fail' }]);
  }
  return null;
}
/** v1.29.28 — 승리 결과 화면이 뜬 뒤 0.9초 후 첫 보상 상자를 자동으로 개봉 팝업 표시(여러 개면 확인 누를 때마다 이어서) */
function maybeAutoOpenBossChests() {
  const q = G.bossChestQueue;
  if (!q || !q.length) return false;
  try { if (ui._bossChestT) clearTimeout(ui._bossChestT); } catch (e) { /* 무시 */ }
  ui._bossChestT = setTimeout(() => {
    ui._bossChestT = 0;
    try { ui.openBossChestQueue(); } catch (e) { /* 무시 */ }
  }, 900);
  return true;
}

/** 보스전 패배 — 트로피 소폭 하락(BOSS_LOSS_DROP) + 재도전 플래그(바로 다시 도전 가능) */
function dropForBossLoss(slot, isFinal) {
  const before = save.trophy || 0;
  const unl = unlockedLeague();
  const floor = isFinal ? Math.max(ARENAS[unl].min, BOSS_FINAL_MIN) : ARENAS[unl].min;
  const after = Math.max(floor, Math.min(before, before - BOSS_LOSS_DROP));
  save.trophy = after; persist();
  try { setBossRetry(isFinal ? 4 : (slot | 0)); } catch (e) { /* 무시 */ }
  return { before, after, delta: after - before, arenaBefore: arenaIndex(before), arenaAfter: arenaIndex(after) };
}
/** 하위 조 도전(도장깨기) 상대 구성 — 친선이라 트로피 변동 0, 승리 시 소량 골드 */
function challengeRival(idx) {
  const i = Math.max(0, Math.min(ARENAS.length - 1, idx | 0));
  const a = ARENAS[i];
  return {
    id: 'league-challenge-' + a.id, name: a.name + ' 도전 상대', tag: a.name + ' · 도전',
    emoji: i === 0 ? '🥉' : (i === 1 ? '🥈' : (i === 2 ? '🥇' : (i === 3 ? '🏆' : '👑'))),
    style: LEAGUE_CHALLENGE_STYLE[i] || 'defender', diff: LEAGUE_AI_KEY[i] || 'rookie',
    reward: LEAGUE_CHALLENGE_GOLD[i] || 16, line: '친선 도전 · 트로피 변동 없음 · 승리하면 🪙 ' + (LEAGUE_CHALLENGE_GOLD[i] || 16) + 'G',
    challenge: true, leagueIdx: i,
  };
}
/** 시작 화면 '승급 BOSS전' 배너·버튼에서 호출: 승급 보스전 바로 시작 */
function startLeaguePromo() {
  if (!bossReadyNow()) { toast('트로피가 커트라인에 닿아야 승급 보스전이 열려요'); return false; }
  ui.hideResult();
  startMatch(bossRivalOf(currentBossSlot()));
  return true;
}
/** v1.29.27 — 🔁 이미 격파한 보스 재도전: 클리어 기록이 있는 보스만 · 첫 클리어 보상 중복 지급 없음(일반 1판 수준 + 소량 보너스 골드) */
function startBossRematch(slot) {
  const s = Math.max(0, Math.min(BOSSES.length - 1, slot == null ? 0 : (slot | 0)));
  if (!bossCleared(s)) { toast('아직 격파하지 않은 보스예요 — 먼저 격파에 도전해 보세요!'); return false; }
  const rv = bossRivalOf(s);
  if (!rv) return false;
  rv.bossRematch = true;
  ui.closeChallengeSheet(); ui.hideResult();
  startMatch(rv);
  return true;
}

/** 도전 시트에서 아래 조/열린 상위 조 선택 → 친선 도전 시작 */
function startChallenge(idx) {
  if (onboard) return false;
  const i = Math.max(0, Math.min(ARENAS.length - 1, idx | 0));
  ui.closeChallengeSheet(); ui.hideResult();
  startMatch(challengeRival(i));
  return true;
}

/* v1.8 — 승급전 (급수 D조 → C조 → B조 → A조 → 체전급) */
function startPromo() {
  const info = promoInfo();
  if (info.max) { toast('이미 최고 급수예요 — 체전급'); return; }
  if (!info.ready) { toast('승급전은 시합 포인트 ' + info.need + '점에서 열려요 (' + info.pts + '/' + info.need + ')'); return; }
  const cfg = promoConfig();
  if (!cfg) return;
  startMatch(cfg);
}

function rematch() {
  if (isOnline()) { online.requestRematch(); return; }
  const r = G.rival;
  ui.hideResult();
  startMatch(r);
}

window.addEventListener('keydown', (e) => {
  const t = e.target;
  if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;
  const k = e.key.toLowerCase();
  if (k === 'f') feverTap();
  if (k === 'g') techTap();
  if (k === 'e' || k === 'q') skillTap();
});

/* input 연결 */
input.onSwing = onSwing;
input.onJump = () => jump();
// 키보드 Space = 점프(랠리 중) · 서브(서브 차례)
input.onServe = (type) => {
  if (!G.match || G.phase !== 'serve' || G.match.server !== 'me') return;
  serve(type === 'long' ? 'long' : 'short');
};
input.onFirstTouch = () => { sfx.unlock(); };
/* 스와이프 궤적 → 잔상 선 캔버스 */
input.onSwipeViz = (ev) => {
  if (ev.phase === 'start') swipeTrail.begin(ev.x, ev.y, ev.t);
  else if (ev.phase === 'move') swipeTrail.add(ev.x, ev.y, ev.t);
  else swipeTrail.end(ev.x, ev.y, ev.t);
};
canvas.addEventListener('pointerdown', () => { sfx.unlock(); }, { once: true });

/* 시작 */
window.__SR_BOOTED = true;
window.__SR_BOOT_AT = performance.now();
window.__SR_INPUT_GUARD_UNTIL = Math.max(window.__SR_INPUT_GUARD_UNTIL || 0, window.__SR_BOOT_AT + 450);
/* v1.28.66 — 부팅 후 첫 렌더(셰이더 컴파일 포함)는 아래 웜업 청크에서 한 번만 합니다 */
window.__SR_BOOT_DEFER_RENDER = true;

/* 초대 링크(?room=XXXXX&n=닉네임&c=라켓) — 열면 바로 대기실로 */
(function initOnlineInvite() {
  const room = QS.get('room');
  if (!room) return;
  let racketCfg = null;
  const c = QS.get('c');
  if (c) {
    try {
      const p = parseRacketInput(c);
      if (p && p.ok) racketCfg = p.config;
    } catch (e) { /* 무시 */ }
  }
  online.boot({ room, nick: QS.get('n') || '', racket: racketCfg });
})();

goMenu();

/* v1.28.91 — 첫 로딩 단축: 부팅 시점에 SW 가 페이지를 제어하고 있었는지 기록(첫 방문이면 false).
 *  로비가 열리면 SW 에 알려 '필수 외 자산 백그라운드 캐시'를 시작하게 합니다. */
window.__SR_SW_AT_BOOT = !!(typeof navigator !== 'undefined' && navigator.serviceWorker && navigator.serviceWorker.controller);

/* v1.28.76 — 기본이 시우라 부팅 직후에만 조용히 1회 로딩(스플래시 동안).
 *  실패(오프라인·네트워크) 시에는 토스트 없이 절차형 선수로 조용히 폴백합니다. */
/* v1.28.83 — 부팅 직후(스플래시 뒤)부터 구형 도형을 미리 숨겨 둡니다 — VRM 이 준비되는 순간 바로 시우/하린 등장 */
if (isVrmAvatar(avatarId()) && !vrmCtl) playerBody.body.visible = false;
setTimeout(() => {
  if (isVrmAvatar(avatarId()) && !vrmCtl && vrmStatus !== 'loading') {
    /* v1.28.91 — boot:true: 부팅 중 VRM 부착은 스플래시 웜업 'compile' 태스크가 VRM 포함해 한 번에 컴파일·프라임 */
    loadAndAttachVrm(avatarId(), { toast: false, boot: true }).then(() => {
      try { if (ui.menuTab === 'bag') ui.renderBag(); } catch (e) { /* 무시 */ }
    }).catch(() => {}).then(() => _bootVrmSettled());
  } else _bootVrmSettled();
}, 140);

/* ============================================================
 * v1.28.66 — 부팅 최적화: 스플래시가 먼저 그려진 뒤 청크/비동기 초기화
 *   ① PMREM 환경맵(첫 WebGL 사용·컴파일)  ② 대형 CanvasTexture(2048×512 등) 지연 페인트(10ms 청크)
 *   ③ 해변·네온 코트 지연 생성  ④ renderer.compile(scene, camera) 셰이더 사전 컴파일 + 첫 렌더 프라임
 *   → 끝나면 스플래시 ready(100% → 페이드아웃) 및 메인 rAF 루프 시작.
 *   실측 지표는 window.__SR_PERF 에 남깁니다.
 * ============================================================ */
const _warmPerf = window.__SR_PERF = {
  t0: +(window.__SR_T0 || 0).toFixed(1),
  bootAt: Math.round(performance.now()),
  bootFromNav: Math.round(performance.now() - (window.__SR_T0 || 0)),
  deferredTotal: DEFERRED_TEX_TOTAL,
  deferredLeft: DEFERRED_TEX.length,
  phases: [], chunks: 0, warmDoneAt: 0, warmTotal: 0, taskMs: {},
  /* v1.28.76 — Galaxy A25 초반 렉 최적화: 픽셀비 상한 1.75 · 스플래시 닫히기 전 compile+프라임 실측 */
  dpr: +renderer.getPixelRatio().toFixed(2), dprCap: +dprCap().toFixed(2), devicePixelRatio: +(window.devicePixelRatio || 1).toFixed(2),
  compileBeforeSplash: false, splashClosedAt: 0,
};
const _warmMark = (name, t0) => { _warmPerf.phases.push({ name, ms: +(performance.now() - t0).toFixed(1), at: Math.round(performance.now()) }); };
let _warmDone = false;
let _rafLoopStarted = false;
window.__SR_WARM_DONE = false;
function _startRafLoop() {
  if (_rafLoopStarted) return;
  _rafLoopStarted = true;
  sweepForceSinglePass(scene);
  const raf = () => { requestAnimationFrame(raf); frame(); };
  requestAnimationFrame(raf);
}
/* 셰이더 사전 컴파일(로딩 중 renderer.compile) — 재질별 프로그램을 미리 만들어 첫 랠리 끊김 제거 */
function warmShaders() {
  try { renderer.compile(scene, camera); } catch (e) { /* 일부 구형 환경 무시 */ }
}
/* v1.28.83 — 부팅 멈춤(메인 스레드 롱태스크) 수정:
 *  예전에는 웜업과 VRM 부착 직후 renderer.compile(scene, camera) 을 동기 호출해 한 프레임에 셰이더 수십 개를
 *  컴파일·링크했습니다. 소프트웨어 GL(SwiftShader)·저가 GPU(드라이버가 linkProgram/getShaderInfoLog 에서 컴파일 완료를 기다림)
 *  에서는 이 순간 메인 스레드가 ~19초+~18초 멈춰 스플래시가 얼어붙었습니다(실기기·원격 브라우저 "게임이 안 들어가져").
 *  이제 compileAsync(KHR_parallel_shader_compile 폴링)로 rAF 를 양보하며 컴파일하고, 완료(또는 timeoutMs) 후 resolve 합니다.
 *  미지원 환경에서는 동기 컴파일로 폴백합니다. */
function compileSceneAsync(timeoutMs) {
  return new Promise((resolve) => {
    let done = false;
    const fin = (how) => { if (done) return; done = true; resolve(how); };
    /* v1.28.91 — three 의 compileAsync(KHR_parallel_shader_compile 폴링)는 폴링 중 머티리얼이 교체(VRM 부착·보스 유니폼 등)되면
     *  currentProgram 이 undefined 가 되어 setTimeout 안에서 uncaught TypeError(isReady) 를 던졌습니다(간헐 콘솔 오류).
     *  폴링 없이 rAF 한 프레임 양보 후 renderer.compile 로 동기 컴파일하고 완료를 알립니다(타이머 폴링 없음). */
    requestAnimationFrame(() => {
      try { warmShaders(); fin('ready'); } catch (e) { fin('error'); }
    });
    if (timeoutMs) setTimeout(() => fin('timeout'), timeoutMs);
  });
}
let _warmCompile = null;
const _warmT0 = performance.now();
/* v1.28.91 — 첫 로딩 단축: 스플래시 웜업은 '로비에 지금 보이는 것'만 먼저 끝냅니다.
 *   ① env(환경맵)  ② 대형 지연 텍스처(16ms 청크)  ③ VRM 부착 대기(최대 6.5초)  ④ 로비 컴파일 + 프라임 1프레임
 *  비선택 코트(해변·네온·선셋·블로섬) 생성·재컴파일·라이벌 VRM 은 _postLobbyWarm() 이 로비가 열린 뒤 유휴 시간에 합니다.
 *  (VRM 이 아직 안 붙었으면 기다렸다가 붙은 뒤 한 번에 컴파일 → VRM 셰이더·텍스처 이중 컴파일 제거 · 구형 도형은 계속 숨김) */
const _warmTasks = [
  { name: 'env', run: () => { const t = performance.now(); gym.ensureEnv(); _warmMark('env', t); } },
  { name: 'deferred-tex', run: () => {
      const r = paintDeferredAtMost(24);
      _warmPerf.deferredLeft = r.remaining;
      return r.remaining > 0;   // 남으면 다음 프레임에 계속
    } },
  /* v1.28.91 — 짧게(최대 1.5초) VRM 부착을 기다린 뒤 gym 프라임: VRM 파싱이 무거운 프라임 뒤에 갈히지 않게 */
  { name: 'vrm-boot', run: () => {
      if (!isVrmAvatar(avatarId()) || _bootVrmDone) return false;
      return (performance.now() - _warmT0 < 1500);
    } },
  { name: 'compile', run: () => {
      const t = performance.now();
      if (!TESTMODE) {
        /* v1.28.83 — 비동기 컴파일: 한 프레임에 몰지 않고 rAF 를 양보하며 완료를 기다립니다(최대 10초 상한) */
        if (!_warmCompile) {
          _warmCompile = { t0: t, done: false, how: 'pending' };
          compileSceneAsync(10000).then((how) => {
            _warmCompile.done = true; _warmCompile.how = how; _warmCompile.ms = +(performance.now() - _warmCompile.t0).toFixed(1);
            _warmMark('compileAsync:' + how, t);
          });
        }
        if (!_warmCompile.done && performance.now() - _warmCompile.t0 < 10000) return true;
      }
      /* v1.28.76 — 스플래시가 닫히기 전에 셰이더 컴파일 + 가벼운 1프레임 프리웜업(첫 랠리·첫 메뉴 스터터링 제거) */
      renderer.render(scene, camera);
      window.__SR_BOOT_DEFER_RENDER = false;
      _warmPerf.compileBeforeSplash = !(window.__SPLASH && window.__SPLASH.hidden === true && window.__SPLASH.closed === true);
      _warmPerf.compileAsync = _warmCompile ? { how: _warmCompile.how, ms: _warmCompile.ms || null } : null;
      _warmPerf.vrmInPrime = !!(vrmCtl && vrmCtl.holder && vrmCtl.holder.visible);
      _warmMark('compilePrime', t);
    } },
  /* v1.28.91 — VRM 부착·비동기 컴파일이 끝나면 스플래시를 닫기 전에 VRM 포함 로비 프레임을 한 장 더 그립니다.
   *  (gym 프라임 + VRM 프레임을 나눠서 한 프레임이 수초로 길어지지 않게 — 소프트웨어 GL 장시간 롱태스크 방지)
   *  VRM 이 6.5초 안에 안 오면 그리지 않고 넘겨 타임아웃 폴백·안전망(_finishWarm)에 맡깁니다. */
  { name: 'vrm-frame', run: () => {
      if (!isVrmAvatar(avatarId()) || !_bootVrmDone) return (performance.now() - _warmT0 < 6500);
      if (!vrmCtl) return false;                                  // 오프라인·실패 폴백: 그릴 VRM 없음
      if (!_bootVrmCompiled) return (performance.now() - _warmT0 < 12000);
      if (!_vrmFrameDone) {
        _vrmFrameDone = true;
        if (TESTMODE) return false;
        if (vrmCtl.holder) vrmCtl.holder.visible = true;
        const t = performance.now();
        renderer.render(scene, camera);
        _warmMark('vrmFrame', t);
      }
      return false;
    } },
];
let _warmIdx = 0;
/* v1.28.76 — 기본 캐릭터 시우: 스플래시가 닫히기 전에 시우 VRM 이 로비에 부착되도록 맞춥니다.
 *  · 부팅 직후 140ms 뒤 1회 로딩(스플래시 첫 프레임은 먼저 그림) · warmVrmGpu rAF 분산 유지
 *  · 실패·오프라인·3.5초 초과 시에는 기다리지 않고 스플래시를 닫고 절차형 Athlete 로 조용히 폴백 */
let _bootVrmDone = false;
let _bootVrmCompiled = false;
let _vrmFrameDone = false;
const _bootVrmWaiters = [];
function _bootVrmSettled() {
  if (_bootVrmDone) return;
  _bootVrmDone = true;
  const ws = _bootVrmWaiters.splice(0);
  ws.forEach((fn) => { try { fn(); } catch (e) { /* 무시 */ } });
}
/* v1.28.91 — 로비가 '실제로 열린' 직후(스플래시 페이드아웃 완료) 1회 실행.
 *   · rAF 루프 시작: 예전에는 스플래시 ready 와 동시에 시작해서 페이드아웃 0.5초 동안
 *     무거운 첫 로비 프레임들이 스플래시 닫힘을 프레임 단위로 밀어냈습니다(느린 기기·소프트웨어 GL).
 *   · SW 에 로비 열림을 알림 → 필수 셸 외 자산(썸네일 34·상자 6·다른 VRM·기타 이미지)을 유휴에 백그라운드 캐시
 *   · 인게임 전용 워밍(비선택 코트·재컴파일·라이벌 VRM)을 유휴에 쪼개 실행 */
let _lobbyOpenHooked = false;
let _postWarmDone = false;
function _afterLobbyOpen() {
  if (!TESTMODE) _startRafLoop();
  try { initBackNav(); } catch (e) { /* 무시 */ }
  _warmPerf.lobbyOpenAt = Math.round(performance.now());
  try {
    const msg = { type: 'cs-lobby-ready', skipVrm: (isVrmAvatar(avatarId()) && !window.__SR_SW_AT_BOOT) ? avatarId() : null };
    const post = () => {
      const c = navigator.serviceWorker && navigator.serviceWorker.controller;
      if (!c) return false;
      c.postMessage(msg);
      return true;
    };
    /* 첫 방문: 로비가 열린 순간 SW 가 아직 활성화 전이면 controller 가 없을 수 있어 500ms 씩 재시도(최대 20초) */
    if (!post()) {
      let n = 0;
      const t = setInterval(() => { if (post() || ++n > 40) clearInterval(t); }, 500);
    }
  } catch (e) { /* 무시 */ }
  _postLobbyWarm();
  /* v1.28.91 — 신규 세이브 첫 실행: 첫 90초 온보딩(튜토리얼 → 상자 개봉 → 파츠 장착) 자동 시작 */
  try { setTimeout(() => { try { _maybeOnboard(); } catch (e) { /* 무시 */ } }, 650); } catch (e) { /* 무시 */ }
  /* v1.29.27 — 신규(튜토리얼 미완료) 방문자: 위 유휴 시간에 세아 VRM 프리로드 */
  try { scheduleTutorialVrmPreload(); } catch (e) { /* 무시 */ }
}
function _postLobbyWarm() {
  if (TESTMODE || _postWarmDone) return;
  _postWarmDone = true;
  const ric = (typeof window.requestIdleCallback === 'function') ? window.requestIdleCallback.bind(window) : null;
  const idle = (fn, timeout) => { if (ric) ric(fn, { timeout: timeout || 2500 }); else setTimeout(fn, 300); };
  const steps = [
    { name: 'post:lazyCourts', delay: 500, run: () => { const t = performance.now(); gym.warmSkins(); _warmMark('post:lazyCourts', t); } },
    { name: 'post:deferredTex', delay: 150, run: () => { let n = 0; while (DEFERRED_TEX.length && n < 6) { paintDeferredAtMost(12); n++; } _warmPerf.deferredLeft = DEFERRED_TEX.length; } },
    { name: 'post:compile', delay: 150, run: () => { compileSceneAsync(8000); } },
    /* v1.29.28 — 로비 유휴 시간에 전투 FX 셰이더·텍스처를 미리 준비(첫 랠리 중간 렉 0) */
    { name: 'post:fxWarm', delay: 400, run: () => { try { prewarmCombatFx(); } catch (e) { /* 무시 */ } } },
    { name: 'post:rivalVrm', delay: 2400, run: () => {
        try {
          if (!rivalVrmCtl && rivalVrmStatus !== 'loading' && rivalAvatarIdFor(avatarId())) syncRivalVrm();
        } catch (e) { /* 무시 */ }
      } },
  ];
  let i = 0;
  const next = () => {
    if (i >= steps.length) { _warmPerf.postWarmDoneAt = Math.round(performance.now()); return; }
    const s = steps[i++];
    setTimeout(() => idle(() => { try { s.run(); } catch (e) { /* 무시 */ } next(); }), s.delay);
  };
  next();
}
function _finishWarm() {
  if (_warmDone) return;
  _warmDone = true;
  window.__SR_WARM_DONE = true;
  _warmPerf.warmDoneAt = Math.round(performance.now());
  _warmPerf.warmTotal = _warmPerf.warmDoneAt - _warmPerf.bootAt;
  const _go = () => {
    /* TESTMODE(헤드리스 검증)에서는 고정 스텝(S.step·ff)만 쓰도록 rAF 루프를 시작하지 않습니다.
     * v1.28.91 — 프로덕션은 스플래시가 페이드아웃되어 hidden 이 된 순간(__SR_ON_SPLASH_HIDDEN) rAF 루프와 후속 워밍을 시작합니다.
     * (hidden 콜백이 오지 않는 ?splashhold=1 등에서는 900ms 뒤 한 번만 시작) */
    if (window.__SPLASH && window.__SPLASH.ready) {
      window.__SPLASH.ready();
      if (!TESTMODE) {
        window.__SR_ON_SPLASH_HIDDEN = () => { if (!_lobbyOpenHooked) { _lobbyOpenHooked = true; _afterLobbyOpen(); } };
        setTimeout(() => { if (!_lobbyOpenHooked) { _lobbyOpenHooked = true; _afterLobbyOpen(); } }, 900);
      } else { try { initBackNav(); } catch (e) { /* 무시 */ } try { scheduleTutorialVrmPreload(); } catch (e) { /* 무시 */ } }
    } else {
      ui.showBoot(false);
      if (!TESTMODE) { _startRafLoop(); _afterLobbyOpen(); } else { try { initBackNav(); } catch (e) { /* 무시 */ } try { scheduleTutorialVrmPreload(); } catch (e) { /* 무시 */ } }
    }
  };
  if (_bootVrmDone || !isVrmAvatar(avatarId())) { _go(); return; }
  let fired = false;
  const once = () => { if (fired) return; fired = true; _go(); };
  _bootVrmWaiters.push(once);
  /* v1.28.83 — 최대 6초: VRM 로드·파싱이 끝나는 순간 스플래시가 바로 열리며 시우/하린이 뜹니다.
   *  6초가 지나도 못 받으면(오프라인·초저속) 타임아웃으로 보고 절차형 선수로 폴백합니다.
   *  (로딩 중에는 loadAndAttachVrm 이 구형 도형을 숨겨 두므로 깜빡임이 없습니다) */
  setTimeout(() => {
    if (fired) return;
    if (!vrmCtl) {
      vrmLoadSeq++;
      vrmLoadP = null; vrmLoadId = null;
      vrmStatus = 'error'; vrmError = 'boot timeout';
      playerBody.body.visible = true;        // 진짜 실패/타임아웃일 때만 폴백 도형 표시
    }
    once();
  }, 6000);
}
function _warmStep() {
  try {
    const _wl = (window.__SR_WARM_LOG = window.__SR_WARM_LOG || []);
    _wl.push(['step', _warmIdx, Math.round(performance.now())]);
    if (_warmIdx >= _warmTasks.length) { _finishWarm(); return; }
    const task = _warmTasks[_warmIdx];
    const t0 = performance.now();
    let again = false;
    try { again = task.run() === true; } catch (e) { /* 청크 실패가 부팅을 막지 않게 */ }
    _wl.push(['ran', task.name, Math.round(performance.now())]);
    if (again) { _warmPerf.chunks += 1; }
    else { task.ms = +(performance.now() - t0).toFixed(1); _warmPerf.taskMs[task.name] = task.ms; _warmIdx += 1; }
    if (window.__SPLASH && window.__SPLASH.stage) window.__SPLASH.stage(34 + Math.round(64 * (_warmIdx / Math.max(1, _warmTasks.length))));
    _wl.push(['staged', Math.round(performance.now())]);
  } catch (e) { /* v1.28.83 — 어떤 예외에도 웜업 루프가 멈추지 않게 */ }
  requestAnimationFrame(_warmStep);
}
_warmPerf.tasks = _warmTasks.map((t) => t.name);
/* 스플래시가 화면에 한 프레임 그려진 뒤 웜업 시작 */
requestAnimationFrame(_warmStep);
/* v1.28.83 — 스플래시 무조건 해제 안전망(스티어링 제보: 느린 네트워크·decode 실패·WebGL 오류·저장값 파손 등 어떤 경우에도
 *  스플래시에 갇히지 않고 로비로 진입): ① 웜업이 9초 안에 끝나지 않으면 강제 종료 ② 15초까지 스플래시가 안 닫히면 즉시 닫기.
 *  rAF 가 멈춰 있어도 타이머는 동기 블로킹이 없어진 뒤(compileSceneAsync) 반드시 실행됩니다. */
setTimeout(() => { try { if (!_warmDone) _finishWarm(); } catch (e) { /* 무시 */ } }, 9000);
setTimeout(() => {
  try {
    if (!(window.__SPLASH && window.__SPLASH.closed)) {
      if (!_warmDone) { try { _finishWarm(); } catch (e) { /* 무시 */ } }
      if (window.__SPLASH && window.__SPLASH.finish) window.__SPLASH.finish();
      else ui.showBoot(false);
    }
  } catch (e) { /* 무시 */ }
}, 15000);

/* v1.28.52 — 설정 시트 '데이터 초기화(처음부터 다시)': 저장을 기본값으로 되돌리고 화면·라켓·랭크를 즉시 재적용 */
function resetGameData() {
  resetAll();
  G.trophyAnim = null;
  G.rival = null; G.online = null; G.match = null; G.matchStats = null;
  G.coinsEarned = 0; G.coinsPost = 0; G.hitstopT = 0;
  applyRankVisuals();
  applyRacket();
  syncStats();
  ui.closeSetup();
  ui.showPane('play');
  ui.refreshMenu();
  ui.setChips();
  if (!viewer.open) { updatePlayerBody(0, 0); updateMenuCam(0); renderer.render(scene, camera); }
  return { coins: save.coins, keys: save.keys, trophy: save.trophy, skins: ownedSkins().length };
}

/* ============================================================
 * v1.28.91 — 뒤로 가기(삼성 하단 < · Android 하드웨어 백 · 브라우저 back) 통합 처리
 *  · 열린 모달(가방/상점/혜택/설정/도전/확률표/획득 방법/닉네임/3D 뷰어 …) → 최상위 한 단계만 닫기(전 화면으로)
 *  · 인게임 시합 중 → 일시정지 모달(일시정지 중 또 누르면 계속하기)
 *  · 로비(최상단) → '정말 종료할까요?' 확인 모달 [취소] 유지 / [확인] 앱 종료
 *  · history.pushState 센티널 + popstate 로 브라우저/웹뷰 back 가로채기 · APK 는 window.__csHandleBack() 호출
 * ============================================================ */
let _backInited = false, _backExiting = false, _backLast = '', _backCount = 0;
function _isOverlayOpen(el) { return !!(el && el.classList && el.classList.contains('overlay') && el.id && !el.classList.contains('hidden')); }
function _topModalId() {
  /* DOM 순서상 마지막에 보이는 overlay = 가장 위에 쌓인 모달(동적 모달은 body 끝에 append) */
  const all = document.querySelectorAll('.overlay');
  for (let i = all.length - 1; i >= 0; i--) { if (_isOverlayOpen(all[i])) return all[i].id; }
  return '';
}
function _clickId(id) { const b = document.getElementById(id); if (b) { try { b.click(); return true; } catch (e) { /* 무시 */ } } return false; }
function _closeTopModal(id) {
  switch (id) {
    case 'exit-confirm': hideExitConfirm(); return 'exit-confirm-cancel';
    case 'reset-confirm': { const o = document.getElementById('reset-confirm'); if (o) o.classList.add('hidden'); return 'reset-confirm'; }
    case 'pause': setPause(false); return 'pause-resume';
    case 'result': if (!_clickId('to-menu-btn')) goMenu(); return 'result-menu';
    case 'tutend': _clickId('tutend-ok'); return 'tutend-ok';
    case 'trainend': if (!_clickId('trainend-ok')) { const o = document.getElementById('trainend'); if (o) o.classList.add('hidden'); } return 'trainend-ok';
    case 'levelup': if (!_clickId('lu-ok')) ui.hideLevelUp(); return 'levelup';
    case 'chestopen': ui.closeChestReward(true); return 'chestopen';
    case 'sharecard': ui.closeShareCard(); return 'sharecard';
    case 'setup': ui.closeSetup(); return 'setup';
    /* v1.29.24 — 3D 보기(라켓 뷰어) 뒤로가기: overlay 를 hidden 으로만 숨기면 엔진(rAF·WebGL·사운드)이 계속 살아 있었습니다.
     *  반드시 viewer.close() 로 dispose 까지 수행합니다. */
    case 'racket-viewer': if (viewer && viewer.open) { try { viewer.close(); } catch (e) { /* 무시 */ } } else { const o = document.getElementById('racket-viewer'); if (o) o.classList.add('hidden'); } return 'viewer';
    case 'tut-guide-modal': ui.closeTutGuide(); return 'tut-guide-modal';
    case 'skills': ui.closeSkills(); return 'skills';
    case 'train': ui.closeTrain(); return 'train';
    case 'benefit': ui.closeBenefit(); return 'benefit';
    case 'nickmodal': ui.closeNickModal(); return 'nickmodal';
    case 'shop': ui.closeShop(); return 'shop';
    case 'keychest': ui.closeKeyChest(); return 'keychest';
    case 'shop-guide': ui.closeShopGuide(); return 'shop-guide';
    case 'odds-modal': ui.closeOddsSheet(); return 'odds-modal';
    case 'key-info': ui.closeKeyInfo(); return 'key-info';
    case 'challenge': ui.closeChallengeSheet(); return 'challenge';
    /* v1.29.24 — 파편 합성 결과 팝업도 뒤로가기로 닫힘 */
    case 'craft-result': if (ui.closeCraftResult) ui.closeCraftResult(); else { const o = document.getElementById('craft-result'); if (o) o.classList.add('hidden'); } return 'craft-result';
    /* v1.29.24 — 파편 합성 시트·트로피 로드 시트도 전용 닫기 함수로(내부 열림 플래그 정리) */
    case 'evolve-modal': if (ui.closeEvolveSheet) ui.closeEvolveSheet(); else { const o = document.getElementById('evolve-modal'); if (o) o.classList.add('hidden'); } return 'evolve-modal';
    /* v1.29.24 — ✨ 도감 보유효과 상세 모달 */
    case 'coll-modal': if (ui.closeCollectionSheet) ui.closeCollectionSheet(); else { const o = document.getElementById('coll-modal'); if (o) o.classList.add('hidden'); } return 'coll-modal';
    case 'trophyroad': if (ui.closeTrophyRoad) ui.closeTrophyRoad(); else { const o = document.getElementById('trophyroad'); if (o) o.classList.add('hidden'); } return 'trophyroad';
    case 'tactic-sheet': ui.closeTacticSheet(); return 'tactic-sheet';
    case 'room': if (online && online.leave) online.leave('방을 나갔습니다'); return 'room-leave';
    case 'online': if (online && online.closeLobby) online.closeLobby(); return 'online-close';
    case 'matchq': _clickId('mq-cancel'); return 'matchq-cancel';
    case 'matchmake': if (!_clickId('mm-cancel')) { try { cancelMatchQueue(); } catch (e) { /* 무시 */ } } return 'matchmake-cancel';
    case 'netbanner': _clickId('netbanner-btn'); return 'netbanner';
    case 'setbreak': { const o = document.getElementById('setbreak'); if (o) o.classList.add('hidden'); return 'setbreak'; }
    default: { const o = document.getElementById(id); if (o) o.classList.add('hidden'); return 'generic:' + id; }
  }
}
/* ============================================================
 * v1.29.24 — 모달 접근성 2차: 포커스 저장/복원 · Tab 가둠 · Escape 닫기 일관성
 *   · 모든 overlay(동적 생성 모달 포함)가 열리면 첫 조작 요소로 포커스, 닫히면 이전 포커스로 복원
 *   · Escape 는 뒤로가기와 같은 경로(_closeTopModal)로 최상위 모달 1단계만 닫기
 *   · 신규 설치 온보딩·강제 튜토리얼 중에는 Escape 로 닫지 않음(잠금 유지) — 종료 확인만 허용
 * ============================================================ */
const _a11y = { inited: false, active: '', last: '', opens: 0, closes: 0, esc: 0, locked: 0, prevFocus: null };
function _modalFocusables(el) {
  if (!el) return [];
  let list = [];
  try { list = Array.prototype.slice.call(el.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')); } catch (e) { list = []; }
  return list.filter((n) => !n.disabled && !n.closest('.hidden') && n.getAttribute('aria-hidden') !== 'true' && n.offsetParent !== null);
}
function _a11yFocusModal(el) {
  if (!el) return false;
  const f = _modalFocusables(el)[0];
  if (f) { try { f.focus({ preventScroll: true }); return true; } catch (e) { /* 무시 */ } }
  try { el.setAttribute('tabindex', '-1'); el.focus({ preventScroll: true }); return true; } catch (e) { return false; }
}
function _a11yScan() {
  const top = _topModalId();
  if (top === _a11y.active) return;
  if (_a11y.active) {
    _a11y.closes += 1; _a11y.last = _a11y.active; _a11y.active = '';
    try { const p = _a11y.prevFocus; _a11y.prevFocus = null; if (p && p.isConnected && p.focus) p.focus({ preventScroll: true }); } catch (e) { /* 무시 */ }
  }
  if (top) {
    _a11y.opens += 1; _a11y.active = top;
    try { const a = document.activeElement; _a11y.prevFocus = (a && a !== document.body) ? a : null; } catch (e) { _a11y.prevFocus = null; }
    const el = document.getElementById(top);
    try { requestAnimationFrame(() => { if (_a11y.active === top) _a11yFocusModal(el); }); } catch (e) { _a11yFocusModal(el); }
  }
}
function initModalA11y() {
  if (_a11y.inited) return;
  _a11y.inited = true;
  try {
    let pending = false;
    const mo = new MutationObserver((muts) => {
      let hit = false;
      for (let i = 0; i < muts.length && !hit; i++) {
        const m = muts[i];
        if (m.type === 'attributes') { if (m.target && m.target.classList && m.target.classList.contains('overlay')) hit = true; }
        else if (m.addedNodes && m.addedNodes.length) {
          for (let k = 0; k < m.addedNodes.length; k++) {
            const n = m.addedNodes[k];
            if (n.nodeType === 1 && (n.classList.contains('overlay') || (n.querySelector && n.querySelector('.overlay')))) hit = true;
          }
        }
      }
      if (!hit || pending) return;
      pending = true;
      setTimeout(() => { pending = false; try { _a11yScan(); } catch (e) { /* 무시 */ } }, 0);
    });
    mo.observe(document.body, { subtree: true, attributes: true, attributeFilter: ['class'], childList: true });
  } catch (e) { /* 무시 */ }
  /* Escape — 뒤로가기와 같은 경로로 최상위 모달만 닫기(강제 튜토리얼·온보딩 중에는 잠금 유지) */
  window.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) {
      const nm = document.getElementById('nickmodal');
      if (nm && !nm.classList.contains('hidden')) { try { ui.closeNickModal(); } catch (er) { /* 무시 */ } e.preventDefault(); e.__csModalEsc = true; }
      return;
    }
    const exOv = document.getElementById('exit-confirm');
    if (exOv && !exOv.classList.contains('hidden')) { e.preventDefault(); e.__csModalEsc = true; hideExitConfirm(); return; }
    const id = _topModalId();
    if (!id || id === 'pause') return;   /* pause 는 기존 Escape 토글 유지 */
    const locked = (typeof onboard !== 'undefined' && onboard) || (G.tutorial && G.tutorial.forced);
    if (locked && id !== 'exit-confirm') { _a11y.locked += 1; e.preventDefault(); e.__csModalEsc = true; return; }
    e.preventDefault(); e.__csModalEsc = true;
    _a11y.esc += 1;
    try { const act = _closeTopModal(id); _backLast = act; G.backLast = act; } catch (er) { /* 무시 */ }
    try { _a11yScan(); } catch (er) { /* 무시 */ }
  }, true);
  /* Tab 가둠 — 모달이 열린 동안 포커스가 모달 밖으로 나가지 않게 */
  window.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab' || !_a11y.active) return;
    const el = document.getElementById(_a11y.active);
    if (!el) return;
    const list = _modalFocusables(el);
    if (!list.length) return;
    const first = list[0], last = list[list.length - 1];
    const cur = document.activeElement;
    if (e.shiftKey && (cur === first || !el.contains(cur))) { e.preventDefault(); try { last.focus(); } catch (er) { /* 무시 */ } }
    else if (!e.shiftKey && (cur === last || !el.contains(cur))) { e.preventDefault(); try { first.focus(); } catch (er) { /* 무시 */ } }
  }, true);
  window.addEventListener('focusin', () => { try { const id = _topModalId(); if (id && _a11y.active !== id) _a11yScan(); } catch (e) { /* 무시 */ } });
  _a11yScan();
}
window.__csA11y = {
  init: () => { try { initModalA11y(); } catch (e) { /* 무시 */ } return _a11y.inited; },
  state: () => ({ inited: _a11y.inited, active: _a11y.active, last: _a11y.last, opens: _a11y.opens, closes: _a11y.closes, esc: _a11y.esc, locked: _a11y.locked }),
  focusables: (id) => _modalFocusables(document.getElementById(id)).length,
  activeInModal: () => { try { const el = document.getElementById(_a11y.active); return !!(el && el.contains(document.activeElement)); } catch (e) { return false; } },
};
function showExitConfirm() {
  const ov = document.getElementById('exit-confirm');
  if (!ov) return false;
  ov.classList.remove('hidden');
  return true;
}
function hideExitConfirm() { const ov = document.getElementById('exit-confirm'); if (ov) ov.classList.add('hidden'); return true; }
function performExitApp() {
  /* [확인] — APK 래퍼(Android.exitApp / __csExitApp)가 있으면 그쪽으로, 웹은 window.close() → history.back() */
  _backExiting = true;
  hideExitConfirm();
  try { if (window.Android && typeof window.Android.exitApp === 'function') { window.Android.exitApp(); return true; } } catch (e) { /* 무시 */ }
  try { if (typeof window.__csExitApp === 'function' && window.__csExitApp !== performExitApp) { window.__csExitApp(); } } catch (e) { /* 무시 */ }
  try { window.close(); } catch (e) { /* 무시 */ }
  setTimeout(() => { try { history.back(); } catch (e) { /* 무시 */ } }, 80);
  return true;
}
/* 모달 1단계 → 뷰어 → 가방/강화 화면 → 인게임 일시정지 → 로비 종료 확인 */
function handleBackStep() {
  _backCount += 1;
  /* v1.29.24 — 종료 확인 모달이 열려 있으면 뒤로가기는 그것만 닫는다(다른 모달 위에 떠도 우선) */
  { const ex0 = document.getElementById('exit-confirm'); if (ex0 && !ex0.classList.contains('hidden')) { hideExitConfirm(); _backLast = 'exit-confirm-cancel'; G.backLast = _backLast; return { handled: true, action: 'exit-confirm-cancel', exited: false }; } }
  const ov = _topModalId();
  /* v1.29.24 — 강제 튜토리얼·온보딩 잠금 중에는 뒤로가기로 모달을 닫지 않고 종료 확인만(Escape 와 동일) */
  const _tutLock = (typeof onboard !== 'undefined' && !!onboard) || !!(G.tutorial && G.tutorial.forced);
  if (ov) {
    if (_tutLock && ov !== 'exit-confirm' && ov !== 'pause') { showExitConfirm(); _backLast = 'exit-confirm-forced'; G.backLast = 'exit-confirm-forced'; return { handled: true, action: 'exit-confirm-forced', exited: false }; }
    const act = _closeTopModal(ov); _backLast = act; G.backLast = act; return { handled: true, action: act, exited: false };
  }
  /* v1.29.24 — 신규 설치 온보딩·첫 튜토리얼 중 뒤로가기: 절대 닫히지 않고 종료 확인 모달만 */
  if (onboard || (G.tutorial && G.tutorial.forced)) {
    showExitConfirm(); _backLast = 'exit-confirm-forced'; G.backLast = 'exit-confirm-forced';
    return { handled: true, action: 'exit-confirm-forced', exited: false };
  }
  if (viewer && viewer.open) { try { viewer.close(); } catch (e) { /* 무시 */ } _backLast = 'viewer'; G.backLast = 'viewer'; return { handled: true, action: 'viewer', exited: false }; }
  /* v1.29.24 — 인게임 일시정지를 가방/성장 탭 복귀보다 먼저: 시합 중 뒤로가기는 항상 일시정지 모달 */
  if (G.phase !== 'menu' && G.phase !== 'over' && (G.match || G.tutorial || G.feeder)) {
    setPause(true); _backLast = 'pause-open'; G.backLast = 'pause-open';
    return { handled: true, action: 'pause-open', exited: false };
  }
  if (ui.menuTab === 'bag' || ui.menuTab === 'grow') { ui.showPane('play'); _backLast = 'pane-play'; G.backLast = 'pane-play'; return { handled: true, action: 'pane-play', exited: false }; }
  showExitConfirm();
  _backLast = 'exit-confirm'; G.backLast = 'exit-confirm';
  return { handled: true, action: 'exit-confirm', exited: false };
}
function _backSentinel() { try { history.pushState({ cs: 'back' }, ''); } catch (e) { /* 무시 */ } }
function initBackNav() {
  if (_backInited) return;
  _backInited = true;
  window.addEventListener('popstate', () => {
    if (_backExiting) return;
    try { handleBackStep(); } catch (e) { /* 무시 */ }
    if (!_backExiting) _backSentinel();
  });
  const cv = document.getElementById('exit-cancel'); if (cv) cv.addEventListener('click', () => { try { sfx.ui(); } catch (e) { /* 무시 */ } hideExitConfirm(); });
  const ok = document.getElementById('exit-ok'); if (ok) ok.addEventListener('click', () => { try { sfx.ui(); } catch (e) { /* 무시 */ } performExitApp(); });
  const ex = document.getElementById('exit-confirm'); if (ex) ex.addEventListener('click', (e) => { if (e.target === ex) hideExitConfirm(); });
  try { initModalA11y(); } catch (e) { /* 무시 */ }
  _backSentinel();
}
/* APK WebView onBackPressed → 이 함수가 true 를 반환하면 웹앱이 처리한 것(모달 닫기·일시정지·종료 확인) */
window.__csHandleBack = () => {
  try {
    if (_backExiting) return true;
    const r = handleBackStep();
    _backSentinel();
    return !!(r && r.handled);
  } catch (e) { return false; }
};
window.__csExitApp = () => performExitApp();
window.__csBackState = () => ({ inited: _backInited, last: _backLast, count: _backCount, exiting: _backExiting, topModal: _topModalId(), exitOpen: !!((document.getElementById('exit-confirm') || {}).classList && !document.getElementById('exit-confirm').classList.contains('hidden')), phase: G.phase, pause: !!G.pause, tab: ui.menuTab || 'play', viewer: !!(viewer && viewer.open), hist: history.length });

/* 디버그·검증용 */
window.__ONLINE = online;
try {
  const mmC = document.getElementById('mm-cancel');
  if (mmC) mmC.addEventListener('click', () => { try { sfx.ui(); } catch (e) {} cancelMatchQueue(); });
} catch (e) { /* 무시 */ }
window.__SR = {
  G, P, save, opponent, rig: null, input,
  body: () => playerBody,
  /* v1.28.83 — 검증용: VRM 아바타 객체(뼈·라켓 그립 실측) */
  vrm: () => vrmCtl,
  rivalVrm: () => rivalVrmCtl,
  camObj: () => camera,
  G_: () => G,
  /* v1.28.91 — 🛒 상점 검증용: 오늘의 상점 6칸 계산 · 상자 즉시 열기 가격 · 배지 개수 */
  shop: {
    offers: (ms) => dailyShopOffers(ms),
    buy: (i, ms) => buyDailyOffer(i, ms),
    price: (id) => SHOP_CHEST_KEYS[id] || 0,
    badge: () => shopBadgeCount(),
    uid: () => ui,
    /* v1.29.24 — 상점 파츠 3D 미리 입어보기 검증용 */
    tryOn: (i) => ui.openShopTryOn(i),
    tryOnState: () => ui.tryOnState(),
    tryOnSmash: () => ui.shopTryOnSmash(),
    tryOnBuy: () => ui.shopTryOnBuy(),
    tryOnClose: () => ui.closeShopTryOn(),
    /* v1.29.24 — 전 파츠 가격표 통일 검증용 */
    partPrice: (slot, id) => partPrice(slot, id),
    priceByGrade: () => Object.assign({}, PART_PRICE_BY_GRADE),
    allParts: () => { const out = []; Object.keys(PARTS).forEach((sl) => PARTS[sl].forEach((r) => out.push({ slot: sl, id: r[0], name: r[1], price: r[4], rarity: r[5] }))); return out; },
    bodies: () => Object.keys(BODIES).map((id) => ({ id, price: BODIES[id].price, rarity: BODY_RARITY[id] })),
    howto: () => Object.assign({}, SKIN_HOWTO),
    howtoOf: (skinId) => skinHowToGet(skinId),
    partCoinPrice: () => DAILY_SHOP_PART_PRICE,
  },
  /* v1.29.24 — 비매품 프리미엄 등급 박스 3종 · 리그별 잭팟 드롭 검증용 */
  premium: {
    types: () => PREMIUM_BOX_ORDER.map((id) => {
      const d = CHEST_TYPES[id];
      return { id, name: d.name, short: d.short, icon: d.boxIcon, img: d.img, grades: Object.assign({}, d.grades), exhausted: Object.assign({}, d.exhausted),
        color: d.color, edge: d.edge, keyCost: d.keyCost, unlockSec: d.unlockSec, premium: !!d.premium, odds: premiumBoxOdds(id), inShop: SHOP_CHEST_KEYS[id] != null };
    }),
    odds: (id) => premiumBoxOdds(id),
    dropTable: (i) => premiumDropTable(i),
    dropTables: () => ARENAS.map((a, i) => Object.assign({ index: i, arena: a.id }, premiumDropTable(i))),
    roll: (i, rng) => rollPremiumDrop(i, rng),
    winDrop: (rng) => premiumWinDrop(rng),
    award: (type, opt) => { const r = awardPremiumChest(type, opt || {}); try { ui.renderChests(); ui._updateTopBar(); } catch (e) {} return r; },
    open: (type, opt) => openChestDirect(type, opt || {}),
  },
  /* v1.28.91 — 124피스 · 온보딩 · 매칭 큐 · 로비 모드 · 가방 캐릭터 히어로 검증용 */
  pieces: {
    total: () => PIECE_TOTAL,
    all: () => ALL_PIECES.map((p) => ({ id: p.id, skinId: p.skinId, part: p.part, name: p.name, rarity: p.rarity, grade: p.grade })),
    ofSkin: (sid) => skinPiecesOf(sid),
    owned: () => ownedPieces(),
    ownedCount: () => ownedPieceCount(),
    ownedOf: (pid) => pieceOwned(pid),
    partCount: (sid) => skinPartCount(sid),
    equip: (pid) => { const r = equipSkinPiece(pid); if (r.ok) { applyRacket(); ui.refreshMenu(); if (ui.menuTab === 'bag') ui.renderBag(); } return r; },
    grant: (pid) => { const r = grantSkinPiece(pid); ui.refreshMenu(); return r; },
    equipped: (part) => equippedPieceOf(part),
    isEquipped: (pid) => isPieceEquipped(pid),
    fullSets: () => ownedSkins(),
  },
  onboarding: {
    state: () => ({ active: !!onboard, step: onboard ? onboard.step : null, stepNow: G.onboardStep || null, info: G.onboardInfo || null, newbie: onboardIsNewbie(), ui: ui.obSpotState(),
      blocked: G.onboardBlocked || 0,
      giftPieceId: (save.onboard && save.onboard.giftPieceId) || '', stepPieceId: onboard ? onboard.pieceId : null,
      chestSlot: onboard ? onboard.chestSlot : -1, bagGiftPiece: ui.bagGiftPiece || '',
      tab: ui.menuTab || '', bagMainTab: ui.bagMainTab || '',
      flags: { done: !!(save.flags && save.flags.onboardDone), tutorialDone: !!(save.flags && save.flags.tutorialDone), skipped: !!(save.flags && save.flags.tutorialSkipped) } }),
    start: () => _maybeOnboard(false),
    skip: () => onboardSkip(),
    force: () => { onboard = null; ui.hideObSpot(); save.flags = save.flags || {}; save.flags.tutorialDone = false; save.flags.onboardDone = false; save.flags.tutorialSkipped = false; save.record.matches = 0; save.record.wins = 0; save.profile.level = 1; save.chests.opened = 0; persist(); return _maybeOnboard(true); },
    completeTutorial: () => finishTutorial('clear'),
    chestTap: (i) => onboardChestTap(i),
  },
  matchQueue: {
    start: (opt) => queueQuickMatch(opt || {}),
    cancel: () => cancelMatchQueue(),
    state: () => ({ active: !!(onboard ? false : (_mmState && _mmState.active)), done: !!(_mmState && _mmState.done), dur: _mmState ? _mmState.dur : 0, warm: _mmState ? _mmState.warm : null, ui: ui.matchQueueState() }),
  },
  lobbyMode: {
    get: () => lobbyMode(),
    set: (m) => { save.settings.lobbyMode = m === '3d' ? '3d' : '2d'; persist(); onLobbyModeChange(lobbyMode()); return lobbyMode(); },
    state: () => ({ mode: lobbyMode(), paused: isLobby2D(), menu3d: !!(document.getElementById('menu') && document.getElementById('menu').classList.contains('lobby3d')),
      keyartShow: (() => { const k = document.getElementById('lobby-keyart'); if (!k) return false; const cs = getComputedStyle(k); return cs.display !== 'none' && cs.visibility !== 'hidden'; })(),
      renders: G.lobbyRenders || 0, pausedFrames: G.lobbyRendersPaused || 0 }),
  },
  bagChar: { talk: () => ui.triggerBagCharTalk(), state: () => ui.bagCharTalkState() },
  resultTip: () => ui._lastTip || null,
  /* v1.28.76 — 가방 캐릭터(시우·하린 2톱): 전환 · 저장값 · 지연 로딩 VRM 상태(검증용) */
  setAvatar: (id, opt) => applyAvatarPersist(id, opt),
  avatar: () => avatarId(),
  gender: () => (save.playerGender === 'female' ? 'female' : 'male'),
  vrmState: () => ({
    avatar: avatarId(), status: vrmStatus, error: vrmError, loaded: !!vrmCtl, loading: vrmStatus === 'loading',
    bodyVisible: playerBody.body.visible, rootVisible: playerBody.root.visible,
    ctl: vrmCtl ? vrmCtl.state() : null,
    warm: vrmWarmInfo,
    bootVrmDone: _bootVrmDone,
    /* v1.28.76 — AI 상대 라이벌 VRM 상태(반대 모델 · 크림슨 틴트) */
    rival: {
      want: currentRivalVrmWant(), id: rivalVrmId, status: rivalVrmStatus, error: rivalVrmError, loaded: !!rivalVrmCtl,
      attached: !!(rivalVrmCtl && rivalVrmCtl.attached), bodyVisible: opponent.athlete.body.visible, warm: rivalVrmWarmInfo,
      ctl: rivalVrmCtl ? rivalVrmCtl.state() : null,
      boss: !!(G.rival && G.rival.boss), bossSlot: (G.rival && G.rival.boss) ? (G.rival.bossSlot | 0) : -1,
      bossWho: (G.rival && G.rival.boss) ? (G.rival.boss.who || '') : '', photo: (G.rival && G.rival.boss) ? (G.rival.boss.photo || '') : '',
    },
  }),
  fever: feverTap, tech: techTap, rival: startRival, rematch,
  dna: () => dnaSummary(G.matchStats && G.matchStats.dna),
  progress: { expInfo, missionRows, codexInfo, rivalRows, techRows, skillRows, skillPoints, skillLevel, equippedSkill },
  /* v1.28 — 액티브 스킬 검증용 */
  skillTap,
  skillState: () => skillDebugState(),
  skills: {
    rows: () => skillRows(),
    up: (id) => upgradeSkill(id),
    equip: (id) => equipSkill(id),
    tap: () => skillTap(),
    open: () => ui.openSkills(),
    close: () => ui.closeSkills(),
    state: () => skillDebugState(),
  },
  head: () => { const v = new THREE.Vector3(); rig.headWorld(v); const p = v.clone().project(camera); return { x: p.x, y: p.y, z: p.z, world: v.toArray(), pos: rig.root.position.toArray(), quat: rig.root.quaternion.toArray(), scale: rig.root.scale.toArray() }; },
  /* v1.28.50 — 메인 메뉴 3D 선수 프레이밍 검증: 머리·얼굴·어깨·가슴·골반·발·라켓과 실루엣 바운드를 CSS px 로 */
  menuProj: () => {
    const v = new THREE.Vector3();
    const toPx = () => ({ x: +((v.x * 0.5 + 0.5) * innerWidth).toFixed(1), y: +((-v.y * 0.5 + 0.5) * innerHeight).toFixed(1), z: +v.z.toFixed(4) });
    const loc = (obj, x, y, z) => { v.set(x, y, z); obj.localToWorld(v); v.project(camera); return toPx(); };
    const obj = (o) => { o.getWorldPosition(v); v.project(camera); return toPx(); };
    const bb = new THREE.Box3().setFromObject(playerBody.root);
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).project(camera);
      const p = toPx();
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x; if (p.y < y0) y0 = p.y; if (p.y > y1) y1 = p.y;
    }
    /* v1.28.76 — 시우·하린 VRM 로비 프레이밍 실측: 실제 VRM 앵커(머리끝·눈높이·발·라켓끝·골반·가슴)의 CSS px */
    let vrm = null;
    if (vrmCtl && vrmCtl.attached && vrmCtl.menuAnchors) {
      try {
        const va = vrmCtl.menuAnchors();
        const pj = (p) => { v.copy(p); v.project(camera); return toPx(); };
        const hw = new THREE.Vector3(); if (vrmCtl.bones && vrmCtl.bones.head) vrmCtl.bones.head.getWorldPosition(hw);
        const eyes = hw.clone(); eyes.y += 0.065;
        vrm = { headTop: pj(va.headTop), head: pj(hw), eyes: pj(eyes), foot: pj(va.foot), hip: pj(va.hip), chest: pj(va.chest), racket: pj(va.rackTop) };
      } catch (e) { vrm = null; }
    }
    return {
      vrm,
      headTop: loc(playerBody.head, 0, 0.258, 0), eyes: loc(playerBody.head, 0, 0.132, 0.08),
      chin: loc(playerBody.head, 0, 0.03, 0.06), shoulder: loc(playerBody.torso, 0, 0.46, 0),
      chest: loc(playerBody.torso, 0, 0.30, 0), hip: obj(playerBody.hips),
      foot: loc(playerBody.root, 0, 0, 0), racket: obj(playerBody.racketHead),
      bbox: { x0: +x0.toFixed(1), y0: +y0.toFixed(1), x1: +x1.toFixed(1), y1: +y1.toFixed(1) },
      cam: { pos: camera.position.toArray().map((n) => +n.toFixed(2)), fov: camera.fov, aspect: +camera.aspect.toFixed(3) },
      frame: { top: _mfr.top, bottom: _mfr.bottom, d: _mfr.d, cy: _mfr.cy, ly: _mfr.ly, span: _mfr.span, pxPerM: _mfr.pxPerM },
      w: innerWidth, h: innerHeight,
    };
  },
  start: (opts) => {
    if (opts) {
      if (opts.diff && DIFF[opts.diff]) save.settings.diff = opts.diff;
      if (opts.style) save.settings.style = opts.style;
      save.settings.mode = 11;   // v1.28.33 — 11점 1세트 고정
      if (opts.view) { G.view = opts.view; save.settings.view3p = opts.view === '3p'; applyView(); }
      if (opts.leftHand != null) { save.settings.leftHand = opts.leftHand; rig.setLeftHand(opts.leftHand); }
    }
    startMatch();
  },
  serve,
  jump,
  promote: startPromo,
  evolve: () => evolveRacket(),
  evo: () => evoInfo(),
  evolveTo: (n) => {
    save.evo = Math.max(0, Math.min(EVOLVE.length - 1, n | 0));
    persist(); applyRacket();
    return evoInfo();
  },
  tactics: () => tacticRows(),
  tacticUp: (id) => upgradeTactic(id),
  promo: () => promoInfo(),
  promoPoints: (w) => addPromoPoints(w !== false),
  setTier: (i) => {
    const idx = Math.max(0, Math.min(ARENAS.length - 1, i | 0));
    save.promo.tier = idx;
    save.promo.pts = 0;
    save.trophy = ARENAS[idx].min;   // v1.28.19 — 아레나 구간 시작 트로피
    persist();
    return applyRankVisuals();
  },
  stage: () => (gym && gym.stage ? gym.stage() : 'school'),
  /* v1.26.2 — 코트 스킨 검증·전환용 (v1.28.66 — 잠금·해금 상태 포함) */
  courtSkin: (id) => {
    if (id === undefined) return { skin: gym.skin ? gym.skin() : 'gym', saved: save.settings.court, list: COURT_SKINS.map((s) => s.id),
      owned: (save.courtsOwned || []).slice(), state: courtsState() };
    const want = COURT_SKINS.some((s) => s.id === id) ? id : 'gym';
    if (!courtOwned(want)) return { ok: false, reason: 'locked', id: want, need: courtCost(want), have: keysCount(),
      skin: gym.skin ? gym.skin() : 'gym', saved: save.settings.court };
    const r = applyCourtSkinPersist(want);
    return { ok: true, id: want, skin: r, saved: save.settings.court };
  },
  /* v1.28.66 — 🔑 열쇠 10개로 코트 영구 해금 + 즉시 전환 */
  unlockCourt: (id) => {
    const r = unlockCourt(id);
    if (r.ok && !r.already) applyCourtSkinPersist(id);
    return Object.assign({ skin: gym.skin ? gym.skin() : 'gym', saved: save.settings.court, keys: keysCount() }, r);
  },
  courtsState: () => courtsState(),
  /* v1.26.2 — 어느 다리가 라켓 쪽(오른발)인지 표식으로 확인 */
  legDebug: (on) => playerBody.setLegDebug(on),
  /* v1.28.2 — 드로우콜 절감 대상 찾기: 머티리얼별 메시 수·정점 수 통계(검증용) */
  sceneStats: () => {
    const by = new Map();
    let meshes = 0, verts = 0, inst = 0;
    scene.traverse((o) => {
      if (o.isInstancedMesh) { inst++; return; }
      if (!o.isMesh || !o.geometry) return;
      meshes++;
      const g = o.geometry;
      const v = g.attributes && g.attributes.position ? g.attributes.position.count : 0;
      verts += v;
      const m = o.material;
      const key = (Array.isArray(m) ? 'multi' : (m.type + '|' + m.color.getHexString() + '|' + (m.map ? 'map' : '') + '|' + (m.vertexColors ? 'vc' : '')));
      const e = by.get(key) || { key, n: 0, v: 0 };
      e.n++; e.v += v;
      by.set(key, e);
    });
    return { meshes, inst, verts, groups: [...by.values()].sort((a, b) => b.n - a.n).slice(0, 14) };
  },
  courtVis: () => (gym && gym.root ? gym.root.children.map((c) => {
    let mesh = 0, inst = 0;
    c.traverse((o) => { if (o.isInstancedMesh) inst++; else if (o.isMesh) mesh++; });
    return { name: c.name, visible: c.visible, mesh, inst };
  }) : []),
  /* v1.15 — 부드러움·업그레이드 시각화 검증용 */
  pace: () => ({
    dt: +dtSmooth.toFixed(4),
    frameMs: +frameMs.toFixed(2),
    dpr: dprNow,
    shadowOff: !!shadowOff,
    stepK: +(G.stepK || 0).toFixed(3),
    powerK: +(G.powerK || 0).toFixed(3),
    trail: +(trail.widthScale || 1).toFixed(2),
    rankRing: rankRing.visible ? +rankRing.material.opacity.toFixed(3) : 0,
  }),
  speedTrail: () => speedTrail.list.filter((s) => s.m.visible).length,
  /* v1.26 — 라켓 질감·임팩트 버스트 검증용 */
  racketDetail: () => {
    const m = rig.model;
    if (!m) return null;
    let grommets = 0, rings = 0, meshes = 0;
    m.group.traverse((o) => { if (o.isMesh) meshes++; });
    return {
      meshes, hasCarbonMap: !!(m.group && m.group.children.some((c) => c.material && c.material.map)),
      evo: m.evo, aura: !!m.aura, bits: !!m.evoBits,
    };
  },
  /* v1.28.78 — @zun_it_ 손맛 4종 상태(검증용): 히트 플래시 · 타구음 피치 · 입력 버퍼 · 예고/셰이크 */
  feel: () => ({
    hitFlash: fx.lastHitFlash, hitFlashVisible: fx.hitFlash.visible, hitFlashDur: fx.hfinfo ? fx.hfinfo.dur : 0,
    hitFlashN: G.hitFlashN || 0, hitFlashConst: FEEL.HIT_FLASH_S,
    telegraph: fx.lastTelegraph, telegraphVisible: fx.tgRing.visible, telegraphN: G.aiTelegraphN || 0, telegraphConst: FEEL.TELEGRAPH_S,
    shake: +(G.shake || 0).toFixed(4), shakeK: G.lastShakeK == null ? null : G.lastShakeK, shakeSq: G.shakeSq == null ? null : G.shakeSq,
    aiShakeK: G.aiShakeK == null ? null : G.aiShakeK, aiShakeSq: G.aiShakeSq == null ? null : G.aiShakeSq,
    pitch: sfx.lastHitPitch, pitchLog: sfx.hitPitchLog.slice(-16), pitchMin: FEEL.PITCH_MIN, pitchMax: FEEL.PITCH_MAX,
    swingBuf: P.swingBuf ? { age: +(G.now - P.swingBuf.at).toFixed(3) } : null,
    swingBufSaved: P.swingBufSaved || 0, swingBufHits: P.swingBufHits || 0,
    jumpQueuedAge: P.jumpQueuedAt ? +(G.now - P.jumpQueuedAt).toFixed(3) : null,
    jumpBufferSaved: P.jumpBufferSaved || 0, jumpBufferHits: P.jumpBufferHits || 0,
    bufferS: FEEL.INPUT_BUFFER_S,
    ghostN: G.smashGhostN || 0, ghostT: +(G.smashGhostT || 0).toFixed(3),
    trail: { kind: shuttleView.trailKind, width: +(shuttleView.trail.widthScale || 0).toFixed(2), maxAge: +(shuttleView.trail.maxAge || 0).toFixed(3), color: '#' + shuttleView.trail.color.getHexString(), pts: shuttleView.trail.pts ? shuttleView.trail.pts.length : 0 },
  }),
  impact: () => ({ ring: fx.ring.visible, ring2: fx.ring2.visible, burst: fx.burst.visible, flash: fx.flash.visible,
    burstOpacity: +fx.burstMat.opacity.toFixed(2), burstScale: +fx.burst.scale.x.toFixed(2), color: '#' + fx.burstMat.color.getHexString(),
    /* v1.28.57 — 3겹 충격파 · 코어 섬광 · 오라 잔광 · 방사 스파크 */
    ring3: fx.ring3.visible, ring3Color: '#' + fx.ring3Mat.color.getHexString(), core: fx.core.visible, coreColor: '#' + fx.coreMat.color.getHexString(),
    glow: fx.glow.visible, glowColor: '#' + fx.glowMat.color.getHexString(), glowOpacity: +fx.glowMat.opacity.toFixed(2),
    sparks: fx.sparkMesh.count,
    tier: fxTier(racket().effect), sig: fxSig(racket().effect),
    trail3: trail3 ? trail3.pts.length : 0, trail3Color: trail3 ? '#' + trail3.color.getHexString() : null,
    trail3Width: trail3 ? +trail3.widthScale.toFixed(2) : 0 }),
  statsSync: () => { syncStats(); return { stepK: G.stepK, powerK: G.powerK }; },
  promoStrip: () => ({ hints: promoInfo().unlocks, tier: promoInfo().tier, ready: promoInfo().ready, remain: promoInfo().remain }),
  skin: { code: () => exportCode(), url: () => null },   // v1.28.52 — 외부 URL 스킨 가져오기 제거(라켓 코드만)
  rigInfo: () => ({ rings: rig.model && rig.model.auraExtra ? rig.model.auraExtra.length : 0, evo: rig.model ? rig.model.evo : 0, bits: !!(rig.model && rig.model.evoBits), aura: !!(rig.model && rig.model.aura) }),
  fxInfo: () => ({ active: fx.activeCount(), ring: fx.ring.visible, ring3: fx.ring3.visible, core: fx.core.visible, glow: fx.glow.visible, sparks: fx.sparkMesh.count, wave: fx.wave.visible, streaks: fx.streaks.filter((s) => s.m.visible).length, shards: fx.shardMesh.count, bolts: fx.bolts.filter((b) => b.on).length, pts: fx.points.visible }),
  slideTo: (x, z, ttl) => startSlide(x == null ? P.x : x, z == null ? -1.4 : z, ttl, true),
  swing: onSwing,
  pos: (x, z) => { P.x = x; P.z = z; P.vx = 0; P.vz = 0; },
  rigSwing: (t) => rig.swing(t || 'smash', {}),
  rigUpdate: (dt) => { rig.update(dt || 1 / 60); renderer.render(scene, camera); },
  view: toggleView,
  applyView,
  applyRacket,
  reach: () => ({ reach: +racketReach().toFixed(2), hd: +reachInfo(G.sh).hd.toFixed(2), ok: inRacketReach(G.sh), origin: contactOrigin() }),
  restView,
  rigVis: () => ({ root: rig.root.visible, arm: !!(rig.armGroup && rig.armGroup.visible), body: playerBody.root.visible }),
  rest: (k) => { startRest(k || 'drink'); return G.rest; },
  state: () => ({
    phase: G.phase, view: G.view, rally: G.rallyShots, server: G.match && G.match.server,
    me: G.match && G.match.points.me, ai: G.match && G.match.points.ai,
    setsMe: G.match && G.match.sets.me, setsAi: G.match && G.match.sets.ai,
    setScores: G.match && G.match.setHistory ? G.match.setHistory.map((s) => ({ me: s.me, ai: s.ai })) : [],
    sh: { x: G.sh.x, y: G.sh.y, z: G.sh.z, vy: G.sh.vy, landed: G.sh.landed, hold: !!G.sh.serveHold },
    p: { x: P.x, z: P.z, stamina: P.stamina, lunge: P.lunge, yaw: G.bodyYaw },
    defend: +(P.defendTarget || 0).toFixed(2), defendK: +playerBody.defK.toFixed(2),
    jy: +P.jy.toFixed(2), air: !!P.air, jumpCd: +P.jumpCd.toFixed(2), jumps: P.jumps || 0,
    jumpBlock: P.jumpBlock || null, jumpWind: +(P.jumpWind || 0).toFixed(2), jumpVy: +(P.jvy || 0).toFixed(2),
    camDip: +(P.camDip || 0).toFixed(3),
    slide: !!P.slide, slideN: P.slideN || 0, autoSlides: P.autoSlides || 0,
    slideIntent: P.slideIntent || 0, slideIdle: P.slideIdleViolations || 0, slideMag: +(P.slideInputMag || 0).toFixed(2),
    intentMag: +(P.intentMag || 0).toFixed(2), fullPush: +(P.fullPush || 0).toFixed(2),
    slideT: +(P.slideT || 0).toFixed(2), camCrouch: +(P.camCrouch || 0).toFixed(2),
    aiPos: { x: opponent.x, z: opponent.z },
    hits: G.matchStats && G.matchStats.hits, perfect: G.matchStats && G.matchStats.perfect, maxHitHd: G.maxHitHd || 0,
    coins: G.coinsEarned, coinsPost: G.coinsPost || 0, pause: G.pause, frames: G.frames, delay: G.serveDelay, ts: G.timeScale,
    fever: G.fever, feverArmed: G.feverArmed, techArmed: G.techArmed, techCd: G.techCd,
    rival: G.rival && G.rival.id, level: save.profile.level, exp: save.profile.exp,
  }),
  setStamina: (v) => { P.stamina = clamp(v, 0, P.maxStamina); },
  award: (who, reason) => { G.phase = 'rally'; if (!G.matchStats) G.matchStats = {hits:0,perfect:0,good:0,late:0,miss:0,winners:0,rallyBest:0}; awardPoint(who, reason || 'IN'); },
  /* v1.26 검증용 — 훈련장 · 규정(서비스 박스 · 폴트) · 로드맵 */
  train: (key) => startTraining(key || 'rookie'),
  /* v1.28.62 — 실전 튜토리얼 · 관리자 모드 · 오버헤드 준비 자세 검증용 */
  tutorialStart: (from) => startTutorial(from || 'test'),
  tutorialDef: () => TUTORIAL_STEPS.map((s) => ({ id: s.id, no: s.no, title: s.title, cue: s.cue, guide: s.guide, expect: (s.expect || []).slice(), timeLimit: s.timeLimit || 14, slow: s.slow != null ? s.slow : TUTORIAL_SHUTTLE_SLOW })),
  nineStreakInfo: () => ({ every: STREAK_KEY_EVERY || 15, remain: streakKeyRemain(Math.max(0, (save.profile && save.profile.streak) | 0)) }),
  tutorialSkip: () => finishTutorial('skip'),
  tutorialState: () => {
    const t = G.tutorial;
    const el = document.getElementById('tut-guide');
    const q = (id) => document.getElementById(id);
    const ar = q('tw-arrow');
    const gd = el ? { hidden: el.classList.contains('hidden'),
      no: (q('tut-no') || {}).textContent || '', title: (q('tut-title') || {}).textContent || '', cue: (q('tut-kicker') || {}).textContent || '',
      skip: !!(q('tut-skip') && !q('tut-skip').classList.contains('hidden')),
      dir: ar ? (ar.classList.contains('down') ? 'down' : 'up') : '', strong: !!(ar && ar.classList.contains('strong')),
      arrowOp: ar ? +(+getComputedStyle(ar).opacity).toFixed(2) : 0,
      prog: [...document.querySelectorAll('#tw-prog i')].map((i) => (i.classList.contains('done') ? 'd' : (i.classList.contains('cur') ? 'c' : 'x'))).join(''),
      okShown: !!(q('tw-ok') && q('tw-ok').classList.contains('show')), okTxt: (q('tw-ok-txt') || {}).textContent || '',
      hint: (q('tw-hint') || {}).textContent || '', hintShown: !!(q('tw-hint') && q('tw-hint').classList.contains('show')),
      oldFinger: !!q('tut-finger'), oldTip: !!q('tut-tip'), oldPad: !!q('tut-pad'), oldLabel: !!q('tut-label') } : null;
    const tutEnd = document.getElementById('tutend');
    const tutEndOk = !!(tutEnd && !tutEnd.classList.contains('hidden'));
    if (!t) return { active: false, exists: false, doneTut: tutEndOk, doneText: tutEndOk ? tutEnd.innerText : '',
      flagDone: !!(save.flags && save.flags.tutorialDone), flagSkipped: !!(save.flags && save.flags.tutorialSkipped), guideDom: gd };
    return {
      active: true, step: t.step, stepId: (TUTORIAL_STEPS[t.step] || {}).id, total: TUTORIAL_STEPS.length,
      cleared: t.cleared || 0, success: t.success || 0, attempts: t.attempts || 0, misses: t.misses || 0, launches: t.launches || 0,
      busy: !!t.busy, done: !!t.done, lastResult: t.lastResult, phase: G.phase, guideOn: !!G.guide.on,
      ready: !!t.pendingLaunch, readyIn: t.pendingLaunch ? +Math.max(0, t.readyAt - G.now).toFixed(2) : 0, slow: t.slow || TUTORIAL_SHUTTLE_SLOW, readySec: t.readySec || TUTORIAL_READY_SEC,
      lastHint: t.lastHint || null, lastSwing: G.lastSwing || null, launchesPending: t.launchesPending || 0,
      flightExpect: t.flightExpect || null, flightStart: t.flightStart || null, now: +G.now.toFixed(3),
      guide: { x: +G.guide.x.toFixed(2), z: +G.guide.z.toFixed(2), t: G.guide.t != null ? +G.guide.t.toFixed(2) : null },
      px: +P.x.toFixed(2), pz: +P.z.toFixed(2), pz0: +(((TUTORIAL_STEPS[t.step] || {}).pz != null) ? TUTORIAL_STEPS[t.step].pz : 0),
      sh: { x: +G.sh.x.toFixed(2), y: +G.sh.y.toFixed(2), z: +G.sh.z.toFixed(2), landed: !!G.sh.landed },
      flagDone: !!(save.flags && save.flags.tutorialDone), doneTut: tutEndOk, doneText: tutEndOk ? tutEnd.innerText : '',
      forced: !!t.forced, guideDom: gd,
    };
  },
  tutorialStep: (i) => { if (!G.tutorial) return false; tutorialEnterStep(i); return true; },
  tutorialHitKey: (type) => { if (!G.tutorial) return null; G.lastShotType = type; tutorialHit(); return G.tutorial ? G.tutorial.lastResult : null; },
  tutorialServeKey: (type) => { if (!G.tutorial) return null; tutorialServe(type || 'long'); return G.tutorial ? G.tutorial.lastResult : null; },
  tutorialForceEnter: () => { if (!G.tutorial) return false; tutorialEnterStep(G.tutorial.step); return true; },
  tutorialFinish: () => finishTutorial('clear'),
  tutorialGuide: () => { const s = window.__SR.tutorialState(); return s.active ? s.guideDom : null; },
  admin: {
    state: () => ({ unlocked: !!(save.flags && save.flags.adminUnlocked), coins: save.coins || 0, keys: save.keys || 0, trophy: save.trophy || 0,
      shards: Object.assign({}, (save.skills && save.skills.shards) || {}), skins: ownedSkins().length, totalSkins: RACKET_SKINS.length }),
    unlock: () => setAdminUnlocked(),
    grant: (k) => adminGrant(k),
  },
  overhead: () => ({ overT: +(P.overheadTarget || 0).toFixed(2), overK: +(playerBody.overK || 0).toFixed(2), defendT: +(P.defendTarget || 0).toFixed(2), defK: +(playerBody.defK || 0).toFixed(2), underK: +(playerBody._undK || 0).toFixed(3), hipY: +(playerBody._hipY || 0).toFixed(3), a0: +(playerBody._a0 || 0).toFixed(2), b0: +(playerBody._b0 || 0).toFixed(2), sx: +playerBody.armL.shoulder.rotation.x.toFixed(2), sz: +playerBody.armL.shoulder.rotation.z.toFixed(2), ex: +playerBody.armL.elbow.rotation.x.toFixed(2) }),
  trainEnd: (why) => { finishTraining(why || 'quit'); return true; },
  trainHit: (o) => trainingHit(o || { kind: 'drive', quality: 'good' }),
  trainState: () => (G.training ? {
    key: G.training.key, name: G.training.name, hits: G.training.hits, target: G.training.target,
    coin: G.training.coin, exp: G.training.exp, fee: G.training.fee, done: !!G.training.done,
  } : null),
  trainInfo: () => TRAINING.map((c) => ({
    key: c.key, fee: c.fee, target: c.target, coin: c.coin, exp: c.exp,
    clearCoin: c.clearCoin, clearExp: c.clearExp,
    net: c.target * c.coin + c.clearCoin - c.fee,
    normal: c.target * NORMAL_PER_HIT.coin,
    ratio: (c.target * c.coin + c.clearCoin - c.fee) / (c.target * NORMAL_PER_HIT.coin),
  })),
  trainLog: () => (save.training || null),
  rulesInfo: () => ({
    mode: G.match.mode, cap: G.match.cap, target: G.match.target, sets: G.match.sets,
    points: G.match.points, server: G.match.server, setIndex: G.match.setIndex,
    serveBox: G.match.serveBox('me'), serveBoxAi: G.match.serveBox('ai'),
    serveCourtSign: G.match.serveCourtSign('me'), serveTargetSign: G.match.serveTargetSign(),
    stats: Object.assign({}, G.match.rules), situation: G.match.situation(),
    courtChange: G.match.courtChangePending, line: LINE, serveHeightMax: SERVE_HEIGHT_MAX,
  }),
  serveFault: (code) => faultLabel(code),
  boxCheck: (x, z, server) => G.match.serveLandingFault(x, z, server),
  motionCheck: (o) => G.match.serveMotionFault(o),
  roadmap: () => roadmapSteps(promoInfo().tier),
  diffReward: () => DIFF_REWARD,
  setDiff: (k) => { if (DIFF[k]) { save.settings.diff = k; persist(); ui.refreshMenu(); return k; } return null; },
  end: () => { G.phase = 'rally'; endMatch(); },
  setupRally: (o) => {
    o = o || {};
    G.phase = 'rally';
    G.netFault = false;
    G.match.server = 'me';
    G.rallyShots = o.shots || 3;
    G.lastHit = o.from || 'ai';
    G.sh = Object.assign(makeShuttle(), {
      x: o.x != null ? o.x : 0.4, y: o.y != null ? o.y : 2.6, z: o.z != null ? o.z : -1.4,
      vx: o.vx || 0, vy: o.vy != null ? o.vy : -3.2, vz: o.vz != null ? o.vz : -4.5,
      serveHold: false, landed: false, net: false, letCord: false, serve: !!o.serve,
    });
    P.x = o.px != null ? o.px : 0.2; P.z = o.pz != null ? o.pz : -2.6;
    P.vx = 0; P.vz = 0; P.pending = null; P.swingCool = 0;
    /* v1.28.76 — 검증 헬퍼가 플레이어를 순간이동시킬 때 진행 중인 스텝 보간(P.stepFrom/To)이
     *  다음 프레임에 P.x/P.z 를 옛 자리로 되돌리지 않도록 스텝 잔재를 함께 비웁니다. */
    P.stepT = 0; P.stepHold = 0; P.stepFromX = P.stepFromZ = P.stepToX = P.stepToZ = null; P.footPhase = 1;
    shuttleView.show(G.sh, shScale());
    ui.showServe(false);
    if (o.stamina != null) P.stamina = o.stamina;
    G.guide.on = false;
    G.serveTaken = false;
    return window.__SR.state();
  },
  lastHit: () => G.lastHit,
  lastShot: () => ({ type: G.lastShotType || null, label: G.lastShotKind || null, quality: G.sh.hitQuality || null }),
  swipeViz: () => swipeTrail.debug(),
  swipeVizClear: () => { swipeTrail.clear(); return swipeTrail.debug(); },
  lastShotInfo: () => G.lastShotInfo || null,
  skid: () => skid.list.filter((x) => x.m.visible).length,
  /* v1.28.66 — 16깃 리얼 셔틀콕 + 과녁 타깃 링 검증용 */
  shuttleViewState: () => {
    const sv = shuttleView; const ch = sv.group ? sv.group.children : [];
    let skirt = null;
    for (const m of ch) if (m.isMesh && m.geometry && m.geometry.parameters && m.geometry.parameters.openEnded && m.geometry.parameters.radialSegments === 16) skirt = m;
    return {
      visible: !!(sv.group && sv.group.visible), parts: ch.length,
      ribs: sv.ribs ? sv.ribs.count : 0, ribsInstanced: !!(sv.ribs && sv.ribs.isInstancedMesh),
      featherMap: !!(skirt && skirt.material && skirt.material.map), featherRadial: skirt ? skirt.geometry.parameters.radialSegments : 0,
      ringOn: !!(sv.ring && sv.ring.visible), ticksOn: (sv.ticks || []).filter((t) => t.visible).length,
      bullOn: !!(sv.bull && sv.bull.visible), ringPos: sv.ring ? sv.ring.position.toArray().map((v) => +v.toFixed(2)) : null,
      tickMatColor: sv.tickMat ? '#' + sv.tickMat.color.getHexString() : null, bullMatColor: sv.bullMat ? '#' + sv.bullMat.color.getHexString() : null,
      groupPos: sv.group ? sv.group.position.toArray().map((v) => +v.toFixed(2)) : null, scale: sv.group ? +sv.group.scale.x.toFixed(2) : null,
      parent: sv.group && sv.group.parent ? (sv.group.parent === scene ? 'scene' : sv.group.parent.type) : null,
      childVis: sv.group ? sv.group.children.map((c) => c.visible) : [], childTypes: sv.group ? sv.group.children.map((c) => c.type + (c.isInstancedMesh ? ':inst' : '')) : [],
    };
  },
  audio: () => ({
    muted: sfx.muted,
    ctx: sfx.ctx ? sfx.ctx.state : null,
    gain: sfx.master ? +sfx.master.gain.value.toFixed(3) : null,
    tone: sfx.stat.tone, noise: sfx.stat.noise,
    squeak: sfx.stat.squeak, clap: sfx.stat.clap, ref: sfx.stat.ref, crowd: sfx.stat.crowd || 0,
  }),
  mute: (m) => { sfx.setMuted(!!m); return sfx.muted; },
  perf: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geoms: renderer.info.memory.geometries, tex: renderer.info.memory.textures }),
  /* v1.28.91 — 3D 화질 · 적응형 DPR · 단일패스 최적화 검증용 */
  gfx: { state: () => gfxState(), set: (key) => applyGfxQuality(key) },
  /* v1.29.28 — 성능 워밍·보스 VS 대기 검증용 */
  prewarmFx: () => prewarmCombatFx(),
  bossChest: { queue: () => (G.bossChestQueue || []).slice(), opened: () => (G.bossChestOpened || []).map((x) => ({ ok: x.ok, slot: x.slot, source: x.source, type: x.type, keyUsed: x.keyUsed || 0, bossFree: !!x.bossFree, reason: x.reason || '' })),
    openNow: () => ui.openBossChestQueue(), state: () => (ui.bossChestQueueState ? ui.bossChestQueueState() : null) },
  fxWarmInfo: () => (G._fxWarmInfo ? Object.assign({}, G._fxWarmInfo) : null),
  bossWarmState: () => ({ intro: G.bossIntro ? { t0: Math.round(G.bossIntro.t0), vsPhase: G.bossIntro.vsPhase, vsMs: Object.assign({}, G.bossIntro.vsMs || {}), ready: !!G.bossIntro.vsReady } : null,
    vs: ui.bossVsState ? ui.bossVsState() : null, fxWarm: G._fxWarmInfo || null, pause: !!G.pause, phase: G.phase, rivalVrm: rivalVrmStatus }),
  adaptive: { state: () => adaptiveState(), simulate: (fps, sec, apply) => adaptiveSim(fps, sec, apply), pause: () => { adEnabled = false; return true; }, resume: () => { resetAdaptive(); adEnabled = true; return true; } },
  singlePass: { state: () => ({ forced: _spStats.forced, passes: _spStats.passes }), sweep: () => sweepForceSinglePass(scene) },
  /* v1.28.91 — [스윙 싱크 검증] 내/상대 스윙 상태(포즈 파라미터·임팩트 시각) */
  /* v1.28.91 — 스윙-타격 동기화 검증: 라켓 헤드/상대 라켓 월드 좌표 · 셔틀 좌표 · 스윙 위상(poseP vs hitP) */
  /* v1.28.91 — 상대(하린) 상체의 화면 좌표(의상 색 검증용) — VRM/도형 공통으로 상대 위치의 torso 를 사용 */
  oppProj: () => {
    const v = new THREE.Vector3();
    try { opponent.athlete.root.getWorldPosition(v); } catch (e) { v.set(opponent.x || 0, 0, opponent.z || 3); }
    const foot = v.clone();
    v.y += 1.18;   // 가슴 높이(발 위치 + 1.18m)
    const p = v.clone().project(camera);
    return { x: +(((p.x * 0.5 + 0.5) * innerWidth)).toFixed(1), y: +(((-p.y * 0.5 + 0.5) * innerHeight)).toFixed(1), z: +p.z.toFixed(3), world: v.toArray().map((n) => +n.toFixed(2)), foot: foot.toArray().map((n) => +n.toFixed(2)), attached: !!(rivalVrmCtl && rivalVrmCtl.attached), w: innerWidth, h: innerHeight };
  },
  swingProbe: () => {
    const rk = new THREE.Vector3(); playerBody.racketHead.getWorldPosition(rk);
    const sh = G.sh;
    const shOut = sh ? { x: +(sh.x || 0).toFixed(3), y: +(sh.y || 0).toFixed(3), z: +(sh.z || 0).toFixed(3) } : null;
    const d = shOut ? +Math.hypot(rk.x - shOut.x, rk.y - shOut.y, rk.z - shOut.z).toFixed(3) : null;
    const osw = (opponent.athlete && opponent.athlete.swingState) || null;
    let ork = null, odist = null;
    try {
      const o = new THREE.Vector3(); opponent.athlete.racketHead.getWorldPosition(o);
      ork = [+o.x.toFixed(3), +o.y.toFixed(3), +o.z.toFixed(3)];
      odist = shOut ? +Math.hypot(o.x - shOut.x, o.y - shOut.y, o.z - shOut.z).toFixed(3) : null;
    } catch (e) { /* 무시 */ }
    return {
      me: { swing: playerBody.swingState ? { type: playerBody.swingState.type, t: +playerBody.swingState.t.toFixed(3), dur: +playerBody.swingState.dur.toFixed(3), poseP: playerBody.swingState.p != null ? +playerBody.swingState.p.toFixed(3) : null, hitP: playerBody.swingState.hitP, impactAt: playerBody.swingState.impactAt } : null, racket: [+rk.x.toFixed(3), +rk.y.toFixed(3), +rk.z.toFixed(3)], dist: d },
      opp: { swing: osw ? { type: osw.type, t: +osw.t.toFixed(3), dur: +osw.dur.toFixed(3), poseP: osw.p != null ? +osw.p.toFixed(3) : null, hitP: osw.hitP, impactAt: osw.impactAt } : null, racket: ork, dist: odist },
      sh: shOut, hits: (G.matchStats && G.matchStats.hits) || 0, now: +G.now.toFixed(3),
    };
  },
  swingSync: () => ({ me: playerBody.swingState ? { type: playerBody.swingState.type, t: +playerBody.swingState.t.toFixed(3), dur: +playerBody.swingState.dur.toFixed(3), poseP: playerBody.swingState.p != null ? +playerBody.swingState.p.toFixed(3) : null, hitP: playerBody.swingState.hitP, impactAt: playerBody.swingState.impactAt } : null, opp: (opponent.athlete && opponent.athlete.swingState) ? { type: opponent.athlete.swingState.type, t: +opponent.athlete.swingState.t.toFixed(3), dur: +opponent.athlete.swingState.dur.toFixed(3), poseP: opponent.athlete.swingState.p != null ? +opponent.athlete.swingState.p.toFixed(3) : null, hitP: opponent.athlete.swingState.hitP, impactAt: opponent.athlete.swingState.impactAt } : null, pendingAt: P.pending ? +(P.pending.at - G.now).toFixed(3) : null, now: +G.now.toFixed(3) }),
  /* v1.28.91 — WebGL 컨텍스트 크래시 안전망 검증용 */
  gl: { state: () => glState(), lostHandlers: () => ({ canvasLost: typeof _onGlLost === 'function', canvasRestored: typeof _onGlRestored === 'function' }), releaseHelpers: () => { try { return viewer && viewer.releaseAll ? viewer.releaseAll() : 0; } catch (e) { return 0; } } },
  /* v1.28.91 — 텍스처 생존 진단(검은 코트·하린 의상 회귀 검증용): 코트 + VRM(나/상대) 텍스처 GL 업로드·픽셀 */
  texDiag: () => {
    let court = null;
    try { court = gym.texDiag(); } catch (e) { court = { err: String(e && e.message || e) }; }
    const vrmDiag = (ctl, id) => {
      if (!ctl || !ctl.model) return null;
      const out = [];
      try {
        ctl.model.traverse((o) => {
          if (!o.isMesh) return;
          const ms = Array.isArray(o.material) ? o.material : [o.material];
          for (let i = 0; i < ms.length; i++) {
            const m = ms[i];
            if (!m || !m.map) continue;
            let up = null, glVer = null;
            try { const pr = renderer.properties.get(m.map); up = !!pr.__webglTexture; glVer = pr.__version; } catch (e) { up = 'err'; }
            let px = null;
            try {
              const img = m.map.image;
              if (img && img.getContext && img.width) {
                const g = img.getContext('2d');
                const d = g.getImageData(0, 0, Math.min(8, img.width), Math.min(8, img.height)).data;
                let r = 0, gg = 0, b = 0, a = 0, n = 0;
                for (let k = 0; k < d.length; k += 4) { r += d[k]; gg += d[k + 1]; b += d[k + 2]; a += d[k + 3]; n++; }
                px = [Math.round(r / n), Math.round(gg / n), Math.round(b / n), Math.round(a / n)];
              }
            } catch (e) { px = 'err'; }
            out.push({ mat: String(m.name || m.type), mapUuid: String(m.map.uuid || '').slice(0, 6), version: m.map.version, uploaded: up, glVer: glVer,
              w: m.map.image ? (m.map.image.width || 0) : 0, h: m.map.image ? (m.map.image.height || 0) : 0, px: px });
          }
        });
      } catch (e) { return { id: id, err: String(e && e.message || e) }; }
      return { id: id, n: out.length, list: out.slice(0, 16) };
    };
    let recolor = null; try { recolor = vrmModRef && vrmModRef.vrmRecolorStats ? vrmModRef.vrmRecolorStats() : null; } catch (e) { recolor = { err: String(e && e.message || e) }; }
    return { court: court, my: vrmDiag(vrmCtl, 'my'), rival: vrmDiag(rivalVrmCtl, 'rival'), recolor: recolor, mem: { tex: renderer.info.memory.textures, geoms: renderer.info.memory.geometries } };
  },
  /* v1.28.91 — 뒤로 가기 처리 검증용 */
  back: { step: () => handleBackStep(), state: () => window.__csBackState(), handle: () => window.__csHandleBack(), exitOk: () => performExitApp(), exitCancel: () => hideExitConfirm() },
  jumpSmash: () => (G.matchStats && G.matchStats.jumpSmash) || 0,
  fx: () => ({ ring: [fx.ring.visible, +fx.ringMat.opacity.toFixed(2), fx.ring.position.toArray().map(v=>+v.toFixed(2))], flash: [fx.flash.visible, +fx.flashMat.opacity.toFixed(2)], pts: fx.points.visible, trail: trail.pts.length, trailDraw: trail.geo.drawRange.count,
    /* v1.29.27 — 💥 노란 임팩트 링 상태 */
    kRing: [fx.kRing.visible, +fx.kRingMat.opacity.toFixed(2), fx.kRing.position.toArray().map(v => +v.toFixed(2)), +fx.kRing.scale.x.toFixed(2),
      fx.kinfo ? { dur: fx.kinfo.dur, t: +fx.kinfo.t.toFixed(3), s0: +fx.kinfo.s0.toFixed(2), s1: +fx.kinfo.s1.toFixed(2) } : null],
    kColor: '#' + fx.kRingMat.color.getHexString(), kCount: fx.kRingCount, lastImpactRing: G.lastImpactRing || null, impactRingN: G.impactRingN || 0,
    /* v1.20 검증용 — 셔틀콕 비행 잔상 */
    shTrail: shuttleView.trail.pts.length, shDraw: shuttleView.trail.geo.drawRange.count, shAge: +shuttleView.trail.maxAge.toFixed(2) }),
  tick: (dt) => stepGame(dt || 1 / 60),
  step: (sec) => {
    const n = Math.max(1, Math.round((sec || 0.1) * 60));
    for (let i = 0; i < n; i++) stepGame(1 / 60);
    renderer.render(scene, camera);
    return window.__SR.state();
  },
  /* v1.28.37 — 타구음 합성 경로 검증용 */
  sfxHit: (kind, power, evo) => { sfx.hit(kind, power == null ? 1 : power, evo || 0); return sfx.stat; },
  /* v1.29.24 — 검증용: 효과음 누적 카운터(튜토리얼 경쾌한 차임 chime 등) */
  sfxStat: () => sfx.stat,
  sfxUnlock: () => { try { sfx.unlock(); } catch (e) {} return sfx.ctx ? sfx.ctx.state : null; },
  guide: () => ({ x: G.guide.x, z: G.guide.z, on: G.guide.on, in: G.guide.in, t: G.incoming ? G.incoming.t : null }),
  /* v1.29.24 — 검증용: 예고선만 켜고 끄고 대비(픽셀 차이)를 재기 위한 토글 */
  arcVis: (v) => { shuttleView.arc.visible = !!v; shuttleView.arcLine.visible = !!v; return true; },
  /* v1.28.37 — 예상 궤적 아크(가이드 ON일 때만 보이는 점선 포물선) 상태 */
  guideArc: () => { const p = shuttleView.arcPos, n = shuttleView.arc.geometry.drawRange.count;
    const lp = shuttleView.arcLinePos, ln = shuttleView.arcLine.geometry.drawRange.count;
    return { visible: !!shuttleView.arc.visible, n, opacity: +shuttleView.arcMat.opacity.toFixed(3), size: +shuttleView.arcMat.size.toFixed(3),
      color: '#' + shuttleView.arcMat.color.getHexString(), pts: (G.guidePath || []).length,
      first: n ? [+p[0].toFixed(2), +p[1].toFixed(2), +p[2].toFixed(2)] : null,
      last: n ? [+p[(n - 1) * 3].toFixed(2), +p[(n - 1) * 3 + 1].toFixed(2), +p[(n - 1) * 3 + 2].toFixed(2)] : null,
      lineVisible: !!shuttleView.arcLine.visible, lineN: ln, lineOpacity: +shuttleView.arcLineMat.opacity.toFixed(3),
      lineColor: '#' + shuttleView.arcLineMat.color.getHexString(),
      lineFirst: ln ? [+lp[0].toFixed(2), +lp[1].toFixed(2), +lp[2].toFixed(2)] : null,
      lineLast: ln ? [+lp[(ln - 1) * 3].toFixed(2), +lp[(ln - 1) * 3 + 1].toFixed(2), +lp[(ln - 1) * 3 + 2].toFixed(2)] : null }; },
  /* v1.28.37 — 샷별 임팩트/궤적/타구음 구분 검증용 */
  shotFx: () => ({ fxStyle: G.lastFxStyle || null, sfx: G.lastHitSfx || null, trail: shuttleView.trailKind || null,
    trailColor: '#' + shuttleView.trail.color.getHexString(), trailWidth: +shuttleView.trail.widthScale.toFixed(2),
    trailOpacity: +shuttleView.trail.mat.opacity.toFixed(2), fxActive: fx.activeCount(),
    ringOp: +fx.ringMat.opacity.toFixed(2), burstVis: !!fx.burst.visible, burstOp: +fx.burstMat.opacity.toFixed(2), ringInfo: fx.rinfo ? { dur: fx.rinfo.dur, s1: +fx.rinfo.s1.toFixed(2) } : null }),
  log: () => G.log,
  ai: () => ({ phase: opponent.phase, x: opponent.x, z: opponent.z, sw: opponent.swinging, pred: opponent.predicted, dbg: opponent.dbg || null }),
  /* v1.28.38 — AI 빈 공간 공격 판단(타깃·read·열림 가중치) 검증용 */
  aiTarget: () => G.aiTarget || null,
  /* v1.28.43 — 체육관·관중·전자 점수판 검증용 */
  arena: {
    crowd: () => (gym && gym.crowdState ? gym.crowdState() : null),
    score: () => (gym && gym.score ? gym.score() : null),
    cheer: (v) => (gym && gym.cheer ? gym.cheer(v) : null),
    probe: (i) => (gym && gym.crowdProbe ? gym.crowdProbe(i == null ? 0 : i) : null),
    /* v1.28.66 — 경기장 배경(관중석·채광창·네트) 구도·명암 검증용 */
    look: () => (gym && gym.lookState ? gym.lookState() : null),
    skinLook: () => (gym && gym.skinLook ? gym.skinLook() : null),
    /* v1.28.76 — 네트 출렁·접지 그림자·바닥 광택 검증 */
    netWave: (amp, x, dir) => (gym && gym.netWave ? gym.netWave(amp, x, dir) : null),
    netState: () => (gym && gym.netState ? gym.netState() : null),
    netResetPeak: () => (gym && gym.netResetPeak ? gym.netResetPeak() : null),
    sheen: () => (gym && gym.sheenState ? gym.sheenState() : null),
    /* v1.28.83 — 실사급 코트 텍스처(원목 마루 · 녹색 PVC 매트) 상태 */
    srTex: () => (gym && gym.srTexState ? gym.srTexState() : null),
    aniso: () => (gym && gym.aniso ? gym.aniso() : null),   /* v1.28.91 — 코트 텍스처 비등방성 필터 실측 */
    srSheen: (on) => (gym && gym.srSheen ? gym.srSheen(on) : null),
    srMatColor: (hex) => (gym && gym.srMatColor ? gym.srMatColor(hex) : null),
    srFloorColor: (hex) => (gym && gym.srFloorColor ? gym.srFloorColor(hex) : null),
    srEnv: (v) => (gym && gym.srEnv ? gym.srEnv(v) : null),
    contact: (i, x, z, s) => (gym && gym.contact ? gym.contact(i, x, z, s) : null),
    cam: () => ({ pos: camera.position.toArray().map((v) => +v.toFixed(2)), fov: +camera.fov.toFixed(1), look: G.camLook.toArray().map((v) => +v.toFixed(2)) }),
    project: (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(camera); return { x: +((v.x * 0.5 + 0.5) * innerWidth).toFixed(1), y: +((-v.y * 0.5 + 0.5) * innerHeight).toFixed(1), z: +v.z.toFixed(3) }; },
  },
  /* v1.28.43 — AI 구종 습관 대응 검증용 */
  aiHabit: {
    state: (diffKey) => {
      const d = (diffKey && DIFF[diffKey]) || activeDiff();
      const h = aiHabitEval(d);
      return { n: h.n, hist: ((G.aiHabit && G.aiHabit.hist) || []).slice(), diff: d.key, read: h.read,
        smash: +h.smashRate.toFixed(2), drop: +h.dropRate.toFixed(2), hairpin: +h.hairpinRate.toFixed(2), clear: +h.clearRate.toFixed(2), other: +h.otherRate.toFixed(2),
        frontRate: +h.frontRate.toFixed(2), backRate: +h.backRate.toFixed(2), frontW: h.frontW, backW: h.backW,
        habitZ: h.habitZ, oppHabitZ: +(opponent.habitZ || 0).toFixed(3), lastAntic: +(opponent.lastAntic || 0).toFixed(3) };
    },
    record: (t) => (aiHabitRecord(t) ? ((G.aiHabit && G.aiHabit.hist) || []).slice() : null),
    reset: () => { G.aiHabit = null; G.aiHabitZ = 0; opponent.habitZ = 0; opponent.lastAntic = 0; return true; },
    evalFor: (diffKey, kind) => { const d = DIFF[diffKey] || activeDiff(); const h = aiHabitEval(d); return { habitZ: h.habitZ, antic: h.anticFor(kind) }; },
    baseZ: (px) => +opponent.basePosition(px == null ? P.x : px).z.toFixed(3),
  },
  /* v1.29.24 — 같은 코너 연속 공격 예측 이동 검증용 */
  aiCorner: {
    state: (diffKey) => {
      const d = aiCornerDiff(diffKey);
      const h = aiCornerEval(d);
      return { side: h.side, streak: h.streak, strength: h.strength, read: h.read, anticX: h.anticX, anticSide: h.anticSide,
        hist: h.hist, oppAnticX: +(opponent.anticX || 0).toFixed(3), lastAnticSide: +(opponent.lastAnticSide || 0).toFixed(3),
        baseX: +opponent.basePosition(P.x).x.toFixed(3) };
    },
    record: (landX) => { aiCornerRecord(landX); return aiCornerEval(activeDiff(), null); },
    evalFor: (diffKey, streakSide, streak) => {
      const d = aiCornerDiff(diffKey);
      G.aiCornerHist = { side: streakSide || 0, streak: streak || 0, hist: [] };
      const h = aiCornerEval(d);
      G.aiCornerHist = null;
      return { anticX: h.anticX, anticSide: h.anticSide, strength: h.strength };
    },
    reset: () => { G.aiCornerHist = null; G.aiCornerX = 0; opponent.anticX = 0; return true; },
  },
  opp: () => opponent,
  point: () => { G.phase = 'rally'; G.match.addPoint('me'); },
  score: (me, ai) => { G.match.points.me = me; G.match.points.ai = ai; ui.updateHud(G.match); if (gym && gym.setScore) gym.setScore(me, ai); return G.match.points; },
  sets: (me, ai) => { G.match.sets.me = me; G.match.sets.ai = ai; ui.updateHud(G.match); },
  testServe: (who) => { G.match.server = who === 'ai' ? 'ai' : 'me'; G.phase = 'serve'; G.serveTaken = false; beginServe(); return window.__SR.state(); },
  bounds: () => courtBounds(),
  serveBoxLim: () => serveBoxLim(),
  render: () => renderer.render(scene, camera),
  /* v1.28.80 — rAF 프레임 함수 1회 실행(로비 60fps 렌더 스로틀 해제 검증용) */
  frame: () => { frame(); return { frames: G.frames, lobbyFrames: G.lobbyFrames || 0, lobbyRenders: G.lobbyRenders || 0 }; },
  info: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geoms: renderer.info.memory.geometries, textures: renderer.info.memory.textures }),
  /* v1.28.57 — 인게임 히어로 근접 캡처용(검증 전용): 플레이어 정면 3/4 클로즈업 카메라로 한 프레임 렌더 */
  heroCloseup: (o) => {
    o = o || {};
    const px = o.x != null ? o.x : P.x, pz = o.z != null ? o.z : P.z;
    const dist = o.d != null ? o.d : 1.7, side = o.side != null ? o.side : 0.62, h = o.h != null ? o.h : 1.46, ty = o.ty != null ? o.ty : 1.34;
    const dir = o.front ? -1 : 1;
    rig.setVisible(false); playerBody.root.visible = true;
    camera.position.set(px + side, h, pz + dir * dist);
    camera.lookAt(px, ty, pz);
    camera.updateMatrixWorld(true);
    renderer.render(scene, camera);
    return { ok: true, pos: camera.position.toArray().map((n) => +n.toFixed(2)), fov: camera.fov };
  },
  cam: () => camera.position.toArray().map(v => +v.toFixed(2)),
  /* v1.28.50 — 카메라 추적 실측용: 위치·시선·FOV·롤·흔들림 (프레임별 각속도·튐 측정) */
  camState: () => ({ pos: camera.position.toArray(), quat: camera.quaternion.toArray(), look: [G.camLook.x, G.camLook.y, G.camLook.z],
    fov: camera.fov, shake: G.shake || 0, punch: G.punch || 0, kick: G.kick || 0,
    /* v1.28.76 — 타격 카메라 임펄스 실측: 이번 프레임에 적용된 셰이크 오프셋 · 임펄스 제외 기준 FOV */
    jit: G.camJit ? Object.assign({}, G.camJit) : null, baseFov: +(G.camBaseFov || 0).toFixed(2) }),
  ff: (sec) => {
    const n = Math.max(1, Math.round((sec || 0.1) * 60));
    for (let i = 0; i < n; i++) stepGame(1 / 60);
    return window.__SR.state();
  },
  legs: () => ({
    gait: +playerBody.gait.toFixed(2), split: +playerBody.split.toFixed(2), lunge: +playerBody.lunge.toFixed(2),
    hipL: +playerBody.legL.hip.rotation.x.toFixed(2), hipR: +playerBody.legR.hip.rotation.x.toFixed(2),
    kneeL: +playerBody.legL.knee.rotation.x.toFixed(2), kneeR: +playerBody.legR.knee.rotation.x.toFixed(2),
    spreadL: +playerBody.legL.hip.rotation.z.toFixed(2), spreadR: +playerBody.legR.hip.rotation.z.toFixed(2),
    footL: +playerBody.legL.ankle.position.y.toFixed(3), footR: +playerBody.legR.ankle.position.y.toFixed(3),
    step: { kind: P.stepKind, t: +(P.stepT || 0).toFixed(2), dirX: +(P.stepDirX || 0).toFixed(2), dirZ: +(P.stepDirZ || 0).toFixed(2) },
    aiSplit: +opponent.athlete.split.toFixed(2), aiHipR: +opponent.athlete.legR.hip.rotation.x.toFixed(2),
  }),
  /* v1.29.27 — 🦶 단식 6코너 실전 풋워크 검증용 상태 */
  footwork: () => ({
    corner: P.corner ? P.corner.key : null, zone: P.corner ? P.corner.zone : null, side: P.corner ? P.corner.side : 0,
    cornerFront: +(P.cornerFront || 0).toFixed(2), cornerAge: P.cornerAt == null ? null : +(G.now - P.cornerAt).toFixed(2),
    split: +playerBody.split.toFixed(3), splitDir: [+playerBody.splitDirX.toFixed(3), +playerBody.splitDirZ.toFixed(3)],
    splitLean: +(playerBody.splitLean || 0).toFixed(3), cornerFrontK: +(playerBody.cornerFront || 0).toFixed(3),
    jumpTwoFoot: P.jumpTwoFoot ? 1 : 0, jumpCorner: P.jumpCorner || null, chinaK: +(playerBody.chinaK || 0).toFixed(3),
    rhK: +(playerBody.rhK || 0).toFixed(3), hitCorner: P.hitCorner || null, recoverBack: P.recoverBack ? 1 : 0,
    recoverT: +(P.recoverT || 0).toFixed(2), centerSplitN: P.centerSplitN || 0,
    cornerOf: (x, z) => footCornerOf(x, z),
  }),
  /* v1.14 검증용 — 스윙 관절/라켓 면, 스트로크 지표, 페이크 판정, 인터벌 단계 */
  poseInfo: () => ({
    sx: +playerBody.armL.shoulder.rotation.x.toFixed(3),
    sz: +playerBody.armL.shoulder.rotation.z.toFixed(3),
    ex: +playerBody.armL.elbow.rotation.x.toFixed(3),
    wr: +playerBody.armL.hand.rotation.x.toFixed(3),
    roll: +playerBody.armL.hand.rotation.z.toFixed(3),
    swing: playerBody.swingState ? {
      type: playerBody.swingState.type,
      p: +(playerBody.swingState.t / playerBody.swingState.dur).toFixed(3),
      /* v1.28.91 — [스윙 싱크 검증] 실제 포즈 파라미터(임팩트 프레임 = hitP) · t초 · impactAt초 */
      poseP: playerBody.swingState.p != null ? +playerBody.swingState.p.toFixed(3) : null,
      hitP: playerBody.swingState.hitP != null ? playerBody.swingState.hitP : null,
      impactAt: playerBody.swingState.impactAt != null ? +playerBody.swingState.impactAt.toFixed(3) : null,
      t: +playerBody.swingState.t.toFixed(3), dur: +playerBody.swingState.dur.toFixed(3),
      fake: playerBody.swingState.fake, backhand: !!playerBody.swingState.backhand,
    } : null,
    rig: rig.anim ? { type: rig.anim.type, p: +(rig.anim.t / rig.anim.dur).toFixed(3), fake: rig.anim.fake || null, backhand: !!rig.anim.backhand, pos: rig.root.position.toArray().map((v) => +v.toFixed(3)) } : null,
  }),
  stroke: () => ({ last: input.lastStroke }),
  /* v1.16 검증용 — 특정 자세를 고정해 렌더 (가위차기·앞 런지·사이드 런지) */
  poseLab: (st, n) => {
    const s2 = Object.assign({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, prep: 0 }, st || {});
    if (st && st.noSwing) { playerBody.swingState = null; playerBody.scT = -1; }
    let pTime = null;
    if (st && st.swing) {
      const sw2 = playerBody.swing(st.swing.type || 'smash', { backhand: !!st.swing.bh, rh: !!st.swing.rh });
      pTime = (st.swing.p || 0) * sw2.dur;
      sw2.t = pTime;
    }
    const scH = st && st.scHold != null ? st.scHold : null;
    for (let i = 0; i < (n || 1); i++) {
      playerBody.update(1 / 60, s2);
      // 자세를 고정해 여러 프레임 스무딩만 돌립니다(검증용)
      if (pTime != null && playerBody.swingState) playerBody.swingState.t = pTime;
      if (scH != null) playerBody.scT = scH;
    }
    renderer.render(scene, camera);
    const b = playerBody;
    const R = b.root;
    const wp = (o, dx, dy, dz) => {
      const v = new THREE.Vector3(dx || 0, dy || 0, dz || 0);
      o.localToWorld(v);
      return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)];
    };
    const ankL = wp(b.legL.ankle), ankR = wp(b.legR.ankle);
    /* v1.18 검증용 — 실제 경기 기준(관절 각·높이·발 간격·라켓 헤드 위치)을
     *  수치로 비교할 수 있게 신체 랜드마크를 함께 돌려줍니다. */
    return {
      scT: +b.scT.toFixed(3), kick: b.scKick,
      scTl: +(b._scTl || 0).toFixed(3), scW: +(b._scW || 0).toFixed(3),
      wtLoad: +(b._wtLoad || 0).toFixed(3), wtPush: +(b._wtPush || 0).toFixed(3),
      roll: +b.armL.hand.rotation.z.toFixed(2),
      hipL: +b.legL.hip.rotation.x.toFixed(2), hipR: +b.legR.hip.rotation.x.toFixed(2),
      kneeL: +b.legL.knee.rotation.x.toFixed(2), kneeR: +b.legR.knee.rotation.x.toFixed(2),
      spreadL: +b.legL.hip.rotation.z.toFixed(2), spreadR: +b.legR.hip.rotation.z.toFixed(2),
      ankYL: +b.legL.ankle.rotation.y.toFixed(2), ankYR: +b.legR.ankle.rotation.y.toFixed(2),
      footL: +b.legL.ankle.position.y.toFixed(3), footR: +b.legR.ankle.position.y.toFixed(3),
      hipY: +b.hips.position.y.toFixed(3), pelvis: +b.hips.rotation.y.toFixed(2),
      bodyZ: +b.body.position.z.toFixed(3),
      hipPos: wp(b.hips, 0, -b.hips.position.y * 0),
      headPos: wp(b.head), eyeY: +(wp(b.head)[1] + 0.12).toFixed(3),
      shoulder: [wp(b.armL.shoulder), wp(b.armR.shoulder)],
      elbow: [wp(b.armL.elbow), wp(b.armR.elbow)],
      hand: [wp(b.armL.hand), wp(b.armR.hand)],
      racketHead: b.racketHead ? wp(b.racketHead) : null,
      ankle: [ankL, ankR],
      stance: +Math.hypot(ankL[0] - ankR[0], ankL[2] - ankR[2]).toFixed(3),
      footY: [ankL[1], ankR[1]],
      torsoX: +b.torso.rotation.x.toFixed(2), torsoY: +b.torso.rotation.y.toFixed(2),
      armL: { sx: +b.armL.shoulder.rotation.x.toFixed(2), sz: +b.armL.shoulder.rotation.z.toFixed(2), ex: +b.armL.elbow.rotation.x.toFixed(2), wr: +b.armL.hand.rotation.x.toFixed(2) },
      armR: { sx: +b.armR.shoulder.rotation.x.toFixed(2), sz: +b.armR.shoulder.rotation.z.toFixed(2), ex: +b.armR.elbow.rotation.x.toFixed(2), sy: +b.armR.shoulder.rotation.y.toFixed(2) },
      /* v1.29.27 — 🦶 6코너 풋워크 실측용 */
      torsoZ: +b.torso.rotation.z.toFixed(3), hipsX: +b.hips.position.x.toFixed(3),
      split: +b.split.toFixed(3), splitLean: +(b.splitLean || 0).toFixed(3), splitDir: [b.splitDirX || 0, b.splitDirZ || 0],
      cornerFront: +(b.cornerFront || 0).toFixed(3), chinaK: +(b.chinaK || 0).toFixed(3), rhK: +(b.rhK || 0).toFixed(3),
      ankAzL: +b.legL.ankle.rotation.y.toFixed(3), ankAzR: +b.legR.ankle.rotation.y.toFixed(3), heelL: +(b.heelL || 0).toFixed(3), heelRoll: +(b._heelRoll || 0).toFixed(3),
    };
  },
  camAt: (x, y, z, tx, ty, tz, fov) => {
    camera.position.set(x, y, z); camera.lookAt(tx, ty, tz);
    if (fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
    camera.updateMatrixWorld();
    renderer.render(scene, camera);
  },
  /* 구질별 스윙 목표값(어깨·팔꿈치·손목·라켓면) — 검증용 */
  poseAt: (t, p, o) => {
    const r = playerBody._swingPose(t, p == null ? 0.4 : p, o || {});
    return { type: t, p: p == null ? 0.4 : p, sx: +r.sx.toFixed(3), sz: +r.sz.toFixed(3), ex: +r.ex.toFixed(3), wr: +r.wr.toFixed(3), roll: +r.roll.toFixed(3) };
  },
  deception: (pts) => detectDeception(pts),
  fakeLabel: (t, k, air) => fakeLabel(t, k, air),
  interval: () => ({
    phase: G.phase, score: G.match ? G.match.points : null,
    kicker: (document.getElementById('sb-kicker') || {}).textContent,
    note: (document.getElementById('sb-note') || {}).textContent,
    rest: G.rest ? { kind: G.rest.kind, t: +G.rest.t.toFixed(2), dur: G.rest.dur } : null,
    restView: restView.active ? { kind: restView.a && restView.a.kind, t: restView.a ? +restView.a.t.toFixed(2) : 0 } : null,
    orbit: G.camOrbit, bodyRest: playerBody.restActive(),
  }),
  proj: (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(camera); return { x: +v.x.toFixed(3), y: +v.y.toFixed(3), z: +v.z.toFixed(3) }; },
  projSh: () => {
    const v = new THREE.Vector3(G.sh.x, G.sh.y, G.sh.z).project(camera);
    return { x: +v.x.toFixed(3), y: +v.y.toFixed(3), z: +v.z.toFixed(3) };
  },
  orbit: (a, d, h, lookY, fov, tx, tz) => { G.camOrbit = a == null ? null : { a, d, h, lookY, fov, tx: tx == null ? null : tx, tz: tz == null ? null : tz }; },
  shotLabel: (t) => (SHOT[t] ? SHOT[t].label : t),
  phys: { simulate, solveShot, settleShot },
  classify: (o) => {
    const t = classifyShot(o);
    return { type: t, label: shotLabel(t), zone: o.zone };
  },
  zone: (z) => shotZone(z),
  gesture: (dir, power, o) => {
    o = o || {};
    if (o.x != null || o.z != null || o.y != null) {
      window.__SR.setupRally({
        x: o.x, y: o.y, z: o.z, vx: o.vx || 0, vy: o.vy || 0, vz: o.vz || 0,
        px: o.px, pz: o.pz, from: o.from || 'ai',
      });
    }
    const before = G.lastShotType;
    onSwing({ type: 'clear', aim: o.aim || 0, power, gesture: { dir, power } });
    return { pending: P.pending && P.pending.type, label: P.pending ? shotLabel(P.pending.type) : null, before };
  },
  camDir: () => {
    const v = new THREE.Vector3();
    camera.getWorldDirection(v);
    return { x: +v.x.toFixed(3), y: +v.y.toFixed(3), z: +v.z.toFixed(3), pitch: +(Math.asin(v.y) * 180 / Math.PI).toFixed(1) };
  },
  ind: () => {
    const el = document.getElementById('shuttle-ind');
    const ar = document.getElementById('si-arrow');
    /* v1.29.24 — 착지/아웃 예상 칩(#land-ind)은 완전 제거됨(DOM 0 · 표시 0) */
    return {
      show: !!(el && el.classList.contains('show')),
      left: el && el.style.left,
      top: el && el.style.top,
      alt: (document.getElementById('si-alt') || {}).textContent,
      arrow: ar && ar.style.transform,
      landEl: !!document.getElementById('land-ind'),
      land: { show: false, left: '', top: '', text: '', arrow: '', removed: true },
    };
  },
  stick: () => {
    const s = document.getElementById('stick');
    const k = document.getElementById('stick-knob');
    const r = s ? s.getBoundingClientRect() : null;
    return {
      on: !!(s && s.classList.contains('on')),
      rect: r ? { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) } : null,
      opacity: s ? getComputedStyle(s).opacity : null,
      knob: k ? k.style.transform : null,
      move: { x: +input.move.x.toFixed(3), y: +input.move.y.toFixed(3) },
      visible: s ? getComputedStyle(s).display !== 'none' : false,
    };
  },
  now: () => G.now,
  /* v1.20 검증용 — 포인터 역할 분리(조이스틱/스와이프) 상태 */
  inputDebug: () => ({
    stickId: input.stick.id, swipeId: input.swipe.id,
    pointers: [...input.pointers], trail: input.swipeTrail.length,
    move: { x: +input.move.x.toFixed(3), y: +input.move.y.toFixed(3) },
    ring: input.swipe.ring, anchored: input.swipe.anchored, moved: +input.swipe.moved.toFixed(1),
  }),
  toMenu: goMenu,
  coin: (n) => addCoins(n),
  errors: () => (window.__SR_ERR || []).slice(),
  /* ============ v1.28.19 검증용 — 트로피·아레나 · 상자 · 스킬 조각 · 스킨 보너스 · 콤보 · 발사기 ============ */
  trophy: () => ({
    trophy: save.trophy || 0, arena: arenaInfo(save.trophy || 0),
    unlockedLeague: unlockedLeague(), promoReady: promoReady(), cap: leagueCap(unlockedLeague()),
    autoDiff: autoDiff(save.trophy || 0),
    list: ARENAS.map((a) => ({ id: a.id, name: a.name, sub: a.sub, min: a.min, max: a.max, chests: a.chests, partMax: a.partMax })),
  }),
  setTrophy: (n) => { save.trophy = Math.max(0, Math.min(TROPHY_MAX, Math.round(n || 0))); syncUnlockedToTrophy(save.trophy); persist(); applyRankVisuals(); ui.refreshMenu(); return save.trophy; },
  /* v1.28.57 — 조(리그) 자동 매칭 · 승급 도전 · 하위 조 도전 검증용 */
  league: () => ({ unlockedLeague: unlockedLeague(), promoReady: promoReady(), cap: leagueCap(unlockedLeague()), trophy: save.trophy || 0, arena: arenaInfo(save.trophy || 0), autoDiff: autoDiff(save.trophy || 0) }),
  setUnlockedLeague: (i) => { const r = setUnlockedLeague(i); applyRankVisuals(); ui.refreshMenu(); return r; },
  promoteLeague: () => { const r = promoteLeague(); applyRankVisuals(); ui.refreshMenu(); return r; },
  leaguePromo: () => startLeaguePromo(),
  /* v1.28.91 — 🔥 조 승급 보스전 검증용 */
  boss: {
    state: () => {
      const slot = currentBossSlot();
      const b = bossOfSlot(slot);
      return {
        ready: bossReadyNow(), slot: slot, final: finalBossOpen(), promoReady: promoReady(),
        cleared: Object.assign({}, (save.boss && save.boss.cleared) || {}), retry: (save.boss && save.boss.retry != null) ? save.boss.retry : null,
        titles: bossTitles().slice(),
        def: b ? { key: b.key, name: b.name, who: b.who || '', whoEn: b.whoEn || '', vrm: b.vrm || '', photo: b.photo || '', tag: b.tag, icon: b.icon, style: b.style, slot: b.slot, promo: !!b.promo, final: !!b.final, reward: b.reward, aura: b.aura, kit: b.kit, desc: b.desc } : null,
        diff: b ? b.diff : null,
        intro: G.bossIntro ? { name: G.bossIntro.boss.name, who: G.bossIntro.boss.who || '', photo: G.bossIntro.boss.photo || '', slot: G.bossIntro.slot, final: !!G.bossIntro.final, t0: Math.round(G.bossIntro.t0) } : null,
        aura: G.bossAura ? { color: G.bossAura.color, visible: bossAura.visible, opacity: +bossAura.material.opacity.toFixed(2), pos: [+bossAura.position.x.toFixed(2), +bossAura.position.z.toFixed(2)] } : null,
        pause: !!G.pause,
        rival: G.rival ? { id: G.rival.id, name: G.rival.name, boss: !!G.rival.boss, who: (G.rival.boss && G.rival.boss.who) || '', slot: G.rival.bossSlot | 0, final: !!G.rival.final } : null,
      };
    },
    defs: () => BOSSES.map((b) => ({ key: b.key, name: b.name, who: b.who || '', whoEn: b.whoEn || '', vrm: b.vrm || '', photo: b.photo || '', icon: b.icon || '🔥', tag: b.tag, slot: b.slot, promo: !!b.promo, final: !!b.final, style: b.style, reward: b.reward, diff: b.diff, aura: b.aura, kit: b.kit })),
    skipIntro: () => { if (G.bossIntro) { G.bossIntro.t0 = -1e9; return true; } return false; },
    /* v1.29.27 — 보스 밸런스 계단 검증용(전 보스 diff 수치) */
    diffs: () => BOSSES.map((b) => ({ key: b.key, who: b.who || '', slot: b.slot, final: !!b.final, diff: Object.assign({}, b.diff) })),
    start: () => startLeaguePromo(),
    rewardText: (b) => bossRewardText(b),
    /* v1.29.24 — 보스 승리 보상 지급 검증용(프리미엄 박스 연계: 슬롯 저장 / 꽉 차면 즉시 개봉) */
    grantReward: (slot) => { const b = bossOfSlot(slot == null ? currentBossSlot() : slot); const r = grantBossReward(b, slot == null ? currentBossSlot() : slot | 0); try { ui.renderChests(); ui._updateTopBar(); } catch (e) {} return { keys: r.keys, chest: r.chest, premium: r.premium, title: r.title }; },
  },
  startChallenge: (i) => startChallenge(i),
  startBossRematch: (slot) => startBossRematch(slot),
  openChallengeSheet: () => ui.openChallengeSheet(),
  closeChallengeSheet: () => ui.closeChallengeSheet(),
  challengeSheetOpen: () => !!ui._chOpen,
  tacticKey: () => challengeState(),
  claimTacticKey: () => claimTacticKey(),
  addTrophy: (n) => addTrophy(n),
  trophyRoad: () => trophyRoadRows(),
  claimTrophyRoad: (id) => claimTrophyRoad(id),
  trophyAnim: () => G.trophyAnim || null,
  trophyFx: () => ui._tpFx || null,
  openTrophyRoad: (focus) => ui.openTrophyRoad({ focus: focus || 'here' }),
  closeTrophyRoad: () => ui.closeTrophyRoad(),
  roadOpen: () => !!ui._trOpen,
  chests: {
    slots: () => chestSlots(),
    grant: (type) => grantChest(type || rollChestForArena()),
    roll: (idx) => rollChestForArena(idx),
    unlock: (i) => startChestUnlock(i),
    tick: () => chestsTick(),
    finish: (i) => { const c = save.chests.slots[i]; if (c && c.state === 'unlocking') { c.endsAt = Date.now() - 1; chestsTick(); persist(); } return chestSlots(); },
    open: (i, instant, opt) => openChestSlot(i, Object.assign({ instant: !!instant }, opt || {})),
    types: () => Object.keys(CHEST_TYPES).map((k) => ({ id: k, ...CHEST_TYPES[k] })),
    /* v1.28.60 — 6등급 상자 확률표·추첨 검증용 */
    odds: () => chestOddsTable(),
    legendOdds: () => chestLegendOdds(),
    grades: () => SKIN_GRADES.map((g) => Object.assign({}, g)),
    dropGrade: (rng) => rollChestDropGrade(rng),
    skinGrade: (g, rng) => rollSkinGradeForChest(g, rng),
    rollSkin: (type, rng) => rollChestSkin(CHEST_TYPES[type || 'wood'] || CHEST_TYPES.wood, 0, rng),
    /* 시뮬레이션: n회 추첨 — 등급 분포·전설/히든 비율(%) (저장본 무변경) */
    sim: (n) => {
      const N = Math.max(100, n | 0 || 100000);
      const drop = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0 }, skin = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0 };
      let legend = 0;
      for (let i = 0; i < N; i++) {
        const dg = rollChestDropGrade();
        const sg = rollSkinGradeForChest(dg);
        drop[dg]++; skin[sg]++;
        if (sg >= 5) legend++;
      }
      const pct = (o) => { const out = {}; Object.keys(o).forEach((k) => { out[k] = +(o[k] / N * 100).toFixed(2); }); return out; };
      return { n: N, dropPct: pct(drop), skinPct: pct(skin), legendPct: +(legend / N * 100).toFixed(2) };
    },
  },
  /* v1.28.52 — 🔑 열쇠 · 내장 라켓 스킨 · 3D 뷰어 · 데이터 초기화 검증용 */
  keys: {
    price: () => keyPrice(),
    count: () => keysCount(),
    buy: (n) => buyKey(n == null ? 1 : n),
    add: (n) => addKeys(n == null ? 1 : n),
    rule: () => ({ price: KEY.price, maxStack: KEY.maxStack, start: KEY.start }),
  },
  /* ============ v1.28.70 검증용 — 감정표현 · 승리 세리머니 · 출석 · 연승 열쇠 ============ */
  emotes: {
    catalog: () => EMOTES.map((e) => Object.assign({}, e)),
    owned: () => ownedEmotes(),
    ownedOf: (id) => emoteOwned(id),
    equipped: () => { const e = equippedEmote(); return e ? e.id : null; },
    unlock: (id) => { const r = unlockEmote(id); try { ui._updateTopBar(); ui.syncEmoteBlock(); } catch (e) {} return r; },
    equip: (id) => { const r = equipEmote(id); try { ui.syncEmoteBlock(); } catch (e) {} return r; },
    grant: (id) => { const ok = grantEmote(id); try { ui.syncEmoteBlock(); } catch (e) {} return ok; },
    tap: () => emoteTap(),
    state: () => ({ equipped: (equippedEmote() || {}).id || null, active: !!(playerBody.emoteA), id: playerBody.emoteA ? playerBody.emoteA.id : null,
      t: playerBody.emoteA ? +playerBody.emoteA.t.toFixed(2) : 0, dur: playerBody.emoteA ? playerBody.emoteA.dur : 0,
      bubbleMe: !!(G.emoteFxSelf && G.emoteFxSelf.me > performance.now()), bubbleAi: !!(G.emoteFxSelf && G.emoteFxSelf.ai > performance.now()),
      block: !!(save.settings && save.settings.emoteBlock), blockedCount: G.emoteBlocked || 0,
      aiActive: !!(opponent && opponent.athlete && opponent.athlete.emoteA), aiId: opponent && opponent.athlete && opponent.athlete.emoteA ? opponent.athlete.emoteA.id : null }),
  },
  celebs: {
    catalog: () => VICTORY_CELEBS.map((c) => Object.assign({}, c)),
    owned: () => ownedCelebs(),
    ownedOf: (id) => celebOwned(id),
    equipped: () => { const c = equippedCeleb(); return c ? c.id : null; },
    unlock: (id) => { const r = unlockCeleb(id); try { ui._updateTopBar(); } catch (e) {} return r; },
    equip: (id) => equipCeleb(id),
    grant: (id) => grantCeleb(id),
    state: () => {
      const v = G.victory;
      const ts = playerBody.tossState ? playerBody.tossState() : null;
      return { phase: G.phase, active: !!v, id: v ? v.id : null, t: v ? +v.t.toFixed(2) : 0, dur: v ? v.dur : 0,
        bodyActive: !!playerBody.victA, bodyId: playerBody.victA ? playerBody.victA.id : null, toss: ts,
        ui: !!(document.getElementById('victory-ui') && !document.getElementById('victory-ui').classList.contains('hidden')),
        sub: (document.getElementById('victory-sub') || {}).textContent || '', resultVisible: !document.getElementById('result').classList.contains('hidden'),
        aiActive: !!(opponent && opponent.athlete && opponent.athlete.victA) };
    },
    play: (id) => { if (!playerBody.victory(id)) return false; return true; },
    skip: () => finishVictory(true),
  },
  emoteBlock: (v) => toggleEmoteBlock(v),
  aiTaunt: (id) => aiTaunt(id),   // v1.28.80 — AI 도발(상대 말풍선) 검증용
  peerEmote: (p) => applyPeerEmote(p),
  peerVictory: (p) => applyPeerVictory(p),
  attendance: {
    state: (ms) => attendanceState(ms),    tick: (ms) => attendanceTick(ms),
    claim: (day, ms) => { const r = claimAttendance(day, ms); try { ui._updateTopBar(); ui.refreshMenu(); if (ui._kcOpen) ui.renderKeyChest(); if (ui._kiOpen) ui.renderKeyInfo(); if (ui._bnOpen) ui.renderBenefit(); } catch (e) {} return r; },
    open: () => ui.openBenefit('attend'),
    close: () => ui.closeBenefit(),
    days: () => ATTENDANCE_DAYS,
    rewards: () => ATTENDANCE_REWARDS.map((r) => Object.assign({}, r, { text: attendanceRewardFullText(r) })),
    rewardOf: (d) => { const r = attendanceRewardOf(d); return Object.assign({}, r, { text: attendanceRewardFullText(r) }); },
    setDays: (n) => { save.attendance.days = Math.max(0, Math.round(n || 0)); persist(); try { ui.refreshMenu(); if (ui._bnOpen) ui.renderBenefit(); } catch (e) {} return attendanceState(); },
    reset: () => { save.attendance = { last: '', days: 0, claimed: [], claimDate: '', month: '' }; persist(); try { ui.refreshMenu(); if (ui._bnOpen) ui.renderBenefit(); } catch (e) {} return attendanceState(); },
  },
  streakInfo: () => ({ streak: save.profile.streak || 0, best: save.profile.bestStreak || 0, remain: streakKeyRemain(save.profile.streak || 0), every: STREAK_KEY_EVERY, reward: STREAK_KEY_REWARD, trophyBonus: streakTrophyBonus(save.profile.streak || 0) }),
  streakTrophy: (n) => streakTrophyBonus(n),
  /* v1.28.80 — 로비 캐릭터 톡! 반응 검증 훅 */
  lobby: {
    tap: (id) => lobbyTap(id),
    state: () => ({ seq: G.lobbyTapSeq || 0, last: G.lobbyTap || null, body: playerBody ? playerBody.lobbyTapState() : null,
      bubbleOn: !!(document.getElementById('lobby-bubble') && document.getElementById('lobby-bubble').classList.contains('show')),
      bubbleTxt: (document.getElementById('lobby-bubble') || {}).textContent || '',
      hearts: document.querySelectorAll('#lobby-hearts .lh').length,
      contact: gym && gym.lobbyContact ? gym.lobbyContact(null) : null }),
  },
  setStreak: (n) => { save.profile.streak = Math.max(0, Math.round(n || 0)); save.profile.bestStreak = Math.max(save.profile.bestStreak || 0, save.profile.streak); persist(); try { ui.refreshMenu(); } catch (e) {} return save.profile.streak; },
  viewerObj: viewer,
  viewerState: () => viewer.state(),
  viewerInline: () => { try { return viewer.inlineState ? viewer.inlineState() : null; } catch (e) { return null; } },
  viewerClose: () => { try { return viewer.open ? viewer.close() : false; } catch (e) { return false; } },
  openViewer: (o) => {
    if (typeof o === 'string') {
      const sk = skinById(o);
      if (!sk) return null;
      return ui.openSkinViewer(sk.id);
    }
    return viewer.openWith(o || {
      skinId: save.equippedSkin || null,
      name: save.equippedSkin && skinById(save.equippedSkin) ? skinById(save.equippedSkin).name : '내 라켓',
      /* v1.28.69 — 등급 1:1: 장착 스킨이 있으면 그 스킨의 고유 rarity 우선(racketGrade 덮어쓰기 금지) */
      rarity: (save.equippedSkin && skinById(save.equippedSkin) ? skinById(save.equippedSkin).rarity : racketGrade()),
      owned: true, cfg: racket(),
    });
  },
  closeViewer: () => viewer.close(),
  resetData: () => resetGameData(),
  economy: () => ({
    reward: Object.assign({}, REWARD), combo: Object.assign({}, COMBO_COINS), key: Object.assign({}, KEY),
    missions: MISSIONS.map((m) => ({ id: m.id, coin: m.coin })), tactics: TACTIC_CHALLENGES.map((c) => ({ id: c.id, coin: c.coin })),
    chests: Object.keys(CHEST_TYPES).map((k) => ({ id: k, coin: CHEST_TYPES[k].coin.slice(), unlockSec: CHEST_TYPES[k].unlockSec, skinChance: CHEST_TYPES[k].skinChance, dupShards: CHEST_TYPES[k].dupShards.slice(), skinRarity: Object.assign({}, CHEST_TYPES[k].skinRarity) })),
    training: TRAINING.map((t) => ({ key: t.key, fee: t.fee, coin: t.coin, clearCoin: t.clearCoin, net: t.target * t.coin - t.fee + t.clearCoin })),
    feeder: { hitGold: FEEDER.hitGold, step: FEEDER.comboGoldStep, cap: FEEDER.hitGoldCap, hitExp: FEEDER.hitExp, dailyGoldCap: FEEDER.dailyGoldCap, dailyExpCap: FEEDER.dailyExpCap },
    normal: Object.assign({}, NORMAL_PER_HIT),
  }),
  /* v1.28.36 — 전술 도전 3개 시트 검증용 */
  challengeState: () => challengeState(),
  /* v1.28.36 — 스킨 슬림화 · 상자 전용 획득 검증용 */
  skins: {
    coreParts: () => JSON.parse(JSON.stringify(CORE_PARTS)),
    coreBodies: () => CORE_BODIES.slice(),
    pool: () => coreSkinPool(),
    buy: (slot, id) => buySkin(slot, id),
    catalog: () => RACKET_SKINS.map((k) => ({ id: k.id, name: k.name, emoji: k.emoji, rarity: k.rarity, hidden: k.hidden, color: k.color, color2: k.color2, tag: k.tag, cfg: Object.assign({}, k.cfg),
      evo: k.evo || null, evoStage: k.evoStage || 0, evoName: k.evoName || null, evoLine: k.evoLine || null, visualRank: skinVisualRank(k.rarity) })),
    evoLines: () => SKIN_EVOLUTION_LINES.map((ln) => ({ id: ln.id, name: ln.name, icon: ln.icon, stages: ln.stages.slice(), stageNames: ln.stageNames.slice(),
      resolved: ln.stages.map((id) => { const sk = skinById(id); return sk ? { id, rarity: sk.rarity, name: sk.name } : null; }) })),
    evoOf: (id) => skinEvoOf(id),
    gradeVisual: () => JSON.parse(JSON.stringify(SKIN_GRADE_VISUAL)),
    skinsPool: () => RACKET_SKINS.filter((k) => k.rarity !== 'c').map((k) => ({ id: k.id, name: k.name, rarity: k.rarity, hidden: k.hidden })),
    owned: () => ownedSkins(),
    ownedOf: (id) => skinOwned(id),
    grant: (id) => grantSkin(id),
    equip: (id) => { const ok = equipSkin(id); if (ok) { applyRacket(); ui.refreshMenu(); ui.renderBag && ui.renderBag(); } return ok; },
    byRarity: (r) => skinRarityPool(r).map((k) => k.id),
  },
  shards: (id, n) => {
    save.skills.shards = save.skills.shards || {};
    if (id && n != null) { save.skills.shards[id] = Math.max(0, (save.skills.shards[id] || 0) + (n | 0)); persist(); }
    return Object.assign({}, save.skills.shards);
  },
  /* v1.29.24 — 파츠 SVG 아이콘 검증용 */
  partIcon: (part, skinId) => { const sk = skinById(skinId); return sk ? partIconImg(part, sk) : ''; },
  /* v1.29.24 — ✨ 등급별 파편 · 파편 합성 검증용 (기존 evolve: 라켓 진화와 이름 충돌 피해 evolveShard) */
  evolveShard: {
    info: () => evolveInfo(),
    try: (key, rng) => { const r = evolveByShards(key, rng); try { ui.renderBag(); if (ui._evolveOpen) ui.renderEvolveSheet(); } catch (e) { /* 무시 */ } return r; },
    open: () => ui.openEvolveSheet(),
    close: () => ui.closeEvolveSheet(),
    shards: (key) => (key ? gradeShardCount(key) : gradeShardTotal()),
    gradeShards: () => gradeShardsSnapshot(),
    add: (key, n) => { const r = addGradeShard(key, n); try { ui.renderBag(); if (ui._evolveOpen) ui.renderEvolveSheet(); } catch (e) { /* 무시 */ } return r; },
    addMany: (map) => { const r = addGradeShards(map); try { ui.renderBag(); if (ui._evolveOpen) ui.renderEvolveSheet(); } catch (e) { /* 무시 */ } return r; },
    pity: (key) => craftPityOf(key),
    setPity: (key, n) => { save.craftPity = save.craftPity || {}; save.craftPity[key] = Math.max(0, n | 0); persist(); try { if (ui._evolveOpen) ui.renderEvolveSheet(); } catch (e) { /* 무시 */ } return evolveInfo(); },
    fx: () => (ui.craftFxState ? ui.craftFxState() : null),
    result: () => (ui.craftResultState ? ui.craftResultState() : null),
    closeResult: () => { try { return ui.closeCraftResult(); } catch (e) { return false; } },
  },
  /* v1.29.24 — 2년 밸런스 수치(정적 검증 보조) */
  balance: () => {
    let expTotal = 0; for (let lv = 1; lv < LEVEL.MAX; lv += 1) expTotal += LEVEL.expFor(lv);
    let statOne = 0; for (let lv = STAT.MIN; lv < STAT.MAX; lv += 1) statOne += statCost(lv);
    let tacticTotal = 0; ['jumpSmash', 'slideReach', 'crossHairpin'].forEach((id) => { for (let lv = 0; lv < TACTIC_MAX; lv += 1) tacticTotal += (Math.round((TACTICS.find((t) => t.id === id).base + TACTICS.find((t) => t.id === id).step * lv) / 10) * 10); });
    let evoTotal = 0; for (let lv = 1; lv < EVOLVE.length; lv += 1) evoTotal += EVOLVE[lv].cost;
    return { expTotal, statOne, statAll: statOne * 3, tacticTotal, evoTotal, skillShardNeed: SKILL_SHARD_NEED.slice(), skillCoinCost: SKILL_COIN_COST.slice(),
      shardEvolve: SHARD_EVOLVE.map((t) => Object.assign({}, t)), dupShards: Object.assign({}, DUP_SHARDS), dupGold: Object.assign({}, DUP_GOLD),
      gradeShardKeys: GRADE_SHARD_KEYS.slice(), gradeShardName: Object.assign({}, GRADE_SHARD_NAME),
      trophyMax: TROPHY_MAX, feeder: { hitGold: FEEDER.hitGold, cap: FEEDER.hitGoldCap, hitExp: FEEDER.hitExp, dailyGoldCap: FEEDER.dailyGoldCap, dailyExpCap: FEEDER.dailyExpCap },
      testChance: SHARD_EVOLVE.map((t) => [shardEvolveChance(t, 0), shardEvolveChance(t, 1), shardEvolveChance(t, 99)]) };
  },
  comboInfo: () => ({ combo: G.combo, buff: G.comboBuff, tier: G.comboTier, best: G.comboBest, pct: comboBuffPct() }),
  feeder: {
    start: (type) => startFeeder(type),
    launch: () => launchFeederBall(),
    hit: (q) => { if (G.sh) G.sh.hitQuality = q || 'good'; feederHit(); return true; },
    end: (why) => { finishFeeder(why || 'quit'); return true; },
    shots: () => TRAINING_SHOTS.map((s) => ({ key: s.key, name: s.name, icon: s.icon })),
    daily: () => Object.assign({}, feederDailyState()),
    grant: (g, e) => feederDailyGrant(g, e),
    machine: () => ({ visible: machine.group.visible, pos: machine.group.position.toArray().map((v) => +v.toFixed(2)), lamp: +machine.ring.material.emissiveIntensity.toFixed(2) }),
    state: () => (G.feeder ? {
      key: G.feeder.key, shot: G.feeder.shot.key, name: G.feeder.shot.name, lives: G.feeder.lives, success: G.feeder.success,
      combo: G.feeder.combo, bestCombo: G.feeder.bestCombo, speedLv: G.feeder.speedLv, coin: G.feeder.coin, exp: G.feeder.exp,
      speedMult: +(G.feeder.speedMult || 1).toFixed(3), hitGold: feederHitGold(G.feeder.combo + 1), paid: !!G.feeder.paid,
      maxSpeed: Math.round(G.feeder.maxSpeed || 0), lastSpeed: G.feeder.lastSpeed || 0, launches: G.feeder.launches,
      target: G.feeder.target || null, land: G.feeder.lastLand || null, done: !!G.feeder.done,
    } : null),
  },
  racketBonus: () => Object.assign({}, racketBonus(), { grade: racketGrade() }),
  /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 검증용 */
  collection: {
    state: () => Object.assign({}, collectionState()),
    owned: () => collectionOwnedIds(),
    bonusOf: (id) => Object.assign({}, collectionBonusOf(id)),
    textOf: (id) => collectionBonusText(id),
    ruleOf: (gk) => collectionGradeRuleText(gk),
    consts: () => ({ bonus: JSON.parse(JSON.stringify(COLLECTION_BONUS)), onlineCap: COLLECTION_ONLINE_CAP, total: RACKET_SKINS.length, names: Object.assign({}, COLLECTION_STAT_NAME) }),
    applied: () => Object.assign({}, G.collectionApplied || null),
    stats: () => (G.stats ? { moveSpeed: +G.stats.moveSpeed.toFixed(4), smashSpeed: +G.stats.smashSpeed.toFixed(4), staminaMax: +G.stats.staminaMax.toFixed(3) } : null),
    racket: () => Object.assign({}, racketBonus()),
    queue: () => collectionToastQueue(),
    sync: () => { syncStats(); return Object.assign({}, G.collectionApplied || null); },
  },
  /* ============ v1.28.69 검증용 — 스킨 패시브 · 로비 라이브 배경 ============ */
  skinPassiveOf: (id) => { const p = skinPassive(id); return p ? Object.assign({}, p) : null; },
  skinBonusOf: (id) => (skinById(id) ? { stat: skinStatText(id), passive: skinPassiveText(id) } : null),
  skinPassivesAll: () => RACKET_SKINS.map((k) => Object.assign({ id: k.id, rarity: k.rarity, grade: skinGradeNum(k.rarity) }, skinPassive(k.id), { statText: skinStatText(k.id), passiveText: skinPassiveText(k.id) })),
  passiveState: () => ({
    skinId: G.skinId, theme: G.skinPass ? G.skinPass.theme : null,
    expPct: G.skinPass ? G.skinPass.expPct : 0, goldPct: G.skinPass ? G.skinPass.goldPct : 0,
    smashStreak: G.smashStreak || 0, oppSlowK: +oppSlowK().toFixed(3), iceSlowT: +(G.iceSlowT || 0).toFixed(2),
    waterDrainK: waterDrainK(), windSpeedK: windSpeedK(), pressureK: pressureK(), atPressure: atPressure(),
    proc: Object.assign({}, G.passiveProc),
    stats: G.stats ? { moveSpeed: +G.stats.moveSpeed.toFixed(3), smashSpeed: +G.stats.smashSpeed.toFixed(3), staminaMax: +G.stats.staminaMax.toFixed(2) } : null,
    maxStamina: P.maxStamina, defStepT: +(G.defStepT || 0).toFixed(2), defendTarget: +(P.defendTarget || 0).toFixed(2),
  }),
  lobbyState: () => ({
    t: +(G.lobbyT || 0).toFixed(3), cam: Object.assign({}, G.lobbyCam), skin: G.lobbySkin,
    playerVisible: playerBody.root.visible, oppVisible: !!(opponent && opponent.athlete && opponent.athlete.root.visible),
    rigVisible: !!(rig.root && rig.root.visible), frames: G.lobbyFrames || 0, renders: G.lobbyRenders || 0, paused: !!G.lobbyPaused,
    fov: camera.fov,
  }),
  /* ============ v1.28.19 검증용 — 시속 전광판 · 인생 스매시 리플레이 · 9:16 공유 카드 · 전술 챌린지 ============ */
  speedBoard: () => ({
    bestSpeedKmh: save.record.bestSpeedKmh || 0,
    bestSmashKmh: save.record.bestSmashKmh || 0,
    matchBest: (G.matchStats && G.matchStats.bestSmashKmh) || 0,
    bestSmash: (G.matchStats && G.matchStats.bestSmash) || null,
    badge: (() => {
      const b = document.getElementById('speed-badge');
      return b ? { show: b.classList.contains('show'), record: b.classList.contains('record'), val: (document.getElementById('speed-val') || {}).textContent || '', shot: (document.getElementById('speed-shot') || {}).textContent || '', rec: (document.getElementById('speed-rec') || {}).textContent || '' } : null;
    })(),
  }),
  replay: {
    best: () => replayInfo(),
    play: () => playBestSmashReplay(),
    skip: () => skipReplay(),
    state: () => (G.replay && G.replay.playing ? {
      playing: true, t: +G.replay.playing.t.toFixed(2), n: G.replay.playing.n, hitIndex: G.replay.playing.hitIndex, shownHit: !!G.replay.playing.shownHit,
      ui: !document.getElementById('replay-ui').classList.contains('hidden'),
      kmh: (document.getElementById('rp-kmh') || {}).textContent || '',
      progress: +parseFloat((document.getElementById('rp-fill') || {}).style.width || '0').toFixed(1) || 0,
    } : { playing: false, ui: !document.getElementById('replay-ui').classList.contains('hidden') }),
  },
  shareCard: () => openShareCard(),
  challenge: {
    state: () => challengeState(),
    ensure: () => ensureTacticChallenges(),
    claimKey: () => claimTacticKey(),
    bump: (id, n) => bumpTactic(id, n),
    evalPoint: (who, reason) => { tacticOnPoint(who || 'me', reason || 'IN'); return challengeState(); },
    pool: (i) => tacticPool(i).map((c) => c.id),
    daily: (d, i) => dailyTacticIds(d, i),
    force: (ids) => {
      const date = todayKey();
      const list = (ids || []).filter((id) => !!tacticChallenge(id)).slice(0, 3);
      const progress = {};
      list.forEach((id) => { progress[id] = 0; });
      save.challenge = { date, arena: arenaIndex(save.trophy || 0), ids: list, progress, cleared: [], meta: { cleanStreak: 0, cleanBest: 0 }, keyClaimed: false };
      persist(); refreshTacticHud();
      return challengeState();
    },
    reset: () => {
      save.challenge = { date: '', arena: -1, ids: [], progress: {}, cleared: [], meta: { cleanStreak: 0, cleanBest: 0 }, keyClaimed: false };
      persist(); ensureTacticChallenges(); refreshTacticHud();
      return challengeState();
    },
  },
  ui,
};
