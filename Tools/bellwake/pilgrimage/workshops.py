"""Six advanced puzzle families for the watershed's restoration workshops."""

from itertools import product
from mechanisms import compile_board


def ferryman(rng, difficulty):
    names = rng.choice(
        [("Cat", "Finch", "Seed"), ("Gull", "Crab", "Bait"), ("Fox", "Hen", "Grain")]
    )

    # Four bits describe the three passengers and the pilot on the far bank.
    def cross(s, cargo):
        banks, selected = s
        if cargo and ((banks >> selected) ^ (banks >> 3)) & 1:
            return s
        after = banks ^ 8 ^ (1 << selected if cargo else 0)
        far = [(after >> i) & 1 for i in range(4)]
        if any(far[i] == far[i + 1] != far[3] for i in (0, 1)):
            return s
        return after, selected

    def choices(s):
        return [(s[0], (s[1] + 1) % 3), cross(s, False), cross(s, True)]

    def describe(s):
        here = "far" if s[0] & 8 else "near"
        return (
            f"Pilot {here}. Sling: {names[s[1]]}. Far bank: "
            + (", ".join(n for i, n in enumerate(names) if s[0] >> i & 1) or "empty")
            + "."
        )

    return compile_board(
        rng,
        (0, 0),
        choices,
        lambda s: s[0] == 15,
        describe,
        ["Select sling", "Cross alone", "Carry one"],
        f"Ferry all three to the far bank. Without the keeper, {names[0]} eats {names[1]}, and {names[1]} eats {names[2]}. Unsafe crossings stay moored.",
        9 + difficulty,
    )


def code(rng, difficulty):
    patterns = list(product(range(4), repeat=3))
    solution = rng.choice(patterns)

    def score(a, b):
        exact = sum(x == y for x, y in zip(a, b))
        matches = sum(min(a.count(i), b.count(i)) for i in range(4))
        return exact, matches - exact

    remaining = patterns[:]
    samples = []
    while len(remaining) > 1:

        def split(guess):
            buckets = {}
            for s in remaining:
                k = score(guess, s)
                buckets[k] = buckets.get(k, 0) + 1
            return max(buckets.values())

        possible = [p for p in patterns if p != solution and p not in samples]
        rng.shuffle(possible)
        sample = min(possible, key=split)
        samples.append(sample)
        remaining = [
            p for p in remaining if score(sample, p) == score(sample, solution)
        ]

    def digits(v):
        return "".join(str(n + 1) for n in v)

    clue = "; ".join(
        f"{digits(p)}: {score(p, solution)[0]}/{score(p, solution)[1]}" for p in samples
    )

    def moves(s):
        return [
            tuple((v + 1) % 4 if k == i else v for k, v in enumerate(s))
            for i in range(3)
        ]

    return compile_board(
        rng,
        (0, 0, 0),
        moves,
        lambda s: s == solution,
        lambda s: "Lock reads " + digits(s) + ".",
        ["First wheel", "Second wheel", "Third wheel"],
        "Each trial records correct-place / right-digit-wrong-place counts. Digits 1-4 can repeat. Trials: "
        + clue
        + ".",
        4 + difficulty,
    )


def starwatch(rng, difficulty):
    fixed = rng.choice([1, 2])

    def moves(s):
        return [
            tuple((n + 1) % 4 if i == k else n for k, n in enumerate(s))
            for i in range(3)
        ]

    def solved(s):
        queens = (fixed,) + s
        return all(
            queens[i] != queens[j] and abs(queens[i] - queens[j]) != j - i
            for i in range(4)
            for j in range(i + 1, 4)
        )

    return compile_board(
        rng,
        (0, 0, 0),
        moves,
        solved,
        lambda s: (
            "Mirrors at "
            + ", ".join("ABCD"[i] + str(v + 1) for i, v in enumerate((fixed,) + s))
            + "."
        ),
        ["Lift B", "Lift C", "Lift D"],
        f"Four mirrors must occupy separate rows and diagonals. Column A is fixed at row {fixed + 1}. Each lift cycles its mirror up one row, then from 4 to 1.",
        5 + difficulty,
    )


def calibrate(rng, difficulty):
    teeth = rng.choice([(1, 2, 3), (1, 3, 4), (2, 3, 5), (3, 4, 5)])
    sol = tuple(rng.randrange(4) for _ in range(3))
    total = sum(sol)
    mass = sum(a * b for a, b in zip(sol, teeth))
    red = sol[0] - sol[2]

    def goal(s):
        return (
            sum(s) == total
            and sum(a * b for a, b in zip(s, teeth)) == mass
            and s[0] - s[2] == red
        )

    def moves(s):
        return [
            tuple((v + 1) % 4 if k == i else v for k, v in enumerate(s))
            for i in range(3)
        ]

    def display(s):
        return f"Hooks: {s[0]} / {s[1]} / {s[2]}. Weight {sum(a * b for a, b in zip(s, teeth))}. Pieces {sum(s)}."

    return compile_board(
        rng,
        (0, 0, 0),
        moves,
        goal,
        display,
        ["Hang brass", "Hang lead", "Hang stone"],
        f"Set {total} pieces weighing {mass}. Brass/lead/stone weigh {teeth[0]}/{teeth[1]}/{teeth[2]}. Brass count minus stone count must be {red}. A fourth piece empties that hook.",
        4 + difficulty,
    )


def prism(rng, difficulty):
    modulus = 4
    target = tuple(rng.randrange(modulus) for _ in range(3))
    gains = rng.choice(
        [
            ((1, 1, 0), (0, 1, 1), (0, 0, 1)),
            ((1, 0, 0), (1, 1, 0), (0, 1, 1)),
            ((1, 1, 1), (0, 1, 1), (0, 0, 1)),
        ]
    )

    def direction(s):
        return " / ".join("NESW"[v] for v in s)

    def turns(s):
        return [tuple((a + b) % modulus for a, b in zip(s, g)) for g in gains]

    labels = ["Turn " + "".join("ABC"[j] for j, v in enumerate(g) if v) for g in gains]
    return compile_board(
        rng,
        (0, 0, 0),
        turns,
        lambda s: s == target,
        lambda s: "Mirrors A/B/C: " + direction(s),
        labels,
        "Catch three beams at "
        + direction(target)
        + ". Each handle turns the named mirrors clockwise together.",
        5 + difficulty,
    )


def exchange(rng, difficulty):
    # Freight wagons on two short sidings. A choice moves the front wagon, rearranging both queues.
    target = tuple(rng.sample(list("ABCD"), 4))

    # 0 marks the single movable opening between the two sidings.
    def split(s):
        cut = s.index("0")
        return list(s[:cut]), list(s[cut + 1 :])

    def join(a, b):
        return tuple(a + ["0"] + b)

    def moves(s):
        a, b = split(s)
        return [
            join(a[1:], b + [a[0]]) if a else s,
            join(a + [b[0]], b[1:]) if b else s,
            join(a[1:] + a[:1], b[1:] + b[:1]),
        ]

    def describe(s):
        a, b = split(s)
        return (
            "Main: "
            + (" ".join(a) or "empty")
            + ". Siding: "
            + (" ".join(b) or "empty")
            + "."
        )

    return compile_board(
        rng,
        target + ("0",),
        moves,
        lambda s: s == target + ("0",),
        describe,
        ["Shunt out", "Shunt back", "Roll both"],
        "Make the main line read "
        + " ".join(target)
        + ". Shunting sends the front wagon to the other line's tail. Roll sends each line's first wagon to its own tail.",
        5 + difficulty,
    )


WORKSHOPS = (ferryman, code, starwatch, calibrate, prism, exchange)
