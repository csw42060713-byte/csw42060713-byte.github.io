/* ============================================================
 * progress.js — 성장(레벨·EXP) · 일일 미션 · 업적 · 도장깨기 · 도감 · 기술
 *  저장은 항상 store.js 의 save 를 통해서만 하고, 없으면 기본값으로 채웁니다.
 * ============================================================ */
import {
  save, persist, addCoins, addKeys, grantChestSafe,
} from './store.js?v=1.29.23';
import {
  LEVEL, MISSIONS, ACHIEVEMENTS, RIVALS, TECHNIQUES, PARTS, SLOTS, BODIES, DNA_TITLES,
  RANKS, rankOf, PROMO_POINTS, TACTICS, TACTIC_MAX, tacticCost, rankUnlocks,
  SKILLS, SKILL_MAX, skillDef, skillUpCost, skillShardNeed, skillCoinCost, CHEST_TYPES,
  STREAK_KEY_EVERY, STREAK_KEY_REWARD, streakKeyRemain,
} from './config.js?v=1.29.23';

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
  /* v1.28.61 — 레벨 진행 바 옆 '다음 🔑 마일스톤' 힌트용 */
  return { level: lv, exp: p.exp || 0, need, frac: Math.min(1, (p.exp || 0) / need), max: lv >= LEVEL.MAX,
    nextKey: LEVEL.nextKeyLevel(lv), keysAt: LEVEL.keysFor(lv), keyEvery: LEVEL.keyMilestoneEvery };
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
    p.tokens = 0;
    /* v1.28.69 — 레벨업 스킬 조각 2~5장(레벨 구간 비례) · 해금된 스킬 풀(playerLevel >= unlockLevel || lv >= 1)에서만 */
    save.skills = save.skills || { lv: {}, shards: {}, equipped: 'gale_step' };
    save.skills.shards = save.skills.shards || {};
    const shP = SKILLS.filter((s) => p.level >= s.unlockLevel || ((save.skills.lv || {})[s.id] | 0) >= 1);
    const shPool = shP.length ? shP : [SKILLS[0]];
    const shN = LEVEL.shardsFor(p.level);
    const shards = [];
    for (let k = 0; k < shN; k++) {
      const shId = shPool[(p.level + (p.totalExp || 0) + k) % shPool.length].id;
      save.skills.shards[shId] = (save.skills.shards[shId] || 0) + 1;
      shards.push(shId);
    }
    addCoins(coin);
    /* v1.28.69 — 5레벨 마일스톤마다 🔑 열쇠 2개(Lv.100 만렙은 10개) — 한 번에 여러 레벨이 올라도 모두 합산·지급 */
    const keys = LEVEL.keysFor(p.level);
    if (keys > 0) addKeys(keys);
    /* v1.28.69 — 10레벨 마일스톤 상자 보상(빈 슬롯 → 없으면 보관함 inbox 로 안전 지급) */
    let chest = null;
    const ct = LEVEL.chestFor(p.level);
    if (ct) {
      const g = grantChestSafe(ct);
      chest = { type: ct, ok: !!g.ok, inbox: !!g.inbox, slot: g.slot, name: (CHEST_TYPES[ct] || {}).name || ct };
    }
    levelUps.push({ level: p.level, coin, shard: shards[0], shards, shardN: shN, sp: 0, keys, chest });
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

/* ---------------- 액티브 스킬 (v1.28 → v1.28.19: 스킬 조각 + 코인) ----------------
 * 상자·레벨업에서 모은 스킬 조각과 코인으로 Lv.1~5 · 티어(플레이어 레벨) 해금 · 1개만 장착 */
