"""Walk the pilgrimage with IWER's Quest head and controllers in a --test build."""

import argparse
import asyncio
import json
import os
from collections import deque
from itertools import pairwise
from math import dist

from playwright.async_api import async_playwright
from vault_walkways import VAULT_PATHS
from xr_playtest import harness, tracked_navigation

STORE = "wizzard.bellwake.desktop.v1"
# The stored feet are on the existing highroad about three metres short of each gate.
ACT_ROADS = [
    (2, "Bellmarket", "RootChoir", [-40, 0.69, -6.8]),
    (6, "RootChoir", "Reedwater", [-20, 1.74, 33.2]),
    (14, "Reedwater", "CinderLens", [0, 3.36, -26.8]),
    (22, "CinderLens", "StillBelfry", [60, 2.5, -46.8]),
]


def search(start, neighbours, finish):
    queue = deque([(start, [])])
    visited = {start}
    while queue:
        state, path = queue.popleft()
        if finish(state):
            return path
        for action, destination in neighbours(state):
            if destination not in visited:
                queue.append((destination, [*path, action]))
                visited.add(destination)
    raise AssertionError(f"No reachable solution from {start}")


async def xr_start(page):
    await page.click("#vr", timeout=90000)
    await page.wait_for_function(
        "bellProbe().vr && !bellProbe().busy && bellProbe().palms.every(Boolean)",
        timeout=90000,
    )
    await tracked_navigation(page)


async def press(page, key="trigger", hand="right"):
    # Hold over a rendered frame even under CPU software rendering.
    await page.evaluate(
        """async ([key,hand])=>{
        const device=testDevice.controllers[hand], session=testDevice.activeSession;
        for(const v of [1,0]){
            device.updateButtonValue(key,v);
            await new Promise(r=>session.requestAnimationFrame(()=>session.requestAnimationFrame(r)));
            await new Promise(r=>setTimeout(r,145));
        }
    }""",
        [key, hand],
    )


async def dismiss(page):
    for _ in range(12):
        if not await page.evaluate("bellProbe().dialogue"):
            return
        await press(page)
    raise AssertionError("Controller could not close the passage")


async def sample_frames(page):
    return await page.evaluate("""async()=>{
        const session=testDevice.activeSession, gaps=[];
        let last=await new Promise(r=>session.requestAnimationFrame(r));
        for(let i=0;i<24;i++){
            const next=await new Promise(r=>session.requestAnimationFrame(r));
            gaps.push(next-last);last=next;
        }
        gaps.sort((a,b)=>a-b);
        const p=bellProbe();
        return {emulatedFrameMedianMs:+gaps[12].toFixed(1),emulatedFrameP95Ms:+gaps[22].toFixed(1),
                gpu:p.gpu,calls:p.calls,triangles:p.tris};
    }""")


async def saved(page):
    return await page.evaluate("k=>JSON.parse(localStorage.getItem(k))", STORE)


async def state(page):
    return await page.evaluate("bellProbe().pilgrimage")


async def vault_approach(page, target, index):
    room = await page.evaluate(
        "BELLWAKE.pilgrimage.dungeons[bellProbe().pilgrimage.dungeon].rooms[bellProbe().pilgrimage.room]"
    )
    layout = int(room["art"][-1])
    target_xz = (
        [(0, -16.4), (16.4, 0), (0, 16.4), (-16.4, 0)][index]
        if target == "door"
        else [(0, -5.6), (13.3, 0.3), (0, -0.3), (9.6, -7.3)][layout]
    )
    graph = {}
    for line in VAULT_PATHS[layout]:
        for a, b in pairwise(line):
            graph.setdefault(a, set()).add(b)
            graph.setdefault(b, set()).add(a)
    hx, _, hz = await page.evaluate("bellProbe().vrHead")
    closest = min(graph, key=lambda p: dist(p, (hx, hz)))
    path = search(
        closest, lambda p: ((n, n) for n in graph[p]), lambda p: p == target_xz
    )
    for point in [closest, *path]:
        await page.evaluate("p=>walkSurvey(...p)", point)
    if target == "station":
        height = (await page.evaluate("bellProbe().vrHead"))[1]
        assert abs(height - room["station"][1] - 0.52) < 0.65, (
            layout,
            room["station"],
            height,
        )
    return target_xz


