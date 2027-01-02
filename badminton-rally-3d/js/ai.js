/* ============================================================
 * ai.js — 상대 선수(3D) + 두뇌 (수비형/공격형/네트형/올라운더)
 *  · 코스를 찌르면 이동 거리가 늘어 늦게 도착 → 빈 코트가 열립니다.
 * ============================================================ */
import * as THREE from 'three';
import { Athlete } from './athlete.js?v=1.29.28';
import { COURT, DIFF } from './config.js?v=1.29.28';

export const AI_STYLES = {
  defender: {
    key: 'defender', name: '철벽 수비형', tag: '수비', emoji: '🛡',
    desc: '하이클리어·드롭으로 코트를 넓게 쓰며 체력을 뺍니다',
    speed: 1.02, reach: 1.03, smash: 0.06, drop: 0.34, drive: 0.14, net: 0.12, clear: 0.62,
    err: 0.82, recovery: 1.05, kit: { shirt: 0x1c4f66, shorts: 0x11161c, accent: 0x7fe8ff, shoe: 0xf2f6f8, hair: 0x2a1e15 },
  },
  attacker: {
    key: 'attacker', name: '화력 공격형', tag: '공격', emoji: '⚡',
    desc: '조금이라도 높게 뜨면 스매시·드라이브로 내리칩니다',
    speed: 1.0, reach: 1.0, smash: 0.55, drop: 0.16, drive: 0.28, net: 0.16, clear: 0.3,
    err: 1.12, recovery: 0.94, kit: { shirt: 0xd92d3a, shorts: 0x15161a, accent: 0xff5a64, shoe: 0xf4f4f2, hair: 0x2b2018 },
  },
  netter: {
    key: 'netter', name: '네트 속공형', tag: '속공', emoji: '🎯',
    desc: '짧은 헤어핀·푸시로 앞쪽을 흔들고 달려듭니다',
    speed: 1.06, reach: 1.04, smash: 0.2, drop: 0.46, drive: 0.16, net: 0.5, clear: 0.2,
    err: 0.95, recovery: 1.0, kit: { shirt: 0x1f8a5c, shorts: 0x0f1a16, accent: 0xd6ff4f, shoe: 0xf4f8f4, hair: 0x1b1510 },
  },
  allround: {
    key: 'allround', name: '올라운더', tag: '체전급', emoji: '🏆',
    desc: '빈 곳을 정확히 찌르는 완성형 — 실력이 받쳐줘야 합니다',
    speed: 1.05, reach: 1.05, smash: 0.36, drop: 0.3, drive: 0.2, net: 0.3, clear: 0.38,
    err: 0.66, recovery: 1.1, kit: { shirt: 0x3b3f8f, shorts: 0x0d1017, accent: 0xe6c14e, hair: 0x100d0b },
  },
};

const BASE_Z = 3.05;

export class Opponent {
  constructor(scene, opts) {
    opts = opts || {};
    this.style = AI_STYLES[opts.style || 'attacker'];
    this.athlete = new Athlete({
      kit: Object.assign({ rival: true }, this.style.kit),
      racket: opts.racket || { body: 'power77', frame: 'matte', string: 'white', grip: 'black', stencil: 'none', charm: 'none', effect: 'none' },
    });
    this.athlete.root.rotation.y = Math.PI;
    this.athlete.root.position.set(0, 0, BASE_Z);
    scene.add(this.athlete.root);
    /* v1.28.19 — 예전에는 상대 선수의 모든 메시(117개)에 castShadow 를 다시 켜서,
     *  Athlete 가 꺼 둔 머리·얼굴·밴드·끈 같은 작은 부품까지 그림자 맵에 그려졌습니다.
     *  이제 Athlete 가 정한 castShadow 를 그대로 씁니다(그림자 드로우콜 절감). */
    this.athlete.root.traverse((o) => { if (o.isMesh) o.receiveShadow = true; });

    /* v1.29.24 — 미사용 AI 필드 정리(동작 변화 0): tx/tz · onFootstep · lastTarget · serveAnim · served · late 삭제 */
    this.x = 0; this.z = BASE_Z;
    this.vx = 0; this.vz = 0;
    this.stamina = 100;
    this.maxStamina = 100;
    /* v1.29.24 — AI 체력 현실화: 예전에는 maxStamina 100 고정 · 회복 5.0/s(내 선수보다 2.2~5.2배 빨리 차서
     *  긴 랠리에서도 거의 지치지 않음). 이제 난이도별 프로필(staminaMax · staminaRegen · staminaDrain)을
     *  setStaminaProfile(diff) 로 받아 쓰고, 회복은 가만히 서 있을 때만 · 스윙/점프/런지/질주는 체력을 확실히 뺏습니다. */
    this.staminaRegen = 1.2;
    this.staminaDrainK = 1;
    this.cutCd = 0;
    this.phase = 'idle';
    this.reactionT = 0;
    this.predicted = null;
    this.swingT = 0;
    this.swinging = false;
    this.hitDone = false;
    this.jump = 0;
    this.crouch = 0;
    this.lunge = 0;
    this.faceYaw = Math.PI;
    this.onHit = null;
    this.onSwingStart = null;
    this.offBalance = 0;
    this.recoverTimer = 0;
    this.advanceT = 0;
    /* v1.28.43 — 유저 구종 습관에 따른 대기 베이스 앞뒤 보정(m: +뒤 · −앞) · 이번 공 기대 반응(0~1) */
    this.habitZ = 0;
    this.lastAntic = 0;
    /* v1.28.46 — 클리어만 반복되는 마라톤 공방 카운터 · 난이도 read(0~1) */
    this.clearStreak = 0;
    this.readK = 0.42;
    /* v1.29.24 — 같은 코너 연속 공격 예측 이동: main.js 가 유저 착지 좌우 연속(streak)을 읽어
     *  read 에 비례한 좌우 선이동(±m)을 넣어 줍니다(초보 ~0.03m · 선수/보스 ~0.15m). */
    this.anticX = 0;
    this.idleSeed = Math.random() * 10;
  }

