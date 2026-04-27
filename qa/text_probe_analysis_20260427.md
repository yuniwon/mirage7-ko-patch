# Text Probe Analysis - 2026-04-27

## Probe Coverage

- Probe file: `C:\Games\Mirage 7\BepInEx\Mirage7TextProbe.tsv`
- Captured rows: 705
- Captured visible `TMP_Text` rows: 332
- Unique visible text values: 108
- Unique visible values already present in the Korean map: 85
- Unique visible values missing from the Korean map: 23
- Captured scenes: `Main Menu`, `Desert`, plus startup helper scenes.

## Key Finding

The untranslated strings reported in the user's screenshots were already present in the Korean working set, but the game was still displaying their English runtime values. The missed visible strings were not a translation coverage problem.

Examples confirmed by probe:

- `Nadira's diary` -> `나디라의 일기`
- `Sandigger tendon` -> `샌디거 힘줄`
- `The tendon is covered with a sticky slime but it's strong and elastic.` -> `끈적한 점액으로 덮인 힘줄이다. 그래도 질기고 탄력이 있다.`
- `Kill the Sandigger` -> `샌디거 처치하기`
- `Examine Sandigger's body` -> `샌디거의 시체 살펴보기`

## Actual Source

The visible gameplay strings above are stored in built-in Unity assets:

- `C:\Games\Mirage 7\Mirage7_Data\sharedassets1.assets`
- TextAssets inside it include `Lore_ENG`, `Collectibles_ENG`, `Desert Objectives_ENG`, and `Menu_ENG`.

This means the earlier Addressables-only patch was incomplete. It patched duplicated `*_ENG` TextAssets in scene bundles, but the active Drakkar text tables used by the loaded scene were still coming from `sharedassets1.assets`.

## Applied Fix

`tools/apply_ko_textassets_to_game.py` now patches both:

- Addressables bundles under `Mirage7_Data\StreamingAssets\aa\StandaloneWindows`
- built-in Unity `.assets` files under `Mirage7_Data`

Applied backup:

- `C:\Games\Mirage 7\_ko_patch_backup\20260427-235115`

Post-apply verification confirmed `sharedassets1.assets` no longer contains the sampled English source strings and does contain the matching Korean strings.

## Remaining Watch Items

- The probe still found 23 visible unique strings missing from the Korean map. Most are structural, key names, credit lists, button glyphs, version text, or rich-text wrappers.
- Runtime text replacement remains disabled. The next in-game test should confirm whether direct `sharedassets1.assets` patching fixes the user's notebook, item, objective, and menu examples.
- `Mirage7TextProbe.dll` is still diagnostic-only and can remain enabled for the next test run.

## Lore UI Duplicate Bug

Follow-up playtest showed Korean text rendering correctly, but the lore list can duplicate entries after reopening the lore tab. The source tables are not duplicated: both `Lore_ENG` and `Lore_KOR` contain one `NadiraLog` and one `pn_FirstNote_1`.

The runtime probe captured duplicated `LoreItem.loreTag` values:

- `pn_FirstNote_1`: 7 clones at `23:58:06` in `Desert 2`
- `NadiraLog`: 3 clones at `23:58:59` in `Desert 2`

Assessment: this is likely an original UI list-refresh bug where the lore tab repopulates without clearing existing children. It is not caused by duplicated Korean text rows.
