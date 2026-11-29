"""Verify walking and collisions at a fixed 60 Hz with no GPU draw submission.

Uses the shipped manifest and assets. For real-time measurements, use walk_campaign.py.
"""

import argparse
import asyncio
from functools import partial
import gzip
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from urllib.parse import urlsplit

from playwright.async_api import async_playwright

from walk_volume import walk_from_entry


ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "Tools/bellwake/web"
PLAY = ROOT / "Play"
GAME = ROOT / "Assets/Resources/Bellwake/Pilgrimage"
STORE = "wizzard.bellwake.desktop.v1"

# Run the desktop loop on real browser frames while waiting for loads. A controller
# event can also request an immediate step. Both sources advance by exactly 1/60s.
# Updating the scene and camera matrices preserves aim, visibility and collisions.
SIMULATE = """
let testTime = performance.now();
Object.defineProperty(performance, "now", { value: () => testTime });
renderer.render = (s, c) => {
  s.updateMatrixWorld();
  if (c.parent === null) c.updateMatrixWorld();
};
let testTicks = 0;
const advanceTestFrame = () => { testTicks++; testTime += 1000 / 60; loop(testTime); };
window.bellTestTicks = () => testTicks;
window.bellTestFrame = callback => {
  advanceTestFrame();
  if (testTicks % 400 === 0) setTimeout(() => callback(testTime), 0);
  else callback(testTime);
};
renderer.setAnimationLoop(advanceTestFrame);
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build_test_page(wall_clock=False):
    shipped = (PLAY / "index.html").read_bytes()
    release = shipped.decode("utf-8")
    marker = "window.BELLWAKE="
    start = release.index(marker) + len(marker)
    manifest, end = json.JSONDecoder().raw_decode(release, start)
    catalogue = (GAME / "Journey.json").read_bytes()
    if manifest["pilgrimage"] != json.loads(catalogue):
        raise ValueError("The source campaign differs from the released campaign")
    for name, url in manifest["pilgrimRooms"].items():
        room = (GAME / "Art" / (name + ".json")).read_bytes()
        if room != gzip.decompress((PLAY / url).read_bytes()):
            raise ValueError(f"The shipped geometry differs from {name}")
        baked = manifest["pilgrimCollision"][name]
        if "-" + sha((PLAY / baked).read_bytes())[:12] + "." not in baked:
            raise ValueError(f"The shipped collision tree differs from {baked}")

    esbuild = WEB / "node_modules/.bin/esbuild"
    options = [
        "--bundle",
        "--minify",
        "--loader:.cginc=text",
        "--format=iife",
        "--legal-comments=inline",
    ]
    production = subprocess.check_output(
        [esbuild, "game.js", *options, "--define:__TEST__=false"], cwd=WEB, text=True
    ).replace("</script", "<\\/script")
    if (
        "\n".join(line.rstrip() for line in production.splitlines()).strip()
        not in release
    ):
        raise ValueError("The current runtime source differs from Play/index.html")
    source = (WEB / "game.js").read_text(encoding="utf-8")
    hook = "renderer.setAnimationLoop(loop);"
    if source.count(hook) != 1:
        raise ValueError("Could not locate the desktop frame loop")
    if wall_clock:
        # Keep the production animation loop and performance.now. Only GPU draw
        # submission is suppressed when timing simultaneous independent routes.
        replacement = """
