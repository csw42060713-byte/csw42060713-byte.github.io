/* ============================================================
 * net.js — Supabase Realtime(Broadcast · Presence) 위의 1:1 대전 통로
 *   · 별도 백엔드 없이 Supabase Realtime(Broadcast·Presence) 시그널링 채널로 붙습니다.
 *   · Phoenix 채널 프로토콜(vsn=1.0.0)을 직접 말하는 경량 클라이언트 —
 *     외부 번들 없이 anon(publishable) 키만으로 붙습니다.
 * ============================================================ */

export const RT = {
  url: 'wss://mwgpakntlollndfluwgg.supabase.co/realtime/v1/websocket',
  key: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im13Z3Bha250bG9sbG5kZmx1d2dnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTUxNDkzOTQsImV4cCI6MjExMDcyNTM5NH0.D-6wZ4JRLlm98vwqePz-e_FJdBzlugzmgHZEaQAB-Og',
  hb: 25000,      // heartbeat 주기
  joinTimeout: 9000,
  delay: 0,       // QA용 수신 지연(ms) — ?netlag=80 으로만 켜집니다
};

try {
  const nl = Number(new URLSearchParams(location.search).get('netlag'));
  if (isFinite(nl) && nl > 0) RT.delay = Math.min(400, nl);
} catch (e) { /* 무시 */ }

/* 헷갈리는 글자(0·O·1·I·L)를 뺀 5자리 방 코드 */
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

export function newRoomCode(len) {
  const n = len || 5;
  let s = '';
  const buf = new Uint8Array(n);
  if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(buf);
  else for (let i = 0; i < n; i++) buf[i] = Math.floor(Math.random() * 256);
  for (let i = 0; i < n; i++) s += CODE_CHARS[buf[i] % CODE_CHARS.length];
  return s;
}

export function normalizeCode(v) {
  return String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
}

export function newClientId() {
  const buf = new Uint8Array(8);
  if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(buf);
  else for (let i = 0; i < 8; i++) buf[i] = Math.floor(Math.random() * 256);
  return Array.from(buf).map((b) => b.toString(16).padStart(2, '0')).join('');
}

/* ---------------- 연결 상태 문구 ---------------- */
export const NET_STATUS_TEXT = {
  idle: '대기',
  connecting: '서버에 연결하는 중…',
  joined: '연결됨',
  reconnecting: '연결이 끊겨 다시 붙는 중…',
  error: '서버에 연결하지 못했어요',
  closed: '연결이 닫혔어요',
};

/**
 * NetRoom — 방 하나를 담당합니다.
 *  on.status(state, detail)
 *  on.peer(payload)      상대 접속/정보 갱신 (presence 또는 hello)
 *  on.peerGone()         상대가 나감
 *  on.msg(name, data)    브로드캐스트 메시지
 *  on.rejoined()         재접속 후 다시 join 완료
 */
export class NetRoom {
  constructor(opts) {
    opts = opts || {};
    this.code = opts.code;
    this.host = !!opts.host;
    this.id = opts.id || newClientId();
    this.topic = 'realtime:smash-' + this.code;
    this.cb = opts.on || {};
    this.status = 'idle';
    this.peer = null;              // { id, nick, racket, ready, host }
    this.peers = [];               // v1.28.83 — 같은 채널의 모든 참가자(닉네임 중복 실시간 확인용)
    this._peerMap = Object.create(null);
    this._peersSig = '';
    this.peerCount = 0;
    this.rtt = null;
    this._ref = 0;
    this._ws = null;
    this._joined = false;
    this._closedByUser = false;
    this._try = 0;
    this._timers = [];
    this._lastMsgAt = 0;
    this._me = opts.me || { nick: '', racket: null };
    this._hb = null;
  }

  /* ------------ 연결 ------------ */
  connect() {
    this._closedByUser = false;
    this._open();
  }

  _emit(name, a, b) {
    const f = this.cb[name];
    if (typeof f === 'function') { try { f(a, b); } catch (e) { console.error(e); } }
  }

  _setStatus(s, detail) {
    if (this.status === s) return;
    this.status = s;
    this._emit('status', s, detail);
  }

