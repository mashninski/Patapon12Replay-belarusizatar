using System; using System.Collections.Generic; using System.Linq; using System.Text; using System.Text.RegularExpressions; using TMPro;
/// <summary>Радкі, зашытыя ў сам код гульні (іх няма ў табліцах): выгукі бубна й дробныя подпісы.</summary>
internal static class Live {
    static readonly Regex drum = new("^(?=.*(PON|PATA|DON|CHAKA|PO))[PATONCHKDＰＡＴＯＮＣＨＫＤ\\s!?♪～~…./\\-]+$", RegexOptions.Compiled);
    static readonly Dictionary<string, string> seen = new(); static readonly Dictionary<char, char> map = new() { ['P'] = 'П', ['A'] = 'А', ['T'] = 'Т', ['O'] = 'О', ['N'] = 'Н', ['K'] = 'К', ['D'] = 'Д' };
    static readonly bool log = System.IO.File.Exists(System.IO.Path.Combine(Plugin.Data, "log.txt"));
    /// <summary>Лік, які гульня складае сама: «2,00 sec» у стане атраду, «Lv 3».</summary>
    static readonly Regex sec = new(@"^(\s*[\d.,]+) sec$", RegexOptions.Compiled), lv = new(@"^Lv\.?\s*(\d+)$", RegexOptions.Compiled);
    internal static string Fix(string s) {
        if (string.IsNullOrEmpty(s) || s.Length > 400) return null; if (seen.TryGetValue(s, out var r)) return r; if (seen.Count > 5000) seen.Clear();
        if (drum.IsMatch(Wide(s))) { var b = new StringBuilder(Wide(s)).Replace("CH", "Ч"); for (int i = 0; i < b.Length; i++) if (map.TryGetValue(b[i], out var c)) b[i] = c; r = b.ToString(); } else r = Strings.Get(s) ?? (sec.IsMatch(s) ? sec.Replace(s, "$1 с") : lv.IsMatch(s) ? lv.Replace(s, "Узр. $1") : null);
        r = Fit(r ?? s);
        if (r == s) r = null; if (log) Plugin.L.LogInfo("live " + s.Replace("\n", "\\n") + " → " + r); return seen[s] = r;
    }
    static readonly Regex tag = new("<[^<>]*>", RegexOptions.Compiled);
    /// <summary>Радок кнопак унізе — адзін радок без пераносу, і доўгі вылазіць за правы край («Адпусьціць» у штабе). Лічым шырыню (экран — 1280) і сьцінаем прамежкі й двукроп’і, а калі й гэтага мала — прамежкі яшчэ раз. Літары не драбнеюць.</summary>
    static string Fit(string s) {
        if (!s.StartsWith("<sprite name=") || !s.Contains('：')) return s; int n = s.Count(c => c == '：'), l = tag.Replace(s, "").Count(char.IsLetter); double w = 91.5 * n + 11.8 * l;
        if (w <= 1215) return s; s = s.Replace("　", "  ").Replace("：", ": "); return w - 16 * n <= 1190 ? s : s.Replace("  ", " ");
    }
    static string Wide(string s) { var b = new StringBuilder(s); for (int i = 0; i < b.Length; i++) if (b[i] >= 'Ａ' && b[i] <= 'Ｚ') b[i] = (char)(b[i] - 0xFEE0); return b.ToString(); }
    internal static void Text(ref string __0) { try { var r = Fix(__0); if (r != null) __0 = r; } catch { } }
    internal static void Msg(ref string fmt) { try { var r = Fix(fmt); if (r != null) fmt = r; } catch { } }
    /// <summary>Гульня фарбуе ключавое слова літара ў літару: «Хатапон» + белае «а». Дацягваем колер да канца слова, а кавалкі ў сярэдзіне чужых словаў ня фарбуем.</summary>
    static readonly Regex tail = new("<color=[^<>]*>([^<>]*)</color>([а-яёіў’]+)", RegexOptions.Compiled), inner = new("(?<=[А-Яа-яЁёІіЎў’])<color=[^<>]*>([^<>]*)</color>", RegexOptions.Compiled);
    internal static void Keyword(ref string __0) { try { if (__0 == null || !__0.Contains("</color>")) return; var s = tail.Replace(inner.Replace(__0, "$1"), m => m.Value.Substring(0, m.Value.Length - 8 - m.Groups[2].Length) + m.Groups[2].Value + "</color>"); if (s != __0) __0 = s; } catch { } }
    /// <summary>Выклікі, празь якія бітва малюе тэкст; параметар з тэкстам усюды завецца fmt.</summary>
    /// <summary>Гульня прапускае ў імені гульца толькі літары са свайго сьпісу. Дадаём беларускія; забароненыя словы правяраюцца, як і раней.</summary>
    internal static void Names() {
        try { var old = Px.WordCheck.availableChars; if (old == null) { Plugin.L.LogWarning("names: сьпісу няма"); return; }
            var l = new List<char>(); foreach (var c in old) l.Add(c); bool sorted = l.Zip(l.Skip(1), (a, b) => a <= b).All(v => v); int n = l.Count;
            foreach (var c in "абвгґдеёжзійклмнопрстуўфхцчшыьэюяАБВГҐДЕЁЖЗІЙКЛМНОПРСТУЎФХЦЧШЫЬЭЮЯ’'") if (!l.Contains(c)) l.Add(c); if (sorted) l.Sort();
            var a = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppStructArray<char>(l.ToArray()); Il2CppInterop.Runtime.IL2CPP.il2cpp_gchandle_new(a.Pointer, false); Px.WordCheck.availableChars = a; Plugin.L.LogInfo($"names: {n} → {l.Count}, {Px.WordCheck.isAvailable("Алесь")}"); } catch (Exception e) { Plugin.L.LogError("names: " + e.Message); }
    }
    internal static void Hook(HarmonyLib.Harmony h) {
        foreach (var t in new[] { typeof(P1.System.Font.TextManager), typeof(P2.System.Font.TextManager), typeof(P1S.System.Font.TextManager), typeof(P2S.System.Font.TextManager) })
            try { h.Patch(HarmonyLib.AccessTools.Method(t, "checkColorKeyword"), postfix: new HarmonyLib.HarmonyMethod(typeof(Live), nameof(Keyword))); } catch (Exception e) { Plugin.L.LogError("keyword " + t + ": " + e.Message); }
        foreach (var t in new[] { typeof(P1.System.Font.Message), typeof(P2.System.Font.Message), typeof(P1S.System.Font.Message), typeof(P2S.System.Font.Message), typeof(P1.System.Font.Message2d), typeof(P2.System.Font.Message2d), typeof(P1S.System.Font.Message2d), typeof(P2S.System.Font.Message2d) })
            foreach (var m in HarmonyLib.AccessTools.GetDeclaredMethods(t)) if (m.Name is "setText" or "setTextFast" && Array.Exists(m.GetParameters(), p => p.Name == "fmt" && p.ParameterType == typeof(string)))
                try { h.Patch(m, prefix: new HarmonyLib.HarmonyMethod(typeof(Live), nameof(Msg))); } catch (Exception e) { Plugin.L.LogError("msg " + t + "." + m.Name + ": " + e.Message); }
    }
}
