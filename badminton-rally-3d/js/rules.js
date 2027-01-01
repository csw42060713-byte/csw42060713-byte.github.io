/* ============================================================
 * rules.js — 국제 배드민턴 단식 규정 (v1.28.33 · 11점 1세트)
 *  · 전 경기 11점 랠리 포인트 · 단 1세트 (v1.28.33 — 21점 3판 2선승 제거)
 *  · 10:10 듀스 2점 차 · 14:14 에서 15점 선취 (11점제 캡 15)
 *  · 서버 점수 짝수 = 오른쪽 / 홀수 = 왼쪽 서비스 코트 (서버가 네트를 바라본 기준)
 *  · 서브는 상대의 '대각' 서비스 코트에 떨어져야 함
 *      – 숏서비스라인(네트 1.98m) 안쪽 미달 = 폴트
 *      – 단식 롱서비스라인 = 백바운더리(6.70m) 밖 = 폴트
 *      – 단식 사이드라인(2.59m) 밖 = 폴트 · 센터라인 반대쪽 = 폴트
 *  · 서브 타구 높이 1.15m 이하 · 서버는 숏서비스라인 뒤에서 · 자기 서비스 코트 안에서
 *  · 6점 인터벌 (11점제) · 1세트라 세트 교대·코트 교대 없음
 * ============================================================ */
import { COURT } from './config.js?v=1.29.07';

/* --- 코트 라인 (m, 네트에서의 거리) --- */
export const LINE = {
  SHORT_SERVICE: COURT.SHORT_SERVICE,       // 1.98  숏서비스라인
  SINGLES_LONG: COURT.HALF_L,               // 6.70  단식 롱서비스라인 = 백바운더리
  DOUBLES_LONG: COURT.LONG_SERVICE,         // 5.94  복식 롱서비스라인 (복식용 · 참고)
  SINGLES_SIDE: COURT.SX,                   // 2.59  단식 사이드라인
  DOUBLES_SIDE: COURT.DX,                   // 3.05  복식 사이드라인
  END: COURT.HALF_L,                        // 6.70  엔드라인
};
export const SERVE_HEIGHT_MAX = 1.15;       // 서브 타구 순간 셔틀 전체 높이 상한

export const FAULT_LABEL = {
  short: '숏서비스라인 미달',
  long: '롱서비스라인 아웃',
  wide: '사이드라인 아웃',
  wrongSide: '대각 서비스코트 아님',
  height: '서브 높이(1.15m) 폴트',
  pos: '서브 위치 폴트',
};
export const faultLabel = (c) => FAULT_LABEL[c] || '서브 폴트';

export class Match {
  /* v1.28.33 — 모든 경기(싱글 AI · 1:1 온라인 · 도장깨기 · 훈련) 11점 단 1세트 고정.
   *  호출부 호환을 위해 인자는 받지만 무시합니다. */
  constructor(mode, single) {
    this.mode = 11;
    this.single = true;       // 단 1세트
    this.cap = 15;            // 14:14 → 15점 선취
    this.points = { me: 0, ai: 0 };
    this.sets = { me: 0, ai: 0 };
    this.setIndex = 1;
    this.server = 'me';
    this.serverFirst = 'me';
    this.ended = false;
    this.winner = null;
    this.setHistory = [];
    this.intervalDone = false;
    this.lastSetSummary = null;
    this.courtChangePending = false;   // v1.26 — 코트 교대 안내가 필요한 순간
    this.rules = { serveFaults: 0, doubleHits: 0, netTouches: 0, served: 0, serveIn: 0, boxFaults: {} };
  }

  get target() { return this.mode; }

  /* ---------------- 서브 코트 (짝수 = 오른쪽 · 홀수 = 왼쪽) ----------------
   * 부호 규약: 나는 z<0 에서 +z(네트)를 바라보고, AI는 z>0 에서 -z 를 바라봅니다.
   *  · 내 오른쪽 = 월드 -x / AI의 오른쪽 = 월드 +x
   *  · 서버 점수 짝수 → 오른쪽 서비스 코트, 홀수 → 왼쪽 서비스 코트 */
  serveCourtSign(who) {
    const s = who === 'me' ? this.points.me : this.points.ai;
    const side = s % 2 === 0 ? -1 : 1;         // 짝수 = -1(오른쪽) · 홀수 = +1(왼쪽)
    return who === 'me' ? side : -side;
  }
  /** 서브가 들어가야 하는 '리시버의 대각' 서비스 코트 부호 (월드 x) */
  serveTargetSign() {
    return -this.serveCourtSign(this.server);
  }
  /** 서버가 이번 서브를 넣어야 하는 서비스 박스 (월드 좌표 경계) */
  serveBox(server) {
    const sv = server || this.server;
    const xSign = -this.serveCourtSign(sv);          // 리시버 대각 박스의 x 부호
    const zSign = sv === 'me' ? 1 : -1;              // 리시버가 있는 코트 쪽
    const xA = Math.min(0, xSign * LINE.SINGLES_SIDE);
    const xB = Math.max(0, xSign * LINE.SINGLES_SIDE);
    const zA = Math.min(zSign * LINE.SHORT_SERVICE, zSign * LINE.SINGLES_LONG);
    const zB = Math.max(zSign * LINE.SHORT_SERVICE, zSign * LINE.SINGLES_LONG);
    return { x0: xA, x1: xB, z0: zA, z1: zB, xSign, zSign };
  }