  setStyle(styleKey) {
    this.style = AI_STYLES[styleKey] || AI_STYLES.attacker;
    if (this.athlete) this.athlete.setKit(this.style.kit);
  }

  setRacket(cfg) { this.athlete.setRacket(cfg); }

  /** v1.29.24 — 난이도별 체력 프로필 적용(매치 시작 때 main.js 가 activeDiff() 로 호출) */
  setStaminaProfile(diff) {
    const d = diff || {};
    this.maxStamina = d.staminaMax != null ? +d.staminaMax : 100;
    this.staminaRegen = d.staminaRegen != null ? +d.staminaRegen : 1.2;
    this.staminaDrainK = d.staminaDrain != null ? +d.staminaDrain : 1;
    this.stamina = this.maxStamina;
    return this;
  }

  /** v1.29.24 — AI 스윙·점프·런지·급방향 전환 체력 소모(내 선수와 같은 상수 × 난이도 drain 배율) */
  spendStamina(base) {
    this.stamina = Math.max(0, this.stamina - base * (this.staminaDrainK || 1));
    return this.stamina;
  }

  reset() {
    this.x = 0; this.z = BASE_Z; this.vx = 0; this.vz = 0;
    this.phase = 'idle'; this.predicted = null; this.swinging = false;
    this.stamina = this.maxStamina;
    this.jump = 0; this.offBalance = 0; this.lunge = 0; this.advanceT = 0; this.cutCd = 0;
    this.habitZ = 0; this.lastAntic = 0;      // v1.28.43 — 새 경기마다 구종 습관 보정 초기화
    this.anticX = 0; this.lastAnticSide = 0;  // v1.29.24 — 새 경기마다 코너 패턴 읽기 초기화
    this.clearStreak = 0; this.attackRisk = 0;  // v1.28.46 — 새 경기마다 연속 클리어 카운터·공격 실패 위험 초기화
    this.willMiss = false; this.skipBall = false;
    this.athlete.root.position.set(this.x, 0, this.z);
    this.athlete.root.rotation.y = Math.PI;
  }

