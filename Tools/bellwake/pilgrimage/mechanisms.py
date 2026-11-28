"""Finite, solvable workshop mechanisms shared verbatim by both game clients."""

from collections import deque


def compile_board(
    seed,
    initial,
    choices,
    goal,
    describe,
    labels,
    rule,
    minimum=4,
    start_where=lambda s: True,
):
    """Choose a reachable starting position by shortest distance to the finish."""
    states = [initial]
    index = {initial: 0}
    graph = []
    for state in states:
        edges = []
        for other in choices(state):
            if other not in index:
                index[other] = len(states)
                states.append(other)
            edges.append(index[other])
        graph.append(edges)
    goals = [i for i, s in enumerate(states) if goal(s)]
    reverse = [[] for s in states]
    for i, edges in enumerate(graph):
        for j in edges:
            reverse[j].append(i)
    distance = {i: 0 for i in goals}
    queue = deque(goals)
    while queue:
        i = queue.popleft()
        for j in reverse[i]:
            if j not in distance:
                distance[j] = distance[i] + 1
                queue.append(j)
    if len(distance) != len(states) or len(states) < 2:
        raise ValueError("Board has an unrecoverable state")
    minimum = min(
        minimum, max(distance[i] for i, s in enumerate(states) if start_where(s))
    )
    options = [
        i
        for i in range(len(states))
        if distance[i] >= minimum and not goal(states[i]) and start_where(states[i])
    ]
    start = seed.choice(options)
    return dict(
        labels=labels,
        rule=rule,
        start=start,
        states=[
            dict(
                text=describe(s), next=[-1 if goal(states[j]) else j for j in graph[i]]
            )
            for i, s in enumerate(states)
        ],
    )


def sluice(rng, difficulty):
    a, b = rng.choice([(5, 8), (7, 5), (7, 9), (9, 5), (5, 7), (8, 3), (4, 7)])
    targets = [i for i in range(1, b) if i != a and i != b - a]
    goal = rng.choice(targets)

    def act(s):
        x, y = s
        t = min(x, b - y)
        return [(a, y), (x, 0), (x - t, y + t)]

    return compile_board(
        rng,
        (0, 0),
        act,
        lambda s: s[1] == goal,
        lambda s: f"Feed {s[0]} / {a} cups. Catch {s[1]} / {b} cups.",
        ["Fill feed", "Drain catch", "Tip feed"],
        f"Leave exactly {goal} cups in the catch. Tipping pours until one vessel empties or the other fills.",
        6 + difficulty,
    )


def lantern(rng, difficulty):
    size = 5
    pattern = rng.randrange(1, (1 << size) - 1)

    def lights(bits):
        return " ".join(str(i + 1) for i in range(size) if bits >> i & 1) or "none"

    def act(s):
        bits, p = s
        return [
            (bits, (p + 1) % size),
            (bits, p - 1 if p else size - 1),
            (bits ^ (1 << p) ^ (1 << ((p + 1) % size)), p),
        ]

    return compile_board(
        rng,
        (pattern, 0),
        act,
        lambda s: s[0] == pattern,
        lambda s: f"Shutter at {s[1] + 1}. Lit: {lights(s[0])}.",
        ["Step clockwise", "Step back", "Throw shutter"],
        f"Light only panes {lights(pattern)}. The shutter flips its pane AND the next clockwise, with 5 beside 1.",
        7 + difficulty,
    )


def balance(rng, difficulty):
    count = 3 + (difficulty >= 2)
    posts = ["Near", "Mid", "Far"]
    finish = rng.randrange(3)

    def act(s):
        moves = []
        for a, b in [(0, 1), (1, 2), (0, 2)]:
            x = next((i for i, p in enumerate(s) if p == a), count)
            y = next((i for i, p in enumerate(s) if p == b), count)
            v = list(s)
            if x < y:
                v[x] = b
            elif y < x:
                v[y] = a
            moves.append(tuple(v))
        return moves

    def show(s):
        return "   ".join(
            f"{p}: "
            + ("".join(str(i + 1) for i in reversed(range(count)) if s[i] == j) or "-")
            for j, p in enumerate(posts)
        )

    return compile_board(
        rng,
        (0,) * count,
        act,
        lambda s: all(p == finish for p in s),
        show,
        ["Near / Mid", "Mid / Far", "Near / Far"],
        f"Stack every weight on {posts[finish]}. Each pulley transfers the smaller exposed weight between its posts. 1 is lightest.",
        5 + 2 * difficulty,
    )


