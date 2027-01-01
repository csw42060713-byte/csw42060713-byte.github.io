/* ============================================================
 * online.js — 1:1 온라인 대전 (로비 · 대기실 · 카운트다운 · 연결 관리)
 *   · net.js 의 Supabase Realtime 방 위에서 대전 흐름을 굴립니다.
 *   · 물리·판정은 main.js 가 하고, 여기서는 "누가 언제 무엇을 보낼지"만 다룹니다.
 *
 *   역할(role)  host = 방을 만든 쪽 / guest = 코드로 들어온 쪽
 *   권위(auth)  점수·서브·세트는 host 가 최종 결정하고 guest 가 그대로 따릅니다.
 * ============================================================ */
import { NetRoom, newRoomCode, normalizeCode, newClientId, NET_STATUS_TEXT } from './net.js?v=1.29.10';
import { drawRacket } from './card.js?v=1.29.10';

const $ = (s) => document.querySelector(s);
const clampNum = (v, min, max) => Math.max(min, Math.min(max, v));
const num = (v, def, min, max) => (typeof v === 'number' && isFinite(v) ? clampNum(v, min, max) : def);
const str = (v, n) => String(v == null ? '' : v).slice(0, n || 12);
const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
/* v1.28.91 — 1:1 캐릭터 ID 정규화: 구형('m'/'f')·빈 값 → siwoo/harin 자동 마이그레이션 */
const normAvatar = (v) => { const s = String(v == null ? '' : v).toLowerCase(); if (s === 'harin' || s === 'f') return 'harin'; if (s === 'siwoo' || s === 'm') return 'siwoo'; return ''; };

const POS_HZ = 18;             // v1.28.91 — 위치 브로드캐스트 30→18Hz (55ms) · 보간(lerp)과 함께 60fps 곡선 · 1:1 대역폭/렉 절제
const PEER_BUF_MS = 100;       // v1.28.91 — 보간 기본 지연(18Hz 간격 55ms + 지터 여유)
const PEER_TIMEOUT = 6500;     // 이 시간 동안 상대 신호가 없으면 끊김 안내
const GONE_GRACE = 3200;       // 상대 presence 이탈 → 재접속 기다리는 시간(ms)
const COUNT_STEP = 0.85;       // 카운트다운 한 칸(초)

export class OnlineNet {
  constructor(game) {
    this.game = game;
    this.id = newClientId();
    this.role = null;
    this.state = 'idle';
    this.room = null;
    this.code = '';
    this.peer = null;
    this.ready = { me: false, peer: false };
    this.willing = { me: false, peer: false };
    this.rtt = null;
    this.clockOff = 0;         // v1.24 — 상대 시계 - 내 시계 (ms). 스냅샷 보간의 기준
    this._clockN = 0;
    this.mode = 11;
    this._posAcc = 0;
    this._lastPeerAt = 0;
    this._pingT = 0;
    this._pingAt = 0;
    this._countT = 0;
    /* v1.26.3 — 판 번호. 재대결로 새 판을 시작할 때마다 1씩 올려 'start'·'rematch'에 실어 보냅니다.
     *  상대가 아직 옛 판을 끝내지 못했거나 늦게 도착한 옛 메시지가 새 판을 망가뜨리지 않게 하는 기준값입니다. */
    this._round = 0;
    this._rematchT = null;
    this._banner = null;
    this._invite = null;      // { code, nick, racket } — 초대 링크로 들어온 정보
    this._bound = false;
    this.queue = null;         // v1.28.69 — 20초 트로피 매칭 큐 상태
    this.peerAvatar = '';      // v1.28.91 — 상대 선택 캐릭터 ID('siwoo'|'harin') — hello/start/state 로 주고받음
    this._dom();
    this._bind();
    this._bindQueue();
  }

  /* ---------------- DOM ---------------- */
  _dom() {
    this.el = {
      lobby: $('#online'),
      roomScreen: $('#room'),
      nick: $('#oc-nick'),
      racketCv: $('#oc-racket'),
      racketName: $('#oc-racket-name'),
      netState: $('#oc-netstate'),
      create: $('#oc-create'),
      code: $('#oc-code'),
      join: $('#oc-join'),
      err: $('#oc-err'),
      close: $('#oc-close'),
      roomCode: $('#room-code'),
      copy: $('#room-copy'),
      roomKicker: $('#room-kicker'),
      roomMeta: $('#room-meta'),
      roomTip: $('#room-tip'),
      meCv: $('#rv-me'),
      meName: $('#rv-me-name'),
      meState: $('#rv-me-state'),
      peerSide: $('#rv-peer-side'),
      peerCv: $('#rv-peer'),
      peerName: $('#rv-peer-name'),
      peerState: $('#rv-peer-state'),
      readyBtn: $('#room-ready'),
      leaveBtn: $('#room-leave'),
      count: $('#netcount'),
      countNum: $('#netcount-num'),
      countTxt: $('#netcount-txt'),
      banner: $('#netbanner'),
      bannerTxt: $('#netbanner-txt'),
      bannerBtn: $('#netbanner-btn'),
      resNote: $('#res-online'),
      rematchBtn: $('#rematch-btn'),
      toMenuBtn: $('#to-menu-btn'),
    };
  }

