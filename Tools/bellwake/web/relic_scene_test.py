"""Open each altar checkpoint and examine its streamed sculpture in a headless browser."""

import argparse
import asyncio
import math
import os
from pathlib import Path
from urllib.parse import urljoin

from playwright.async_api import async_playwright

STORE = "wizzard.bellwake.desktop.v1"


def checkpoint(i, volume):
    room = next(n for n, r in enumerate(volume["rooms"]) if r["kind"] == "altar")
    return {
        "number": 33,
        "muted": True,
        "leaves": 19,
        "pilgrimage": {
            "dungeon": i,
            "room": room,
            "active": True,
            "excursion": True,
            "seen": 63,
            "worked": 63,
            "tuned": 63,
            "seals": 63,
            "surveyStep": len(volume["field"]["route"]),
            "round": len(volume["trial"]["rounds"]),
            "items": 7,
        },
    }


async def inspect(browser, url, volumes, models, index, workers, photos):
    page = await browser.new_page(viewport={"width": 720, "height": 440})
    requested, errors = [], []
    page.on(
        "request", lambda req: requested.append(req.url) if req.url in models else None
    )
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(url)
    await page.wait_for_function("typeof bellProbe==='function' && !bellProbe().busy")
    for i in range(index, len(volumes), workers):
        volume = volumes[i]
        save = checkpoint(i, volume)
        await page.evaluate(
            "([k,s])=>localStorage.setItem(k,JSON.stringify(s))", [STORE, save]
        )
        requested.clear()
        await page.reload()
        await page.locator("#start").click(timeout=90000)
        await page.wait_for_function(
            "bellProbe().pilgrimage?.kind==='altar' && !bellProbe().busy"
        )
        assert requested == [models[i]], (volume["relic"], requested)
        mesh = await page.evaluate("bellProbe().altarSculpture")
        assert mesh["id"] == volume["id"] and mesh["sharesPaint"]
        assert mesh["position"] == [0, 0.878, -4] and mesh["triangles"] > 0
        photograph = photos is not None and i in (4, 12, 20, 29)
        if photograph:
            await page.set_viewport_size({"width": 1280, "height": 720})
            await page.locator("#hud").evaluate("(el)=>el.style.visibility='hidden'")
            await page.evaluate("bellStand([-.35,.07,1.17],-.045,-.08)")
            await page.evaluate(
                "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
            )
            await page.screenshot(
                path=str(photos / f"altar-{i:02d}-wide.jpg"), quality=94
            )
        # Check both targets, alternating which one actually claims the relic.
        spots = ((-3, -3), (0, -4)) if i % 2 == 0 else ((0, -4), (-3, -3))
        for x, z in spots:
            await page.evaluate(
                "([x,z,angle])=>bellStand([x,.07,z+2.04],0,angle)",
                [x, z, math.atan2(1.29 - 1.69, 2.04)],
            )
            await page.wait_for_function("bellProbe().pilgrimage.aim==='station:1'")
        if photograph:
            await page.screenshot(
                path=str(photos / f"altar-{i:02d}-detail.jpg"), quality=94
            )
            await page.locator("#hud").evaluate("(el)=>el.style.visibility=''")
            await page.set_viewport_size({"width": 720, "height": 440})
        await page.keyboard.press("e")
        if i == len(volumes) - 1:
            await page.wait_for_function("!bellProbe().busy && !bellProbe().pilgrimage")
        else:
            await page.wait_for_function(
                "n=>!bellProbe().busy && bellProbe().pilgrimage?.dungeon===n+1 && bellProbe().pilgrimage.kind==='entry'",
                arg=i,
            )
        assert await page.evaluate("bellProbe().altarSculpture===null")
        stored = await page.evaluate("k=>JSON.parse(localStorage.getItem(k))", STORE)
        assert stored["leaves"] == 19 and stored["pilgrimage"]["done"] == (
            i + 1 == len(volumes)
        )
        assert requested == [models[i]] and not errors, (requested, errors)
        print(
            f"{i + 1}. {volume['relic']} · center and sign acquired, collection saved, one sculpture requested",
            flush=True,
        )
    await page.close()


async def headset(browser, url, volumes):
    from pilgrimage_xr_test import device_page, press, saved, use

    # Walk from the doorway to the actual pickup in a tracked Quest session.
    # The last case also covers the return to an already-completed Bellmarket.
    for i, nameplate in ((4, False), (len(volumes) - 1, True)):
        volume = volumes[i]
        errors = []
        page = await device_page(browser, url, checkpoint(i, volume), errors)
        mesh = await page.evaluate("bellProbe().altarSculpture")
        assert mesh["id"] == volume["id"] and mesh["sharesPaint"]
        if nameplate:
            await page.evaluate("walkSurvey(-3,-.98)")
            await page.evaluate("sightToward([-3,1.31,-2.8])")
            await page.wait_for_function("bellProbe().pilgrimage.aim==='station:1'")
            await press(page)
        else:
            await use(page, "station", 1)
        await page.wait_for_function(
            "!bellProbe().busy && bellProbe().altarSculpture===null"
        )
        result = await saved(page)
        assert result["leaves"] == 19 and result["pilgrimage"]["done"] == nameplate
        assert not errors, errors
        print("Tracked Quest pickup and unload:", volume["relic"], flush=True)
        await page.evaluate("testDevice.activeSession.end()")
        await page.close()


async def run(url, workers, photos, xr):
    if photos is not None:
        photos.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = await browser.new_page()
        await page.goto(url)
        volumes, models = await page.evaluate(
            "[BELLWAKE.pilgrimage.dungeons,BELLWAKE.pilgrimRelicModels]"
        )
        assert len(models) == len(volumes) == len(set(models))
        await page.close()
        models = [urljoin(url, k) for k in models]
        if xr:
            await headset(browser, url, volumes)
        else:
            await asyncio.gather(
                *(
                    inspect(browser, url, volumes, models, k, workers, photos)
                    for k in range(workers)
                )
            )
        await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="A streamed --test game page")
    parser.add_argument("--workers", default=2, type=int, choices=range(1, 9))
    parser.add_argument("--photos", type=Path)
    parser.add_argument(
        "--xr", action="store_true", help="Walk two pickups with tracked controllers"
    )
    args = parser.parse_args()
    asyncio.run(run(args.url, args.workers, args.photos, args.xr))
