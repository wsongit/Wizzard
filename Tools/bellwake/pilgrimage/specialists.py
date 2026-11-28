"""Restoration puzzles used by individual trades deeper in the watershed."""

from itertools import product
from mechanisms import compile_board


def timetables(rng, difficulty):
    """Two linked tide clocks and an independently adjustable ferryman's dial."""
    start = rng.randrange(1, 9)
    departure = rng.randrange(1, 11)
    delta = rng.choice((1, 2, 3, 5, 7))
    crowd = rng.choice((2, 3))
    total = (start + delta * departure) % 12
    bells = (start + crowd * departure) % 12

    def move(s):
        a, b = s
        return [((a + 1) % 12, b), (a, (b + 1) % 12), ((a + 6) % 12, (b + 6) % 12)]

    def target(s):
        a, b = s
        return (a + delta * b) % 12 == total and (a + crowd * b) % 12 == bells

    return compile_board(
        rng,
        (0, 0),
        move,
        target,
        lambda s: f"Harbour offset {s[0]}. Sailing hour {s[1]}.",
        ["Advance harbour", "Advance sailing", "Reverse watches"],
        f"On a twelve-hour dial, harbour + {delta} times sailing must read {total}; harbour + {crowd} times sailing must read {bells}. Reversing watches adds six to both.",
        6 + difficulty,
    )


def signalman(rng, difficulty):
    # Deduce which flags the clerk actually raised from three statements, exactly one of which is false.
    numbers = tuple(product(range(3), repeat=3))
    secret = rng.choice(numbers)
    predicates = []
    for a, b in ((0, 1), (1, 2), (0, 2)):
        for mode, word in enumerate(("before", "beside", "after")):
            text = f"{'ABC'[a]} is {word} {'ABC'[b]}"
            predicates.append(
                (
                    text,
                    lambda s, a=a, b=b, m=mode: (
                        s[a] < s[b],
                        s[a] == s[b],
                        s[a] > s[b],
                    )[m],
                )
            )
    for a in range(3):
        for b in range(3):
            predicates.append(
                (
                    f"{'ABC'[a]} points {'west/centre/east'.split('/')[b]}",
                    lambda s, a=a, b=b: s[a] == b,
                )
            )
    possibilities = set(numbers)
    statements = []
    while len(possibilities) > 1:
        best = None
        for _ in range(130):
            a, b, c = rng.sample(predicates, 3)
            if sum(p[1](secret) for p in (a, b, c)) != 2:
                continue
            rest = {s for s in possibilities if sum(p[1](s) for p in (a, b, c)) == 2}
            if best is None or len(rest) < len(best[0]):
                best = (rest, (a, b, c))
        if best is None or len(best[0]) == len(possibilities):
            # Add an honest measurement when parity alone no longer distinguishes two settings.
            candidates = [
                p
                for p in predicates
                if p[1](secret) and not all(p[1](s) for s in possibilities)
            ]
            p = min(candidates, key=lambda p: sum(p[1](s) for s in possibilities))
            statements.append("Confirmed: " + p[0] + ".")
            possibilities = {s for s in possibilities if p[1](s)}
        else:
            possibilities, words = best
            statements.append("Two true: " + ", ".join(p[0] for p in words) + ".")

    def moves(s):
        return [
            tuple((n + 1) % 3 if k == i else n for k, n in enumerate(s))
            for i in range(3)
        ]

    return compile_board(
        rng,
        (0, 0, 0),
        moves,
        lambda s: s == secret,
        lambda s: "Flags A/B/C: " + "/".join("WCE"[v] for v in s),
        ["Turn A", "Turn B", "Turn C"],
        "West < centre < east; beside means equal. " + " ".join(statements),
        3 + difficulty,
    )


