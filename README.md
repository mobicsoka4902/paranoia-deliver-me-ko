# 妄想症 Deliver Me (중국어판) 비공식 한국어 패치 v1.0.0

개인이 만든 무료·비영리 팬 한국어 패치입니다.
개발사와 공식 배포처가 제작하거나 승인한 공식 제품이 아닙니다.
게임 및 원작 관련 권리는 해당 권리자에게 있습니다.

> Steam 중국어판 **妄想症 Deliver Me**(앱 779640)가 필요합니다. DLC 스토리를 보려면 DLC도 필요합니다.

## 왜 이 패치가 있나

같은 게임의 영문판(**Paranoia: Deliver Me**, 앱 970600)에는 공식 한국어가 들어 있지만, 중국어판에만 있는 DLC 스토리 3편은 영문판에 없습니다.
이 패치는 중국어판에서 본편과 DLC를 모두 한국어로 즐길 수 있게 합니다.

## 번역 범위

- **본편**: 영문판의 공식 한국어를 중국어판 대사 줄에 맞춰 옮겼습니다 (약 13,150줄). 공식 한국어의 줄 밀림·빠진 줄·이름 오류 약 90곳은 고쳤습니다.
- **DLC 스토리 3편** (너와 빛나는 날 / 지지 않는 유성 / 한 줄기 햇살): 931줄 새로 번역. 인물 이름은 공식 한국어처럼 로마자(Lingluo, Lingyu, Yanyu…)로 썼습니다.
- 이름 칸, 메뉴·지도·행동 버튼, 요일, 엔딩 제목
- 그림: 장 제목 카드·휴대폰·메일 화면 등 35장은 영문판의 그림(한국어·영어)으로 바꾸고, DLC 제목 그림 3장은 한국어로 새로 만들었습니다.

## 번역 방식

DLC 번역은 AI(Claude)로 만든 뒤 게임 화면에서 확인했습니다.
어색하거나 틀린 문장이 있으면 Issues로 알려 주세요.

## 지원 환경

- Steam 중국어판 (Windows), 2026년 12월 기준 버전
- 게임이 업데이트되면 패치가 맞지 않을 수 있습니다. 적용 프로그램이 원본 파일을 확인한 뒤에만 적용합니다.

## 설치

1. [Releases](https://github.com/mobicsoka4902/paranoia-deliver-me-ko/releases/latest)에서 `DeliverMe_ko_v1.0.0.zip`을 받습니다.
2. 압축을 게임 폴더(`MyGame`)에 풉니다.
   - 게임 폴더: Steam 라이브러리에서 게임 우클릭 → 관리 → 로컬 파일 보기
   - 보통 `C:\Program Files (x86)\Steam\steamapps\common\MyGame`
3. 게임 폴더에 생긴 `한글패치_적용.bat`을 실행합니다. 파일 3개에 차례로 적용하고 결과가 맞는지 확인합니다.
4. 게임을 켜면 바로 한국어로 나옵니다.

"원본 파일과 다릅니다"라고 나오면 Steam에서 게임 우클릭 → 속성 → 설치된 파일 → "게임 파일 무결성 확인"을 한 뒤 다시 실행해 주세요.

### 삭제

Steam에서 "게임 파일 무결성 확인"을 하면 원래대로 돌아갑니다.

## 패치 방식

게임 데이터 전체를 배포하지 않고, 원본과 바뀐 부분의 차이(xdelta)만 담았습니다.

| 파일 | 대상 |
|---|---|
| `korean_patch/sharedassets0.xdelta` | `DeliverMe_Data/sharedassets0.assets` (대사, 이름, 메뉴 일부 그림) |
| `korean_patch/level0.xdelta` | `DeliverMe_Data/level0` (화면 글자) |
| `korean_patch/resources.xdelta` | `DeliverMe_Data/resources.assets` (그림) |

`translation/`에는 DLC 번역(`ko/dlc.tsv`), 이름·메뉴 번역, 빌드 도구가 있습니다.
본편 공식 한국어 원문은 저장소에 따로 싣지 않았습니다.

xdelta3는 Apache License 2.0을 따릅니다 (`korean_patch/xdelta3_COPYING.txt`).
