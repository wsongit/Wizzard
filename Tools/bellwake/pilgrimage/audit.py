"""Find and check a known-solution walk through the shipped Bellwake pilgrimage.

Reads only the player-facing game data. Use --replay to write the winning input
sequence for runtime checks, and --report to save the aggregate route costs.
"""

import argparse
import json
import hashlib
import re
from itertools import product
from functools import lru_cache
from heapq import heappop, heappush
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
from math import dist
from relief import shortest_walk
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / "Assets/Resources/Bellwake/Pilgrimage/Journey.json"
BASELINE = ROOT / "Documentation/Bellwake/harbour-playtest.json"
STAGES = ("clue", "machine", "workshop", "proof")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def board_solution(states, start, size):
    """Work backwards from actual terminal inputs, including recovery from mistakes."""
    require(0 <= start < len(states), "Initial state is outside the board")
    parents = [[] for _ in states]
    finish = deque()
    choices = {}
    for i, state in enumerate(states):
        require(len(state["next"]) == size, "Missing control")
        for button, target in enumerate(state["next"]):
            require(
                -1 <= target < len(states), f"Unknown mechanism destination {target}"
            )
            if target == -1:
                if i not in choices:
                    choices[i] = button
                    finish.append(i)
            else:
                parents[target].append((i, button))
    while finish:
        i = finish.popleft()
        for parent, button in parents[i]:
            if parent not in choices:
                choices[parent] = button
                finish.append(parent)
    require(len(choices) == len(states), "Some legal mechanism states can never finish")
    route = []
    i = start
    while i >= 0:
        button = choices[i]
        route.append(button)
        i = states[i]["next"][button]
    return route


def check_witness_lock(machine):
    """Deduce the only code from the posted clues and verify every wheel reading."""
    digits = "1234"
    clues = re.findall(r"([1-4]{3}): (\d)/(\d)", machine["rule"])
    require(clues, "Witness lock has no legible trial readings")
    solutions = []
    for candidate in product(digits, repeat=3):
        for guess, right, misplaced in clues:
            exact = sum(a == b for a, b in zip(guess, candidate))
            total = (Counter(guess) & Counter(candidate)).total()
            if (exact, total - exact) != (int(right), int(misplaced)):
                break
        else:
            solutions.append("".join(candidate))
    require(
        len(solutions) == 1,
        "Posted witness readings do not uniquely determine the code",
    )
    solution = solutions[0]
    for state in machine["states"]:
        code = re.fullmatch(r"Lock reads ([1-4]{3})\.", state["text"])
        require(code is not None, "Unreadable witness wheel")
        for i, target in enumerate(state["next"]):
            updated = list(code.group(1))
            updated[i] = digits[(digits.index(updated[i]) + 1) % 4]
            reading = "".join(updated)
            require(
                (target == -1) == (reading == solution),
                "Terminal code contradicts the posted trial readings",
            )
            if target >= 0:
                require(
                    machine["states"][target]["text"] == f"Lock reads {reading}.",
                    "Wheel label turns a different digit",
                )


def machine_solution(machine):
    require(
        len(machine["labels"]) == 3 and len(set(machine["labels"])) == 3,
        "A mechanism must expose three distinct controls",
    )
    require(all(s["text"] for s in machine["states"]), "Missing machine readout")
    if machine["labels"] == ["First wheel", "Second wheel", "Third wheel"]:
        check_witness_lock(machine)
    return board_solution(machine["states"], machine["start"], 3)


def trial_solution(round_):
    for state in round_["frames"]:
        require(
            len(state["tiles"]) == 9
            and all(c in "0123456789abcdefABCDEF" for c in state["tiles"]),
            "Invalid glyph floor",
        )
    return board_solution(round_["frames"], round_["start"], 9)


def passages(rooms, start, seals):
    routes = {start: ()}
    todo = deque([start])
    while todo:
        current = todo.popleft()
        r = rooms[current]
        for direction, other in enumerate(r["links"]):
            if other < 0 or other in routes or r["locks"][direction] & ~seals:
                continue
            routes[other] = (*routes[current], direction)
            todo.append(other)
    return routes


