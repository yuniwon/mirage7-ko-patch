# Mirage 7 Patch Strategy Review

Date: 2026-04-27

## Why The Current Patch Is Partial

The Korean `*_ENG` TextAssets were successfully injected into 13 Addressables bundles, but in-game screenshots still show English in menus, notebook pages, and inventory descriptions. This means those visible strings are not being refreshed only from the patched TextAssets at display time.

Likely sources for the remaining English text:

- serialized scene or prefab fields inside scene bundles
- MonoBehaviour or ScriptableObject fields that already cached localized text
- custom UI components that do not expose text through standard `TMP_Text`, `UnityEngine.UI.Text`, or `TextMesh`
- runtime localization dictionaries built before our replacement layer sees the displayed component

## External Findings

- Unity Addressables builds produce AssetBundle files without the normal per-bundle `.manifest` files, so the catalog and serialized Addressables data matter for runtime loading.
- Unity AssetBundles can duplicate referenced objects across scene bundles. Patching only a canonical TextAsset bundle may not patch every runtime copy.
- Unity records CRC/hash metadata for AssetBundles; modifying bundle bytes without matching or bypassing this validation can prevent bundles from loading.
- XUnity.AutoTranslator, a common Unity fan-translation tool, uses a runtime interception model and supports UGUI, TextMeshPro, IMGUI, TextMesh, and manual translation files. This validates runtime replacement as a known playtest path, but not necessarily as the clean final packaging path.

Sources:

- Unity AssetBundle file format reference: https://docs.unity3d.com/kr/current/Manual/assetbundles-file-format.html
- XUnity.AutoTranslator: https://github.com/bbepis/XUnity.AutoTranslator
- Unity Addressables CRC mismatch discussion: https://stackoverflow.com/questions/76883956/crc-mismatch-unity

## Assessment

The current bundle injection is not wrong, but it is incomplete for Mirage 7.

Runtime visible-text replacement is acceptable as a diagnostic/playtest bridge, especially for finding what text is still escaping the data patch. It should not be treated as the final high-quality patch format unless direct asset replacement proves too risky.

## Recommended Direction

1. Keep the current playable build as a diagnostic environment.
2. Add a text-object dump plugin that records visible English text with:
   - component type
   - object path
   - scene name
   - font/material
   - current text
3. Use that dump to locate which systems show untranslated text.
4. For each category, prefer direct source patching:
   - TextAsset tables: patch `*_ENG` TextAssets.
   - serialized UI/scene text: patch the owning scene/prefab/MonoBehaviour data.
   - code-generated text: patch the generating method or dictionary load path.
5. Keep runtime text replacement only for strings that are generated too late or too dynamically to patch safely.

## Immediate Next Step

`Mirage7TextProbe.dll` is now the diagnostic path for direct patching. It does not alter text. It writes `C:\Games\Mirage 7\BepInEx\Mirage7TextProbe.tsv` with visible text components and string fields so untranslated English can be traced back to scene objects or script data.

Use it with runtime replacement disabled:

- keep `Mirage7AddressablesCrcBypass.dll`
- keep `Mirage7KoreanFontFallback.dll`
- keep `Mirage7RuntimeTextReplacer.dll.disabled`
- enable `Mirage7TextProbe.dll`

Then open representative screens: main menu, load menu, inventory item detail, diary, notebook/lore, tutorial prompt, and pause menu.
