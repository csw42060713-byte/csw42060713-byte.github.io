# 코트 스매시 COURT SMASH — CHANGELOG

## v1.29.27 — 2027-01-02 (토요일 🦶 단식 6코너 실전 풋워크 · 🎓 튜토리얼 스매시/랙 · ✨ 상자 럭키 보너스 · 🔁 보스 재도전 · 👑 보스 밸런스/이름)

### 🦶 1) 단식 6코너 실전 풋워크 + 다크 아레나 LED 미세 마감 (`js/athlete.js` · `js/main.js` · `js/court.js`)
- 승우 님 요청 `"스탭좀 학습해줘 배드민턴 영상 보면서"` — 6코너 분류 `footCornerOf(x,z)`(전위 FH/BH·중위 FH/BH·후위 FH/BH + 센터 3종)와 코너별 풋워크:
  - **방향성 스플릿 스텝**: 착지 지점 방향으로 몸·골반 기울임 — 포핸드(x −) splitLean −0.96·torsoZ +0.148·hipsX −0.158 / 백핸드(x +) +0.96·−0.146·+0.166 / 방향 없음 기존 그대로(0.00).
  - **전위 코너 런지**: 앞발 발끝(ankAz) 셔틀 쪽 ±0.22rad — 포핸드 −0.29·백핸드 +0.13·기준 −0.08 · 상체 전경 0.72→0.62(안정 −0.10) · 힐→토 롤 피크 0.156 → 역순 백스텝 복귀(`foot.kind==='recover' && foot.back`, 발끝 열기 side·0.12) → 센터 스플릿 스텝.
  - **후위 포핸드 '차이나 점프'**: 양발 도약→양발 동시 착지(대칭) — 착지 무릎 1.15/1.15(가위차기 1.12/0.83) · 벌림 ∓0.23 · 양발끝 ±0.19 · 공중 1.27/1.29 대칭 · `jumpTwoFoot`/`chinaK` 실시간 배선.
  - **후위 백핸드 '라운드 더 헤드'**: 비라켓발 미니 점프 피벗(rhK 1.00 · 비라켓 무릎 1.77→1.87 · 발끝 0.168→0.317rad) → 가위차기 교차 착지(무릎 1.52/0.87 · hipL −0.86 < hipR 0.22).
  - **중위 사이드 런지 비라켓팔 수평 카운터밸런스**: 등 뒤로 길게 뻗기 — 손(−0.10, 0.94, −0.16)·어깨(−0.49, 0.90)·신전 0.52m(이전 손 z +0.53 앞·y 0.64 구부림) · `armR.sy` ±1.40 · 좌우 완전 미러. 양쪽 끝 `|off|≥0.85m` 트리거·정면 코앞 런지 0 유지.
  - **라이브**: 전위 코너 타격 → `recoverBack` 복귀 스텝 126프레임 → i119 센터 스플릿 스텝 1회 → 홈(−0.04, −2.57). 후위 코너 점프 → chinaK 1.00 / 중앙 점프는 0.00(가위차기 유지). 후위 백핸드 오버헤드 스윙 → rhK 1f 0.28→7f 0.90 · 후위 포핸드는 0.00.
- **다크 아레나 LED `COURT SMASH OPEN · SEOUL`**: 자동 맞춤(`LED_FIT_FRAC 0.68`) — 폰트 52→46px · 글자 폭 689.9/696.3px · 390 캡처(585×1266) 여백 좌 35px·우 93px(이전 우 9px `SEOUI` 잘림) → `downloads/v12927-dark-arena-led-390.png`.

### 🎓 2) 튜토리얼 5/5 스매시 안 터짐 + 피더 공 구역 + 첫 진입 랙 (`js/config.js` · `js/input.js` · `js/main.js`)
- 실기기 제보 `"투툐리얼 스매시가 왜케 안나가"` — **원인**: ①5/5 공이 중위(tz −3.0·55°·slow 0.50)로 빠르게 떨어져 타점 창이 짧았고, 중위에서 타점 1.5m 아래면 `drive`, ②아래 스와이프가 수직에서 40° 넘게 비스듬하면 `flat` → 중위 `drive`, ③짧은 아래 스와이프는 세기 부족(`TUT_POWER_DOWN 0.46` 미만)으로 `drop`.
  - **수정**: 5/5 스매시를 후위(tz −4.9·62°·slow 0.42)로 높고 느리게 + `input.smashAssist`(5/5 단계에서만) — 아래 스와이프(dy>0, adx*0.25 이하로만 비스듬해도)를 `down`으로 보고 세기 최소 0.72.
  - 자동 검증 `T3`: 실제 포인터 스와이프 5종(직선 ↓ · 짧은 55px · 대각 ↘ · 대각 ↙ 완만 · 아주 짧은 34px) **5/5 모두 첫 스와이프에 smash·cleared 5**.
- 피더 공 구역 `"드롭 스매시는 뒤에서 처야지"`: 2/5 클리어(tz −5.0·58°·slow 0.52·pz −4.3) · 3/5 드롭(tz −4.9·60°·slow 0.46) · 5/5 스매시(tz −4.9·62°) → **후위(rear)·apex 6.8m·타점창 41~51프레임 전부 후위** / 4/5 언더(tz −1.65·22°·pz −1.5) → **전위(front)·apex 2.3m·45프레임 전부 전위**. 실제 터치 타점 z: clear −4.67 · drop −4.56 · under −0.44 · smash −4.57 (T2 4/4 1회 성공).
- 첫 진입 렉 `"튜토리얼 처음에 렉은 잡아줘"` — v1.29.25 세아 VRM 지연 로딩이 진입 프레임에 파싱+업로드+컴파일을 몰아넣음.
  - **수정**: 튜토리얼 미완료 신규 방문자에 한해 첫 화면 유휴에 `boss_seah` 백그라운드 프리로드(`preloadTutorialRivalVrm`, `loadRivalVrm` 재사용) · `?noTut=1`/이미 `tutorialDone`/TESTMODE 는 0바이트 유지(검증은 `?tutPre=1`) · 텍스처는 `warmVrmGpu` rAF 분산(프로덕션) · 진입 시 `'코트 준비 중...'` 짧은 전환.
  - **전/후 실측**(헤드리스 SwiftShader · rAF 프레임 간격 · 진입 직후 3초): 최대 프레임 **50ms → 16.8ms** · longtask **96/57ms → 0건** · rival warm `preloaded` 재사용 1.

### 🎁 3) 상자 개봉 — 오른쪽 위 '남은 보상' 배지 + 10% 러키 보너스 파츠 (`js/store.js` · `js/ui.js` · `index.html` · `css/style.css` · `js/i18n.js`)
- `"오른쪽위에 몇개남았는지 떠있는칸도 있었음 좋겠어"` → `#co-rem-badge`(헤더 오른쪽 · 🎁 남은 보상 N, 옛 '남은 N장' 칩은 숨김): 카드 공개마다 N→N−1 톡! 바운스(`.bump`) · 0이면 `.zero`→`.gone`→`.hidden` 부드럽게 사라짐. 390/320 안 겹침 · EN `Left N` / `남은 보상`→`Left`, `✨ 럭키 보너스! +1 파츠`→`Lucky bonus!`.
- `"막 10퍼확률로 파츠 한개더 뜨게"` → `CHEST_BONUS_PART_CHANCE 0.10` — `_rollBonusPart`: 그 상자의 기존 등급 확률표(일반=rollSkinGradeForChest, 프리미엄=def.grades) 그대로, 미보유 우선(보유 중이면 기존 규칙대로 등급 파편+소량 골드 전환). 마지막 카드로 등장 + `co-lucky` 황금 배지(1.7s 팝) + 별 반짝임 12개 + `.bonuspart` 카드 글로우, 남은 배지 총수에 +1 포함.
- 실측: 우드 상자 300회 → 34회 = **11.3%** (등급 n 21·a 13) · 강제 보너스(에픽) → 총 4장·`3→2→1→0`·luckyShown 1 · 보너스 0%면 카드 1장·배지 1. K2 캡처 `downloads/v12927-chest-rem-390.png`.
- **경제 영향**: 파츠 수급 +10%(≈ 8~10% 가속 — 172파츠 컬렉션 기준 약 +8~10% 빠르게, 요청 범위). 보너스 등급 분포는 상자 표 그대로라 상위 등급 인플레 없음.
- **프리미엄 박스 소진 골드** `"골드 많이 줘야지" "2만"`: challenger 800→**10,000G** · probox 2,000→**20,000G** · grandmaster 5,000→**40,000G** · 소진 팝업 카드에 `"전 스킨 보유 · 대체 골드 지급"` 한 줄(EN `All skins owned · bonus gold instead`).

### 🔁 4) 이미 격파한 보스 [재도전] (`js/main.js` · `js/ui.js` · `css/style.css`)
- `"그리고 이미깬 보스 다시 해볼수있게"` — 도전 시트 보스 5인 목록: 격파한 보스에 `🔁 재도전` 버튼 + `"재도전 · 첫 클리어 보상 수령 완료"` 표기 → `startBossRematch(slot)` → `rival.bossRematch`.
- **중복 방지**: 재도전 승리는 `grantBossReward`·`promoteLeague`·프리미엄 잭팟 없음 → 일반 1판 수준(코인·EXP·일반 상자 1칸·트로피 상승) + 보너스 80G만. 검증: 🔑 10→10 · 칭호 0→0 · 승급 4→4 · 격파기록 동일 · 🪙 +100 · 트로피 +26 · 일반 상자 1칸. 미격파 보스는 `startBossRematch` false. 패배 시 트로피 변동 0.

### 👑 5) 보스 밸런스 계단 + 표시 이름 교환 (`js/config.js` · `js/i18n.js`)
- 실기기 제보 `"야 나템 다있는데 유키 못깨는데 맞아?"` → v1.29.24 의 3번 보스가 5번 최종보다 흉악했던 오버튜닝 수정 · 이어서 `"방금 유키가 딱 최종 보스야" → "밸런스 딱맞아"` 판정에 따라 **구 3번 흉악 스펙을 5번 최종에 이식**.
- 표시 이름 교환 `"마지막 캐릭이름이 유키 3번째가 선우해"` (외형·VRM·사진·슬롯 그대로): **3번 = 선우/Seonwoo** (`boss_yuki` ← seonwoo.vrm) · **5번 = 유키/Yuki** (`boss_seonwoo` ← yuki.vrm).
- 최종 계단 **1 예린 < 2 아영 < 3 선우(완화) < 4 세아 < 5 유키(최종=구 3번 스펙)**:

| 보스 | 슬롯 | aiSpeed | aiAccel | reaction | read | aimErr | aiErrMul | missBase | shuttle | staminaDrain | smashChance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 예린 | 0 | 3.62 | 11.0 | 0.46 | 0.16 | 0.88 | 1.03 | 0.090 | 0.95 | 1.20 | 0.03 |
| 2 아영 | 1 | 4.43 | 13.5 | 0.285 | 0.34 | 0.70 | 1.01 | 0.066 | 0.908 | 0.90 | 0.07 |
| **3 선우(완화)** | 2 | **5.05** | **16.5** | **0.17** | **0.68** | **0.42** | **0.85** | **0.032** | **1.00** | **0.82** | **0.42** |
| 4 세아 | 3 | 5.25 | 17.0 | 0.13 | 0.77 | 0.41 | 0.82 | 0.026 | 1.03 | 0.70 | 0.34 |
| **5 유키(최종)** | 4 | **5.60** | **21.0** | **0.09** | **0.90** | **0.24** | **0.62** | **0.015** | **1.06** | **0.66** | 0.38 |

- 5번 유키 정체성 유지: netAttack 0.58 · smashChance 0.38 · dropChance 0.28 · staminaMax 130 · 칭호 `전설 챔피언`(gold)·그랜드마스터 박스 그대로. 3번 선우: smashChance 0.42(파워 히터 정체성) · recov 1 · 보상(🔑2·에픽 상자·프로 박스) 그대로. i18n `🔥 승급 BOSS 선우 · 스매시 헌터!` / `🏆 최종 보스 유키 · 전설 챔피언!` 추가.

### ✅ 자동 검증 `test/verify-v12927.py` — **30/30 PASS** (101.8s)
- Z1 버전 1.29.27 통일(package·APP_VER·sw·WANT·css·privacy·dist·court-smash · 1.29.26 잔존 0) · Z2 static_scan js 29·주석 5566·흡수/구문/esbuild/미선언 0 · Z3 dist==court-smash sha256 · Z4 소스 불변식.
- A 6코너 분류 · B 방향성 스플릿 · C 전위 런지 토/상체 · D 차이나 점프 · E RH 피벗 · F 비라켓팔 카운터밸런스 · G1~G3 라이브 · R1 정면 런지 0(0.000)·왼/오른끝 0.93 · R2 AI 커트 20.0/38.0/61.7/67.5% · H LED fit·여백 35/93px · Y 밸런스 계단+이름 교환 · T1~T3 튜토리얼 구역·실사 스와이프 · K1~K4 상자 보너스/배지/소진골드 · M1~M3 재도전 · L 진입 랙 16.8ms · I 캡처 3장 · X 콘솔 0.
- 캡처: `downloads/v12927-footwork-6corner-strip.png` · `v12927-side-lunge-arms-390.png` · `v12927-dark-arena-led-390.png` · `v12927-chest-rem-390.png` · `downloads/v12927-verify.json`.

## v1.29.26 — 2027-01-02 (토요일 💥 스매시·점프스매시·사이드 수비 런지 1:1 재현 · 🏟 다크 아레나 · 🟡 노란 임팩트 링 · 🥷 수비 커트)

### 💥 1) 프로 레퍼런스 3장 1:1 — 점프 스매시 5단계 · 지면 스매시 8단계 (`js/athlete.js`)
- **지면 스매시 ①~⑧**: ①로드(오른발 체중·몸통 사이드 개방 coil −0.28rad·왼팔 위 조준) → ②트로피(라켓 세워 뒤 t1 .30) → ③백스윙 → ④**라켓 드롭(t2 .44)** — `OH_POSE.smash/jumpSmash.D` 를 `{sx:-2.90, sz:0.30, ex:-2.10, wr:1.20, roll:0.60, sy:-0.80}` 로 바꿔 라켓헤드를 **등 뒤 아래(실측 y 1.18 · 뒤 −0.50m)** 로 깊게 떨굼(이전 y 1.38 · 후광처럼 수평) → ⑤**임팩트(.60)** 오른팔 완전 신전 최고 타점(헤드 y 2.02 · 앞 +1.01) + 왼팔 복부 당김 + 전완 회내 → ⑥⑦**팔로스루(.70/.80)** 상체 깊게 전경(torsoX 0.48~0.54) + 라켓이 몸 왼쪽 무릎 높이 대각 아래(헤드 x +0.58 · y 0.56 · 앞 +0.79) → ⑧리커버리.
- **점프 스매시 ①~⑤**: 로드 → 이륙(왼팔 균형) → **최고점 아치(무릎 1.90/1.78rad ≥ 90° heel kick-back · 등 젖힘 · 라켓 등 뒤)** → 임팩트 가위차기(오른발 앞/왼발 뒤 · 헤드 y 2.68) → 팔로스루(전경 0.51) → 낮은 스플릿 착지. 기존 바닥·반바지 관통 0.0mm·밑창 접지 안전장치 그대로.

### 🛡️ 2) 단식 양쪽 끝 사이드 수비 풀 리치 런지 (`js/athlete.js` · `js/main.js` · `js/ai.js`)
- **발동 조건(승우 님 현장 조건 엄수)**: `"몸쪽으로 올때는 그대로 수비하면 될거같아"` · `"사이드로 확 갈때만 이렇게 받게"` · `"수비 바로 앞에 오는데 런지 해버리면 안되는거 알지?"`
  - `|착지 x − 내 x| ≥ 0.85m`(스팬 0.35)일 때만 — **몸쪽·정면 코앞(<0.85m) 수비는 기존 수비 자세(defend) 그대로, 런지 0**. 측면 급이동(drift)도 같은 쪽으로 1.8m/s 이상 + |off|>0.60 일 때만 보조. AI/온라인 상대도 같은 0.85m 규칙.
  - 자동 검증: 정면 코앞(off 0.06) → sideDefPose 0.000 · body.sideDef 0.004 (런지 0) / 왼쪽 끝(off −1.35, 포핸드) → 0.93·dir +1 / 오른쪽 끝(off +1.17, 백핸드) → 0.86·dir −1.
- **포즈(포핸드 기준, 백핸드 X 미러)**: 바깥 앞발 무릎 89°(1.55rad) 깊은 굽힘·옆벌림 0.84·발끝 셔틀 쪽 / 안쪽 뒷발 무릎 0.06rad **일직선 완전 신전**·옆벌림 1.13(발 안쪽 엣지 접지) / **골반 0.518m(포핸드)·0.522m(백핸드)** 로 낮게 깔림(관통 0) / 몸통 옆 기울임 **0.62rad(35°)**·상체 전경 0.26 / **라켓팔 거의 180° 풀 리치**(손 x ∓1.10 · 라켓헤드 x ∓1.44 · y 1.10) + 라켓 면 살짝 열어 블록 / 발 간격 ≈ 1.25m · 타구 후 무릎 반동 스플릿 복귀.
- **IK 홈 발자리**(`_homeOfW`): 리드 옆 0.30→0.35 · 뒷발 0.02 유지 · 앞뒤 0.12/−0.02 / 골반 하한 `hipMin = 0.74 − 0.24·defK − 0.030·sideDef`(≈0.47).

### 🏟️ 3) `다크 아레나` 신규 코트 스킨 — **무료 기본 선택** (`js/court.js` · `js/config.js` · `js/store.js` · `js/i18n.js`)
- 기존 5종(체육관·해변·네온·노을·벚꽃) 그대로 + **6번째 `dark`**. 어두운 남색 돔·관중석(2048×1024 실루엣 600인)·차콜 바닥 → **블루 에이프런 + 그린 코트 투톤 매트** 위 핀조명(hemi 0.46·key 2.75·rim 0.95) + 반투명 라이트콘 2개(InstancedMesh·additive 0.16 — Shadow Map 추가 0, 렉 0) + LED 보드 `COURT SMASH OPEN · SEOUL` 3면 + 글로우 3 + emissive 라인.
- `COURT_SKINS`: `{ id:'dark', name:'다크 아레나', tag:'무료', icon:'🌌', cost:0 … }` · `store.js` `courtOwned()` cost 0 코트 항상 보유 + 마이그레이션 · 코트 선택 화면 카드 「🌌 다크 아레나」 잠금 아님 · EN `Dark Arena` 등 9개 키.
- 렌더/스킨 관리: `ensureDark()` 지연 빌드 · `SKY.dark` · `lightDark()` · setSkin/visibility/env/`updateStage`(라이트콘 흔들림) · `skinLook()` 반환(led·cones·mat.twoTone·backdrop.seats·crowd.z) · `arcStyle(dark)` 노란 예고선.

### 🟡 4) 노란 원형 임팩트 링 (`js/effects.js` · `js/main.js`)
- 전용 메시 `kRing`(RingGeometry 0.30–0.345 · **0xffe14d** · additive · depthTest:false · renderOrder 6) 1개 — `impactRing(pos, power)` : **0.22초** 확장(0.42→최대 4.16 · `1−(1−k)^1.8`) + 페이드아웃(`(1−k)^1.15`), 끝나면 `kinfo=null`.
- 호출: 지면 스매시(`type==='smash' && q!=='late'` · 0.9+0.3qp) · 점프 스매시(1.15+0.35qp) · 피버 스매시 · AI 스매시 반환. `fx()` 테스트 API 에 `kRing`·`kColor`·`kCount`·`lastImpactRing`·`impactRingN` 추가(기존 스킨색 `fx.smash` 링과 별개 — 스킨·진화와 무관하게 항상 선명).

### 🥷 5) 상대(AI) 스매시·점프 스매시 수비 → 낮고 짧은 **커트** 비율 확연히 (`시청 스티어링: "보통 때리면 공이 드라이브나올리는데 보통 수비는 커트가 많이되게"`)
- `js/ai.js` `pickSwingKind`: 저·중 타점(`!high`)으로 `smash/jumpSmash/jumpCut/kill` 수비 시 **`cutP = min(0.78, 0.14 + 0.62×read + 수비형 0.08)`** → 확률로 `'cut'` 반환(초보 .21 · 중수 .40 · 고수 .59 · 선수 .70 · 수비형 +.08).
- `js/main.js` `aiReturn` 'cut' 전용 처리: 타깃 `tx=(코트 대각/같은 쪽)×(0.5~1.6) · tz −1.5~−2.45` · `solveShot` 드롭+angle 5 + `{passNeed 0.14, pick:'clearance'}` · 안티시페이션 리프트 전환·좌우 흔들기·깊이 가중에서 제외 · 실패 시 angle 26 드롭 재시도.
- **전/후 실측(스매시 수비 1200회·4스타일)** — 이전: cut **0%** (drive 24~35 · clear 33~44 · lift 29~33) → 이후(attacker/defender):

| 난이도 | 커트 % (공격형) | 커트 % (수비형) | 이전 |
|---|---|---|---|
| 초보 rookie | 21.4 | 30.9 | 0 |
| 중수 mid | 40.8 | 45.6 | 0 |
| 고수 pro | 60.3 | 68.8 | 0 |
| 선수 elite | 70.9 | 79.4 | 0 |

  일반 클리어 반환 분포는 **완전 불변**(rookie 60.8/20/9.6/9.7 · mid 60.9/20.5/9.1/9.5 · pro 62.0/19.7/7.7/10.7 · elite 58.3/20.9/10.1/10.8).
- **밸런스 벤치(3판·dist, 전 → 후 → 커트 완화 후)**: D조 vs beginner 3/3·11.0:1.3 → 11.0:5.7 → **11.0:3.0** / 보스0 vs beginner 3/3·11.0:4.0 → 4.7 → **5.7** / 보스2 vs pro 0/3·3.0 → 2.0 → **3.3** / 보스4 vs pro 0/3·5.3 → 3.3 → **3.3** (승률 변화 0 · 쏠림 없음).

### 🏷️ 6) 보스 5인방 설명 문구 정리 (승우 님 `"마법사 이런건 좀 그런데"`) — `js/config.js` · `js/ui.js` · `js/i18n.js` ko/en
- 예린 `전위의 마법사` → **`전위 스페셜리스트`**(Front-court Specialist) · 유키 `강타 사냥꾼` → **`파워 히터`**(Power Hitter) · 세아 `전후위 지배자` → **`전후위 올라운더`**(Front-Back All-rounder) · 선우 `S조 최종 고인물` → **`S조 최종 챔피언`**(League S · Final Champion) · 최종 desc `진짜 고인물만 깨는 최종 관문` → `S조 최강의 최종 관문` · 하단 `치트 없는 진짜 고인물 관문 · ` → `S조 최강의 최종 관문 · ` (아영 `지치지 않는 수비수` 유지). EN 동시 갱신 9키.

