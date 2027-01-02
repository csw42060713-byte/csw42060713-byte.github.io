/* ============================================================
 * js/i18n.js — 코트 스매시 COURT SMASH v1.29.28
 *   🌐 한국어 / English 즉시 전환 (페이지 새로고침·리로드 0회 — DOM 만 바로 교체)
 *
 *   공개 API (window.I18N):
 *     getLang()                현재 언어 'ko' | 'en'
 *     setLang(lang, opts)      전환 — localStorage('cs_lang') + save.settings.lang 저장, 화면 즉시 반영
 *     t(key, vars)             사전 조회(없으면 원문) · vars 로 {이름} 치환
 *     translateText(str)       임의의 한국어 문자열 → 영어 (사전에 없으면 원문 그대로)
 *     applyDom(root)           현재 언어로 서브트리 즉시 번역(ko 면 원문 복원)
 *     attach(save, persistFn)  게임 저장본 연결(save.settings.lang · persist())
 *     stats()                  { switches, applied, lang } — 검증용
 *
 *   DOM 규약:
 *     · 자동: 텍스트 노드 + placeholder / title / aria-label / alt
 *     · 명시: data-i18n / data-i18n-html / data-i18n-ph / data-i18n-title / data-i18n-aria (값 = 한국어 원문)
 *     · en 모드에서는 MutationObserver 가 새로 그려지는 화면(innerHTML)도 자동으로 번역합니다.
 *     · 한국어 원문은 WeakMap 에 보관 → ko 로 되돌리면 100% 원래 문구로 복원됩니다.
 *   숫자 자리표시: 한국어 원문의 숫자(예: 150)는 '#' 로 정규화해 같은 문형을 한 항목으로 덮습니다.
 *   조합 규칙: ' · ' 구분 세그먼트 합성 · "스킨명 + 프레임/거트/그립/샤프트" 파츠 이름 · "vs 상대스타일".
 * ============================================================ */
