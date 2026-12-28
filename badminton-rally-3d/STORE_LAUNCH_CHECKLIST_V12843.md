# 코트 스매시 (COURT SMASH) — 출시 패키지 체크리스트 (v1.28.43 → v1.28.44 · 2026-12-27 일요일 · 7. 사업·마케팅)

2026-12-27 v1.28.43 라운드에서 **PWA 오프라인(manifest · 아이콘 · Service Worker)** 을 실제 구현하고,
Google Play(TWA) · 피클 미니앱 스토어(싱글 오프라인) 등록에 필요한 자산·문구·스크린샷·개인정보 항목을 한 문서로 정리했습니다.
같은 날 **v1.28.44 마무리 라운드**에서 **개인정보처리방침 공개 URL(`privacy.html`) · Google Play 피처 그래픽 1024×500 · 오프라인 1:1 토스트 줄바꿈(keep-all)** 을 완료했습니다.
실존 선수 이름 표기 없음. `work/bm-check/`(별도 앱) 무관.

- 라이브: `https://csw42060713-byte.github.io/badminton-rally-3d/`
- 개인정보처리방침(공개): **`https://csw42060713-byte.github.io/badminton-rally-3d/privacy.html`**
- 현재 버전: **v1.28.44** (`package.json` `"version": "1.28.44"` · `index.html` `?v=1.28.44` · `sw.js` `court-smash-v1.28.44`)
- 실행 방식: 100% 정적 PWA (외부 CDN·원격 폰트·원격 이미지·오디오 샘플 없음 · three.js 도 로컬 `vendor/`)

> **v1.28.44 변경 요약** — ① 오프라인 1:1 안내 토스트: `#toast.wrap` 에 `word-break: keep-all; overflow-wrap: break-word; width: max-content; white-space: pre-line` 적용, 문구를 두 줄(`오프라인 상태예요.\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요`)로 고정 → 390×844·320×568 모두 **단어 중간 끊김 0건**(이전 `도장/깨기`, `싱/글` 끊김 수정) ② 공개 개인정보처리방침 `privacy.html`(한국어 + 짧은 영문 요약, 외부 스크립트·폰트 0) · index 경기 설정 하단 링크 · SW 프리캐시(셸 32개) 및 `/privacy.html` 이동 라우팅 ③ Play 피처 그래픽 `store/play-feature-1024x500.png`(1024×500 RGB 24비트) ④ 그래픽/사운드 헬스 체크(`test/verify-v12844.py` 28/28) · 상세 `QA_V12844.md`

---

## 1. 이번 버전(v1.28.43)에서 끝난 오프라인 PWA 작업

