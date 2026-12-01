/* ============================================================
 * main.js — 스매시 랠리 3D 게임 엔진
 *  1인칭/3인칭 · 서브 · 랠리 · 판정 · 스탯/체력 · AI 코스 공략 · 육성
 * ============================================================ */
import * as THREE from 'three';
import { COURT, DIFF, REWARD, fx as statFx, BODIES, statCost, STAT } from './config.js';
import {
  save, persist, racket, addCoins, readUrlSkin, parseRacketInput, applyImported, exportCode,
} from './store.js';
import { buildGym } from './court.js';
import { RacketRig, RacketTrail, buildRacketModel } from './racket.js';
import { Athlete } from './athlete.js';
import { Opponent, AI_STYLES } from './ai.js';
import { ShuttleView } from './shuttle.js';
import { Effects, fxPalette } from './effects.js';
import { Input } from './input.js';
import { Match } from './rules.js';
import { sfx } from './audio.js';
import { solveShot, simulate, advance, makeShuttle, netTopAt } from './physics.js';
import { UI, gradeOf, recommendDiff, toast } from './ui.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;

/* ---------------- 렌더러 · 씬 ---------------- */
const canvas = document.getElementById('scene');
const QS = new URLSearchParams(location.search);
const PERF = QS.has('perf');
const TESTMODE = QS.has('test');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !PERF, powerPreference: 'high-performance', preserveDrawingBuffer: true });
renderer.setPixelRatio(PERF ? 1 : Math.min(window.devicePixelRatio || 1, 2));
renderer.shadowMap.enabled = !PERF;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050c0a);
scene.fog = new THREE.FogExp2(0x06110d, 0.012);
const camera = new THREE.PerspectiveCamera(62, window.innerWidth / window.innerHeight, 0.05, 90);
scene.add(camera);

buildGym(scene, renderer);
const fx = new Effects(scene, camera);

/* ---------------- 엔티티 ---------------- */
let rig = new RacketRig(camera, racket(), save.settings.leftHand);
const trail = new RacketTrail(scene, '#e9fbff');
const shuttleView = new ShuttleView(scene);

const playerBody = new Athlete({
  kit: { shirt: 0x1f6fd0, shorts: 0x10151f, accent: 0xd6ff4f, shoe: 0xf4f6f2, hair: 0x161210 },
  racket: racket(),
  onFootstep: (v) => sfx.footstep(v * 0.8),
});
playerBody.root.position.set(0, 0, -2.6);
scene.add(playerBody.root);

const opponent = new Opponent(scene, { style: save.settings.style || 'attacker', racket: { body: 'aero', frame: 'carbon', string: 'white', grip: 'black', stencil: 'none', charm: 'none', effect: 'none' } });

const input = new Input(canvas, { stick: document.getElementById('stick'), knob: document.getElementById('stick-knob') });

/* ---------------- 게임 상태 ---------------- */
const P = {
  x: 0, z: -2.6, vx: 0, vz: 0,
  stamina: 100, maxStamina: 100,
  speedNow: 0, swingT: 0, pending: null, swingCool: 0,
  bobPhase: 0, fatigue: 0, breathe: 0,
};
const G = {
  phase: 'menu',
  view: '1p',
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
  bounceT: 0,
  lastCallout: '',
  hist: [],
  busy: false,
};

/* 게임 시간 · 예약 작업 (브라우저 타이머 대신 프레임 기반 — 일시정지/재시작에 안전) */
G.now = 0;
G.timers = [];
function after(sec, fn) { G.timers.push({ t: sec, fn }); }
function runTimers(dt) {
  for (let i = G.timers.length - 1; i >= 0; i--) {
    const tm = G.timers[i];
    tm.t -= dt;
    if (tm.t <= 0) { G.timers.splice(i, 1); try { tm.fn(); } catch (e) { console.error(e); } }
  }
}
function clearTimers() { G.timers.length = 0; }

/* UI */
const ui = new UI({
  sfx,
  startMatch,
  pause: (on) => setPause(on),
  quitToMenu,
  serve,
  applyRacket,
  onHandChange: () => { rig.setLeftHand(save.settings.leftHand); },
  onStatsChanged: () => { syncStats(); },
  toMenu: () => { ui.hideResult(); goMenu(); },
});

function syncStats() {
  G.stats = statFx(save.stats);
  P.maxStamina = G.stats.staminaMax;
  if (!P.stamina || P.stamina > P.maxStamina) P.stamina = P.maxStamina;
  ui.setChips();
}

/* 첫 진입 스킨 (?c= / ?racket=) */
(function initSkin() {
  const r = readUrlSkin();
  if (r && r.ok) setTimeout(() => toast('셔틀릭스 라켓 스킨을 불러왔어요'), 900);
  else if (r && r.error) setTimeout(() => toast(r.error), 900);
})();

function applyRacket() {
  const cfg = racket();
  rig.setConfig(cfg);
  rig.setLeftHand(save.settings.leftHand);
  playerBody.setRacket(cfg);
  const fxCol = fxPalette(cfg.effect).ring;
  trail.setColor(fxCol);
  G.racketCfg = cfg;
}
applyRacket();
syncStats();
P.stamina = P.maxStamina;
ui.syncMute();
sfx.setMuted(!!save.settings.muted);

/* ---------------- 뷰포트 ---------------- */
function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = G.view === '3p' ? 56 : (w > h ? 60 : 74);
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 120));
resize();

/* ---------------- 서비스 위치 ---------------- */
function servicePos(who) {
  const sign = G.match.serveCourtSign(who);
  if (who === 'me') return { x: sign * 1.05, z: -1.55 };
  return { x: sign * 1.05, z: 1.55 };
}

function placeForServe() {
  const m = G.match;
  const sp = servicePos(m.server);
  if (m.server === 'me') {
    P.x = sp.x;
    P.z = sp.z;
    playerBody.root.position.set(P.x, 0, P.z);
    P.vx = P.vz = 0;
    G.sh.x = P.x + 0.22; G.sh.y = 1.02; G.sh.z = P.z + 0.12;
    G.sh.vx = G.sh.vy = G.sh.vz = 0;
    G.sh.landed = false; G.sh.net = false; G.sh.letCord = false;
    G.sh.serveHold = true;
    shuttleView.show(G.sh, 1.34);
    ui.showServe(true);
    ui.hint('숏 서브는 네트 앞 · 롱 서브는 뒤 깊게', 2600);
  } else {
    opponent.x = sp.x; opponent.z = sp.z;
    opponent.predicted = null; opponent.swinging = false; opponent.phase = 'idle';
    G.sh.x = sp.x + 0.2;
    G.sh.y = 1.0;
    G.sh.z = sp.z - 0.12;
    G.sh.vx = G.sh.vy = G.sh.vz = 0;
    G.sh.landed = false; G.sh.net = false; G.sh.letCord = false;
    G.sh.serveHold = true;
    shuttleView.show(G.sh, 1.34);
    ui.showServe(false);
    G.serveDelay = 1.25 + Math.random() * 0.5;
  }
  P.stamina = Math.min(P.maxStamina, P.stamina + 4);
}