(function () {
  'use strict';
  if (window.I18N && window.I18N.__ready) return;

  var LS_KEY = 'cs_lang';
  var DICT = {
  /* v1.29.28 — BOSS VS 대기 오버레이 */
  "코트 입장 준비 중...": "Preparing court entry...",
  "보스 선수 입장 준비 중...": "Getting the boss ready...",
  "코트 텍스처 준비 중...": "Preparing court textures...",
  "선수·이펙트 마무리 중...": "Finishing players & effects...",
  "코트 안정화 중...": "Stabilizing the court...",
  "입장 완료! 곧 서브 시작...": "Ready! Serve coming up...",
  "내 선수 · 도전자": "My player · Challenger",
  "! 출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요": "! Attendance chest rewards open the moment you claim them — no wait time or keys",
  "(15연승까지 15승 · 🔑+1)": "(#-win streak · # more to go · 🔑+#)",
  "(43종)": "(# types)",
  "(천장 100%)": "(#% ceiling)",
  "** 진화 실패… ✨ 8 소모 · 다음 확률 55%": "😢 Craft failed… ✨ # spent · next chance #%",
  "0 / 12 · +14 코인": "# / # · +# coins",
  "0 / 2 · +11 코인": "# / # · +# coins",
  "0 / 2 · +16 코인": "# / # · +# coins",
  "0 / 3 · +13 코인": "# / # · +# coins",
  "0 ~ 299 🏆 · 지금 내 조 · 시합 시작에서 자동 매칭 (🏆 0)": "# ~ # 🏆 · my league · auto-matched from Start (🏆 #)",
  "0 – 299 · 내 리그": "# – # · my league",
  "0.35배 감속 2.2초": "#× slow-mo #s",
  "0연승": "#-win streak",
  "1.75 · 기본": "# · Default",
  "1/5 조 도전": "#/5",
  "10레벨 마일스톤 상자": "#-level milestone chest",
  "10일차 · 에픽 상자 + 💰 300 G · 잠김": "Day # · Epic Chest + 💰 # G · Locked",
  "11.3초": "#s",
  "11일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "11점": "# pts",
  "11점 단판": "#-pt single set",
  "1200 ~ 1799 🏆 · 🔒 트로피 1200 도달 + 🔥 보스 격파 필요": "# ~ # 🏆 · 🔒 Reach # trophies + beat the 🔥 boss",
  "12일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "13일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "14일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "15연승 달성 시마다 🔑 열쇠 +1! (연승이 끊기면 0부터 다시)": "Every #-win streak: 🔑 Key +#! (A loss resets the streak to #)",
  "15연승 달성 시마다 🔑 열쇠 +1! · 연승이 길수록 트로피 보너스도 커져요": "Every #-win streak: 🔑 Key +#! · longer streaks give bigger trophy bonuses",
  "15일차 · 에픽 상자 + 🔑 +1 · 잠김": "Day # · Epic Chest + 🔑 +# · Locked",
  "16일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "17일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "1800 ~ 5000 🏆 · 🔒 트로피 1800 도달 + 🔥 보스 격파 필요": "# ~ # 🏆 · 🔒 Reach # trophies + beat the 🔥 boss",
  "18일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "19일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "1:1 대전": "1v1 Match",
  "1:1 온라인 대전": "1v1 online match",
  "1:1 친선전은 보상이 없어요": "1v1 friendlies give no rewards",
  "1등급": "Grade #",
  "1세트": "Set #",
  "1인칭": "1st person",
  "1인칭 시점": "1st-person view",
  "1일차 · 💰 150 G · 오늘 받기": "Day # · 💰 # G · Claim today",
  "2.0 · 고화질": "# · High",
  "2027-01-01 기준 · 매일 자정 갱신 · 골드 / 🔑": "#-#-# · Resets daily at midnight · Gold / 🔑",
  "2027.01 · 0/30 · 다음 1일차": "# · #/# · Next: Day #",
  "20일차 · 에픽 상자 + 💰 300 G · 잠김": "Day # · Epic Chest + 💰 # G · Locked",
  "20초 트로피 매칭": "#s trophy matchmaking",
  "21일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "22일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "23일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "24일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "25일차 · 에픽 상자 + 🔑 +1 · 잠김": "Day # · Epic Chest + 🔑 +# · Locked",
  "26일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "27일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "28일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "29일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "2D 키아트": "#D key art",
  "2D 키아트는 로비 3D 렌더를 쉬어 빠르고 가벼워요 · 3D 캐릭터로 바꾸면 기존 3D 로비(탭하면 톡! 반응)가 그대로 나와요.": "#D key art skips the lobby 3D render so it is fast and light · switch to #D characters for the original #D lobby (tap for reactions!).",
  "2일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "3,000~5,000": "3,000~5,000",
  "3/3 완료 시 🔑 열쇠 1개 받기": "Complete #/# to get 🔑 Key +#",
  "300 ~ 699 🏆 · 🔒 트로피 300 도달 + 🔥 보스 격파 필요": "# ~ # 🏆 · 🔒 Reach # trophies + beat the 🔥 boss",
  "30일 출석 달력": "#-day attendance calendar",
  "30일차 · 마스터 상자 + 🔑 +2 + 💰 500 G · 잠김": "Day # · Master Chest + 🔑 +# + 💰 # G · Locked",
  "3D · 변경": "#D · Change",
  "3D 라켓 360도 뷰어": "#D racket #° viewer",
  "3D 캐릭터": "#D character",
  "3D로 크게 보기": "View big in #D",
  "3인칭": "3rd person",
  "3인칭 시점": "3rd-person view",
  "3일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "3콤보": " 3 combo",
  "4단계 모두 성공!": "All # steps cleared!",
  "4단계 초간단 튜토리얼 → 상자 개봉 → 파츠 장착, 60초면 끝!": "#-step quick tutorial → open a chest → equip a part, done in # seconds!",
  "4등급 · 에픽": "Grade # · Epic",
  "4일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "5등급 · 전설": "Grade # · Legend",
  "5레벨 마일스톤 열쇠": "#-level milestone key",
  "5일 · 10일 · 30일 출석마다 열쇠를 받아요 (하루 첫 접속에 1일 누적)": "Keys on day #, # and # attendance (counts once a day on first login)",
  "5일차 · 에픽 상자 + 🔑 +1 · 잠김": "Day # · Epic Chest + 🔑 +# · Locked",
  "5자리 코드가 만들어집니다. 초대 링크를 복사해 보내면 끝.": "A #-digit code is created. Copy the invite link and send it.",
  "5종 · 열쇠 10개로 영구 해금": "# types · unlock forever with # keys",
  "6구질": "# shot types",
  "6구질 3D 발사기": "#-shot #D feeder",
  "6등급 · 히든": "Grade # · Hidden",
  "6일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "700 ~ 1199 🏆 · 🔒 트로피 700 도달 + 🔥 보스 격파 필요": "# ~ # 🏆 · 🔒 Reach # trophies + beat the 🔥 boss",
  "7일차 · 레어 상자 · 잠김": "Day # · Rare Chest · Locked",
  "8일차 · 💰 150 G · 잠김": "Day # · 💰 # G · Locked",
  "8타 이상 랠리 2회": "Rallies of #+ hits ×#",
  "9:16 공유 카드": "9:16 Share Card",
  "9:16 공유 카드를 저장했어요": "Saved the 9:16 share card",
  "9:16 스토리 카드": "#:# story card",
  "9일차 · 일반 상자 · 잠김": "Day # · Common Chest · Locked",
  "??? 미보유": "??? not owned",
  "A→S 승급전 · 전후위 올라운더": "A→S Promotion · Front-Back All-rounder",
  "A조 · 종합": "League A · All-round",
  "A조 · 종합 · 빈 곳만 정확히 찌른다": "League A · All-round · Snipes only the open spots",
  "BOSS 등장!": "BOSS appears!",
  "B~A조": "B~A leagues",
  "B→A 승급전 · 파워 히터": "B→A Promotion · Power Hitter",
  "B조 · 공격": "League B · Attack",
  "B조 · 공격 · 높게 뜨면 반드시 내려친다": "League B · Attack · Punishes every high lift",
  "C→B 승급전 · 지치지 않는 수비수": "C→B Promotion · Tireless Defender",
  "C조": "League C",
  "C조 · 속공": "League C · Fast attack",
  "C조 · 속공 · 헤어핀과 푸시로 앞쪽을 흔든다": "League C · Fast attack · Shakes the front with hairpins and pushes",
  "C조 · 수비": "League C · Defense",
  "C조 · 수비 · 코트를 넓게 쓰는 랠리형": "League C · Defense · Covers the whole court",
  "D→C 승급전 · 전위 스페셜리스트": "D→C Promotion · Front-court Specialist",
  "D조": "League D",
  "D조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1": "League D AI · # pts · single set · ×# reward",
  "D조 · 브론즈": "League D · Bronze",
  "D조 · 입문": "League D · Rookie",
  "D조 · 입문 · 클리어만 올려 주는 순한 상대": "League D · Rookie · A gentle foe who only lifts clears",
  "D조 → C조 → B~A조 → 자강조 → 선수 — 트로피를 쌓으면 승급 BOSS전이 열려요": "League D → C → B~A → Elite → Pro — stack trophies to unlock promotion BOSS matches",
  "Lv.1 · 장착 중": "Lv.# · Equipped",
  "Lv.16 해금": "Unlock Lv.#",
  "Lv.30 해금": "Unlock Lv.#",
  "Lv.44 해금": "Unlock Lv.#",
  "PERFECT 판정 12회": "# PERFECT calls",
  "S조 최종 관문 · S조 최종 챔피언": "League S final gate · League S final champion",
  "km/h 스매시": "km/h smash",
  "m/s 이동": "m/s move",
  "vs 화력 공격형": "vs Power Attacker",
  "· 5·10·15·20·25일은 특별 보상, 30일 완주는": "· Days #, #, #, #, # give bonus rewards; a full #-day run gives",
  "· 스와이프한 코스에 그대로 꽂힐 확률 (플레이어 레벨이 오를수록 ↑)": "· Chance the shuttle lands exactly on your swiped course (rises with level ↑)",
  "· 앞에서 대각으로 =": "· From the front diagonally =",
  "— 시합 승리마다 상자 100%!": "— A chest on every win, #%!",
  "↺ 시점 초기화": "↺ Reset view",
  "⏱ 10분": "⏱ # min",
  "⏱ 12시간": "⏱ # h",
  "⏱ 1분": "⏱ # min",
  "⏱ 2시간": "⏱ # h",
  "⏱ 30분": "⏱ # min",
  "⏱ 6시간": "⏱ # h",
  "⏱ 갱신까지 15:06:24": "⏱ Refreshes in #:#:#",
  "⏱ 시간 해금 시작": "⏱ Start timed unlock",
  "▶ 리플레이": "▶ Replay",
  "◀ 지금 여기 · 🏆 0": "◀ You are here · 🏆 #",
  "⚔️ 1:1 트로피 매칭": "⚔️ #v# Trophy Matchmaking",
  "⚔️ 시합 시작": "⚔️ Start Match",
  "⚠ 데이터 초기화": "⚠ Reset data",
  "⚡ 인생 스매시 리플레이": "⚡ Best Smash Replay",
  "⚡ 파워 Lv.5": "⚡ Power Lv.#",
  "✓ 사용 중": "✓ In use",
  "✓ 장착 중": "✓ Equipped",
  "✦ 액티브 스킬": "✦ Active Skill",
  "✦ 외형 전용": "✦ Cosmetic only",
  "✨ 보유 스킨 파편": "✨ Skin Shards owned",
  "✨ 셰이더 웜업": "✨ Shader warm-up",
  "✨ 스킨 파편": "✨ Skin Shard",
  "✨ 스킨 파편 +8": "✨ Skin Shard +#",
  "✨ 스킨 파편이 부족해요 · 필요 8 / 보유 3": "✨ Not enough Skin Shards · need # / have #",
  "✨ 오라": "✨ Aura",
  "✨ 중복 → 스킨 파편 → 파편 합성": "✨ Dupe → Skin Shard → Shard Craft",
  "✨ 플레어 백스핀": "✨ Flare backspin",
  "✨ 파편 합성": "✨ Shard Craft",
  "✨ 파편 합성 ›": "✨ Shard Craft ›",
  "가방": "Bag",
  "가방 스킨 보기": "Bag skins view",
  "가방 장비함 탭": "Bag inventory tab",
  "가운데": "Mid",
  "각 +0.0° · 구속 +0.0%": "Angle +#° · speed +#%",
  "각 +0.9° · 구속 +1.2%": "Angle +#° · speed +#%",
  "갈라진 용암": "Cracked Lava",
  "감정표현": "Emotes",
  "감정표현 발동 — 주먹 불끈": "Emote — Fist Pump",
  "감정표현 차단": "Block emotes",
  "감정표현은 득점 직후 · 서브 대기 · 휴식 중에 쓸 수 있어요": "Emotes can be used right after scoring, while waiting to serve, or at breaks",
  "파워 히터": "Power Hitter",
  "강화": "Upgrade",
  "강화 ›": "Upgrade ›",
  "강화 화면으로 이동": "Go to Upgrade",
  "개인정보처리방침 ↗": "Privacy Policy ↗",
  "거리": "Dist",
  "거트": "String",
  "거트 D-day를 저장했어요": "Saved the string D-day",
  "거트 기록": "String log",
  "거트 기록을 삭제했어요 — 처음부터 다시 적을 수 있어요": "String log deleted — you can start it again",
  "건너뛰기": "Skip",
  "건너뛰기 ✕": "Skip ✕",
  "게임을 불러오지 못했어요.": "Could not load the game.",
  "격파": "Cleared",
  "격파 0/5 · 칭호 0개": "Cleared #/# · titles #",
  "결과 카드 저장": "Save result card",
  "결과 카드를 저장했어요": "Saved the result card",
  "경기 결과 카드": "Match result card",
  "경기 방식": "Match type",
  "경기 방식은 11점 단판으로 고정이에요": "Match type is fixed at 11-point single set",
  "경기 분석": "Match Analysis",
  "경기 설정": "Settings",
  "경험치 게이지": "XP gauge",
  "계속하기": "Resume",
  "고급": "Fine",
  "고급 파츠 0 / 20 · 상자에서 획득": "Fine parts # / # · from chests",
  "고급 파츠 0/52 · 상자에서 획득": "Fine parts #/# · from chests",
  "고수 코스": "Advanced course",
  "고요한 달빛": "Quiet Moonlight",
  "골드": "Gold",
  "골드 120 획득!": "Got # gold!",
  "골드 · 상자": "Gold · Chests",
  "골드 · 조각": "Gold · Shards",
  "골드·트로피·스킨·열쇠·강화·기록이 모두 지워지고 처음 상태로 돌아갑니다. 이 기기의 저장만 비우며 되돌릴 수 없어요.": "Gold, trophies, skins, keys, upgrades and records are all wiped back to the start. Only this device’s save is cleared and it cannot be undone.",
  "골드가 부족해요 · 입장료 50": "Not enough gold · entry fee #",
  "공격": "Attack",
  "공격 타구 위력 ×1.28 · 6.0초 유지": "Attack shot power ×# · lasts #s",
  "공유": "Share",
  "공유를 취소했어요": "Share cancelled",
  "공유하기": "Share",
  "공을 칠 때마다 골드 +2 · EXP +6": "Each hit: gold +# · EXP +#",
  "공죽이기": "Net Kill",
  "관리자 모드": "Admin mode",
  "관리자 코드": "Admin code",
  "괜찮아요 · 한 번 더!": "It’s fine · try again!",
  "교체일": "Replaced on",
  "구름과 바람": "Cloud and Wind",
  "구질 5종 · 스와이프 3구간": "# shot types · # swipe zones",
  "구질을 고르면 반대편": "Pick a shot and the",
  "그래픽 화질": "Graphics quality",
  "그래픽 화질 선택": "Graphics quality",
  "그래픽을 다시 불러오는 중이에요…": "Reloading graphics…",
  "그래픽을 다시 불러왔어요": "Graphics reloaded",
  "그랜드 마스터": "Grand Master",
  "그랜드 마스터 박스": "Grand Master Box",
  "그랜드 마스터 박스 0.1%": "Grand Master Box #%",
  "그립": "Grip",
  "그은 곳 정확도": "Swipe accuracy",
  "금가루 컨페티": "Gold Confetti",
  "금빛 낙뢰": "Golden Lightning",
  "급수": "Rank",
  "기다리는 중…": "Waiting…",
  "기다리면 무료 ·": "Free over time ·",
  "기량": "Rating",
  "기본": "Base",
  "기본 10% · 실패 +5% · 히든 파츠 0/8": "Base #% · fail +#% · Hidden parts #/#",
  "기본 20% · 실패 +8% · 레전드 파츠 0/8": "Base #% · fail +#% · Legend parts #/#",
  "기본 30% · 실패 +10% · 에픽 파츠 0/20": "Base #% · fail +#% · Epic parts #/#",
  "기본 40% · 실패 +12% · 레어 파츠 0/32": "Base #% · fail +#% · Rare parts #/#",
  "기본 50% · 실패 +15% · 고급 파츠 0/52": "Base #% · fail +#% · Fine parts #/#",
  "기본 무료": "Free by default",
  "기본 보통(1.75)은 어떤 폰에서도 안전해요 · 선명(2.0)·최고(2.25)는 더 또렷하고 발열·배터리를 조금 더 써요 · 렉이 생기면 자동으로 잠깐 낮췄다가 돌아와요.": "Default Normal (#) is safe on any phone · Sharp (#) and Max (#) look crisper but use a little more battery and heat · if lag hits it drops briefly and recovers automatically.",
  "기본 이름": "Default name",
  "기본기": "Basics",
  "기습 백핸드 드라이브": "Surprise Backhand Drive",
  "기존 확률 구간 그대로 · 열쇠는 골드로 살 수 없어요": "Same odds brackets as before · keys cannot be bought with gold",
  "긴 랠리 · 하이클리어 · 드롭으로 코트를 넓게 씁니다 — 빈 곳을 흔들어 체력을 빼세요": "Uses long rallies, high clears and drops across the whole court — shake the open spots to drain stamina",
  "깊게 높이 띄우는 수비 리프트": "Deep high defensive lift",
  "깊은 숲빛": "Deep Forest",
  "꾸준히 주고받기": "Keep the rally going",
  "나": "Me",
  "나가기": "Leave",
  "나이트 네온 — 잠김, 열쇠 10개로 해금": "Neon Night — locked, unlock with # keys",
  "남은 도전 3개 — 3개 모두 완료하면 받을 수 있어요": "# challenges left — finish all # to claim",
  "낮고 빠른 플랫 드라이브": "Low fast flat drive",
  "내 거트": "My String",
  "내 닉네임": "My nickname",
  "내 닉네임 변경": "Change my nickname",
  "내 라켓": "My racket",
  "내 라켓 거트 D-day": "My racket string D-day",
  "내 상자 4칸": "My # chest slots",
  "내 서브로 시작 — 서브 버튼을 누르세요": "You serve first — tap the serve button",
  "내 트로피": "My trophies",
  "네온 그리드": "Neon Grid",
  "네온 사이버": "Neon Cyber",
  "네이비 매트": "Navy Matte",
  "네트 마스터": "Net Master",
  "네트 마스터 · 철벽 리시버 · 스매시 헌터 · 코트 지배자 · 전설 챔피언": "Net Master · Ironwall Receiver · Smash Hunter · Court Ruler · Legend Champion",
  "네트 속공형": "Net Rusher",
  "네트 앞": "Front",
  "네트 앞 낮은 공에서 발동": "Triggers on low balls at the net",
  "네트 앞 장인": "Net Artist",
  "네트 앞 지배자": "Front-court Ruler",
  "네트 앞에서 살살 — 네트에 바짝 붙여 흘리기": "Soft at the net — brush it tight over the tape",
  "네트 앞에서 셔틀을 아래로 찍어 내리는 킬 샷": "A kill shot that stabs the shuttle down at the net",
  "네트 앞에선 살살 아래로 — 헤어핀과 푸시로 상대를 앞으로 끌어내세요.": "At the net, go soft and down — pull the opponent in with hairpins and pushes.",
  "네트 앞으로 밀어 넣는 속공": "Quick push into the front court",
  "네트 앞으로 살짝 떨어지는 공": "Soft drop just over the net",
  "네트 앞을 지배한다… 짧은 공을 조심해!": "Rules the front court… watch the short shots!",
  "네트 킬": "Net Kill",
  "네트에 바짝 붙여 흘리는 공": "Brushed tight along the net",
  "노을빛 두 색": "Sunset Duotone",
  "높게": "High",
  "높게 뜨면 반드시 내려친다": "Punishes every high lift",
  "높은 공에서 발동": "Triggers on high balls",
  "높은 타점에서 내려꽂는 강타": "Steep smash down from a high contact point",
  "높이": "Height",
  "높이 뜬 공을 아래로 쫙 — 빠르게 내려꽂기": "Sweep down on a high ball — fast steep smash",
  "높이 뜬 찬스 공을 아래로 쫙 ↓": "High chance ball: swipe ↓",
  "느린 공을 아무 방향으로 1번만 넘기면 돼요": "Just swipe any direction # time to return a slow ball",
  "능력치": "Stats",
  "닉네임": "Nickname",
  "닉네임 (최대 10자)": "Nickname (max # chars)",
  "닉네임 변경": "Change nickname",
  "닉네임 입력": "Enter nickname",
  "다른 캐릭터로 바꾸기": "Switch to the other character",
  "다시 시도": "Try again",
  "다시 시작": "Restart",
  "다시 하기": "Play again",
  "다음 교체 예정일": "Next replacement",
  "다음 보상 🏆100 +100G · 눌러서 트로피 로드 열기": "Next reward 🏆# +#G · Tap to open Trophy Road",
  "다음 보상까지 🏆 100": "Next reward in 🏆 #",
  "다음 🔑 열쇠 보상:": "Next 🔑 key reward:",
  "다크 오닉스": "Dark Onyx",
  "단 1세트": "Single set",
  "단식 11점": "Singles # pts",
  "닫기": "Close",
  "달빛": "Moonlight",
  "대각 벌림 +0.0m · 실수 -0%": "Diagonal +#m · errors -#%",
  "대각 벌림 +0.1m · 실수 -8%": "Diagonal +#m · errors -#%",
  "대각 서비스코트 아님": "Not the diagonal service court",
  "대각 컷 스매시": "Cross Cut Smash",
  "대기": "Waiting",
  "대기실": "Lobby Room",
  "더블히트": "Double hit",
  "데이터": "Data",
  "데이터 초기화": "Reset data",
  "데이터를 초기화했어요 — 처음부터 다시 시작!": "Data reset — starting over from scratch!",
  "도감 · 도장깨기": "Codex · Rivals",
  "도감 전체": "Codex total",
  "도전": "Battle",
  "도전 버튼": "Boss",   /* v1.29.24 — 로비 우측 ⚡ 퀵버튼 전용 짧은 영문(잘림 0): 🏆 Boss · 1/5 */
  "도전 · 도장깨기": "Challenges · Rivals",
  "도전 시작 · 싱글": "Start challenge · single",
  "돌풍": "Gust",
  "돌풍 라인": "Gust Line",
  "동네 체육관 새내기": "Local Gym Rookie",
  "두 사람 모두": "When both players",
  "뒤": "Rear",
  "뒤 깊게": "Deep back",
  "뒤 대각 살짝 내리면 크로스 드롭 · 앞 대각 = 크로스 헤어핀": "Rear diagonal soft down = cross drop · front diagonal = cross hairpin",
  "뒤(후위)에서 위로 길고 세게 — 상대 뒷코트 깊숙이": "Long and hard up from the rear — deep into the far back court",
  "뒤: ↑올리면 클리어 · ↓살짝 드롭 · ↓세게 스매시": "Rear: ↑clear · ↓soft drop · ↓hard smash",
  "뒤에 발동 · 1:1 대전에서도 상대에게 시전이 보여요": " and the opponent also sees the cast in #v# matches",
  "뒤에서 대각으로 살짝 내리면": "Soft down-diagonal from the rear",
  "뒤에서 대각으로 살짝 내리면 크로스 드롭! 코너를 흔들어 빈 곳을 만드세요.": "Soft down-diagonal from the rear is a cross drop! Shake the corners to open space.",
  "뒤에서 위로 살살 — 네트 앞에 살짝 떨어뜨리기": "Gently up from the rear — soft drop at the net",
  "드라이브": "Drive",
  "드라이브 엔진": "Drive Engine",
  "드라이브·푸시": "Drive/Push",
  "드래그로 360° 회전 · 톡 치면 스매시": "Drag to spin #° · tap to smash",
  "드롭": "Drop",
  "드롭·클리어로 랠리를 늘려 보세요": "Try drops and clears to extend rallies",
  "드롭·헤어핀": "Drop/Hairpin",
  "드롭·헤어핀 15득점": "Score # with drops or hairpins",
  "드롭·헤어핀·크로스로 점수 내기": "Score points with drops, hairpins and crosses",
  "드롭·헤어핀으로 앞쪽을 장악": "Owns the front court with drops and hairpins",
  "득점 직후·서브 대기·휴식 중 사용 · 기본 1종 + 희소 5종": "Use right after scoring, while waiting to serve, or at breaks · # basic + # rare",
  "등급 확률(%)": "Grade odds (%)",
  "따뜻한 모래빛": "Warm Sand",
  "땀 닦고 경례": "Wipe Sweat & Salute",
  "땀 닦고 경례 — 🔒 🔑 15 해금": "Wipe Sweat & Salute — 🔒 🔑 # to unlock",
  "또는 코드로 입장": "or join with a code",
  "라이벌": "Rivals",
  "라켓": "Racket",
  "라켓 기타": "Racket Guitar",
  "라켓 기타 — 🔒 🔑 15 해금": "Racket Guitar — 🔒 🔑 # to unlock",
  "라켓 랩": "Lab",
  "라켓 랩에서 스킨 바꾸기 ▸": "Change skins in Racket Lab ▸",
  "라켓 손": "Racket hand",
  "라켓 스킨": "Racket skins",
  "라켓 하늘로 던지기": "Racket Toss",
  "라켓 하늘로 던지기 — 🔒 🔑 30 해금": "Racket Toss — 🔒 🔑 # to unlock",
  "라켓에 불꽃이 붙어 다음 공격 타구(스매시·드라이브)가 초고속 불꽃 궤적과 폭발로 터집니다": "Flames cling to your racket, and your next attack shot (smash or drive) bursts with a blazing trail and explosion",
  "라켓을 기타처럼 안고 신나게 뜯어 봅니다": "Holds the racket like a guitar and strums happily",
  "라켓을 든 주먹을 불끈 쥐며 기세를 올립니다": "Clenches a racket fist and pumps up the mood",
  "라켓을 바닥에 내려놓고 양 주먹을 쥔 채 포효합니다": "Puts the racket down and roars with both fists clenched",
  "라켓을 하늘 높이 던졌다가 다시 받아내는 최종 자랑 세리머니": "The ultimate show-off: toss the racket high and catch it again",
  "랠리": "Rally",
  "랠리 중에 사용할 수 있어요": "Can be used during a rally",
  "랠리가 짧게 끝났어요!": "Rallies were short!",
  "랭크 시합 5승": "Win # ranked matches",
  "랭크 시합(자동 매칭·승급전) 5승": "Win # ranked matches (auto-match or promotion)",
  "랭크전": "Ranked",
  "레벨 1 · 경험치 0 / 154": "Level # · XP # / #",
  "레벨업! LV 2": "Level up! LV #",
  "레어": "Rare",
  "레어 · 에픽 스킨 해금": "Rare & Epic skins unlocked",
  "레어 상자": "Rare Chest",
  "레어 파츠 0 / 20 · 상자에서 획득": "Rare parts # / # · from chests",
  "레어 파츠 0/32 · 상자에서 획득": "Rare parts #/# · from chests",
  "레전드": "Legend",
  "레전드 상자": "Legend Chest",
  "레전드 상자 0.8% · 🔑 30": "Legend Chest #% · 🔑 #",
  "레전드 상자 1.5% · 🔑 25": "Legend Chest #% · 🔑 #",
  "레전드 파츠 1개": "# Legend part",
  "로비 빠른 메뉴": "Lobby quick menu",
  "로비 프로필 · VS 점수판 · 1:1 대전 상대 화면에 이 이름이 표시돼요.": "Shown on your lobby profile, the VS scoreboard and the opponent’s screen in #v#.",
  "로비 화면": "Lobby view",
  "로비 화면 선택": "Lobby view select",
  "로비로": "To Lobby",
  "로즈 글린트": "Rose Glint",
  "로즈 한 줄기": "Rose Streak",
  "롱 서브": "Long serve",
  "롱서비스라인 아웃": "Past the long service line",
  "를 누르면 3·2·1 후 시작합니다.": ", the match starts after #·#·#.",
  "를 받아요 (하루 1한도 · 자정 리셋).": " to claim (max # per day · resets at midnight).",
  "리그별 최대 1% 잭팟 드롭 — 4파츠 풀세트 100% 확정 (챌린저 · 프로 · 그랜드 마스터)": "Up to #% jackpot drop per league — guaranteed #-part full set (#%) (Challenger · Pro · Grand Master)",
  "리시브": "Receive",
  "리프트": "Lift",
  "리플레이": "Replay",
  "마그마 코어": "Magma Core",
  "마스터": "Master",
  "마스터 · 선수 · 레전드 상자": "Master · Pro · Legend Chests",
  "마스터 · 최고 단계": "Master · max tier",
  "마스터 단계": "Master tier",
  "마스터 상자": "Master Chest",
  "마스터 상자 + 🔑 +2 + 💰 500 G": "Master Chest + 🔑 +# + 💰 # G",
  "마스터 상자 해금": "Master Chest unlocked",
  "마스터·선수 상자 · 레전드 상자 등장": "Master·Pro Chests · Legend Chests appear",
  "만 사용할 수 있어요.": " can be used in a match.",
  "맑은 이슬": "Clear Dew",
  "망포 체육관 신입": "Mangpo Gym Rookie",
  "매월 1일(KST) 새 달력으로 자동 리셋": "Resets to a new calendar on the #st of each month (KST)",
  "매일 1회(한국 시간 자정 기준) 한 칸씩 수령 ·": "Claim # slot per day (KST midnight reset) ·",
  "매치 승리 순간 코트에서 3D로 재생 · 전설/히든급 희소": "Plays in 3D on court the moment you win · Legend/Hidden rarity",
  "매트 단색": "Matte solid",
  "매트 블랙": "Matte Black",
  "매트 코퍼": "Matte Copper",
  "먹구름 두 색": "Storm-cloud Duotone",
  "메뉴로": "Menu",
  "메탈릭 프레임 + 포인트 글린트": "Metallic frame + accent glint",
  "메탈릭·포인트": "Metallic · accent",
  "몰아치는 두 색": "Raging Duotone",
  "몸을 비틀어 반대 코트 대각으로 꽂는 컷 스매시": "A twisting cut smash that stabs into the opposite diagonal",
  "무료": "Free",
  "무릎 꿇고 두 팔 벌리기": "Kneel & Arms Wide",
  "무릎 꿇고 두 팔 벌리기 — 🔒 🔑 25 해금": "Kneel & Arms Wide — 🔒 🔑 # to unlock",
  "무릎을 꿇고 두 팔을 활짝 벌리며 환호합니다": "Drops to one knee and throws both arms wide in cheer",
  "물": "Water",
  "물 → 파도 → 해일": "Water → Wave → Tidal Wave",
  "물 마시며 씩 웃기": "Sip & Smirk",
  "물 마시며 씩 웃기 — 🔒 🔑 15 해금": "Sip & Smirk — 🔒 🔑 # to unlock",
  "물결 파문": "Ripple Wave",
  "물병을 한 모금 마시고 여유롭게 씩 웃어 보입니다": "Takes a sip of water and smirks",
  "미드코트": "Midcourt",
  "미보유": "Not owned",
  "미션 완료! +13 코인": "Mission complete! +# coins",
  "밀려오는 두 색": "Rolling Duotone",
  "바꾸면 자동 저장돼요": "Saved automatically when changed",
  "바닥 강타 미리보기": "Ground smash preview",
  "바닥에 라켓 놓고 포효": "Racket Down & Roar",
  "바닥에 라켓 놓고 포효 — 🔒 🔑 25 해금": "Racket Down & Roar — 🔒 🔑 # to unlock",
  "바디": "Body",
  "바람": "Wind",
  "바람 → 돌풍 → 천둥폭풍": "Wind → Gust → Thunderstorm",
  "바로 AI와 치기": "Play AI now",
  "바이올렛 크레스트": "Violet Crest",
  "반복 발사": "Repeat feed",
  "받을 혜택": "Rewards ready",
  "발밑에 바람이 솟아 이동 속도·가속이 크게 올라 코트를 빠르게 덮습니다": "Wind rises under your feet, sharply raising move speed and acceleration to cover the court fast",
  "발사 ▶": "Feed ▶",
  "방 만들기": "Create room",
  "방 코드": "Room code",
  "방 코드 5자리": "#-digit room code",
  "방 코드 하나면 바로 붙습니다 · 실시간": "One room code and you are in · Real-time",
  "버튼을 누르거나 위로 스와이프": "Tap a button or swipe up",
  "버튼을 누르면": "When pressed, it fires after the",
  "버튼을 누르면 새로고침 없이 화면 문구가 바로 바뀝니다.": "Tap a button and the text changes instantly, with no reload.",
  "버튼을 눌러 랠리 시작": "Tap the serve button to start the rally",
  "벚꽃 두 색": "Blossom Duotone",
  "별빛 왕관": "Starlight Crown",
  "보관함 입고": "Sent to inbox",
  "보기 ›": "View ›",
  "보너스 · 이속 +0% · 스매시 +0% · 체력 +0%": "Bonus · Speed +#% · Smash +#% · Stamina +#%",
  "보너스 없음": "No bonus",
  "보랏빛 낙뢰": "Violet Lightning",
  "보랏빛 방패": "Violet Shield",
  "보물상자 4칸": "Treasure chests, # slots",
  "보상 🔑 +1 · 레어 상자 +1": "Reward 🔑 +# · Rare Chest +#",
  "보상 🔑 +1 · 🥉 챌린저 박스 +1 · 칭호 승급 배지": "Reward 🔑 +# · 🥉 Challenger Box +# · Promotion badge title",
  "보상 🔑 +2 · 에픽 상자 +1 · 🥈 프로 박스 +1": "Reward 🔑 +# · Epic Chest +# · 🥈 Pro Box +#",
  "보상 🔑 +3 · 레전드 상자 +1 · 칭호 코트 지배자": "Reward 🔑 +# · Legend Chest +# · Court Ruler title",
  "보상은 100~5,000 구간마다 한 번만 받을 수 있어요 · 트로피 상한 5,000 (최대) · 스킨은 상자에서 획득 · 프리미엄 박스는 상점 비매품": "Each #~# bracket pays once · trophy cap # (max) · skins come from chests · premium boxes are not sold in the shop",
  "보상이 바로 지급됐어요 — ✨ 스킨 파편으로 첫 파편 합성도 바로 해 보고, 🔑 열쇠로 상자를 열어 파츠를 받아 봐요!": "Rewards are already in — try your first evolution with ✨ Skin Shards, and open a chest with a 🔑 key to get parts!",
  "보유": "Owned",
  "보유 0": "Owned #",
  "보유 골드": "Gold owned",
  "보유 스킨": "Skins owned",
  "보유 열쇠": "Keys owned",
  "보유 열쇠 · 눌러서 열쇠 획득 방법 보기": "Keys owned · tap to see how to get keys",
  "보유 조각": "Shards owned",
  "보유 중": "Owned",
  "보유 중인 스킨": "Skins owned",
  "보유 파츠": "Owned parts",
  "보유 🔑 0": "Owned 🔑 #",
  "보유·미보유 파츠 균등 추첨(중복 허용 · 중복은 ✨ 스킨 파편+골드로 전환) · 상자 자체 등급의 스킨 등급 표만 사용 →": "Owned and unowned parts drawn evenly (dupes allowed · dupes convert to ✨ Skin Shards + gold) · only the chest’s own grade table is used →",
  "보통": "Normal",
  "부드러운 아이보리": "Soft Ivory",
  "부분 발광·무늬": "Soft glow · pattern",
  "불": "Fire",
  "불 → 화염 → 용암": "Fire → Flame → Lava",
  "불꽃 기둥": "Flame Pillar",
  "불꽃 투톤 라인": "Flame Duotone Line",
  "불꽃스매시": "Flame Smash",
  "불사조": "Phoenix",
  "불씨": "Ember",
  "뷰어 닫기": "Close viewer",
  "브론즈": "Bronze",
  "블랙": "Black",
  "블레이즈 레드": "Blaze Red",
  "블리자드": "Blizzard",
  "비슷한 트로피의 상대를 찾으면 바로 1:1 대전이 시작됩니다": "When a similar-trophy opponent is found, the #v# starts right away",
  "빈 곳만 정확히 찌른다": "Snipes only the open spots",
  "빈 곳을 정확히 찌르는 완성형 — 실력이 받쳐줘야 합니다": "A complete player who snipes the open spots — needs real skill",
  "빈 칸": "Empty slot",
  "빈 칸 — 시합에서 이기면 상자가 나와요": "Empty slot — win a match to get a chest",
  "빙하": "Glacier",
  "빛": "Light",
  "빛 → 여명 → 오로라": "Light → Dawn → Aurora",
  "빠르게": "Fast",
  "빠름 · 기본": "Fast · Default",
  "사용 중": "In use",
  "사이드라인 아웃": "Out on the sideline",
  "사이클론": "Cyclone",
  "산들바람": "Breeze",
  "살짝": "Soft",
  "상대 감정표현 차단": "Block opponent emotes",
  "상대 기권": "Opponent forfeited",
  "상대 라켓": "Opponent racket",
  "상대 서브를 기다리는 중…": "Waiting for the opponent’s serve…",
  "상대 스타일": "Opponent style",
  "상대 이동·반응과 셔틀콕 비행을 0.35배 슬로우 모션으로 늦춥니다 (내 이동은 정상)": "Slows the opponent, their reactions and the shuttle flight to #× slow motion (your movement is normal)",
  "상대 입장을 기다립니다": "Waiting for an opponent",
  "상대 타이밍을 뺏는다": "Steals the opponent’s timing",
  "상대 트로피": "Opponent trophies",
  "상대를 찾는 중…": "Finding an opponent…",
  "상대와 닉네임이 같아 준비할 수 없어요 · 닉네임을 바꿔 주세요": "Nickname matches the opponent, so you cannot ready up · please change it",
  "상세 닫기 ▴": "Hide details ▴",
  "상세 보기 ▾": "Details ▾",
  "상수에서 실시간 생성": "Generated live from constants",
  "상위 3등급 상자 · 열쇠로 바로 열기": "Top # chests · open instantly with keys",
  "상자": "Chest",
  "상자 2.5% · 🔑 15": "Chest #% · 🔑 #",
  "상자 6종 · 해금 시간 · 🔑 열쇠 · 스킨 등급 확률(%)": "# chest types · unlock times · 🔑 keys · skin grade odds (%)",
  "상자 6종 · 해금 시간 · 🔑 열쇠 · 스킨 등장 확률 · 등급별 스킨 확률(%) —": "# chest types · unlock times · 🔑 keys · skin appearance odds · skin grade odds (%) —",
  "상자 · 확인": "Chest · Confirm",
  "상자 개봉": "Opening chests",
  "상자 슬롯 가득 참": "Chest slots full",
  "상자 슬롯 지급": "Goes to a chest slot",
  "상자 없음": "No chest",
  "상자 열기": "Open chest",
  "상자 잠금 해제 완료! 탭해서 열어요": "Chest unlocked! Tap to open",
  "상자 칸이 가득 찼어요 — 하나 열고 받아요": "Chest slots are full — open one first",
  "상자 확률표": "Chest Odds",
  "상자를 먼저 열어 주세요 (4/4)": "Open a chest first (#/#)",
  "상자마다 필요한 🔑 열쇠가 달라요 — 일반 1 · 레어 1 · 에픽 2 · 마스터 3 · 선수 5 · 레전드 8개. 열쇠를 꽂으면 잠금 시간을 기다리지 않고 바로 열립니다 ·": "Each chest needs different 🔑 keys — Common # · Rare # · Epic # · Master # · Pro # · Legend #. Slot a key to open it right away without waiting for the timer ·",
  "상자에서": "from chests",
  "상자에서 골드·스킬 조각·라켓 스킨 파츠가 나와요 (스킨 미등장 시 골드 +50%)": "Chests give gold, skill shards and racket skin parts (no skin: +#% gold)",
  "상자에서만": "only from chests",
  "상점": "Shop",
  "샤프트": "Shaft",
  "샷 정확도": "Shot accuracy",
  "서리": "Frost",
  "서리 낀 실버": "Frosted Silver",
  "서리 오라": "Frost Aura",
  "서리꽃": "Frost Flower",
  "서버 연결 중…": "Connecting to server…",
  "서브": "Serve",
  "서브 높이(1.15m) 폴트": "Serve height (#m) fault",
  "서브 버튼을 누르세요": "Tap the serve button",
  "서브 버튼을 눌러 랠리 시작": "Tap the serve button to start the rally",
  "서브 성공!": "Serve in!",
  "서브 위치 폴트": "Serve position fault",
  "서브 폴트": "Serve fault",
  "서브 후 3구 이내에 마무리하면 상대가 리듬을 잡기 전에 점수를 가져옵니다.": "Finish within # shots of the serve to take the point before the opponent finds rhythm.",
  "선명": "Sharp",
  "선셋 루프탑 — 잠김, 열쇠 10개로 해금": "Sunset Rooftop — locked, unlock with # keys",
  "선셋 피치": "Sunset Peach",
  "선수": "Pro",
  "선수 · 레전드 상자": "Pro · Legend Chests",
  "선수 · 레전드 상자 해금": "Pro & Legend Chests unlocked",
  "선수 상자": "Pro Chest",
  "선수·레전드 상자 중심": "Mainly Pro·Legend Chests",
  "성에": "Frost",
  "성에 샤프트": "Frost Shaft",
  "성장 & 보상 루프": "Growth & Reward Loop",
  "세게": "Hard",
  "세기는 스와이프 속도 — 천천히/짧게는 살살, 길고 빠르게는 세게!": "Power comes from swipe speed — slow/short is soft, long and fast is hard!",
  "세이지 민트": "Sage Mint",
  "세이지 민트 샤프트": "Sage Mint Shaft",
  "세트 종료": "Set over",
  "셀레스티얼 크라운": "Celestial Crown",
  "셔틀콕이 높이 떴을 땐 위로 힘껏 쓸어 점프 스매시를 노려 보세요!": "When the shuttle pops up high, swipe up hard and go for a jump smash!",
  "소리": "Sound",
  "속공": "Fast attack",
  "속성 진화 5선 · 등급 안내": "Element evolution # tiers · grade guide",
  "손목 스냅으로 빈 코트에 꽂는 빠른 플랫 드라이브": "A quick flat drive snapped into the open court",
  "손목 트위스트 미리보기": "Wrist twist preview",
  "솔솔 산들바람": "Gentle Breeze",
  "숏 서브": "Short serve",
  "숏 서브는 네트 앞 · 롱 서브는 뒤 깊게": "Short serve to the net · long serve deep",
  "숏서비스라인 미달": "Short of the short service line",
  "수비": "Defense",
  "수비 자세는 무릎을 굽히고 라켓을 낮게 — 상대 스매시도 천천히 받아낼 수 있어요.": "Defend with bent knees and a low racket — even hard smashes come back calmly.",
  "스매시": "Smash",
  "스매시 203 km/h": "Smash # km/h",
  "스매시 50회": "Smash ×#",
  "스매시 비율이 압도적인 공격 성향": "An attacking style with an overwhelming share of smashes",
  "스매시 자세로 속인 뒤 살짝 떨어뜨리는 페이크": "Fakes a smash pose, then softly drops the shuttle",
  "스매시 타격 미리보기": "Smash hit preview",
  "스매시 헌터": "Smash Hunter",
  "스매시·공죽이기": "Smash/Net Kill",
  "스매시·드롭이 섞인 실전 템포 — 수비 자세와 리커버리까지": "Real match tempo with smashes and drops — defense stance and recovery too",
  "스매시로 3점 뽑기": "Score # points with smashes",
  "스와이프 구질": "Swipe shots",
  "스윙 잔상": "Swing trail",
  "스카이 클라우드": "Sky Cloud",
  "스킨": "Skins",
  "스킨 0": "Skins #",
  "스킨 100%": "Skins #%",
  "스킨 100% 확정 등장!": "Skins #% guaranteed!",
  "스킨 40%": "Skins #%",
  "스킨 60%": "Skins #%",
  "스킨 80%": "Skins #%",
  "스킨 등급 필터": "Skin grade filter",
  "스킨 등장 100%": "Skins #%",
  "스킨 미등장 20% → 골드 +50%": "No skin #% → gold +#%",
  "스킨 미등장 40% → 골드 +50%": "No skin #% → gold +#%",
  "스킨 미등장 60% → 골드 +50%": "No skin #% → gold +#%",
  "스킨 미등장 시 골드 +50% · 중복 파츠는 ✨ 스킨 파편 + 소량 골드로 전환": "No skin: +#% gold · duplicate parts convert to ✨ Skin Shards + a little gold",
  "스킨 보너스": "Skin bonus",
  "스킨 파편": "Skin Shard",
  "스킬": "Skill",
  "스킬 슬롯 — 스킬 탭으로 이동": "Skill slot — go to Skill tab",
  "스킬 조각": "Skill Shard",
  "스킬 조각 +2장": "Skill Shards +#",
  "스킬 카드": "Skill Card",
  "스킬 카드 관리 ▸": "Manage skill cards ▸",
  "스탯 초기화": "Reset stats",
  "스탯을 되돌렸어요 (+120 코인)": "Stats refunded (+# coins)",
  "스텐실": "Stencil",
  "스프링 블로섬 — 잠김, 열쇠 10개로 해금": "Spring Blossom — locked, unlock with # keys",
  "스피드": "Speed",
  "슬라이딩 거리 +0% · 유지 +0%": "Slide distance +#% · hold +#%",
  "슬라이딩 거리 +7% · 유지 +6%": "Slide distance +#% · hold +#%",
  "슬라이딩 리치": "Slide Reach",
  "슬라이딩 수비 리치": "Slide Reach",
  "슬레이트 스톰": "Slate Storm",
  "승": "W",
  "승급 배지": "Promotion Badge",
  "승급! ": "Promoted! ",
  "승급전은 시합 포인트 100점에서 열려요 (60/100)": "Promotion opens at # match points (#/#)",
  "승리 세리머니 · 탭하면 결과 보기": "Victory celebration · tap for results",
  "승리하면 상자를 받아요": "Win a match to get a chest",
  "시간정지": "Time Stop",
  "시그니처 기술": "Signature skill",
  "시우": "Siwoo",
  "시우 3D": "Siwoo #D",
  "시우 3D · 내 라켓 연동": "Siwoo #D · uses my racket",
  "시우 3D 캐릭터": "Siwoo #D character",
  "시우 3D 캐릭터 — 사용 중": "Siwoo #D character — in use",
  "시우 3D 캐릭터 미리보기 — 드래그로 360도 회전 · 탭하면 톡! 반응": "Siwoo #D preview — drag to spin #° · tap for a reaction",
  "시우 3D 캐릭터를 쓰는 중 — 라켓·포즈·표정 자동 연동": "Using Siwoo #D — racket, poses and face follow automatically",
  "시우 ↔ 하린 — 상대 AI 는 크림슨/블랙 라이벌로 나와요": "Siwoo ↔ Harin — the AI opponent shows up as a crimson/black rival",
  "시우 톡! 반응": "Siwoo reaction",
  "시우·하린 + 톡!": "Siwoo·Harin + reactions",
  "시작!": "Start!",
  "시전 0.45초 · 쿨 12.0초 · Lv.1 해금": "Cast #s · CD #s · Unlock Lv.#",
  "시전 0.45초 · 쿨 12.0초 →": "Cast #s · CD #s →",
  "시전 0.50초 · 쿨 15.0초": "Cast #s · CD #s",
  "시전 0.50초 · 쿨 15.0초 · Lv.16 해금": "Cast #s · CD #s · Unlock Lv.#",
  "시전 0.50초 · 쿨 16.0초": "Cast #s · CD #s",
  "시전 0.50초 · 쿨 16.0초 · Lv.30 해금": "Cast #s · CD #s · Unlock Lv.#",
  "시전 0.55초 · 쿨 20.0초": "Cast #s · CD #s",
  "시전 0.55초 · 쿨 20.0초 · Lv.44 해금": "Cast #s · CD #s · Unlock Lv.#",
  "시전 시간": "cast time",
  "시점 전환": "Switch view",
  "시합": "Match",
  "시합 2승": "Win # matches",
  "시합 방식": "Match type",
  "시합 승리": "Match wins",
  "시합 승리로 상자 획득": "Win matches to get chests",
  "시합 승리로 획득 · 탭해서 열기": "Earned by winning · tap to open",
  "시합 시작 · D조 매치": "Start Match · League D",
  "시합 시작!": "Match start!",
  "시합 패배": "Match lost",
  "시합 포기하고 메뉴로": "Give up and go to menu",
  "시합 화면으로": "Back to match screen",
  "시합에서 이기면 골드와 상자를 받아요 · 상자를 열면 골드·스킬 조각·스킨 파츠가 나와요": "Win a match for gold and a chest · chests give gold, skill shards and skin parts",
  /* v1.29.27 — 🌌 다크 아레나 코트(무료) */
  "다크 아레나": "Dark Arena",
  "🌌 다크 아레나": "🌌 Dark Arena",
  "다크": "Dark",
  "무료": "Free",
  "어두운 대회장에 핀조명이 꽂히는 블루·그린 투톤 코트 — LED 보드에 선명한 라인": "A blue-green two-tone court under arena pinspot lighting — crisp lines and LED boards",
  "🌌 다크 아레나로 바꿨어요": "Switched to 🌌 Dark Arena",
  "다크 아레나 코트를 쓰고 있어요": "You are using the Dark Arena court",
  "다크 아레나 — 사용 중": "Dark Arena — in use",
  "실내 체육관 — 사용 중": "Indoor Gym — in use",
  "실버": "Silver",
  "실버 프로스트": "Silver Frost",
  "실시간": "Real-time",
  "실유저 온라인 매칭 탐색 중…": "Searching for a real online player…",
  "실전": "Match play",
  "실전 튜토리얼 시작": "Start practical tutorial",
  "중복으로 받은 파편을 모아 윗등급 새 파츠로 합성해요! 실패해도 기존 라켓은 안 사라지고, 다음 성공 확률이 올라가요.": "Merge duplicate shards into a new part of the next grade! Even if it fails, your gear stays — and the next success chance goes up.",
  "심연의 왕관": "Crown of the Abyss",
  "심플 단색·매트 — 이펙트·장식 없음": "Simple matte solid — no effects or extras",
  "심해의 물결": "Deep Sea Wave",
  "싱글 경기에서 스매시·점프 스매시·점프 컷 성공 누적": "Accumulate smashes, jump smashes and jump cuts in single matches",
  "싱글 경기에서 오늘의 도전 3개를 모두 깨면 🔑 열쇠 1개!": "Clear all # daily challenges in single matches for 🔑 Key +#!",
  "썬더 골드": "Thunder Gold",
  "썬더 골드 거트": "Thunder Gold String",
  "아래 조는 친선 도전(트로피 변동 0 · 승리 시 🪙 소량) · 지금 내 조는 랭크전 · 위 조는 승급 도전으로 열려요": "Lower leagues are friendly challenges (no trophy change · a little 🪙 on a win) · your league is ranked · higher leagues open as promotion challenges",
  "아래로 강하게 스와이프": "Swipe down hard",
  "아이보리 펄": "Ivory Pearl",
  "아직 모은 파츠가 없어요 — 상자에서 파츠를 획득해 보세요! (0 / 172피스)": "No parts collected yet — open chests to get parts! (# / # pieces)",
  "아직 인생 스매시 기록이 없어요": "No best-smash record yet",
  "아쿠아 리프": "Aqua Ripple",
  "앞": "Front",
  "앞: ↑살짝 헤어핀 · ↑세게 언더 · ↓푸시": "Front: ↑soft hairpin · ↑hard under · ↓push",
  "앞·가운데에서 위로 세게 — 높게 띄우는 수비 리프트": "Hard up from the front or mid — high defensive lift",
  "앞코트에서 헤어핀·푸시로 발을 묶는 네트플레이어 — 초보도 2~3판이면 넘을 수 있어요": "A net player who ties up your feet with hairpins and pushes — rookies can pass in #–# tries",
  "액티브 스킬": "Active skill",
  "어느 높이에서나 발동": "Triggers at any height",
  "어둠 스파크": "Shadow Spark",
  "언더": "Under",
  "언어 / Language": "🌐 Language",
  "언어 선택": "Language select",
  "얼음": "Ice",
  "얼음 → 서리 → 빙하": "Ice → Frost → Glacier",
  "업그레이드": "Upgrade",
  "없음": "None",
  "에만 써요": " only",
  "에메랄드 깃털": "Emerald Feathers",
  "에메랄드 윙": "Emerald Wing",
  "에픽": "Epic",
  "에픽 · 마스터 상자 · 스킨 해금": "Epic · Master Chests · skins unlocked",
  "에픽 상자": "Epic Chest",
  "에픽 상자 + 🔑 +1": "Epic Chest + 🔑 +#",
  "에픽 상자 + 💰 300 G": "Epic Chest + 💰 # G",
  "에픽 상자 해금": "Epic Chest unlocked",
  "에픽 이상": "Epic or higher",
  "에픽 파츠 0 / 20 · 상자에서 획득": "Epic parts # / # · from chests",
  "에픽 파츠 0/20 · 상자에서 획득": "Epic parts #/# · from chests",
  "여명": "Dawn",
  "여명 라인": "Dawn Line",
  "연속 성공할수록 발사 속도가 빨라지고 코인 배수가 올라갑니다 · 목숨 3개를 모두 잃으면 훈련이 끝납니다": "The more you hit in a row, the faster it feeds and the higher the coin multiplier · lose all # lives and training ends",
  "연승": "Streak",
  "연승 0": "Streak #",
  "연승 0 · 15연승까지 15승 · 눌러서 열쇠 보기": "Streak # · #-win streak · # more to go · tap for keys",
  "연승 보너스": "Streak bonus",
  "연승과 무범실 랠리를 이어 가면 보너스 코인이 쏠쏠하게 쌓여요!": "Keep win streaks and error-free rallies going for handy bonus coins!",
  "연승할수록 열쇠가 쌓여 상자를 더 빨리 열어요": "Longer streaks stack keys to open chests faster",
  "열 수 있는 상자": "Chests ready to open",
  "열쇠": "Keys",
  "열쇠 0": "Keys #",
  "열쇠 획득 방법": "How to get keys",
  "열쇠·골드는 이렇게 모아요": "How to earn keys and gold",
  "열쇠는 골드로 살 수 없고 플레이 보상으로만 얻어요": "Keys cannot be bought with gold — earn them from play",
  "열쇠는 플레이 보상으로 모아요": "Keys come from playing",
  "열쇠로 바로 열기": "Open instantly with a key",
  "영구 해금": "Permanent unlock",
  "오늘 발사기 보상 상한 도달 (500G · 200 EXP)": "Daily feeder reward cap reached (#G · # EXP)",
  "오늘 출석 보상은 이미 받았어요 — 내일 이어서!": "Today’s attendance reward is already claimed — back tomorrow!",
  "오늘의 도전 3개": "# daily challenges",
  "오늘의 랠리 미션 3개 — 싱글 경기에서 누적 달성하면 자동 완료! 3개를 모두 깨면": "# daily rally missions — cleared automatically as you play single matches! Clear all # and",
  "오늘의 미션": "Daily missions",
  "오늘의 보상 · 열쇠 1개": "Today's reward · Key +#",
  "오늘의 상점": "Today's Shop",
  "오늘의 승리": "Win today",
  "오늘의 실전 전술 도전": "Today's Tactics Challenge",
  "오늘의 열쇠 보상은 이미 받았어요": "Today’s key reward is already claimed",
  "오늘의 전술 도전 0/3 · 눌러서 도전 보기": "Today's tactics #/# · tap to view",
  "오늘의 전술 도전 0/3 · 눌러서 전술 미션 보기": "Today's tactics #/# · tap to view",
  "오늘의 전술 도전 3/3 을 모두 완료하면 매일 🔑 열쇠 +1": "Clear all #/# daily tactics challenges for 🔑 Key +# every day",
  "오라": "Aura",
  "오로라": "Aurora",
  "오로라 커튼": "Aurora Curtain",
  "오른손": "Right hand",
  "오프라인 상태예요.\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요": "You are offline.\nSingles, rival challenges and training still work",
  "오프라인 상태예요.\\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요": "You are offline. Singles, rival challenges and training still work",
  "온보딩을 건너뛰면 첫 튜토리얼부터 시작합니다": "Skipping onboarding starts the first tutorial",
  "올라운더": "All-rounder",
  "올라운드 에이스": "All-round Ace",
  "올라운드 지휘관": "All-round Commander",
  "올리면": "Lift",
  "와": " and ",
  "완료": "Done",
  "왼쪽 조이스틱 = 이동 · 화면 아무 데나 스와이프 = 스윙": "Left stick = move · swipe anywhere on screen = swing",
  "왼쪽 조이스틱을 밀어 빛나는 원으로 — 이동이 풋워크의 시작!": "Push the left stick toward the glowing ring — footwork starts with movement!",
  "용암": "Lava",
  "웜 샌드": "Warm Sand",
  "위닝샷": "Winning shot",
  "위로 툭 ↑ — 한 번 그으면 서브 완성": "A light flick up ↑ — one swipe completes the serve",
  "위로 툭! 다시": "Flick up! Again",
  "은은한 민트": "Soft Mint",
  "은은한 발광 오라 + 무늬·참": "Soft glowing aura + pattern & charm",
  "은은한 불씨": "Soft Ember",
  "을 모아 레벨업 · 경기 중에는": " to level up · in a match",
  "이 게임의 마지막 관문": "The last gate of this game",
  "이 그 공만 반복 발사합니다 · 연속 성공할수록 빨라지고 성공할 때마다": " fires that shot again and again · the more you land in a row the faster it gets, and every success adds",
  "이 쌓입니다 (목숨 3)": " (3 lives)",
  "이동": "Move",
  "이동 & 기본 조작": "Move & Basics",
  "이동 · 조이스틱": "Move · Joystick",
  "이동 성공!": "Move cleared!",
  "이동·서브·리시브·스매시 4단계": "Move · serve · receive · smash: # steps",
  "이동속도 ×1.35 · 3.5초": "Move speed ×# · #s",
  "이동속도 ×1.40 · 3.9초": "Move speed ×# · #s",
  "이마의 땀을 닦고 씩씩하게 경례합니다": "Wipes the forehead and gives a brisk salute",
  "이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요": "Another chest is already opening! Finish it first or open with a key",
  "이미 받은 출석 보상이에요": "That attendance reward is already claimed",
  "이미 보유 중인 파츠예요": "You already own that part",
  "이미 최고 급수예요 — 체전급": "You are already at the top rank — Championship",
  "이미지 저장": "Save image",
  "이슬방울": "Dewdrop",
  "이제 스매시를 내리치면 피버 점프 스매시!": "Now swipe down hard for a Fever jump smash!",
  "인생 스매시": "Best Smash",
  "인증": "Verify",
  "일반": "Common",
  "일반 1등급": "Common Grade #",
  "일반 · 고급 · 레어 스킨": "Common · Fine · Rare skins",
  "일반 · 레어 상자": "Common · Rare Chests",
  "일반 상자": "Common Chest",
  "일반 상자 → 에픽 0% · 레전드 0% · 히든 0% (일반 75% · 고급 25%)": "Common Chest → Epic #% · Legend #% · Hidden #% (Common #% · Fine #%)",
  "일반 상자에서 에픽/레전드/히든 = 0%": "In a Common Chest Epic/Legend/Hidden = #%",
  "일반 파츠 0 / 20 · 상자에서 획득": "Common parts # / # · from chests",
  "일반 파츠 0/52 · 상자에서 획득": "Common parts #/# · from chests",
  "일반 파츠 1개": "# Common part",
  "일시정지": "Paused",
  "임팩트": "Impact",
  "입장": "Join",
  "입장료를 돌려받고 완주 보너스까지 받았습니다": "Your entry fee is refunded plus a completion bonus",
  "자강조": "Elite",
  "자동 수비 3.0초 · 강스매시·구석 공 커버": "Auto-defense #s · covers hard smashes and corner shots",
  "작은 트로피를 꺼내 반짝반짝 닦아 봅니다": "Pulls out a small trophy and polishes it",
  "잠김": "Locked",
  "잠시 후 다시 시도해 주세요.": "Please try again in a moment.",
  "잠시만 기다려 주세요 · 화면이 그대로면 다시 시작을 눌러 주세요": "Please wait a moment · if the screen stays blank tap Restart",
  "장력(lbs)": "Tension (lbs)",
  "장착": "Equip",
  "장착 슬롯": "Equip slot",
  "장착 중": "Equipped",
  "장착 중인 라켓 3D": "Equipped racket #D",
  "장착 중인 라켓을 크게 3D로 보기": "View the equipped racket big in #D",
  "장착중": "Equipped",
  "장착하기": "Equip",
  "장착한 1개": "# equipped skill",
  "재도전": "Retry",
  "재사용 대기 ": "Cooldown ",
  "재사용 대기 5": "Cooldown #",
  "잭팟 합계 1.0%": "Jackpot total #%",
  "저장": "Save",
  "적용": "Apply",
  "전설 스킨 해금": "Legend skins unlocked",
  "전설 스킨 해금 · 선수·레전드 상자 소량": "Legend skins unlocked · small chance of Pro·Legend Chests",
  "전설 챔피언": "Legend Champion",
  "전설 파츠 0 / 20 · 상자에서 획득": "Legend parts # / # · from chests",
  "전설 파츠 0/8 · 상자에서 획득": "Legend parts #/# · from chests",
  "전술": "Tactics",
  "전술 미션": "Tactics missions",
  "전용 오라 + 참·스텐실 풀 세트": "Dedicated aura + full charm & stencil set",
  "전위 스페셜리스트": "Front-court Specialist",
  "전적 0승 0패 · 최장 랠리 0타": "Record #W #L · best rally #",
  "전체": "All",
  "전후위 올라운더": "Front-Back All-rounder",
  "절대영도 눈보라": "Absolute-zero Blizzard",
  "점수판": "Scoreboard",
  "점프": "Jump",
  "점프 (Space)": "Jump (Space)",
  "점프 · 질풍스텝": "Jump · Gale Step",
  "점프 버튼으로 공중 스매시 · 질풍스텝 스킬로 순간 가속": "Use the jump button for air smashes · Gale Step skill for a burst of speed",
  "점프 스매시": "Jump Smash",
  "점프 스매시 강화": "Jump Smash Boost",
  "점프!": "Jump!",
  "접기": "Hide",
  "정말 종료할까요?": "Really quit?",
  "정말 처음부터 다시 시작할까요?": "Really start over from scratch?",
  "정타율": "Clean hit rate",
  "조": "League",
  "조 승급 & 보스전": "League Promotion & Boss Fights",
  "조각 부족": "Not enough shards",
  "조각과 코인으로 스킬을 키워요": "Level up skills with shards and coins",
  "조금이라도 높게 뜨면 스매시·드라이브로 내리칩니다": "Punishes any high lift with smashes and drives",
  "조별 승리 상자 등장 확률(%)": "Win chest drop odds by league (%)",
  "조작 방향을 고치고 난이도를 초보로 맞춰 뒀어요": "Fixed the control direction and set difficulty to Rookie",
  "조작·구질 5종·성장 루프·보스전 한눈에": "Controls · 5 shots · growth loop · bosses at a glance",
  "좌우로 흔드는 랠리 — 풋워크로 자리를 잡고 각도 있게 되돌립니다": "Side-to-side rallies — settle your feet and return with angles",
  "주 메뉴": "Main menu",
  "주기": "Cycle",
  "주먹 불끈": "Fist Pump",
  "주먹 불끈 — ✓ 장착 중": "Fist Pump — ✓ equipped",
  "준비 완료": "Ready",
  "준비 완료!": "Ready!",
  "준비 전": "Not ready",
  "준비…": "Ready…",
  "중 ↓ = 점프 스매시 · 네트 앞에서는 공죽이기": "Mid ↓ = jump smash · Net Kill at the net",
  "중복 전환 ✨+1 · 🪙+6": "Dupe → ✨+# · 🪙+#",
  "중복 전환 ✨+10 · 🪙+35": "Dupe → ✨+# · 🪙+#",
  "중복 전환 ✨+2 · 🪙+12": "Dupe → ✨+# · 🪙+#",
  "중복 전환 ✨+25 · 🪙+60": "Dupe → ✨+# · 🪙+#",
  "중복 전환 ✨+4 · 🪙+20": "Dupe → ✨+# · 🪙+#",
  "중복 전환 ✨+50 · 🪙+120": "Dupe → ✨+# · 🪙+#",
  "중복 파츠 → ✨ 스킨 파편 · 보유 파츠는 절대 사라지지 않아요": "Duplicate parts → ✨ Skin Shards · owned parts never disappear",
  "중복 파츠는 ✨ 스킨 파편으로 · 실패해도 보유 파츠는": "Duplicates become ✨ Skin Shards · a failed try never costs owned parts",
  "중수 코스": "Intermediate course",
  "지금 내 라켓": "Current racket",
  "지금 여기": "You are here",
  "지금 조합한 라켓을 3D로 보기": "View your current racket in #D",
  "지금 코트에서: 오라 3겹 · 스윙 잔상 +20% · 임팩트 +10% — 진화하면 바로 이어집니다.": "On court now: aura # layers · swing trail +#% · impact +#% — evolving carries it straight over.",
  "지금이 바로! 성장의 기회! 다양한 아이템을 만나보세요!": "Right now! A chance to grow! Check out all the items!",
  "지치지 않는 수비수": "Tireless Defender",
  "S조 최강의 최종 관문 — 반응속도·빈 공간 공략·심리전을 모두 쏟아부어야 합니다": "The ultimate League S gate — you need reflexes, open-space attacks and mind games all at once",
  "진행 0/3 (게이지 0%)": "Progress #/# (gauge #%)",
  "진행 중": "In progress",
  "진화": "Evolve",
  "진화 후": "After evolve",
  "질풍스텝": "Gale Step",
  "질풍스텝 조각 ×2": "Gale Step shard ×#",
  "질풍스텝 조각 ×4": "Gale Step shard ×#",
  "짙은 네이비 매트": "Deep Navy Matte",
  "짧은 헤어핀·푸시로 앞쪽을 흔들고 달려듭니다": "Shakes the front with short hairpins and pushes and rushes in",
  "차가운 강철빛": "Cold Steel",
  "착용 중 ·": "In use ·",
  "착지 0.0m": "Landing #m",
  "찬스!": "Chance!",
  "찬스존": "Chance zone",
  "참": "Charm",
  "창가의 성에": "Window Frost",
  "챌린저 박스": "Challenger Box",
  "챌린저 박스 0.6%": "Challenger Box #%",
  "챔피언 골드": "Champion Gold",
  "처음부터 다시 — 진행·스킨·열쇠 모두 지워요": "Start over — wipes progress, skins and keys",
  "천둥폭풍": "Thunderstorm",
  "철벽 리시버": "Ironwall Receiver",
  "철벽 수비수": "Ironwall Defender",
  "철벽 수비형": "Ironwall Defender",
  "철벽수비": "Ironwall",
  "첫 랠리 — 화면을 스와이프해 받아치세요!": "First rally — swipe the screen to hit it back!",
  "첫 시작 가이드": "First-time guide",
  "첫 튜토리얼 완료 — 이제 자유롭게 시합할 수 있어요!": "First tutorial done — you can now play freely!",
  "첫 튜토리얼은 건너뛸 수 없어요 — 거의 다 왔어요!": "The first tutorial can’t be skipped — almost there!",
  "첫 튜토리얼은 건너뛸 수 없어요 — 금방 끝나요!": "The first tutorial can’t be skipped — it’s quick!",
  "체력": "Stamina",
  "체력 부족": "Out of stamina",
  "체력이 회복됩니다": "Stamina recovers",
  "체리 블라썸": "Cherry Blossom",
  "체육관": "Gym",
  "체육관 코트에서 11점 단식. 앞·가운데·뒤 구역과 스와이프 방향으로 9가지 구질이 갈립니다.": "11-point singles on an indoor court. Front, mid and rear zones plus swipe direction give nine different shots.",
  "체전급": "Championship",
  "체전급 · 최종": "Championship · Final",
  "체전급 · 최종 · 이 게임의 마지막 관문": "Championship · Final · The last gate of the game",
  "체전급 챔피언": "Championship Champion",
  "초": "s",
  "초기화": "Reset",
  "초대 링크 복사": "Copy invite link",
  "초대 링크를 복사했어요": "Invite link copied",
  "초보 코스": "Rookie course",
  "초보 코스 · 30타": "Rookie course · # hits",
  "최고": "Max",
  "최고 급수": "Top rank",
  "최고 레벨 LV 100 달성! 🔑 10개 + 🎁 레전드 상자 보상을 모두 받았어요": "Max level LV # reached! All 🔑 # and 🎁 Legend Chest rewards claimed",
  "최고 레벨 달성 · 🔑 열쇠 보상 완료": "Max level reached · 🔑 key rewards complete",
  "최고 시속": "Top speed",
  "최고 콤보": "Best combo",
  "최상위": "Top tier",
  "최장 랠리": "Best rally",
  "최종 황금 칭호": "Final golden title",
  "출석": "Check-in",
  "출석 · 전술 미션": "Attendance · Tactics",
  "출석 보상": "Attendance rewards",
  "출석 보상을 받을 수 없어요": "That attendance reward can’t be claimed",
  "출석 캘린더 1일째 · 0/30 · 💰 150 G 받을 수 있어요": "Attendance calendar day # · #/# · 💰 # G ready to claim",
  "출석은 3일차부터 차례대로 받을 수 있어요": "Claim attendance in order starting from day #",
  "취소": "Cancel",
  "S조 최강의 최종 관문 · 보상 🔑 +3 · 레전드 상자 +1 · 👑 그랜드 마스터 박스 +1 · 황금 칭호 전설 챔피언": "The ultimate League S gate · rewards 🔑 +# · Legend Chest +# · 👑 Grand Master Box +# · golden title Legend Champion",
  "친구와 1:1 대전": "1v1 with a friend",
  "칭호": "Title",
  "카드 저장": "Save card",
  "캐릭터": "Character",
  "캐릭터 선택 — 시우 · 하린": "Character select — Siwoo · Harin",
  "캐릭터 슬롯 — 코트·의상 탭으로 이동": "Character slot — go to Court & Outfit tab",
  "커트!": "Cut!",
  "켜면 상대 도발 모션·말풍선을 숨김": "Hides opponent taunts and bubbles when on",
  "코발트 글린트": "Cobalt Glint",
  "코발트 깃털": "Cobalt Feathers",
  "코발트 스틸": "Cobalt Steel",
  "코발트 스틸 그립": "Cobalt Steel Grip",
  "코발트 윙": "Cobalt Wing",
  "코발트 한 줄기": "Cobalt Streak",
  "코스 히트맵": "Course heatmap",
  "코스를 고루 쓰는 균형형": "A balanced player who uses every course",
  "코스를 고루 쓰는 균형형 · 최고 시속 0km/h · 타구 0개": "Balanced all-court player · top speed # km/h · hits #",
  "코인": "Coins",
  "코인 40개 획득!": "Got # coins!",
  "코인으로 바로 강화": "Upgrade directly with coins",
  "코인이 부족해요 (120 필요)": "Not enough coins (need #)",
  "코인이 부족해요 (🪙120 필요)": "Not enough coins (🪙# needed)",
  "코트": "Court",
  "코트 · 대시 잔상 6% · 풋워크 4.74 m/s": "Court · dash trail #% · footwork # m/s",
  "코트 · 임팩트 충격파 +3% · 스매시 211 km/h": "Court · impact shockwave +#% · smash # km/h",
  "코트 · 체력 게이지 70 · 회복 ↑": "Court · stamina gauge # · recovery ↑",
  "코트 스매시 COURT SMASH · 3D 배드민턴 랠리 시합": "COURT SMASH · 3D Badminton Rally",
  "코트 스매시 COURT SMASH — 3D 배드민턴 랠리 시합": "COURT SMASH — 3D Badminton Rally",
  "코트 스매시 COURT SMASH — 손맛 좋은 3D 배드민턴 랠리 시합": "COURT SMASH — a great-feeling 3D badminton rally game",
  "코트 스매시 로딩": "Court Smash loading",
  "코트 스매시를 닫고 앱을 나갈게요": "Close Court Smash and leave the app",
  "코트 스킨": "Court skin",
  "코트 스킨 바꾸기": "Change court skin",
  "코트 슬롯 — 코트·의상 탭으로 이동": "Court slot — go to Court & Outfit tab",
  "코트 준비 완료!": "Court ready!",
  "코트 준비 중…": "Preparing court…",
  "코트 지배자": "Court Ruler",
  "코트·상대 3D 웜업 중": "Warming up court and opponent in #D",
  "코트·의상": "Court & Outfit",
  "코트를 넓게 쓰는 랠리형": "A rallier who covers the whole court",
  "코트를 바꾸지 못했어요": "Couldn’t change the court",
  "코트에서 더 화려하게": "Even flashier on court",
  "코퍼 포지": "Copper Forge",
  "콤보": "combo",
  "크게 하품하며 손으로 입을 가립니다": "Yawns wide and covers the mouth",
  "크로스 드롭": "Cross drop",
  "크로스 헤어핀": "Cross hairpin",
  "크로스 헤어핀 각도": "Cross Hairpin Angle",
  "크림슨 깃털": "Crimson Feathers",
  "크림슨 윙": "Crimson Wing",
  "클리어": "Clear",
  "클리어·리프트로 랠리를 버티는 수비형": "A defender who survives rallies with clears and lifts",
  "클리어·리프트를 정확히 — 천천히 오는 공으로 타점을 잡습니다": "Clean clears and lifts — slow feeds let you find the contact point",
  "클리어·언더": "Clear/Under",
  "클리어만 올려 주는 순한 상대": "A gentle foe who only lifts clears",
  "타오르는 두 색": "Burning Duotone",
  "타이밍 정확히": "Time it right",
  "태풍 소용돌이": "Typhoon Vortex",
  "탭하면 결과 보기 ›": "Tap for results ›",
  "탭하여 왼손 전환": "Tap to switch to left hand",
  "탭해서 변경": "Tap to change",
  "탭해서 잠금해제": "Tap to unlock",
  "투톤 배색 + 얇은 라인 스텐실": "Two-tone colour + thin line stencil",
  "투톤·라인": "Duotone · line",
  "튜토리얼": "Tutorial",
  "튜토리얼 다시 하기": "Replay tutorial",
  "튜토리얼 상세 가이드": "Tutorial Guide",
  "트로피 닦기": "Polish Trophy",
  "트로피 닦기 — 🔒 🔑 15 해금": "Polish Trophy — 🔒 🔑 # to unlock",
  "트로피 로드 구간": "Trophy Road bracket",
  "트로피 로드 열기 · 트로피 0 / 5,000 (상한)": "Open Trophy Road · trophies # / # (cap)",
  "트로피 범위 ±150": "Trophy range ±#",
  "트로피 보상을 받아 보세요": "Claim your trophy rewards",
  "트로피가 커트라인에 닿아야 승급 보스전이 열려요": "Reach the trophy cutoff to open the promotion boss match",
  "트로피가 커트라인에 닿으면 🔥 승급 도전전이 열려요 · 승급하면 다음 조 커트라인까지 트로피를 더 올릴 수 있어요": "Reach the cutoff to open the 🔥 promotion challenge · once promoted you can climb to the next league’s cutoff",
  "파괴 X": "No Destroy",
  "파도": "Wave",
  "파도 라인": "Wave Line",
  "파워": "Power",
  "파워 77": "PWR #",
  "파워 스매셔": "Power Smasher",
  "파츠": "Parts",
  "파츠 0 / 172 · 43종 172피스": "Parts # / # · # types # pieces",
  "파츠 0/172 · 풀세트 0종": "Parts #/# · full sets #",
  "파츠 0/4": "Parts #/#",
  "파츠 2/4": "Parts #/#",
  "파편 부족": "Not enough shards",
  "판정 동기화": "Syncing calls",
  "판정 지연": "Call delayed",
  "판정 확인 중": "Checking call",
  "패배": "Defeat",
  "팬텀 라이트닝": "Phantom Lightning",
  "페이크 드롭": "Fake Drop",
  "펼치기": "Expand",
  "포레스트 파인": "Forest Pine",
  "폭격기 스매셔": "Bomber Smasher",
  "푸시": "Push",
  "풀 이펙트·전용 오라": "Full FX · own aura",
  "프레임": "Frame",
  "프레임 · 거트 · 그립 · 샤프트 4파츠를 모아 장착": "Collect and equip all # parts: frame · string · grip · shaft",
  "프레임 매트 블랙 · 형광 라임 · 블랙": "Frame Matte Black · Neon Lime · Black",
  "프로 박스": "Pro Box",
  "프로 박스 0.3%": "Pro Box #%",
  "프로스트 아이스": "Frost Ice",
  "프리미엄 박스 🔒 0%": "Premium Box 🔒 #%",
  "프리셋": "Preset",
  "프리즘 오로라": "Prism Aurora",
  "프리즘·홀로그램": "Prism · hologram",
  "프리즘·홀로그램 최고급 연출": "Prism · hologram top-tier look",
  "플랫 드라이브로 템포를 올리는 스타일": "A style that raises the tempo with flat drives",
  "플레어 백스핀 미리보기": "Flare backspin preview",
  "피딩 머신": "feeding machine",
  "피버": "Fever",
  "피어나는 서리": "Blooming Frost",
  "필요 / 보유": "Need / owned",
  "필요 🔑 1 / 보유 0": "Need 🔑 # / have #",
  "필요 🔑 1 / 보유 0 · 부족": "Need 🔑 # / have # · short",
  "하린": "Harin",
  "하린 3D 캐릭터": "Harin #D character",
  "하이클리어·드롭으로 코트를 넓게 쓰며 체력을 뺍니다": "Uses high clears and drops across the court to drain your stamina",
  "하품 손짓": "Yawn Wave",
  "하품 손짓 — 🔒 🔑 15 해금": "Yawn Wave — 🔒 🔑 # to unlock",
  "학교·리그·아레나 무대로 급수에 따라 바뀌는 실내 코트": "Indoor court that changes with your rank: school · league · arena",
  "한 번 더": "Once more",
  "해 뜨는 두 색": "Sunrise Duotone",
  "해금": "Unlock",
  "해변 코트 — 잠김, 열쇠 10개로 해금": "Beach Court — locked, unlock with # keys",
  "해일": "Tidal Wave",
  "헛스윙": "Whiff",
  "헤어핀": "Hairpin",
  "헤어핀과 푸시로 앞쪽을 흔든다": "Shakes the front with hairpins and pushes",
  "현재 장착 스킬": "Equipped skill",
  "현재 장착한 라켓 3D 미리보기 — 드래그로 360도 회전": "Preview the equipped racket in #D — drag to spin #°",
  "형광 라임": "Neon Lime",
  "혜택": "Perks",
  "혜택 — 출석과 오늘의 전술 미션": "Perks — attendance and daily tactics",
  "혜택 탭": "Perks tabs",
  "화력 공격형": "Power Attacker",
  "화면 표시 · 고급": "Display · Advanced",
  "화염": "Flame",
  "화염 라인": "Flame Line",
  "확률 보기 ›": "View odds ›",
  "확률 정보": "Odds",
  "확인": "OK",
  "환영합니다!": "Welcome!",
  "황금 방패 오라가 감싸며 강한 스매시·코트 구석 공도 자동으로 추적해 안정적으로 리턴합니다": "A golden shield aura wraps you and auto-tracks even hard smashes and corner shots for a stable return",
  "획득 · 골드는": " · spend gold on",
  "획득 방법 ›": "How to get ›",
  "효과": "Effect",
  "후위": "Rear",
  "훈련 완료": "Training complete",
  "훈련 코스": "Training course",
  "훈련 코스를 완료하면 골드와 스킬 조각을 받아요 (첫 클리어 보너스)": "Finish a training course for gold and skill shards (first-clear bonus)",
  "훈련장": "Training",
  "히든": "Hidden",
  "히든 스킨": "Hidden skins",
  "히든 스킨 해금": "Hidden skins unlocked",
  "히든 파츠 0 / 20 · 상자에서 획득": "Hidden parts # / # · from chests",
  "히든 파츠 0/8 · 상자에서 획득": "Hidden parts #/# · from chests",
  "🌀 손목 트위스트": "🌀 Wrist twist",
  "🌃 네온": "🌃 Neon",
  "🌇 선셋": "🌇 Sunset",
  "🌐 온라인 탐색": "🌐 Online search",
  "🌸 블로섬": "🌸 Blossom",
  "🎁 내 상자 4칸": "🎁 My # chest slots",
  "🎁 상자 개봉": "🎁 Open Chest",
  "🎁 스킨은": "🎁 Skins come",
  "🎁 스킨은 상자에서만 획득 — 스킨 카드를 누르면 3D로 360° 돌려 볼 수 있어요": "🎁 Skins come only from chests — tap a skin card to spin it in #D #°",
  "🎁 열어보기": "🎁 Open",
  "🎁 일반 상자 +1": "🎁 Common Chest +#",
  "🎁 혜택": "🎁 Perks",
  "🎉 30일 출석 완주! 모든 보상을 받았어요": "🎉 #-day attendance complete! All rewards claimed",
  "🎉 첫 90초 온보딩 완료! 이제 시합을 시작해 보세요!": "🎉 First 90-second onboarding done! Now start a match!",
  "🎒 가방": "🎒 Bag",
  "🎒 가방 → 파츠 장착": "🎒 Bag → equip parts",
  "🎓 실전 튜토리얼 완료": "🎓 Practical tutorial complete",
  "🎭 감정표현": "🎭 Emotes",
  "🎭 감정표현 해금": "🎭 Unlock emote",
  "🎭 감정표현은 에픽 이상 상자에서 2.5% 확률로도 나와요 · 🏆 승리 세리머니는 레전드 상자에서만(1.5 / 1.5 / 0.8%) · 중복 없음": "🎭 Emotes also drop at #% from Epic or higher chests · 🏆 victory celebrations only from Legend chests (# / # / #%) · no duplicates",
  "🏅 조 승급": "🏅 League Promotion",
  "🏆 상위 3등급 상자 · 열쇠로 바로 열기": "🏆 Top # chests · open instantly with keys",
  "🏆 승리 세리머니": "🏆 Victory Celebration",
  "🏆 승리!": "🏆 Victory!",
  "🏆 자강조": "🏆 Elite",
  "🏆 조 도전": "🏆 League Challenge",
  "🏆 최종 보스 전설 챔피언!": "🏆 Final Boss Legend Champion!",
  "🏆 트로피 300 도달": "🏆 Reach # trophies",
  "🏆 트로피 로드": "🏆 Trophy Road",
  "🏖 해변": "🏖 Beach",
  "🏟 실내 체육관": "🏟 Indoor Gym",
  "🏟 체육관": "🏟 Gym",
  "🏟 코트 스킨": "🏟 Court Skins",
  "🏸 내 프로필": "🏸 My Profile",
  "🏸 라켓 랩 · 스킨 컬렉션": "🏸 Racket Lab · Skin Collection",
  "🏸 라켓 스킨 · 43종 172피스": "🏸 Racket skins · # types · # pcs",
  "🏸 라켓 하늘로 던지기": "🏸 Racket Toss",
  "🏸 스매시 타격": "🏸 Smash hit",
  "🏸 시합 매칭": "🏸 Match Finding",
  "👆 드래그로 360° 회전": "👆 Drag to spin #°",
  "👆 탭=톡! · 드래그 회전": "👆 Tap = reaction · drag to spin",
  "👑 선수": "👑 Pro",
  "👑 프리미엄 풀세트 박스": "👑 Premium Full-set Box",
  "👕 D조 유니폼 · 블루": "👕 League D uniform · Blue",
  "👕 코트 · 의상": "👕 Court · Outfit",
  "💥 바닥 강타": "💥 Ground smash",
  "💬 톡! 반응": "💬 Reactions",
  "💾 저장": "💾 Save",
  "📅 30일 출석 캘린더 · 1일째": "📅 #-day attendance calendar · Day #",
  "📅 오늘 1일차 출석 받기 · 💰 150 G": "📅 Claim Day # today · 💰 # G",
  "📅 오늘의 상점": "📅 Today's Shop",
  "📅 출석 0/30 · 💰 150 G 받을 수 있어요": "📅 Attendance #/# · 💰 # G ready",
  "📅 출석 5일 더 모으면 받을 수 있어요 (현재 20일째)": "📅 Attendance days left: # (now on day #)",
  "📊 상자 확률표": "📊 Chest Odds",
  "📖 가이드": "📖 Guide",
  "🔄 하린": "🔄 Harin",
  "🔍 3D 보기": "🔍 #D view",
  "🔍 크게": "🔍 Big",
  "🔑 10 필요": "🔑 # needed",
  "🔑 10 해금": "🔑 # unlock",
  "🔑 1개": "🔑 #",
  "🔑 25 필요": "🔑 # needed",
  "🔑 2개": "🔑 #",
  "🔑 3개": "🔑 #",
  "🔑 40 필요": "🔑 # needed",
  "🔑 5개": "🔑 #",
  "🔑 8개": "🔑 #",
  "🔑 바로 열기": "🔑 Open now",
  "🔑 열쇠 +1": "🔑 Key +#",
  "🔑 열쇠 1개": "🔑 Key +#",
  "🔑 열쇠 3개 획득! (보유 5)": "🔑 Key +#! (owned #)",
  "🔑 열쇠 즉시": "🔑 key instant",
  "🔑 열쇠 획득 방법 보기": "🔑 How to get keys",
  "🔑 열쇠 획득처": "🔑 Key sources",
  "🔑 열쇠가 부족해요 · 필요 🔑 3 / 보유 1": "🔑 Not enough keys · need 🔑 # / have #",
  "🔑 열쇠가 부족해요 — 보유 🔑 3": "🔑 Not enough keys — owned 🔑 #",
  "🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 획득해요": "🔑 Keys can’t be bought with gold — earn them from play",
  "🔑 열쇠로 해금": "🔑 Unlock with keys",
  "🔑 해금": "🔑 Unlock",
  "🔑🪙 획득 방법": "🔑🪙 How to get",
  "🔒 Lv.16 해금": "🔒 Unlock Lv.#",
  "🔒 Lv.30 해금": "🔒 Unlock Lv.#",
  "🔒 Lv.44 해금": "🔒 Unlock Lv.#",
  "🔒 나이트 네온": "🔒 Neon Night",
  "🔒 상자에서 획득": "🔒 from chests",
  "🔒 선셋 루프탑": "🔒 Sunset Rooftop",
  "🔒 스프링 블로섬": "🔒 Spring Blossom",
  "🔒 열쇠 1개 (3/3 완료 시)": "🔒 Key +# (when #/#)",
  "🔒 열쇠 1개 (3/3)": "🔒 Key +# (#/#)",
  "🔒 잠김": "🔒 Locked",
  "🔒 트로피 1200": "🔒 # trophies",
  "🔒 트로피 1800": "🔒 # trophies",
  "🔒 트로피 300 도달": "🔒 Reach # trophies",
  "🔒 트로피 700": "🔒 # trophies",
  "🔒 해변 코트": "🔒 Beach Court",
  "🔒 🔑 10 해금": "🔒 🔑 # unlock",
  "🔒 🔑 15 해금": "🔒 🔑 # unlock",
  "🔒 🔑 25 해금": "🔒 🔑 # unlock",
  "🔒 🔑 30 해금": "🔒 🔑 # unlock",
  "🔓 해금 상자 · 라켓 등급": "🔓 Unlocked chests · racket grade",
  "🔥 15연승 → 🔑 열쇠 +1": "🔥 #-win streak → 🔑 Key +#",
  "🔥 보스 5종": "🔥 # Bosses",
  "🔥 불꽃 스매시!": "🔥 Flame Smash!",
  "🔥 승급 BOSS": "🔥 Promotion BOSS",
  "🔥 승급 BOSS 네트 마스터!": "🔥 Promotion BOSS Net Master!",
  "🔥 승급 BOSS 스매시 헌터!": "🔥 Promotion BOSS Smash Hunter!",
  "🔥 승급 BOSS 철벽 리시버!": "🔥 Promotion BOSS Ironwall Receiver!",
  "🔥 승급 BOSS 코트 지배자!": "🔥 Promotion BOSS Court Ruler!",
  "🔥 승급전": "🔥 Promotion",
  "🔥 연승 0 · 🏆 0승 · 눌러서 도전/전적 보기": "🔥 #-win streak · 🏆 #W · tap for challenges/record",
  "🔥 조 승급 보스전": "🔥 League Promotion Boss",
  "🔥 최종 BOSS": "🔥 Final BOSS",
  "🔥 현재 0연승 · 15연승까지 15승 남음 → 🔑 열쇠 +1": "🔥 Current streak # · #-win streak · # more to go → 🔑 Key +#",
  "🗑 삭제": "🗑 Delete",
  "😢 합성 실패… ✨ 8 소모 · 다음 확률 55%": "😢 Craft failed… ✨ # spent · next chance #%",
  "🛒 상점": "🛒 Shop",
  "🛡️ 철벽수비!": "🛡️ Ironwall!",
  "🥇 B~A조": "🥇 B~A leagues",
  "🥈 C조": "🥈 League C",
  "🥉 D조": "🥉 League D",
  "🥉 D조 · 🏆 0 / 5,000": "🥉 League D · 🏆 # / #",
  "🧍 캐릭터": "🧍 Character",
  "🧍 캐릭터는 시우·하린 2종 — 탭하면 바로 갈아입고 상대 AI 는 반대편 라이벌로 나와요 · 🏖 해변·🌃 네온·🌇 선셋·🌸 블로섬 코트는 🔑 열쇠 10개로 영구 해금 (체육관은 기본 무료) · 🔑 열쇠는 골드로 살 수 없고 플레이 보상으로만 얻어요": "🧍 Two characters, Siwoo and Harin — tap to switch instantly, and the AI plays as the rival on the other side · 🏖 Beach·🌃 Neon·🌇 Sunset·🌸 Blossom courts unlock forever with # 🔑 keys (Gym is free) · 🔑 keys cannot be bought with gold — earn them from play",
  "🧑 상대 3D 웜업": "🧑 Opponent #D warm-up",
  "🧑 시우 · 3D": "🧑 Siwoo · #D",
  "🧪 라켓 랩": "🧪 Racket Lab",
  "🪙 골드가 부족해요 · 필요 500 / 보유 120": "🪙 Not enough gold · need # / have #"
};




  /* >>> v1.29.24 DICT 추가 — BEGIN */
  (function () {
    var ADD = {
      "A조": "League A",
      "B조": "League B",
      "초보": "Beginner",
      "중수": "Intermediate",
      "고수": "Expert",
      "프로": "Pro",
      "챌린저": "Challenger",
      "그랜드": "Grand",
      "그랜드마스터": "Grandmaster",
      "전설": "Legend",
      "승리": "Victory",
      "무승부": "Draw",
      "트로피": "Trophy",
      "풀세트": "Full set",
      "하트": "Heart",
      "기본 보유": "Default",
      "탭해서 착용": "Tap to wear",
      "실내 체육관": "Indoor Gym",
      "해변": "Beach",
      "해변 코트": "Beach Court",
      "네온": "Neon",
      "나이트 네온": "Neon Night",
      "선셋": "Sunset",
      "선셋 루프탑": "Sunset Rooftop",
      "블로섬": "Blossom",
      "스프링 블로섬": "Spring Blossom",
      "도발": "Taunt",
      "라켓 던지기": "Racket Toss",
      "손흔들기": "Wave",
      "엄지척": "Thumbs up",
      "S조 최종 챔피언": "League S · Final Champion",
      "지역 리그 유망주": "Regional league prospect",
      "시 대표 선수": "City representative",
      "전국 8강": "National top 8",
      "전국 자강조": "National Master League",
      "맑은 하늘·반짝이는 바다·야자수와 해변 관중 — 햇살 아래 랠리": "Clear sky, sparkling sea, palm trees and a beach crowd — rallies under the sun",
      "도시 야경 루프탑 — 시안·마젠타·라임 네온 라인이 빛나는 어두운 코트": "City night rooftop — cyan, magenta and lime neon lines glowing on a dark court",
      "노을 지는 도시 루프탑 — 웜 오렌지·딥틸 코트에 석양 반사가 번지는 저녁 경기": "Sunset city rooftop — warm orange and deep teal court bathed in evening light",
      "맑은 봄 하늘 아래 벚꽃잎이 흩날리는 산뜻한 세이지·크림 코트": "Fresh sage and cream court with cherry blossom petals drifting under a clear spring sky",
      "게이지 소모 ↓ · 세트 간 회복 ↑": "Lower gauge drain · faster recovery between sets",
      "풋워크 이동 속도 · 리치 ↑": "Footwork speed · reach ↑",
      "스매시 속도 · 클리어 깊이 ↑": "Smash speed · deeper clears ↑",
      "스매시 비율이 압도적인 공격 성향": "Overwhelmingly smash-heavy attacking style",
      "네트 앞 지배자": "Net Front Ruler",
      "드롭·헤어핀으로 앞쪽을 장악": "Controls the forecourt with drops and hairpins",
      "철벽 수비수": "Ironwall Defender",
      "클리어·리프트로 랠리를 버티는 수비형": "Defensive style that survives rallies with clears and lifts",
      "드라이브 엔진": "Drive Engine",
      "플랫 드라이브로 템포를 올리는 스타일": "Raises the tempo with flat drives",
      "코스를 고루 쓰는 균형형": "Balanced style that uses every corner",
      "폭격기 스매셔": "Bomber Smasher",
      "파워 77": "Power 77",
      "스피드 에어로": "Speed Aero",
      "컨트롤 아크": "Control Arc",
      "스매시 맥스": "Smash Max",
      "헤드헤비 · 공격형": "Head-heavy · Attacking",
      "초경량 · 드라이브형": "Ultralight · Driving",
      "올라운드 · 밸런스형": "All-round · Balanced",
      "콤팩트 헤드 · 극공격": "Compact head · All-out attack",
      "에픽 상자 + 🔑 +1": "Epic Chest + 🔑 +1",
      "에픽 상자 + 💰 300 G": "Epic Chest + 💰 300 G",
      "마스터 상자 + 🔑 +2 + 💰 500 G": "Master Chest + 🔑 +2 + 💰 500 G",
      "구매 완료!": "Purchase complete!",
      "장착!": "equipped!",
      "해금!": "unlocked!",
      "합성 성공!": "Craft success!",
      "합성 실패…": "Craft failed…",
      "파츠 확정 획득!": "guaranteed part obtained!",
      "풀세트 완성!": "Full set complete!",
      "미보유 스킨은 상자에서 얻으면 입어져요": "Unowned skins can be worn once obtained from chests",
      "그래픽 화질 · 보통 (1.75 · 기본)": "Graphics quality · Normal (1.75 · default)",
      "그래픽 화질 · 최고 (2.25)": "Graphics quality · Ultra (2.25)",
      "그래픽 화질 · 선명 (2.0 · 고화질)": "Graphics quality · Sharp (2.0 · HD)",
      "승리 세리머니를 해제했어요": "Victory celebration removed",
      "코트를 바꾸지 못했어요": "Could not change the court",
      "상자 칸이 가득 찼어요 — 하나 열고 받아요": "Chest slots are full — open one to receive it",
      "상자 잠금 해제 완료! 탭해서 열어요": "Chest unlocked! Tap to open",
      "빈 칸 — 시합에서 이기면 상자가 나와요": "Empty slot — win a match to get a chest",
      "이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요": "Another chest is already unlocking! Finish it first or open it with keys",
      "이미 보유 중인 파츠예요": "You already own this part",
      "🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 획득해요": "🔑 Keys cannot be bought with gold — earn them as play rewards",
      "오늘 출석 보상은 이미 받았어요 — 내일 이어서!": "Today's attendance reward is already claimed — continue tomorrow!",
      "🎉 30일 출석 완주! 모든 보상을 받았어요": "🎉 30-day attendance complete! You claimed every reward",
      "이미 받은 출석 보상이에요": "Already claimed attendance reward",
      "출석 보상을 받을 수 없어요": "Cannot claim attendance reward",
      "상대 감정표현·세리머니를 차단했어요": "Opponent emotes and celebrations blocked",
      "상대 감정표현을 다시 보여줘요": "Showing opponent emotes again",
      "거트 D-day를 저장했어요": "String D-day saved",
      "거트 기록을 삭제했어요 — 처음부터 다시 적을 수 있어요": "String record deleted — you can start over",
      "데이터를 초기화했어요 — 처음부터 다시 시작!": "Data reset — starting over!",
      "되돌릴 스탯이 없어요": "No stats to reset",
      "오늘의 열쇠 보상은 이미 받았어요": "Today's key reward is already claimed",
      "9:16 공유 카드를 저장했어요": "9:16 share card saved",
      "공유를 취소했어요": "Share cancelled",
      "결과 카드를 저장했어요": "Result card saved",
      "그래픽을 다시 불러왔어요": "Graphics reloaded",
      "조작 방향을 고치고 난이도를 초보로 맞춰 뒀어요": "Fixed control direction and set difficulty to Beginner",
      "아직 인생 스매시 기록이 없어요": "No Best Smash record yet",
      "감정표현은 득점 직후 · 서브 대기 · 휴식 중에 쓸 수 있어요": "Emotes can be used right after a point, while waiting to serve, or during breaks",
      "첫 랠리 — 화면을 스와이프해 받아치세요!": "First rally — swipe the screen to return it!",
      "🎉 첫 90초 온보딩 완료! 이제 시합을 시작해 보세요!": "🎉 First 90-second onboarding complete! Now start a match!",
      "첫 튜토리얼은 건너뛸 수 없어요 — 금방 끝나요!": "The first tutorial cannot be skipped — it's quick!",
      "첫 튜토리얼은 건너뛸 수 없어요 — 거의 다 왔어요!": "The first tutorial cannot be skipped — almost there!",
      "트로피가 커트라인에 닿아야 승급 보스전이 열려요": "Reach the trophy threshold to open the promotion boss match",
      "이미 최고 급수예요 — 체전급": "Already at the top league — Champion tier",
      "골드 +10,000 G": "Gold +10,000 G",
      "열쇠 +10개": "Keys +10",
      "스킬 조각 전체 +5장": "All skill shards +5",
      "전체 라켓 스킨 해금": "All racket skins unlocked",
      "트로피 +300": "Trophy +300",
      "전체 스킬 해금 + 조각 +20장": "All skills unlocked + 20 shards",
      "상대": "Opponent",
      "그랜드 마스터": "Grand Master",
      "최종 황금 칭호": "Final Golden Title",
      "승급 배지": "Promotion Badge",
      "코트 지배자": "Court Ruler",
      "전설 챔피언": "Legend Champion",
      "황금 칭호": "Golden title",
      "1:1 온라인": "1:1 Online",
      "D조 AI": "League D AI",
      "C조 AI": "League C AI",
      "B~A조 AI": "League B~A AI",
      "자강조 AI": "Elite AI",
      "선수 AI": "Pro AI",
      "초보 AI": "Beginner AI",
      "중수 AI": "Intermediate AI",
      "고수 AI": "Expert AI",
      "D조 매치": "League D match",
      "C조 매치": "League C match",
      "B~A조 매치": "League B~A match",
      "자강조 매치": "Elite match",
      "선수 매치": "Pro match",
      /* v1.29.24 — 영문 가방 풀세트 표기 (10회 투어에서 발굴) */
      "🏆 4/4 풀세트": "🏆 4/4 Full set",
      "🏆 4/4 풀세트 완성": "🏆 4/4 Full set complete",
      "✦ 풀세트 장착하기": "✦ Equip full set",
      "✦ 풀세트 장착": "✦ Equip full set",
      "4/4 모으면 풀세트 장착": "Equip full set at 4/4",
      "✦ 풀세트": "✦ Full set",
      "완성": "Complete",
      "모으면": "collect all",
      /* v1.29.24 — 감정표현 말풍선·캐릭터 인사 (영문 투어 발굴) */
      "한 판 더?": "One more?",
      "여유롭지?": "Easy, right?",
      "분위기 좋은데?": "Nice vibe, huh?",
      "심심한데?": "Bored?",
      "잘 받아 봐": "Take this!",
      "트로피 닦는 중": "Polishing the trophy",
      "끝이다!": "That's game!",
      "승리는 내 거!": "Victory is mine!",
      "이게 실력이야!": "That's skill!",
      "두근두근! 💕": "Butterflies! 💕",
      "쿨한 인사! 😎": "Cool hello! 😎",
      "두근두근… 한 번 더!": "Excited… one more!",
      "🔍 3D로 보기": "🔍 View in 3D",
      "지금 장착 중": "Equipped now",
      "방금 받은 파츠 — 1탭 장착!": "Just received — 1-tap equip!",
      "보유 중 — 1탭 장착": "Owned — 1-tap equip",
      "아직 미보유 · 상자/상점에서 획득": "Not owned yet · from chests/shop"
    };
    for (var k0 in ADD) { if (Object.prototype.hasOwnProperty.call(ADD, k0) && !Object.prototype.hasOwnProperty.call(DICT, k0)) DICT[k0] = ADD[k0]; }
  })();
  /* v1.29.24 — EN 5차: 결과 성장 요약 비트 · 전술/도전/성장/설정 패널 · 연속 개봉 상점 링크 · 접근성 라벨 */
  (function () {
    var ADD14 = {
      "상점에서 열쇠/상자 보기 ›": "See keys & chests in Shop ›",
      "🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요": "🌅 Midnight passed — today's shop and attendance have been refreshed",
      "해금 가능": "Unlockable",
      "코인 부족": "Not enough coins",
      "+1 강화": "Upgrade +1",
      "3/3 완료! 🔑 열쇠 1개 받을 수 있어요!": "3/3 complete! You can claim 🔑 Key +1!",
      "3/3 완료! 🔑 열쇠 1개를 받을 수 있어요!": "3/3 complete! You can claim 🔑 Key +1!",
      "3/3 완료! 지금 받을 수 있어요": "3/3 complete! Claim it now",
      "🔑 열쇠 1개 받기!": "🔑 Claim Key +1!",
      "오늘 🔑 열쇠 수령 완료": "Today's 🔑 key claimed",
      "오늘 🔑 열쇠 수령 완료 — 내일 자정에 새 도전!": "Today's 🔑 key claimed — new challenges at midnight!",
      "내일 자정에 새 도전과 함께 다시 열려요": "Opens again at midnight with new challenges",
      "✓ 오늘 열쇠 수령 완료": "✓ Today's key claimed",
      "🔥 도전!": "🔥 Challenge!",
      "🔥 최종 도전!": "🔥 Final challenge!",
      "🏆 최종 BOSS": "🏆 Final BOSS",
      "보스 도전": "Boss challenge",
      "최종 보스 도전": "Final boss challenge",
      "열 준비 완료!": "Ready to open!",
      "탭해서 열기": "Tap to open",
      "상점에서 열쇠와 상자를 보러 가기": "See keys and chests in Shop",
      "아직 미해금": "Not unlocked yet",
      "번개": "Lightning",
    };
    for (var k14 in ADD14) { if (Object.prototype.hasOwnProperty.call(ADD14, k14) && !Object.prototype.hasOwnProperty.call(DICT, k14)) DICT[k14] = ADD14[k14]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (✨ 도감 4/4 세트 완성 보유효과) */
  (function () {
    var ADD3 = {
      "✨ 도감 보유효과": "✨ Collection Bonus",
      "도감 보유효과": "Collection Bonus",
      "도감 보유효과 상세 보기": "View collection bonus details",
      "✨ 4/4 세트 완성": "✨ 4/4 set complete",
      "✨ 보유효과": "✨ Collection bonus",
      "보유효과 없음": "No collection bonus",
      "세트 완성": "sets complete",
      "세트당": "Per set",
      "합계": "Total",
      "아직 미완성": "Not yet",
      "활성": "Active",
      "4/4 완성 시 활성": "Active at 4/4",
      "4/4 세트를 완성하면 장착하지 않아도 보유효과가 영구 적용돼요.": "Complete a 4/4 set and its collection bonus applies permanently — even without equipping it.",
      "1:1 온라인 대전은 공정 캡 — 전투 스탯(스매시·이속·체력) 보너스가 항목당 최대 +5%까지만 적용돼요. 골드 보너스는 보상에 그대로 적용!": "1:1 online matches use a fair cap — combat stat bonuses (Smash · Speed · Stamina) apply up to +5% each. The gold bonus still applies to rewards!"
    };
    for (var k3 in ADD3) { if (Object.prototype.hasOwnProperty.call(ADD3, k3) && !Object.prototype.hasOwnProperty.call(DICT, k3)) DICT[k3] = ADD3[k3]; }
  })();

  /* >>> v1.29.24 DICT 추가 — BEGIN (👆 손가락+초간단 1줄 설명 · 🔓 획득 방법) */
  (function () {
    var ADD4 = {
      "① 아래 시작 버튼을 눌러요!": "① Tap the Start button below!",
      "② 열쇠로 바로 열기! 🔑 열쇠는 출석·15연승·보스에서 받아요!": "② Tap Open with a key! 🔑 Keys come from attendance, 15-win streaks and bosses!",
      "③ 여기 가방을 눌러요! 🎒 파츠는 상자·상점에서 받아요!": "③ Tap Bag here! 🎒 Parts come from chests and the shop!",
      "④ 빛나는 라켓을 눌러요! 🎁 상자·상점에서 더 받아요!": "④ Tap the glowing racket! 🎁 Get more from chests and the shop!",
      "⑤ 새로 받은 파츠의 장착을 눌러요!": "⑤ Tap Equip on the new part!",
      "⑥ 시합 시작을 눌러요! 이기면 골드·상자를 받아요!": "⑥ Tap Start Match! Win to get gold and chests!",
      "파편 합성": "Shard Craft",
      "합성": "Craft",
      "파편 부족": "Need shards",
      "스킨 파편": "Skin shard",
      "① 동그란 버튼을 밀어서 움직여요!": "① Push the round button to move!",
      "② 위로 쓱! 밀어서 서브해요!": "② Swipe up to serve!",
      "③ 공 오면 화면을 위로 쓱! 밀어요!": "③ When the ball comes, swipe up!",
      "④ 높은 공은 아래로 팡! 내려쳐요!": "④ Smash a high ball down!",
      "🎁 상자·💰 골드 = 이기면 받아요! · 🔑 열쇠 = 출석·15연승·보스에서 받아요! · 🎒 파츠 = 상자·상점에서 받아요!": "🎁 Chests · 💰 Gold = win matches! · 🔑 Keys = attendance, 15-win streak, bosses! · 🎒 Parts = chests and the shop!",
      "🔓 획득 방법": "🔓 How to get",
      "일반·레어 상자 · 오늘의 상점(1,000G) · 파편 합성": "Normal · Rare chests · Today's Shop (#G) · Shard Craft",
      "일반·레어·에픽 상자 · 오늘의 상점(2,000G) · 파편 합성": "Normal · Rare · Epic chests · Today's Shop (#G) · Shard Craft",
      "레어·에픽·마스터 상자 · 오늘의 상점(5,000G) · 파편 합성": "Rare · Epic · Master chests · Today's Shop (#G) · Shard Craft",
      "에픽·마스터·선수 상자 · 오늘의 상점(🔑15 · 10,000G) · 파편 합성": "Epic · Master · Player chests · Today's Shop (🔑# · #G) · Shard Craft",
      "마스터(8%)·선수(20%)·레전드(40%) 상자 · 오늘의 상점(🔑35 · 20,000G) · 파편 합성 · 프리미엄 박스": "Master (#%) · Player (#%) · Legend (#%) chests · Today's Shop (🔑# · #G) · Shard Craft · Premium boxes",
      "레전드 상자(60%) · 마스터(2%)·선수(5%) 상자 · 그랜드마스터 박스 · 파편 합성": "Legend chest (60%) · Master (2%) · Player (5%) · Grandmaster box · Shard Craft"
    };
    for (var k4 in ADD4) { if (Object.prototype.hasOwnProperty.call(ADD4, k4) && !Object.prototype.hasOwnProperty.call(DICT, k4)) DICT[k4] = ADD4[k4]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (✨ 등급별 파편 합성 · 쨍그랑 부서짐 · 결과 팝업) */
  (function () {
    var ADD5 = {
      "✨ 등급별 파편": "✨ Grade Shards",
      "중복 파츠 1개 = 같은 등급 파편 1개 · 보유 파츠는 절대 사라지지 않아요": "1 duplicate part = 1 shard of its grade · owned parts never disappear",
      "내 파편": "My shards",
      "확정!": "Guaranteed!",
      "내 보유": "Have",
      "/ 필요": "/ Need",
      "✨ 합성 성공!": "✨ Craft Success!",
      "🎒 가방에 자동 저장됐어요": "🎒 Saved to your bag automatically",
      "바로 장착": "Equip Now",
      "🏆 4/4 풀세트 완성!": "🏆 4/4 Full Set Complete!",
      "보상이 바로 지급됐어요 — ✨ 일반 파편으로 첫 파편 합성도 바로 해 보고, 🔑 열쇠로 상자를 열어 파츠를 받아 봐요!": "Rewards are already in — try your first craft with ✨ Common Shards, and open a chest with a 🔑 key to get parts!",
      "완료 보상(🔑 열쇠 1개 + 150 G + ✨ 일반 파편 8)은 처음 1회만 지급돼요. 연습은 몇 번이든 좋아요!": "Completion rewards (🔑 key, gold, ✨ Common Shards) are given only once. Practice as much as you like!",
      "✨ 일반 파편 +8": "✨ Common Shard +#",
      "중복 → 등급 파편 +1 · 🪙+6": "Dupe → grade shard +# · 🪙+#",
      "중복 → 등급 파편 +1 · 🪙+12": "Dupe → grade shard +# · 🪙+#",
      "중복 → 등급 파편 +1 · 🪙+20": "Dupe → grade shard +# · 🪙+#",
      "중복 → 등급 파편 +1 · 🪙+35": "Dupe → grade shard +# · 🪙+#",
      "중복 → 등급 파편 +1 · 🪙+60": "Dupe → grade shard +# · 🪙+#",
      "중복 → 등급 파편 +1 · 🪙+120": "Dupe → grade shard +# · 🪙+#",
      "보유·미보유 파츠 균등 추첨(중복 허용 · 중복은 그 등급 파편 +1 + 골드로 전환) · 상자 자체 등급의 스킨 등급 표만 사용 →": "Owned and unowned parts drawn evenly (dupes allowed · dupes give +1 shard of that grade + gold) · only the chest's own grade table is used →",
      "스킨 미등장 시 골드 +50% · 중복 파츠는 그 등급 파편 +1 · 소량 골드로 전환": "No skin: +#% gold · duplicate parts give +1 shard of that grade + a little gold",
      "✨ 중복 → 등급 파편 → 파편 합성": "✨ Dupe → Grade Shard → Shard Craft",
      "중복 파츠는 그 등급 파편 +1 · 실패해도 보유 파츠는": "Duplicates give +1 shard of that grade · a failed try never costs owned parts",
      "실패마다 성공 확률 UP!": "success chance goes UP on every fail!",
      "✦ 🔥 연속 스매시 구속 +2%(최대 +6%)": "✦ 🔥 Consecutive smash speed +2% (max +6%)",
      "✦ ❄ 강한 샷 적중 시 상대 이속 -5%(0.5초)": "✦ ❄ Strong shots slow opponent speed -5% (0.5s)",
      "✦ ⚡ PERFECT 판정 시 스킬 쿨타임 -0.4초": "✦ ⚡ PERFECT calls cut skill cooldown by 0.4s",
      "✦ 💧 8타 이상 랠리에서 매 샷 체력 소모 -10%": "✦ 💧 In rallies of 8+ hits, stamina cost per shot -10%",
      "✦ 🌪 수비 첫 스텝 이속 +7%(0.4초)": "✦ 🌪 First defensive step speed +7% (0.4s)",
      "✦ ✨ EXP 파밍 보너스": "✦ ✨ EXP farming bonus",
      "✦ 👑 듀스·매치포인트 전 능력치 +5% · 골드 +20% · EXP +10%": "✦ 👑 At deuce/match point all stats +5% · Gold +20% · EXP +10%",
      "연속 스매시 구속 +2%(최대 +6%)": "Consecutive smash speed +2% (max +6%)",
      "강한 샷 적중 시 상대 이속 -5%(0.5초)": "Strong shots slow opponent speed -5% (0.5s)",
      "PERFECT 판정 시 스킬 쿨타임 -0.4초": "PERFECT calls cut skill cooldown by 0.4s",
      "8타 이상 랠리에서 매 샷 체력 소모 -10%": "In rallies of 8+ hits, stamina cost per shot -10%",
      "수비 첫 스텝 이속 +7%(0.4초)": "First defensive step speed +7% (0.4s)",
      "EXP 파밍 보너스": "EXP farming bonus",
      "듀스·매치포인트 전 능력치 +5% · 골드 +20% · EXP +10%": "At deuce/match point all stats +5% · Gold +20% · EXP +10%"
    };
    for (var k5 in ADD5) { if (Object.prototype.hasOwnProperty.call(ADD5, k5) && !Object.prototype.hasOwnProperty.call(DICT, k5)) DICT[k5] = ADD5[k5]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (파츠 상세 인라인 펼침 · 파편 합성 바로가기) */
  (function () {
    var ADD6 = {
      "✨ 파편 합성하러 가기 ›": "✨ Go to Shard Craft ›",
      "파편 합성하러 가기": "Go to Shard Craft",
      "파편 합성하러 가기 ›": "Go to Shard Craft ›",
      "파츠 상세 열기": "Open part details",
      "파츠 상세 닫기": "Close part details"
    };
    for (var k6 in ADD6) { if (Object.prototype.hasOwnProperty.call(ADD6, k6) && !Object.prototype.hasOwnProperty.call(DICT, k6)) DICT[k6] = ADD6[k6]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (EN 잔존 한국어: 로비 조 매칭 · 트로피 로드 · 상점/열쇠 안내 · 도전 시트) */
  (function () {
    var ADD7 = {
      "시합 시작": "Start Match",
      "C조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.4": "League C AI · # pts · single set (best of #) · ×# reward",
      "B~A조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.85": "League B~A AI · # pts · single set (best of #) · ×# reward",
      "자강조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.85": "Elite AI · # pts · single set (best of #) · ×# reward",
      "선수 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×2.35": "Pro AI · # pts · single set (best of #) · ×# reward",
      "🏆 0 / 5,000": "🏆 # / #",
      "미수령 보상 3개!": "Unclaimed rewards: #!",
      "받기!": "Claim!",
      "모든 보상 완료!": "All rewards claimed!",
      "15연승 달성 시마다 🔑 열쇠 +1!": "Every #-win streak: 🔑 Key +#!",
      "· 연승이 길수록 트로피 보너스도 커져요": "· longer streaks give bigger trophy bonuses",
      "🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 모을 수 있고, 골드는 시합·훈련장·상자 개봉으로 모아요.": "🔑 Keys can’t be bought with gold — earn them from play rewards; collect gold from matches, training and chests.",
      "매일 전술 도전 3/3 (🔑+1) · 출석 5·15·25일 (🔑+1) · 출석 30일 (🔑+2) · 15연승 (🔑+1) · 레벨업 (5레벨마다 🔑+2) · 트로피 로드 · 튜토리얼": "Daily tactic challenge #/# (🔑+#) · Attendance day #·#·# (🔑+#) · Day # (🔑+#) · #-win streak (🔑+#) · Level-up (every # levels 🔑+#) · Trophy Road · Tutorial",
      "+ 출시 후 광고/인앱결제 예정 — 열쇠를 더 얻을 수 있는 방법을 준비 중이에요 · 열쇠는 골드(🪙)로 살 수 없어요": "+ Ads / in-app purchases planned after launch — more ways to earn keys are on the way · keys can’t be bought with gold (🪙)",
      "내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만 인정 (하위 조 친선·도장깨기 제외) · 15 · 30 · 45…연승마다 자동 지급": "Counts only in your league’s AI matches · promotion challenges · #:# Online (lower-league friendlies excluded) · auto-granted every # · # · #… win streak",
      "✓ 통과": "✓ Cleared",
      "도전하기": "Challenge",
      "열쇠 0개로 열기 🔑": "Open with 🔑 ×#"
    };
    for (var k7 in ADD7) { if (Object.prototype.hasOwnProperty.call(ADD7, k7) && !Object.prototype.hasOwnProperty.call(DICT, k7)) DICT[k7] = ADD7[k7]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (상자 개봉 리뉴얼 · 결과/리플레이/온라인/콜아웃 EN 2차 스캔) */
  (function () {
    var ADD8 = {
      "획득 보상": "Rewards",
      "골드": "Gold",
      "파츠": "Parts",
      "파편": "Shards",
      "보너스 골드": "Bonus gold",
      "🔍 3D로 360° 보기": "🔍 View in 3D (360°)",
      "남은 보상": "Left",
      "마지막 보상!": "Last reward!",
      "획득 완료!": "All done!",
      "탭해서 다음 보상 카드!": "Tap for the next reward card!",
      "✨ 전설급 보상 획득!": "✨ Legendary reward obtained!",
      "보상 모두 확인!": "All rewards reviewed!",
      "남은 3장": "# left",
      "일반 상자 · 🔑 열쇠로 열림!": "Common Chest · opened with 🔑!",
      "고급 상자 · 🔑 열쇠로 열림!": "Uncommon Chest · opened with 🔑!",
      "레어 상자 · 🔑 열쇠로 열림!": "Rare Chest · opened with 🔑!",
      "에픽 상자 · 🔑 열쇠로 열림!": "Epic Chest · opened with 🔑!",
      "마스터 상자 · 🔑 열쇠로 열림!": "Master Chest · opened with 🔑!",
      "선수 상자 · 🔑 열쇠로 열림!": "Pro Chest · opened with 🔑!",
      "레전드 상자 · 🔑 열쇠로 열림!": "Legend Chest · opened with 🔑!",
      "승리!": "Victory!",
      "상자 획득!": "Chest earned!",
      "리플레이 없음": "No replay",
      "▶ 리플레이": "▶ Replay",
      "리플레이": "Replay",
      "중": "in a row",
      "차분한 랠리 운영이 통했어요!": "Steady rally play did the trick!",
      "최장 랠리 1타 · 다음 판엔 스매시 한 방 더!": "Longest rally: # · one more smash next game!",
      "강력한 스매시가 승리를 이끌었어요!": "A powerful smash carried you to victory!",
      "인생 스매시 301 km/h — 이 흐름 그대로 다음 판도!": "Best-ever smash # km/h — keep this flow going!",
      "정확한 타구로 승리를 가져왔어요!": "Precise shots brought you the win!",
      "정타율 74% — 빠른 드라이브로 상대를 흔들어 보세요": "Perfect rate #% — shake your opponent with fast drives",
      "위닝샷 5개! 결정력이 좋았어요": "# winners! Great finishing",
      "최장 랠리 14타 — 드롭으로 상대 체력을 빼는 것도 좋아요": "Longest rally: # — drops also drain their stamina",
      "헛스윙이 4번 — 타이밍이 아쉬웠어요!": "# missed swings — timing was off!",
      "공이 내려오는 순간에 강하게 스와이프해 보세요": "Try a strong swipe as the shuttle comes down",
      "상대에 비해 스매시가 부족했어요!": "Fewer smashes than your opponent!",
      "더 강한 스매시 연습을 해보세요": "Practice stronger smashes",
      "정타율 50% — 정확도가 부족했어요!": "Perfect rate #% — accuracy was lacking!",
      "스윙 방향을 3구간(앞·가운데·뒤)에 맞춰 보세요": "Match your swipe direction to the 3 zones (front · mid · back)",
      "랠리가 짧게 끝났어요!": "The rallies ended too quickly!",
      "드롭·클리어로 랠리를 늘려 보세요": "Use drops and clears to extend rallies",
      "🔑 +1 달성!": "🔑 +1 reached!",
      "🔥 15연승 보상 🔑": "🔥 #-win streak reward 🔑",
      "🔥 15연승 보너스 🏆": "🔥 #-win streak bonus 🏆",
      "🔥 15연승 보너스 🏆 +8": "🔥 #-win streak bonus 🏆 +#",
      "새 유니폼": "New uniform",
      "칭호 해금": "Title unlocked",
      "스탯 포인트 +2": "Stat points +#",
      "새 무대·유니폼·칭호가 바로 적용됐어요.": "New stage, uniform and title applied right away.",
      "승급전 실패": "Promotion failed",
      "승급": "PROMOTION",
      "보너스": "Bonus",
      "받을 미션": "Missions to claim",
      "레벨업!": "Level up!",
      "최종 보스 격파!": "Final Boss defeated!",
      "BOSS 격파!": "BOSS defeated!",
      "🔥 승급 BOSS 격파!": "🔥 Promotion BOSS defeated!",
      "🔥 승급 BOSS · 패배": "🔥 Promotion BOSS · Defeat",
      "🏆 S조 최종 보스 격파!": "🏆 League S Final Boss cleared!",
      "🏆 S조 최종 보스 · 패배": "🏆 League S Final Boss · Defeat",
      "🎁 열어보기": "🎁 Open it",
      "상자 칸 가득 → 즉시 개봉! 소진 전환": "Slots full → opened now! Duplicate converted",
      "도전자": "Challenger",
      "게스트": "Guest",
      "실점!": "Point lost!",
      "실점": "Point lost",
      "스윙!": "Swing!",
      "아웃!": "Out!",
      "네트!": "Net!",
      "커트": "Cut",
      "인터벌 · 숨 고르기": "Interval · Catch your breath",
      "6점 인터벌": "#-point interval",
      "시합 종료": "Match over",
      "셔틀을 든 손": "Racket hand",
      "1:1 온라인 대전 — 오프라인이라 인터넷 연결이 필요해요": "1v1 Online match — you're offline; internet needed",
      "20초 안에 상대를 찾지 못해 AI 대전으로 시작할게요": "No opponent found in # seconds — starting an AI match",
      "5자리 방 코드를 입력해 주세요": "Enter the 5-digit room code",
      "±150 트로피 상대를 찾는 중…": "Searching for an opponent within ±# trophies…",
      "기다리는 중…": "Waiting…",
      "길게 눌러 복사": "Long-press to copy",
      "나": "Me",
      "나갔습니다": "left",
      "닉네임 중복을 확인하는 중…": "Checking nickname…",
      "닉네임을 입력해 주세요": "Enter a nickname",
      "다시 한 판": "Rematch",
      "다시 한 판!": "Rematch!",
      "대기실 · 방장": "Room · Host",
      "대기실 · 초대받음": "Room · Invited",
      "두 사람 모두 <b>준비 완료</b>를 누르면 3·2·1 후 시작합니다.": "Once both press <b>Ready</b>, the match starts after 3·2·1.",
      "링크 복사됨!": "Link copied!",
      "마지막 ±500 범위로 넓혀 찾는 중…": "Widening search to ±# trophies…",
      "바로 AI 대전을 시작할게요": "Starting an AI match right now",
      "방에 들어가는 중…": "Joining room…",
      "방을 여는 중…": "Creating room…",
      "방장": "Host",
      "범위를 넓혀 ±300 상대를 찾는 중…": "Widening search to ±# trophies…",
      "상대 응답을 기다리는 중…": "Waiting for opponent…",
      "상대 응답이 없어요 · 연결을 확인해 주세요": "No response from opponent · check your connection",
      "상대가 나갔어요. 코드를 다시 보내거나 새 방을 만들어 주세요.": "Opponent left. Send the code again or create a new room.",
      "상대가 재대결을 거절했어요. 메뉴로 돌아갑니다.": "Opponent declined the rematch. Returning to menu.",
      "상대가 재대결을 원해요 · 「다시 한 판」을 누르세요": "Opponent wants a rematch · press “Rematch”",
      "상대를 찾았어요!": "Opponent found!",
      "상대와 닉네임이 같아 시작할 수 없어요 · 닉네임을 바꿔 주세요": "Same nickname as your opponent — change yours to start",
      "상대와 닉네임이 같아 준비할 수 없어요 · 닉네임을 바꿔 주세요": "Same nickname as your opponent — change yours to ready up",
      "서버 연결이 끊겼어요": "Server connection lost",
      "서버 응답이 없어요 · 다시 시도해 주세요": "No server response · please try again",
      "서버에 연결하지 못했어요. 잠시 후 다시 시도해 주세요.": "Could not connect to the server. Please try again shortly.",
      "서버에 연결하는 중…": "Connecting to server…",
      "서버에 연결하지 못했어요": "Could not connect to the server",
      "실시간 서버에 연결하지 못해 닉네임 중복을 확인할 수 없어요 · 20초 후 AI 대전으로 자동 전환됩니다": "Can't verify nickname on the live server · auto-switching to an AI match in # seconds",
      "연결 중…": "Connecting…",
      "연결됨": "Connected",
      "연결됨 · 대기실 준비": "Connected · ready in room",
      "연결을 다시 붙이는 중…": "Reconnecting…",
      "연결이 끊겨 다시 붙는 중…": "Connection lost — reconnecting…",
      "연결이 닫혔어요": "Connection closed",
      "연결이 불안정해요 · 다시 붙는 중…": "Connection unstable · reconnecting…",
      "오프라인": "Offline",
      "재대결 성사! 곧 시작합니다…": "Rematch confirmed! Starting soon…",
      "접속 중…": "Connecting…",
      "준비": "Ready",
      "준비 취소": "Cancel ready",
      "초대 링크 복사": "Copy invite link",
      "초대 링크를 복사했어요": "Invite link copied",
      "초대한 사람": "Inviter",
      "초대한 친구": "Invited friend",
      "코드를 보내 주세요": "Send this code",
      "트로피 범위 ±": "Trophy range ±",
      "핑 측정 중": "Measuring ping",
      "시작!": "Start!",
    };
    for (var k8 in ADD8) { if (Object.prototype.hasOwnProperty.call(ADD8, k8) && !Object.prototype.hasOwnProperty.call(DICT, k8)) DICT[k8] = ADD8[k8]; }
    /* v1.29.24 — ADD8 보강(상자 모달 문구 · 온라인 합성 메시지 조각 · 스킨 보너스) */
    var ADD9 = {
      "탭해서 상자를 까요!": "Tap to open the chest!",
      "⚡ 전설급 스킨의 기운이!! 탭해서 보상 확인": "⚡ A legendary aura!! Tap to view rewards",
      "팡! 탭해서 보상 카드 열기": "Bang! Tap to reveal reward cards",
      "🎭 감정표현 획득!": "🎭 Emote earned!",
      "🏆 승리 세리머니 획득!": "🏆 Victory celebration earned!",
      "가방 > 코트·의상에서 장착": "Equip in Bag › Court · Outfit",
      "그랜드마스터 박스": "Grandmaster Box",
      "그랜드 마스터 박스": "Grand Master Box",
      "프로 박스": "Pro Box",
      "챌린저 박스": "Challenger Box",
      "내 최고 기록": "My best record",
      "개인 최고": "personal best",
      "공이 떨어졌다": "Shuttle dropped",
      "님이 나갔어요": " left",
      "님과 1:1 대전": " — 1v1 match",
      "님과 연결이 끊겼어요 · 다시 붙는 중…": " · disconnected — reconnecting…",
      "님의 응답이 없어요 · 연결을 확인해 주세요": " · no response · check your connection",
      "· 내 🏆 ": " · my 🏆 ",
      "서버: ": "Server: ",
      "핑 ": "Ping ",
      "같은 닉네임(": "Same nickname (",
      "상대와 닉네임이 같아요(": "Same nickname as your opponent (",
      "). 한쪽이 프로필에서 닉네임을 바꿔야 시작할 수 있어요.": "). One of you must change nickname in Profile to start.",
      "상자 칸 가득 → 즉시 개봉! 보상 획득": "Slots full → opened now! Reward obtained",
      "S조 최종 보스 격파 · 모든 관문 통과!": "League S Final Boss cleared · All gates passed!",
      "🪙 +500 · 스탯 포인트 +2": "🪙 +500 · stat points +2",
    };
    for (var k9 in ADD9) { if (Object.prototype.hasOwnProperty.call(ADD9, k9) && !Object.prototype.hasOwnProperty.call(DICT, k9)) DICT[k9] = ADD9[k9]; }
    /* v1.29.24 — 스킨 능력치·패시브 문구(가방·뷰어·상자 카드 공용) */
    var ADD10 = {
      "8타 이상 랠리에서 매 샷 체력 소모 -10%": "In rallies of 8+ shots, stamina drain -10% per shot",
      "PERFECT 판정 시 스킬 쿨타임 -0.4초": "PERFECT timing: skill cooldown -0.4s",
      "강한 샷 적중 시 상대 이속 -5%(0.5초)": "Strong shot hit: opponent speed -5% (0.5s)",
      "수비 첫 스텝 이속 +7%(0.4초)": "First defensive step speed +7% (0.4s)",
      "연속 스매시 구속 +2%(최대 +6%)": "Consecutive smashes: shuttle speed +2% (max +6%)",
      "EXP 파밍 보너스": "EXP farming bonus",
      "외형 전용": "Cosmetic only",
      "듀스·매치포인트 전 능력치 +5% · 골드 +20%": "At deuce · match point: all stats +5% · Gold +20%",
      "스피드 링": "Speed Ring",
      "스파크": "Spark",
      "불꽃 오라": "Flame Aura",
      "프리즘 오라": "Prism Aura",
      "서리 오라": "Frost Aura",
      "번개 오라": "Thunder Aura",
      "골드 번개 오라": "Gold Thunder Aura",
      "보이드 스파크": "Void Spark",
      "바람 링": "Wind Ring",
      "꽃잎 오라": "Petal Aura",
      "눈보라": "Blizzard",
      "오로라 커튼": "Aurora Curtain",
      "물결 파문": "Ripple",
      "용암 균열": "Lava Rift",
      "셀레스티얼 프리즘": "Celestial Prism",
      "구름 오라": "Cloud Aura",
    };
    for (var k10 in ADD10) { if (Object.prototype.hasOwnProperty.call(ADD10, k10) && !Object.prototype.hasOwnProperty.call(DICT, k10)) DICT[k10] = ADD10[k10]; }
    /* v1.29.27 — ✨ 럭키 보너스 배지 · 보스 재도전 · 튜토리얼 준비 문구 EN */
    var ADD11 = {
      "✨ 럭키 보너스! +1 파츠": "✨ Lucky bonus! +1 part",
      "재도전": "Rematch",
      "재도전 · 첫 클리어 보상 수령 완료": "Rematch · first-clear reward already claimed",
      "재도전 승리 — 일반 1판 보상만 지급": "Rematch win — standard single-match rewards only",
      "코트 준비 중...": "Preparing court..."
    };
    for (var k11 in ADD11) { if (Object.prototype.hasOwnProperty.call(ADD11, k11) && !Object.prototype.hasOwnProperty.call(DICT, k11)) DICT[k11] = ADD11[k11]; }
    /* v1.29.24 — 연속 개봉 버튼 · 1:1 온라인 런타임 문구 · 방 안내 조각 */
    var ADD11 = {
      "🔑 하나 더 열기": "🔑 Open one more",
      "두 사람 모두": "When both players press",
      "를 누르면 3·2·1 후 시작합니다.": " the match starts after 3·2·1",
      "5자리 방 코드": "5-digit room code",
      "초대 링크": "Invite link",
      "친구에게 이 코드를 보내 주세요": "Send this code to a friend",
      "센터 라인": "Center line",
      "오프라인 상태예요. 싱글·도장깨기·훈련장은 그대로 즐길 수 있어요": "You are offline. Singles, rival challenges and training still work",
      "미보유 파츠": "Part not owned",
      "예: 아크세이버 11": "e.g. Arc Saber 11",
      "블루": "Blue",
      "코발트": "Cobalt",
      "딥네이비 + 골드": "Deep Navy + Gold",
      "레드 + 골드": "Red + Gold",
      "에메랄드 + 골드": "Emerald + Gold",
    };
    for (var k11 in ADD11) { if (Object.prototype.hasOwnProperty.call(ADD11, k11) && !Object.prototype.hasOwnProperty.call(DICT, k11)) DICT[k11] = ADD11[k11]; }
  })();
  /* v1.29.24 — 연속 개봉 누적 요약 · [⏩ 빨리 보기] · 등급 기호 배지 · 온라인 복귀 */
  (function () {
    var ADD12 = {
      "누적": "Total",
      "밀기": "Push",
      "✨ 파편 +1": "✨ Shards +#",
      "🏸 새 파츠 +1": "🏸 New parts +#",
      "⏩ 빨리 보기": "⏩ Show all",
      "🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요": "🌐 Back online! 1:1 online matches are available again",
    };
    for (var k12 in ADD12) { if (Object.prototype.hasOwnProperty.call(ADD12, k12) && !Object.prototype.hasOwnProperty.call(DICT, k12)) DICT[k12] = ADD12[k12]; }
  })();
  /* v1.29.27 — 👑 보스 5인방 고유 VRM: 이름(예린/아영/유키/세아/선우) · 보스전 카드 제목 ko→en */
  (function () {
    var ADD13 = {
      "예린": "Yerin",
      "아영": "Ayoung",
      "유키": "Yuki",
      "세아": "Seah",
      "선우": "Seonwoo",
      "🔥 승급 BOSS 예린 · 네트 마스터!": "🔥 Promotion BOSS Yerin · Net Master!",
      "🔥 승급 BOSS 아영 · 철벽 리시버!": "🔥 Promotion BOSS Ayoung · Ironwall Receiver!",
      "🔥 승급 BOSS 유키 · 스매시 헌터!": "🔥 Promotion BOSS Yuki · Smash Hunter!",
      "🔥 승급 BOSS 선우 · 스매시 헌터!": "🔥 Promotion BOSS Seonwoo · Smash Hunter!",
      "🔥 승급 BOSS 세아 · 코트 지배자!": "🔥 Promotion BOSS Seah · Court Ruler!",
      "🏆 최종 보스 선우 · 전설 챔피언!": "🏆 Final Boss Seonwoo · Legend Champion!",
      "🏆 최종 보스 유키 · 전설 챔피언!": "🏆 Final Boss Yuki · Legend Champion!",
      "전 스킨 보유 · 대체 골드 지급": "All skins owned · bonus gold instead",
      "리그 라이벌": "League rival",
    };
    for (var k13 in ADD13) { if (Object.prototype.hasOwnProperty.call(ADD13, k13) && !Object.prototype.hasOwnProperty.call(DICT, k13)) DICT[k13] = ADD13[k13]; }
  })();

  /* v1.29.24 — EN 4차 스캔: 훈련 결과 · 레벨업 · 온보딩/튜토리얼 팁 · 동적 토스트 */
  (function () {
    var ADD13 = {
      "목숨 소진 · 훈련 종료": "Out of lives · Training ended",
      "훈련 종료": "Training ended",
      "훈련 완주": "Training complete",
      "훈련 중도 종료": "Training stopped",
      "성공 수": "Successes",
      "최다 콤보": "Best combo",
      "최고 구속": "Top speed",
      "획득 코인": "Coins earned",
      "타구 코인": "Shot coins",
      "완주 보너스": "Clear bonus",
      "입장료": "Entry fee",
      "순수익 코인": "Net coins",
      "획득 EXP": "EXP earned",
      "일반 경기 대비": "vs normal match",
      "LV 100 만렙 달성 보상": "LV 100 max-level reward",
      "레벨 남음": "levels left",
      "조이스틱": "Joystick",
      "빛나는 원으로 이동!": "Move to the glowing ring!",
      "왼쪽 조이스틱을 밀어 빛나는 원으로!": "Push the left joystick toward the glowing ring!",
      "↑ 위로 툭!": "↑ Gentle flick up!",
      "위로 툭! 한 번 그으면 서브 성공": "Flick up once to serve",
      "천천히 · 아무 방향!": "Slow · any direction!",
      "느린 공을 1번 넘기면 끝!": "Return the slow shuttle once and you're done!",
      "느린 공 — 아무 방향으로 1번만 넘기면 돼요!": "Slow shuttle — just return it once in any direction!",
      "↓ 아래로 쫙!": "↓ Swing down!",
      "높이 뜬 찬스 공 — 아래로 촥!": "A high chance ball — smash it down!",
      "좋아요! 다음으로!": "Nice! Next!",
      "쾅! 스매시 성공!": "Boom! Smash success!",
      "나이스! 서브 성공!": "Nice! Serve success!",
      "↑ 위로 길게 그어요!": "↑ Swipe up longer!",
      "괜찮아요 · 더 느린 공!": "It's okay · a slower shuttle!",
      "좋아요! 빛나는 원에 도착!": "Nice! You reached the glowing ring!",
      "좋아요! 잘 움직였어요!": "Nice! Well moved!",
      "첫 90초 — 환영합니다!": "First 90 seconds — welcome!",
      "4단계 초간단 튜토리얼 → 상자 개봉 → 가방에서 파츠 장착, 60초면 끝!": "4-step quick tutorial → open a chest → equip a part from the Bag — done in 60 seconds!",
      "튜토리얼 시작 ▶": "Start tutorial ▶",
      "첫 승리 보상 상자를 열어요": "Open your first win reward chest",
      "파츠 1탭 장착": "1-tap part equip",
      "🎒 가방 열기": "🎒 Open Bag",
      "스킨을 장착했어요": "Skin equipped",
      "장착할 수 없어요": "Can't equip that",
    };
    for (var k13 in ADD13) { if (Object.prototype.hasOwnProperty.call(ADD13, k13) && !Object.prototype.hasOwnProperty.call(DICT, k13)) DICT[k13] = ADD13[k13]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */

  /* >>> v1.29.24 DICT 추가 — BEGIN (라켓 랩 · 오늘의 상점 · 바디 라벨 EN 잔존 한국어 0) */
  (function () {
    var ADD19 = {
      "스텔스 카본": "Stealth Carbon",
      "아크 화이트": "Arc White",
      "로열 네이비": "Royal Navy",
      "파이어 레드": "Fire Red",
      "오닉스 티타늄": "Onyx Titanium",
      "글레이셔 블루": "Glacier Blue",
      "에메랄드 티탄": "Emerald Titan",
      "미드나잇 바이올렛": "Midnight Violet",
      "로즈 쿼츠": "Rose Quartz",
      "딥 틸 티탄": "Deep Teal Titan",
      "코퍼 브론즈": "Copper Bronze",
      "매트 실버": "Matte Silver",
      "셀레스티얼 오팔": "Celestial Opal",
      "포레스트 카본": "Forest Carbon",
      "코발트 카본": "Cobalt Carbon",
      "크림슨 카본": "Crimson Carbon",
      "스카이 블루": "Sky Blue",
      "화이트": "White",
      "코발트 블루": "Cobalt Blue",
      "핑크": "Pink",
      "크림슨": "Crimson",
      "미드나잇 블랙": "Midnight Black",
      "아이스 블루": "Ice Blue",
      "바이올렛": "Violet",
      "에메랄드": "Emerald",
      "아쿠아": "Aqua",
      "코퍼": "Copper",
      "티타늄 그레이": "Titanium Gray",
      "네온 오렌지": "Neon Orange",
      "스타라이트 프리즘": "Starlight Prism",
      "에메랄드 나노": "Emerald Nano",
      "클라우드 화이트": "Cloud White",
      "네온 라임": "Neon Lime",
      "파스텔 민트": "Pastel Mint",
      "코랄 핑크": "Coral Pink",
      "퍼플": "Purple",
      "타월 베이지": "Towel Beige",
      "투톤 네온": "Duotone Neon",
      "로즈 핑크": "Rose Pink",
      "선셋 오렌지": "Sunset Orange",
      "로열 오로라": "Royal Aurora",
      "네온 투톤": "Neon Duotone",
      "민트 쿠션": "Mint Cushion",
      "코발트 타월": "Cobalt Towel",
      "크림슨 타월": "Crimson Towel",
      "에메랄드 타월": "Emerald Towel",
      "X자 셔틀": "X-Shuttle",
      "번개": "Lightning",
      "왕관": "Crown",
      "셔틀콕": "Shuttlecock",
      "챔피언 스타": "Champion Star",
      "스피드 윙": "Speed Wing",
      "깃털 아크": "Feather Arc",
      "스타 크라운": "Star Crown",
      "에메랄드 크레스트": "Emerald Crest",
      "코발트 크레스트": "Cobalt Crest",
      "크림슨 크레스트": "Crimson Crest",
      "클라우드 크레스트": "Cloud Crest",
      "체전 메달": "Tournament Medal",
      "30일 출석": "30-Day Attendance",
      "연속 7일": "7-Day Streak",
      "에이스": "Ace",
      "심해 진주": "Deep Sea Pearl",
      "프리즘 코멧": "Prism Comet",
      "골드 셔틀 참": "Gold Shuttle Charm",
      "번개 태그": "Lightning Tag",
      "구름 참": "Cloud Charm",
      "스파크 전기": "Spark Electric",
      "블레이즈 오라": "Blaze Aura",
      "챔피언 프리즘": "Champion Prism",
      "불꽃 스매시": "Flame Smash",
      "얼음 스매시": "Ice Smash",
      "번개 셔틀": "Thunder Shuttle",
      "골드 번개": "Gold Bolt",
      "보이드 스파크": "Void Spark",
      "에메랄드 윈드": "Emerald Wind",
      "스노우 스톰": "Snow Storm",
      "아쿠아 리플": "Aqua Ripple",
      "용암 균열": "Magma Rift",
      "셀레스티얼 프리즘": "Celestial Prism",
      "내 라켓 진화": "My racket evolution",
      "기본 라켓": "Basic racket",
      "오라 없음": "No aura",
      "기본 카본": "Basic Carbon",
      "네온 스트라이커": "Neon Striker",
      "착용중": "Equipped",
      "상자에서 획득": "From chests",
      "코인으로 진화하면 오라·타구음이 화려해지고, 점프 스매시 각도와 구속이 실제로 조금씩 세집니다. 장착한 스킨 외형은 그대로 유지됩니다.": "Evolving with coins makes the aura and hit sound flashier and slightly sharpens jump-smash angle and shuttle speed. Your equipped skin look stays the same.",
      "프레임·거트·그립·스텐실·참·효과 같은 외형은 [프리셋]·[부위별] 탭과 🎒 가방의 라켓 스킨에서 바꿀 수 있어요. 진화 단계는 그 위에 얹힙니다.": "Frame, string, grip, stencil, charm and effect looks can be changed in the [Preset] and per-part tabs or in 🎒 Bag racket skins. The evolution stage is applied on top.",
      "프리셋은 보유한 스킨만 입혀요. 아직 없는 스킨은 상자에서 획득하면 바로 입을 수 있어요.": "Presets only apply skins you own. Skins you don't have yet can be worn as soon as you get them from chests.",
      "일반 파츠 1개": "# Common part",
      "고급 파츠 1개": "# Fine part",
      "레어 파츠 1개": "# Rare part",
      "에픽 파츠 1개": "# Epic part",
      "전설 파츠 1개": "# Legend part",
      "레전드 파츠 1개": "# Legend part",
      "히든 파츠 1개": "# Hidden part",
    };
    for (var k19 in ADD19) { if (Object.prototype.hasOwnProperty.call(ADD19, k19) && !Object.prototype.hasOwnProperty.call(DICT, k19)) DICT[k19] = ADD19[k19]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (EN 복수형 문구 마감 · 전술 미션 · 3D 뷰어 스킨 설명·힌트 EN) */
  (function () {
    var ADD21 = {
      "무범실 5연속": "5 clean points in a row",
      "범실 없이 연속 5득점 달성": "Score 5 points in a row without an error",
      "3구 압박 15회": "3-shot pressure ×15",
      "내 서브 후 3구 이내 득점": "Score within 3 shots of your own serve",
      "코너 흔들기 20회": "Corner switch ×20",
      "서로 다른 코너 2곳을 찌른 뒤 대각 마무리": "Hit 2 different corners, then finish cross-court",
      "수비→역습 10회": "Defense → counter ×10",
      "상대 스매시 2회를 받아낸 뒤 득점": "Return 2 opponent smashes, then score",
      "드래그로 360° 회전 · 톡 치면 스매시 (셔틀릭스 3D와 같은 조작)": "Drag to spin #° · tap to smash (same controls as Shuttlix #D)",
      "🔒 아직 없는 스킨 — 상자에서 획득하면 장착할 수 있어요 · 드래그로 360° 회전": "🔒 Skin not owned yet — get it from a chest to equip · drag to spin #°",
      "아웃 예상 0.0m": "Out · #m",
      "시전 중...": "Casting…",
      "챔피언 골드 프레임 · 골드 거트·그립 · 번개·골드 번개": "Champion Gold frame · Gold string & grip · Lightning · Gold Bolt",
      "금빛 프레임에 골드 거트·그립, 번개 스텐실과 골드 번개 오라가 어울리는 우승자 스킨": "A winner's skin pairing a golden frame with gold string and grip, a lightning stencil and a Gold Bolt aura",
      "파이어 레드 프레임 · 크림슨 거트 · 코랄 그립 · 스피드 윙 라인": "Fire Red frame · Crimson string · Coral grip · Speed Wing line",
      "붉은 프레임과 크림슨 거트, 코랄 그립에 스피드 윙 라인을 얹은 고급 투톤 스킨": "A premium two-tone skin: a red frame, crimson string and coral grip topped with a Speed Wing line",
      "아크 화이트 프레임 · 아이스 블루 거트 · 스카이 블루 그립 · 깃털 아크": "Arc White frame · Ice Blue string · Sky Blue grip · Feather Arc",
      "아크 화이트 프레임에 아이스 블루 거트와 깃털 아크가 서리처럼 내려앉은 스킨": "An Arc White frame with Ice Blue string and a Feather Arc settling like frost",
      "오닉스 티타늄 프레임 · 미드나잇 블랙 거트·그립 · 보이드 스파크": "Onyx Titanium frame · Midnight Black string & grip · Void Spark",
      "검은 티타늄 프레임과 미드나잇 블랙 거트, 보랏빛 보이드 스파크가 감도는 스킨": "A black titanium frame with Midnight Black string and a violet Void Spark shimmering around it",
      "딥 틸 티탄 프레임 · 아쿠아 거트·그립 · 아쿠아 리플": "Deep Teal Titan frame · Aqua string & grip · Aqua Ripple",
      "깊은 바다빛 틸 프레임에 아쿠아 거트·그립, 물결 파문 오라가 퍼지는 스킨": "A deep sea-teal frame with aqua string and grip and an Aqua Ripple aura spreading outward",
      "코퍼 브론즈 프레임 · 코퍼 거트·그립 — 장식 없는 매트 단색": "Copper Bronze frame · Copper string & grip — plain matte solid",
      "구리빛 프레임과 코퍼 거트·그립만으로 승부하는 일반 등급 매트 단색 스킨": "A Common-grade matte solid skin that wins on its copper frame and copper string and grip alone",
      "오닉스 티타늄 프레임 · 미드나잇 블랙 거트 · 바이올렛 그립 · 번개 셔틀 오라": "Onyx Titanium frame · Midnight Black string · Violet grip · Thunder Shuttle aura",
      "보랏빛 번개가 어둠 속에서 라켓으로 떨어지는 히든 스킨": "A Hidden skin where violet lightning strikes down onto the racket out of the dark",
      "글레이셔 블루 프레임 · 화이트 거트·그립 · 깃털 아크 · 심해 진주 · 스노우 스톰": "Glacier Blue frame · White string & grip · Feather Arc · Deep Sea Pearl · Snow Storm",
      "쇼룸 전체에 눈보라가 몰아치고 바닥이 얼어붙는 히든 스킨": "A Hidden skin where a blizzard sweeps the whole showroom and the floor freezes over",
      "파이어 레드 프레임 · 크림슨 거트·그립 · 왕관 스텐실 · 불꽃 스매시": "Fire Red frame · Crimson string & grip · Crown stencil · Flame Smash",
      "바닥에서 불꽃 기둥이 솟아오르고 불티가 흩날리는 히든 스킨": "A Hidden skin where pillars of flame rise from the floor and sparks scatter in the air",
      "에메랄드 티탄 프레임·그립 · 형광 라임 거트 · 에메랄드 윈드": "Emerald Titan frame & grip · Neon Lime string · Emerald Wind",
      "라켓 둘레로 바람 링이 돌고 초록 소용돌이가 솟는 히든 스킨": "A Hidden skin where wind rings circle the racket and a green whirlwind rises",
      "아크 화이트 프레임 · 골드 거트·그립 · 챔피언 스타 · 체전 메달 · 챔피언 프리즘": "Arc White frame · Gold string & grip · Champion Star · Tournament Medal · Champion Prism",
      "금가루가 눈처럼 내리고 챔피언 메달이 빛나는 히든 스킨": "A Hidden skin where gold dust falls like snow and a champion's medal shines",
      "스텔스 카본 프레임 · 형광 라임 거트 · 파스텔 민트 그립 · 번개 · 스피드 링": "Stealth Carbon frame · Neon Lime string · Pastel Mint grip · Lightning · Speed Ring",
      "스텔스 카본 프레임에 라임 거트와 민트 그립, 스피드 링이 도는 히든 스킨": "A Hidden skin with a Stealth Carbon frame, lime string and mint grip spinning a Speed Ring",
      "미드나잇 바이올렛 프레임·거트 · 로열 오로라 그립 · 오로라": "Midnight Violet frame & string · Royal Aurora grip · Aurora",
      "라켓 뒤로 초록·보라 오로라 커튼이 흐르는 히든 스킨": "A Hidden skin with a green and violet aurora curtain flowing behind the racket",
      "딥 틸 티탄 프레임 · 아쿠아 거트 · 코발트 타월 그립 · 심해 진주 · 아쿠아 리플": "Deep Teal Titan frame · Aqua string · Cobalt Towel grip · Deep Sea Pearl · Aqua Ripple",
      "라켓 아래로 물결이 번지고 진주빛 물방울이 떠오르는 히든 스킨": "A Hidden skin where ripples spread beneath the racket and pearl-like droplets float up",
      "코퍼 브론즈 프레임·거트 · 크림슨 타월 그립 · 용암 균열": "Copper Bronze frame & string · Crimson Towel grip · Magma Rift",
      "바닥이 갈라지고 용암 불티가 라켓을 감싸는 히든 스킨": "A Hidden skin where the floor cracks open and magma sparks wrap around the racket",
      "셀레스티얼 오팔 프레임 · 스타라이트 거트 · 로열 오로라 그립 · 스타 크라운 · 셀레스티얼 프리즘": "Celestial Opal frame · Starlight string · Royal Aurora grip · Star Crown · Celestial Prism",
      "라켓을 감싸 올라가는 별빛 리본이 왕관처럼 빛나는 최상위 히든 스킨": "The top Hidden skin: a ribbon of starlight winding up the racket shines like a crown",
      "에메랄드 티탄 프레임 · 에메랄드 나노 거트 · 에메랄드 타월 그립 · 에메랄드 크레스트 · 에메랄드 윙 · 에메랄드 윈드": "Emerald Titan frame · Emerald Nano string · Emerald Towel grip · Emerald Crest · Emerald Wing · Emerald Wind",
      "에메랄드 프레임과 크레스트·윙 참을 한 벌로 맞춘 깃털 스킨": "A feather skin that matches an emerald frame with Emerald Crest and wing charms as one set",
      "코발트 카본 프레임 · 코발트 블루 거트 · 코발트 타월 그립 · 코발트 크레스트 · 코발트 윙 · 스피드 링": "Cobalt Carbon frame · Cobalt Blue string · Cobalt Towel grip · Cobalt Crest · Cobalt Wing · Speed Ring",
      "짙은 코발트 카본에 아이스 실버 깃털 참이 시원하게 얹힌 스킨": "A deep cobalt carbon frame with cool ice-silver feather charms on top",
      "크림슨 카본 프레임 · 크림슨 거트 · 크림슨 타월 그립 · 크림슨 크레스트 · 크림슨 윙 · 블레이즈 오라": "Crimson Carbon frame · Crimson string · Crimson Towel grip · Crimson Crest · Crimson Wing · Blaze Aura",
      "크림슨 카본과 핑크 실버 깃털이 타오르는 공격형 스킨": "An attacking skin with crimson carbon and pink-silver feathers blazing",
      "미드나잇 바이올렛 프레임 · 바이올렛 거트·그립 · 바이올렛 크레스트 · 프리즘 코멧 · 오로라": "Midnight Violet frame · Violet string & grip · Violet Crest · Prism Comet · Aurora",
      "바이올렛 방패 문장과 연보라 오로라가 감도는 에픽 스킨": "An Epic skin with a violet shield emblem and a pale violet aurora shimmering around it",
      "스카이 블루 프레임 · 클라우드 화이트 거트 · 스카이 그립 · 클라우드 크레스트 · 구름 참 · 스카이 클라우드": "Sky Blue frame · Cloud White string · Sky grip · Cloud Crest · Cloud Charm · Sky Cloud",
      "맑은 하늘빛 프레임 위로 구름 솜털과 바람 링이 맴도는 구름·바람 테마 스킨": "A cloud-and-wind themed skin where fluffy clouds and wind rings circle a clear sky-blue frame",
      "코퍼 프레임 · 코퍼 거트 · 블랙 그립 — 장식 없는 매트 단색": "Copper frame · Copper string · Black grip — plain matte solid",
      "이제 막 피어나는 불씨처럼 구리빛 한 줄기만 남긴 일반 등급 매트 스킨": "A Common-grade matte skin with just one copper streak, like an ember about to catch",
      "로열 네이비 프레임 · 아쿠아 거트 · 아이스 블루 그립 — 매트 단색": "Royal Navy frame · Aqua string · Ice Blue grip — matte solid",
      "이슬 맺힌 아침처럼 짙은 네이비 위에 아쿠아 거트 한 줌 — 물 속성 진화의 시작": "A touch of aqua string on deep navy like a dewy morning — the start of the water evolution line",
      "아크 화이트 프레임 · 아이스 블루 거트 · 민트 쿠션 그립 — 매트 단색": "Arc White frame · Ice Blue string · Mint Cushion grip — matte solid",
      "추운 아침 창가에 낀 성에처럼 흰 프레임과 아이스 거트만으로 맑게 번지는 스킨": "A skin that glows clear with just a white frame and ice string, like frost on a cold morning window",
      "스텔스 카본 프레임 · 형광 라임 거트 · 에메랄드 그립 — 매트 단색": "Stealth Carbon frame · Neon Lime string · Emerald grip — matte solid",
      "코트 위로 스치는 산들바람처럼 검은 카본에 라임 거트 하나만 얹은 스킨": "A skin with just a lime string on black carbon, like a breeze brushing across the court",
      "스텔스 카본 프레임 · 화이트 거트 · 화이트 그립 — 매트 단색": "Stealth Carbon frame · White string · White grip — matte solid",
      "밤하늘 달빛처럼 검은 프레임에 화이트 거트·그립을 담백하게 올린 스킨": "A clean skin pairing white string and grip on a black frame, like moonlight in the night sky",
      "크림슨 카본 프레임 · 네온 오렌지 거트 · 크림슨 그립 · 스피드 윙 라인": "Crimson Carbon frame · Neon Orange string · Crimson grip · Speed Wing line",
      "붉은 프레임과 주황 거트의 투톤 대비, 헤드의 윙 라인이 불꽃처럼 번지는 고급 스킨": "A premium skin with red-frame and orange-string contrast and a wing line spreading like flame across the head",
      "딥 틸 티탄 프레임 · 아쿠아 거트 · 아이스 블루 그립 · 깃털 아크 라인": "Deep Teal Titan frame · Aqua string · Ice Blue grip · Feather Arc line",
      "깊은 틸 프레임과 아쿠아 거트가 파도처럼 겹치고 깃털 아크가 물결을 그리는 고급 스킨": "A premium skin where a deep teal frame and aqua string layer like waves and a Feather Arc draws the ripples",
      "글레이셔 블루 프레임 · 아이스 블루 거트 · 민트 쿠션 그립 · 깃털 아크 라인": "Glacier Blue frame · Ice Blue string · Mint Cushion grip · Feather Arc line",
      "얼음빛 프레임 위에 서리 결정 같은 깃털 아크 라인이 핀 고급 스킨": "A premium skin with a frost-crystal Feather Arc line in bloom over an icy frame",
      "에메랄드 티탄 프레임 · 에메랄드 거트 · 네온 투톤 그립 · 스피드 윙 라인": "Emerald Titan frame · Emerald string · Neon Duotone grip · Speed Wing line",
      "에메랄드 프레임과 네온 투톤 그립이 돌풍처럼 맞물리는 고급 스킨": "A premium skin where an emerald frame and Neon Duotone grip mesh like a gust",
      "코퍼 브론즈 프레임 · 골드 거트 · 선셋 그립 · 스피드 윙 라인": "Copper Bronze frame · Gold string · Sunset grip · Speed Wing line",
      "해가 막 떠오를 때의 구리·금·주황 세 겹이 한 줄기 윙 라인으로 이어지는 고급 스킨": "A premium skin linking the copper, gold and orange of sunrise in one wing line",
      "로열 네이비 프레임 · 화이트 거트 · 퍼플 그립 — 장식 없는 매트 단색": "Royal Navy frame · White string · Purple grip — plain matte solid",
      "짙은 네이비 프레임에 화이트 거트 한 줄 — 가장 차분한 일반 등급 매트 스킨": "One white string on a deep navy frame — the calmest Common-grade matte skin",
      "아크 화이트 프레임 · 클라우드 화이트 거트 · 타월 베이지 그립 — 매트 단색": "Arc White frame · Cloud White string · Towel Beige grip — matte solid",
      "아이보리처럼 부드러운 흰 프레임과 클라우드 거트가 담백하게 어울리는 일반 등급 스킨": "A Common-grade skin where an ivory-soft white frame and Cloud White string pair cleanly",
      "포레스트 카본 프레임 · 에메랄드 거트 · 파스텔 민트 그립 — 매트 단색": "Forest Carbon frame · Emerald string · Pastel Mint grip — matte solid",
      "깊은 숲빛 카본 위에 세이지빛 에메랄드 거트와 민트 그립이 은은하게 얹힌 스킨": "A deep forest-carbon frame softly layered with sage-like emerald string and a mint grip",
      "코발트 카본 프레임 · 티타늄 그레이 거트 · 투톤 네온 그립 — 매트 단색": "Cobalt Carbon frame · Titanium Gray string · Duotone Neon grip — matte solid",
      "짙은 코발트 카본에 티타늄 그레이 거트를 맞춘 강철 같은 일반 등급 스킨": "A steel-like Common-grade skin pairing deep cobalt carbon with a Titanium Gray string",
      "포레스트 카본 프레임 · 에메랄드 나노 거트 · 에메랄드 타월 그립 — 매트 단색": "Forest Carbon frame · Emerald Nano string · Emerald Towel grip — matte solid",
      "깊은 숲빛 포레스트 카본과 에메랄드 나노 거트가 차분하게 이어지는 스킨": "Deep forest-green Forest Carbon flows calmly into an Emerald Nano string",
      "매트 실버 프레임 · 코퍼 거트 · 타월 베이지 그립 · 깃털 아크 라인": "Matte Silver frame · Copper string · Towel Beige grip · Feather Arc line",
      "모래빛 실버 프레임과 코퍼 거트, 타월 그립이 따뜻하게 맞물리는 고급 스킨": "A premium skin where a sand-toned silver frame, copper string and towel grip warm each other up",
      "스텔스 카본 프레임 · 티타늄 그레이 거트 · 투톤 네온 그립 · 번개 라인": "Stealth Carbon frame · Titanium Gray string · Duotone Neon grip · Lightning line",
      "짙은 슬레이트 카본과 티타늄 거트의 대비, 번개 라인이 번개의 인상을 더하는 고급 스킨": "A premium skin contrasting dark slate carbon with titanium string, with a Lightning line adding a thunderous look",
      "로즈 쿼츠 프레임 · 네온 오렌지 거트 · 선셋 오렌지 그립 · 스피드 윙 라인": "Rose Quartz frame · Neon Orange string · Sunset Orange grip · Speed Wing line",
      "노을진 하늘처럼 로즈·오렌지가 겹치고 윙 라인이 부드럽게 흐르는 고급 스킨": "A premium skin where rose and orange layer like a sunset sky and a wing line flows gently",
      "매트 실버 프레임 · 아이스 블루 거트 · 아쿠아 그립 · 깃털 아크 라인": "Matte Silver frame · Ice Blue string · Aqua grip · Feather Arc line",
      "실버 프레임 위에 아이스 거트와 깃털 아크가 서리처럼 내려앉은 고급 스킨": "A premium skin with ice string and a Feather Arc settling like frost on a silver frame",
      "로즈 쿼츠 프레임 · 핑크 거트 · 로즈 핑크 그립 · 셔틀콕 라인": "Rose Quartz frame · Pink string · Rose Pink grip · Shuttlecock line",
      "봄 벚꽃처럼 분홍빛이 겹겹이 번지고 셔틀콕 라인이 얹힌 고급 스킨": "A premium skin where pink layers bloom like spring cherry blossoms with a shuttlecock line on top",
      "코발트 카본 프레임 · 코발트 블루 거트 · 네온 라임 그립 · 깃털 아크 · 스피드 링": "Cobalt Carbon frame · Cobalt Blue string · Neon Lime grip · Feather Arc · Speed Ring",
      "짙은 코발트 카본에 아이스 실버 깃털 라인과 스피드 링이 깔끔하게 도는 레어 스킨": "A Rare skin where an ice-silver feather line and a Speed Ring turn cleanly around deep cobalt carbon",
      "로즈 쿼츠 프레임 · 핑크 거트 · 퍼플 그립 · 스피드 윙 라인 · 꽃잎 오라": "Rose Quartz frame · Pink string · Purple grip · Speed Wing line · Petal aura",
      "로즈 쿼츠 프레임에 핑크 거트, 꽃잎 오라가 잔잔하게 번지는 레어 스킨": "A Rare skin with pink string on a Rose Quartz frame and a petal aura spreading softly",
    };
    for (var k21 in ADD21) { if (Object.prototype.hasOwnProperty.call(ADD21, k21) && !Object.prototype.hasOwnProperty.call(DICT, k21)) DICT[k21] = ADD21[k21]; }
  })();
  /* >>> v1.29.24 DICT 추가 — BEGIN */
  /* v1.29.24 — ⑥ 상점 3D 미리 입어보기 · ④ 가방 내 파츠 탭 · ① 인터벌 슬림 배너 문구 (ko → en) */
  (function () {
    var ADD23 = {
      "체력 20% 회복 · 숨 고르기": "Stamina +20% · catch your breath",
      "INTERVAL 1/2 · 물 마시기": "INTERVAL 1/2 · Drink water",
      "INTERVAL 2/2 · 땀 닦기": "INTERVAL 2/2 · Wipe sweat",
      "1 물 마시기": "1 Drink water",
      "2 땀 닦기": "2 Wipe sweat",
      "물 마시기": "Drink water",
      "땀 닦기": "Wipe sweat",
      "체력 20% 회복 · 곧 다음 랠리": "Stamina +20% · next rally soon",
      "내 파츠": "My Parts",
      "보유 0 / 172": "Owned # / #",
      "아직 보유한 파츠가 없어요": "No parts owned yet",
      "상자나 상점에서 파츠를 모아보세요!": "Collect parts from chests or the shop!",
      "이 부위의 보유 파츠가 아직 없어요 — 상자나 상점에서 모아보세요!": "No owned parts of this type yet — collect them from chests or the shop!",
      "전체": "All",
      "장착하기": "Equip",
      "🧩 카드를 탭하면 바로 장착 · 장착 중인 카드를 다시 탭하면 해제(기본 파츠로) · 🔍 3D로 보기로 그 스킨 전체를 360° 확인": "🧩 Tap a card to equip · tap an equipped card again to unequip (default part) · 🔍 View in 3D to see the whole skin in 360°",
      "파츠 부위 필터": "Part type filter",
      "내 라켓 + 이 파츠": "My racket + this part",
      "🔍 3D 미리 입어보기": "🔍 3D Try-On",
      "3D 미리 입어보기": "3D Try-On",
      "지금 장착한 라켓에 끼워 미리 봐요": "preview it on your equipped racket",
      "👆 드래그로 360° 회전": "👆 Drag to rotate 360°",
      "🏸 스매시 테스트": "🏸 Smash test",
      "↺ 시점": "↺ Reset view",
      "능력치 변화 없음 · 외형 파츠": "No stat change · cosmetic part",
      "변화 없음": "No change",
      "✓ 보유 중": "✓ Owned",
      "구매하기": "Buy",
      "바로 장착": "Equip now",
      "구매 완료! 바로 장착하거나 가방 > 내 파츠에서도 장착할 수 있어요": "Purchased! Equip it now, or later from Bag > My Parts",
      "3D 라켓 미리보기": "3D racket preview",
      "이속": "Speed",
      "스매시 테스트": "Smash test",
      "🪙 골드가 부족해요 · 필요 0 / 보유 0": "🪙 Not enough gold · need # / have #",
      "🔑 열쇠가 부족해요 · 필요 🔑 0 / 보유 0": "🔑 Not enough keys · need 🔑 # / have #",
    };
    for (var k23 in ADD23) { if (Object.prototype.hasOwnProperty.call(ADD23, k23) && !Object.prototype.hasOwnProperty.call(DICT, k23)) DICT[k23] = ADD23[k23]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */
  /* >>> v1.29.24 DICT 추가 — BEGIN (튜토리얼 전면 재제작: 5구질 진행 바·힌트 · 3막 스포트라이트 말풍선 · 가격표 통일 문구) */
  (function () {
    var ADD24 = {
      "위로 쓱!": "Flick up!",
      "위로 깊게 쭉!": "Up, deep, long!",
      "앞으로 살살 톡!": "Gently tap front!",
      "낮은 공, 아래에서 위로!": "Low ball, up from below!",
      "높이 뜬 찬스볼, 아래로 팍!": "Smash it down!",
      "쾅!": "BOOM!",
      "스매시 성공!": "Smash!",
      "↑ 위로 길게 그어요!": "↑ Swipe up, long!",
      "아래에서 위로 크게 그어요!": "Swipe up big from below!",
      "조금 더 세게, 길게!": "A bit stronger and longer!",
      "살살! 힘 빼고 톡!": "Gently! Ease off and tap!",
      "살살 위로 톡!": "Gently tap upward!",
      "아래에서 위로 길게!": "Up, long, from below!",
      "조금만 더 세게, 길게!": "A bit stronger and longer!",
      "↓ 아래로 세게!": "↓ Down, hard!",
      "조금 더 세게!": "A bit stronger!",
      "↓ 아래로 쾅!": "↓ Smash it down!",
      "괜찮아요, 더 느린 공으로 한 번 더!": "No worries — one more, slower!",
      "방금 받은 상자를 눌러 열어 보세요!": "Tap the chest you just got to open it!",
      "🎒 가방에서 받은 파츠를 장착해 보세요!": "🎒 Equip the part you got in the Bag!",
      "🧩 내 파츠 탭을 눌러요!": "🧩 Tap the My Parts tab!",
      "👆 받은 파츠를 눌러 바로 장착!": "👆 Tap the part you got to equip it!",
      "🎉 준비 완료! 이제 D조 매치에 도전해 보세요!": "🎉 All set! Now try a League D match!",
      "튜토리얼을 건너뛰었어요 — 로비에서 자유롭게 플레이해요!": "Tutorial skipped — play freely from the lobby!",
      "🎉 첫 튜토리얼 완료! 이제 시험해 보세요!": "🎉 First tutorial complete — give it a try!",
      "서브·클리어·드롭·언더·스매시 5구질": "Serve · Clear · Drop · Under · Smash — # shots",
      "5구질 모두 성공!": "All # shots cleared!",
      "5구질": "# shots",
      "5구질 다시 완주 성공!": "All # shots cleared again!"
    };
    for (var k24 in ADD24) { if (Object.prototype.hasOwnProperty.call(ADD24, k24) && !Object.prototype.hasOwnProperty.call(DICT, k24)) DICT[k24] = ADD24[k24]; }
  })();
  /* <<< v1.29.24 DICT 추가 — END */

  var HANGUL = /[\uac00-\ud7a3]/;
  var NUMRE = /\d[\d,\.]*/g;
  var PART = { '프레임': 'Frame', '거트': 'String', '그립': 'Grip', '샤프트': 'Shaft' };
  var ATTRS = ['placeholder', 'title', 'aria-label', 'alt'];

  /* 숫자 정규화 사전 — 원문의 숫자를 '#' 로 치환한 키 */
  var DIGIT = {};
  (function () {
    var keys = Object.keys(DICT);
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      if (!/\d/.test(k)) continue;
      var nk = k.replace(NUMRE, '#');
      if (!(nk in DIGIT)) DIGIT[nk] = DICT[k];
    }
  })();

  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }

  /* 자리표시 '#' 를 실제 숫자로 되돌리기 */
  function fill(tpl, s) {
    var nums = s.match(NUMRE) || [];
    var i = 0;
    return tpl.replace(/#/g, function () { return i < nums.length ? nums[i++] : ''; });
  }

  /* v1.29.24 — 사전 조회 + 숫자 자리표시('#') 채움.
   *   data-i18n 으로 바로 꽂히는 문자열("단식 11점" → "Singles # pts")도 '#' 가 그대로 노출되지 않게
   *   lookup() 과 같은 규칙으로 숫자를 되돌립니다. (이전 버전 영문 로비의 'Singles # pts' · '# shot types' 버그) */
  function dictVal(key) {
    if (!has(DICT, key)) return null;
    var e = DICT[key];
    if (e.indexOf('#') >= 0 && /\d/.test(key)) return fill(e, key);
    return e;
  }




  /* >>> v1.29.24 RULES — BEGIN */
  /* ============================================================
   * v1.29.24 — 동적 합성 문장 규칙 번역 (토스트·안내)
   *   이름·숫자가 끼워져 DICT 정확 일치로는 못 잡던 문장을 캡처 그룹별로
   *   재귀 조회해 번역합니다. (예: "🛒 썬더 골드 스킨 구매 완료! ..." )
   * ============================================================ */
  function trName(x) {
    if (x == null) return x;
    var pm = /^플레이어(\d+)$/.exec(x);
    if (pm) return 'Player' + pm[1];
    var am = /^(.+) AI$/.exec(x);
    if (am) { var ar = lookup(am[1], 1); if (ar != null) return ar + ' AI'; }
    var mt = /^(.+) 매치$/.exec(x);
    if (mt) { var mr = lookup(mt[1], 1); if (mr != null) return mr + ' match'; }
    var r = lookup(x, 1);
    if (r != null) return r;
    var sp = x.indexOf(' ');
    if (sp > 0) {
      var head = x.slice(0, sp), rest = x.slice(sp + 1);
      if (!HANGUL.test(head)) {
        var r2 = lookup(rest, 1);
        if (r2 != null) return head + ' ' + r2;
      }
    }
    return x;
  }
  function trTime(x) {
    var r = lookup(x, 1);
    if (r != null) return r;
    return String(x).replace(/(\d+)\s*시간/g, '$1h').replace(/(\d+)\s*분/g, '$1m').replace(/(\d+)\s*초/g, '$1s').replace(/\s*·\s*/g, ' ');
  }
  /* v1.29.24 — RULES11: 먼저 검사하는 고우선 규칙(1:1 온라인 런타임·연속 개봉 안내)
   *  기존 일반 규칙(^(.+)님과 1:1 대전$ 등)보다 먼저 매칭되어야 이름·숫자 합성 문장이 온전히 번역됩니다. */
  function trLoose(s) {
    var parts = String(s).split(' · '), out = [];
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      if (HANGUL.test(p)) { var t = translateText(p); out.push(t == null ? p : t); } else out.push(p);
    }
    return out.join(' · ');
  }
  /* v1.29.24 — RULES12: 연속 개봉 누적 · 빨리 보기 · 등급 기호 배지 · 온라인 복귀 (RULES11 보다 먼저) */

  /* v1.29.24 — RULES14: EN 5차 동적 문장(결과 성장 요약 · 도전/전술 시트 · 상점/연속 요약 aria-label) — RULES13 보다 먼저 검사 */
  function trRewardPart14(p) {
    var gm14 = /^(.+) \+ 🪙 ([\d,]+)G$/.exec(p);
    if (gm14) {
      var pre14 = gm14[1];
      var tpre14 = HANGUL.test(pre14) ? trReward14(pre14) : pre14;
      return tpre14 + ' + 🪙 ' + gm14[2] + 'G';
    }
    return HANGUL.test(p) ? (translateText(p) || p) : p;
  }
  function trReward14(x) {
    if (x == null) return x;
    var s14 = String(x);
    if (s14.indexOf(' · ') < 0) return trRewardPart14(s14);
    return s14.split(' · ').map(trRewardPart14).join(' · ');
  }
  var RULES14 = [
    /* 결과 화면 성장 요약 비트 */
    [/^스킬 조각 \+(\d+)장?$/, function (m) { return 'Skill shards +' + m[1]; }],
    [/^최고 레벨 · EXP ([\d,]+)$/, function (m) { return 'Max level · EXP ' + m[1]; }],
    [/^(\d+)연승 · 최고 (\d+)$/, function (m) { return m[1] + '-win streak · best ' + m[2]; }],
    /* 도전 시트 — 조별 트로피 범위 줄 · 보스 격파/승급 문장 */
    [/^(\d+ ~ [\d,]+ 🏆) · (친선 도전 · 트로피 변동 0 · 승리 시 🪙 (\d+)G)$/, function (m) { return m[1] + ' · Friendly challenge · no trophy change · 🪙 +' + m[3] + 'G on win'; }],
    [/^(\d+ ~ [\d,]+ 🏆) · (.+)$/, function (m) { return m[1] + ' · ' + translateText(m[2]); }],
    [/^보스 (.+) 격파 → (.+) 정식 승급 \+ (.+)$/, function (m) { return 'Defeat ' + trName(m[1]) + ' → promoted to ' + trName(m[2]) + ' + ' + trReward14(m[3]); }],
    [/^보스 (.+) 격파 → 정식 승급 \+ (.+)$/, function (m) { return 'Defeat ' + trName(m[1]) + ' → promoted + ' + trReward14(m[2]); }],
    [/^S조 최종 보스 (.+) 격파 관문$/, function (m) { return 'League S final boss ' + trName(m[1]) + ' clear gate'; }],
    [/^이기면 (.+)$/, function (m) { return 'Win for ' + trReward14(m[1]); }],
    [/^보상 (?!\d+종|\d+장)(.+)$/, function (m) { if (m[1].indexOf(' · ') >= 0) return null; return 'Reward ' + trReward14(m[1]); }],
    [/^(\S+) (.+ 박스) \+(\d+)$/, function (m) { return m[1] + ' ' + trName(m[2]) + ' +' + m[3]; }],
    [/^(.+) \+ 🪙 ([\d,]+)G$/, function (m) { return (HANGUL.test(m[1]) ? (translateText(m[1]) || m[1]) : m[1]) + ' + 🪙 ' + m[2] + 'G'; }],
    [/^(황금 칭호|칭호) (.+)$/, function (m) { return (m[1] === '황금 칭호' ? 'Golden title ' : 'Title ') + trName(m[2]); }],
    [/^🏆 (\d+) 도달$/, function (m) { return '🏆 Reach ' + m[1]; }],
    /* 상점 카드 aria-label — 상위 3등급 상자 · 오늘의 상점 · 내 상자 4칸 */
    [/^([●▲◆★♛✦]) (\d+)등급 · (일반|고급|레어|에픽|전설|레전드|히든) (.+) · 스킨 등장 (\d+)% · 🔑 (\d+) 필요 · 보유 🔑 (\d+) · (열쇠로 열기|열쇠 부족)$/, function (m) { return m[1] + ' Grade ' + m[2] + ' · ' + (m[3] === '전설' ? 'Legend' : trName(m[3])) + ' ' + trName(m[4]) + ' · Skin chance ' + m[5] + '% · Needs 🔑 ' + m[6] + ' · Have 🔑 ' + m[7] + ' · ' + (m[8] === '열쇠로 열기' ? 'Open with a key' : 'Not enough keys'); }],
    [/^오늘의 상점 (.+) (일반|고급|레어|에픽|레전드|히든) 파츠 · (보유 중|🔑 \d+|🪙 [\d,]+)$/, function (m) { return 'Daily shop ' + trName(m[1]) + ' ' + trName(m[2]) + ' part · ' + (m[3] === '보유 중' ? 'Owned' : m[3]); }],
    [/^오늘의 상점 (.+) (일반|고급|레어|에픽|레전드|히든) 스킨 · (보유 중|🪙 [\d,]+)$/, function (m) { return 'Daily shop ' + trName(m[1]) + ' ' + trName(m[2]) + ' skin · ' + (m[3] === '보유 중' ? 'Owned' : m[3]); }],
    [/^오늘의 상점 (.+) 조각 ×(\d+) · 🪙 ([\d,]+)$/, function (m) { return 'Daily shop ' + trName(m[1]) + ' shard ×' + m[2] + ' · 🪙 ' + m[3]; }],
    [/^(.+) · (탭해서 잠금해제|열 준비 완료!|[\d:]+ 남음) · (탭해서 열기|열쇠 \d+개로 바로 열기 · 보유 🔑 \d+|필요 🔑 \d+ \/ 보유 \d+ · 부족)$/, function (m) { return trName(m[1]) + ' · ' + (m[2] === '탭해서 잠금해제' ? 'Tap to unlock' : (m[2] === '열 준비 완료!' ? 'Ready to open!' : m[2].replace(' 남음', ' left'))) + ' · ' + translateText(m[3]); }],
    [/^열쇠 (\d+)개로 바로 열기 · 보유 🔑 (\d+)$/, function (m) { return 'Open now with 🔑 ×' + m[1] + ' · have 🔑 ' + m[2]; }],
    [/^필요 🔑 (\d+) \/ 보유 (\d+) · 부족$/, function (m) { return 'Need 🔑 ' + m[1] + ' / have ' + m[2] + ' · short'; }],
    /* 연속 요약·빨리 보기·하나 더 열기·상점 링크 aria-label */
    [/^⏩ 빨리 보기 · 남은 (\d+)장 한 번에 펼치기$/, function (m) { return '⏩ Show all · reveal ' + m[1] + (m[1] === '1' ? ' card' : ' cards') + ' at once'; }],
    [/^🔑 하나 더 열기 · (다음 상자: .+)$/, function (m) { return '🔑 Open one more · ' + translateText(m[1]); }],
    [/^상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 (\d+)개 상자$/, function (m) { return 'See keys and chests in Shop · ' + m[1] + (m[1] === '1' ? ' chest' : ' chests') + ' short on keys'; }],
    [/^빈 상자 칸 · 시합 승리로 상자 획득$/, function () { return 'Empty chest slot · win a match for a chest'; }],
    [/^(프레임|거트|그립|샤프트) 장착 중$/, function (m) { return trName(m[1]) + ' equipped'; }],
    [/^오늘의 전술 도전 (\d+)\/(\d+) · (눌러서 도전 보기|눌러서 전술 미션 보기) · 🔑 열쇠 받을 수 있어요$/, function (m) { return "Today's tactics " + m[1] + '/' + m[2] + ' · ' + (m[3] === '눌러서 도전 보기' ? 'tap to view' : 'tap to view cast missions') + ' · 🔑 key ready to claim'; }],
  ];
  /* v1.29.24 — RULES13: EN 4차 스캔 동적 문장(훈련 결과 수치 · 레벨업 남은 레벨 · 온보딩/튜토리얼) */
  var RULES13 = [
    [/^(.+) 발사기$/, function (m) { return trName(m[1]) + ' launcher'; }],
    [/^(\d+)회$/, function (m) { return m[1] + (m[1] === '1' ? ' time' : ' times'); }],
    [/^(\d+)콤보$/, function (m) { return m[1] + ' combo'; }],
    [/^([\d.]+)배$/, function (m) { return m[1] + '×'; }],
    [/^(.+) · (\d+)\/(\d+)타$/, function (m) { return trName(m[1]) + ' · ' + m[2] + '/' + m[3] + ' hits'; }],
    [/^명중 (\d+)\/(\d+)타$/, function (m) { return 'Hits ' + m[1] + '/' + m[2]; }],
    [/^입장료를 돌려받고 완주 보너스까지 받았습니다 · 같은 타수를 일반 경기에서 번 것보다 ([\d.]+)배 이득이에요$/, function (m) { return 'Entry fee refunded plus the clear bonus · ' + m[1] + '× better than earning the same hits in a normal match'; }],
    [/^목표 (\d+)타를 채우면 입장료 (\d+) 환급 \+ 완주 보너스 🪙(\d+) · 지금까지 순수익 ([+-]?\d+)$/, function (m) { return 'Fill ' + m[1] + ' hits to refund the ' + m[2] + ' entry fee + clear bonus 🪙' + m[3] + ' · net so far ' + m[4]; }],
    [/^· (\d+)레벨 남음 · 🎁 LV (\d+) (.+) 상자$/, function (m) { return '· ' + m[1] + (m[1] === '1' ? ' level' : ' levels') + ' left · 🎁 LV ' + m[2] + ' ' + trName(m[3]) + ' Chest'; }],
    [/^· (\d+)레벨 남음$/, function (m) { return '· ' + m[1] + (m[1] === '1' ? ' level' : ' levels') + ' left'; }],
    [/^(\d+)레벨 남음$/, function (m) { return m[1] + (m[1] === '1' ? ' level' : ' levels') + ' left'; }],
    [/^다음 🔑 열쇠 보상: LV (\d+) · (\d+)레벨 남음$/, function (m) { return 'Next 🔑 key reward: LV ' + m[1] + ' · ' + m[2] + (m[2] === '1' ? ' level' : ' levels') + ' to go'; }],
    [/^⭐ (.+) 3D 캐릭터 장착! 내 라켓 그대로 챙겨요$/, function (m) { return '⭐ ' + trName(m[1]) + ' 3D character equipped! Your racket comes along'; }],
  ];
  var RULES12 = [
    [/^⏩ 빨리 보기 · 남은 (\d+)장$/, function (m) { return '⏩ Show all · ' + m[1] + ' left'; }],
    [/^⏩ 빨리 보기$/, function () { return '⏩ Show all'; }],
    [/^보상 (\d+)종 확인 완료 · 연속 개봉 (\d+)회$/, function (m) { return 'Rewards reviewed: ' + m[1] + ' kinds · opened ' + m[2] + ' in a row'; }],
    [/^🔁 연속 개봉 (\d+)회$/, function (m) { return '🔁 Opened ' + m[1] + ' in a row'; }],
    [/^연속 개봉 (\d+)회 · 누적 (.+)$/, function (m) { return 'Opened ' + m[1] + ' in a row · total ' + trLoose(m[2]); }],
    [/^([●▲◆★♛✦]) (일반|고급|레어|에픽|레전드|히든) 등급$/, function (m) { return m[1] + ' ' + trName(m[2]) + ' grade'; }],
    [/^([●▲◆★♛✦]) (일반|고급|레어|에픽|레전드|히든)$/, function (m) { return m[1] + ' ' + trName(m[2]); }],
    [/^([●▲◆★♛✦]) (\d+)등급 · (.+)$/, function (m) { return m[1] + ' Grade ' + m[2] + ' · ' + trName(m[3]); }],
    [/^🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요$/, function () { return '🌐 Back online! 1:1 online matches are available again'; }],
  ];
  var RULES11 = [
    /* 1:1 온라인 런타임 상태 */
    [/^오프라인 상태예요\. 싱글·도장깨기·훈련장은 그대로 즐길 수 있어요$/, function () { return 'You are offline. Singles, rival challenges and training still work'; }],
    [/^트로피 범위 ±(\d+) · 내 🏆 (\d+)$/, function (m) { return 'Trophy range ±' + m[1] + ' · my 🏆 ' + m[2]; }],
    [/^닉네임 중복을 확인하는 중… ±(\d+) 트로피 상대를 찾는 중…$/, function (m) { return 'Checking nickname… Searching for opponents within ±' + m[1] + ' trophies…'; }],
    [/^닉네임 중복을 확인하는 중… 범위를 넓혀 ±(\d+) 상대를 찾는 중…$/, function (m) { return 'Checking nickname… Expanding search: opponents within ±' + m[1] + ' trophies…'; }],
    [/^닉네임 중복을 확인하는 중… 마지막 ±(\d+) 범위로 넓혀 찾는 중…$/, function (m) { return 'Checking nickname… Final search within ±' + m[1] + ' trophies…'; }],
    [/^±(\d+) 트로피 상대를 찾는 중…$/, function (m) { return 'Searching for opponents within ±' + m[1] + ' trophies…'; }],
    [/^범위를 넓혀 ±(\d+) 상대를 찾는 중…$/, function (m) { return 'Expanding search: opponents within ±' + m[1] + ' trophies…'; }],
    [/^마지막 ±(\d+) 범위로 넓혀 찾는 중…$/, function (m) { return 'Final search within ±' + m[1] + ' trophies…'; }],
    [/^같은 닉네임\((.+)\)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone in the queue is using the nickname (' + m[1] + ') — matching skipped · change your nickname'; }],
    [/^같은 닉네임 (.+) 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone in the queue is named ' + m[1] + ' — matching skipped · change your nickname'; }],
    [/^상대를 찾았어요! (.+)님과 1:1 대전$/, function (m) { return 'Opponent found! 1v1 with ' + m[1]; }],
    [/^두 사람 모두 준비 완료를 누르면 3·2·1 후 시작합니다\.$/, function () { return 'When both players press Ready the match starts after 3·2·1'; }],
    [/^5자리 방 코드를 입력해 주세요$/, function () { return 'Enter the 5-digit room code'; }],
    /* v1.29.24 — 상자 연속 개봉 · aria-live 안내 */
    [/^다음 상자: (.+) · 🔑 (\d+)개$/, function (m) { return 'Next chest: ' + trLoose(m[1]) + ' · 🔑 ' + m[2]; }],
    [/^다음 상자: (.+) · 무료$/, function (m) { return 'Next chest: ' + trLoose(m[1]) + ' · Free'; }],
    [/^상자 열림! 보상 (\d+)장$/, function (m) { return 'Chest opened! ' + m[1] + (m[1] === '1' ? ' reward' : ' rewards'); }],
    [/^보상 카드 (\d+)\/(\d+) · (.+)$/, function (m) { return 'Reward card ' + m[1] + '/' + m[2] + ' · ' + trLoose(m[3]); }],
    [/^보상 (\d+)종 확인 완료$/, function (m) { return 'Rewards reviewed: ' + m[1] + ' kinds'; }],
    [/^보상 (\d+)종: (.+)$/, function (m) { return 'Rewards x' + m[1] + ': ' + trLoose(m[2]); }],
    /* v1.29.24 — 로비 트로피 스트립 aria-label (미수령/다음 보상) */
    [/^👕 (.+) 유니폼 · (.+)$/, function (m) { return '👕 ' + trName(m[1]) + ' uniform · ' + trName(m[2]); }],
    /* v1.29.24 — 1:1 대기실 메타(방장/게스트 · 핑 Nms · 닉네임) 합성 문장 · 보너스 골드 카드 부제 */
    [/^(방장|게스트) · 핑 (\d+)ms · (.+)$/, function (m) { return (m[1] === '방장' ? 'Host' : 'Guest') + ' · Ping ' + m[2] + 'ms · ' + m[3]; }],
    [/^(방장|게스트) · 핑 측정 중 · (.+)$/, function (m) { return (m[1] === '방장' ? 'Host' : 'Guest') + ' · Measuring ping · ' + m[3]; }],
    [/^(방장|게스트) · 핑 (\d+)ms$/, function (m) { return (m[1] === '방장' ? 'Host' : 'Guest') + ' · Ping ' + m[2] + 'ms'; }],
    [/^(방장|게스트) · 핑 측정 중$/, function (m) { return (m[1] === '방장' ? 'Host' : 'Guest') + ' · Measuring ping'; }],
    [/^(방장|게스트) · (.+)$/, function (m) { return (m[1] === '방장' ? 'Host' : 'Guest') + ' · ' + m[2]; }],
    [/^골드 · 보너스 \+(\d+)$/, function (m) { return 'Gold · bonus +' + m[1]; }],
    [/^(.+) 조각 · 보너스 \+(\d+)$/, function (m) { return trName(m[1]) + ' shard · bonus +' + m[2]; }],
    [/^미수령 트로피 보상 (\d+)개 · 🏆(\d+) (.+) · 눌러서 트로피 로드 열기$/, function (m) { return 'Unclaimed trophy rewards: ' + m[1] + ' · 🏆' + m[2] + ' ' + trLoose(m[3]) + ' · Tap to open Trophy Road'; }],
    [/^다음 보상 🏆(\d+) (.+) · 눌러서 트로피 로드 열기$/, function (m) { return 'Next reward 🏆' + m[1] + ' ' + trLoose(m[2]) + ' · Tap to open Trophy Road'; }],
  ];
  var RULES = [
    [/^(.+) 장착! 경기 중에는 이 스킬 1개만 사용해요$/, function (m) { return trName(m[1]) + ' equipped! Only this skill can be used during a match'; }],
    [/^(.+) 해금! \(-🪙([\d,]+)\)$/, function (m) { return trName(m[1]) + ' unlocked! (-🪙' + m[2] + ')'; }],
    [/^(.+) Lv\.(\d+) 강화! \(-🪙([\d,]+)\)$/, function (m) { return trName(m[1]) + ' Lv.' + m[2] + ' upgraded! (-🪙' + m[3] + ')'; }],
    [/^(.+)은\(는\) 플레이어 Lv\.(\d+)에 해금돼요$/, function (m) { return trName(m[1]) + ' unlocks at player Lv.' + m[2]; }],
    [/^(.+) 조각이 부족해요 · (\d+)\/(\d+) \(상자에서 획득\)$/, function (m) { return trName(m[1]) + ' shards not enough · ' + m[2] + '/' + m[3] + ' (from chests)'; }],
    [/^코인이 부족해요 \(🪙?([\d,]+) 필요\)$/, function (m) { return 'Not enough coins (need 🪙' + m[1] + ')'; }],
    [/^(.+)은\(는\) 이미 최고 레벨이에요$/, function (m) { return trName(m[1]) + ' is already at max level'; }],
    [/^🎭 (.+) 장착! 인게임 감정표현 버튼으로 씁니다$/, function (m) { return '🎭 ' + trName(m[1]) + ' equipped! Use the emote button in a match'; }],
    [/^🏆 (.+) 세리머니 장착! 이제 승리하면 코트에서 펼쳐요$/, function (m) { return '🏆 ' + trName(m[1]) + ' celebration equipped! It plays on the court when you win'; }],
    [/^🏸 (.+) 장착!(?: \((.+) 4\/4 풀세트\))?$/, function (m) { return '🏸 ' + trName(m[1]) + ' equipped!' + (m[2] ? ' (' + trName(m[2]) + ' 4/4 full set)' : ''); }],
    [/^✦ (.+) 풀세트 장착!$/, function (m) { return '✦ ' + trName(m[1]) + ' full set equipped!'; }],
    [/^(.+) 코트를 쓰고 있어요$/, function (m) { return trName(m[1]) + ' court is already in use'; }],
    [/^닉네임을 (.+)\(으\)로 바꿨어요$/, function (m) { return 'Nickname changed to ' + trName(m[1]); }],
    [/^기본 이름 (.+)\(으\)로 되돌렸어요$/, function (m) { return 'Name reset to default ' + trName(m[1]); }],
    [/^(.+)로 바꿨어요$/, function (m) { return trName(m[1]) + ' applied'; }],
    [/^(.+) 해금! 🔑 (\d+)개 사용 — 바로 적용했어요$/, function (m) { return trName(m[1]) + ' unlocked! Used 🔑 ' + m[2] + ' — applied now'; }],
    [/^🔑 열쇠가 부족해요 · 필요 🔑 (\d+) \/ 보유 (\d+) — 열쇠 획득 방법을 확인하세요$/, function (m) { return '🔑 Not enough keys · need 🔑 ' + m[1] + ' / have ' + m[2] + ' — check how to get keys'; }],
    [/^🔑 열쇠가 부족해요 · 필요 🔑 (\d+) \/ 보유 (\d+)$/, function (m) { return '🔑 Not enough keys · need 🔑 ' + m[1] + ' / have ' + m[2]; }],
    [/^🔑 열쇠가 부족해요 · 필요 (\d+) \/ 보유 (\d+)$/, function (m) { return '🔑 Not enough keys · need 🔑 ' + m[1] + ' / have ' + m[2]; }],
    [/^🔑 열쇠가 부족해요 · (.+) 필요 🔑 (\d+) \/ 보유 (\d+)$/, function (m) { return '🔑 Not enough keys · ' + trName(m[1]) + ' needs 🔑 ' + m[2] + ' / have ' + m[3]; }],
    [/^🔑 열쇠가 부족해요 — 보유 🔑 (\d+)$/, function (m) { return '🔑 Not enough keys — have 🔑 ' + m[1]; }],
    [/^트로피 보상 획득! ?(.*)$/, function (m) { return 'Trophy reward claimed!' + (m[1] ? ' ' + trName(m[1]) : ''); }],
    [/^🏅 칭호 획득! ?(.*)$/, function (m) { return '🏅 Title earned!' + (m[1] ? ' ' + trName(m[1]) : ''); }],
    [/^(.+) 시간 해금 시작! \((.+)\)$/, function (m) { return trName(m[1]) + ' timer started! (' + trTime(m[2]) + ')'; }],
    [/^🔑 (.+) 파츠 확정 획득! 🔑 -(\d+)( 🏆 4\/4 풀세트 완성!)? 🎒 가방에서 1탭 장착!$/, function (m) { return '🔑 ' + trName(m[1]) + ' guaranteed part obtained! 🔑 -' + m[2] + (m[3] ? ' 🏆 4/4 full set complete!' : '') + ' 🎒 Equip in one tap from Bag!'; }],
    [/^🛒 (.+) 파츠 구매 완료!( 🏆 4\/4 풀세트 완성!)? 🎒 가방에서 1탭 장착!$/, function (m) { return '🛒 ' + trName(m[1]) + ' part purchased!' + (m[2] ? ' 🏆 4/4 full set complete!' : '') + ' 🎒 Equip in one tap from Bag!'; }],
    [/^🛒 (.+) 스킨 구매 완료! 🎒 가방에서 장착할 수 있어요$/, function (m) { return '🛒 ' + trName(m[1]) + ' skin purchased! 🎒 Wear it from the Bag'; }],
    [/^🛒 (.+) 조각 \+(\d+)장 구매 완료!$/, function (m) { return '🛒 ' + trName(m[1]) + ' shards +' + m[2] + ' purchased!'; }],
    [/^🪙 골드가 부족해요 · 필요 ([\d,]+) \/ 보유 ([\d,]+)$/, function (m) { return '🪙 Not enough gold · need ' + m[1] + ' / have ' + m[2]; }],
    [/^📅 (\d+)일차 출석 보상! (.+?)( · 즉시 개봉!)?$/, function (m) { return '📅 Day ' + m[1] + ' attendance reward! ' + trName(m[2]) + (m[3] ? ' · opened instantly!' : ''); }],
    /* v1.29.24 — 출석 캘린더 버튼·칸 aria — 일차별 보상 이름이 붙어 사전 정확 일치로 못 잡던 문형 */
    [/^📅 오늘 (\d+)일차 출석 받기 · (.+)$/, function (m) { return '📅 Claim Day ' + m[1] + ' today · ' + trName(m[2]); }],
    [/^(\d+)일차 · (.+?) · (받음|오늘 받기|잠김)$/, function (m) { return 'Day ' + m[1] + ' · ' + trName(m[2]) + ' · ' + (m[3] === '받음' ? 'Claimed' : (m[3] === '오늘 받기' ? 'Claim today' : 'Locked')); }],
    [/^✓ (\d+)일차 수령 완료 — 내일 이어서!$/, function (m) { return '✓ Day ' + m[1] + ' claimed — continue tomorrow!'; }],
    [/^🔒 출석 (\d+)일 더 받으면 (\d+)일차 보상$/, function (m) { return '🔒 ' + m[1] + (m[1] === '1' ? ' more attendance day' : ' more attendance days') + ' to unlock Day ' + m[2]; }],
    [/^🎉 30일 완주 달성!$/, function () { return '🎉 30-day run complete!'; }],
    [/^📅 출석 (\d+)일 더 모으면 받을 수 있어요 \(현재 (\d+)일째\)$/, function (m) { return '📅 Come back in ' + m[1] + (m[1] === '1' ? ' more day' : ' more days') + ' (currently day ' + m[2] + ')'; }],
    [/^출석은 (\d+)일차부터 차례대로 받을 수 있어요$/, function (m) { return 'Claim attendance in order starting from day ' + m[1]; }],
    [/^(🏆|🎭) (.+) 해금! 🔑 -(\d+)$/, function (m) { return m[1] + ' ' + trName(m[2]) + ' unlocked! 🔑 -' + m[3]; }],
    [/^✨ 스킨 파편이 부족해요 · 필요 (\d+) \/ 보유 (\d+)$/, function (m) { return '✨ Not enough skin shards · need ' + m[1] + ' / have ' + m[2]; }],
    [/^🎉 합성 성공! ✨ → (.+?)( · 🏆 4\/4 풀세트 완성!)? 🎒 가방에서 1탭 장착!$/, function (m) { return '🎉 Craft success! ✨ → ' + trName(m[1]) + (m[2] ? ' · 🏆 4/4 full set complete!' : '') + ' 🎒 Equip in one tap from Bag!'; }],
    [/^🎉 합성 성공! (.+) 등급 파츠 전부 보유 — ✨ \+(\d+) 환급 · 🪙 \+(\d+)$/, function (m) { return '🎉 Craft success! All ' + trName(m[1]) + ' grade parts owned — ✨ +' + m[2] + ' refunded · 🪙 +' + m[3]; }],
    [/^😢 합성 실패… ✨ (\d+) 소모 · 다음 확률 (\d+)% \(\+(\d+)% 보정\)$/, function (m) { return '😢 Craft failed… ✨ ' + m[1] + ' spent · next chance ' + m[2] + '% (+' + m[3] + '% bonus)'; }],
    [/^(.+) 스킨을 장착했어요$/, function (m) { return trName(m[1]) + ' skin equipped'; }],
    [/^(.+) Lv\.(\d+) \(-(\d+) 코인\)$/, function (m) { return trName(m[1]) + ' Lv.' + m[2] + ' (-' + m[3] + ' coins)'; }],
    [/^미션 완료! \+(\d+) 코인$/, function (m) { return 'Mission complete! +' + m[1] + (m[1] === '1' ? ' coin' : ' coins'); }],
    [/^(.+) \+1 → Lv (\d+)( \(무료 강화\)| \(-(\d+) 코인\))$/, function (m) { return trName(m[1]) + ' +1 → Lv ' + m[2] + (m[3] === ' (무료 강화)' ? ' (free upgrade)' : ' (-' + m[4] + ' coins)'); }],
    [/^스탯을 되돌렸어요 \(\+(\d+) 코인\)$/, function (m) { return 'Stats reset (+' + m[1] + (m[1] === '1' ? ' coin)' : ' coins)'); }],
    [/^라켓 진화! (.+) \(-(\d+) 코인\)$/, function (m) { return 'Racket evolved! ' + trName(m[1]) + ' (-' + m[2] + ' coins)'; }],
    [/^🔑 열쇠 (\d+)개 획득! \(보유 (\d+)\)$/, function (m) { return '🔑 Key +' + m[1] + '! (have ' + m[2] + ')'; }],
    [/^도전 (\d+)\/(\d+) — 3개 모두 완료하면 열쇠를 받아요$/, function (m) { return 'Challenges ' + m[1] + '/' + m[2] + ' — finish all 3 to get a key'; }],
    [/^(.+) — 미보유 스킨은 상자에서 얻으면 입어져요$/, function (m) { return trName(m[1]) + ' — unowned skins can be worn once obtained from chests'; }],
    [/^(.+) 스킨을 입었어요$/, function (m) { return trName(m[1]) + ' skin worn'; }],
    [/^✨ (.+) 3D 캐릭터 장착! 내 라켓 그대로 챙겨요$/, function (m) { return '✨ ' + trName(m[1]) + ' 3D character equipped! Your racket comes along'; }],
    [/^⚠ (.+) 3D를 불러오지 못해 기본 선수로 진행할게요$/, function (m) { return '⚠ Could not load ' + trName(m[1]) + ' 3D — continuing with the default player'; }],
    [/^1:1 온라인 · (.+)$/, function (m) { return '1:1 Online · ' + trName(m[1]); }],
    [/^골드가 부족해요 · 입장료 (\d+)$/, function (m) { return 'Not enough gold · entry fee ' + m[1]; }],
    [/^승급전은 시합 포인트 (\d+)점에서 열려요 \((\d+)\/(\d+)\)$/, function (m) { return 'Promotion opens at ' + m[1] + ' match points (' + m[2] + '/' + m[3] + ')'; }],
    [/^(.+) 지급 완료!$/, function (m) { return trName(m[1]) + ' granted!'; }],
    [/^(.+) 장착!$/, function (m) { return trName(m[1]) + ' equipped!'; }],
    /* v1.29.24 — 영문 10회 투어에서 발굴한 가방·감정표현 잔존 한국어 */
    [/^✓ (.+) 장착 중$/, function (m) { return '✓ ' + trName(m[1]) + ' equipped'; }],
    [/^(\d+)\/(\d+) 파츠$/, function (m) { return m[1] + '/' + m[2] + ' parts'; }],
    [/^(.+) · (지금 장착 중|방금 받은 파츠 — 1탭 장착!|보유 중 — 1탭 장착|아직 미보유 · 상자\/상점에서 획득)$/, function (m) { return trName(m[1]) + ' · ' + trName(m[2]); }],
    [/^(일반|고급|레어|에픽|레전드|전설|히든) (\d+)등급$/, function (m) { return trName(m[1]) + ' Grade ' + m[2]; }],
    [/^이속 \+(\d+)% · 스매시 \+(\d+)% · 체력 \+(\d+)%$/, function (m) { return 'Speed +' + m[1] + '% · Smash +' + m[2] + '% · Stamina +' + m[3] + '%'; }],
    [/^파츠 이어 모으기 · (\d+)\/(\d+)$/, function (m) { return 'Keep collecting parts · ' + m[1] + '/' + m[2]; }],
    /* v1.29.24 — ✨ 도감 4/4 세트 완성 보유효과 (토스트·요약 바·카드 칩·상세 모달) */
    [/^🏆 (.+) 4\/4 완성! 보유효과 활성화!$/, function (m) { return '🏆 ' + trName(m[1]) + ' 4/4 complete! Collection bonus active!'; }],
    [/^✨ 보유효과: (.+)$/, function (m) { var r = lookup(m[1], 0); return '✨ Bonus: ' + (r != null ? r : m[1]); }],
    [/^(스매시|이속|체력|골드) \+(\d+(?:\.\d+)?)%$/, function (m) { return ({ '스매시': 'Smash', '이속': 'Speed', '체력': 'Stamina', '골드': 'Gold' }[m[1]]) + ' +' + m[2] + '%'; }],
    [/^(\d+)\/(\d+)세트$/, function (m) { return m[1] + '/' + m[2] + ' sets'; }],
    [/^합계 (.+)$/, function (m) { var r = lookup(m[1], 1); return r != null ? 'Total ' + r : 'Total ' + m[1]; }],
    /* v1.29.24 — ✨ 등급별 파편 합성 (모달 행 · 토스트 · 쨍그랑 부서짐 배지 · 결과 팝업) */
    [/^성공률 (\d+)%$/, function (m) { return 'Success ' + m[1] + '%'; }],
    [/^실패 시 \+(\d+)%$/, function (m) { return 'On fail +' + m[1] + '%'; }],
    [/^실패 (\d+)회 보정$/, function (m) { return 'Failed ×' + m[1] + ' bonus'; }],
    [/^(.+) 파츠 (\d+)\/(\d+)$/, function (m) { return trName(m[1]) + ' parts ' + m[2] + '/' + m[3]; }],
    [/^모든 (.+) 파츠 완성!$/, function (m) { return 'All ' + trName(m[1]) + ' parts complete!'; }],
    [/^중복 (.+) 파츠를 얻으면 쌓여요!$/, function (m) { return 'Get duplicate ' + trName(m[1]) + ' parts to stack them up!'; }],
    [/^확률 \+(\d+)% UP!$/, function (m) { return 'Chance +' + m[1] + '% UP!'; }],
    [/^(.+) 파편 \+(\d+) · 🪙 \+(\d+) 전환$/, function (m) { return trName(m[1]) + ' shard +' + m[2] + ' · 🪙 +' + m[3] + ' converted'; }],
    [/^😢 합성 실패… (.+) 파편 (\d+)개 소모 · 다음 성공률 (\d+)% \(\+(\d+)% UP!\)$/, function (m) { return '😢 Craft failed… ' + trName(m[1]) + ' shards ×' + m[2] + ' spent · next chance ' + m[3] + '% (+' + m[4] + '% UP!)'; }],
    [/^([^\uac00-\ud7a3A-Za-z0-9]+) (.+)$/, function (m) { var r = lookup(m[2], 1); return r != null ? m[1] + ' ' + r : null; }],
    /* v1.29.24 — 영문 잔존 한국어: 도전 시트 하위 조 도전 줄 · 트로피 로드 미수령 보상 · 성장 화면 조 줄(🏆 숫자/) */
    [/^친선 도전 · 트로피 변동 0 · 승리 시 🪙 (\d+)G$/, function (m) { return 'Friendly challenge · no trophy change · 🪙 +' + m[1] + 'G on win'; }],
    [/^(\d+) ~ (\d+) 🏆 · 친선 도전 · 트로피 변동 0 · 승리 시 🪙 (\d+)G$/, function (m) { return m[1] + ' ~ ' + m[2] + ' 🏆 · Friendly challenge · no trophy change · 🪙 +' + m[3] + 'G on win'; }],
    [/^미수령 보상 (\d+)개!$/, function (m) { return 'Unclaimed rewards: ' + m[1] + '!'; }],
    [/^(.+) · 🏆 ([\d,]+) \/ ([\d,]+)$/, function (m) { var r = lookup(m[1], 1) || m[1]; return r + ' · 🏆 ' + m[2] + ' / ' + m[3]; }],
    [/^C조 매치$/, function () { return 'League C match'; }],
    /* v1.29.24 — 결과 · 리플레이 · 온라인 대전 · 인게임 콜아웃 EN 2차 스캔 규칙 */
    [/^(.+ 상자) 획득!$/, function (m) { var t = trName(m[1]); return t !== m[1] ? t + ' earned!' : null; }],
    [/^(.+) 획득!$/, function (m) { var t = trName(m[1]); return t !== m[1] ? t + ' earned!' : null; }],
    [/^🎉 잭팟! (.+) 획득!$/, function (m) { return '🎉 Jackpot! ' + trName(m[1]) + ' earned!'; }],
    [/^🔑 (\d+)개로 바로 열기 · (\d+(?:\.\d+)?)(분|시간) 기다리기$/, function (m) { return 'Open now with 🔑 ×' + m[1] + ' · wait ' + m[2] + (m[3] === '시간' ? 'h' : 'm'); }],
    [/^(.+) · 최고 콤보 (\d+)$/, function (m) { return trName(m[1]) + ' · best combo ' + m[2]; }],
    [/^(.+) · 최고 콤보 (\d+) · 개인 최고$/, function (m) { return trName(m[1]) + ' · best combo ' + m[2] + ' · personal best'; }],
    [/^🔥 (\d+)연승 보너스 🏆 \+(\d+)$/, function (m) { return '🔥 ' + m[1] + '-win streak bonus 🏆 +' + m[2]; }],
    [/^🔥 (\d+)연승 보너스 🏆$/, function (m) { return '🔥 ' + m[1] + '-win streak bonus 🏆'; }],
    [/^🔥 (\d+)연승 보상 🔑$/, function (m) { return '🔥 ' + m[1] + '-win streak reward 🔑'; }],
    [/^(.+)에게 패배…$/, function (m) { return trName(m[1]) + ' defeated…'; }],
    [/^(.+) 격파!$/, function (m) { return trName(m[1]) + ' defeated!'; }],
    [/^(.+) 격파$/, function (m) { return trName(m[1]) + ' defeated'; }],
    [/^트로피 -(\d+) · 바로 다시 도전할 수 있어요! \[다시 하기\]로 같은 보스와 재전$/, function (m) { return 'Trophy -' + m[1] + ' · You can retry right away! [Retry] rematches the same boss'; }],
    [/^🏅 (.+) 정식 승급!$/, function (m) { return '🏅 Promoted to ' + trName(m[1]) + '!'; }],
    [/^승급! (.+)$/, function (m) { return 'Promoted! ' + trName(m[1]); }],
    [/^(.+ 상자) \+(\d+) \(보관함\)$/, function (m) { return trName(m[1]) + ' +' + m[2] + ' (inbox)'; }],
    [/^(.+ 상자) \+(\d+)$/, function (m) { return trName(m[1]) + ' +' + m[2]; }],
    [/^시합 포인트 -(\d+)$/, function (m) { return 'Match points -' + m[1]; }],
    [/^(\d+) \/ (\d+) — 다시 도전할 수 있어요$/, function (m) { return m[1] + ' / ' + m[2] + ' — you can try again'; }],
    [/^시합 포인트 -(\d+) — 다시 도전할 수 있어요$/, function (m) { return 'Match points -' + m[1] + ' — you can try again'; }],
    [/^상자 칸에 넣었어요! ([\d.]+)% 잭팟$/, function (m) { return 'Added to your chest slots! ' + m[1] + '% jackpot'; }],
    [/^(\d+)🔑 또는 시간 해금으로 열기$/, function (m) { return 'Open with 🔑 ' + m[1] + ' or wait for unlock'; }],
    [/^상자 칸 가득 → 즉시 개봉! (.+) 4파츠 풀세트$/, function (m) { return 'Slots full → opened now! ' + trName(m[1]) + ' 4-part full set'; }],
    [/^(\d+) 조각 \+ (\d+)G$/, function (m) { return m[1] + (m[1] === '1' ? ' shard + ' : ' shards + ') + m[2] + 'G'; }],
    [/^골드 \+([\d,]+)$/, function (m) { return 'Gold +' + m[1]; }],
    [/^\+(\d+) 코인$/, function (m) { return '+' + m[1] + (m[1] === '1' ? ' coin' : ' coins'); }],
    [/^🎯 전술 미션 (\d+)개$/, function (m) { return '🎯 Tactic missions ' + m[1]; }],
    [/^(\d+)개$/, function (m) { return m[1]; }],
    [/^남은 (\d+)장$/, function (m) { return m[1] + ' left'; }],
    [/^탭해서 상자를 까요! \(남은 (\d+)번\)$/, function (m) { return 'Tap to open the chest! (' + m[1] + ' left)'; }],
    [/^두근두근… 한 번 더! \(남은 (\d+)번\)$/, function (m) { return 'Butterflies… one more! (' + m[1] + ' left)'; }],
    [/^(.+) 파편 \+(\d+)$/, function (m) { return trName(m[1]) + ' shard +' + m[2]; }],
    [/^재사용 대기 (\d+)s$/, function (m) { return 'Cooldown ' + m[1] + 's'; }],
    [/^(.+)님과 연결이 끊겼어요 · 다시 붙는 중…$/, function (m) { return 'Disconnected from ' + trName(m[1]) + ' · reconnecting…'; }],
    [/^(.+)님의 응답이 없어요 · 연결을 확인해 주세요$/, function (m) { return 'No response from ' + trName(m[1]) + ' · check your connection'; }],
    [/^(.+)님이 나갔어요$/, function (m) { return trName(m[1]) + ' left'; }],
    [/^(.+)님과 1:1 대전$/, function (m) { return '1v1 with ' + trName(m[1]); }],
    [/^(.+)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone is using ' + trName(m[1]) + ' — matching skipped · change your nickname'; }],
    [/^(.+)이 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone is using ' + trName(m[1]) + ' — matching skipped · change your nickname'; }],
    [/^참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function () { return 'Matching skipped — change your nickname'; }],
    [/^같은 닉네임이 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function () { return 'Same nickname in the queue — change your nickname'; }],
    [/^(.+)님과 1:1 대전$/, function (m) { return '1v1 with ' + trName(m[1]); }],
    [/^같은 닉네임 \((.+)\)$/, function (m) { return 'Same nickname (' + trName(m[1]) + ')'; }],
    [/^같은 닉네임$/, function () { return 'Same nickname'; }],
    [/^핑 (.+)$/, function (m) { return 'Ping ' + m[1]; }],
    /* v1.29.24 — 보강: 상자 모달 카드 문구 · 온라인 합성 문장 · 스킬 조각 이름 */
    [/^(.+) 조각$/, function (m) { return trName(m[1]) + ' shard'; }],
    [/^(.+) 파츠 획득! (\d+)\/(\d+) · 🎉 풀세트 완성!$/, function (m) { return trName(m[1]) + ' part earned! ' + m[2] + '/' + m[3] + ' · 🎉 Full set complete!'; }],
    [/^(.+) 파츠 획득! (\d+)\/(\d+)$/, function (m) { return trName(m[1]) + ' part earned! ' + m[2] + '/' + m[3]; }],
    [/^(.+) 4파츠 풀세트 확정 획득! 🎉$/, function (m) { return trName(m[1]) + ' 4-part full set guaranteed! 🎉'; }],
    [/^(.+) 라켓 스킨 획득!$/, function (m) { return trName(m[1]) + ' racket skin earned!'; }],
    [/^상자 칸에 넣었어요! ([\d.]+)% 잭팟 · (\d+)🔑 또는 시간 해금으로 열기$/, function (m) { return 'Added to your chest slots! ' + m[1] + '% jackpot · open with 🔑 ' + m[2] + ' or wait for unlock'; }],
    [/^상자 칸 가득 → 즉시 개봉! (.+) 4파츠 풀세트 · (.+)$/, function (m) { return 'Slots full → opened now! ' + trName(m[1]) + ' 4-part full set · ' + trName(m[2]); }],
    [/^상자 칸 가득 → 즉시 개봉! 소진 전환 · (\d+) 조각 \+ (\d+)G$/, function (m) { return 'Slots full → opened now! Duplicate converted · ' + m[1] + (m[1] === '1' ? ' shard + ' : ' shards + ') + m[2] + 'G'; }],
    [/^상자 칸 가득 → 즉시 개봉! 소진 전환 · (\d+)G$/, function (m) { return 'Slots full → opened now! Duplicate converted · ' + m[1] + 'G'; }],
    [/^(.+)\s*님과 연결이 끊겼어요 · 다시 붙는 중…$/, function (m) { return trName(m[1]) + ' disconnected · reconnecting…'; }],
    [/^(.+)\s*님의 응답이 없어요 · 연결을 확인해 주세요$/, function (m) { return 'No response from ' + trName(m[1]) + ' · check your connection'; }],
    [/^(.+)\s*님이 나갔어요$/, function (m) { return trName(m[1]) + ' left'; }],
    [/^상대를 찾았어요! (.+)\s*님과 1:1 대전$/, function (m) { return 'Opponent found! 1v1 with ' + trName(m[1]); }],
    [/^같은 닉네임 (.+) 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone in the queue is named ' + m[1] + ' — matching skipped · change your nickname'; }],
    [/^같은 닉네임\((.+)\)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/, function (m) { return 'Someone is using the nickname (' + m[1] + ') — matching skipped · change your nickname'; }],
    [/^상대와 닉네임이 같아요\((.+)\)\. 한쪽이 프로필에서 닉네임을 바꿔야 시작할 수 있어요\.$/, function (m) { return 'Same nickname as your opponent (' + m[1] + '). One of you must change nickname in Profile to start.'; }],
    [/^서버: (.+)$/, function (m) { return 'Server: ' + m[1]; }],
    [/^골드 \+(\d+)G?$/, function (m) { return 'Gold +' + m[1]; }],
    [/^스탯 포인트 \+(\d+)$/, function (m) { return 'Stat points +' + m[1]; }],
    /* v1.29.24 — 스킨 패시브 합성(테마 · EXP +N% · 오라) · 상자 요약 라벨 */
    [/^(.+) 파편$/, function (m) { var t = trName(m[1]); return t !== m[1] ? t + ' shard' : null; }],
    [/^보상 (\d+)장$/, function (m) { return m[1] + ' reward' + (m[1] === '1' ? '' : 's'); }],
    [/^EXP \+(\d+)% \(파밍 보너스\)$/, function (m) { return 'EXP +' + m[1] + '% (farming bonus)'; }],
    [/^(.+) · EXP \+(\d+)% · (.+)$/, function (m) { var a = trName(m[1]), b = trName(m[3]); return (a !== m[1] && b !== m[3]) ? a + ' · EXP +' + m[2] + '% · ' + b : null; }],
    [/^(.+) · EXP \+(\d+)%$/, function (m) { var a = trName(m[1]); return a !== m[1] ? a + ' · EXP +' + m[2] + '%' : null; }],
    [/^(.+) · (.+)$/, function (m) { var a = trName(m[1]), b = trName(m[2]); return (a !== m[1] && b !== m[2]) ? a + ' · ' + b : null; }]
  ];
  /* v1.29.24 — RULES15: 라켓 랩(부위 이름 합성 · 진화 버튼) · 상점 남은 시간 카운트다운 EN */
  var RULES15 = [
    /* v1.29.27 — 👑 보스 5인방 이름 합성 문장(토스트 · 매칭 레이더) */
    [/^🔥 승급전 BOSS · (.+) \((.+)\)$/, function (m) { return '🔥 Promotion BOSS · ' + trName(m[1]) + ' (' + trName(m[2]) + ')'; }],
    [/^(.+) 와 시합 시작!$/, function (m) { return trName(m[1]) + ' — match start!'; }],
    /* v1.29.24 — 3D 뷰어 스킨 설명(속성 진화 접두 · 미보유 잠금 문구) · 스킬 시전 표시 EN */
    [/^✦ 속성 진화 (.+) · (\d+)\/3 (.+) — (.+)$/, function (m) {
      var el = lookup(m[1], 1), en = lookup(m[3], 1), ds = lookup(m[4], 1);
      return '✦ Element evolution ' + (el != null ? el : m[1]) + ' · ' + m[2] + '/3 ' + (en != null ? en : m[3]) + ' — ' + (ds != null ? ds : m[4]);
    }],
    [/^🔒 (.+) — 상자에서 획득하면 장착할 수 있어요$/, function (m) { var h = lookup(m[1], 1); return '🔒 ' + (h != null ? h : m[1]) + ' — get it from a chest to equip'; }],
    [/^상대 (.+) 시전 중\.\.\.$/, function (m) { var t = lookup(m[1], 1); return 'Opponent ' + (t != null ? t : m[1]) + ' casting…'; }],
    [/^(.+) 시전 중\.\.\.$/, function (m) { var t = lookup(m[1], 1); return (t != null ? t : m[1]) + ' casting…'; }],
    [/^(.+) 시전 중$/, function (m) { var t = lookup(m[1], 1); return (t != null ? t : m[1]) + ' casting'; }],
    [/^(.+) 쿨타임 (\d+)초$/, function (m) { var t = lookup(m[1], 1); return (t != null ? t : m[1]) + ' cooldown ' + m[2] + 's'; }],
    [/^프레임 (.+)$/, function (m) { var t = lookup(m[1], 1); return t != null ? 'Frame ' + t : null; }],
    [/^(.+)로 진화\s+🪙 ([\d,]+)$/, function (m) { var t = trName(m[1]); return t !== m[1] ? 'Evolve to ' + t + '  🪙 ' + m[2] : null; }],
    [/^([\d:]+) 남음$/, function (m) { return m[1] + ' left'; }],
    [/^(.+) 조각 ×(\d+)$/, function (m) { var t = trName(m[1]); return t !== m[1] ? t + ' shard ×' + m[2] : null; }],
    /* v1.29.27 — ✨ 럭키 보너스 파츠 카드 */
    [/^✦ 럭키 보너스! (.+) 파츠 \+1 · 🎉 풀세트 완성!$/, function (m) { return '✦ Lucky bonus! ' + trName(m[1]) + ' part +1 · 🎉 Full set complete!'; }],
    [/^✦ 럭키 보너스! (.+) 파츠 \+1$/, function (m) { return '✦ Lucky bonus! ' + trName(m[1]) + ' part +1'; }],
    [/^✦ 럭키 보너스! · (.+) 파편 \+(\d+) · 🪙 \+(\d+) 전환$/, function (m) { return '✦ Lucky bonus! · ' + trName(m[1]) + ' shard +' + m[2] + ' · 🪙 +' + m[3] + ' converted'; }]
  ];
  function ruleLookup(s) {
    for (var r15 = 0; r15 < RULES15.length; r15++) {
      var m15 = RULES15[r15][0].exec(s);
      if (m15) { var v15 = RULES15[r15][1](m15); if (v15 != null) return v15; }
    }
    for (var r14 = 0; r14 < RULES14.length; r14++) {
      var m14 = RULES14[r14][0].exec(s);
      if (m14) { var v14 = RULES14[r14][1](m14); if (v14 != null) return v14; }
    }
    for (var r13 = 0; r13 < RULES13.length; r13++) {
      var m13 = RULES13[r13][0].exec(s);
      if (m13) { var v13 = RULES13[r13][1](m13); if (v13 != null) return v13; }
    }
    for (var r12 = 0; r12 < RULES12.length; r12++) {
      var m12 = RULES12[r12][0].exec(s);
      if (m12) { var v12 = RULES12[r12][1](m12); if (v12 != null) return v12; }
    }
    for (var r11 = 0; r11 < RULES11.length; r11++) {
      var m11 = RULES11[r11][0].exec(s);
      if (m11) { var v11 = RULES11[r11][1](m11); if (v11 != null) return v11; }
    }
    for (var i = 0; i < RULES.length; i++) {
      var m = RULES[i][0].exec(s);
      if (m) { var r = RULES[i][1](m); if (r != null) return r; }
    }
    return null;
  }
  /* <<< v1.29.24 RULES — END */

  /* 한국어(공백 정리된) 한 문자열 → 영어. 모르면 null */
  function lookup(s, depth) {
    if (!s || !HANGUL.test(s)) return null;
    if (has(DICT, s)) {
      /* 정확히 같은 원문이라도 영어에 '#' 자리표시가 있으면 그 숫자를 채워 넣습니다 (예: '11점' → '# pts' → '11 pts') */
      return dictVal(s);
    }
    if (/\d/.test(s)) {
      var nk = s.replace(NUMRE, '#');
      if (has(DIGIT, nk)) return fill(DIGIT[nk], s);
    }
    depth = depth || 0;
    /* v1.29.24 — 이름·숫자가 섞인 동적 합성 문장(토스트·안내) 규칙 번역 */
    if (depth < 2) {
      var rv = ruleLookup(s);
      if (rv != null) return rv;
    }
    if (depth < 3 && s.indexOf(' · ') >= 0) {
      var parts = s.split(' · '), out = [], ok = true;
      for (var i = 0; i < parts.length; i++) {
        var r = lookup(parts[i], depth + 1);
        if (r == null) { ok = false; break; }
        out.push(r);
      }
      if (ok) return out.join(' · ');
    }
    if (depth < 2) {
      /* 파츠 이름: "<스킨 이름> 프레임|거트|그립|샤프트" */
      var m = /^(.+) (프레임|거트|그립|샤프트)$/.exec(s);
      if (m) {
        var sn = lookup(m[1], depth + 1) || DICT[m[1]];
        if (sn) return sn + ' ' + PART[m[2]];
      }
      /* "vs 화력 공격형" 처럼 상대 스타일 이름이 붙은 문구 */
      m = /^vs (.+)$/.exec(s);
      if (m) {
        var st = lookup(m[1], depth + 1);
        if (st) return 'vs ' + st;
      }
      /* 인게임 콜아웃: "🎯 네트 킬 발동!" · "상대 🔥 불꽃 스매시!" */
      m = /^(.+) (발동|시전)!$/.exec(s);
      if (m) {
        var who = m[1];
        var wt = lookup(who, depth + 1);
        if (!wt && /\s/.test(who)) wt = lookup(who.replace(/^\S+\s+/, ''), depth + 1);   /* 앞 이모지 떼고 재시도 */
        if (wt) return wt + (m[2] === '발동' ? ' activated!' : ' cast!');
      }
      m = /^상대 (.+)$/.exec(s);
      if (m) {
        var rt = lookup(m[1], depth + 1);
        if (rt) return 'Opponent ' + rt;
      }
    }
    return null;
  }

  /* 공개: 문자열 번역(공백·앞뒤 보존). 사전에 없으면 원문 그대로 */
  function translateText(str) {
    if (typeof str !== 'string' || !HANGUL.test(str)) return str;
    var core = str.replace(/\s+/g, ' ').trim();
    if (!core) return str;
    var t = lookup(core, 0);
    return t == null ? str : t;
  }

  function t(key, vars) {
    var base = (typeof key === 'string') ? key : String(key == null ? '' : key);
    var out = null;
    if (has(DICT, base)) out = dictVal(base);
    if (out == null) { out = translateText(base); }
    if (vars && typeof vars === 'object') {
      out = out.replace(/\{(\w+)\}/g, function (m0, k0) { return vars[k0] != null ? String(vars[k0]) : m0; });
    }
    return out;
  }

  /* ---------------- DOM 번역 상태 ---------------- */
  var lang = 'ko';
  var saveRef = null, persistRef = null, onChange = null;
  var ST = { switches: 0, applied: 0, lang: 'ko', boot: 1 };
  var origText = new WeakMap(), lastText = new WeakMap();     /* textnode -> 원문 / 마지막 번역문 */
  var origAttr = new WeakMap(), lastAttr = new WeakMap();     /* element -> {attr: 원문} / {attr: 번역문} */
  var MO = null;

  /* 앞뒤 공백 보존 + 내부 공백 정리 후 번역. 모르면 null */
  function trKeep(s) {
    var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s);
    var core = m[2].replace(/\s+/g, ' ');
    if (!HANGUL.test(core)) return null;
    var tr = lookup(core, 0);
    if (tr == null) return null;
    return m[1] + tr + m[3];
  }

  function applyTextNode(node) {
    if (!node) return;
    var s = node.nodeValue;
    if (!s || lastText.get(node) === s) return;
    if (!HANGUL.test(s)) return;
    var tr = trKeep(s);
    if (tr == null) return;
    origText.set(node, s);
    lastText.set(node, tr);
    node.nodeValue = tr;
    ST.applied++;
  }

  function restoreTextNode(node) {
    var o = origText.get(node);
    if (o != null && lastText.get(node) === node.nodeValue) {
      node.nodeValue = o;
      lastText['delete'](node);
      origText['delete'](node);
    }
  }

  function applyAttr(el, name) {
    if (!el || el.nodeType !== 1) return;
    var s = el.getAttribute(name);
    if (s == null || !HANGUL.test(s)) return;
    var l = lastAttr.get(el);
    if (l && l[name] === s) return;
    var tr = trKeep(s);
    if (tr == null) return;
    var o = origAttr.get(el) || {}; o[name] = s; origAttr.set(el, o);
    var l2 = l || {}; l2[name] = tr; lastAttr.set(el, l2);
    el.setAttribute(name, tr);
    ST.applied++;
  }

  function restoreAttr(el, name) {
    var o = origAttr.get(el); if (!o || o[name] == null) return;
    var l = lastAttr.get(el);
    if (l && l[name] === el.getAttribute(name)) {
      el.setAttribute(name, o[name]);
      delete l[name];
    }
  }

  /* data-i18n* 명시 속성 (값 = 한국어 원문) */
  function i18nKeyEls(root) {
    var list = [];
    if (!root || root.nodeType !== 1) return list;
    var SEL = '[data-i18n],[data-i18n-html],[data-i18n-ph],[data-i18n-title],[data-i18n-aria]';
    try { if (root.matches && root.matches(SEL)) list.push(root); } catch (e) { /* 무시 */ }
    if (root.querySelectorAll) {
      var l = root.querySelectorAll(SEL);
      for (var i = 0; i < l.length; i++) list.push(l[i]);
    }
    return list;
  }
  function applyI18nKey(el) {
    var v;
    v = el.getAttribute('data-i18n');
    if (v != null) { if (el.__i18nKo == null) el.__i18nKo = el.textContent; var a = dictVal(v); if (a == null) a = translateText(el.__i18nKo || v); el.textContent = a; }
    v = el.getAttribute('data-i18n-html');
    if (v != null) { if (el.__i18nKoHtml == null) el.__i18nKoHtml = el.innerHTML; var b = dictVal(v); if (b == null) b = translateText(el.__i18nKoHtml || v); el.innerHTML = b; }
    v = el.getAttribute('data-i18n-ph');
    if (v != null) { if (el.__i18nKoPh == null) el.__i18nKoPh = el.getAttribute('placeholder') || v; var c = dictVal(v); if (c == null) c = translateText(el.__i18nKoPh); el.setAttribute('placeholder', c); }
    v = el.getAttribute('data-i18n-title');
    if (v != null) { if (el.__i18nKoTitle == null) el.__i18nKoTitle = el.getAttribute('title') || v; var d = dictVal(v); if (d == null) d = translateText(el.__i18nKoTitle); el.setAttribute('title', d); }
    v = el.getAttribute('data-i18n-aria');
    if (v != null) { if (el.__i18nKoAria == null) el.__i18nKoAria = el.getAttribute('aria-label') || v; var e2 = dictVal(v); if (e2 == null) e2 = translateText(el.__i18nKoAria); el.setAttribute('aria-label', e2); }
  }
  function restoreI18nKey(el) {
    if (el.__i18nKo != null) { el.textContent = el.__i18nKo; el.__i18nKo = null; }
    if (el.__i18nKoHtml != null) { el.innerHTML = el.__i18nKoHtml; el.__i18nKoHtml = null; }
    if (el.__i18nKoPh != null) { el.setAttribute('placeholder', el.__i18nKoPh); el.__i18nKoPh = null; }
    if (el.__i18nKoTitle != null) { el.setAttribute('title', el.__i18nKoTitle); el.__i18nKoTitle = null; }
    if (el.__i18nKoAria != null) { el.setAttribute('aria-label', el.__i18nKoAria); el.__i18nKoAria = null; }
  }

  /* 서브트리 번역 (en) — 텍스트 노드 + 속성 + data-i18n */
  function applyTree(root) {
    if (!root) return;
    if (root.nodeType === 3) { applyTextNode(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9) return;
    var i, el;
    var attrSel = '[placeholder],[title],[aria-label],[alt]';
    var list = [];
    if (root.nodeType === 1) {
      for (i = 0; i < ATTRS.length; i++) if (root.hasAttribute(ATTRS[i])) list.push(root);
    }
    if (root.querySelectorAll) {
      var l = root.querySelectorAll(attrSel);
      for (i = 0; i < l.length; i++) list.push(l[i]);
    }
    for (i = 0; i < list.length; i++) {
      el = list[i];
      for (var a = 0; a < ATTRS.length; a++) if (el.hasAttribute(ATTRS[a])) applyAttr(el, ATTRS[a]);
    }
    var ks = i18nKeyEls(root);
    for (i = 0; i < ks.length; i++) applyI18nKey(ks[i]);
    /* 텍스트 노드 */
    var doc = root.ownerDocument || document;
    var w = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
    while ((n = w.nextNode())) applyTextNode(n);
  }

  function restoreTree(root) {
    if (!root) return;
    if (root.nodeType === 3) { restoreTextNode(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9) return;
    var i, el, list = [];
    if (root.nodeType === 1) for (i = 0; i < ATTRS.length; i++) if (root.hasAttribute(ATTRS[i])) list.push(root);
    if (root.querySelectorAll) {
      var l = root.querySelectorAll('[placeholder],[title],[aria-label],[alt]');
      for (i = 0; i < l.length; i++) list.push(l[i]);
    }
    for (i = 0; i < list.length; i++) { el = list[i]; for (var a = 0; a < ATTRS.length; a++) restoreAttr(el, ATTRS[a]); }
    var ks = i18nKeyEls(root);
    for (i = 0; i < ks.length; i++) restoreI18nKey(ks[i]);
    var doc = root.ownerDocument || document;
    var w = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
    while ((n = w.nextNode())) restoreTextNode(n);
  }

  /* 공개: applyDom(root) — 현재 언어로 즉시 번역 / ko 면 원문 복원 */
  function applyDom(root) {
    root = root || document.documentElement;
    if (lang === 'en') applyTree(root); else restoreTree(root);
    return ST.applied;
  }

  function startObserver() {
    if (MO || typeof MutationObserver === 'undefined' || !document.documentElement) return;
    MO = new MutationObserver(function (muts) {
      if (lang !== 'en') return;
      for (var i = 0; i < muts.length; i++) {
        var m = muts[i];
        if (m.type === 'childList') {
          for (var a = 0; a < m.addedNodes.length; a++) applyTree(m.addedNodes[a]);
        } else if (m.type === 'characterData') {
          applyTextNode(m.target);
        } else if (m.type === 'attributes') {
          applyAttr(m.target, m.attributeName);
        }
      }
    });
    MO.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }
  function stopObserver() { if (MO) { try { MO.disconnect(); } catch (e) { /* 무시 */ } MO = null; } }

  function $(id) { return document.getElementById(id); }

  function syncButtons() {
    var g = $('lang-group'); if (!g) return;
    var bs = g.querySelectorAll('[data-lang]');
    for (var i = 0; i < bs.length; i++) {
      var on = bs[i].getAttribute('data-lang') === lang;
      bs[i].classList.toggle('active', on);
      bs[i].setAttribute('aria-selected', on ? 'true' : 'false');
    }
  }

  function bindButtons() {
    var g = $('lang-group'); if (!g || g.__i18nBound) return;
    g.__i18nBound = true;
    g.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-lang]') : null;
      if (!b) return;
      var want = b.getAttribute('data-lang');
      if (want === lang) return;
      try { e.preventDefault(); } catch (e2) { /* 무시 */ }
      setLang(want);
    });
  }

  function persistLang() {
    try { localStorage.setItem(LS_KEY, lang); } catch (e) { /* 무시 */ }
    if (saveRef && saveRef.settings) {
      saveRef.settings.lang = lang;
      try { if (typeof persistRef === 'function') persistRef(); } catch (e2) { /* 무시 */ }
    }
  }

  function applyDocLang() {
    try { document.documentElement.setAttribute('lang', lang === 'en' ? 'en' : 'ko'); } catch (e) { /* 무시 */ }
  }

  /* 공개: setLang(lang, opts) — 리로드 없이 즉시 전환 */
  function setLang(next, opts) {
    opts = opts || {};
    next = next === 'en' ? 'en' : 'ko';
    var changed = next !== lang;
    lang = next;
    ST.lang = lang;
    if (!opts.noSave) persistLang();
    applyDocLang();
    if (lang === 'en') { startObserver(); applyTree(document.documentElement); }
    else { stopObserver(); restoreTree(document.documentElement); }
    syncButtons();
    if (changed) { ST.switches++; if (typeof onChange === 'function') { try { onChange(lang); } catch (e) { /* 무시 */ } } }
    return lang;
  }

  function getLang() { return lang; }

  /* 공개: attach(save, persistFn) — 게임 저장본과 연결 (main.js 부팅 직후 호출) */
  function attach(save, persistFn) {
    saveRef = save || null;
    persistRef = typeof persistFn === 'function' ? persistFn : null;
    var saved = null;
    try { saved = saveRef && saveRef.settings ? saveRef.settings.lang : null; } catch (e) { /* 무시 */ }
    var ls = null;
    try { ls = localStorage.getItem(LS_KEY); } catch (e2) { /* 무시 */ }
    var want = (ls === 'en' || ls === 'ko') ? ls : ((saved === 'en' || saved === 'ko') ? saved : lang);
    if (want !== lang) { lang = want; ST.lang = lang; applyDocLang(); if (lang === 'en') { startObserver(); applyTree(document.documentElement); } syncButtons(); }
    else if (lang === 'en') { startObserver(); applyTree(document.documentElement); syncButtons(); }
    if (saveRef && saveRef.settings) saveRef.settings.lang = lang;
    try { localStorage.setItem(LS_KEY, lang); } catch (e3) { /* 무시 */ }
    return lang;
  }

  function stats() { return { switches: ST.switches, applied: ST.applied, lang: lang, dict: Object.keys(DICT).length, digit: Object.keys(DIGIT).length }; }

  window.I18N = {
    __ready: true,
    getLang: getLang,
    setLang: setLang,
    t: t,
    translateText: translateText,
    applyDom: applyDom,
    attach: attach,
    stats: stats,
    sync: syncButtons,
    set onChange(fn) { onChange = fn; },
    dictSize: function () { return Object.keys(DICT).length; }
  };

  /* 부팅 — localStorage 에 'en' 이 저장돼 있으면 첫 화면부터 영어로 (새로고침 후에도 유지) */
  var bootLs = null;
  try { bootLs = localStorage.getItem(LS_KEY); } catch (e4) { /* 무시 */ }
  lang = (bootLs === 'en') ? 'en' : 'ko';
  ST.lang = lang;
  applyDocLang();
  function init() {
    bindButtons();
    syncButtons();
    if (lang === 'en') { startObserver(); applyTree(document.documentElement); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
