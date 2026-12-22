/* ============================================================
 * store.js — 저장(localStorage) · 코인 · 스탯 · 라켓 상점 · 셔틀릭스 스킨
 *  셔틀릭스 js/racketcustom.js 의 커스텀 라켓 JSON 과 같은 모양을 씁니다:
 *  { body, frame, string, grip, stencil, charm, effect, initial, unlocked, found }
 * ============================================================ */
import {
  PARTS, SLOTS, BODIES, STAT, REWARD, statCost, freePart, partRow, partPrice, partName, TECHNIQUES,
  EVOLVE, evoStage, TACTICS, TACTIC_MAX, RANKS, COURT_SKINS, SKILLS, SKILL_MAX, LEVEL,
} from './config.js?v=1.28.12';

const KEY = 'smashrally3d.save.v1';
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
    record: { wins: 0, losses: 0, matches: 0, bestRally: 0 },
    settings: { muted: false, leftHand: false, diff: 'rookie', mode: 21, style: 'attacker', view3p: false, court: 'gym' },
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
    // ---- v1.28 액티브 스킬 (SP 투자 · Lv.1~5 · 1개 장착) ----
    skills: { sp: 1, lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step', spent: 0 },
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
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const o = JSON.parse(raw);
      if (o && typeof o === 'object') {
        hadSkills = !!(o.skills && typeof o.skills === 'object' && !Array.isArray(o.skills));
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
  if (!obj(s.owned)) s.owned = clone(base0.owned);
  if (!Array.isArray(s.bodies)) s.bodies = ['power77'];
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
  if (!DIFF_KEYS.includes(s.settings.diff)) s.settings.diff = 'rookie';
  if (s.settings.mode !== 11 && s.settings.mode !== 21) s.settings.mode = 21;
  if (!STYLE_KEYS.includes(s.settings.style)) s.settings.style = 'attacker';
  s.settings.muted = !!s.settings.muted;
  s.settings.leftHand = !!s.settings.leftHand;
  s.settings.view3p = !!s.settings.view3p;
  /* v1.26.2 — 코트 스킨 (실내 체육관·해변·나이트 네온) */
  if (!COURT_SKINS.some((k) => k.id === s.settings.court)) s.settings.court = 'gym';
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
  try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* 용량 초과 등 */ }
}

export function resetAll() {
  const fresh = defaultSave();
  Object.keys(save).forEach((k) => delete save[k]);
  Object.assign(save, fresh);
  persist();
  return save;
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
  if (save.coins < n) return false;
  save.coins -= n;
  persist();
  return true;
}

/* ---------------- 스탯 ---------------- */
export function statUpCost(stat) { return statCost(save.stats[stat] || STAT.BASE); }
export function upgradeStat(stat) {
  const lv = save.stats[stat] || STAT.BASE;
  if (lv >= STAT.MAX) return { ok: false, reason: 'max' };
  // 레벨업으로 받은 무료 스탯 포인트를 먼저 씁니다
  if ((save.profile.tokens || 0) > 0) {
    save.profile.tokens -= 1;
    save.stats[stat] = lv + 1;
    persist();
    return { ok: true, cost: 0, token: true, level: lv + 1 };
  }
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

/** 코인으로 라켓을 한 단계 진화시킵니다. 외형 파츠(?c= 스킨 포함)는 그대로 유지됩니다. */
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

export function buy(slot, id) {
  if (owns(slot, id)) return { ok: false, reason: 'owned' };
  const r = slot === 'body' ? BODIES[id] : partRow(slot, id);
  if (!r) return { ok: false, reason: 'unknown' };
  const price = slot === 'body' ? (BODIES[id].price || 0) : r[4];
  if (save.coins < price) return { ok: false, reason: 'coin', price };
  save.coins -= price;
  if (slot === 'body') save.bodies.push(id);
  else {
    save.owned[slot] = save.owned[slot] || [];
    save.owned[slot].push(id);
  }
  equip(slot === 'body' ? 'body' : slot, id);
  persist();
  return { ok: true, price };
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

export function racket() {
  const r = clone(save.racket);
  if (!BODIES[r.body]) r.body = 'power77';
  SLOTS.forEach((slot) => {
    const row = partRow(slot, r[slot]);
    if (!row) r[slot] = freePart(slot);
  });
  return r;
}

/* ---------------- 셔틀릭스 스킨 가져오기 ---------------- */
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
 * 셔틀릭스 커스텀 라켓 JSON(또는 그 문자열)을 게임 라켓으로 변환.
 * 모르는 파츠 id 는 기본 파츠로 바꾸고 missing 에 남깁니다.
 */
export function parseRacketInput(input) {
  let o = typeof input === 'string' ? textToJson(input) : input;
  if (typeof o === 'string') o = textToJson(o);
  if (!o || typeof o !== 'object') return { ok: false, error: 'JSON 을 읽을 수 없어요' };
  // 셔틀릭스 사용자 행 전체(theme.gear.custom)로 들어오는 경우도 허용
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
export function exportURL(base) {
  const b = btoa(unescape(encodeURIComponent(exportCode()))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  return (base || location.origin + location.pathname) + '?c=' + b;
}

/** URL 파라미터로 들어온 스킨 자동 적용 */
export function readUrlSkin() {
  try {
    const q = new URLSearchParams(location.search);
    const raw = q.get('c') || q.get('racket') || q.get('skin') || q.get('code');
    if (!raw) return null;
    const parsed = parseRacketInput(raw);
    if (!parsed.ok) return { ok: false, error: parsed.error };
    applyImported(parsed.config, { name: parsed.name, missing: parsed.missing });
    return parsed;
  } catch (e) {
    return { ok: false, error: 'URL 스킨을 읽지 못했어요' };
  }
}

export function partLabel(slot, id) {
  if (slot === 'body') return (BODIES[id] && BODIES[id].name) || id;
  return partName(slot, id);
}
export { partPrice, partRow };
