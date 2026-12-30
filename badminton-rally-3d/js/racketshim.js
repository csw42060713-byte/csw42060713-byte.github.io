/* ============================================================
 * js/racketshim.js — v1.28.77 · 코트 스매시 3D 라켓 쇼룸 어댑터
 *
 *   `셔틀릭스` 원본 work/bm-check/js/racket3d.js (384KB · 8,098줄) 를 요약 없이 그대로 가져와
 *   쓰기 위한 **얇은 어댑터**입니다. racket3d.js 가 BM.racketcustom(원본 456KB) 에 물어보는
 *   순수 부분만 origin 파일에서 **원문 그대로** 떼어 왔습니다:
 *     · 파츠 카탈로그 108품목(PARTS · MOTIONS) · 바디 4종 규격(BODIES · eggProfile · geomOf)
 *     · 파츠 풀세트 16종(SETS · activeSetRaw)
 *     · 스매시 팔레트 · 스매시 시계(WIND/HIT/HITSTOP) · 모션 프리셋 5종(motionPose …)
 *     · 스텐실 정규화 좌표(WING_FEATHERS · FEATHER_ARCS · EMERALD_CREST) · 그립 각인 잉크(inkOf)
 *   + 코트 스매시에만 있는 6품목(스카이 클라우드: sky · cloud · cloud_puff)과 조건(내 거트 D-day)만 덧붙였습니다.
 *   · work/bm-check/ 는 읽기만 했습니다(무수정).
 * ============================================================ */