def weave(rng, difficulty):
    names = list(
        rng.choice(
            [
                "REEDS",
                "BRAID",
                "GLOAM",
                "SEDGE",
                "LOOMS",
                "TWINE",
                "SPARK",
                "FROST",
                "SHOAL",
                "TIDAL",
            ]
        )
    )
    target = "".join(names)

    def act(s):
        return [s[1] + s[0] + s[2:], s[1:] + s[0], s[:2] + s[3] + s[4] + s[2]]

    return compile_board(
        rng,
        target,
        act,
        lambda s: s == target,
        lambda s: "On the shuttle: " + "  ".join(s),
        ["Cross first two", "Run belt left", "Roll last three"],
        f"Weave {target}. Cross swaps the first two letters. The belt moves its first letter to the end. Roll sends the third letter to the end.",
        5 + difficulty,
    )


def tide(rng, difficulty):
    size = 4
    directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    # Make a connected channel with a few rock islands.
    while True:
        rocks = set(rng.sample(range(1, 15), rng.randrange(2, 5)))
        cells = set(range(16)) - rocks

        def step(p, d):
            x = p % size + directions[d][0]
            y = p // size + directions[d][1]
            return (
                y * size + x
                if 0 <= x < size and 0 <= y < size and y * size + x in cells
                else p
            )

        reached = {0}
        todo = [0]
        for p in todo:
            for d in range(4):
                q = step(p, d)
                if q not in reached:
                    reached.add(q)
                    todo.append(q)
        if cells == reached:
            break
    buoy, berth = rng.sample(sorted(cells), 2)

    def coord(p):
        return "ABCD"[p % 4] + str(p // 4 + 1)

    def act(s):
        p, d, marked = s
        q = step(p, d)
        return [
            (p, (d - 1) % 4, marked),
            (q, d, marked or q == buoy),
            (p, (d + 1) % 4, marked),
        ]

    def show(s):
        return f"Boat {coord(s[0])}, facing {['north', 'east', 'south', 'west'][s[1]]}. Buoy {'marked' if s[2] else 'unmarked'}."

    return compile_board(
        rng,
        (buoy, 0, False),
        act,
        lambda s: s[0] == berth and s[2],
        show,
        ["Port turn", "Row one", "Starboard turn"],
        f"Visit {coord(buoy)}, then berth at {coord(berth)}. Chart A-D west to east, 1-4 north to south. Rocks: "
        + ", ".join(coord(p) for p in sorted(rocks))
        + ".",
        7 + difficulty,
        lambda s: not s[2],
    )


def chime(rng, difficulty):
    notes = rng.choice(
        [
            ["Reed", "Oak", "Tin"],
            ["Rain", "Leaf", "Sky"],
            ["Ash", "Rim", "Ore"],
            ["Frost", "Pine", "Star"],
        ]
    )
    phrase = [rng.randrange(3)]
    for i in range(4 + difficulty):
        phrase.append((phrase[-1] + rng.choice([1, 2])) % 3)
    mode = rng.randrange(3)
    if mode == 0:
        answer = phrase[::-1]
        direction = "Answer from last to first."
    elif mode == 1:
        answer = phrase[1:] + phrase[:1]
        direction = "The first caller holds back. Begin with the second stroke and play the first stroke last."
    else:
        answer = [2 - i for i in phrase]
        direction = f"Trade {notes[0]} for {notes[2]} and {notes[2]} for {notes[0]}. Keep {notes[1]}."
    rows = []
    for i in range(len(answer)):
        edges = []
        for key in range(3):
            attempt = answer[:i] + [key]
            n = max(
                n
                for n in range(len(attempt) + 1)
                if not n or answer[:n] == attempt[-n:]
            )
            edges.append(-1 if n == len(answer) else n)
        rows.append(dict(text=f"{i} of {len(answer)} strokes in tune.", next=edges))
    return dict(
        labels=notes,
        start=0,
        states=rows,
        rule="Call: " + " / ".join(notes[p] for p in phrase) + ". " + direction,
    )


MACHINES = {f.__name__: f for f in (sluice, lantern, balance, weave, tide, chime)}