def vault_solution(volume, trial, altar):
    """Visit the post-trial switch sectors with a full phase and inventory state."""
    rooms = volume["rooms"]
    start = (trial, volume["vault"]["initial"], 0)
    sectors = {i for i, room in enumerate(rooms) if room["kind"] == "vault"}
    require(sectors, "Vault data needs physical vault sectors")
    for room_id in sectors:
        room = rooms[room_id]
        require(
            len(room["doors"])
            == len(room["phaseMasks"])
            == len(room["phaseValues"])
            == 4,
            "Vault sector is missing an arch coordinate or phase rule",
        )
        require(
            all(
                isinstance(bit, int) and bit >= -1
                for bit in (room["switch"], room["item"])
            ),
            "Invalid vault mechanism bit",
        )
        require(room["item"] < 3, "Unexpected vault item bit")
        for i, other in enumerate(room["links"]):
            if other in sectors:
                require(
                    all(
                        room[key][i] == rooms[other][key][(i + 2) % 4]
                        for key in ("phaseMasks", "phaseValues")
                    ),
                    "Vault phase rule differs on the back of an arch",
                )
        require(
            all(
                value & ~mask == 0
                for mask, value in zip(room["phaseMasks"], room["phaseValues"])
            ),
            "Impossible phase requirement",
        )
    queue = deque([start])
    paths = {start: None}
    reverse = {}
    terminal = []
    while queue:
        state = queue.popleft()
        room_id, phase, items = state
        room = rooms[room_id]
        if room_id == altar:
            terminal.append(state)
            continue
        edges = []
        if room_id in sectors:
            item, switch = room["item"], room["switch"]
            if item >= 0 and not items & (1 << item):
                edges.append(((room_id, phase, items | (1 << item)), ("station", 1)))
            elif switch >= 0:
                edges.append(((room_id, phase ^ (1 << switch), items), ("station", 1)))
        for direction, other in enumerate(room["links"]):
            if other not in sectors and other not in (trial, altar):
                continue
            if other == altar and items != 7:
                continue
            if (
                room_id in sectors
                and phase & room["phaseMasks"][direction]
                != room["phaseValues"][direction]
            ):
                continue
            edges.append(((other, phase, items), ("door", direction)))
        for target, action in edges:
            reverse.setdefault(target, set()).add(state)
            if target not in paths:
                paths[target] = (state, action)
                queue.append(target)
    require(terminal, "Vault relic unreachable from the trial")
    recoverable = set(terminal)
    queue.extend(terminal)
    while queue:
        for prior in reverse.get(queue.popleft(), ()):
            if prior not in recoverable:
                recoverable.add(prior)
                queue.append(prior)
    require(
        len(recoverable) == len(paths),
        "Some reachable switch-vault states cannot finish",
    )
    require(sectors <= {state[0] for state in paths}, "Vault sector unreachable")
    current = terminal[0]
    actions = []
    while paths[current]:
        previous, (kind, index) = paths[current]
        actions.append([previous[0], kind, index])
        current = previous
    return actions[::-1], len(paths)


@dataclass
class VolumePlan:
    events: list
    paths: list
    tests: int
    words: int
    order: list
    rounds: list
    vault_states: int