export function skillShards(id) {
  return Math.max(0, (save.skills && save.skills.shards && save.skills.shards[id]) || 0);
}
export function skillPoints() {
  /* 레거시 이름 유지 — 이제 '가진 스킬 조각 총합' */
  return SKILLS.reduce((a, s) => a + skillShards(s.id), 0);
}
export function skillLevel(id) {
  const lv = save.skills && save.skills.lv ? save.skills.lv[id] : 0;
  return Math.max(0, Math.min(SKILL_MAX, lv | 0));
}
export function skillTierOk(id) {
  const d = skillDef(id);
  return !!d && ((save.profile.level || 1) >= d.unlockLevel || skillLevel(id) >= 1);
}
export function equippedSkill() {
  const id = save.skills && save.skills.equipped;
  const d = skillDef(id);
  if (d && skillLevel(id) >= 1) return d;
  const any = SKILLS.find((s) => skillLevel(s.id) >= 1) || SKILLS[0];
  return any;
}
export function skillRows() {
  const plv = save.profile.level || 1;
  return SKILLS.map((d) => {
    const lv = skillLevel(d.id);
    const max = lv >= SKILL_MAX;
    /* v1.28.67 — 이미 조각으로 해금(lv>=1)된 스킬은 레벨 제한과 무관하게 장착·레벨업 가능 */
    const tierOk = plv >= d.unlockLevel || lv >= 1;
    const learned = lv >= 1;
    const equipped = !!save.skills && save.skills.equipped === d.id && learned;
    const effLv = Math.max(1, lv);
    const need = max ? 0 : skillShardNeed(lv);
    const coinCost = max ? 0 : skillCoinCost(lv);
    const have = skillShards(d.id);
    const shardOk = have >= need;
    const coinOk = save.coins >= coinCost;
    return {
      ...d,
      level: lv, max, tierOk, learned, equipped, locked: !tierOk && !learned,
      unlockLevel: d.unlockLevel,
      shards: have, need, coinCost, shardOk, coinOk,
      canUnlock: !learned && tierOk && shardOk && coinOk,
      canUp: learned && !max && tierOk && shardOk && coinOk,
      spCost: coinCost,
      effect: d.info(effLv),
      nextEffect: (learned && !max) ? d.info(lv + 1) : (tierOk && !learned ? d.info(1) : null),
      durNow: d.dur(effLv), cdNow: d.cd(effLv),
      cdNext: max ? d.cd(lv) : d.cd(Math.min(SKILL_MAX, lv + 1)),
      lockLabel: 'Lv.' + d.unlockLevel + ' 해금',
      cast: d.cast,
    };
  });
}
export function upgradeSkill(id) {
  const d = skillDef(id);
  if (!d) return { ok: false, reason: 'unknown' };
  const plv = save.profile.level || 1;
  const lv = skillLevel(id);
  if (plv < d.unlockLevel && lv < 1) return { ok: false, reason: 'level', level: d.unlockLevel };
  if (lv >= SKILL_MAX) return { ok: false, reason: 'max' };
  const need = skillShardNeed(lv);
  const cost = skillCoinCost(lv);
  const have = skillShards(id);
  if (have < need) return { ok: false, reason: 'shard', need: need - have, needTotal: need, shards: have };
  if (save.coins < cost) return { ok: false, reason: 'coin', cost };
  save.skills.shards = save.skills.shards || {};
  save.skills.shards[id] = have - need;
  save.coins -= cost;
  save.skills.lv[id] = lv + 1;
  if (!save.skills.equipped || skillLevel(save.skills.equipped) < 1) save.skills.equipped = id;
  persist();
  return { ok: true, id, level: lv + 1, unlocked: lv === 0, cost, shards: save.skills.shards[id], need, name: d.name };
}
export function equipSkill(id) {
  const d = skillDef(id);
  if (!d) return { ok: false, reason: 'unknown' };
  if (skillLevel(id) < 1) return { ok: false, reason: 'locked' };
  save.skills.equipped = id;
  persist();
  return { ok: true, id, name: d.name };
}

/* ---------------- 급수 · 승급전 (v1.8) ----------------
 * 일반 시합을 치르면 시합 포인트가 쌓이고(승 +3 · 패 +1),
 * 포인트가 기준에 닿으면 승급전이 열립니다. 이기면 급수·칭호·유니폼·경기장이 함께 올라갑니다.
 */
export function promoInfo() {
  const p = save.promo;
  const tier = Math.max(0, Math.min(RANKS.length - 1, p.tier || 0));
  const rank = rankOf(tier);
  const next = tier < RANKS.length - 1 ? rankOf(tier + 1) : null;
  const need = next ? next.need : 0;
  const pts = next ? Math.min(need, p.pts || 0) : 0;
  return {
    tier, rank, next, need, pts,
    ready: !!next && (p.pts || 0) >= need,
    max: !next,
    pct: need ? Math.min(1, (p.pts || 0) / need) : 1,
    rawPts: p.pts || 0,
    remain: next ? Math.max(0, need - (p.pts || 0)) : 0,
    unlocks: rankUnlocks(next),          // v1.15 — 승급하면 열리는 것 미리보기
    wins: p.wins || 0,
    losses: p.losses || 0,
    cleared: (p.cleared || []).slice(),
  };
}

