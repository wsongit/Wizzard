"""Test the recessed tray via mouse and emulated tracked Quest controllers."""
import argparse
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright
from pilgrimage_xr_test import STORE, device_page, press


async def run(url, photo):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=[
            "--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = await browser.new_page(viewport={"width":960,"height":650})
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        await page.goto(url)
        await page.click("#start")
        await page.keyboard.press("i")
        assert await page.evaluate("bellProbe().pack.names") == ["Witness book","Courier bell"]
        assert await page.evaluate("bellProbe().pack.selected") == "Witness book"
        x,y,_ = await page.evaluate("bellProbe().pack.screen[1]")
        await page.mouse.move((1+x)*480,(1-y)*325)
        await page.wait_for_function("bellProbe().pack.selected==='Courier bell'")
        feet = await page.evaluate("bellProbe().feet")
        await page.keyboard.down("w")
        await page.wait_for_timeout(400)
        await page.keyboard.up("w")
        assert await page.evaluate("bellProbe().feet") == feet
        screen = await page.evaluate("bellProbe().pack.screen[0]")
        await page.mouse.click((1+screen[0])*480,(1-screen[1])*325)
        assert await page.evaluate("bellProbe().pack.held") == "Witness book"
        await page.keyboard.press("e")
        assert await page.evaluate("bellProbe().book && !bellProbe().pack")
        await page.keyboard.press("j")
        await page.click("#pack-open")
        await page.click("#pack-next")
        await page.wait_for_function("!bellProbe().pack.turning")
        assert await page.evaluate("bellProbe().pack.names") == []
        await page.keyboard.press("Escape")
        ending = await page.evaluate("BELLWAKE.story.states.findIndex(s=>s.ending===2)")
        save = {"number":ending,"leaves":19,"gloamWatch":7,"gloamCoda":True,"muted":True,
                "pilgrimage":{"dungeon":31,"done":True}}
        # Exercise ordinary legacy progress bits, including the last two tool pockets.
        flags=await page.evaluate("BELLWAKE.works.flags")
        words=[0]*((len(flags)+29)//30)
        for flag in ["fenFork","rookWarden"]:
            word,bit=divmod(flags.index(flag),30)
            words[word] |= 1<<bit
        save["works"]={"badges":words[0],"furtherBadges":words[1:]}
        await page.evaluate("([key,value])=>localStorage.setItem(key,JSON.stringify(value))",[STORE,save])
        await page.reload()
        await page.click("#start"); await page.keyboard.press("i")
        assert await page.evaluate("bellProbe().pack.pages") == 8
        assert (await page.evaluate("bellProbe().pack.names"))[-2:] == ["Willa’s sounding fork","Pilot whistle"]
        x,y,_=await page.evaluate("bellProbe().pack.screen[5]")
        await page.mouse.click((1+x)*480,(1-y)*325)
        assert await page.evaluate("bellProbe().pack.held") == "Pilot whistle"
        await page.mouse.click((1+x)*480,(1-y)*325)
        if photo:
            await page.mouse.move(900,620)
            await page.wait_for_timeout(500)
            await page.screenshot(path=str(photo))

        await page.click("#pack-next")
        await page.wait_for_function("!bellProbe().pack.turning")
        assert len(await page.evaluate("bellProbe().pack.names")) == 4
        for index in range(6):
            await page.keyboard.press("ArrowRight")
            await page.wait_for_function("n=>!bellProbe().pack.turning && bellProbe().pack.dynamic===n",arg=min(6,32-index*6))
            assert await page.evaluate("i=>JSON.stringify(bellProbe().pack.names)===JSON.stringify(BELLWAKE.pilgrimage.dungeons.slice(i*6,i*6+6).map(d=>d.relic))",index)
        await page.keyboard.press("ArrowRight")
        await page.wait_for_function("!bellProbe().pack.turning")
        assert await page.evaluate("bellProbe().pack.index") == 0
        resident=await page.evaluate("bellProbe().gpu.geometries")
        for _ in range(3):
            await page.keyboard.press("ArrowLeft")
            await page.wait_for_function("!bellProbe().pack.turning && bellProbe().pack.dynamic===2")
            await page.keyboard.press("ArrowRight")
            await page.wait_for_function("!bellProbe().pack.turning && bellProbe().pack.index===0")
        assert await page.evaluate("bellProbe().gpu.geometries")==resident
        await page.close()
        print("Desktop: movement lock, mouse pickup, book use, empty and earned pockets, all 32 relic meshes and page wrap passed.",flush=True)
        page = await device_page(browser,url,{"number":0,"muted":True},errors,(520,340))
        await press(page,"thumbstick","left")
        await page.wait_for_function("!!bellProbe().pack")
        await page.evaluate("""() => {
          window.reach = (hand, point) => {
            const h=bellProbe().vrHead,f=bellProbe().vrForward,d=testDevice.position;
            const x=point[0]-h[0],z=point[2]-h[2], n=Math.hypot(f[0],f[2]);
            testDevice.controllers[hand].position.set(d.x+(-f[2]*x+f[0]*z)/n,d.y+point[1]-h[1],d.z-(f[0]*x+f[2]*z)/n);
          };
        }""")
        # Two resting hands over different pockets must leave the caption texture stable.
        await page.evaluate("reach('left',bellProbe().pack.targets[0]);reach('right',bellProbe().pack.targets[1])")
        await page.wait_for_timeout(600)
        stamp=await page.evaluate("bellProbe().pack.captionUpdates")
        await page.wait_for_timeout(600)
        assert await page.evaluate("bellProbe().pack.captionUpdates")==stamp
        for side, index, name in (("left",0,"Witness book"),("right",1,"Courier bell")):
            await page.evaluate("([s,i])=>reach(s,bellProbe().pack.targets[i])",[side,index])
            await page.evaluate("s=>testDevice.controllers[s].updateButtonValue('squeeze',1)",side)
            await page.wait_for_function("n=>bellProbe().pack?.held===n",arg=name)
            await page.evaluate("s=>{const p=testDevice.controllers[s].position;p.set(p.x,p.y+.14,p.z+.12)}",side)
            await page.wait_for_timeout(250)
            assert await page.evaluate("bellProbe().pack.inPalm")
            assert not any(await page.evaluate("bellProbe().planted"))
            if side=="right":
                await press(page,"trigger",side)
                await page.evaluate("testDevice.controllers.right.connected=false")
            else:
                await page.evaluate("testDevice.controllers.left.updateButtonValue('squeeze',0)")
            await page.wait_for_function("!bellProbe().pack.held")
        await page.evaluate("reach('left',bellProbe().pack.tabs[1])")
        await press(page,"squeeze","left")
        await page.wait_for_function("!bellProbe().pack.turning")
        assert await page.evaluate("bellProbe().pack.index") == 1
        await press(page,"thumbstick","left")
        assert await page.evaluate("!bellProbe().pack && !bellProbe().book && Math.hypot(bellProbe().releaseVelocity[0],bellProbe().releaseVelocity[2])<.01")
        await press(page,"thumbstick","left")
        await page.evaluate("testDevice.activeSession.end()")
        await page.wait_for_function("!bellProbe().vr && !bellProbe().pack")
        assert not errors,errors
        print("Quest input: both palms, grip release, tracking loss, physical tab, closing without launch, and session teardown passed.",flush=True)
        await browser.close()


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("url",help="Instrumented game page")
    parser.add_argument("--photo",type=Path)
    args=parser.parse_args()
    asyncio.run(run(args.url,args.photo))
