# Mirage 7 Korean Patch Playtest Checklist

## Scope

This checklist starts after Korean TextAssets and Korean-capable TMP font assets are loaded in-game.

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
