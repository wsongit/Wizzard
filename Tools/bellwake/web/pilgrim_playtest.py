"""Exercise survey, investigation, trial and vault using normal desktop controls in a test package."""

import argparse
import asyncio
from collections import deque
import math
import os

from playwright.async_api import async_playwright


def route(start, done, edges):
    queue = deque([(start, [])])
    seen = set()
    while queue:
        here, path = queue.popleft()
        if done(here):
            return path
        if here in seen:
            continue
        seen.add(here)
        queue.extend((to, path + [(key, to)]) for key, to in edges(here))
    raise AssertionError("No route from " + str(start))


def vault_edges(book, state):
    room, phases, items = state
    current = book["rooms"][room]
    for side, dest in enumerate(current["links"]):
        if dest < 0:
            continue
        kind = book["rooms"][dest]["kind"]
        if kind not in ("trial", "altar", "vault") or kind == "altar" and items != 7:
            continue
        if (
            current["kind"] == "vault"
            and kind == "vault"
            and phases & current["phaseMasks"][side] != current["phaseValues"][side]
        ):
            continue
        yield ("door", side), (dest, phases, items)
    if current["kind"] == "vault":
        switch, item = current["switch"], current["item"]
        if item >= 0 and not items & (1 << item):
            yield ("station", 1), (room, phases, items | (1 << item))
        elif switch >= 0:
            yield ("station", 1), (room, phases ^ (1 << switch), items)


async def optional_visit(page):
    key = "wizzard.bellwake.desktop.v1"

    async def start():
        await page.reload()
        await page.click("#start", timeout=90000)

    async def current():
        return await page.evaluate("bellProbe().pilgrimage")

    async def book_action(click=False):
        await page.keyboard.press("j")
        button = page.locator("#watershed")
        assert await button.is_visible()
        if click:
            await button.click()
        else:
            await page.keyboard.press("v")
        await page.wait_for_function("!bellProbe().busy")

    await page.keyboard.press("j")
    assert not await page.locator("#watershed").is_visible()
    await page.keyboard.press("j")

    for ending in (1, 2):
        # A pre-pilgrimage save has no pilgrimage field.
        await page.evaluate(
            """([key,ending])=>{const number=BELLWAKE.story.states.findIndex(s=>s.ending===ending);
          localStorage.setItem(key,JSON.stringify({number,leaves:19,muted:true,minutes:496}));}""",
            [key, ending],
        )
        await start()
        await book_action(click=True)
        st = await current()
        assert st["active"] and st["excursion"] and st["room"] == 0
        side = next(t["index"] for t in st["targets"] if t["type"] == "door")
        gate = next(
            t for t in st["targets"] if t["type"] == "door" and t["index"] == side
        )
        x, y, z = gate["position"]
        await page.evaluate(
            "a=>bellStand(...a)", [[x * 0.76, 0.08, z * 0.76], math.atan2(-x, -z), 0]
        )
        await page.wait_for_function(
            "a=>bellProbe().pilgrimage.aim===a", arg="door:" + str(side)
        )
        await page.keyboard.press("e")
        await page.wait_for_function(
            "bellProbe().pilgrimage?.kind==='field' && !bellProbe().busy"
        )
        before = await current()
        await start()
        assert (await current())["room"] == before["room"]
        await book_action()
        assert not await current()
        after = await page.evaluate("k=>JSON.parse(localStorage.getItem(k))", key)
        assert (
            after["leaves"] == 19
            and after["muted"]
            and not after["pilgrimage"]["excursion"]
        )
        assert await page.evaluate("bellProbe().ending") == ending
        await start()
        assert not await current()
        await book_action()
        assert (await current())["room"] == before["room"]
        # The ordinary act boundary must not eject a voluntary visitor. A final
        # optional relic, in contrast, should return to the same existing ending.
        dungeon = 7 if ending == 1 else 31
        await page.evaluate(
            """([key,n])=>{const s=JSON.parse(localStorage.getItem(key)),d=BELLWAKE.pilgrimage.dungeons[n];
          Object.assign(s.pilgrimage,{dungeon:n,room:d.rooms.findIndex(r=>r.kind==='altar'),seals:63,
            worked:63,tuned:63,seen:63,surveyStep:d.field.route.length,round:3,items:7});
          localStorage.setItem(key,JSON.stringify(s));}""",
            [key, dungeon],
        )
        await start()
        await page.evaluate("bellStand([0,.08,-2.3],0,0)")
        await page.wait_for_function("bellProbe().pilgrimage.aim==='station:1'")
        await page.keyboard.press("e")
        await page.wait_for_function("!bellProbe().busy")
        if ending == 1:
            assert (await current())["dungeon"] == 8 and (await current())["excursion"]
        else:
            assert (
                not await current() and await page.evaluate("bellProbe().ending") == 2
            )
            await page.keyboard.press("e")
            await page.keyboard.press("j")
            assert not await page.locator("#watershed").is_visible()
            await page.keyboard.press("j")
        print(
            "Preserved old Bellmarket ending",
            ending,
            "across optional entry, departure, reload and milestone",
            dungeon + 1,
            flush=True,
        )


