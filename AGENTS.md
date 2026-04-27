# Repository Instructions

이 저장소는 `Mirage 7` 한국어 패치와 배포 런처를 관리한다.

## Hard Rules

- 원본 게임 파일, 원문 전체 덤프, `.bundle`, `.assets`, `.exe`, `.dll`을 커밋하지 않는다.
- 번역은 원본 게임 파일이 아니라 `working/ko` 같은 작업용 데이터셋에서 진행한다.
- `{RECORD}`, `{Key}`, `%`, `<style=Important>...</style>` 같은 구조와 태그를 보존한다.
- 고유명사와 말투 기준은 `docs/localization_bible_ko.md`를 우선한다.
- 한국어 번역은 플레이어에게 자연스러운 문장으로 쓰되, 후반 반전을 초반에 노출하지 않는다.

## Product Direction

- 목표는 단순 텍스트 덮어쓰기가 아니라 재현 가능한 한국어 패치와 나중의 런처 배포다.
- GitHub Release에는 원본 게임 자산을 포함하지 않는 패치 산출물만 올린다.
- 런처는 사용자의 로컬 설치본을 확인하고 필요한 패치만 적용/복원할 수 있어야 한다.

## Useful Commands

```powershell
python tools/extract_unity_textassets.py --root "C:\Games\Mirage 7" --out working/source_text
```

## Documentation Order

새 작업자는 아래 순서로 읽는다.

1. `docs/engine_report.md`
2. `docs/localization_asset_inventory.md`
3. `docs/localization_bible_ko.md`
4. `docs/translation_plan.md`
