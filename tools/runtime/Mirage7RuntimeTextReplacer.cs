using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Mirage7KoreanPatch
{
    [BepInPlugin("mirage7.ko.runtimetext", "Mirage 7 Korean Runtime Text Replacer", "0.1.0")]
    public sealed class Mirage7RuntimeTextReplacer : BaseUnityPlugin
    {
        private readonly Dictionary<string, string> replacements = new Dictionary<string, string>();
        private readonly Dictionary<string, string> normalizedReplacements = new Dictionary<string, string>();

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
                    normalizedReplacements[Normalize(source)] = korean;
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

                if (TryReplace(current, out var replacement))
                {
                    text.text = replacement;
                }
            }

            foreach (var text in Resources.FindObjectsOfTypeAll<Text>())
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

                if (TryReplace(current, out var replacement))
                {
                    text.text = replacement;
                }
            }

            foreach (var text in Resources.FindObjectsOfTypeAll<TextMesh>())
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

                if (TryReplace(current, out var replacement))
                {
                    text.text = replacement;
                }
            }
        }

        private bool TryReplace(string current, out string replacement)
        {
            if (replacements.TryGetValue(current, out replacement))
            {
                return true;
            }

            var trimmed = current.Trim();
            if (trimmed != current && replacements.TryGetValue(trimmed, out replacement))
            {
                replacement = current.Replace(trimmed, replacement);
                return true;
            }

            if (normalizedReplacements.TryGetValue(Normalize(current), out replacement))
            {
                return true;
            }

            foreach (var pair in replacements)
            {
                if (pair.Key.Length < 4)
                {
                    continue;
                }

                if (current.Contains(pair.Key))
                {
                    replacement = current.Replace(pair.Key, pair.Value);
                    return true;
                }
            }

            replacement = null;
            return false;
        }

        private static string Unescape(string value)
        {
            return value.Replace("\\n", "\n").Replace("\\t", "\t").Replace("\\r", "\r");
        }

        private static string Normalize(string value)
        {
            return value
                .Replace("\r\n", "\n")
                .Replace("\r", "\n")
                .Replace("\n", " ")
                .Replace("’", "'")
                .Replace("‘", "'")
                .Replace("“", "\"")
                .Replace("”", "\"")
                .Trim();
        }
    }
}
