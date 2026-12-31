// Беларуская лякалізацыя PATAPON 1+2 REPLAY. Файлы гульні не зьмяняюцца: радкі і літары падстаўляюцца ў памяці.
using System; using System.Collections.Generic; using System.IO; using System.Text;
using BepInEx; using BepInEx.Logging; using BepInEx.Unity.IL2CPP; using HarmonyLib; using UnityEngine; using UnityEngine.SceneManagement;
[BepInPlugin("by.mashninski.patapon", "Patapon Belarusian", "1.1.0")]
public class Plugin : BasePlugin {
    internal static ManualLogSource L; internal static string Data;
    public override void Load() {
        L = Log; Data = Path.Combine(Path.GetDirectoryName(typeof(Plugin).Assembly.Location), "data");
        Strings.Load(); AddComponent<Host>();
        var h = new Harmony("by.mashninski.patapon");
        try { h.Patch(AccessTools.Method(typeof(TMPro.TMP_FontAsset), "ReadFontAssetDefinition"), postfix: new HarmonyMethod(typeof(Fonts), nameof(Fonts.Read))); } catch (Exception e) { L.LogError("fonts: " + e.Message); }
        foreach (var m in new[] { AccessTools.PropertySetter(typeof(TMPro.TMP_Text), "text"), AccessTools.Method(typeof(TMPro.TMP_Text), "SetText", new[] { typeof(string), typeof(bool) }) }) try { if (m != null) h.Patch(m, prefix: new HarmonyMethod(typeof(Live), nameof(Live.Text))); } catch (Exception e) { L.LogError("text: " + e.Message); }
        Live.Hook(h);
        L.LogInfo("strings " + Strings.Count);
    }
}
public class Host : MonoBehaviour {
    public Host(IntPtr p) : base(p) { }
    string scene = ""; float next;
    void Update() {
        try {
            var s = SceneManager.GetActiveScene().name; if (s != scene) { scene = s; Tables.Scene(s); Fonts.Scan(); if (s == "LauncherScene") { Pics.Start(); if (!named) { named = true; Live.Names(); } } }
            Tables.Poll(); Pics.Poll();
            if (Time.unscaledTime >= next) { next = Time.unscaledTime + 1f; Fonts.Scan(); }
        } catch (Exception e) { if (errors++ < 5) Plugin.L.LogError(e); }
    }
    int errors; bool named;
}
internal static class Strings {
    static readonly Dictionary<ulong, string> map = new(); static readonly Dictionary<string, string> exact = new();
    internal static int Count => map.Count + exact.Count;
    internal static ulong Hash(string s) { ulong h = 14695981039346656037UL; foreach (var b in Encoding.UTF8.GetBytes(s)) { h ^= b; h *= 1099511628211UL; } return h; }
    internal static void Load() {
        var f = Path.Combine(Plugin.Data, "strings.tsv"); if (!File.Exists(f)) { Plugin.L.LogError("strings.tsv"); return; }
        foreach (var l in File.ReadAllLines(f, Encoding.UTF8)) { int t = l.IndexOf('\t'); if (t < 1 || l[0] == '#') continue; var k = l.Substring(0, t); var v = l.Substring(t + 1).Replace("\\n", "\n"); if (k[0] == '@') exact[k.Substring(1)] = v; else map[ulong.Parse(k, System.Globalization.NumberStyles.HexNumber)] = v; }
    }
    internal static string Get(string path, int i, string en) => exact.TryGetValue(path + "#" + i, out var v) || map.TryGetValue(Hash(en), out v) ? v : null;
    internal static string Get(string en) => map.TryGetValue(Hash(en), out var v) ? v : null;
}