async def use(page, kind, index, expected_hint=None):
    await dismiss(page)
    p = await state(page)
    t = next(t for t in p["targets"] if t["type"] == kind and t["index"] == index)
    x, y, z = t["position"]
    if p["kind"] == "vault":
        stand = await vault_approach(page, kind, index)
        y += 0.4 if kind == "door" else 0.29
    elif p["kind"] == "field" and kind == "door":
        stand = [x, z + (2.2 if z < 0 else -2.2)]
        y += 0.4
    elif kind == "site":
        stand = [x, z + 1.65]
    elif kind == "door":
        stand = [x * 0.78, z * 0.78]
        y += 0.4
    elif kind == "plate":
        stand = [x, z + 1.2]
    else:
        stand = [x, z + 1.9]
        y += 0.29
    # The three fixed lecterns occupy the centre of the north aisle. Use the
    # walkable gap between them when crossing from its back to its front.
    hx, _, hz = await page.evaluate("bellProbe().vrHead")
    if p["kind"] not in ("field", "vault") and (hz < -4.8) != (stand[1] < -4.8):
        aisle = -1.5 if hx < 0 else 1.5
        await page.evaluate("v=>walkSurvey(...v)", [aisle, hz])
        await page.evaluate(
            "v=>walkSurvey(...v)", [aisle, -6 if stand[1] < -4.8 else 0]
        )
    await page.evaluate("v=>walkSurvey(...v)", stand)
    await page.evaluate("v=>sightToward(v)", [x, y, z])
    await page.wait_for_function(
        """key=>{const p=document.querySelector('#prompt');return !p.hidden && p.textContent.includes(key)}""",
        arg=expected_hint
        or (t["label"].split(" · ")[-1] if kind == "door" else t["label"]),
        timeout=8000,
    )
    await press(page)
    await page.wait_for_function("!bellProbe().busy", timeout=30000)


async def walk_to(page, volume, destination):
    p = await state(page)
    rooms = volume["rooms"]

    def adjacent(i):
        return (
            (d, j)
            for d, j in enumerate(rooms[i]["links"])
            if j >= 0 and not rooms[i]["locks"][d] & ~p["seals"]
        )

    path = search(p["room"], adjacent, lambda i: i == destination)
    for d in path:
        before = await state(page)
        await use(page, "door", d)
        await page.wait_for_function(
            "i=>bellProbe().pilgrimage?.room===i", arg=rooms[before["room"]]["links"][d]
        )
    return len(path)


async def device_page(browser, url, initial, errors, viewport=(520, 360)):
    page = await browser.new_page(
        viewport={"width": viewport[0], "height": viewport[1]}
    )

    def report_error(exc):
        if not errors or str(exc) != errors[-1]:
            print("Browser exception:", exc, flush=True)
        errors.append(str(exc))

    page.on("pageerror", report_error)
    await page.add_init_script(script=harness)
    # An ordinary save fixture starts each independent case. Reload uses the game's checkpoint.
    await page.add_init_script(
        "if(!localStorage.getItem("
        + json.dumps(STORE)
        + "))localStorage.setItem("
        + json.dumps(STORE)
        + ","
        + json.dumps(json.dumps(initial))
        + ")"
    )
    await page.goto(url)
    await xr_start(page)
    return page


