using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using TMPro;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

namespace Mirage7KoreanPatch
{
    [BepInPlugin("mirage7.ko.fontfallback", "Mirage 7 Korean Font Fallback", "0.1.0")]
    public sealed class Mirage7KoreanFontFallback : BaseUnityPlugin
    {
        private TMP_FontAsset koreanFallback;
        private bool fontCreationFailed;

        private void Awake()
        {
            DontDestroyOnLoad(gameObject);
            StartCoroutine(ApplyRepeatedly());
        }

        private IEnumerator ApplyRepeatedly()
        {
            for (var i = 0; i < 60; i++)
            {
                ApplyFallback();
                yield return new WaitForSeconds(1f);
            }
        }

        private void ApplyFallback()
        {
            if (koreanFallback == null)
            {
                if (fontCreationFailed)
                {
                    return;
                }
                koreanFallback = CreateKoreanFallback();
                if (koreanFallback == null)
                {
                    fontCreationFailed = true;
                    return;
                }
            }

            AddToGlobalFallbacks(koreanFallback);
            foreach (var fontAsset in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
            {
                if (fontAsset == null || fontAsset == koreanFallback)
                {
                    continue;
                }
                AddToList(fontAsset.fallbackFontAssetTable, koreanFallback);
            }
        }

        private TMP_FontAsset CreateKoreanFallback()
        {
            foreach (var font in CreateFontCandidates())
            {
                var asset = CreateFontAsset(font);
                if (asset != null)
                {
                    Logger.LogInfo("Created Korean TMP fallback font from Windows font: " + font.name);
                    return asset;
                }
            }

            Logger.LogWarning("No Korean-capable Windows font could be loaded as a TMP fallback.");
            return null;
        }

        private TMP_FontAsset CreateFontAsset(Font font)
        {
            if (font == null)
            {
                return null;
            }
            var asset = TMP_FontAsset.CreateFontAsset(
                font,
                90,
                9,
                GlyphRenderMode.SDFAA,
                4096,
                4096,
                AtlasPopulationMode.Dynamic,
                true);
            if (asset == null)
            {
                Logger.LogWarning("Korean TMP fallback font creation failed.");
                return null;
            }
            asset.name = "Mirage7 Korean Fallback";
            asset.atlasPopulationMode = AtlasPopulationMode.Dynamic;
            asset.isMultiAtlasTexturesEnabled = true;
            DontDestroyOnLoad(asset);
            return asset;
        }

        private IEnumerable<Font> CreateFontCandidates()
        {
            var candidates = new[]
            {
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Fonts), "malgun.ttf"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Fonts), "malgunbd.ttf"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Fonts), "malgunsl.ttf")
            };

            foreach (var path in candidates)
            {
                if (File.Exists(path))
                {
                    yield return new Font(path);
                }
            }

            var fonts = Font.GetOSInstalledFontNames();
            foreach (var name in new[] { "Malgun Gothic", "맑은 고딕", "Arial Unicode MS" })
            {
                foreach (var installed in fonts)
                {
                    if (string.Equals(installed, name, StringComparison.OrdinalIgnoreCase))
                    {
                        yield return Font.CreateDynamicFontFromOSFont(installed, 90);
                    }
                }
            }
        }

        private static void AddToGlobalFallbacks(TMP_FontAsset fontAsset)
        {
            var fallbacks = TMP_Settings.fallbackFontAssets;
            if (fallbacks == null)
            {
                return;
            }
            AddToList(fallbacks, fontAsset);
        }

        private static void AddToList(List<TMP_FontAsset> list, TMP_FontAsset fontAsset)
        {
            if (list != null && fontAsset != null && !list.Contains(fontAsset))
            {
                list.Add(fontAsset);
            }
        }
    }
}
