/* ============================================================
 * ui.js — 메뉴 · HUD · 상점 · 결과 · 급수(레이팅)
 * ============================================================ */
import {
  BODIES, PARTS, SLOTS, SLOT_LABEL, STAT, STAT_INFO, RARITY, DIFF,
  partRow, partColor, statCost, PRESETS, partName,
} from './config.js';
import {
  save, persist, upgradeStat, refundStats, buy as buyPart, equip, owns,
  parseRacketInput, applyImported, exportCode, exportURL, racket,
} from './store.js';
import { drawRacket, renderResultCard, racketSpecText } from './card.js';
import { AI_STYLES } from './ai.js';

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
  return 'pro';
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
    t = el('div', '', '');
    t.id = 'toast';
    t.style.cssText = 'position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom));transform:translateX(-50%) translateY(10px);' +
      'background:rgba(8,18,14,.94);border:1px solid rgba(214,255,79,.35);color:#eaf6ef;padding:9px 14px;border-radius:999px;' +
      'font-size:12px;z-index:120;opacity:0;transition:.22s;pointer-events:none;white-space:nowrap;max-width:90vw;overflow:hidden;text-overflow:ellipsis';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  requestAnimationFrame(() => { t.style.opacity = '1'; t.style.transform = 'translateX(-50%) translateY(0)'; });
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.style.opacity = '0'; }, 1800);
}

export class UI {
  constructor(game) {
    this.game = game;
    this.shopTab = 'frame';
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
    $('#btn-pause').addEventListener('click', () => g.pause(true));
    $('#btn-mute').addEventListener('click', () => this.toggleMute());
    $('#resume-btn').addEventListener('click', () => g.pause(false));
    $('#quit-btn').addEventListener('click', () => g.quitToMenu());
    $('#rematch-btn').addEventListener('click', () => { this.hideResult(); g.startMatch(); });
    $('#to-menu-btn').addEventListener('click', () => { this.hideResult(); g.toMenu(); });
    $('#serve-short').addEventListener('click', () => g.serve('short'));
    $('#serve-long').addEventListener('click', () => g.serve('long'));
  }