def crossing(rng, difficulty):
    # The survey lamps impose a move budget, independent of the player's real clock.
    times = rng.choice([(1, 2, 5, 8), (1, 3, 6, 10), (2, 3, 7, 11), (1, 2, 7, 10)])
    limit = min(
        times[0] + 3 * times[1] + times[3],
        2 * times[0] + times[1] + times[2] + times[3],
    )
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    start = (0, 0, 0, 0)

    def parties(mask, side):
        here = [i for i in range(4) if (mask >> i) & 1 == side]
        return [(a,) for a in here] + [
            (a, b) for a, b in pairs if a in here and b in here
        ]

    def sail(s):
        mask, side, spent, selection = s
        choices = parties(mask, side)
        crew = choices[selection % len(choices)]
        cost = spent + max(times[i] for i in crew)
        if cost > limit:
            return start
        nxt = mask ^ sum(1 << i for i in crew)
        return (nxt, 1 - side, cost, 0)

    def moves(s):
        n = len(parties(s[0], s[1]))
        return [(s[0], s[1], s[2], (s[3] + 1) % n), sail(s), start]

    def description(s):
        m, k, c, q = s
        options = parties(m, k)
        grp = options[q % len(options)]
        far = "".join("ABCD"[i] for i in range(4) if m >> i & 1) or "-"
        return (
            f"Far bank {far}. Lamp {limit - c}. Crew "
            + "+".join("ABCD"[i] for i in grp)
            + "."
        )

    # Deliberately start from the initial bank. A partial random crossing would remove the central choice.
    return compile_board(
        rng,
        start,
        moves,
        lambda s: s[0] == 15,
        description,
        ["Choose crew", "Cross bridge", "Refill lamp"],
        f"Get A/B/C/D across with one lamp. Their paces cost {','.join(map(str, times))}. At most two share the lamp; slower pace counts. Anyone can carry it back. Budget {limit}.",
        0,
        lambda s: s == start,
    )


def wheels(rng, difficulty):
    # A two-by-three sliding crate game. Columns determine which crate slides into the opening.
    # Each control moves one of the up to three actual neighbours; text names them.
    goal = "123450"

    def neighbors(s):
        hole = s.index("0")
        row, col = divmod(hole, 3)
        return [
            q
            for q in (hole - 3, hole + 3, hole - 1, hole + 1)
            if 0 <= q < 6 and abs(q // 3 - row) + abs(q % 3 - col) == 1
        ]

    def moves(s):
        out = []
        for j in neighbors(s):
            p = s.index("0")
            v = list(s)
            v[j], v[p] = v[p], v[j]
            out.append("".join(v))
        return out + [s] * (3 - len(out))

    def show(s):
        tiles = s.replace("0", "_")
        return (
            f"Upper {tiles[:3]} / lower {tiles[3:]}. Handles: "
            + "/".join(s[n] for n in neighbors(s))
            + "."
        )

    return compile_board(
        rng,
        goal,
        moves,
        lambda s: s == goal,
        show,
        ["First handle", "Second handle", "Third handle"],
        "Slide cargo into the opening. Finish with 123 across the upper rail and 45_ below. The handle list names the crates beside the gap.",
        8 + 2 * difficulty,
    )


def relay(rng, difficulty):
    # Each bar has a distinct tap code. A reversed and rotated message preserves only relative order.
    calls = ["Reed", "Rim", "Oak"]
    word = [rng.randrange(3) for i in range(4 + difficulty)]
    offset = rng.randrange(1, 3)
    code = tuple((v + offset) % 3 for v in word[::-1])
    rows = []
    for j in range(len(code)):
        opts = []
        for tap in range(3):
            attempt = code[:j] + (tap,)
            n = max(
                n for n in range(len(attempt) + 1) if not n or code[:n] == attempt[-n:]
            )
            opts.append(-1 if n == len(code) else n)
        rows.append(dict(text=f"{j} of {len(code)} relays have answered.", next=opts))
    return dict(
        labels=calls,
        start=0,
        states=rows,
        rule="Read this cable backwards: "
        + " ".join(calls[i] for i in word)
        + f". Shift every note forward {offset} in the ring Reed, Rim, Oak.",
    )


SPECIALISTS = [
    (timetables, "Watchmaker’s bench", "starwatch"),
    (signalman, "Three-flag hearing", "prism"),
    (crossing, "Night crossing", "ferryman"),
    (wheels, "Goods elevator", "exchange"),
    (relay, "Reply drum", "chime"),
]
