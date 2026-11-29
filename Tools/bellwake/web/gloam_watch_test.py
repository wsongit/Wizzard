"""Exercise three watch conversations, an old checkpoint, and the folio in desktop and WebXR."""

import argparse
import asyncio
from io import BytesIO
import json
import os
from pathlib import Path

from PIL import Image, ImageChops
from playwright.async_api import async_playwright

from xr_playtest import harness

SLOT = "wizzard.bellwake.desktop.v1"
DISTRICTS = ("Bellmarket", "RootChoir", "Reedwater")


async def enter(browser, url, save, *, immersive=False, small=False):
    width, height = (600, 338) if small else (1200, 675)
    context = await browser.new_context(viewport={"width": width, "height": height})
    # The first visit gets the old save. Subsequent reloads exercise the game's saved result.
    await context.add_init_script(
        "if (!sessionStorage.watchSeeded) {localStorage.setItem("
        + json.dumps(SLOT) + "," + json.dumps(json.dumps(save))
        + ");sessionStorage.watchSeeded='1';}"
    )
    if immersive:
        await context.add_init_script(script=harness)
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
    await page.goto(url, wait_until="domcontentloaded", timeout=120000)
    await page.click("#vr" if immersive else "#start", timeout=120000)
    if immersive:
        await page.wait_for_function("testDevice.activeSession && bellProbe().palms.every(Boolean)")
    return context, page, errors


async def checkpoint(page):
    return await page.evaluate("key=>JSON.parse(localStorage.getItem(key))", SLOT)


async def converse(page, first, picture=None):
    x, _, z = await page.evaluate("bellProbe().markers.A_Talk")
    await page.evaluate("p=>bellStand(p,0,-.16)", [x, 0, z + 1.45])
    await page.wait_for_function("bellProbe().focus==='A_Talk'")
    await page.keyboard.press("e")
    await page.wait_for_function("bellProbe().dialogue")
    assert await page.locator("#words").inner_text()
    receipt = page.locator("#gloam-receipt")
    assert await receipt.is_visible() == first
    if first:
        assert "The Gloam Watch" in await receipt.inner_text()
    if picture:
        await page.screenshot(path=picture, type="jpeg", quality=94)
    await page.keyboard.press("e")
    await page.wait_for_function("!bellProbe().dialogue")


async def visible_leaf(page):
    await page.wait_for_function("""() => {
      const panel=document.querySelector('#gloam-reader'), plate=document.querySelector('#gloam-plate');
      return panel && !panel.hidden && plate?.complete && plate.naturalWidth > 0;
    }""")
    title = (await page.locator("#gloam-title").inner_text()).strip()
    text = (await page.locator("#gloam-text").inner_text()).strip()
    source = await page.locator("#gloam-plate").evaluate("el=>el.currentSrc")
    assert title and text and source
    return title, source


async def desktop(browser, url, pictures):
    legacy = {"number": 0, "leaves": 5, "muted": True, "minutes": 1050, "pilgrimage": {"done": True, "dungeon": 31}}
    context, page, errors = await enter(browser, url, legacy)
    assert not (await checkpoint(page)).get("gloamWatch", 0)
    await page.click("#journal")
    assert not await page.locator("#gloam-toggle").is_visible()
    await page.click("#close")
    last_mask = 0
    for index, district in enumerate(DISTRICTS):
        if index:
            await page.evaluate("i=>bellTravel(i)", index)
        await page.wait_for_function("district=>!bellProbe().busy && bellProbe().district===district", arg=district)
        assert (await checkpoint(page)).get("gloamWatch", 0) == last_mask
        await converse(page, first=True, picture=pictures / "First discovery.jpg" if pictures and not index else None)
        last_mask |= 1 << index
        assert (await checkpoint(page))["gloamWatch"] == last_mask
        await converse(page, first=False)
        assert (await checkpoint(page))["gloamWatch"] == last_mask

    saved = await checkpoint(page)
    await page.reload(wait_until="domcontentloaded")
    await page.click("#start", timeout=120000)
    requested = await page.evaluate("""() => {
      const plates=new Set(Object.values(BELLWAKE.gloamPrints).map(url=>new URL(url,location.href).href));
      return performance.getEntriesByType('resource').filter(entry=>plates.has(entry.name)).length;
    }""")
    assert requested == 0, "The unopened folio loaded illustrations"
    await page.click("#journal")
    await page.click("#gloam-toggle")
    leaves = []
    for i in range(len(DISTRICTS)):
        leaves.append(await visible_leaf(page))
        if pictures:
            await page.screenshot(path=pictures / f"Folio-{i+1}.jpg", type="jpeg", quality=94)
        await page.click("#gloam-next")
    assert len({title for title, _ in leaves}) == len(DISTRICTS)
    assert len({asset for _, asset in leaves}) == len(DISTRICTS)
    assert await visible_leaf(page) == leaves[0]
    await page.click("#gloam-previous")
    assert await visible_leaf(page) == leaves[-1]
    await page.keyboard.press("g")
    await page.wait_for_selector("#gloam-reader", state="hidden")
    assert await page.locator("#book").is_visible()
    assert not await page.locator("#gloam-plate").get_attribute("src")
    await page.click("#close")
    current = await checkpoint(page)
    assert (current["number"], current["leaves"], current["gloamWatch"]) == (saved["number"], saved["leaves"], 7)
    assert not errors, errors
    await context.close()
    return leaves