async def approach_gate(browser, url, act, errors):
    number, source, destination, road = ACT_ROADS[act]
    initial = {
        "number": number,
        "lastDistrict": source,
        "roadPosition": road,
        "pilgrimage": {"dungeon": 8 * act},
    }
    page = await device_page(browser, url, initial, errors)
    print(
        "Reached road fixture",
        await page.evaluate("({road:bellProbe().road, head:bellProbe().vrHead})"),
        flush=True,
    )
    await page.wait_for_function("bellProbe().road && !bellProbe().pilgrimage")
    await page.evaluate("""async()=>{
        const [x,,z]=bellProbe().road.target;
        for(let i=0;i<60;i++){
          const v=bellProbe();if(v.busy||v.pilgrimage||!v.road)return;
          const [hx,,hz]=v.vrHead,dx=x-hx,dz=z-hz,l=Math.hypot(dx,dz);
          if(l<.3)return;
          const p=testDevice.position,k=Math.min(.25,l)/l;
          p.set(p.x+dx*k,1.64,p.z+dz*k);
          testDevice.controllers.right.position.set(p.x+.23,1.32,p.z-.23);
          testDevice.controllers.left.position.set(p.x-.23,1.32,p.z-.23);
          await new Promise(r=>testDevice.activeSession.requestAnimationFrame(r));
        }
    }""")
    await page.wait_for_function(
        "bellProbe().pilgrimage?.kind==='entry' && !bellProbe().busy", timeout=45000
    )
    assert (await state(page))["dungeon"] == act * 8
    print(
        "Headset crossed the", destination, "gate into volume", act * 8 + 1, flush=True
    )
    return page


async def opening(browser, url, errors):
    page = await approach_gate(browser, url, 0, errors)
    volume = await page.evaluate("BELLWAKE.pilgrimage.dungeons[0]")
    await use(page, "station", 1)
    await page.wait_for_function("bellProbe().dialogue")
    await dismiss(page)
    await press(page, "a-button")
    await page.wait_for_function("bellProbe().book && bellProbe().vrMap")
    print("Opened the chamber map with the controller", flush=True)
    await press(page, "a-button")
    await page.wait_for_function("!bellProbe().book")
    dest = lambda kind: next(
        i for i, r in enumerate(volume["rooms"]) if r["kind"] == kind and r["wing"] == 0
    )
    field = next(i for i, r in enumerate(volume["rooms"]) if r["kind"] == "field")
    crossings = await walk_to(page, volume, field)
    # Walk on the authored paths around the three coastal landmarks. The
    # clue order comes from the campaign, while the waypoints avoid their buildings.
    approaches = {
        0: [(-5, 45), (-19, 45)],
        1: [(-19, 31), (4, 25), (18, 31)],
        5: [(43, 23), (47, 6), (43, -20)],
    }
    for step, site in enumerate(volume["field"]["route"]):
        for waypoint in approaches[site]:
            await page.evaluate("p=>walkSurvey(...p)", waypoint)
        await use(page, "site", site)
        await page.wait_for_function(
            "step=>bellProbe().pilgrimage.surveyStep===step", arg=step + 1
        )
        await dismiss(page)
    print("Field records earned at all three surveyed coastal landmarks", flush=True)
    await page.evaluate("walkSurvey(17,-53)")
    crossings += await walk_to(page, volume, dest("clue"))
    await page.wait_for_function("""()=>performance.getEntriesByType('resource').some(
        x=>x.name===new URL(BELLWAKE.pilgrimEvidence.coast,location.href).href)""")

    await use(page, "station", 1)
    await page.wait_for_function("bellProbe().pilgrimage.seen & 1")
    await dismiss(page)
    crossings += await walk_to(page, volume, dest("machine"))
    machine = volume["wings"][0]["machine"]
    start = (await state(page))["machines"][0]
    controls = search(
        start, lambda i: enumerate(machine["states"][i]["next"]), lambda i: i < 0
    )
    for control in controls:
        await use(page, "station", control)
    await page.wait_for_function("bellProbe().pilgrimage.tuned & 1")
    earned = (await saved(page))["pilgrimage"]
    await page.evaluate("testDevice.activeSession.end()")
    await page.reload()
    await xr_start(page)
    after = await state(page)
    for k in (
        "room",
        "dungeon",
        "seen",
        "tuned",
        "worked",
        "seals",
        "surveyStep",
        "machines",
        "followups",
    ):
        assert after[k] == earned[k], (k, after, earned)
    print(
        "Restored controller-earned clue and machine after reload;",
        crossings,
        "crossings,",
        len(controls),
        "machine turns",
        flush=True,
    )
    here = after["room"]
    linked = [
        (d, j)
        for d, j in enumerate(volume["rooms"][here]["links"])
        if j >= 0 and not volume["rooms"][here]["locks"][d] & ~after["seals"]
    ]
    d, j = next(
        (
            (d, j)
            for d, j in linked
            if volume["rooms"][here]["art"] != volume["rooms"][j]["art"]
        ),
        linked[0],
    )
    counters = []
    for _ in range(4):
        for direction, expected in [(d, j), ((d + 2) % 4, here)]:
            await use(page, "door", direction)
            await page.wait_for_function(
                "r=>bellProbe().pilgrimage?.room===r", arg=expected
            )
        await page.wait_for_timeout(400)
        counters.append(await page.evaluate("bellProbe().gpu"))
    print(
        "Returned to identical machine four times, renderer allocations:",
        counters,
        flush=True,
    )
    for field in ("geometries", "textures"):
        assert max(s[field] for s in counters[1:]) == min(
            s[field] for s in counters[1:]
        ), counters
    await walk_to(page, volume, dest("workshop"))
    follow = volume["wings"][0]["followup"]
    baseline = (await state(page))["followups"][0]
    turns = search(
        baseline, lambda i: enumerate(follow["states"][i]["next"]), lambda i: i < 0
    )
    for control in turns:
        await use(page, "station", control)
    await page.wait_for_function("bellProbe().pilgrimage.worked & 1")
    await dismiss(page)
    await walk_to(page, volume, dest("proof"))
    answer = volume["wings"][0]["answer"]
    await use(page, "station", (answer + 1) % 3)
    await page.wait_for_function("bellProbe().dialogue")
    assert not (await state(page))["seals"] & 1
    await dismiss(page)
    await use(page, "station", answer)
    await page.wait_for_function("bellProbe().pilgrimage.seals & 1")
    assert (await saved(page))["pilgrimage"]["seals"] & 1
    print(
        "Controller-operated workshop, recoverable wrong testimony and earned first seal verified.",
        flush=True,
    )
    await page.evaluate("testDevice.activeSession.end()")
    await page.close()


