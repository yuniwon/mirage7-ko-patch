# Mirage 7 게임 조사 노트

조사일: 2026-04-27  
목적: 한국어 번역 착수 전 세계관, 고유명사, 시스템 용어, 번역 리스크를 정리한 1차 `lore_packet`

후속 내부 설정집: `docs/localization_bible_ko.md`  
주의: 후속 설정집은 추출 텍스트 전체를 반영한 스포일러 포함 번역자용 문서다.

## 출처 우선순위

1. 공식/스토어: [Steam](https://store.steampowered.com/app/2325180/Mirage_7/), [Blowfish Studios 공식 페이지](https://www.blowfishstudios.com/mirage-7), [Epic Games Store 개발 인터뷰](https://store.epicgames.com/en-US/news/mirage-7-a-fantasy-novel-that-became-a-true-adventure)
2. 플랫폼/DB/위키 성격 자료: [Epic 업적 목록](https://store.epicgames.com/en-US/achievements/mirage-7-fd5929), [MobyGames](https://www.mobygames.com/game/256478/mirage-7/), [SteamDB](https://steamdb.info/app/2325180/), [IGDB](https://www.igdb.com/games/mirage-7)
3. 리뷰/보조 자료: [Press Play Media](https://pressplaynews.net/2026/03/09/mirage-7-review-ps5/), [Games Asylum](https://www.gamesasylum.com/2026/03/05/mirage-7-review/), [Metacritic](https://www.metacritic.com/game/mirage-7/)

전용 한국어/영어 위키는 확인되지 않았다. 대신 MobyGames, SteamDB, IGDB, Epic 업적 목록을 위키/DB 성격의 구조화 자료로 사용했다.

## Game Summary

- [confirmed] `Mirage 7`은 Drakkar Dev가 개발하고 Blowfish Studios가 퍼블리싱한 3인칭 어드벤처/인디 게임이다. Steam 기준 출시일은 2026-03-06이다.
- [confirmed] 장르는 어두운 동화풍 3인칭 어드벤처이며, 판타지와 SF가 결합된 구조다.
- [confirmed] 주인공 `Nadira`는 반려 도마뱀 `Jiji`와 사막을 여행하며, 잃어버린 오아시스 `Jala`와 `Moon Palace`에 숨은 `Lost Princess Taishma`를 찾아 여동생을 되살릴 방법을 찾는다.
- [confirmed] 도입부에는 정찰 드론 추락, 지하 군사기지, 깨어나는 수수께끼의 `hybrid`가 등장한다. 게임은 신화적 사막 여정과 SF적 비밀이 충돌하는 방향으로 전개된다.
- [confirmed] 핵심 플레이는 탐험, 환경 퍼즐, 간단한 제작, 가벼운 근접/원거리 전투다. 리뷰들은 전투보다 퍼즐과 탐험 비중이 높다고 설명한다.
- [confirmed] Steam 지원 언어는 영어 음성/자막/인터페이스, 프랑스어/이탈리아어/독일어/스페인어 인터페이스와 자막이다. 한국어는 공식 지원 목록에 없다.

## Tone And Register

- [confirmed] 전체 톤은 `dark fairytale`, `mythic`, `mysterious`, `lonely pilgrimage` 쪽이다. 한국어는 가볍고 코믹한 말투보다 차분한 서사체가 맞다.
- [confirmed] 세계관은 `Arabian Nights`에서 영감을 받은 사막/궁전/사원 이미지와 SF 지하 시설, 드론, 군사 프로젝트가 섞인다.
- [confirmed] Epic 인터뷰에 따르면 원작은 Manlio Greco가 약 10년 전에 쓴 어두운 동화풍 소설이며, 시칠리아 문화, 아랍 영향, 남부 스페인 건축, 중국 사원 등 여러 문화적 이미지가 섞인 허구적 조합이다.
- [probable] Nadira의 대사는 여동생을 구하려는 절박함, Jiji와의 동행, 고대 전설을 향한 믿음이 중심이므로 과도한 인터넷식 표현이나 현대 구어체는 피하는 편이 좋다.
- [probable] Jiji는 귀여운 동료이면서도 서술 장치다. 인터뷰에서 Jiji와의 대화가 Nadira의 내면을 전달하기 위한 핵심 수단이라고 설명된다.
- [uncertain] 공포 요소는 후반에 강해질 가능성이 있지만, 현재 조사 단계에서는 장르를 호러로 고정하면 안 된다.

## Proper Nouns

| 원문 | 상태 | 1차 한국어 후보 | 메모 |
| --- | --- | --- | --- |
| Mirage 7 | confirmed | 미라지 7 | 제목. 숫자 유지. |
| Nadira | confirmed | 나디라 | 공식 표기는 Nadira. 일부 리뷰에 `Nadia`, `Nardia` 오기가 있으므로 따르지 말 것. |
| Jiji | confirmed | 지지 | 반려 도마뱀. 귀여운 동료지만 시스템/퍼즐 역할도 큼. |
| Jala | confirmed | 잘라 | 오아시스 이름. `Oasis of Jala`, `Witch of Jala` 등으로 반복됨. |
| Taishma | confirmed | 타이슈마 | `Lost Princess Taishma`. 음역 확정 전 실제 음성 발음 확인 필요. |
| Lost Princess | confirmed | 잃어버린 공주 | 동화풍이면 `잃어버린 공주`가 자연스러움. `실종된 공주`는 건조함. |
| Moon Palace | confirmed | 달의 궁전 | 전설/동화 톤에 맞음. |
| Temple of Aranya | confirmed | 아란야 사원 | Epic 업적에 등장. |
| Aranya | confirmed | 아란야 | 인명 또는 존재명으로도 업적에 등장: `Mother And Son`, `Gave Aranya what she was waiting for`. |
| Rasha | confirmed | 라샤 | 추출 텍스트 기준 Nadira의 여동생 이름. |
| Asim | confirmed | 아심 | 추출 텍스트 기준 Aranya의 아들이며 `Celestial Chanter`와 연결됨. |
| Vizier | confirmed | 재상 | Arabian Nights 계열 어휘. `비지어`보다 한국어 독자에게 자연스러움. |
| Witch of Jala | confirmed | 잘라의 마녀 | 업적 `A new friend` 설명에 등장. |
| Celestial Chanter | confirmed | 천상의 찬터 / 천상의 연주자 / 천상의 악기 | 업적과 퍼즐에 등장. 실제 인게임 맥락 확인 전 보류. |
| Sandigger | confirmed | 샌디거 / 모래굴착자 | 적 이름. 음역/의역 모두 가능, 실제 생김새와 UI 공간 확인 필요. |
| hybrid | confirmed | 하이브리드 / 혼종 | 공식 소개에서는 따옴표가 붙은 수수께끼 존재. SF/생체실험 느낌이면 `혼종`도 후보. |
| jinn/genie | uncertain | 지니 / 진 | 개발 인터뷰에서 기획 중 제외된 요소로 언급. 실제 게임 용어로 쓰였는지 확인 전 용어집에 넣지 말 것. |

## Systems Vocabulary

| 원문/개념 | 상태 | 한국어 후보 | 번역 메모 |
| --- | --- | --- | --- |
| canteen | confirmed | 수통 | Steam/Epic 업적과 리뷰에 반복. 체력 회복/물과 연결. |
| water source | confirmed | 물 근원 / 물이 있는 곳 | Jiji가 탐지 가능. UI 문맥 따라 조정. |
| Waterleaf | confirmed | 물잎풀 / 워터리프 | 추출 텍스트 기준 수분을 저장하는 사막 식물. 최종 번역은 화면/아이템 톤 확인 후 결정. |
| water flowers | uncertain | 물꽃 | 리뷰 표현. 실제 추출 텍스트에서는 `Waterleaf`가 확인됨. |
| flint | confirmed | 부싯돌 | 초반 생존 도구. |
| torch | confirmed | 횃불 | 업적 `Let there be light!`. |
| dagger | confirmed | 단검 | Nadira의 근접 무기. |
| slingshot | confirmed | 새총 | 개발 인터뷰와 업적에서 중요 도구. 전투와 스위치 조작에 사용. |
| lute | confirmed | 류트 | 개발 인터뷰 기준, 원작의 시타르를 게임에서는 작은 류트로 변경. |
| lizard view | probable | 도마뱀 시야 | Jiji의 특수 시야. 상호작용/수집물/숨은 문양 표시. |
| scroll/tablet | confirmed | 두루마리/석판 | 업적 `Chronicles from another world`. 로어 수집물. |
| torn pages | confirmed | 찢어진 페이지 | `dead pilgrim` 관련 업적. |
| poisonous gas | confirmed | 독가스 | 업적 `Cough! Cough!`. |
| sister dolls | confirmed | 자매 인형 | 업적 `My sister and I`. |
| mirrors/light beams | probable | 거울/빛줄기 | 리뷰에서 주요 퍼즐로 언급. |
| hidden symbols | probable | 숨은 문양 | Jiji 시야와 퍼즐 단서. |

## Gameplay And Translation Implications

- [confirmed] 퍼즐 중심 게임이므로 UI, 힌트, 상호작용 문구의 명확성이 중요하다. 특히 길찾기/퍼즐 힌트는 문학적 표현보다 정확성을 우선해야 한다.
- [confirmed] Jiji를 조작해 좁은 틈을 지나가고, 물을 찾고, 밤에는 전갈을 상대하는 등 Nadira와 Jiji의 능력 차이가 게임 진행의 핵심이다.
- [confirmed] 전투는 단검과 새총이 있으나 리뷰들은 전투가 보조적이고 다소 투박하다고 본다. 전투 관련 문구는 액션 게임처럼 과장하기보다 기능적으로 번역하는 편이 안전하다.
- [confirmed] 업적명은 말장난/감탄형이 많다. 예: `Water is life!`, `Let there be light!`, `Jiji, I choose you!`. 한국어 업적명은 직역보다 자연스러운 짧은 제목형으로 별도 다듬기가 필요하다.
- [probable] 로어 수집물, 두루마리, 석판이 세계관 설명을 보강하므로 본문 번역에서는 고풍스러운 문체와 정보 전달의 균형이 필요하다.

## Naming Risks

- [confirmed] 공식 이름은 `Nadira`인데 일부 리뷰가 `Nadia` 또는 `Nardia`로 표기한다. 공식/인게임 표기만 신뢰한다.
- [confirmed] 현재 공식 한국어가 없으므로 고유명사 음역은 인게임 음성 발음 확인 후 확정해야 한다.
- [probable] `Jala`, `Taishma`, `Aranya`는 실제 문화권 어원을 직접 확정하기 어렵다. 한국어 후보는 임시로 두고, 음성/자막/파일명에서 반복 패턴을 확인해야 한다.
- [probable] `Vizier`는 배경상 `재상`이 자연스럽지만, 캐릭터명이 직함처럼 쓰이는지 고유명사처럼 쓰이는지 확인 필요.
- [uncertain] `Celestial Chanter`는 물건, 악기, 장소, 장치 중 무엇인지 텍스트만으로 확정하기 어렵다. 퍼즐 장치라면 `천상의 악기`, 인물/직함이면 다른 번역이 필요하다.
- [uncertain] `hybrid`는 설정상 핵심 반전과 연결될 수 있다. `하이브리드`로 두면 SF 느낌이 강하고, `혼종`은 생물/공포 느낌이 강하다. 첫 등장 연출과 후반 설정 확인 후 결정해야 한다.

## Local Install Notes For Localization

- [confirmed] 로컬 설치 경로: `C:\Games\Mirage 7`
- [confirmed] 엔진 감지 결과: Unity, confidence high. 근거: `UnityPlayer.dll`, `Mirage7_Data`, `globalgamemanagers`, `resources.assets`, Addressables 번들.
- [confirmed] SteamDB도 기술 항목에 Unity Engine을 표시한다.
- [confirmed] 로컬 파일 기준 Unity 버전 문자열은 `2022.3.44f1`로 보인다.
- [probable] 주요 텍스트는 평문 JSON/CSV보다 Unity `.assets` 또는 Addressables `.bundle` 안에 있을 가능성이 높다. `StreamingAssets/aa/StandaloneWindows/defaultlocalgroup_*`, `gameplayvoices_*`, `inventoryitems_*`, `mainmenu_*` 계열 번들을 우선 후보로 봐야 한다.
- [confirmed] 현재 단계에서는 원본 게임 파일을 수정하지 않았다. 번역 착수 전 별도 추출 작업으로 `engine_report`, `localization_asset_inventory`, `translation_plan`을 만들어야 한다.

## Open Questions

- 실제 음성에서 `Nadira`, `Jiji`, `Jala`, `Taishma`, `Aranya`가 어떻게 발음되는가?
- 텍스트가 Unity Localization 패키지 테이블인지, ScriptableObject/MonoBehaviour 직렬화 문자열인지, Addressables 안의 별도 데이터인지?
- 영어 외 4개 언어 파일이 별도 번들로 존재하는지, 단일 다국어 테이블에 포함되어 있는지?
- `Celestial Chanter`, `Aranya`, `Sandigger`, `hybrid`는 화면상 어떤 대상/존재로 표현되는가?
- 한국어 폰트 삽입이 필요한가, 기본 폰트가 한글 글리프를 포함하는가?

## Next Translation Prep Steps

1. Unity AssetStudio 또는 UABEA 계열 도구로 Addressables 번들 내부 텍스트 자산 후보를 추출한다.
2. 영어/프랑스어/이탈리아어/독일어/스페인어 테이블 구조가 있는지 확인한다.
3. 추출 텍스트를 UI, 업적, 튜토리얼, 아이템, 퍼즐 힌트, 대사/내레이션, 로어 문서로 분리한다.
4. 위 고유명사 후보를 임시 용어집으로 두고, 음성/자막/반복 문맥 확인 뒤 확정한다.
5. 원본 파일은 보존하고, 별도 working set에서만 한국어 번역을 시작한다.
