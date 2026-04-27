# Mirage 7 Localization Asset Inventory

Date: 2026-04-27  
Source extraction tool: `tools/extract_unity_textassets.py`  
Working output: `working/source_text`

## Extraction Result

- Total localization `TextAsset` files extracted: 160
- Languages: `DE`, `ENG`, `FR`, `ITA`, `SPA`
- English source files: 32
- English normalized segments: 1,106
- English segments with text: 1,105
- Canonical source bundle: `defaultlocalgroup_assets_all_3986feed61f1b5e894f8ebe18baab5a5.bundle`

Generated files:

- `working/source_text/summary.json`
- `working/source_text/textasset_manifest.tsv`
- `working/source_text/textasset_manifest.json`
- `working/source_text/textasset_duplicates.json`
- `working/source_text/english_segments.tsv`
- `working/source_text/textassets/ENG/*.txt`

## English Text Assets

| Asset | Category | Segment count | Notes |
| --- | --- | ---: | --- |
| `Collectibles_ENG` | items_and_examine | 225 | Items, inventory descriptions, lore-linked object names |
| `Lore_ENG` | lore | 126 | Diary/log/page content; multi-record structure |
| `Palace_ENG` | dialogue_or_scene | 101 | Scene dialogue |
| `Menu_ENG` | ui | 95 | Main menu, options, language labels, graphics/audio settings |
| `Gameplay_ENG` | system_barks | 80 | Repeated barks, action feedback, resource checks |
| `Temple_ENG` | dialogue_or_scene | 71 | Scene dialogue and puzzle text |
| `Tutorials_ENG` | tutorial | 55 | Tutorial titles/descriptions, includes TMP style tags |
| `Jala_ENG` | dialogue_or_scene | 46 | Scene dialogue |
| `TempleEntrance_ENG` | dialogue_or_scene | 31 | Scene dialogue |
| `Descriptions_ENG` | items_and_examine | 25 | Examine descriptions |
| `Desert_ENG` | dialogue_or_scene | 24 | Early scene dialogue |
| `Suggestions_ENG` | tutorial | 23 | Hint/suggestion text |
| `Desert2 Night Dialogue_ENG` | dialogue_or_scene | 22 | Scene dialogue |
| `Desert 2_ENG` | dialogue_or_scene | 19 | Scene dialogue |
| `KeyHints_ENG` | ui | 19 | Short control labels |
| `Intro_ENG` | dialogue_or_scene | 17 | Opening military base/drone dialogue |
| `Hybrid_ENG` | dialogue_or_scene | 14 | Hybrid scene text |
| `Desert2 Dawn_ENG` | dialogue_or_scene | 14 | Scene dialogue |
| `Caves_ENG` | dialogue_or_scene | 14 | Scene dialogue |
| `Diary_ENG` | lore | 12 | Diary entries |
| `Desert Objectives_ENG` | objectives | 11 | Objective labels |
| `Jala Objectives_ENG` | objectives | 8 | Objective labels |
| `LevelTitles_ENG` | ui | 8 | Level title labels |
| `Desert2 Objectives_ENG` | objectives | 8 | Objective labels |
| `MapNames_ENG` | ui | 8 | Map/location labels |
| `Temple Entrance Objectives_ENG` | objectives | 6 | Objective labels |
| `Palace_Objectives_ENG` | objectives | 5 | Objective labels |
| `Desert2 Dawn Objectives_ENG` | objectives | 5 | Objective labels |
| `Temple Objectives_ENG` | objectives | 5 | Objective labels |
| `Caves Objectives_ENG` | objectives | 4 | Objective labels |
| `Desert2 Night Objectives_ENG` | objectives | 3 | Objective labels |
| `To Oasis_ENG` | dialogue_or_scene | 2 | Scene dialogue |

## Format

Most files use a custom key/value text format:

```text
{RECORD}
{Key}
Source text
{Another_Key} // optional comment
More source text
```

`Lore_ENG` uses repeated record fields such as `id`, `Title`, and `Content`. For this reason, the normalized segment id in `english_segments.tsv` includes the asset name, record index, and field key.

## Translation Risks

- Preserve all `{Key}` lines and `{RECORD}` markers exactly.
- Preserve comments after key lines. They are translator context, not player-facing text.
- Preserve TextMeshPro tags such as `<style=Important>...</style>`.
- Some keys contain spaces or inconsistent spelling, for example `Lute Desc` and `Key_Esamine`; do not normalize them.
- Korean font support is not present in the detected TMP font table, so Korean injection requires a font plan before playtesting.
