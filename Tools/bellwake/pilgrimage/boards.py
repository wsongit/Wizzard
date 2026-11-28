"""Three small spatial puzzles at each pilgrimage altar. Frames use the shared 4×4 sign atlas."""

from collections import deque
from itertools import combinations

NORTH, EAST, SOUTH, WEST = range(4)
DIRECTIONS = ((0, -1), (1, 0), (0, 1), (-1, 0))
CELLS = tuple(range(9))


def step(cell, direction):
    dx, dy = DIRECTIONS[direction]
    x, y = cell % 3 + dx, cell // 3 + dy
    return 3 * y + x if 0 <= x < 3 and 0 <= y < 3 else None


def direction_to(a, b):
    for d in range(4):
        if step(a, d) == b:
            return d
    raise ValueError(f"Not neighbours: {a}, {b}")


def graph(initial, moves, draw, accept, rng, minimum, *, fixed_start=False):
    """Emit reachable unfinished frames. A move into a completed board emits -1."""
    states = [initial]
    indices = {initial: 0}
    frames = []
    predecessors = [[]]
    distance = {}
    for i, state in enumerate(states):
        following = []
        for dest in moves(state):
            if accept(dest):
                following.append(-1)
                distance[i] = 1
                continue
            if dest not in indices:
                indices[dest] = len(states)
                states.append(dest)
                predecessors.append([])
            j = indices[dest]
            following.append(j)
            if i != j:
                predecessors[j].append(i)
        assert len(following) == 9
        frames.append({"tiles": draw(state), "next": following})
    queue = deque(distance)
    while queue:
        j = queue.popleft()
        for i in predecessors[j]:
            if i not in distance:
                distance[i] = distance[j] + 1
                queue.append(i)
    if len(distance) != len(frames):
        return None
    possible = [
        i for i, d in distance.items() if d >= minimum and (not fixed_start or i == 0)
    ]
    if possible:
        return {"start": rng.choice(possible), "frames": frames}
    return None


