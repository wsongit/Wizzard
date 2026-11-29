"""Exercise return-road streaming through both directions of the same gate.

Run against a --test streamed build. Assets, aiming, transitions, and GPU resource
disposal are the same as the retail game. Only the initial checkpoint is seeded.
"""

import argparse
import asyncio
import json
import os
from pathlib import Path

from playwright.async_api import async_playwright

STORE = "wizzard.bellwake.desktop.v1"
REGIONAL_SCORES = {
    "coast": ("PilgrimTide", "NightTide"),
    "wood": ("PilgrimAlder", "NightAlder"),
    "glass": ("PilgrimGlass", "NightEmber"),
    "snow": ("PilgrimStars", "NightSnow"),
}
AIM = """async type => {
    function frame() { return new Promise(requestAnimationFrame); }
    for (let i=0; i<6 && bellProbe().dialogue; i++) {
        dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE'}));
        dispatchEvent(new KeyboardEvent('keyup',{code:'KeyE'}));
        await frame();
    }
    const p=bellProbe();
    const target=p.pilgrimage.targets.find(t=>t.type==='door' && t.label.startsWith(type+' · '));
    if(!target)throw Error('Missing '+type+' gate');
    const [x,y,z]=target.position, dx=x-p.feet[0], dz=z-p.feet[2];
    const yaw=Math.atan2(-dx,-dz);
    const diff=Math.atan2(Math.sin(yaw-p.yaw),Math.cos(yaw-p.yaw));
    const pitch=Math.atan2(y+.4-p.feet[1]-1.36,Math.hypot(dx,dz));
    dispatchEvent(new PointerEvent('pointermove',{movementX:Math.round(-diff/.0035),movementY:Math.round((p.pitch-pitch)/.0035)}));
    await frame();await frame();
    return target.label.split(' · ').slice(1).join(' · ');
}"""


async def region(browser, url, index):
    page = await browser.new_page(viewport={"width": 384, "height": 216})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    await page.goto(url, timeout=120000)
    volume = await page.evaluate("i=>BELLWAKE.pilgrimage.dungeons[i]", index)
    road = next(i for i, r in enumerate(volume["rooms"]) if r.get("road"))
    south = volume["relief"]["south"]
    seed = dict(
        number=31,
        leaves=31,
        muted=True,
        pilgrimage=dict(
            active=True,
            dungeon=index,
            room=road,
            job=len(volume["relief"]["jobs"]),
            surveyStep=len(volume["field"]["route"]),
            camp=[south[0], south[1], south[2] - 2.1],
        ),
    )
    await page.add_init_script(
        "localStorage.setItem("
        + json.dumps(STORE)
        + ","
        + json.dumps(json.dumps(seed))
        + ")"
    )
    await page.reload(timeout=120000)
    await page.click("#start", timeout=120000)
    await page.wait_for_function("bellProbe().started&&!bellProbe().busy")
    await page.mouse.move(190, 105)
    await page.mouse.down()
    samples = []
    for lap in range(8):
        destination = await page.evaluate(AIM, "South" if lap % 2 == 0 else "North")
        await page.wait_for_function(
            "name=>document.querySelector('#prompt').textContent==='E / trigger · Pass through to '+name",
            arg=destination,
        )
        await page.keyboard.press("e")
        await page.wait_for_function(
            "n=>!bellProbe().busy && BELLWAKE.pilgrimage.dungeons[bellProbe().pilgrimage.dungeon].rooms[bellProbe().pilgrimage.room].name===n",
            arg=destination,
        )
        await page.evaluate(
            "()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
        )
        samples.append(
            await page.evaluate(
                """() => {
                    const p = bellProbe();
                    return {room:p.pilgrimage.room, gpu:p.gpu, draws:p.calls, triangles:p.tris, score:p.musicTheme};
                }"""
            )
        )
        room = volume["rooms"][samples[-1]["room"]]
        indoor, road_score = REGIONAL_SCORES[volume["region"]]
        assert samples[-1]["score"] == (road_score if room.get("road") else indoor), samples[-1]
    for i in (4, 5, 6, 7):
        prior, latest = samples[i - 2], samples[i]
        assert prior["room"] == latest["room"]
        for key in ("textures", "geometries"):
            assert latest["gpu"][key] <= prior["gpu"][key], samples
    assert not errors, errors
    await page.close()
    return dict(index=index, volume=volume["title"], samples=samples)


async def main(args):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        samples = []
        for index in (0, 8, 16, 24):
            samples.append(await region(browser, args.url, index))
            print(samples[-1]["volume"], "passed eight gate crossings", flush=True)
        await browser.close()
    args.output.write_text(json.dumps(samples, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    asyncio.run(main(parser.parse_args()))
