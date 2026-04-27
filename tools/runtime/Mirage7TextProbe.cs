using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace Mirage7KoreanPatch
{
    [BepInPlugin("mirage7.ko.textprobe", "Mirage 7 Text Probe", "0.1.0")]
    public sealed class Mirage7TextProbe : BaseUnityPlugin
    {
        private readonly HashSet<string> seen = new HashSet<string>();
        private string outputPath;

        private void Awake()
        {
            outputPath = Path.Combine(Paths.BepInExRootPath, "Mirage7TextProbe.tsv");
            File.WriteAllText(outputPath, "time\tscene\tkind\tobject_path\tcomponent\tmember\ttext\n");
            DontDestroyOnLoad(gameObject);
            StartCoroutine(ProbeLoop());
            Logger.LogInfo("Text probe started: " + outputPath);
        }

        private IEnumerator ProbeLoop()
        {
            var wait = new WaitForSeconds(1.0f);
            while (true)
            {
                try
                {
                    DumpTextComponents();
                    DumpStringFields();
                }
                catch (Exception ex)
                {
                    Logger.LogWarning("Text probe failed: " + ex);
                }
                yield return wait;
            }
        }

        private void DumpTextComponents()
        {
            foreach (var text in Resources.FindObjectsOfTypeAll<TMP_Text>())
            {
                if (text != null)
                {
                    Record(text.gameObject.scene.name, "TMP_Text", GetPath(text.transform), text.GetType().FullName, "text", text.text);
                }
            }

            foreach (var text in Resources.FindObjectsOfTypeAll<Text>())
            {
                if (text != null)
                {
                    Record(text.gameObject.scene.name, "UI_Text", GetPath(text.transform), text.GetType().FullName, "text", text.text);
                }
            }

            foreach (var text in Resources.FindObjectsOfTypeAll<TextMesh>())
            {
                if (text != null)
                {
                    Record(text.gameObject.scene.name, "TextMesh", GetPath(text.transform), text.GetType().FullName, "text", text.text);
                }
            }
        }

        private void DumpStringFields()
        {
            foreach (var behaviour in Resources.FindObjectsOfTypeAll<MonoBehaviour>())
            {
                if (behaviour == null)
                {
                    continue;
                }

                var type = behaviour.GetType();
                if (type.FullName != null && type.FullName.StartsWith("BepInEx.", StringComparison.Ordinal))
                {
                    continue;
                }

                var fields = type.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                foreach (var field in fields)
                {
                    if (field.FieldType != typeof(string))
                    {
                        continue;
                    }

                    string value;
                    try
                    {
                        value = field.GetValue(behaviour) as string;
                    }
                    catch
                    {
                        continue;
                    }

                    if (LooksUserFacing(value))
                    {
                        Record(behaviour.gameObject.scene.name, "MonoBehaviourString", GetPath(behaviour.transform), type.FullName, field.Name, value);
                    }
                }
            }
        }

        private void Record(string scene, string kind, string objectPath, string component, string member, string text)
        {
            if (!LooksUserFacing(text))
            {
                return;
            }

            var key = scene + "\t" + kind + "\t" + objectPath + "\t" + component + "\t" + member + "\t" + text;
            if (!seen.Add(key))
            {
                return;
            }

            var line = Escape(DateTime.Now.ToString("HH:mm:ss")) + "\t"
                + Escape(scene) + "\t"
                + Escape(kind) + "\t"
                + Escape(objectPath) + "\t"
                + Escape(component) + "\t"
                + Escape(member) + "\t"
                + Escape(text) + "\n";
            File.AppendAllText(outputPath, line);
        }

        private static bool LooksUserFacing(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                return false;
            }

            var trimmed = value.Trim();
            if (trimmed.Length < 2 || trimmed.Length > 2000)
            {
                return false;
            }

            var hasLetter = false;
            foreach (var ch in trimmed)
            {
                if (char.IsLetter(ch))
                {
                    hasLetter = true;
                    break;
                }
            }
            if (!hasLetter)
            {
                return false;
            }

            if (trimmed.StartsWith("Assets/", StringComparison.OrdinalIgnoreCase)
                || trimmed.StartsWith("UnityEngine.", StringComparison.Ordinal)
                || trimmed.StartsWith("System.", StringComparison.Ordinal)
                || trimmed.Contains(".dll"))
            {
                return false;
            }

            return true;
        }

        private static string GetPath(Transform transform)
        {
            if (transform == null)
            {
                return "";
            }

            var names = new Stack<string>();
            var current = transform;
            while (current != null)
            {
                names.Push(current.name);
                current = current.parent;
            }
            return string.Join("/", names.ToArray());
        }

        private static string Escape(string value)
        {
            return (value ?? "")
                .Replace("\\", "\\\\")
                .Replace("\r", "\\r")
                .Replace("\n", "\\n")
                .Replace("\t", "\\t");
        }
    }
}