  /** 내가 친 순간 — 예측 지점과 도달 가능 시간을 받아 반응을 시작 */
  onIncoming(landing, flightTime, diff, info) {
    this.predicted = { x: landing.x, z: landing.z, t: flightTime, at: 0 };
    this.dbg = this.dbg || { in: 0, swung: 0, missed: 0, lastGap: 0, lastSpd: 0 };
    /* v1.28 — AI 철벽수비: 이번 공은 놓치지 않고 정확한 착지점으로 달려가 받아냅니다 */
    if (info && info.iron) {
      this.reactionT = diff.reaction * 0.25;
      this.hitDone = false; this.swinging = false; this.phase = 'react';
      this.lastAntic = 0;
      this.willMiss = false; this.skipBall = false; this.recoverTimer = 0;
      this.dbg.in++;
      if (this.athlete) this.athlete.splitStep(1);
      return;
    }
    /* v1.28.43 — 유저 구종 습관을 읽은 기대 반응(antic 0~1): 습관대로 공이 오면 반응이 조금 빠르고
     *  예측 오차도 줄어듭니다(최대 반응 −24% · 오차 −25%). 습관과 다른 공이면 antic=0 → 기존과 동일. */
    const antic = info && info.antic ? Math.max(0, Math.min(1, info.antic)) : 0;
    this.lastAntic = antic;
    /* v1.29.24 — 같은 코너 연속 공격이 이번 공으로 이어지면(anticSide 0~1) 반응이 조금 더 빠릅니다(최대 −5%).
     *  반대 코너로 패턴을 깨면 anticSide=0 → 기존과 동일(치트·위치 순간이동 없음). */
    const anticSide = info && info.anticSide ? Math.max(0, Math.min(1, info.anticSide)) : 0;
    this.lastAnticSide = anticSide;
    this.readK = diff && diff.read != null ? diff.read : 0.42;      // v1.28.46 — 템포 전환 강도를 난이도 read 에 연동
    this.reactionT = diff.reaction * (0.85 + Math.random() * 0.35) * (1 - 0.24 * antic) * (1 - 0.05 * anticSide);
    this.hitDone = false;
    this.swinging = false;
    this.phase = 'react';
    // 판단 오차 — 난이도·피로에 따라 예측이 어긋남
    const errBase = diff.aimErr * this.style.err * (1 + (1 - this.stamina / this.maxStamina) * 1.1) * (1 - 0.25 * antic);
    this.predicted.x += (Math.random() * 2 - 1) * errBase * 0.55;
    this.predicted.z += (Math.random() * 2 - 1) * errBase * 0.35;
    // 가끔은 못 받아냅니다 — 난이도별 실수 확률(코너·강타를 맞으면 더 힘들어짐)
    //  v1.11 — 급수 사다리 정리(초보 > 중급 > 고수) + '뛰어야 하는 거리'를 반영:
    //   바로 앞에 떨어진 쉬운 공은 거의 놓치지 않고(허무한 실수 방지),
    //   코트 끝까지 몰린 공에서만 실수가 나옵니다.
    /* v1.28.43 — 밸런스 QA: 선수(elite)가 기본값 0.05 로 떨어져 고수(0.034)보다 더 자주 놓치는 결함 수정
     *  (elite 0.024 명시). 긴 랠리 후반의 판단 흔들림도 상한을 낮춰 반복 클리어·드라이브만으로
     *  선수를 11-0 로 이기는 쏠림을 완화합니다(×(1+min(2.4, (rl−12)×0.05)) — 예전 최대 ×7.5). */
    /* v1.29.24 — 실수율 기준값을 diff.missBase 로 직접 받습니다(보스 key 'bossN' 이 표에 없어 0.05 로 떨어지던 것 수정) */
    const missBase = diff.missBase != null ? +diff.missBase : ({ rookie: 0.085, mid: 0.052, pro: 0.034, elite: 0.024 }[diff.key] || 0.05);
    const landDist = Math.hypot(this.predicted.x - this.x, this.predicted.z - this.z);
    const travel = Math.max(0, Math.min(1, (landDist - 1.1) / 3.2));
    let miss = missBase * (diff.aiErrMul || 1) * (0.72 + this.style.err * 0.5) * (1 + (1 - this.stamina / this.maxStamina) * 0.9);
    miss *= 0.5 + 0.95 * travel;          // 가까우면 절반, 멀면 1.45배
    if (info) {
      if (info.quality === 'perfect') miss *= 1.3;
      if (info.kind === 'smash') miss *= 1.15;
      if (info.corner) miss *= 1.25;
      // 긴 랠리일수록 판단이 흔들립니다 (실제 단식도 15타를 넘기면 실수가 늘어납니다) — v1.28.43 완화
      const rl = info.rally || 0;
      /* v1.29.24 — 같은 구질 반복 읽기: 긴 랠리 판단 흔들림(×최대 3.4)도 antic 만큼 억제 —
       *  예측되는 패턴에는 흔들리지 않습니다(antic 0 인 정상 플레이는 기존과 동일). */
      if (rl > 12) miss *= 1 + Math.min(2.4, (rl - 12) * 0.05) * (1 - 0.85 * antic);
    }
    /* v1.29.24 — 같은 구질 반복 읽기(토요일 밸런스 감사): 위에서 구한 antic(0~read)은 반응·예측 오차에만 쓰였고
     *  '놓칠 확률(willMiss)'에는 전혀 반영되지 않아, 한 가지 샷만 반복해도 AI 실수율이 그대로였습니다
     *  (감사 실측: 올 드롭·올 헤어핀이 중수~선수·보스3~4에서 승률 87.5~100%).
     *  이제 AI가 읽은 패턴의 공은 놓칠 확률도 최대 −70%×antic 줄어듭니다 — 습관이 섞인 정상 플레이(antic 0)는 기존과 완전히 동일. */
    if (antic > 0) miss *= 1 - 0.70 * antic;
    this.willMiss = Math.random() < Math.min(0.34, miss);
    // 늦게 도착하는 그림 — 절반 정도는 실제로 놓칩니다(공을 못 건드림)
    this.skipBall = this.willMiss && Math.random() < 0.55;
    if (this.willMiss) {
      // 한 발짝 늦게 도착하는 그림 — 예측을 흔들어 코트에 떨어뜨립니다
      this.predicted.x += (Math.random() < 0.5 ? -1 : 1) * (0.6 + Math.random() * 0.9);
      this.predicted.z += (Math.random() < 0.5 ? -1 : 1) * (0.4 + Math.random() * 0.8);
    }
    this.recoverTimer = 0;
    this.dbg.in++;
    this.dbg.missed = 0;
    if (this.athlete) this.athlete.splitStep(1);
  }

  /* v1.17 — 단식 수비 자세 판단
   *  상대(나)가 스매시·빠른 드롭·공격적 드라이브/클리어를 내 코트 중·후위로
   *  빠르게 보내면 넓고 낮은 수비 자세로 전환합니다. */
  defendLevel(shuttle, shotKind) {
    if (!shuttle || shuttle.landed || shuttle.serveHold) return 0;
    const kindW = {
      smash: 1, jumpSmash: 1, kill: 1, jumpCut: 1, drive: 0.9,
      drop: 0.75, crossDrop: 0.75, jumpDrop: 0.75, clear: 0.45,
    }[shotKind] || 0;
    if (!kindW) return 0;
    const p = this.predicted;
    const zone = p ? Math.max(0, Math.min(1, (p.z - 1.2) / 2.4)) : 0.65;
    const spd = Math.hypot(shuttle.vx || 0, shuttle.vy || 0, shuttle.vz || 0);
    const fast = Math.max(0, Math.min(1, (spd - 8) / 16));
    return Math.max(0, Math.min(1, kindW * (0.70 + 0.30 * zone) * (0.80 + 0.20 * fast) * 1.15));
  }

  basePosition(playerX) {
    // 상대 위치를 보고 살짝 반대쪽으로 서는 프로 포지셔닝
    const bias = -playerX * 0.18;
    // 네트 앞으로 유도한 뒤(드롭·스매시)에는 네트로 붙어 압박합니다
    const adv = this.advanceT > 0 ? 0.55 + this.advanceT * 0.25 : 0;
    /* v1.28.43 — 유저 구종 습관: 드롭·헤어핀이 잦으면 네트 쪽으로(habitZ<0), 스매시·클리어가 잦으면
     *  수비 베이스를 반 걸음 뒤로(habitZ>0) 잡습니다. 값은 main.js 가 난이도 read 로 계산해 넘깁니다. */
    const habit = this.habitZ || 0;
    const z = THREE.MathUtils.clamp(BASE_Z - adv + habit + (this.style.key === 'netter' ? -0.25 : 0), 1.6, 3.7);
    /* v1.29.24 — 같은 코너 연속 공격 예측 이동: 유저가 같은 쪽으로 연달아 보내면 그 쪽으로 미리 반 걸음 붙습니다. */
    const anticX = this.anticX || 0;
    return { x: THREE.MathUtils.clamp(bias + anticX + Math.sin(this.idleSeed + performance.now() / 2600) * 0.12, -2.45, 2.45), z };
  }

