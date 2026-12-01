using UnityEditor;
using UnityEngine;

namespace Wizzard.Editor
{
    public sealed class BellwakeImport : AssetPostprocessor
    {
        public override uint GetVersion() => 6;
        void OnPostprocessModel(GameObject model)
        {
            if (!IsBellwakeModel()) return;
            var meshes = model.GetComponentsInChildren<MeshFilter>(true);
            if (!assetPath.Contains("/Field/") && !System.Array.Exists(meshes, mesh => mesh.name=="Terrain")) return;
            foreach (var mesh in meshes)
            {
                if (!BellwakeCampaign.IsCollisionSurface(mesh.name)) continue;
                if (!mesh.TryGetComponent<MeshCollider>(out var surface))
                    surface=mesh.gameObject.AddComponent<MeshCollider>();
                surface.sharedMesh=mesh.sharedMesh;
                mesh.gameObject.layer=MeadowWorld.GroundLayer;
            }
        }
        bool IsBellwakeModel()
        {
            return assetPath.StartsWith("Assets/Resources/Bellwake/Rooms/") ||
                assetPath.StartsWith("Assets/Resources/Bellwake/Wayfarer/") ||
                assetPath.StartsWith("Assets/Resources/Bellwake/Field/");
        }
        void OnPreprocessModel()
        {
            if (!IsBellwakeModel())
                return;
            var model = (ModelImporter)assetImporter;
            model.importAnimation = false;
            model.animationType = ModelImporterAnimationType.None;
            model.importCameras = false;
            model.importLights = false;
            model.preserveHierarchy = true;
            model.importNormals = ModelImporterNormals.Import;
            model.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            model.materialName = ModelImporterMaterialName.BasedOnMaterialName;
            model.materialLocation = ModelImporterMaterialLocation.InPrefab;
            model.isReadable = true; // MeshCollider cooking also works on mirrored FBX transforms.
        }
        void OnPreprocessTexture()
        {
            if (assetPath.StartsWith("Assets/Resources/Bellwake/Skies/"))
            {
                var sky = (TextureImporter)assetImporter;
                sky.textureShape = TextureImporterShape.TextureCube;
                sky.generateCubemap = TextureImporterGenerateCubemap.Cylindrical;
                sky.mipmapEnabled = false;
                sky.filterMode = FilterMode.Bilinear;
                return;
            }
            if (assetPath == "Assets/Resources/Bellwake/Pack/CasePaint.png")
            {
                var bark=(TextureImporter)assetImporter;
                bark.wrapMode=TextureWrapMode.Clamp;
                bark.filterMode=FilterMode.Point;
                bark.mipmapEnabled=true;
                bark.maxTextureSize=256;
                bark.textureCompression=TextureImporterCompression.Uncompressed;
                return;
            }
            if (assetPath.StartsWith("Assets/Resources/Bellwake/Pilgrimage/Art/"))
            {
                var atlas=(TextureImporter)assetImporter;
                atlas.npotScale=TextureImporterNPOTScale.None;
                atlas.wrapMode=TextureWrapMode.Clamp;
                atlas.mipmapEnabled=true;
                atlas.filterMode=FilterMode.Trilinear;
                atlas.maxTextureSize=1024;
                return;
            }
            if (assetPath.StartsWith("Assets/Resources/Bellwake/Houses/"))
            {
                var atlas = (TextureImporter)assetImporter;
                atlas.wrapMode = TextureWrapMode.Clamp;
                atlas.mipmapEnabled = true;
                atlas.filterMode = FilterMode.Trilinear;
                atlas.maxTextureSize = 2048;
                return;
            }
            if (assetPath.StartsWith("Assets/Resources/Bellwake/Letters/"))
            {
                var page = (TextureImporter)assetImporter;
                page.npotScale = TextureImporterNPOTScale.None;
                page.wrapMode = TextureWrapMode.Clamp;
                page.filterMode = assetPath.EndsWith("/BellrootDawn.png") ? FilterMode.Point : FilterMode.Bilinear;
                return;
            }
            if (!assetPath.StartsWith("Assets/Resources/Bellwake/Textures/"))
                return;
            var tile = (TextureImporter)assetImporter;
            if (assetPath.EndsWith("/ProvisionStamps.png") || assetPath.EndsWith("/PocketGlyphs.png") || assetPath.EndsWith("/Letterpress.png"))
            {
                tile.npotScale=TextureImporterNPOTScale.None;
                tile.filterMode=FilterMode.Point;
                tile.wrapMode=TextureWrapMode.Clamp;
                tile.mipmapEnabled=false;
                tile.alphaIsTransparency=true;
                tile.textureCompression=TextureImporterCompression.Uncompressed;
                return;
            }
            if (assetPath.EndsWith("Survey.png") || assetPath.EndsWith("Signs.png") || assetPath.EndsWith("/MarketNotices.png"))
                tile.npotScale = TextureImporterNPOTScale.None;
            if (assetPath.EndsWith("/RoadSorrel.png") || assetPath.EndsWith("/BanksidePlants.png"))
            {
                tile.alphaIsTransparency = true;
                tile.mipMapsPreserveCoverage = true;
                tile.alphaTestReferenceValue = .45f;
            }
            if (assetPath.EndsWith("/GroundBrush.png"))
            {
                tile.sRGBTexture = false;
                tile.alphaIsTransparency = false;
                tile.alphaSource = TextureImporterAlphaSource.FromInput;
            }
            tile.mipmapEnabled = true;
            tile.wrapMode = TextureWrapMode.Repeat;
            bool districtGround = assetPath.EndsWith("Ground.png", System.StringComparison.Ordinal);
            // Paths and the high-contrast detail sheets show their mip boundaries as a player backs away.
            // Close-ups still use the three-texel filter in the world shader.
            bool blendMips = districtGround || assetPath.EndsWith("/GroundBrush.png") ||
                assetPath.EndsWith("/HouseEdges.png") || assetPath.EndsWith("/RimeFir.png") ||
                assetPath.EndsWith("/ResidentCloth.png") || assetPath.EndsWith("/YardGoods.png") ||
                assetPath.EndsWith("/BellrunnerCloth.png") || assetPath.EndsWith("/RiverFauna.png");
            tile.filterMode = blendMips ? FilterMode.Trilinear : FilterMode.Bilinear;
            tile.anisoLevel = 2;
            tile.textureCompression = TextureImporterCompression.Uncompressed;
            if (districtGround)
            {
                // Preserve the district painters' canvas sizes, including the 672- and 768-pixel maps.
                tile.npotScale = TextureImporterNPOTScale.None;
                var android = tile.GetPlatformTextureSettings("Android");
                if (!android.overridden)
                {
                    android.name = "Android";
                    android.overridden = true;
                    android.format = TextureImporterFormat.ASTC_4x4;
                    android.textureCompression = TextureImporterCompression.Compressed;
                    android.compressionQuality = (int)TextureCompressionQuality.Normal;
                    tile.SetPlatformTextureSettings(android);
                }
            }
        }
    }
}