function beginServe() {
  G.phase = 'serve';
  G.rally = 0;
  G.rallyShots = 0;
  G.incoming = null;
  G.guide.on = false;
  ui.setRally(0);
  ui.updateHud(G.match);
  G.sh = makeShuttle();
  G.serveTaken = false;
  G.serveShown = false;
  shuttleView.hide();
  placeForServe();
}

/* ---------------- 서브 실행 ---------------- */
function serve(type) {
  if (G.phase !== 'serve' || G.match.server !== 'me') return;
  if (G.serveTaken) return;
  G.serveTaken = true;
  ui.showServe(false);
  const sign = G.match.serveTargetSign();
  const short = type === 'short';
  const jitterX = (Math.random() - 0.5) * 0.5;
  const jitterZ = (Math.random() - 0.5) * 0.5;
  const target = {
    x: sign * (short ? (0.55 + Math.random() * 0.55) : (1.0 + Math.random() * 0.9)) + jitterX,
    z: short ? (2.08 + Math.random() * 0.5) : (4.75 + Math.random() * 0.75) + jitterZ,
  };
  const from = { x: G.sh.x, y: G.sh.y, z: G.sh.z };
  const sol = solveShot(from, target, short ? 'serveShort' : 'serveLong', {});
  G.rallyShots = 0;
  launch(from, sol.vel, 'me', short ? '서브' : '롱서브', 'serve');
  rig.swing('serve', { onContact: null });
  playerBody.swing('serve');
  G.phase = 'rally';
  G.lastHit = 'me';
  G.sh.serve = true;
  G.sh.serveTargetSign = sign;
  onMyHitPrediction();
  ui.hint('');
  ui.setRally(G.rallyShots);
  if (save.flags && !save.flags.served) { save.flags.served = true; persist(); }
}

function aiServe() {
  if (G.phase !== 'serve' || G.match.server !== 'ai') return;
  const sign = G.match.serveTargetSign();
  const short = Math.random() < 0.45;
  const target = {
    x: sign * (short ? 0.8 : 1.3) + (Math.random() - 0.5) * 0.8,
    z: -(short ? 2.1 + Math.random() * 0.5 : 4.9 + Math.random() * 0.6),
  };
  const from = { x: G.sh.x, y: G.sh.y, z: G.sh.z };
  const sol = solveShot(from, target, short ? 'serveShort' : 'serveLong', {});
  opponent.athlete.swing('serve');
  G.rallyShots = 0;
  launch(from, sol.vel, 'ai', '서브', 'serve');
  G.sh.serve = true;
  G.sh.serveTargetSign = sign;
  G.phase = 'rally';
  G.lastHit = 'ai';
  sfx.hit('serve', 0.9);
  onAiHitPrediction(target);
  ui.setRally(G.rallyShots);
}

function addCoinsLater(n) {
  n = Math.round(n || 0);
  if (!n) return;
  G.coinsEarned = (G.coinsEarned || 0) + n;
  if (G.matchStats) G.matchStats.coins = (G.matchStats.coins || 0) + n;
}

function launch(from, vel, who, label, sound) {
  const s = G.sh;
  s.x = from.x; s.y = from.y; s.z = from.z;
  s.vx = vel.vx; s.vy = vel.vy; s.vz = vel.vz;
  s.t = 0; s.landed = false; s.net = false; s.letCord = false; s.caught = false;
  s.serveHold = false; s.serve = false;
  shuttleView.show(s, 1.34);
  G.lastHit = who;
  G.lastShotKind = label;
  G.netFault = false;
  G.rallyShots = (G.rallyShots || 0) + 1;
  G.rally = G.rallyShots;
  if (sound !== 'none') sfx.hit(sound || 'clear', 1);
}

/* ---------------- 내 스윙 ---------------- */
const SWING_INFO = {
  smash: { delay: 0.15, contactY: 2.25, label: '스매시' },
  clear: { delay: 0.17, contactY: 2.15, label: '클리어' },
  drop: { delay: 0.16, contactY: 1.95, label: '드롭' },
  drive: { delay: 0.14, contactY: 1.45, label: '드라이브' },
};

function predictAt(dtSec) {
  const s = Object.assign({}, G.sh);
  let t = 0;
  const step = 1 / 120;
  while (t < dtSec) {
    advance(s, step);
    t += step;
    if (s.landed || s.caught) break;
  }
  return s;
}

function onSwing(sw) {
  if (G.pause || G.phase === 'menu' || G.phase === 'over') return;
  if (G.phase === 'serve') {
    if (G.match.server === 'me') serve(sw.type === 'drop' ? 'short' : 'long');
    return;
  }
  if (G.phase !== 'rally') return;
  if (P.pending || P.swingCool > 0) return;

  const type = sw.type;
  const info = SWING_INFO[type] || SWING_INFO.clear;
  const pred = predictAt(info.delay);
  const reach = G.stats.reach * (P.fatigue > 0.6 ? 0.92 : 1);
  const hd = Math.hypot(pred.x - P.x, pred.z - P.z);
  const behind = pred.z < P.z - 0.45;
  const high = pred.y;
  let allowed = reach + (high > 2.6 ? 0.35 : 0.15);
  if (high > 3.15) allowed = 0.35;

  // 헛스윙 (공이 아직 상대 코트 / 손이 닿지 않음)
  if (pred.z > 0.55 || pred.landed || hd > allowed) {
    whiff(sw, pred, hd);
    return;
  }
  let quality = 'late';
  if (hd <= 0.5 && !behind) quality = 'perfect';
  else if (hd <= 1.05) quality = 'good';
  else quality = 'late';
  if (behind && quality === 'perfect') quality = 'good';

  P.pending = {
    type, quality, aim: sw.aim || 0, power: sw.power || 0.6,
    at: G.now + info.delay,
    contactY: high,
  };
  P.swingCool = 0.3;
  P.stamina = Math.max(0, P.stamina - (type === 'smash' ? 2.6 : 1.4) * G.stats.staminaDrain);

  rig.swing(type, {});
  playerBody.swing(type);
  if (type === 'smash') P.kick = 0.06;
  G.sh.target = null;
}

