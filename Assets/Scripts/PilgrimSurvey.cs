using UnityEngine;
using Object = UnityEngine.Object;

namespace Wizzard
{
// The notebook remembers routes actually taken. Neighbouring doors appear as pencil dots until visited.
internal sealed class PilgrimSurvey
{
    const int Width = 256, Height = 176;
    Texture2D map;
    Color32[] pixels;
    static readonly Color32 ink = new Color32(79, 66, 48, 255), faint = new Color32(139, 119, 82, 255),
                            deep = new Color32(58, 104, 94, 255), red = new Color32(152, 63, 48, 255),
                            gold = new Color32(218, 172, 78, 255);

    void Fill(int x, int y, int w, int h, Color32 color)
    {
        for (int j = Mathf.Max(0, y); j < Mathf.Min(Height, y + h); j++)
            for (int i = Mathf.Max(0, x); i < Mathf.Min(Width, x + w); i++)
                pixels[j * Width + i] = color;
    }

    void Paper()
    {
        if (pixels == null)
            pixels = new Color32[Width * Height];
        if (!map)
            map = new Texture2D(Width, Height, TextureFormat.RGB24, false) { name = "Pilgrim's working survey",
                                                                             filterMode = FilterMode.Point,
                                                                             wrapMode = TextureWrapMode.Clamp };
        for (int i = 0; i < pixels.Length; i++)
        {
            int x = i % Width, y = i / Width;
            uint noise = unchecked((uint)((x * 73856093) ^ (y * 19349663)));
            int grain = (int)(noise % 10) - 5;
            pixels[i] = new Color32((byte)(205 + grain), (byte)(185 + grain), (byte)(141 + grain), 255);
        }
        Fill(3, 3, Width - 6, 1, ink);
        Fill(3, Height - 4, Width - 6, 1, ink);
        Fill(3, 3, 1, Height - 6, ink);
        Fill(Width - 4, 3, 1, Height - 6, ink);
        // The north arrow points to the small end of the district's Z axis.
        Fill(12, Height - 26, 2, 15, ink);
        for (int i = 0; i < 5; i++)
            Fill(8 + i, Height - 16 + i, 10 - 2 * i, 1, deep);
    }
    Texture2D Finish()
    {
        map.SetPixels32(pixels);
        map.Apply(false, false);
        return map;
    }
    public Texture2D Draw(PilgrimDungeon site, PilgrimCheckpoint save)
    {
        Paper();
        int left = int.MaxValue, right = int.MinValue, top = int.MaxValue, bottom = int.MinValue;
        foreach (var r in site.rooms)
        {
            left = Mathf.Min(left, r.x);
            right = Mathf.Max(right, r.x);
            top = Mathf.Min(top, r.z);
            bottom = Mathf.Max(bottom, r.z);
        }
        int cell = Mathf.Min(25, (Width - 44) / Mathf.Max(1, right - left), (Height - 28) / Mathf.Max(1, bottom - top));
        int x0 = (Width - cell * (right - left)) / 2, y0 = (Height + cell * (bottom - top)) / 2;
        Vector2Int Pin(PilgrimRoom r) => new Vector2Int(x0 + cell * (r.x - left), y0 - cell * (r.z - top));
        int box = Mathf.Max(3, cell / 4);
        for (int i = 0; i < site.rooms.Length; i++)
        {
            if (!save.visited[i])
                continue;
            var r = site.rooms[i];
            var a = Pin(r);
            for (int n = 0; n < 4; n++)
            {
                int j = r.links[n];
                if (j < 0 || (save.visited[j] && i > j))
                    continue;
                var b = Pin(site.rooms[j]);
                var step = new Vector2Int((b.x - a.x) / cell, (b.y - a.y) / cell);
                bool locked = save.Door(site, r, n) != PilgrimLock.Open;
                for (int k = 0; k <= (save.visited[j] ? cell : cell / 2); k++)
                    if (save.visited[j] || k % 4 < 2)
                        Fill(a.x + k * step.x, a.y + k * step.y, 2, 2, locked ? red : faint);
                if (locked)
                    Fill(a.x + step.x * cell / 2 - 1, a.y + step.y * cell / 2 - 1, 3, 3, red);
            }
        }
        for (int i = 0; i < site.rooms.Length; i++)
        {
            if (!save.visited[i])
                continue;
            var r = site.rooms[i];
            var c = Pin(r);
            Fill(c.x - box, c.y - box, 2 * box + 1, 2 * box + 1, ink);
            Color32 colour = i == save.room ? gold : deep;
            Fill(c.x - box + 1, c.y - box + 1, 2 * box - 1, 2 * box - 1, colour);
            if (i == save.room)
            {
                Fill(c.x - 2, c.y - 1, 5, 3, red);
                Fill(c.x - 1, c.y - 2, 3, 5, red);
            }
        }
        return Finish();
    }
    static readonly string[] Digits = { "010110010010111", "111001111100111", "111001111001111",
                                        "101101111001001", "111100111001111", "111100111101111" };

