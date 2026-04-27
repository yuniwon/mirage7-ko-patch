# Mirage 7 Korean Translation Work Status

Updated: 2026-04-27, polishing pass 5

## Current State

- Source baseline: Steam Windows build installed at `C:\Games\Mirage 7`
- Text source: Unity Addressables TextAssets
- Korean working output: `working/ko/textassets`
- Generated Korean TextAsset files: 32
- Segment rows processed: 1106
- Structural QA result: 0 issues in `qa/translation_issues.tsv`
- Polishing passes 1-5: applied to objectives, tutorials, common interaction barks, inventory/item descriptions, diary entries, major lore documents, Temple of Aranya, Oasis of Jala, Moon Palace key scenes, hybrid narration, remaining machine-translation residue in core item/exploration text, and Korean gamer persona review findings.

This is a complete pre-injection Korean working set. It has not yet been injected into the game bundle and has not been checked in-game.

## What Was Done

- Built and polished a full Korean draft from the extracted English TextAssets.
- Preserved original record order and Unity-style key structure.
- Added deterministic post-edit rules for glossary, common mistranslations, UI/objective normalization, item description tone, diary style, lore document tone, speaker tone, and core scene polish.
- Kept structural `{id}` values in lore records unchanged to avoid runtime reference breakage.
- Rebuilt 32 `_KOR.txt` TextAssets from the working segment table.
- Ran QA for:
  - missing Korean text
  - duplicate stable IDs
  - rich-text tag preservation
  - percent placeholder preservation
  - locked glossary terms
  - structural lore `id` preservation

## Translation Quality Notes

The current output is usable as the first in-game test candidate, not a final public release candidate.

High-impact areas received manual polish:

- opening military sequence
- first Vizier encounter
- Oasis of Jala / Witch dialogue
- Temple of Aranya story and gate dialogue
- Moon Palace / final reveal sequence
- objectives, tutorials, and common interaction feedback
- diary entries
- major Project Mirage lore documents
- core inventory/item descriptions
- hybrid narration and major objective text
- residual machine-translation terms such as `입니다/이에요` in item descriptions, duplicate names, and overly literal object labels
- Korean gamer persona feedback items recorded in `qa/gamer_persona_feedback_20260427.md`

Lower-risk environmental lines and some secondary object descriptions are still machine-assisted with deterministic post-edits. These should be reviewed during playtest by screenshot and scene context rather than line-by-line before injection.

## Locked Terms

Follow `working/glossary.tsv` as the current source of truth. Important locked terms:

- Nadira: 나디라
- Jiji: 지지
- Rasha: 라샤
- Taishma: 타이슈마
- Aranya: 아란야
- Asim: 아심
- Vizier: 재상
- Witch of Jala: 잘라의 마녀
- Project Mirage: 프로젝트 미라지
- Subject: 피험자
- Desert of Jahenazir: 자헤나지르 사막
- Oasis of Jala: 잘라의 오아시스
- Palace of the Moon / Moon Palace: 달의 궁전
- Temple of Aranya: 아란야 사원
- Sandigger: 샌디거
- Celestial Chanter: 천상의 찬터
- Dates tea: 대추야자차

## Known Remaining Risks

- Korean font support is not present in the shipped TMP font assets; Hangul glyphs will likely render missing until a TMP font asset or fallback is added.
- Actual injection/repacking path is still untested.
- UI line length has not been verified in-game.
- Some non-core environmental lines may still read too literal and should be polished from screenshots, but the highest-risk machine-translation residue in core item/objective/dialogue files has been reduced.
- `Celestial Chanter`, `Waterleaf`, `Lizard Eye`, and some system terms are still marked provisional or unresolved in the glossary until screen context is available.

## Next Gate

Before public packaging:

1. Add or replace Korean-capable TMP font assets.
2. Inject or otherwise load the 32 Korean TextAsset files without touching original backups.
3. Run a first playable smoke test through:
   - main menu and settings
   - intro sequence
   - desert start
   - first Vizier encounter
   - Oasis of Jala
   - Temple of Aranya
   - Moon Palace final reveal
4. Feed screenshot findings back into `working/glossary.tsv` and `tools/post_edit_ko_segments.py`.
