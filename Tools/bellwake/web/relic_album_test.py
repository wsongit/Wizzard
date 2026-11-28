"""Exercise earned relic accounts in the witness book on desktop and tracked Quest controllers."""

import argparse
import asyncio
import json
import os
from pathlib import Path

from playwright.async_api import async_playwright
from pilgrimage_xr_test import STORE, device_page, dismiss, press


async def desktop(page, url, saved, entries, count):
    await page.goto(url)
    await page.evaluate(
        "([k,s]) => localStorage.setItem(k, JSON.stringify(s))", [STORE, saved]
    )
    await page.reload()
    await page.click("#start", timeout=90000)
    await page.keyboard.press("j")
    button = page.locator("#album-toggle")
    if not count:
        assert await button.is_hidden()
        await page.keyboard.press("r")
        assert await page.locator("#album-reader").is_hidden()
        return
    await button.click()
    observed = []
    for index, entry in reversed(list(enumerate(entries[:count]))):
        observed.append((entry["relic"], entry["keeper"] + ". " + entry["ending"]))
        if "letter" in entry:
            observed.append(("A letter from Tavi", entry["letter"]))
    for title, body in observed:
        assert await page.locator("#album-title").inner_text() == title
        assert await page.locator("#album-text").inner_text() == body
        await page.keyboard.press("e")
    assert await page.locator("#album-position").inner_text() == f"1 / {len(observed)}"
    await page.keyboard.press("q")
    assert await page.locator("#album-title").inner_text() == observed[-1][0]
    await page.keyboard.press("v")
    assert await page.locator("#album-reader").is_visible()
    await page.keyboard.press("r")
    assert (
        await page.locator("#album-reader").is_hidden()
        and await page.locator("#book").is_visible()
    )
    await page.keyboard.press("j")
    assert not await page.locator("#book").is_visible()
    await page.reload()
    await page.click("#start", timeout=90000)
    await page.keyboard.press("j")
    await page.keyboard.press("r")
    assert await page.locator("#album-title").inner_text() == observed[0][0]
    await page.keyboard.press("Escape")
    assert await page.locator("#book").is_hidden()


async def run(url):
    root = Path(__file__).resolve().parents[3]
    entries = json.loads(
        (root / "Assets/Resources/Bellwake/Pilgrimage/RelicAlbum.json").read_text()
    )["entries"]
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = await browser.new_page(viewport={"width": 640, "height": 380})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(url)
        a, b = await page.evaluate(
            "[1,2].map(e=>BELLWAKE.story.states.findIndex(s=>s.ending===e))"
        )
        for number, count, excursion in (
            (a, 0, False),
            (b, 1, False),
            (a, 8, True),
            (b, 32, False),
        ):
            saved = {
                "number": number,
                "leaves": 19,
                "muted": True,
                "pilgrimage": {
                    "dungeon": min(count, 31),
                    "done": count == 32,
                    "excursion": excursion,
                    "active": excursion,
                },
            }
            await desktop(page, url, saved, entries, count)
            print(
                "Desktop save:",
                count,
                "earned relics; excursion",
                excursion,
                flush=True,
            )
        await page.close()
        saved = {
            "number": b,
            "leaves": 19,
            "muted": True,
            "pilgrimage": {"dungeon": 31, "done": True},
        }
        page = await device_page(browser, url, saved, errors, (360, 240))
        await dismiss(page)
        await press(page, "a-button", "right")
        await press(page, "thumbstick", "right")
        await page.wait_for_function("!document.querySelector('#album-reader').hidden")
        first = await page.locator("#album-title").inner_text()
        assert first == entries[-1]["relic"]
        step = await page.locator("#album-position").inner_text()
        await press(page)
        assert await page.locator("#album-position").inner_text() != step
        await press(page, "squeeze", "left")
        assert await page.locator("#album-position").inner_text() == step
        await press(page, "thumbstick", "left")
        assert await page.locator("#album-reader").is_hidden()
        await press(page, "x-button", "left")
        assert await page.locator("#book").is_hidden()
        assert (
            await page.evaluate(
                "JSON.parse(localStorage.getItem(" + json.dumps(STORE) + ")).leaves"
            )
            == 19
        )
        assert not errors, errors
        print(
            "Quest thumbsticks opened and closed the archive; trigger and left grip paged both ways.",
            flush=True,
        )
        await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    asyncio.run(run(parser.parse_args().url))