| 항목 | 파일 | 상태 |
|---|---|---|
| 웹 앱 매니페스트 | `manifest.webmanifest` | ✅ `name` `코트 스매시 (COURT SMASH)` · `short_name` `COURT SMASH` · `display` `standalone`(+`display_override` fullscreen) · `orientation` `portrait` · `start_url` `./?source=pwa` · `scope` `./` · `theme_color`/`background_color` `#0b1f1a`(부팅 화면·아이콘 코트 그린) · `id` `./` |
| 아이콘 | `icons/icon-192.png` · `icons/icon-512.png` · `icons/icon-maskable-512.png`(안전원 80% 중앙) · `icons/apple-touch-icon.png`(180) | ✅ Pillow 4배 슈퍼샘플 제작(`test/_icon12843.py`) · 딥 코트 그린 + 라임 궤적 + 흰 셔틀콕(텍스트 없음 · 29px까지 판독) |
| `index.html` 연결 | `<link rel="manifest">` · `<meta name="theme-color" content="#0b1f1a">` · `apple-touch-icon` · `icon` 192 PNG · apple-mobile-web-app-title | ✅ |
| Service Worker | `sw.js` | ✅ 캐시 `court-smash-v1.28.43` · 앱 셸 **31개 항목**(index·manifest·css 1·vendor three 1·js 22·아이콘 4·`./`) 약 **2.74MB** 설치 시 프리캐시 · `skipWaiting`+`clients.claim` · 활성화 시 이전 `court-smash-*`(구 이름 캐시 포함) 삭제 |
| 캐시 전략 | `sw.js` | ✅ 화면 이동(navigate) → 캐시 우선(`index.html`), 정적 파일 → 캐시 우선(`ignoreSearch`) 후 런타임 캐시 · **외부 출처(https/wss)·`supabase`·`/api/|realtime|auth|rest|functions/`·`?realtime=` 요청은 가로채지 않음** |
| 등록 | `index.html` 인라인 스크립트 | ✅ `navigator.serviceWorker.register('./sw.js', {scope:'./'})` — **https · localhost · 127.0.0.1 에서만** 등록, 실패해도 게임 동작에 영향 없음 |
| 오프라인 1:1 처리 | `js/online.js` · `js/ui.js` · `css/style.css` | ✅ `navigator.onLine === false` → 1:1 탭 라벨 **"오프라인"**(`is-offline`) · 클릭 시 로비를 열지 않고 토스트 **"오프라인 상태예요.\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요"**(v1.28.44: `#toast.wrap` 두 줄 고정 · `word-break: keep-all; overflow-wrap: break-word; width: max-content; white-space: pre-line` · 360px 이하 11px) · 온라인 복귀 시 라벨 "실시간"·기존 로비 그대로 |
| 오프라인에서 되는 것 | 전부 로컬 | ✅ 싱글 AI 4단계 · 도장깨기 · 훈련장 6구질 발사기 · 발사기 · 전술 도전 3개 · 상자/스킨/강화 · 저장(`localStorage` `save`) |
| 오프라인에서 안 되는 것 | 네트워크 필요 | ⛔ 1:1 온라인 대전(WebRTC·Supabase Realtime 시그널링) — 안내 토스트로 차단 |

검증(v1.28.43 · 로컬 18/18): `downloads/verify-v12843.json` 참고.

| 검증 | 결과 |
|---|---|
| manifest HTTP 200 · JSON 필드 · 아이콘 3종 + apple 180 실픽셀 크기 일치 | ✅ B1~B3 |
| sw.js 캐시명 `court-smash-v1.28.43` · js 22개 포함 · 외부/supabase 캐시 0 | ✅ C1~C2 · D1~D2 |
| **오프라인 전환(`set_offline`) 후 새로고침** → 게임 부팅 · 메뉴 · 3D 캔버스 390×844 · `v1.28.43` · 콘솔/페이지 예외 0 | ✅ E1~E2 |
| 오프라인 1:1 클릭 → 로비 안 열림 + 안내 토스트 · 예외 0 | ✅ F1~F2 |
| 온라인 복귀 → "실시간" · 1:1 로비 정상 | ✅ G1~G2 |
| 실제 모드(부팅 rAF 루프) 오프라인 새로고침 → 루프 생존(frames 증가) · 로비 카메라 · 토스트 | ✅ H1~H2 |

---

## 2. 스토어 공통 자산

| 자산 | 규격 | 파일 / 상태 |
|---|---|---|
| 앱 아이콘 | 512×512 PNG (Play 필수) | `icons/icon-512.png` ✅ |
| 어댑티브/마스커블 아이콘 | 512×512 · 안전영역 80% | `icons/icon-maskable-512.png` ✅ (원형·둥근사각 마스크 미리보기 `downloads/v12843-icon-preview.png`) |
| 192 아이콘 / iOS 터치 | 192 · 180 | `icons/icon-192.png` · `icons/apple-touch-icon.png` ✅ |
| 피처 그래픽 | 1024×500 (Play) | ✅ `store/play-feature-1024x500.png` (v1.28.44 · 1024×500 · RGB 24비트 · 353KB) — 실제 1인칭 3D 장면(체전 결승) + 딥 코트 그린 `#0b1f1a` 그라데이션 + 타이포 `코트 스매시 (COURT SMASH)` / `손끝으로 치는 3D 배드민턴` + 기능 칩 3개. 사본 `downloads/v12844-play-feature-1024x500.png` · 생성기 `test/_feature12844.py` · 검수 캡처 `downloads/v12844-feature-scene-1p.png` |
| 짧은 설명 | **80자 이내** | 아래 3절 (35자 / 33자 / 37자) |
| 긴 설명 | 4,000자 이내 | 아래 3절 (약 700자) |
| 기능 3줄 | — | 아래 3절 |
| 스크린샷 | 390×844(세로) · 최소 2장, 최대 8장 | 아래 4절 매핑 (9:16 세로 · HUD 포함) |
| 개인정보처리방침 | 공개 URL | ✅ **`https://csw42060713-byte.github.io/badminton-rally-3d/privacy.html`** — 한국어 본문 + 짧은 영문 요약 · 외부 스크립트·폰트 0 · 390/320 가로 넘침 0 · 대비 최소 7.11:1 · index 경기 설정 하단 링크(`.setup-legal`) · SW 프리캐시(오프라인 열람) |
| 버전 표기 | 1.28.44 | `package.json` · `index.html` 푸터 `v1.28.44` · `sw.js` 캐시명 `court-smash-v1.28.44` · 라이브 `?nocache=12844` 검증 |

