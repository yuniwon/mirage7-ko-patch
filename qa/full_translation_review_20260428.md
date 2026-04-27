# Mirage 7 Korean Full Translation Review - 2026-04-28

## Scope

- Reviewed working table: `working/ko/ko_segments.tsv`
- Player-facing rows reviewed: 1,063
- Structural rows kept unchanged: 43
- Rebuilt Korean TextAssets: 32 files in `working/ko/textassets`

## Review Focus

- Removed remaining machine-translation residue in high-visibility UI, tutorial, inventory, exploration, and dialogue text.
- Normalized tone across Nadira, the Vizier, the Witch of Jala, and late-game Hybrid/Rasha lines.
- Tightened item descriptions so they read like in-game inventory text instead of translated prose.
- Rechecked terminology against `docs/localization_bible_ko.md`, especially:
  - `나디라`, `지지`, `라샤`, `타이슈마`, `아란야`, `아심`
  - `재상`, `잘라의 마녀`, `프로젝트 미라지`
  - `샌디거`, `천상의 찬터`, `물잎풀`, `풍경`, `달의 궁전`
- Kept spoiler-sensitive terms from exposing the Rasha/Taishma/Mirage 7 connection before the story reveal.

## Representative Fixes

- `기존 데이터가 덮어쓰기됩니다!` -> `기존 데이터를 덮어씁니다!`
- `미끄러지지` -> `미끄러지기`
- `물 근원` -> `물 있는 곳`
- `던전` -> `지하 감옥`
- `바람종` -> `풍경`
- `궁전에 들어갈 준비가 되셨나요?` -> `궁전에 들어갈 준비는 되었느냐?`
- `내 공격에 면역이다!` -> `내 공격이 안 통해!`
- `이 세계와 상호작용하게 했다` -> `이 세계에 손을 뻗게 했다`

## QA Result

Command:

```powershell
python tools\qa_translation_segments.py working\ko\ko_segments.tsv --out qa\translation_issues.tsv
```

Result:

```text
rows=1106 issues=0 report=qa\translation_issues.tsv
```

Additional scan result:

- Old suspicious terms checked: 0 remaining
- Working table review status:
  - `reviewed_full_pass_20260428`: 1,063
  - `structural_keep`: 43

## Remaining Playtest Risks

- UI width and line wrapping still require in-game confirmation.
- Korean rendering still depends on the active TMP font fallback plugin.
- Lore tab duplicate entries remain recorded separately as a likely original UI refresh issue.