function whiff(sw, pred, hd) {
  P.swingCool = 0.26;
  rig.swing(sw.type, {});
  playerBody.swing(sw.type);
  sfx.whiff();
  G.matchStats.miss += 1;
  G.combo = 0;
  ui.callout('헛스윙', 'bad small', 620);
  ui.hitTag('');
  P.stamina = Math.max(0, P.stamina - 0.8 * G.stats.staminaDrain);
}

function resolvePlayerHit(now) {
  const pend = P.pending;
  if (!pend) return;
  if (now < pend.at) return;
  P.pending = null;
  const s = G.sh;
  if (s.landed) return;
  const reach = G.stats.reach + 0.2;
  const hd = Math.hypot(s.x - P.x, s.z - P.z);
  if (s.z > 0.7 || hd > reach + 0.35) {
    // 예측이 빗나감
    sfx.whiff();
    G.matchStats.miss += 1;
    return;
  }

  const contact = { x: s.x, y: Math.max(0.35, s.y), z: s.z };
  const q = pend.quality;
  const face = G.racketCfg;
  const cfg = G.stats;

  // 타점 높이에 따른 구질 보정 — 낮은 공의 '스매시'는 강타가 아니라 밀어치기
  let type = pend.type;
  let lowContact = contact.y < 1.55;
  if (type === 'smash' && contact.y < 1.9) { type = 'drive'; lowContact = true; }
  if (type === 'drop' && contact.y < 1.15) type = 'net';
  if ((type === 'drop' || type === 'net') && contact.y < 0.95) type = 'lift';

  const qp = q === 'perfect' ? 1 : q === 'good' ? 0.85 : 0.6;
  const pow = (pend.power || 0.6);
  const aim = clamp(pend.aim, -1, 1);
  const sideMax = 2.15;
  let targetX = aim * sideMax + (aim > 0 ? 1 : -1) * 0.0;
  let targetZ;

  const statPow = (cfg.smashSpeed - 44) / (2.45 * 15); // 0..1
  if (type === 'smash') {
    targetZ = 2.2 + pow * 2.3 + statPow * 0.35;
  } else if (type === 'clear') {
    targetZ = cfg.clearDepth - (1 - qp) * 1.4 + pow * 0.25;
  } else if (type === 'drop' || type === 'net') {
    targetZ = 1.28 + (1 - pow) * 0.5 + (q === 'late' ? 0.5 : 0);
    targetX = aim * 1.9;
  } else {
    targetZ = 3.4 + pow * 2.0;
  }

  // 실수(에러) — 타이밍·피로·과한 스와이프
  const errBase = q === 'perfect' ? 0.22 : q === 'good' ? 0.55 : 1.15;
  const fatigueErr = P.fatigue * 1.1;
  const overSwipe = pow > 0.82 ? (pow - 0.82) * (2.2 + (q === 'perfect' ? 0 : 1.5)) : 0;
  const err = (errBase + fatigueErr) * (0.7 + Math.random() * 0.7) + overSwipe;
  targetX += (Math.random() - 0.5) * 2 * err * 0.9;
  targetZ += (Math.random() - 0.5) * 2 * err * 0.65;
  if (q === 'late') {
    targetZ = Math.min(targetZ, 3.6);
  }
  // 코트 안쪽으로 너무 벗어나지 않게 (아웃은 실제로 나야 하므로 제한만 크게)
  targetX = clamp(targetX, -3.3, 3.3);

  const kind = type === 'net' ? 'drop' : type;
  let angle;
  if (type === 'smash') angle = -cfg.smashAngle * (0.85 + statPow * 0.3);
  else if (type === 'drive') angle = 4;
  else if (type === 'clear') angle = 47;
  else angle = 0;

  const sol = solveShot(contact, { x: targetX, z: targetZ }, kind, { angle });
  let vel = sol.vel;
  if (!sol.ok) {
    // 방향대로 직접 강타 (거리 부족 시)
    const dx = targetX - contact.x, dz = targetZ - contact.z;
    const d = Math.hypot(dx, dz) || 1;
    const sp = type === 'smash' ? cfg.smashSpeed * qp : 18;
    const dy = type === 'smash' ? -0.22 : 0.1;
    vel = { vx: (dx / d) * sp, vy: sp * dy, vz: (dz / d) * sp };
  }
  // 스매시에 파워 스탯 반영
  if (type === 'smash') {
    const sp = Math.hypot(vel.vx, vel.vy, vel.vz) || 1;
    const boost = (cfg.smashSpeed / 62) * qp;
    vel.vx *= boost; vel.vy *= boost; vel.vz *= boost;
  }

  launch(contact, vel, 'me', SWING_INFO[pend.type].label, type === 'smash' ? 'smash' : (type === 'drop' || type === 'net' ? 'drop' : (type === 'drive' ? 'drive' : 'clear')));
  G.sh.hitQuality = q;
  G.lastHit = 'me';
  G.rally = G.rallyShots;
  ui.setRally(G.rally);
  G.matchStats.hits += 1;
  if (q === 'perfect') {
    G.matchStats.perfect += 1;
    G.combo += 1;
    G.comboBest = Math.max(G.comboBest, G.combo);
    ui.callout(G.combo >= 3 ? 'PERFECT x' + G.combo : 'PERFECT', 'perfect', 620);
    G.timeScale = 0.28;
    G.hitstop = 0.075;
    G.kick = 0.12;
    G.shake = 0.05;
    addCoinsLater(REWARD.perfect);
    sfx.combo(G.combo);
  } else if (q === 'good') {
    G.matchStats.good += 1;
    G.combo = 0;
    ui.callout('GOOD', 'good small', 480);
  } else {
    G.matchStats.late += 1;
    G.combo = 0;
    ui.callout('LATE', 'late small', 520);
  }
  ui.hitTag(SWING_INFO[pend.type].label + (type === 'drive' && pend.type === 'smash' ? ' → 밀어치기' : ''));

  // 임팩트 연출
  const hitPos = new THREE.Vector3(contact.x, contact.y, contact.z);
  const pal = fxPalette(face.effect);
  if (type === 'smash') {
    const dir = new THREE.Vector3(vel.vx, vel.vy, vel.vz).normalize();
    fx.smash(hitPos, face.effect, 1.1 + qp * 0.5, dir);
    G.shake = 0.12 * qp;
    screenFlash(fxPalette(face.effect).hot, 0.85);
  } else if (q === 'perfect') {
    fx.smash(hitPos, face.effect, 0.55, null);
    screenFlash(fxPalette(face.effect).ring, 0.35);
  }
  sfx.hit(type === 'smash' ? 'smash' : (type === 'clear' ? 'clear' : (type === 'drop' || type === 'net' ? 'drop' : 'drive')), qp);

  // 상대 반응
  onMyHitPrediction();
  P.stamina = Math.max(0, P.stamina - (type === 'smash' ? 1.8 : 0.9));
}

