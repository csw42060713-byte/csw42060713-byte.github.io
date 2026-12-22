/* ============================================================
 * ui.js — 메뉴 · HUD · 상점 · 결과 · 급수(레이팅)
 * ============================================================ */
import {
  BODIES, PARTS, SLOTS, SLOT_LABEL, STAT, STAT_INFO, RARITY, DIFF,
  DIFF_REWARD, DIFF_ORDER, TRAINING, NORMAL_PER_HIT, TRAINING_MULT, roadmapSteps, trainingOf,
  partRow, partColor, partColor2, statCost, PRESETS, partName, TECHNIQUES, ACHIEVEMENTS, fx as statFx,
  EVOLVE, evoStage, RANKS, TACTICS, TACTIC_MAX, tacticCost, rankUnlocks, COURT_SKINS,
  SKILLS, SKILL_MAX, GROWTH_STAGES, growthStage,
} from './config.js?v=1.28.12';
import {
  save, persist, upgradeStat, refundStats, buy as buyPart, equip, owns,
  parseRacketInput, applyImported, exportCode, exportURL, racket, evoInfo, evolveRacket,
} from './store.js?v=1.28.12';
import {
  expInfo, missionRows, claimMission, achRows, claimAch, codexInfo, rivalRows,
  techRows, unlockTech, equipTech, equippedTech, promoInfo, tacticRows, upgradeTactic,
  skillRows, upgradeSkill, equipSkill, skillPoints, equippedSkill,
} from './progress.js?v=1.28.12';
import { drawRacket, renderResultCard, racketSpecText, drawDnaMap } from './card.js?v=1.28.12';
import { AI_STYLES } from './ai.js?v=1.28.12';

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
  t.classList.toggle('in-game', !!hud && !hud.classList.contains('hidden'));
  t.textContent = msg;
  requestAnimationFrame(() => t.classList.add('show'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 1900);
}

export class UI {
  constructor(game) {
    this.game = game;
    this.shopTab = 'frame';
    this.menuTab = 'play';
    this._bindStatic();
    this._buildShop();
    this.refreshMenu();
  }

