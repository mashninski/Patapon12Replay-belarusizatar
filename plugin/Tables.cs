using System; using System.Collections.Generic; using System.Linq; using System.Reflection;
using Il2CppInterop.Runtime.InteropTypes; using UnityEngine; using UnityEngine.AddressableAssets; using UnityEngine.ResourceManagement.AsyncOperations;
/// <summary>Табліцы тэкстаў. Загружаем іх самі яшчэ ў галоўным мэню і трымаем: гульня потым атрымлівае ўжо перакладзены аб’ект.</summary>
internal static class Tables {
    static readonly HashSet<IntPtr> done = new(); static readonly List<(string g, AsyncOperationHandle<ScriptableObject> h)> wait = new(); static bool asked, px;
    internal static void Scene(string s) {
        if (!px) foreach (var o in Resources.FindObjectsOfTypeAll<Px.Media.Dat.LocalizeData>()) { px = true; Patch("Px", o); }
        if (s == "LauncherScene" && !asked) { asked = true; foreach (var g in new[] { "P1", "P2", "P1S", "P2S" }) { var h = Addressables.LoadAssetAsync<ScriptableObject>(new Il2CppSystem.Object(Il2CppInterop.Runtime.IL2CPP.ManagedStringToIl2Cpp(g + "/Dat/LocalizeData.asset"))); wait.Add((g, h)); } }
        else if (wait.Count > 0) { foreach (var w in wait.ToArray()) w.h.WaitForCompletion(); Poll(); }
    }
    internal static void Poll() {
        for (int i = wait.Count - 1; i >= 0; i--) { var (g, h) = wait[i]; if (!h.IsDone) continue; wait.RemoveAt(i); var o = h.Result; if (o == null) { Plugin.L.LogError("table " + g); continue; }
            switch (g) { case "P1": Patch(g, o.Cast<P1.Media.Dat.LocalizeData>()); break; case "P2": Patch(g, o.Cast<P2.Media.Dat.LocalizeData>()); break; case "P1S": Patch("P1", o.Cast<P1S.Media.Dat.LocalizeData>()); break; default: Patch("P2", o.Cast<P2S.Media.Dat.LocalizeData>()); break; } }
    }
    static int ok, no;
    static void Patch(string g, Il2CppObjectBase o) { if (!done.Add(o.Pointer)) return; ok = no = 0; var items = o.GetType().GetProperty("items").GetValue(o); var en = Dict(items).First(x => x.Key == "EN").Value; Walk(g, "", en); Plugin.L.LogInfo($"table {g}: {ok} перакладзена, {no} без перакладу"); }
    static void Walk(string g, string path, object o) {
        if (o == null) return; var t = o.GetType(); var pm = t.GetProperty("messages");
        if (pm != null) { var a = (Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppStringArray)pm.GetValue(o); if (a == null) return;
            for (int i = 0; i < a.Length; i++) { var s = a[i]; if (string.IsNullOrWhiteSpace(s)) continue; var v = Strings.Get(g + "/" + path, i, s); if (v != null) { a[i] = v; Pin.Item(a.Pointer, i); ok++; } else no++; } return; }
        if (t.IsGenericType) { foreach (var kv in Dict(o)) Walk(g, path + "/" + kv.Key, kv.Value); return; }
        foreach (var p in t.GetProperties(BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly)) { var n = p.PropertyType.FullName ?? ""; if (p.GetIndexParameters().Length == 0 && n.Contains("LocalizeData") && !p.Name.StartsWith("_")) Walk(g, path == "" ? p.Name : path + "/" + p.Name, p.GetValue(o)); }
    }
    static IEnumerable<KeyValuePair<string, object>> Dict(object d) { var v = d.GetType().GetGenericArguments()[1]; return (IEnumerable<KeyValuePair<string, object>>)typeof(Tables).GetMethod(nameof(Enum), BindingFlags.NonPublic | BindingFlags.Static).MakeGenericMethod(v).Invoke(null, new[] { d }); }
    static List<KeyValuePair<string, object>> Enum<T>(Il2CppObjectBase d) { var r = new List<KeyValuePair<string, object>>(); foreach (var kv in d.Cast<Il2CppSystem.Collections.Generic.Dictionary<string, T>>()) r.Add(new(kv.Key, kv.Value)); return r; }
}
/// <summary>Interop піша ў масівы безь бар’еру запісу, і паступовы зборшчык сьмецьця можа прыбраць жывы радок. Таму трымаем яго сваім дэскрыптарам.</summary>
internal static class Pin {
    static readonly HashSet<IntPtr> held = new();
    internal static void Ptr(IntPtr p) { if (p != IntPtr.Zero && held.Add(p)) Il2CppInterop.Runtime.IL2CPP.il2cpp_gchandle_new(p, false); }
    internal static void Item(IntPtr array, int i) => Ptr(System.Runtime.InteropServices.Marshal.ReadIntPtr(array, 4 * IntPtr.Size + i * IntPtr.Size));
    internal static void Field(IntPtr obj, IntPtr field) => Ptr(System.Runtime.InteropServices.Marshal.ReadIntPtr(obj, (int)Il2CppInterop.Runtime.IL2CPP.il2cpp_field_get_offset(field)));
}
