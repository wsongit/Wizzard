"""The Long Return. Compile outdoor commissions into small deterministic job graphs.

Every station action has one result shared by Unity and the browser. Independent
orders may be filled in either order. Relay controls are reversible.
"""

from repairs import REPAIRS
from math import dist
import heapq
import random

# Each line is the resident's request, the item that makes the repair possible,
# and the change the player leaves behind. Chapter order follows the witness book.
APPEALS = [
    (
        "The fiftieth doorstep",
        "a blue bowl",
        "The missing household has a place on the ferry list. Its supper crosses with the rest.",
    ),
    (
        "The orchard's low bank",
        "a pear cutting",
        "The graft takes above the salt line. Bess ties the last label onto a living branch.",
    ),
    (
        "A boat for the sounding crew",
        "a lead plummet",
        "The child in the bow calls out the deep water before the pilot has to ask.",
    ),
    (
        "A blanket without a price",
        "a wool blanket",
        "The customs book acquires a new column. Its first entry reads 'given'.",
    ),
    (
        "The lantern behind the shutter",
        "a pierced wick cap",
        "At moonrise the two harbour lights answer one another for the first time in years.",
    ),
    (
        "The last salt kiln",
        "a blue firing tile",
        "Fresh brine hisses on the warm tiles. Brannic leaves the first pan for his neighbour.",
    ),
    (
        "The sail with two signatures",
        "a square of sailcloth",
        "For the first time the harbour register names the hand that stitched the sail.",
    ),
    (
        "The bell at the headland",
        "a gull tally",
        "A runner can reach the outer houses before the tide closes the headland road.",
    ),
    (
        "The floating post",
        "a honeycomb stamp",
        "Letters leave with the flowers again. The smallest envelope is addressed to the beekeeper.",
    ),
    (
        "The coppice ration",
        "a hazel measure",
        "The charcoal crews count living stools before they mark a tree for the kiln.",
    ),
    (
        "A bridge in two pieces",
        "a forked alder peg",
        "The bridge flexes under a loaded barrow. Both banks can reach the midwife.",
    ),
    (
        "The play that crossed the wood",
        "a birch playbill",
        "At dusk a paper figure bows to an audience on both sides of the old boundary.",
    ),
    (
        "The dyer's moth house",
        "a skein of undyed thread",
        "Mara opens the screens. The moths can leave while the cloth still takes its colour.",
    ),
    (
        "The path under the bark",
        "a raised route strip",
        "A traveller follows the ridge on the map with one fingertip and finds the mill.",
    ),
    (
        "Shelter for the empty winter",
        "a split nut token",
        "Three families leave keys in the cracked bowl. Somebody will always be home.",
    ),
    (
        "The witnesses' crossing",
        "a reed seal",
        "Two signatures, written a river apart, fit on the same strip of birch.",
    ),
    (
        "The buried springhead",
        "a glazed catch cup",
        "The lower cistern fills from beneath. Nobody has to carry the morning water uphill.",
    ),
    (
        "The orchard lamp",
        "an amber pip",
        "A soft green glow marks the last tree. Oli can follow the row home after dark.",
    ),
    (
        "The kettle allowance",
        "a brass weight",
        "The night shift receives the same ladleful as the day shift.",
    ),
    (
        "Windows for the washhouse",
        "a pane with one clear corner",
        "Steam escapes through the hinged pane. The neighbours see one another wave.",
    ),
    (
        "The mason's launch",
        "a cedar plank",
        "A toy boat slips through the restored culvert before the crew tests a full load.",
    ),
    (
        "Time for the fireman",
        "a quiet escapement pin",
        "The new shift changes by lamplight. The fireman sleeps through the bell.",
    ),
    (
        "Roots under green glass",
        "a root tracing",
        "Water moves around the orchard. Nobody has to cut the oldest root.",
    ),
    (
        "The answering lantern",
        "a polished lens",
        "A distant fleck answers the signal. Ossa puts the old lamp back in the window.",
    ),
    (
        "The spare mitten",
        "a knitted cuff",
        "There is a dry pair at each shelter. The thirteenth mitten stays on the latch.",
    ),
    (
        "Mail at blue hour",
        "a waxed envelope",
        "The overnight sacks reach the far shelter before the ink freezes.",
    ),
    (
        "The summer crossing line",
        "a length of red cord",
        "The counting knots rise above the drift. Even the youngest can reach them.",
    ),
    (
        "The cuff on the inside",
        "a brass coat button",
        "The seam lies flat. The first sled driver leaves without a bandage.",
    ),
    (
        "Supper at the upper hut",
        "a notched ladle",
        "The cook sets aside two bowls before the early shift comes in.",
    ),
    (
        "Two dawns over the pass",
        "a matched pair of discs",
        "Both clocks agree at noon. The observers keep the two dawn times in the margin.",
    ),
    (
        "A mile for the mapless",
        "a strip of linen map",
        "The last blank stretch has a shelter, a name, and a way back.",
    ),
    (
        "Six windows for Ina",
        "a chip of blue glaze",
        "Across the pass, six lights come on. Tavi counts each one aloud.",
    ),
]
# Pairs are supplies the district can exchange. The locations change with the chapter.
DISTRICTS = {
    "coast": (
        "Brineward Sound",
        (
            "Net Loft",
            "Copper Buoy",
            "Salt Oven",
            "Tern Beacon",
            "Slip Crane",
            "Ferry Steps",
        ),
        ("pitch", "dry rope"),
        ("pilots", "fishers"),
        ("shoal", "reef", "channel"),
    ),
    "wood": (
        "The Alder Commons",
        (
            "Beech Still",
            "Spindle Mill",
            "Willow Weir",
            "Grafting Bench",
            "Bee Smoker",
            "Charcoal Clamp",
        ),
        ("willow rods", "linen"),
        ("millers", "woodsfolk"),
        ("root", "branch", "flower"),
    ),
    "glass": (
        "The Ember March",
        (
            "Annealing Arch",
            "Prism Well",
            "Bellows House",
            "Ochre Yard",
            "Copper Gantry",
            "Kiln Mouth",
        ),
        ("clay", "copper wire"),
        ("glaziers", "carters"),
        ("spark", "flame", "ember"),
    ),
    "snow": (
        "Winterwatch Basin",
        (
            "Stove Shelter",
            "Star Clock",
            "Blue Ice Well",
            "Sledge Gantry",
            "Rope Chair",
            "Dawn Lantern",
        ),
        ("felt", "lamp oil"),
        ("sled drivers", "watchers"),
        ("dusk", "midnight", "dawn"),
    ),
}