/** 일반 시합 결과로 시합 포인트 적립 — 승급전이 새로 열리는 순간을 돌려줍니다 */
export function addPromoPoints(win) {
  const p = save.promo;
  const tier = Math.max(0, Math.min(RANKS.length - 1, p.tier || 0));
  const next = tier < RANKS.length - 1 ? rankOf(tier + 1) : null;
  if (win) p.wins = (p.wins || 0) + 1; else p.losses = (p.losses || 0) + 1;
  if (!next) { p.pts = 0; persist(); return { opened: false, gain: 0, info: promoInfo() }; }
  const wasReady = (p.pts || 0) >= next.need;
  const gain = win ? PROMO_POINTS.win : PROMO_POINTS.lose;
  p.pts = Math.min(next.need, (p.pts || 0) + gain);
  persist();
  return { opened: !wasReady && p.pts >= next.need, gain, info: promoInfo() };
}

/** 승급전 상대 구성 — 다음 급수의 난이도·스타일로 11점 단판 */
export function promoConfig() {
  const info = promoInfo();
  if (!info.next) return null;
  const styles = ['allround', 'attacker', 'defender', 'netter'];
  return {
    id: 'promo-' + info.next.id,
    name: info.next.name + ' 승급전',
    tag: info.next.tag + ' · 승급전',
    emoji: '⬆️',
    style: styles[info.tier % styles.length],
    diff: info.next.diff,
    reward: info.next.reward,
    line: info.rank.name + ' → ' + info.next.name + ' · 이기면 칭호·유니폼·경기장이 바뀝니다',
    promo: true,
    targetTier: info.tier + 1,
  };
}

/** 승급전 결과 정산 — 이기면 급수 상승, 지면 포인트 일부를 잃고 다시 도전 */
export function settlePromo(win) {
  const p = save.promo;
  const info = promoInfo();
  if (!info.next) return { ok: false, reason: 'max' };
  if (!win) {
    p.pts = Math.max(0, (p.pts || 0) - PROMO_POINTS.failPenalty);
    persist();
    return { ok: true, win: false, before: info.rank, after: info.rank, next: info.next, penalty: PROMO_POINTS.failPenalty, info: promoInfo() };
  }
  const beforeTier = info.tier;
  p.tier = beforeTier + 1;
  p.pts = 0;
  p.cleared = p.cleared || [];
  if (p.cleared.indexOf(info.next.id) < 0) p.cleared.push(info.next.id);
  addCoins(info.next.reward || 0);
  // v1.15 — 승급 보상: 스탯 포인트 1개를 함께 줍니다 (성장 화면에서 바로 쓸 수 있음)
  const prof = save.profile;
  prof.tokens = (prof.tokens || 0) + 1;
  persist();
  return {
    ok: true, win: true, before: info.rank, after: rankOf(p.tier),
    reward: info.next.reward || 0, token: 1, unlocks: info.unlocks, info: promoInfo(),
  };
}

/* ---------------- 전술 스킬 3칸 (v1.8) ---------------- */
export function tacticRows() {
  return TACTICS.map((t) => {
    const lv = Math.max(0, Math.min(TACTIC_MAX, save.tactics[t.id] || 0));
    return {
      ...t, level: lv, max: lv >= TACTIC_MAX,
      cost: tacticCost(t.id, lv),
      afford: lv < TACTIC_MAX && save.coins >= tacticCost(t.id, lv),
      effect: t.desc(lv),
      nextEffect: lv < TACTIC_MAX ? t.desc(lv + 1) : null,
    };
  });
}

export function upgradeTactic(id) {
  const t = TACTICS.find((x) => x.id === id);
  if (!t) return { ok: false, reason: 'unknown' };
  const lv = save.tactics[id] || 0;
  if (lv >= TACTIC_MAX) return { ok: false, reason: 'max' };
  const cost = tacticCost(id, lv);
  if (save.coins < cost) return { ok: false, reason: 'coin', cost };
  save.coins -= cost;
  save.tactics[id] = lv + 1;
  persist();
  return { ok: true, level: lv + 1, cost, name: t.name };
}

export function tacticLevel(id) {
  return Math.max(0, Math.min(TACTIC_MAX, (save.tactics && save.tactics[id]) || 0));
}