async def test(url, epilogue=False):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = await browser.new_page(viewport={"width": 720, "height": 420})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(url)
        await page.click("#start", timeout=90000)
        if epilogue:
            await optional_visit(page)
            assert not errors, errors
            await browser.close()
            return
        await page.evaluate("bellTravel(1)")
        await page.wait_for_function("bellProbe().pilgrimage && !bellProbe().busy")
        book = await page.evaluate("BELLWAKE.pilgrimage.dungeons[0]")

        async def state():
            return await page.evaluate("bellProbe().pilgrimage")

        async def press(kind, index):
            st = await state()
            t = next(
                t for t in st["targets"] if (t["type"], t["index"]) == (kind, index)
            )
            x, y, z = t["position"]
            mag = math.hypot(x, z) or 1
            offsets = [
                (-2 * x / mag, -2 * z / mag),
                (0, 1.6),
                (1.65, 0),
                (0, -1.7),
                (-1.65, 0),
            ]
            if kind == "station":
                offsets = offsets[1:] + offsets[:1]
                approach = book["rooms"][st["room"]].get("stationFeet")
                if approach:
                    offsets.insert(0, (approach[0] - x, approach[2] - z))
            for dx, dz in offsets:
                feet = await page.evaluate(
                    "a=>bellGround(...a)", [x + dx, y - 0.8, z + dz]
                )
                if not feet:
                    continue
                eye = feet[1] + 1.62
                lift = 0.4 if kind == "door" else 0.29 if kind == "station" else 0
                await page.evaluate(
                    "a=>bellStand(...a)",
                    [
                        feet,
                        math.atan2(dx, dz),
                        math.atan2(y + lift - eye, math.hypot(dx, dz)),
                    ],
                )
                await page.evaluate(
                    "()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
                )
                if (await state())["aim"] == f"{kind}:{index}":
                    break
            else:
                raise AssertionError(
                    f"No sightline to {kind} {t['label']} from walkable ground"
                )
            await page.keyboard.press("e")
            await page.wait_for_function("!bellProbe().busy", timeout=30000)
            if await page.evaluate("bellProbe().dialogue"):
                await page.keyboard.press("e")

        async def walk(kind, wing=None):
            st = await state()

            def edges(i):
                r = book["rooms"][i]
                return [
                    (d, to)
                    for d, to in enumerate(r["links"])
                    if to >= 0 and not (r["locks"][d] & ~st["seals"])
                ]

            steps = route(
                st["room"],
                lambda i: (
                    book["rooms"][i]["kind"] == kind
                    and (wing is None or book["rooms"][i]["wing"] == wing)
                ),
                edges,
            )
            for direction, to in steps:
                await press("door", direction)
                assert (await state())["room"] == to

        async def reload():
            before = await state()
            await page.reload()
            await page.click("#start", timeout=90000)
            after = await state()
            for key in (
                "dungeon",
                "room",
                "seen",
                "tuned",
                "worked",
                "seals",
                "machines",
                "followups",
                "surveyStep",
                "round",
                "frame",
                "phases",
                "items",
                "entry",
            ):
                assert before[key] == after[key], key

        await press("station", 1)
        await walk("field")
        field = book["field"]
        st = await state()
        field_id = st["room"]
        south = book["rooms"][field_id]["links"].index(0)
        await press("door", south)
        assert (await state())["room"] == 0
        await walk("field")
        await page.evaluate("x=>bellStand([x,4,x],0,0)", field["span"] + 5)
        await page.wait_for_function("Math.abs(bellProbe().feet[0])<4")
        landing = await page.evaluate("bellProbe().feet")
        assert (
            math.hypot(landing[0] - field["south"][0], landing[2] - field["south"][2])
            < 4
        ), landing
        perf = await page.evaluate(
            "()=>{let p=bellProbe();return {draws:p.calls,triangles:p.tris}}"
        )
        print("Outdoor render and boundary recovery:", perf, flush=True)
        north = next(
            i
            for i, target in enumerate(book["rooms"][st["room"]]["links"])
            if target > 0
        )
        await press("door", north)
        assert (await state())["room"] == st["room"]
        for count, i in enumerate(field["route"], 1):
            await press("site", i)
            assert (await state())["surveyStep"] == count
            if count == 2:
                await reload()
                await page.keyboard.press("j")
                assert await page.locator("#survey").is_visible()
                await page.keyboard.press("j")
        await press("door", north)
        inland_room = (await state())["room"]
        await press("door", book["rooms"][inland_room]["links"].index(field_id))
        landing = await page.evaluate("bellProbe().feet")
        assert (
            math.hypot(landing[0] - field["north"][0], landing[2] - field["north"][2])
            < 4
        ), landing
        await walk("clue", 0)
        await press("station", 1)
        assert (await state())["seen"] & 1
        for kind, key, flag in [
            ("machine", "machine", "tuned"),
            ("workshop", "followup", "worked"),
        ]:
            await walk(kind, 0)
            m = book["wings"][0][key]
            for n, (i, to) in enumerate(
                route(
                    m["start"],
                    lambda s: s < 0,
                    lambda s: enumerate(m["states"][s]["next"]),
                )
            ):
                await press("station", i)
                if n == 0:
                    await reload()
            assert (await state())[flag] & 1
        await walk("proof", 0)
        await press("station", book["wings"][0]["answer"])
        assert (await state())["seals"] & 1
        trial_index = next(
            i for i, r in enumerate(book["rooms"]) if r["kind"] == "trial"
        )
        vault_side = next(
            i
            for i, n in enumerate(book["rooms"][trial_index]["links"])
            if n >= 0 and book["rooms"][n]["kind"] == "vault"
        )
        # The previous sequence covers the evidence and seal mechanics. This
        # checkpoint starts a fully sealed trial with its floor puzzle unsolved.
        await page.evaluate(
            """i=>{const key="wizzard.bellwake.desktop.v1",s=JSON.parse(localStorage.getItem(key));
            Object.assign(s.pilgrimage,{room:i,seals:63,seen:63,tuned:63,worked:63});
            localStorage.setItem(key,JSON.stringify(s))}""",
            trial_index,
        )
        await page.reload()
        await page.click("#start", timeout=90000)
        await press("door", vault_side)
        assert (await state())["room"] == trial_index
        for n, trial in enumerate(book["trial"]["rounds"]):
            for i, _ in route(
                trial["start"],
                lambda f: f < 0,
                lambda f: enumerate(trial["frames"][f]["next"]),
            ):
                await press("plate", i)
            assert (await state())["round"] == n + 1
        st = await state()
        steps = route(
            (trial_index, st["phases"], 0),
            lambda v: book["rooms"][v[0]]["kind"] == "altar",
            lambda v: vault_edges(book, v),
        )
        resumed = False
        for (kind, i), result in steps:
            await press(kind, i)
            snapshot = await state()
            assert (
                snapshot["room"],
                snapshot["phases"],
                snapshot["items"],
            ) == result, result
            if kind == "station" and not resumed:
                await reload()
                await page.keyboard.press("j")
                assert await page.locator("#survey").is_visible()
                await page.keyboard.press("j")
                resumed = True
        await press("station", 1)
        assert (await state())["dungeon"] == 1
        assert not errors, errors
        print(
            "Normal desktop controls passed the survey, gates, journal, workshops, trial, phase vault, relic and checkpoint reload."
        )
        await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="URL of a streamed --test package")
    parser.add_argument(
        "--epilogue",
        action="store_true",
        help="Exercise optional Watershed entry from both original endings",
    )
    args = parser.parse_args()
    asyncio.run(test(args.url, args.epilogue))