function onMyHitPrediction() {
  const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 60 });
  G.incoming = { landing: { x: r.landX, z: r.landZ }, t: r.t, at: G.now };
  const diff = DIFF[save.settings.diff];
  opponent.onIncoming({ x: r.landX, z: r.landZ }, r.t, diff);
  // 찬스존: 상대가 늦게 도착할 것 같으면 열린 코트 표시
  const dist = Math.hypot(r.landX - opponent.x, r.landZ - opponent.z);
  const can = diff.aiSpeed * AI_STYLES[save.settings.style || 'attacker'].speed * Math.max(0.1, r.t - diff.reaction);
  if (dist > can * 1.05) {
    G.openSide = -Math.sign(r.landX || 1);
    G.openSpace = 3.2;
  }
}

function onAiHitPrediction(target) {
  const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 60 });
  G.incoming = { landing: { x: r.landX, z: r.landZ }, t: r.t, at: G.now };
  const inCourt = Math.abs(r.landX) <= COURT.SX && Math.abs(r.landZ) <= COURT.HALF_L;
  G.guide.in = inCourt;
  G.guide.x = r.landX;
  G.guide.z = r.landZ;
  G.guide.on = true;
  G.guide.t = r.t;
}

/* ---------------- AI 타구 ---------------- */
opponent.onHit = (hit) => {
  if (G.phase !== 'rally' || G.lastHit !== 'me') return;
  if (!hit) return;
  aiReturn(hit);
};