  _open() {
    if (this._ws) { try { this._ws.onclose = null; this._ws.close(); } catch (e) { /* 무시 */ } }
    this._setStatus(this._joined ? 'reconnecting' : 'connecting');
    let ws;
    try {
      ws = new WebSocket(RT.url + '?apikey=' + encodeURIComponent(RT.key) + '&vsn=1.0.0');
    } catch (e) {
      this._setStatus('error', 'websocket-open');
      return;
    }
    this._ws = ws;
    this._joined = false;
    const joinRef = this._joinRef = this._nextRef();
    let joinTimer = setTimeout(() => {
      if (!this._joined) { try { ws.close(); } catch (e) { /* 무시 */ } }
    }, RT.joinTimeout);

    ws.onopen = () => {
      this._sendRaw({
        topic: this.topic, event: 'phx_join', ref: joinRef, join_ref: joinRef,
        payload: {
          config: {
            broadcast: { self: true, ack: false },
            presence: { key: this.id },
            postgres_changes: [],
            private: false,
          },
          access_token: RT.key,
        },
      });
      this._startHeartbeat();
    };

    ws.onmessage = (ev) => {
      let m;
      try { m = JSON.parse(ev.data); } catch (e) { return; }
      this._handle(m);
    };

    ws.onerror = () => { /* onclose 가 뒤따릅니다 */ };

    ws.onclose = (ev) => {
      clearTimeout(joinTimer);
      this._stopHeartbeat();
      this._joined = false;
      if (this._closedByUser) { this._setStatus('closed'); return; }
      this._retryLater(ev && ev.code);
    };
  }

  _retryLater(code) {
    this._try += 1;
    if (this._try > 14) {
      this._setStatus('error', 'retry-exhausted:' + (code || ''));
      return;
    }
    this._setStatus('reconnecting');
    const wait = Math.min(8000, 700 * Math.pow(1.55, Math.min(8, this._try - 1)));
    this._later(() => { if (!this._closedByUser) this._open(); }, wait);
  }

  _later(fn, ms) {
    const t = setTimeout(() => {
      this._timers = this._timers.filter((x) => x !== t);
      if (!this._closedByUser) fn();
    }, ms);
    this._timers.push(t);
    return t;
  }

  _nextRef() { this._ref += 1; return String(this._ref); }

  _sendRaw(obj) {
    if (!this._ws || this._ws.readyState !== 1) return false;
    try { this._ws.send(JSON.stringify(obj)); return true; } catch (e) { return false; }
  }

  _startHeartbeat() {
    this._stopHeartbeat();
    this._hb = setInterval(() => {
      this._sendRaw({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: this._nextRef(), join_ref: null });
    }, RT.hb);
  }
  _stopHeartbeat() {
    if (this._hb) { clearInterval(this._hb); this._hb = null; }
  }

  /* ------------ 수신 처리 ------------ */
  _handle(m) {
    const ev = m.event;
    if (ev === 'phx_reply') {
      const st = m.payload && m.payload.status;
      if (st === 'ok' && m.ref === this._joinRef && !this._joined) {
        this._joined = true;
        this._try = 0;
        this._setStatus('joined');
        this._trackPresence();
        this._emit(this._everJoined ? 'rejoined' : 'ready');
        this._everJoined = true;
      } else if (st === 'error') {
        this._setStatus('error', (m.payload && m.payload.response && m.payload.response.reason) || 'join-error');
      }
      return;
    }
    if (ev === 'presence_state') {
      this._readPresence(m.payload || {}, false);
      return;
    }
    if (ev === 'presence_diff') {
      this._readPresence(m.payload || {}, true);
      return;
    }
    if (ev === 'broadcast') {
      const p = m.payload || {};
      this._onMessage(p.event, p.payload || {});
      return;
    }
    if (ev === 'system') {
      const p = m.payload || {};
      if (p.status === 'error') this._emit('syserr', p.message || 'error');
      return;
    }
    if (ev === 'phx_close' || ev === 'phx_error') {
      this._joined = false;
      if (!this._closedByUser && this._ws) { try { this._ws.close(); } catch (e) { /* 무시 */ } }
    }
  }

  _trackPresence(force) {
    const now = Date.now();
    if (!force && this._trackedAt && now - this._trackedAt < 1400) return;   // 프레즌스 rate limit 회피
    this._trackedAt = now;
    this._sendRaw({
      topic: this.topic, event: 'presence', ref: this._nextRef(), join_ref: this._joinRef,
      payload: {
        type: 'presence', event: 'track',
        payload: { id: this.id, nick: this._me.nick || '', host: this.host ? 1 : 0, racket: this._me.racket || null },
      },
    });
  }

  _readPresence(payload, diff) {
    const seen = Object.create(null);
    const map = this._peerMap || (this._peerMap = Object.create(null));
    const add = (key, metas) => {
      if (key === this.id) return;
      const meta = (metas && metas[0]) || {};
      const p = { key, nick: String(meta.nick || '').slice(0, 12), host: !!meta.host, racket: meta.racket || null };
      seen[key] = p; map[key] = p;
    };
    if (diff) {
      Object.keys(payload.joins || {}).forEach((k) => add(k, payload.joins[k].metas));
      Object.keys(payload.leaves || {}).forEach((k) => { if (k !== this.id) { delete map[k]; this._peerLeft(k); } });
      const keys = Object.keys(seen);
      if (keys.length) this._onPeerMeta(seen[keys[0]]);
      this._emitPeers();
      return;
    }
    Object.keys(map).forEach((k) => { delete map[k]; });
    Object.keys(payload || {}).forEach((k) => add(k, payload[k].metas));
    const keys = Object.keys(seen);
    this.peerCount = keys.length;
    if (keys.length) this._onPeerMeta(seen[keys[0]]);
    else if (this._peerSeen) this._peerLeft();
    this._emitPeers();
  }

