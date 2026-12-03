/* ============================================================
 * progress.js — 성장(레벨·EXP) · 일일 미션 · 업적 · 도장깨기 · 도감 · 기술
 *  저장은 항상 store.js 의 save 를 통해서만 하고, 없으면 기본값으로 채웁니다.
 * ============================================================ */
import {
  save, persist, addCoins,
} from './store.js?v=1.3b10';
import {
  LEVEL, MISSIONS, ACHIEVEMENTS, RIVALS, TECHNIQUES, PARTS, SLOTS, BODIES, DNA_TITLES,
} from './config.js?v=1.3b10';

export const todayKey = () => {
  const d = new Date();
  const p = (n) => String(n).padStart(2, '0');
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
};

/* ---------------- 일일 미션 ---------------- */
export function ensureDaily() {
  const d = save.daily;
  if (!d || d.date !== todayKey()) {
    save.daily = { date: todayKey(), c: { smash: 0, rally: 0, win: 0, perfect: 0 }, claimed: [] };
  }
  if (!Array.isArray(save.daily.claimed)) save.daily.claimed = [];
  return save.daily;
}

export function missionRows() {
  const d = ensureDaily();
  return MISSIONS.map((m) => {
    const val = Math.min(m.target, d.c[m.id] || 0);
    return {
      ...m, val,
      done: val >= m.target,
      claimed: d.claimed.indexOf(m.id) >= 0,
    };
  });
}

export function claimMission(id) {
  const d = ensureDaily();
  const m = MISSIONS.find((x) => x.id === id);
  if (!m) return { ok: false, reason: 'unknown' };
  if (d.claimed.indexOf(id) >= 0) return { ok: false, reason: 'claimed' };
  if ((d.c[id] || 0) < m.target) return { ok: false, reason: 'progress' };
  d.claimed.push(id);
  addCoins(m.coin);
  persist();
  return { ok: true, coin: m.coin, name: m.name };
}

/* ---------------- 레벨 · EXP ---------------- */
export function expInfo() {
  const p = save.profile;
  const lv = Math.max(1, p.level || 1);
  const need = LEVEL.expFor(lv);
  return { level: lv, exp: p.exp || 0, need, frac: Math.min(1, (p.exp || 0) / need), max: lv >= LEVEL.MAX };
}

export function addExp(n) {
  n = Math.max(0, Math.round(n));
  if (!n) return { exp: 0, levelUps: [] };
  const p = save.profile;
  p.exp = (p.exp || 0) + n;
  p.totalExp = (p.totalExp || 0) + n;
  const levelUps = [];
  while ((p.level || 1) < LEVEL.MAX && p.exp >= LEVEL.expFor(p.level || 1)) {
    p.exp -= LEVEL.expFor(p.level || 1);
    p.level = (p.level || 1) + 1;
    const coin = LEVEL.coinsFor(p.level);
    p.tokens = (p.tokens || 0) + LEVEL.tokenEvery;
    addCoins(coin);
    levelUps.push({ level: p.level, coin, token: LEVEL.tokenEvery });
  }
  if ((p.level || 1) >= LEVEL.MAX) p.exp = Math.min(p.exp, LEVEL.expFor(LEVEL.MAX));
  persist();
  return { exp: n, levelUps };
}

/* ---------------- 업적 ---------------- */
export function codexInfo() {
  let owned = 0, total = 0;
  const slots = {};
  SLOTS.forEach((slot) => {
    const list = PARTS[slot] || [];
    const have = (save.owned[slot] || []).filter((id) => list.some((r) => r[0] === id)).length;
    slots[slot] = { owned: have, total: list.length };
    owned += have; total += list.length;
  });
  const bodyTotal = Object.keys(BODIES).length;
  const bodyOwned = (save.bodies || []).filter((b) => BODIES[b]).length;
  slots.body = { owned: bodyOwned, total: bodyTotal };
  owned += bodyOwned; total += bodyTotal;
  return { owned, total, pct: total ? Math.round((owned / total) * 100) : 0, slots };
}

export function achRows() {
  const pct = codexInfo().pct;
  if (!Array.isArray(save.ach.unlocked)) save.ach.unlocked = [];
  if (!Array.isArray(save.ach.claimed)) save.ach.claimed = [];
  return ACHIEVEMENTS.map((a) => {
    let done = save.ach.unlocked.indexOf(a.id) >= 0;
    if (!done) {
      try { done = !!a.check(save, pct); } catch (e) { done = false; }
      if (done) { save.ach.unlocked.push(a.id); persist(); }
    }
    return { ...a, done, claimed: save.ach.claimed.indexOf(a.id) >= 0 };
  });
}

export function claimAch(id) {
  const rows = achRows();
  const a = rows.find((x) => x.id === id);
  if (!a) return { ok: false, reason: 'unknown' };
  if (a.claimed) return { ok: false, reason: 'claimed' };
  if (!a.done) return { ok: false, reason: 'progress' };
  save.ach.claimed.push(id);
  addCoins(a.coin);
  persist();
  return { ok: true, coin: a.coin, name: a.name };
}

