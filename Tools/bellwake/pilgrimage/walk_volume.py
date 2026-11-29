"""Time ordinary sprint, look and E inputs in one volume of a --test browser build.

Starts with a fixture at that volume's entrance. The independent planner supplies
known solutions. The runner does not teleport, alter the game clock, or jump
rooms. This measures a practiced route, not a first-time player's thinking time.
"""

import argparse
import base64
import gzip
import asyncio
import json
import hashlib
import tempfile
import os
import time
import sys
from itertools import pairwise
from pathlib import Path
from urllib.parse import urljoin
from playwright.async_api import async_playwright
from audit import plan
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
from vault_walkways import VAULT_PATHS


def navigation(volume, collisions):
    """Build collision-clear footpaths in the shipped room coordinate system."""
    grids = {}
    for art in {r["art"] for r in volume["rooms"]}:
        room = next(r for r in volume["rooms"] if r["art"] == art)
        field = room["kind"] == "field"
        vault = room["kind"] == "vault"
        if vault:
            directory = Path(
                os.getenv(
                    "BELLWAKE_VAULT_NAV",
                    Path(tempfile.gettempdir()) / "bellwake-vault-walk",
                )
            )
            name = directory / f"{art}.json"
            if not name.exists():
                raise FileNotFoundError(
                    f"Generate the walk maps with check_vaults.py --walk-maps {directory} before driving the vaults"
                )
            graph = json.loads(name.read_text())
            digest = hashlib.sha256(
                json.dumps(collisions[art], separators=(",", ":")).encode()
            ).hexdigest()
            if graph["collisionSHA256"] != digest:
                raise ValueError(
                    f"Walk map for {art} has different collision geometry from this build"
                )
            # Grid-cell centres may sit on the lip of a step or beneath the
            # overhanging bridge. Use the same wide walkways as the tracked
            # controller test, retaining the hash proof for the baked collider.
            corridors = VAULT_PATHS[int(art[-1])]
            nodes = list(dict.fromkeys(point for line in corridors for point in line))
            links = [set() for _ in nodes]
            for line in corridors:
                for a, b in pairwise(line):
                    left, right = nodes.index(a), nodes.index(b)
                    links[left].add(right)
                    links[right].add(left)
            grids[art] = dict(nodes=nodes, links=[sorted(row) for row in links])
            continue
        origin, step = (-volume["field"]["span"] / 2, 0.75) if field else (-8.25, 0.375)
        if room.get("road"):
            origin, step = -volume["relief"]["span"] / 2, 2.0
        size = round((-2 * origin) / step) + 1
        coords = origin + np.arange(size) * step
        blocked = np.zeros((size, size), dtype=bool)
        data = collisions[art]
        verts = np.array(data["pos"]).reshape(-1, 3)
        tris = verts[np.array(data["indices"]).reshape(-1, 3)]
        if field:
            normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
            tris = tris[normals[:, 1] < 0.65 * np.linalg.norm(normals, axis=1)]
        else:
            tris = tris[(tris[:, :, 1].max(1) > 0.18) & (tris[:, :, 1].min(1) < 1.68)]
        clearance = 0.83 if field else 0.39
        for tri in tris:
            # Work only on this triangle's bounds, important for the much larger fields.
            lo, hi = tri.min(axis=0), tri.max(axis=0)
            xmin, zmin = np.searchsorted(coords, [lo[0] - clearance, lo[2] - clearance])
            xmax, zmax = np.searchsorted(
                coords, [hi[0] + clearance, hi[2] + clearance], side="right"
            )
            if xmin >= xmax or zmin >= zmax:
                continue
            xx, zz = np.meshgrid(coords[xmin:xmax], coords[zmin:zmax])
            area = blocked[zmin:zmax, xmin:xmax]
            signs = []
            for a, b in zip(tri, np.roll(tri, -1, axis=0)):
                dx, dz = b[0] - a[0], b[2] - a[2]
                px, pz = xx - a[0], zz - a[2]
                t = np.clip((px * dx + pz * dz) / max(1e-8, dx * dx + dz * dz), 0, 1)
                area |= (px - t * dx) ** 2 + (pz - t * dz) ** 2 < clearance**2
                signs.append(dx * pz - dz * px)
            area |= (np.min(signs, axis=0) > 0.000001) | (
                np.max(signs, axis=0) < -0.000001
            )
        grids[art] = dict(
            origin=origin,
            step=step,
            size=size,
            map="".join("0" if x else "1" for x in blocked.ravel()),
        )
    return grids