async def free_visit(browser, url):
    # A player who finished the story can earn a missed leaf while revisiting a district.
    legacy = {"number": 34, "leaves": 31, "visiting": "RootChoir", "outing": True,
              "lastDistrict": "Bellmarket", "muted": True, "pilgrimage": {"done": True, "dungeon": 31}}
    context, page, errors = await enter(browser, url, legacy)
    await page.wait_for_function("bellProbe().visiting==='RootChoir' && !bellProbe().busy")
    start = await page.evaluate("bellProbe().feet")
    await converse(page, first=True)
    await page.click("#journal")
    await visible_leaf(page)
    assert await page.locator("#gloam-next").is_disabled()
    assert await page.locator("#gloam-previous").is_disabled()
    await page.keyboard.press("g")
    await page.wait_for_selector("#book", state="hidden")
    current = await checkpoint(page)
    assert (current["gloamWatch"], current["number"], current["leaves"]) == (2, 34, 31)
    await page.evaluate("p=>bellStand([p[0],p[1]-.26,p[2]],0,0)", start)
    await page.wait_for_function("bellProbe().nearDoor==='RootChoir'")
    await page.keyboard.press("e")
    await page.wait_for_function("!bellProbe().busy && bellProbe().district==='Highroad'")
    assert (await checkpoint(page))["gloamWatch"] == 2
    assert not errors, errors
    await context.close()


async def button(page, side, name):
    await page.evaluate("""async ([s,k])=>{
      const frames=async n=>{for(let i=0;i<n;i++) await new Promise(r=>testDevice.activeSession.requestAnimationFrame(r));};
      const c=testDevice.controllers[s]; c.updateButtonValue(k,1);await frames(2);
      c.updateButtonValue(k,0);await frames(2);
    }""", [side, name])


async def headset(browser, url, pictures):
    context, page, errors = await enter(browser, url, {"number": 0, "gloamWatch": 7, "muted": True}, immersive=True, small=not pictures)
    await button(page, "right", "a-button")
    await page.wait_for_function("bellProbe().book")
    await button(page, "right", "squeeze")
    await page.wait_for_selector("#gloam-reader", state="attached")
    await page.wait_for_function("!document.querySelector('#gloam-reader').hidden")
    first = await page.locator("#gloam-title").text_content()
    await page.wait_for_function("bellProbe().vrMap && bellProbe().sheetAllocated")
    if pictures:
        await page.screenshot(path=pictures / "Headset-folio.jpg", type="jpeg", quality=94)
    await button(page, "right", "trigger")
    await page.wait_for_function("previous=>document.querySelector('#gloam-title').textContent!==previous", arg=first)
    await button(page, "left", "squeeze")
    await page.wait_for_function("previous=>document.querySelector('#gloam-title').textContent===previous", arg=first)
    await button(page, "right", "squeeze")
    await page.wait_for_function("document.querySelector('#gloam-reader').hidden && bellProbe().book")
    await button(page, "right", "a-button")
    await page.wait_for_function("!bellProbe().book && !bellProbe().sheetAllocated")
    await page.evaluate("testDevice.activeSession.end()")
    await page.wait_for_function("!bellProbe().vr")
    assert not errors, errors
    await context.close()


