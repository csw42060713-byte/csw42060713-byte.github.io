# RESEARCH · v1.17 단식 준비자세 · 단식 수비 자세 기준

조사일: 2026-12-07 (KST) · 대상: `js/athlete.js` 3D 선수 모션 · `js/ai.js` 상대 판단
※ 실존 선수 이름은 코드·문서·화면에 쓰지 않습니다. 아래는 **공개 코칭 자료의 문장과 실제 국제대회 경기 사진**만 근거로 정리했습니다.

## 0. 이번 버전의 질문

- 단식에서 **공을 기다리는 준비자세(ready stance)** 는 실제로 어떤 실루엣인가?
- 상대가 스매시·빠른 드롭을 칠 때 **수비 자세(defense stance)** 는 준비자세와 무엇이 다른가?
- 우리 3D 캐릭터가 그 실루엣과 같아 보이려면 관절 각도·골반 높이·라켓 위치가 얼마여야 하나?

## 1. 실제 경기·코칭에서 확인한 기준

### ① 일반 랠리 준비자세 (between shots)

| 항목 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 발 | 어깨너비보다 **조금 넓게**. 단식은 라켓 쪽 발을 살짝 뒤에 두는 선수가 많고, 서브 리시브는 조금 더 앞쪽 | rallycourt *The ready position*, BBG *Badminton Steps to Success* (p. Figure 1.3) |
| 무릎 | "뛰기 직전처럼" 굽히고, 체중은 **발 앞꿈치**에 | rallycourt, BBG |
| 라켓 | **몸 앞, 가슴 높이 이상**으로 들고 헤드를 위로. 손은 몸 앞 공간 | rallycourt, BBG, Olaben *Basic Badminton Techniques* |
| 시선 | 셔틀만이 아니라 **상대 라켓**을 본다 | rallycourt |

### ② 단식 수비 자세 (상대 스매시 · 빠른 드롭 대비)

| 항목 | 확인한 기준 | 출처 |
| --- | --- | --- |
| 발 | **어깨보다 훨씬 넓게**, 발끝은 거의 정면(스퀘어). 라켓 쪽 발이 몇 cm 뒤 | Badminton House *Defense Ready Position*, Shuttle Smash *Defending* |
| 무릎·높이 | **눈이 네트 테이프(1.524m) 높이에 가깝게** 앉는다. 못 내려가면 무릎을 더 굽히고 엉덩이를 덜 뺀다 | Badminton House (BWF Law 1.10 인용) |
| 상체 | 가슴을 열고 등은 길게, 시선은 **치는 사람의 라켓 팔** | Badminton House |
| 라켓 | 손은 몸 앞, **라켓 헤드는 무릎 높이까지 내리고** 팔꿈치는 몸통과 일직선(앞으로 뻗지 않는다). 면은 살짝 위 | Badminton Insight *How to defend in singles*, Badminton House ("waist level, head slightly up") |
| 그립 | 중립(뉴트럴 베벨) 그립 — 포핸드·백핸드 블록을 바로 전환 | Badminton Insight |
| 스플릿 스텝 | 상대 라켓이 앞으로 나오기 시작할 때 작게(수 cm) 뛰어 **타구 직후 착지** | Badminton House, Badminton Insight |
| 위치 | 단식 수비 베이스는 센터보다 **한 걸음 뒤**. 리프트한 방향으로 살짝 붙는다 | Badminton Insight, ST Badminton Academy |

**실제 경기 사진에서 읽은 실루엣** (BWF World Tour 결승·월드챔피언십 스틸)

- 넓은 스탠스(어깨의 1.5~1.7배), 양발 바닥 접지, 무릎 깊은 굽힘.
- **상체가 앞으로 30~40°** 기울고 머리는 힙보다 앞 — 어깨가 무릎 위에 온다.
- 라켓 팔은 거의 편 채 손이 허벅지 높이, **헤드는 무릎~발목 사이**로 내려와 있다.
- 비라켓 팔은 몸 옆·앞으로 열어 균형(팔꿈치 살짝 굽힘).
- 참고 스틸: Badminton Insight 단식 수비 예시, Master Badminton defensive stance, Getty/BWF 2025 World Tour Finals 여자단식 수비 장면, Yonex IFB 2013 준준결승 수비 장면.

## 2. 우리 캐릭터와의 간극 (수치 비교)

v1.16까지의 준비자세는 아래처럼 **서 있는 자세에 가까웠습니다**(실측, 키 1.80m 기준).

