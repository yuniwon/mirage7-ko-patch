using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using TMPro;
using UnityEngine;

namespace Mirage7KoreanPatch
{
    [BepInPlugin("mirage7.ko.runtimetext", "Mirage 7 Korean Runtime Text Replacer", "0.1.0")]
    public sealed class Mirage7RuntimeTextReplacer : BaseUnityPlugin
    {
        private readonly Dictionary<string, string> replacements = new Dictionary<string, string>();

        private void Awake()
        {
            var mapPath = Path.Combine(Paths.ConfigPath, "Mirage7KoreanTextMap.tsv");
            LoadMap(mapPath);
            DontDestroyOnLoad(gameObject);
            StartCoroutine(ReplaceLoop());
        }

        private void LoadMap(string mapPath)
        {
            if (!File.Exists(mapPath))
            {
                Logger.LogWarning("Korean text map was not found: " + mapPath);
                return;
            }

            foreach (var line in File.ReadAllLines(mapPath))
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("source\t", StringComparison.Ordinal))
                {
                    continue;
                }

                var parts = line.Split(new[] { '\t' }, 2);
                if (parts.Length != 2)
                {
                    continue;
                }

                var source = Unescape(parts[0]);
                var korean = Unescape(parts[1]);
                if (!string.IsNullOrWhiteSpace(source) && !string.IsNullOrWhiteSpace(korean) && source != korean)
                {
                    replacements[source] = korean;
                }
            }

            Logger.LogInfo("Loaded Korean runtime text replacements: " + replacements.Count);
        }

        private IEnumerator ReplaceLoop()
        {
            var wait = new WaitForSeconds(0.25f);
            while (true)
            {
                ReplaceVisibleText();
                yield return wait;
            }
        }

        private void ReplaceVisibleText()
        {
            if (replacements.Count == 0)
            {
                return;
            }

            foreach (var text in Resources.FindObjectsOfTypeAll<TMP_Text>())
            {
                if (text == null)
                {
                    continue;
                }

                var current = text.text;
                if (current == null)
                {
                    continue;
                }

                if (replacements.TryGetValue(current, out var replacement))
                {
                    text.text = replacement;
                }
            }
        }

        private static string Unescape(string value)
        {
            return value.Replace("\\n", "\n").Replace("\\t", "\t").Replace("\\r", "\r");
        }
    }
}