async def lantern(browser, url, pictures):
    portraits = []
    for mask in (0, 7):
        save = {"number": 34, "leaves": 31, "gloamWatch": mask, "muted": True}
        context, page, errors = await enter(browser, url, save)
        await page.click("#journal")
        await page.click("#runner-book")
        await page.wait_for_function("!document.querySelector('#runner-status').textContent")
        await page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        # Same view and lighting, with the only save difference being the earned leaves.
        raw = await page.screenshot()
        frame = Image.open(BytesIO(raw)).convert("RGB")
        portraits.append(frame.crop((380, 137, 822, 532)))
        if pictures:
            frame.save(pictures / ("Earned lantern.jpg" if mask else "Before the watch.jpg"), quality=94)
        await page.keyboard.press("Escape")
        await page.click("#close")
        await page.wait_for_function("expected=>bellProbe().watchlight === expected", arg=bool(mask))
        assert not errors, errors
        await context.close()
    changed = ImageChops.difference(*portraits).convert("L").point(lambda value: 255 if value > 12 else 0)
    assert changed.histogram()[255] > 45, "The model viewer did not visibly equip the lantern"


async def inscription(browser, url, pictures):
    for mask in (3, 7):
        save = {"number": 34, "leaves": 31, "gloamWatch": mask, "muted": True,
                "visiting": "StillBelfry", "outing": True, "lastDistrict": "Bellmarket"}
        context, page, errors = await enter(browser, url, save)
        await page.wait_for_function("!bellProbe().busy && bellProbe().visiting==='StillBelfry'")
        # The mark faces outside the solid gate pier. Test through the column,
        # beyond engagement range, and looking away at close range.
        for feet, yaw, pitch in [([4.4, .02, 12.23], 2.748, -.18),
                                  ([2.13, .02, 17.73], -.393, -.10),
                                  ([3, .02, 15.56], 2.732, -.25)]:
            await page.evaluate("args=>bellStand(...args)", [feet, yaw, pitch])
            await page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            assert await page.evaluate("bellProbe().focus!=='WatchInscription'")
            await page.keyboard.press("e")
            assert not (await checkpoint(page)).get("gloamCoda")
            if feet[2] > 17:
                assert not await page.evaluate("bellProbe().watchScript")
        await page.evaluate("bellStand([3,0.02,15.56],-.409,-.25)")
        await page.wait_for_function("bellProbe().focus==='WatchInscription'")
        assert await page.evaluate("bellProbe().watchScript") == (mask == 7)
        if pictures and mask == 7:
            await page.screenshot(path=pictures / "The maker’s mark.jpg", type="jpeg", quality=94)
        await page.keyboard.press("e")
        await page.wait_for_function("!document.querySelector('#speech').hidden")
        expected = await page.evaluate("earned=>earned?BELLWAKE.gloamCoda.text:BELLWAKE.gloamCoda.hint", mask == 7)
        assert (await page.locator("#words").inner_text()).strip() == expected
        if mask == 7:
            await page.wait_for_function("key=>JSON.parse(localStorage.getItem(key)).gloamCoda===true", arg=SLOT)
        current = await checkpoint(page)
        assert bool(current.get("gloamCoda")) == (mask == 7)
        assert (current["number"], current["leaves"]) == (34, 31)
        if mask == 7:
            await page.keyboard.press("e")
            await page.wait_for_function("!bellProbe().dialogue")
            await page.evaluate("bellStand([2.13,.02,17.73],-.393,-.10)")
            await page.wait_for_function("bellProbe().watchScript && bellProbe().focus!=='WatchInscription'")
            await page.reload(wait_until="domcontentloaded")
            await page.click("#start", timeout=120000)
            await page.click("#journal")
            for _ in range(3):
                await page.click("#gloam-next")
            title, _ = await visible_leaf(page)
            assert title == "One more cup", title
            if pictures:
                await page.screenshot(path=pictures / "One more cup.jpg", type="jpeg", quality=94)
        assert not errors, errors
        await context.close()


async def main(args):
    if args.pictures:
        args.pictures.mkdir(exist_ok=True, parents=True)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
            args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        leaves = await desktop(browser, args.url, args.pictures)
        await free_visit(browser, args.url)
        await headset(browser, args.url, args.pictures)
        await lantern(browser, args.url, args.pictures)
        await inscription(browser, args.url, args.pictures)
        await browser.close()
    print("Passed all three discoveries, repeat conversations, old-save travel, both folio control schemes, the wearable lantern and its belfry inscription.")
    print("Leaves:", ", ".join(title for title, _ in leaves))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Instrumented development page")
    parser.add_argument("--pictures", type=Path, help="Directory for optional gameplay captures")
    asyncio.run(main(parser.parse_args()))
