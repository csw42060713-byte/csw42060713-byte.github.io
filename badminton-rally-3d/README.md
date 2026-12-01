# 🏸 SMASH RALLY 3D — 1인칭 3D 배드민턴 랠리 시합

체육관 코트에 직접 서서 21점 단식 시합을 치르는 **1인칭 3D 배드민턴 랠리 게임**입니다.
셔틀릭스(Shuttlix) 앱과는 완전히 분리된 독립 웹 게임이며, 셔틀릭스에서 꾸민 **커스텀 라켓 스킨을 그대로 입고** 플레이할 수 있습니다.

- 라이브: https://csw42060713-byte.github.io/badminton-rally-3d/
- 기술: Three.js r160 (정적 ES 모듈, 빌드 없음) · Web Audio 합성 · localStorage 저장

## 플레이 방법

| 조작 | 동작 |
| --- | --- |
| 왼쪽 화면 드래그 | 코트 이동(가상 조이스틱) |
| 오른쪽 **아래로 강하게** 스와이프 | 스매시 |
| 오른쪽 **위로 길게** 스와이프 | 하이 클리어 |
| 오른쪽 **짧게 톡** | 헤어핀 / 드롭 |
| 오른쪽 **좌우** 스와이프 | 드라이브 + 좌우 코스 |
| 서브 | `숏 서브` / `롱 서브` 버튼 |
| PC | WASD·방향키 이동, 마우스 드래그 스윙, `V` 시점 전환, `Space` 서브 |

스와이프의 **방향·세기·타이밍**이 그대로 코스와 파워가 됩니다.
정확한 위치에서 정확한 순간에 맞히면 `PERFECT`, 조금 늦으면 `GOOD`, 늦거나 멀면 `LATE`(짧은 찬스볼), 닿지 않으면 **헛스윙**입니다.

## 핵심 시스템

- **실제 코트 규격** 13.4 × 6.1 m · 네트 1.524/1.55 m · 숏서비스 1.98 m · 복식 롱서비스 5.94 m
- **셔틀콕 물리**: 2차 항력(종단속도 ≈6.6 m/s)으로 초반 폭발적 감속 → 거의 수직 낙하. 네트 테이프 스침(LET)과 네트 걸림 판정
- **21점 랠리 포인트** 3판 2선승(11점 간단 모드), 듀스·30점 캡, 홀/짝 서비스 코트, 11점 인터벌
- **스탯 육성**: 체력 · 스피드 · 파워 (코인으로 강화, 재분배 가능)
- **급수(레이팅)**: D조 → C조 → B조 → A조 → 자강조 → 체전급, 경기 리포트(정타율·최장 랠리·위닝샷·헛스윙)
- **상대 AI 4종**: 철벽 수비형 · 화력 공격형 · 네트 속공형 · 올라운더 (난이도 초보/중급/고수와 별개)
- **코스 공략**: 사이드라인·전후 흔들기·대각 크로스로 상대를 몰면 빈 코트(찬스존)가 열립니다
- **1인칭 / 3인칭 전환**: 경기 중 상단 버튼 한 번
- **라켓 상점**: 프레임·거트·그립·스텐실·참·효과·바디 85종(셔틀릭스 파츠 id/색 그대로)
- **셔틀릭스 스킨 연동**: URL 파라미터 또는 라켓 코드 붙여넣기로 프레임·스트링·참·스매시 임팩트까지 동일하게 렌더링

## 셔틀릭스 스킨 연동 (개발자용)

셔틀릭스 `js/racketcustom.js` 의 `theme.gear.custom` 과 **같은 JSON** 입니다.

```json
{"body":"power77","frame":"onyx","string":"lime","grip":"twotone","stencil":"bolt","charm":"medal","effect":"goldbolt","initial":"SW"}
```

- 링크: `https://csw42060713-byte.github.io/badminton-rally-3d/?c=<base64url(JSON)>`
  또는 `?racket=<encodeURIComponent(JSON)>`
- 게임 안 **라켓 랩 → 셔틀릭스 스킨** 탭에서 코드 붙여넣기 / 내 라켓 코드 복사 / URL 복사
- 앱에 버튼 하나만 달 때:

```js
const code = JSON.stringify(BM.racketcustom.customOf(state.me));
const url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?c=' +
  btoa(unescape(encodeURIComponent(code))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
location.href = url;   // 또는 window.open(url)
```

## 개발

```bash
python3 -m http.server 8000   # 정적 서버로 열기
# http://localhost:8000/?perf=1   성능 모드(그림자·안티앨리어싱 끔)
# http://localhost:8000/?test=1   자동 테스트 모드(고정 스텝, window.__SR 디버그 API)
```

파일 구조

```
index.html          화면 · HUD · 메뉴
css/style.css       브로드캐스트 스타일 UI
js/config.js        코트 규격 · 물리 상수 · 난이도 · 파츠 카탈로그
js/physics.js       셔틀콕 비행 · 궤적 솔버 · 서브 솔버 · 네트
js/court.js         체육관 · 코트 · 네트 · 관중석 · 조명
js/racket.js        커스텀 라켓 3D · 1인칭 스윙 리그 · 궤적 트레일
js/athlete.js       선수 3D 모델(풋워크·스윙·점프)
js/ai.js            상대 AI(스타일·코스·체력)
js/shuttle.js       셔틀콕 · 잔상 트레일 · 착지 링
js/effects.js       스매시 임팩트(셔틀릭스 팔레트)
js/input.js         조이스틱 · 스와이프 · 키보드
js/rules.js         21점 랠리 포인트 규칙
js/store.js         저장 · 코인 · 스탯 · 상점 · 스킨 가져오기
js/ui.js            메뉴 · 상점 · HUD · 결과
js/card.js          라켓 아이콘 · 결과 카드 캔버스
js/audio.js         Web Audio 합성 타구음
js/main.js          게임 루프 · 상태 머신 · 카메라
```

## 검증

Playwright(390×844 모바일, 터치)로 서브 → 랠리 → 스매시/클리어/헤어핀 → 아웃/네트 → 11점 인터벌 → 세트/매치 종료 → 결과 카드까지
20회 반복 자동 플레이로 콘솔 에러 0 · 페이지 오류 0 · NaN 0 · 상태 전이 정상 · 터치 입력 정상을 확인했습니다.

실존 선수 이름은 게임·코드·UI 어디에도 사용하지 않았습니다.