  /* v1.28.83 — 참가자 목록 변경 시 on.peers(list) 알림 (닉네임 중복 확인용) */
  _emitPeers() {
    const map = this._peerMap || {};
    const list = Object.keys(map).map((k) => map[k]);
    const sig = list.map((p) => p.key + ':' + p.nick + ':' + (p.host ? 1 : 0)).join(',');
    if (sig === this._peersSig) return;
    this._peersSig = sig;
    this.peers = list;
    this._emit('peers', list);
  }

  _onPeerMeta(meta) {
    if (!this.peer || this.peer.id !== meta.key) {
      this.peer = { id: meta.key, nick: meta.nick, host: meta.host, ready: false, racket: meta.racket || null };
      this._peerSeen = true;
      this._emit('peer', this.peer);
    } else {
      let changed = false;
      if (meta.nick && meta.nick !== this.peer.nick) { this.peer.nick = meta.nick; changed = true; }
      /* v1.22 — 프레즌스 메타에는 라켓이 실리지만, 예전 클라이언트/순서 차이로 비어 있을 수
       *  있습니다. 이미 hello 로 받은 라켓을 지우지 않습니다(대기실 상대 라켓이 사라지던 원인). */
      if (meta.racket && (!this.peer.racket || JSON.stringify(meta.racket) !== JSON.stringify(this.peer.racket))) {
        this.peer.racket = meta.racket; changed = true;
      }
      if (changed) this._emit('peer', this.peer);
    }
  }

  _peerLeft(k) {
    if (k && this.peer && this.peer.id !== k) return;
    if (!this.peer || !this._peerSeen) return;
    this._peerSeen = false;
    this.peer = null;
    this._emit('peerGone');
  }

  _onMessage(name, data) {
    if (!name) return;
    this._lastMsgAt = Date.now();
    if (data && data.id && data.id === this.id) return;   // self broadcast 무시
    /* QA용 지연 시뮬레이션 (?netlag=80) — 실제 LTE·해외 지연처럼 수신을 늦춥니다.
     *  평소 게임 흐름에는 영향이 없습니다(파라미터가 없으면 0). */
    const lag = RT.delay;
    if (lag > 0) {
      const jitter = Math.random() * Math.min(18, lag * 0.3);
      setTimeout(() => this._emit('msg', name, data || {}), lag + jitter);
      return;
    }
    this._emit('msg', name, data || {});
  }

  /* ------------ 송신 ------------ */
  send(name, data, opts) {
    if (!this._joined) return false;
    const payload = Object.assign({ id: this.id }, data || {});
    const o = opts || {};
    if (o.noref) {
      return this._sendRaw({
        topic: this.topic, event: 'broadcast', ref: null, join_ref: this._joinRef,
        payload: { type: 'broadcast', event: name, payload },
      });
    }
    return this._sendRaw({
      topic: this.topic, event: 'broadcast', ref: null, join_ref: this._joinRef,
      payload: { type: 'broadcast', event: name, payload },
    });
  }

  announce(nick, racket, extra) {
    this._me = { nick: nick || '', racket: racket || null };
    this.send('hello', Object.assign({ nick: this._me.nick, racket: this._me.racket, host: this.host ? 1 : 0 }, extra || {}));
    /* v1.28.83 — 닉네임을 바꿔 알릴 때 프레즌스 메타도 즉시 갱신(상대의 실시간 닉 중복 대조가 옛 닉을 보지 않게) */
    if (this._joined) this._trackPresence(true);
  }

  /* 방 코드가 살아 있는지(상대가 붙어 있는지) 확인용 */
  isJoined() { return !!this._joined; }

  /* v1.24 — 화면 복귀·네트워크 복구 시 즉시 다시 붙기 (재시도 횟수도 초기화) */
  reconnectNow() {
    if (this._closedByUser) return;
    if (this._joined) return;
    this._try = 0;
    this._timers.forEach(clearTimeout);
    this._timers = [];
    this._open();
  }

  close(quiet) {
    if (!quiet) { try { this.send('bye', {}); } catch (e) { /* 무시 */ } }
    this._closedByUser = true;
    this._stopHeartbeat();
    this._timers.forEach(clearTimeout);
    this._timers = [];
    if (this._ws) {
      try { this._ws.onclose = null; this._ws.close(); } catch (e) { /* 무시 */ }
      this._ws = null;
    }
    this._joined = false;
    this._setStatus('closed');
  }
}