DRIVE = """async ([room,type,index])=>{
 const frame=()=>new Promise(window.bellTestFrame || requestAnimationFrame), key=(event,code)=>dispatchEvent(new KeyboardEvent(event,{code}));
 const tap=()=>{key('keydown','KeyE');key('keyup','KeyE');};
 let probe=bellProbe(), lastFeet=probe.feet;
 const section=probe.pilgrimage.kind;const bucket=section==="vault"?"vault":section==="field"?"field":"chambers";
 if(probe.dialogue){tap();await frame();}
 if(!probe.pilgrimage||probe.pilgrimage.room!==room)throw Error('Unexpected room '+JSON.stringify(probe.pilgrimage));
 const target=type==='plate'?{position:[(index%3-1)*2.6,.09,Math.floor(index/3)*2.6],label:"Tile "+(index+1)}:probe.pilgrimage.targets.find(e=>e.type===type && e.index===index);
 if(!target)throw Error('Missing '+type+index+' in room '+room);
 const [x,y,z]=target.position, signHeight=y+(type==='door'?.4:type==='plate'?0:.29);
 const aim=(px,pz,py)=>{
  const p=bellProbe(), dx=px-p.feet[0],dz=pz-p.feet[2],angle=Math.atan2(-dx,-dz);
  const diff=Math.atan2(Math.sin(angle-p.yaw),Math.cos(angle-p.yaw));
  const tilt=py===undefined?0:Math.atan2(py-(p.feet[1]+1.36),Math.hypot(dx,dz));
  dispatchEvent(new PointerEvent('pointermove',{movementX:Math.round(-diff/.0035),movementY:Math.round((p.pitch-tilt)/.0035)}));
 };
 const acquired=()=>{const el=document.querySelector('#prompt');return !el.hidden && el.textContent===('E / trigger · '+(type==='door'?'Pass through to '+target.label.split(' · ').slice(1).join(' · '):target.label));};
 aim(x,z,signHeight);await frame();await frame();
 if(acquired()){tap();await frame();return;}
 const d=probe.pilgrimage.dungeon, r=BELLWAKE.pilgrimage.dungeons[d].rooms[room];
 const grid=window.walkMap[r.art];
 let at, nearest, neighbors, goal;
 if(grid.nodes){
  const {nodes,links}=grid;
  at=(i)=>nodes[i];
  nearest=(x,y,z)=>{let best=-1,cost=Infinity;for(let i=0;i<nodes.length;i++){
   const [a,b]=nodes[i],n=(a-x)**2+(b-z)**2;
   if(n<cost){cost=n;best=i;}
  }return best;};
  neighbors=(i)=>links[i];
  goal=type==='door'?r.doors[index]:r.stationFeet;
 }else{
  const {origin,step,size,map}=grid;
  at=(i)=>[origin+(i%size)*step,origin+Math.floor(i/size)*step];
  nearest=(x,y,z)=>{let best=-1,cost=Infinity;for(let i=0;i<map.length;i++)if(map[i]==='1'){
   const [a,b]=at(i),n=(a-x)**2+(b-z)**2;if(n<cost){best=i;cost=n;}
  }return best;};
  neighbors=(i)=>{const ns=[];for(const [a,b] of [[-1,0],[1,0],[0,-1],[0,1],[1,1],[1,-1],[-1,-1],[-1,1]]){
   if(i%size+a<0 || i%size+a>=size)continue;
   const k=i+b*size+a;if(map[k]==='1'&&map[i+a]==='1'&&map[i+b*size]==='1')ns.push(k);
  }return ns;};
  if(type==='door'&&r.road){
   // Read the overhead plaque from the road side of the gate. Standing
   // directly below it can exceed the player's normal vertical look limit.
   goal=[x,y,z-Math.sign(z)*1.9];
  }else goal=type==='door'?(r.kind==='field'?[x,y,z]:[x*.78,y,z*.78]):[x,y,z+1.65];
 }
 const start=nearest(probe.feet[0],probe.feet[1]-.26,probe.feet[2]),end=nearest(...goal);
 const parent=new Map([[start,null]]),q=[start];
 for(let j=0;j<q.length&&!parent.has(end);j++){
  const i=q[j];for(const k of neighbors(i))if(!parent.has(k)){parent.set(k,i);q.push(k);}
 }
 if(!parent.has(end))throw Error('Collision separates '+[start,end]+': '+target.label);
 const path=[];for(let k=end;k!==null;k=parent.get(k))path.push(at(k));
 path.reverse();const points=[];
 for(let j=0;j<path.length;j++){
  if(j===0||j===path.length-1||Math.abs(path[j][0]*2-path[j-1][0]-path[j+1][0])>.01||
     Math.abs(path[j][1]*2-path[j-1][1]-path[j+1][1])>.01)points.push(path[j]);
 }
 if(r.road)points.push([goal[0],goal[2]]);
 key('keydown','ShiftLeft');key('keydown','KeyW');
 try{
  for(const [gx,gz] of points){
   let frames=0, anchor=bellProbe().feet, lastMove=0;
   while(true){const p=bellProbe();
    const travelled=Math.hypot(...p.feet.map((x,i)=>x-lastFeet[i]));
    if(travelled>3)throw Error('Position jumped during normal walking in '+section+': '+lastFeet+' to '+p.feet);
    window.walkMeters[bucket]+=travelled;lastFeet=p.feet;
    if(Math.hypot(gx-p.feet[0],gz-p.feet[2])<.27)break;
    if(Math.hypot(p.feet[0]-anchor[0],p.feet[2]-anchor[2])>.1){lastMove=frames;anchor=p.feet;}
    if(frames-lastMove>125)throw Error('Feet stalled in room '+room+' target '+target.label+', '+p.feet+' to '+[gx,gz]);
    if(++frames>200+Math.ceil(15*Math.hypot(gx-probe.feet[0],gz-probe.feet[2])))throw Error('Walk blocked, room '+room+' target '+target.label+', '+p.feet+' to '+[gx,gz]);
    aim(gx,gz);await frame();}
  }
 }finally{key('keyup','KeyW');key('keyup','ShiftLeft');}
 aim(x,z,signHeight);await frame();await frame();
 if(!acquired())throw Error('No prompt for '+target.label+': '+document.querySelector('#prompt').textContent);
 tap();await frame();
}"""


