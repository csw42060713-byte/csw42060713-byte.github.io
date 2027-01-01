# 코트 스매시 COURT SMASH — CHANGELOG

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
