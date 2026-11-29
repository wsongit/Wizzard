"""Compile the authored watershed journey into one ruleset for Unity and WebXR."""

import json
from pathlib import Path
import random
import re

import east
import west
from relief import commission
from boards import trial
from surveys import SURVEYS
from vaults import build_vault
from specialists import SPECIALISTS
from mechanisms import MACHINES
from workshops import WORKSHOPS

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Assets/Resources/Bellwake/Pilgrimage/Journey.json"
DIR = ((0, -1), (1, 0), (0, 1), (-1, 0))
TIERS = (0, 0, 1, 2, 12, 12)
MACHINE_HALLS = dict(
    sluice="Metering cistern",
    lantern="Shutter gallery",
    balance="Weight loft",
    weave="Shuttle bench",
    tide="Pilot chart",
    chime="Answering chimes",
)
ADVANCED = dict(
    ferryman="Crossing model",
    code="Witness lock",
    starwatch="Mirror survey",
    calibrate="Testing scales",
    prism="Signal mirrors",
    exchange="Yard switchboard",
)


def room_plan(dungeon, rng):
    # Six adjacent wards form a branching floor plan. Every chamber has a working
    # purpose; local loops provide short returns after an observation is made.
    unused = {(x, z) for x in range(3) for z in range(2)}
    order = [rng.choice(sorted(unused))]
    unused.remove(order[0])
    while unused:
        frontier = sorted(
            cell
            for cell in unused
            if any(abs(x - cell[0]) + abs(z - cell[1]) == 1 for x, z in order)
        )
        next_cell = rng.choice(frontier)
        order.append(next_cell)
        unused.remove(next_cell)
    cells = {}
    rooms = []

    def put(cell, kind, wing, name):
        i = len(rooms)
        cells[cell] = i
        rooms.append(
            dict(
                name=name,
                kind=kind,
                wing=wing,
                art=dungeon["region"] + str(rng.randrange(4)),
                x=cell[0],
                z=cell[1],
                links=[-1] * 4,
                locks=[0] * 4,
            )
        )
        return i

    def connect(a, b, mask=0):
        dx = rooms[b]["x"] - rooms[a]["x"]
        dz = rooms[b]["z"] - rooms[a]["z"]
        direction = DIR.index((dx, dz))
        opposite = (direction + 2) % 4
        rooms[a]["links"][direction] = b
        rooms[b]["links"][opposite] = a
        rooms[a]["locks"][direction] = rooms[b]["locks"][opposite] = mask

    def outside(ward):
        x, z = ward
        return ((2 * x + rng.randrange(2)), -1 if z == 0 else 4)

    field_cell = outside(order[0])
    outward = -1 if field_cell[1] < 0 else 1
    entry = (field_cell[0], field_cell[1] + outward)
    put(entry, "entry", -1, dungeon["title"])
    field = put(field_cell, "field", -1, dungeon["field"]["title"])
    rooms[field]["art"] = dungeon["region"] + "Field"
    connect(0, field)
    for w, (wx, wz) in enumerate(order):
        region = dungeon["wings"][w]
        spaces = [(2 * wx + i, 2 * wz + j) for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]]
        rng.shuffle(spaces)
        for cell, kind, title in zip(
            spaces,
            ("clue", "machine", "workshop", "proof"),
            (
                region["source"],
                MACHINE_HALLS[region["mechanism"]],
                region["bench"],
                region["name"],
            ),
        ):
            put(cell, kind, w, title)
        # Open three or four sides of the local square. Its fourth door varies by site.
        a, b, c, d = [
            cells[(wx * 2 + i, wz * 2 + j)] for i, j in [(0, 0), (0, 1), (1, 1), (1, 0)]
        ]
        pairs = [(a, b), (b, c), (c, d), (d, a)]
        if rng.randrange(3):
            pairs.pop(rng.randrange(4))
        for a, b in pairs:
            connect(a, b)
        adj = []
        for (x, z), a in cells.items():
            if rooms[a]["wing"] != w:
                continue
            for dx, dz in DIR:
                b = cells.get((x + dx, z + dz))
                if b is not None and rooms[b]["wing"] < w and rooms[b]["wing"] >= 0:
                    adj.append((a, b))
        if adj:
            rng.shuffle(adj)
            # A new ward can always be reached from an earlier ward. Consecutive
            # tiers use distinct locks; shortcuts across tiers inherit the same seal.
            for a, b in adj[: rng.randint(1, min(3, len(adj)))]:
                connect(a, b, TIERS[w])
    end = outside(order[-1])
    trial_room = put(end, "trial", -1, dungeon["trial"]["rounds"][0]["name"])
    outward = -1 if end[1] < 0 else 1
    altar = put((end[0], end[1] + outward), "altar", -1, dungeon["relic"])
    connect(trial_room, altar, 63)
    for cell, id, mask in ((field_cell, field, 0), (end, trial_room, 63)):
        next_z = 0 if cell[1] < 0 else 3
        connect(id, cells[cell[0], next_z], mask)
    return rooms


