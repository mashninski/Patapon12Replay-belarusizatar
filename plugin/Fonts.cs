using System; using System.Collections.Generic; using System.IO; using System.IO.Compression;
using TMPro; using UnityEngine; using UnityEngine.TextCore;
/// <summary>Кірыліца: уласныя SDF-шрыфты падключаюцца запаснымі да шрыфтоў гульні, лацінка і значкі застаюцца роднымі.</summary>
internal static class Fonts {
    static readonly Dictionary<string, TMP_FontAsset> made = new(); static readonly HashSet<IntPtr> seen = new(); static bool busy;
    static string Pick(string n, int pad) {
        if (n.StartsWith("Pata ") || n.StartsWith("Sans ") || n.StartsWith("LiberationSans") || n.Contains("symbol")) return null;
        if (n.StartsWith("TShinGo") || n.StartsWith("NotoSans")) return pad > 20 ? "sans32" : pad > 8 ? "sans14" : "sans4";
        return pad > 8 ? "pata12" : "pata4";
    }
    internal static void Read(TMP_FontAsset __instance) { if (!busy) Attach(__instance); }
    internal static void Scan() { foreach (var f in Resources.FindObjectsOfTypeAll<TMP_FontAsset>()) Attach(f); }
    static void Attach(TMP_FontAsset f) {
        if (f == null || seen.Contains(f.Pointer)) return; seen.Add(f.Pointer); var file = Pick(f.name, f.atlasPadding); if (file == null) return;
        try { var our = Get(file, f); var t = f.fallbackFontAssetTable; if (t == null) f.fallbackFontAssetTable = t = new Il2CppSystem.Collections.Generic.List<TMP_FontAsset>(); if (!t.Contains(our)) t.Insert(0, our); } catch (Exception e) { Plugin.L.LogError("font " + f.name + ": " + e); }
    }
    static TMP_FontAsset Get(string file, TMP_FontAsset like) {
        // Вышыня радка — як у шрыфта гульні, інакш беларускія радкі разьяжджаюцца.
        var of = like.faceInfo; float k0 = 64f / of.pointSize; var key = $"{file}|{of.ascentLine * k0:0}|{of.descentLine * k0:0}|{of.lineHeight * k0:0}";
        if (made.TryGetValue(key, out var r) && r != null) return r; busy = true;
        try {
            using var b = new BinaryReader(File.OpenRead(Path.Combine(Plugin.Data, "fonts", file + ".sdf"))); if (new string(b.ReadChars(4)) != "SDF1") throw new Exception("format");
            int w = b.ReadInt32(), h = b.ReadInt32(), pt = b.ReadInt32(), pad = b.ReadInt32(), n = b.ReadInt32(); float asc = b.ReadSingle(), desc = b.ReadSingle(), cap = b.ReadSingle(), mean = b.ReadSingle(), line = b.ReadSingle(); if (of.ascentLine > 0) { float q = (float)pt / of.pointSize; asc = of.ascentLine * q; desc = of.descentLine * q; line = of.lineHeight * q; }
            var gs = new Il2CppSystem.Collections.Generic.List<Glyph>(); var cs = new Il2CppSystem.Collections.Generic.List<TMP_Character>();
            for (int i = 0; i < n; i++) { uint u = b.ReadUInt32(); var rc = new GlyphRect(b.ReadInt32(), b.ReadInt32(), b.ReadInt32(), b.ReadInt32()); var m = new GlyphMetrics(b.ReadSingle(), b.ReadSingle(), b.ReadSingle(), b.ReadSingle(), b.ReadSingle()); var g = new Glyph((uint)i + 1, m, rc, 1f, 0); gs.Add(g); cs.Add(new TMP_Character(u, g)); }
            var raw = new byte[w * h]; using (var z = new GZipStream(b.BaseStream, CompressionMode.Decompress)) { int o = 0, k; while (o < raw.Length && (k = z.Read(raw, o, raw.Length - o)) > 0) o += k; }
            var tex = new Texture2D(w, h, TextureFormat.Alpha8, false) { name = file, hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Bilinear }; tex.LoadRawTextureData(raw); tex.Apply(false, true);
            r = ScriptableObject.CreateInstance<TMP_FontAsset>(); r.name = (file.StartsWith("pata") ? "Pata " : "Sans ") + pad; r.hideFlags = HideFlags.HideAndDontSave;
            r.m_Version = "1.1.0"; r.m_AtlasPopulationMode = AtlasPopulationMode.Static; r.m_AtlasRenderMode = like.atlasRenderMode;
            var fi = new FaceInfo { familyName = r.name, styleName = "", pointSize = pt, scale = 1f, lineHeight = line, ascentLine = asc, capLine = cap, meanLine = mean, baseline = 0, descentLine = desc, superscriptSize = .5f, subscriptSize = .5f, underlineThickness = 3, tabWidth = 20 }; r.m_FaceInfo = fi; foreach (var f in new[] { "NativeFieldInfoPtr_m_FamilyName", "NativeFieldInfoPtr_m_StyleName" }) Pin.Field(fi.Pointer, (IntPtr)HarmonyLib.AccessTools.Field(typeof(FaceInfo), f).GetValue(null));
            r.m_GlyphTable = gs; r.m_CharacterTable = cs; r.m_AtlasWidth = w; r.m_AtlasHeight = h; r.m_AtlasPadding = pad; r.m_FontFeatureTable = new TMP_FontFeatureTable(); r.m_FallbackFontAssetTable = new Il2CppSystem.Collections.Generic.List<TMP_FontAsset>();
            r.m_AtlasTextures = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Texture2D>(new[] { tex });
            var mat = new Material(like.material.shader) { name = file, hideFlags = HideFlags.HideAndDontSave }; mat.SetTexture("_MainTex", tex); mat.SetFloat("_TextureWidth", w); mat.SetFloat("_TextureHeight", h); mat.SetFloat("_GradientScale", pad + 1); mat.SetFloat("_WeightNormal", 0); mat.SetFloat("_WeightBold", .75f); r.material = mat; foreach (var o in new Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase[] { r, tex, mat, gs, cs, r.m_AtlasTextures }) Pin.Ptr(o.Pointer);
            r.ReadFontAssetDefinition(); made[key] = r; Plugin.L.LogInfo($"font {key}: {n}, ў={r.HasCharacter('ў')}"); return r;
        } finally { busy = false; }
    }
}