### ✅ 검증
- `test/static_scan_12913.py` — js 29 · 주석 5,499 · **흡수 0 · 구문 0 · esbuild 0 · 미선언 0**.
- **`test/verify-v12926.py` 17/17 PASS** (57.0s) — Z1 버전 1.29.26 통일·1.29.25 잔존 0 · Z2 static_scan · Z3 dist↔court-smash sha256 · Z4 소스 불변식 · A 다크 아레나(무료 보유·선택·LED·콘2·투톤·관중석 600) · B/B3 노란 임팩트 링(스매시·점프 스매시 · #ffe14d · 0.22s · 0.42→4.16 확장·페이드 소멸) · C1 정면 코앞 런지 0 · C2 포핸드 끝 · C3 백핸드 끝 · C4 런지 포즈 실측(골반 0.518/0.522 · 35° · 헤드 ∓1.44/1.28) · D AI 커트 비율 · E EN 번역 · G0/G1 스매시·점프 스매시 자세 실측 · G2 필수 캡처 5장 · F 콘솔 0.
- 캡처(`downloads/`): `v12926-jumpsmash-strip.png`(측면 7단계) · `v12926-groundsmash-strip.png`(측면 8단계) · `v12926-side-lunge-fh-390.png` · `v12926-side-lunge-bh-390.png` · `v12926-dark-arena-390.png` · 추가 `v12926-impact-ring-390.png` · `v12926-side-lunge-center-390.png` (직접 열어 관통·반전·라켓 방향 확인).
- **배포**: 커밋 `a05eed7` → `main` 푸시 완료(f90174a..a05eed7) · GitHub Actions `pages-build-deployment` **53301088411 success**.
- **라이브 스모크 PASS**: `/court-smash/`(독립 배포본) index·sw.js **1.29.26** · 로컬 dist 해시 7/7 일치 — `js/app.min.js` `a166bc75171a` · `js/i18n.min.js` `ba8f5eff96ee` · `css/style.min.css` `db235d1311d4` · `index.html` `91496e0c0771` · `sw.js` `527dfd0e03ae` · `js/vrm-avatar.js` `1afc85aa38ce` · `privacy.html` `293cd2a35e11`. `/badminton-rally-3d/`(소스 미러) index·sw.js **1.29.26**(1.29.25 잔존 0) · `index.html` `a594a45b11a8` · `sw.js` `89e749151be3` · `js/main.js` `97c277c2a4cf` · `js/athlete.js` `b23ef5c3815e` · `js/court.js` `53b5cf408dc3` · `js/effects.js` `c7c6e6a51c77` = 로컬 소스.
- 남음/한계: 비라켓(왼)팔의 '반대쪽 뒤로 수평' 카운터밸런스는 기존 균형팔(허리 옆 굽힘) 유지 — 어깨 리그 축 제약으로 완전 수평 신전은 미구현 · 실기기(A25) 체감·발열 미검증 · 벤치 각 3판 표본(승률만 참고).

## v1.29.25 — 2027-01-02 (토요일 👑 보스 5인방 고유 VRM 배치 · 🗓️ 60일 시즌제 설계 · 🎓 튜토리얼 상대 세아 · 🩹 건너뛰기 위치 마감)

### 👑 1) 보스 5인방 고유 VRM 압축·지연 로딩 배치 (승우 님 확정 매핑 — 파일명≠표시 이름)
| 순서 | 칭호 | 이름 | 원본 | 결과물 | 크기 |
|---|---|---|---|---|---|
| 0 | 🎯 네트 마스터 | **예린** | `yerin.vrm` | `assets/vrm/boss_yerin.vrm` · `assets/boss_yerin.webp` | 3.01MB |
| 1 | 🧱 철벽 리시버 | **아영** | `ayoung.vrm` | `boss_ayoung.vrm` · `boss_ayoung.webp` | 3.25MB |
| 2 | 💥 스매시 헌터 | **유키** | `seonwoo.vrm` | `boss_yuki.vrm` · `boss_yuki.webp` | 3.26MB |
| 3 | 👑 코트 지배자 | **세아** | `boss5_h.vrm` | `boss_seah.vrm` · `boss_seah.webp` | 3.33MB |
| 4 | 🏆 전설 챔피언 | **선우** | `yuki.vrm` | `boss_seonwoo.vrm` · `boss_seonwoo.webp` | 2.84MB |
- **경량 압축**: 내장 텍스처 전부 **WebP(`EXT_texture_webp`)** — 얼굴·눈 1024px q90 / 그 외 640px q74 · morph target 얼굴 4종(`Fcl_ALL_Fun/Joy/Surprised/EYE_Close`)만 유지 · 원본 humanoid 본 30 손가락 그대로 · 원본 `VRMC_vrm` 메타 보존 → **5명 전부 2.8~3.3MB(≤3.5MB)**.
- **초상화 5장**: VRM 내장 썸네일에서 뽑은 384px WebP(`assets/boss_*.webp`, 13~25KB) — 로비 보스전 카드 `.prb-photo` · 도전 시트 5인 목록 `.cbr-photo`(뱃지 겹침) · 인트로 배너 `#bi-photo`(124px 금빛 링) · VS 매칭 레이더 `#mm-ava-ai.photo` + `#mm-boss-card` · 인게임 점수판 `#vs-ai-ava.boss`(금빛 링).
- **지연 로딩(Lazy Load)**: 보스 VRM 은 `sw.js` SHELL/DEFERRED 에 **넣지 않음**(초상화 5장만 DEFERRED) · 일반 로비·일반 랭크전·1:1 온라인은 기존처럼 반대 성별(시우↔하린)만 → **첫 부팅 8.5초간 보스 VRM 요청 0건(0바이트)**. 보스전(`G.rival.boss`, `bossIndex 0~4`) 입장 순간 해당 1명만 `bossVrmId → loadVrmAvatar(vrm, {rival:false, boss:true})` 로드+SW 런타임 캐시(크림슨 재채색 0 · 라켓·물병/수건/트로피 프록시 공용).
- **폴백**: 로드 실패·오프라인 시 `loadRivalVrm` catch → 절차형 AI(`body.visible=true`) 그대로 경기 진행 · `tutorialUpdate` 의 상대 VRM 동기화도 실패 시 무시.
- **UI 연동**: 이름 표기 — 로비 카드 `🔥 승급 BOSS 유키 · 스매시 헌터!` / `🏆 최종 보스 선우 · 전설 챔피언!` · 도전 시트 행 `예린 네트 마스터`(.cbr-who) · 인트로 `스매시 헌터 [유키]`(`#bi-who`) · 점수판 `#ai-name`=보스 이름 · 시작 토스트 `🔥 승급전 BOSS · 예린 (네트 마스터)` · 결과 배너 `🎯 예린 · 네트 마스터 격파!` · 매칭 레이더 `유키 와 시합 시작!`.
- **i18n ko/en**: 이름 5인(`Yerin`/`Ayoung`/`Yuki`/`Seah`/`Seonwoo`) · 보스 카드 제목 5종 · 합성 규칙 2종(Promotion BOSS 토스트·매칭 문구) — EN DOM 한글 잔존 0.
- **테스트 API**: `boss.state().def` 에 who/whoEn/vrm/photo · `defs()` 에 icon/who/vrm/photo · `vrmState().rival` 에 boss/bossSlot/bossWho/photo · `vrmState().rival.ctl.props`(bottle/towel/trophy 프록시 부착·표시) · `textures`.

### 🎓 2) 튜토리얼 상대 진영 = 보스 3번 세아 (승우 님 추가 요청 즉시 반영 `"듀토리얼 상대진영 캐릭터 세아로 하면 안되는거야? 너무 이상함"`)
- `js/main.js` `tutorialOppOn()` — 튜토리얼(1막 5구질 실습) 동안 `currentRivalVrmWant()` 가 **`boss_seah`(boss5_h.vrm 압축본 · 핑크 후드+고양이 귀)** 반환 → `startMatch(training=tutorial)` 의 `syncRivalVrm()` 에서 **튜토리얼 진입 순간에만** 지연 로드(첫 일반 로비 진입은 그대로 0바이트).
- 튜토리얼은 `opponent.update` 가 쉬는(발사기가 공 공급) 구조라 `tutorialUpdate(dt)` 최상단에서 `rivalVrmCtl.sync(opponent.athlete, dt)` 로 포즈·페이드 인 유지 → 코트 반대편(x 0 · z 3.05)에 정면으로 자연스럽게 서 있음(스켈레톤 누락 0 · 라켓 표시 · 얼굴 opacity 1).
- 로드 실패·오프라인은 기존 절차형 AI 폴백 그대로 · 튜토리얼 완주/건너뛰기 후 로비(2막)에서 상대 숨김(`root.visible=false`).

### 🗓️ 3) 60일(연 6시즌) 시즌제 기획안 문서 — `work/badminton-rally-3d/SEASON-PLAN.md` (승우 님 `"시즌 만들거야"` `"2달의 1시즌"`)
- **연 6시즌 × 60일**(60일 + 5일 정비) · 2027년 시즌 캘린더 예시 · SP(시즌 포인트: 일일 30/주간 150/시즌 도전 500 → 패스 Lv1~50, 60 SP/레벨) · **시즌 티어 6단계**(브론즈→챌린저, 기존 트로피 구간 그대로) · **소프트 리셋**(조·보스·스킨·칭호 유지, 트로피만 `조 최소 + 초과분×50%`) · **시즌 패스 무료 vs 프리미엄(₩4,900/60일, 구독 아님·스탯 우위 0)** · 시즌 한정 배지·칭호·라켓 스킨 4파츠(종료 후 4시즌 미등장, 상자 확률표 제외) · 일일/주간 미션 연동(주간 5종) · **수익화 1년 1,000만 원 관점 분해**(패스 순 ₩3,430/건 × 6시즌 + 보상형 광고 eCPM 가정 3시나리오 — MAU 2,000~3,000 필요 현실 체크) · 저장 스키마 초안 · 구현 단계 P1~P7 · 결정 필요 4가지. (코드 미반영 — 설계 확정용)

### 🩹 4) 미세 UI 마감 — 로비/가방 튜토리얼 [건너뛰기] 겹침 (v1.29.24 눈검증 발견)
- `js/ui.js` `_obSpotPlace()` — 2막/3막 스포트라이트 `#ob-sp-skip` 를 상단 재화 칩(혜택/열쇠)·트로피 스트립과 겹치던 오른쪽 상단 고정 → **말풍선 바로 위 오른쪽 정렬**(자리 없으면 아래 · 헤더 칩·말풍선과 겹침 0 · 화면 밖 클램프). 390·320 모두 재화 칩/헤더/말풍선/가방 헤더와 교차 0 · 탭 시 온보딩 종료 저장 그대로.
- CSS 신규 블록(v1.29.25): `.bi-photo`·`.bi-who`·`.cbr-photo`·`.prb-photo`·`.mm-boss-card`·`.mm-ava-ai.photo`·`.sbt-ava.ai.boss` + ≤640px 높이 축소(320×568 인트로 초상화 86px).

### ✅ 검증
- `test/verify-v12925.py` **16/16 PASS** (136.5s) — Z1 버전 통일 · Z2 static_scan(js 29 · 주석 5,456 · 흡수 0 · 구문 0 · 미선언 0) · Z3 dist↔court-smash sha256 · Z4 보스 자산(크기·WebP·morph 4·humanoid 본·원본 구조/썸네일 매핑 5/5 · sw 보스 VRM 0) · Z5 소스 불변식 · Z6 보스 밸런스 diff 5/5 불변 · A 첫 부팅 보스 VRM 0바이트+로비 카드+도전 시트 5인 목록 · B 보스 0~4 로드(VRM 1회·텍스처 512~1024·누락 0·라켓·소품·비재채색·페이드 복원·인트로·점수판·클로즈업 5장) · H 인터벌 물병/수건 프록시 · G VS 레이더 · F EN 번역 · E 건너뛰기 위치 390/320+동작 · I 튜토리얼 세아 지연 로드 · C 로드 실패 폴백 · D 일반 랭크전 회귀 없음 · X 콘솔 0.
- 캡처: `downloads/v12925-boss-0-yerin-390.png` ~ `v12925-boss-4-seonwoo-390.png` · `v12925-boss-list-390.png` · `v12925-boss-intro-390.png` · `v12925-boss-vs-390.png` · `v12925-tut-seah-390.png` (직접 열어 얼굴·머리카락·의상·라켓 확인) · `downloads/v12925-verify.json`.
- 남음/한계: 실기기(A25) 체감·발열 미검증 · SEASON-PLAN 은 문서만(코드 미반영) · VRM 원본 메타 라이선스 플래그(`modification: prohibited`)는 기존 시우/하린과 동일하게 보존(추가 확인 필요).

- **배포**: 커밋 `ad69242` → `main` 푸시 완료(9e3854a..ad69242) · GitHub Actions `pages-build-deployment` **53294096026 success**.
- **라이브 스모크 PASS**: 두 URL(`/court-smash/` · `/badminton-rally-3d/`) index·sw.js **1.29.25**(`?v=1.29.24` 잔존 0 · `id="bi-photo"`/`id="bi-who"` 존재 · sw `VERSION '1.29.25'` · 초상화 5장 DEFERRED · 보스 VRM 프리캐시 0) · 라이브 해시 = 로컬: `app.min.js` `a255c13fecd3…` · `i18n.min.js` `588cf1b6240c…` · `style.min.css` `2c2a4845a1df…` · `index.html` `0c65097c2d07…` · `vrm-avatar.js` `9956ce10ae21…` · `sw.js` `b62acdf36b05…` · 두 URL `assets/vrm/boss_seah.vrm` 200(3,496,124B = 로컬) · `boss_yerin.vrm` 200(3,156,800B) · `boss_seah.webp` 200(25,226B) · `boss_yerin.webp` 200(20,390B).

## v1.29.24 — 2027-01-02 (토요일 🎓 튜토리얼 전면 재제작 · 💰 전 파츠 가격표 통일 · 🚨 6점 인터벌 카메라 가림 수정)

### 🎓 1) 튜토리얼 전면 재제작 — "한 번에 이해되는 3막" (`"튜토리얼 잘좀해봐"` `"개이상해"` `"1번 튜토리얼좀 잘깍아봐"`)
- **옛 떠다니는 손가락 가이드(👆 rAF 추적·`#ob-finger`/`#tut-finger`) · 다중 설명 박스(`#tut-pad`·`#tut-tip`·`#tut-label`·`#tut-hintline`·`#onboard` 카드)를 DOM·JS·CSS 에서 전부 제거**하고 처음부터 새로 설계.
- **1막 · 5구질 코트 실습** (`js/config.js` `TUTORIAL_STEPS` 5단계 · `js/main.js` `tutorialEnterStep/launchTutorialBall/tutorialHit/tutorialServe/tutorialClearStep`)
  - 상단 **1줄 진행 바**(`#tw-bar`: `1/5 서브 · 위로 쓱!` + 5칸 진행 세그먼트 — 완료=민트/현재=노랑) · 우상단 **[건너뛰기] 항상 노출**(`#tut-skip`) · 실패 시에만 **한 줄 힌트**(`#tw-hint`) · 성공 시 **✅ 배지**(`#tw-ok`)+**경쾌한 차임**(`js/audio.js` `chime(level)` 신설: 3음 아르페지오 · `sfx.stat.chime`).
  - 코트 위 **부드러운 반투명 스와이프 화살표**(`#tw-arrow` · 점이 방향으로 흐르는 `twDotUp` 애니메이션 · 살살=민트/세게=주황/스매시=주황 ↓ · `left 21%`로 선수·조이스틱과 겹침 0).
  - `1/5 서브` **위로 쓱!** (1회 성공 = `serveLong` 즉시 통과 ✅) → `2/5 클리어` **위로 깊게 쭉!** → `3/5 드롭` **앞으로 살살 톡!** → `4/5 언더` **낮은 공, 아래에서 위로!**(네트 앞 낮은 공 · 프런트 존 강한 위 스와이프) → `5/5 스매시` **높이 뜬 찬스볼, 아래로 팍!**(높은 찬스볼 · 스매시 성공 시 `스매시 성공!` 콜아웃+콤보, 접촉 높이 ≥1.5m).
  - **1회 성공 즉시 통과**(성공 배지+차임 → 0.72~0.95초 뒤 다음 구질) · 실패는 힌트+**더 느린 공**(×0.88 · 하한 0.34)으로 한 번 더 · **3회 연속 빗나감·제한 시간 초과 시 '좋아요! 다음으로!'**(막힘 0 · `TUTORIAL_AUTO_PASS_MISS = 3`).
- **2막 · 상자 열기 체험** (`onboardAfterTutorial` → `onboardChestTap` → `onboardOpenChest` → `onboardAfterChest`)
  - 완료 보상(🔑 열쇠 1 + 🪙 150G + ✨ 일반 파편 8 + **일반 상자 1개**) 지급 후 로비로 → **받은 일반 상자 슬롯만 밝게 스포트라이트**(`#ob-spot` 4분할 딤 + `#ob-sp-ring` 펄스 링 · 대상 rect 그대로 ±1px) + 말풍선 **`방금 받은 상자를 눌러 열어 보세요!`** → 실제 슬롯 버튼 **1탭 → 확인 모달 없이 바로 개봉**(`openChestSlot(slot, {instant:true, guaranteePiece:true})`) → 기존 v1.29.23 개봉 히어로 연출 그대로 → `확인`.
  - 일반 상자에서 **신규 파츠 1개 100% 확정 지급**(`save.onboard.giftPieceId` · 실패 시 폴백 지급으로 soft-lock 0).
- **3막 · 가방 장착 체험** (`onboardBagTap` → `onboardBagTab` → `onItemEquipped`=`onPieceEquipped`)
  - 하단 **🎒 가방 버튼 스포트라이트** + **`🎒 가방에서 받은 파츠를 장착해 보세요!`** → **`🧩 내 파츠` 탭 스포트라이트** + **`🧩 내 파츠 탭을 눌러요!`** → **받은 파츠 카드**(`data-ob-gift="1"` · 목록 맨 앞 · 시안 글로우 `.ob-gift-pc`) 스포트라이트 + **`👆 받은 파츠를 눌러 바로 장착!`** → **1탭 장착** → **`🎉 준비 완료! 이제 D조 매치에 도전해 보세요!`** + 자유 플레이 전환.
  - 스포트라이트는 `pointer-events:none` + 0.2초 간격 위치 갱신(대상 버튼은 그대로 1탭) · 2·3막에도 우상단 **[건너뛰기]**(`#ob-sp-skip`).
- **저장·재방문**: 완료/건너뛰기 모두 `save.flags.tutorialDone`(+`onboardDone`) 저장 → **재방문·새로고침 후 0건 재등장**. 건너뛰기는 `tutorialSkipped=true` · 보상은 완주 시에만(1회).
- **재실행 튜토리얼**(설정·로비 배너): 5구질 · 강제 아님 · 완료 모달 `5구질 다시 완주 성공!` → `확인`.
- **i18n**: `v1.29.24 DICT 추가` 32항목(5구질 큐·한 줄 힌트·✅ 문구·스포트라이트 말풍선 4종·완료/건너뛰기 토스트·`5구질` 문구) + `SKIN_HOWTO` 새 가격 문구 5종 ko/en · EN 큐는 320에서도 말줄임 0이 되게 짧게(`Smash it down!` 등).
- 320×568: 진행 바·건너뛰기 겹침 0 · `cue` 말줄임 0(≤340px 폰트/간격 조정) · 화살표·말풍선·링 화면 안 · 가로 넘침 0.

### 💰 2) 전 파츠 가격표 통일 — 승우 님 확정 `"일반 1000 / 고급 2000 / 레어 5000 / 에픽 10000 / 레전드 20000"` `"ㄱㄴ당고"`
- `js/config.js` **`PART_PRICE_BY_GRADE = { c:1000, n:1000, a:2000, r:5000, e:10000, l:20000, h:20000 }` + `partPriceOfGrade()`** 신설 → `PARTS` **106줄 전수 재산정**(일반 1,000G ×4 · 레어 5,000G ×52 · 에픽 10,000G ×31 · 레전드 20,000G ×13 · **기본 제공 0G 6줄 유지**) · 옛 60/150/320/560 직구 가격표 제거.
- `BODIES`: 파워 77 `0G` 유지 · 에어로·컨트롤 `5,000G` · 스매시 맥스 `10,000G`.
- `js/store.js`: **`DAILY_SHOP_PART_PRICE = PART_PRICE_BY_GRADE.n` (1,000G)** · `DAILY_SHOP_VER = 2`로 옛 500G 캐시 무효화 · 열쇠 칸 유지(에픽 🔑15 / 전설 🔑35) · 조각팩 3,500/6,000 유지.
- `SKIN_HOWTO`: `오늘의 상점(1,000G)` · `(2,000G)` · `(5,000G)` · `(🔑15 · 10,000G)` · `(🔑35 · 20,000G)` + `i18n.js` EN 자리표시(`#G`) 정합.
- 상점 UI 칸·**3D 미리 입어보기 가격 `🪙 1,000`** · 잔액 부족 안내 `필요 1,000 / 보유 120`.

### 🚨 3) 6점 인터벌 카메라 하얀 벽(네트) 가림 수정 (`v1.29.23` 캡처 눈검증에서 발견)
- 원인: `a:-0.30, d:2.65` → 카메라 z = P.z + 2.53 ≈ **-0.07 로 네트(z=0) 안에 들어가** 흰 그물·배너가 화면 위 70%를 덮음. 게다가 `트로피 닦는 중` 말풍선·하단 `서브` 패널이 겹침.
- 수정(`showInterval`): 카메라 z 를 **NAV = -0.45(네트 앞 내 진영) 이하로 제한** · `fov 46` · 선수 위치별 3단 — 기본 3/4 전방(`a -0.30, d ≤ 2.65`) / 중간(`a -1.15, dz +0.22, d ≤ 2.3`) / 네트 앞(`a -1.55, dz +0.05, d ≤ 2.4`) + `maxZ` 가드 유지 · 시선을 물병 든 손 쪽(+z)으로 살짝 이동(`tz`)해 얼굴·물병이 함께 프레임에.
- 인터벌 재생 중 **하단 `서브` 패널 숨김**(`ui.showServe(false)` · 세트브레이크 포함) · **AI 도발 말풍선 제거** + `updateEmoteBubbles` 에 `restSeq/setbreak` 가드(감정 말풍선 0).
- 실측(390 · 실내 기본/‑1.5/‑0.6 · 해변 · 네온 · 320): 카메라 z -0.45~-0.50 · 중앙 띠 흰 픽셀 최대 **0.17**(이전 0.6~0.7) · 얼굴 피부 픽셀 0.23~0.45 · **시우 얼굴 + 250mL 스포츠 물병 + 접힌 스포츠 타월 전부 선명 · 장애물 0** · 서브 패널 숨김 · 말풍선 0.

### ✅ 검증 (`test/verify-v12924.py` **10/10 PASS** · 151.3s · 콘솔·pageerror 0)
- `Z1` 버전 1.29.24 통일(원본·court-smash·dist 3곳 · dist 에 1.29.23 잔존 0) · `Z2` static_scan_12913 js 29 · 주석 5,434 · 흡수 0 · 구문 0 · 미선언 0 · `Z3` dist == court-smash 전 파일 sha256 동일 · `Z4` 소스·산출물 불변식 22종(가격표·PARTS 106·BODIES·오늘의 상점 1,000·SKIN_HOWTO·5구질 단계/문구·옛 가이드 제거·새 가이드/스포트라이트 DOM·건너뛰기·차임·인터벌 가드).
- `A` 390 3막 실전 완주(실제 스와이프·탭): 5구질 `serveLong → clear → drop → under → smash(contactY 2.14 · zone front/mid)` 1회 성공 즉시 통과 · ✅·차임 1→4 · 진행 바 `cxxxx→ddddc` · 2막 스포트라이트(슬롯 rect ±1px·링 ±8px·말풍선 위쪽) → 1탭 개봉(키 1→0 · 파츠 확정 · 확인 모달 0) → 히어로 중심 오차 0.0px → 3막 가방/내 파츠 탭/카드(맨 앞·화면 안) 1탭 장착 → 축하 토스트 → 새로고침 0건.
- `B` 320×568: 5단계 진행 바·건너뛰기 겹침 0 · cue 말줄임 0 · 화살표·링·말풍선·건너뛰기 전부 화면 안 · 넘침 0 · 실제 탭으로 2·3막 진행.
- `C` 건너뛰기·저장·재실행: 1막 [건너뛰기] → `tutorialDone+onboardDone+skipped` · 새로고침 0건 / 오구질 1회 힌트 `조금 더 세게, 길게!` · 3회 연속 빗나가면 다음 구질 / 2막 [건너뛰기] → 온보딩 종료 / 재실행 5구질·완료 모달.
- `D` 가격표: 등급표 7키 · PARTS 106줄 불일치 0 · 0G 6개 · BODIES 4종 · 오늘의 상점 6칸(파츠 1,000G · 열쇠 15/35 · 조각 3,500/6,000) · 상점 칸 `1,000` · 3D 미리보기 `🪙 1,000` · 부족 안내 · SKIN_HOWTO ko/en 5종.
- `E` 인터벌 6케이스(위 3) · `F` 회귀 0(내 파츠 탭 5탭·보유 6/172·1탭 장착 · 상점 3D 미리보기 mounted 50 calls·차감 0 · 상자 히어로 중심 195.0=195.0·윙 opacity 0·파츠 로드 · `#land-ind` 없음 · `hit-tag` 아웃 사유만).
- 캡처: `downloads/v12924-tut-1-serve-390.png` · `v12924-tut-3-drop-390.png` · `v12924-tut-5-smash-390.png` · `v12924-tut-6-open-chest-390.png` · `v12924-tut-7-equip-bag-390.png` · `v12924-interval-drink-390.png` · `v12924-interval-wipe-390.png` (전부 직접 열어 눈검증).
- **배포**: 커밋 `5eba46a` → `main` 푸시 완료 · GitHub Actions `pages-build-deployment` **53286187525 success**.
- 라이브 스모크 `live_smoke24.py` **8/8 PASS**: 두 URL(`/court-smash/` · `/badminton-rally-3d/`) index·sw.js `1.29.24`(이전 1.29.23 잔존 0) · 라이브 해시 = 로컬 `app.min.js` `fa50605391…` · `i18n.min.js` `6db60d9e3b…` · `style.min.css` `6ca879f44c…` · `index.html` `e154802f66…` · `vrm-avatar.js` `6ba90e2979…` (+ `badminton-rally-3d` 원본 `main.js` `bd12fecb26…` · `ui.js` `1f9214c181…` · `config.js` `5918639afa…` · `i18n.js` `d7b3ed24ff…` · `style.css` `1c82f01ab7…`) · 라이브 튜토리얼 1막 `1/5 서브 위로 쓱!`(진행 cxxxx·화살표·[건너뛰기]·옛 가이드 0) → 2막 상자 스포트라이트 → 슬롯 1탭 개봉(키 22→21·파츠 지급) → 3막 가방 스포트라이트 → 건너뛰기 완료 · 가격표 106줄 불일치 0·오늘의 상점 1,000G · 라이브 인터벌 카메라 fov 46·maxZ -0.45·카메라 z -0.45·머리 [209, 333]·물병 표시·중앙 띠 흰 픽셀 0.025·서브 패널 숨김·말풍선 0 · 콘솔·pageerror 0

## v1.29.23 — 2027-01-02 (토요일 🔥 실기기 플레이 피드백 6종 일괄 개선)

### 🧑‍🤝‍🧑 승우 님 직접 제보(실기기 영상 + 문장) 6가지 — 전부 반영·실측 검증
1. **`6점 인터벌` 알림 카드가 얼굴·머리·손을 가림** → 점수판 바로 아래 **슬림 2줄 배너**(390: 337×53px · 점수판과 5px 간격 · 320: 278×49px · 점(dots) 숨김 · 문구 `체력 20% 회복 · 숨 고르기` / `체력 20% 회복 · 곧 다음 랠리`)로 재배치 · 캐릭터 머리끝 위로 겹침 0.
2. **250mL 스포츠 물병 + 예쁘게 접힌 스포츠 타월 + 실제 같은 모션** — `js/athlete.js` 소품 전면 재모델링(250mL 17cm 비율: 반투명 아이스 블루 바디 + 안쪽 물 수위 + 화이트 라벨 띠 + 민트·네이비 라인 + 네이비 캡 + 화이트 스포츠 주둥이 / 3겹 캡슐 접힘 + 민트·네이비 스트라이프 밴드 타월) · **원인**: 절차형 `body`(body.visible=false)에 붙어 있어 VRM 시우·하린에게는 소품이 아예 렌더되지 않았음 → `js/vrm-avatar.js` **소품 프록시**(`_attachProps`/`_syncProps`, 지오메트리·재질 공유 · 매 프레임 Athlete 소품 월드 변환 복사) + 왼손 주먹 포즈(`restA → fist`).
   - `drink`: 팔을 V자로 꺾지 않고 어깨 52° 앞 · 팔꿈치 100° 접어 **물병 캡을 입에**(캡-입 거리 실측 0.000m · 기울기 0.52rad · 꿀꺽 4회 · 고개 젖힘 · 라켓 팔은 허리 옆 힘 뺌).
   - `wipe`: 수건을 쥔 손을 이마로 올려 **이마 → 관자놀이 → 볼/턱** 곡선(이마 거리 0.001m · 좌우 스윕 0.149m · 하강 0.087m · 머리 관통 0 · 고개 숙임).
   - 인터벌 카메라를 라켓 손 쪽 3/4 측면(`a:-0.30, d:2.65, h:1.50, lookY:1.30, fov:39`)으로 바꿔 얼굴·물병·수건이 한눈에 보이게.
3. **상자 개봉 완료 시 상자 소멸 + 그 자리에서 보상 아이템이 솟아오름**(추가 지시: `"상자 까면 상자 사라지고 상자안에서 나오는것처럼 상자위치에 템이떠야해"`) — `#chestopen.co-sum-mode` 로 `.co-stage` 자식(상자·빛·윙·별가루) 페이드아웃 + 새 `#co-loothero` 가 `.co-stage` 정중앙(±0px)에서 스케일 바운스(`clhPop`) + 등급 후광·광선으로 크게 표시(3D 파츠 클로즈업 / 라켓 / 아이콘 · 이름 알약). 프리미엄 금빛 윙 폭발이 끝난 **0.48초 뒤** 전환해 윙 연출 보호 · 390 첫 보상 카드 잘림 방지(미세 스크롤 30px 미만 무시).
4. **가방 `🧩 내 파츠` 탭 신설**(`"내파츠가 뭐있고 선택하는창이 없다"`) — 5탭 한 줄(라켓·스킬·코트·의상·내 거트·**내 파츠**) · 부위 필터 칩 `전체/프레임/거트/그립/샤프트`(보유 수) · **보유 파츠만** 3D 클로즈업 카드(부위·등급 배지 · 스탯 · 패시브 · `장착 중`/`장착하기` · `🔍 3D로 보기`) · 카드 1탭 **장착**, 장착 중 카드 재탭 **해제**(`unequipSkinPiece` 신설: 그 슬롯 기본 파츠 복귀 + `equippedParts[part]=''` 표식으로 기본값과 같은 파츠가 되살아나지 않게) · 빈 상태 안내 `상자나 상점에서 파츠를 모아보세요!`.
5. **상점 파츠 → 내 라켓 3D 미리 입어보기**(`"상점에서 바로 구매 되는게 아니라 내파츠랑 미리 조합해볼수있게 3D화면뜨고 사게 하는거 어때?"`) — 오늘의 상점 파츠 칸 탭 시 **차감 없이** `#shop-tryon` 모달: 내 현재 장착 라켓(`racket()`) + 이 파츠 합성 cfg 를 BM.racket3d 로 즉시 렌더(`viewer.openTryOn` · `setFit(0.92)` · 360° 드래그 회전 · `🏸 스매시 테스트` · `↺ 시점`) · 현재 대비 **스탯 변화**(`스매시 0% → +5% ▲ +5%` 등) · 가격(🪙 500 / 🔑 15) · 잔액 부족 시 버튼 비활성+안내(골드/열쇠) · `구매하기` → 기존 `buyDailyOffer` 그대로(성공 시 3D 유지 + `바로 장착` 버튼 전환 → 장착·모달 닫힘·엔진 반납). 조각팩·보유 파츠는 기존 동작 유지.
6. **아웃 예상 칩 + 구질 이름 배너 완전 삭제**(`"아웃예상은 없애고"` → `"걍 둘다없애자"`) — `#land-ind` DOM 자체 제거(HTML·JS·DOM 0) · `ui.hitTag(shotLabel…)` 구질 이름 배너 호출 제거(크로스 드롭·점프 컷·스매시…) · **유지**: `점프!`/`찬스!`/`PERFECT`/`POINT` 콜아웃 · km/h · 6점 인터벌 · 득점/세트 표시 · 아웃/네트/서브폴트 사유 `hit-tag` · 훈련장 피드백.
- **i18n**: `v1.29.23 DICT 추가` 35항목(인터벌 슬림 배너·`INTERVAL 1/2 · 물 마시기`·`1 물 마시기`·내 파츠 탭/칩/배지/안내·상점 미리보기 제목·스탯·부족 안내 등) ko/en · EN 잔존 한글 0 실측.
- 버전 동기화 `1.29.22→1.29.23`(js 20종·css·index.html·sw.js·privacy.html·package.json) · esbuild 재빌드 · dist → `court-smash/` 동기화(diff 0 · 258파일 sha 동일).

### ✅ 검증 (`test/verify-v12923.py` **15/15 PASS**)
- `Z1` 버전 1.29.23 통일 · `Z2` static_scan_12913 js 29 · 주석 5,431 · 흡수 0 · 구문 0 · 미선언 0 · `Z3` dist == court-smash 전 파일 sha 동일 · `Z4` 소스·산출물 불변식.
- `A` 인터벌 슬림 배너 390/320: 점수판 아래 5px · 337×53px(≤74) · 점 숨김 · 머리끝 위 겹침 0 · `INTERVAL 1/2·2/2` · 넘침 0.
- `B` 물병·수건 실동작 390/320: 원거리 실측(캡-입 0.000m · 기울기 0.52 · 꿀꺽 4회 · 이마 0.001m · 스윕 0.149m · 하강 0.087m · 머리 관통 0 · VRM 프록시 표시).
- `C` 상자 완료 390/320: 상자·윙 opacity 0 · 히어로 정중앙 ±2px · `clhPop` · 파츠 클로즈업 로드 · 카드 3장·요약·확인 유지 · 넘침 0.
- `C-reg` v1.29.22 회귀 22스텝: 상자 중심 ±2px · 윙 `co-wings`/opacity 0/absolute/중앙/clip none · 승급 반전 발동 · `C-reg2` 프리미엄 3종 폭발 시 금빛 픽셀 52,978 · 검은 픽셀 0 · 중심 ±2px.
- `D` 내 파츠 390/320: 5탭 한 줄 · 보유 12/172 · 칩 카운트 · 카드 12장 로드 · 넘침 0(말줄임만) · 거트 필터 3 · 재탭 해제(기본 `power77`) · 장착 · 3D 보기 · 빈 상태.
- `E` 상점 3D 미리보기 390/320: 칸 탭 차감 0 · 3D 마운트(calls>5) · 가격·스탯 변화 · 스매시 테스트(true) · 드래그 360° 회전(yaw -0.46→+0.93) · 부족 비활성+안내(골드/열쇠) · 구매 6120→5620·`바로 장착`·3D 유지 · 장착→닫힘·엔진 반납 · 상점 닫기 정리.
- `F` 깨끗한 코트: `#land-ind` 없음 · 실제 스와이프 타구(스매시) 후 1.1초 구질 이름 배너 0회 · `hit-tag` 는 아웃 사유 때만 표시.
- `G` EN 번역(인터벌·내 파츠·상점 미리보기) 한글 잔존 0 · `T` 전 시나리오 콘솔·pageerror 0 · `H` 캡처 6장 저장.
- 캡처: `downloads/v12923-interval-drink-390.png` · `v12923-interval-wipe-390.png` · `v12923-chest-summary-390.png` · `v12923-bag-myparts-390.png` · `v12923-shop-3d-tryon-390.png` · `v12923-clean-court-390.png`.
- **배포**: 커밋 `a3f6d72` → `main` 푸시 완료 · GitHub Actions `pages-build-deployment` **53279063149 success**.
- 라이브 스모크 `live_smoke23.py` **7/7 PASS**: 두 URL(`/court-smash/` · `/badminton-rally-3d/`) index·sw.js `1.29.23`(이전 1.29.22 잔존 0) · 라이브 해시 = 로컬 `app.min.js` `85e3a477602f…` · `i18n.min.js` `e37c9663de87…` · `style.min.css` `53bcc005f83f…` · `index.html` `044bddefa81e…` · `vrm-avatar.js` `21094ee3da38…` · privacy 양쪽 `v1.29.23` · 라이브 390: 상자 완료 → 히어로 opacity 1·`clhPop`·중심 195.0 vs 195.0·상자 opacity 0·`#land-ind` 없음·내 파츠 탭 · 상점 3D 미리보기 mounted(calls 50)·스탯 2종 · 인터벌 카드 top 62(점수판 하단 56)·높이 53·머리 y 348·물병 표시 · 콘솔/요청 오류 0. (`downloads/v12923-live_smoke.json`)

## v1.29.22 — 2027-01-02 (토요일 🚨 긴급 핫픽스 — 상자 왼쪽 밀림·검은 날개 SVG)

### 🚨 실기기 제보 — 레어 상자 개봉 중 상자가 카드 왼쪽 밖으로 절반 잘리고, 가운데 검은 날개 SVG(+노란 점 2개)가 보임
- **제보 캡처**: `attachments/2027-01-02/1000017220-b21a22942b0048aa913e8e7a4f76c8b9.jpg` — `남은 보상 2 → 1` · `남은 2장` · `탭해서 상자를 까요! (남은 2번)`(레어 상자·일반 등급, 2탭) 상태.
- **원인 규명(헤드리스 재현으로 확정)** — 게임이 레어 상자에 윙을 켠 것이 아니었습니다(JS `_chestBurst` 는 `def.premium` 일 때만 `co-wings show`; 레어 개봉 중 `wingsClass='co-wings'·wingsShown=0` 실측).
  1. **서비스워커 옛 캐시 + 새 HTML 버전 섞임**: 화면 이동(HTML)은 network-first 라 서버의 새 `index.html`(SVG 윙 div 포함)이 오지만, 구버전 서비스워커가 정적 파일을 `cache.match(req, { ignoreSearch: true })`(v1.28.84~)로 옛 캐시에서 돌려줘 **v1.29.07 이하 `style.min.css` 에는 `.co-wings` 규칙 자체가 없었습니다**(`git show 8d73813:badminton-rally-3d/css/style.css | grep -c co-wings` = 0).
  2. → `#co-wings` 가 `position:static · opacity:1` 인 채로 `.co-stage`(flex)의 한 칸을 차지: `.co-artwrap`(154.6px) + 윙(320px) = 474.6px 이 스테이지 312px 보다 커서 좌우 -42px 씩 넘쳐 **상자가 왼쪽으로 밀려 잘리고**(재현: artwrap 중심 194.9→72.3px · 윙 중심 195→271px · CSS 의 `.co-wings/.cw-*` 규칙 22개를 지운 헤드리스 캡처가 제보 스샷과 동일), 윙은 항상 노출 + `<path>` 기본 fill(검정)에 노란 코어 원만 인라인 `fill="url(#cwCore)"` 로 보임 → 제보 스샷의 검은 날개 + 노란 점 2개.
  3. **현재 CSS 에도 있던 잔여 결함**: v1.29.09 에서 SVG 윙으로 바꿀 때 옛 폴리곤 규칙 `.co-wings .cw-l/.cw-r { clip-path: polygon(...) }` 이 그대로 남아 SVG `<g class="cw-l">` 에 걸림 → 깃털이 각진 조각으로 잘려 보였습니다(`getComputedStyle(g).clipPath` = polygon 실측).
  4. **외부 CSS `url(#…)` 참조**: `fill: url(#cwGold)`(윙)·`fill: url(#llFill)`(로비 로고 COURT SMASH) 을 CSS 에서 빼고 SVG 태그 인라인 속성으로 이동 — CSS 파일 URL 기준으로 해석돼 `<defs>` 를 못 찾는 WebView 에서도 안전.

### 🛠 수정
- **`index.html` 윙 마크업(제보 상태 근절)**: `#co-wings` 에 인라인 `style="position:absolute;left:50%;top:44%;width:320px;height:180px;margin:-90px 0 0 -160px;z-index:5;opacity:0;pointer-events:none"` · `<g class="cw-l/cw-r" opacity="0">` · `<path fill="url(#cwGold)">` 8개 · `<circle … opacity=".85">` 2개. → **CSS 에 .co-wings 규칙이 전혀 없어도** 상자는 항상 정중앙, 윙은 항상 숨김(표시는 `.show` 애니메이션만 담당 — 애니메이션이 인라인 opacity 를 덮음) + 금빛 유지. 로비 로고 `<text>` 에도 `fill="url(#llFill)"` 인라인.
- **`css/style.css`**: `.co-wings` `position/left/top` `!important` · 옛 폴리곤 규칙을 `i.cw-l`/`i.cw-r` 로 한정(clip-path 가 SVG `<g>` 에서 해제) · `.co-wings .cw-svg path { fill: url(#cwGold); }` 제거 · ≤340/낮은 화면 `.co-wings` 280px 크기 `!important`(인라인 스타일을 미디어 쿼리가 이기도록) · `--llFill` CSS fill 제거 · `:root { --cs-css-ver: v1.29.22; }` 버전 표식 추가. (css 내 `url(#…)` 잔존 0)
- **`index.html` 자가 점검 스크립트**: CSS 의 `--cs-css-ver` 가 HTML 버전(`v1.29.22`)과 다르면(옛 서비스워커 캐시 → 새 HTML + 옛 CSS) SW 업데이트를 걸고 `controllerchange`/설치 상태/최대 6초 뒤 **세션당 1회만** 새로고침. 정상 CSS 면 아무 동작 없음.
- 버전 동기화: js 20종 · css · index.html · sw.js(v1.29.22) · privacy.html · package.json → `1.29.21→1.29.22` · esbuild 재빌드 · dist → `court-smash/` 동기화(diff 0).

### ✅ 검증 (`test/verify-v12922.py` **14/14 PASS** · 145s)
- `Z1` 버전 1.29.22 통일(원본·court-smash·dist) · `Z2` `static_scan_12913` js 29 · 주석 5,371 · 흡수 0 · 구문 0 · 미선언 0 · `Z3` 윙 마크업·CSS 인라인 안전 · `Z4` dist == court-smash 6파일 · min CSS 반영.
- `B1` 일반·레어 상자(제보 상태 그대로)·고급·레어·에픽·전설·히든 등급 × **390×844 / 320×568 / 412×915** 전 단계 **102스텝**: `#co-artwrap` 중심 X == `.co-stage` 중심 X **최대 오차 0.0px** · 윙 클래스 `co-wings` 고정·opacity 0·`wingsShown 0`·윙 박스도 스테이지 정중앙·`position:absolute`.
- `B1b` 윙 `<g>` `clip-path` 전 스텝 `none` · `B1c` 모든 등급 요약까지 완주.
- `B2` 승급 반전(Fake-out) 레어·에픽·전설·히든: `weak → hold → pang` · `fakeout.fired true`·`to=`등급 · 윙 미노출.
- `B3` 프리미엄 박스 3종(챌린저·프로·그랜드마스터): 개봉 전 윙 숨김 · 폭발 때 `co-wings show`(opacity 0.90) · clip none · **금빛 픽셀 4천+ · 검은 픽셀(R<40,G<40,B<40) 0** · 상자·윙 중심 == 스테이지 중심 ±2px.
- `B4` 320×568: ≤340 미디어에서도 윙 280×158px·정중앙·금빛 40,543px·검은 픽셀 0.
- `B5` 구버전 CSS 캐시 재현: CSS 에서 `.co-wings/.cw-*` 규칙 22개를 전부 제거해도 인라인 스타일만으로 상자 정중앙(±2px)·윙 absolute·opacity 0 (예전엔 왼쪽으로 밀리고 검은 윙 노출).
- `B6` 캡처: `downloads/v12922-chest-rare-390.png`(레어 탭 중 · 중심 오차 0.0px · 윙 opacity 0) · `downloads/v12922-chest-premium-wings-390.png`(프리미엄 금빛 윙) · `downloads/v12922-chest-open-320.png`(320 일반 · 중심 오차 0.5px).
- `B7` `--cs-css-ver="v1.29.22"` · 로비 로고 인라인 `fill="url(#llFill)"` · 자가 새로고침 미발동 · `T6` 전 시나리오 콘솔·페이지 오류 0.
- 원본(비압축 `/badminton-rally-3d/` 경로) 스모크도 동일: 레어 상자 중심 194.9 vs 195 · 윙 opacity 0 · 오류 0.
- **배포**: 커밋 `6c0e076` → `main` 푸시 완료 · GitHub Actions `pages-build-deployment` **53269552985 success**.
- 라이브 스모크 `live_smoke22.py` **7/7 PASS**: 두 URL(`/court-smash/` · `/badminton-rally-3d/`) index·sw.js `1.29.22` · 라이브 `app.min.js` sha256 `3ec5583ea25a…` · `i18n.min.js` `3f290ca29257…` · `style.min.css` `582d8f3647b8…` · `index.html` `93eaa260c6ba…` = 로컬과 동일 · privacy 양쪽 URL(불꽃민턴·csw42060713@gmail.com·한/영·v1.29.22) · **라이브 레어 상자 탭 중: 상자 중심 195.0 == 스테이지 195.0 · 윙 opacity 0 · wingsShown 0 · cssVer v1.29.22 · 콘솔/요청 오류 0**(두 URL 모두) · **라이브 프리미엄 그랜드마스터 금빛 윙: clip none · 금빛 52,720px · 검은 픽셀 0 · 중심 195.0** · 캡처 `downloads/v12922-live-court-smash.png` · `v12922-live-badminton-rally-3d.png` · `v12922-live-premium-wings-390.png` · `v12922-live-lobby-*.png` · 결과 JSON `downloads/v12922-verify.json` · `v12922-live_smoke.json`.

## v1.29.21 — 2027-01-02 (토요일 🔍 출시 전 최종 미세 마감 — EN 복수형/3D 뷰어 마감 · 오디오 최악 겹침 클리핑 0 · HUD/결과 390·320 실측 · 리소스·privacy 정합)

### 🌐 EN 복수형·문구 마감 — `1 hits` / `1 wins` / `1 days` / `1 coins` / `1 shards` / `1 boxes` 고정 복수형 전수 정리
- **발견**: EN `translateText` 로 단수 입력을 넣어 보니 `최장 랠리 1타 → Longest rally 1 hits`, `1연승 → 15-win streak in 1 more wins`, `열쇠 1개 획득 → 🔑 Got 1 keys! (owned 4)`, `칭호 1개 → titles 1`, `출석 1일 더 → 1 more days`, `1 조각 → 1 shards`, `+1 코인 → +1 coins`, `보상 1장 → Reward 1장`(규칙 선점) 등이 그대로 나왔습니다.
- **수정(`js/i18n.js` DICT + RULES)**:
  - 연승 문구 3항목: `(#-win streak in # more wins · 🔑+#)` → `(#-win streak · # more to go · 🔑+#)` · `Streak # · #-win streak · # more to go · tap for keys` · `🔥 Current streak # · #-win streak · # more to go → 🔑 Key +#` → 1승 남아도 `1 more to go`.
  - 최장 랠리: `Record #W #L · best rally #` · `Longest rally: # · …` · `Longest rally: # — …` · DNA 요약 `… · hits #` → `1타 → best rally 1 / Longest rally: 1 / hits 1`.
  - `🔑 Key +#! (owned #)` · `Cleared #/# · titles #` · `📅 Attendance days left: # (now on day #)`.
  - RULES 단수 처리: `1 more attendance day` · `1 shard + NG`(소진 전환 포함) · `+1 coin` · `Mission complete! +1 coin` · `Stats reset (+1 coin)`.
  - `보상 N장` 규칙 선점 수정(RULES14 `보상 (?!\d+종|\d+장)`) → `보상 1장 → 1 reward`, `3장 → 3 rewards`.
- **공유 카드(`js/card.js`)**: `Best rally 1 shots → 1 shot`, `1 trophies → 1 trophy`.

### 📱 EN 잔존 한국어 — 전술 미션 · 3D 뷰어 · 인게임 아웃 칩 · 스킬 시전 표시
- **전술 미션**: `무범실 5연속 → 5 clean points in a row`, `범실 없이 연속 5득점 달성 → Score 5 points in a row without an error` + 상위 리그 전술 6항목(`3구 압박 15회` · `코너 흔들기 20회` · `수비→역습 10회` 등) EN 추가.
- **3D 뷰어**: 라켓 스킨 43종 설명(desc) + 힌트(hint) 86문장 EN 신규 번역(DICT ADD21 98항목) · `✦ 속성 진화 …` 접두 합성 규칙 · `드래그로 360° 회전 · 톡 치면 스매시 (셔틀릭스 3D와 같은 조작)` · 미보유 `🔒 … — get it from a chest to equip` → 뷰어 EN 잔존 0.
- **인게임**: 착지 아웃 칩 `아웃 예상 4.2m → Out · 4.2m` · 스킬 시전 `질풍스텝 시전 중... → Gale Step casting…` · `상대 … 시전 중... → Opponent … casting…` · aria `시전 중/쿨타임 N초` 규칙.
- **화면 스윕(390/320 × 26상태)**: 로비·혜택(출석/전술)·도전·트로피 로드·훈련장·파편 합성·도감·스킬·설정·상자 개봉·가방(상세/코덱스)·강화·라켓 랩 9탭·상점(위/아래)·3D 뷰어(보유/미보유)·훈련 종료·합성 결과·레벨업 — EN 잔존 한국어 0 · 잘림 0 · 넘침 0 · 겹침 0. 1:1 로비/대기실/결과 EN도 `b_lang_layout.py` 4/4 PASS.

### 🔊 오디오 실측(OfflineAudioContext 48kHz) — 최악 겹침 간헐 1.0 초과 → 상한 0.80로 차단
- **실측**: Sfx 23종(타구 14구질 × 파워 1.0/1.4·진화 3 · UI · 득점 · 상자 개봉 빌드업/승급반전/윙/버스트/임팩트 · 보스 스팅어 · 프리미엄 팡파르 · 스킬 버스트) + `smashsound.js` 8종(기본·불·얼음·번개·아쿠아·용암·셀레스티얼·바닥강타) = 단일 피크 모두 ≤ 0.85. 그러나 **최악 동시 겹침**(스매시 1.4·진화3 + 킬 + 득점 + 환호 + 상자 버스트 + 팡파르 + 보스 스팅어)이 노이즈 버퍼 랜덤에 따라 **1.0365**(>1.0)까지 솟는 것을 확인.
- **수정(`js/audio.js` 한 줄)**: 소프트클리퍼 뒤 출력 상한 `ceiling.gain.value 0.85 → 0.80`(-0.5dB · 단일 타구 최대 ≈0.80). 최악 겹침 **16회 반복 실측 최대 0.9586 · 1.0 초과 0**.
- **미언락 안전**: ctx 생성 전 모든 Sfx 메서드 호출 예외 0 · 첫 터치 후 `AudioContext` running 확인. `smashsound` 피크 최대 0.775(ember) 클리핑 0.

### 📐 인게임 HUD · 결과 390/320 실측 — 넘침·겹침·잘림 0
- 390×844 · 320×568 KO/EN × {서브, 랠리(아웃 칩), 스킬, 점프, 일시정지, 결과, 상세} = 7상태 × 4조합 — 가로 넘침 0 · 버튼/칩 겹침 0 · 텍스트 잘림 0 · 잔존 한국어 0(EN).
- 결과 화면 320: 카드가 세로 스크롤(`overflow-y:auto`)되어 접힘 상태 69px 스크롤로 `상세 보기 ▾` 도달(토글 bottom 547.9 ≤ 568) · 상세 펼침 후에도 넘침 0.
- EN 결과 실제 DOM 단수형 실측: 13연승 + 1승 → `(15-win streak · 1 more to go · 🔑+1)` · 팁 `Longest rally: 1 · one more smash next game!`.

### 📦 첫 로딩 리소스 · privacy.html · 버전 1.29.21
- `sw.js` 프리캐시 참조 254개 누락 0 · `index.html` 참조 10개 · css `url()` 5개 깨짐 0 · 로비 키아트 `assets/lobby-keyart-duo.webp` 130,656B 유지 · 번들 `app.min.js` 1,374,988B(1343KB) · `i18n.min.js` 169,638B(166KB) · `style.min.css` 614,471B(600KB) · `three.module.min.js` 667,702B(652KB).
- `privacy.html`: 개발자 불꽃민턴 · csw42060713@gmail.com · 한/영 섹션 · 시행일 2027-01-01 · 문서 버전 v1.29.21 · 양쪽 URL(og:url badminton-rally-3d/privacy.html · court-smash 아이콘) 유지 — 원본·court-smash·dist 3곳 동일.
- 버전 동기화: js 20종 · css · index.html · sw.js · privacy.html · package.json → `1.29.20→1.29.21` · esbuild 재빌드 · dist → `court-smash/` 동기화(diff 0) · `static_scan_12913` js 29 · 주석 5,371 · 흡수 0 · 구문 0 · 미선언 0.
- 밸런스·규칙·연출 무변경 가드: v1.29.20(`b06fb67`) 대비 실제 코드 diff는 `i18n.js`(EN 문구) · `card.js`(EN 복수형) · `audio.js`(ceiling 0.85→0.80 한 줄) 뿐 — 나머지 js/css/index/sw/privacy/package는 버전 문자열만 변경.

### ✅ 검증
- `verify-v12921.py` **18/18 PASS**(132s): Z1 버전 통일 · Z2 static_scan · Z3 밸런스 무변경 가드 · Z4 리소스/privacy · Z4b dist 반영 · T1 EN 단위 43건 · T1b 스킨 86문장 · T1c 한/영 왕복 · T2/T2b EN 26상태 × 390/320 · T3/T3b 인게임 EN 390/320 · T3c KO 390/320+320 스크롤 · T3d 결과 DOM 단수형 · T4/T4b 오디오 실측·언락 · T5 캡처 11장 · T6 콘솔 0.
- `scratch0102/b_lang_layout.py` **4/4 PASS** (EN 1:1 로비·대기실·카운트다운·결과 잔존 한국어 0 · KO 320 넘침 0 · 콘솔 0).
- 캡처: `downloads/v12921-*.png` (en-lobby-390 · en-tactic-320 · en-chestopen-390 · en-viewer-390 · en-rally-out-390 · en-skill-390 · en-result-390 · en-result-320 · ko-ingame-390 · ko-ingame-320 · ko-result-390).
- 배포: 커밋 `69c3e57` → `main` 푸시 완료 · GitHub Actions `pages-build-deployment` **53264603208 success**.
- 라이브 스모크 `live_smoke21.py` **6/6 PASS**: 두 URL(`/court-smash/` · `/badminton-rally-3d/`) index·sw.js `1.29.21` · 라이브 `app.min.js` sha256 `ce0d0f7f625a36cd…` = 로컬 · `i18n.min.js` `3f290ca29257fd4c…` = 로컬 · privacy 양쪽 URL(불꽃민턴·csw42060713@gmail.com·한/영·v1.29.21) · 로비 키아트 756×1344 로드 · 콘솔/요청 오류 0 · 라이브 캡처 `downloads/v12921-live-court-smash.png` · `v12921-live-badminton-rally-3d.png` · 결과 JSON `downloads/v12921-verify.json`·`v12921-b_lang_layout.json`·`v12921-live_smoke.json`.

## v1.29.20 — 2027-01-02 (토요일 🔍 매일 1:1 점검 — EN 연승 문구 뒤바뀜 번역 수정 · 착지 인디케이터 가장자리 잘림 수정)

### 🌐 EN 모드 연승 문구 숫자 뒤바뀜(오번역) 3항목 — 결과 화면에 "15 wins to a 14-win streak" 로 표시되던 것
- **발견**: 매일 1:1 점검 EN 결과 화면 스캔에서 `#res-streak` 가 `1-win streak (15 wins to a 14-win streak · 🔑+1)` 로 표시(390 캡처 `downloads/daily0102-en-result-host-390.png`).
- **원인**: `js/i18n.js` 숫자 자리표시(`#`)는 한국어 원문의 숫자 순서 그대로 채워지는데, 번역문이 `#연승까지 #승`(목표 연승 → 남은 승)을 반대로 읽어 `# wins to a #-win streak` 로 적혀 있었습니다 → 14연승에서 15승이 남았다는 뜻이 됨(실제는 15연승까지 14승).
- **수정**(`js/i18n.js` DICT 3항목): `(#-win streak in # more wins · 🔑+#)` · `Streak # · #-win streak in # more wins · tap for keys` · `🔥 Current streak # · #-win streak in # more wins → 🔑 Key +#` → 원문 순서 그대로 `1-win streak (15-win streak in 14 more wins · 🔑+1)` · `Streak 3 · 15-win streak in 12 more wins · tap for keys` · `Current streak 3 · 15-win streak in 12 more wins → 🔑 Key +1`.
- 같은 문형이 쓰이는 결과 배지(`#res-streak`)·로비 연승 칩(`aria-label`)·상단 연승 열쇠 배너가 함께 바로잡힙니다.

### 🎯 착지 지점 가장자리 인디케이터가 화면 밖으로 잘리던 것 (390 실측 21px)
- **발견**: 인게임 390 가로 넘침 점검에서 `#land-ind` 칩(문구 `아웃 예상 4.2m` = 118px)이 화면 오른쪽 가장자리에 고정될 때 `left 292.8 → right 411.2`(뷰포트 390)로 21px 넘어가 `4.2m` 의 `m` 이 잘렸습니다(캡처 `downloads/probe-land-390.png`). 하단 기본 문구(`착지 0.0m` 91px)도 8px 넘침.
- **원인**: `edgePlace()` 의 좌우 여백이 두 인디케이터 공통 38px 고정 — 작은 셔틀콕 인디케이터(폭 ~70px)에는 맞지만 긴 착지 칩(폭 91~125px)의 절반(46~63px)보다 작았습니다.
- **수정**(`js/main.js`): `edgePlace(ndc, mBIn, out, mXIn)` 에 좌우 여백 인자를 추가(기본 38 그대로) → 착지 인디케이터만 문구를 먼저 갱신하고, 문구가 바뀔 때만 칩 실측 너비(`offsetWidth`)의 절반 + 4px 를 좌우 여백으로 사용(매 프레임 레이아웃 읽기 0). 실측 390: `right 411.2 → 385.7`(≤390 · `아웃 예상 3.6m` 386.2) · 320: `right 326 → 315.7`(≤320 · 390/320 좌우·깊은 코너 4/4 케이스 모두 화면 안).
- 셔틀콕 인디케이터·셔틀 높이 마커·다른 HUD 는 그대로(밸런스·규칙 변화 0).

### ✅ 검증
- 매일 1:1 점검 재실행(배포 번들 dist): `scratch0102/a_online.py` **12/12 PASS** (2브라우저 실제 WebSocket · 대기실→매칭→서브 유효 대각 착지 **12/12**(최소 여유 0.32m)→리시브→랠리 10타(양쪽 최장 10)→득점/세트 미러→재대결(판 1→2 · 2.7s)→이탈 유예(끊김 배너→3.2s 뒤 「나갔어요」→기권승)→핑 p50 64ms(p95 72)·지터 최대 1.4ms·보간 100.6ms·아바타 최대 점프 0.145m · 콘솔 0) · `b_lang_layout.py` **4/4 PASS** (EN 390/320 로비·대기실·카운트다운·결과·재대결 안내 잔존 한국어 0·잘림 0·겹침 0 · KO 320 넘침 0) · `c_play.py` **10/10 PASS** (3구간 판정 매트릭스 · 실제 스와이프 9구질 · 전위/대각 런지 · 서브/리시브 자세 · 390/320 넘침 0 · 오류 0) · `scratch0102/fix_check.py` **4/4 PASS** · `live_smoke20.py` **9/9 PASS**(라이브 두 URL 버전·수정 반영·1:1 방 생성·오류 0) · `static_scan_12913` 흡수 0·구문 0·미선언 0.
- 캡처: `downloads/daily0102-*.png` · `downloads/probe-land-390.png` · 수정 후 `downloads/v12920-*.png`.

## v1.29.19 — 2027-01-02 (토요일 ✨ 로비 하단 이중 어둠 해소 · 320px 상단 바 겹침 수정 · 전 화면 오류 전수 스캔/수정)

### 🌗 로비 하단 그래픽 이중 어둠(스크림 중첩) 해소 — 사용자 제보 "그래픽 아래 부분이 어두운거 같지 않아?"
- **원인**: `#menu .lobby-keyart .lk-shade`(하단 88~100% 0.94~0.98) 위에 `#menu .menu-wrap` 이 `!important` 로 또 한 번(72% 0.50 → 100% 0.90) 어두운 그라데이션을 겹쳐 `assets/lobby-keyart-duo.webp` 의 밝은 체육관 코트·청록 그라데이션과 캐릭터 하단부가 시꺼멓게 죽어 있었습니다.
- **수정(`css/style.css`)**: 2D 로비 `#menu .menu-wrap` 그라데이션 제거(`background: none !important`) → `.lk-shade` 하나로만 제어. `.lk-shade` 하단을 딥 블루/틸 계열 가벼운 틴트(68% 0.12 → 84% 0.26 → 100% 0.42)로 완화하고 상단 헤더 가독성은 유지(0% 0.80 → 5% 0.34 → 12% 0).
- **3D 로비** `#menu.lobby3d .menu-wrap` 하단도 76% 0.82 → 0.50 · 100% 0.96 → 0.82 로 적정 수준 완화(캔버스 위 가독성 유지).
- 밝아진 코트 위에서 흐릿해진 `빈 칸` 상자 슬롯 대비 보강(bg 0.38 · dashed 0.55 · cs-name 0.94 + text-shadow · ＋ 0.92).
- 키아트 원본 `assets/lobby-keyart-duo.webp` 무수정.

### 📱 320px 로비 상단 바 겹침 수정
- **원인**(v1.29.18 캡처 `downloads/v12918-lobby-320.png`): `.v78-id`·`.top-wallet` 이 flex 로 짜부라지며 안쪽 LV 배지·열쇠 칩이 밖으로 넘침 → 골드 칩(`9,000`)이 `LV.46` 과 겹치고 열쇠 칩(`5`)이 `혜택` 밑으로 들어갔습니다(실측 320: `#lobby-lv` R129.2 vs `.top-wallet` L100.8 · `.top-keys` R198.8 vs `#benefit-btn` L174.8).
- **수정**(`@media max-width:380px / 340px`): 아이디·지갑을 자연 크기로 고정(`flex:0 0 auto`), 아바타 42→34px(≤340 30px) · 칩 여백/아이콘/글자 축소 · 340px 이하 혜택 라벨 숨김(🎁 아이콘 + aria-label 유지).
- **실측**: 320 전 항목 겹침 0(아이디 R114.9 < 지갑 L117.9 … 설정 R288.9 ≤ 320) · 360 동일 · 390 기존 그대로. 가로 넘침 0.

### 🐛 전 화면 오류 전수 스캔에서 찾아 고친 것
- **EN 모드 라켓 랩·상점 잔존 한국어 → 0**: `#shop`(라켓 랩 9탭)·`#keychest` 의 파츠/스킨/등급 이름 76종(스텔스 카본·아크 화이트 …)·`착용중`·`상자에서 획득`·진화 안내 문구·프리셋 이름·`N:NN 남음`·`에픽 파츠 1개` 등이 영어에서 한국어로 남아 있었습니다 → `js/i18n.js` ADD19(97항목) · RULES15(`프레임 <파츠>` 합성 · `레어로 진화 🪙 N` · `N:NN 남음`). EN 스캔: 로비·3탭·모달 15종·상점·라켓 랩 9탭·3D 로비 잔존 0(테스트 전용 관리자 구역 제외).
- **`바디` 영문 오번역 수정**: DICT `"바디": "Shaft"` → `"Body"` (라켓 랩 탭이 'Shaft'로 표시되던 것).
- **EN 로비 CTA 부제 잘림**: `#start-sub` 가 `white-space:nowrap + ellipsis` 로 영어에서 `... (best of 1` 처럼 잘림(390 실측 sw287>cw228 · 320 sw239>cw184) → EN 에서만 제목 18px(≤360 14.5px)·부제 9.5px/자연 줄바꿈(≤360 8px) → 390/360/320 sw==cw 잘림 0, 가로 넘침 0.
- **훈련 HUD [훈련 종료] 터치 높이**: 실측 65×21px → `min-height:28px` (전 화면 터치 타깃 <22px 0).
- **점검 결과(수정 불필요/기존 유지)**: 콘솔·pageerror·unhandledrejection·404·실패 요청 0(390×844·320×568 전 화면: 로비 2D/3D·혜택(출석/전술)·트로피 로드·설정(ko↔en·2D↔3D)·상점(프리미엄 3종·오늘의 상점·열쇠 부족·확률표·안내)·가방(라켓/파츠 인라인/3D 보기/장착/도감/스킬/코트/거트)·파편 합성·도감 보유효과·강화·라켓 랩·도전·훈련장 6구질·1:1·인게임(서브/랠리/일시정지/결과)). 가로 넘침 0 · 버튼/칩 겹침 0. `sw.js` 프리캐시 소스 279·dist 253 전부 디스크 존재 · 참조 자산 깨진 링크 0 · `static_scan_12913`: js 29 · 주석 5,364 · 흡수 0 · 구문 0 · 미선언 0.

### ✅ 검증
- `test/verify-v12919.py` (배포 번들 dist · 390×844 · 320×568): v1.29.18 56항목 승계 + R13 신규(로비 하단 밝기 픽셀 실측 전/후 · 320 상단 바 겹침 0/넘침 0 · EN 상점·라켓 랩 잔존 0 · EN CTA 잘림 0 · 훈련 종료 터치 높이 · 화면 전수 스모크 오류 0).
- 캡처: `downloads/v12919-lobby-before-after-390.png` · `v12919-lobby-390.png` · `v12919-lobby-320.png` 외.

## v1.29.18 — 2027-01-02 (토요일 🧪 6. 테스트·운영 — 단일 샷 만능 감사 · 훈련장 입장료 버그 · 날짜 조작 중복 지급 차단 · 오프라인 프리캐시 누락)

### 🧪 단일 샷 만능 / 밸런스 쏠림 감사 (동일 시드 · 실제 엔진 11점 단판 · 8판/칸 · `test/audit_shots_v12918.py`)
- **측정 방법**: bench12896 봇(반응·이동·오차·미스·서브 정책 동일)에서 랠리 구질만 하나로 고정 — mixed(기준선) / smash / drop / clear / hairpin / drive. 상대는 D조·중수·고수·선수(난이도) + 보스0~4(실제 보스전 경로). 시드 고정: D조 1000~ · 보스0 1100~ · 보스2~4 3100~ · 중수 2000~ · 고수 2100~ · 선수 2200~.
- **감사 결과(전 v1.29.17)**: **올 드롭이 중수·고수·선수·보스3에서 100%**(각 8/8 · 평균 11.0:4.4~5.5 · 내 실점 타구 오류 0.0~1.2%) · **올 헤어핀이 선수 87.5% · 보스2/3/4 100%** · 풀스택(Lv.100·스탯 20) 올 스매시가 보스3 75% — 한 가지만 반복해도 이기는 '만능 샷'이 존재. 반대로 올 드라이브 0~25% · 올 클리어 0~62.5% · 고수/선수 상대 올 스매시 0%로 약한 구질도 뚜렷.
- **원인 진단**: ① AI 습관 읽기(`aiHabitEval` antic)가 반응·예측 오차에만 쓰이고 **놓칠 확률(willMiss)·조준 산포·랠리 판단 흔들림(×최대 3.4)에는 전혀 반영되지 않음** → 한 샷 반복 시 AI 실수율 그대로 ② 긴 랠리에서 AI 실수만 누적되고 내 드롭은 아웃/네트 0% ③ AI 가 네트 앞 낮은 타점에서 드라이브·클리어·어설픈 네트로 실점(4~8점/판) ④ 반복 드롭·헤어핀에서 AI 가 느린 공 스윙(0.17s)을 늦게 휘둘러 착지 후 스윙(못 받아냄 3~7점/판).
- **최소 조정(모두 `antic` 즉 '유저가 최근 12타에서 한 계열 샷을 반복해 AI가 읽은 강도'에만 비례 — 섞어 치는 정상 플레이(antic 0)는 기존과 완전 동일)**:
  - `js/ai.js` `onIncoming`: `miss *= 1 − 0.70·antic` · 랠리 흔들림 `× (1 − 0.85·antic)`.
  - `js/ai.js` `update`: 예측된 공은 스윙 시작을 앞당김 `hitAt × (1 − 0.35·antic)`.
  - `js/main.js` `aiReturn`: 조준 산포 `× (1 − 0.80·anticK)` · 네트 앞(contact.z<2.4)은 무리한 클리어·드라이브·네트 대신 안전한 리프트 · 드라이브는 사이드라인 안쪽(±2.25m) · 낮은 타점에서 짧은 목표로 솔버가 실패하면 깊은 클리어로 재시도.
- **전 → 후 (같은 시드 · 8판/칸 · 승률)**:
  - **올 드롭**: 중수 100→75% · 고수 100→50% · 선수 100→25% · 보스1 100→75% · 보스2 0→12.5% · **보스3 100→0%** · 보스4 50→0% · D조/보스0 100→100%(초보 구간은 그대로).
  - **올 헤어핀**: 중수 62.5→87.5% · 고수 62.5→25% · **선수 87.5→0%** · 보스1 62.5→75% · **보스2 87.5→12.5% · 보스3 100→12.5% · 보스4 100→12.5%**.
  - **올 스매시(풀스택)**: 보스3 75→25% · 보스4 37.5→12.5% · 보스2 25→50%. 고수/선수 봇 0% 유지.
  - **기준선 mixed**: D조 100→100%(11.1:3.5) · 중수 62.5→87.5% · 고수 37.5→62.5% · 선수 25→0% · 보스0 100→87.5% · 보스1 100→100% · 보스2 25→37.5% · 보스3 12.5→12.5% · 보스4 12.5→25% — 초보·보스 보호선 악화 없음(±2판 표본 오차 범위, 전/후 각 8판 SE ±18%p).
  - 결과: 고수·선수·보스2~4에서 단일 샷 반복 승률 **0~50%** — mixed 와 같거나 더 낮아져 '만능 샷' 해소.
  - 올 클리어 75/12.5/0/12.5/12.5% · 올 드라이브 37.5/12.5/0~12.5% (약한 구질은 그대로 — 상황용 구질).

### 🐛 훈련장 입장료가 한 번도 차감되지 않던 버그 (`js/main.js` · `js/store.js`)
- **원인**: `startTraining` 이 `addCoins(-course.fee)` 를 호출했는데 `addCoins` 는 음수를 0으로 클램프(`Math.max(0, …)`) → **입장료 0원**(v1.26.0 도입 때부터). 완주하면 `clearCoin`(50/30/10G)까지 더해져 초보 코스 30타 110G 순수익 = 무한 골드 파밍(모델상 정상 순수익 60G).
- **수정**: `spend(course.fee)` 로 실제 차감(잔액 검사는 기존 그대로). `spend(n)` 도 `NaN·음수·0` 방어(`Math.round(Number(n)||0)`, `n>0` 일 때만 차감 — 예전에는 NaN 이면 `save.coins -= NaN` 으로 재화가 NaN 이 될 수 있었음).
- 실측: 코인 1000 → 훈련장 초보 코스 시작 → **950**(-50) · 중도 종료 후 잔액 950 · 코인 30 으로는 시작 거절(`coin`).

### 🛡 날짜 조작(시계 되돌림) 중복 지급 차단 (`js/store.js`)
- **출석**: `attendanceTick` 이 '날짜가 다르기만 하면' 누적 → 기기 시계를 어제↔오늘로 오가면 하루에 여러 일차 보상을 연속 수령 가능. 이제 **오늘 > 마지막 날짜일 때만** 누적, `claimAttendance` 는 `today <= claimDate` 를 '오늘 이미 받음'으로 거부, `_attMonth` 는 **앞으로 간 달**에만 리셋(이전 달로 되돌려도 사이클이 다시 열리지 않음).
- **훈련장 6구질 발사기 일일 상한(500G/200EXP)**: `feederDailyState` 가 날짜가 다르면 리셋 → 시계를 되돌려 상한 무제한 우회 가능 → **앞으로 간 날짜일 때만** 리셋.
- 실측: 01-02 1일차 수령 → 01-01로 되돌림(증가 0 · 2일차 수령 거부 `today`) → 01-03 2일차 수령 정상 · 2월 전진 후 1월로 되돌림(리셋 0 · `2027-02` 유지) · `claim(NaN)`/`claim(-3)` → `day` 거부. 발사기: 500/200 지급 후 같은 날 0 · 01-01 되돌림 0 · 01-03 리셋 후 500/200 · 음수/`'abc'`/NaN → 0.
- 중복 호출(더블탭) 회귀: 출석 2회째 `claimed` · 상자 슬롯 2회째 `empty` · 트로피 로드 2회째 `claimed` · 파편 합성 부족·`full` 차단 유지 — 모두 **중복 지급 0**.

### 📴 오프라인 프리캐시 누락 — 2D 로비 키아트 (`sw.js`)
- `index.html` 첫 화면의 기본 2D 로비 이미지 `assets/lobby-keyart-duo.webp`(130KB · `lobbyMode` 기본 `'2d'`)가 `sw.js` SHELL/DEFERRED 어디에도 없어, 첫 설치 직후 오프라인에서 로비 키아트가 빈 화면이었습니다 → DEFERRED(로비가 열린 뒤 백그라운드 캐시)에 추가(원본·독립 앱 sw.js 양쪽).
- 점검 PASS: 소스·독립 sw.js 프리캐시 281/255개 전부 디스크에 존재 · index.html 참조 전부 존재 · JS 가 참조하는 assets(19종 + 172파츠·46라켓·10상자) 전부 목록 포함 · manifest 양쪽 아이콘 192/512/maskable 해상도 일치 · `privacy.html` 두 URL 동일(불꽃민턴 6 · csw42060713@gmail.com 5 · 한/영 · Effective date January 1, 2027).

### ✅ 검증
- `test/static_scan_12913.py`: js 29개 · 주석 5,361개 · 주석 흡수 0 · esprima/esbuild 구문 오류 0 · 미선언 식별자 0.
- `test/verify-v12918.py` (배포 번들 dist · 390×844): v1.29.17 49항목 승계 + R12 신규(훈련장 입장료 차감 · 출석/발사기 날짜 되돌림 · 중복 지급 · sw 프리캐시 · AI 패턴 읽기 마커 · 캡처).
- 캡처: `downloads/v12918-*.png`.

## v1.29.17 — 2027-01-02 (토요일 🦵 가위차기 릴리스 홉 인계 · 🏖 해변 예고선 앰버 · 최종 안정화)

### 🦵 가위차기 릴리스 홉 — bodyHop 꼬리 인계·스매시 착지 창 (`js/athlete.js`)
- **원인**: ① 런지 실전 스매시(diag scissorD)는 임팩트 때 몸을 띄우는 런지 홉(bodyHop 0.22)의 꼬리 2프레임(airK 0.095·0.067)에서 발목 절대 높이가 코트에 닿는데, 릴리스 홉이 `airK < 0.06` 게이트에 막혀 아직 켜지지 않아 포즈가 끄는 발이 지면을 스쳤습니다(**5.20cm/f**@i41). ② 정지 스매시는 착지 자세가 준비 자세로 풀리는 창이 k 1.22~1.77(0.55)로 끝나 릴리스 홉이 k 1.77에서 내려앉는데, 뒷발(R) 고관절 스무딩이 마지막 0.06rad 를 k 1.80 부근에서 마저 풀어 **3.36cm/f**@i53 (정지 스매시) 미끄러졌습니다.
- **수정**:
  - **인계**: 릴리스 홉 게이트 `airK < 0.06 → 0.16`, 새 상태 `_relHop` 을 두고 `_plant` 접지 보정을 `(airK < 0.04 && jumpY < 0.04) || (_relHop > 0.001 && airK < 0.16)` 에서 계속 돌립니다. `_plant` 목표는 발목 절대 높이 `0.100 + 홉` 이라 홉 진폭이 0 에서 출발하는 동안 root(bodyHop)가 내려앉는 만큼 절대 높이로 매끄럽게 넘어갑니다(발이 코트에 닿지 않고 연속).
  - **스매시 착지 창**: 스매시(k≥0.7) 창 0.55→**0.66**(끝 k 1.88)·종료 k 1.8→**1.94**·IK 복귀 커브 분모도 0.66 — 뒷발 관절이 다 풀릴 때까지 홉이 발을 2~5cm 띄워 둡니다. 클리어(0.44)는 그대로.
- **실측(v1.29.16→v1.29.17 · 60Hz · 밑창 |y|<1.5cm 두 프레임 연속 시 발 수평 이동 cm/f · verify-v12917 dist 실측)**:
  - **diag scissorD(런지 후 스매시) slide(30+)**: L **5.20@i41→1.02@i58** · R **1.73→1.55@i57**(≤2cm 착지 후 잔여) · slide(0–29) 0.00/0.00 · 밑창 최저 −0.04/0.00cm · 허벅지–반바지 관통 0.0mm · 무릎 스냅 7.2→**6.6°/f**(악화 0).
  - **인계 궤적(소스 프로브)**: i37 4.9cm → i38 7.9 → i39~51 7.6~8.6cm 유지(공중) → i52 9.9 → i53 7.6 → i54 6.2 → i55 4.2 → i56 1.3 → 0cm(착지). 기존 i40 0.6cm·i41 0cm 로 닿았다가 i42 6.2cm 로 한 컷에 튀던 것 제거.
  - **정지 스매시 릴리스(i36~57)**: L 0.89→**0.59** · R **3.37@i53→0.64@i57** · 전체 R 3.77@i20 동일(임팩트 구간) · 착지 궤적 i51 9.0 → i52 8.2 → i53 6.7 → i54 4.7 → i55 2.4 → i56 0.5cm · 클리어 릴리스 무변경(L 2.47 · R 0.26).
  - **런지 실전 스매시(R7g)**: 릴리스 L 0.01→**0.00** · R 1.76→**1.83**@i58 · 밑창 최저 0.000cm · 무릎 스냅 6.5→**6.4°/f**. **런지 실전 클리어** 무변경(L 0.53 · R 3.34@i22 · 스냅 4.2).
  - **보호선**: 밑창 최저 scissor −0.04 · jumpSmash ±0.00 · frontLunge ±0.00 · diagFwd −0.02~0.00cm · 로드 미끄러짐 0.00 · 반바지 관통 0.0mm · 무릎 스냅 scissor 6.6 · jumpSmash 10.8 · diagFwd 14.0 · frontLunge 5.2°/f — 악화 없음.

### 🏖 해변 밝은 매트 위 예고선 대비 — 앰버 톤 보정 (`js/court.js`)
- 해변은 밝은 청록 매트 위 노란 예고선(#ffe14d)이 묻혀 체육관·네온보다 흐릿했습니다(같은 고정 궤적 on/off 픽셀 차이: 매트 구간 Δ>40 **405px** · 평균 Δ **48.2** — 체육관 58.3·네온 54.1 보다 낮음).
- `arcStyle()` 해변 분기 추가 — 낙하 링과 같은 진한 앰버 **#ff8a1a** · 세기 **1.06배** · 굵기 **1.04배** (체육관 #ffe14d 유지 · 네온 #ffd45a ×0.86 유지 · 코트 밖 경고 적색 유지). `__SR.arcVis(v)` 검증 토글 추가(`js/main.js`).
- 실측(고정 궤적 on/off 같은 프레임 · 아래 58% 매트 구간): 노랑 **Δ>40 159px · 평균 Δ 41.3 · 최대 128** → 앰버 **Δ>40 203px · 평균 Δ 64.1 · 최대 157**(소스 빌드) · dist 검증 **218px·최대 157** 로 체육관(152px·최대 125) 대비 Δ>40 **×1.43** · 최대 +32, 네온(167px·최대 106)보다 또렷. AI 서브 궤적 3코트 캡처에서도 해변 앰버가 매트 위에서 명확. 고수·선수 난이도에서도 은은함 유지(beach = gym×1.06 세기·×1.04 굵기, elite 비즈 0.106·선 0.085). 캡처 `downloads/v12917-arc-{gym,beach,neon}.png` · `v12917-arc-before-after.png`.

### 🧪 최종 안정화 풀 회귀 스위트
- `test/static_scan_12913.py`: js 29개 · 주석 흡수 0 · esprima/esbuild 구문 오류 0 · 미선언 식별자 0.
- `test/verify-v12917.py` **49/49 PASS** (배포 번들 dist · 390×844 · 콘솔/페이지 오류 0, v1.29.16 47항목 핵심 회귀 승계 + 신규): 버전 통일·정적 스캔·마커·번들 반영 · 점프/`jumpSmash`(R1) · 7구질 스와이프·버튼(DOM R5) · 보스전·훈련장(R6) · 상자 개봉/ko·en/390·320 넘침 0(R9·R10) · `goMenu` 타이머(R4) · 가위차기 실루엣/드라이브(R7·R7c)·로드 미끄러짐(R7d)·릴리스 미끄러짐(R7f)·런지 실전(R7g)·diag 보호선(R7h) · 반대팔(R7e) · 언더(R8) · 예고선 3코트(R11)·난이도 밸런스 3코트×4난이도(R11b)·**해변 대비 픽셀 실측(R11c)** · 캡처(B7).
- `test/balance-v12907.py`: 무과금 2년 밸런스 정상 재확인.
- `privacy.html` 은 `8fd7c85` 개정본(Effective date January 1, 2027) 유지 · 버전만 1.29.17 동기화 · `work/bm-check/` 무변경 · APK 재빌드 없음.

## v1.29.16 — 2027-01-02 (토요일 🦵 가위차기 릴리스 미니 홉 · 🎨 궤적 예고선 3코트·난이도 밸런스)

### 🦵 가위차기 릴리스 미니 홉 — 클리어 복귀 미끄러짐 7.52→2.46cm/f (`js/athlete.js`)
- **원인**: 가위차기 착지 자세가 준비 자세로 풀리는 구간(스텝스루 k 0.84~1.0 · 스매시 k 1.22~1.77)에 포즈가 앞발을 몸 쪽으로 30cm 가깝게 끌어당기는데 발이 코트에 붙어 있었습니다. 클리어 릴리스 L **7.52cm/f**@i25 (실전 런지 클리어 8.55/5.74), 런지 후 스매시(diag scissor) i43 **6.53cm/f**.
- **수정**: 포즈 블록 뒤에 릴리스 홉을 추가 — `scT`·`scKick` 기준으로 스텝스루는 k 0.84~1.28(0.44), 스매시는 k 1.22~1.77(0.55) 창을 잡고 **빠른 이탈(0.18) → 유지 → 낙하(0.74~1.0)** 모양의 작은 홉(최대 0.075, 실효 클리어런스 3.4~4.6cm)을 `_scHop`/`_scHopLoad` 로 넣습니다. 공중 가위차기·점프 스매시 착지 잔향(`_scWasAir`)·로드 홉은 그대로입니다.
- **실측(60Hz · 밑창 |y|<1.5cm 두 프레임 연속 시 발 수평 이동 cm/f · v1.29.15→v1.29.16)**:
  - **클리어(정지)**: 릴리스 구간(i21~32) L **7.52→2.46** · R **3.19→0.25** · 전체 최대 7.52→**3.94@i18**(착지 구간) · 발 최저 −0.05cm(공차 이내) · 무릎 스냅 4.2°/f 동일.
  - **클리어(런지 실전)**: 8.55/5.74→**5.73@i18/4.59@i20**(착지 구간) · 릴리스 구간 8.55/5.74→**3.23/3.55**.
  - **스매시(런지 실전)**: 6.55@i42→**4.82@i40** · R 3.14→2.05@i53.
  - **스매시(정지)** R 3.94→3.77@i20 · **점프 스매시** 4.21/2.30 동일(잔향 보존).
  - **보호선(v1.29.15 유지)**: 허버지–반바지 관통 전 시나리오 **0.0mm** · 밑창 최저 scissor −0.05 · jumpSmash ±0.00 · frontLunge ±0.00 · diagFwdR/L −0.05~0.00cm(공차 0.5mm 이내) · 로드 미끄러짐 0.00 유지 · 무릎 스냅 scissor 6.4~6.8(기존7.1) · jumpSmash 10.8 · diagFwd 14.0 · frontLunge 4.3~5.0 — 악화 없음(idleT 난수로 ±0.3 변동).
  - **diag scissor(런지 후 스매시) slide(30+)**: L **6.53→5.20**(-20%) · R **2.83→1.73**(-39%) · 남은 5.20은 임팩트 때 몸을 띄우는 런지 홉(bodyHop) 꼬리(airK 0.09~0.12)라 릴리스 홉이 아직 앉지 못하는 2프레임입니다.

### 🎨 궤적 예고선 — 3코트 색 조화 · 고수/선수 난이도 밸런스 (`js/shuttle.js` · `js/court.js` · `js/main.js`)
- **난이도 밸런스**: v1.29.15는 고정 하한(0.34/0.24) 때문에 선수(guide 0.10)에서도 예고선 비즈 0.40·선 0.286 으로, 착지 링(0.09)보다 훨씬 진했습니다. 이제 예고선 불투명도가 낙하 링과 같은 가이드 강도(alpha)에 비례합니다 — 비즈 `min(0.88, max(0.10, 0.93α))` · 선 `min(0.66, max(0.08, 0.70α))` · 비즈 크기 `0.048+0.017·min(1, α/0.95)`. 초보 **0.88/0.66** · 중수 **0.65/0.49** · 고수 **0.26/0.196** · 선수 **0.10/0.08** (크기 0.062→0.046).
- **나이트 네온 색·굵기**: 어두운 인디고 바탕에 시안·마젠타 네온 라인이라 레몬 옐로(#ffe14d)가 유독 튀고 두꺼워 보입니다 → `arcStyle()` 훅으로 네온은 낙하 링과 같은 골드 계열 **#ffd45a** · 세기 **0.86배** · 굵기 **0.90배**(초보 0.757/0.568 · 고수 0.224/0.169 · 선수 0.086/0.069). 체육관·해변은 기존 #ffe14d 유지. 코트 밖 경고 적색은 그대로.
- 동일 궤적(고정 셔틀 상태) 3코트×4난이도 캡처 12장 비교 — 체육관/해변/네온 모두 난이도 순으로 진해지고, 고수·선수는 착지 링과 같은 옅기입니다.

### 🧪 회귀 스모크
- `test/static_scan_12913.py`: js 29개 · 주석 흡수 0 · esprima/esbuild 구문 오류 0 · 미선언 식별자 0.
- `test/verify-v12916.py` (배포 번들 dist): 버전 통일·정적 스캔·마커·번들 반영·자세 실측(R1~R3)·goMenu 타이머(R4)·DOM 버튼/포인터 스와이프 7구질(R5)·훈련장 6구질·보스전(R6)·가위차기 실루엣+미끄러짐(R7)·릴리스 미끄러짐(R7f)·diag scissor 미끄러짐/보호선(R7g)·반대팔 곡선(R7e)·언더(R8)·상자 개봉·ko/en·390/320 넘침 0(R9·R10)·예고선 3코트·난이도 밸런스(R11·R11b).
- `privacy.html` 은 `8fd7c85` 개정본(Effective date January 1, 2027) 유지 · 버전만 1.29.16 동기화 · `work/bm-check/` 무변경 · APK 재빌드 없음.

## v1.29.15 — 2027-01-02 (토요일 🦵 가위차기 로드 스텝 홉 · 🎯 드라이브 반대팔 복귀 곡선 · 🟡 노란 포물선 궤적 예고선)

### 🦵 가위차기 로드·전환 접지 발 미끄러짐 → 스텝 홉 (`js/athlete.js`)
- **원인**: ① 스윙 시작→로드 완성(0~0.24) 동안 라켓 쪽 발이 뒤로 ~65cm(클리어 ~36cm), 앞발도 골반 이동으로 ~17cm 를 지면에 붙은 채 이동(프레임당 9~12cm). ② `wShift`(체중 이동)가 p=0.30 에서 **−0.45→+0.45 로 0.9 불연속**(몸·발이 한 프레임에 7~8cm 순간이동). ③ 스윙 종료 때 wShift 1.0→0 하강도 한 프레임에 끊김. ④ 걸음 IK 잔여 가중치(ikM 0.12) 때문에 가위차기 `liftL/R` 는 무시되고, `_plant` 접지 보정이 발을 항상 0.10m 에 붙들어 홉이 상쇄됨.
- **수정**:
  - `wShift`: `pw<0.30 −0.45·sin` → 그대로 이어 `−0.45 + 1.45·min(1,(pw−0.30)/0.32)` (0.30 경계 연속 · 0.62 에서 +1.0 유지) + 스윙 종료 뒤 `_wRel` 지수 감쇠(8/s)로 0.3초 남짓 자연 복귀.
  - **로드 스텝 홉**: `scHopLoad = (1−airSc)·scRamp·hopFade·0.070` (로드 램프 1.25배 빠른 상승 → 5.2→**7.0cm**까지 떠오름 → k 0.50~0.66 에서 내려 착지 → 공중 가위차기·jumpSmash 는 제외). 교차 스위치 홉(scHop)과 `max` 로 이어 한 번의 점프.
  - `_plant` 접지 목표를 `0.100 + _scHop` 로 올려 홉을 유지(예전에는 홉을 그대로 끌어내려 상쇄) · 양발 접지 lowering(`_soleLow`)도 홉 구간엔 건너뜀.
  - 로드 홉 중에는 `_dropOf(extL…)`(짧아진 다리를 끌어내리는 보정)을 `(1−scHopOff)` 로 풀어 뒤꿈치를 차올린 라켓 쪽 발이 바닥에 끌려 내려오지 않게 함.
  - 로드 홉 중 잔여 걸음 IK(gait, ikM 0.12)와의 각도 블렌딩을 `(1−scHopK)` 로 줄이고(홉으로 골반이 뜨면 IK 걸음이 다리를 펴게 계산돼 로드 앞무릎을 0.05rad 당김), 로드 앞무릎 목표 `tKneeR 1.22→1.27` 로 보상 → 로드 실루엣 피크 유지(스매시 kneeR 1.72 · 클리어 1.50).
- 실측(60Hz · 390×844 · 새 페이지 1시나리오 1회 · 두 프레임 모두 밑창 |y|<1.5cm 일 때 발 수평 이동 cm/f):
  - **스매시** 로드(0–12f) L **11.44→0.00** · R **6.98→0.00** (기존 11.44@i6 · 6.98@i9) · 전체 최대 11.44→4.74@i21(런지 없는 트레이스의 착지 구간) · liveSmash(임팩트에 런지+홉 0.22 반영) 최대 11.36→5.57@i43(기존에도 있던 복귀 구간 5.3, 로드·임팩트 전 0.00).
  - **클리어** 로드(0–12f) L **9.12→0.00** · R **8.62→0.00** · 임팩트 전(0–17f) L 9.12→0.00 · R 8.62→2.98 · liveClear 최대 L 9.95→8.44@i25 · R **13.34→5.90** (남은 8.4는 k 0.84~1.0 스텝 복귀(릴리스) 구간 — 전 라운드와 같은 별개 구간).
  - **보호선(v1.29.14 유지 · 최종 diag 재실측)**: 밑창 최저 scissor −0.03→−0.00/−0.05cm · jumpSmash ±0.00cm · frontLunge ±0.00cm · diagFwdR −0.02 · diagFwdL ±0.00cm (전부 공차 0.5mm 이내) · **허벅지–반바지 관통 전 시나리오 0.0mm** · 무릎 스냅 scissor 6.7→6.8°/f · jumpSmash 10.8 · diagFwd 14.0 · frontLunge 4.8→5.0 · diag scissor slide(0–29f) L 12.17→0.00 · R 7.12→0.00 · slide(30+f) L 5.82→6.53 · R 3.14→2.84 · jumpSmash slide(30+f) L 9.00→5.30 · R 2.73→3.03.
  - 실루엣(R7 · 배포 번들)은 v1.29.14 값 그대로 — 로드 kneeL 1.12↑ · kneeR 1.68↑ · hipR −0.78↓ · heelL 0.28↑ · 착지 kneeL 1.36↑ · hipL −0.82↓ · 클리어 kneeR 1.45↑ · heelL 0.18↑ · scW 0.51↓.

### 🎯 드라이브·푸시 반대(왼)팔 복귀 곡선 (`js/athlete.js`)
- `wB` 상승 0.55→**0.44**(목표 0.20→**0.21** — 16/s 스무딩 지연 보정) · 유지 0.68→**0.76** · 하강은 1.0까지 선형 단조.
- 실측(중원 pz −2.4): 피크 **0.17@i18–19 → 0.201@i20** (목표 0.20 달성) · 팔로우스루 끝까지 열어 두었다가 i21부터 단조 감소 → 스윙 종료(i27 −0.13) → 준비 자세 **−0.30 정착(i40–41)** · 오버슈트 없음 · 프레임 최대 변화 0.048→0.063 rad/f · rsz/rex 동반. 전위(pz −1.0)는 기존처럼 −0.28~−0.34 유지(코트 앞 대각 런지가 균형 팔을 덮음).

### 🟡 셔틀 궤적 예고선 — 기준 영상의 가는 노란 포물선 (`js/shuttle.js` · `js/main.js`)
- 기존 굵은 주황 점선(0.125m 구슬 · #ff9a1e · 0.04s 간격 20~30점)을 **얇은 노란 연속선(Line, 최대 128점) + 미세한 노란 비즈(Points 0.060±0.005m)** 로 정리 — 기준 영상의 가는 포물선 아크.
- 경로 샘플 0.04→**0.015s** 간격(53~156점)으로 각진 구간 제거 · 색 **#ffe14d**(코트 밖은 경고 적색 #ff5a4a 유지) · 불투명도 선 0.24+0.46α(≤0.66) · 비즈 0.34+0.60α(≤0.88) — 가이드 강도(난이도)에 비례.
- 기존 셔틀 잔상·낙하 링·타이밍 수축 링과 겹치지 않고 그대로 사용(새 드로우콜 1개) · `hide()`·가이드 꺼짐 시 선·비즈 함께 숨김 · `__SR.guideArc()` 에 line 상태 추가.
- 3코트(실내 체육관·해변·나이트 네온) 라이브 서브 궤적으로 확인 — 세 코트 모두 시인성 OK(캡처 `v12915-arc-*.png`).

### 🧪 회귀 스모크
- `test/static_scan_12913.py`: js 29개 · 주석 5,341개 · 주석 흡수 0 · esprima/esbuild 구문 오류 0 · 미선언 식별자 0.
- `test/verify-v12915.py`: 배포 번들(dist) 로컬 서버 — 버전 통일·정적 스캔·마커·번들 반영·자세 실측(R1~R3)·goMenu 타이머(R4)·DOM 버튼/포인터 스와이프 7구질(R5)·훈련장 6구질·보스전(R6)·가위차기 실루엣+미끄러짐(R7)·반대팔 곡선(R7d)·언더(R8)·상자 개봉·ko/en·390/320 넘침 0(R9·R10)·궤적 예고선 3코트(R11).
- `privacy.html` 은 `8fd7c85` 개정본(Effective date January 1, 2027) 유지 · 버전만 1.29.15 동기화 · `work/bm-check/` 무변경 · APK 재빌드 없음.

## v1.29.14 — 2027-01-02 (토요일 🏸 지면 오버헤드 가위차기 · 🦶 점프 착지 교차 잔향 · 🧎 언더 잔발 간격 · 🎯 드라이브 팔로우 복귀)

### 🛡️ 접지·관통 회귀 수정 (`js/athlete.js` — 스냅 리미터 뒤 후처리)
- **밑창이 코트를 파고들던 원인**: 스냅 리미터가 다리 관절을 제한한 **뒤에** `_groundSoles()` 가 다시 돌지 않아, 제한된 각도에서 밑창이 코트 아래로 내려갔습니다(지면 스매시 로딩 왼발 밑창 **−5.07cm** · 점프 스매시 착지 −0.91cm · 대각 런지 −21.0 / −15.7cm).
- **수정**: 리미터 블록 뒤에서 ① 반바지 통(_shearShort)을 최종 고관절 회전에 다시 맞추고 ② `_groundSoles()` 를 한 번 더 적용.
- 실측(구 v12820 진단 동일 조건, `diag.py`): 밑창 최저 **지면 스매시 −5.07/−0.11 → −0.03/0.00cm** · 점프 스매시 −0.91 → 0.00cm · 대각 런지 −21.04/−15.70 → −0.01/0.00cm · **허벅지–반바지 관통 87.5/121.2/145.7mm → 0.0mm**(교차 순간 반바지가 리미터 이전 고관절 회전을 따라가던 것).
- 보호선 나머지: 무릎 스냅 최대 지면 스매시 7.1→6.6°/f · 점프 스매시 10.8°/f 동일 · 대각 런지 14.0°/f 동일 · 착지 뒤 접지 발 미끄러짐 지면 스매시 5.73/3.16→5.82/3.14cm · 점프 스매시 8.90/2.84→9.00/2.73cm.

### 🏸 지면 스매시·클리어 오버헤드 가위차기 실루엣 (`js/athlete.js`)
- **로딩**: 라켓 쪽 다리(legL) 뒤로 차올리며 무릎 더 접기 `hip +0.50→+0.58 · knee 1.02→1.18` + **뒤꿈치 차올림**(`heelL += 0.26·scW·(1−scTl)`, 지면만) · 앞다리(legR) 무릎 높이 끌어올리기 `hip −0.70→−0.80 · knee 1.10→1.22`.
- **교차**: 지면 가위차기에도 교차 순간 벌림 닫힘을 **55%** 적용(`lineK = scCross·w·max(airSc, 0.55(1−airSc))`) → X자 교차가 읽힘.
- **착지**: 앞에 내려앉는 legL 무릎 흡수 `1.04→1.10` · 뒷다리 legR `0.70→0.72` · 벌림 0.10/0.13 → 0.14/0.18.
- 실측(60Hz · 로드 피크 i10): kneeL **1.06→1.17** · hipL +0.24→0.26 · hipR −0.72→−0.80 · kneeR **1.63→1.74** · heelL **0.09→0.31**(최대 0.16→0.35) · 착지 kneeL 1.38→1.39 · 밑창 관통 **−4.30→−0.04cm** · 접지 발 미끄러짐 **14.58/7.05→11.40/6.91cm** · 무릎 스냅 6.07→6.42°/f · 착지 전 발 들림 최대 5.5→8.1cm(스위치 홉이 더 높아짐).
- **클리어**(scKick 0.5 유지 · 확대안 0.62 는 미끄러짐 9.22→9.81 악화로 폐기): 로드 heelL **0.09→0.21** · kneeR **1.39→1.51** · hipR −0.85→−0.89 · 밑창 관통 −1.02→−0.05cm · 접지 미끄러짐 9.22/9.12→9.12/8.63cm.

### 🦶 점프 스매시 착지 직후 교차 잔향 0.10s (`js/athlete.js`)
- 착지(airK ≤ 0.05) 후 **0.10초 교차 잔향**(`scEcho = sin(π·lt/0.10)`): 다리를 한 번 가볍게 교차 쪽으로 스치듯 되돌아왔다가(scSig −1→−0.95→−1 · 벌림 18% 닫힘 · 무릎 +0.05/0.03) 그다음 **0.34초**에 걸쳐 준비 자세로 풀립니다. 그 전까지 airK 0.05~0.18 구간은 착지 자세 유지.
- `_scWasAir` 는 공기 높이가 아니라 **스윙 종류**(jumpSmash/jumpCut)로 판정 — 지면 스매시의 런지 홉(bodyJump)과 구분. IK 가중치 복귀(`_feet`)도 착지 시각 `_scLd` 기준 0.10s 잔향 → 0.34s 복귀로 동기화.
- 실측: 착지 후 scTl **1.00→0.97→1.00(잔향 6프레임) → 0.50(복귀 0.34s)** (기존엔 착지 다음 프레임부터 곧바로 1.00→0.98→0.96…) · 착지 무릎 흡수 최대 1.67→1.69 · 점프 스매시 밑창 관통 −0.91→0.00cm · 착지 뒤 미끄러짐 8.90→9.00cm.

### 🧎 언더클리어 — 잔발 간격 0.16→0.11초 (`js/athlete.js`)
- 언더·리프트 스윙 중 정지 잔발 간격(`st.idleT` 문턱)을 **0.16 → 0.11초**로 당김 → 앞발 내딛기(2스텝) → 복귀 잔발이 스윙 안에서 이어집니다.
- 실측(같은 조건 · 0.16 vs 0.11): 무릎 스냅 최대 **5.44 → 4.24°/f** · hip 스냅 4.70→5.16°/f · 잔발 스텝 시각 1차 i2 그대로 · 2차 i19→i16 · 복귀 i36→i33 · 발 들림 최대 3.2cm 동일 · 밑창 관통 −0.04cm 유지 · 접지 미끄러짐 R 4.10→0.00cm/f.
- **라켓 헤드·팔/손목 스윕 실측 후 보류**: 임팩트(p0.58) 라켓 헤드 y 0.70m(poseLab 30프레임 0.754m · 실제 스윙 0.676~0.685m). `wr −0.28→−0.15 · sx −0.68→−0.62` 스윕은 poseLab 0.674 · 실제 스윙 0.619m 로 **의도한 0.70m 타점보다 낮아져**(−6.6cm) 되돌림.

### 🎯 드라이브 팔로우 복귀(0.59→0.46) 연결 실측 확인
- 실제 스윙 몸통 전경(스파인): 임팩트 0.52 → 팔로우 최대 0.56(p 0.91) → 0.50(스윙 종료) → 0.46(종료 +0.10s) → 0.41(정착). 최대 변화 0.04rad(2.3°)/f 로 튐 없이 6프레임에 복귀. 라켓 헤드 y 0.91→1.46m(0.2s) · 라켓 팔 sx −1.08→−1.07 복귀 · 무릎 스냅 0.9°/f. **코드 변경 없음(기존 연결 양호)**.

### ✅ 검증
- `test/verify-v12914.py` PASS(dist 로컬 · 390×844 · 콘솔/페이지 오류 0): 버전·정적 스캔(`static_scan_12913`) 재실행 · 마커·번들 · 지면 가위차기/착지 잔향/언더 잔발 실측 · 보호선 · DOM 버튼·7구질 스와이프·`#jump-btn`·보스전·상자 개봉·ko/en·390/320 넘침 0.
- 전/후 캡처: `downloads/v12914-gsmash-before-after.png` · `v12914-gsmash-closeup.png` · `v12914-gsmash-game-before-after.png` · `v12914-jland-before-after.png` · `v12914-under-before-after.png` · `downloads/verify-v12914.json`.

## v1.29.13 — 2027-01-01 (금요일 🛡️ ReferenceError 전수 스캔 · 🐛 goMenu clearTimers 복원 · 🦵 점프 스매시 가위차기 · 🧎 언더 깊은 크라우치 · 🎯 드라이브 임팩트 가슴 높이)

### 🛡️ 전수 정적 스캔 — 주석에 흡수된 선언·문장 (`test/static_scan_12913.py`)
- esprima 토크나이저로 **js/*.js 29개 · 주석 5,317개** 전수 검사: 주석 꼬리에 붙어 흡수된 `const/let/var/function/return` 류(**JUMP_G 사고 형태**) **0건** · 주석 꼬리에 붙은 함수호출·대입문 **1건 발견**(아래).
- **🐛 `js/main.js` goMenu — `clearTimers();` 복원**: v1.28.87 리팩터에서 `bindLobbyTap();   // …클릭 바인딩(1회)  clearTimers();` 처럼 앞 줄 주석 꼬리에 흡수돼(v1.28.80~86 까지는 독립 문장) **경기 → 로비 전환 시 타이머 정리 호출이 사라져 있었습니다**. 독립 문장으로 복원 + `G.endScheduled = false;` 초기화.
  - v1.29.12 실측: 경기 종료 0.9초 전에 `toMenu()` 하면 `G.timers` 에 예약 6건이 그대로 남음(메뉴에서는 `updateGame` 을 건너뛰어 발동은 안 되고 다음 `startMatch` 가 비움 → **유저가 보는 증상은 확인되지 않음**, 의도된 정리 동작 복원).
  - v1.29.13 실측: `toMenu()` 직후 `G.timers` **0** · 1.5초 틱 후에도 phase menu · 결과 숨김 · 코인/전적 변동 0 · 대조군(정상 종료 → 결과·보상·전적 +1) PASS.
- **미선언 식별자(ReferenceError 후보) 0** — 스코프 체인 기반 분석(전역 화이트리스트 제외, esprima AST). `esprima.parseModule` + `esbuild --bundle` 구문 검사 0 오류.

### 🦵 점프 스매시 공중 가위차기 (`js/athlete.js`)
- **로드(뒤꿈치 차기)**: 라켓 쪽 다리(legL) 무릎 `1.05 → 1.48` · hip `+0.50 → +0.56` (뒤꿈치를 엉덩이 쪽으로 접어 올림) · 반대 무릎 `hip −0.95 → −1.02 · knee 1.30 → 1.36` (더 높이) · 착지 앞다리 `knee 1.05 → 1.14`(무릎 흡수) · `aSpreadL/R 0.12/−0.16 → 0.10/−0.13`.
- **다리 교차**: 공중 교차 순간 두 다리 벌림을 70% 닫아(`spread *= 1 − 0.70·scCross·airSc`) 뒤에서 보는 3인칭에서도 X자 가위 실루엣이 읽힙니다(지면 스매시는 airSc=0 으로 무변경).
- 실측(배포 번들): 로드 kneeL **1.10 → 1.49** · hipL +0.40→0.46 · hipR −0.94→−1.00 · 교차 최소 |spreadL| 0.084(닫기 전 목표 0.117) · 교차 무릎 1.69 · 착지 첫 프레임 kneeL **1.29 → 1.52**.
- 보호선(구 v12820 진단 동일 조건): jumpSmash 최저 밑창 −0.97→−0.90cm · 착지 뒤 접지 발 미끄러짐 L 9.70→9.10cm · R 2.82→2.84cm · 무릎 스냅 최대 10.3→10.8°/f · 지면 스매시 가위차기 −5.26→−5.00cm·관통 87.5→87.6mm·미끄러짐 5.74/3.26→5.73/3.16cm · 전방·대각 런지 동일.

### 🧎 언더클리어 깊은 크라우치 (`js/athlete.js`)
- `hipT` underK `−0.088 → −0.150` · `hipMin − 0.11·underK`.
- **발 자리 확대안(0.30/−0.26 → 0.42/−0.50)은 실측 후 폐기**: 정지 자세는 좋았지만 실제 스윙에서 잔발(0.16초 간격)이 두 번 걸려 무릎 스냅 3.3→9.1°/f · 발 부양 2~3cm · 좌우 비대칭이 생겨 되돌림(코드 상수는 기존 그대로).
- 실측(poseLab p=0.58): hipY **0.756 → 0.652**(−10.4cm · 준비 자세 0.81보다 16cm 낮음) · 앞무릎 1.37→1.60+rad · 상체 전경 0.72rad 유지 · 라켓 손 y 0.609→0.49 · 리프트 hipY 0.658.
- 실제 스윙(60Hz): 무릎 스냅 최대 3.3→4.3°/f · 최저 밑창 −0.05cm 유지(관통 0) · 접지 발 미끄러짐 0.

### 🎯 드라이브 임팩트 가슴 높이 + 몸통 전경 연동 (`js/athlete.js`)
- `_swingPose('drive')` 임팩트 H: `sx −1.90 → −1.68` · `wr 1.70 → 0.95` → 라켓 손 y **1.235 → 1.068m**(어깨 1.215 아래 −14cm = 가슴 높이) · 라켓 헤드 y 1.351→1.325m · 앞 1.19→1.06m.
- `SW_VAR.drive` 에 `spine 0.100 · spineFollow 0.030 · spineArch 0.035` 신설 + `spineT` 에 `swVar.spine` 반영 → 몸통 전경 **임팩트 0.46 → 0.52rad** · 로드 0.40rad(젖힘) · 팔로우 0.59rad. 다른 구질은 `spine 0`(클리어 0.25·스매시 0.29 그대로).

### ✅ 검증
- `test/verify-v12913.py` **24/24 PASS**(dist 로컬 · 390×844 · 콘솔/페이지 오류 0): Z1~Z4(버전·정적 스캔·마커·번들) · R1~R3(가위차기·언더·드라이브 실측) · R4(goMenu 타이머) · **R5 실제 DOM 버튼/포인터 스모크** — `#serve-short` · `#jump-btn`→공중 스와이프 jumpSmash · **실제 스와이프 7구질**(smash·drop·drive·clear·push·hairpin·under) · `#skill-btn`(질풍스텝 시전 0.45s) · `#view-btn`(3p↔1p↔3p) · `#btn-pause`/`#resume-btn`/`#quit-btn` · R6 훈련장 6구질 발사기(`#train-open`→`.tr-shot` 6장) · 보스전 입장(`#challenge-btn`→`.ch-btn.promo` → rival.boss true).
- 전/후 비교 캡처: `downloads/v12913-{jump,under,drive}-before-after.png` · `v12913-live-{jump,under,drive}-before-after.png` · `v12913-{jump-scissor-closeup,under-crouch-front,drive-impact-front}.png` · `downloads/verify-v12913.json`.

## v1.29.12 — 2027-01-01 (금요일 🦘 점프 복구 · 🏸 준비 자세 낮게·균형 팔 · 🌐 EN 복수형 · 🌅 로비 자정 자동 동기화 · 셔틀 테두리)

### 🦘 치명 버그 수정 — 점프(점프 스매시 포함) 복구 (`js/main.js`)
- **원인**: v1.29.01 리팩터에서 `const JUMP_G = 9.8;` 선언 줄이 앞 줄 주석 끝에 붙었습니다(`...체공감)const JUMP_G = 9.8;`) → 선언이 주석으로 흡수되어 `updateJump()`가 체공 중 매 프레임 `ReferenceError: JUMP_G is not defined`를 던졌고, **v1.29.01~11 라이브에서 점프 버튼(점프 스매시 포함)이 동작하지 않았습니다**(봇 시뮬은 `P.air` 없이 돌아 이 버그를 지나쳤습니다).
- **수정**: 줄바꿈 복원(`const JUMP_V0 ...` / `const JUMP_G = 9.8;`). 이제 번들에서 지역 상수로 컴파일됩니다.
- 실측(배포 번들): 수정 전 `S.jump()` → 10틱 뒤 ReferenceError · jy 0.001 → 수정 후 예외 0 · 12틱 jy **0.55m** · 실제 `#jump-btn` 클릭 → air · jumps+1 · 점프 스매시 스윙 46틱 예외 0.

### 🏸 준비 자세·무게중심 (`js/athlete.js` · 기준 영상 비교)
- **골반 하강 0.085 → 0.105** (준비·수비 대기 시 골반 −2cm 추가): poseLab 실측 hipY **0.841 → 0.818** · 무릎 굽힘 **0.97 → 1.12 rad** · 상체 전경 0.44 rad 유지 · 머리 높이 1.38→1.35m. 기준 영상의 낮게 깔린 선수 자세에 가깝게.
- **비라켓(균형) 팔 열기**: 준비 자세 목표 `rsx −0.38→−0.30 · rsz 0.34→0.66 · rex −0.52→−0.34` → 손 좌표 (0.327, 0.812, 0.28) → **(0.476, 0.848, 0.21)** — 몸 옆으로 15cm 더 열려 균형 잡는 실루엣.
- **보호선(구 v12820 스냅/미끄러짐 실측 동일 조건)**: 접지 발 미끄러짐 diagFwdL 39.4cm 동일 · 무릎 스냅 최대 14.0°/f 동일 · 복귀 첫 걸음 10.26° 동일 · 양발 부양 0/0/0 · 지지발 미세 부양 7/4 동일. 가위차기 최저 밑창 −4.58→−4.92cm(+3mm)만 변동.
- **시도 후 되돌림**: 발 간격(baseHalf 0.225→0.25/0.28)은 런지 진입·복귀에서 접지 발 미끄러짐이 7→68cm로 급증해 채택하지 않았습니다(실측 근거로 폐기, 코드 무변경).

### 🌐 EN 복수형 마감 (`js/i18n.js`)
- `⏩ Show all · reveal 1 card at once` (1장일 때 `card`) · `· 1 level left` / `1 level to go` · `1 time` / `2 times` — 숫자 1에서도 단수형.
- 모호했던 DICT `· # levels to go · 🎁 LV # Epic Chest` · `Next 🔑 key reward: LV # · # levels to go` 두 항목을 제거하고 규칙(`RULES13`)에서 단·복수 분기.
- `See keys and chests in Shop · 1 chest short on keys` / `2 chests short on keys` 는 이미 올바른 단·복수 처리임을 확인(변경 없음).

### 🌅 로비 자정(KST) 자동 동기화 — 모달을 안 열어도 (`js/ui.js`)
- **`_armDayTimer()`**: 다음 KST 자정 +0.25초에 한 번 깨는 `setTimeout`(매일 재장전). 생성자에서 예약합니다.
- **`_checkMidnight()` 확장**: 모달이 하나도 없어도 자정이 지나면 `attendanceTick()` → `chestsTick()` → 상자 칸·출석/연승/전술 칩·혜택 배지·상단 지갑을 새 날 기준으로 다시 그리고 짧은 토스트 1회. 열려 있는 상점·출석·열쇠 안내·도전 시트 갱신은 기존대로.
- 실측: 수령 완료 상태(배지 없음 · `_midTimer` null · `_dayTimer` 준비) → 자정 경과 → `lc-attend` 배지 표시 · aria `일반 상자 받을 수 있어요` · days 1→2 · 토스트 1회 · 재호출 무동작 · `_midTimer` 미생성. 실제 타이머 발화: KST 23:59:59.35 시점 예약 899ms → 1.7초 뒤 자동 갱신 + 다음 날 재장전.

### 🏸 셔틀콕 시인성 — 코르크 테두리 (`js/shuttle.js`)
- 흰 코르크 뒤에 어두운 뒷면 확장 껍질(1.34×)을 1콜 추가 → 흰 네트 테이프·밝은 해변 하늘 위에서도 셔틀 윤곽이 또렷합니다.
- 3코트 실측(밝기 최대−배경 평균): 체육관 **48→111** · 해변 103 · 네온 152 · 낙하지점 링 점등 · 드로우콜 <400 · 콘솔 0.

### ✅ 검증
- `test/verify-v12912.py` **17/17 PASS** → `/workspace/downloads/verify-v12912.json`.
- 캡처(`/workspace/downloads/v12912-*.png`): `v12912-ready-before-after.png`(준비자세 before/after 정면·측면·후면) · `v12912-jump-seq.png`(점프스매시 가위차기 8컷) · `v12912-lunge-return.png`(런지→복귀 10컷) · `v12912-court-{gym,beach,neon}.png` · `v12912-court-shuttle-zoom.png`.
- 실제 변경 = `main.js`(JUMP_G) · `athlete.js`(자세 2줄) · `i18n.js`(복수형) · `ui.js`(자정 타이머) · `shuttle.js`(코르크 테두리) + 버전 문자열 + CHANGELOG + verify + dist(`court-smash/`).
- 미검증: 실기기(A25) 점프 손맛·60fps 체감, APK(지시대로 미빌드).

## v1.29.11 — 2027-01-01 (금요일 🔑 연속 개봉 상점 링크 · 🌅 자정 즉시 갱신 · 🌐 EN 5차 · ♿ 접근성 3차 · 3코트/전체 동선 스모크)

### 🔑 연속 개봉 요약 편의 (`js/ui.js` · `index.html` · `css/style.css`)
- **`[상점에서 열쇠/상자 보기 ›]` 링크**: 연속 개봉을 마친 요약 화면에서 다음 상자를 열 수 있는 후보(무료/열쇠 충분)가 없고, **대기 중인 상자(잠김·해금 중)가 있는데 보유 열쇠가 부족**할 때만 요약 링크 바로 위에 작은 텍스트 링크(`#chest-shop-link`, 높이 30px 알약형)로 노출합니다.
  - 숨김: 다음 상자를 열 수 있을 때(`[🔑 하나 더 열기]` 노출) · **1회성 출석 상자(직접 개봉 · `r.direct` → `st.oneTime`)** 요약 · 대기 상자 없음 · 열쇠 충분 · 1장만 열었을 때.
  - 탭(`chestShopLinkTap`) → 상자 모달을 닫고 **상점을 열어 내 상자 4칸(`.kc-mine`)으로 스크롤**(모션 감소 시 즉시 이동) · `aria-label="상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 N개 상자"`.
  - 실측: 일반(무료) → 에픽(🔑2로 이어 열기, keys 3→1) → 연속 2회 요약(레전드 🔑8 / 보유 1 부족) → 링크 노출 → 탭 시 상점 열림 + 스크롤 828px · 390/320 모두 뷰포트 안(가로 넘침 0).
- **자정(KST) 넘김 즉시 갱신** (`_checkMidnight` · `_ensureMidTimer` · `_daySeen`):
  - 탭 복귀(`focus`/`visibility`)와 **1초 틱**(`_tickShopCountdown`) 양쪽에서 날짜 변경을 감지 → **열려 있는 상점 모달**(상위 3등급·오늘의 상점 6칸·오늘 날짜 라벨)과 **출석 모달**(혜택 `#benefit` · 열쇠 안내 `#key-info`, 출석 달력 일째·수령 가능 상태)을 즉시 다시 그리고 짧은 토스트 `🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요` 1회(중복 0).
  - 자정 넘김 시 `attendanceTick()` 으로 새 날 출석일(+1)·월 전환을 먼저 반영 · 상자 확인 모달이 열려 있으면 남은 시간·열쇠 표기도 갱신.
  - `_midTimer` 는 상점·혜택·열쇠 안내 모달 중 하나라도 열려 있으면 1초 감시, 모두 닫으면 즉시 정리.

### 🌐 EN 5차 — 결과 성장 요약 비트 · 전 패널 잔존 한국어 0 (`js/i18n.js` · `ADD14` · `RULES14`)
- **결과 화면 성장 요약**: `스킬 조각 +1` → `Skill shards +1` 등 레벨업 스킬 조각 · 연승/최고 연승 · 만렙 `최고 레벨 · EXP 0` · `3연승 · 최고 15` 문장 전부 영어(실제 시합 결과+연승·보너스·레벨업·전술·보스 격파 상태 전수 스캔 0건).
- **전술·혜택·스킬**: 전술 시트(기본/3·3 완료 수령 가능/수령 완료 · `🔑 열쇠 1개 받기!` · `내일 자정에 새 도전과 함께…` · `오늘 🔑 열쇠 수령 완료`) · 혜택 전술 탭 3상태(+`aria-label`) · 스킬 모달(`해금 가능` · `코인 부족` · `+1 강화`) → 0.
- **도전 시트 전수**: 6개 조(미해금~최고) × 트로피 3구간 × 보스 격파/칭호/승급 상태 — `🔥 도전!` · `🔥 최종 도전!` · `🏆 최종 BOSS` · `보스 도전` · `최종 보스 도전` · `🏆 N 도달` · `보스 X 격파 → Y 정식 승급 + 🔑 +N · 상자 +N · 🎖 승급 배지 + 🪙 NG` · `S조 최종 보스 … 격파 관문 · 이기면 …` · `황금 칭호 …` → 0.
- **성장 패널**: 만렙 / 신규·빈손 / 자원 풍족 3상태 + 접힘(오늘의 미션·도감·도장깨기) 펼침 실화면 → 0 (`번개`, `해금 가능` 등).
- **설정·기타 패널**: 설정 전체(고급 설정 펼침 · 테스트 전용 관리자 패널 제외) + 상점 · 혜택(출석) · 열쇠 안내 · 도감 보효과 · 파편 합성 · 트로피 로드 · 훈련장 · 가방(`아직 미해금` · `프레임 장착 중` 등 파츠 aria-label) → 0.
- **연속 요약·상점 aria-label·자정 토스트 EN**: `See keys & chests in Shop ›` · `See keys and chests in Shop · N chest short on keys` · `⏩ Show all · reveal N cards at once` · `🔑 Open one more · Next chest: …` · `🌅 Midnight passed — today's shop and attendance have been refreshed`.
- 사전 `ADD14` + 고우선 규칙 `RULES14`(RULES14→R13→R12→R11→RULES) · DICT 중복 키 증가 0.

### ♿ 접근성 3차 (`js/ui.js` · `index.html` · `css/style.css`)
- **상점 카드 aria-label 전수**: 상위 3등급 상자 `.kcc-shop` 3장 `role=button tabindex=0 aria-label`(등급·상자명·스킨 확률·필요/보유 열쇠·열기 가능/부족) · 오늘의 상점 `.kcd-cell` 6칸 `aria-label`(상품명·등급·가격/보유 중) · 내 상자 `.kc-chest` 4칸 `role=button tabindex=0 aria-label`(빈 칸·상태·열쇠 필요/보유) · Enter/Space 키보드로 상점 상자(열쇠 부족 안내 토스트)·내 상자(확인 모달) 동작.
- **연속 요약·버튼 aria**: `.cos-chain#co-chain` `role=group aria-label`(연속 개봉 N회 · 누적 … 한 문장, 내부 시각 요소 `aria-hidden` — 중복 낭독 방지) · `#chest-skip` `aria-label="⏩ 빨리 보기 · 남은 N장 한 번에 펼치기"` · `#chest-more` `aria-label="🔑 하나 더 열기 · 다음 상자: …"` · `#chest-shop-link` aria-label.
- **`prefers-reduced-motion` 프리미엄 윙·오로라 정리**: `#chestopen.co-lite` 와 `@media (prefers-reduced-motion: reduce)` 양쪽에서 `.co-wings.show`(및 `.cw-l/.cw-r`) · `.co-aurora.hint/.show` · `.co-teaser.aurora` · `.ct-slit` · `.co-spk/.co-pt` 의 `animation: none` + 윙·오로라 `opacity: 0`(티저 오로라 힌트는 0.35 고정) — 깜박임 0. 일반 모드에서는 기존 연출(윙 `coWings`/`cwFlapL` · 오로라 `coAurora` · 티저 `ctHue`) 그대로 유지(실측).

### 🧪 3코트 · 전체 동선 · 보호선 스모크
- **3개 코트(체육관·해변·나이트 네온)**: 적용/배경 확인 · 드로우콜 143 / 128 / 139 · 삼각형 89,939 / 93,858 / 88,505 · **8사이클(24회 왕복) 후 지오메트리 200 · 텍스처 119 고정(누수 0)** · WebGL 컨텍스트 로스트 0 · 콘솔/페이지 오류 0.
- **전체 동선**: 시합 시작 → 11점 완주(11:5) → 결과 → `[🔑 다시 하기]` 리매치(serve · 0:0) · 가방(썬더 골드 3/4 `파츠 이어 모으기`) → 카드 탭 인라인 파츠 상세(4파츠 · 파편 합성 링크) → 파편 합성 결과 → 3D 뷰어 열림 — 오류 0.
- **보호선 무변경**: 확률·보상·밸런스·AI·스텝(체력/이동) · `config.js` 상수 16종 + `store.js` 추첨/개봉/상점/출석 함수 12종 + `SHOP_CHEST_KEYS` 원문 동일(버전 문자열 제외) · `ai.js`·`athlete.js` 변경 0.

### ✅ 검증
- `test/verify-v12911.py` **28/28 PASS** → `/workspace/downloads/verify-v12911.json`.
- 캡처(`/workspace/downloads/`, 18장): `v12911-01-chain-shop-link` · `02-shop-from-link` · `03-shop-link-320` · `04-midnight-shop-toast` · `05-en-result` · `06-en-challenge` · `07-en-growth` · `08-en-tactic` · `09-en-shop-link` · `10-reduced-aurora` · `11-reduced-wings` · `12-court-gym` · `13-court-beach` · `14-court-neon` · `15-result-rematch` · `16-bag-inline` · `17-craft-result` · `18-viewer`.
- 실제 변경 4파일(`index.html`·`style.css`·`ui.js`·`i18n.js`) + CHANGELOG + 신규 verify + dist(`court-smash/`) 6파일 · `privacy.html` 은 `8fd7c85` 개정본 내용 유지(버전만 `v1.29.11`).

## v1.29.10 — 2027-01-01 (금요일 🔁 연속 개봉 누적 요약 · ⏩ 빨리 보기 · 프리미엄 박스 무분할 · EN 4차 스캔 · 타이머 재동기화 · 접근성 2차)

### 🔁 연속 개봉 심화 (`js/ui.js` · `index.html` · `css/style.css`)
- **연속 개봉 N회 · 누적 획득 요약**: `[🔑 하나 더 열기]`로 이어 열 때만 체인 누적을 유지해(단발 개봉·로비·상점·출석에서 바로 열면 새로 시작) 결과 요약 아래에 **`🔁 연속 개봉 N회` + `누적 🪙 +X · ✨ 파편 +N · 🏸 새 파츠 +N`** 한 줄 카드(`.cos-chain` · `#co-chain`)를 표시합니다(2회 이상일 때만, 1회면 숨김).
  - 누적 규칙: 골드 = `coins + bonusCoin`, 파편 = 중복 스킨의 등급 파편(`dupShards`), 새 파츠 = 신규 스킨·파츠 1개씩.
  - 실측: 단발(요약에 누적 0) → 레전드 연속(2회 · 누적 🪙+53 · 새 파츠 +2) → 에픽 3회째(연속 3회 · 누적 🪙+204 · 새 파츠 +3). `.cos-item` 카드 수 불변식 유지.
- **`[⏩ 빨리 보기]`**: 카드가 2장 이상 남아 있을 때만 `⏩ 빨리 보기 · 남은 N장` 노출 → 탭 한 번에 남은 카드를 연출 대기 없이 펼치고 요약으로(`chestSkipAll` · `skipBusy` 더블탭 1회 · `skips`/`skipped` 기록). 개봉 전(1·2단계)·1장 단발 상자·프리미엄 1장 카드·요약 후에는 자동 숨김. 320×568에서도 버튼·요약·`[하나 더 열기]`·`[확인]` 모두 뷰포트 안(가로 넘침 0).

### 🛠 프리미엄 박스 본체 '세로 슬라이스' 결함 수정 (사용자 스크린샷 지적 · `js/ui.js` · `css/style.css`)
- 원인: 프리미엄 박스(그랜드 마스터/프로/챌린저)의 포스터형 원본 아트 위에 5×3 = 15조각 `.co-shard` 겹침이 크랙 탭마다 3.5%씩 어긋나게 겹쳐져, 본체가 세로로 찢긴 슬라이스처럼 보였습니다.
- 수정: 프리미엄 박스는 **조각 분할을 만들지 않고**(`_buildChestShards` 프리미엄 조기 반환 + `.co-card.premium .co-shards { display: none }`) 한 장 그대로 표시 → 탭·승급 반전·폭발(윙) 순간에도 아트가 깨지지 않습니다. 일반 상자(우드~레전드)의 15조각 균열 연출은 그대로 유지.

### 🌐 EN 4차 최종 스캔 (`js/i18n.js` · `js/main.js` · `add12/add13 · rules12/rules13`)
- **동적 토스트**: 온라인 복귀 토스트(`🌐 Back online! …` 신규) · 서버 에러 상세(`서버: …` → `Server: …`) · 온라인 상태/대기/에러 문구 · 훈련·성장·감정표현·출석·상점 토스트 120문장 → 잔존 한국어 **0**.
- **훈련 결과 화면**: 발사기(목숨 소진·훈련 종료/발사기/성공 수·N회/최다 콤보·N콤보/최고 구속/획득 코인) + 코스(훈련 완주/타구 코인/완주 보너스/입장료/순수익 코인/획득 EXP/일반 경기 대비 · N배/안내 2종) → 0. 캡처 `v12910-10-en-trainend`.
- **레벨업 축하 팝업**: LV 100 만렙 달성 보상 · `· N레벨 남음 · 🎁 LV N OO 상자` → 0. 캡처 `v12910-11-en-levelup`.
- **온보딩·튜토리얼 팁**: 첫 90초 환영 타이틀·설명·CTA, 4단계 title/kicker/arrowLabel/hint/tip, 칭찬 문구 7종, `밀기` → `Push` → 0.
- **연속 개봉 UI**: `🔁 Open N in a row` · `Total` · `✨ Shards +N` · `🏸 New parts +N` · `⏩ Show all · N left` · `● Common grade` 등급 기호 라벨 → 0. 캡처 `v12910-13-en-chain-summary`.
- 사전 `ADD12`(5) + `ADD13`(41) · 고우선 규칙 `RULES12`/`RULES13`(RULES13→RULES12→RULES11→RULES 순).

### ⏱ 오프라인↔온라인 복귀 · 타이머 정합성 (`js/ui.js` · `js/main.js`)
- `ui.resyncTimers()` 신설 → **탭 복귀(`visibilitychange`) · 창 포커스(`focus`) · `pageshow` · `online`/`offline`** 순간 즉시:
  - 상자 대기 타이머: `chestsTick()` + 시그니처 비교로 남은 시간·'열기!' 상태를 0.4초 틱을 기다리지 않고 즉시 정확히 렌더(실측 60:00 → 30분 경과 후 30:00 → 완료 시 ready/열기!).
  - 상점 카운트다운: `#kc-daily-cd` 즉시 재계산·인터벌 재정렬(1시간 경과 시 −1h), KST 자정이 넘었으면 오늘의 상점·상위 박스 자동 재렌더(`dayRolled`).
  - 상자 확인 모달(`#chest-confirm`)이 열려 있으면 남은 시간·열쇠 표기도 즉시 갱신.
- 온라인 복귀 시 `🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요` 토스트 + 재동기화.

### ♿ 접근성 2차 · 색맹 대비 · 경합 QA (`js/main.js` · `js/ui.js`)
- **ModalA11y**(`initModalA11y` · `window.__csA11y`): 모든 `.overlay`(동적 모달 포함)가 열리면 첫 조작 요소로 포커스 이동·이전 포커스 저장, 닫히면 복원, 모달 안 Tab 가둠(14회 연속 Tab 유지). **Escape** 는 뒤로가기와 같은 `_closeTopModal` 경로로 최상위 1단계만 닫고, 종료 확인 모달이 떠 있으면 그것부터 닫습니다. **강제 튜토리얼·온보딩 잠금 중에는 Escape·뒤로가기 모두 모달을 닫지 않고 종료 확인만**(`exit-confirm-forced`, 잠금 카운트 기록), 잠금 해제 후 정상 복귀.
- **색맹 대비 기호+라벨**: 등급을 색만으로 구분하지 않도록 `● 일반 · ▲ 고급 · ◆ 레어 · ★ 에픽 · ♛ 레전드 · ✦ 히든` 기호를 병기 — 개봉 카드 등급 칩(`.cr-gbadge`), 티저 등급 배지(`#co-gbadge` — 티저 사다리의 색·단계 그대로, 실제 등급 색 누출 0), 가방 히어로·3D 등급 배지, 합성 결과 팝업, 상점 상위 3등급 라벨.
- **더블탭 자동화**: 오늘의 상점 같은 칸 2연타 1회 차감 · 상점 상자 2연타 1회만 개봉 · 출석 3연타 1회 지급(+150G·claimed 1) · 전술 열쇠 2연타 1회 수령 · 파편 합성 2연타 1회만 소모(busy).
- 콘솔/페이지(WebGL) 오류 0 · 390/320 가로 넘침 0.

### ✅ 검증
- `test/verify-v12910.py` **26/26 PASS** → `/workspace/downloads/verify-v12910.json`.
- 캡처(`/workspace/downloads/`): `v12910-01-premium-teaser-badge` · `02-premium-intact-wings` · `03-premium-card-chip` · `04-single-summary-no-chain` · `05-skip-button` · `06-chain-summary-390` · `07-chain-summary-3` · `08-skip-320` · `09-chain-summary-320` · `10-en-trainend` · `11-en-levelup` · `12-en-skip-button` · `13-en-chain-summary` · `14-grade-glyph-shop` · `15-result-regression`.
- 보호선 무변경: `config.js` 상수 16종 + `store.js` 추첨/개봉/상점/출석 함수 12종 + `SHOP_CHEST_KEYS` 원문 동일(버전 문자열 제외), `ai.js`·`athlete.js`(스텝/모션) 버전 외 변경 0.
- 실제 변경 5파일(`index.html`·`style.css`·`ui.js`·`i18n.js`·`main.js`) + CHANGELOG + 신규 verify + dist(`court-smash/`) 6파일.

## v1.29.09 — 2027-01-01 (금요일 🔑 상자 연속 개봉 · 발광 경계/윙 마감 · 헤더 가독성 · EN 3차 스캔 · 경합 가드)

### 🔑 상자 연속 개봉 — `[🔑 하나 더 열기]` (`js/ui.js` · `index.html` · `css/style.css`)
- `#chestopen` 결과 요약에서 **대기 중(열 준비 완료)이거나 보유 열쇠로 바로 열 수 있는 상자**가 있으면 요약 아래에 **`[🔑 하나 더 열기]`**(부제: `다음 상자: OO 상자 · 🔑 N개` / `· 무료`)를 노출합니다. 탭하면 로비 왕복 없이 다음 상자를 바로 개봉(열 준비 완료는 열쇠 0 차감, 잠긴 상자는 `openChestSlot(i,{instant:true})`로 열쇠 차감).
- **후보 선택**: 열 준비 완료(무료) 우선 → 열쇠로 열 수 있는 상자는 열쇠 비용이 낮은 순 → 슬롯 index. **1회성 상자(출석 즉시 개봉 등)·열쇠 부족·슬롯 0건이면 자동 숨김**(`chestNextCandidate` · `_refreshChestMore`).
- **중복 차감·경합 방지**: `st.moreBusy` + 280ms 쿨다운(`_chestMoreAt`) → 같은 버튼 3연타에도 **1회만 차감**(열쇠 5→4, 슬롯 1개 소모 실측). 체인 중에는 닫힘 콜백(`onChestRewardClosed`)을 미루고 마지막에 1회만, 상점 시트(`#keychest`)는 다음 상자 연출 동안 숨김 유지.
- 결과 요약의 `.cos-item == 카드 수` 불변식·보상/확률/열쇠 상수는 그대로(기준 `a4fd127` 대비 config 13종 + store 12종 원문 동일).

### 🎨 개봉 연출 마감 (사용자 캡처 지적 2건 + 접근성)
- **무지개 후광(그랜드마스터/히든) 사각 경계 제거**: conic-gradient 원판이 카드 사각형으로 잘려 보이던 `.co-aura.show.rainbow` 에 **원형 소프트 `mask-image`** 를 적용하고, 프리미엄 박스 아트(`.co-card.premium .co-img/.co-base>img`)의 방사형 페이드를 안쪽(54%→100%)까지 당겨 **직사각형 이미지 복사본 같은 경계**를 없앴습니다.
- **프리미엄 골든 윙 → SVG 깃털 글로우 윙**: 각진 `clip-path` 폴리곤(`i.cw-l/r`)을 제거하고 `index.html`의 **SVG 금빛 깃털 4겹 + 코어 방사형 글로우**(`#cwGold`/`#cwCore`)로 교체, `drop-shadow` 소프트 글로우와 기존 `cwFlapL/R` 날갯짓 유지.
- **상단 헤더·남은 보상 배지 가독성**: `.co-head`/`.co-countdown` 을 **z-index 12** 로 올려 빛줄기·섬광(z 1~9) 뒤로 지나가지 않게 하고, `.co-head` 에 **반투명 다크 백드롭**·`.co-gold` 외곽 다크 링·`.co-countdown` 불투명 다크 배경을 적용. 타이틀·프롬프트·스크롤(z 8)도 연출 레이어 위로 정리 → 폭발 순간에도 `headHit/goldHit/cdHit` 실측 통과.
- **320 좁은 화면**: `(max-width:340px), (max-height:620px)` 에서 스테이지 168px·아트 `zoom:.82`·윙/타이틀/프롬프트/버튼 압축 → 요약+`[🔑 하나 더 열기]`+`[확인]` 이 568px 화면 안에 모두 들어옵니다(가로 넘침 0).
- **스크롤 점프 완화**: 카드마다 `scrollHeight` 로 튀던 자동 스크롤을 **`_chestScrollTo`**(이미 보이면 0, 아래끝이 잘릴 때만 부드럽게 bottom 정렬 · 모션 감소 모드 auto)로 교체. 요약 표시 전에 연속 버튼을 먼저 갱신해 높이 변화를 반영하고 rAF 로 한 번 더 맞춤 — 카드 지연 타이머가 요약 스크롤을 되돌리지 않게 `!st.summaryShown` 가드.
- **모션 감소·배터리 절약(`co-lite`)**: `prefers-reduced-motion` · Save-Data · 저배터리(≤20% & 충전 중 아님, `navigator.getBattery`)을 감지해 `#chestopen.co-lite` 적용 — 셰이크/퀘이크·반복 플래시 제거(1회), 파티클 18/30→5/8·스파클 9/14→2/4, 오로라/별가루 정지. `@media (prefers-reduced-motion: reduce)` CSS 폴백도 추가.
- **aria-live 카드 공개 안내**: `#chestopen` 에 `role="dialog" aria-modal="true" aria-labelledby` + 시각적으로 숨긴 `#co-live[aria-live=polite]` — `상자 열림! 보상 N장` → `보상 카드 i/N · 이름 · 부제` → `보상 N종 확인 완료`(ko/en 번역).

### 🌐 EN 3차 스캔 — 1:1 온라인 런타임 · 가방/도감/합성 · 스킨 보유효과 (`js/i18n.js` · `js/online.js`)
- **1:1 온라인 실제 런타임 상태 메시지**: 대기열(트로피 범위 `±150/300/500 · 내 🏆 N`, `닉네임 중복을 확인하는 중… …`, 범위 확장/마지막 안내, 중복 닉 매칭 차단), 대기실(방장/게스트 · 핑 Nms · 닉네임 합성, 같은 닉 안내, 준비/카운트다운), 재연결/끊김 배너 5종, 리매치 노트 4종, 토스트(오프라인 두 줄·중복 닉·20초 AI 전환), 서버 오류 접두 `Server:` — EN 잔존 한국어 **0**.
- EN 모드에서는 자동 닉네임을 `PlayerNN` 으로 생성(`'선수'` 대신).
- **가방·도감·합성·보유효과 실표시**: 가방 4탭(라켓/스킬/코트·의상/내 거트) + 스킨 인라인 상세(보유효과·획득 방법·파츠 4종·미보유 aria-label) + 도감 전체/등급 필터/속성 진화 안내 + 도감 보유효과 모달 + 파편 합성 모달(실패 연출→성공 결과 팝업) + 3D 뷰어 패시브 + 유니폼 표시(`👕 C조 유니폼 · 코발트`) — EN 잔존 한국어 **0**.
- `ADD11`(연속 개봉·방 안내·파츠·유니폼 색·예시 placeholder) + **`RULES11` 고우선 규칙**(기존 일반 규칙보다 먼저 매칭: 트로피 범위·대기열·중복 닉·상대 찾음·오프라인·헤더 메타·보너스 골드·연속 개봉/live 안내).

### 🛡️ 경합 가드 · 누수 정리 · 미사용 AI 필드 (`js/ui.js` · `js/ai.js`)
- 개봉 모달이 열려 있으면 `onChestTap`·`shopChestTap` 추가 개봉 차단, 오늘의 상점 같은 칸 **280ms 쿨다운**(더블탭 1회 구매), 전술 열쇠 수령 **350ms 쿨다운**.
- 개봉 중도 닫기 15회 + 도감/합성/상점/혜택 왕복 20회 실측: `_co=null`·잔상 0·`_shopCdTimer`/플래그 해제·예외 0.
- `js/ai.js` 에서 읽는 곳 없던 필드 정리(동작 변화 0): `tx/tz` · `onFootstep` · `lastTarget` · `serveAnim` · `served` · `late` 계산 블록 제거. `anticX`·`attackRisk`·`setStaminaProfile` 등 AI 공식/행동은 무변경(300프레임 스모크 정상).

### ✅ 검증
- `test/verify-v12909.py` **23/23 PASS** (`/workspace/downloads/verify-v12909.json`): 버전 통일·정적 마커·상수 무변경(13+12종)·dist 반영·변경 범위(6파일) / 연속 개봉 실측(3연타 1회 차감·무료·에픽 연속·자동 숨김·출석·상점 시트·aria-live) / 모션 감소·배터리 co-lite / CSS 마감·탭 히트 / 320·EN 연속 / EN 3차 스캔 잔존 0 / 경합·누수·모달 왕복 / 회귀(전설 상자 파티클 30·14, 합성, 출석, 상점, 시합 결과, AI 스모크).
- 이전 라운드 `verify-v12908.py` 의 B1~B12(기대감 빌드업·승급 반전·히트스톱·프리미엄 3종·사운드 피크 0.746·EN 2차·390/320 넘침·저장 손상 폴백·회귀)도 **전부 PASS**(버전 검사 Z만 1.29.09 로 인해 예상대로 불일치).
- 캡처(`/workspace/downloads/`): `v12909-01-more-button-390` · `02-more-continued-390` · `03-more-button-320-summary` · `04-premium-aura-stage1` · `05-premium-wings-fixed` · `06-header-burst` · `07-en-chest-more` · `08-en-online-queue` · `09-en-online-banner` · `10-en-bag(-codex-detail)` · `11-en-collection` · `12-en-evolve` · `13-en-viewer` · `14-reduced-motion`.
- 비고: `verify-v12902` 의 `hitstopMs == 150` 기대 등 과거 스펙은 v1.29.08 의 75ms 스펙이 기준. 밸런스·AI·스텝·3D 공식/에셋 변경 0.

## v1.29.08 — 2027-01-01 (금요일 🎁 상자 개봉 연출 전면 리뉴얼 · "까는맛" 풀 리디자인 · EN 2차 스캔)

### 🎁 상자 개봉 연출 전면 리뉴얼 (`js/ui.js` · `css/style.css` · `index.html` · `js/audio.js`)
- 사용자: `"그리고 상자"` · `"까는맛더나게"` · `"개봉연출"` · `"고민많이하고바꿔봐"` — 라이브 모바일 게임(브롤스타즈·클래시로얄·FC모바일) 급 손맛으로 **#chestopen 개봉 엔진을 통째로 재설계**했습니다. 확률·보상·열쇠 수급 상수는 **한 글자도 건드리지 않았습니다**(아래 Z4 실측).
- **① 기대감 빌드업(Anticipation)**
  - 탭마다 상자가 **쫀득하게 스쿼시&스트레치 + 흔들림 강도 상승**(`--amp` 0.88 → 1.04 → 1.20 → 1.36 → 1.52 · 무게감 있는 `coShakeV`).
  - **등급별 티저 빛줄기** `.co-teaser` — 탭이 쌓일 때마다 등급 사다리 한 칸씩 올라가는 **회색→초록→파랑→보라→금빛→무지개 오로라**(`ct-b1/b2/b3` 부챗살 빛줄기 + 끝의 반짝이는 광선 머리 + 틈새 빛 `ct-slit` + 등급 색 후광). **히든('h')은 오로라 레이어**(`.co-aurora.hint` → `.show`)가 상자 뒤로 번집니다. 빛줄기는 상자 뒤(림라이트)에서 새어 나와 상자 밖 실루엣 위까지 뻗습니다.
  - **심장박동 진동**(`navigator.vibrate` 루브-더브, 탭마다 세게) + **라이징 오디오**(`sfx.chestTap(n, total, tier, key)` — 2번째 박동 + 상승 톤·노이즈, `stat.chestTease`).
  - 마지막 탭은 **약한 빛**: 승급 반전 등급(레어 이상)은 실제 등급 색을 **아직 숨기고** 직전 티저 빛을 유지합니다(색 누출 0).
- **② 승급 반전(Fake-out Upgrade Flash) — 실제 상위 등급일 때만**
  - `레어/에픽/전설/히든`이 실제로 들어 있을 때만 `_chestFinaleStart` → **약한 빛(weak, 직전 등급 색)** → **한 박자 멈춤(hold 105ms, 빛이 가는 선으로 오므라듦)** → **팡! 실제 등급 색 섬광(pang, 히든은 prism 무지개)** → 뚜껑 폭발. `co-upflash` 의 weak→hold→pang 순서·색·배율 실측.
  - 일반/고급 상자는 거짓 승급 **0**(weak/hold 미발동 · `fakeout.fired=false`). 반전 소리는 `chestFakeWeak`(약한 빛) + `chestUpgrade`(팡!).
  - **중복(파편 전환)도 그 파편 등급으로 계산** — 에픽/전설/히든 파편이면 진짜로 승급 반전·등급 색이 터집니다(예: 에픽 중복 → 보라 반전 → `에픽 파편 +1`).
- **③ 뚜껑 폭발 & 히트스톱**
  - 최종 탭 → **히트스톱 75ms(0.06~0.09s)** → 화면 순간 플래시 → **미세 셰이크**(`#chestopen.quake`, `coQuake`, 밀리터리 드럼식 0.19초) → 뚜껑이 휙 날아가고 **방사형 파티클 18/30개 + 스파클 9/14개**(`.co-spk`) → 등급 타격음 `chestImpact(tier)` + `chestBurst(tier)` + 팡파르(`chestFanfare`, 전설·히든).
  - 히든은 추가 펄스, 프리미엄 박스 3종은 **금빛 날개 플래시**(`.co-wings.show`) + **전용 윙 사운드**(`chestWings`) + `premiumFanfare` 한 방 더.
  - 폭발음·최악 겹침(약한 빛+승급+타격+폭발+윙+프리미엄 팡파르+팡파르+동전+카드 동시) OfflineAudioContext 실측: **클리핑 0 · 최대 피크 0.746(<0.90)** · 라이징 오디오 피크 상승(0.42→0.45→0.53).
- **④ 3D 파츠 카드 극적 등장**
  - 카드가 **살짝 뒤집히며 탄성 바운스**(`crFlipIn`)로 등장, 히어로 카드는 **실제 3D 파츠 클로즈업 WebP**(`assets/parts/*.webp`)를 68px 크게 + 빛 스윕(`::after`) + 등급 글로우(에픽/전설/히든).
  - **중복 → 등급 파편 +1 카드**: `… 프레임 / 에픽 파편 +1 · 🪙 +6 전환` + **✨+1 배지**(`.cr-ico-dup`) + 스윕 — 아쉬움 최소화.
  - 프리미엄 박스는 **미보유 4파츠 풀세트 확정 카드**(`premfull` hero · 3D 라켓 썸네일 · NEW).
  - 결과 요약은 **그룹형**(`co-sum2`: 획득 보상 → 🪙 골드 / 🧩 스킬 조각 / ✨ 파편 / 🏸 파츠 행)으로 한눈에. 기존 `.cos-item` 카드 수 == 카드 수 불변식 유지.
  - 좁은 화면(320)에서 카드가 많아도 `[확인]` 버튼이 잘리지 않게 **카드·요약 영역만 세로 스크롤**(`.co-scroll`) + 새 카드 자동 스크롤.
- **⑤ 빠른 리듬(연속 개봉 피로도 0)**
  - 전체 템포 쫀쫀하게: 폭발→첫 카드 공개 지연 **470ms(일반/고급) · 580ms(에픽) · 780ms(전설/히든)**, 카드 1장씩 팡팡.
  - **최종 탭 직후 한 번 더 탭하면 히트스톱/반전 건너뛰고 즉시 폭발+첫 카드**(`skipped`, 늦게 오는 예약 타이머는 `stimers` 가드로 중복 공개 0).
  - **출석 상자 즉시 개봉 · 상점 상자 · 프리미엄 박스 3종 모두 같은 `showChestReward` 엔진**으로 통일(출석: 슬롯·열쇠 0 변동 / 상점 마스터: 🔑10 그대로).
  - `ko`/`en` 완역(아래) · 390/320 가로 넘침 0.

### 🌐 EN 2차 스캔 — 결과 / 리플레이 / 온라인 / 인게임 콜아웃 + 상자 모달 (`js/i18n.js`)
- v1.29.07 에서 넘긴 영역 전수: 결과 화면 **16변형(+상세 펼침)**(승리/패배/온라인 승·패/상자 가득/연승/보스 실패·격파·최종/승급 성공·실패/프리미엄 보관·개봉·소진/스킨 보너스/전술·미션) · 리플레이 · 온라인 로비/방 · 인게임 HUD · **콜아웃 39종 + 힛태그 10종** · **상자 모달 전 등급(n/r/e중복/l/h)+프리미엄 실제** 단계·요약 → EN 모드 **잔존 한국어 0**.
- `ADD8`(상자 모달·결과 팁/보스/승급/프리미엄/연승/스킨보너스/콜아웃/온라인) + `ADD9`(보강 조각·온라인 합성 문장) + `ADD10`(스킨 능력치·패시브 문구 16종+오라) + 규칙 50여 종(결과 팁 숫자·`🔑 N개로 바로 열기 · N분 기다리기`·`재사용 대기 Ns`·스킨 패시브 합성 `… · EXP +N% · 오라` 등).
- **합성 문장 번역 함정 수정**: 결과 보상 줄·승급 보상(`🪙 +500 · 스탯 포인트 +2`)을 `<span>` 조각으로 분리해 숫자만 있는 조각이 섞여도 전체 번역이 막히지 않게 함(온라인 닉네임 합성 문장은 규칙으로).
- **i18n 중복 키 제거**: ADD 블록에 두 번 있던 `"풀세트": "Full set"` 중복 제거 → esbuild 번들 경고 0(남은 경고는 기존 top-level this 2건).

### 🛡️ 저장 손상/예외 폴백 (`js/store.js`)
- `chests.inbox` 가 배열이 아니거나 잘못된 상자 타입이면 부팅 정리 + `grantChestSafe` 도 배열 보정(문자열이면 이전엔 `.push` 예외).
- `dailyShop` 저장본 검증(6칸·가격·통화·실제 파츠/스킬 조각만) → 어긋나면 재계산·재저장.
- 실측: 깨진 JSON / 타입 뒤섞임(위 두 항목 포함) / `setItem` 예외(Quota) 3케이스 모두 부팅·상점 6칸·구매·상자 지급→열기→모달·프리미엄 개봉·메뉴 갱신 예외 0.

### ✅ 검증 (`test/verify-v12908.py`)
- **20/20 PASS** — Z1 버전 1.29.08 통일(privacy 8fd7c85 개정본 유지·버전만) · Z2 리뉴얼 정적 마커 · Z3 오디오/저장 방어/i18n · **Z4 확률·보상·열쇠 상수·추첨/개봉/상점 함수 25종 기준 `8d73813` 대비 원문 동일** · Z5 dist 번들 반영 · Z6 회귀 diff(변경 = audio/i18n/index/store/style/ui + dist 6파일) · B1~B3b 등급 6종 빌드업·승급 반전·히트스톱/폭발·카드/요약·탭 스킵 · B4 프리미엄 3종 · B5 출석/상점 동일 엔진 · B6 콘솔 0 · B7 사운드 피크 · B8 EN 잔존 0 · B9 390/320 넘침 0 · B10 저장 폴백 · B11 회귀(합성·출석·상점·시합 결과) · B12 캡처 17장.
- 캡처(`/workspace/downloads/`): `v12908-01-teaser-blue` · `02-teaser-gold` · `03-fakeout-weak` · `04-fakeout-hold` · `05-fakeout-pang` · `06-lid-explosion` · `07-card-legend` · `08-card-hero-3d` · `09-summary-ko` · `10-teaser-purple` · `11-upgrade-flash` · `12-dup-shard-card` · `13-summary-dup` · `14-teaser-aurora` · `15-premium-wings` · `16-premium-card` · `17-premium-summary` · `390/320-{ko,en}-chest-summary` · `v12908-audio.json` · `verify-v12908.json`.

## v1.29.07 — 2027-01-01 (금요일 5. 인공지능 후속 · 🦶 스텝 부드러움 + 남은 오류 전수)

### 🦶 스텝 부드러움 전면 개선 (사용자: "오류 더 잡아줘" · "스텝 부드러움이랑")
- **원인**: v1.29.06 까지 스텝 이동은 한 걸음(`stepDur` 2~3프레임) 안에서 0→정점→0 이징을 반복하는 **톱니 모델**이었습니다. 걸음이 바뀔 때마다 루트 속도가 매번 0으로 떨어졌 다시 스파이크 쳤고(1프레임 정지 4회/50프레임 · 속도 저크 5.07 m/s/f), 좌우 반전·손을 뗀 순간도 한 프레임에 0으로 끊겼습니다(정지까지 0프레임 · 활주 0m).
- **연속 속도 모델 (`js/main.js`)**: 걸음 리듬(`stepKind/stepT/stepDur/footPhase/stepIndex/피벗/먼지`)은 그대로 두고 **루트 이동만 속도 적분**으로 교체.
  - `stepCruise(stepLen, stepDur, dt)` — v1.29.06 이징이 내던 **실제 평균 속도(m/s)** 를 식으로 그대로 재현(정속 4.22 m/s 동일 · 속도 상향 0).
  - 입력 이동: 목표 속도(입력 방향×cruise)로 지수 블렌드 `STEP_ACCEL_TAU 0.048s` — 걸음 경계 1프레임 정지 **0**.
  - 좌우 급전환: 반대 속도가 지수적으로 0을 지나 새 방향으로 차오름(몸통 yaw 최대 0.112 rad/f 유지 · 피벗 리듬 유지 · 반전 직후 정지 프레임 2→1(0을 지나는 1프레임만)).
  - 손을 뗄 때: 즉시 0 정지 → `STEP_STOP_TAU 0.034s` 관성 감속(약 0.13m 활주 뒤 정지 · 감속 10프레임 · 첫 프레임 2.58 m/s).
  - 홈 복귀: v1.29.06 의 "0.32m 스텝/0.20s" 사다리꼴 이징 평균속도 **1.26 m/s 등속**(중간 정지 0 · 후반 1.44의 톱니 제거) + 홈 0.30m 안에서 감속. 복귀 예산은 v1.29.06 과 같은 **이동 거리 비례**(0.32m당 0.030 = 약 8m)로 소모 → 홈까지 자동 복귀라는 기존 동작 그대로 유지.
- **샤세 스텝 완만화 (`js/athlete.js` · 샤세 블록만)**: 리드/따라발 공중 구간 `dur 0.085~0.150s`(속도 비례) · 들림 비율 **hold 0.86**(v1.29.06 0.48~0.84) · 이징 `smoothstep`→**사다리꼴(`trap`, 피크 1.50→1.22배)** · 리드발 ahead 상한 0.38 · 각도 제한 0.72−baseHalf → **0.78−따라발 뒤처짐**. 리드발과 따라발의 lag 균형으로 리치 초과(h>0.845) 0건(h 최대 0.78).
  - 스윙 앞발=라켓손쪽 다리 · 런지 발 규칙은 **손대지 않음**(diff 훅 구간 2624~2764 = 샤세/스텝 블록만).
- **실측 전(v1.29.06) → 후(v1.29.07)** — 같은 프로브·같은 프레임, 390px:
  - 직선 좌우 이동 50프레임: 걸음 경계 정지 프레임 **4 → 0** · 속도 저크 최대 **5.07 → 0.05 m/s/f** · 초반 가속 `0→0.41→1.24→1.68→1.68` → `1.24→2.12→2.74→3.17→3.48→3.70→3.96→4.22` (단조 증가) · 정속 4.22 m/s 동일.
  - 발 프레임 최대 이동 0.254 → 0.253 m · 리치 h 최대 0.41 → 0.78(≤0.845 · 리치 초과 0).
  - 좌우 반전: 반전 후 정지 프레임 2 → 1 · 몸통 yaw 최대 0.112 rad/f.
  - 정지(입력 해제): 활주 0프레임 → **10프레임**(0.62m 활주 감속 · 첫 프레임 2.58 m/s · 감속 저크 1.63).
  - 홈 복귀: 톱니(0.41→1.22→1.76·정지) → **1.26 m/s 등속** · 중간 정지 1 → 0.
  - 조작감(walk 벤치 24회): 도달률 100% 동일 · 정지 후 목표와의 거리 평균 **0.190 → 0.144m** · 25cm 초과 정지 **33.3% → 4.2%** · 오버슈트 0 유지 · 반전 도달 80% 속도시간 0.217 → 0.117~0.150s · 반전 오버런 0.38 → 0.15m.
- **봇 전장 보호선 재실측**(같은 시드) — `v1.29.03` 풀스택 Lv.100 고수 봇 20판 시드 3100~3119: 보스2 **12/20(60%) → 15/20(75%)** · 보스3 **16/20(80%) → 11/20(55%)** · 보스4 **9/20(45%) → 11/20(55%)** → **합산 37/60(61.7%) → 37/60(61.7%) 동일**. `v1.28.96` Lv.1 봇 12판/쌍: D조 12/12 유지 · 보스1 vs 초보 2/12 → 7/12 · 보스1 vs 중수 10→11/12 · 보스2(중수·고수) 0/12 유지 · 보스3/4 고수 0→1/12(각) · 보스0 vs 초보 9/12 → 7/12 — 봇 단일 쌍은 ±15~40%p 흔들림(기존 보고 관례 ±11%p 이상)이라 합산으로 판단(전체 33/96 → 39/96, +6.3%p = 더 민첩해진 사람 유사 봇이 조금 더 이김 · AI 파라미터·치트 무변경).

### 🌐 영문(EN) 잔존 한국어 마지막 구멍 20항목 + 규칙 4종 (`js/i18n.js`)
- 영문 모드 전수 스캔(로비·3탭·모달 15종)에서 발견한 잔존 한국어: `시합 시작 · C조 매치` · `C조 AI 자동 매칭 … ×1.4`(C/B~A/자강조/선수 조별) · `🥈 C조 · 🏆 350 / 5,000` · 토로피 로드 `미수령 보상 3개!`/`받기!`/`모든 보상 완료!` · 상점 안내 3줄(연승/열쇠/골드) · 열쇠 안내 3줄(KEY_SOURCES_TEXT·KEY_FUTURE_NOTE·연승 인정 범위) · 도전 시트 `✓ 통과`/`도전하기`/`0 ~ 299 🏆 · 친선 도전 …` · 상점 `열쇠 N개로 열기 🔑` → 사전 `ADD7` + 규칙(친선 도전 줄 · 🏆 N/5,000 · 미수령 보상 · C조 매치)으로 해결. 숫자 자리표시(#)가 `1:1` 같은 콜론 숫자에 먹지 않게 템플릿 `#` 개수 보정.
- 결과: EN 모드에서 로비 + 화면 3탭 + 모달 15종 **잔존 한국어 0**(한국어 버튼 라벨·테스트 전용 관리자 영역 제외). ko 모드 복귀 시 원문 그대로.

### 🧪 오류 전수 수색 · 회귀
- UI 스윕(390/320 · ko/en): 화면 3탭 + 모달 13종 가로 넘침 **0** · 콘솔/WebGL 오류 **0**.
- 기능 재검증: 파편 합성 실패(파편 −2 · 천장 1) → 성공(천장 0 · 새 파츠 저장) + 결과 팝업(`바로 장착`/`확인`) · 가방 인라인 상세 4파츠/합성 바로가기/✕ · 합성 모달 5단계 행·6칩 · 도감 보유효과 바 0/43세트 · 출석 2026-12-31 23:59 → 2027-01-01 00:01 월간 경계(리셋 후 1일차 수령 · 중복 차단 · 2일차 일반 상자 즉시 개봉 placed:false·slot −1·상자 4칸 미사용 · 2027-02-01 리셋) · 오늘의 상점 6칸(상위 파츠 🔑15/35 전용 · 일반 500G · 조각팩 3,500/6,000G · 열쇠 0게 차단).
- 그래픽 헬스: DPR 1.00 · 드로우콜 143 · 삼각형 77,971 · 지오메트리 122 · 텍스처 68(전 버전 동일).

### 📈 2년 밸런스 곡선 재실측 (`test/balance-v12907.py` — v1.29.03/04/06 경제 반영한 새 시뮬레이터)
- 시뮬레이터를 현재 실코드에 맞게 갱신: 등급별 파편 합성 5단계(n→a 2개 30%+5 … l→h 6개 10%+2 · 천장 14/19/27/43/45) · 중복 = 그 등급 파편 +1 + DUP_GOLD · 도감 4/4 보유효과 골드 보너스 · 일일 상점 500G/조각팩 3,500·6,000G/상위 파츠 🔑15·35 · 스킬 조각 [2,4,10,18,36]·코인 [600..8000] · 튜토리얼 일반 파편 +8.
- 결과(무과금 · 10판/일 · 승률 50% · 8회 중앙값): **Lv.100 723일**(723~724) · **스탯 완성 702일** · **코어 합계(스탯·전술·진화·스킬코인) 740일** · **스킬 만렙 703일** · **172파츠 전체 716일**(559~844) · 첫 합성 1일차 — 목표 밴드(730 ±18% = 598~861) **전부 안**, **상수 보정 0**.

### ✅ 검증
- `test/verify-v12907.py` **16/16 PASS** — 버전 1.29.07 통일 · main/athlete/i18n 정적 · 번들 반영 · 기준 `87eefdc` 대비 실제 변경 = `athlete.js`·`i18n.js`·`main.js` + dist 5파일 · athlete.js 훅 구간(샤세/스텝만) · 스텝 실측(전/후) · EN 잔존 0 · 번역 스팟 · 회귀(가방·합성·도감) · 날짜 경계·상점 · 그래픽 헬스 · 320 넘침 0 · 콘솔 오류 0 · 전/후 캡처.
- 캡처: `v12907-before-lobby-390.png` · `v12907-after-lobby-390.png` · `v12907-ingame-390.png` · `v12907-320-lobby.png` · 스텝 근접 스트립 `v12907-step-before-strip.png`/`v12907-step-after-strip.png`.
- 실측 JSON: `v12907-step-metrics.json` · `verify-v12907.json` · `v12907-balance-730d.json` · `v12907-after-{a,b,c}.json` · `v12907-boss{2,3,4}-fullstack.json`.
- 미검증: 실기기(A25) 터치 손맛·60fps 체감(헤드리스 60fps 틱·봇 시뮬만), APK 미빌드(지시대로).

## v1.29.06 — 2027-01-01 (금요일 5. 인공지능)

### 🤖 AI 유저 패턴 대응 — 같은 코너 연속 공격 예측 이동 (`js/ai.js` · `js/main.js`)
- 유저 타구의 **착지 좌우(x 부호)를 연속 기록**(`aiCornerRecord` · 최근 8타) → 같은 쪽 연속 **2타 0.33 · 3타 0.67 · 4타+ 1.0** 강도로, 난이도 `read` 에 비례해 그 쪽으로 미리 이동합니다: `anticX = 방향 × 강도 × read × 0.18m` — 초보/보스0 ±0.029 · 보스1 ±0.061 · 중수 ±0.076 · 고수 ±0.130 · 보스3 ±0.139 · 보스4 ±0.153 · 선수/보스2 ±0.162.
- 같은 쪽으로 이어지면 첫 반응도 최대 **−5%**(`anticSide = 강도×read`) 빠릅니다.
- 적용: `basePosition()` 좌우 + `recov=0` 난이도(초보·중수·고수·선수·보스0/1)의 히트 후 대기 자리. **반대 코너로 패턴을 깨면** 새 방향 기준으로 처음부터 다시 읽습니다(치트·순간이동·추가 실수 0).
- 새 경기마다 초기화(`startMatch`) · 서브는 패턴에서 제외(구종 습관과 같은 규칙) · 검증 훅 `__SR.aiCorner`.

### 🎯 상황별 샷 선택 — 네트 앞 중간 높이(1.1~2.3m) 네트샷(헤어핀/푸시) 신설
- **실측(전)**: AI 타구 중 `net` **0건** — 1.1~2.3m 높이대는 네트 앞이어도 드라이브 45% / 클리어 55% 뿐이었습니다.
- 이제 `nearNet` 이면 **스타일 net × 난이도 read × 0.5** 확률로 네트샷: 초보 1.3% · 보스0 4% · 고수 5.8% · 선수 7.2% · 보스4 12.8% · 네트형 22.5%. 그 외 높이·위치는 기존 그대로.

### 🔍 AI 정밀 감사 실측 (11점 단판 · 사람 유사 봇 실전 시뮬)
- **난이도별 반응·판단**(중수 봇 2판씩 · `test` 프로브): 반응 지연 초보 0.522s · 중수 0.221 · 고수 0.111 · 선수 0.089 / 예측 착지 오차 0.61m · 0.39 · 0.15 · 0.17 / 빈 공간 가중치(openW>0 비율) 0.030 · 0.061 · 0.085 · 0.136 / 전후위 반대 공간(depthW) 11% · 14% · 12% · 21% — 사다리 정상 작동.
- **코너 예측 이동 실측(후)**: |anticX| 최대 초보 0.029 · 중수 0.077 · 고수 0.132 · 선수 0.162 (설계값과 일치) · 같은 코너 연속 2타부터 발동.
- **밸런스 보호 — 전(v1.29.05) → 후(v1.29.06), 같은 시드**:
  - `v1.28.96` 보호선(12판/쌍 · Lv.1 봇): D조 vs 초보 **12/12(100%) → 12/12(100%)** · 보스0 vs 초보 **9/12(75%) → 9/12(75%)** · 보스1 vs 초보 **2/12(16.7%) → 2/12(16.7%)** · 보스1 vs 중수 **11/12(91.7%) → 10/12(83.3%)** · 보스2 vs 중수/고수 0/12 → 0/12.
  - `v1.29.03` 보호선(풀스택 Lv.100 고수 봇 20판 · 시드 3100~3119): 보스2 **15/20(75%) → 12/20(60%)** · 보스3 **14/20(70%) → 16/20(80%)** · 보스4 **9/20(45%) → 9/20(45%)** — 합산 38/60(63.3%) → 37/60(61.7%) = **−1.7%p**.
  - 튜닝 이력: 1차(±0.40m · 반응 −10% · 네트샷 스타일 비례)는 보스4가 4/20(20%)까지 떨어져 폐기 → 이동 0.18m · 반응 −5% · 강도 /3 · 네트샷 read 비례(×0.5)로 낮춰 보호선 안으로 복귀. 억까 치트 0(같은 이동·체력·판정 코드, 파라미터만).
  - 참고: 봇 시뮬은 같은 시드 재실행도 9/20↔7/20으로 흔들려(±11%p) 보스별 20판 단일 비교는 분산이 큽니다 → 3보스 합산으로 판단했습니다.
- **부수 발견(이번에 바꾸지 않음)**: `DIFF.smashChance/dropChance/netAttack/aggr` 는 AI 코드가 읽지 않음(스타일 가중치만 사용) · `opponent.recoverTimer`·`dbg.missed` 미사용.

### 🩺 금요일 그래픽·최적화 헬스 체크
- DPR 1.00(헤드리스 dsf 1 · ≥1.0) · 화질 상한 1.75/2.0/2.25 · 적응형 DPR 하한 1.5 · 그림자 ON(!PERF) · 드로우콜 **143** · 삼각형 **77,971** · 지오메트리 122 · 텍스처 68 · 콘솔/WebGL 오류 **0** · 390/320 가로 넘침 **0**.
- 회귀 0: v1.29.05 가방 인라인 파츠 상세(4파츠·합성 바로가기·✕ 뷰포트 안) · v1.29.04 파편 합성 모달(5단계 행·6칩) · v1.29.03 도감 보유효과 바(0/43세트).

### 🧹 기타
- `court-smash/privacy.html` 이 v1.29.05 dist 빌드에 남아 있던 구버전(8fd7c85 Play 스토어 개정 이전)이던 것을 최신본으로 동기화(v1.29.06 문서 버전).

### ✅ 검증
- `test/verify-v12906.py` **15/15 PASS** — 버전 1.29.06 통일 · ai.js/main.js 정적 · 번들 반영 · 기준 `8fd7c85` 대비 실제 변경 = `ai.js`·`main.js` 뿐 · 코너 패턴 값(초보 −0.029 … 선수 −0.162 · 보스0~4 · 반대 코너 리셋) · 네트샷 분기 확률 · anticSide 반응 ×0.955 · 경기 시작 초기화 · basePosition 실반영 · DPR/드로우콜/삼각형 · 회귀 3종 · 390/320 넘침 0 · 콘솔 오류 0.
- 캡처: `v12906-before-lobby-390.png` · `v12906-after-lobby-390.png` · `v12906-ingame-390.png` · `v12906-320-lobby.png` · AI 실측 `v12906-ai-before.json` / `v12906-ai-after.json` · 밸런스 `v12906-before-{a,b,c}.json` / `v12906-after-{a,b,c}.json` / `v12906-boss{2,3,4}-after.json`.
- 미검증: 실기기(A25) 터치 손맛·실기기 60fps, 사람이 같은 코너를 반복 공격할 때의 체감(헤드리스 봇 시뮬만), APK는 지시대로 미빌드.

## v1.29.05 — 2027-01-01

### 🎒 가방 `파츠 이어 모으기 · N/4` 탭 즉시 펼침 (사용자: "파츠이어모으기가 안눌려")
- **원인**: 카드 탭 자체는 정상 선택됐지만 파츠 상세 패널이 **43종 스킨 그리드 맨 아래(수천 px 아래)**에 그려져, 화면 위쪽 카드를 탭해도 아무 반응이 없는 것처럼 보였습니다(자동 스크롤/인라인/모달 0).
- **수정**: 선택한 스킨 카드가 있는 **그 줄 바로 아래에 전체 폭(`grid-column: 1 / -1`) 인라인으로 파츠 상세를 펼칩니다** (2열 그리드에서 왼쪽 카드를 눌러도 옆 칸에 빈 구멍이 안 생기게 그 줄의 오른쪽 카드 다음에 배치).
- **탭 직후 같은 프레임에서 스크롤 자동 맞춤** (`_bagRevealSkin` → 카드+상세가 한 화면에 들어오면 카드를 헤더 바로 아래로, 아니면 상세가 우선 보이게) → **스크롤 없이 뷰포트 안에** 4파츠(프레임·거트·그립·샤프트) 3D 클로즈업(`assets/parts/*.webp`) · 보유 파츠 `[장착]` 버튼 · 미보유 🔒 · `🔓 획득 방법` 이 바로 보입니다.
- **`✨ 파편 합성하러 가기 ›` 바로가기** 추가 — 미완성(미보유 파츠 있음) 스킨 상세의 획득 방법 바로 아래에서 파편 합성 모달을 1탭으로 열고, 닫으면 인라인 상세 그대로 유지.
- **접기**: 같은 카드를 다시 탭하거나 헤더의 **`✕` 닫기 버튼** → 깔끔하게 접힘. 다른 카드를 탭하면 선택이 그 카드로 이동. `보유 중`/`도감 전체` 탭·등급 필터·가방 메인 탭 전환·가방 이탈 시 선택 정리.
- **ko/en**: `Keep collecting parts · N/4` 카드 → 탭 → 영문 상세(`How to get` · `Equip` · `✨ Go to Shard Craft ›` · `View in 3D`) 잔존 한국어 0.
- 온보딩 4→5단계(`onboardBagCardTap` · `.ob-gift-btn`)·뒤로가기와 그대로 호환 — 5단계 [장착] 버튼이 인라인 상세 안에서 뷰포트에 들어옵니다.

### ✨ 영문 Shard Craft 모달 마감
- **등급 배지 좌우 여백**: `.ev-grades` 54→**66px**(≤360px 46→58px) · `.ev-g` 좌우 패딩 4→6px(≤360px 4px·9.5px 글자) → `Common`/`Legend` 글자가 테두리에 닿지 않음.
- **상단 6등급 파편 칩 3×2 정렬**: flex-wrap 에서 `Hidden 2` 하나만 2줄째 전체 폭으로 늘어나던 것을 `display:grid; repeat(3, minmax(0,1fr))` 로 바꿔 항상 3×2 동일 폭(ko/en 공통 · 320에서도 넘침 0).

### 👆 온보딩 ① 설명 배지 배치
- `① 아래 시작 버튼을 눌러요!`(`#ob-guide`)가 노란 `시합 시작` 버튼을 덮던 문제 수정 — 대상이 온보딩 카드 안(`①`·`⑥`)이면 **컴팩트 배지(12px·패딩 3/10px)를 카드 상단에 붙여 카드 바로 위 빈 공간에** 배치하고, 로비의 `#start-btn`·카드 제목·손가락과 겹치면 자동으로 비켜(버튼 바로 아래 → 넘치면 버튼 위) 배치합니다. 상단 고정 카드(`ob-top`)일 때는 카드 바로 아래에 붙습니다.

### ✅ 검증
- `test/verify-v12905.py` **22/22 PASS** — 도감 전체 3/4 카드 실제 클릭 → 인라인 상세 4파츠·장착·획득 방법·합성 바로가기가 뷰포트 안 · 재탭/✕/다른 카드 · 보유 중↔도감 전체 · EN · 장착 1탭 · 합성 바로가기 왕복 · EN 모달 3×2 칩·배지 여백 · 회귀(v1.29.04 합성 실패/성공/결과 팝업/마이그레이션 · v1.29.03 도감 43세트·1:1 캡 · 온보딩 1→5단계) · 390/320 가로 넘침 0 · 콘솔 오류 0.
- 캡처: `v12905-bag-parts-open-390.png` · `v12905-craft-en-fixed-390.png` · `v12905-finger-guide-fixed-390.png`.

## v1.29.04 — 2027-01-01

### ✨ 등급별 중복 파편 합성 전면 개편 (사용자: "아래등급은 2개로 합성 30프로 확률 / 점점 여러개 필요하고 확률줄게" · "5퍼4퍼3퍼2퍼1퍼씩 올리자" → 전설→히든만 +2% 완화 "ㄱㄱ")
- **파편 1개 = 중복 파츠 1개**: 중복 파츠는 숫자를 쪼개지 않고 **그 등급 파편 +1개**로 적립 (`save.gradeShards { n, a, r, e, l, h }`). 구버전 `save.skinShards` 는 버리지 않고 **일반(n) 파편 1:1 무손실 이전 후 0 정리**(1회 · 재진입 중복 변환 0), 구 `evolvePity` 는 `save.craftPity` 로 승계.
- **등급별 합성 레시피 5단계**: 일반→고급 **2개 30% (+5%)** · 고급→레어 **3개 25% (+4%)** · 레어→에픽 **4개 20% (+3%)** · 에픽→전설 **5개 15% (+2%)** · 전설→히든 **6개 10% (+2%)** — 실패해도 보유 중인 파츠는 절대 사라지지 않고 그 등급 파편만 소모 + `craftPity[tier]` 누적(100% 천장 · 다음 100%까지 14/19/27/43/45회). 성공 시 천장 0 리셋.
- **상위 등급 완성 시 차단**: 미보유 파츠가 없으면 `모든 [등급] 파츠 완성!` 표시 + 버튼 비활성, `{ ok:false, reason:'full' }` 로 차감 0.
- **합성 모달 행**: `내 보유 N / 필요 M` · `성공률 P%`(실패 보정 반영) · `실패 시 +X%` · 합성 가능 행 발광 버튼 · 부족 버튼 탭 시 `중복 [등급] 파츠를 얻으면 쌓여요!` · 상단 6등급 파편 칩 + 가방 바(`✨ 내 파편 N`).
- **합성 연출(0.45~0.7s · 가벼운 CSS/DOM+WAAPI)**: 성공 = 파편들이 가운데로 모여 **번쩍 합체 섬광 + 3D 파츠 코어** → 결과 팝업. 실패 = 파편이 **반쪽으로 갈라져 쨍그랑 부서지며 튀는 파티클**(스파크 6 + 링 버스트) + **`확률 +X% UP!` 배지** 위로 + 카드 흔들림.
- **결과 팝업**: 새 3D 파츠 클로즈업(assets/parts) · 고급 2등급 NEW! · N/4 파츠 · 능력치/패시브 · `🎒 가방에 자동 저장됐어요` · **[바로 장착] / [확인]** — 성공 즉시 가방에 자동 저장(persist)되고, [바로 장착]은 그 파츠 즉시 장착(`equipSkinPiece`+`applyRacket`) · 4/4 완성 시 🏆 풀세트 배지 · 뒤로가기로 팝업→모달 순서 닫힘.
- **ko/en 대응**: 새 문구·토스트 사전 + 동적 규칙 9종 + 스킨 패시브 7종 영문 번역.
- **A25 렉 0**: 합성 모달이 화면을 덮는 동안 가방 3D 히어로(rAF·WebGL)를 내려 두고 닫으면 복원.
- 튜토리얼 완료 보상: ✨ 스킨 파편 8 → **✨ 일반 파편 8**(첫 합성 체험 · 2개=30%).

### ✅ 검증
- `test/verify-v12904.py` **31/31 PASS** — 5단계 레시피·확률·천장 · 실패 보정 +5/4/3/2/2% · 중복 당첨 그 등급 파편 +1 · skinShards 무손실 1회 이전·재진입 0 · 성공 미보유 랜덤 지급·가방 자동 저장·[바로 장착]·[확인]·천장 리셋 · 상위 완성 차감 차단 · 부서짐/합체 연출 클래스·노드 · ko/en 390/320 넘침 0·잔존 한국어 0 · v1.29.03 보유효과·v1.29.02 출석 즉시 개봉·👆 가이드 회귀 0 · 콘솔 오류 0.
- 캡처: `v12904-craft-modal-390.png` · `v12904-craft-fail-390.png` · `v12904-craft-success-390.png` · `v12904-craft-en-390.png`.

## v1.29.03 — 2027-01-01

### ✨ 도감 4/4 세트 완성 보유효과 (Collection Bonus — 사용자: "이거 세트 한개 모을때마다 보유효과 만들면어때?" · "그래야 필요없는것도 다 모으지")
- **등급별 1세트 효과**: 일반(13) 골드 +0.8% · 고급(13) 체력 +0.6% · 레어(8) 이속 +0.7% · 에픽(5) 스매시 +1% · 레전드(2) 스매시 +2%·체력 +1.5% · 히든(2) 스매시/이속/체력 +1.5%·골드 +2% → **43세트 완성 총합 스매시 +12% · 이속 +8.6% · 체력 +13.8% · 골드 +14.4%**.
- **자동 적용**: 4/4 파츠를 모두 보유한 스킨은 장착하지 않아도 영구 누적(`collectionOwnedIds` ← 보유 파츠가 단일 진실원).
- **1:1 공정 캡**: 온라인 대전에서는 전투 스탯(스매시·이속·체력) 보너스가 항목당 최대 **+5%**(`COLLECTION_ONLINE_CAP`) · 골드는 보상 계산에 그대로 적용.
- **UI(ko/en)**: 가방/도감 상단 `✨ 도감 보유효과` 요약 바(`X/43세트` + 총합) → 탭하면 등급별 상세 모달(6행: 세트당 규칙·완성 수·합계/아직 미완성 · 공정 캡 안내) · 스킨 카드/상세 시트 `✨ 보유효과` 칩(회색/금색) · 4/4 첫 완성 토스트 `🏆 [스킨명] 4/4 완성! 보유효과 활성화!`.

### 🎮 후반 보스(2·3·4) 실전 밸런스 — 풀스택 유저도 끝까지 쫄깃 (사용자: "현실적으로 밸런스 구현해봐" · "후반보스들도" · "난이도 올리면되지")
- **억까 치트 0** — 같은 이동·체력·판정 코드 위에서 난이도 파라미터만: 신규 `recov`(친 뒤 홈 베이스로 리커버리 — ai.js, 보스2/3/4 만 `recov:1`, 기존 4단계·보스0/1 은 미적용 = 동작 무변화) + 반응·가속·리치·정확도·실수율·스태미나 조정.
- **전 → 후 (풀스택 pro 시뮬 20판 · 같은 시드 3100~3119)**: 보스2 `스매시 헌터` 10/10 → **14/20 (70%)** · 보스3 `코트 지배자` 10/10 → **12/20 (60%)** · 보스4 `전설 챔피언`(체력 130) 10/10 → **13/20 (65%)**(별도 시드 20판 10/20 = 50% → 합산 23/40 = 57.5%). 평균 랠리 8→12타대, 10-12·12-10·14-12·13-11 접전 다수.
- **초보/일반 D조·보스0·보스1 난이도 무변경**.

### 👆 튜토리얼·온보딩 손가락 가이드 — "딱 누를 때만" (사용자: "튜토리얼이 이상해" · "손가락이 계속있어" · "딱 누를때만 나와야하는데" · "이 손가락이 내리면 그대로 내려가고")
- **잔상 0**: 원인은 30ms 지연 `setTimeout(showObFinger)` 가 `hideOnboard` 뒤에도 뒤늦게 살아 `setInterval` 이 손가락을 계속 `.show` 시키던 것. 예약 타이머 취소 + `setInterval` → rAF 1개로 교체, `hideObFinger` 가 rAF·타이머·`.show`·설명 배지를 모두 정리.
- **표시 조건**: 타깃이 화면에 렌더되고(rect>2px · display/visibility 정상) **지금 누를 수 있는 동안에만** 표시 — 화면 전환 전·로딩 중·모달 열리기 전·타깃이 화면 밖일 때는 숨김. 아무 곳이나 누르면(`pointerdown`) 즉시 숨김.
- **스크롤 추적**: 매 프레임 타깃의 `getBoundingClientRect()` 를 따라가 가방 등에서 스크롤해도 손가락·설명 배지가 함께 내려가고, 타깃이 뷰포트 밖으로 나가면 숨김.
- **1줄 설명 배지 동반**(`#ob-guide`): `① 아래 시작 버튼을 눌러요!` · `② 열쇠로 바로 열기! 🔑 열쇠는 출석·15연승·보스에서 받아요!` · `③ 여기 가방을 눌러요! 🎒 파츠는 상자·상점에서 받아요!` · `④ 빛나는 라켓을 눌러요! 🎁 상자·상점에서 더 받아요!` · `⑤ 새로 받은 파츠의 장착을 눌러요!` · `⑥ 시합 시작을 눌러요! 이기면 골드·상자를 받아요!`
- **튜토리얼 초간단 1줄 팁**(`#tut-tip`): `① 동그란 버튼을 밀어서 움직여요!` · `② 위로 쓱! 밀어서 서브해요!` · `③ 공 오면 화면을 위로 쓱! 밀어요!` · `④ 높은 공은 아래로 팡! 내려쳐요!` + 하단 재화 안내 1줄(`#tut-obtain`: 🎁 상자·💰 골드 = 이기면 받아요! · 🔑 열쇠 = 출석·15연승·보스에서 받아요! · 🎒 파츠 = 상자·상점에서 받아요!).
- **종료/전환 경로 정리**: 튜토리얼 종료 모달 · `showTutorialGuide(false)` · `showPane` · `hideOnboard` · 온보딩 완료에서 가이드·손가락·pad·praise·팁 즉시 정리. 온보딩 완료 유저 재진입·새로고침 시 손가락 0.
- 가방 4단계(카드)·5단계(장착 버튼) 스크롤을 60/240/520ms 3회 맞춰 타깃이 올라온 뒤 손가락이 붙게 함.

### 🔓 "이건 뭘 하면 얻을 수 있어요?" 1줄 안내 (사용자: "이런거 친절하게 알려주면 좋을거 같이" · "그리고 이건 뭘하면 얻을수있어요")
- 미보유/미완성 스킨 상세에 `🔓 획득 방법` 줄: 일반 `일반·레어 상자 · 오늘의 상점(500G) · 파편 합성` · 고급 `일반·레어·에픽 상자 …` · 레어 `레어·에픽·마스터 상자 · 오늘의 상점(조각) …` · 에픽 `에픽·마스터·선수 상자 · 오늘의 상점(🔑15 확정) …` · 레전드 `마스터(8%)·선수(20%)·레전드(40%) 상자 · 오늘의 상점(🔑35) · 파편 합성 · 프리미엄 박스` · 히든 `레전드 상자(60%) · 마스터(2%)·선수(5%) 상자 · 그랜드마스터 박스 · 파편 합성` (ko/en).

### 🧩 '확률 진화' → '파편 합성' 명칭·설명 정리 (사용자: "아 파편끼리 합성하는거야?" → "ㄱㄱ" · "설명도 못알아 듣겠어")
- 모달 제목·버튼·가방 버튼·도감 안내·토스트(`🎉 합성 성공!`, `😢 합성 실패…`)를 **`파편 합성`**으로 통일(영문 `Shard Craft` / `Craft`), 모달 설명을 "중복으로 받은 파편을 모아 윗등급 새 파츠로 합성해요! 실패해도 기존 라켓은 안 사라지고, 다음 성공 확률이 올라가요."로 교체.
- 영문 등급 표기 `레전드 N등급` → `Legend Grade N` 누락 보완.

### ✅ 검증
- `test/verify-v12903.py` **32/32 PASS** — 보유효과 합산·4/4 게이팅·장착 해제 유지·1:1 +5% 캡·골드 보너스 정산·요약 바/카드 칩/모달/토스트·ko/en 390·320 넘침 0·콘솔 오류 0·v1.29.02 출석 즉시 개봉 회귀 0·**온보딩 ①→⑥ 전 과정 손가락 수명주기(누르면 즉시 숨김·튜토리얼 완료 후 0·화면 전환 후 0·새로고침 후 0·스크롤 추적·화면 밖 숨김)**·🔓 획득 안내 ko/en.
- 캡처: `v12903-collection-bar-390.png` · `v12903-collection-modal-390.png` · `v12903-collection-en-390.png` · `v12903-boss4-fullstack-390.png` · `v12903-finger-guide-390.png`.
- 조작감(풀스택 vs 기준선): 오버슈트 0→0.56% 이벤트(평균 0.002m)·도달률 86.7%→88.2%·스매시 아웃 0%→0.74%(1/136)·헛스윙 0→0.56% — 속도 상향에도 조작 난이도 상승 없음.

## v1.29.02 — 2027-01-01

### 🎁 출석 보상 상자 즉시 개봉 (사용자: "출석보상 상자는 바로까져야해" · "시간기다리지 않고")
- **출석 캘린더 상자 보상(일반·레어·에픽·마스터)은 수령 즉시 개봉** — `claimAttendance` 가 슬롯에 넣지 않고 `openChestDirect` 로 바로 추첨·지급하고 `#chestopen` 5단계 개봉 연출을 띄웁니다.
  - **내 상자 4칸과 무관**: 빈 칸이어도·4칸 만실이어도 슬롯을 쓰지 않고(`placed:false`, `slot:-1`), 대기 시간 0초 · 🔑 열쇠 차감 0개(출석 보상으로 주는 🔑 +1/+2 는 그대로 지급).
  - 수령 기록(`claimed`·`claimDate`)을 상자 개봉보다 먼저 확정·persist 해 **중복 수령 원천 차단**(같은 날 today · 받은 일차 claimed · 순서 order · 잠김 locked · 2027-01 월간 리셋 유지).
  - 상점 시트(`#keychest`) 안에서 받아도 개봉 모달이 시트에 가리지 않게 시트를 잠시 숨기고, 닫으면 `closeChestReward` 가 시트를 다시 보여 줍니다. 토스트는 `📅 N일차 출석 보상! <보상> · 즉시 개봉!`.
  - 출석 달력 안내문: "상자 4칸이 꽉 차 있으면 출석 상자는 바로 열려요" → **"출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요"** (ko/en 사전·규칙 · 일차별 버튼/칸 aria 번역 규칙 추가).
- **부수 수정 — 콜아웃 타이머 `_co` 이름 충돌**: 인게임 콜아웃(`callout`)이 상자 개봉 상태(`this._co`)에 타이머 id(숫자)를 덮어써 콜아웃 뒤 `closeChestReward` 가 `Cannot create property 'timers' on number` 로 죽던 버그 → 콜아웃 타이머를 `_coT` 로 분리.

### 🏷️ v1.29.01 눈검증 배지 겹침 2건 마감
- **NEW RECORD 스매시 배지**: `.speed-badge` 위치 38% → **34%** 로 살짝 올려 임팩트 폭발 FX·셔틀 궤적을 가리지 않게 정리(중심 287px, 하단 323px ≤ 40%).
- **`🔥 승급전 BOSS · 네트 마스터` 배지가 힌트와 겹침**: 인게임 토스트(상단 146px)와 힌트(150px)가 같은 자리에서 동시에 떠 반투명으로 겹치던 문제 → **겹침 시 상호 숨김**(힌트가 뜨면 인게임 토스트를 즉시 내리고, 토스트가 뜨면 힌트를 내림) + 힌트 `z-index: 121`(토스트 120 위).
- **검증**: `test/verify-v12902.py` **23/23 PASS** — 출석 상자 빈 슬롯·4칸 만실·6종(2/3/5/10/15/30일) 모두 즉시 개봉·열쇠 차감 0·슬롯 locked 유지·중복 수령/다음날/월간 리셋·새로고침 유지, 보스 토스트↔힌트 겹침 0, NEW RECORD 34%·힌트 겹침 0, ko/en 390·320 가로 넘침 0, 콘솔 오류 0.
- **캡처**: `downloads/v12902-attendance-instant-open-390.png` · `v12902-boss-clean-390.png` · `v12902-record-clean-390.png`.

## v1.29.01 — 2027-01-01

### 🔍 출시 전 10회 전수 QA — 발굴해서 고친 것 (BEFORE → AFTER)
- **서브 스윙-발사 싱크 어긋남**: 서브는 `launch` 가 즉시 공을 띄우고 스윙은 0.07초 뒤 임팩트 자세(pose 0.14 → hitP 0.62, 오차 **0.48**)를 취해 "공이 떠난 뒤 라켓이 따라오는" 한 박자 밀림이 있었습니다 → `SERVE_IMPACT_S=0.07` + `pumpServePend()` 로 **라켓이 임팩트 프레임(hitP)에 닿는 바로 그 프레임에 발사**(내 서브 오차 0.014 · AI 서브 0.013 · 0.07초 동안 셔틀은 타점에 정지).
- **3D 보기(라켓 뷰어) 뒤로가기 = 엔진 미해제 + 두 번 눌러야 닫힘**: 뒤로가기 처리표에 `racket-viewer` 가 없어 generic 경로로 `hidden` 클래스만 붙었습니다(뷰어 rAF·WebGL 컨텍스트·사운드 계속 살아 있음, `viewer.open` true 잔존) → `case 'racket-viewer'` 에서 `viewer.close()` 로 **1회에 완전히 닫고 dispose**. `evolve-modal`·`trophyroad` 도 전용 닫기 함수로 내부 플래그 정리.
- **스플릿 스텝 이동 보정 미작동**: `P.splitT` 는 감소·사용만 되고 세팅하는 곳이 없어 스플릿 동작만 나오고 첫 걸음(짧게 디딤)에 반영되지 않았습니다 → 상대 타구 예측(`onAiHitPrediction`)에서 `P.splitT = 0.34` 세팅(실제 랠리에서 336~420프레임 활성 확인).
- **가방 3D 히어로 WebGL 컨텍스트 반복 생성**: `renderBag` 마다 컨텍스트를 버리고 새로 만들어 장착 토글·탭 연타 시 간헐 컨텍스트 로스트(10회 왕복 중 1회, 복구·오류 0)가 났습니다 → 히어로 마운트를 다음 프레임 rAF 로 미루고 같은 프레임 내 중복 renderBag 는 마지막 1회만 마운트(10/10 왕복 컨텍스트 유지).
- **영문(EN) 잔존 한국어 — 가방·감정표현·풀세트**: 가방 풀세트 배지/버튼(`🏆 4/4 풀세트`, `✦ 풀세트 장착하기`), 등급 표기(`레어 3등급` → `Rare Grade 3`), 파츠 능력치 줄(`이속 +0% · 스매시 +0% · 체력 +3%` → `Speed +0% · Smash +0% · Stamina +3%`), `0/4 파츠`, `✓ 그립 장착 중`, `아직 미보유 · 상자/상점에서 획득`, `🔍 3D로 보기`, 감정표현 말풍선(`여유롭지?` 등 9종), 캐릭터 인사(`두근두근! 💕`, `쿨한 인사! 😎`), 이모지+스킨명(`🌊 심연의 왕관` → `🌊 Crown of the Abyss`) → i18n 사전·규칙 추가로 **EN 투어 25화면 잔존 한국어 0**(테스트 전용 관리자 패널 제외).
- **어두운 파츠 후광(1단계 선제 수정)**: 상점 `.kcd-ico3d` · 가방 `.bpr-ico` · 상자 보상 `.cr-ico-piece` 뒤에 밝은 원형 그라데이션 백플레이트 + 흰 드롭섀도 → `심연의 왕관 그립` 등 어두운 파츠 172장이 남색 배경에서 또렷.
- **설정 스킨 카드 320px 3열 잘림**: `.skin-grid` 3열 `minmax(0,1fr)` + 380px 이하 미디어로 카드·태그 축소 → 320 EN·KO 넘침 0.

### ✅ 10회 반복 전수 QA 결과 (Playwright 실주행 + 봇 시뮬)
- 강제 튜토리얼·온보딩 5단계(우회/skip/뒤로가기 차단) **10/10** · 가방 43종·172피스·3D 보기·시합 왕복 **10/10** · 확률 진화 **10/10** · 상자 6종 개봉 10회 + 중복 ✨ 파편 정확 지급 · 오늘의 상점 6칸 10회 차단 · 프리미엄 3종 10회.
- 보스 5종 각 10판: 네트 마스터(초보 봇 8승) · 아이언 월(중수 8승) · 스매셔(중수 5승) · 룰러(고수 5승) · 레전드(고수 3승), AI 체력 70~130(D 70 · 보스 75/90/109/108/130), `DIFF.bossN` 폴백 0. 일반 리그 D조(중수 봇 10/10).
- 경제: 발사기 상한 500G/200EXP 정확 · 하루 1회 출석 · 트로피 5000 · 연승 열쇠 15 · 골드 열쇠 구매 차단 · 재클릭/중복 수령 0.
- 1:1 온라인(실 WebSocket 2브라우저): 한 세션 3판 완주 + 재대결 2회(라운드 2·3 정상 시작) + 예비 세션 완주 4판 = **총 7판 완주**, 양쪽 점수·승자 일치, 콘솔 오류 0.
- ko↔en 10왕복(20전환) 무새로고침 최대 25.7ms · 뒤로가기(설정·확률표·상점·가방·혜택·뷰어·진화·가이드·종료확인·일시정지·로비) 10/10 · 390/320 × ko/en 화면 투어 10회 넘침 0.
- **스윙-타격 싱크 실측**(실제 랠리): 내 타구 17회 포즈 오차 최대 0.015 · 발사 지연 오차 최대 0.017초(1프레임 이내). **타격감**: 스매시 히트스톱 0.028초 · 셰이크 0.0145~0.0201 · 임팩트 링 0.62/버스트 0.74 · 전용 타구음 · 진동 22ms(점프 스매시 30 · 킬 38ms 히트스톱 · 피버 [26,30,42]).
- **풋워크 실측**: 정면 런지 20프레임 전부 앞발 = 라켓손 쪽 다리(최대 앞차 1.02m) · 발이 바닥 아래로 0(y 0.086) · 좌우 사이드 스텝 대칭(±0.61m, 교차 0) · 스플릿 스텝 발동.
- 검증: `test/verify-v12901.py` **17/17 PASS**.

## v1.29.00 — 2027-01-01

### 🏸 실제 3D 라켓·파츠 클로즈업 교체 (평면 SVG 파츠 도형 폐기)
- **사용자 지적**: "그립이나 거트 샤프트 디자인좀 잘좀해줘" · "너무구리다" · "3D그대로" → 가방·상점의 막대사탕 샤프트·애벌레 그립·격자 원 거트 평면 SVG(`partIconSvg`)를 **전면 삭제**하고, 실제 `BM.racket3d`(Three.js) 모델을 카메라로 바짝 당겨 렌더한 **3D 클로즈업 WebP**로 교체했습니다.
- **파츠 클로즈업 172장** `assets/parts/{skinId}_{part}.webp` (43종 × 프레임·거트·그립·샤프트, 160×160 투명 WebP · 합계 약 674KB):
  - `frame` = 헤드 상단 테두리 사선 클로즈업(프레임 색·재질·광택), `string` = 스트링 베드 매크로(거트 색·교차·스텐실), `grip` = 오버그립 나선·엔드캡(그립 색·감김 결), `body`(샤프트) = T조인트·콘·샤프트 연결부(메탈릭 반사).
  - **런타임 WebGL 렌더러 추가 0** — 정적 `<img>` 만 사용(A25 렉·컨텍스트 0). 가방 파츠 행 `.bpr-ico` 28→**52px**, 오늘의 상점 `.kcd-ico` 26→**58px**, 상자 보상 '파츠 획득' 카드 `.cr-ico-piece` **52px**(320px 화면 46~50px).
- **3D 라켓 풀샷 43종 재렌더** `assets/rackets/{skinId}.webp` (256×308 투명 WebP · 약 300KB): 밝은 스튜디오 환경(밝은 equirect 환경 + 3점 조명) · 살짝 기울어진 입체 각도(롤 −11° · 요 24° · 피치 6°)로 전부 다시 렌더. `체리 블라썸`=핑크 · `썬더 골드`=골드 · `코발트 글린트`=파랑이 한눈에 구분됩니다.
- **가방 스킨 카드 스와치**: 잠긴 스킨도 회색으로 죽던 `grayscale` 필터 제거(살짝 누른 밝기만) + **등급별 은은한 밝은 그라데이션 타일**로 바꿔 3D 라켓 본색이 그대로 보입니다.
- 아이콘 생성: `work/court-smash-build/gen_12900_assets.py` + `gen_rackets_12900.html` (실제 `js/racket3d.js` `buildRacket` 그대로 사용, 오프라인 렌더).

### 🌐 v1.28.99 영문 눈검증 버그 2건 수정
- **`#` 자리표시 노출** — 영문 로비 `Singles # pts` · `# shot types` → `Singles 11 pts` · `6 shot types`. `data-i18n` 으로 바로 꽂히는 문구가 숫자 채움(`fill`)을 건너뛰던 것 → `dictVal(key)` 로 통일(t·lookup·data-i18n 5속성 전부 경유).
- **도전 버튼 잘림** — `🏆 Bat... 1/5 leag...` → **`🏆 Boss 1/5`** (`data-i18n="도전 버튼"` → `Boss`, `"1/5 조 도전"` → `"#/5"`). 115px 버튼 안에 잘림 0.

### 검증
- `test/verify-v12900.py` — 자산 215장 존재·WebP 매직·크기, 스킨 43종 평균 RGB 차이 실측, 파츠 색 실측(핑크/골드/파랑/레드), 가방·상점·상자 파츠 3D 이미지 로드, 영문 로비 `#` 0·잘림 0, ko→en→ko 무새로고침 회귀, 콘솔 오류 0, 390/320 가로 넘침 0.
- 회귀 0: 버전 문자열을 빼면 `config.js`(밸런스)·`ai.js`·`physics.js`·`court.js`·`athlete.js`·`racket3d.js`·`racketshim.js`·`canvasreg.js`·`store.js` 등은 v1.28.99 와 텍스트 diff 0.

## v1.28.99 — 2027-01-01

### 🌐 설정 화면 `한국어 / English` 즉시 번역 토글
- **설정(⚙) 맨 위에 `🌐 언어 / Language` 세그먼트** — `한국어` | `English` 버튼. 누르는 즉시 **새로고침 없이**(리로드 0회 · 클릭→번역 4ms대) 설정 모달 자체와 뒤에 보이는 로비, 이후 여는 모든 모달·시합 HUD·결과 화면이 그 언어로 바뀝니다.
- **`js/i18n.js` 신설** (dist 는 `js/i18n.min.js`, 78KB) — `window.I18N` 공개 API: `getLang()`, `setLang(lang, opts)`, `t(key, vars)`, `translateText(str)`, `applyDom(root)`, `attach(save, persist)`, `stats()`.
  - `data-i18n` · `data-i18n-html` · `data-i18n-ph` · `data-i18n-title` · `data-i18n-aria` 속성 + 텍스트 노드·`placeholder`/`title`/`aria-label`/`alt` 자동 번역.
  - en 모드에서는 `MutationObserver` 가 새로 그려지는 화면(`innerHTML`)을 자동 번역. 한국어 원문은 WeakMap 에 보관해 `ko` 로 되돌리면 **100% 원문 그대로 복원**.
  - 저장: `localStorage['cs_lang']` + `save.settings.lang` (store.js default `'ko'`) → 새로고침·재접속 후에도 en 유지. `document.documentElement.lang` 도 즉시 `ko`/`en`.
  - ko→en 사전 **1,227 항목**(화면 문구 전수 + 스킨 43종·보스·스킬·감정표현·세리머니·훈련 코스·토스트·힌트·판정) + 숫자 정규화 템플릿 296개(`' · '` 세그먼트 합성 · `스킨명 + 프레임/거트/그립/샤프트` · `vs 상대 스타일` 조합 규칙).

### 한 검증
- `test/verify-v12899.py` **24/24 PASS** — `ko→en→ko` 무새로고침 전환(unload 마커 생존 · navigation 1회), en 잔존 한국어 0(로비 + 화면 21종), ko 원문 100% 복원, en 새로고침 유지, 390·320 가로 넘침 0, 콘솔 오류 0, 인게임 HUD·결과 영어.
- 회귀 0: 버전 문자열을 빼면 `config.js`(밸런스)·`ai.js`·`physics.js`·`canvasreg.js`·`racket3d.js` 등 로직 파일은 v1.28.98 과 **텍스트 diff 0**. 강제 튜토리얼 잠금·밸런스 실측 훅 값 그대로.
- 한국어 모드(`ko`)는 기존 문구·레이아웃 그대로. `setup-adv`(2D/3D 로비·그래픽 화질)는 맨 아래 접힘 유지.

## v1.28.98 — 2027-01-01
- 2027-01 날짜 경계(출석 월 리셋·오늘의 상점·발사기 상한 리셋), 신규 설치 강제 튜토리얼(건너뛰기·뒤로가기·우회 차단), 📖 튜토리얼 상세 가이드 모달, 무과금 2년 밸런스 실측 튜닝.
