using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Wizzard
{
// Each atlas uses one mesh and draw call. A move on the floor board updates only its UVs.
internal sealed class PilgrimPictures
{
    readonly Mesh mesh;
    Mesh frame;
    readonly Material material;
    readonly GameObject panel;
    readonly int columns, count;
    int rows;
    readonly Vector2[] uv;
    public static Vector3 Plate(int i) => new Vector3((i % 3 - 1) * 2.6f, .12f, -(i / 3) * 2.6f);

    public PilgrimPictures(Transform parent, bool floor, Material wood)
    {
        columns = floor ? 4 : 8;
        rows = 4;
        count = floor ? 9 : 1;
        string file = floor ? "BoardPrints" : "RelicPrints";
        material = new Material(Shader.Find(floor ? "Wizzard/HousePaint" : "Wizzard/BellwakeLettering"));
        if (!floor)
            material.SetFloat("_FullColor", 1);
        material.mainTexture = Resources.Load<Texture2D>(PilgrimChamber.Root + "Art/" + file);
        if (!material.mainTexture)
            throw new System.InvalidOperationException("Missing pilgrimage artwork " + file);
        panel = new GameObject(floor ? "Inlaid floor puzzle" : "Framed relic print");
        panel.transform.SetParent(parent, false);
        panel.SetActive(false);
        var vertices = new List<Vector3>();
        var colors = new List<Color32>();
        var triangles = new List<int>();
        uv = new Vector2[count * 4];
        for (int i = 0; i < count; i++)
        {
            Vector3 centre = floor ? Plate(i) : new Vector3(0, 1.88f, 4.7f);
            Vector3 across = Vector3.right * (floor ? .90f : .77f);
            Vector3 up = floor ? Vector3.forward * .90f : Vector3.up * .77f;
            vertices.Add(centre - across - up);
            vertices.Add(centre + across - up);
            vertices.Add(centre - across + up);
            vertices.Add(centre + across + up);
            for (int j = 0; j < 4; j++)
                colors.Add(new Color32(255, 255, 255, 255));
            int v = 4 * i;
            triangles.AddRange(new[] { v, v + 2, v + 1, v + 1, v + 2, v + 3 });
        }
        mesh = new Mesh { name = file };
        mesh.SetVertices(vertices);
        mesh.SetColors(colors);
        mesh.SetTriangles(triangles, 0);
        mesh.RecalculateBounds();
        panel.AddComponent<MeshFilter>().sharedMesh = mesh;
        panel.AddComponent<MeshRenderer>().sharedMaterial = material;
        if (!floor)
            Mount(wood);
    }

    void Mount(Material wood)
    {
        var mount = new GameObject("Oak surround and upright");
        mount.transform.SetParent(panel.transform, false);
        var verts = new List<Vector3>();
        var faces = new List<int>();
        var coords = new List<Vector2>();
        var colors = new List<Color32>();
        void Timber(float x, float y, float z, float w, float h, int tile)
        {
            int i = verts.Count;
            verts.Add(new Vector3(x - w, y - h, z));
            verts.Add(new Vector3(x + w, y - h, z));
            verts.Add(new Vector3(x - w, y + h, z));
            verts.Add(new Vector3(x + w, y + h, z));
            float u = tile % 8 / 16f, v = 1 - (tile / 8 + 1) / 16f;
            coords.Add(new Vector2(u + .00245f, v + .00245f));
            coords.Add(new Vector2(u + .06005f, v + .00245f));
            coords.Add(new Vector2(u + .00245f, v + .06005f));
            coords.Add(new Vector2(u + .06005f, v + .06005f));
            for (int k = 0; k < 4; k++)
                colors.Add(new Color32(235, 229, 209, 255));
            faces.AddRange(new[] { i, i + 2, i + 1, i + 1, i + 2, i + 3 });
        }
        Timber(0, .85f, 4.84f, .095f, .85f, 4);
        Timber(0, 1.88f, 4.78f, .86f, .86f, 7);
        Timber(0, 1.88f, 4.74f, .77f, .77f, 3);
        frame = new Mesh { name = "Relic stand" };
        frame.SetVertices(verts);
        frame.SetColors(colors);
        frame.SetUVs(0, coords);
        frame.SetTriangles(faces, 0);
        frame.RecalculateBounds();
        mount.AddComponent<MeshFilter>().sharedMesh = frame;
        mount.AddComponent<MeshRenderer>().sharedMaterial = wood;
    }

    void Cell(int i, int cell)
    {
        const float edge = .018f;
        float left = (cell % columns + edge) / columns, right = (cell % columns + 1 - edge) / columns;
        float top = 1 - (cell / columns + edge) / rows, bottom = 1 - (cell / columns + 1 - edge) / rows;
        uv[i * 4] = new Vector2(left, bottom);
        uv[i * 4 + 1] = new Vector2(right, bottom);
        uv[i * 4 + 2] = new Vector2(left, top);
        uv[i * 4 + 3] = new Vector2(right, top);
    }
    public void Print(int cell, Vector3 position, string sheet = "RelicPrints", int sheetRows = 4)
    {
        if (!material.mainTexture || material.mainTexture.name != sheet)
        {
            var atlas = Resources.Load<Texture2D>(PilgrimChamber.Root + "Art/" + sheet);
            if (!atlas)
                throw new System.InvalidOperationException("Missing pilgrimage artwork " + sheet);
            material.mainTexture = atlas;
        }
        panel.transform.localPosition = position;
        rows = sheetRows;
        Cell(0, cell);
        mesh.uv = uv;
        panel.SetActive(true);
    }
    public void Board(string tiles)
    {
        for (int i = 0; i < count; i++)
            Cell(i, "0123456789ABCDEF".IndexOf(tiles[i]));
        mesh.uv = uv;
        panel.SetActive(true);
    }
    public void Hide() => panel.SetActive(false);
    public void Dispose()
    {
        Object.Destroy(material);
        Object.Destroy(mesh);
        if (frame)
            Object.Destroy(frame);
        Object.Destroy(panel);
    }
}
}
