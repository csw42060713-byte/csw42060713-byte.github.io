# VRM 아바타 라이선스 메타 기록 (시우 · 하린)

> 코트 스매시 (COURT SMASH) · 기록일 2026-12-30 · 대상 파일 `assets/vrm/siwoo.vrm` · `assets/vrm/harin.vrm`
> (원본 `downloads/minteoni.vrm` · `downloads/harin.vrm` 은 v1.28.72 경량화 때부터 변경하지 않았습니다)

## 파일에 내장된 VRM 1.0(VRMC_vrm) 메타 (GLB JSON 청크에서 직접 추출)

| 항목 | 시우 `siwoo.vrm` | 하린 `harin.vrm` |
|---|---|---|
| name | 민턴이 | 하린 |
| authors | 우승 (사용자 본인) | pixiv VRoid Project (VRoid 샘플) |
| copyrightInformation | m9636028 | — |
| generator | VRoid Studio 2.18.1 | VRoid Studio 2.18.1 |
| licenseUrl | https://vrm.dev/licenses/1.0/ | https://vrm.dev/licenses/1.0/ |
| avatarPermission | onlyAuthor | onlyAuthor |
| commercialUsage | personalNonProfit | personalNonProfit |
| creditNotation | required | required |
| allowRedistribution | false | false |
| modification | prohibited | prohibited |
| allowExcessivelyViolentUsage / SexualUsage | false / false | false / false |
| allowPoliticalOrReligiousUsage / AntisocialOrHateUsage | false / false | false / false |

## 정리 · 해석

- **하린**은 VRoid Studio 기본 제공 샘플 아바타(pixiv VRoid Project)입니다. 원본 메타는 VRoid 샘플의 기본값
  (`modification: prohibited` · `commercialUsage: personalNonProfit` · `allowRedistribution: false` · `creditNotation: required`)을
  그대로 보존하고 있습니다. v1.28.72 경량화(16.40MB → 2.79MB) 때도 **메타 필드는 수정하지 않았습니다.**
- **시우**는 사용자 본인이 VRoid Studio 로 만든 아바타(authors: 우승)이지만, 내보내기 기본값으로
  같은 제한 메타(`onlyAuthor` · `personalNonProfit` · `modification: prohibited`)가 들어 있습니다.
- 두 파일 모두 게임 안에서는 **앱에 포함된 로컬 파일을 그대로 불러와 표시만** 합니다(파일 단독 재배포·판매 없음).
  라이선스 메타에는 "허용 범위 = 작성자 본인만 사용(onlyAuthor) · 수정 금지 · 비상업" 이 기록되어 있습니다.

## 스토어(Google Play) 공개 전에 필요한 확인 (미완료 항목)

1. 하린(VRoid 샘플) — pixiv VRoid Studio의 공식 **VRoid Avatar Sample 라이선스**(상업 이용·수정 허용 범위)를 확인하고,
   필요하면 VRM 메타의 `avatarPermission`/`commercialUsage`/`modification` 값을 그 라이선스에 맞게 정리하거나
   자체 제작 아바타로 교체합니다. (샘플 아바타는 VRoid 공식 안내상 상업 이용·수정이 가능한 별도 라이선스가 적용되지만,
   메타에 기본 제한값이 남아 있으므로 심사·배포 전 명시 정리가 필요합니다.)
2. 시우(본인 제작) — 배포·상업 이용을 위해 같은 메타 필드를 허용 범위로 다시 내보내기(VRoid Studio export)하거나
   메타만 갱신합니다.
3. 위 정리 전까지는 **비공개 테스트·개인 사용** 범위로만 배포합니다.

## 참고 위치

- 경량화·메타 보존 기록: `QA_V12872.md` (① VRM 경량화 · 미검증/한계 절)
- 아바타 로더: `js/vrm-avatar.js` · 에셋: `assets/vrm/{siwoo,harin}.vrm`, 썸네일 `{siwoo,harin}-thumb.jpg`
