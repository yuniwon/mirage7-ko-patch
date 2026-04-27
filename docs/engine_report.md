# Mirage 7 Engine Report

Date: 2026-04-27  
Root: `C:\Games\Mirage 7`

## Summary

- Detected engine: Unity
- Confidence: high
- Unity version evidence: `2022.3.44f1` appears in Unity asset headers.
- Addressables: present
- Addressables version: `1.22.2`
- Patching risk: medium-high

## Evidence

- `UnityPlayer.dll`
- `Mirage7_Data/`
- `Mirage7_Data/globalgamemanagers`
- `Mirage7_Data/resources.assets`
- `Mirage7_Data/StreamingAssets/aa/settings.json`
- `Mirage7_Data/StreamingAssets/aa/catalog.json`
- `Mirage7_Data/StreamingAssets/aa/StandaloneWindows/*.bundle`

The Addressables settings point to a local catalog:

- Catalog: `Mirage7_Data/StreamingAssets/aa/catalog.json`
- Build target: `StandaloneWindows`
- Catalog id: `AddressablesMainContentCatalog`

## Text Storage

Localization text is not loose JSON/CSV. It is stored as Unity `TextAsset` objects inside Addressables bundles.

Canonical text bundle:

- `Mirage7_Data/StreamingAssets/aa/StandaloneWindows/defaultlocalgroup_assets_all_3986feed61f1b5e894f8ebe18baab5a5.bundle`

The same 160 localization `TextAsset` objects are duplicated in 13 scene/default bundles. Use the canonical `defaultlocalgroup_assets_all...bundle` as the source baseline unless later testing proves scene-local copies are the runtime source.

## Languages

Internal localization `TextAsset` files exist for:

- `ENG`
- `FR`
- `ITA`
- `DE`
- `SPA`

No `KOR` or Korean table exists in the current build.

## Font Risk

The visible TextMeshPro font assets found in the bundles are:

- `LiberationSans SDF`
- `LiberationSans SDF - Fallback`
- `LiberationSans`

`LiberationSans SDF` has 250 characters and 0 Hangul characters in its character table. The fallback font asset has 0 characters. Korean text will probably render as missing glyphs until a Korean-capable TMP font asset or fallback is added.

## Safe Workflow Decision

Do not edit original `.bundle` files during translation. Extract source text into a working dataset first, translate there, run QA, then decide whether to patch the canonical bundle, add a Korean table, or hook/replace text at runtime.