def vault_route(rooms, before, altar):
    def choices(state):
        room, phases, items = state
        r = rooms[room]
        if r["kind"] == "vault":
            bit = r["item"]
            if bit >= 0 and not items & 1 << bit:
                yield ("station", 1), (room, phases, items | 1 << bit)
            if r["switch"] >= 0:
                yield ("station", 1), (room, phases ^ 1 << r["switch"], items)
        for direction, dest in enumerate(r["links"]):
            if dest < 0 or rooms[dest]["kind"] not in ("vault", "altar"):
                continue
            if dest == altar and items != 7:
                continue
            if (
                r["kind"] == "vault"
                and phases & r["phaseMasks"][direction] != r["phaseValues"][direction]
            ):
                continue
            yield ("door", direction), (dest, phases, items)

    def next_moves(state):
        return (
            ([action, next_state], next_state) for action, next_state in choices(state)
        )

    start = tuple(before[k] for k in ("room", "phases", "items"))
    return search(start, next_moves, lambda state: state[0] == altar)


async def cross_vault(page, volume, end, require_lock=False):
    rooms = volume["rooms"]
    before = await state(page)
    route = vault_route(rooms, before, end)
    locked = None
    reopened = False
    item_count = flip_count = 0
    for i, ((action, index), expected) in enumerate(route):
        p = await state(page)
        here = p["room"]
        r = rooms[here]
        if r["kind"] == "vault" and locked is None:
            source = here
            future = set()
            for (mode, _), (dest, *_) in route[i:]:
                if mode == "door":
                    future.add(frozenset((source, dest)))
                source = dest
            for direction, dest in enumerate(r["links"]):
                if dest < 0 or frozenset((here, dest)) not in future:
                    continue
                reason = "Recover " if dest == end and p["items"] != 7 else "Set "
                if (
                    reason == "Set "
                    and p["phases"] & r["phaseMasks"][direction]
                    == r["phaseValues"][direction]
                ):
                    continue
                await use(page, "door", direction, reason)
                await page.wait_for_function("bellProbe().dialogue")
                now = await state(page)
                assert (now["room"], now["items"], now["phases"]) == (
                    here,
                    p["items"],
                    p["phases"],
                )
                await dismiss(page)
                locked = frozenset((here, dest))
                print(
                    "Tried sealed vault arch",
                    r["name"],
                    "to",
                    rooms[dest]["name"],
                    flush=True,
                )
                break
        await use(page, action, index)
        await page.wait_for_function(
            "([room,phases,items])=>{const p=bellProbe().pilgrimage;return p.room===room&&p.phases===phases&&p.items===items}",
            arg=expected,
        )
        if action == "station":
            item_count += int(expected[2] != p["items"])
            flip_count += int(expected[1] != p["phases"])
            await dismiss(page)
        elif locked == frozenset((here, expected[0])):
            reopened = True
        if require_lock and (i % 5 == 0 or action == "station"):
            print(
                "XR vault passage",
                i + 1,
                "/",
                len(route),
                rooms[expected[0]]["name"],
                "phases",
                expected[1],
                "items",
                expected[2],
                flush=True,
            )
    if require_lock:
        assert (
            reopened and flip_count and item_count == 3 - before["items"].bit_count()
        ), (
            locked,
            reopened,
            flip_count,
            item_count,
        )
    assert (await saved(page))["pilgrimage"]["items"] == 7
    print(
        "XR vault to altar",
        volume["region"],
        len(route),
        "actions,",
        flip_count,
        "flips,",
        item_count,
        "physical recoveries",
        flush=True,
    )


