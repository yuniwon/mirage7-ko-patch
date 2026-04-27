# Mirage 7 Korean Translation Work Status

Updated: 2026-04-28, full translation review pass 1

## Current State

- Source baseline: Steam Windows build installed at `C:\Games\Mirage 7`
- Text source: Unity TextAssets in Addressables bundles and built-in `Mirage7_Data\*.assets`
- Korean working output: `working/ko/textassets`
- Generated Korean TextAsset files: 32
- Segment rows processed: 1106
- Structural QA result: 0 issues from `python tools\qa_translation_segments.py working\ko\ko_segments.tsv --out qa\translation_issues.tsv`
- In-game test install: applied to `C:\Games\Mirage 7` by replacing duplicated `*_ENG` TextAssets in Addressables bundles and built-in Unity `.assets` files with the Korean working text.
- Latest local game backup: `C:\Games\Mirage 7\_ko_patch_backup\20260428-001451`
- Catalog handling: `catalog.json` is restored to the original file. CRC validation is bypassed at runtime by `Mirage7AddressablesCrcBypass.dll`, which patches Addressables `AssetBundleRequestOptions.Crc` to return `0`.
- Runtime text support: `Mirage7RuntimeTextReplacer.dll` is currently disabled as `Mirage7RuntimeTextReplacer.dll.disabled` so direct bundle/TextAsset patch coverage can be verified without visible-text interception.
- Font support: BepInEx 5 x86 is installed and `Mirage7KoreanFontFallback.dll` is active with guarded TMP fallback creation from Windows Korean fonts.
- Polishing passes 1-5: applied to objectives, tutorials, common interaction barks, inventory/item descriptions, diary entries, major lore documents, Temple of Aranya, Oasis of Jala, Moon Palace key scenes, hybrid narration, remaining machine-translation residue in core item/exploration text, and Korean gamer persona review findings.
- Lore manual review pass 1: all `Lore_ENG` title/content rows were reread against the source and localization bible, then rewritten manually for diary, experiment report, legend, and recipe tone.
- Full translation review pass 1: all 1,063 player-facing rows in the working table were reviewed, remaining `machine_draft` rows were cleared, 43 structural rows were preserved, and 32 Korean TextAssets were rebuilt.

This is still a playtest candidate, not a release candidate. Hangul rendering is working in-game, and the first full manual review pass is complete; the next quality gate is in-game context testing for line length, UI fit, and scene timing.

## What Was Done

- Built and polished a full Korean draft from the extracted English TextAssets.
- Preserved original record order and Unity-style key structure.
- Added deterministic post-edit rules for glossary, common mistranslations, UI/objective normalization, item description tone, diary style, lore document tone, speaker tone, and core scene polish.
- Kept structural `{id}` values in lore records unchanged to avoid runtime reference breakage.
- Rebuilt 32 `_KOR.txt` TextAssets from the working segment table.
- Applied the Korean text over the runtime `*_ENG` TextAssets so the existing English language path loads Korean during playtest.
- Confirmed that important gameplay/lore text is loaded from `sharedassets1.assets`, not only Addressables bundles.
- Added BepInEx runtime helpers for Addressables CRC bypass, visible TMP text replacement, and Korean TMP font fallback.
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
- major Project Mirage lore documents; `Lore_ENG` now has a complete manual review pass
- core inventory/item descriptions
- hybrid narration and major objective text
- residual machine-translation terms such as `입니다/이에요` in item descriptions, duplicate names, and overly literal object labels
- Korean gamer persona feedback items recorded in `qa/gamer_persona_feedback_20260427.md`

Full-pass polish reduced the known machine-translation residue in UI, tutorials, inventory text, exploration lines, objectives, diary/lore, and major dialogue. Remaining translation risk is now mostly in-game context: line wrapping, pacing, and whether some provisional terms feel natural on screen.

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

- The shipped TMP font assets still do not contain Hangul; Korean rendering depends on the runtime TMP font fallback plugin.
- Addressables bundle injection now depends on the BepInEx CRC bypass plugin and still needs a full game launch smoke check.
- UI line length has not been verified in-game after the full review pass.
- Some lines may still need screen-context tuning from screenshots, but there are no known remaining `machine_draft` rows in the working table.
- `Celestial Chanter`, `Waterleaf`, `Lizard Eye`, and some system terms are still marked provisional or unresolved in the glossary until screen context is available.
- Lore tab duplicate entries are recorded in `qa/playtest_bugs.tsv`; current evidence points to an original UI list-refresh bug, not duplicated Korean text rows.

## Next Gate

Before public packaging:

1. Run a first playable smoke test through:
   - main menu and settings
   - intro sequence
   - desert start
   - first Vizier encounter
   - Oasis of Jala
   - Temple of Aranya
   - Moon Palace final reveal
2. If Hangul renders as boxes or blanks, keep the current text/catalog patch and revise the TMP font fallback path before continuing translation QA.
3. If Addressables fail to load, restore the backed-up bundles from `C:\Games\Mirage 7\_ko_patch_backup\20260427-230328` and switch fully to a runtime text replacement path.
4. Record screenshot-based line-wrap, tone, and context issues, then patch only the affected rows for the next candidate.