async def walk_from_entry(page, volume, volume_index):
    """Traverse one already-open volume by normal game controls from its entrance."""
    actions = plan(volume).events
    art_ids = sorted({r["art"] for r in volume["rooms"]})

    async def collider(art):
        streamed, source = await page.evaluate(
            "a=>[BELLWAKE.streamed,BELLWAKE.pilgrimRooms[a]]", art
        )
        if streamed:
            response = await page.request.get(urljoin(page.url, source))
            if not response.ok:
                raise OSError(f"Could not load collider {art}: {response.status}")
            payload = await response.body()
            data = json.loads(
                gzip.decompress(payload) if payload[:2] == b"\x1f\x8b" else payload
            )
        else:
            data = json.loads(gzip.decompress(base64.b64decode(source)))
        return art, data["collision"]

    collisions = dict(await asyncio.gather(*(collider(art) for art in art_ids)))
    await page.evaluate(
        "nav=>{window.walkMap=nav;window.walkMeters={field:0,vault:0,chambers:0};}",
        navigation(volume, collisions),
    )
    viewport = page.viewport_size
    await page.mouse.move(viewport["width"] // 2, viewport["height"] // 2)
    await page.mouse.down()
    start = time.monotonic()
    await page.evaluate("""() => {
      const samples = window.walkFrameIntervals = [];
      let previous;
      const measure = time => {
        if(previous && time-previous < 1000) samples.push(time-previous);
        previous=time;window.walkFrameRequest=requestAnimationFrame(measure);
      };
      window.walkFrameRequest=requestAnimationFrame(measure);
    }""")
    phase_times = {"field": 0.0, "vault": 0.0, "road": 0.0}
    elapsed_expr = "id=>bellProbe().secondsByPlace[id]||0"
    initial_time = await page.evaluate(elapsed_expr, volume["id"])
    for n, (room, kind, i) in enumerate(actions):
        await page.wait_for_function("bellProbe().started && !bellProbe().busy")
        before = await page.evaluate("bellProbe().pilgrimage")
        current = volume["rooms"][room]
        phase = "road" if current.get("road") else current["kind"]
        outdoor = phase in phase_times
        if outdoor:
            start_field = await page.evaluate(elapsed_expr, volume["id"])
        await page.evaluate(DRIVE, [room, kind, i])
        if outdoor:
            phase_times[phase] += (
                await page.evaluate(elapsed_expr, volume["id"]) - start_field
            )
        if kind == "station" and current["kind"] == "vault":
            after = await page.evaluate("bellProbe().pilgrimage")
            item, switch = current["item"], current["switch"]
            if item >= 0 and not before["items"] & (1 << item):
                assert after["items"] == before["items"] | (1 << item)
            else:
                assert switch >= 0 and after["phases"] == before["phases"] ^ (
                    1 << switch
                )
        if kind == "plate":
            after = await page.evaluate("bellProbe().pilgrimage")
            frame = volume["trial"]["rounds"][before["round"]]["frames"][
                before["frame"]
            ]
            target = frame["next"][i]
            if target < 0:
                assert after["round"] == before["round"] + 1, (room, i, after)
            else:
                assert after["round"] == before["round"] and after["frame"] == target, (
                    room,
                    i,
                    after,
                )
        if kind == "site" and current.get("road"):
            after = await page.evaluate("bellProbe().pilgrimage")
            assert (after["job"], after["jobFrame"]) != (before["job"], before["jobFrame"])
        if kind == "site" and not current.get("road"):
            step = await page.evaluate("bellProbe().pilgrimage.surveyStep")
            assert step == before["surveyStep"] + 1, (n, step, before["surveyStep"])
        if kind == "station" and current["kind"] in (
            "clue",
            "machine",
            "workshop",
            "proof",
        ):
            after = await page.evaluate("bellProbe().pilgrimage")
            wing = current["wing"]
            flag = {
                "clue": "seen",
                "proof": "seals",
                "workshop": "worked",
                "machine": "tuned",
            }[current["kind"]]
            if current["kind"] in ("workshop", "machine"):
                key = "machines" if current["kind"] == "machine" else "followups"
                model = volume["wings"][wing][
                    "machine" if current["kind"] == "machine" else "followup"
                ]
                dest = model["states"][before[key][wing]]["next"][i]
                ok = (
                    after[key][wing] == dest if dest >= 0 else after[flag] & (1 << wing)
                )
            else:
                ok = bool(after[flag] & (1 << wing))
            if not ok:
                detail = await page.evaluate(
                    "({prompt:document.querySelector('#prompt').textContent,dialogue:bellProbe().dialogue,words:document.querySelector('#words').textContent})"
                )
                raise AssertionError(
                    f"Input {n}, {current['kind']} {i} failed: {detail}; before={before}, after={after}"
                )
        if kind == "site" or n % 20 == 0:
            print(n, len(actions), flush=True)
    await page.wait_for_function("!bellProbe().busy")
    actual = await page.evaluate(
        "()=>{const p=bellProbe();return {index:p.pilgrimage?.dungeon,seconds:p.secondsByPlace}}"
    )
    assert actual["index"] == volume_index + 1 or actual["index"] is None
    active = actual["seconds"][volume["id"]] - initial_time
    walked = await page.evaluate("window.walkMeters")
    frames = await page.evaluate("""() => {
      cancelAnimationFrame(window.walkFrameRequest);
      const samples=window.walkFrameIntervals.sort((a,b)=>a-b);
      const rank=f=>Math.round(samples[Math.min(samples.length-1,Math.floor(f*samples.length))]*100)/100;
      return {samples:samples.length,medianMs:rank(.5),p90Ms:rank(.90),
              overPhysicsStepLimit:samples.filter(ms=>ms>66).length};
    }""")
    return dict(
        frameIntervals=frames,
        walkedMeters={phase: round(meters, 2) for phase, meters in walked.items()},
        fieldActiveSeconds=round(phase_times["field"] + phase_times["road"], 2),
        returnRoadSeconds=round(phase_times["road"], 2),
        vaultActiveSeconds=round(phase_times["vault"], 2),
        indoorActiveSeconds=round(active - sum(phase_times.values()), 2),
        volume=volume["title"],
        index=volume_index,
        inputs=len(actions),
        wallSeconds=round(time.monotonic() - start, 2),
        activeSeconds=round(active, 2),
    )


async def run(args):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            executable_path=os.getenv("CHROME", "/usr/bin/chromium"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = await browser.new_page(viewport={"width": 384, "height": 216})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        await page.goto(args.url)
        volume = await page.evaluate("i=>BELLWAKE.pilgrimage.dungeons[i]", args.index)
        seed = dict(
            number=31,
            leaves=31,
            muted=True,
            pilgrimage=dict(active=True, dungeon=args.index, room=0),
        )
        await page.add_init_script(
            "localStorage.setItem('wizzard.bellwake.desktop.v1', "
            + json.dumps(json.dumps(seed))
            + ")"
        )
        response = await page.reload()
        bundle_hash = hashlib.sha256(await response.body()).hexdigest()
        await page.click("#start", timeout=90000)
        report = await walk_from_entry(page, volume, args.index)
        assert not errors, errors
        report["errors"] = errors
        report["bundleSHA256"] = bundle_hash
        print(json.dumps(report), flush=True)
        if args.output:
            args.output.write_text(json.dumps(report, indent=2) + "\n")
        await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("index", type=int)
    parser.add_argument("--output", type=Path)
    asyncio.run(run(parser.parse_args()))
