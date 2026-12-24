using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using System.Runtime.InteropServices; using System.Threading.Tasks;
using UnityEngine; using UnityEngine.AddressableAssets; using UnityEngine.ResourceManagement.AsyncOperations;
/// <summary>Надпісы-малюнкі. Свае літары накладаем на тэкстуру гульні ў памяці, паводле data/images/index.txt; сама тэкстура застаецца тым жа аб’ектам.</summary>
internal static class Pics {
    /// <summary>Свой прастакутнік: тыпы Unity ў фонавых патоках чапаць нельга.</summary>
    readonly struct Box { public readonly int x, y, width, height; public Box(int a, int b, int w, int h) { x = a; y = b; width = w; height = h; } public int xMin => x; public int yMin => y; public int xMax => x + width; public int yMax => y + height; public bool Overlaps(Box o) => x < o.xMax && o.x < xMax && y < o.yMax && o.y < yMax; }
    sealed class Op { public string k, file; public int x, y, w, h, r, u, v; public byte[] c, img; public Box Area => k == "clean" ? new Box(x - 2 * r, y - 2 * r, w + 4 * r, h + 4 * r) : k == "soft" ? new Box(x - 1, y - 1, w + 2, h + 2) : k == "copy" ? Union(new Box(x, y, w, h), new Box(u, v, w, h)) : new Box(x, y, w, h); }
    sealed class Job { public Texture2D t; public Box a; public List<Op> ops; public byte[] px; public Task task; public string name; }
    sealed class Quad { public string bone; public float x0, y0, x1, y1; public float? p0, p1; }
    static readonly Dictionary<string, List<Op>> tex = new(); static readonly Dictionary<string, List<Quad>> quads = new(); static readonly List<(string a, AsyncOperationHandle<UnityEngine.Object> h)> wait = new(); static readonly List<Job> jobs = new(); static bool asked; static string dir;
    static Box Union(Box a, Box b) { int x = Math.Min(a.xMin, b.xMin), y = Math.Min(a.yMin, b.yMin); return new Box(x, y, Math.Max(a.xMax, b.xMax) - x, Math.Max(a.yMax, b.yMax) - y); }
    internal static void Start() {
        if (asked) return; asked = true; dir = Path.Combine(Plugin.Data, "images"); var f = Path.Combine(dir, "index.txt"); if (!File.Exists(f)) return; List<Op> cur = null;
        foreach (var l in File.ReadAllLines(f)) { var p = l.Split(' '); if (p[0] == "tex") { tex[l.Substring(4)] = cur = new(); continue; }
            if (p[0] == "quad") { if (!quads.TryGetValue(p[1], out var q)) quads[p[1]] = q = new(); float F(int i) => float.Parse(p[i], CultureInfo.InvariantCulture); q.Add(new Quad { bone = p[2], x0 = F(3), y0 = F(4), x1 = F(5), y1 = F(6), p0 = p[7] == "-" ? null : F(7), p1 = p[8] == "-" ? null : F(8) }); continue; }
            if (cur == null) continue; int I(int i) => int.Parse(p[i]); var o = new Op { k = p[0], x = I(1), y = I(2) }; if (o.k == "png") o.file = p[3]; else { o.w = I(3); o.h = I(4); if (o.k == "fill") o.c = new[] { (byte)I(5), (byte)I(6), (byte)I(7), (byte)I(8) }; else if (o.k == "clean" || o.k == "soft") o.r = I(5); else { o.u = I(5); o.v = I(6); } } cur.Add(o); }
        foreach (var a in tex.Keys.Concat(quads.Keys)) try { wait.Add((a, Addressables.LoadAssetAsync<UnityEngine.Object>(new Il2CppSystem.Object(Il2CppInterop.Runtime.IL2CPP.ManagedStringToIl2Cpp(a))))); } catch (Exception e) { Plugin.L.LogWarning("image " + a + ": " + e.Message); }
    }
    /// <summary>Па адным кроку за кадар, каб мэню не затыкалася.</summary>
    internal static void Poll() {
        for (int i = 0; i < jobs.Count; i++) if (jobs[i].task.IsCompleted) { var j = jobs[i]; jobs.RemoveAt(i); if (j.task.IsFaulted) Plugin.L.LogError("image " + j.name + ": " + j.task.Exception.InnerException); else Write(j); return; }
        if (jobs.Count > 2) return;
        for (int i = 0; i < wait.Count; i++) { var (a, h) = wait[i]; if (!h.IsDone) continue; wait.RemoveAt(i); var o = h.Result; if (o == null) { Plugin.L.LogWarning("image: няма " + a); return; }
            try { if (quads.TryGetValue(a, out var q)) Remap(a, o, q); else { var t = o.TryCast<Texture2D>(); if (t != null) Read(t, tex[a]); } } catch (Exception e) { Plugin.L.LogError("image " + a + ": " + e); } return; }
    }
    static byte[] Raw(Texture2D t) { var r = t.GetRawTextureData(); var b = new byte[r.Length]; Marshal.Copy(IntPtr.Add(r.Pointer, 4 * IntPtr.Size), b, 0, b.Length); return b; }
    static unsafe void Raw(Texture2D t, byte[] b) { fixed (byte* p = b) t.LoadRawTextureData((IntPtr)p, b.Length); t.Apply(false, false); }
    static byte[] Flip(byte[] s, int w, int h) { var d = new byte[s.Length]; for (int y = 0; y < h; y++) Buffer.BlockCopy(s, y * w * 4, d, (h - 1 - y) * w * 4, w * 4); return d; }
    static void Read(Texture2D t, List<Op> ops) {
        foreach (var o in ops) if (o.k == "png" && o.img == null) { var p = new Texture2D(2, 2, TextureFormat.RGBA32, false); if (!ImageConversion.LoadImage(p, File.ReadAllBytes(Path.Combine(dir, o.file)), false)) throw new Exception(o.file); o.w = p.width; o.h = p.height; var b = Raw(p);
                if (p.format == TextureFormat.ARGB32) for (int i = 0; i < b.Length; i += 4) { byte a = b[i]; b[i] = b[i + 1]; b[i + 1] = b[i + 2]; b[i + 2] = b[i + 3]; b[i + 3] = a; } else if (p.format == TextureFormat.RGB24) { var c = new byte[o.w * o.h * 4]; for (int i = 0, q = 0; i < c.Length; i += 4) { c[i] = b[q++]; c[i + 1] = b[q++]; c[i + 2] = b[q++]; c[i + 3] = 255; } b = c; }
                o.img = Flip(b, o.w, o.h); UnityEngine.Object.Destroy(p); }
        // Апэрацыі, якія перакрываюцца, лічым адным кавалкам
        var g = new List<(Box b, List<Op> o)>(); foreach (var o in ops) { var b = o.Area; var l = new List<Op>(); bool again = true; while (again) { again = false; for (int i = 0; i < g.Count; i++) if (g[i].b.Overlaps(b)) { b = Union(g[i].b, b); l.AddRange(g[i].o); g.RemoveAt(i); again = true; break; } } l.Add(o); g.Add((b, l)); }
        int al = 4 << Math.Min(4, t.mipmapCount - 1), W = t.width, H = t.height;
        foreach (var (b, l) in g) {
            l.Sort((p, q) => ops.IndexOf(p) - ops.IndexOf(q)); int x0 = Math.Max(0, b.xMin) / al * al, y1 = Math.Min(H, b.yMax), y0 = Math.Max(0, b.yMin), x1 = Math.Min(W, (b.xMax + al - 1) / al * al), lo = (H - y1) / al * al, hi = Math.Min(H, (H - y0 + al - 1) / al * al); var a = new Box(x0, H - hi, x1 - x0, hi - lo);
            bool lin = !t.isDataSRGB; var rt = RenderTexture.GetTemporary(a.width, a.height, 0, RenderTextureFormat.ARGB32, lin ? RenderTextureReadWrite.Linear : RenderTextureReadWrite.sRGB); var fm = t.filterMode; Graphics.Blit(t, rt, new Vector2((float)a.width / W, (float)a.height / H), new Vector2((float)a.x / W, (float)lo / H));
            var old = RenderTexture.active; RenderTexture.active = rt; var c = new Texture2D(a.width, a.height, TextureFormat.RGBA32, false, lin); c.ReadPixels(new Rect(0, 0, a.width, a.height), 0, 0, false); RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt);
            var j = new Job { t = t, a = a, ops = l, px = Raw(c), name = t.name }; UnityEngine.Object.Destroy(c); j.task = Task.Run(() => { j.px = Flip(j.px, a.width, a.height); foreach (var o in l) Do(o, j.px, a); j.px = Flip(j.px, a.width, a.height); }); jobs.Add(j);
        }
    }
    static void Write(Job j) {
        var t = j.t; if (t == null) return; int w = j.a.width, h = j.a.height; bool lin = !t.isDataSRGB, mip = t.mipmapCount > 1, dxt = t.format == TextureFormat.DXT5 || t.format == TextureFormat.DXT1; var sw = System.Diagnostics.Stopwatch.StartNew();
        var s = new Texture2D(w, h, TextureFormat.RGBA32, false, lin); Raw(s, j.px); j.px = null; var d = new Texture2D(w, h, dxt ? TextureFormat.RGBA32 : t.format, mip, lin);
        var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, lin ? RenderTextureReadWrite.Linear : RenderTextureReadWrite.sRGB); Graphics.Blit(s, rt); var old = RenderTexture.active; RenderTexture.active = rt; d.ReadPixels(new Rect(0, 0, w, h), 0, 0, mip); RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt);
        if (dxt) d.Compress(true); d.Apply(false, false); int lo = t.height - j.a.y - h;
        bool whole = w == t.width && h == t.height; int n = whole ? Math.Min(t.mipmapCount, d.mipmapCount) : Math.Min(5, t.mipmapCount);
        for (int m = 0; m < n; m++) if (whole) Graphics.CopyTexture(d, 0, m, t, 0, m); else Graphics.CopyTexture(d, 0, m, 0, 0, Math.Max(1, w >> m), Math.Max(1, h >> m), t, 0, m, j.a.x >> m, lo >> m);
        UnityEngine.Object.Destroy(s); UnityEngine.Object.Destroy(d); Plugin.L.LogInfo($"image {t.name} {w}x{h} {t.format} {sw.ElapsedMilliseconds} ms");
    }
    // ---- Пікселі: радкі зьверху ўніз, прастакутнік a — кавалак тэкстуры
    static void Do(Op o, byte[] p, Box a) {
        int W = a.width; int At(int x, int y) => ((y - a.y) * W + x - a.x) * 4;
        if (o.k == "fill") for (int y = o.y; y < o.y + o.h; y++) for (int x = o.x, i = At(o.x, y); x < o.x + o.w; x++, i += 4) { p[i] = o.c[0]; p[i + 1] = o.c[1]; p[i + 2] = o.c[2]; p[i + 3] = o.c[3]; }
        else if (o.k == "copy") { var t = new byte[o.w * 4 * o.h]; for (int y = 0; y < o.h; y++) Buffer.BlockCopy(p, At(o.x, o.y + y), t, y * o.w * 4, o.w * 4); for (int y = 0; y < o.h; y++) Buffer.BlockCopy(t, y * o.w * 4, p, At(o.u, o.v + y), o.w * 4); }
        else if (o.k == "png") Parallel.For(0, o.h, y => { for (int x = 0, i = At(o.x, o.y + y), q = y * o.w * 4; x < o.w; x++, i += 4, q += 4) { int sa = o.img[q + 3]; if (sa == 0) continue; float s = sa / 255f, d = p[i + 3] / 255f * (1 - s), f = s + d; for (int c = 0; c < 3; c++) p[i + c] = (byte)Math.Round((o.img[q + c] * s + p[i + c] * d) / f); p[i + 3] = (byte)Math.Round(f * 255); } });
        else if (o.k == "soft") Soft(o, p, At);
        else Clean(o, p, a);
    }
    /// <summary>Залівае прастакутнік паўпразрыстай смугой, працягваючы тое, што на ягоных краях; r — найбольшая непразрыстасьць краю.</summary>
    static void Soft(Op o, byte[] p, Func<int, int, int> at) {
        float[] Edge(int n, Func<int, int> f) { // перадпамножаныя колеры краю, згладжаныя ўздоўж яго
            var e = new float[n * 4]; for (int i = 0; i < n; i++) { int q = f(i); float al = Math.Min(p[q + 3], o.r) / 255f; for (int c = 0; c < 3; c++) e[i * 4 + c] = p[q + c] * al; e[i * 4 + 3] = al; }
            var z = new float[n * 4]; for (int c = 0; c < 4; c++) { float sum = 0; int cnt = 0; const int R = 24; for (int i = -R; i < n; i++) { if (i + R < n) { sum += e[(i + R) * 4 + c]; cnt++; } if (i - R - 1 >= 0) { sum -= e[(i - R - 1) * 4 + c]; cnt--; } if (i >= 0) z[i * 4 + c] = sum / cnt; } } return z; }
        var t = Edge(o.w, i => at(o.x + i, o.y - 1)); var b = Edge(o.w, i => at(o.x + i, o.y + o.h)); var l = Edge(o.h, i => at(o.x - 1, o.y + i)); var r = Edge(o.h, i => at(o.x + o.w, o.y + i));
        Parallel.For(0, o.h, y => { for (int x = 0; x < o.w; x++) { float a1 = 1f / ((y + 1f) * (y + 1f)), a2 = 1f / ((o.h - y) * (float)(o.h - y)), a3 = 1f / ((x + 1f) * (x + 1f)), a4 = 1f / ((o.w - x) * (float)(o.w - x)), n = a1 + a2 + a3 + a4; float V(int c) => (t[x * 4 + c] * a1 + b[x * 4 + c] * a2 + l[y * 4 + c] * a3 + r[y * 4 + c] * a4) / n;
            float al = V(3); int q = at(o.x + x, o.y + y); for (int c = 0; c < 3; c++) p[q + c] = al < .002f ? (byte)0 : (byte)Math.Min(255, Math.Round(V(c) / al)); p[q + 3] = (byte)Math.Round(al * 255); } });
    }
    /// <summary>Сьцірае цёмны тэкст з плямістага фону: маска = марфалягічнае замыканьне мінус арыгінал, дзіры запаўняе сярэднім па суседзях.</summary>
    static void Clean(Op o, byte[] p, Box a) {
        int m = 2 * o.r, x0 = Math.Max(a.x, o.x - m), y0 = Math.Max(a.y, o.y - m), x1 = Math.Min(a.xMax, o.x + o.w + m), y1 = Math.Min(a.yMax, o.y + o.h + m), w = x1 - x0, h = y1 - y0; var s = new float[3][]; var q = new float[w * h];
        for (int c = 0; c < 3; c++) { s[c] = new float[w * h]; for (int y = 0; y < h; y++) for (int x = 0, i = ((y + y0 - a.y) * a.width + x0 - a.x) * 4 + c; x < w; x++, i += 4) s[c][y * w + x] = p[i]; var z = Ext(Ext(s[c], w, h, o.r, 1), w, h, o.r, -1); for (int i = 0; i < z.Length; i++) if (z[i] - s[c][i] > 58) q[i] = 1; }
        q = Ext(q, w, h, 7, 1); var g = q.Select(v => 1 - v).ToArray(); var g1 = Blur(g, w, h, o.r); var g2 = Blur(g, w, h, 4 * o.r); var k = Blur(q, w, h, 2);
        for (int c = 0; c < 3; c++) { var v = new float[w * h]; for (int i = 0; i < v.Length; i++) v[i] = s[c][i] * g[i]; var f1 = Blur(v, w, h, o.r); var f2 = Blur(v, w, h, 4 * o.r);
            for (int y = o.y; y < o.y + o.h; y++) for (int x = o.x; x < o.x + o.w; x++) { int i = (y - y0) * w + x - x0; float f = (f1[i] + .02f * f2[i]) / Math.Max(g1[i] + .02f * g2[i], 1e-5f); p[((y - a.y) * a.width + x - a.x) * 4 + c] = (byte)Math.Clamp(s[c][i] * (1 - k[i]) + f * k[i], 0, 255); } }
    }
    static float[] Lines(float[] s, int w, int h, Action<float[], float[], int> f) { var t = new float[s.Length]; Parallel.For(0, h, y => { var a = new float[w]; var b = new float[w]; Array.Copy(s, y * w, a, 0, w); f(a, b, w); Array.Copy(b, 0, t, y * w, w); }); var d = new float[s.Length]; Parallel.For(0, w, x => { var a = new float[h]; var b = new float[h]; for (int y = 0; y < h; y++) a[y] = t[y * w + x]; f(a, b, h); for (int y = 0; y < h; y++) d[y * w + x] = b[y]; }); return d; }
    static float[] Ext(float[] s, int w, int h, int r, int sg) => Lines(s, w, h, (a, b, n) => { var q = new int[n]; int hd = 0, tl = 0; for (int i = 0; i < n + r; i++) { if (i < n) { while (tl > hd && a[q[tl - 1]] * sg <= a[i] * sg) tl--; q[tl++] = i; } int o = i - r; if (o < 0) continue; while (q[hd] < o - r) hd++; b[o] = a[q[hd]]; } });
    static float[] Blur(float[] s, int w, int h, int r) => Lines(s, w, h, (a, b, n) => { double t = a[0] * r; for (int i = 0; i <= r; i++) t += a[Math.Min(i, n - 1)]; for (int i = 0; i < n; i++) { b[i] = (float)(t / (2 * r + 1)); t += a[Math.Min(i + r + 1, n - 1)] - a[Math.Max(i - r, 0)]; } });
    // ---- Сеткі: «MISSION COMPLETE» і «FEVER» у першай частцы складзеныя з асобных літар
    static void Remap(string a, UnityEngine.Object o, List<Quad> qs) {
        int n = 0; void Set(string bone, ModelDefinition.VerticesData v) { foreach (var q in qs) if (q.bone == bone) { var u = v.m_uvs; if (u == null || u.Length == 0) return; float a0 = 9, a1 = -9, b0 = 9, b1 = -9; for (int i = 0; i < u.Length; i++) { var z = u[i]; a0 = Math.Min(a0, z.x); a1 = Math.Max(a1, z.x); b0 = Math.Min(b0, z.y); b1 = Math.Max(b1, z.y); }
                    for (int i = 0; i < u.Length; i++) { var z = u[i]; u[i] = new Vector2(z.x - a0 < a1 - z.x ? q.x0 : q.x1, z.y - b0 < b1 - z.y ? q.y0 : q.y1); }
                    if (q.p0 != null) { var p = v.m_positions; a0 = 1e9f; a1 = -1e9f; for (int i = 0; i < p.Length; i++) { a0 = Math.Min(a0, p[i].x); a1 = Math.Max(a1, p[i].x); } for (int i = 0; i < p.Length; i++) { var z = p[i]; z.x = z.x - a0 < a1 - z.x ? q.p0.Value : q.p1.Value; p[i] = z; } } n++; } }
        var gx = o.TryCast<GxpAsset>(); if (gx != null) { foreach (var b in gx.data.bones) foreach (var m in b.meshes) foreach (var v in m.vertex_subset) Set(b.name, v); }
        else { var d = o.Cast<GmoAsset>().data; foreach (var b in d.m_bones) foreach (var pi in b.m_draw_parts) { int i = pi & 0xfff; if (i >= d.m_parts.Length) continue; foreach (var m in d.m_parts[i].m_meshes) foreach (var v in m.m_vertex_subset) { Set(b.m_name, v); if (qs.Exists(q => q.bone == b.m_name)) rawN += Raw(d.m_parts[i], v); } } }
        Plugin.L.LogInfo($"quads {a.Substring(a.LastIndexOf('/') + 1)}: {n}/{qs.Count}, сырых {rawN}");
    }
    static int rawN;
    /// <summary>GMO трымае яшчэ і сырую копію вяршыняў (загаловак 32 байты, далей x y z колер u v), і малюе менавіта зь яе.</summary>
    static int Raw(Gmo.SceGmoPart part, ModelDefinition.VerticesData v) {
        var arr = part.m_arrays; if (arr == null || arr.Length == 0) return 0; var b = arr[0].Array; var p = v.m_positions; var u = v.m_uvs; int n = p.Length; if (b == null || b.Length < 32 + 24 * n) return 0;
        void F(int at, float f) { var x = BitConverter.GetBytes(f); for (int k = 0; k < 4; k++) b[at + k] = x[k]; }
        for (int i = 0; i < n; i++) { F(32 + 24 * i, p[i].x); F(48 + 24 * i, u[i].x); F(52 + 24 * i, u[i].y); } return 1;
    }
}
