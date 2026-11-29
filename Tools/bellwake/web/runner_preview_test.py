"""Test both entry points and a dropped avatar request in the streamed game."""

import argparse
import asyncio
from io import BytesIO
import json
import os
from urllib.parse import urljoin

from PIL import Image, ImageChops, ImageStat
from playwright.async_api import async_playwright


async def portrait(page):
    await page.wait_for_function(
        "document.querySelector('#runner-view').open && !document.querySelector('#runner-status').textContent"
    )
    await page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
    image = Image.open(BytesIO(await page.locator("#world").screenshot())).convert("RGB")
    # Exclude the heading and controls so only a change in the figure can pass.
    return image.crop((200, 105, 690, 450))


async def exercise(browser, url, from_book):
    page = await browser.new_page(viewport={"width": 900, "height": 600})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    save = {"number": 34, "leaves": 31, "muted": True, "pilgrimage": {"done": True, "dungeon": 31}}
    await page.add_init_script("localStorage.setItem('wizzard.bellwake.desktop.v1'," + json.dumps(json.dumps(save)) + ")")
    await page.goto(url, wait_until="domcontentloaded")
    model = await page.evaluate("BELLWAKE.models.BellrunnerPreview")
    assert model.startswith("assets/"), "Pass the streamed index or its diagnostic page"
    attempts = 0
    dropped = asyncio.Event()

    async def drop_once(route):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            await route.abort("failed")
            dropped.set()
        else:
            await route.continue_()

    await page.route(urljoin(url, model), drop_once)
    await page.wait_for_selector("#start:enabled", timeout=120000)
    if from_book:
        await page.click("#start")
        await asyncio.wait_for(dropped.wait(), 15)
        location = await page.locator("#location").inner_text()
        await page.click("#journal")
        await page.click("#runner-book")
    else:
        await page.click("#runner-title")
        await page.wait_for_function("document.querySelector('#runner-status').textContent.includes('could not load')")
        await page.click("#runner-close")
        await page.click("#runner-title")

    first = await portrait(page)
    await page.click("#runner-right")
    await page.click("#runner-right")
    turned = await portrait(page)
    assert max(ImageStat.Stat(ImageChops.difference(first, turned)).mean) > 3, "Turning did not change the figure"
    await page.keyboard.press("Escape")
    await page.wait_for_selector("#runner-view", state="hidden")
    if from_book:
        assert await page.locator("#book").is_visible()
        await page.click("#close")
        assert await page.locator("#location").inner_text() == location
        await page.evaluate("dispatchEvent(new Event('pagehide'))")
        checkpoint = await page.evaluate("JSON.parse(localStorage.getItem('wizzard.bellwake.desktop.v1'))")
        assert (checkpoint["number"], checkpoint["leaves"]) == (save["number"], save["leaves"])
    else:
        assert await page.locator("#cover").is_visible()
    assert not await page.locator("#error").is_visible(), await page.locator("#error").text_content()
    assert attempts == 2 and not errors, (attempts, errors)
    await page.close()


async def main(url):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
            args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        for from_book in (False, True):
            await exercise(browser, url, from_book)
        await browser.close()
    print("Title and journal recovered the avatar, rotated it, and returned with the checkpoint intact.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="URL of the streamed Bellwake index.html or diagnostic game page")
    asyncio.run(main(parser.parse_args().url))