---

## 3. 등록 문구 (복사용)

### 앱 이름
- **코트 스매시 (COURT SMASH)** (짧은 이름: `COURT SMASH`)

### 짧은 설명 (80자 이내)
- 기본(35자): `한 손 스와이프로 9가지 구질, 3D 실내 체육관 단식 배드민턴`
- 대안 A(33자): `스와이프 한 번으로 9가지 구질, 3D 체육관 단식 배드민턴`
- 대안 B(37자): `설치 없이 바로 즐기는 3D 배드민턴 — 오프라인에서도 싱글·훈련장`

### 기능 3줄
1. **앞·가운데·뒤 3구간 × 스와이프 방향** — 스매시 · 드롭 · 헤어핀 · 클리어 · 커트 · 드라이브 · 크로스 드롭까지 9가지 구질
2. **4단계 AI(초보 · 중수 · 고수 · 선수)** — 상대 습관을 읽고 빈 곳을 찌르는 실전 상대 · 도장깨기 · 전술 도전 3개
3. **훈련장 6구질 발사기 · 상자 · 라켓 스킨 · 강화** — 11점 단 1세트, **오프라인에서도 그대로** (1:1 온라인 대전은 인터넷 연결 시)

### 긴 설명 (약 700자)
> 한 손 스와이프만으로 9가지 구질을 구사하는 3D 실내 체육관 단식 배드민턴.
>
> ■ 3구간 스와이프 공식
> 공이 오는 자리(앞 · 가운데 · 뒤)와 스와이프 방향(위 · 아래 · 좌우 대각)에 따라 헤어핀, 푸시, 드라이브, 클리어, 드롭, 스매시, 점프 스매시, 크로스 드롭, 크로스 헤어핀까지 9가지 구질이 갈립니다. 점프 중 아래로 그으면 점프 스매시, 상대 스매시는 살짝 눌러 커트 수비.
>
> ■ 실전 같은 상대
> 초보 · 중수 · 고수 · 선수 4단계 AI. 상대는 내 최근 구질 비율을 읽고 앞뒤 대기 위치를 바꾸며, 열린 코트를 찾아 공격합니다. 11점 단 1세트로 짧고 빠르게 승부합니다.
>
> ■ 혼자서도 매일 성장
> · 훈련장 6구질 발사기 — 연속 성공할수록 빨라지고 코인 보상
> · 도장깨기 · 오늘의 전술 도전 3개
> · 상자 · 라켓 스킨 · 능력치 강화 · 액티브 스킬 1개
> · 인생 스매시 리플레이 · 9:16 공유 카드
>
> ■ 오프라인 플레이
> 설치(PWA 홈 화면 추가) 후에는 비행기 모드에서도 싱글 · 도장깨기 · 훈련장이 그대로 열립니다. 1:1 온라인 대전은 인터넷에 연결되면 바로 즐길 수 있습니다.
>
> ■ 이게 필요한 사람
> 체육관 가는 날이 아닌 날에도 랠리 감각을 잃고 싶지 않은 배드민턴 입문자~중급자.