def state(instructions, actions):
    return dict(text=instructions, next=[actions.get(i, -1) for i in range(6)])


def manifest_orders(sites, p, parcel, goods, crews):
    # Two distinct consignments, one dry pannier. Player chooses the order.
    names = (parcel, goods)
    states = []
    for mask in range(4):
        for carry in range(3):
            actions = {}
            if carry:
                j = carry - 1
                dest = p[2 + j]
                text = f"Carrying {names[j]} for the {crews[j]}. Deliver it to {sites[dest]}."
                actions[dest] = (mask | 1 << j) * 3
            elif mask == 3:
                text = f"Both loads arrived. Take the two receipts to {sites[p[4]]}."
                actions[p[4]] = -2
            else:
                todo = [j for j in range(2) if not mask & 1 << j]
                text = "One dry pannier. " + " ".join(
                    f"Collect {names[j]} at {sites[p[j]]} for {sites[p[j + 2]]}."
                    for j in todo
                )
                actions = {p[j]: mask * 3 + j + 1 for j in todo}
            states.append(state(text, actions))
    return states


def relay(sites, p, terms, rng):
    # Three remote coupled wheels; goal requires reading the posted coupling rule.
    start = rng.choice((3, 5, 6))
    goal = 0
    effects = (3, 6, 4)
    result = []
    for bits in range(8):
        lit = ", ".join(terms[k] for k in range(3) if bits & 1 << k) or "none"
        if bits == goal:
            message = (
                f"All three signals are dark. Report the clear line at {sites[p[3]]}."
            )
            actions = {p[3]: -2}
        else:
            message = (
                f"Extinguish all signals. Lit: {lit}. {sites[p[0]]} flips {terms[0]} and {terms[1]}. "
                f"{sites[p[1]]} flips {terms[1]} and {terms[2]}. {sites[p[2]]} flips only {terms[2]}."
            )
            actions = {p[j]: bits ^ effects[j] for j in range(3)}
        result.append(state(message, actions))
    return start, result


def testimony(sites, p, goods, crews, terms):
    # Collect two independent eyewitness observations; reconcile the two at the correct site.
    stations = p[2:5]
    clues = (
        f"The {crews[0]} saw {goods[0]} at either {sites[stations[0]]} or {sites[stations[1]]}.",
        f"The {crews[1]} ruled out {sites[stations[0]]}. Their {terms[1]} mark is still on the post.",
    )
    result = []
    for mask in range(4):
        records = " ".join(clues[i] for i in range(2) if mask & 1 << i)
        if mask == 3:
            instruction = "Visit the one site that fits both accounts."
            actions = {stations[1]: 4}
        else:
            instruction = (
                "Take statements at "
                + " and ".join(sites[p[i]] for i in range(2) if not mask & 1 << i)
                + "."
            )
            actions = {p[i]: mask | 1 << i for i in range(2) if not mask & 1 << i}
        result.append(state(records + " " + instruction, actions))
    result.append(
        state(f"The marks agree. File the joint account at {sites[p[5]]}.", {p[5]: -2})
    )
    return result


