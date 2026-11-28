using System;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

namespace TwilightCN;

[BepInPlugin("twilight.cn", "TwilightCN", "0.2.0")]
public class Plugin : BasePlugin
{
    internal static ManualLogSource Logger;
    internal static Dictionary<string, string> ByKey = new Dictionary<string, string>();
    internal static Dictionary<string, string> ByEnglish = new Dictionary<string, string>();
    internal static Dictionary<string, string> ByEnglishUpper = new Dictionary<string, string>();
    internal static Dictionary<string, string> PrefixMap = new Dictionary<string, string>();
    internal static int LoadedRows;

    public override void Load()
    {
        Logger = Log;
        LoadTranslations();
        Log.LogInfo($"[TwilightCN] translations loaded: keys={ByKey.Count} en={ByEnglish.Count} rows={LoadedRows}");
        try
        {
            var harmony = new Harmony("twilight.cn.localization");
            harmony.PatchAll(typeof(LocalizationPatch));
            harmony.PatchAll(typeof(TMPTextPatch));
            harmony.PatchAll(typeof(UITextPatch));
            Log.LogInfo("[TwilightCN] Harmony localization patch applied");
        }
        catch (Exception e) { Log.LogError("[TwilightCN] Harmony patch failed: " + e); }
        AddComponent<FontBootstrap>();
        AddComponent<TextScanner>();
    }


    internal static string TranslateText(string s)
    {
        if (string.IsNullOrEmpty(s)) return null;
        var key = s.Trim();
        if (ByEnglish.TryGetValue(key, out var zh)) return zh;
        if (ByEnglishUpper.TryGetValue(key, out zh)) return zh;
        var m = System.Text.RegularExpressions.Regex.Match(key, @"^(\d+)\s*OPS:\s*Roll\s*(.+)$");
        if (m.Success) return m.Groups[1].Value + " 行动点：掷 " + m.Groups[2].Value;
        m = System.Text.RegularExpressions.Regex.Match(key, @"^Place\s+(\d+)\s+Influence$");
        if (m.Success) return "放置 " + m.Groups[1].Value + " 点影响力";
        m = System.Text.RegularExpressions.Regex.Match(key, @"^(\d+)\s+OPS$");
        if (m.Success) return m.Groups[1].Value + " 行动点";
        m = System.Text.RegularExpressions.Regex.Match(key, @"^(\d+)\s+OPS:\s*(.+)$");
        if (m.Success) return m.Groups[1].Value + " 行动点：" + m.Groups[2].Value;
        m = System.Text.RegularExpressions.Regex.Match(key, @"^Resolution\s+(\d+x\d+(?:,\s*\d+Hz)?)$");
        if (m.Success) return "分辨率 " + m.Groups[1].Value;
        m = System.Text.RegularExpressions.Regex.Match(key, @"^:\s*Settings\s*:$");
        if (m.Success) return "设置";
        if (key.Contains(" - "))
        {
            int idx = key.LastIndexOf(" - ", System.StringComparison.Ordinal);
            var head = key.Substring(0, idx);
            var tail = key.Substring(idx + 3).Trim();
            if (ByEnglish.TryGetValue(tail, out var tv)) return head + " - " + tv;
        }
        m = System.Text.RegularExpressions.Regex.Match(key, @"^(Animation Speed|Announcements|Card Type|Map Type)\s*-\s*(.+)$");
        if (m.Success)
        {
            string prefix = m.Groups[1].Value switch
            {
                "Animation Speed" => "动画速度",
                "Announcements" => "回合公告",
                "Card Type" => "卡牌类型",
                "Map Type" => "地图类型",
                _ => m.Groups[1].Value
            };
            var val = m.Groups[2].Value;
            if (ByEnglish.TryGetValue(val, out var vzh)) val = vzh;
            return prefix + " - " + val;
        }
        if (key == "NEXT PROJECT:") return "下一项目：";
        if (key == "NEXT PROJECT") return "下一项目";
        return null;
    }

    private static string FindTranslationFile()
    {
        var candidates = new List<string>
        {
            Path.Combine(Paths.PluginPath, "TwilightCN", "translations.json"),
            Path.Combine(Paths.PluginPath, "translations.json"),
            Path.Combine(Paths.BepInExRootPath, "TwilightCN", "translations.json"),
        };
        foreach (var p in candidates) { try { if (File.Exists(p)) return p; } catch { } }
        return null;
    }