def plan(volume):
    wings, rooms = volume["wings"], volume["rooms"]
    full = (1 << len(wings)) - 1
    require(rooms[0]["kind"] == "entry", "The initial room must be an entry")
    sites = [{} for _ in wings]
    altars = []
    trial_sites = []
    has_trial = "trial" in volume
    coords = {(r["x"], r["z"]) for r in rooms}
    require(len(coords) == len(rooms), "Two chambers occupy the same map square")
    bearings = ((0, -1), (1, 0), (0, 1), (-1, 0))
    for i, r in enumerate(rooms):
        if r["kind"] in STAGES:
            wing = r["wing"]
            require(0 <= wing < len(wings), f"Unknown wing {wing}")
            require(
                r["kind"] not in sites[wing], f"Duplicate {r['kind']} in wing {wing}"
            )
            sites[wing][r["kind"]] = i
        if r["kind"] == "trial":
            trial_sites.append(i)
        if r["kind"] == "altar":
            altars.append(i)
        require(
            len(r["links"]) == len(r["locks"]) == 4, f"Four bearings expected in {i}"
        )
        for direction, other in enumerate(r["links"]):
            lock = r["locks"][direction]
            require(
                0 <= lock <= full and -1 <= other < len(rooms), f"Invalid arch at {i}"
            )
            if other >= 0:
                dx, dz = bearings[direction]
                require(
                    (rooms[other]["x"], rooms[other]["z"])
                    == (r["x"] + dx, r["z"] + dz),
                    f"Map and doorway direction disagree at {i} / {other}",
                )
                opposite = (direction + 2) % 4
                require(
                    rooms[other]["links"][opposite] == i,
                    f"Missing return arch {i} → {other}",
                )
                require(
                    rooms[other]["locks"][opposite] == lock,
                    f"Door lock disagrees in {i} / {other}",
                )
    require(len(altars) == 1, "Each volume needs one altar")
    require(
        len(trial_sites) == int(has_trial), "Capstone room disagrees with its ruleset"
    )
    ends = trial_sites + altars
    for wing in sites:
        require(set(wing) == set(STAGES), f"Wing is missing a station: {wing}")

    # A bitmask records completed hearings. Reversible corridors let us collect
    # earlier evidence in any order without losing access. Test every reachable
    # seal order, including orders different from the chosen walkthrough.
    paths = {}

    def route(start, mask, end):
        pair = (start, mask)
        if pair not in paths:
            paths[pair] = passages(rooms, start, mask)
        return paths[pair].get(end)

    end_states = {0: {0: (0, ())}}
    for mask in range(full + 1):
        if mask not in end_states or mask == full:
            continue
        for here, (doors_used, order) in end_states[mask].items():
            choices = 0
            for i, site in enumerate(sites):
                if mask & (1 << i):
                    continue
                at, cost = here, doors_used
                for stage in STAGES:
                    segment = route(at, mask, site[stage])
                    if segment is None:
                        break
                    cost += len(segment)
                    at = site[stage]
                else:
                    choices += 1
                    alternatives = end_states.setdefault(mask | 1 << i, {})
                    if at not in alternatives or cost < alternatives[at][0]:
                        alternatives[at] = (cost, (*order, i))
            require(choices, f"Seal mask {mask} cannot progress from room {here}")
    require(full in end_states, "No route earns every seal")
    options = []
    for here, (doors_used, order) in end_states[full].items():
        final = route(here, full, ends[0])
        require(final is not None, "Final altar remains locked")
        options.append((doors_used + len(final), order))
    _, order = min(options)
    require(len(passages(rooms, 0, full)) == len(rooms), "Unreachable mapped room")
    solutions, tests, words = [], 0, 0
    for wing in wings:
        require(
            len(wing["options"]) == 3
            and len(set(wing["options"])) == 3
            and 0 <= wing["answer"] < 3,
            f"Invalid choices in {wing['name']}",
        )
        machines = [wing["machine"], wing["followup"]]
        solutions.append([machine_solution(machine) for machine in machines])
        tests += sum(len(machine["states"]) for machine in machines)
        # Count the fixed prompts once. Dynamic machine readouts and repeated visits vary by player.
        words += sum(
            len(part.split())
            for part in (
                wing["observation"],
                wing["question"],
                wing["result"],
                *wing["options"],
                *(machine["rule"] for machine in machines),
            )
        )
    words += sum(len(volume[k].split()) for k in ("intro", "ending"))

    field = volume.get("field")
    if field:
        require(
            sum(r["kind"] == "field" and not r.get("road") for r in rooms) == 1, "Field quest needs one room"
        )
        ids = field["route"]
        require(
            len(ids) >= 3
            and len(set(ids)) == len(ids)
            and all(isinstance(i, int) and 0 <= i < len(field["sites"]) for i in ids),
            "Unknown survey site",
        )
        require(
            len(field["clues"]) == len(ids) == len(field["records"]),
            "Survey steps need clues and records",
        )
        for i in ids:
            point = field["sites"][i]["point"]
            require(
                len(point) == 3
                and max(abs(point[0]), abs(point[2])) <= field["span"] / 2,
                "Survey site beyond field",
            )
        words += sum(len(part.split()) for part in [*field["clues"], *field["records"]])
    here = mask = 0
    surveyed = relieved = False
    events = []

    def travel(destination):
        nonlocal here, surveyed, relieved
        for direction in route(here, mask, destination):
            events.append([here, "door", direction])
            here = rooms[here]["links"][direction]
            if rooms[here].get("road") and not relieved:
                events.extend([here, "site", i] for i in shortest_walk(volume["relief"])[1])
                relieved = True
            elif field and not surveyed and rooms[here]["kind"] == "field" and not rooms[here].get("road"):
                events.extend([here, "site", i] for i in field["route"])
                surveyed = True

    for i in order:
        wing = wings[i]
        for stage, buttons in zip(STAGES, ([1], *solutions[i], [wing["answer"]])):
            travel(sites[i][stage])
            events.extend([here, "station", button] for button in buttons)
        mask |= 1 << i
    round_routes = []
    if has_trial:
        travel(trial_sites[0])
        trials = volume["trial"]["rounds"]
        require(len(trials) == 3, "Expected three floor rounds per volume")
        for trial in trials:
            buttons = trial_solution(trial)
            round_routes.append(buttons)
            events.extend([here, "plate", button] for button in buttons)
            words += len(trial["rule"].split())
        words += len(volume["trial"]["intro"].split())
    vault_states = 0
    if volume.get("vault"):
        sector_route, vault_states = vault_solution(volume, here, altars[0])
        events.extend(sector_route)
        here = altars[0]
    else:
        travel(altars[0])
    events.append([here, "station", 1])
    return VolumePlan(
        events, solutions, tests, words, list(order), round_routes, vault_states
    )