(function (root) {
  'use strict';

  var BM = root.BM = root.BM || {};
  var U = { jsonParse: function (s, d) { try { return JSON.parse(s); } catch (e) { return d; } } };

  var PARTS = {
    frame: {
      label: '프레임', note: '라켓 몸통 색',
      items: [
        { id: 'matte', name: '매트 블랙', color: '#23272b', free: true, rarity: 'common' },
        { id: 'carbon', name: '스텔스 카본', color: '#3e4a55', heart: 2, rarity: 'rare' },
        { id: 'white', name: '아크 화이트', color: '#eef2f4', heart: 2, rarity: 'rare' },
        { id: 'navy', name: '로열 네이비', color: '#22409f', heart: 3, rarity: 'epic' },
        { id: 'red', name: '파이어 레드', color: '#e0433c', heart: 3, rarity: 'epic' },
        /* bm-v1.87.0 — 레전드 프레임: 검은 티타늄에 푸른 금속 광택(finish: 'metal') */
        { id: 'onyx', name: '오닉스 티타늄', color: '#1b1f26', heart: 4, rarity: 'legend', finish: 'metal', shine: '#b8c8d8' },
        /* bm-v1.95.0 — 세트 조합용 프레임: 골드 · 빙하 · 에메랄드 · 바이올렛 · 로즈
         *  금속 광택(finish: 'metal')은 3D 에서 실제 메탈 소재(거친 정도·환경 반사)로 그려집니다. */
        { id: 'gold', name: '챔피언 골드', color: '#e6b53c', heart: 4, rarity: 'legend', finish: 'metal', shine: '#fff4c2', note: '금빛 메탈 광택' },
        { id: 'ice', name: '글레이셔 블루', color: '#8fc9e6', heart: 3, rarity: 'epic', finish: 'metal', shine: '#e8f8ff', note: '서리 낀 메탈' },
        { id: 'emerald', name: '에메랄드 티탄', color: '#1f9d78', heart: 3, rarity: 'epic', finish: 'metal', shine: '#b6ffe6', note: '초록빛 메탈' },
        { id: 'violet', name: '미드나잇 바이올렛', color: '#4a3aa8', heart: 3, rarity: 'epic', finish: 'metal', shine: '#d9ccff', note: '보랏빛 메탈' },
        { id: 'rose', name: '로즈 쿼츠', color: '#d97d95', heart: 3, rarity: 'epic', finish: 'metal', shine: '#ffe3ea', note: '분홍빛 메탈' },
        /* bm-v1.106.0 — 새 세트용 프레임 2종: 깊은 바다빛 틸 · 구리빛 코퍼 */
        { id: 'teal', name: '딥 틸 티탄', color: '#11697a', heart: 4, rarity: 'legend', finish: 'metal', shine: '#b9f4ff', note: '깊은 바다빛 메탈' },
        { id: 'copper', name: '코퍼 브론즈', color: '#a8653a', heart: 3, rarity: 'epic', finish: 'metal', shine: '#ffd9b0', note: '구리빛 메탈' },
        /* bm-v1.112.0 — 매트 실버: 번쩍임을 눌러 둔 알루미늄 프레임(finish: 'matte')
         *  · 금속(metal)처럼 거울 반사를 내지 않고, 거친 정도를 높여 은은한 무광 질감으로 그립니다.
         *  · 실제 라켓의 무광 실버 프레임 감성 — 사진에서도 튀지 않아 매일 쓰기 좋습니다. */
        { id: 'silver', name: '매트 실버', color: '#b7bec6', heart: 3, rarity: 'epic', finish: 'matte', shine: '#eef3f8', note: '광택을 눌러 둔 실버' },
        /* bm-v1.170.0 — 포레스트 카본: 짙은 숲빛 무광 카본(finish: 'matte')
         *  · 유광 카본(carbon)보다 어둡고 초록이 도는 무광 결이라 민트 쿠션 그립·골드/형광 라임 거트와
         *    차분하게 짝을 이룹니다. 3D 는 매트 실버와 같은 무광 재질(거친 정도↑·코트 반사↓)로 그립니다. */
        { id: 'forest', name: '포레스트 카본', color: '#1e4d3b', heart: 2, rarity: 'rare', finish: 'matte', shine: '#a8e6cf', note: '짙은 숲빛 무광 카본' },
        /* bm-v1.196.0 — 코발트 카본: 코발트 타월 그립(bm-v1.192.0)·코발트 블루 거트와 짝을 이루는
         *  짙은 코발트 무광 카본(3❤ 에픽). 포레스트 카본과 같은 무광(finish: 'matte') 계열이라
         *  유광 카본(carbon)처럼 번쩍이지 않고, 3D 쇼룸은 매트 실버와 같은 무광 재질(거친 정도↑·반사↓)로
         *  그립니다. 2D 미니 라켓·공유 카드·폰 바탕화면은 같은 코발트를 대표색으로 씁니다.
         *  (id 는 이미 있는 '로열 네이비(navy)'·'코발트 블루(cobalt)' 거트와 겹치지 않게 cobalt_carbon) */
        { id: 'cobalt_carbon', name: '코발트 카본', color: '#1e4fa3', heart: 3, rarity: 'epic', finish: 'matte', shine: '#bfe0ff', note: '짙은 코발트 무광 카본' },
        /* bm-v1.204.0 — 크림슨 카본: 기존 크림슨 거트(string)·크림슨 그립(grip)과 짝을 이루는
         *  짙은 크림슨 무광 카본(3❤ 에픽). 포레스트·코발트 카본과 같은 무광(finish: 'matte') 계열이라
         *  유광 카본(carbon)처럼 번쩍이지 않고, 3D 쇼룸은 매트 실버와 같은 무광 재질(거친 정도↑·반사↓)로
         *  그립니다. 2D 미니 라켓·공유 카드·폰 바탕화면은 같은 크림슨을 대표색으로 씁니다.
         *  (id 는 이미 있는 '크림슨(crimson)' 스트링·그립과 겹치지 않게 crimson_carbon) */
        { id: 'crimson_carbon', name: '크림슨 카본', color: '#9e1f24', heart: 3, rarity: 'epic', finish: 'matte', shine: '#ffd0d2', note: '짙은 크림슨 무광 카본' },
        /* bm-v1.108.0 — 👑 카테고리 1위 최상위 레전드 프레임
         *  짙은 미드나잇 오팔 금속에 각도마다 무지갯빛이 도는 프리즘 코팅(irid).
         *  3D 는 실제 박막 간섭(iridescence) 재질로 그려, 돌릴 때마다 색이 흐릅니다. */
        { id: 'celestia', name: '셀레스티얼 오팔', color: '#3c3f8e', heart: 7, rarity: 'legend', finish: 'metal', shine: '#e6ecff', irid: true, note: '오팔빛 프리즘 메탈' }
      ]
    },
    string: {
      label: '스트링', note: '줄 색',
      items: [
        { id: 'lime', name: '형광 라임', color: '#c6f24e', free: true, rarity: 'common' },
        { id: 'white', name: '화이트', color: '#f3f7ef', heart: 1, rarity: 'common' },
        { id: 'gold', name: '골드', color: '#f2c14e', heart: 2, rarity: 'rare' },
        { id: 'cobalt', name: '코발트 블루', color: '#3f7cf2', heart: 2, rarity: 'rare' },
        { id: 'pink', name: '핑크', color: '#ff7fb0', heart: 2, rarity: 'rare' },
        /* bm-v1.95.0 — 세트 조합용 거트: 크림슨 · 미드나잇 · 아이스 · 바이올렛 · 에메랄드 */
        { id: 'crimson', name: '크림슨', color: '#d63c3c', heart: 2, rarity: 'rare' },
        { id: 'black', name: '미드나잇 블랙', color: '#2b3036', heart: 2, rarity: 'rare' },
        { id: 'ice', name: '아이스 블루', color: '#a9e8ff', heart: 2, rarity: 'rare' },
        { id: 'violet', name: '바이올렛', color: '#8f7bf2', heart: 2, rarity: 'rare' },
        { id: 'emerald', name: '에메랄드', color: '#2fd6a5', heart: 2, rarity: 'rare' },
        /* bm-v1.106.0 — 물결 세트용 거트: 맑은 아쿠아 · 구리빛 코퍼 */
        { id: 'aqua', name: '아쿠아', color: '#7ff0e6', heart: 2, rarity: 'rare' },
        { id: 'copper', name: '코퍼', color: '#e08a4a', heart: 2, rarity: 'rare' },
        /* bm-v1.139.0 — 티타늄 그레이: 메탈릭 은회색 고반발 거트(finish: 'metal')
         *  · 3D 쇼룸에서는 금속 재질로 살짝 번쩍이고, 2D 미니 라켓·공유 카드는 같은 은회색으로 그립니다. */
        { id: 'titanium', name: '티타늄 그레이', color: '#b9c2cc', heart: 2, rarity: 'rare', finish: 'metal', note: '메탈릭 은회색 고반발 거트' },
        /* bm-v1.158.0 — 네온 오렌지: 다크·메탈 프레임과 대비가 큰 형광 오렌지 고반발 거트(finish: 'neon')
         *  · 3D 쇼룸에서는 발광을 높인 형광 재질로 또렷하게 빛나고, 2D 미니 라켓·공유 카드·
         *    폰 바탕화면은 같은 형광 오렌지를 대표색으로 씁니다. */
        { id: 'orange', name: '네온 오렌지', color: '#ff7a1a', heart: 2, rarity: 'rare', finish: 'neon', note: '형광 오렌지 고반발 스트링' },
        /* bm-v1.189.0 — 에메랄드 나노: 포레스트 카본 프레임 · 민트 쿠션 그립 · 에메랄드 윙 참 ·
         *  에메랄드 크레스트 스텐실과 짝을 이루는 짙은 에메랄드 고반발 나노 거트(2❤ 레어).
         *  · finish: 'nano' — 3D 쇼룸에서는 금속처럼 번쩍이지 않고 표면이 매끈하게 정돈된
         *    나노 코팅 광택으로 그리고, 2D 미니 라켓·공유 카드·폰 바탕화면은 같은 에메랄드를 씁니다.
         *  · 기존 '에메랄드(emerald)' 거트보다 어둡고 차분한 짙은 숲빛이라 프레임과 겹치지 않습니다. */
        { id: 'emerald_nano', name: '에메랄드 나노', color: '#28b884', heart: 2, rarity: 'rare', finish: 'nano', note: '짙은 에메랄드 고반발 나노 스트링' },
        /* bm-v1.108.0 — 👑 카테고리 1위 거트: 별빛이 흐르는 프리즘 화이트 */
        { id: 'starlight', name: '스타라이트 프리즘', color: '#dbe6ff', heart: 4, rarity: 'legend', note: '별빛이 흐르는 프리즘 거트' }
      ]
    },
    grip: {
      label: '그립', note: '손잡이 색',
      items: [
        { id: 'black', name: '블랙', color: '#1d2124', free: true, rarity: 'common' },
        { id: 'neon', name: '네온 라임', color: '#c6f24e', heart: 1, rarity: 'common' },
        { id: 'mint', name: '파스텔 민트', color: '#a8e6cf', heart: 1, rarity: 'common' },
        { id: 'coral', name: '코랄 핑크', color: '#ff9a8b', heart: 2, rarity: 'rare' },
        { id: 'purple', name: '퍼플', color: '#8f7bf2', heart: 2, rarity: 'rare' },
        /* bm-v1.87.0 — 에픽 그립: 실제 오버그립 감성의 타월 결 · 투톤 랩핑 (weave) */
        { id: 'towel', name: '타월 베이지', color: '#d9c6a5', heart: 3, rarity: 'epic', weave: 'towel', note: '보송보송 타월 결' },
        { id: 'twotone', name: '투톤 네온', color: '#c6f24e', color2: '#20252b', heart: 3, rarity: 'epic', weave: 'twotone', note: '네온 + 블랙 두 색' },
        /* bm-v1.95.0 — 세트 조합용 그립: 프레임·거트 색과 짝이 맞는 8색 전부
         *  weave: 'perf' 는 실제 오버그립처럼 촘촘한 천공(구멍) 결이 돋보이는 질감입니다. */
        { id: 'gold', name: '골드', color: '#e8b93f', heart: 2, rarity: 'rare', weave: 'perf', note: '금빛 천공 오버그립' },
        { id: 'crimson', name: '크림슨', color: '#c9302c', heart: 2, rarity: 'rare' },
        { id: 'ice', name: '아이스 블루', color: '#a9e8ff', heart: 2, rarity: 'rare', weave: 'perf', note: '서리빛 천공 오버그립' },
        { id: 'emerald', name: '에메랄드', color: '#2fbf92', heart: 2, rarity: 'rare' },
        { id: 'violet', name: '바이올렛', color: '#6f55d6', heart: 3, rarity: 'epic', weave: 'perf', note: '보랏빛 천공 오버그립' },
        { id: 'rose', name: '로즈 핑크', color: '#ffb0c6', heart: 2, rarity: 'rare' },
        { id: 'white', name: '아크 화이트', color: '#eef2f4', heart: 1, rarity: 'common', weave: 'towel', note: '보송보송 타월 결' },
        { id: 'sunset', name: '선셋 오렌지', color: '#ff8a5c', heart: 2, rarity: 'rare' },
        /* bm-v1.106.0 — 물결 세트용 그립: 아쿠아 천공 · 코퍼 */
        { id: 'aqua', name: '아쿠아', color: '#63e0d6', heart: 2, rarity: 'rare', weave: 'perf', note: '물빛 천공 오버그립' },
        { id: 'copper', name: '코퍼', color: '#b97247', heart: 2, rarity: 'rare', note: '구리빛 오버그립' },
        /* bm-v1.108.0 — 👑 카테고리 1위 그립: 오로라빛 천공 오버그립 */
        { id: 'royalaurora', name: '로열 오로라', color: '#4b45b5', heart: 4, rarity: 'legend', weave: 'perf', note: '오로라빛 천공 오버그립' },
        /* bm-v1.119.0 — 네온 투톤: 네온 라임과 차콜이 대각선으로 엇갈려 감기는 랩핑(weave: 'diag')
         *  · 기존 투톤 네온(weave: 'twotone')은 위아래로 색이 나뉘고,
         *    이쪽은 한 바퀴마다 색이 바뀌어 비스듬한 사선 줄무늬로 보입니다. */
        { id: 'neon2tone', name: '네온 투톤', color: '#c6f24e', color2: '#20252b', heart: 2, rarity: 'rare', weave: 'diag', note: '대각선으로 엇갈린 네온 랩핑' },
        /* bm-v1.164.0 — 민트 쿠션: 화이트·블랙·네이비 프레임과 두루 어울리는 산뜻한 민트 오버그립
         *  · 말랑한 쿠션 결(weave: 'towel')이라 손에 감기는 느낌이 부드럽고, 미끄럼을 잡아 줍니다.
         *    결이 보송한 기존 타월 계열과 같은 질감을 써서 2D 미니 라켓·3D 쇼룸·폰 바탕화면이
         *    모두 같은 결로 그려집니다. (id 는 이미 있는 '파스텔 민트(mint)' 와 겹치지 않게 mintcushion) */
        { id: 'mintcushion', name: '민트 쿠션', color: '#7fe3c4', heart: 2, rarity: 'rare', weave: 'towel', note: '말랑한 민트 논슬립 오버그립' },
        /* bm-v1.192.0 — 코발트 타월: 코발트 티탄 프레임·코발트 블루 거트와 짝을 이루는 딥 코발트 타월 오버그립(2❤ 레어)
         *  · 결은 말랑한 타월(weave: 'towel') — 2D 미니 라켓·3D 쇼룸·공유 카드·폰 바탕화면이 같은 보풀 결로 그립니다.
         *  · 기존 오버그립보다 어둡고 푸른 톤이라 밝은 프레임(매트 실버·아이스 실버)과 대비가 살아납니다.
         *    (id 는 이미 있는 '코발트 블루(cobalt)' 거트와 겹치지 않게 cobalt_towel) */
        { id: 'cobalt_towel', name: '코발트 타월', color: '#2356b8', heart: 2, rarity: 'rare', weave: 'towel', note: '딥 코발트 타월 오버그립' },
        /* bm-v1.218.0 — 크림슨 타월: 크림슨 카본 프레임·크림슨 거트와 짝을 이루는 짙은 크림슨 타월 오버그립(2❤ 레어)
         *  · 코발트 타월(cobalt_towel)과 대칭 — 결은 말랑한 타월(weave: 'towel')이라 2D 미니 라켓·3D 쇼룸·공유 카드·
         *    폰 바탕화면이 같은 보풀 결로 그립니다.
         *  · color 는 딥 크림슨(#8e1e23) — 크림슨 카본(#9e1f24)보다 한 톤 깊어 손잡이에서 구분됩니다.
         *    (id 는 이미 있는 '크림슨(crimson)' 거트·그립과 겹치지 않게 crimson_towel)
         *  · 크림슨 카본 프레임 · 크림슨 거트 · 크림슨 크레스트 · 크림슨 윙과 크림슨 타월 5종 세트 완성(전체 106품목). */
        { id: 'crimson_towel', name: '크림슨 타월', color: '#8e1e23', heart: 2, rarity: 'rare', weave: 'towel', note: '딥 크림슨 타월 오버그립' },
        /* bm-v1.226.0 — 에메랄드 타월: 에메랄드 티탄 프레임·에메랄드 거트와 짝을 이루는 딥 에메랄드 타월 오버그립(2❤ 레어)
         *  · 코발트 타월(cobalt_towel)·크림슨 타월(crimson_towel)과 대칭 — 결은 말랑한 타월(weave: 'towel')이라
         *    2D 미니 라켓·3D 쇼룸·공유/영상 카드·폰 바탕화면이 같은 보풀 결로 그립니다.
         *  · color 는 딥 에메랄드(#17684a) — 에메랄드 그립(#2fbf92)·에메랄드 티탄(#1f9d78)보다 한 톤 깊어
         *    손잡이에서 구분됩니다.
         *    (id 는 이미 있는 '에메랄드(emerald)' 거트·그립과 겹치지 않게 emerald_towel)
         *  · 에메랄드 티탄 프레임 · 에메랄드/에메랄드 나노 거트 · 에메랄드 크레스트 · 에메랄드 윙과 에메랄드 타월 세트(전체 108품목). */
        { id: 'emerald_towel', name: '에메랄드 타월', color: '#17684a', heart: 2, rarity: 'rare', weave: 'towel', note: '딥 에메랄드 타월 오버그립' }
      ]
    },
    stencil: {
      label: '스텐실', note: '헤드 마크',
      items: [
        { id: 'none', name: '없음', color: 'transparent', free: true, rarity: 'common' },
        { id: 'x', name: 'X자 셔틀', color: '#f2c14e', heart: 2, rarity: 'rare' },
        { id: 'bolt', name: '번개', color: '#c6f24e', heart: 2, rarity: 'rare' },
        { id: 'crown', name: '왕관', color: '#f2c14e', heart: 3, rarity: 'epic' },
        { id: 'shuttle', name: '셔틀콕', color: '#eef2f4', heart: 2, rarity: 'rare' },
        /* bm-v1.105.0 — 챔피언 스타: 헤드 가운데 금빛 별 하나로 가장 멀리서도 보이는 마크 */
        { id: 'star', name: '챔피언 스타', color: '#ffd84a', heart: 3, rarity: 'epic', note: '멀리서도 보이는 별 마크' },
        /* bm-v1.142.0 — 스피드 윙: 헤드 양옆으로 은빛·금빛 깃이 뻗은 날개 마크
         *  · color 는 금빛 깃, color2 는 은빛 깃 — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색)은 금빛을 대표색으로 씁니다. */
        { id: 'wing', name: '스피드 윙', color: '#e8c86a', color2: '#dfe7ef', heart: 2, rarity: 'rare', note: '헤드 양옆으로 뻗은 은빛·금빛 날개 마크' },
        /* bm-v1.154.0 — 깃털 아크: 셔틀 깃털의 곡선을 그대로 본뜬 세 겹 아크.
         *  · color 는 화이트 깃, color2 는 라임 깃 끝 — 3D 쇼룸·미니 라켓·공유 카드가
         *    같은 FEATHER_ARCS 좌표를 함께 씁니다(바탕화면은 화이트를 대표색으로). */
        { id: 'feather', name: '깃털 아크', color: '#f3f7ef', color2: '#c6f24e', heart: 2, rarity: 'rare', note: '셔틀 깃털 곡선을 본뜬 화이트·라임 헤드 마크' },
        /* bm-v1.108.0 — 👑 카테고리 1위 스텐실: 작은 별 다섯으로 만든 왕관 */
        { id: 'starcrown', name: '스타 크라운', color: '#efe6ff', heart: 4, rarity: 'legend', note: '별빛으로 그린 왕관 마크' },
        /* bm-v1.178.0 — 에메랄드 크레스트: 짙은 에메랄드 방패 판 위에 화이트 방패 테두리와
         *  V자 날개 아크 두 겹(레어 2❤). 최근 추가한 포레스트 카본 프레임·민트 쿠션 그립·
         *  에메랄드 윙 참과 헤드까지 같은 에메랄드·화이트 세트로 맞출 수 있는 마크입니다.
         *  · color 는 방패 판(에메랄드), color2 는 테두리·날개 아크(화이트) — 3D 쇼룸은 두 색을
         *    모두 쓰고, 2D 미니 라켓·공유 카드·바탕화면(단색)은 에메랄드를 대표색으로 씁니다. */
        { id: 'emerald_crest', name: '에메랄드 크레스트', color: '#1e7f5c', color2: '#e9fff6', heart: 2, rarity: 'rare', note: '에메랄드 방패에 화이트 V자 날개 아크' },
        /* bm-v1.199.0 — 코발트 크레스트: 짙은 코발트 방패 판 위에 아이스 실버 테두리와 V자 날개 아크 두 겹(레어 2❤).
         *  · 최근 추가한 코발트 타월 그립(bm-v1.192.0)·코발트 카본 프레임(bm-v1.196.0)·코발트 블루 거트와
         *    헤드 면까지 같은 코발트 세트로 맞추는 마크입니다(전체 101품목).
         *  · 모양은 에메랄드 크레스트(EMERALD_CREST 좌표)를 그대로 쓰고 색만 코발트·아이스 실버입니다 —
         *    2D 미니 라켓·공유 카드·3D 쇼룸·폰 바탕화면이 같은 한 벌의 좌표로 그립니다. */
        { id: 'cobalt_crest', name: '코발트 크레스트', color: '#1e4fa3', color2: '#e8f3ff', heart: 2, rarity: 'rare', note: '코발트 방패에 아이스 실버 V자 날개 아크' },
        /* bm-v1.208.0 — 크림슨 크레스트: 짙은 크림슨 방패 판 위에 핑크 실버 테두리와 V자 날개 아크 두 겹(레어 2❤).
         *  · 크림슨 카본 프레임(bm-v1.204.0)·크림슨 거트·크림슨 그립과 헤드 면까지 같은 크림슨 세트로 맞추는
         *    마크입니다(전체 104품목 · 크림슨 4종 세트 완성).
         *  · 모양은 에메랄드 크레스트(EMERALD_CREST 좌표)를 그대로 쓰고 색만 크림슨·핑크 실버입니다 —
         *    2D 미니 라켓·공유 카드·3D 쇼룸·폰 바탕화면이 같은 한 벌의 좌표로 그립니다. */
        { id: 'crimson_crest', name: '크림슨 크레스트', color: '#9e1f24', color2: '#ffe4e6', heart: 2, rarity: 'rare', note: '크림슨 방패에 핑크 실버 V자 날개 아크' },
        /* bm-v1.229.0 — 바이올렛 크레스트: 짙은 바이올렛 방패 판 위에 연보라 실버 테두리와 V자 날개 아크 두 겹(레어 2❤).
         *  · 미드나잇 바이올렛 프레임(#4a3aa8)·바이올렛 거트·바이올렛 그립과 헤드 면까지 같은 바이올렛 세트로
         *    맞추는 마크입니다(전체 109품목).
         *  · 모양은 에메랄드 크레스트(EMERALD_CREST 좌표)를 그대로 쓰고 색만 바이올렛·연보라 실버입니다 —
         *    2D 미니 라켓·공유 카드·3D 쇼룸·폰 바탕화면이 같은 한 벌의 좌표로 그립니다. */
        { id: 'violet_crest', name: '바이올렛 크레스트', color: '#4a3aa8', color2: '#ede8ff', heart: 2, rarity: 'rare', note: '바이올렛 방패에 연보라 실버 V자 날개 아크' }
      ]
    },
    charm: {
      label: '라켓 참', note: '손잡이 위 작은 장식',
      items: [
        { id: 'none', name: '없음', color: 'transparent', free: true, rarity: 'common' },
        { id: 'medal', name: '체전 메달', color: '#f2c14e', heart: 3, rarity: 'epic' },
        { id: 'attend30', name: '30일 출석', color: '#c6f24e', heart: 2, rarity: 'rare' },
        { id: 'streak', name: '연속 7일', color: '#ff9a8b', heart: 2, rarity: 'rare' },
        { id: 'ace', name: '에이스', color: '#8fd0ff', heart: 5, rarity: 'legend' },
        /* bm-v1.106.0 — 심연 세트용 참: 은은히 빛나는 진주 */
        { id: 'pearl', name: '심해 진주', color: '#dff6ff', heart: 3, rarity: 'epic', note: '물빛으로 빛나는 진주' },
        /* bm-v1.108.0 — 👑 카테고리 1위 참: 프리즘 결정이 매달린 혜성 */
        { id: 'comet', name: '프리즘 코멧', color: '#bfe3ff', heart: 6, rarity: 'legend', note: '프리즘 결정이 달린 혜성 참' },
        /* bm-v1.119.0 — 골드 셔틀 참: 손잡이 끝에서 바람에 흔들리는 금빛 미니 셔틀콕
         *  · 3D 쇼룸에서는 줄에 매달린 채 천천히 좌우로 흔들립니다(parts.charmSwing). */
        { id: 'goldshuttle', name: '골드 셔틀 참', color: '#f2c14e', heart: 3, rarity: 'epic', note: '손잡이 끝에서 흔들리는 금빛 셔틀콕' },
        /* bm-v1.145.0 — 번개 태그: 금빛 메탈 태그 위에 라임 번개가 새겨진 참(레어 2❤)
         *  · color 는 금빛 태그, color2 는 라임 번개 — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색 태그)은 금빛을 대표색으로 씁니다. */
        { id: 'bolt_tag', name: '번개 태그', color: '#f2c14e', color2: '#c6f24e', heart: 2, rarity: 'rare', note: '골드 메탈 태그에 라임 번개' },
        /* bm-v1.174.0 — 에메랄드 윙: 짙은 에메랄드 메탈 태그에 화이트 깃털 날개가 좌우로 뻗은 참(레어 2❤)
         *  · color 는 에메랄드 태그, color2 는 화이트 깃털 — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색 태그)은 에메랄드를 대표색으로 씁니다. */
        { id: 'wing_tag', name: '에메랄드 윙', color: '#1e7f5c', color2: '#e9fff6', heart: 2, rarity: 'rare', note: '에메랄드 메탈 태그에 화이트 깃털 날개' },
        /* bm-v1.201.0 — 코발트 윙: 짙은 코발트 메탈 태그에 아이스 실버 깃털 날개가 좌우로 뻗은 참(레어 2❤)
         *  · 모양은 에메랄드 윙과 같은 한 벌 좌표(태그 · 고리 · 깃 여섯 장)를 쓰고 색만 바꿉니다.
         *  · color 는 코발트 태그(#1e4fa3), color2 는 아이스 실버 깃털(#e8f3ff) — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색 태그)은 코발트를 대표색으로 씁니다.
         *  · 코발트 카본 프레임 · 코발트 타월 그립 · 코발트 블루 거트 · 코발트 크레스트와 코발트 4종 세트. */
        { id: 'cobalt_wing', name: '코발트 윙', color: '#1e4fa3', color2: '#e8f3ff', heart: 2, rarity: 'rare', note: '코발트 메탈 태그에 아이스 실버 깃털 날개' },
        /* bm-v1.214.0 — 크림슨 윙: 짙은 크림슨 메탈 태그에 핑크 실버 깃털 날개가 좌우로 뻗은 참(레어 2❤)
         *  · 모양은 에메랄드 윙·코발트 윙과 같은 한 벌 좌표(태그 · 고리 · 깃 여섯 장)를 쓰고 색만 바꿉니다.
         *  · color 는 크림슨 태그(#9e1f24), color2 는 핑크 실버 깃털(#ffe4e6) — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색 태그)은 크림슨을 대표색으로 씁니다.
         *  · 크림슨 카본 프레임 · 크림슨 거트 · 크림슨 그립 · 크림슨 크레스트와 크림슨 5종 세트 완성(전체 105품목). */
        { id: 'crimson_wing', name: '크림슨 윙', color: '#9e1f24', color2: '#ffe4e6', heart: 2, rarity: 'rare', note: '크림슨 메탈 태그에 핑크 실버 깃털 날개' },
        /* bm-v1.221.0 — 에메랄드 윙(emerald_wing): 짙은 에메랄드 메탈 태그에 화이트 깃털 날개가 좌우로 뻗은 참(레어 2❤)
         *  · 모양은 에메랄드 윙(wing_tag)·코발트 윙·크림슨 윙과 같은 한 벌 좌표(태그 · 고리 · 깃 여섯 장)를 씁니다.
         *  · color 는 에메랄드 태그(#1e7f5c), color2 는 화이트 깃털(#e9fff6) — 3D 쇼룸은 두 색을 모두 쓰고,
         *    2D 미니 라켓·공유 카드·바탕화면(단색 태그)은 에메랄드를 대표색으로 씁니다.
         *  · 에메랄드 티탄 프레임 · 에메랄드/에메랄드 나노 거트 · 에메랄드 그립 · 에메랄드 크레스트와 에메랄드 세트(전체 107품목). */
        { id: 'emerald_wing', name: '에메랄드 윙', color: '#1e7f5c', color2: '#e9fff6', heart: 2, rarity: 'rare', note: '에메랄드 메탈 태그에 화이트 깃털 날개' }
      ]
    },
    /* 색이 아니라 '연출' — 3D 라켓 캔버스에서 움직입니다 */
    effect: {
      label: '효과', note: '라켓 연출', fx: true,
      items: [
        { id: 'none', name: '없음', color: 'transparent', free: true, rarity: 'common', note: '깔끔한 기본 카본' },
        { id: 'speed', name: '스피드 링', color: '#7fd8ff', heart: 2, rarity: 'rare', note: '헤드 주변 회전 궤적' },
        { id: 'spark', name: '스파크 전기', color: '#9fd8ff', heart: 3, rarity: 'epic', note: '톡톡 튀는 전기 스파크' },
        { id: 'blaze', name: '블레이즈 오라', color: '#ff8a2f', heart: 3, rarity: 'epic', note: '헤드를 감싸는 불꽃' },
        { id: 'prism', name: '챔피언 프리즘', color: '#f2c14e', heart: 5, rarity: 'legend', note: '금빛 홀로그램 광채' },
        /* bm-v1.82.0 — 하트로 바로 여는 스페셜 스매시(포인트 아니라 하트) */
        { id: 'fire', name: '불꽃 스매시', color: '#ff7a2f', heart: 2, rarity: 'epic', smash: true, note: '터치하면 불꽃이 활짝' },
        { id: 'ice', name: '얼음 스매시', color: '#a9e8ff', heart: 3, rarity: 'epic', smash: true, note: '얼음 결정이 사방으로' },
        { id: 'thunder', name: '번개 셔틀', color: '#8fd0ff', heart: 3, rarity: 'legend', smash: true, note: '번개와 함께 셔틀 발사' },
        /* bm-v1.95.0 — 세트 색에 맞춘 임팩트(스매시) 6종 + 세트 연출과 짝을 이루는 색 */
        { id: 'goldbolt', name: '골드 번개', color: '#ffd84a', heart: 3, rarity: 'epic', smash: true, note: '금빛 번개가 사방으로' },
        { id: 'void', name: '보이드 스파크', color: '#8f6bff', heart: 3, rarity: 'epic', smash: true, note: '보랏빛 어둠 스파크' },
        { id: 'wind', name: '에메랄드 윈드', color: '#45e0b0', heart: 3, rarity: 'epic', smash: true, note: '초록 바람 소용돌이' },
        { id: 'blossom', name: '체리 블라썸', color: '#ff9ec4', heart: 3, rarity: 'epic', smash: true, note: '분홍 꽃잎이 흩날려' },
        { id: 'snow', name: '스노우 스톰', color: '#dff3ff', heart: 3, rarity: 'epic', smash: true, note: '눈보라가 몰아쳐' },
        { id: 'aurora', name: '오로라', color: '#9be7ff', heart: 3, rarity: 'legend', smash: true, note: '초록·보라 오로라' },
        /* bm-v1.106.0 — 새 임팩트 2종: 물결(아쿠아 리플) · 용암(마그마 코어) */
        { id: 'riptide', name: '아쿠아 리플', color: '#5ff0e6', heart: 3, rarity: 'epic', smash: true, note: '물결 링이 사방으로 퍼져' },
        { id: 'ember', name: '용암 균열', color: '#ff8b3c', heart: 3, rarity: 'epic', smash: true, note: '바닥이 갈라지며 불티가 솟아' },
        /* bm-v1.108.0 — 👑 카테고리 1위 효과: 라켓을 감싸 올라가는 별빛 리본과 프리즘 결정 */
        { id: 'celestial', name: '셀레스티얼 프리즘', color: '#a9c9ff', heart: 6, rarity: 'legend', smash: true, note: '별빛 리본이 감싸 올라가' }
      ]
    }
  };
  /* ---------- 라켓 모션 (bm-v1.86.0) ----------
   * 3D 라켓을 눌러 감상하는 트릭 모션. 파츠 탭(SLOTS)에는 넣지 않고 3D 아래 칩으로만 보여 줍니다.
   *  · 기본 드래그 회전은 그대로 무료, 트릭 모션은 하트로 열고 칩에서 바로 재생합니다.
   *  · 'motion:id' 는 파츠와 같은 하트·열림 목록(unlocked)을 씁니다(서버 가격도 motion:...). */
  PARTS.motion = {
    label: '모션', note: '라켓 회전 연출',
    items: [
      { id: 'twist', name: '손목 트위스트', color: '#7fd8ff', heart: 1, rarity: 'rare', note: '8자 스냅 트위스트 · 손목 반동' },
      { id: 'showcase', name: '쇼케이스 스핀', color: '#f2c14e', heart: 2, rarity: 'epic', note: '한 바퀴 스냅 회전 · 딱 멈춤' },
      { id: 'flip', name: '공중 3연속 스핀', color: '#ff8a2f', heart: 3, rarity: 'legend', note: '고속 3회전 · 착지 충격파' },
      /* bm-v1.108.0 — 👑 카테고리 1위 모션: 두 바퀴 상승 회전 → 별빛 안착 */
      { id: 'prismspin', name: '프리즘 크라운 스핀', color: '#c9d8ff', heart: 7, rarity: 'legend', note: '떠올라 두 바퀴 · 별빛 착지' },
      /* bm-v1.149.0 — 플레어 백스핀: 뒤로 젖혔다가 백핸드로 휘감아 도는 핑크 스핀 */
      { id: 'flare', name: '플레어 백스핀', color: '#ff9ec4', heart: 2, rarity: 'epic', note: '뒤로 젖혔다 백핸드로 휘감는 스핀' }
    ]
  };

  /* ---------- 코트 스매시 전용 6품목 (v1.28.62 스카이 클라우드 — 셔틀릭스 원본 카탈로그에 없는 파츠) ---------- */
  PARTS.frame.items.push({ id: 'sky', name: '스카이 블루', color: '#4fa8e8', heart: 3, rarity: 'epic', finish: 'metal', shine: '#eaf7ff', note: '맑은 하늘빛 메탈 프레임' });
  PARTS.string.items.push({ id: 'cloud', name: '클라우드 화이트', color: '#eaf7ff', heart: 2, rarity: 'rare', note: '구름처럼 밝은 화이트 스카이 거트' });
  PARTS.grip.items.push({ id: 'sky', name: '스카이 블루', color: '#7cc4f0', heart: 2, rarity: 'rare', weave: 'perf', note: '하늘빛 소프트 퍼포 그립' });
  PARTS.stencil.items.push({ id: 'cloud', name: '클라우드 크레스트', color: '#ffffff', color2: '#9fd4ff', heart: 2, rarity: 'rare', note: '화이트 구름 문양 + 스카이블루 테두리' });
  PARTS.charm.items.push({ id: 'cloud_puff', name: '구름 참', color: '#ffffff', color2: '#bfe6ff', heart: 2, rarity: 'rare', note: '구름 솜사탕 참 + 스카이블루 고리' });
  PARTS.effect.items.push({ id: 'cloud', name: '스카이 클라우드', color: '#cfeaff', heart: 3, rarity: 'epic', smash: true, note: '구름·바람 테마 오라' });

  var MOTIONS = ['twist', 'showcase', 'flip', 'prismspin', 'flare'];

  var SLOTS = ['frame', 'string', 'grip', 'stencil', 'charm', 'effect'];
  /* 탭 이름 — 2026-11-30: 프레임 탭이 '테두리', 안쪽 제목이 '프레임'으로 엇갈려 한 이름(프레임)으로 통일 */
  var FX_TAB = { frame: '프레임', string: '거트', grip: '그립', stencil: '스텐실', charm: '참', effect: '효과' };

  var TAU = Math.PI * 2;

  function eggProfile(o) {
    o = o || {};
    var n = Math.max(12, o.n || 20);          /* 반쪽 제어점 수(위 0 → 아래 n) */
    var bot = o.bot == null ? 0.82 : o.bot;   /* 아래(목) 좁힘 — 1이면 안 좁아짐 */
    var puff = o.puff == null ? 0.9 : o.puff; /* 정수리·어깨 살집 — 작을수록 둥글고 넓음 */
    var crown = o.crown == null ? 0.06 : o.crown;  /* 정수리를 살짝 더 볼록하게 */
    var out = [], i;
    for (i = 0; i <= n; i++) {
      var t = i / n;                              /* 0 = 정수리, 1 = 목 */
      var th = Math.PI * t;
      var s = Math.sin(th);
      /* 정수리 쪽은 살집(puff<1)을 주고, 목 쪽은 puff=1 로 부드럽게 떨어뜨립니다.
       * (끝까지 puff<1 이면 목에서 접선이 꺾여 뾰족한 톱니가 보입니다) */
      var pf = puff + (1 - puff) * Math.pow(t, 0.6);
      var x = Math.pow(Math.max(0, s), pf);
      var narrow = 1 - (1 - bot) * Math.pow(t, 1.55);
      var y = -Math.cos(th);
      /* 정수리를 아주 살짝 볼록하게 — 전체 길이로 나눠 정수리 점이 가장 위가 되게 합니다
       * (나누지 않으면 정수리 점만 아래로 꺼져 가운데에 V자 홈이 생깁니다) */
      if (t < 0.5) y -= crown * Math.pow(1 - t * 2, 2);
      y = y / (1 + crown);
      out.push([Number((x * narrow).toFixed(4)), Number(y.toFixed(4))]);
    }
    /* 가장 넓은 점이 정확히 rx 가 되게 정규화 (바디마다 rx·ry 비율이 그대로 살아납니다) */
    var wide = 0;
    for (i = 0; i <= n; i++) wide = Math.max(wide, Math.abs(out[i][0]));
    if (wide > 0) for (i = 0; i <= n; i++) out[i][0] = Number((out[i][0] / wide).toFixed(4));
    out[0] = [0, -1];
    out[n] = [0, 1];
    /* 이음매(첫 점↔마지막 점)를 정수리에 두면 그 자리만 결이 보입니다.
     * 순서를 뒤집어 이음매를 목(목 아래 T-조인트에 가려지는 곳)으로 옮깁니다. */
    return out.reverse();
  }

  var BODIES = {
    power77: {
      id: 'power77', name: '파워 77', note: '헤드헤비 · 공격형',
      accent: '#ff7a2f', decal: 'slash', free: true, cost: 0, heart: 0, rarity: 'common',
      rx: 98, ry: 120.5, hoop: 10.4, shaftR: 3.6, gripR: 13.6,
      shaftLen: 236, gripLen: 198, tJoint: 24, cone: 26,
      profile: eggProfile({ bot: 0.8, puff: 0.88, crown: 0.07 })
    },
    aero: {
      id: 'aero', name: '스피드 에어로', note: '초경량 · 드라이브형',
      accent: '#7fd8ff', decal: 'ring', free: false, cost: 0, heart: 2, rarity: 'rare',
      rx: 97, ry: 119, hoop: 9.2, shaftR: 3.4, gripR: 13.2,
      shaftLen: 241, gripLen: 196, tJoint: 18, cone: 22,
      profile: eggProfile({ bot: 0.72, puff: 0.95, crown: 0.05 })
    },
    control: {
      id: 'control', name: '컨트롤 아크', note: '올라운드 · 밸런스형',
      accent: '#f2c14e', decal: 'wing', free: false, cost: 0, heart: 3, rarity: 'epic',
      rx: 97.5, ry: 120, hoop: 9.9, shaftR: 3.5, gripR: 13.5,
      shaftLen: 231, gripLen: 204, tJoint: 21, cone: 26,
      profile: eggProfile({ bot: 0.84, puff: 0.9, crown: 0.06 })
    },
    smash: {
      id: 'smash', name: '스매시 맥스', note: '콤팩트 헤드 · 극공격',
      accent: '#cfd8e4', decal: 'block', free: false, cost: 0, heart: 5, rarity: 'legend',
      rx: 95, ry: 118, hoop: 11.2, shaftR: 3.8, gripR: 13.9,
      shaftLen: 245, gripLen: 194, tJoint: 28, cone: 28,
      profile: eggProfile({ bot: 0.82, puff: 0.86, crown: 0.08 })
    }
  };
  var BODY_IDS = ['power77', 'aero', 'control', 'smash'];
  var DEFAULT_BODY = 'power77';

  function bodyOf(id) { return BODIES[id] || BODIES[DEFAULT_BODY]; }

  function itemsOf(slot) {
    if (slot === 'body') return BODY_IDS.map(function (id) { return BODIES[id]; });
    return (PARTS[slot] && PARTS[slot].items) || [];
  }
  function itemOf(slot, id) {
    var list = itemsOf(slot);
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  function freeId(slot) {
    var list = itemsOf(slot);
    for (var i = 0; i < list.length; i++) if (list[i].free) return list[i].id;
    return list.length ? list[0].id : '';
  }

  /* ---------- 2026-12-24 12:00 점검 ① — 같은 참이 두 id 로 들어온 경우(중복 노출·중복 결제 방지) ----------
   *  · 참 '에메랄드 윙'이 기존 wing_tag(bm-v1.174.0)와 새 emerald_wing(bm-v1.221.0) 두 id 로
   *    이름·색·설명·2❤ 레어까지 똑같이 겹쳐 있어, 이미 wing_tag 를 가진 사람에게 같은 참이
   *    한 칸 더 '미리보기 ❤ 2'로 보여 두 번 결제할 위험이 있었습니다.
   *  · emerald_wing 은 SQL(heart-rpc-v1.226-all.sql · 108품목)·바탕화면·3D 와 맞물려 있으니
   *    id·가격·itemsOf 108품목 집계는 그대로 두고(이미 산 사람·SQL 모두 호환),
   *     ① 화면 카탈로그에서만 겹치는 새 칸(emerald_wing)을 접고(visibleItems → wing_tag 한 칸),
   *     ② 보유 상태는 두 id 를 한 벌로 이어 줍니다(isUnlocked 별칭).
   *    → wing_tag 보유자는 emerald_wing 도 보유로 보고, emerald_wing 보유자도 wing_tag 칸이 '보유'로 보입니다. */
  var PART_DUP = { charm: { emerald_wing: 'wing_tag' } };   /* 겹치는 새 id → 대표 id */
  function canonicalPart(slot, id) {
    var m = PART_DUP[slot];
    return (m && m[id]) || id;
  }
  function twinOf(slot, id) {
    var m = PART_DUP[slot];
    if (!m) return '';
    if (m[id]) return m[id];
    for (var k in m) if (Object.prototype.hasOwnProperty.call(m, k) && m[k] === id) return k;
    return '';
  }
  function samePart(slot, a, b) {
    if (a === b) return true;
    if (!a || !b) return false;
    return canonicalPart(slot, a) === canonicalPart(slot, b);
  }
  function dupPart(slot, id) {
    var m = PART_DUP[slot];
    return !!(m && m[id]);
  }
  /* 화면에 보여 주는 칸 — 겹치는 새 id(emerald_wing)는 접습니다. 가격표·집계(itemsOf)는 108품목 그대로 */
  function visibleItems(slot) {
    return itemsOf(slot).filter(function (it) { return !dupPart(slot, it.id); });
  }
  function colorOf(slot, id) {
    var it = itemOf(slot, id);
    return it ? it.color : 'transparent';
  }

  var INK_MAX = 6;

  function normalizeInitial(v) {
    var s = String(v == null ? '' : v);
    s = s.replace(/[\u0000-\u001f\u007f-\u009f]/g, ' ')
      .replace(/[<>&"'`]/g, '')
      .replace(/\s+/g, ' ')
      .trim();
    if (s.length > INK_MAX) {
      s = s.slice(0, INK_MAX);
      /* 이모지처럼 두 칸을 쓰는 글자가 반쪽만 남지 않게 */
      if (/[\ud800-\udbff]$/.test(s)) s = s.slice(0, -1);
    }
    return s;
  }

  /* 그립 색 밝기 — 각인 글자색을 자동으로 고릅니다(어두운 그립 = 밝은 금색, 밝은 그립 = 짙은 잉크) */
  function lumOf(hex) {
    var h = String(hex || '').trim().replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    if (!/^[0-9a-fA-F]{6}$/.test(h)) return 0.1;
    var n = parseInt(h, 16);
    function lin(c) { c = c / 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
    return 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255);
  }

  function inkOf(gripHex) {
    /* 0.32 아래(어두움)는 밝은 금색, 위(밝음)는 짙은 잉크 — 두 쪽 모두 대비 3:1 이상 */
    return lumOf(gripHex) < 0.32 ? '#f8dc96' : '#1b1f26';
  }

  /* ============================================================
   * 파츠 풀세트 조합 보너스 (bm-v1.95.0)
   *
   *  프레임 · 거트 · 그립(히든은 효과·참까지)을 한 계열로 맞추면 3D 쇼룸에서
   *  라켓 아래 바닥 오라 색이 바뀌고, 세트마다 다른 특수 연출이 켜집니다.
   *
   *  · 공개 6종 — 조건을 화면에 그대로 보여 줍니다(무엇을 사면 되는지 바로 보임).
   *  · 히든 10종 — 조건을 숨기고 '??? 히든 조합 (0/10 발견)'으로만 표시합니다.
   *    맞추는 순간 축하 토스트 + 3D 연출 + 발견 목록에 영구 기록(found).
   *  · 모든 조건은 실제로 존재하는 파츠 id 만 씁니다 — 어떤 조합도 100% 발동 가능합니다
   *    (test/v195.test.js 가 SETS 의 모든 need 를 PARTS 와 대조합니다).
   *  · 저장은 지금처럼 theme.gear.custom 한 칸 — 그 안에 found 배열만 더합니다
   *    (새 시트 칸·새 DB 컬럼 없음, 예전 저장값과 그대로 호환).
   * ============================================================ */
  var SETS = [
    /* ---------- 히든 10 (먼저 — 같은 조합이면 히든이 우선) ---------- */
    {
      id: 'phantom', name: '팬텀 라이트닝', emoji: '🌩', hidden: true, fx: 'voidbolt',
      color: '#a487ff', color2: '#efe6ff', tag: '보랏빛 낙뢰', hint: '오닉스 티타늄 프레임 · 미드나잇 블랙 거트 · 바이올렛 그립 · 보이드/번개/골드번개 효과',
      desc: '보랏빛 번개가 어둠 속에서 라켓으로 떨어져요',
      need: [['frame', 'onyx'], ['string', 'black'], ['grip', 'violet'], ['effect', ['void', 'thunder', 'goldbolt']]]
    },
    {
      id: 'blizzard', name: '블리자드', emoji: '🌨', hidden: true, fx: 'snowstorm',
      color: '#d5f0ff', color2: '#9ed8ff', tag: '절대영도 눈보라', hint: '글레이셔 블루 프레임 · 화이트/아이스 거트 · 아크 화이트/아이스 그립 · 스노우/얼음/에메랄드 효과',
      desc: '쇼룸 전체에 눈보라가 몰아치고 바닥이 얼어붙어요',
      need: [['frame', 'ice'], ['string', ['white', 'ice']], ['grip', ['white', 'ice']], ['effect', ['snow', 'ice', 'wind']]]
    },
    {
      id: 'phoenix', name: '불사조', emoji: '🔥', hidden: true, fx: 'pillar',
      color: '#ff8a2f', color2: '#ffd166', tag: '불꽃 기둥', hint: '파이어 레드 프레임 · 크림슨 거트·그립 · 불꽃/블레이즈/블라썸 효과',
      desc: '바닥에서 불꽃 기둥이 솟아오르고 불티가 흩날려요',
      need: [['frame', 'red'], ['string', 'crimson'], ['grip', 'crimson'], ['effect', ['fire', 'blaze', 'blossom']]]
    },
    {
      id: 'cyclone', name: '사이클론', emoji: '🌪', hidden: true, fx: 'cyclone',
      color: '#45e0b0', color2: '#c6ffe9', tag: '태풍 소용돌이', hint: '에메랄드 티탄 프레임·그립 · 형광 라임 거트 · 에메랄드 윈드/스피드 효과',
      desc: '라켓 둘레로 바람 링이 돌고 초록 소용돌이가 솟아요',
      need: [['frame', 'emerald'], ['string', 'lime'], ['grip', 'emerald'], ['effect', ['wind', 'speed']]]
    },
    {
      id: 'champion', name: '챔피언 골드', emoji: '🏆', hidden: true, fx: 'confetti',
      color: '#ffd166', color2: '#fff3c4', tag: '금가루 컨페티', hint: '아크 화이트 프레임 · 골드 거트·그립 · 체전 메달/에이스 참',
      desc: '금가루가 눈처럼 내리고 챔피언 메달이 빛나요',
      need: [['frame', 'white'], ['string', 'gold'], ['grip', 'gold'], ['charm', ['medal', 'ace']]]
    },
    {
      id: 'cyber', name: '네온 사이버', emoji: '🟩', hidden: true, fx: 'cyber',
      color: '#7cffd4', color2: '#c6f24e', tag: '네온 그리드', hint: '스텔스 카본 프레임 · 형광 라임 거트 · 민트 그립 · 에메랄드 윈드/스피드 효과',
      desc: '바닥에 네온 그리드가 켜지고 빛줄기가 돌아요',
      need: [['frame', 'carbon'], ['string', 'lime'], ['grip', 'mint'], ['effect', ['speed', 'wind']]]
    },
    {
      id: 'aurora', name: '프리즘 오로라', emoji: '🌌', hidden: true, fx: 'aurora',
      color: '#9be7ff', color2: '#b48cff', tag: '오로라 커튼', hint: '미드나잇 바이올렛 프레임·그립 · 바이올렛 거트 · 오로라/프리즘 효과',
      desc: '라켓 뒤로 초록·보라 오로라 커튼이 흘러요',
      need: [['frame', 'violet'], ['string', 'violet'], ['grip', 'violet'], ['effect', ['aurora', 'prism']]]
    },
    /* bm-v1.106.0 — 새 히든 2종: 심해(물결) · 마그마(용암) */
    {
      id: 'abyss', name: '심연의 왕관', emoji: '🌊', hidden: true, fx: 'riptide',
      color: '#4ad9e6', color2: '#cdfbff', tag: '심해의 물결',
      hint: '딥 틸 티탄 프레임 · 아쿠아 거트 · 파스텔 민트 그립 · 심해 진주/에이스 참',
      desc: '라켓 아래로 물결이 번지고 진주빛 물방울이 떠올라요',
      need: [['frame', 'teal'], ['string', 'aqua'], ['grip', 'mint'], ['charm', ['pearl', 'ace']]]
    },
    {
      id: 'magmaCore', name: '마그마 코어', emoji: '🌋', hidden: true, fx: 'ember',
      color: '#ff7a2f', color2: '#ffcf8a', tag: '갈라진 용암',
      hint: '코퍼 브론즈 프레임 · 코퍼 거트 · 크림슨 그립 · 용암 균열/블레이즈 효과',
      desc: '바닥이 갈라지고 용암 불티가 라켓을 감싸요',
      need: [['frame', 'copper'], ['string', 'copper'], ['grip', 'crimson'], ['effect', ['ember', 'blaze']]]
    },
    /* bm-v1.108.0 — 👑 최상위 히든 세트: 오팔 프레임 · 스타라이트 거트 · 로열 오로라 그립 · 셀레스티얼 효과
     *  네 칸이 모두 '카테고리 1위 최고가' 파츠라, 모으는 사람에게 가장 먼 목표가 됩니다. */
    {
      id: 'celestialCrown', name: '셀레스티얼 크라운', emoji: '👑', hidden: true, fx: 'celestial',
      color: '#a9c9ff', color2: '#e8eeff', tag: '별빛 왕관',
      hint: '셀레스티얼 오팔 프레임 · 스타라이트 프리즘 거트 · 로열 오로라 그립 · 셀레스티얼 프리즘 효과',
      desc: '라켓을 감싸 올라가는 별빛 리본이 왕관처럼 빛나요',
      need: [['frame', 'celestia'], ['string', 'starlight'], ['grip', 'royalaurora'], ['effect', 'celestial']]
    },
    /* ---------- 공개 6 (조건을 화면에 그대로) ---------- */
    {
      id: 'thunderGold', name: '썬더 골드', emoji: '⚡', hidden: false, fx: 'lightning',
      color: '#ffd200', color2: '#fff6c2', tag: '전체 낙뢰', tone: '노랑',
      desc: '화면 위에서 노란 번개가 라켓으로 내리쳐요',
      need: [['frame', 'gold'], ['string', 'gold'], ['grip', 'gold']]
    },
    {
      id: 'blazeRed', name: '블레이즈 레드', emoji: '🔥', hidden: false, fx: 'flame',
      color: '#ff5a2f', color2: '#ffc36b', tag: '불꽃 오라', tone: '레드',
      desc: '바닥에서 불티가 솟고 라켓이 붉게 달아올라요',
      need: [['frame', 'red'], ['string', 'crimson'], ['grip', ['coral', 'crimson']]]
    },
    {
      id: 'frostIce', name: '프로스트 아이스', emoji: '❄', hidden: false, fx: 'frost',
      color: '#a9e8ff', color2: '#ffffff', tag: '서리 오라', tone: '블루',
      desc: '바닥이 얼어붙고 서리 결정이 천천히 떠다녀요',
      need: [['frame', 'white'], ['string', ['cobalt', 'ice']], ['grip', ['ice', 'white']]]
    },
    {
      id: 'darkOnyx', name: '다크 오닉스', emoji: '🌑', hidden: false, fx: 'void',
      color: '#8a6cff', color2: '#d9ccff', tag: '어둠 스파크', tone: '블랙',
      desc: '보랏빛 어둠 스파크가 라켓을 감싸요',
      need: [['frame', 'onyx'], ['string', 'black'], ['grip', 'black']]
    },
    /* bm-v1.106.0 — 새 공개 2종: 물결(아쿠아 리프) · 용암(코퍼 포지) */
    {
      id: 'aquaRipple', name: '아쿠아 리프', emoji: '💧', hidden: false, fx: 'riptide',
      color: '#4ad9e6', color2: '#cdfbff', tag: '물결 파문', tone: '아쿠아',
      desc: '라켓에서 물결이 퍼져 나가고 물방울이 맺혀요',
      need: [['frame', 'teal'], ['string', 'aqua'], ['grip', 'aqua']]
    },
    {
      id: 'copperForge', name: '코퍼 포지', emoji: '🔥', hidden: false, fx: 'ember',
      color: '#e2743a', color2: '#ffd9a0', tag: '용암 열기', tone: '코퍼',
      desc: '구리빛 라켓에 열기가 오르고 불티가 튀어요',
      need: [['frame', 'copper'], ['string', 'copper'], ['grip', 'copper']]
    }
  ];
  var HIDDEN_SETS = SETS.filter(function (s) { return s.hidden; });

  function setById(id) {
    for (var i = 0; i < SETS.length; i++) if (SETS[i].id === id) return SETS[i];
    return null;
  }

  /* bm-v1.96.0 — 조건 하나가 받아 주는 파츠 id 목록
   *  힌트만 보고 맞춰도 발동하게, 한 칸에 여러 파츠를 허용할 수 있습니다.
   *  예) ['effect', ['snow', 'ice']] → 스노우 스톰이든 얼음 스매시든 인정 */
  function needIds(need) {
    return Array.isArray(need && need[1]) ? need[1] : [need && need[1]];
  }

  /* 이 세트에서 지금 몇 파츠가 맞았는지 — 화면의 '2/3 노랑 파츠' 숫자
   *  · setHitRaw 는 이미 정리된 custom 을 그대로 받습니다(3D 가 매 프레임 부를 때
   *    정리(normalizeCustom)를 되풀이하지 않도록). */
  function setHitRaw(c, set) {
    var out = [];
    for (var i = 0; i < set.need.length; i++) {
      var need = set.need[i];
      var ids = needIds(need);
      var curId = c[need[0]];
      var got = ids.indexOf(curId) >= 0;
      var it = itemOf(need[0], got ? curId : ids[0]);
      out.push({
        slot: need[0], id: ids[0], ids: ids, got: got, curId: curId,
        name: ids.map(function (id) {
          var x = itemOf(need[0], id);
          return x ? x.name : id;
        }).join(' / '),
        label: (PARTS[need[0]] && PARTS[need[0]].label) || need[0]
      });
    }
    var hits = out.filter(function (n) { return n.got; }).length;
    return { need: out, hits: hits, total: out.length, complete: hits === out.length };
  }
  function setHit(c, set) { return setHitRaw(normalizeCustom(c), set); }

  /* 지금 입은 조합에서 발동한 세트(여럿이면 히든 우선, 그다음 파츠가 많이 맞은 것) */
  function activeSetRaw(c) {
    var best = null, bestScore = -1;
    for (var i = 0; i < SETS.length; i++) {
      var h = setHitRaw(c, SETS[i]);
      if (!h.complete) continue;
      var score = (SETS[i].hidden ? 100 : 0) + h.hits;
      if (score > bestScore) { best = { set: SETS[i], hit: h }; bestScore = score; }
    }
    return best;
  }
  function activeSet(c) { return activeSetRaw(normalizeCustom(c)); }

  function blankCustom() {
    var o = { unlocked: [], body: DEFAULT_BODY, found: [], initial: '' };
    SLOTS.forEach(function (slot) { o[slot] = freeId(slot); });
    return o;
  }

  /* 셔틀릭스 normalizeCustom 과 같은 정리이되, 보유(unlocked) 검사만 뺐습니다 —
   * 코트 스매시는 스킨 cfg 가 곧 그 스킨의 구성이자 소유라서 모든 파츠를 그대로 입습니다. */
  function normalizeCustom(o) {
    if (typeof o === 'string') o = U.jsonParse(o, null);
    if (!o || typeof o !== 'object') return blankCustom();
    var out = blankCustom();
    out.body = BODIES[String(o.body == null ? '' : o.body)] ? String(o.body) : DEFAULT_BODY;
    out.initial = normalizeInitial(o.initial);
    SLOTS.forEach(function (slot) {
      var want = String(o[slot] == null ? '' : o[slot]).trim();
      out[slot] = itemOf(slot, want) ? want : freeId(slot);
    });
    out.found = [];
    out.unlocked = [];
    return out;
  }

  /* viewer 가 ctx.store.state.me = { cfg } 로 넘겨 준 현재 스킨 구성을 읽습니다 */
  function customOf(me) {
    if (me && me.cfg) return normalizeCustom(me.cfg);
    return normalizeCustom(me && me.custom);
  }

  /* 셔틀릭스의 거트 상태(prime/ok/worn/broken)를 코트 스매시 '내 거트 D-day'(localStorage courtsmash.gut.v1)로 옮깁니다.
   *  · 교체일이 지났으면 'worn'(거트가 살짝 늘어짐) — 줄 끊김(broken)은 게임 라켓 미리보기에서 쓰지 않습니다. */
  function conditionOf(state, now) {
    var level = 'ok';
    try {
      var raw = root.localStorage && root.localStorage.getItem('courtsmash.gut.v1');
      if (raw) {
        var g = JSON.parse(raw);
        if (g && g.date) {
          var base = new Date(g.date + 'T00:00:00');
          if (!isNaN(base.getTime())) {
            var cycle = Number(g.cycle) || 45;
            var due = new Date(base.getTime() + cycle * 86400000); due.setHours(0, 0, 0, 0);
            var today = new Date(); today.setHours(0, 0, 0, 0);
            if (Math.round((due.getTime() - today.getTime()) / 86400000) < 0) level = 'worn';
          }
        }
      }
    } catch (e) { /* 기본 ok */ }
    return { level: level };
  }

  /* 꾸미기(부위 탭) 모드·잠긴 파츠 미리보기는 코트 스매시 쇼룸에서 쓰지 않습니다 */
  var stageMode = 'smash';
  function stageModeGet() { return 'smash'; }
  function tryOnCustom(c) { return c; }
  function pickSlot() { return false; }

  var WING_FEATHERS = [
    { b: [0.08, -0.06], c1: [0.60, -0.64], t: [1.04, -0.80], c2: [0.54, -0.10], a: 0.82 },
    { b: [0.08, 0.14], c1: [0.54, -0.06], t: [0.94, 0.20], c2: [0.46, 0.38], a: 0.52 }
  ];
  function wingPt(p, sd, k) { return [k.cx + sd * p[0] * k.wx, k.cy + p[1] * k.wy]; }
  function wingPathSvg(f, sd, k) {
    var b = wingPt(f.b, sd, k), c1 = wingPt(f.c1, sd, k), t = wingPt(f.t, sd, k), c2 = wingPt(f.c2, sd, k);
    return 'M' + b[0].toFixed(2) + ' ' + b[1].toFixed(2) +
      'Q' + c1[0].toFixed(2) + ' ' + c1[1].toFixed(2) + ' ' + t[0].toFixed(2) + ' ' + t[1].toFixed(2) +
      'Q' + c2[0].toFixed(2) + ' ' + c2[1].toFixed(2) + ' ' + b[0].toFixed(2) + ' ' + b[1].toFixed(2) + 'Z';
  }
  function wingEdgeSvg(f, sd, k) {
    var b = wingPt(f.b, sd, k), t = wingPt(f.t, sd, k);
    return 'M' + b[0].toFixed(2) + ' ' + b[1].toFixed(2) + 'L' + t[0].toFixed(2) + ' ' + t[1].toFixed(2);
  }

  /* ---------- 깃털 아크 (bm-v1.154.0) ----------
   *  셔틀콕 깃털의 곡선을 본뜬 세 겹 아크 — 헤드 안쪽을 넓게 감싸는 마크입니다.
   *  좌표는 헤드 중심을 (0,0), 헤드 반지름을 1 로 둔 정규화 값이라
   *  미니 라켓(SVG·캔버스)·3D 텍스처·바탕화면이 **같은 한 벌**을 함께 씁니다. */
  var FEATHER_ARCS = [
    { a: [-0.78, 0.16], c: [0.00, -1.02], b: [0.78, 0.16], w: 2.2 },
    { a: [-0.62, 0.50], c: [0.00, -0.48], b: [0.62, 0.50], w: 1.6 },
    { a: [-0.44, 0.76], c: [0.00, 0.00], b: [0.44, 0.76], w: 1.3 }
  ];
  /* 정규화 점 → 화면 점 (k: cx·cy·wx·wy) */
  function featherPt(p, k) { return [k.cx + p[0] * k.wx, k.cy + p[1] * k.wy]; }
  /* 깃 끝 — 아크가 꺾여 나가는 방향으로 짧게 뽑은 라임 꼬리 */
  function featherTip(f, p, k, len) {
    var dx = p[0] - f.c[0], dy = p[1] - f.c[1];
    var d = Math.sqrt(dx * dx + dy * dy) || 1;
    var tip = [p[0] + (dx / d) * (len || 0.16), p[1] + (dy / d) * (len || 0.16)];
    return [featherPt(p, k), featherPt(tip, k)];
  }

  /* ---------- 에메랄드 크레스트 (bm-v1.178.0) ----------
   *  짙은 에메랄드 방패 판 위에 화이트 방패 테두리 + V자 날개 아크 두 겹 — 헤드 가운데를 덮는 마크.
   *  좌표는 헤드 중심을 (0,0), 헤드 반지름을 1 로 둔 정규화 값이라
   *  미니 라켓(SVG·캔버스)·3D 텍스처·3D 텍스처 없는 라켓 그림·바탕화면이 **같은 한 벌**을 씁니다. */
  var EMERALD_CREST = {
    /* 방패 판 — 위는 평평하고 아래로 갈수록 오므라들어 꼭짓점으로 모입니다 */
    plate: [
      [-0.44, -0.50], [0.44, -0.50], [0.44, -0.06], [0.30, 0.20], [0, 0.52], [-0.30, 0.20], [-0.44, -0.06]
    ],
    /* V자 날개 아크 두 겹 — 위쪽이 길고 진하며, 아래쪽은 짧게 받쳐 줍니다 */
    wings: [
      { p: [[-0.36, -0.24], [0, 0.02], [0.36, -0.24]], w: 1.7 },
      { p: [[-0.26, 0.12], [0, 0.32], [0.26, 0.12]], w: 1.2 }
    ]
  };

  function geomOf(custom) {
    var c = (custom && typeof custom === 'object') ? custom : null;
    var b = bodyOf(c && c.body);
    var gripY0 = b.ry + b.shaftLen;
    var gripY1 = gripY0 + b.gripLen;
    return {
      id: b.id, name: b.name, note: b.note, accent: b.accent, decal: b.decal,
      rx: b.rx, ry: b.ry, hoop: b.hoop, shaftR: b.shaftR, gripR: b.gripR,
      shaftLen: b.shaftLen, gripLen: b.gripLen, tJoint: b.tJoint, cone: b.cone,
      profile: b.profile,
      top: -b.ry, headBottom: b.ry,
      throatY: b.ry + b.tJoint * 0.62,
      gripY0: gripY0, gripY1: gripY1,
      mid: (b.ry + gripY1) / 2 - b.ry,
      span: gripY1 + b.ry
    };
  }

  var SMASH_MS = 1250;
  var SMASH_PALETTE = {
    fire: { core: '#fff7dc', hot: '#ffd166', mid: '#ff8a2f', deep: '#ff3b2f', ring: '#ffb347', tail: 'rgba(255,120,40,', mist: 'rgba(255,180,90,' },
    ice: { core: '#ffffff', hot: '#d8f6ff', mid: '#7fd8ff', deep: '#4aa9ff', ring: '#a9e8ff', tail: 'rgba(150,225,255,', mist: 'rgba(200,240,255,' },
    thunder: { core: '#ffffff', hot: '#d6ecff', mid: '#7fd8ff', deep: '#3f7cf2', ring: '#9fd8ff', tail: 'rgba(150,210,255,', mist: 'rgba(190,225,255,' },
    /* bm-v1.95.0 — 세트 색과 짝을 이루는 임팩트 6종 */
    goldbolt: { core: '#fffce0', hot: '#fff2a8', mid: '#ffd84a', deep: '#c99000', ring: '#ffe98a', tail: 'rgba(255,216,74,', mist: 'rgba(255,240,170,' },
    void: { core: '#f2ecff', hot: '#cbb8ff', mid: '#8f6bff', deep: '#4a2fb0', ring: '#b49aff', tail: 'rgba(143,107,255,', mist: 'rgba(200,180,255,' },
    wind: { core: '#f0fff8', hot: '#b6ffe6', mid: '#45e0b0', deep: '#0f8f68', ring: '#8ff5d2', tail: 'rgba(69,224,176,', mist: 'rgba(190,255,232,' },
    blossom: { core: '#fff6fa', hot: '#ffd3e6', mid: '#ff9ec4', deep: '#c94a7a', ring: '#ffc2da', tail: 'rgba(255,158,196,', mist: 'rgba(255,220,235,' },
    snow: { core: '#ffffff', hot: '#eafaff', mid: '#c6ecff', deep: '#7fb6d9', ring: '#dff3ff', tail: 'rgba(223,243,255,', mist: 'rgba(235,250,255,' },
    aurora: { core: '#f4ffff', hot: '#c6ffe9', mid: '#7ce7d0', deep: '#4f7be0', ring: '#9be7ff', tail: 'rgba(124,231,208,', mist: 'rgba(190,235,255,' },
    /* bm-v1.106.0 — 물결 · 용암 */
    riptide: { core: '#f4ffff', hot: '#cdfbff', mid: '#5ff0e6', deep: '#1c8fa8', ring: '#9ff6ee', tail: 'rgba(95,240,230,', mist: 'rgba(205,251,255,' },
    ember: { core: '#fff6e0', hot: '#ffcf8a', mid: '#ff8b3c', deep: '#b8340c', ring: '#ffb066', tail: 'rgba(255,139,60,', mist: 'rgba(255,205,150,' },
    /* bm-v1.108.0 — 셀레스티얼: 별빛 화이트 코어 + 오팔 블루 (따뜻한 크림색은 쓰지 않습니다 —
     *  스매시 궤적·섬광이 노랗게 뜨거워 보이면 '얼음빛 왕관'이 아니라 불꽃처럼 보입니다) */
    celestial: { core: '#ffffff', hot: '#eaf2ff', mid: '#a9c9ff', deep: '#4a4bb8', ring: '#d9c9ff', tail: 'rgba(169,201,255,', mist: 'rgba(232,238,255,' },
    none: { core: '#ffffff', hot: '#eaffb0', mid: '#c6f24e', deep: '#7fd8ff', ring: '#c6f24e', tail: 'rgba(198,242,78,', mist: 'rgba(220,255,170,' }
  };
  function smashPalette(id) { return SMASH_PALETTE[id] || SMASH_PALETTE.none; }
  function fxKind(id) {
    var f = String(id || '');
    if (f === 'fire' || f === 'ice' || f === 'thunder') return f;
    /* 새 임팩트도 결은 가장 가까운 연출(불·얼음·번개)을 빌려 그리고, 색은 팔레트가 정합니다 */
    if (f === 'goldbolt' || f === 'void' || f === 'aurora') return 'thunder';
    if (f === 'wind' || f === 'snow' || f === 'riptide') return 'ice';
    if (f === 'blossom' || f === 'ember') return 'fire';
    /* bm-v1.108.0 — 2D 폴백에서도 셀레스티얼은 결정 조각(얼음 결)으로 그립니다 */
    if (f === 'celestial') return 'ice';
    return 'none';
  }

  /* 지금 입은 효과의 스매시 이름 — 버튼·토스트가 같은 말을 쓰게 */
  function smashLabel(id) {
    var it = itemOf('effect', id);
    return (it && it.smash) ? it.name : '스매시';
  }

  /* 씨앗으로만 만드는 난수 — 같은 순간이면 언제 다시 그려도 같은 모양 */
  function seedRand(seed) {
    var x = Math.sin(seed * 12.9898) * 43758.5453;
    return x - Math.floor(x);
  }

  /* ============================================================
   * 스매시 연출 (bm-v1.84.0 — 완전히 새로)
   *  · 실제 셔틀콕(코르크 + 깃 16장)이 손목 스윙 궤적을 그리며 튀어나가고,
   *    불·얼음·번개 색의 꼬리와 파편이 함께 날아갑니다.
   *  · kind='slam' 이면 라켓이 코트 바닥을 내려찍어, 바닥 충격 링·금 간 판·파편과
   *    함께 헤드·거트가 산산이 부서졌다가 마지막에 다시 맞춰집니다.
   *  · 모든 파티클은 지난 시간(ms)만으로 매 프레임 새로 계산합니다 — 상태를 쌓지 않아
   *    프레임이 밀려도 모양이 같고, 60fps에서 가볍습니다.
   * ============================================================ */
  /* ============================================================
   * 실제 타격 연출 (bm-v1.86.0)
   *   ① 날아오기·백스윙   0 ~ 250ms  셔틀콕이 멀리서 포물선으로, 라켓은 뒤로 젖힘
   *   ② 스윙·임팩트     250 ~ 346ms  채찍처럼 휘둘러 정타 (+30ms 히트스톱)
   *   ③ 폭발·고속 발사  ~ 520ms      타점에서 효과 폭발, 셔틀콕이 화면 앞으로
   *  · 불·얼음·번개는 오프스크린 캔버스에 **한 번만 구운** 스프라이트를
   *    'lighter'(가산)로 겹쳐 그립니다 — 매 프레임 그라데이션·shadowBlur 를
   *    새로 만들지 않아 중급 안드로이드에서도 55~60fps 가 유지됩니다.
   * ============================================================ */
  var WIND_MS = 250;                 /* 1단계 — 0.22~0.28s */
  var SWING_MS = 96;                 /* 2단계 — 0.08~0.12s */
  var HITSTOP_MS = 30;               /* 타격 순간 프레임 멈춤 20~35ms */
  var HIT_AT = WIND_MS + SWING_MS;   /* 임팩트 시각 */
  var BOOM_MS = 520;                 /* 3단계 — 0.45~0.55s */
  var SHATTER_MS = 470;              /* 바닥 강타 — 헤드가 부서져 있는 시간 */

  function clamp01(p) { return p < 0 ? 0 : (p > 1 ? 1 : p); }
  function clampN(x, lo, hi) { return x < lo ? lo : (x > hi ? hi : x); }
  function easeOut3(p) { p = clamp01(p); return 1 - Math.pow(1 - p, 3); }
  function easeIn3(p) { p = clamp01(p); return p * p * p; }
  function easeInOut3(p) { p = clamp01(p); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }

  /* 히트스톱 — 정타 순간 30ms 동안 화면이 그대로 멈춘 뒤 이어집니다 */
  function smashClock(ms) {
    var m = Math.max(0, Number(ms) || 0);
    if (m <= HIT_AT) return m;
    if (m <= HIT_AT + HITSTOP_MS) return HIT_AT;
    return m - HITSTOP_MS;
  }
  /* 0 = 날아오기, 1 = 스윙, 2 = 폭발 */
  function smashPhase(ms) {
    var c = smashClock(ms);
    return c < WIND_MS ? 0 : (c < HIT_AT ? 1 : 2);
  }

  /* 코트 스매시 전용 효과 'cloud' 팔레트 (스카이 클라우드) */
  SMASH_PALETTE.cloud = { core: '#ffffff', hot: '#eaf7ff', mid: '#9fd4ff', deep: '#4f7be0', ring: '#cfeaff', tail: 'rgba(159,212,255,', mist: 'rgba(220,242,255,' };

  var MOTION_MS = { twist: 1700, showcase: 1800, flip: 2000, prismspin: 2100, flare: 1950 };

  /* 모션별 '한 방' 시점 — f 는 재생 시간에 대한 비율(0~1).
   *  · spin = 회전 피크(짧은 원형 바람 링 + 튀는 스파크)
   *  · land = 마무리 임팩트(이중 충격파 링 · 글로우 · 펀치 · 착지음) */
  var MOTION_FX = {
    twist: [
      { f: 0.20, kind: 'spin', power: 0.42 },
      { f: 0.47, kind: 'spin', power: 0.52 },
      { f: 0.72, kind: 'spin', power: 0.58 },
      { f: 0.90, kind: 'land', power: 0.72 }
    ],
    showcase: [
      { f: 0.34, kind: 'spin', power: 0.55 },
      { f: 0.64, kind: 'spin', power: 0.70 },
      { f: 0.95, kind: 'land', power: 0.85 }
    ],
    flip: [
      { f: 0.33, kind: 'spin', power: 0.55 },
      { f: 0.52, kind: 'spin', power: 0.70 },
      { f: 0.72, kind: 'spin', power: 0.85 },
      { f: 0.86, kind: 'land', power: 1.00 }
    ],
    /* bm-v1.108.0 — 프리즘 크라운 스핀: 천천히 떠올라 두 바퀴(720°), 마지막에 별빛 안착 */
    prismspin: [
      { f: 0.30, kind: 'spin', power: 0.52 },
      { f: 0.52, kind: 'spin', power: 0.70 },
      { f: 0.74, kind: 'spin', power: 0.88 },
      { f: 0.90, kind: 'land', power: 1.00 }
    ],
    /* bm-v1.149.0 — 플레어 백스핀: 젖히는 순간 한 번, 백핸드 스냅에서 두 번, 마무리 착지 한 번 */
    flare: [
      { f: 0.22, kind: 'spin', power: 0.44 },
      { f: 0.42, kind: 'spin', power: 0.62 },
      { f: 0.66, kind: 'spin', power: 0.80 },
      { f: 0.90, kind: 'land', power: 0.92 }
    ]
  };
  function motionDur(kind) { return MOTION_MS[kind] || 2000; }
  /* 이벤트 목록 — ms 로 환산해 돌려줍니다(2D·3D·소리가 같은 값을 씁니다) */
  function motionEvents(kind) {
    var list = MOTION_FX[kind] || [], dur = motionDur(kind), out = [], i;
    for (i = 0; i < list.length; i++) {
      out.push({ at: Math.round(list[i].f * dur), kind: list[i].kind, power: list[i].power });
    }
    return out;
  }
  /* 마지막 한 방(착지)이 몇 ms 에 터지는지 */
  function motionLandAt(kind) {
    var ev = motionEvents(kind), i;
    for (i = ev.length - 1; i >= 0; i--) if (ev[i].kind === 'land') return ev[i].at;
    return Math.round(motionDur(kind) * 0.9);
  }
  /* 회전 피크 시각만 — 소리(휘두름)가 회전 박자에 맞춰 울립니다 */
  function motionSpins(kind) {
    var ev = motionEvents(kind), out = [], i;
    for (i = 0; i < ev.length; i++) if (ev[i].kind === 'spin') out.push(ev[i].at);
    return out;
  }
  /* el(ms) 기준으로 방금 터진 한 방 — ageMs 창 안에서 가장 최근 것(없으면 null) */
  function motionHit(kind, el, ageMs) {
    var ev = motionEvents(kind), win = ageMs || 300, best = null, i;
    for (i = 0; i < ev.length; i++) {
      var d = el - ev[i].at;
      if (d >= 0 && d < win && (!best || d < best.dt)) {
        best = { at: ev[i].at, kind: ev[i].kind, power: ev[i].power, dt: d };
      }
    }
    return best;
  }
  function motionPose(kind, el) {
    var dur = MOTION_MS[kind] || 2200;
    var p = clamp01((Number(el) || 0) / dur);
    var out = { yaw: 0, pitch: 0, roll: 0, dy: 0, sq: 1, imp: 0, impKind: '' };
    if (kind === 'twist') {
      /* 손목 트위스트 — 잡고 비트는 8자 스핀.
       *  · 붙는 구간을 0.07 로 줄여 첫 비트가 바로 '확' 꺾이고, 비트마다 손목이
       *    날카롭게 튀었다 잦아드는 톱니(snap)를 얹었습니다. 끝은 0.9 부터 딱 풀립니다. */
      var w = p * TAU * 2;
      var env = Math.min(1, Math.pow(clamp01(p / 0.07), 0.6));            /* 0.07 만에 붙음 */
      var rel = p > 0.9 ? 1 - easeInOut3((p - 0.9) / 0.1) : 1;             /* 끝은 딱 */
      var beat = 0.88 + 0.12 * Math.abs(Math.cos(w * 0.5));                /* 비트마다 살짝 느려짐 */
      var snp = Math.sin(w * 0.5);
      out.yaw = Math.sin(w) * 0.7 * env * rel * beat;
      out.pitch = Math.sin(p * TAU) * 0.18 * rel;
      out.roll = Math.cos(w + 0.6) * 0.13 * rel + snp * snp * snp * 0.05 * rel;
      out.dy = Math.sin(p * TAU) * 2.2 * rel;
      out.sq = 1 + 0.018 * Math.abs(snp) * rel;
    } else if (kind === 'showcase') {
      /* 쇼케이스 스핀 — 손목으로 라켓을 **한 바퀴(360°) '확' 돌리고 딱 서기**
       *  · 회전은 roll(화면 안에서 도는 손목 돌리기) — yaw 로만 돌리면 90°·270° 에서
       *    칼날처럼 얇아져 사라진 것처럼 보입니다(bm-v1.87.0).
       *  · bm-v1.102.0 — 느릿한 ease-in-out 대신 0.08 안에 최고 속도까지 붙고
       *    끝 5%에서 딱 멈추는 속도 곡선. 끝 각도가 정확히 2π 라 화면이 튀지 않습니다. */
      var t2 = clamp01((p - 0.04) / 0.92);         /* 0.96 에 회전 완료 → 뒤는 정지 포즈 */
      var e2;
      if (t2 <= 0.08) e2 = Math.pow(t2 / 0.08, 1.4) * 0.055;              /* 스냅 가속 */
      else if (t2 <= 0.95) e2 = 0.055 + (t2 - 0.08) * (0.893 / 0.87);      /* 최고 속도 유지 */
      else e2 = 0.948 + Math.pow((t2 - 0.95) / 0.05, 0.7) * 0.052;         /* 딱 멈춤 */
      out.roll = TAU * Math.min(1, e2);
      out.yaw = Math.sin(t2 * Math.PI) * 0.26;
      out.pitch = 0.26 * Math.sin(t2 * Math.PI) - 0.05 * (1 - t2);   /* 끝은 정확히 0(튐 없음) */
      out.dy = -6 * Math.sin(t2 * Math.PI);
      /* 마무리 — 회전이 끝난 뒤 짧게 눌렸다 올라오는 반동(오버슈트 → 안착) */
      var lts = p - 0.96;
      if (lts > 0) {
        var decs = Math.exp(-lts * 30);
        out.sq = 1 - 0.05 * decs * Math.sin(lts * 220);
        out.dy += 4 * decs * Math.sin(lts * 200);
      }
    } else if (kind === 'flare') {
      /* 플레어 백스핀 — bm-v1.149.0
       *  · 뒤로 젖히는 테이크백(반 시계로 감았다가) → 백핸드 스냅으로 1.5바퀴(540°)를
       *    고속으로 휘감고 → 마지막 반 바퀴는 미끄러지듯 풀리며 정면에 안착합니다.
       *  · roll 합계 = -0.42(테이크백) + (3π + 0.42)(스냅) + π(정착) = 4π —
       *    끝 각도가 2π 의 배수라 화면이 튀지 않고 정면에서 섭니다(flip·showcase 와 같은 규칙). */
      var FB_WIND = 0.14, FB_SNAP = 0.80, FB_BACK = -0.42;
      if (p < FB_WIND) {
        var fw = easeOut3(p / FB_WIND);
        out.roll = FB_BACK * fw;
        out.pitch = -0.30 * fw;                 /* 살짝 뒤로 젖힘 */
        out.yaw = 0.24 * fw;                    /* 옆으로 틀어 백핸드 채비 */
        out.dy = 2.0 * Math.sin((p / FB_WIND) * Math.PI);
      } else if (p < FB_SNAP) {
        var fq = (p - FB_WIND) / (FB_SNAP - FB_WIND);
        var fe;
        if (fq <= 0.10) fe = Math.pow(fq / 0.10, 1.35) * 0.06;             /* 스냅 가속 */
        else if (fq <= 0.94) fe = 0.06 + (fq - 0.10) * (0.90 / 0.84);      /* 최고 속도 유지 */
        else fe = 0.96 + Math.pow((fq - 0.94) / 0.06, 0.8) * 0.04;         /* 끝에서 딱 */
        out.roll = FB_BACK + (TAU * 1.5 - FB_BACK) * Math.min(1, fe);
        out.yaw = 0.24 * (1 - fq) + Math.sin(fq * Math.PI) * 0.42;
        out.pitch = -0.30 * (1 - fq) + Math.sin(fq * Math.PI) * 0.22;
        out.dy = -8 * Math.sin(fq * Math.PI);
        out.sq = 1 + 0.02 * Math.abs(Math.sin(fq * Math.PI * 3));
      } else {
        /* 마지막 반 바퀴 — 감속하며 정면(2바퀴 = 4π)으로 서고, 아주 작은 반동만 */
        var fs = (p - FB_SNAP) / (1 - FB_SNAP);
        var fse = fs * fs * (3 - 2 * fs);
        out.roll = TAU * 1.5 + Math.PI * fse;
        out.yaw = -0.14 * Math.sin(fs * Math.PI);
        out.pitch = 0.05 * Math.sin(fs * Math.PI);
        out.dy = -2.4 * Math.sin(fs * Math.PI);
        var fl = fs - 0.62;
        if (fl > 0) {
          var fdec = Math.exp(-fl * 14);
          out.dy += 3.4 * fdec * Math.sin(fl * 55);
          out.sq = 1 - 0.05 * fdec * Math.sin(fl * 45);
        }
      }
    } else if (kind === 'prismspin') {
      /* 프리즘 크라운 스핀 — bm-v1.108.0
       *  · 공중 3연속 스핀의 '힘'과 쇼케이스의 '우아함' 사이: 살짝 떠올라
       *    두 바퀴(720°)를 부드러운 가속·감속으로 그리고, 마지막에 별빛처럼 내려앉습니다.
       *  · 속도 곡선을 smoothstep 으로 두어 끝 구간에서 저절로 느려져 '미끄러지듯' 서고,
       *    착지 뒤에는 아주 작은 반동(눌렸다 부푸는)만 남깁니다 — 촌스러운 튐 없음. */
      var PS0 = 0.12, PS1 = 0.88;
      var liftP = Math.sin(clamp01((p - 0.05) / 0.86) * Math.PI);
      out.dy = -liftP * 38;
      var psp = clamp01((p - PS0) / (PS1 - PS0));
      var pe = psp * psp * (3 - 2 * psp);
      out.roll = pe * TAU * 2;
      out.yaw = liftP * 0.50 + Math.sin(psp * Math.PI * 2) * 0.18;
      out.pitch = -liftP * 0.20 + Math.sin(psp * Math.PI * 3) * 0.055 * liftP;
      var pt = p - PS1;
      if (pt > 0) {
        var p2 = Math.max(0, pt - 0.03);
        var pdec = Math.exp(-p2 * 11);
        out.dy += 4.6 * pdec * Math.sin(p2 * 26);
        out.sq = 1 - 0.045 * pdec * Math.sin(p2 * 30);
      }
    } else {
      /* 공중 3연속 스핀 — 1080°(3바퀴) 콤보 (bm-v1.102.0)
       *   ① 0.00~0.10 웅크림 + 반대로 살짝 감기(안티시페이션)
       *   ② 0.10~0.86 3바퀴 — 0.11(≈160ms) 안에 최고 속도까지 스냅 가속,
       *      그 뒤 0.95 까지 거의 등속(초고속), 마지막 5%(≈76ms)에서 딱 멈춤
       *   ③ 0.86~1.00 착지 — 70ms 스냅 정지(히트스톱) 뒤 눌렸다 살짝 튀는 안착 */
      var SPIN0 = 0.10, SPIN1 = 0.86;
      var crouch = p < 0.08 ? Math.sin((p / 0.08) * Math.PI) * 2.4 : 0;
      var lift = Math.sin(clamp01((p - 0.06) / 0.80) * Math.PI);
      out.dy = -lift * 54 + crouch;
      var sp = clamp01((p - SPIN0) / (SPIN1 - SPIN0));
      var e;
      if (sp <= 0.11) e = Math.pow(sp / 0.11, 1.45) * 0.075;              /* 스냅 가속 */
      else if (sp <= 0.95) e = 0.075 + (sp - 0.11) * (0.873 / 0.84);       /* 초고속 유지 */
      else e = 0.948 + Math.pow((sp - 0.95) / 0.05, 0.7) * 0.052;          /* 딱 멈춤 */
      var anti = -0.18 * Math.sin(clamp01(p / SPIN0) * Math.PI);           /* 반대로 감기 */
      out.roll = anti + e * TAU * 3;
      /* 2축 — 공중에서 한 번 옆으로 돌아(식별 가능한 입체감) 착지 때 정면으로 */
      out.yaw = lift * 0.85 + Math.sin(sp * Math.PI * 2) * 0.32;
      out.pitch = -lift * 0.32 + Math.sin(sp * Math.PI * 3) * 0.09 * lift;
      var lt = p - SPIN1;
      if (lt > 0) {
        var l2 = Math.max(0, lt - 0.035);        /* 70ms — 회전도 높이도 그 자리에 '박' */
        var dec = Math.exp(-l2 * 9);
        out.dy += 7 * dec * Math.sin(l2 * 30);
        out.sq = 1 - 0.075 * dec * Math.sin(l2 * 34);
      }
    }
    /* 지금이 '한 방' 직후인지 — 화면·소리·진동이 같은 값을 봅니다 */
    var hit = motionHit(kind, Number(el) || 0, 300);
    if (hit) { out.imp = (1 - hit.dt / 300) * (hit.power || 0.6); out.impKind = hit.kind; }
    return out;
  }

  /* ============================================================
   * 내보내기 — BM.racketcustom (racket3d.js 가 RC() 로 읽는 이름 전부)
   * ============================================================ */
  BM.racketcustom = {
    PARTS: PARTS, SLOTS: SLOTS, BODIES: BODIES, SETS: SETS,
    MOTIONS: MOTIONS, MOTION_MS: MOTION_MS, MOTION_FX: MOTION_FX,
    itemOf: itemOf, itemsOf: itemsOf, colorOf: colorOf, freeId: freeId,
    geomOf: geomOf, customOf: customOf, normalizeCustom: normalizeCustom, blankCustom: blankCustom,
    conditionOf: conditionOf, tryOnCustom: tryOnCustom,
    stageMode: stageMode, stageModeGet: stageModeGet, pickSlot: pickSlot,
    activeSetRaw: activeSetRaw, activeSet: activeSet, setHitRaw: setHitRaw, setById: setById,
    WING_FEATHERS: WING_FEATHERS, FEATHER_ARCS: FEATHER_ARCS, EMERALD_CREST: EMERALD_CREST,
    inkOf: inkOf, lumOf: lumOf, normalizeInitial: normalizeInitial,
    SMASH_MS: SMASH_MS, BOOM_MS: BOOM_MS, WIND_MS: WIND_MS, SWING_MS: SWING_MS, HITSTOP_MS: HITSTOP_MS, HIT_AT: HIT_AT,
    smashClock: smashClock, smashPhase: smashPhase, smashPalette: smashPalette,
    motionDur: motionDur, motionEvents: motionEvents, motionLandAt: motionLandAt, motionSpins: motionSpins,
    motionHit: motionHit, motionPose: motionPose,
    TAU: TAU
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