    private static void LoadTranslations()
    {
        var path = FindTranslationFile();
        if (path == null) { Logger.LogError("[TwilightCN] translations.json not found"); return; }
        Logger.LogInfo("[TwilightCN] translation file: " + path);
        var json = File.ReadAllText(path);
        using var doc = System.Text.Json.JsonDocument.Parse(json);
        var root = doc.RootElement;
        if (root.TryGetProperty("by_key", out var byKey))
        {
            foreach (var kv in byKey.EnumerateObject())
            {
                var v = kv.Value.GetString();
                if (!string.IsNullOrEmpty(v)) ByKey[kv.Name] = v;
            }
        }
        if (root.TryGetProperty("rows", out var rows))
        {
            foreach (var t in rows.EnumerateArray())
            {
                string en = null, zh = null;
                if (t.TryGetProperty("en", out var enEl)) en = enEl.GetString();
                if (t.TryGetProperty("zh", out var zhEl)) zh = zhEl.GetString();
                LoadedRows++;
                if (!string.IsNullOrEmpty(en) && !string.IsNullOrEmpty(zh))
                {
                    ByEnglish[en] = zh;
                    ByEnglishUpper[en.ToUpperInvariant()] = zh;
                }
            }
        }
        try
        {
            string extraPath = null;
            var c1 = Path.Combine(Paths.PluginPath, "TwilightCN", "ui_extra.json");
            var c2 = Path.Combine(Paths.PluginPath, "ui_extra.json");
            if (File.Exists(c1)) extraPath = c1; else if (File.Exists(c2)) extraPath = c2;
            if (extraPath != null)
            {
                using var doc2 = System.Text.Json.JsonDocument.Parse(File.ReadAllText(extraPath));
                foreach (var kv in doc2.RootElement.EnumerateObject())
                {
                    var v = kv.Value.GetString();
                    if (!string.IsNullOrEmpty(v)) { ByEnglish[kv.Name] = v; ByEnglishUpper[kv.Name.ToUpperInvariant()] = v; }
                }
                Logger.LogInfo("[TwilightCN] extra UI strings loaded: " + extraPath);
            }
        }
        catch (Exception e) { Logger.LogError("[TwilightCN] extra UI load failed: " + e.Message); }
    }
}

[HarmonyPatch(typeof(LocalizationService), "GetTextByKey")]
internal static class LocalizationPatch
{
    private static void Postfix(string key, ref string __result)
    {
        if (key != null && Plugin.ByKey.TryGetValue(key, out var zh)) __result = zh;
    }
}

[HarmonyPatch(typeof(UnityEngine.UI.Text), "set_text")]
internal static class UITextPatch
{
    private static void Postfix(UnityEngine.UI.Text __instance, string value)
    {
        if (__instance == null || string.IsNullOrEmpty(value)) return;
        try
        {
            var zh = Plugin.TranslateText(value);
            if (zh != null) { __instance.text = zh; return; }
            foreach (var kv in Plugin.PrefixMap)
            {
                if (value.StartsWith(kv.Key)) { __instance.text = kv.Value + value.Substring(kv.Key.Length); return; }
            }
        }
        catch { }
    }
}

[HarmonyPatch(typeof(TMP_Text), "set_text")]
internal static class TMPTextPatch
{
    private static void Postfix(TMP_Text __instance, string value)
    {
        if (__instance == null || string.IsNullOrEmpty(value)) return;
        try
        {
            var zh = Plugin.TranslateText(value);
            if (zh != null) { __instance.text = zh; return; }
        }
        catch { }
    }
}

public class TextScanner : MonoBehaviour
{
    private float _t;
    private void Update()
    {
        _t += Time.deltaTime;
        if (_t < 1.5f) return;
        _t = 0f;
        try
        {
            var tmps = Resources.FindObjectsOfTypeAll<TMP_Text>();
            foreach (var t in tmps)
            {
                if (t == null) continue;
                bool active = false;
                try { active = t.gameObject.activeInHierarchy; } catch { }
                if (!active) continue;
                string cur = null;
                try { cur = t.text; } catch { continue; }
                if (string.IsNullOrEmpty(cur)) continue;
                try { if (!t.enableWordWrapping) t.enableWordWrapping = true; } catch { }
                try { t.textWrappingMode = TextWrappingModes.Normal; } catch { }
                var zh = Plugin.TranslateText(cur);
                if (zh != null && zh != cur) { try { t.text = zh; } catch { } }
            }
            var uts = Resources.FindObjectsOfTypeAll<UnityEngine.UI.Text>();
            foreach (var t in uts)
            {
                if (t == null) continue;
                bool active = false;
                try { active = t.gameObject.activeInHierarchy; } catch { }
                if (!active) continue;
                string cur = null;
                try { cur = t.text; } catch { continue; }
                if (string.IsNullOrEmpty(cur)) continue;
                var zh = Plugin.TranslateText(cur);
                if (zh != null && zh != cur) { try { t.text = zh; } catch { } }
            }
        }
        catch { }
    }
}

