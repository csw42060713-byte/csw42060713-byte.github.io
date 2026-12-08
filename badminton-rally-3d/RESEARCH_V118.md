# RESEARCH · v1.18 앞자세(전위) · 점프스매시 · 슬라이딩 · 사이드 수비

조사일: 2026-12-08 (KST) · 대상: `js/athlete.js` 3D 선수 모션 · `js/main.js` 자세 판단 · `js/ai.js` 상대 자세
※ 실존 선수 이름은 코드·문서·화면에 쓰지 않습니다. 아래는 **공개 코칭 자료의 문장과 실제 국제대회 경기 사진**만 근거로 정리했습니다.

## 0. 이번 버전의 질문

1. **앞자세(전위 네트)** 는 라켓을 어디에, 얼마 높이로 들고 서는가? 네트 런지에서는 발·무릎·상체가 어떻게 다른가?
2. **점프스매시** 는 도약 → 공중 활 → 타점 → 가위차기 착지가 어떤 순서로 이어지는가?
3. **슬라이딩**(강한 사이드/대각 리치)은 골반 높이·앞발 무릎·뒷발 끌림이 어떤 모양인가?
4. **사이드 수비**(좌우로 빠지는 수비)는 스탠스 폭·무게중심·라켓 면이 어떻게 잡히는가?

## 1. 실제 경기·코칭에서 확인한 기준

### ① 앞자세 — 네트 앞 준비 & 네트 런지

| 항목 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 라켓 | 몸 앞에 들고 **헤드는 네트 테이프 높이**(1.524m) 근처. 팔꿈치를 **위로 세우고** 손목만 내리지 않는다 | Badminton House *Net kill*, Badminton Insight *Net kill* |
| 라켓 면 | 살짝 열어 두고, 셔틀이 뜨면 그 자리에서 짧게 내리친다 | rallycourt *The net shot*, ShuttleScience *net kill* |
| 발 | 라켓 쪽 발을 앞으로 내딛고(**힐 → 토** 착지), 무릎은 발끝 방향. 뒷발 뒤꿈치는 들린다 | BWF Shuttle Time *Net & Lunge*, Sportdify *Lunge and recover* |
| 상체 | 몸통은 크게 숙이지 않고 **가슴을 세운 채** 앞발 위로 체중. 비라켓 팔은 뒤·옆으로 뻗어 균형 | stevesbadminton *Heel landing*, BWF *net kill rush* |
| 흔한 오류 | 네트에 너무 붙어 서기, 팔꿈치를 내리고 손목만 올리기 | Badminton Insight |

**실제 경기 사진에서 읽은 실루엣**: 라켓 헤드가 얼굴 높이~테이프 높이에 있고, 앞발 뒤꿈치가 먼저 닿은 뒤 발바닥이 구르며, 뒷다리는 길게 펴져 발끝만 바닥에 남는다.

### ② 점프스매시

| 국면 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 도약 로딩 | 라켓 쪽 다리에 체중, 무릎 120° 안팎. **라켓 팔은 머리 뒤로**, 비라켓 팔은 셔틀을 가리키며 위로 | SBA *Jump smash guide*, ShuttleScience *jump smash* |
| 공중(활) | 가슴을 열고 허리를 **활처럼 신전**, 타격 전까지 라켓을 높게 유지 | SBA, ShuttleScience |
| 타점 | 점프 최고점, **어깨 앞·머리 위**. 손목 회내로 면을 아래로 | SBA, badmintonbay *Jumping smash* |
| 가위차기 | 오른발이 뒤 → 공중 교차 → **왼발 먼저 착지, 오른발이 앞으로**. 착지는 어깨보다 넓게, 무릎 굽혀 흡수 | SBA, ShuttleScience *scissor kick*, Badminton Insight |
| 흔한 오류 | 뜨지 않고 제자리에서 치기, 착지에서 균형 잃고 뒤로 밀리기 | ShuttleScience |

### ③ 슬라이딩(강한 사이드 런지)