  _bind() {
    if (this._bound) return;
    this._bound = true;
    const B = this.el;
    if (B.nick) {
      /* v1.28.83 — 1:1 로비 닉네임도 프로필 모달과 같은 검증(예약어·이력·금칙어·공백/대소문자 정규화) */
      B.nick.addEventListener('input', () => {
        const n = str(B.nick.value.replace(/[^\w가-힣ㄱ-ㅎㅏ-ㅣ\-_. ]/g, ''), 10);
        if (B.nick.value !== n) B.nick.value = n;
        if (!B.nick.value.trim()) { this._err(''); return; }
        const v = this._validateNick(B.nick.value);
        if (!v.ok) { this._err(v.msg); return; }
        this._err('');
        if (v.value !== this.game.nick()) this.game.setNick(v.value);
      });
      B.nick.addEventListener('blur', () => {
        if (!B.nick.value.trim()) { B.nick.value = this.game.nick(); this._err(''); return; }
        const v = this._validateNick(B.nick.value);
        if (!v.ok) {
          this._err(v.msg);
          B.nick.value = this.game.nick();
          return;
        }
        this._err('');
        if (B.nick.value !== v.value) B.nick.value = v.value;
        this._rememberNick(v.value);
        if (v.value !== this.game.nick()) this.game.setNick(v.value);
      });
    }
    if (B.create) B.create.addEventListener('click', () => { this.game.sfx(); this._create(); });
    if (B.join) B.join.addEventListener('click', () => { this.game.sfx(); this._join(this._normCode()); });
    if (B.code) {
      B.code.addEventListener('input', () => {
        const v = normalizeCode(B.code.value);
        if (B.code.value !== v) B.code.value = v;
        this._err('');
      });
      B.code.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') { e.preventDefault(); this._join(normalizeCode(B.code.value)); }
      });
    }
    if (B.close) B.close.addEventListener('click', () => { this.game.sfx(); this.closeLobby(); });
    if (B.copy) B.copy.addEventListener('click', () => { this.game.sfx(); this._copyInvite(); });
    if (B.readyBtn) B.readyBtn.addEventListener('click', () => { this.game.sfx(); this._toggleReady(); });
    if (B.leaveBtn) B.leaveBtn.addEventListener('click', () => { this.game.sfx(); this.leave('나갔습니다'); });
    document.querySelectorAll('#room-mode .seg2 button').forEach((b) => {
      b.addEventListener('click', () => {
        if (!this.isHost()) { this.game.toast && this.game.toast('경기 방식은 11점 단판으로 고정이에요'); return; }
        this.mode = 11;   // v1.28.33 — 1:1 온라인도 11점 단 1세트
        this._paintMode();
        this.game.sfx();
        if (this.room) this.room.send('mode', { m: 11 });
      });
    });
    if (B.bannerBtn) B.bannerBtn.addEventListener('click', () => { this.game.sfx(); this.game.toMenu(); });
    const open = $('#online-duel-btn');
    if (open) open.addEventListener('click', () => { this.game.sfx(); if (this.game.onboardBlocked && this.game.onboardBlocked()) return; if (this._offlineGuard()) return; this.open(); });    /* v1.28.43 — 오프라인(PWA)에서 1:1 탭 표시: '실시간' ↔ '오프라인' */
    this._paintNetTab();
    window.addEventListener('offline', () => this._paintNetTab());
    /* v1.24 — 폰에서 앱을 내렸다 올리거나 전파가 끊겼다 돌아올 때 스스로 다시 붙습니다 */
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') this.resume();
    });
    window.addEventListener('online', () => { this._paintNetTab(); this.resume(); });
  }

  /* ============================================================
   * v1.28.69 — 20초 트로피 자동 매칭 큐
   *   ① 시합 시작 → 최대 20초 대기열 탐색 (남은 초 표시 · ±150 → ±300 → ±500)
   *   ② '바로 AI와 치기' 버튼 → 즉시 AI 대전 전환 · 20초 만료 → 자동 AI 전환
   *   ③ 기존 NetRoom(WebSocket) 구조 그대로 사용 — 전용 Supabase 미연결이어도
   *      error/closed 상태에서 큐 표시·타이머·AI 전환은 끊김 없이 동작합니다
   * ============================================================ */
  _queueEls() {
    return { box: $('#matchq'), left: $('#mq-left'), range: $('#mq-range'), fill: $('#mq-fill'), note: $('#mq-note'), ai: $('#mq-ai'), cancel: $('#mq-cancel') };
  }
  _bindQueue() {
    const Q = this._queueEls();
    const quick = $('#oc-quick');
    if (quick) quick.addEventListener('click', () => { this.game.sfx(); this.startQueue(); });
    if (Q.ai) Q.ai.addEventListener('click', () => { this.game.sfx(); this.queueToAI('manual'); });
    if (Q.cancel) Q.cancel.addEventListener('click', () => { this.game.sfx(); this.cancelQueue(); });
  }
  /* ---------------- v1.28.83 — 닉네임 중복 방지 보조 ---------------- */
  _normNick(v) {
    const t = String(v == null ? '' : v);
    let n = t;
    try { n = t.normalize('NFC'); } catch (e) { /* 구형 브라우저 */ }
    return n.replace(/\s+/g, '').toLowerCase();
  }
  _myNick() { return String(this.game.nick() || '').trim(); }
  _sameNick(a, b) { const x = this._normNick(a); return !!x && x === this._normNick(b); }
  _validateNick(raw) {
    if (this.game.validateNick) { try { return this.game.validateNick(raw); } catch (e) { /* 무시 */ } }
    const s = str(String(raw == null ? '' : raw).replace(/\s+/g, ' ').trim(), 10);
    return s ? { ok: true, value: s, msg: '' } : { ok: false, value: '', msg: '닉네임을 입력해 주세요' };
  }
  _rememberNick(n) { if (n && this.game.rememberNick) { try { this.game.rememberNick(n); } catch (e) { /* 무시 */ } } }
  _rememberPeerNick(n) { if (n && this.game.rememberPeerNick) { try { this.game.rememberPeerNick(n); } catch (e) { /* 무시 */ } } }
  trophyNow() { try { return Math.max(0, Math.round(this.game.trophy ? this.game.trophy() : 0)); } catch (e) { return 0; } }
  queueRangeFor(t) { return t < 7 ? 150 : (t < 14 ? 300 : 500); }
  startQueue() {
    if (this.state === 'playing' || this.state === 'countdown') return false;
    if (this._offlineGuard()) return false;
    /* v1.28.83 — 대기열 시작 전에도 닉네임 검증(예약어·이력·금칙어)을 통과해야 합니다 */
    if (!this._ensureNick()) return false;
    this._closeRoom(true);
    if (this.el.lobby) this.el.lobby.classList.add('hidden');
    if (this.el.roomScreen) this.el.roomScreen.classList.add('hidden');
    this.state = 'queue';
    this.queue = { t: 0, max: 20, left: 20, range: 150, rangeIdx: 0, ranges: [150, 300, 500], netState: 'idle', tries: 0, trophy: this.trophyNow(), channel: '' };
    const Q = this._queueEls();
    if (Q.box) Q.box.classList.remove('hidden');
    this._paintQueue();
    this._queueTry();
    return true;
  }
  _paintQueue() {
    const q = this.queue; if (!q) return;
    const Q = this._queueEls();
    if (Q.left) Q.left.textContent = String(Math.max(0, Math.ceil(q.max - q.t)));
    if (Q.range) Q.range.textContent = '트로피 범위 ±' + q.range + ' · 내 🏆 ' + q.trophy;
    if (Q.fill) Q.fill.style.width = Math.round(Math.min(1, q.t / q.max) * 100) + '%';
    if (Q.note) Q.note.textContent = (q.netState === 'error' || q.netState === 'closed')
      ? '실시간 서버에 연결하지 못해 닉네임 중복을 확인할 수 없어요 · 20초 후 AI 대전으로 자동 전환됩니다'
      : (q.dup
        ? ('같은 닉네임 ' + q.dup + ' 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요')
        : ((q.netState === 'connecting' || q.netState === 'idle' || q.netState === 'reconnecting')
          ? '닉네임 중복을 확인하는 중… '
          : '') + (q.rangeIdx === 0 ? '±150 트로피 상대를 찾는 중…' : (q.rangeIdx === 1 ? '범위를 넓혀 ±300 상대를 찾는 중…' : '마지막 ±500 범위로 넓혀 찾는 중…')));
  }
  /* v1.28.83 — 대기열 채널 참가자 목록에서 같은 닉네임(대소문자·공백 무시)을 찾으면 매칭을 막습니다 */
  _queuePeers(list) {
    const q = this.queue; if (!q) return;
    const mine = this._normNick(this._myNick());
    let dup = '';
    (list || []).forEach((p) => {
      const nk = str((p && p.nick) || '', 10);
      if (!nk) return;
      this._rememberPeerNick(nk);
      if (mine && this._normNick(nk) === mine) dup = nk;
    });
    if ((q.dup || '') !== dup) { q.dup = dup; this._paintQueue(); }
  }
  recheckNick() {
    if (this.state === 'queue' && this.queue) {
      if (this.room && this.room.peers) this._queuePeers(this.room.peers);
      return;
    }
    if (this.state === 'waiting') this._checkRoomDup();
  }
  _queueTry() {
    const q = this.queue; if (!q) return;
    this._closeRoom(true);
    q.tries = (q.tries || 0) + 1;
    const bucket = Math.min(99, Math.max(0, Math.round(q.trophy / 150)));
    const code = ('QM' + q.rangeIdx + (bucket < 10 ? '0' + bucket : bucket)).slice(0, 5).toUpperCase();
    q.channel = code;
    let room = null;
    try {
      room = new NetRoom({
        code, host: false, id: this.id,
        me: { nick: this.game.nick(), racket: this.game.racketCfg() },
        on: {
          status: (s, d) => { if (this.state === 'queue' && this.queue) { this.queue.netState = s; this._paintQueue(); } else this._onStatus(s, d); },
          ready: () => {
            if (this.state === 'queue' && this.queue) {
              this.queue.netState = 'joined';
              if (this.room) this.room.announce(this.game.nick(), this.game.racketCfg());
            } else this._onChannelReady();
          },
          rejoined: () => this._onRejoined(),
          peers: (list) => { if (this.state === 'queue' && this.queue) this._queuePeers(list); },
          peer: (p) => { if (this.state === 'queue' && this.queue) this._queueMatched(p); else this._onPeer(p); },
          peerGone: () => { if (this.state !== 'queue') this._onPeerGone(); },
          msg: (n, d) => { if (this.state !== 'queue') this._onMsg(n, d); },
          syserr: () => {},
        },
      });
    } catch (e) { q.netState = 'error'; this._paintQueue(); return; }
    this.room = room;
    try { room.connect(); } catch (e) { q.netState = 'error'; }
  }
  _queueMatched(p) {
    const q = this.queue; if (!q) return;
    if (p && p.nick) this._lastNick = str(p.nick, 10);
    if (p && p.nick) this._rememberPeerNick(p.nick);
    /* v1.28.83 — 같은 닉네임 참가자와는 매칭하지 않습니다(둘 다 대기열에 남아 다른 상대를 찾게 됩니다) */
    if (p && this._sameNick(p.nick, this._myNick())) {
      const nk = str(p.nick, 10);
      if (q.dup !== nk) { q.dup = nk; this._paintQueue(); }
      const now = Date.now();
      if (!q.dupToastAt || now - q.dupToastAt > 3500) {
        q.dupToastAt = now;
        if (this.game.toast) this.game.toast('같은 닉네임(' + nk + ')을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요');
      }
      return;
    }
    this.queue = null;
    const Q = this._queueEls(); if (Q.box) Q.box.classList.add('hidden');
    this.state = 'waiting';
    this.role = 'guest';
    this.code = q.channel || '';
    this.peer = { id: p && p.id, nick: str(p && p.nick, 10), racket: (p && p.racket) || null, host: !!(p && p.host), ready: false };
    this._lastPeerAt = Date.now();
    if (this.room) this.room.announce(this.game.nick(), this.game.racketCfg());
    this._enterRoom();
    if (this.game.sfxPeer) this.game.sfxPeer();
    if (this.game.toast) this.game.toast('상대를 찾았어요! ' + (this.peer.nick || '상대') + '님과 1:1 대전');
    this._hello();
  }
  _tickQueue(dt) {
    const q = this.queue; if (!q) return;
    q.t += dt;
    const idx = q.t < 7 ? 0 : (q.t < 14 ? 1 : 2);
    if (idx !== q.rangeIdx) {
      q.rangeIdx = idx;
      q.range = q.ranges[idx];
      this._queueTry();
    }
    this._paintQueue();
    if (q.t >= q.max) this.queueToAI('timeout');
  }
  queueToAI(reason) {
    if (this.state !== 'queue') return false;
    this._closeRoom(true);
    const Q = this._queueEls(); if (Q.box) Q.box.classList.add('hidden');
    const isTimeout = reason === 'timeout';
    this.state = 'idle'; this.queue = null; this.role = null; this.peer = null;
    if (this.game.toast) this.game.toast(isTimeout ? '20초 안에 상대를 찾지 못해 AI 대전으로 시작할게요' : '바로 AI 대전을 시작할게요');
    if (this.game.startAI) this.game.startAI();
    return true;
  }
  cancelQueue() {
    if (this.state !== 'queue') return false;
    this._closeRoom(true);
    this.queue = null; this.state = 'idle';
    const Q = this._queueEls(); if (Q.box) Q.box.classList.add('hidden');
    return true;
  }
  queueState() {
    const q = this.queue;
    const Q = this._queueEls();
    return {
      active: this.state === 'queue' && !!q, state: this.state,
      t: q ? +q.t.toFixed(2) : 0, max: q ? q.max : 20, left: q ? Math.max(0, Math.ceil(q.max - q.t)) : 0,
      range: q ? q.range : 0, rangeIdx: q ? q.rangeIdx : -1, ranges: [150, 300, 500],
      netState: q ? q.netState : null, tries: q ? (q.tries || 0) : 0, channel: q ? q.channel : null,
      overlay: !!(Q.box && !Q.box.classList.contains('hidden')),
      leftText: Q.left ? Q.left.textContent : '', rangeText: Q.range ? Q.range.textContent : '',
      note: Q.note ? Q.note.textContent : '', aiBtn: Q.ai ? Q.ai.textContent : '',
      dup: q ? (q.dup || '') : '', peers: (this.room && this.room.peers) ? this.room.peers.length : 0,
    };
  }

  /* v1.28.43 — 오프라인 상태: 1:1 온라인 대전은 네트워크가 필요하므로 크래시·무한 대기 없이 안내만 합니다 */
  isOffline() { return typeof navigator !== 'undefined' && navigator.onLine === false; }
  _offlineGuard() {
    if (!this.isOffline()) return false;
    /* v1.28.44 — 두 줄 고정(첫 줄 안내 · 둘째 줄 대안) → 320px 에서도 단어 중간 끊김 없이 읽힙니다 */
    if (this.game.toast) this.game.toast('오프라인 상태예요.\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요');
    return true;
  }
  _paintNetTab() {
    const b = $('#online-duel-btn');
    if (!b) return;
    const off = this.isOffline();
    const s = b.querySelector('small');
    if (s) s.textContent = off ? '오프라인' : '실시간';
    b.classList.toggle('is-offline', off);
    b.setAttribute('aria-label', off ? '1:1 온라인 대전 — 오프라인이라 인터넷 연결이 필요해요' : '1:1 온라인 대전');
  }

  /* ---------------- 상태 ---------------- */
  isActive() { return this.state === 'playing' || this.state === 'over' || this.state === 'countdown'; }
  isHost() { return this.role === 'host'; }
  peerNick() { return (this.peer && this.peer.nick) || this._lastNick || '상대'; }
  peerRacket() { return (this.peer && this.peer.racket) || null; }

  /* ---------------- 부팅 (?room= 초대 코드 · ?n= 초대 닉네임) ---------------- */
  boot(opts) {
    opts = opts || {};
    // ?n= · ?r= 은 '초대한 사람'의 정보입니다 — 내 닉네임·라켓은 건드리지 않습니다
    if (opts.nick || opts.racket) this._invite = { nick: str(opts.nick, 10), racket: opts.racket || null };
    if (opts.room) {
      const code = normalizeCode(opts.room);
      if (code.length === 5) {
        this._pendingCode = code;
        setTimeout(() => this.open({ code }), 260);
      }
    }
  }

  /* ---------------- 로비 ---------------- */
  open(prefill) {
    if (this.state === 'playing' || this.state === 'countdown') return;
    if (this._offlineGuard()) return;      // v1.28.43 — 오프라인이면 로비 대신 안내 토스트
    this.state = 'lobby';
    const B = this.el;
    if (B.lobby) B.lobby.classList.remove('hidden');
    if (B.roomScreen) B.roomScreen.classList.add('hidden');
    if (B.nick) B.nick.value = this.game.nick();
    if (B.racketName) B.racketName.textContent = this.game.racketLabel();
    if (B.racketCv) drawRacket(B.racketCv, this.game.racketCfg(), { icon: true, w: 56, h: 68 });
    this._err('');
    this._netLine('idle', NET_STATUS_TEXT.idle);
    if (B.code) B.code.value = prefill && prefill.code ? normalizeCode(prefill.code) : (B.code.value || '');
    const want = prefill && prefill.code ? normalizeCode(prefill.code) : '';
    if (want && want.length === 5) setTimeout(() => this._join(want), 40);
  }

  closeLobby() {
    this.game.sfx();
    this._closeRoom(true);
    this.state = 'idle';
    if (this.el.lobby) this.el.lobby.classList.add('hidden');
    if (this.el.err) this.el.err.textContent = '';
  }

  _normCode() { return normalizeCode(this.el.code ? this.el.code.value : ''); }

  /* 닉네임이 비어 있으면 '선수NN' 으로 자동 생성 (입력은 언제든 바꿀 수 있음)
   *  v1.28.83 — 시작 전에 로비 입력값을 한 번 더 검증(예약어·이력·금칙어)하고 통과한 값만 저장 */
  _ensureNick() {
    const B = this.el;
    let n = (B && B.nick ? String(B.nick.value || '') : '').trim();
    if (!n) n = this._myNick();
    if (!n) {
      /* v1.29.10 — EN 모드에서는 영문 자동 닉네임(PlayerNN)으로 생성 */
      const pfx = (window.I18N && window.I18N.getLang && window.I18N.getLang() === 'en') ? 'Player' : '선수';
      for (let i = 0; i < 12; i++) {
        const cand = pfx + (10 + Math.floor(Math.random() * 90));
        const cv = this._validateNick(cand);
        if (cv.ok) { n = cv.value; break; }
      }
      if (!n) n = pfx + (10 + Math.floor(Math.random() * 90));
      if (B && B.nick) B.nick.value = n;
    }
    const v = this._validateNick(n);
    if (!v.ok) {
      this._err(v.msg);
      if (B && B.nick) { try { B.nick.focus(); } catch (e) { /* 무시 */ } }
      return false;
    }
    if (v.value !== this.game.nick()) this.game.setNick(v.value);
    if (B && B.nick && B.nick.value !== v.value) B.nick.value = v.value;
    this._rememberNick(v.value);
    this._err('');
    return true;
  }

  _err(msg) { if (this.el.err) this.el.err.textContent = msg || ''; }

  _netLine(kind, text) {
    const e = this.el.netState;
    if (!e) return;
    e.className = 'net-state' + (kind === 'on' ? ' on' : kind === 'wait' ? ' wait' : kind === 'bad' ? ' bad' : '');
    const s = e.querySelector('span');
    if (s) s.textContent = text;
  }

  /* ---------------- 방 만들기 / 입장 ---------------- */
  _create() {
    if (this.state === 'connecting') return;
    if (!this._ensureNick()) return;
    const code = newRoomCode(5);
    this._connectRoom(code, true);
  }

  _join(code) {
    if (this.state === 'connecting') return;
    if (!code || code.length !== 5) { this._err('5자리 방 코드를 입력해 주세요'); return; }
    if (!this._ensureNick()) return;
    this._connectRoom(code, false);
  }

  _connectRoom(code, host) {
    this._closeRoom(true);
    this.code = code;
    this.role = host ? 'host' : 'guest';
    this.state = 'connecting';
    this.peer = null;
    this._lastNick = '';
    this.ready = { me: false, peer: false };
    this.willing = { me: false, peer: false };
    this._netLine('wait', host ? '방을 여는 중…' : '방에 들어가는 중…');
    this._err('');

    const room = new NetRoom({
      code, host, id: this.id,
      me: { nick: this.game.nick(), racket: this.game.racketCfg() },
      on: {
        status: (s, detail) => this._onStatus(s, detail),
        ready: () => this._onChannelReady(),
        rejoined: () => this._onRejoined(),
        peers: (list) => this._onRoomPeers(list),
        peer: (p) => this._onPeer(p),
        peerGone: () => this._onPeerGone(),
        msg: (name, data) => this._onMsg(name, data),
        syserr: (m) => { if (this.state !== 'playing') this._err('서버: ' + str(m, 60)); },
      },
    });
    this.room = room;
    room.connect();
    // 연결이 오래 걸리면 안내
    this._connectWatch = setTimeout(() => {
      if (this.state === 'connecting') {
        this._netLine('bad', '서버 응답이 없어요 · 다시 시도해 주세요');
        this.state = 'lobby';
      }
    }, 12000);
  }

  _onStatus(s, detail) {
    if (s === 'joined') {
      this._netLine('on', '연결됨 · 대기실 준비');
    } else if (s === 'connecting' || s === 'reconnecting') {
      if (this.state === 'waiting' || this.state === 'playing') this._bannerOn('연결이 불안정해요 · 다시 붙는 중…', false);
      this._netLine('wait', NET_STATUS_TEXT[s] || '연결 중…');
    } else if (s === 'error') {
      this._err('서버에 연결하지 못했어요. 잠시 후 다시 시도해 주세요.');
      this._netLine('bad', NET_STATUS_TEXT.error);
      if (this.state === 'connecting') this.state = 'lobby';
      else if (this.state === 'waiting') this._bannerOn('서버 연결이 끊겼어요', true);
    }
  }

  _onChannelReady() {
    if (this.room) this.room.announce(this.game.nick(), this.game.racketCfg());
    if (this.state === 'connecting') { this.state = 'waiting'; this._enterRoom(); }
  }

  _onRejoined() {
    // 재접속 후 — 상대에게 내 정보를 다시 알리고, 방장은 경기 상태를 다시 보냅니다
    if (this.room) this.room.announce(this.game.nick(), this.game.racketCfg(), { back: 1 });
    if (this.state === 'playing' && this.isHost() && this.game.sendFullState) this.game.sendFullState('rejoin');
    if (this.state === 'playing') this._bannerOff();
  }

  _closeRoom(silent) {
    clearTimeout(this._connectWatch);
    if (this.room) { try { this.room.close(silent); } catch (e) { /* 무시 */ } }
    this.room = null;
    this._dupNick = '';
    this._roomPeers = [];
  }

  /* ---------------- 대기실 ---------------- */
  _enterRoom() {
    const B = this.el;
    if (B.lobby) B.lobby.classList.add('hidden');
    if (B.roomScreen) B.roomScreen.classList.remove('hidden');
    if (B.roomCode) B.roomCode.textContent = this.code;
    if (B.roomKicker) B.roomKicker.textContent = this.isHost() ? '대기실 · 방장' : '대기실 · 초대받음';
    if (B.meName) B.meName.textContent = this.game.nick() || '나';
    if (B.meCv) drawRacket(B.meCv, this.game.racketCfg(), { icon: true, w: 56, h: 68 });
    if (B.meState) { B.meState.textContent = '준비 전'; B.meState.className = 'rv-state'; }
    if (B.readyBtn) { B.readyBtn.disabled = !this.peer; B.readyBtn.textContent = '준비 완료'; }
    this._paintPeer();
    this._paintMode();
    this._roomMeta();
    this._updateReadyUI();
    if (this._invite && this._invite.racket && !this.peer) {
      // 초대 링크에 실려 온 라켓을 미리 보여 줍니다
      if (B.peerCv) drawRacket(B.peerCv, this._invite.racket, { icon: true, w: 56, h: 68 });
      if (B.peerName) B.peerName.textContent = this._invite.nick || '초대한 친구';
      if (B.peerState) { B.peerState.textContent = '접속 중…'; B.peerState.className = 'rv-state'; }
    }
    this._checkRoomDup();
  }

  /* ---------------- v1.28.83 — 대기실 실시간 닉네임 중복 확인 ---------------- */
  _onRoomPeers(list) {
    this._roomPeers = list || [];
    (this._roomPeers || []).forEach((p) => { if (p && p.nick) this._rememberPeerNick(str(p.nick, 10)); });
    if (this.state === 'waiting') this._checkRoomDup();
  }
  _roomDupNick() {
    const mine = this._normNick(this._myNick());
    if (!mine) return '';
    const p = this.peer;
    if (p && p.nick && this._normNick(p.nick) === mine) return str(p.nick, 10);
    /* 프레즌스 목록은 hello 보다 늦을 수 있어 — 현재 상대(peer.id)는 hello 의 최신 닉을 믿습니다 */
    const pid = p ? p.id : null;
    const list = this._roomPeers || [];
    for (let i = 0; i < list.length; i++) {
      const it = list[i];
      if (!it) continue;
      if (pid && it.key === pid) continue;
      const nk = str(it.nick || '', 10);
      if (nk && this._normNick(nk) === mine) return nk;
    }
    return '';
  }
  _checkRoomDup() {
    if (this.state !== 'waiting') return false;
    const B = this.el;
    const dup = this._roomDupNick();
    this._dupNick = dup;
    if (dup) {
      this.ready.me = false;
      if (B.readyBtn) B.readyBtn.disabled = true;
      if (B.roomTip) {
        B.roomTip.className = 'room-tip warn';
        B.roomTip.innerHTML = '상대와 닉네임이 같아요(' + esc(dup) + '). 한쪽이 프로필에서 닉네임을 바꿔야 시작할 수 있어요.';
      }
      this._err('상대와 닉네임이 같아 시작할 수 없어요 · 닉네임을 바꿔 주세요');
      this._updateReadyUI();
      return true;
    }
    if (this.peer) {
      if (B.readyBtn) B.readyBtn.disabled = false;
      if (B.roomTip) {
        B.roomTip.className = 'room-tip';
        B.roomTip.innerHTML = '두 사람 모두 <b>준비 완료</b>를 누르면 3·2·1 후 시작합니다.';
      }
      if (this._dupNick) this._err('');
    }
    return false;
  }

  _paintPeer() {
    const B = this.el;
    const p = this.peer;
    if (!B.peerCv) return;
    if (!p) {
      B.peerCv.getContext('2d').clearRect(0, 0, B.peerCv.width, B.peerCv.height);
      B.peerCv.style.opacity = '.35';
      if (B.peerName) B.peerName.textContent = '기다리는 중…';
      if (B.peerState) { B.peerState.textContent = '상대 입장을 기다립니다'; B.peerState.className = 'rv-state'; }
      if (B.peerSide) B.peerSide.classList.add('empty');
      return;
    }
    B.peerCv.style.opacity = '1';
    if (B.peerSide) B.peerSide.classList.remove('empty');
    if (B.peerName) B.peerName.textContent = p.nick || '상대';
    if (p.racket) drawRacket(B.peerCv, p.racket, { icon: true, w: 56, h: 68 });
    if (B.peerState) {
      B.peerState.textContent = p.ready ? '준비 완료' : '준비 전';
      B.peerState.className = 'rv-state' + (p.ready ? ' ready' : '');
    }
  }

  _paintMode() {
    const box = document.querySelector('#room-mode');
    if (!box) return;
    box.classList.toggle('peer-mode', !this.isHost());
    box.querySelectorAll('.seg2 button').forEach((b) => {
      b.classList.toggle('on', Number(b.dataset.m) === this.mode);
    });
  }

  _roomMeta() {
    const B = this.el;
    if (!B.roomMeta) return;
    const bits = [];
    bits.push(this.isHost() ? '방장' : '게스트');
    if (this.rtt != null) bits.push('핑 ' + Math.round(this.rtt) + 'ms');
    if (this.peer) bits.push(this.peer.nick || '상대');
    const txt = bits.join(' · ');
    if (B.roomMeta.textContent !== txt) B.roomMeta.textContent = txt;
  }

  _onPeer(p) {
    const wasPeer = !!this.peer;
    if (p && p.nick) this._lastNick = str(p.nick, 10);
    this.peer = {
      id: p.id, nick: str(p.nick, 10), racket: p.racket || (this.peer && this.peer.racket) || null,
      host: !!p.host, ready: this.ready.peer,
    };
    this._lastPeerAt = Date.now();
    if (this.state === 'waiting') {
      this._paintPeer();
      this._roomMeta();
      if (this.el.readyBtn) this.el.readyBtn.disabled = false;
      if (this.el.roomTip) {
        this.el.roomTip.className = 'room-tip';
        this.el.roomTip.innerHTML = '두 사람 모두 <b>준비 완료</b>를 누르면 3·2·1 후 시작합니다.';
      }
      if (p && p.nick) this._rememberPeerNick(str(p.nick, 10));
      this._checkRoomDup();
      if (!wasPeer) this.game.sfxPeer && this.game.sfxPeer();
      // 게스트는 접속 사실을 알립니다(방장이 응답)
      if (!this.isHost() && !this._helloAt) this._hello();
    } else if (this.state === 'playing' || this.state === 'over') {
      this._peerBack();
      this._bannerOff();
    }
  }

  _onPeerGone() {
    const goneNick = this.peerNick();
    this.peer = null;
    this.ready.peer = false;
    this.willing.peer = false;
    this._dupNick = '';
    if (this.state === 'waiting') {
      this._paintPeer();
      this._roomMeta();
      if (this.el.readyBtn) { this.el.readyBtn.disabled = true; this.el.readyBtn.textContent = '준비 완료'; }
      this.ready.me = false;
      if (this.el.meState) { this.el.meState.textContent = '준비 전'; this.el.meState.className = 'rv-state'; }
      if (this.el.roomTip) {
        this.el.roomTip.className = 'room-tip warn';
        this.el.roomTip.innerHTML = '상대가 나갔어요. 코드를 다시 보내거나 새 방을 만들어 주세요.';
      }
      this._roomMeta();
    } else if (this.state === 'playing' || this.state === 'countdown' || this.state === 'over') {
      /* v1.24 — 모바일에서 화면을 내렸다 올리거나 잠깐 전파가 끊기면 presence가 잠깐
       *  이탈합니다. 예전엔 곧바로 기권승 처리되어 억울하게 끝났습니다.
       *  3.2초 기다렸다가, 정말 돌아오지 않을 때만 기권으로 정리합니다. */
      this._bannerOn(goneNick + ' 님과 연결이 끊겼어요 · 다시 붙는 중…', true);
      clearTimeout(this._goneT);
      this._goneT = setTimeout(() => {
        if (this.peer) return;
        if (this.state !== 'playing' && this.state !== 'countdown') return;
        this._bannerOn(goneNick + ' 님이 나갔어요', true);
        this.game.peerLeftMatch && this.game.peerLeftMatch();
      }, GONE_GRACE);
    }
  }

  /* 상대가 다시 붙었을 때 — 기권 타이머를 취소합니다 */
  _peerBack() {
    if (this._goneT) { clearTimeout(this._goneT); this._goneT = null; }
    if (this.state === 'playing') this._bannerOff();
    if (this.game.peerBack) this.game.peerBack();
  }

  /* 앱이 다시 화면에 올라왔을 때 — 끊긴 연결을 즉시 되살립니다 */
  resume() {
    if (!this.room) return;
    if (this.state === 'idle' || this.state === 'lobby') return;
    if (!this.room.isJoined()) {
      if (this.state === 'playing' || this.state === 'waiting') this._bannerOn('연결을 다시 붙이는 중…', false);
      this.room.reconnectNow();
    } else if (this.state === 'playing') {
      this.room.announce(this.game.nick(), this.game.racketCfg(), { back: 1 });
      this._pingAt = 0;
    }
  }

  /* v1.28.91 — 내/상대 캐릭터 ID */
  _myAvatar() { const a = normAvatar(this.game && this.game.avatarId ? this.game.avatarId() : ''); return a || 'siwoo'; }
  _defaultPeerAvatar() { return this._myAvatar() === 'siwoo' ? 'harin' : 'siwoo'; }
  _notePeerAvatar(v) {
    const a = normAvatar(v);
    if (!a) return;
    const changed = a !== this.peerAvatar;
    this.peerAvatar = a;
    if (changed && this.game && this.game.setPeerAvatar) { try { this.game.setPeerAvatar(a); } catch (e) { /* 무시 */ } }
  }
  _hello() {
    this._helloAt = Date.now();
    if (this.room) this.room.send('hello', { nick: this.game.nick(), racket: this.game.racketCfg(), host: this.isHost() ? 1 : 0, av: this._myAvatar() });
  }

  _toggleReady() {
    if (!this.peer) return;
    if (this._checkRoomDup()) {
      if (this.game.toast) this.game.toast('상대와 닉네임이 같아 준비할 수 없어요 · 닉네임을 바꿔 주세요');
      return;
    }
    this.ready.me = !this.ready.me;
    if (this.room) this.room.send('ready', { r: this.ready.me ? 1 : 0, nick: this.game.nick(), av: this._myAvatar() });
    this._updateReadyUI();
    if (this.isHost()) this._maybeStart();
  }

  _updateReadyUI() {
    const B = this.el;
    if (B.meState) {
      B.meState.textContent = this.ready.me ? '준비 완료' : '준비 전';
      B.meState.className = 'rv-state' + (this.ready.me ? ' ready' : '');
    }
    if (B.readyBtn) {
      B.readyBtn.textContent = this.ready.me ? '준비 취소' : '준비 완료';
      B.readyBtn.classList.toggle('ghost-btn', this.ready.me);
      B.readyBtn.classList.toggle('primary-btn', !this.ready.me);
      B.readyBtn.classList.toggle('small', true);
    }
    this._roomMeta();
  }

  _maybeStart() {
    if (!this.isHost()) return;
    if (!this.peer || !this.ready.me || !this.ready.peer) return;
    if (this._checkRoomDup()) return;
    if (this._started) return;
    this._started = true;
    this._round = Math.max(1, this._round || 0);
    setTimeout(() => {
      if (!this.room) return;
      this._beginCountdown(1);
      this._sendStart();
    }, 320);
  }

  /* start 는 브로드캐스트가 드물게 유실될 수 있어, 게스트 확인(started)이 올 때까지 재전송합니다 */
  _sendStart() {
    if (!this.isHost() || !this.room) return;
    clearInterval(this._startRetry);
    let n = 0;
    const fire = () => {
      if (!this.room || this._peerStarted) return;
      this.room.send('start', { mode: 11, firstServer: 1, nick: this.game.nick(), round: this._round, av: this._myAvatar() });
      n += 1;
      if (n >= 4) clearInterval(this._startRetry);
    };
    this._peerStarted = false;
    fire();
    this._startRetry = setInterval(fire, 2600);
  }

  /* ---------------- 카운트다운 ---------------- */
  _ackStart() {
    if (this.room) this.room.send('started', { round: this._round });
  }

  /* v1.26.3 — 상대가 새 판을 시작했는데 내 화면은 아직 옛 판이 돌고 있을 때,
   *  옛 판을 접고 새 판 카운트다운으로 넘어갑니다(예전엔 그냥 확인만 하고 멈춰 서로 다른 판을 하고 있었음). */
  _abortRoundForRestart() {
    this.state = 'over';
    this._started = false;
    this.willing = { me: false, peer: false };
    this._stopRematchRetry();
    if (this._goneT) { clearTimeout(this._goneT); this._goneT = null; }
    this._bannerOff();
    this._noteInResult('');
    if (this.game.abandonRound) this.game.abandonRound();
    this._rematchHint(false);
  }

  /* v1.26.3 — 재대결 요청 재전송. 한 번 보낸 브로드캐스트가 유실되거나 상대가 아직 결과 화면을
   *  띄우지 못해 요청을 놓치면 아무도 다음 판을 시작하지 못했습니다. 상대가 응답할 때까지 다시 보냅니다. */
  _sendRematch() {
    if (this.room) this.room.send('rematch', { r: this._round });
    this._stopRematchRetry();
    let n = 0;
    const round = this._round;
    this._rematchT = setInterval(() => {
      n += 1;
      if (n > 6 || this.state !== 'over' || this._round !== round || !this.willing.me) {
        this._stopRematchRetry();
        return;
      }
      if (this.room) this.room.send('rematch', { r: this._round });
    }, 1300);
  }

  _stopRematchRetry() {
    if (this._rematchT) { clearInterval(this._rematchT); this._rematchT = null; }
  }

  _beginCountdown(serverFirst) {
    if (this.state === 'countdown' || this.state === 'playing') return;
    this.state = 'countdown';
    clearTimeout(this._connectWatch);
    /* v1.28.91 — 1:1 진입 전 상대 VRM·코트 셰이더 사전 웜업(카운트다운 2.5초 동안 로드) */
    try { if (this.game.onlinePrewarm) this.game.onlinePrewarm(this.peerAvatar || this._defaultPeerAvatar()); } catch (e) { /* 무시 */ }
    const B = this.el;
    if (B.roomScreen) B.roomScreen.classList.add('hidden');
    this._countStep = 3;
    this._countT = 0;
    this._serverFirst = serverFirst;
    if (B.count) B.count.classList.remove('hidden', 'go');
    this._paintCount();
    this.game.sfxCount && this.game.sfxCount();
  }

  _paintCount() {
    const B = this.el;
    if (!B.count) return;
    if (B.countNum) B.countNum.textContent = String(this._countStep);
    if (B.countTxt) B.countTxt.textContent = this._countStep === 1 ? '준비' : (this.isHost() ? '방장' : '도전자');
    // 애니메이션 재시작
    if (B.countNum) { B.countNum.style.animation = 'none'; void B.countNum.offsetWidth; B.countNum.style.animation = ''; }
  }

  _tickCountdown(dt) {
    this._cdN = (this._cdN || 0) + 1;
    this._countT += dt;
    if (this._countT < COUNT_STEP) return;
    this._countT = 0;
    this._countStep -= 1;
    if (this._countStep > 0) { this._paintCount(); this.game.sfxCount && this.game.sfxCount(); return; }
    // GO
    const B = this.el;
    if (B.count) { B.count.classList.add('go'); if (B.countNum) B.countNum.textContent = '시작!'; if (B.countTxt) B.countTxt.textContent = ''; }
    this.game.sfxGo && this.game.sfxGo();
    setTimeout(() => { if (B.count) B.count.classList.add('hidden'); }, 620);
    this._launchMatch();
  }

  _launchMatch() {
    if (this.state === 'playing') return;
    this.state = 'playing';
    this._posAcc = 0;
    this._lastPeerAt = Date.now();
    this._pingAt = Date.now();
    this._seenRally = 0;
    this._ackStart();
    // firstServer 는 방장 기준(1 = 방장이 서브). 게스트는 반대로 읽습니다.
    const hostServes = this._serverFirst === 1;
    this.game.startOnline({
      role: this.role,
      mode: 11,
      firstServer: (this.isHost() ? hostServes : !hostServes) ? 'me' : 'ai',
      peer: { nick: this.peerNick(), racket: this.peerRacket(), avatar: this.peerAvatar || this._defaultPeerAvatar() },
    });
    try { if (this.game.setPeerAvatar) this.game.setPeerAvatar(this.peerAvatar || this._defaultPeerAvatar()); } catch (e) { /* 무시 */ }
    if (this.game.hudOnline) this.game.hudOnline(true);
  }

  /* ---------------- 수신 ---------------- */
  _onMsg(name, data) {
    if (!data) data = {};
    this._lastPeerAt = Date.now();
    switch (name) {
      case 'hello': {
        this.peer = {
          id: data.id, nick: str(data.nick, 10), racket: data.racket || null, host: !!data.host,
          ready: this.ready.peer || false, avatar: normAvatar(data.av) || this.peerAvatar || '',
        };
        this._notePeerAvatar(data.av);
        this._peerBack();
        if (this.state === 'waiting') {
          this._paintPeer(); this._roomMeta();
          if (data.nick) this._rememberPeerNick(str(data.nick, 10));
          this._checkRoomDup();
          if (this.el.readyBtn) this.el.readyBtn.disabled = !!this._dupNick;
        }
        // 방장만 응답 (무한 핑퐁 방지)
        if (this.isHost() && !data.back) {
          const now = Date.now();
          if (!this._replyAt || now - this._replyAt > 900) {
            this._replyAt = now;
            if (this.room) this.room.send('hello', { nick: this.game.nick(), racket: this.game.racketCfg(), host: 1, back: 1 });
          }
        }
        break;
      }
      case 'mode': {
        this.mode = 11;   // v1.28.33 — 11점 단판 고정 (이전 클라이언트가 21을 보내도 무시)
        if (!this.isHost()) this._paintMode();
        break;
      }
      case 'ready': {
        this.ready.peer = !!data.r;
        if (data.av) this._notePeerAvatar(data.av);
        if (data.nick) this.peer = Object.assign({}, this.peer || {}, { id: data.id, nick: str(data.nick, 10) });
        if (this.state === 'waiting') { this._paintPeer(); this._roomMeta(); }
        if (this.isHost()) this._maybeStart();
        break;
      }
      case 'start': {
        this.mode = 11;   // v1.28.33 — 11점 단 1세트 고정
        if (this.isHost()) break;
        this._notePeerAvatar(data.av);
        if (this._sameNick(this.peer && this.peer.nick, this._myNick())) break;   // v1.28.83 — 같은 닉이면 시작하지 않음
        const round = num(data.round, 0, 0, 1e9);
        // 옛 판의 start(늦게 도착)는 무시합니다
        if (round && this._round && round < this._round) break;
        const sameRound = !round || round === this._round;
        if (this.state === 'countdown' || (this.state === 'playing' && sameRound)) { this._ackStart(); break; }
        // 새 판인데 내 쪽은 아직 옛 판 중 — 옛 판을 접고 새 카운트다운으로 넘어갑니다
        if (this.state === 'playing') this._abortRoundForRestart();
        this._round = round || Math.max(1, (this._round || 0) + 1);
        if (this.state === 'waiting' || this.state === 'over' || this.state === 'idle') {
          this._beginCountdown(data.firstServer === 1 ? 1 : 0);
        }
        this._ackStart();
        break;
      }
      case 'started': {
        const r = num(data.round, 0, 0, 1e9);
        if (r && this._round && r !== this._round) break;   // 옛 판의 확인은 새 판 재전송을 멈추지 않습니다
        this._peerStarted = true;
        clearInterval(this._startRetry);
        break;
      }
      case 'pos': {
        if (this.state !== 'playing') return;
        this._peerPosAt = Date.now();
        this.game.peerPos && this.game.peerPos({
          t: num(data.t, 0, 1, 9e15),
          x: num(data.x, 0, -6, 6),
          z: num(data.z, -2.6, -8, 1),
          yaw: num(data.y, 0, -4, 4),
          mv: num(data.m, 0, 0, 9),
          st: num(data.s, 0, 0, 1),
          jp: num(data.j, 0, 0, 1),
          sh: num(data.h, 0, 0, 1),
          /* v1.26.0 — 서브 준비 중 '셔틀을 든 손' 표시(hold)를 그대로 넘깁니다.
           *  v1.25.1까지는 data.h 를 sh 로만 넘겨 applyPeerPos 의 hold 가 항상 false 였고,
           *  원격 아바타가 1:1에서 서브 자세를 취하지 못했습니다. */
          hold: !!num(data.h, 0, 0, 1),
          /* v1.20 — 자세 상태(수비·사이드·슬라이딩) */
          df: num(data.df, 0, 0, 1),
          sdf: num(data.sd, 0, 0, 1),
          sdfd: num(data.dd, 0, -1, 1) | 0,
          /* v1.28.69 — 1바이트 수비 자세(우선) · 없으면 위 df/sd/dd(0) 사용 */
          dp: (typeof data.dp === 'number' && isFinite(data.dp)) ? (data.dp | 0) : null,
          sl: num(data.sl, 0, 0, 1) | 0,
          sll: num(data.sl2, 0, -1, 1) | 0,
        });
        break;
      }
      case 'swing': {
        if (this.state !== 'playing') return;
        this.game.peerSwing && this.game.peerSwing(str(data.k, 12));
        break;
      }
      case 'hit': {
        if (this.state !== 'playing') return;
        const s = Array.isArray(data.sh) ? data.sh : null;
        if (!s || s.length < 6) return;
        const sh = {
          x: num(s[0], 0, -9, 9), y: num(s[1], 0.2, 0, 12), z: num(s[2], 0, -8, 8),
          vx: num(s[3], 0, -120, 120), vy: num(s[4], 0, -120, 120), vz: num(s[5], 0, -120, 120),
        };
        this.game.peerHit && this.game.peerHit({
          sh,
          kind: str(data.k, 12),
          q: data.q === 'perfect' || data.q === 'good' || data.q === 'late' ? data.q : 'good',
          rally: num(data.r, 1, 0, 999),
          serve: !!data.sv,
          targetSign: data.ts === -1 ? -1 : 1,
          /* v1.24 — 상대가 친 시각(상대 시계). 도착 지연만큼 셔틀을 미리 굴리는 데 씁니다 */
          t: num(data.t, 0, 1, 9e15),
          /* v1.28 — 불꽃스매시 등 스킬이 실린 타구 표시 */
          fx: str(data.fx, 8),
        });
        this._seenRally = num(data.r, this._seenRally, 0, 999);
        break;
      }
      case 'skill': {
        /* v1.28 — 액티브 스킬 시전(cast) → 발동(active) 동기화
         * ※ 방 id 와 겹치지 않게 스킬 id 는 sid 로 싣습니다 (self broadcast 필터가 id 를 씁니다) */
        if (this.state !== 'playing') return;
        this.game.peerSkill && this.game.peerSkill({
          n: num(data.n, 0, 0, 1e9) | 0,
          id: str(data.sid, 16),
          lv: num(data.lv, 1, 1, 5) | 0,
          phase: data.ph === 'active' ? 'active' : 'cast',
          cast: num(data.cs, 0.5, 0.1, 2),
          dur: num(data.dur, 1, 0.2, 15),
        });
        break;
      }
      case 'land': {
        // 게스트가 "공이 떨어졌다"고 알려 오면 방장이 판정합니다
        if (this.isHost() && this.state === 'playing') this._onPeerLand(data);
        break;
      }
      /* v1.28.70 — 🎭 감정표현 · 🏆 승리 세리머니 동기화 (이전 버전 호환: 모르는 메시지는 default 에서 무시하듯,
       *  구버전 클라이언트는 이 이벤트를 그냥 버리고 새 클라이언트는 상대 모션을 재생합니다) */
      case 'em': {
        this.game.peerEmote && this.game.peerEmote({ id: str(data.e, 24) });
        break;
      }
      case 'vc': {
        this.game.peerVictory && this.game.peerVictory({ id: str(data.c, 24) });
        break;
      }
      case 'point': {
        if (this.isHost()) return;
        this._lastPoint = data; this._ptCount = (this._ptCount || 0) + 1;
        this.game.applyPeerPoint && this.game.applyPeerPoint(data);
        break;
      }
      case 'state': {
        if (this.isHost()) return;
        if (data.av) this._notePeerAvatar(data.av);
        this.game.applyPeerState && this.game.applyPeerState(data);
        break;
      }
      case 'rematch': {
        const round = num(data.r, 0, 0, 1e9);
        if (this.state === 'countdown' || this.state === 'playing') {
          /* v1.26.3 — 이미 다음 판이 진행 중인데 상대가 또 재대결을 누른 경우 = 상대가 'start'를
           *  받지 못했을 가능성이 큽니다. 방장은 같은 판의 start 를 다시 알려 줍니다. */
          if (this.isHost() && round && this._round && round <= this._round) this._sendStart();
          break;
        }
        if (round && this._round && round < this._round) break;          // 지난 판의 요청
        this.willing.peer = true;
        if (this.isHost() && this.willing.me) this._restart();
        else this._showRematchNote();
        break;
      }
      case 'rematch-no': {
        this.willing.peer = false;
        this._noteInResult('상대가 재대결을 거절했어요. 메뉴로 돌아갑니다.');
        break;
      }
      case 'bye': {
        this._onPeerGone();
        break;
      }
      case 'p': {
        if (this.room) this.room.send('q', { t: data.t, n: Date.now() });
        break;
      }
      case 'q': {
        const t = num(data.t, 0, 0, 9e15);
        if (t) {
          const now = Date.now();
          this.rtt = Math.max(0, now - t);
          /* v1.24 — 상대 시계와의 차이(오프셋). 스냅샷 t를 내 시계로 옮길 때 씁니다.
           *  가장 짧은 지연(최소 왕복) 표본을 믿고, 천천히 따라가며 흔들림을 줄입니다. */
          const off = num(data.n, 0, 0, 9e15) + this.rtt / 2 - now;
          if (this._clockN < 3) { this.clockOff = off; this._clockN += 1; }
          else this.clockOff += (off - this.clockOff) * 0.08;
          if (this.game.onClock) this.game.onClock(this.clockOff, this.rtt);
        }
        break;
      }
      default: break;
    }
  }

  _onPeerLand(data) {
    // 방장은 자기 시뮬레이션으로 판정합니다. 이미 판정이 끝났으면 무시.
    if (this.game.phase && this.game.phase() !== 'rally') return;
    /* v1.24 — v1.23까지는 시각만 적어 두고 아무도 읽지 않아, 두 화면의 공 상태가
     *  어긋날 때 방장 랠리가 끝나지 않았습니다. 이제 게스트가 본 착지점을 방장 판정에 넘깁니다. */
    this.game.peerLand && this.game.peerLand({
      x: num(data.x, 0, -8, 8), z: num(data.z, 0, -8, 8), net: !!data.n, at: Date.now(),
    });
  }

  /* ---------------- 송신 ---------------- */
  sendPos(snap) {
    if (!this.room || this.state !== 'playing') return;
    /* v1.28.69 — 수비 자세(defendT)/사이드 수비(sideDef)를 1바이트로 압축: dp = df(0~9) + sd(0~9)×10 + dir(0..2)×100
     *  (dir 0=-1 · 1=0 · 2=+1) — 이전 버전 호환: 필드가 없으면 0 으로 읽습니다 */
    const dfB = Math.max(0, Math.min(9, Math.round(num(snap.df, 0, 0, 1) * 9)));
    const sdB = Math.max(0, Math.min(9, Math.round(num(snap.sdf, 0, 0, 1) * 9)));
    const dirB = (snap.sdfd | 0) < 0 ? 0 : ((snap.sdfd | 0) > 0 ? 2 : 1);
    this.room.send('pos', {
      t: Date.now(),
      x: +snap.x.toFixed(3), z: +snap.z.toFixed(3), y: +snap.yaw.toFixed(2),
      m: +snap.mv.toFixed(2), s: +snap.st.toFixed(2), j: +snap.jp.toFixed(2), h: snap.hold ? 1 : 0,
      /* v1.20 — 상대 아바타 자세(수비·사이드·슬라이딩) */
      df: +num(snap.df, 0, 0, 1).toFixed(2),
      sd: +num(snap.sdf, 0, 0, 1).toFixed(2),
      dd: num(snap.sdfd, 0, -1, 1) | 0,
      dp: dfB + sdB * 10 + dirB * 100,
      sl: snap.sl ? 1 : 0,
      sl2: num(snap.sll, 0, -1, 1) | 0,
    }, { noref: true });
  }

  sendSwing(kind) {
    if (!this.room || this.state !== 'playing') return;
    this.room.send('swing', { k: kind }, { noref: true });
  }

  sendHit(p) {
    if (!this.room || this.state !== 'playing') return;
    const s = p.sh;
    this.room.send('hit', {
      sh: [+s.x.toFixed(3), +s.y.toFixed(3), +s.z.toFixed(3), +s.vx.toFixed(2), +s.vy.toFixed(2), +s.vz.toFixed(2)],
      k: p.kind, q: p.q, r: p.rally, sv: p.serve ? 1 : 0, ts: p.targetSign === -1 ? -1 : 1,
      fx: p.fx || '',
      t: Date.now(),
    }, { noref: true });
  }

  /* v1.28 — 액티브 스킬 시전/발동 패킷 (스킬 id 는 방 id 와 겹치지 않게 sid) */
  sendSkill(p) {
    if (!this.room || this.state !== 'playing') return;
    this.room.send('skill', {
      n: p.n | 0, sid: str(p.id, 16), lv: num(p.lv, 1, 1, 5) | 0,
      ph: p.phase === 'active' ? 'active' : 'cast',
      cs: +num(p.cast, 0.5, 0.1, 2).toFixed(2),
      dur: +num(p.dur, 1, 0.2, 15).toFixed(2),
    }, { noref: true });
  }

  /* v1.28.70 — 🎭 감정표현 · 🏆 승리 세리머니 패킷 (최소 필드: e / c) */
  sendEmote(id) {
    if (!this.room || this.state !== 'playing') return;
    this.room.send('em', { e: str(id, 24) }, { noref: true });
  }
  sendVictory(id) {
    if (!this.room || this.state !== 'playing') return;
    this.room.send('vc', { c: str(id, 24) }, { noref: true });
  }

  sendLand(info) {
    if (!this.room || this.state !== 'playing') return;
    this.room.send('land', { x: +num(info.x, 0, -8, 8).toFixed(2), z: +num(info.z, 0, -8, 8).toFixed(2), n: info.net ? 1 : 0, r: info.rally }, { noref: true });
  }

  sendPoint(payload) {
    if (!this.room || !this.isHost()) return;
    this.room.send('point', payload);
  }

  sendState(payload) {
    if (!this.room || !this.isHost()) return;
    this.room.send('state', payload);
  }

  /* ---------------- 재대결 ---------------- */
  requestRematch() {
    this.willing.me = true;
    this._showRematchNote();
    if (this.isHost() && this.willing.peer) { this._restart(); return; }
    this._sendRematch();
  }

  _showRematchNote() {
    if (this.willing.me && this.willing.peer) { this._noteInResult('재대결 성사! 곧 시작합니다…'); this._rematchHint(false); }
    else if (this.willing.me) { this._noteInResult('상대 응답을 기다리는 중…'); this._rematchHint(false); }
    else if (this.willing.peer) {
      this._noteInResult('상대가 재대결을 원해요 · 「다시 한 판」을 누르세요');
      this._rematchHint(true);
    } else { this._noteInResult(''); this._rematchHint(false); }
  }

  /* v1.26.3 — 결과 카드가 스크롤되는 화면에서도 상대의 재대결 요청을 바로 알아볼 수 있게
   *  「다시 한 판」 버튼 문구를 바꿔 줍니다(안내 문구는 카드 아래라 스크롤해야 보였음). */
  _rematchHint(on) {
    const b = this.el.rematchBtn;
    if (!b) return;
    b.textContent = on ? '다시 한 판!' : (this.willing.me ? '기다리는 중…' : '다시 한 판');
    b.classList.toggle('want', !!on);
  }

  _noteInResult(txt) {
    const e = this.el.resNote;
    if (!e) return;
    e.textContent = txt || '';
    e.classList.toggle('show', !!txt);
  }

  _restart() {
    if (this.state === 'countdown' || this.state === 'playing') return;   // 이미 다음 판이 시작됨
    this.willing = { me: false, peer: false };
    this._stopRematchRetry();
    this._rematchHint(false);
    /* v1.26.3 — 판 번호를 올려 새 판을 알립니다 */
    this._round = Math.max(1, (this._round || 0) + 1);
    if (this.el.resNote) { this.el.resNote.textContent = ''; this.el.resNote.classList.remove('show'); }
    this._started = false;
    this.ready = { me: true, peer: true };
    this._beginCountdown(1);
    this._sendStart();
  }

  /* ---------------- 경기 종료 ---------------- */
  matchEnded() {
    if (this.state === 'playing') this.state = 'over';
    this.game.hudOnline && this.game.hudOnline(false);
    this._stopRematchRetry();
    /* v1.26.3 — 상대가 내 결과 화면이 뜨기 전에 이미 재대결을 눌렀다면 그 뜻을 지웁니다.
     *  v1.26.2까지는 여기서 willing.peer를 false로 되돌리고 안내까지 지워, 상대는 응답을
     *  영원히 기다리고 나는 아무 안내도 못 본 채 결과 화면에 멈춰 있었습니다. */
    this.willing.me = false;
    if (this.el.rematchBtn) { this.el.rematchBtn.textContent = '다시 한 판'; this.el.rematchBtn.classList.remove('want'); }
    if (this.el.toMenuBtn) this.el.toMenuBtn.textContent = '메뉴로';
    if (this.willing.peer) this._showRematchNote();
    else this._noteInResult('');
  }

  /* ---------------- 나가기 ---------------- */
  leave(reason) {
    const wasHost = this.isHost();
    clearTimeout(this._goneT);
    clearInterval(this._startRetry);
    this._stopRematchRetry();
    if (this.state === 'queue' || this.queue) {
      this.queue = null;
      const qbox = $('#matchq'); if (qbox) qbox.classList.add('hidden');
    }
    if (this.state === 'playing' || this.state === 'over' || this.state === 'countdown') {
      this.game.hudOnline && this.game.hudOnline(false);
    }
    this._closeRoom(false);
    this.state = 'idle';
    this.role = null;
    this.peer = null;
    this._lastNick = '';
    this.ready = { me: false, peer: false };
    this._started = false;
    this._helloAt = 0;
    if (this.el.lobby) this.el.lobby.classList.add('hidden');
    if (this.el.roomScreen) this.el.roomScreen.classList.add('hidden');
    if (this.el.count) this.el.count.classList.add('hidden');
    if (this.el.resNote) { this.el.resNote.textContent = ''; this.el.resNote.classList.remove('show'); }
    this._bannerOff();
    if (wasHost) this.mode = 11;
    if (reason) this.game.toast && this.game.toast(reason);
  }

  /* ---------------- 배너 ---------------- */
  _bannerOn(txt, showBtn) {
    this._banner = txt;
    const B = this.el;
    if (B.bannerTxt) B.bannerTxt.textContent = txt;
    if (B.banner) B.banner.classList.remove('hidden');
    if (B.bannerBtn) B.bannerBtn.style.display = showBtn ? '' : 'none';
  }

  _bannerOff() {
    this._banner = null;
    if (this.el.banner) this.el.banner.classList.add('hidden');
  }

  /* ---------------- 매 프레임 ---------------- */
  tick(dt, snap) {
    this._tickN = (this._tickN || 0) + 1;
    /* v1.28.69 — 20초 트로피 매칭 큐 */
    if (this.state === 'queue') { this._tickQueue(dt); if (this.state === 'queue') return; }
    if (this.state === 'countdown') this._tickCountdown(dt);
    const nowT = Date.now();
    if ((this.state === 'waiting' || this.state === 'over') && this.room) {
      if (nowT - this._pingAt > 1500) { this._pingAt = nowT; this.room.send('p', { t: nowT }, { noref: true }); }
      if (this.peer && nowT - this._lastPeerAt > PEER_TIMEOUT && !this._banner && this.state === 'waiting') {
        this._bannerOn('상대 응답이 없어요 · 연결을 확인해 주세요', false);
      }
      this._roomMeta();
      return;
    }
    if (this.state !== 'playing') return;
    // 위치 20Hz
    if (snap) {
      this._posAcc += dt;
      const step = 1 / POS_HZ;
      if (this._posAcc >= step) { this._posAcc = this._posAcc % step; this.sendPos(snap); }
    }
    // 핑 (1.5초)
    const now = Date.now();
    /* v1.26.0 — 방장이 2초마다 권위 상태(점수·서브권·세트)를 다시 보냅니다.
     *  브로드캐스트가 드물게 유실/순서 뒤바뀜으로 한두 점이 어긋나도 곧 맞춰집니다. */
    if (this.isHost() && this.game.sendFullState) {
      if (!this._fsAt) this._fsAt = now;
      else if (now - this._fsAt > 2000) { this._fsAt = now; this.game.sendFullState('periodic'); }
    }
    if (now - this._pingAt > 1500 && this.room) {
      this._pingAt = now;
      this.room.send('p', { t: now }, { noref: true });
    }
    // 상대 끊김 감지
    if (this._lastPeerAt && now - this._lastPeerAt > PEER_TIMEOUT && !this._banner) {
      this._bannerOn(this.peerNick() + ' 님의 응답이 없어요 · 연결을 확인해 주세요', true);
    } else if (this._banner && this._lastPeerAt && now - this._lastPeerAt < 2500) {
      this._bannerOff();
    }
    if (this.el.roomMeta && this.state === 'playing') this._roomMetaQuiet();
  }

  _roomMetaQuiet() {
    const B = this.el;
    if (!B.roomMeta) return;
    const txt = (this.rtt != null ? '핑 ' + Math.round(this.rtt) + 'ms' : '핑 측정 중');
    if (B.roomMeta.textContent !== txt) B.roomMeta.textContent = txt;
  }

  /* ---------------- 초대 링크 ---------------- */
  inviteLink() {
    const c = this.game.racketCfg();
    const skin = encodeURIComponent(JSON.stringify({
      body: c.body, frame: c.frame, string: c.string, grip: c.grip,
      stencil: c.stencil, charm: c.charm, effect: c.effect, initial: c.initial || '',
    }));
    const base = location.origin + location.pathname;
    return base + '?room=' + this.code + '&n=' + encodeURIComponent(this.game.nick() || '') + '&c=' + skin;
  }

  _copyInvite() {
    const link = this.inviteLink();
    const done = (ok) => {
      if (this.el.copy) {
        this.el.copy.textContent = ok ? '링크 복사됨!' : '길게 눌러 복사';
        setTimeout(() => { if (this.el.copy) this.el.copy.textContent = '초대 링크 복사'; }, 1800);
      }
      if (ok) this.game.toast && this.game.toast('초대 링크를 복사했어요');
      else this._fallbackCopy(link);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(link).then(() => done(true)).catch(() => done(false));
    } else done(false);
  }

  _fallbackCopy(link) {
    try {
      const ta = document.createElement('textarea');
      ta.value = link;
      ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      if (this.el.copy) this.el.copy.textContent = ok ? '링크 복사됨!' : '코드를 보내 주세요';
      setTimeout(() => { if (this.el.copy) this.el.copy.textContent = '초대 링크 복사'; }, 1800);
      if (ok) this.game.toast && this.game.toast('초대 링크를 복사했어요');
    } catch (e) { /* 무시 */ }
  }

  /* 결과 화면 — 다시 한 판에서 호출 */
  showResultNote() {
    if (this.willing.peer && !this.willing.me) this._noteInResult('상대가 재대결을 원해요 · 「다시 한 판」을 누르세요');
    else if (this.willing.me && !this.willing.peer) this._noteInResult('상대 응답을 기다리는 중…');
    else this._noteInResult('');
  }
}