  /** 부드러운 스윙 시작 */
  swing(kind) {
    if (this.swinging) return;
    this.swinging = true;
    this.swingT = 0;
    this.hitDone = false;
    this.swingKind = kind || 'clear';
    /* v1.28.91 — [스윙 싱크] 셔틀을 실제로 때리는 시각(this.hitAt)에 라켓 임팩트 프레임이 오도록 */
    this.athlete.swing(this.swingKind, { impactAt: this.hitAt || 0.17 });
    if (this.onSwingStart) this.onSwingStart(this.swingKind);
  }

  update(dt, ctx) {
    /* v1.29.24 — 보스전 diff 폴백 버그 수정: ctx.diff 가 문자열 키(일반·훈련)면 DIFF[key],
     *  보스 diffObj 같은 객체면 그대로 씁니다(예전에는 DIFF['boss0'] 이 없어 전부 DIFF.mid 로 폴백 →
     *  보스 5종이 모두 중수 이동속도·가속·리치로 움직였습니다). */
    const _cd = ctx.diff;
    const diff = (typeof _cd === 'string' ? DIFF[_cd] : _cd) || DIFF.mid;
    const st = this.style;
    /* v1.28 — 시간정지(상대 스킬)에 걸리면 AI 이동·반응·스윙 리듬이 0.35배로 느려집니다 */
    const slowMul = ctx.slow != null ? Math.max(0.1, Math.min(1, ctx.slow)) : 1;
    const flameOn = !!ctx.flame;
    const maxSpeed = diff.aiSpeed * st.speed * (0.62 + 0.38 * (this.stamina / this.maxStamina)) * slowMul;
    const shuttle = ctx.shuttle;

    /* v1.29.24 — 회복은 아래 이동 직후에 '거의 서 있을 때'만(내 선수와 같은 규칙: 랠리 55% · 서브 대기 100%).
     *  예전의 전 프레임 dt*5.0 회복은 삭제. */
    this.cutCd = Math.max(0, (this.cutCd || 0) - dt);
    this.offBalance = Math.max(0, this.offBalance - dt);
    this.advanceT = Math.max(0, (this.advanceT || 0) - dt);

    // ---- 목표 위치 결정 ----
    let target = this.basePosition(ctx.playerX);
    // 서브 준비 중(내 서브)에는 대각 리시브 자리로 돌아감니다
    if (ctx.receiveSpot && this.phase !== 'chase' && this.phase !== 'react') {
      target = { x: ctx.receiveSpot.x, z: ctx.receiveSpot.z };
    }
    /* v1.28.80 — AI 가 서브할 때는 자기 서비스 코트(짝수=오른쪽 · 홀수=왼쪽, 숏서비스라인 22cm 뒤)에 그대로 섭니다.
     *  전에는 placeForServe 가 한 번 놓은 뒤 basePosition(중앙·백 3m)으로 걸어가 버려 "상대 서브 위치도 이상하다" 제보. */
    if (ctx.serveSpot && this.phase !== 'chase' && this.phase !== 'react') {
      target = { x: ctx.serveSpot.x, z: ctx.serveSpot.z };
    }
    if (this.phase === 'react' && this.predicted) {
      this.reactionT -= dt * slowMul;
      if (this.reactionT <= 0) {
        const px = THREE.MathUtils.clamp(this.predicted.x, -COURT.DX + 0.2, COURT.DX - 0.2);
        const pz = THREE.MathUtils.clamp(this.predicted.z, 0.8, COURT.HALF_L + 0.4);
        // 라켓 닿는 거리만큼 앞에서 기다림
        target = { x: px - Math.sign(px || 1) * 0.12, z: pz };
        this.phase = 'chase';
      }
    }
    if (this.phase === 'chase') {
      target = this.chaseTarget(diff, st);
      /* v1.28.43 — 공을 돌려보내고 다음 공을 기다리는 자리(히트 후 셔틀이 내 쪽으로 떠난 뒤):
       *  유저 구종 습관만큼 반 걸음 앞(habitZ<0)/뒤(habitZ>0)로 조정해 기다립니다. */
      if (this.hitDone && shuttle && !shuttle.landed && shuttle.vz < 0) {
        /* v1.29.24 — 상위 보스·전용 난이도 파라미터 recov(0~1): 친 뒤에는 다음 공에 대비해 홈 베이스로 리커버리합니다.
         *  recov=0(일반 난이도 · 초보/중수/고수/선수 · 보스0/1)이면 기존처럼 방금 친 자리에 머뭅니다 — 기존 난이도 무변화. */
        const recK = diff.recov != null ? Math.max(0, Math.min(1, +diff.recov)) : 0;
        if (recK > 0) {
          const curZ = target.z + (this.habitZ || 0);
          const home = this.basePosition(ctx.playerX);
          target = { x: target.x + (home.x - target.x) * recK, z: THREE.MathUtils.clamp(curZ + (home.z - curZ) * recK, 1.0, 6.6) };
        } else {
          /* v1.29.24 — recov=0 난이도도 유저의 코너 연속 패턴만큼은 좌우로 미리 붙어 기다립니다(read 비례). */
          const ax = this.anticX || 0;
          target = { x: THREE.MathUtils.clamp(target.x + ax, -2.45, 2.45), z: THREE.MathUtils.clamp(target.z + (this.habitZ || 0), 1.0, 6.6) };
        }
      }
    }
    if (this.swinging) {
      this.swingT += dt * slowMul;
      if (!this.hitDone && this.swingT >= (this.hitAt || 0.17)) {
        this.hitDone = true;
        if (this.onHit) this.onHit(this.pendingHit || null);
      }
      if (this.swingT > 0.55) this.swinging = false;
    }

    // ---- 이동 ----
    const dx = target.x - this.x, dz = target.z - this.z;
    const dist = Math.hypot(dx, dz);
    const urgency = this.phase === 'chase' ? 1 : 0.6;
    const wantX = dist > 0.04 ? (dx / dist) * maxSpeed : 0;
    const wantZ = dist > 0.04 ? (dz / dist) * maxSpeed : 0;
    const accel = diff.aiAccel * (this.offBalance > 0 ? 0.55 : 1) * slowMul;
    const pvx = this.vx, pvz = this.vz;
    this.vx += THREE.MathUtils.clamp(wantX - this.vx, -accel * dt, accel * dt);
    this.vz += THREE.MathUtils.clamp(wantZ - this.vz, -accel * dt, accel * dt);
    if (dist < 0.06) { this.vx *= 0.7; this.vz *= 0.7; }
    this.x += this.vx * dt; this.z += this.vz * dt;
    this.x = THREE.MathUtils.clamp(this.x, -COURT.DX - 0.5, COURT.DX + 0.5);
    this.z = THREE.MathUtils.clamp(this.z, 0.45, COURT.HALF_L + 0.9);
    // v1.12 — 코트 사이드 소품(심판석·벤치·쿨러) 자리로는 들어가지 않습니다.
    //  (소품은 사이드라인 밖, 이 구간은 아웃 판정 지역이라 수비에 지장이 없습니다)
    if (this.z > 1.55 && this.z < 5.6) this.x = THREE.MathUtils.clamp(this.x, -3.18, 3.18);

    // 체력 소모 (이동량) · v1.29.24 — 내 선수와 같은 이동 소모식(정규화 속도 × 2.3 + 0.08) × 난이도 drain
    const speedNow = Math.hypot(this.vx, this.vz);
    if (ctx.phase === 'rally' || ctx.phase === 'serve') {
      const topSpd = Math.max(1.5, diff.aiSpeed * st.speed);
      const mv = Math.min(1.1, speedNow / topSpd);
      this.stamina = Math.max(0, this.stamina - (mv * 2.3 + 0.08) * this.staminaDrainK * dt);
      /* 급방향 전환(반대쪽으로 꺾는 순간) 추가 소모 — 0.4초 쿨다운으로 프레임 중복 방지 */
      const pPrev = Math.hypot(pvx, pvz);
      if (this.cutCd <= 0 && pPrev > 2.4 && speedNow > 1.2 && (this.vx * pvx + this.vz * pvz) < -0.3 * pPrev * speedNow) {
        this.spendStamina(1.4);
        this.cutCd = 0.4;
      }
      /* 회복 — 가만히 있을 때만(내 선수와 동일: 랠리 중 55% · 서브 대기 100%) */
      if (speedNow < 0.6) {
        this.stamina = Math.min(this.maxStamina, this.stamina + this.staminaRegen * (ctx.phase === 'rally' ? 0.55 : 1.0) * dt);
      }
    }

    // ---- 셔틀과의 거리로 스윙 판단 ----
    if (this.phase === 'chase' && shuttle && !shuttle.landed && !shuttle.caught && !this.swinging) {
      const reach = diff.reach * st.reach;
      const dxs = shuttle.x - this.x, dzs = shuttle.z - this.z;
      const hd = Math.hypot(dxs, dzs);
      const descending = shuttle.vy < 0.5;
      const hOk = shuttle.y > 0.25 && shuttle.y < 3.4;
      const spd = Math.hypot(shuttle.vx || 0, shuttle.vy || 0, shuttle.vz || 0);
      // 빠른 공일수록 라켓이 닿는 범위가 넓고, 스윙 접촉도 빨리 일어납니다
      const dig = 0.76 + Math.min(0.5, spd / 60);
      if (this.skipBall) {
        // 이번 공은 못 건드립니다 — 한 발 늦게 지나갑니다
        if (shuttle.landed || shuttle.y < 0.3) this.skipBall = false;
      } else if (hd < reach * dig && hOk && descending && shuttle.z > 0.3) {
        const kind = this.pickSwingKind(shuttle, Object.assign({ flame: flameOn }, ctx));
        this.pendingHit = {
          quality: hd < reach * 0.32 ? 'perfect' : (hd < reach * 0.55 ? 'good' : 'late'),
          height: shuttle.y,
          pos: { x: shuttle.x, y: shuttle.y, z: shuttle.z },
          kind,
          err: !!this.willMiss,
        };
        /* v1.29.24 — 같은 구질 반복 읽기: 예측되는 공은 스윙을 조금 더 일찍 시작합니다(느린 공 0.17s → 최대 −35%×antic).
         *  감사 실측: 네트 앞에 뚝 떨어지는 드롭·헤어핀은 AI 가 라켓을 늦게 휘둘러(0.17s) 착지 뒤에 스윙이 끝나
         *  아예 못 받아내는 경우가 많았습니다 — 읽은 패턴에 한해 스윙을 앞당깁니다(antic 0 인 일반 플레이는 동일). */
        this.hitAt = (spd > 24 ? 0.06 : (spd > 16 ? 0.1 : 0.17)) * (1 - 0.35 * Math.max(0, Math.min(1, this.lastAntic || 0)));
        this.dbg.swung++; this.dbg.lastSpd = +spd.toFixed(1); this.dbg.lastGap = Math.hypot(shuttle.x - this.x, shuttle.z - this.z).toFixed(2);
        this.swing(kind === 'smash' ? 'smash' : (kind === 'clear' ? 'clear' : (kind === 'drop' || kind === 'net' || kind === 'cut' ? 'drop' : (kind === 'drive' ? 'drive' : 'under'))));
        /* v1.29.24 — 스윙 소모(내 선수와 동일 상수: 스매시 5.0 · 일반 3.0) · 점프 스매시는 점프 5.6 추가 */
        this.spendStamina(kind === 'smash' ? 5.0 : 3.0);
        if (this.swingKind === 'smash' && shuttle.y > 2.1) { this.jump = 0.42; this.spendStamina(5.6); }
      } else if (hd < reach && shuttle.y < 1.0 && shuttle.z > 0 && shuttle.vy < 0) {
        // 급하게 뛰어들어 언더로 걷어올리는 자세 — 런지 4.2 소모(런지 시작 때 한 번)
        if (this.lunge < 0.25) this.spendStamina(4.2);
        this.lunge = 1;
      }
    }

    // 점프/런지 감쇠
    this.jump *= 0.9;
    this.lunge = Math.max(0, this.lunge - dt * 2.2);
    this.crouch = this.phase === 'chase' ? 0.35 : 0.12;

    // 서브 모션 — 자세는 공을 칠 때까지 유지하고, 스윙은 main.js aiServe()가
    //  실제로 공을 보내는 순간 시작합니다(예전에는 0.3초에 먼저 스윙해
    //  서브 자세가 보이지 않았고, 몸과 공의 타이밍도 어긌습니다).
    //  v1.29.24 — 쓰이지 않던 serveAnim/served 추적 제거(동작 변화 0)

    // 몸 방향 — 셔틀 쪽으로 살짝
    let yaw = Math.PI;
    if (shuttle && !shuttle.landed) {
      yaw = Math.PI - THREE.MathUtils.clamp((shuttle.x - this.x) * 0.06, -0.22, 0.22);
    }
    this.faceYaw += (yaw - this.faceYaw) * (1 - Math.exp(-6 * dt));

    // 동작
    this.athlete.root.position.set(this.x, 0, this.z);
    const defend = this.defendLevel(shuttle, ctx.shotKind);
    /* v1.18 — 상대(AI)도 사이드 수비 자세를 씁니다. AI는 반대쪽을 바라보므로
     *  월드 +x 가 라켓 쪽(포핸드)입니다. */
    let sideDef = 0, sideDefDir = 0;
    /* v1.29.27 — AI(및 온라인 상대)도 같은 사이드 런지 조건: 양 끝으로 0.85m 이상 크게 빠진
     *  공일 때만(몸쪽·정면 코앞은 기존 수비 자세 그대로) */
    if (defend > 0.22) {
      const aimX = this.predicted ? this.predicted.x : (shuttle ? shuttle.x : this.x);
      const off = aimX - this.x;
      const reach = Math.max(0, Math.min(1, (Math.abs(off) - 0.85) / 0.35));
      const drift = Math.abs(off) > 0.60
        ? Math.max(0, Math.min(1, (Math.abs(this.vx) - 1.8) / 1.2)) * ((this.vx > 0) === (off > 0) ? 1 : 0) : 0;
      sideDef = Math.max(reach, drift) * Math.min(1, defend * 1.25);
      if (sideDef > 0.02) sideDefDir = Math.abs(off) > 0.10 ? (off > 0 ? 1 : -1) : (this.vx > 0 ? 1 : -1);
    }
    /* v1.19 — 상대도 셔틀을 눈으로 따라갑니다 */
    let gaze = null;
    if (shuttle && !shuttle.landed) {
      const gdx = shuttle.x - this.x, gdz = shuttle.z - this.z;
      const gd = Math.max(0.35, Math.hypot(gdx, gdz));
      gaze = { yaw: Math.atan2(gdx, gdz) - this.faceYaw, pitch: Math.atan2(shuttle.y - 1.42, gd) };
    }
    this.athlete.update(dt, {
      speed: Math.hypot(this.vx, this.vz),
      gaze,
      vx: this.vx, vz: this.vz,
      jump: this.jump,
      crouch: this.crouch + this.lunge * 0.8,
      faceYaw: this.faceYaw,
      legSpread: this.lunge * 0.5,
      lean: this.lunge * 0.4,
      lunge: this.lunge * 0.75,
      defend,
      sideDef, sideDefDir,
      /* v1.19 — 상대 서브 자세: 셔틀을 들고 몸을 옆으로 돌린 실제 서브 스탠스 */
      /* v1.25.1 — AI(및 온라인 상대)도 서브 차례에는 나와 같은 백핸드 숏서브
       *  준비 자세로 공을 보낼 때까지 서 있습니다. */
      serveHold: ctx.phase === 'serve' && !!ctx.serverIsAI,
      /* v1.25 — 내 서브를 받는 리시브 기본 자세(엇갈린 스탠스·낮은 무릎·라켓 전방) */
      recv: ctx.phase === 'serve' && !ctx.serverIsAI ? 1 : 0,
    });

    // v1.29.24 — 읽는 곳 없던 this.late 계산 제거(동작 변화 0)
  }

