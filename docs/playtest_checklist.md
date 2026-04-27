# Mirage 7 Korean Patch Playtest Checklist

## Scope

This checklist starts after Korean TextAssets and Korean-capable TMP font assets are loaded in-game. The current local test build replaces the `ENG` TextAssets, so launch the game in English to test the Korean patch.

Local apply state:

- Game path: `C:\Games\Mirage 7`
- Bundle backup: `C:\Games\Mirage 7\_ko_patch_backup\20260427-230328`
- Font fallback log after launch: `C:\Games\Mirage 7\BepInEx\LogOutput.log`
- CRC bypass plugin: `C:\Games\Mirage 7\BepInEx\plugins\Mirage7AddressablesCrcBypass.dll`
- Runtime text replacer plugin: disabled as `C:\Games\Mirage 7\BepInEx\plugins\Mirage7RuntimeTextReplacer.dll.disabled` for direct asset-patch verification.
- Font plugin: `C:\Games\Mirage 7\BepInEx\plugins\Mirage7KoreanFontFallback.dll`
- Runtime text map: `C:\Games\Mirage 7\BepInEx\config\Mirage7KoreanTextMap.tsv`

## Smoke Test

- Game launches without Addressables or Unity errors.
- Main menu text renders in Korean.
- No tofu boxes, missing glyphs, or broken spacing in Korean text.
- UI buttons remain clickable and visible.
- Save/load and scene transitions still work.

## Route

1. Intro military sequence
2. Desert start and basic interactions
3. First Sandigger encounter
4. First Vizier encounter at night
5. Caves and dark-area tutorials
6. Oasis of Jala and Witch quest requirements
7. Temple of Aranya story wall and puzzle text
8. Moon Palace inventory/object interactions
9. Final reveal sequence with Rasha/Taishma/Hybrid

## What To Capture

For every issue, capture:

- screenshot
- scene/location
- visible Korean line
- expected meaning if obvious
- whether it blocks progress

## Gamer Persona Review Focus

- Check palace and temple inscriptions for split quotes or awkward line breaks.
- Check inventory names and short status labels: `반사 보석`, `묶은 갈비뼈 두 개`, `황금 형상이 담긴 그릇`, `물고 있는 중`.
- Check final Hybrid scene terms in motion: `시뮬레이션`, `업로드`, `구조`, `장벽`.
- Check whether `천상의 찬터`, `물잎풀`, `도마뱀 눈`, and `지하 본능` make sense with their icons and controls.
- Check tutorial button guidance against actual keyboard/controller button prompts.

## Issue Categories

- `font_missing`: tofu boxes, missing glyphs, bad fallback
- `overflow`: text clipped or outside UI
- `wrong_term`: glossary drift
- `wrong_tone`: character speech level feels wrong
- `bad_context`: line is understandable but wrong for the object/scene
- `broken_structure`: key shown raw, tag visible, placeholder broken
- `progress_blocker`: translation or patch prevents gameplay progress

## Release Gate

Do not package a public release until:

- intro, first Vizier, Jala, Temple, and Palace scenes have no blocker issues
- no raw key is visible where user-facing text should be
- no common Korean glyph is missing
- `qa/translation_issues.tsv` remains empty after any text edits