  /* ---------------- 메뉴 ---------------- */
  _bindStatic() {
    const g = this.game;
    $$('#diff-group .seg-btn').forEach((b) => {
      b.addEventListener('click', () => {
        save.settings.diff = b.dataset.diff;
        persist();
        this.refreshMenu();
        g.sfx.unlock(); g.sfx.ui();
      });
    });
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
    $('#start-btn').addEventListener('click', () => { g.sfx.unlock(); g.startMatch(); });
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
    /* v1.26.2 — 코트 스킨: 시작 화면 상단 칩 + 경기 설정 시트의 스킨 카드 */
    const mCourt = $('#m-court');
    if (mCourt) mCourt.addEventListener('click', () => { g.sfx.ui(); this.openSetup(); });
    const skinBox = $('#skin-group');
    if (skinBox) {
      skinBox.addEventListener('click', (e) => {
        const b = e.target.closest('[data-skin]');
        if (!b) return;
        const id = b.dataset.skin;
        g.sfx.unlock(); g.sfx.ui();
        const got = g.setCourtSkin ? g.setCourtSkin(id) : id;
        this.refreshSkin();
        if (got && got !== id) toast('코트를 바꾸지 못했어요');
        else toast((COURT_SKINS.find((s) => s.id === id) || {}).name + ' 코트로 바꿨어요');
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
    const sp = skillPoints();
    const lvEl = $('#sk-lv'); if (lvEl) lvEl.textContent = 'LV ' + plv;
    const spEl = $('#sk-sp'); if (spEl) spEl.textContent = String(sp);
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
      row.innerHTML =
        '<div class="sk-ico-wrap">' + (s.learned ? s.icon : (s.locked ? '🔒' : s.icon)) + '</div>' +
        '<div class="sk-main">' +
          '<div class="sk-top-line"><b class="sk-title">' + s.name + '</b>' + statusTag +
            '<span class="sk-lvl">Lv ' + s.level + '<i>/' + SKILL_MAX + '</i></span></div>' +
          pips + cmp +
          '<div class="sk-meta">시전 ' + s.cast.toFixed(2) + '초 · 쿨 ' + s.cdNow.toFixed(1) + '초' +
            (s.nextEffect ? ' → <em>' + s.cdNext.toFixed(1) + '초</em>' : '') + '</div>' +
        '</div>' +
        '<div class="sk-btns">' +
          '<button class="sk-up"' + (s.canUp || s.canUnlock ? '' : ' disabled') + '>' +
            (s.locked && !s.learned ? '<b>' + s.lockLabel + '</b>'
              : (s.max ? '<b>MAX</b>'
                : (!s.learned ? '<b>해금</b><span>' + s.spCost + ' SP</span>'
                  : (!s.tierOk ? '<b>' + s.lockLabel + '</b>'
                    : (sp >= s.spCost ? '<b>+1 강화</b><span>' + s.spCost + ' SP</span>' : '<b>SP 부족</b>'))))) +
          '</button>' +
          '<button class="sk-eq' + (s.equipped ? ' on' : '') + '"' + (!s.learned ? ' disabled' : '') + '>' +
            (s.equipped ? '장착 중' : (s.learned ? '장착' : '잠김')) +
          '</button>' +
        '</div>';
      const upBtn = row.querySelector('.sk-up');
      upBtn.addEventListener('click', () => {
        const r = upgradeSkill(s.id);
        if (r.ok) {
          this.game.sfx.buy();
          toast(s.name + (r.unlocked ? ' 해금!' : ' Lv.' + r.level + ' 강화!') + '  (-' + (r.cost || 1) + ' SP)');
          this.renderSkills();
          this.refreshMenu();
        } else if (r.reason === 'level') toast(s.name + '은(는) 플레이어 Lv.' + r.level + '에 해금돼요');
        else if (r.reason === 'sp') toast('스킬 포인트가 부족해요 · 레벨업으로 SP를 받아요');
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
    const key = t.id + '|' + t.icon + '|' + t.name + '|' + t.mode + '|' + t.cdText + '|' + t.fillPct + '|' + (t.ready ? 1 : 0);
    if (this._skKey === key) return;
    this._skKey = key;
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

  /* ---------------- 훈련장 (v1.26) ---------------- */
  openTrain() {
    const box = $('#train');
    if (!box) return;
    const coins = save.coins || 0;
    const cEl = $('#tr-coins');
    if (cEl) cEl.textContent = coins.toLocaleString();
    const list = $('#tr-list');
    if (list) {
      list.innerHTML = '';
      TRAINING.forEach((c) => {
        const can = coins >= c.fee;
        const net = c.target * c.coin + c.clearCoin - c.fee;          // 완주 기준 순수익
        const normal = c.target * NORMAL_PER_HIT.coin;
        const ratio = normal ? (net / normal) : 0;
        const row = el('button', 'tr-course' + (can ? '' : ' locked'));
        row.innerHTML =
          '<div class="tc-ico">' + c.icon + '</div>' +
          '<div class="tc-main">' +
            '<div class="tc-top"><b>' + c.name + '</b><span>' + c.tag + '</span></div>' +
            '<div class="tc-line">' + c.line + '</div>' +
            '<div class="tc-stats">' +
              '<span>입장 <b>' + c.fee + '</b></span>' +
              '<span>타구당 <b>🪙' + c.coin + ' · ⭐' + c.exp + '</b></span>' +
              '<span>목표 <b>' + c.target + '타</b></span>' +
            '</div>' +
            '<div class="tc-foot">' +
              '<span class="tc-ratio">완주 시 순수익 🪙' + net + ' (일반 대비 ' + ratio.toFixed(1) + '배)</span>' +
              '<b class="tc-badge">' + (can ? '입장하기' : '골드 부족') + '</b>' +
            '</div>' +
          '</div>';
        row.addEventListener('click', () => {
          if (!can) { toast('골드가 부족해요 · ' + c.fee + ' 필요'); return; }
          this.closeTrain();
          if (this.game.trainingOpen) this.game.trainingOpen(c.key);
        });
        list.appendChild(row);
      });
    }
    const note = $('#tr-note');
    if (note) note.textContent = '일반 경기 타구당 기대 수익(골드 ' + NORMAL_PER_HIT.coin + ' · EXP ' + NORMAL_PER_HIT.exp + ')보다 1.5배 이상 이득 · 완주 시 입장료 환급';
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
        ['타구 골드', '+' + d.coin, 'earn'],
        ['완주 보너스', '+' + d.bonusCoin, 'bonus'],
        ['입장료', '-' + d.fee, 'fee'],
        ['순수익 골드', (d.net >= 0 ? '+' : '') + d.net, 'net'],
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

  /* 시작 화면 ↔ 성장 화면 */
  showPane(name) {
    this.menuTab = name === 'grow' ? 'grow' : 'play';
    $$('.menu-pane').forEach((p) => p.classList.toggle('hidden', p.dataset.pane !== this.menuTab));
    const menu = $('#menu');
    if (menu) menu.classList.toggle('grow-on', this.menuTab === 'grow');
    if (this.menuTab === 'grow') {
      const pane = $('.menu-pane[data-pane="grow"]');
      if (pane) pane.scrollTop = 0;
    }
    this.refreshMenu();
  }

  openSetup() { const s = $('#setup'); if (s) s.classList.remove('hidden'); }
  closeSetup() { const s = $('#setup'); if (s) s.classList.add('hidden'); }

  /* v1.26.2 — 코트 스킨 카드 + 시작 화면 상단 칩 */
  refreshSkin() {
    const cur = (save.settings && save.settings.court) || 'gym';
    const box = $('#skin-group');
    if (box) {
      box.innerHTML = '';
      COURT_SKINS.forEach((sk) => {
        const b = el('button', 'skin-opt' + (sk.id === cur ? ' on' : ''));
        b.dataset.skin = sk.id;
        b.type = 'button';
        const sw = el('i', 'sk-sw');
        sw.style.background = sk.swatch;
        const nm = el('b');
        nm.textContent = sk.name;
        const tg = el('span');
        tg.textContent = sk.tag || '';
        b.append(sw, nm, tg);
        box.append(b);
      });
    }
    const desc = $('#skin-desc');
    const picked = COURT_SKINS.find((k) => k.id === cur) || COURT_SKINS[0];
    if (desc) desc.textContent = picked.desc;
    const chipName = $('#m-court-name');
    if (chipName) chipName.textContent = picked.short || picked.name;
    const chipIco = $('#m-court-ico');
    if (chipIco) chipIco.textContent = cur === 'beach' ? '🏖' : cur === 'neon' ? '🌃' : '🏟';
  }

  refreshMenu() {
    const s = save;
    $$('#diff-group .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.diff === s.settings.diff));
    $$('#diff-group button[data-diff]').forEach((b) => b.classList.toggle('active', b.dataset.diff === s.settings.diff));
    $$('#mode-group .seg-btn').forEach((b) => b.classList.toggle('active', Number(b.dataset.mode) === s.settings.mode));
    const ht = $('#hand-toggle');
    if (ht) {
      ht.setAttribute('aria-pressed', s.settings.leftHand ? 'true' : 'false');
      ht.querySelector('b').textContent = s.settings.leftHand ? '왼손' : '오른손';
      ht.querySelector('.tgl-ico').textContent = s.settings.leftHand ? '🤚' : '✋';
    }

    const d = DIFF[s.settings.diff];
    this.refreshSkin();
    const modeTxt = s.settings.mode === 21 ? '3판 2승' : '단판';
    const sub = $('#start-sub');
    if (sub) sub.textContent = d.name + ' · ' + s.settings.mode + '점 ' + modeTxt + ' · 보상 ×' + (DIFF_REWARD[s.settings.diff] || { mul: 1 }).mul;
    // v1.26 — 직접 고른 난이도의 보상 배율을 한 줄로
    const dr = $('#m-diff-reward');
    if (dr) {
      const m = (DIFF_REWARD[s.settings.diff] || { mul: 1 }).mul;
      dr.textContent = d.name + ' AI · 경기 보상 ×' + m.toFixed(1) + ' · EXP ×' + m.toFixed(1) + ' · 반응 ' + Math.round(d.reaction * 1000) + 'ms';
    }

    // 급수 — 프로필 스트립에서 표시
    const gr = gradeOf(s.rating || 1000);
    const nx = nextGrade(s.rating || 1000);
    this._grade = { gr, nx };

    const recEl = $('#m-diff-rec');
    if (recEl) recEl.textContent = '추천 · ' + DIFF[recommendDiff(s.rating || 1000)].name;

    // AI 스타일 칩
    const wrap = $('#style-group');
    if (wrap) {
      wrap.innerHTML = '';
      Object.values(AI_STYLES).forEach((st) => {
        const b = el('button', 'style-chip' + ((save.settings.style || 'attacker') === st.key ? ' active' : ''));
        b.innerHTML = '<b>' + st.name + '</b><small>' + st.tag + '</small>';
        b.addEventListener('click', () => {
          save.settings.style = st.key; persist(); this.refreshMenu(); this.game.sfx.ui();
        });
        wrap.appendChild(b);
      });
      const desc = $('#style-desc');
      if (desc) desc.textContent = AI_STYLES[save.settings.style || 'attacker'].desc;
    }

    const rl = $('#record-line');
    if (rl) rl.textContent = '전적 ' + s.record.wins + '승 ' + s.record.losses + '패 · 최장 랠리 ' + (s.record.bestRally || 0) + '타';
    this._renderStatPanel($('[data-stat-panel]'));
    this.renderQuickUp();
    const shopBtn = $('#shop-open');
    if (shopBtn) {
      const sc = shopBtn.querySelector('small');
      if (sc) sc.textContent = (BODIES[racket().body] || {}).name || '라켓';
    }
    const gsub = $('#growth-sub');
    if (gsub) gsub.textContent = 'LV ' + (save.profile.level || 1);
    /* v1.28 — 메뉴 스킬 타일: 투자할 SP가 있으면 먼저 알려 주고, 없으면 장착 스킬 이름 */
    const sksub = $('#skill-sub');
    if (sksub) {
      const spN = skillPoints();
      const eqs = equippedSkill();
      sksub.textContent = spN > 0 ? 'SP ' + spN + ' 남음' : (eqs ? eqs.name : '질풍스텝');
    }
    const gc = $('#g-coins');
    if (gc) gc.textContent = save.coins.toLocaleString();

    this.renderProfile();
    this.renderRivals();
    this.renderGrowth();
    this.renderRoadmap();
  }

  /* v1.26 — 한눈에 보이는 승급 로드맵 레일 (D조 → C조 → B조 → A조 → 전국 자강조) */
  renderRoadmap(info) {
    info = info || promoInfo();
    const rail = $('#rm-rail');
    if (rail) {
      const steps = roadmapSteps(info.tier);
      rail.innerHTML = steps.map((st) => {
        const cls = st.current ? 'cur' : (st.done ? 'done' : 'ahead');
        const mark = st.done ? '✓' : (st.current ? '●' : '○');
        return '<div class="rm-node ' + cls + '" style="--rc:' + (st.color || '#9aa6b0') + '">' +
          '<i class="rm-dot">' + mark + '</i>' +
          '<b>' + st.name + '</b>' +
          '<span>' + st.aiName + '</span>' +
          '</div>';
      }).join('');
    }
    const lv = $('#rm-lv');
    if (lv) {
      const x = expInfo();
      lv.textContent = 'LV ' + x.level + ' · ' + Math.round(x.frac * 100) + '%';
    }
    /* v1.28.2 — 성장 단계 칩 + 페이스 안내(1개월 초보 · 3개월 중수 · 6개월 고수 · 1년 고인물) */
    const stg = $('#rm-stage');
    if (stg) {
      const x = expInfo();
      const cur = growthStage(x.level);
      stg.textContent = cur.name + ' · ' + (cur.days >= 365 ? '1년' : Math.round(cur.days / 30) + '개월');
      stg.style.color = cur.color;
      stg.style.background = cur.color + '22';
    }
    const gs = $('#ps-growth');
    if (gs) {
      const x = expInfo();
      const i = GROWTH_STAGES.findIndex((s) => x.level >= s.from && x.level <= s.to);
      const cur2 = growthStage(x.level);
      const nx = GROWTH_STAGES[Math.min(GROWTH_STAGES.length - 1, i + 1)];
      gs.textContent = (i < GROWTH_STAGES.length - 1 && nx !== cur2)
        ? '성장 페이스 · ' + cur2.name + ' → ' + nx.name + '까지 Lv.' + nx.from + ' (약 ' + Math.round(nx.days / 30) + '개월 차)'
        : '성장 페이스 · ' + cur2.name + ' 단계 (약 1년 커브 · 모든 스킬·스탯 풀업 구간)';
    }
  }

  /* v1.26.1 — 시작 화면 위쪽 빈칸의 스피드·파워·체력 강화 칸.
   *  현재 레벨과 다음 강화에 드는 골드를 카드 안에 그대로 보여 주고,
   *  골드가 모자라면 버튼을 흐리게(부족 표시) 해서 바로 알 수 있게 합니다.
   *  누르면 성장 패널과 같은 upgradeStat() 을 그대로 호출합니다. */
  renderQuickUp() {
    const row = $('#qu-row');
    if (!row) return;
    const ICON = { speed: '⚡️', power: '🔥', stamina: '🫀' };  // v1.28.2 — VS16를 붙여 이모지 폭으로(5px로 찌그러져 잘리던 문제)
    const coinsEl = $('#qu-coins');
    if (coinsEl) coinsEl.textContent = save.coins.toLocaleString();
    row.innerHTML = '';
    ['speed', 'power', 'stamina'].forEach((k) => {
      const info = STAT_INFO[k];
      const lv = save.stats[k] || STAT.BASE;
      const max = lv >= STAT.MAX;
      const cost = max ? 0 : statCost(lv);
      const free = !max && (save.profile.tokens || 0) > 0;
      const afford = max || free || save.coins >= cost;
      const card = el('div', 'qu-card' + (max ? ' max' : '') + (afford ? '' : ' poor'));
      card.dataset.stat = k;
      card.style.setProperty('--sc', info.color);
      card.innerHTML =
        '<span class="qu-name"><i>' + (ICON[k] || '•') + '</i>' + info.name + '</span>' +
        '<span class="qu-lv">Lv <b>' + lv + '</b><s>/' + STAT.MAX + '</s></span>' +
        '<button class="qu-btn"' + (afford ? '' : ' disabled') + '>' +
          (max ? '<b>MAX</b>' : (free ? '<b>+1</b><span class="qu-free">무료</span>'
            : '<b>+1</b><span class="qu-cost"><i></i>' + cost + '</span>')) +
        '</button>';
      const btn = card.querySelector('.qu-btn');
      btn.addEventListener('click', () => {
        if (!afford) { toast(info.name + ' 강화에 ' + cost + '골드가 필요해요'); return; }
        const r = upgradeStat(k);
        if (r.ok) {
          this.game.sfx.buy();
          toast(info.name + ' +1 → Lv ' + r.level + (r.token ? '  (무료 강화)' : '  (-' + r.cost + ' 골드)'));
          this.refreshMenu();
          this._syncCoins();
          this.renderGrowth();
          if (this.game.onStatsChanged) this.game.onStatsChanged();
        } else if (r.reason === 'coin') toast('골드가 부족해요 (' + r.cost + ' 필요)');
      });
      row.appendChild(card);
    });
  }

  /* ---------------- 성장 패널 ---------------- */
  /* v1.27 — 플레이어 바: LV 배지 · 급수/칭호 · 경험치 · 코인을 한 줄 유리 바로 */
  renderProfile() {
    const el0 = $('#profile-strip');
    if (!el0) return;
    const x = expInfo();
    const g = this._grade || { gr: gradeOf(save.rating || 1000), nx: nextGrade(save.rating || 1000) };
    const rk = (this._rank || promoInfo()).rank;
    const pct = Math.round(x.frac * 100);
    el0.innerHTML =
      '<span class="id-badge"><small>LV</small><b>' + x.level + '</b></span>' +
      '<span class="id-main">' +
        '<span class="id-top">' +
          '<b class="id-rank">' + rk.name + '</b>' +
          '<span class="id-title">' + (rk.title || '') + '</span>' +
          '<em class="id-rate">' + Math.round(save.rating || 1000) + '</em>' +
        '</span>' +
        '<span class="id-bar"><i style="width:' + pct + '%"></i></span>' +
        '<span class="id-pct">' + pct + '%</span>' +
      '</span>' +
      '<span class="id-coin">' + save.coins.toLocaleString() + '</span>';
  }

  /* ---------------- 급수 · 승급전 (v1.8) ---------------- */
  setRank(info) {
    this._rank = info;
    const chip = $('#rank-chip');
    if (chip) {
      const r = info.rank;
      chip.innerHTML = '<b style="color:' + (r.color || '#9aa6b0') + '">' + r.name + '</b><span>' + (r.title || '') + '</span>';
      chip.classList.toggle('ready', !!info.ready);
    }
    this.renderProfile();
    this.renderPromo(info);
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

  renderGrowth() {
    const x = expInfo();
    const badge = $('#lv-badge');
    if (badge) {
      badge.textContent = 'LV ' + x.level;
      const fill = $('#lv-fill');
      if (fill) fill.style.width = Math.round(x.frac * 100) + '%';
      const meta = $('#lv-meta');
      if (meta) meta.textContent = x.max ? '최고 레벨 · EXP ' + x.exp : 'EXP ' + x.exp + ' / ' + x.need;
      const st = $('#lv-streak');
      if (st) {
        const streak = save.profile.streak || 0;
        st.textContent = streak > 1 ? streak + '연승 · 최고 ' + (save.profile.bestStreak || 0) : '연승 ' + streak;
      }
      const gr = this._grade || { gr: gradeOf(save.rating || 1000) };
      const ge = $('#g-grade');
      if (ge) {
        ge.textContent = gr.gr.name + ' ' + Math.round(save.rating || 1000);
        ge.style.color = gr.gr.color;
        ge.style.background = gr.gr.color + '1c';
      }
    }

    // 미션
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

    // 업적
    const al = $('#ach-list');
    if (al) {
      al.innerHTML = '';
      const rows = achRows();
      const ac = $('#ach-count');
      if (ac) ac.textContent = rows.filter((a) => a.claimed).length + ' / ' + rows.length;
      rows.forEach((a) => {
        const c = el('div', 'ach-card' + (a.done ? ' done' : ''));
        c.innerHTML = '<div><div class="ac-name">' + a.name + '</div><div class="ac-desc">' + a.desc + '</div></div>';
        const b = el('button', 'ac-btn', a.claimed ? '완료' : (a.done ? '+' + a.coin + ' 받기' : '+' + a.coin));
        b.disabled = a.claimed || !a.done;
        b.addEventListener('click', () => {
          const r = claimAch(a.id);
          if (r.ok) { toast('업적 달성! +' + r.coin + ' 코인'); this.game.sfx.buy(); this.refreshMenu(); }
        });
        c.appendChild(b);
        al.appendChild(c);
      });
    }

    // 도감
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

    // 시그니처 기술
    const tl = $('#tech-list');
    if (tl) {
      tl.innerHTML = '';
      const rows = techRows();
      const tc = $('#tech-count');
      if (tc) tc.textContent = rows.filter((t) => t.unlocked).length + ' / ' + rows.length;
      rows.forEach((t) => {
        const row = el('div', 'tech-item' + (t.equipped ? ' on' : '') + (t.unlocked ? '' : ' locked'));
        row.innerHTML = '<span class="ti-icon">' + (t.unlocked ? t.icon : '·') + '</span>' +
          '<div><div class="ti-name">' + t.name + '  <small style="font-size:8.5px;color:#7f948c">Lv.' + t.level + '</small></div>' +
          '<div class="ti-desc">' + t.desc + '</div></div>';
        const b = el('button', 'ti-btn');
        if (t.equipped) { b.textContent = '장착중'; if (!t.unlocked) b.textContent = '해금'; }
        else if (t.unlocked) b.textContent = '장착';
        else b.textContent = '해금 ' + (t.cost ? t.cost : '무료');
        if (!t.unlocked && !t.levelOk) { b.textContent = 'Lv.' + t.level; b.disabled = true; }
        else if (!t.unlocked && !t.affordable) { b.disabled = true; }
        b.addEventListener('click', () => {
          if (t.unlocked) {
            equipTech(t.id);
            toast(t.name + ' 장착');
            this.game.sfx.ui();
          } else {
            const r = unlockTech(t.id);
            if (r.ok) { toast(t.name + ' 해금!'); this.game.sfx.buy(); }
            else if (r.reason === 'level') toast('레벨 ' + r.level + ' 부터 해금할 수 있어요');
            else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ')');
          }
          this.refreshMenu();
        });
        row.appendChild(b);
        tl.appendChild(row);
      });
    }

    // v1.8 — 급수·승급전 카드와 전술 스킬 3칸
    this.renderPromo(promoInfo());
    this.renderPromoStrip(promoInfo());
    this._renderTactics($('[data-tactics-panel]'));
    this._renderEvoPanel($('[data-evo-panel]'));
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

  _syncCoins() {    const c = $('.g-coins b');
    if (c) c.textContent = save.coins.toLocaleString();
    const sc = $('.shop-coins');
    if (sc) sc.textContent = '🪙 ' + save.coins.toLocaleString();
    this.renderProfile();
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
    $('#me-score').textContent = m.points.me;
    $('#ai-score').textContent = m.points.ai;
    $('#set-label').textContent = m.setIndex + '세트';
    const total = m.single ? 1 : 2;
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
    const dk = this.game.diffKey ? this.game.diffKey() : save.settings.diff;
    const onl = !!(this.game.isOnlineMatch && this.game.isOnlineMatch());
    $('#diff-label').textContent = onl
      ? '1:1 온라인'
      : (DIFF[dk] || DIFF.mid).short + ' · ' + (AI_STYLES[(this.game.styleKey && this.game.styleKey()) || save.settings.style || 'attacker'] || AI_STYLES.attacker).tag;
  }
  setRally(n) {
    const e = $('#rally-count');
    if (!e) return;
    if (this._rally === n) return;
    this._rally = n;
    e.textContent = n;
  }

  setStamina(frac, val) {
    const f = $('#stamina-fill');
    if (!f) return;
    const pct = Math.round(Math.max(0, Math.min(1, frac)) * 100);
    const num = Math.round(val);
    if (this._stPct === pct && this._stNum === num) return;
    this._stPct = pct; this._stNum = num;
    f.style.width = pct + '%';
    $('#stamina-num').textContent = num;
    f.parentElement.classList.toggle('low', frac < 0.3);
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
    const key = t.id + '|' + (armed ? 'a' : '') + '|' + (cool ? Math.ceil(cd) : 0) + '|' + (has ? 1 : 0);
    if (this._techKey === key) return;
    this._techKey = key;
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
    clearTimeout(this._co);
    this._co = setTimeout(() => { c.classList.remove('show'); }, dur || 900);
  }
  hitTag(text) {
    const t = $('#hit-tag');
    t.textContent = text || '';
    t.classList.toggle('show', !!text);
    clearTimeout(this._ht);
    if (text) this._ht = setTimeout(() => t.classList.remove('show'), 900);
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
  hint(text, dur) {
    const h = $('#hint');
    if (!text) { h.classList.remove('show'); return; }
    h.textContent = text;
    h.classList.add('show');
    clearTimeout(this._hin);
    if (dur) this._hin = setTimeout(() => h.classList.remove('show'), dur);
  }
  showServe(on) { $('#serve-ui').classList.toggle('hidden', !on); }
  showHud(on) { $('#hud').classList.toggle('hidden', !on); }
  showMenu(on) { $('#menu').classList.toggle('hidden', !on); }
  showBoot(on) { $('#boot').classList.toggle('hidden', !on); }
  showPause(on) { $('#pause').classList.toggle('hidden', !on); }
  showSetBreak(on) { $('#setbreak').classList.toggle('hidden', !on); }

  setSetBreak(info) {
    $('#sb-kicker').textContent = info.matchEnded ? '시합 종료' : (info.interval ? '인터벌 · 숨 고르기' : '세트 종료');
    $('#sb-title').textContent = info.matchEnded ? '' : (info.interval ? '11점 인터벌' : info.title);
    $('#sb-scores').textContent = info.score;
    $('#sb-note').textContent = info.note;
    $('#sb-dots').innerHTML = info.dots;
  }

  /* ---------------- 결과 ---------------- */
  showResult(data) {
    const ov = $('#result');
    ov.classList.remove('hidden');
    ov.classList.toggle('win', !!data.win);
    ov.classList.toggle('lose', !data.win);
    const sc = ov.querySelector('.overlay-card');
    if (sc) sc.scrollTop = 0;
    /* v1.27 — 영문 대시보드 문구 대신 한국어 스포츠 결과 톤 */
    $('#res-kicker').textContent = data.online
      ? (data.win ? '1:1 대전 · 승리' : '1:1 대전 · 패배')
      : (data.win ? '시합 승리' : '시합 패배');
    const title = $('#res-title');
    if (title) title.textContent = data.win ? '승리' : '패배';
    const sets = data.sets || [];
    const last = sets[sets.length - 1] || { me: 0, ai: 0 };
    const scoreEl = $('#res-score');
    if (scoreEl) scoreEl.textContent = last.me + ' : ' + last.ai;
    const oppEl = $('#res-opp');
    if (oppEl) oppEl.textContent = 'vs ' + data.opponent;
    const setsEl = $('#res-sets');
    if (setsEl) {
      setsEl.textContent = sets.length > 1
        ? sets.map((s, i) => (i + 1) + '세트 ' + s.me + ':' + s.ai).join('   ·   ')
        : '';
    }
    $('#res-xp').textContent = '+' + data.coins;
    const rk = $('#res-rank');
    if (rk) {
      const rr = (data.rank && data.rank.rank) || null;
      const up = (data.ratingDelta || 0) >= 0;
      rk.innerHTML =
        (rr ? '<span class="res-chip">급수 <b>' + rr.name + '</b></span>' : '') +
        '<span class="res-chip ' + (up ? 'up' : 'down') + '">기량 <b>' + (data.rating || '') + '</b><em>' + (up ? '+' : '') + data.ratingDelta + '</em></span>' +
        '<span class="res-chip">정타율 <b>' + data.perfect + '%</b></span>';
    }

    // v1.15 — 승급 결과: 게이지 · 다음 보상 미리보기 · 승급전 가능 배너 · 승급 축하 카드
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
            '<div class="pc-reward">🪙 +' + (pr2.reward || 0) + (pr2.token ? ' · 스탯 포인트 +' + pr2.token : '') + '</div>' +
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
      } else if (data.promoOpen) {
        pbox.className = 'res-promo open';
        const nx = info && info.next;
        pbox.innerHTML =
          '<div class="rpo-banner">🔥 승급전 가능!</div>' +
          '<span>' + (info ? info.rank.name + ' → <b>' + (nx ? nx.name : '') + '</b> 승급전이 열렸어요' : '승급전이 열렸어요') + '</span>' +
          '<div class="rpo-perks">' + ((info && info.unlocks) || []).slice(0, 4).map((u) =>
            '<i>' + (u.icon || '•') + ' ' + (u.label || u) + '</i>').join('') + '</div>' +
          '<button class="rpo-go">지금 도전 · 11점 단판</button>';
        const go = pbox.querySelector('.rpo-go');
        if (go) go.addEventListener('click', () => {
          this.hideResult();
          this.game.sfx.unlock();
          if (this.game.startPromo) this.game.startPromo();
        });
      } else if (info && info.next && (data.promoGain || data.promoGain === 0)) {
        // v1.15 — 시합을 치를 때마다 보이는 승급 게이지 (남은 점수 + 다음 보상)
        //  조건을 채운 순간에는 바로 승급전을 걸 수 있도록 강조 배너와 버튼을 함께 띄웁니다.
        const isReady = !!info.ready;
        pbox.className = 'res-promo gauge' + (isReady ? ' ready open' : '');
        pbox.innerHTML =
          (isReady ? '<div class="rpo-banner">🔥 승급전 가능!</div>' : '') +
          '<div class="rpg-row"><b>+' + (data.promoGain || 0) + '점</b>' +
            '<span>' + info.rank.name + ' → ' + info.next.name + ' · ' + info.pts + ' / ' + info.need + '</span>' +
            '<em>' + (isReady ? '승급전 열림' : info.remain + '점 남음') + '</em></div>' +
          '<div class="rpg-bar"><i style="width:' + Math.round(info.pct * 100) + '%"></i></div>' +
          '<div class="rpg-perks">' + (info.unlocks || []).slice(0, 3).map((u) =>
            '<span>' + (u.icon || '•') + ' ' + (u.label || u) + '</span>').join('') + '</div>' +
          (isReady ? '<button class="rpo-go">지금 도전 · 11점 단판</button>' : '');
        const go2 = pbox.querySelector('.rpo-go');
        if (go2) go2.addEventListener('click', () => {
          this.hideResult();
          this.game.sfx.unlock();
          if (this.game.startPromo) this.game.startPromo();
        });
      } else {
        pbox.className = 'res-promo hidden';
        pbox.innerHTML = '';
      }
    }

    // 내 배드민턴 DNA
    const dna = data.dna || {};
    const dt = $('#dna-title');
    if (dt) {
      dt.textContent = dna.title || '올라운드 지휘관';
      dt.style.color = dna.titleColor || '#d6ff4f';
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
      if (data.levelUps && data.levelUps.length) bits.push('<b>레벨업!</b> 스탯P +' + data.levelUps.length + ' · 스킬P +' + data.levelUps.length);
      if (data.missionsDone) bits.push('받을 미션 <b>' + data.missionsDone + '</b>');
      if (data.promoGain) bits.push('시합 포인트 <b>+' + data.promoGain + '</b>');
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
      a.download = 'smash-rally-' + Date.now() + '.png';
      a.click();
      toast('결과 카드를 저장했어요');
    };
    const shareBtn = $('#card-share');
    shareBtn.onclick = async () => {
      try {
        if (!this._cardBlob) {
          this._cardBlob = await new Promise((res) => card.toBlob(b => res(b), 'image/png'));
        }
        const file = new File([this._cardBlob], 'smash-rally.png', { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], title: 'SMASH RALLY 3D', text: data.shareText || '스매시 랠리 3D 경기 결과' });
        } else {
          saveBtn.click();
        }
      } catch (e) { toast('공유를 취소했어요'); }
    };
    this.game.sfx.point(data.win, 1);
  }
  hideResult() { $('#result').classList.add('hidden'); }

  /* ---------------- 상점 ---------------- */
  _buildShop() {
    const ov = el('div', 'overlay shop-overlay hidden');
    ov.id = 'shop';
    ov.innerHTML = `
      <div class="shop-card">
        <div class="shop-head">
          <h2>🏸 라켓 랩 · 스킨 상점</h2>
          <div style="display:flex;align-items:center;gap:8px">
            <span class="shop-coins">🪙 0</span>
            <button class="shop-close" aria-label="닫기">✕</button>
          </div>
        </div>
        <div class="shop-tabs"></div>
        <div class="current-line">착용 중 · <b class="cur-name"></b></div>
        <div class="shop-body"></div>
      </div>`;
    document.body.appendChild(ov);
    ov.querySelector('.shop-close').addEventListener('click', () => this.closeShop());
    const tabs = ov.querySelector('.shop-tabs');
    const order = [['preset', '프리셋'], ['evolve', '진화'], ['body', '바디'], ['frame', '프레임'], ['string', '거트'], ['grip', '그립'], ['stencil', '스텐실'], ['charm', '참'], ['effect', '효과'], ['import', '셔틀릭스 스킨']];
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
    if (this.shopTab === 'import') { this._renderImport(body); return; }
    if (this.shopTab === 'evolve') { this._renderEvolve(body); return; }
    if (this.shopTab === 'preset') {
      const wrap = el('div', 'shop-presets');
      PRESETS.forEach((p) => {
        const b = el('button', 'preset-btn');
        const cv = document.createElement('canvas');
        cv.width = 120; cv.height = 60;
        b.appendChild(cv);
        b.appendChild(document.createTextNode(p.name));
        requestAnimationFrame(() => { cv.style.width = '100%'; cv.style.height = '40px'; drawRacket(cv, p.c, { tilt: -0.12 }); });
        b.addEventListener('click', () => {
          save.racket = Object.assign({}, p.c);
          // 프리셋에 쓰인 파츠 보유 처리 (프리셋은 착용만, 상점 구매는 별도)
          goodParts(p.c).forEach((x) => {
            if (x.slot === 'body') { if (save.bodies.indexOf(x.id) < 0) save.bodies.push(x.id); }
            else { save.owned[x.slot] = save.owned[x.slot] || []; if (save.owned[x.slot].indexOf(x.id) < 0) save.owned[x.slot].push(x.id); }
          });
          persist();
          this.game.applyRacket();
          this._renderShop();
          toast(p.name + ' 스킨을 입었어요');
        });
        wrap.appendChild(b);
      });
      body.appendChild(wrap);
      const note = el('div', 'import-note', '프리셋은 무료로 바로 입을 수 있어요. 세부 파츠는 아래 탭에서 코인으로 구매합니다.');
      body.appendChild(note);
      return;
    }
    if (this.shopTab === 'body') {
      const grid = el('div', 'shop-grid');
      Object.values(BODIES).forEach((b) => grid.appendChild(this._bodyCard(b)));
      body.appendChild(grid);
      return;
    }
    const list = PARTS[this.shopTab] || [];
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
      '<div class="evo-hint">코인으로 진화하면 오라·타구음이 화려해지고, 점프 스매시 각도와 구속이 실제로 조금씩 세집니다. 셔틀릭스에서 가져온 스킨 외형은 그대로 유지됩니다.</div>' +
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
    const note = el('div', 'import-note', '프레임·거트·그립·스텐실·참·효과 같은 외형은 [프리셋]·[셔틀릭스 스킨] 탭에서 그대로 바꿀 수 있어요. 진화 단계는 그 위에 얹힙니다.');
    root.appendChild(note);
  }

  _bodyCard(b) {
    const card = el('div', 'shop-item' + (owns('body', b.id) ? ' owned' : '') + (save.racket.body === b.id ? ' equipped' : ''));
    const cv = document.createElement('canvas');
    card.appendChild(cv);
    requestAnimationFrame(() => drawRacket(cv, Object.assign({}, racket(), { body: b.id }), { tilt: -0.12 }));
    const equipment = save.racket.body === b.id;
    card.appendChild(el('div', 'si-name', b.name));
    card.appendChild(el('div', 'si-note', b.note));
    const row = el('div', 'si-row');
    row.appendChild(el('span', 'si-price', b.price ? '🪙 ' + b.price : '무료'));
    const btn = el('button', 'si-btn' + (equipment ? ' eq' : ''), equipment ? '착용중' : (owns('body', b.id) ? '장착' : '구매'));
    btn.addEventListener('click', () => {
      if (!owns('body', b.id)) {
        const r = buyPart('body', b.id);
        if (!r.ok) { toast(r.reason === 'coin' ? '코인이 부족해요' : '구매할 수 없어요'); return; }
        this.game.sfx.buy(); toast(b.name + ' 구매 완료 (-' + r.price + ')');
      } else equip('body', b.id);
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
    const card = el('div', 'shop-item' + (have ? ' owned' : '') + (isOn ? ' equipped' : ''));
    if (rarity === 'l') card.appendChild(el('div', 'si-badge', 'LEGEND'));
    const cv = document.createElement('canvas');
    card.appendChild(cv);
    requestAnimationFrame(() => {
      cv.style.width = '100%'; cv.style.height = '54px';
      drawPartPreview(cv, slot, id, color);
    });
    card.appendChild(el('div', 'si-name', name));
    card.appendChild(el('div', 'si-note', (RARITY[rarity] || {}).name + (id === 'none' ? '' : ' · ' + SLOT_LABEL[slot])));
    const r = el('div', 'si-row');
    r.appendChild(el('span', 'si-price', price ? '🪙 ' + price : '무료'));
    const b = el('button', 'si-btn' + (isOn ? ' eq' : ''), isOn ? '착용중' : (have ? '장착' : '구매'));
    b.addEventListener('click', () => {
      if (!have) {
        const res = buyPart(slot, id);
        if (!res.ok) { toast(res.reason === 'coin' ? '코인이 부족해요 (' + price + ')' : '구매 실패'); return; }
        this.game.sfx.buy();
        toast(name + ' 구매 완료 (-' + res.price + ')');
      } else equip(slot, id);
      this.game.applyRacket();
      this._renderShop(); this._syncCoins();
    });
    r.appendChild(b);
    card.appendChild(r);
    return card;
  }

  _renderImport(root) {
    const box = el('div', 'import-box');
    box.innerHTML =
      '<div class="import-note">셔틀릭스에서 꾸민 <b>커스텀 라켓 코드(JSON)</b>를 붙여넣으면 프레임·거트·그립·스텐실·참·스매시 효과까지 그대로 입고 1인칭 코트에 들어갑니다.</div>' +
      '<textarea id="rk-input" placeholder=\'{"body":"power77","frame":"onyx","string":"lime","grip":"twotone","stencil":"bolt","charm":"medal","effect":"goldbolt","initial":"SW"}\'></textarea>' +
      '<div class="ib-row"><button id="rk-apply" class="primary-btn small">가져오기</button><button id="rk-copy" class="ghost-btn">내 라켓 코드 복사</button></div>' +
      '<div class="ib-row"><button id="rk-url" class="ghost-btn">이 라켓으로 URL 열기</button><button id="rk-copyurl" class="ghost-btn">URL 복사</button></div>' +
      '<div class="import-err" id="rk-err"></div>' +
      '<div class="import-note">셔틀릭스 앱 코드 형식(<b>racketcustom.js</b> 의 <code>theme.gear.custom</code>)과 같은 모양이라, 앱에서 “이 라켓으로 1인칭 시합하기” 버튼을 달면 바로 연결됩니다.<br/>' +
      '앱 쪽 링크 예: <code>?c=&lt;base64(라켓 JSON)&gt;</code> 또는 <code>?racket=&lt;URL 인코딩 JSON&gt;</code></div>' +
      '<div class="import-note" id="rk-status"></div>';
    root.appendChild(box);
    const inp = box.querySelector('#rk-input');
    const err = box.querySelector('#rk-err');
    const st = box.querySelector('#rk-status');
    if (save.imported) {
      st.innerHTML = '📥 마지막 가져오기: ' + new Date(save.imported.at).toLocaleString('ko-KR') +
        (save.imported.missing && save.imported.missing.length ? '<br/>이 게임에 없는 파츠는 기본값으로: ' + save.imported.missing.join(', ') : '');
    }
    const doImport = (txt) => {
      err.textContent = '';
      const r = parseRacketInput(txt);
      if (!r.ok) { err.textContent = '⚠ ' + r.error; return; }
      applyImported(r.config, { name: r.name, missing: r.missing });
      this.game.applyRacket();
      this._renderShop(); this._syncCoins();
      toast('셔틀릭스 라켓을 입었어요');
    };
    box.querySelector('#rk-apply').addEventListener('click', () => doImport(inp.value));
    box.querySelector('#rk-copy').addEventListener('click', async () => {
      const code = exportCode();
      inp.value = code;
      try { await navigator.clipboard.writeText(code); toast('라켓 코드를 복사했어요'); }
      catch (e) { toast('코드를 입력창에 넣었어요 (직접 복사)'); }
    });
    box.querySelector('#rk-url').addEventListener('click', () => {
      const u = exportURL();
      window.open(u, '_blank');
    });
    box.querySelector('#rk-copyurl').addEventListener('click', async () => {
      const u = exportURL();
      try { await navigator.clipboard.writeText(u); toast('URL 을 복사했어요'); }
      catch (e) { inp.value = u; toast('URL 을 입력창에 넣었어요'); }
    });
  }
}

function goodParts(c) {
  const out = [];
  if (c.body && BODIES[c.body]) out.push({ slot: 'body', id: c.body });
  SLOTS.forEach((s) => { if (c[s] && partRow(s, c[s])) out.push({ slot: s, id: c[s] }); });
  return out;
}

/* 파츠 미리보기 (프레임/거트/그립은 라켓, 나머지는 색 아이콘) */
export function drawPartPreview(cv, slot, id, color) {
  const rk = Object.assign({}, racket());
  rk[slot] = id;
  if (slot === 'frame' || slot === 'string') {
    drawRacket(cv, rk, { tilt: -0.12, icon: true });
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
    drawRacket(cv, rk2, { tilt: -0.12, icon: true });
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