  /* ---------- 온라인: 네트워크로 받은 위치·자세로 아바타를 움직입니다 ---------- */
  remoteSwing(kind) {
    const map = {
      smash: 'smash', kill: 'smash', clear: 'clear', lift: 'under', under: 'under',
      drop: 'drop', net: 'drop', hairpin: 'drop', crossDrop: 'drop', crossHairpin: 'drop', cut: 'drop',
      drive: 'drive', push: 'drive', serve: 'serve',
    };
    const k = map[kind] || 'clear';
    if (this.swinging && this.swingT < 0.3) return;   // 이미 스윙 중이면 중복 재생 금지
    this.swinging = true;
    this.swingT = 0;
    this.hitDone = true;                              // onHit 은 부르지 않습니다
    this.swingKind = k;
    this.athlete.swing(k, { impactAt: 0.14 });
    if (k === 'smash') this.jump = Math.max(this.jump, 0.4);
    this.lunge = Math.max(this.lunge, k === 'smash' ? 0.65 : 0.35);
  }

  applyRemote(dt, snap, phase) {
    // 스윙 타이머는 AI update() 대신 여기서 돌립니다
    if (this.swinging) {
      this.swingT += dt;
      if (this.swingT > 0.5) this.swinging = false;
    }
    this.jump *= Math.pow(0.02, dt);
    this.lunge = Math.max(0, this.lunge - dt * 2.2);
    if (!snap) {
      if (this.x == null) this.x = 0;
      if (this.z == null) this.z = 3.0;
      this.vx = 0; this.vz = 0;
      this.athlete.root.position.set(this.x, 0, this.z);
      this.athlete.update(dt, {
        speed: 0, vx: 0, vz: 0, faceYaw: this.faceYaw,
        crouch: 0.14, jump: this.jump, lunge: this.lunge * 0.75,
        ready: 0.5,
      });
      return;
    }
    const px = this.x, pz = this.z;
    /* first(버퍼에 한 개)라도 위치가 멀지 않으면 미끄러지듯 따라갑니다 —
     *  매치 시작·재접속이 아닌 한 순간이동을 만들지 않습니다. */
    const far0 = this.x == null || Math.hypot(snap.x - this.x, snap.z - this.z) > 6.0;
    if (far0) {
      this.x = snap.x; this.z = snap.z;
    } else {
      /* v1.24 — 목표는 main 의 스냅샷 보간으로 이미 60fps 곡선입니다.
       *  남은 차이는 30/s 스무딩으로 흡수하고, 큰 차이(서브 자리 이동·재접속)는
       *  '순간이동' 대신 최대 6m/s로 걸어가듯 따라갑니다. 60fps에서 한 프레임
       *  10cm를 넘지 않아 상대가 튀는 일이 없습니다. */
      const dx = snap.x - this.x, dz = snap.z - this.z;
      const dist = Math.hypot(dx, dz);
      if (dist > 6.0) { this.x = snap.x; this.z = snap.z; }      // 재접속·코트 리셋만 바로
      else if (dist > 0.35) {
        const step = Math.min(dist, 6.0 * dt);
        this.x += (dx / dist) * step;
        this.z += (dz / dist) * step;
      } else {
        const k = 1 - Math.exp(-32 * dt);
        this.x += dx * k; this.z += dz * k;
      }
    }
    this.x = THREE.MathUtils.clamp(this.x, -COURT.DX - 0.6, COURT.DX + 0.6);
    this.z = THREE.MathUtils.clamp(this.z, 0.15, COURT.HALF_L + 1.0);
    const rvx = (this.x - px) / Math.max(1e-3, dt);
    const rvz = (this.z - pz) / Math.max(1e-3, dt);
    /* 발 디딤 애니메이션이 프레임마다 떨리지 않도록 속도도 살짝 다듬습니다 */
    const sp0 = Math.min(9, Math.hypot(rvx, rvz));
    this.spdS = this.spdS == null ? sp0 : this.spdS + (sp0 - this.spdS) * (1 - Math.exp(-16 * dt));
    const spd = this.spdS;
    this.vx = spd > 0.05 ? rvx : 0;
    this.vz = spd > 0.05 ? rvz : 0;
    // 몸 방향 — 각도 차이를 -π..π 로 접어 부드럽게
    let dy = snap.yaw - this.faceYaw;
    while (dy > Math.PI) dy -= Math.PI * 2;
    while (dy < -Math.PI) dy += Math.PI * 2;
    this.faceYaw += dy * (1 - Math.exp(-12 * dt));
    this.athlete.root.position.set(this.x, 0, this.z);
    /* v1.20 — 온라인 상대도 수비·사이드 수비·슬라이딩 자세를 그대로 취합니다. */
    const rSlide = snap.sl ? 1 : 0;
    const rDef = Math.max(0, Math.min(1, snap.df || 0));
    const rSide = Math.max(0, Math.min(1, snap.sdf || 0));
    this.athlete.update(dt, {
      speed: spd,
      vx: this.vx, vz: this.vz,
      jump: this.jump,
      crouch: (snap.st || 0.14) + this.lunge * 0.8 + rSlide * 0.2,
      faceYaw: this.faceYaw,
      legSpread: this.lunge * 0.4,
      lean: this.lunge * 0.35,
      lunge: this.lunge * 0.75,
      serveHold: !!snap.hold,
      recv: phase === 'serve' && !snap.hold ? 1 : 0,
      defend: rDef,
      sideDef: rSide,
      sideDefDir: snap.sdfd | 0,
      slide: rSlide,
      slideLead: snap.sll || -1,
      ready: phase === 'rally' || phase === 'serve' ? 1 : 0.5,
    });
  }