  refreshMenu() {
    const s = save;
    $$('#diff-group .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.diff === s.settings.diff));
    $$('#mode-group .seg-btn').forEach((b) => b.classList.toggle('active', Number(b.dataset.mode) === s.settings.mode));
    const ht = $('#hand-toggle');
    ht.setAttribute('aria-pressed', s.settings.leftHand ? 'true' : 'false');
    ht.querySelector('b').textContent = s.settings.leftHand ? '왼손' : '오른손';
    ht.querySelector('.tgl-ico').textContent = s.settings.leftHand ? '🤚' : '✋';

    const d = DIFF[s.settings.diff];
    const rec = recommendDiff(s.rating || 1000);
    $('#start-sub').textContent = d.name + ' · ' + s.settings.mode + '점 · ' +
      (s.record.wins + s.record.matches ? (s.settings.mode === 21 ? '3판 2선승' : '단판') : (s.settings.mode === 21 ? '3판 2선승' : '단판'));
    $('#start-sub').textContent += '  ·  ' + AI_STYLES[s.settings.style || 'attacker'].name;

    // 급수 + 추천
    let rank = $('#rank-line');
    if (!rank) {
      rank = el('div', 'rank-line');
      rank.id = 'rank-line';
      rank.style.cssText = 'display:flex;align-items:center;gap:8px;margin-top:10px;flex-wrap:wrap';
      $('.brand').appendChild(rank);
    }
    const gr = gradeOf(s.rating || 1000);
    const nx = nextGrade(s.rating || 1000);
    rank.innerHTML = '<span style="background:' + gr.color + '22;border:1px solid ' + gr.color + '66;color:' + gr.color +
      ';font-weight:900;font-size:12px;padding:4px 9px;border-radius:8px">' + gr.name + '</span>' +
      '<span style="font-size:11px;color:#9fb3ab">레이팅 <b style="color:#eef7f2">' + Math.round(s.rating || 1000) + '</b></span>' +
      (nx ? '<span style="font-size:10.5px;color:#6d827a">' + nx.name + '까지 ' + Math.max(0, Math.round(nx.min - (s.rating || 1000))) + '</span>' : '<span style="font-size:10.5px;color:#f2c14e">최고 급수</span>');

    const recEl = $('#diff-rec');
    if (recEl) recEl.remove();
    const hint = el('div', '', '추천 상대 <b>' + DIFF[rec].name + '</b> · 자유롭게 아무 난이도나 고를 수 있어요');
    hint.id = 'diff-rec';
    hint.style.cssText = 'font-size:10px;color:#7f948c;margin-top:7px';
    $('#diff-group').after(hint);

    // AI 스타일 칩
    const wrap = $('#style-group');
    if (wrap) {
      wrap.innerHTML = '';
      Object.values(AI_STYLES).forEach((st) => {
        const b = el('button', 'style-chip' + ((save.settings.style || 'attacker') === st.key ? ' active' : ''));
        b.innerHTML = '<span class="sc-emoji">' + st.emoji + '</span><b>' + st.name + '</b><small>' + st.tag + '</small>';
        b.addEventListener('click', () => {
          save.settings.style = st.key; persist(); this.refreshMenu(); this.game.sfx.ui();
        });
        wrap.appendChild(b);
      });
      const desc = $('#style-desc');
      if (desc) desc.textContent = AI_STYLES[save.settings.style || 'attacker'].desc;
    }

    $('#record-line').textContent = '전적 ' + s.record.wins + '승 ' + s.record.losses + '패 · 최장 랠리 ' + (s.record.bestRally || 0) + '타';
    this._renderStatPanel($('[data-stat-panel]'));
    const shopBtn = $('#shop-open');
    if (shopBtn) shopBtn.querySelector('.ms-coin').textContent = save.coins.toLocaleString() + ' 코인';
    const rk = $('#menu-racket-name');
    if (rk) rk.textContent = racketSpecText(racket());
  }

  _renderStatPanel(root) {
    if (!root) return;
    const s = save;
    root.innerHTML = '';
    const head = el('div', 'sp-head');
    head.innerHTML = '<span class="t">스탯 육성 · 코인으로 강화</span><span class="sp-coin">🪙 ' + s.coins.toLocaleString() + '</span>';
    root.appendChild(head);
    ['stamina', 'speed', 'power'].forEach((k) => {
      const info = STAT_INFO[k];
      const lv = s.stats[k] || STAT.BASE;
      const cost = statCost(lv);
      const row = el('div', 'stat-row');
      row.dataset.stat = k;
      row.innerHTML = '<div class="stat-name">' + info.name + '<small>' + info.sub + '</small></div>' +
        '<div class="stat-bar"><i style="width:' + Math.round((lv / STAT.MAX) * 100) + '%"></i></div>' +
        '<button class="stat-plus"' + (lv >= STAT.MAX || s.coins < cost ? ' disabled' : '') + '>+' +
        (lv >= STAT.MAX ? '<span class="cost">MAX</span>' : '<span class="cost">' + cost + '</span>') + '</button>';
      row.querySelector('.stat-plus').addEventListener('click', () => {
        const r = upgradeStat(k);
        if (r.ok) { this.game.sfx.buy(); toast(info.name + ' ' + r.level + '  (-' + r.cost + ' 코인)'); }
        else if (r.reason === 'coin') toast('코인이 부족해요 (' + r.cost + ' 필요)');
        this._renderStatPanel(root);
        this._syncCoins();
      });
      root.appendChild(row);
    });
    const foot = el('div', 'sp-foot');
    foot.innerHTML = '<span class="sp-note">' + STAT_INFO.stamina.desc + '<br/>' + STAT_INFO.speed.desc + '<br/>' + STAT_INFO.power.desc + '</span>';
    const rs = el('button', 'sp-reset', '재분배');
    rs.addEventListener('click', () => {
      const back = refundStats();
      toast(back ? '스탯을 되돌렸어요 (+' + back + ' 코인)' : '되돌릴 스탯이 없어요');
      this._renderStatPanel(root);
      this._syncCoins();
      this.game.onStatsChanged();
    });
    foot.appendChild(rs);
    root.appendChild(foot);
  }

  _syncCoins() {
    const c = $('.sp-coin');
    if (c) c.textContent = '🪙 ' + save.coins.toLocaleString();
    const sc = $('.shop-coins');
    if (sc) sc.textContent = '🪙 ' + save.coins.toLocaleString();
    const shopBtn = $('#shop-open');
    if (shopBtn) shopBtn.querySelector('.ms-coin').textContent = save.coins.toLocaleString() + ' 코인';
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
    const dots = (n, total) => {
      let s = '';
      for (let i = 0; i < 2; i++) s += '<i class="' + (i < n ? 'on' : '') + '"></i>';
      return s;
    };
    $('#me-sets').innerHTML = dots(m.sets.me);
    $('#ai-sets').innerHTML = dots(m.sets.ai);
    $('#serve-me').classList.toggle('on', m.server === 'me');
    $('#serve-ai').classList.toggle('on', m.server === 'ai');
    $('#diff-label').textContent = DIFF[save.settings.diff].short + ' · ' + AI_STYLES[save.settings.style || 'attacker'].tag;
  }
  setRally(n) { const e = $('#rally-count'); if (e) e.textContent = n; }

  setStamina(frac, val) {
    const f = $('#stamina-fill');
    if (!f) return;
    f.style.width = Math.max(0, Math.min(1, frac)) * 100 + '%';
    $('#stamina-num').textContent = Math.round(val);
    $('#stamina-fill').parentElement.classList.toggle('low', frac < 0.3);
  }

  setChips(f) {
    $('#chip-sta').textContent = save.stats.stamina;
    $('#chip-spd').textContent = save.stats.speed;
    $('#chip-pow').textContent = save.stats.power;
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
    $('#res-kicker').textContent = data.win ? 'MATCH WON' : 'MATCH LOST';
    $('#res-title').textContent = data.win ? '승리!' : '패배';
    $('#res-title').style.color = data.win ? '#d6ff4f' : '#ff8b8b';
    $('#res-sets').textContent = data.sets.map((s) => s.me + ' : ' + s.ai).join('   /   ') + '   ·   vs ' + data.opponent;
    $('#res-xp').textContent = '+' + data.coins + ' 코인';
    const rk = $('#res-rank');
    if (rk) {
      rk.innerHTML = '급수 <b style="color:' + data.grade.color + '">' + data.grade.name + '</b> ' +
        '<span style="color:' + (data.ratingDelta >= 0 ? '#8fe36a' : '#ff8b8b') + '">(' + (data.ratingDelta >= 0 ? '+' : '') + data.ratingDelta + ')</span>';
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
    const order = [['preset', '프리셋'], ['body', '바디'], ['frame', '프레임'], ['string', '거트'], ['grip', '그립'], ['stencil', '스텐실'], ['charm', '참'], ['effect', '효과'], ['import', '셔틀릭스 스킨']];
    order.forEach(([k, label]) => {
      const b = el('button', 'shop-tab' + (k === this.shopTab ? ' active' : ''), label);
      b.dataset.tab = k;
      b.addEventListener('click', () => { this.shopTab = k; this._renderShop(); });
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
    if (this.shopTab === 'preset') {
      const wrap = el('div', 'shop-presets');
      PRESETS.forEach((p) => {
        const b = el('button', 'preset-btn');
        const cv = document.createElement('canvas');
        cv.width = 120; cv.height = 60;
        b.appendChild(cv);
        b.appendChild(document.createTextNode(p.name));
        requestAnimationFrame(() => { cv.style.width = '100%'; cv.style.height = '40px'; drawRacket(cv, p.c, { tilt: -0.12, icon: true }); });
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

  _bodyCard(b) {
    const card = el('div', 'shop-item' + (owns('body', b.id) ? ' owned' : '') + (save.racket.body === b.id ? ' equipped' : ''));
    const cv = document.createElement('canvas');
    card.appendChild(cv);
    requestAnimationFrame(() => drawRacket(cv, Object.assign({}, racket(), { body: b.id }), { tilt: -0.12, icon: true }));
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
  if (slot === 'frame' || slot === 'string' || slot === 'grip') {
    drawRacket(cv, rk, { tilt: -0.12, icon: true });
    return;
  }
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = cv.clientWidth || 140, h = cv.clientHeight || 54;
  cv.width = w * dpr; cv.height = h * dpr;
  const g = cv.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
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
  if (slot === 'stencil') {
    const rk2 = Object.assign({}, racket(), { stencil: id, frame: 'matte', string: '#0e1a16' });
    drawRacket(cv, rk2, { tilt: -0.12, icon: true });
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