public class FontBootstrap : MonoBehaviour
{
    private static TMP_FontAsset _cnFont;
    private float _timer;
    private static readonly string LogPath = Path.Combine(Paths.BepInExRootPath, "TwilightCN_font.log");
    private static void W(string s) { try { File.AppendAllText(LogPath, s + "\n"); } catch { } }

    private void Update()
    {
        _timer += Time.deltaTime;
        if (_timer < 2f) return;
        _timer = 0f;
        if (_cnFont == null) { try { Create(); } catch (Exception e) { W("create fail: " + e); } }
        if (_cnFont == null) return;
        Attach();
    }

    private static void Create()
    {
        string[] paths =
        {
            Path.Combine(Paths.PluginPath, "TwilightCN", "font.ttf"),
            Path.Combine(Paths.PluginPath, "TwilightCN", "font.otf"),
        };
        string path = null;
        foreach (var p in paths) { if (File.Exists(p)) { path = p; break; } }
        if (path != null)
            _cnFont = TMP_FontAsset.CreateFontAsset(path, 0, 32, 9, GlyphRenderMode.SDFAA, 1024, 1024, AtlasPopulationMode.Dynamic, true);
        W("create from bundled path " + path + ": " + (_cnFont != null));
        if (_cnFont == null)
        {
            _cnFont = TMP_FontAsset.CreateFontAsset("Microsoft YaHei", "Regular", 32);
            W("create from OS family: " + (_cnFont != null));
        }
        if (_cnFont != null) { _cnFont.hideFlags = HideFlags.DontUnloadUnusedAsset; _cnFont.name = "TwilightCN Font"; }
    }

    private static void Attach()
    {
        try
        {
            var settings = TMP_Settings.instance;
            if (settings != null)
            {
                try
                {
                    var lead = Resources.Load<TextAsset>("LineBreaking Leading Characters");
                    var follow = Resources.Load<TextAsset>("LineBreaking Following Characters");
                    if (lead != null) settings.m_leadingCharacters = lead;
                    if (follow != null) settings.m_followingCharacters = follow;
                    W("linebreaking rules set: " + (lead != null) + "/" + (follow != null));
                }
                catch (Exception e) { W("linebreak fail: " + e.Message); }
            }
            var list = TMP_Settings.fallbackFontAssets;
            if (list == null) list = new Il2CppSystem.Collections.Generic.List<TMP_FontAsset>();
            if (!Contains(list, _cnFont)) { list.Add(_cnFont); TMP_Settings.fallbackFontAssets = list; W("settings fallback added"); }
        }
        catch (Exception e) { W("settings fail: " + e.Message); }
        try
        {
            var fonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
            int added = 0;
            foreach (var f in fonts)
            {
                if (f == null || f.Pointer == _cnFont.Pointer) continue;
                var fb = f.fallbackFontAssetTable;
                if (fb == null) { fb = new Il2CppSystem.Collections.Generic.List<TMP_FontAsset>(); f.fallbackFontAssetTable = fb; }
                if (!Contains(fb, _cnFont)) { fb.Add(_cnFont); added++; }
            }
            if (added > 0) W("font assets fallback added=" + added);
        }
        catch (Exception e) { W("fonts fail: " + e.Message); }
        try
        {
            var texts = Resources.FindObjectsOfTypeAll<TMP_Text>();
            foreach (var t in texts) { if (t != null) { try { t.ForceMeshUpdate(true, true); } catch { } } }
        }
        catch (Exception e) { W("texts fail: " + e.Message); }
    }

    private static bool Contains(Il2CppSystem.Collections.Generic.List<TMP_FontAsset> list, TMP_FontAsset item)
    {
        for (int i = 0; i < list.Count; i++) { var x = list[i]; if (x != null && x.Pointer == item.Pointer) return true; }
        return false;
    }
}