| 항목 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 골반 | 크게 내려가고, 나가는 쪽 다리 위로 체중 | 영상 스틸(올잉글랜드), Badminton England *Lunge* |
| 앞발 | 라켓 쪽 발을 옆으로 길게, **힐 → 토** 착지, 무릎은 발끝과 같은 방향 | BWF *Lunge*, Sikana *How to lunge* |
| 뒷발 | 발끝을 바깥으로 돌려 **안쪽·발등이 코트를 스치며 끌림**(heel up) | BWF *Lunge*, Sikana |
| 상체 | 몸통·머리는 크게 숙이지 않고 균형 유지, 비라켓 팔은 반대로 뻗어 균형 | beastbadminton *Lunges*, BWF |
| 라켓 | 공 밑으로 들어가듯 낮게 뻗고, 면은 위를 본다 | Badminton Insight *Singles defence* |

### ④ 사이드 수비 (포핸드/백핸드 좌우 수비)

| 항목 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 스탠스 | 어깨보다 넓게, 발끝은 거의 정면. 나가는 쪽 다리에 체중 | Badminton House *Defense ready position*, Shuttle Smash |
| 높이 | 눈이 네트 테이프(1.524m) 근처. 못 내려가면 무릎을 더 굽힌다 | Badminton House |
| 라켓 | **몸 앞**에서 나가는 쪽으로 뻗어 면을 세우고, 손은 배~허리 높이 | Badminton House, ShuttleScience *defensive block* |
| 백핸드 | 몸 앞을 가로질러 뻗고, 그립은 썸 그립으로 바로 전환 | Badminton England *Backhand block defence* |
| 비라켓 팔 | 뒤·옆으로 뻗어 균형(수평까지 들지 않는다) | Badminton England |
| 이동 | 옆으로 **뛰지 말고 스텝·런지**로. 팔과 다리가 함께 나간다 | Badminton Insight *How to defend in singles* |

## 2. 우리 캐릭터와의 간극 (수치 비교, 키 1.80m 기준)

| 지표 | v1.17 | v1.18 (최종) | 비고 |
| --- | --- | --- | --- |
| 앞자세 라켓 헤드 높이 | 1.34 m (얼굴 앞을 가로지름) | **1.57 m / 앞 0.64 m** | 테이프 1.524m 근처, 얼굴에서 비켜 라켓 쪽으로 |
| 앞자세 스탠스 | 0.52 m | **0.58 m**, 라켓 쪽 발 7.5 cm 앞 | 네트 쪽 발을 디딤 |
| 네트 런지 라켓 헤드 | 1.24 m | **1.53 m / 앞 0.95 m** | 팔꿈치를 펴 네트로 내밈 |
| 네트 런지 앞발/뒷발 | 앞발 발목 -0.04 m(코트 아래), 뒷발 0.16 m | **0.08 m / 0.15 m** | 앞발 힐→토, 뒷발 발끝으로 |
| 점프스매시 타점 라켓 헤드 | 1.90 m(어깨 높이) | **2.61 m**(머리 위) | 최고점에서 타격 |
| 점프스매시 공중 다리 | 양 무릎 대칭으로 오므림 | **라켓 다리 뒤·반대 다리 앞(가위 준비)** | 실제 가위차기와 연결 |
| 점프스매시 착지 뒷무릎 | 0.06 rad(쭉 편 채 뒤로) | **0.46 rad** | 충격 흡수 |
| 슬라이딩 골반 높이 | 0.69 m(발이 코트 21 cm 아래) | **0.59 m**, 양발 0.03/0.19 m | 옆으로 벌어진 분할 |
| 슬라이딩 스탠스 | 0.84 m(앞뒤로 갈라짐) | **1.44 m(좌우 분할)** | 실제 사이드 런지 |
| 사이드 수비 | 없음(v1.16의 이동 중 런지만) | **스탠스 0.74 m, 골반 0.74 m, 라켓 0.82~1.00 m** | 포핸드/백핸드 방향별 |
| 균형 팔 | 어깨 z 1.37 rad(수평) | **0.58~0.76 rad** | 옆·앞으로 40° 안팎 |
| 몸 기울기 | 전신 회전(발이 공중/지하로) | **전신 35% + 척추로 분배** | 발이 코트에 붙음 |

## 3. 구현 메모

