# 코트 스매시 COURT SMASH — CHANGELOG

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