def process(sites, p, steps):
    return [
        state(
            f"{message} Visit {sites[p[i]]}.",
            {p[i]: i + 1 if i + 1 < len(steps) else -2},
        )
        for i, message in enumerate(steps)
    ]


def commission(number, region, geography):
    district, sites, goods, crews, terms = DISTRICTS[region]
    title, parcel, ending = APPEALS[number]
    rng = random.Random(71953 + number * 19)
    jobs = []
    for label, kind in (
        ("The first crossing", "delivery"),
        ("Read the warning line", "relay"),
        ("Locate the break", "testimony"),
        ("Fit the replacement", "craft"),
        ("Provisions for the return", "delivery"),
        ("Reopen the signal chain", "relay"),
        ("Settle the two accounts", "testimony"),
        ("The handover", "handover"),
    ):
        p = list(range(6))
        rng.shuffle(p)
        start = 0
        if kind == "delivery":
            supply = goods[len(jobs) // 4]
            states = manifest_orders(
                sites, p, parcel if not jobs else goods[0], supply, crews
            )
        elif kind == "relay":
            start, states = relay(sites, p, terms, rng)
        elif kind == "testimony":
            states = testimony(
                sites, p, goods if len(jobs) < 4 else goods[::-1], crews, terms
            )
        elif kind == "craft":
            opening, clue, correct, second, third, failure, proof = REPAIRS[number]
            states = process(
                sites,
                p,
                (
                    opening,
                    f"Collect the pattern for {parcel}.",
                    "Take the pattern to the workshop register.",
                    "",
                    proof,
                    "Deliver the tested piece to the waiting crew.",
                ),
            )
            choices = [(p[3], correct), (p[4], second), (p[5], third)]
            # Rotate the posted offers without consuming the station-layout RNG.
            offset = (number + 1) % 3
            choices = choices[offset:] + choices[:offset]
            posted = " ".join(f"{sites[i]}: {offer}." for i, offer in choices)
            actions = {p[3]: 4, p[4]: 6, p[5]: 6}
            states[3] = state(clue + " " + posted, actions)
            states.append(state(failure + " " + clue + " " + posted, actions))
        else:
            states = process(
                sites,
                p,
                (
                    "Open the last inspection book.",
                    f"Collect {parcel} for the homeward journey.",
                    f"Meet the {crews[0]} for the first crossing.",
                    f"Change hands with the {crews[1]} at the shelter.",
                    "Light the arrival lamp.",
                    "Hang the signed book beside the north road.",
                ),
            )
        jobs.append(dict(title=label, start=start, states=states))
    return dict(
        **geography,
        title=title,
        brief=f"{district}. {REPAIRS[number][0]}",
        ending=ending,
        jobs=jobs,
    )


def shortest_walk(mission):
    """Globally shortest legal task route over horizontal station distances."""
    pts = [
        (s["point"][0], s["point"][2]) for s in mission["sites"] if not s.get("record")
    ]
    south = (mission["south"][0], mission["south"][2])
    north = (mission["north"][0], mission["north"][2])
    queue = [(0, 0, mission["jobs"][0]["start"], 6)]
    best = {}
    pred = {}
    offers = {queue[0][1:]: 0}
    pts.append(south)
    while queue:
        cost, job, frame, last = heapq.heappop(queue)
        key = (job, frame, last)
        if key in best:
            continue
        best[key] = cost
        if job == len(mission["jobs"]):
            if frame == 1:
                sequence = []
                while key in pred:
                    key, act = pred[key]
                    sequence.append(act)
                return cost, list(reversed(sequence))[0:-1]
            cand = (job, 1, 0)
            nc = cost + dist(pts[last], north)
            if cand not in pred or nc < offers[cand]:
                offers[cand] = nc
                pred[cand] = (key, -1)
                heapq.heappush(queue, (nc, *cand))
            continue
        for i, n in enumerate(mission["jobs"][job]["states"][frame]["next"]):
            if n == -1:
                continue
            jj = job + 1 if n == -2 else job
            nn = (
                (mission["jobs"][jj]["start"] if jj < len(mission["jobs"]) else 0)
                if n == -2
                else n
            )
            cand = (jj, nn, i)
            nc = cost + dist(pts[last], pts[i])
            if nc >= offers.get(cand, float("inf")):
                continue
            offers[cand] = nc
            pred[cand] = (key, i)
            heapq.heappush(queue, (nc, *cand))
    raise ValueError(mission["title"] + " has no route")