- **앞자세(`frontK`)**: 라켓 목표값을 실제 네트 자세(어깨 -0.98 / 벌림 0.86 / 팔꿈치 -1.12 / 손목 0.82, 손목 비틀기 -0.14)로 갈아끼웠습니다. 상체는 네트 앞에서 6° 세우고, 라켓 쪽 발을 7.5 cm 앞으로 디딥니다.
- **네트 런지(`frontK × lg`)**: 팔꿈치를 펴 라켓을 네트 쪽으로 내밀고(어깨 -1.50), 앞 무릎을 발끝 위(힙 -0.52 / 무릎 0.92)에, 뒷다리는 길게 펴 발끝만 남깁니다.
- **점프스매시(`_swingPose('jumpSmash')`)**: 전용 궤적을 새로 만들었습니다. 테이크백에서 손목 1.45로 라켓을 머리 뒤 위로 세우고, 0.26~0.42 구간에서 팔꿈치를 펴며(어깨 -2.30) 회내합니다. 타격 시점(p≈0.38)이 게임 판정 시점과 일치합니다.
- **공중 다리**: 라켓 쪽(legL) 다리는 뒤로, 반대(legR) 다리는 앞으로 접혀 올라가 가위 준비를 만들고, 착지 구간에서 뒷무릎을 0.46 rad 굽혀 흡수합니다.
- **슬라이딩**: 앞뒤 분할 → **좌우 분할**로 다시 세웠습니다. 나가는 다리 힙 -0.10 / 무릎 0.55 / 벌림 0.95, 끌리는 다리 힙 0.05 / 무릎 0.65 / 벌림 0.90. 발끝은 나가는 발 -0.22 rad, 끌리는 발 0.62 rad 돌려 옆면이 끌리게 했습니다.
- **사이드 수비(`sideDef`)**: 수비 중 셔틀 착지점이 몸에서 옆으로 0.22 m 이상 벌어지거나 옆 속도가 1.1 m/s를 넘으면 켜집니다(상승 16/s, 하강 7/s). 나가는 다리 힙 -0.85 / 무릎 1.15 / 벌림 0.62로 실제 발목 위치(-0.49, 0.10)를 그리드 서치로 맞췄습니다. 라켓은 포핸드에서 옆·앞으로, 백핸드에서 몸 앞을 가로질러 뻗습니다.
- **발 접지 공통 수정**: 몸통 y 오프셋(런지·앞자세·착지)과 골반 높이가 이중으로 적용돼 슬라이딩에서 발이 21 cm 코트 아래로 묻혔습니다. 몸 오프셋만큼 골반을 올려(sinkFix) 발이 항상 코트에 닿게 했습니다.
- **몸 기울기 분배**: 전신 회전은 기울기의 35%만, 나머지는 척추로 넘겨 발이 공중/지하로 돌지 않게 했습니다.
- **AI**: 상대도 같은 사이드 수비 자세를 씁니다(반대 코트라 좌우 부호 반전).

## 참고 링크

- Badminton House — Defense ready position: https://badmintonhouse.ca/blogs/news/badminton-defense-ready-position
- Badminton House — Net kill rush: https://badmintonhouse.ca/blogs/news/badminton-net-kill-rush-technique
- Badminton Insight — How to defend in singles: https://badminton-insight.com/how-to-defend-in-singles/
- Badminton Insight — Net kill: https://badminton-insight.com/how-to-play-a-net-kill-in-badminton/
- ShuttleScience — Jump smash: https://shuttlescience.com/library/jump-smash
- ShuttleScience — Scissor kick: https://shuttlescience.com/library/scissor-kick
- ShuttleScience — Defensive block: https://shuttlescience.com/library/defensive-block
- SBA — Jump smash technique: https://www.soorajbadmintonacademy.in/blog/badminton-jump-smash-technique-guide
- Badminton England — Lunge / Backhand block defence (BWF coach education PDF)
- stevesbadminton — Heel landing & rear leg follow through: https://stevesbadminton.com/advanced-topics-heel-landing-and-rear-leg-follow-through/
- beastbadminton — Lunges: https://beastbadminton.com/lunges-in-badminton/
- Badminton Insight — Singles defence (photo still): https://badminton-insight.com/wp-content/uploads/2023/10/Singles-Defence.webp
- 실제 경기 스틸: 올잉글랜드 사이드 런지, 월드투어 점프스매시/도약 로딩 (공개 스틸)