def approach_distance(volume, events):
    # Points on the open floor with every plaque in interaction range. Movement
    # between these points is an estimate: real players can turn in place or detour.
    position = (0, 6.2)
    gates = ((0, -9.25), (9.25, 0), (0, 9.25), (-9.25, 0))
    desks = ((-3, -3), (0, -4), (3, -3))

    def interaction(r, action, button):
        if r["kind"] == "field":
            field = volume["relief"] if r.get("road") else volume["field"]
            p = (
                field["sites"][button]["point"]
                if action == "site"
                else field[
                    "south"
                    if r["links"][button] == r.get("southLink", 0)
                    else "north"
                ]
            )
            return (p[0], p[2])
        if r["kind"] == "vault":
            p = r["doors"][button] if action == "door" else r["station"]
            return (p[0], p[2])
        if action == "door":
            x, z = gates[button]
            return (x * 0.76, z * 0.76)
        if r["kind"] == "trial":
            return ((button % 3 - 1) * 2.6, (button // 3) * 2.6)
        x, z = desks[button]
        return (x, z + 1.65)

    indoor = outdoor = vault = 0
    for room, action, button in events:
        r = volume["rooms"][room]
        point = interaction(r, action, button)
        distance = dist(position, point)
        if r["kind"] == "field":
            outdoor += distance
        elif r["kind"] == "vault":
            vault += distance
        else:
            indoor += distance
        position = point
        if action == "door":
            dest = volume["rooms"][r["links"][button]]
            reverse = (button + 2) % 4
            x, z = interaction(dest, "door", reverse)
            if dest["kind"] == "vault":
                dx, dz = ((0, 1), (-1, 0), (0, -1), (1, 0))[reverse]
                x, z = x + dx * 2.25, z + dz * 2.25
            position = x, z
    return round(indoor), round(outdoor), round(vault)


def vault_walk_cost(directory):
    """Distance on the same multi-level, capsule-clear walk graph as the physical driver."""

    @lru_cache(maxsize=None)
    def graph(art):
        data = json.loads((directory / (art + ".json")).read_text())
        mesh = ROOT / "Assets/Resources/Bellwake/Pilgrimage/Art" / (art + ".json")
        require(
            hashlib.sha256(mesh.read_bytes()).hexdigest() == data["renderJSONSHA256"],
            f"Stale Blender walk graph for {art}",
        )
        return data["nodes"], data["links"]

    @lru_cache(maxsize=None)
    def cost(art, a, b):
        nodes, links = graph(art)

        def nearest(p):
            x, y, z = p
            return min(
                range(len(nodes)),
                key=lambda i: (
                    (x - nodes[i][0]) ** 2
                    + 4 * (y - nodes[i][1]) ** 2
                    + (z - nodes[i][2]) ** 2
                ),
            )

        start, end = nearest(a), nearest(b)
        distances = {start: 0.0}
        queue = [(0.0, start)]
        while queue:
            distance, i = heappop(queue)
            if i == end:
                return distance
            if distance > distances[i]:
                continue
            for n in links[i]:
                total = distance + dist(nodes[n], nodes[i])
                if total < distances.get(n, float("inf")):
                    distances[n] = total
                    heappush(queue, (total, n))
        raise ValueError(f"Unreachable vault marker in {art}: {a} → {b}")

    def volume_cost(volume, events):
        meters = 0
        here = None
        rooms = volume["rooms"]
        for room, action, button in events:
            r = rooms[room]
            if r["kind"] == "vault":
                point = tuple(
                    r["doors"][button] if action == "door" else r["stationFeet"]
                )
                meters += cost(r["art"], here, point)
                here = point
            if action == "door":
                to = rooms[r["links"][button]]
                if to["kind"] == "vault":
                    rev = (button + 2) % 4
                    x, y, z = to["doors"][rev]
                    dx, dz = ((0, 1), (-1, 0), (0, -1), (1, 0))[rev]
                    here = (x + 2.25 * dx, y, z + 2.25 * dz)
        return round(meters)

    return volume_cost


def audit(content, walk_maps=None):
    dungeons = content["dungeons"]
    require(dungeons, "Empty campaign")
    logs, stats, all_moves = [], [], []
    vault_walk = vault_walk_cost(walk_maps) if walk_maps else None
    for d in dungeons:
        try:
            result = plan(d)
        except (ValueError, KeyError, IndexError) as error:
            raise ValueError(f"{d['title']}: {error}") from error
        moves = [len(path) for wing in result.paths for path in wing]
        all_moves.extend(moves)
        logs.append(result.events)
        counts = Counter(event[1] for event in result.events)
        indoor, outdoor, vault = approach_distance(d, result.events)
        stats.append(
            dict(
                title=d["title"],
                rooms=len(d["rooms"]),
                wings=len(d["wings"]),
                gates=counts["door"],
                plateInputs=counts["plate"],
                machineInputs=sum(moves),
                machines=len(moves),
                floorRounds=len(result.rounds),
                floorInputs=sum(map(len, result.rounds)),
                modeledIndoorMeters=indoor,
                surveyStraightLineMeters=outdoor,
                vaultSectors=sum(r["kind"] == "vault" for r in d["rooms"]),
                vaultStates=result.vault_states,
                vaultStraightLineMeters=vault,
                surveyInputs=counts["site"],
                testedFloorFrames=sum(
                    len(q["frames"]) for q in d.get("trial", {}).get("rounds", [])
                ),
                stationInputs=counts["station"],
                testedMachineStates=result.tests,
                inferredWitnessCodes=sum(
                    w[k]["labels"] == ["First wheel", "Second wheel", "Third wheel"]
                    for w in d["wings"]
                    for k in ("machine", "followup")
                ),
                fixedPromptWords=result.words,
                sealOrder=result.order,
            )
        )
        if vault_walk:
            stats[-1]["vaultWalkGraphMeters"] = vault_walk(d, result.events)
    totals = {
        k: sum(row[k] for row in stats)
        for k in stats[0]
        if k not in ("title", "sealOrder")
    }
    baseline = json.loads(BASELINE.read_text())["timedRoutes"]
    seconds = [r["firstEndingActiveSeconds"] for r in baseline]
    target = [
        round((hours * 3600 - base) / (60 * totals["wings"]), 2)
        for hours, base in ((25, max(seconds)), (35, min(seconds)))
    ]
    report = dict(
        volumes=len(dungeons),
        **totals,
        shortestMachineInputs={
            "min": min(all_moves),
            "median": median(all_moves),
            "max": max(all_moves),
        },
        routeMethod="Data solver, with shortest machine and trial inputs. Visits each wing's clue, first machine, second machine and hearing before the next wing. Optimizes door counts under that constraint.",
        priorEditionActiveHours=[round(t / 3600, 3) for t in seconds],
        additionalMinutesPerWingToReach25to35Hours=target,
        perVolume=stats,
    )
    return report, logs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("content", nargs="?", type=Path, default=CONTENT)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument(
        "--walk-maps",
        type=Path,
        help="Include distance on exported multi-level vault collision graphs",
    )
    args = parser.parse_args()
    report, replay = audit(json.loads(args.content.read_text()), args.walk_maps)
    if args.replay:
        args.replay.write_text(json.dumps(replay, separators=(",", ":")) + "\n")
    if args.report:
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "perVolume"}, indent=2))


if __name__ == "__main__":
    main()