def coast(rng, rank, round_no):
    nbuoys = min(3, 1 + (round_no > 0) + (rank >= 3))
    rocks = set(rng.sample(CELLS, rng.randrange(1, min(4, 7 - nbuoys))))
    start, dock, *buoys = rng.sample(sorted(set(CELLS) - rocks), nbuoys + 2)
    bits = {c: 1 << i for i, c in enumerate(buoys)}
    initial = (start, (1 << nbuoys) - 1)
    routes = {}
    for c in set(CELLS) - rocks:
        routes[c] = {}
        for direction in range(4):
            end, removed = c, 0
            nxt = step(end, direction)
            while nxt is not None and nxt not in rocks:
                end = nxt
                removed |= bits.get(end, 0)
                nxt = step(end, direction)
            routes[c][direction] = (end, removed)

    def moves(s):
        here, todo = s
        for tile in CELLS:
            if (
                tile == here
                or tile in rocks
                or (tile % 3 != here % 3 and tile // 3 != here // 3)
            ):
                yield s
            else:
                d = (
                    (EAST if tile > here else WEST)
                    if tile // 3 == here // 3
                    else (SOUTH if tile > here else NORTH)
                )
                # Clicking the far side of a reef cannot send the skiff through it.
                end, removed = routes[here][d]
                if abs(tile - here) > abs(end - here):
                    yield s
                else:
                    yield end, todo & ~removed

    def draw(s):
        boat, todo = s
        return "".join(
            "2"
            if c == boat
            else "1"
            if c in rocks
            else "3"
            if c == dock
            else "4"
            if bits.get(c, 0) & todo
            else "0"
            for c in CELLS
        )

    data = graph(
        initial,
        moves,
        draw,
        lambda s: s == (dock, 0),
        rng,
        3 + round_no + rank // 3,
        fixed_start=True,
    )
    return (
        data,
        "Tap a clear square in the skiff’s row or column. It slides to the next rock or edge. Pass every amber buoy, then stop on the anchor.",
    )


CORNERS = ((NORTH, EAST), (EAST, SOUTH), (SOUTH, WEST), (WEST, NORTH))
FIXED_PIPES = {(NORTH, SOUTH): "9", (EAST, WEST): "A"}


def vine_layouts():
    paths = []

    def trace(path):
        if len(path) >= 5:
            bends, pipes = {}, {}
            for prev, here, nxt in zip(path, path[1:], path[2:]):
                edges = tuple(
                    sorted((direction_to(here, prev), direction_to(here, nxt)))
                )
                if edges in FIXED_PIPES:
                    pipes[here] = FIXED_PIPES[edges]
                else:
                    bends[here] = next(
                        i for i, sides in enumerate(CORNERS) if set(sides) == set(edges)
                    )
            # Endpoints each have a single open neighbour; the direction on a seed is unambiguous.
            if 2 <= len(bends) <= 4 and all(
                sum(step(c, d) in path for d in range(4)) == 1
                for c in (path[0], path[-1])
            ):
                paths.append((tuple(path), bends, pipes))
        for d in range(4):
            nxt = step(path[-1], d)
            if nxt is not None and nxt not in path:
                trace([*path, nxt])

    for c in CELLS:
        trace([c])
    return paths


VINES = vine_layouts()


def wood(rng, rank, round_no):
    count = min(4, 2 + (round_no >= 1) + (rank >= 4))
    candidates = [row for row in VINES if len(row[1]) == count]
    if not candidates:
        candidates = [row for row in VINES if len(row[1]) == count - 1]
    path, bends, pipes = rng.choice(candidates)
    joints = sorted(bends)
    positions = {c: i for i, c in enumerate(joints)}
    endpoints = {path[0], path[-1]}
    seed = tuple((bends[c] + 2) % 4 for c in joints)

    def moves(s):
        for c in CELLS:
            i = positions.get(c)
            if i is None:
                yield s
            else:
                yield s[:i] + ((s[i] + 1) % 4,) + s[i + 1 :]

    def draw(s):
        return "".join(
            "B"
            if c in endpoints
            else format(5 + s[positions[c]], "X")
            if c in positions
            else pipes.get(c, "1")
            for c in CELLS
        )

    def accept(s):
        # Count every vine along a continuous path. This also accepts alternate valid routings.
        visited = {path[0]}
        prev, c = path[0], path[1]
        while c not in visited:
            visited.add(c)
            if c == path[-1]:
                return len(visited) == len(path)
            sides = (
                CORNERS[s[positions[c]]]
                if c in positions
                else (NORTH, SOUTH)
                if pipes.get(c) == "9"
                else (EAST, WEST)
                if pipes.get(c) == "A"
                else ()
            )
            incoming = direction_to(c, prev)
            if incoming not in sides:
                return False
            nxt = step(c, next(d for d in sides if d != incoming))
            if nxt is None or nxt not in path:
                return False
            prev, c = c, nxt
        return False

    data = graph(
        seed, moves, draw, accept, rng, min(3 * len(joints), 3 + round_no + rank // 2)
    )
    return (
        data,
        "Tap bent vines to turn them clockwise. Straight lengths stay fixed. Join the two seed rings in one continuous trail using every vine.",
    )


def glass(rng, rank, round_no):
    count = min(5, 3 + (round_no >= 1) + (rank >= 3))
    source = rng.randrange(4)
    lane = rng.randrange(3)
    start = (lane, 3 * lane + 2, 6 + lane, 3 * lane)[source]
    mirrors = rng.sample(CELLS, count)
    mask_for = {c: 1 << i for i, c in enumerate(mirrors)}
    open_cells = sorted(set(CELLS) - set(mirrors))
    prism = rng.choice(open_cells) if round_no > 0 else None
    blanks = sorted(set(open_cells) - {start, prism})
    if len(blanks) < 2:
        return None, ""

    def beam(mask, split=True):
        live = [(start, (source + 2) % 4)]
        visits, lit = set(), set()
        while live:
            cell, d = live.pop()
            if cell is None or (cell, d) in visits:
                continue
            visits.add((cell, d))
            lit.add(cell)
            if cell in mask_for:
                d = 3 - d if mask & mask_for[cell] else d ^ 1
            elif cell == prism and split:
                turn = (d + 1) % 4
                live.append((step(cell, turn), turn))
            live.append((step(cell, d), d))
        return lit

    lit = [beam(m) for m in range(1 << count)]
    # Each receiver must be independently dark in at least one arrangement. On
    # splitter plates the clockwise branch must actually deliver light to a receiver.
    candidates = list(combinations(blanks, 2))
    rng.shuffle(candidates)
    for pair in candidates:
        targets = set(pair)
        wins = [m for m, cells in enumerate(lit) if targets <= cells]
        if not wins or any(all(c in cells for cells in lit) for c in targets):
            continue
        if prism is not None and any(targets <= beam(m, False) for m in wins):
            continue

        def moves(mask):
            return (mask ^ mask_for.get(c, 0) for c in CELLS)

        def draw(mask):
            return "".join(
                ("D" if mask & mask_for[c] else "C")
                if c in mask_for
                else "F"
                if c == prism
                else ("E" if c in lit[mask] else "B")
                if c in targets
                else "4"
                if c in lit[mask]
                else "0"
                for c in CELLS
            )

        losing = next(m for m in range(1 << count) if m not in wins)
        data = graph(losing, moves, draw, lambda m: m in wins, rng, 2 + (rank >= 4))
        if data:
            row = (
                ("left", "middle", "right")[lane]
                if source in (NORTH, SOUTH)
                else ("top", "middle", "bottom")[lane]
            )
            axis = "column" if source in (NORTH, SOUTH) else "row"
            edge = ("north", "east", "south", "west")[source]
            rule = f"Light enters from the {edge} along the {row} {axis}. Tap mirrors to light both rings at once."
            if prism is not None:
                rule += " A fork sends light straight on and clockwise."
            return data, rule
    return None, ""


def snow(rng, rank, round_no):
    count = min(8, 5 + round_no + rank // 3)
    stars = sorted(rng.sample(CELLS, count))
    full = sum(1 << c for c in stars)
    neighbours = []
    for c in CELLS:
        group = 0
        for other in stars:
            x, y = abs(c % 3 - other % 3), abs(c // 3 - other // 3)
            # Midwinter sweeps only east and south; the northwestern stars must be set first.
            near = (
                x + y <= 1
                if round_no == 0
                else (
                    (x == y and x <= 1)
                    if round_no == 1
                    else ((x == 0 or y == 0) and other >= c)
                )
            )
            if near:
                group |= 1 << other
        neighbours.append(group if c in stars else 0)

    def moves(mask):
        return (mask ^ g for g in neighbours)

    def draw(mask):
        return "".join(
            "1" if c not in stars else "E" if mask & 1 << c else "B" for c in CELLS
        )

    initial = full ^ rng.choice([g for g in neighbours if g])
    data = graph(
        initial,
        moves,
        draw,
        lambda m: m == full,
        rng,
        min(count, 2 + round_no + rank // 3),
    )
    footprint = (
        "its four edge neighbours",
        "its four diagonal neighbours",
        "all stars due east or due south of it",
    )[round_no]
    return (
        data,
        f"Light every star. Tapping a star reverses its light and {footprint}. Ice stays dark.",
    )


ROUND_NAMES = {
    "coast": ("The harbour tender", "The tide courier", "The harbour master's run"),
    "wood": ("The sapling graft", "The orchard graft", "The forester's graft"),
    "glass": ("The first reflection", "The split sunray", "The double receiver"),
    "snow": ("The near stars", "The diagonal stars", "The crossing sky"),
}
INTROS = {
    "coast": "At the old chart table, pilot three harbour runs. Each boat answers the current until the reef or the shore takes its weight.",
    "wood": "Under the worn bark of this table sap still runs. Three living grafts need a clear route between their roots.",
    "glass": "The last instrument is a sun box. A turn of its little mirrors can send bright paths to two waiting receivers.",
    "snow": "The observatory's pocket sky opens into three constellations. Each has its own pattern of answering stars.",
}


def trial(region, number, rng):
    """Build three solvable spatial plates, increasing in complexity along each region."""
    rank = number % 8
    build = {"coast": coast, "wood": wood, "glass": glass, "snow": snow}[region]
    rounds = []
    for j, title in enumerate(ROUND_NAMES[region]):
        for _ in range(1800):
            board, rule = build(rng, rank, j)
            if board is not None:
                rounds.append(dict(name=title, rule=rule, **board))
                break
        else:
            raise ValueError(
                f"No solvable {region} trial for dungeon {rank + 1}, plate {j + 1}"
            )
    return {"intro": INTROS[region], "rounds": rounds}