  chaseTarget(diff, st) {
    const p = this.predicted;
    if (!p) return this.basePosition(0);
    const reach = diff.reach * st.reach;
    let tx = p.x, tz = p.z;
    // 도달 불가능하면 최대한 붙는다
    if (p.z < 1.2) { tz = 1.0; }
    return { x: tx, z: tz };
  }

  pickSwingKind(shuttle, ctx) {
    const st = this.style;
    let r = Math.random();
    const high = shuttle.y > 2.3;
    const nearNet = shuttle.z < 2.4;
    /* v1.28.46 — 클리어만 반복되는 마라톤 랠리 깨기:
     *  이 코트로 날아오는 공이 연속으로 클리어면 횟수를 세고, 3타부터는 난이도 read 에 비례해
     *  스매시·드롭(트로프)으로 템포를 바꿉니다. 실제 단식처럼 클리어 핑퐁을 공격이 섞인 랠리로.
     *  read: 초보 0.12(거의 그대로) · 중수 0.42 · 고수 0.72 · 선수 0.90(빠르게 전환). */
    this.clearStreak = (ctx && ctx.shotKind === 'clear') ? Math.min(40, (this.clearStreak || 0) + 1) : 0;
    const readK = this.readK == null ? 0.42 : this.readK;
    const boost = this.clearStreak >= 3 ? Math.min(1, (this.clearStreak - 2) / 4) * (0.35 + 0.65 * readK) : 0;
    /* v1.29.27 — 🛡️ 상대 스매시·점프 스매시 수비는 낮고 짧은 '수비 커트(cut)'로:
     *  현장 선수 피드백 "보통 때리면 공이 드라이브로 오는데 보통 수비는 커트가 많이 되게".
     *  · 상대 타구가 강한 스매시 계열(ctx.shotKind)이고 타점이 수비 높이(≤2.3m)일 때만 —
     *    일반 랠리·클리어/드롭 반환 선택은 그대로(영향 0).
     *  · 확률 cutP = 0.14 + 0.62×read (+수비형 0.08) → 초보 .21 · 중수 .40 · 고수 .59 · 선수 .70 (상한 .78).
     *    v1.29.27b — D조 초보 친절(벤치 D 11-1.3→11-5.7 로 어려워진 것) 완화: 기본 0.30→0.14, read 기울기 0.42→0.62.
     *    남은 확률은 기존 선택(lift/drive/clear)에 같은 비율로 배분합니다. */
    let cutP = 0;
    const incK = ctx && ctx.shotKind;
    if (!high && (incK === 'smash' || incK === 'jumpSmash' || incK === 'jumpCut' || incK === 'kill')) {
      cutP = Math.min(0.78, 0.14 + 0.62 * readK + (st.key === 'defender' ? 0.08 : 0));
    }
    let kind = 'clear';
    if (cutP > 0) {
      if (r < cutP) { this.attackRisk = 0; return 'cut'; }
      r = (r - cutP) / (1 - cutP);
    }
    if (!high) {
      if (shuttle.y < 1.1) {
        // 낮은 공 — 네트 앞이면 헤어핀/푸시, 뒤면 언더 클리어
        if (nearNet) kind = r < st.net ? 'net' : 'lift';
        else kind = r < 0.55 ? 'lift' : (r < 0.55 + st.drive ? 'drive' : 'clear');
      } else if (nearNet) {
        /* v1.29.24 — 네트 앞 중간 높이(1.1~2.3m): 예전에는 드라이브/클리어만 있어 이 높이대의 헤어핀·푸시(네트샷)가
         *  0건이었습니다. 이제 '읽는 만큼'(난이도 read × 스타일 net) 네트샷을 섞습니다 —
         *  초보 ~1% · 보스0 ~4% · 고수 ~6% · 선수 ~7% · 보스4 ~13% · 네트형 ~22%(그 외는 기존 드라이브/클리어). */
        const netW = st.net * readK * 0.5;
        if (r < netW) kind = 'net';
        else if (r < netW + 0.45 + boost * 0.30) kind = 'drive';
        else kind = 'clear';
      } else {
        kind = r < 0.45 + boost * 0.30 ? 'drive' : 'clear';      // v1.28.46 — 클리어 연속이면 드라이브로 전환
      }
    } else if (nearNet) {
      // 높은 공 — 공격 기회
      if (r < st.smash) kind = 'smash';
      else if (r < st.smash + st.drop) kind = 'drop';
      else kind = 'clear';
    } else {
      // 뒤쪽 높은 공 — 강타 가능? (체전급은 뒤에서도 점프 스매시)
      const canJump = shuttle.z < 4.6 && shuttle.y > 2.6;
      if (ctx.flame && shuttle.y > 1.95) {
        kind = 'smash';
      } else {
        /* v1.28.46 — 클리어 연속(3타+)이면 뒤에서도 스매시·드롭 비율을 올려 클리어 핑퐁을 끊습니다.
         *  boost=0 이면 (smT, dropW) 는 기존 확률과 동일: 스매시 st.smash*0.7(점프 가능 시) · 드롭 st.drop · 나머지 클리어. */
        const smT = Math.min(0.78, (canJump ? st.smash * 0.7 : 0) + boost * 0.55);
        const dropW = Math.min(0.65, st.drop + boost * 0.28);
        if (r < smT) kind = 'smash';
        else if (r < smT + dropW) kind = 'drop';
        else kind = 'clear';
      }
    }
    /* v1.28.46 — 클리어 연속 공방에서 공격 전환한 타구는 깊은 위치에서 무리한 공격이라
     *  실패(네트·아웃) 위험이 따릅니다. 난이도 read 가 높을수록 위험이 낮습니다(선수 ~10% · 고수 ~14% · 중수 ~20%).
     *  → 끝없는 클리어 핑퐁 대신 스매시·드롭이 섞인 실전 템포로 랠리가 마무리됩니다. */
    this.attackRisk = (boost > 0 && (kind === 'smash' || kind === 'drop' || kind === 'drive'))
      ? boost * (0.28 - 0.20 * readK) : 0;
    return kind;
  }
}