/* ---------------- 도장깨기 ---------------- */
export function rivalRows() {
  const cleared = save.rivals.cleared || [];
  const cur = Math.max(0, Math.min(RIVALS.length - 1, save.rivals.current || 0));
  return RIVALS.map((r, i) => ({
    ...r,
    index: i,
    cleared: cleared.indexOf(r.id) >= 0,
    unlocked: i === 0 || cleared.indexOf(RIVALS[i - 1].id) >= 0 || i <= cur,
    current: i === cur && cleared.indexOf(r.id) < 0,
  }));
}

export function clearRival(id) {
  const rows = rivalRows();
  const row = rows.find((r) => r.id === id);
  if (!row) return { ok: false, reason: 'unknown' };
  if (row.cleared) return { ok: false, reason: 'already' };
  save.rivals.cleared.push(id);
  const idx = RIVALS.findIndex((r) => r.id === id);
  save.rivals.current = Math.min(RIVALS.length - 1, Math.max(save.rivals.current || 0, idx + 1));
  addCoins(row.reward);
  persist();
  return { ok: true, coin: row.reward, name: row.name, next: RIVALS[idx + 1] || null };
}

/* ---------------- 기술 ---------------- */
export function techRows() {
  const lv = save.profile.level || 1;
  return TECHNIQUES.map((t) => {
    const unlocked = (save.tech.unlocked || []).indexOf(t.id) >= 0;
    return {
      ...t, unlocked,
      equipped: save.tech.equipped === t.id,
      affordable: lv >= t.level && save.coins >= t.cost,
      levelOk: lv >= t.level,
    };
  });
}

export function unlockTech(id) {
  const t = TECHNIQUES.find((x) => x.id === id);
  if (!t) return { ok: false, reason: 'unknown' };
  if ((save.tech.unlocked || []).indexOf(id) >= 0) return { ok: false, reason: 'owned' };
  if ((save.profile.level || 1) < t.level) return { ok: false, reason: 'level', level: t.level };
  if (save.coins < t.cost) return { ok: false, reason: 'coin', cost: t.cost };
  if (t.cost > 0) save.coins -= t.cost;
  save.tech.unlocked.push(id);
  save.tech.equipped = id;
  persist();
  return { ok: true, name: t.name, cost: t.cost };
}

export function equipTech(id) {
  if ((save.tech.unlocked || []).indexOf(id) < 0) return false;
  save.tech.equipped = id;
  persist();
  return true;
}

export function equippedTech() {
  return TECHNIQUES.find((t) => t.id === save.tech.equipped) || TECHNIQUES[0];
}

/* ---------------- DNA 칭호 ---------------- */
export function dnaTitle(dna) {
  if (!dna || !dna.total) return DNA_TITLES[4];
  const r = dna.ratio || {};
  const smash = r.smash || 0, net = (r.drop || 0) + (r.net || 0), clear = (r.clear || 0) + (r.lift || 0), drive = r.drive || 0;
  if (smash >= 0.34) return DNA_TITLES[0];
  if (net >= 0.34) return DNA_TITLES[1];
  if (clear >= 0.45) return DNA_TITLES[2];
  if (drive >= 0.32) return DNA_TITLES[3];
  return DNA_TITLES[4];
}

/* ---------------- 시합 종료 정산 ---------------- */
export function settleMatch(res) {
  const p = save.profile;
  const d = ensureDaily();
  const out = { expGain: 0, levelUps: [], streak: 0, streakBonus: 0, missionsDone: [], achNew: [], token: 0 };

  // 연승
  if (res.win) {
    p.streak = (p.streak || 0) + 1;
    p.bestStreak = Math.max(p.bestStreak || 0, p.streak);
  } else {
    p.streak = 0;
  }
  out.streak = p.streak;
  out.streakBonus = Math.round(Math.max(0, p.streak - 1) * 40 + (p.streak >= 3 ? 60 : 0));
  if (out.streakBonus > 0) addCoins(out.streakBonus);

  // 누적 기록
  p.smashes = (p.smashes || 0) + (res.smashes || 0);

  // 일일 미션 카운터
  d.c.smash += res.smashWinners || 0;
  d.c.rally += (res.bestRally || 0) >= 8 ? 1 : 0;
  d.c.win += res.win ? 1 : 0;
  d.c.perfect += res.perfect || 0;

  // EXP
  let exp = res.win ? 70 : 34;
  exp += Math.min(40, (res.bestRally || 0) * 2);
  exp += Math.min(30, (res.perfect || 0) * 2);
  exp += Math.min(24, (res.winners || 0) * 2);
  if (res.rival) exp += 40;
  const e = addExp(exp);
  out.expGain = e.exp;
  out.levelUps = e.levelUps;
  out.token = e.levelUps.reduce((a, x) => a + (x.token || 0), 0);

  // 새로 깬 미션 / 업적
  missionRows().forEach((m) => { if (m.done && !m.claimed) out.missionsDone.push(m); });
  achRows().forEach((a) => { if (a.done && !a.claimed && !a._wasClaimed) out.achNew.push(a); });
  persist();
  return out;
}

export { MISSIONS, ACHIEVEMENTS, RIVALS, TECHNIQUES, DNA_TITLES };
