// Simple binary diff: "copy from the original" + "insert these bytes", with gzip.
// Compatible with C# 5 (Windows PowerShell 5.1 compiles this file on the fly).
using System;
using System.IO;
using System.IO.Compression;

public static class Delta
{
    const int B = 16;
    const uint P = 16777619;

    static uint Hash(byte[] a, int i)
    {
        uint h = 0;
        for (int k = 0; k < B; k++) h = h * P + a[i + k];
        return h;
    }

    public static void Create(string oldPath, string newPath, string deltaPath)
    {
        byte[] o = File.ReadAllBytes(oldPath), n = File.ReadAllBytes(newPath);
        int bits = 23, mask = (1 << bits) - 1;
        int[] table = new int[1 << bits];
        for (int i = 0; i + B <= o.Length; i += 8)
        {
            uint h = Hash(o, i); h ^= h >> 15;
            if (table[h & mask] == 0) table[h & mask] = i + 1;
        }
        uint top = 1;
        for (int k = 0; k < B - 1; k++) top *= P;
        using (FileStream fs = File.Create(deltaPath))
        using (GZipStream gz = new GZipStream(fs, CompressionMode.Compress))
        using (BinaryWriter w = new BinaryWriter(gz))
        {
            int pos = 0, lit = 0, next = 0;
            uint h = n.Length >= B ? Hash(n, 0) : 0;
            while (pos + B <= n.Length)
            {
                int bestLen = 0, bestOff = 0, back = 0;
                uint hh = h ^ (h >> 15);
                int cand = table[hh & mask] - 1;
                for (int t = 0; t < 2; t++)
                {
                    int c = t == 0 ? next + (pos - lit) : cand; // first try to continue where the last copy ended
                    if (c < 0 || c >= o.Length) continue;
                    int l = 0;
                    while (pos + l < n.Length && c + l < o.Length && n[pos + l] == o[c + l]) l++;
                    if (l >= B && l > bestLen) { bestLen = l; bestOff = c; }
                }
                if (bestLen >= B)
                {
                    while (pos - back > lit && bestOff - back > 0 && n[pos - back - 1] == o[bestOff - back - 1]) back++;
                    w.Write(pos - back - lit);
                    w.Write(n, lit, pos - back - lit);
                    w.Write(bestOff - back);
                    w.Write(bestLen + back);
                    pos += bestLen; lit = pos; next = bestOff + bestLen;
                    if (pos + B <= n.Length) h = Hash(n, pos);
                }
                else
                {
                    if (pos + B < n.Length) h = (h - n[pos] * top) * P + n[pos + B];
                    pos++;
                }
            }
            w.Write(n.Length - lit);
            w.Write(n, lit, n.Length - lit);
            w.Write(0);
            w.Write(-1); // end
        }
    }

    public static void Apply(string oldPath, string deltaPath, string outPath)
    {
        byte[] o = File.ReadAllBytes(oldPath);
        using (FileStream fs = File.OpenRead(deltaPath))
        using (GZipStream gz = new GZipStream(fs, CompressionMode.Decompress))
        using (BinaryReader r = new BinaryReader(gz))
        using (FileStream f = File.Create(outPath))
        {
            while (true)
            {
                int l = r.ReadInt32();
                byte[] b = r.ReadBytes(l);
                if (b.Length != l) throw new InvalidDataException("patch incompleto");
                f.Write(b, 0, l);
                int off = r.ReadInt32(), len = r.ReadInt32();
                if (len < 0) return;
                f.Write(o, off, len);
            }
        }
    }
}
