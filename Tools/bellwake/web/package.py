"""Bundle the downloadable Windows/macOS/Linux desktop browser game into one offline HTML file."""

import base64, gzip, json, os, subprocess, sys, hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from shared_paints import SHARED_PAINTS, externalize

folder = Path(__file__).resolve().parent
root = folder.parents[2]
assets = Path(os.environ.get("WIZZARD_WEB_ART", folder.parent / ".web-assets"))
story = json.loads((assets / "story.json").read_text())


out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
streamed = "--streamed" in sys.argv


def asset(path, payload=None, *, compress=False):
    if payload is None:
        payload = path.read_bytes()
    packed = compress or path.suffix in (".glb", ".bvh")
    if packed:
        payload = gzip.compress(payload, compresslevel=6, mtime=0)
    if streamed:
        digest = hashlib.sha256(payload).hexdigest()[:12]
        suffix = path.suffix + (".gz" if packed else "")
        relative = Path("assets") / (path.stem + "-" + digest + suffix)
        (out.parent / relative).parent.mkdir(exist_ok=True)
        (out.parent / relative).write_bytes(payload)
        return relative.as_posix()
    if path.suffix in (".glb", ".bvh"):
        return "~85:" + base64.b85encode(payload).replace(b"<", b":").decode("ascii")
    return base64.b64encode(payload).decode("ascii")


paint_dir = root / "Assets/Resources/Bellwake/Textures"
paintings = {name: (paint_dir / (name + ".png")).read_bytes() for name in SHARED_PAINTS}


def render_model(key):
    name = key + ".glb"
    stripped = assets / "render" / name
    source = stripped if stripped.is_file() else assets / name
    return asset(source, externalize(source.read_bytes(), paintings))


regions = json.loads((root / "Assets/Resources/Bellwake/Passages.json").read_text())[
    "regions"
]
works = json.loads((root / "Assets/Resources/Bellwake/Underworks.json").read_text())
rooms = (
    ["Highroad"] + story["rooms"]
    + [region["key"] for region in regions]
    + [r["key"] for r in works["rooms"]]
)
subprocess.run(
    [
        "node",
        str(folder / "bake_collision.mjs"),
        *[str(assets / (key + ".glb")) for key in rooms],
    ],
    check=True,
)

house_dir = root / "Assets/Resources/Bellwake/Houses"
addresses = json.loads((house_dir / "Addresses.json").read_text())
layouts = sorted({d["layout"] for area in addresses["districts"] for d in area["doors"]})
pilgrimage_dir = root / "Assets/Resources/Bellwake/Pilgrimage"
pilgrimage = json.loads((pilgrimage_dir / "Journey.json").read_text())
room_art = {r["art"] for dungeon in pilgrimage["dungeons"] for r in dungeon["rooms"]}
with TemporaryDirectory(prefix="bellwake-collision-") as baked:
    subprocess.run(
        ["node", str(folder / "bake_collision.mjs"), "--output-dir", baked,
         *[str(pilgrimage_dir / "Art" / (k + ".json")) for k in sorted(room_art)]],
        check=True,
    )
    pilgrim_collision = {k: asset(Path(baked) / (k + ".bvh")) for k in sorted(room_art)}

def pilgrim_mesh(path):
    return asset(path, compress=True)

