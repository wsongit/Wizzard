using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Wizzard
{
// The Blender exporter uses the browser game's right-handed room coordinates.
[Serializable]
internal class BellwakeRoomGeometry
{
    public float[] pos;
    public int[] indices;

    internal Mesh Mesh(string name)
    {
        int count = pos.Length / 3;
        var vertices = new Vector3[count];
        for (int i = 0; i < count; i++)
            vertices[i] = new Vector3(pos[i * 3], pos[i * 3 + 1], -pos[i * 3 + 2]);
        var triangles = new int[indices.Length];
        for (int i = 0; i < indices.Length; i += 3)
        {
            triangles[i] = indices[i];
            triangles[i + 1] = indices[i + 2];
            triangles[i + 2] = indices[i + 1];
        }
        var mesh = new Mesh { name = name };
        if (vertices.Length > 65535)
            mesh.indexFormat = IndexFormat.UInt32;
        mesh.vertices = vertices;
        mesh.triangles = triangles;
        mesh.RecalculateBounds();
        return mesh;
    }
}

[Serializable]
internal sealed class BellwakeRoomMesh : BellwakeRoomGeometry
{
    public string name;
    public float[] uv, light;
    public BellwakeRoomGeometry collision;

    internal Mesh PaintedMesh(string name)
    {
        Mesh mesh = Mesh(name);
        var coords = new Vector2[light.Length];
        var colors = new Color32[light.Length];
        for (int i = 0; i < light.Length; i++)
        {
            coords[i] = new Vector2(uv[2 * i], uv[2 * i + 1]);
            byte brightness = (byte)Mathf.RoundToInt(Mathf.Clamp01(light[i]) * 255);
            colors[i] = new Color32(brightness, brightness, brightness, 255);
        }
        mesh.uv = coords;
        mesh.colors32 = colors;
        return mesh;
    }
}
}