def extend_vault(dungeon, number, layouts):
    """Place the phase network beyond the trial, preserving cardinal door pairs."""
    vault = build_vault(dungeon["region"], number, 8125)
    nodes = vault.pop("nodes")
    first, last = vault.pop("start"), vault.pop("exit")
    rooms = dungeon["rooms"]
    threshold = next(i for i, r in enumerate(rooms) if r["kind"] == "trial")
    altar = next(i for i, r in enumerate(rooms) if r["kind"] == "altar")
    outward = rooms[threshold]["links"].index(altar)
    assert outward in (0, 2)
    sign = 1 if outward == 0 else -1
    dx = rooms[threshold]["x"] - nodes[first]["x"]
    dz = rooms[threshold]["z"] - sign * (1 + nodes[first]["z"])
    base = len(rooms)
    for node in nodes:
        art = dungeon["region"] + "Vault" + str(node["art"])
        geometry = layouts[art]
        room = dict(
            kind="vault",
            wing=-1,
            name=node["name"],
            text=node["text"],
            art=art,
            x=dx + node["x"],
            z=dz + sign * node["z"],
            switch=node["switch"],
            item=node["item"],
            links=[-1] * 4,
            locks=[0] * 4,
            phaseMasks=[0] * 4,
            phaseValues=[0] * 4,
            **geometry,
        )
        room["doorPoints"] = [{"point": p} for p in room["doors"]]
        for direction, destination in enumerate(node["paths"]):
            if destination < 0:
                continue
            side = 2 - direction if outward == 2 and direction in (0, 2) else direction
            room["links"][side] = base + destination
            room["phaseMasks"][side] = node["masks"][direction]
            room["phaseValues"][side] = node["values"][direction]
        rooms.append(room)
    back = (outward + 2) % 4
    assert (
        rooms[base + first]["links"][back] == rooms[base + last]["links"][outward] == -1
    )
    rooms[threshold]["links"][outward] = base + first
    rooms[base + first]["links"][back] = threshold
    rooms[base + first]["locks"][back] = rooms[threshold]["locks"][outward]
    rooms[base + last]["links"][outward] = altar
    rooms[altar]["links"][back] = base + last
    rooms[base + last]["locks"][outward] = rooms[altar]["locks"][back]
    rooms[altar]["x"] = rooms[base + last]["x"]
    rooms[altar]["z"] = rooms[base + last]["z"] - sign
    dungeon["vault"] = vault


def open_return_road(d, number, geography):
    rooms = d["rooms"]
    entry, field = rooms[:2]
    direction = next(i for i, link in enumerate(field["links"]) if link > 0)
    back = (direction + 2) % 4
    next_room = field["links"][direction]
    index = len(rooms)
    district = commission(number, d["region"], geography)
    d["relief"] = district
    road = dict(name=district["title"], kind="field", road=True, southLink=1,
                art=d["region"]+"Return", wing=-1, links=[-1]*4, locks=[0]*4,
                x=field["x"], z=field["z"])
    for room in (entry, field):
        room["x"] += DIR[back][0]
        room["z"] += DIR[back][1]
    road["links"][direction], road["links"][back] = next_room, 1
    rooms[next_room]["links"][back] = field["links"][direction] = index
    rooms.append(road)


def compile_journey():
    result = []
    vault_sites = json.loads((OUT.parent / "Art/VaultSites.json").read_text())
    sites = json.loads((OUT.parent / "SurveySites.json").read_text())
    roads = json.loads((OUT.parent / "ReturnSites.json").read_text())
    for number, source in enumerate([*west.DUNGEONS, *east.DUNGEONS]):
        d = {
            **source,
            "id": re.sub("[^a-z0-9]+", "-", source["title"].lower()).strip("-"),
            "wings": [],
        }
        rng = random.Random(90327 + number)
        order = list(WORKSHOPS)
        rng.shuffle(order)
        for j, wing in enumerate(source["wings"]):
            difficulty = (number // 8) + (j >= 4)
            advanced = order[j]
            bench, model = ADVANCED[advanced.__name__], advanced.__name__
            if (number + j) % 3 == 2:
                advanced, bench, model = SPECIALISTS[
                    (number + j // 3) % len(SPECIALISTS)
                ]
            row = dict(
                wing,
                bench=bench,
                machine=MACHINES[wing["mechanism"]](rng, difficulty),
                followup=advanced(rng, difficulty),
            )
            row["machine"]["model"] = wing["mechanism"]
            row["followup"]["model"] = model
            sequence = [0, 1, 2]
            random.Random(47121 + number * 6 + j).shuffle(sequence)
            row["options"] = [wing["options"][n] for n in sequence]
            row["answer"] = sequence.index(wing["answer"])
            d["wings"].append(row)
        d["field"] = {**sites[d["region"]], **SURVEYS[d["id"]]}
        d["trial"] = trial(d["region"], number, random.Random(54117 + number))
        d["rooms"] = room_plan(d, rng)
        extend_vault(d, number, vault_sites)
        open_return_road(d, number, roads[d["region"]])
        result.append(d)
    return dict(version=1, dungeons=result)


def write_relic_album(dungeons):
    """The morning market can read the small album without loading the room catalogue."""
    letters = json.loads(Path(__file__).with_name("letters.json").read_text())
    if len(letters) * 8 != len(dungeons):
        raise ValueError("Each watershed act needs its closing letter")
    entries = []
    for i, dungeon in enumerate(dungeons):
        entry = {k: dungeon[k] for k in ("relic", "keeper", "ending")}
        if (i + 1) % 8 == 0:
            entry["letter"] = letters[i // 8]
        entries.append(entry)
    OUT.with_name("RelicAlbum.json").write_text(
        json.dumps({"entries": entries}, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    data = compile_journey()
    if len(data["dungeons"]) != 32:
        raise ValueError("Expected all 32 authored dungeons")
    OUT.parent.mkdir(exist_ok=True, parents=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    write_relic_album(data["dungeons"])
    print(
        f"Compiled {len(data['dungeons'])} dungeons to {OUT.name} ({OUT.stat().st_size:,} bytes)"
    )
