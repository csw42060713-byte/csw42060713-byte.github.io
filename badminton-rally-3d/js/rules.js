/* ============================================================
 * rules.js — 21점 랠리 포인트(3판 2선승) / 11점 간단 시합
 *  듀스 · 30점(11점 모드는 15점) 캡 · 홀/짝 서비스 코트 교대
 * ============================================================ */
export class Match {
  constructor(mode, single) {
    this.mode = mode === 11 ? 11 : 21;
    this.single = !!single;   // 도장깨기: 단판
    this.cap = this.mode === 11 ? 15 : 30;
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
  }

  get target() { return this.mode; }

  /** 서브 코트 부호: +1 오른쪽, -1 왼쪽 (서버 기준, 점수 짝수=오른쪽) */
  serveCourtSign(who) {
    const s = who === 'me' ? this.points.me : this.points.ai;
    const side = s % 2 === 0 ? 1 : -1;
    return who === 'me' ? side : -side;
  }
  /** 서브가 들어가야 하는 상대 코트 부호 (대각선) */
  serveTargetSign() {
    return -this.serveCourtSign(this.server);
  }

  wouldWinSet(who, plus) {
    const p = plus == null ? 1 : plus;
    const me = this.points.me + (who === 'me' ? p : 0);
    const ai = this.points.ai + (who === 'ai' ? p : 0);
    const hi = Math.max(me, ai), lo = Math.min(me, ai);
    return hi >= this.cap || (hi >= this.target && hi - lo >= 2);
  }

  status(who) {
    if (this.ended) return null;
    if (!this.wouldWinSet(who)) return null;
    return this.sets[who] === 1 ? 'match' : 'set';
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
    const setWinner = me > ai ? 'me' : 'ai';
    this.sets[setWinner] += 1;
    const summary = { setIndex: this.setIndex, me: this.points.me, ai: this.points.ai, winner: setWinner };
    this.setHistory.push(summary);
    this.lastSetSummary = summary;
    const matchEnded = this.sets[setWinner] >= (this.single ? 1 : 2);
    this.setIndex += 1;
    this.points = { me: 0, ai: 0 };
    this.server = setWinner;
    this.intervalDone = false;
    if (matchEnded) {
      this.ended = true;
      this.winner = setWinner;
    }
    return { setEnded: true, setWinner, summary, ended: matchEnded, winner: matchEnded ? setWinner : null };
  }

  _checkInterval() {
    if (this.mode !== 21 || this.intervalDone) return false;
    if (this.points.me >= 11 || this.points.ai >= 11) {
      this.intervalDone = true;
      return true;
    }
    return false;
  }
}