    public Texture2D Field(PilgrimDungeon site, PilgrimCheckpoint save, Vector3 feet)
    {
        Paper();
        var field = site.rooms[save.room].road ? site.relief : site.field;
        float minX = field.south[0], maxX = minX, minZ = field.south[2], maxZ = minZ;
        void Include(float[] p)
        {
            minX = Mathf.Min(minX, p[0]);
            maxX = Mathf.Max(maxX, p[0]);
            minZ = Mathf.Min(minZ, p[2]);
            maxZ = Mathf.Max(maxZ, p[2]);
        }
        Include(field.north);
        foreach (var s in field.sites)
            Include(s.point);
        float scale = Mathf.Min((Width - 44) / Mathf.Max(1, maxX - minX), (Height - 32) / Mathf.Max(1, maxZ - minZ));
        Vector2Int XY(float x, float z) =>
            new Vector2Int(Mathf.RoundToInt(Width / 2f + (x - (minX + maxX) / 2) * scale),
                           Mathf.RoundToInt(Height / 2f - (z - (minZ + maxZ) / 2) * scale));
        Vector2Int Pin(float[] p) => XY(p[0], p[2]);
        var previous = Pin(field.south);
        for (int i = 0; field.route != null && i < save.surveyStep; i++)
        {
            var next = Pin(field.sites[field.route[i]].point);
            int length = Mathf.Max(Mathf.Abs(next.x - previous.x), Mathf.Abs(next.y - previous.y), 1);
            for (int j = 0; j <= length; j += 3)
            {
                Vector2 pt = Vector2.Lerp(previous, next, j / (float)length);
                Fill(Mathf.RoundToInt(pt.x), Mathf.RoundToInt(pt.y), 2, 2, faint);
            }
            previous = next;
        }
        for (int i = 0; i < field.sites.Length; i++)
        {
            var point = Pin(field.sites[i].point);
            if (!string.IsNullOrEmpty(field.sites[i].record))
            {
                Fill(point.x - 2, point.y - 3, 5, 7, (save.waysides & save.WaysideBit(i)) != 0 ? gold : faint);
                continue;
            }
            Fill(point.x - 5, point.y - 7, 11, 15, deep);
            for (int j = 0; j < 15; j++)
                if (Digits[i][j] == '1')
                    Fill(point.x - 3 + 2 * (j % 3), point.y + 4 - 2 * (j / 3), 2, 2, gold);
        }
        foreach (var gate in new[] { field.north, field.south })
        {
            var p = Pin(gate);
            Fill(p.x - 4, p.y - 6, 2, 12, ink);
            Fill(p.x + 3, p.y - 6, 2, 12, ink);
            Fill(p.x - 4, p.y + 4, 9, 2, ink);
        }
        var eye = XY(feet.x, -feet.z);
        Fill(eye.x - 3, eye.y - 1, 7, 3, red);
        Fill(eye.x - 1, eye.y - 3, 3, 7, red);
        return Finish();
    }
    public void Dispose()
    {
        if (map)
            Object.Destroy(map);
    }
}
}