### 카테고리 · 등급 · 콘텐츠
- 카테고리(Play): **스포츠** (보조: 게임) · 피클 미니앱 스토어: 스포츠/게임
- 콘텐츠 등급: 폭력·성·도박·약물 없음 · 광고 없음 · 인앱 결제 없음(현재 v1.28.43)
- 타깃 연령: 전체 이용가 (Play Console 아동 대상 아님으로 설정 권장)
- 데이터 안전(Play Data safety): 아래 5절 기준 — "앱에 저장되는 데이터: 없음(기기 로컬)" · "온라인 대전 시 일시 중계: 닉네임·방 코드·경기 상태" · 제3자 판매/공유 없음

---

## 4. 스크린샷 매핑 (390×844 세로 · 9:16 · 실캡처)

| # | 스토어 슬롯 | 파일 | 장면 | 캡션 후보 |
|---|---|---|---|---|
| 1 | 대표(첫 장) | `downloads/v12842-promo-3p.png` | 3인칭 랠리 · HUD · 체전 결승 무대 | "한 손 스와이프로 9가지 구질" |
| 2 | 2번 | `downloads/v12842-promo-1p.png` | 1인칭 랠리(라켓이 화면에) | "1인칭·3인칭 자유 전환" |
| 3 | 3번 | `downloads/v12842-promo-cheer.png` | 득점 순간(POINT · 관중 환호 · 전자 점수판) | "득점의 순간, 체육관이 터진다" |
| 4 | 4번 | `downloads/v12842-promo-menu.png` | 메뉴(아레나 · 상자 · 스킨 · 난이도 4단계) | "상자 · 스킨 · 강화로 한 단계씩" |
| 5 | 5번 | `downloads/v12843-offline-menu.png` | **오프라인 새로고침 메뉴** — 1:1 탭 "오프라인" · v1.28.43 | "비행기 모드에서도 싱글 그대로" |
| 6 | 6번 | `downloads/v12843-offline-duel-toast.png` (이전) → **`downloads/v12844-offline-duel-toast-390.png`** (v1.28.44 두 줄 고정) | 오프라인 1:1 클릭 → 안내 토스트(두 줄 · `도장깨기` 단어 중간 끊김 없음) | "온라인 대전은 연결되면 바로" |
| 7 | 보강(환경 컷) | `downloads/v12841-after-3p.png` · `v12841-after-crowd.png` · `v12841-after-scoreboard.png` | 체육관 환경 디테일 | (스토리·업데이트 로그용) |
| 8 | 아이콘 미리보기 | `downloads/v12843-icon-preview.png` | 512 any · maskable 원형/둥근사각 · 192 · 96 · 64 · 48 · 29 | (스토어 등록 심사 참고용 · 스크린샷 아님) |

> Play 스크린샷 규격: 16:9~9:16 세로, 최소 1080px 권장 → 390×844 캡처는 2x(780×1688) 또는 3x 업스케일 후 업로드. 원본은 `test/_promo12842.py` 로 재촬영 가능(`?test=1`).

---

## 5. 개인정보처리방침 체크 (초안 기준)

| 데이터 | 어디에 | 외부 전송 | 비고 |
|---|---|---|---|
| 프로필 · 골드 · 스킨 · 진행도 · 설정 | 브라우저 `localStorage` 키 `save` | 없음 | 기기 밖으로 나가지 않음 · 계정 로그인 없음 |
| 1:1 온라인 대전 | Supabase Realtime **Broadcast · Presence**(`wss://…supabase.co/realtime/v1/websocket`) | 연결 중에만 | 사용자가 입력한 **닉네임**·라켓 설정·방 코드·실시간 경기 상태가 상대에게 전달 → 서버 DB 저장 없음 · 방을 나가면 Presence 해제 |
| 쿠키 · 광고 ID · 분석 SDK | 없음 | 없음 | 추적·광고 없음 |
| 아동 | — | — | 만 14세 미만 개인정보 수집 없음(계정 없음) |

**방침 문서에 넣을 문장(초안)**
- "코트 스매시 (COURT SMASH)는 계정을 만들지 않으며, 이름·전화번호·이메일·연락처 등 개인을 식별하는 정보를 수집하지 않습니다. 게임 진행도는 이용자의 기기 브라우저 저장소(localStorage)에만 저장됩니다."
- "1:1 온라인 대전을 할 때에만 이용자가 입력한 닉네임과 경기 상태가 실시간 중계(WebSocket)로 상대방에게 전달되며, 서버 데이터베이스에 저장하지 않습니다."
- "광고·분석·제3자 제공이 없습니다."
- "문의: (운영자 이메일)"

