/* SMASH RALLY 3D v1.25.0 — 구질 판정(classifyShot) 단위 검증
 *
 *   /workspace/tmp/node20/bin/node test/verify-1250-shot.mjs
 *
 * 사용자 제보
 *   · "뒤에서는 스매시 드롭 클리어야" / "뒤에서 드라이브는 없어"
 *   · "점프쳐서 살살치는데 자꾸 드라이브가 되는거같아"
 *
 * 검증
 *  A) 후위(rear) — 어떤 조합에서도 drive 0건, 스매시·드롭·클리어 계열만
 *  B) 체공(air) + 살짝(!strong) — 어떤 조합에서도 drive 0건
 *  C) 후위 체공 — 드라이브 금지 + 점프 드롭/점프 스매시/컷/클리어만
 *  D) 후위 지상 세게 수평 = 스매시(드라이브 아님), 살짝 수평 = 드롭
 *  E) 가운데는 그대로 — 지상 드라이브·스매시 유지(기존 손맛 보존)
 *  F) 네트 앞은 그대로 — 드라이브 없음
 *  G) 사용자 제보 재현 케이스: 점프 + 수평 + 살짝 → 점프 드롭
 */
import { classifyShot, SHOT, POWER_STRONG_DOWN, POWER_STRONG_FLAT, POWER_STRONG_UP } from '../js/shotmap.js';

const checks = [];
const check = (name, ok, detail) => {
  checks.push({ name, ok: !!ok, detail });
  console.log((ok ? '  OK  ' : '  FAIL ') + name + (detail != null ? ' / ' + detail : ''));
};

const zones = ['front', 'mid', 'rear'];
const dirs = ['up', 'down', 'flat'];
const powers = [0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.66, 0.7, 0.74, 0.8, 0.9, 1.0];
const aims = [0, 0.3, 0.55, 0.9, -0.55, -0.9];
const contactYs = [0.9, 1.2, 1.4, 1.5, 1.9, 2.4];
const airs = [false, true];

const strongOf = (dir, power) => power >= (dir === 'down' ? POWER_STRONG_DOWN : (dir === 'flat' ? POWER_STRONG_FLAT : POWER_STRONG_UP));
const fam = (k) => (SHOT[k] ? SHOT[k].family : '?');

let n = 0;
const all = [];
for (const air of airs) for (const zone of zones) for (const dir of dirs)
  for (const power of powers) for (const aim of aims) for (const contactY of contactYs) {
    const shot = classifyShot({ air, zone, dir, power, aim, contactY });
    all.push({ air, zone, dir, power, aim, contactY, shot, fam: fam(shot), strong: strongOf(dir, power) });
    n++;
  }
check(`${n}개 조합 × 6타점 × 6좌우각 전수 판정`, n === 2 * 3 * 3 * 12 * 6 * 6, n);

const rearAll = all.filter((r) => r.zone === 'rear');
const rearDrive = rearAll.filter((r) => r.shot === 'drive' || r.fam === 'drive');
check('A) 후위(rear) — drive 0건', rearDrive.length === 0,
  rearDrive.slice(0, 3).map((r) => `${r.air ? 'air' : 'ground'} ${r.dir} p=${r.power} y=${r.contactY}→${r.shot}`).join(' | '));
const REAR_OK = new Set(['smash', 'jumpSmash', 'jumpCut', 'drop', 'jumpDrop', 'crossDrop', 'clear']);
const rearBad = rearAll.filter((r) => !REAR_OK.has(r.shot));
check('A) 후위 — 스매시·드롭·클리어 계열만', rearBad.length === 0,
  rearBad.slice(0, 3).map((r) => `${r.air ? 'air' : 'ground'} ${r.dir} p=${r.power}→${r.shot}`).join(' | '));

const airSoft = all.filter((r) => r.air && !r.strong);
const airSoftDrive = airSoft.filter((r) => r.shot === 'drive');
check('B) 체공 + 살짝(!strong) — drive 0건', airSoftDrive.length === 0,
  airSoftDrive.slice(0, 3).map((r) => `${r.zone} ${r.dir} p=${r.power}→${r.shot}`).join(' | '));

