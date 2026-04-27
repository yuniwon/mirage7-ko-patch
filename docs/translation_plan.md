# Mirage 7 Translation Plan

Date: 2026-04-27  
Source baseline: `working/source_text/english_segments.tsv`  
Lore packet: `docs/mirage7_game_research_ko.md`
Localization bible: `docs/localization_bible_ko.md`

## Current State

- Engine discovery: complete
- Localization asset inventory: complete
- Lore research: complete
- Source text extraction: complete
- Spoiler-aware localization bible: complete
- Translation: not started
- Original game assets: not modified

## Batch Order

1. UI and controls
   - Assets: `Menu_ENG`, `KeyHints_ENG`, `LevelTitles_ENG`, `MapNames_ENG`
   - Reason: low context, high visibility, good for checking font/layout early
   - Risk: short labels and option names need compact Korean

2. Tutorials, suggestions, and objectives
   - Assets: `Tutorials_ENG`, `Suggestions_ENG`, all `*Objectives_ENG`
   - Reason: player guidance must be clear before playtest
   - Risk: preserve TextMeshPro tags and keep action wording concise

3. Items and examine text
   - Assets: `Collectibles_ENG`, `Descriptions_ENG`
   - Reason: establishes terminology for tools, materials, puzzle objects, and lore items
   - Risk: repeated object names must stay consistent across inventory, hints, and dialogue

4. Early dialogue and system barks
   - Assets: `Intro_ENG`, `Desert_ENG`, `Gameplay_ENG`, `Caves_ENG`
   - Reason: first playtest route coverage
   - Risk: Nadira's voice should be natural but not too modern

5. Lore, diary, and later dialogue
   - Assets: `Lore_ENG`, `Diary_ENG`, `Temple_ENG`, `TempleEntrance_ENG`, `Jala_ENG`, `Palace_ENG`, `Hybrid_ENG`, remaining scene files
   - Reason: highest terminology and tone risk
   - Risk: names such as `Taishma`, `Aranya`, `Asim`, `Rasha`, `Vizier`, `hybrid`, and `Celestial Chanter` need consistency checks

## Initial Glossary Decisions

| Source | Korean draft | Status |
| --- | --- | --- |
| Nadira | 나디라 | provisional |
| Jiji | 지지 | provisional |
| Rasha | 라샤 | provisional, discovered in extracted text |
| Asim | 아심 | provisional, discovered in extracted text |
| Jala | 잘라 | provisional |
| Taishma | 타이슈마 | provisional |
| Aranya | 아란야 | provisional |
| Vizier | 재상 | provisional |
| Moon Palace | 달의 궁전 | provisional |
| Celestial Chanter | 천상의 찬터 | unresolved |
| Sandigger | 샌디거 | provisional |
| Canteen | 수통 | approved draft |
| Waterleaf | 물잎풀 | unresolved |
| Lizard Eye | 도마뱀 눈 | provisional |

## Required QA Before Injection

- Structural check: every `{RECORD}` and `{Key}` preserved.
- Placeholder/tag check: TextMeshPro tags preserved exactly.
- Empty-text check: intentional blank values only.
- Glossary check: key names and major lore terms consistent.
- Length risk check: UI labels and key hints separately reviewed.
- Font check: Korean-capable TMP font asset or fallback installed before in-game test.

## Next Concrete Step

Create a Korean working table from `english_segments.tsv`, starting with UI/control assets only. Do not patch bundles until UI text can be rendered with a Korean-capable font.