renderer.render = (s,c) => {
  s.updateMatrixWorld();
  if (c.parent === null) c.updateMatrixWorld();
};
""" + hook
    else:
        replacement = SIMULATE
    script = subprocess.check_output(
        [esbuild, *options, "--define:__TEST__=true", "--sourcefile=game.js"],
        input=source.replace(hook, replacement),
        cwd=WEB,
        text=True,
    )
    page = (WEB / "game.html").read_text(encoding="utf-8")
    page = page.replace("/* DATA */", marker + release[start:end] + ";")
    page = page.replace("/* GAME */", script.replace("</script", "<\\/script"))
    return page, {
        "releaseIndexSHA256": sha(shipped),
        "sourceCatalogueSHA256": sha(catalogue),
        "testPageSHA256": sha(page.encode()),
        "collisionTrees": len(manifest["pilgrimCollision"]),
        "simulation": ("Normal sprint and interactions on the real browser clock, GPU draws suppressed." if wall_clock
                       else "Keyboard and look events, fixed 60 Hz physics and game clock. GPU draws suppressed."),
    }


class GameFiles(SimpleHTTPRequestHandler):
    def __init__(self, *args, test_page, **kwargs):
        self.test_page = test_page
        super().__init__(*args, directory=PLAY, **kwargs)

    def translate_path(self, path):
        if urlsplit(path).path in ("/", "/index.html"):
            return str(self.test_page)
        return super().translate_path(path)

    def log_message(self, *args):
        pass


async def verify_volume(browser, index, url):
    seed = {
        "number": 31,
        "leaves": 31,
        "muted": True,
        "pilgrimage": {"active": True, "dungeon": index, "room": 0},
    }
    page = await browser.new_page(viewport={"width": 320, "height": 180})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        await page.add_init_script(
            "localStorage.setItem("
            + json.dumps(STORE)
            + ","
            + json.dumps(json.dumps(seed))
            + ")"
        )
        await page.goto(url)
        await page.click("#start", timeout=90000)
        volume = await page.evaluate("i => BELLWAKE.pilgrimage.dungeons[i]", index)
        result = await walk_from_entry(page, volume, index)
        saved = await page.evaluate(
            "key => JSON.parse(localStorage.getItem(key)).pilgrimage", STORE
        )
        assert saved["dungeon"] == min(index + 1, 31), saved
        assert saved["done"] == (index == 31), saved
        assert not errors, errors
        return {
            "index": index,
            "volume": volume["title"],
            "normalInputCount": result["inputs"],
            "activeSeconds": result["activeSeconds"],
            "returnRoadSeconds": result["returnRoadSeconds"],
            "simulatedWalkedMeters": result["walkedMeters"],
            "physicsTicks": await page.evaluate("window.bellTestTicks?.() ?? null"),
            "savedNextIndex": saved["dungeon"],
            "savedCompletion": saved["done"],
            "errors": errors,
        }
    finally:
        await page.close()


async def chapters(indices, output, url):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        for index in indices:
            path = output / f"volume-{index:02}.json"
            if path.exists():
                prior = json.loads(path.read_text())
                if (
                    prior["index"] == index
                    and prior.get("savedNextIndex") == min(index + 1, 31)
                    and prior.get("savedCompletion") == (index == 31)
                    and not prior["errors"]
                ):
                    print("Previously walked", prior["volume"], flush=True)
                    continue
            result = await verify_volume(browser, index, url)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(result, indent=2) + "\n")
            tmp.replace(path)
            print("Walked", result["volume"], flush=True)
        await browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--volumes", nargs="+", type=int, choices=range(32))
    parser.add_argument(
        "--campaign-nav",
        type=Path,
        help="Also walk the original story from an empty save to both endings, using these district navigation grids.",
    )
    parser.add_argument("--wall-clock", action="store_true", help="Walk at real browser speed with GPU draws suppressed.")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    html, info = build_test_page(args.wall_clock)
    fingerprint = args.output / "source.json"
    if fingerprint.exists() and json.loads(fingerprint.read_text()) != info:
        raise ValueError("Use a new result directory for a different test build")
    fingerprint.write_text(json.dumps(info, indent=2) + "\n")
    indices = (
        args.volumes
        if args.volumes is not None
        else ([] if args.campaign_nav else range(32))
    )
    with tempfile.TemporaryDirectory() as temporary:
        test_page = Path(temporary) / "index.html"
        test_page.write_text(html, encoding="utf-8")
        handler = partial(GameFiles, test_page=test_page)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            url = f"http://127.0.0.1:{server.server_port}/"
            try:
                if indices:
                    asyncio.run(chapters(indices, args.output, url))
                if args.campaign_nav:
                    raw = args.output / "simulated-campaign"
                    raw.mkdir(exist_ok=True)
                    (raw / "READ-ME.txt").write_text(
                        "Fixed-step simulation. All clock values here are diagnostic and do not measure a real playthrough.\n"
                    )
                    checkpoint = (
                        "--resume"
                        if (raw / "route-checkpoint.json").exists()
                        else "--timed"
                    )
                    subprocess.run(
                        [
                            sys.executable,
                            WEB / "playtest.py",
                            url,
                            args.campaign_nav,
                            raw,
                            checkpoint,
                            "--compact",
                        ],
                        check=True,
                    )
                    finished = json.loads((raw / "playthrough.json").read_text())
                    assert finished["endings"] == [1, 2] and not finished["errors"]
                    route_file = raw / "known-route.json"
                    route = json.loads(route_file.read_text())
                    if not route["method"].startswith(info["simulation"]):
                        route["method"] = info["simulation"] + " " + route["method"]
                    route_file.write_text(json.dumps(route, indent=2) + "\n")
                    finished["renderer"] = "GPU draws suppressed for fixed-step simulation"
                    (raw / "playthrough.json").write_text(
                        json.dumps(finished, indent=2) + "\n"
                    )
                    summary = {
                        k: finished[k] for k in ("endings", "witnessLeaves", "errors")
                    }
                    (args.output / "endings.json").write_text(
                        json.dumps(summary, indent=2) + "\n"
                    )
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