async def altar(browser, url, number, total, data, errors, story):
    rooms = data["rooms"]
    end = next(i for i, r in enumerate(rooms) if r["kind"] == "altar")
    trial_index = next(i for i, r in enumerate(rooms) if r["kind"] == "trial")
    # The outdoor survey and wing were independently exercised from the first gate.
    initial = {
        "number": story,
        "pilgrimage": {
            "dungeon": number,
            "room": trial_index,
            "active": True,
            "round": 0,
            "surveyStep": data["survey"],
            "items": 0 if number == 7 else 7,
            "seals": 63,
            "seen": 63,
            "worked": 63,
            "tuned": 63,
        },
    }
    page = await device_page(browser, url, initial, errors)
    volume = await page.evaluate("n=>BELLWAKE.pilgrimage.dungeons[n]", number)
    before = await sample_frames(page)
    steps = 0
    for j, r in enumerate(volume["trial"]["rounds"]):
        frame = (await state(page))["frame"]
        sequence = search(
            frame,
            lambda i, frames=r["frames"]: enumerate(frames[i]["next"]),
            lambda i: i < 0,
        )
        for tile in sequence:
            next_frame = r["frames"][frame]["next"][tile]
            await use(page, "plate", tile)
            await page.wait_for_function(
                "([rnd,frame])=>{const p=bellProbe().pilgrimage;return p.round===rnd && (frame<0 || p.frame===frame)}",
                arg=[j + int(next_frame < 0), next_frame],
            )
            frame = next_frame
            steps += 1
        await dismiss(page)
        print("XR floor round", volume["region"], j + 1, "solved", flush=True)
    print(
        "Three XR floor trials",
        volume["region"],
        steps,
        "plate activations",
        before,
        await sample_frames(page),
        flush=True,
    )
    await cross_vault(page, volume, end, require_lock=number == 7)
    before = await sample_frames(page)
    await use(page, "station", 1)
    if number + 1 == total:
        await page.wait_for_function(
            "!bellProbe().pilgrimage && bellProbe().district==='StillBelfry'",
            timeout=50000,
        )
        assert (await saved(page))["pilgrimage"]["done"]
    else:
        await page.wait_for_function(
            "n=>JSON.parse(localStorage.getItem('wizzard.bellwake.desktop.v1')).pilgrimage.dungeon===n",
            arg=number + 1,
        )
        assert (await saved(page))["pilgrimage"]["seals"] == 0
        expected = next(e[2] for e in ACT_ROADS if e[0] == story)
        await page.wait_for_function(
            "d=>!bellProbe().pilgrimage && bellProbe().district===d", arg=expected
        )
    await dismiss(page)
    await page.wait_for_timeout(450)
    print(
        "XR altar",
        number + 1,
        "to",
        await page.evaluate("bellProbe().district"),
        "render samples",
        before,
        await sample_frames(page),
        flush=True,
    )
    await page.evaluate("testDevice.activeSession.end()")
    await page.close()


