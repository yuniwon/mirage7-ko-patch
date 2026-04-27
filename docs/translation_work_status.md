# Mirage 7 Korean Translation Work Status

Updated: 2026-04-27, in-game playtest apply 1

## Current State

- Source baseline: Steam Windows build installed at `C:\Games\Mirage 7`
- Text source: Unity Addressables TextAssets
- Korean working output: `working/ko/textassets`
- Generated Korean TextAsset files: 32
- Segment rows processed: 1106
- Structural QA result: 0 issues in `qa/translation_issues.tsv`
- In-game test install: applied to `C:\Games\Mirage 7` by replacing the duplicated `*_ENG` TextAssets in 13 Addressables bundles with the Korean working text.
- Original bundle backup: `C:\Games\Mirage 7\_ko_patch_backup\20260427-230328`
- Catalog handling: `catalog.json` is restored to the original file. CRC validation is bypassed at runtime by `Mirage7AddressablesCrcBypass.dll`, which patches Addressables `AssetBundleRequestOptions.Crc` to return `0`.
- Runtime text support: `Mirage7RuntimeTextReplacer.dll` is currently disabled as `Mirage7RuntimeTextReplacer.dll.disabled` so direct bundle/TextAsset patch coverage can be verified without visible-text interception.
- Font support: BepInEx 5 x86 is installed and `Mirage7KoreanFontFallback.dll` is active with guarded TMP fallback creation from Windows Korean fonts.
- Polishing passes 1-5: applied to objectives, tutorials, common interaction barks, inventory/item descriptions, diary entries, major lore documents, Temple of Aranya, Oasis of Jala, Moon Palace key scenes, hybrid narration, remaining machine-translation residue in core item/exploration text, and Korean gamer persona review findings.

This is the first in-game playtest candidate. It has been injected into the local Steam install for manual testing, but actual UI layout, scene coverage, and font rendering still need to be checked in-game.

## What Was Done

- Built and polished a full Korean draft from the extracted English TextAssets.
- Preserved original record order and Unity-style key structure.
- Added deterministic post-edit rules for glossary, common mistranslations, UI/objective normalization, item description tone, diary style, lore document tone, speaker tone, and core scene polish.
- Kept structural `{id}` values in lore records unchanged to avoid runtime reference breakage.
- Rebuilt 32 `_KOR.txt` TextAssets from the working segment table.
- Applied the Korean text over the runtime `*_ENG` TextAssets so the existing English language path loads Korean during playtest.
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

- The shipped TMP font assets still do not contain Hangul; Korean rendering depends on the runtime TMP font fallback plugin.
- Addressables bundle injection now depends on the BepInEx CRC bypass plugin and still needs a full game launch smoke check.
- UI line length has not been verified in-game.
- Some non-core environmental lines may still read too literal and should be polished from screenshots, but the highest-risk machine-translation residue in core item/objective/dialogue files has been reduced.
- `Celestial Chanter`, `Waterleaf`, `Lizard Eye`, and some system terms are still marked provisional or unresolved in the glossary until screen context is available.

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
4. Feed screenshot findings back into `working/glossary.tsv` and `tools/post_edit_ko_segments.py`.