watch = json.loads((root / "Assets/Resources/Bellwake/GloamWatch.json").read_text())
data = dict(
    packParts=json.loads((root / "Assets/Resources/Bellwake/Pack/BarkCase.json").read_text())["parts"],
    packPaint=asset(root / "Assets/Resources/Bellwake/Pack/CasePaint.png"),
    gloamWatch=watch["pages"],
    gloamCoda=watch["coda"],
    gloamPrints={page["plate"]:asset(root / "Assets/Resources/Bellwake/Letters" / (page["plate"]+".png")) for page in [*watch["pages"], watch["coda"]]},
    pilgrimage=pilgrimage,
    pilgrimCollision=pilgrim_collision,
    pilgrimFixtures={p.stem:json.loads(p.read_text()) for p in sorted((pilgrimage_dir/"Fixtures").glob("*.json"))},
    pilgrimEvidence={p.stem.removeprefix("Evidence-"):asset(p) for p in sorted((pilgrimage_dir/"Art").glob("Evidence-*.png"))},
    pilgrimBoard=asset(pilgrimage_dir / "Art/BoardPrints.png"),
    pilgrimRelics=asset(pilgrimage_dir / "Art/RelicPrints.png"),
    pilgrimRelicModels=[
        pilgrim_mesh(pilgrimage_dir / "Relics" / f"{i:02d}.json")
        for i in range(len(pilgrimage["dungeons"]))
    ],
    pilgrimRooms={k:pilgrim_mesh(pilgrimage_dir/"Art"/(k+".json")) for k in sorted(room_art)},
    pilgrimCast={d["id"]:pilgrim_mesh(pilgrimage_dir/"Cast"/(d["id"]+".json")) for d in pilgrimage["dungeons"]},
    pilgrimCastPaint=asset(pilgrimage_dir/"Art/PilgrimCast.png"),
    pilgrimPaint=asset(pilgrimage_dir / "Art/PilgrimPaint.png"),
    houses=addresses,
    houseImages={k: asset(house_dir / filename) for k, filename in [("room","RoomPaint.png"),("signs","HouseSigns.png")]},
    houseRooms={k: asset(house_dir / (k+".json")) for k in layouts},
    groundPrints=json.loads((root / "Assets/Resources/Bellwake/GroundPrints.json").read_text()),
    groundBrush=asset(paint_dir / "GroundBrush.png"),
    paints={name: asset(paint_dir / (name + ".png"), payload) for name, payload in paintings.items()},
    collision={key: asset(assets / (key + ".bvh")) for key in rooms},
    story=story,
    streamed=streamed,
    regions=regions,
    works=works,
    charts={
        r["key"]: asset(
            root / "Assets/Resources/Bellwake/Charts" / (r["key"] + ".json")
        )
        for r in regions
    },
    letters={p.stem: asset(p) for p in sorted((root / "Assets/Resources/Bellwake/Letters").glob("*.jpg"))},
    outdoorSkies=[sky for names in json.loads((root / "Assets/Resources/Bellwake/OutdoorSkies.json").read_text()).values() for sky in names],
    stars=asset(root / "Assets/Resources/Bellwake/Skies/HillStars.png"),
    skies={
        p.stem: asset(p)
        for p in (root / "Assets/Resources/Bellwake/Skies").glob("*.jpg")
    },
    models={
        key: render_model(key)
        for key in rooms + ["LeftPalm", "RightPalm", "RunnerArm", "BellrunnerPreview"]
    },
    sounds={
        p.stem: asset(p)
        for p in (root / "Assets/Resources/Bellwake/Audio").glob("*.ogg")
    },
)
if not streamed:
    # Keep original data structures after boot while fitting the single-file
    # edition, including its illustrated house interiors, into Git distribution.
    archive = {key: data.pop(key) for key in (
        "pilgrimage", "pilgrimFixtures", "houses", "houseRooms", "story", "regions", "works", "charts",
    )}
    raw = json.dumps(archive, separators=(",", ":")).encode()
    data["pilgrimArchive"] = base64.b64encode(gzip.compress(raw, mtime=0)).decode("ascii")

test = "--test" in sys.argv
js = subprocess.check_output(
    [
        str(folder / "node_modules/.bin/esbuild"),
        str(folder / "game.js"),
        "--bundle",
        "--minify",
        "--loader:.cginc=text",
        "--format=iife",
        "--legal-comments=inline",
        "--define:__TEST__=" + str(test).lower(),
    ],
    text=True,
)
html = (
    (folder / "game.html")
    .read_text()
    .replace(
        "/* DATA */", "window.BELLWAKE=" + json.dumps(data, separators=(",", ":")) + ";"
    )
    .replace("/* GAME */", js.replace("</script", "<\\/script"))
)
html = "\n".join(line.rstrip() for line in html.split("\n"))
out.write_text(
    html
    + "\n<!-- Three.js license\n"
    + (folder / "node_modules/three/LICENSE").read_text()
    + "\n-->"
)