**완료 (v1.28.44)**: 위 초안을 실제 코드 기준으로 대조해 공개 페이지 **`privacy.html`** 으로 게시했습니다.
- 라이브 URL: `https://csw42060713-byte.github.io/badminton-rally-3d/privacy.html` → Play Console '개인정보처리방침' 칸에 그대로 입력.
- 실제 코드 대조 결과: 저장 키 `courtsmash.save.v1` (`js/store.js`) · 온라인은 Supabase Realtime(Broadcast·Presence) `wss://mwgpakntlollndfluwgg.supabase.co/realtime/v1/websocket` Broadcast/Presence 만 (`js/net.js`, 방 토픽 `realtime:smash-<5자리 코드>`) · 전달 항목은 닉네임·라켓 설정·방 코드·방장 여부·임시 연결 ID(무작위 8바이트, 비저장)·경기 중 상태 · 초대 링크(`?room=&n=&c=`)에 방 코드·닉네임·라켓 설정 포함 · 자체 DB 저장 없음 · Supabase 가 접속 IP 등 기술 정보를 처리할 수 있음을 명시(Supabase 개인정보처리방침 링크) · 쿠키/광고/분석 없음 · 외부 CDN·원격 글꼴 없음 · 문의는 공개 GitHub Issues.
- `index.html` 경기 설정 시트 하단에 링크(`개인정보처리방침 ↗`, 새 창) · `sw.js` 앱 셸에 `./privacy.html` 추가 및 `/privacy.html` navigate 라우팅(오프라인에서도 열람).
- 검증: `test/verify-v12844.py` B1~B3 · F5 · F7 · G1~G3.

---

## 6. Google Play (TWA) 체크리스트 — 남은 작업

| 단계 | 내용 | 상태 |
|---|---|---|
| 1 | Play Console 개발자 계정 · $25 등록비 | ⬜ 사용자 결제 필요(사용자 확인) |
| 2 | PWA manifest · SW · 아이콘 | ✅ v1.28.43 완료 → v1.28.44 SW 셸 32개(privacy.html 포함) |
| 3 | **`/.well-known/assetlinks.json`** — Play App Signing 키의 SHA-256 지문 + 패키지명(`kr.courtsmash.app` 등) | ⬜ 앱 서명 후 지문 확정 → 레포 루트 `.well-known/assetlinks.json` 커밋(현재 파일 없음) |
| 4 | Bubblewrap(`@bubblewrap/cli`) 으로 TWA 프로젝트 · `init`(manifest URL) → `build` → 서명 AAB | ⬜ Node 필요 · `package.json` 은 private:true · type:module 이라 TWA 프로젝트는 별도 폴더 권장 |
| 5 | 개인정보처리방침 공개 URL | ✅ `https://csw42060713-byte.github.io/badminton-rally-3d/privacy.html` (v1.28.44) |
| 6 | 스토어 등록 정보: 아이콘 512 · 피처 그래픽 1024×500 · 스크린샷 2~8 · 짧은/긴 설명 | ✅ 전부 준비 — 피처 그래픽 `store/play-feature-1024x500.png` (v1.28.44) |
| 7 | 콘텐츠 등급 설문 · 데이터 안전 신고 · 타깃 연령 | ⬜ 등록 시 입력(5절 기준) |
| 8 | 내부 테스트 트랙 업로드 → 실기기 설치 확인 → 프로덕션 출시 | ⬜ |
| 9 | TWA 검증: 디지털 자산 링크 통과 · 주소창 없는 전체화면 · 오프라인 실행 | ⬜ 실기기 필요 |

> TWA는 `https://csw42060713-byte.github.io/badminton-rally-3d/` 를 그대로 감싸므로, v1.28.43 의 오프라인 SW·아이콘·테마가 TWA에도 동일 적용됩니다. `start_url` 은 `./?source=pwa` → TWA `launchUrl` 도 같은 경로 사용.

---

## 7. 피클 미니앱 스토어 (싱글 오프라인) 체크리스트