  /** 서브 착지 판정 — 단식 서비스 박스 안이면 null, 밖이면 폴트 코드 */
  serveLandingFault(x, z, server) {
    const sv = server || this.server;
    const zSign = sv === 'me' ? 1 : -1;
    const az = Math.abs(z);
    if (Math.sign(z || zSign) !== zSign) return 'wrongSide';        // 네트를 넘지 않았거나 반대편
    if (az < LINE.SHORT_SERVICE - 0.005) return 'short';            // 숏서비스라인 미달
    if (az > LINE.SINGLES_LONG + 0.005) return 'long';              // 단식 롱서비스라인(백바운더리) 밖
    if (Math.abs(x) > LINE.SINGLES_SIDE + 0.005) return 'wide';     // 단식 사이드라인 밖
    if (Math.sign(x || 1) !== -this.serveCourtSign(sv)) return 'wrongSide';  // 센터라인 반대쪽
    return null;
  }

  /** 서브 동작 자체의 합법성 — 타구 높이 1.15m · 숏서비스라인 뒤 · 자기 서비스 코트 안 */
  serveMotionFault(o) {
    const sv = (o && o.server) || this.server;
    const y = o && o.contactY;
    if (y != null && y > SERVE_HEIGHT_MAX) return 'height';
    const sx = o && o.x, sz = o && o.z;
    if (sx != null && Math.abs(sx) > LINE.SINGLES_SIDE) return 'pos';
    if (sx != null && Math.sign(sx || -1) !== this.serveCourtSign(sv)) return 'pos';
    if (sz != null) {
      const back = sv === 'me' ? -sz : sz;              // 네트에서 서버 쪽으로의 거리
      if (back < LINE.SHORT_SERVICE) return 'pos';      // 숏서비스라인 앞에서 쳤다
      if (back > LINE.SINGLES_LONG) return 'pos';       // 코트 밖
    }
    return null;
  }

  /* ---------------- 점수 ---------------- */
  wouldWinSet(who, plus) {
    const p = plus == null ? 1 : plus;
    const me = this.points.me + (who === 'me' ? p : 0);
    const ai = this.points.ai + (who === 'ai' ? p : 0);
    const hi = Math.max(me, ai), lo = Math.min(me, ai);
    return hi >= this.cap || (hi >= this.target && hi - lo >= 2);
  }

  /* 1세트뿐이라 득점하면 곧바로 경기 종료입니다 */
  status(who) {
    if (this.ended) return null;
    if (!this.wouldWinSet(who)) return null;
    return 'match';
  }

  /** 듀스 · 매치포인트 (HUD 표시용) */
  situation() {
    const me = this.points.me, ai = this.points.ai;
    const hi = Math.max(me, ai), lo = Math.min(me, ai);
    const deuce = hi >= this.target - 1 && hi - lo === 0 && hi < this.cap;
    const lead = me > ai ? 'me' : (ai > me ? 'ai' : null);
    let atPoint = null;
    if (lead && this.wouldWinSet(lead, 1)) atPoint = 'match';
    return { deuce, atPoint, lead, capAt: this.cap, target: this.target, hi, lo };
  }

  addPoint(who) {
    if (this.ended) return { ended: true };
    this.points[who] += 1;
    this.server = who;
    const me = this.points.me, ai = this.points.ai;
    const hi = Math.max(me, ai), lo = Math.min(me, ai);
    const isSetWon = (hi >= this.target && hi - lo >= 2) || hi >= this.cap;
    if (!isSetWon) {
      return { setEnded: false, interval: this._checkInterval() };
    }
    /* 11점 1세트 — 이 득점으로 경기가 끝납니다 */
    const setWinner = me > ai ? 'me' : 'ai';
    this.sets[setWinner] = 1;
    const summary = { setIndex: 1, me: this.points.me, ai: this.points.ai, winner: setWinner };
    this.setHistory.push(summary);
    this.lastSetSummary = summary;
    this.setIndex = 1;
    this.points = { me: 0, ai: 0 };
    this.server = setWinner;
    this.intervalDone = true;
    this.ended = true;
    this.winner = setWinner;
    return { setEnded: true, setWinner, summary, ended: true, winner: setWinner };
  }

  /* v1.28.33 — 11점제 인터벌: 앞선 쪽이 6점에 닿는 첫 순간 한 번 (국제 11점제 6점 인터벌) */
  _checkInterval() {
    if (this.intervalDone) return false;
    if (this.points.me >= 6 || this.points.ai >= 6) {
      this.intervalDone = true;
      return true;
    }
    return false;
  }

  /** 1세트라 코트 교대 없음 (호출부 호환용) */
  takeCourtChange() {
    this.courtChangePending = false;
    return false;
  }
}