const rearAirOK = new Set(['jumpSmash', 'jumpCut', 'jumpDrop', 'crossDrop', 'clear']);
const rearAirBad = all.filter((r) => r.air && r.zone === 'rear' && !rearAirOK.has(r.shot));
check('C) 후위 체공 — 점프 스매시/컷/드롭/클리어만', rearAirBad.length === 0,
  rearAirBad.slice(0, 3).map((r) => `${r.dir} p=${r.power}→${r.shot}`).join(' | '));

const rgFlatStrong = classifyShot({ zone: 'rear', dir: 'flat', power: 0.95, aim: 0, contactY: 1.1 });
const rgFlatSoft = classifyShot({ zone: 'rear', dir: 'flat', power: 0.3, aim: 0, contactY: 1.9 });
const rgFlatSoftCross = classifyShot({ zone: 'rear', dir: 'flat', power: 0.3, aim: 0.8, contactY: 1.9 });
const rgDownLow = classifyShot({ zone: 'rear', dir: 'down', power: 0.95, aim: 0, contactY: 0.9 });
const rgUpSoft = classifyShot({ zone: 'rear', dir: 'up', power: 0.2, aim: 0, contactY: 1.4 });
check('D) 후위 지상 수평 세게 = 스매시', rgFlatStrong === 'smash', rgFlatStrong);
check('D) 후위 지상 수평 살짝 = 드롭', rgFlatSoft === 'drop', rgFlatSoft);
check('D) 후위 지상 수평 살짝 대각 = 크로스 드롭', rgFlatSoftCross === 'crossDrop', rgFlatSoftCross);
check('D) 후위 낮은 타점(0.9m) 세게 내리치기 = 스매시(드라이브 아님)', rgDownLow === 'smash', rgDownLow);
check('D) 후위 지상 위로 살짝 = 드롭', rgUpSoft === 'drop', rgUpSoft);

check('E) 가운데 지상 수평 = 드라이브(기존 유지)', classifyShot({ zone: 'mid', dir: 'flat', power: 0.5 }) === 'drive');
check('E) 가운데 지상 세게 내리치기(타점 1.9) = 스매시', classifyShot({ zone: 'mid', dir: 'down', power: 0.9, contactY: 1.9 }) === 'smash');
check('E) 가운데 지상 낮은 타점(1.0m) 세게 내리치기 = 드라이브(기존 유지)',
  classifyShot({ zone: 'mid', dir: 'down', power: 0.9, contactY: 1.0 }) === 'drive');
check('F) 네트 앞 — 어느 조합도 드라이브 0건',
  all.filter((r) => r.zone === 'front' && r.shot === 'drive').length === 0);

const jumpSoftFlat = classifyShot({ air: true, zone: 'mid', dir: 'flat', power: 0.42 });
const jumpSoftFlatRear = classifyShot({ air: true, zone: 'rear', dir: 'flat', power: 0.42 });
const jumpSoftDown = classifyShot({ air: true, zone: 'mid', dir: 'down', power: 0.42 });
const jumpHardFlatMid = classifyShot({ air: true, zone: 'mid', dir: 'flat', power: 0.95 });
const jumpHardFlatRear = classifyShot({ air: true, zone: 'rear', dir: 'flat', power: 0.95 });
check('G) 점프 + 가운데 수평 살짝 = 점프 드롭(제보 케이스)', jumpSoftFlat === 'jumpDrop', jumpSoftFlat);
check('G) 점프 + 후위 수평 살짝 = 점프 드롭', jumpSoftFlatRear === 'jumpDrop', jumpSoftFlatRear);
check('G) 점프 + 가운데 내리치기 살짝 = 점프 드롭', jumpSoftDown === 'jumpDrop', jumpSoftDown);
check('G) 점프 + 가운데 수평 세게 = 드라이브(공격 드라이브 유지)', jumpHardFlatMid === 'drive', jumpHardFlatMid);
check('G) 점프 + 후위 수평 세게 = 점프 스매시', jumpHardFlatRear === 'jumpSmash', jumpHardFlatRear);

const okN = checks.filter((c) => c.ok).length;
console.log(`\n구질 판정 ${okN}/${checks.length} 통과`);
if (okN !== checks.length) process.exit(1);