| 지표 | v1.16 준비자세 | 실제 수비 기준 | v1.17 수비 자세(최종) | v1.17 준비자세(최종) |
| --- | --- | --- | --- | --- |
| 골반 높이 | 0.89 m | 0.70~0.75 m | **0.71 m** | 0.79 m |
| 눈 높이 | 1.59 m | 테이프 1.52 m 근처 | **1.29 m** | 1.48 m |
| 스탠스 폭 | 0.50 m (1.5× 어깨) | 1.5~1.7× 어깨 | **0.73 m (2.3×)** | 0.59 m (1.8×) |
| 상체 기울기 | 13° | 30~40° | **36.5°** | 17.3° |
| 라켓 헤드 높이 | 1.44 m (어깨) | 무릎~허리 | **0.79 m** | 1.17 m (가슴) |
| 라켓 헤드 앞쪽 | 0.53 m | 몸 앞 0.3~0.5 m | **0.83 m(힙 기준)** | 0.61 m |
| 비라켓 팔 | 가슴 앞으로 올라와 있음(보간 버그) | 옆·앞으로 열어 균형 | 어깨 -0.62 / 벌림 0.62 rad | 어깨 -0.28 / 벌림 0.26 rad |
| 발바닥 | 한쪽 발 3cm 뜸 | 양발 접지 | 양발 접지(0~5mm) | 양발 접지(1cm 이내) |

> 스탠스 폭이 어깨의 2.3배로 넓은 것은 3D 캐릭터의 어깨(0.32m)가 실제 사람보다 좁아 생기는 차이입니다. 실제 비율(1.5~1.7배)에 맞추면 발이 거의 붙어 보여, 화면에서 읽히는 폭을 우선했습니다.

## 3. 구현 메모

- **수비 자세 전환 판단**: 상대(또는 AI)의 마지막 구질 + 셔틀 속도 + 착지 지점(내 코트 중·후위)을 곱해 0~1 강도를 만들고, 12/s로 올리고 4.5/s로 내립니다. 내가 띄운 뒤 상대 코트로 공이 넘어가는 동안에는 0.45로 미리 내려갑니다(실제 "리프트 후 수비 준비").
- **라켓 팔**: 준비·수비 자세에서 손목 비틀기(yaw)를 새로 넣어 라켓 헤드를 몸 앞 가운데로 돌렸습니다. 예전에는 헤드가 몸을 가로질러 반대 어깨를 덮었습니다.
- **비라켓 팔**: `* 1 - Math.exp(...)` 괄호 누락으로 매 프레임 상수만큼 목표를 넘어가던 버그를 고쳤습니다(어깨가 목표보다 0.77 rad 더 들려 있었음). 수비·준비 자세에서는 팔을 옆·앞으로 열어 균형을 잡습니다.
- **무릎·골반**: 수비 강도에 따라 허벅지 +0.24 rad, 정강이 +0.20 rad를 더 굽히고, 골반을 3.5 cm 낮춥니다. 발이 코트에 닿도록 보정했습니다.
- **발**: 수비에서는 발끝을 0.16 rad 바깥으로, 오른발을 1.4 cm 뒤로. 스탠드는 어깨의 약 2.1배.
- **정지 시 보폭 정지**: 가만히 있을 때도 돌던 보폭 위상을 멈춰(gaitK) 수비 자세에서 한쪽 무릎만 19° 더 굽고 발이 3 cm 뜨던 비대칭을 없앴습니다.
- **수비 타격**: 수비 자세에서 스윙할 때 무릎을 살짝 펴며 몸을 5 cm 앞으로 미는 push를 넣어 블록·리프트에 힘이 실리게 했습니다. 큰 테이크백(prep)은 수비 강도만큼 줄여 라켓이 몸 앞에 머뭅니다.
- **반바지 통**: 허벅지를 50° 이상 들면 전단(shear) 방식에서 살색 구멍이 보여, 통을 다리 회전에 그대로 따라가게 바꿨습니다(실제 반바지가 깊게 앉을 때 허벅지를 따라 올라가는 모양).

## 참고 링크

- Badminton Insight — How to defend in singles: https://badminton-insight.com/how-to-defend-in-singles/
- Badminton House — Defense ready position: https://badmintonhouse.ca/blogs/news/badminton-defense-ready-position
- Badminton House — Defend the smash: https://badmintonhouse.ca/blogs/news/badminton-defend-the-smash
- Master Badminton — Badminton stance: https://masterbadminton.com/badminton-stance.html
- Shuttle Smash — Defending in doubles (body/racket positioning): https://shuttlesmash.com/defending-in-badminton-racket-body-positioning/
- rallycourt — The ready position: https://rallycourt.vercel.app/coaching/ready-position
- ST Badminton Academy — Defence game (base position): https://stbadmintonacademy.my/how-to-develop-a-winning-badminton-defense-game-strategies-and-techniques/
- BBG — Badminton: Steps to Success (ready position): https://repository.bbg.ac.id/bitstream/560/1/Badminton_Steps_to_Success.pdf
- Getty Images — HSBC BWF World Tour Finals 2025 Day 3 (여자단식 수비 장면): https://www.gettyimages.co.uk/photos/putri-kusuma-wardani
- Yonex IFB 2013 quarterfinal (수비 장면 스틸): https://shuttlesmash.com/defending-in-badminton-racket-body-positioning/