/* ---------------- 시합 종료 정산 ---------------- */
export function settleMatch(res) {
  const p = save.profile;
  const d = ensureDaily();
  const out = { expGain: 0, levelUps: [], streak: 0, streakBonus: 0, missionsDone: [], achNew: [], token: 0,
    streakKey: 0, streakEligible: res.streakEligible !== false, streakRemain: streakKeyRemain(p.streak || 0) };

  /* v1.28.70 — 🔥 연승 카운트: 내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만 인정.
   *  하위 조 친선 도전·도장깨기·훈련·튜토리얼은 연승 카운트와 초기화에서 모두 제외합니다. */
  const streakEligible = res.streakEligible !== false;
  if (streakEligible) {
    if (res.win) {
      p.streak = (p.streak || 0) + 1;
      p.bestStreak = Math.max(p.bestStreak || 0, p.streak);
    } else {
      p.streak = 0;
    }
  }
  out.streak = p.streak || 0;
  out.streakEligible = streakEligible;
  /* 15연승 달성마다 🔑 +1 (15 · 30 · 45 … 반복 가능) */
  if (streakEligible && res.win && out.streak > 0 && out.streak % STREAK_KEY_EVERY === 0) {
    out.streakKey = STREAK_KEY_REWARD;
    addKeys(STREAK_KEY_REWARD);
    if (typeof res.onStreakKey === 'function') { try { res.onStreakKey(out.streak); } catch (e) { /* 무음 */ } }
  }
  out.streakRemain = streakKeyRemain(out.streak);
  out.streakBonus = streakEligible ? Math.round(Math.max(0, out.streak - 1) * 15 + (out.streak >= 3 ? 25 : 0)) : 0;   // v1.26.1 — 골드 인플레이션 조정
  if (out.streakBonus > 0) addCoins(out.streakBonus);

  // 누적 기록
  p.smashes = (p.smashes || 0) + (res.smashes || 0);

  // 일일 미션 카운터
  d.c.smash += res.smashWinners || 0;
  d.c.rally += (res.bestRally || 0) >= 8 ? 1 : 0;
  d.c.win += res.win ? 1 : 0;
  d.c.perfect += res.perfect || 0;

  // EXP — v1.26: 난이도 배율(res.mul)을 기본 보상에 곱합니다
  const mul = Math.max(0.5, Math.min(3, res.mul || 1));
  let expBase = Math.round((res.win ? 70 : 34) * mul);
  expBase += Math.min(40, (res.bestRally || 0) * 2);
  expBase += Math.min(30, (res.perfect || 0) * 2);
  expBase += Math.min(24, (res.winners || 0) * 2);
  if (res.rival) expBase += 40;
  /* v1.28.69 — 스킨 성장형 보너스(빛/구름 EXP +5~10% · 히든 골드 +20% · EXP +10%)
   *  ⚠ 기존 EXP 계산식·골드 정산은 그대로 두고 보너스만 위에 얹습니다. */
  const skExpPct = Math.max(0, Math.min(1, +res.skinExpPct || 0));
  const skGoldPct = Math.max(0, Math.min(1, +res.skinGoldPct || 0));
  const exp = skExpPct > 0 ? Math.round(expBase * (1 + skExpPct)) : expBase;
  const e = addExp(exp);
  out.expGain = e.exp;
  out.expBase = expBase;
  out.levelUps = e.levelUps;
  out.token = e.levelUps.reduce((a, x) => a + (x.token || 0), 0);
  let skinGold = 0;
  if (skGoldPct > 0) {
    const gBase = Math.max(0, Math.round(+res.matchCoins || 0));
    skinGold = Math.round(gBase * skGoldPct);
    if (skinGold > 0) addCoins(skinGold);
  }
  out.skinBonus = { expPct: skExpPct, goldPct: skGoldPct, exp: exp - expBase, gold: skinGold, expBase, expTotal: exp };
  /* v1.29.23 — ✨ 도감 4/4 세트 완성 보유효과: 골드 보너스(스킨 성장형 골드와 별도 합산 지급) */
  const colGoldPct = Math.max(0, Math.min(1, +res.collectionGoldPct || 0));
  let collGold = 0;
  if (colGoldPct > 0) {
    const gBase2 = Math.max(0, Math.round(+res.matchCoins || 0));
    collGold = Math.round(gBase2 * colGoldPct);
    if (collGold > 0) addCoins(collGold);
  }
  out.collectionBonus = { goldPct: colGoldPct, gold: collGold };

  // 새로 깬 미션 / 업적
  missionRows().forEach((m) => { if (m.done && !m.claimed) out.missionsDone.push(m); });
  achRows().forEach((a) => { if (a.done && !a.claimed && !a._wasClaimed) out.achNew.push(a); });
  persist();
  return out;
}

export { MISSIONS, ACHIEVEMENTS, RIVALS, TECHNIQUES, DNA_TITLES, RANKS, TACTICS, TACTIC_MAX, SKILLS, SKILL_MAX };