async def last_witness_review(browser, url, data, errors):
    # A short regression for the Coast archive. This is a legitimate advanced
    # checkpoint two witnesses into the vault, just before the final recovery.
    number = 7
    d = data[number]
    rooms = d["rooms"]
    place = next(
        i
        for i, r in enumerate(rooms)
        if r["kind"] == "vault" and r["name"] == "Ledge Clerk"
    )
    end = next(i for i, r in enumerate(rooms) if r["kind"] == "altar")
    p = {
        "dungeon": number,
        "room": place,
        "active": True,
        "round": 3,
        "surveyStep": d["survey"],
        "items": 7 ^ (1 << rooms[place]["item"]),
        "phases": 7,
        "seals": 63,
        "seen": 63,
        "worked": 63,
        "tuned": 63,
    }
    page = await device_page(
        browser, url, {"number": 2, "pilgrimage": p}, errors, (292, 202)
    )
    volume = await page.evaluate("n=>BELLWAKE.pilgrimage.dungeons[n]", number)
    await cross_vault(page, volume, end, require_lock=True)
    await use(page, "station", 1)
    await page.wait_for_function(
        "!bellProbe().pilgrimage && bellProbe().district==='RootChoir'"
    )
    assert (await saved(page))["pilgrimage"]["dungeon"] == 8
    print(
        "Last witness, switch, reopened arch, return to Root Choir checkpoint verified.",
        flush=True,
    )
    await page.evaluate("testDevice.activeSession.end()")
    await page.close()


async def epilogue_visit(browser, url, ending, errors):
    # A completed pre-expansion save has no pilgrimage field at all.
    initial = {"number": ending, "leaves": 19, "muted": True}
    page = await device_page(browser, url, initial, errors, (320, 216))

    async def journal_trip(key, hand):
        await dismiss(page)
        await press(page, "x-button" if hand == "left" else "a-button", hand)
        await page.wait_for_function("bellProbe().book")
        label = page.locator("#watershed")
        assert not await label.is_hidden()
        description = await label.inner_text()
        await press(page, key, hand)
        await page.wait_for_function(
            "(!bellProbe().book && !bellProbe().busy) || !document.getElementById('error').hidden",
            timeout=60000,
        )
        assert await page.locator("#error").is_hidden(), await page.locator(
            "#error"
        ).inner_text()
        print(
            "VR completed",
            description,
            "with",
            key,
            "from ending state",
            ending,
            flush=True,
        )

    await page.wait_for_function(
        "!bellProbe().pilgrimage && bellProbe().district==='Bellmarket'"
    )
    await journal_trip("b-button", "right")
    await page.wait_for_function(
        "bellProbe().pilgrimage?.excursion && bellProbe().pilgrimage?.kind==='entry'"
    )
    volume = await page.evaluate("BELLWAKE.pilgrimage.dungeons[0]")
    field = next(i for i, r in enumerate(volume["rooms"]) if r["kind"] == "field")
    await walk_to(page, volume, field)
    await page.evaluate("walkSurvey(-1,53)")
    await journal_trip("y-button", "left")
    await page.wait_for_function(
        "!bellProbe().pilgrimage && bellProbe().district==='Bellmarket'"
    )
    between = await saved(page)
    assert between["number"] == ending and between["leaves"] == 19
    back = between["pilgrimage"]
    assert (
        not back["excursion"]
        and not back["active"]
        and back["room"] == field
        and back["camp"]
    )
    await journal_trip("b-button", "right")
    await page.wait_for_function(
        "bellProbe().pilgrimage?.kind==='field' && bellProbe().pilgrimage?.excursion"
    )
    px, _, pz = await page.evaluate("bellProbe().vrHead")
    assert dist((px, pz), (back["camp"][0], back["camp"][2])) < 0.7, (px, pz, back)
    await page.evaluate("testDevice.activeSession.end()")
    await page.reload()
    await xr_start(page)
    await page.wait_for_function(
        "r=>bellProbe().pilgrimage?.room===r && bellProbe().pilgrimage?.excursion",
        arg=field,
    )
    await journal_trip("y-button", "left")
    await page.wait_for_function(
        "!bellProbe().pilgrimage && bellProbe().district==='Bellmarket'"
    )
    assert (await saved(page))["number"] == ending
    print(
        "Ending journal: right A/B entered, left X/Y returned, right A/B restored the camp, reload kept excursion and left X/Y exited. Story ending and 19 leaves preserved.",
        flush=True,
    )
    await page.evaluate("testDevice.activeSession.end()")
    await page.close()