| 항목 | 내용 | 상태 |
|---|---|---|
| 패키지 | 정적 PWA 폴더 그대로 (`index.html`·`css/`·`js/`·`vendor/`·`icons/`·`manifest.webmanifest`·`sw.js`) — 약 2.74MB · 외부 의존 0 | ✅ v1.28.43 |
| 오프라인 동작 범위 | 싱글 AI · 도장깨기 · 훈련장 · 발사기 · 전술 도전 · 상자/스킨/강화 · 저장 — 전부 오프라인 가능 / 1:1 온라인은 오프라인 시 안내 후 차단 | ✅ 검증 E·F·H |
| 등록 문구 | 3절 (짧은 설명 · 기능 3줄 · 긴 설명) | ✅ |
| 아이콘 | `icons/icon-192.png` · `icon-512.png` · `icon-maskable-512.png` | ✅ |
| 대표 스크린샷 | `downloads/v12843-offline-menu.png`(오프라인 메뉴) + `v12842-promo-3p.png`(3인칭 랠리) + `v12842-promo-cheer.png` | ✅ |
| 개인정보 고지 | 계정·수집 없음 · 로컬 저장 · 1:1 닉네임만 일시 중계 — 공개 `privacy.html` (v1.28.44) | ✅ 공개 URL |
| 제출 | 스토어 등록은 사용자/운영자 계정 권한 필요 — 문구·파일 목록은 위 그대로 전달 가능 | ⬜ 사용자 확인 |

---

## 8. 다음 주(월~일) 로드맵 요약

| 요일 | 분야 | 다음 주 우선 항목 |
|---|---|---|
| 월 | 1. 게임 기획 | AI 반복 클리어·드라이브 대응 강화(공격 전환) · 투어/도장깨기·전술 도전 밸런스 재점검(1절 남은 쏠림) |
| 화 | 2. 프로그래밍 | `QA_V12842` 남은 쏠림 점검 후 물리·판정 안정성 · SW 캐시 버전 자동 동기(버전 올릴 때 `sw.js` `VERSION` 1곳) |
| 수 | 3. 그래픽·디자인 | 스토어 스크린샷 2x 업스케일 · 백핸드 수비 다이빙·점프 컷 고도화(로드맵 6번) |
| 목 | 4. 사운드 | 오프라인(무음 모드)에서도 WebAudio 잠금 해제 · 타구음 구분 유지 |
| 금 | 5. 인공지능 | 상대 습관 학습 범위 확장 · 긴 랠리 판단 흔들림 재측정 |
| 토 | 6. 테스트·운영 | 실기기 PWA 홈 화면 설치 · 비행기 모드 실측 · 60fps 실측 · 업데이트 로그 |
| 일 | 7. 사업·마케팅 | (사용자 $25 결제 후) assetlinks.json + Bubblewrap AAB · 피클 미니앱 스토어 제출 · 스토어 스크린샷 2x 업스케일 |

---

## 9. 미검증 한계 (정직 기록)

- **실기기 PWA 홈 화면 설치**(Android Chrome "앱 설치" 프롬프트 · iOS Safari "홈 화면에 추가")는 헤드리스 Chromium으로 검증 불가 → 다음 라운드 실폰 확인 필요.
- **실제 비행기 모드**에서의 첫 방문(캐시 없는 상태)은 원칙상 불가(첫 설치는 온라인 필요) — 오프라인 새로고침은 캐시 적재 후 검증함.
- **실폰 60fps · 터치 손맛 · 1:1 LTE 실측**은 기존과 동일하게 미검증.
- TWA(AAB 서명·assetlinks)와 Play Console 등록은 계정·결제·서명 키가 필요해 이번 라운드에서 진행하지 않음.
- 개인정보처리방침은 Play/스토어 제출용 공개 문서이지 법률 검토를 거친 문서는 아니며, 스토어 심사 결과에 따라 보완될 수 있음.
- 피처 그래픽은 1024×500 RGB 24비트 PNG 로 만든 것이며, Play Console 업로드·심사·노출은 아직 하지 않음.
- 스토어 심사 통과는 이 문서의 자산·문구로 보장되지 않으며, 제출 후 심사 결과에 따름.