function aiReturn(hit) {
  const diff = DIFF[save.settings.diff];
  const style = AI_STYLES[save.settings.style || 'attacker'];
  const q = hit.quality;
  const qp = q === 'perfect' ? 1 : q === 'good' ? 0.84 : 0.6;
  const contact = { x: G.sh.x, y: Math.max(0.3, G.sh.y), z: G.sh.z };
  const kind = hit.kind || 'clear';
  let type = kind;
  if (type === 'smash' && contact.y < 1.95) type = 'drive';
  // 낮은 타점에서 네트앞 드롭/푸시는 실패가 잦다 → 수비형 리프트로 전환 (실제 플레이 선택)
  if (contact.y < 1.3 && (type === 'drop' || type === 'net')) type = 'lift';
  if (contact.y < 1.0 && type === 'drive') type = 'lift';
  const errBase = diff.aimErr * style.err * (q === 'perfect' ? 0.5 : q === 'good' ? 0.85 : 1.5);
  const staminaF = 1 + (1 - opponent.stamina / opponent.maxStamina) * 0.9;
  const err = errBase * staminaF * (0.5 + Math.random() * 0.7);

  // 내 위치를 보고 반대 코스를 노림
  const mySide = Math.sign(P.x || 1);
  let tx, tz;
  if (type === 'smash') {
    tx = mySide * (0.8 + Math.random() * 1.2);
    tz = -3.2 - Math.random() * 1.8;
  } else if (type === 'drop' || type === 'net') {
    tx = (Math.random() < 0.72 ? -mySide : mySide) * (0.55 + Math.random() * 1.15);
    tz = -1.35 - Math.random() * 0.75;
  } else if (type === 'drive') {
    tx = (Math.random() < 0.6 ? -mySide : mySide) * (1.2 + Math.random() * 1.1);
    tz = -2.9 - Math.random() * 2.2;
  } else if (type === 'lift') {
    tx = (Math.random() < 0.55 ? -mySide : mySide) * (1.0 + Math.random() * 1.0);
    tz = -(4.4 + Math.random() * 1.5);
  } else {
    tx = (Math.random() < 0.66 ? -mySide : mySide) * (1.25 + Math.random() * 0.7);
    tz = -(4.9 + Math.random() * 0.85);
  }
  // 상대가 뒤에 있으면 앞으로, 앞에 있으면 뒤로 (전후 흔들기)
  if (type !== 'smash') {
    if (P.z < -4.6) tz = Math.max(tz, -2.6);
    if (P.z > -2.2) tz = Math.min(tz, -3.9);
  }
  tx += (Math.random() - 0.5) * 2 * err;
  tz += (Math.random() - 0.5) * 2 * err * 0.8;
  tx = clamp(tx, -3.2, 3.2);

  let angle = type === 'smash' ? -(9 + Math.random() * 5) : (type === 'clear' || type === 'lift' ? 50 : (type === 'drive' ? 3 : 0));
  const sol = solveShot(contact, { x: tx, z: tz }, type === 'net' ? 'drop' : (type === 'lift' ? 'lift' : type), { angle });
  let vel = sol.vel;
  if (!sol.ok) {
    const dx = tx - contact.x, dz = tz - contact.z;
    const d = Math.hypot(dx, dz) || 1;
    const sp = type === 'smash' ? 34 : 16;
    vel = { vx: (dx / d) * sp, vy: type === 'smash' ? -sp * 0.2 : sp * 0.6, vz: (dz / d) * sp };
  }
  if (type === 'smash') {
    const sp = Math.hypot(vel.vx, vel.vy, vel.vz) || 1;
    const boost = (0.72 + diff.aiSpeed * 0.06) * qp;
    vel.vx *= boost; vel.vy *= boost; vel.vz *= boost;
  }
  launch(contact, vel, 'ai', 'AI ' + type, type === 'smash' ? 'smash' : (type === 'clear' ? 'clear' : (type === 'drive' ? 'drive' : 'drop')));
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

/* ---------------- 셔틀 업데이트 ---------------- */
function updateShuttle(dt) {
  const s = G.sh;
  if (s.serveHold || G.phase !== 'rally') return;
  if (s.landed) return;
  const steps = 3;
  const sdt = Math.min(0.02, dt) / steps;
  for (let i = 0; i < steps; i++) {
    const ev = advance(s, sdt);
    if (ev.tape) {
      sfx.tape();
      ui.callout('NET TAPE', 'late small', 520);
    }
    if (ev.hitNet) {
      sfx.net();
      ui.callout('NET', 'bad small', 620);
      G.netFault = true;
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
  const s = G.sh;
  const x = s.x, z = s.z;
  const inCourt = Math.abs(x) <= COURT.SX && Math.abs(z) <= COURT.HALF_L;
  const mySide = z < 0;
  const last = G.lastHit;
  let pointTo = null;
  let reason = '';

  if (G.netFault) {
    pointTo = last === 'me' ? 'ai' : 'me';
    reason = 'NET';
  } else if (s.serve) {
    // 서브는 대각선 서비스 코트에 들어가야 함
    const targetSign = s.serveTargetSign;
    const receiverSide = last === 'me' ? 1 : -1;
    const valid = Math.sign(z || 1) === receiverSide && Math.sign(x || 1) === targetSign && Math.abs(z) > COURT.SHORT_SERVICE - 0.05 && Math.abs(z) < COURT.LONG_SERVICE + 0.05;
    if (!valid) {
      pointTo = last === 'me' ? 'ai' : 'me';
      reason = inCourt ? '서브 폴트' : 'OUT';
    } else {
      pointTo = last; // 서브가 유효하게 들어가 리시버가 못 넘김 → 서버 득점
      reason = '서브 에이스';
    }
  } else if (!inCourt) {
    pointTo = last === 'me' ? 'ai' : 'me';
    reason = 'OUT';
  } else {
    // 코트 안 → 마지막에 친 사람의 반대가 못 받은 것
    pointTo = last === 'me' ? 'me' : 'ai';
    reason = 'IN';
  }

  // 서브가 상대 코트에 들어갔는데 리시버가 못 받음 → 서버 득점 (위 로직 유지)

  if (pointTo === 'me' && !G.netFault && reason === 'IN') {
    G.matchStats.winners += 1;
    addCoinsLater(REWARD.winner);
  }
  awardPoint(pointTo, reason);
}

/* ---------------- 득점 처리 ---------------- */
function awardPoint(who, reason) {
  if (G.phase !== 'rally') return;
  G.phase = 'point';
  G.log = G.log || [];
  G.log.push({ who, reason, rally: G.rallyShots || 0, q: G.sh.hitQuality || '', x: +G.sh.x.toFixed(2), z: +G.sh.z.toFixed(2), kind: G.sh.serve ? 'serve' : (G.lastShotKind || '') });
  const m = G.match;
  const win = who === 'me';
  G.matchStats.rallyBest = Math.max(G.matchStats.rallyBest, G.rallyShots || 1);
  if (G.rallyShots >= 6) addCoinsLater(REWARD.rally);
  addCoinsLater(REWARD.point * 1);
  if (win) { save.record.bestRally = Math.max(save.record.bestRally || 0, G.rallyShots || 0); }

  const res = m.addPoint(who);
  ui.updateHud(m);
  ui.setRally(G.rallyShots || 0);
  ui.callout(win ? 'POINT' : '실점', win ? 'point' : 'lose', 1000);
  ui.hitTag(reason === 'OUT' ? '아웃' : (reason === 'NET' ? '네트' : (reason === '서브 폴트' ? '서브 폴트' : '')));
  sfx.point(win, res.setEnded ? 1 : 0.4);
  if (!win) sfx.lose();

  // 서브 처리
  G.serveTaken = false;
  shuttleView.hide();
  G.incoming = null;
  G.guide.on = false;
  P.pending = null;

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
  const s = res.summary;
  P.stamina = Math.min(P.maxStamina, P.stamina + P.maxStamina * G.stats.setRecover);
  ui.setSetBreak({
    title: s.setIndex + '세트 종료',
    score: s.me + ' : ' + s.ai,
    note: '체력 ' + Math.round(G.stats.setRecover * 100) + '% 회복 · 다음 세트 준비',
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
  opponent.stamina = Math.min(opponent.maxStamina, opponent.stamina + 22);
  ui.setSetBreak({
    kicker: '인터벌',
    title: '11점 인터벌',
    score: G.match.points.me + ' : ' + G.match.points.ai,
    note: '숨 고르기 · 체력 20% 회복',
    dots: setDots(),
  });
  document.getElementById('sb-kicker').textContent = 'INTERVAL · 숨 고르기';
  ui.showSetBreak(true);
  sfx.buy();
  after(2.4, () => {
    ui.showSetBreak(false);
    G.phase = 'serve';
    if (next) next();
  });
}

function setDots() {
  let s = '';
  for (let i = 0; i < 2; i++) s += '<i class="' + (i < G.match.sets.me ? 'on' : '') + '"></i>';
  s += '<span style="width:10px"></span>';
  for (let i = 0; i < 2; i++) s += '<i class="' + (i < G.match.sets.ai ? 'on' : '') + '"></i>';
  return s;
}

/* ---------------- 시합 시작/종료 ---------------- */
function startMatch() {
  syncStats();
  P.stamina = P.maxStamina;
  P.x = 0; P.z = -2.6; P.vx = P.vz = 0;
  opponent.setStyle(save.settings.style || 'attacker');
  opponent.reset();
  G.match = new Match(save.settings.mode);
  G.matchStats = { hits: 0, perfect: 0, good: 0, late: 0, miss: 0, winners: 0, rallyBest: 0, coins: 0 };
  G.coinsEarned = 0;
  G.log = [];
  G.phase = 'serve';
  G.serveTaken = false;
  G.combo = 0; G.comboBest = 0;
  G.openSpace = 0;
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
  ui.showServe(false);
  ui.showPause(false);

  // 첫 시합엔 상대 서브로 시작해 바로 랠리를 느끼게
  if (!save.flags || !save.flags.played) {
    save.flags = save.flags || {};
    save.flags.played = true;
    G.match.server = 'ai';
    G.match.serverFirst = 'ai';
    persist();
    after(0.7, () => toast('첫 랠리 — 오른쪽을 아래로 스와이프!'));
  }
  G.view = save.settings.view3p ? '3p' : '1p';
  resize();
  applyView();
  beginServe();
  // 온보딩 힌트
  if (!save.flags || !save.flags.onboarded) {
    save.flags = save.flags || {};
    save.flags.onboarded = true;
    persist();
    after(1.2, () => ui.hint('왼쪽 드래그 = 이동 · 오른쪽 스와이프 = 스윙', 4200));
    after(5.6, () => ui.hint('아래로 강하게 = 스매시 · 위로 길게 = 클리어', 4200));
  }
  if (G.match.server === 'me') after(0.6, () => ui.hint('서브 버튼을 눌러 랠리 시작', 3000));
}

function endMatch() {
  if (G.phase === 'over') return;
  G.phase = 'over';
  const m = G.match;
  const win = m.winner === 'me';
  const diff = DIFF[save.settings.diff];
  const style = AI_STYLES[save.settings.style || 'attacker'];
  const swings = Math.max(1, G.matchStats.hits + G.matchStats.miss);
  const perfectRate = Math.round((G.matchStats.perfect / swings) * 100);

  // 레이팅
  const base = { rookie: 16, mid: 30, pro: 48 }[save.settings.diff] || 30;
  const styleMul = { defender: 1.0, attacker: 1.05, netter: 1.05, allround: 1.15 }[style.key] || 1;
  let delta = win ? base * styleMul : -base * 0.55 * styleMul;
  delta += ((perfectRate / 100) - 0.35) * 26;
  delta += G.matchStats.winners * 0.5;
  delta -= G.matchStats.miss * 1.1;
  delta = Math.round(clamp(delta, -50, 70));
  save.rating = Math.max(700, Math.round((save.rating || 1000) + delta));
  save.record.matches += 1;
  if (win) save.record.wins += 1; else save.record.losses += 1;
  save.record.bestRally = Math.max(save.record.bestRally || 0, G.matchStats.rallyBest);
  save.record.lastReport = {
    at: Date.now(), perfectRate, bestRally: G.matchStats.rallyBest,
    winners: G.matchStats.winners, miss: G.matchStats.miss, win,
  };
  persist();

  const coins = G.coinsEarned + (win ? REWARD.matchWin : REWARD.matchLose) + (win ? REWARD.setWin * m.sets.me : 0);
  addCoins(coins);
  G.coinsEarned = 0;

  const grade = gradeOf(save.rating);
  const data = {
    win,
    sets: m.setHistory.length ? m.setHistory : [{ me: m.points.me, ai: m.points.ai }],
    opponent: style.name,
    diff: diff.name,
    perfect: perfectRate,
    bestRally: G.matchStats.rallyBest,
    winners: G.matchStats.winners,
    miss: G.matchStats.miss,
    coins,
    grade,
    gradeName: grade.name,
    rating: save.rating,
    ratingDelta: delta,
    racket: racket(),
    racketName: (BODIES[racket().body] || {}).name || '',
    date: new Date().toLocaleDateString('ko-KR'),
    url: 'csw42060713-byte.github.io/badminton-rally-3d',
    shareText: '스매시 랠리 3D · ' + grade.name + ' ' + (win ? '승리' : '패배'),
  };
  ui.showResult(data);
  ui.showHud(false);
  sfx.crowd(win ? 1 : 0.2);
}

function quitToMenu() {
  if (G.phase === 'over' || G.phase === 'menu') { ui.showPause(false); goMenu(); return; }
  // 진행 중 포기 — 지금까지 번 코인은 준다
  if (G.coinsEarned > 0) { addCoins(G.coinsEarned + REWARD.quit); G.coinsEarned = 0; }
  save.record.matches += 1;
  save.record.losses += 1;
  persist();
  ui.showPause(false);
  ui.showHud(false);
  goMenu();
}

function goMenu() {
  G.phase = 'menu';
  ui.hideResult();
  G.pause = false;
  ui.showHud(false);
  ui.showMenu(true);
  ui.showPause(false);
  ui.showSetBreak(false);
  ui.showServe(false);
  shuttleView.hide();
  G.guide.on = false;
  G.incoming = null;
  P.x = 0; P.z = -2.6;
  playerBody.root.position.set(P.x, 0, P.z);
  opponent.reset();
  ui.refreshMenu();
  ui.setChips();
}

function setPause(on) {
  if (G.phase === 'menu' || G.phase === 'over') return;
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
  rig.root.visible = !is3p;
  playerBody.root.visible = is3p;
  camera.fov = is3p ? 56 : (window.innerWidth > window.innerHeight ? 60 : 74);
  camera.updateProjectionMatrix();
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

function stepGame(rawDt) {
  G.frames = (G.frames || 0) + 1;
  G.now += rawDt;
  const dt = rawDt * (G.hitstop > 0 ? 0.18 : 1);
  if (G.hitstop > 0) G.hitstop -= rawDt;
  G.menuT += rawDt;

  if (G.phase === 'menu') {
    updateMenuCam(rawDt);
    updatePlayerBody(rawDt, 0);
    opponent.update(rawDt * 0.6, { diff: 'mid', shuttle: null, playerX: 0, phase: 'menu' });
    shuttleView.hide();
  } else if (!G.pause) {
    updateGame(dt);
  } else {
    updatePlayerBody(0, 0);
  }

  if (G.phase === 'menu') shuttleView.hide();
  else if (G.phase === 'rally' || G.sh.serveHold) shuttleView.update(rawDt, G.sh);
  else shuttleView.update(rawDt, G.sh.landed ? G.sh : null);
  rig.update(rawDt);
  fx.update(rawDt);
  updateTrail(rawDt);
  updateCamera(rawDt);
}

function frame() {
  const rawDt = Math.min(0.05, clock.getDelta());
  stepGame(rawDt);
  renderer.render(scene, camera);
}

function updateMenuCam(dt) {
  const t = G.menuT * 0.12;
  const r = 9.5;
  camera.position.set(Math.sin(t) * r, 3.6 + Math.sin(t * 0.7) * 0.4, Math.cos(t) * r * 0.75 - 1.5);
  camera.lookAt(0, 1.1, 0);
  playerBody.root.position.set(-1.4, 0, -3.4);
  playerBody.root.rotation.y = Math.PI * 0.08;
  playerBody.update(dt, { speed: 0, faceYaw: 0.2 });
  opponent.athlete.root.position.set(1.2, 0, 3.2);
  opponent.x = 1.2; opponent.z = 3.2;
  rig.root.visible = false;
  playerBody.root.visible = true;
}

function updatePlayerBody(dt, speed) {
  playerBody.root.position.set(P.x, 0, P.z);
  playerBody.update(dt, { speed, faceYaw: 0, crouch: 0.1 });
}

function updateGame(dt) {
  const now = G.now;
  runTimers(dt);

  // --- 시간/체력 ---
  if (G.timeScale < 1) G.timeScale = Math.min(1, G.timeScale + dt * 2.4);

  // --- 이동 ---
  const km = input.keyboardMove();
  let mx = input.move.x + km.x;
  let my = input.move.y + km.y;
  const mm = Math.hypot(mx, my);
  if (mm > 1) { mx /= mm; my /= mm; }
  const fatigueFactor = 1 - 0.3 * P.fatigue;
  const maxSpeed = G.stats.moveSpeed * fatigueFactor;
  // 화면 기준: 왼쪽 드래그 = 코트 왼쪽
  const wantVx = mx * maxSpeed;
  const wantVz = -my * maxSpeed;
  const accel = 18 + G.stats.moveSpeed;
  P.vx += clamp(wantVx - P.vx, -accel * dt, accel * dt);
  P.vz += clamp(wantVz - P.vz, -accel * dt, accel * dt);
  P.x += P.vx * dt;
  P.z += P.vz * dt;
  P.x = clamp(P.x, -COURT.DX - 0.35, COURT.DX + 0.35);
  P.z = clamp(P.z, -COURT.HALF_L - 0.25, -0.42);
  P.speedNow = Math.hypot(P.vx, P.vz);

  // 체력
  const moving = P.speedNow / Math.max(1, maxSpeed);
  if (G.phase === 'rally' || G.phase === 'serve') {
    P.stamina -= (moving * 1.5 + 0.25) * G.stats.staminaDrain * dt;
    if (moving < 0.15) P.stamina += G.stats.staminaRegen * 0.45 * dt;
  }
  P.stamina = clamp(P.stamina, 0, P.maxStamina);
  P.fatigue = 1 - P.stamina / P.maxStamina;
  P.breathe = clamp((P.fatigue - 0.45) / 0.55, 0, 1) * 0.6 + clamp((G.rallyShots - 8) / 10, 0, 1) * 0.4;
  ui.setStamina(P.stamina / P.maxStamina, P.stamina);

  if (P.swingCool > 0) P.swingCool -= dt;

  // --- 스윙 해결 ---
  if (P.pending && now >= P.pending.at) resolvePlayerHit(now);

  // --- 셔틀 ---
  if (G.phase === 'rally') updateShuttle(dt);
  if (G.phase === 'serve' && G.match.server === 'ai') {
    G.serveDelay -= dt;
    if (G.serveDelay <= 0) aiServe();
  }

  // --- 상대 ---
  opponent.update(dt, {
    diff: save.settings.diff,
    shuttle: G.sh,
    playerX: P.x,
    phase: G.phase,
    serverIsAI: G.phase === 'serve' && G.match.server === 'ai',
  });

  // --- 찬스존 ---
  if (G.openSpace > 0) {
    G.openSpace -= dt;
    ui.setOpenSpace(G.openSide, G.openSpace > 0);
    if (G.openSpace <= 0) ui.setOpenSpace(0, false);
  }

  // --- 착지 가이드 ---
  const guideStrength = DIFF[save.settings.diff].guide * (1 - P.fatigue * 0.25);
  if (G.guide.on && G.phase === 'rally' && G.sh.z < 0.2 && !G.sh.landed && !G.sh.serveHold) {
    if (!G.guideLive || now - G.guideLive > 0.08) {
      G.guideLive = now;
      const r = simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 60 });
      G.guide.x = r.landX; G.guide.z = r.landZ;
      G.guide.in = Math.abs(r.landX) <= COURT.SX && Math.abs(r.landZ) <= COURT.HALF_L;
    }
    shuttleView.setLanding(G.guide.x, G.guide.z, G.guide.in, guideStrength);
  } else {
    shuttleView.setLanding(0, 0, true, 0);
  }

  // --- 몸/카메라 ---
  const speedF = Math.min(1, P.speedNow / 3);
  P.bobPhase += dt * (4 + speedF * 8);
  updatePlayerBody(dt, P.speedNow);
  if (G.view === '3p') {
    const sp = Math.min(1, P.speedNow / 3);
    playerBody.update(dt, { speed: P.speedNow, faceYaw: 0, crouch: 0.12 + sp * 0.1, lean: 0 });
  }
  if (G.kick > 0) G.kick *= Math.pow(0.02, dt);
  if (G.shake > 0) G.shake *= Math.pow(0.01, dt);

  // --- HUD 힌트 (피로/랠리) ---
  if (G.phase === 'rally' && G.rallyShots >= 1) ui.setRally(G.rallyShots);
}

/* ---------------- 카메라 ---------------- */
function updateCamera(dt) {
  if (G.phase === 'menu') return;
  const sh = G.sh;
  const eyeY = 1.62;
  if (G.view === '1p') {
    const bob = Math.sin(P.bobPhase) * 0.016 * Math.min(1, P.speedNow / 3);
    const breathe = P.breathe * 0.02;
    const target = new THREE.Vector3(P.x, eyeY + bob + Math.sin(G.menuT * 3.4) * breathe, P.z - 0.55);
    camera.position.copy(target);
    // 시선 — 셔틀을 따라가는 자연스러운 헤드 트래킹
    const lookZ = 4.4;
    const lookY = 0.92;
    const bx = lerp(0, sh.x - P.x, 0.16);
    const by = lerp(lookY, Math.min(3.2, sh.y), 0.26) + bob * 0.8;
    const lookAt = new THREE.Vector3(P.x + bx, by, lookZ);
    if (!sh.landed && sh.z < 1.6) {
      // 가까이 오는 셔틀콕을 눈으로 따라갑니다(고개 들기)
      lookAt.set(
        lerp(P.x, sh.x, 0.5),
        lerp(1.05, sh.y + 0.12, 0.6),
        lerp(3.0, sh.z, 0.42)
      );
    }
    const roll = -P.vx * 0.006 + (G.shake ? (Math.random() - 0.5) * G.shake : 0);
    const pitchShake = (Math.random() - 0.5) * G.shake * 0.5;
    G.camLook.lerp(lookAt, Math.min(1, dt * 10));
    // 시선 상하 각도 제한 — 목이 꺾이지 않게
    const ey = camera.position.y;
    const rel = new THREE.Vector3(G.camLook.x - camera.position.x, G.camLook.y + pitchShake - ey, G.camLook.z - camera.position.z);
    const horiz = Math.hypot(rel.x, rel.z) || 1;
    const maxTan = 0.62;
    if (rel.y / horiz > maxTan) rel.y = horiz * maxTan;
    G.camLook.set(camera.position.x + rel.x, ey + rel.y, camera.position.z + rel.z);
    camera.lookAt(G.camLook);
    camera.rotateZ(roll);
    camera.fov = 74 + P.breathe * 2.2 + G.kick * 8;
    camera.updateProjectionMatrix();
  } else {
    const zBack = P.z - 5.0;
    const camY = 2.75 + Math.min(0.6, P.fatigue * 0.5);
    camera.position.set(P.x * 0.45, camY, clamp(zBack, -9.6, -3.0));
    const lookAt = new THREE.Vector3(lerp(P.x * 0.5, sh.x, 0.28), lerp(1.1, Math.min(3.2, sh.y), 0.3), lerp(2.2, 0, 0.2));
    G.camLook.lerp(lookAt, Math.min(1, dt * 6));
    camera.lookAt(G.camLook);
    camera.fov = 56 + P.breathe * 2 + G.kick * 6;
    camera.updateProjectionMatrix();
  }
  camera.updateMatrixWorld();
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
    trail.update(G.now);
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
  flashEl.style.opacity = String(Math.min(0.75, strength || 0.5));
  clearTimeout(flashEl._t);
  flashEl._t = setTimeout(() => { flashEl.style.opacity = '0'; }, 60);
}

/* ---------------- HUD 액션 ---------------- */
document.getElementById('btn-pause').addEventListener('click', () => setPause(true));
document.getElementById('btn-mute').addEventListener('click', () => ui.syncMute());
const vb = document.getElementById('view-btn');
if (vb) vb.addEventListener('click', toggleView);

window.addEventListener('keydown', (e) => {
  if (e.key === 'p' || e.key === 'Escape') { if (G.phase !== 'menu') setPause(!G.pause); }
  if (e.key === 'v') toggleView();
});

/* input 연결 */
input.onSwing = onSwing;
input.onFirstTouch = () => { sfx.unlock(); };
canvas.addEventListener('pointerdown', () => { sfx.unlock(); }, { once: true });

/* 시작 */
goMenu();
ui.showBoot(false);
if (TESTMODE) {
  // 헤드리스 검증용 — rAF 프레임이 오지 않는 환경에서도 고정 스텝으로 검증
  renderer.render(scene, camera);
} else {
  // 첫 프레임을 즉시 그려 두고 rAF 루프 시작 (검은 화면 깜빡임 방지)
  renderer.render(scene, camera);
  const raf = () => { requestAnimationFrame(raf); frame(); };
  requestAnimationFrame(raf);
}

/* 디버그용 (검증 스크립트) */
window.__SR = {
  G, P, save, opponent, rig: null,
  head: () => { const v = new THREE.Vector3(); rig.headWorld(v); const p = v.clone().project(camera); return { x: p.x, y: p.y, z: p.z, world: v.toArray(), pos: rig.root.position.toArray(), quat: rig.root.quaternion.toArray(), scale: rig.root.scale.toArray() }; },
  start: (opts) => {
    if (opts) {
      if (opts.diff) save.settings.diff = opts.diff;
      if (opts.style) save.settings.style = opts.style;
      if (opts.mode) save.settings.mode = opts.mode;
      if (opts.view) { G.view = opts.view; save.settings.view3p = opts.view === '3p'; applyView(); }
      if (opts.leftHand != null) { save.settings.leftHand = opts.leftHand; rig.setLeftHand(opts.leftHand); }
    }
    startMatch();
  },
  serve,
  swing: onSwing,
  pos: (x, z) => { P.x = x; P.z = z; P.vx = 0; P.vz = 0; },
  view: toggleView,
  state: () => ({
    phase: G.phase, view: G.view, rally: G.rallyShots, server: G.match && G.match.server,
    me: G.match && G.match.points.me, ai: G.match && G.match.points.ai,
    setsMe: G.match && G.match.sets.me, setsAi: G.match && G.match.sets.ai,
    sh: { x: G.sh.x, y: G.sh.y, z: G.sh.z, vy: G.sh.vy, landed: G.sh.landed, hold: !!G.sh.serveHold },
    p: { x: P.x, z: P.z, stamina: P.stamina },
    aiPos: { x: opponent.x, z: opponent.z },
    hits: G.matchStats && G.matchStats.hits, perfect: G.matchStats && G.matchStats.perfect,
    coins: G.coinsEarned, pause: G.pause, frames: G.frames, delay: G.serveDelay, ts: G.timeScale,
  }),
  setStamina: (v) => { P.stamina = clamp(v, 0, P.maxStamina); },
  award: (who, reason) => { G.phase = 'rally'; if (!G.matchStats) G.matchStats = {hits:0,perfect:0,good:0,late:0,miss:0,winners:0,rallyBest:0}; awardPoint(who, reason || 'IN'); },
  end: () => { G.phase = 'rally'; endMatch(); },
  setupRally: (o) => {
    o = o || {};
    G.phase = 'rally';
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
    shuttleView.show(G.sh, 1.34);
    ui.showServe(false);
    if (o.stamina != null) P.stamina = o.stamina;
    G.guide.on = false;
    G.serveTaken = false;
    return window.__SR.state();
  },
  lastHit: () => G.lastHit,
  fx: () => ({ ring: [fx.ring.visible, +fx.ringMat.opacity.toFixed(2), fx.ring.position.toArray().map(v=>+v.toFixed(2))], flash: [fx.flash.visible, +fx.flashMat.opacity.toFixed(2)], pts: fx.points.visible, trail: trail.pts.length, trailDraw: trail.geo.drawRange.count }),
  tick: (dt) => stepGame(dt || 1 / 60),
  step: (sec) => {
    const n = Math.max(1, Math.round((sec || 0.1) * 60));
    for (let i = 0; i < n; i++) stepGame(1 / 60);
    renderer.render(scene, camera);
    return window.__SR.state();
  },
  guide: () => ({ x: G.guide.x, z: G.guide.z, on: G.guide.on, in: G.guide.in, t: G.incoming ? G.incoming.t : null }),
  log: () => G.log,
  ai: () => ({ phase: opponent.phase, x: opponent.x, z: opponent.z, sw: opponent.swinging, pred: opponent.predicted }),
  point: () => { G.phase = 'rally'; G.match.addPoint('me'); },
  score: (me, ai) => { G.match.points.me = me; G.match.points.ai = ai; ui.updateHud(G.match); return G.match.points; },
  sets: (me, ai) => { G.match.sets.me = me; G.match.sets.ai = ai; ui.updateHud(G.match); },
  testServe: () => { G.match.server = 'me'; G.phase = 'serve'; G.serveTaken = false; beginServe(); return window.__SR.state(); },
  render: () => renderer.render(scene, camera),
  now: () => G.now,
  toMenu: goMenu,
  coin: (n) => addCoins(n),
  ui,
};