async def vault_decks(browser, url, volumes, errors):
    # Each fixture arrives on a different storey than its unclaimed witness.
    cases = [
        (0, "Coxswain's Niche", 3),
        (8, "Evening Pigeonhole", 1),
        (17, "Breathing Shelf", 0),
        (24, "Stove Recess", 0),
    ]
    for volume, destination, entrance in cases:
        data = volumes[volume]
        room_id, room = next(
            (i, r) for i, r in enumerate(data["rooms"]) if r["name"] == destination
        )
        gate = room["doors"][entrance]
        foot = room["stationFeet"]
        assert room["links"][entrance] >= 0 and abs(gate[1] - foot[1]) >= 3
        stamp = {
            "dungeon": volume,
            "room": room_id,
            "entry": entrance,
            "active": True,
            "round": 3,
            "items": 0,
            "surveyStep": data["survey"],
            "seals": 63,
            "tuned": 63,
            "worked": 63,
            "seen": 63,
        }
        initial = {"number": ACT_ROADS[volume // 8][0], "pilgrimage": stamp}
        page = await device_page(browser, url, initial, errors, (220, 148))
        await dismiss(page)
        arrival = await page.evaluate("bellProbe().vrHead")
        assert abs(arrival[1] - gate[1] - 1.64) < 0.60, (destination, arrival)
        await use(page, "station", 1)
        current = await state(page)
        assert current["items"] & (1 << room["item"]), destination
        standing = await page.evaluate("bellProbe().vrHead")
        assert abs(standing[1] - foot[1] - 1.64) < 0.60, (destination, standing)
        print(
            f"{destination}: witness recovered after a {abs(gate[1] - foot[1]):.2f} m level change.",
            flush=True,
        )
        await page.evaluate("testDevice.activeSession.end()")
        await page.close()


async def run(url, act_only=None, last_witness=False, epilogue=False, decks=False):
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
        volumes = await page.evaluate(
            "BELLWAKE.pilgrimage.dungeons.map(d=>({rooms:d.rooms,survey:d.field.route.length}))"
        )
        endings = await page.evaluate(
            "[1,2].map(e=>BELLWAKE.story.states.findIndex(s=>s.ending===e))"
        )
        await page.close()
        errors = []
        if decks:
            await vault_decks(browser, url, volumes, errors)
            await browser.close()
            assert not errors, errors
            return
        if epilogue:
            for ending in endings:
                await epilogue_visit(browser, url, ending, errors)
            await browser.close()
            assert not errors, errors
            return
        if last_witness:
            await last_witness_review(browser, url, volumes, errors)
            await browser.close()
            assert not errors, errors
            return
        if act_only is None:
            await opening(browser, url, errors)
        assert len(volumes) == 32, "Run against the full, 32-volume test package"
        for act, volume in enumerate([7, 15, 23, 31]):
            if act_only is not None and act != act_only:
                continue
            if act or act_only is not None:
                p = await approach_gate(browser, url, act, errors)
                await p.evaluate("testDevice.activeSession.end()")
                await p.close()
            await altar(
                browser,
                url,
                volume,
                len(volumes),
                volumes[volume],
                errors,
                story=ACT_ROADS[act][0],
            )
        await browser.close()
        assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument(
        "--act",
        type=int,
        choices=range(4),
        help="Run one act gate and its final trial/vault/altar",
    )
    parser.add_argument(
        "--last-witness",
        action="store_true",
        help="Run the six-action Coast vault recovery regression",
    )
    parser.add_argument(
        "--epilogue",
        action="store_true",
        help="Exercise optional archive return from a completed legacy save",
    )
    parser.add_argument(
        "--decks",
        action="store_true",
        help="Cross between storeys and recover an item in all four vault layouts",
    )
    args = parser.parse_args()
    asyncio.run(run(args.url, args.act, args.last_witness, args.epilogue, args.decks))
