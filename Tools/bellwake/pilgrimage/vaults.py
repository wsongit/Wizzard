"""Four-way phase vaults. Walk the gates, reroute three controls and recover three witnesses."""

from collections import deque
from random import Random

DIR = ((0, -1), (1, 0), (0, 1), (-1, 0))
REGIONS = ("coast", "wood", "glass", "snow")

HALLS = {
    "coast": {
        "Reeve's Landing": "The reeve counted each boat by the shape of its bow. Someone pencilled a seventh bow in the margin, small enough to fit in a child's palm.",
        "Wash Gates": "Salt rings mark a line above the highest hinge. The gatewright left the old rings showing when she painted the gates.",
        "Low-water Sill": "At low water the sill was a seat. Two children cut their initials underneath, where only a ferryman on a falling tide could read them.",
        "Trawl Loft": "The dried nets hung here alphabetically. A chalked C for cod has been crossed out and replaced with C for cousins.",
        "Pilot's Bend": "Pilots used to leave the tiller to a learner at this bend. The handrail is worn on the landward side, where the teacher stood.",
        "Oyster Stair": "An oyster shell in the wall holds yesterday's rain. The next shell down is dry. The harbour children kept their own tide tables.",
        "Seaward Chain": "The last chain ring is wrapped in flannel. The night crew could raise it without waking the people sleeping above the quay.",
        "Tarred Steps": "Two pale bootprints run through the tar. The toll book excuses one pair of ruined shoes and a very small dog.",
        "Fishbox Gallery": "The fishboxes carried a blue slash for market and a white one for supper. A careful hand added white to three of the blue ones.",
        "Netmaker's Cut": "A bronze needle has worn the stone smooth here. The netmaker sharpened it between every two rows, even on the night the bell rang.",
        "Salted Arch": "Each new hand pressed a palm into the damp mortar. One little print appears again a span higher, after a winter of growing.",
        "Lamp Quay": "The nearest house supplied the lamp oil. When the house stood empty, somebody kept turning up with a full bottle.",
        "Punt Slip": "The far end of the slip is barely wide enough for a punt. A scratched arrow points home even when the tide runs the other way.",
        "Dredger's Loop": "The dredger's tally lists six spoons, a lock key and a tiny shoe. Each was delivered back to the owner before the mud dried.",
        "Crab Pot Ledge": "Crabbers tapped the lid here before lifting it. The people across the water answered with a second tap when their pots were safe.",
        "Ballast Ramp": "The ballast stones came from many beaches. One oval carries a painted front door, complete with a brass dot for the knob.",
    },
    "wood": {
        "Coppice Arch": "The woodcutters cut a tally into fresh shoots each spring. There is a gap of one year, followed by a branch carrying two tallies.",
        "Threader's Stile": "The threader tied a length of blue wool here for the first child home from school. The last child untied it on the way back.",
        "Heartwood Walk": "A split plank shows pale wood inside a dark ring. The maker turned that ring to face the doors the walkers used in winter.",
        "Pollard Stump": "The coppice keeper carved three toys from this stump. Her fourth cut is a tidy shelf for the toys people brought back.",
        "Woodshed": "The storekeeper weighed every cartload except the kindling brought in people's coat sleeves. She called that the children's fire.",
        "Bee Loft": "Beech flowers are pressed into the sill. The beekeeper wrote the bloom date beside them in a hand so small it looks like pollen.",
        "Alder Gully": "The gully rises fast in rain. At the bottom of the post a hand has marked the depth in boot buttons.",
        "Kindling Stair": "Three steps have a groove just a handspan wide. The bakers' children dragged kindling bundles up that way long before they could lift them.",
        "Taproot Turn": "Two roots pushed the old paving apart. The mason filled the gap around each of them and changed the name on the map.",
        "Rope Landing": "The rope keeper tied a green strand through every seventh twist. It let the night shift measure rope by touch.",
        "Char Pit": "Under the charcoal list someone has drawn a kettle. Whoever kept the longest watch earned the first hot cup.",
        "Mossy Yoke": "The padding on this old yoke is stitched with several colours of thread. Every carrier repaired the place where it rubbed their own shoulder.",
        "Fern Incline": "A fern print darkens the plaster. A courier made it with a muddy glove while explaining the route to the schoolhouse.",
        "Willow Crossing": "When the willows bent low, their tips brushed the ferryman's hat. The register counts that as the first crossing of spring.",
        "Hazel Fold": "The hazel poles are bundled in twelves. A smaller bundle of eleven bears a paper label in a child's best handwriting: tomorrow's whistle.",
        "Hollow Beam": "The beam once carried the school bell. A hollow place inside still holds three dried alder seeds that rattled through every lesson.",
    },
    "glass": {
        "Annealing Walk": "The workers left a pinprick on each cooling shelf. The first lamp of morning showed which shelf still bent the light.",
        "Firebrick Landing": "One bright brick interrupts the soot. An apprentice laid it backwards and the master kept it for finding the door in poor light.",
        "Turner's Bay": "The turning irons stood here with their handles outward. The shortest hook is marked for a worker who was still growing.",
        "Muffle Chamber": "A list of wages is pressed flat under the slab. Somebody has drawn a little sun beside the pay for the night shift.",
        "Weighing Sill": "A sliver of blue glass balances the old brass weight. The scales stayed honest long after its number rubbed away.",
        "Cinder Stair": "The cinder cart left paired dents on each step. In one place a smaller pair runs beside them, the wheels of a child's wooden cart.",
        "Slate Cut": "The quarry hands carried their lunch on thin slabs. A scratched chessboard still has black soot in two of its squares.",
        "Moulding Floor": "There is a thumbprint on the mould for the church lamps. Every lamp it ever made carried the same small dent.",
        "Shard Gallery": "A rim of clear glass sits between two dark shards. Hold still and its edge catches the colour of the far furnace.",
        "Cullet Ramp": "Broken pieces went back into the batch by colour. The sweepers saved the greenest ones for a window overlooking their bench.",
        "Brick Gullet": "A pipe once sang on windy mornings. The bricklayer marked the note in chalk and fitted the pipe back in exactly the same place.",
        "Cold-end Arch": "Workers could touch a bottle here for the first time without tongs. The first bottle of the day always went to the water barrel.",
        "Bellows Pit": "A patch on the bellows is cut from an old music satchel. Inked bars remain visible along its folded edge.",
        "Marver Bench": "A wand crosses a ruled line in the apprentice's drawing. This was the bench where she learned to roll hot glass straight with one hand.",
        "Cooler Terrace": "The cooler took all night to empty. Four short games of noughts and crosses fit on the lip below the last shelf.",
        "Silica Bend": "A little white sand is caught inside the measuring cup. The last person to use it levelled the rim before answering the flood bell.",
    },
    "snow": {
        "Northing Shelf": "Before the compass arrived, the keeper used a nail and the north star. The nail is gone, but the worn place for her elbow remains.",
        "Snow Cupboard": "The cupboard has a tin for dry matches and a larger one for wet mittens. Both lids close with the same little click.",
        "Starboard Loft": "The telescope arrived in a crate marked STARBOARD. The roofers used its planks, and the name came upstairs with them.",
        "Lantern Stoop": "A spare wick hangs behind the lintel. New lantern tenders could find it by stretching one arm straight over their heads.",
        "Rime Passage": "The first thaw draws a fine line through the frost on this stone. A school chart records that line arriving earlier each spring.",
        "Frost Well": "A rope drops into a narrow blue shaft. The water froze each winter except for a pocket kept open by the slow turn of the bucket.",
        "Sledge Ramp": "One runner left a broad scar on the stone. Its mate left a thin one until the repair shop finally found a matching blade.",
        "Wool Landing": "Each bale bears a different stitch for its owner. A strip in the landing rail shows the stitches laid end to end like a little alphabet.",
        "Thermal Stair": "The warm air rises through a crack beside the third step. People on night duty used to leave their tea there.",
        "Transit Niche": "A pencil is tethered to the shelf with red thread. Observers could keep their mittens on when a star crossed the wire.",
        "Meridian Walk": "The brass meridian runs under a cupboard. The cabinetmaker cut a small window at floor level so the school could still see the line.",
        "Supper Alcove": "Four bowls fit in the rack above the bench. A fifth hangs from a peg beside the door for whoever comes in off the pass.",
        "Winter Shelter": "The shelter book records names in several hands. Someone drew a paw instead of signing, and the keeper counted one more guest.",
        "Sextant Shelf": "A small crescent is worn into the felt. The surveyor always rested the instrument on the same corner before rubbing the frost off her glasses.",
        "Mirror Cut": "The mirror has a bright nick along its edge. In a snowstorm the nick divided the lantern flame into two, a signal people could recognise.",
        "Sill of Drifts": "The threshold has a row of holes for a measuring rod. The lowest hole is stopped with a button a traveller lost on the first snowy night.",
    },
}


def candidate(rng, region, chapter, source):
    act = REGIONS.index(region)
    rank = chapter % 8
    width = rng.choice((4, 5))
    height = rng.choice((4, 5))
    requested = min(width * height, 10 + (rank + act) // 2 + rng.randrange(3))
    # Build a tree which already spans from the lowest threshold to the highest.
    # Additional side rooms give the three witnesses their own recoverable branches.
    pos = [(rng.randrange(width), height - 1)]
    indices = {pos[0]: 0}
    edges = set()

    def add(x, z, origin):
        idx = len(pos)
        pos.append((x, z))
        indices[x, z] = idx
        edges.add((origin, idx))
        return idx

    while pos[-1][1]:
        x, z = pos[-1]
        if rng.random() < 0.5:
            dx = rng.choice((-1, 1))
            if 0 <= x + dx < width:
                add(x + dx, z, len(pos) - 1)
        x, z = pos[-1]
        add(x, z - 1, len(pos) - 1)
    exit_node = len(pos) - 1
    while len(pos) < requested:
        candidates = []
        for i, (x, z) in enumerate(pos):
            if i in (0, exit_node):
                continue
            for dx, dz in DIR:
                nx, nz = x + dx, z + dz
                if 0 <= nx < width and 0 <= nz < height and (nx, nz) not in indices:
                    candidates.append((nx, nz, i))
        if not candidates:
            return None
        add(*rng.choice(candidates))
    degree = [0] * requested
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    leaves = [i for i, n in enumerate(degree) if n == 1 and i not in (0, exit_node)]
    if len(leaves) < 3:
        return None
    items = rng.sample(leaves, 3)
    controls = rng.sample(
        [i for i in range(1, requested) if i != exit_node and i not in items], 3
    )
    protected = {*items, exit_node, 0}
    loops = []
    for i, (x, z) in enumerate(pos):
        if i in protected:
            continue
        for dx, dz in ((1, 0), (0, 1)):
            j = indices.get((x + dx, z + dz))
            if j is None or j in protected:
                continue
            pair = tuple(sorted((i, j)))
            if pair not in edges:
                loops.append(pair)
    if not loops:
        return None
    rng.shuffle(loops)
    loops = loops[: 1 + rng.randrange(1 + min(act + rank // 3, 3))]
    edges.update(loops)
    initial = rng.randrange(8)
    names = list(HALLS[region])
    rng.shuffle(names)
    rooms = []
    for i, (x, z) in enumerate(pos):
        switch = controls.index(i) if i in controls else -1
        item = items.index(i) if i in items else -1
        if i == 0:
            name, text = "South threshold", source["brief"]
        elif i == exit_node:
            name, text = (
                "North threshold",
                "The three recovered witnesses fit the empty places in the threshold.",
            )
        elif item >= 0:
            name, text = source["chambers"][item], source["findings"][item]
        elif switch >= 0:
            name = source["switches"][switch]
            text = (
                "This control reverses the gates marked "
                + name
                + ". Both settings are drawn on the map."
            )
        else:
            name = names.pop()
            text = HALLS[region][name]
        if not text.strip():
            raise ValueError(f"Missing vault inscription for {name}")
        rooms.append(
            dict(
                x=x,
                z=z,
                name=name,
                text=text,
                art=rng.randrange(4),
                switch=switch,
                item=item,
                paths=[-1] * 4,
                masks=[0] * 4,
                values=[0] * 4,
            )
        )

    permutation = rng.sample((0, 1, 2), 3)
    gates = {}
    for i, cell in enumerate(items):
        bit, other = permutation[i], permutation[(i + 1) % 3]
        mask = 7 if act >= 2 and rank >= 3 else 1 << bit | 1 << other
        gates[cell] = (mask, (initial ^ 1 << bit) & mask)
    endmask = 7 if rank >= 3 or act >= 1 else rng.choice((3, 5, 6))
    gates[exit_node] = (endmask, initial & endmask)
    for u, v in sorted(edges):
        dx, dz = pos[v][0] - pos[u][0], pos[v][1] - pos[u][1]
        d = DIR.index((dx, dz))
        mask, value = gates.get(u, gates.get(v, (0, 0)))
        if not mask and (
            (u, v) in loops
            or (
                u not in protected
                and v not in protected
                and rng.random() < 0.17 + 0.04 * act
            )
        ):
            mask = 1 << rng.randrange(3)
            if (u, v) in loops and rank >= 4 and rng.random() < 0.5:
                mask |= 1 << rng.randrange(3)
            value = rng.randrange(8) & mask
        for src, dst, side in ((u, v, d), (v, u, (d + 2) % 4)):
            room = rooms[src]
            room["paths"][side] = dst
            room["masks"][side] = mask
            room["values"][side] = value
    return dict(
        name=source["name"],
        brief=source["brief"],
        switches=source["switches"],
        items=source["items"],
        start=0,
        exit=exit_node,
        initial=initial,
        nodes=rooms,
    )


def measure(vault):
    """Find true minimum walks and minimum flips independently, including all three finds."""
    nodes, start, exit_node = vault["nodes"], vault["start"], vault["exit"]
    # Room plus switch vector are reversible. Once collected, items can be
    # carried through every edge without closing it.
    links = {}
    for pos, node in enumerate(nodes):
        for phases in range(8):
            state = 8 * pos + phases
            edges = [
                (8 * dest + phases, 1, 0)
                for side, dest in enumerate(node["paths"])
                if dest >= 0 and phases & node["masks"][side] == node["values"][side]
            ]
            if node["switch"] >= 0:
                edges.append((8 * pos + (phases ^ 1 << node["switch"]), 0, 1))
            links[state] = edges
    origin = 8 * start + vault["initial"]
    reachable = {origin}
    todo = [origin]
    for state in todo:
        for dest, walk, flip in links[state]:
            if dest not in reachable:
                reachable.add(dest)
                todo.append(dest)
    if len({s // 8 for s in reachable}) != len(nodes):
        return None
    # An accidental one-way connection would invalidate recoverability.
    assert all(
        any(back[0] == s for back in links[t])
        for s in reachable
        for t, _, _ in links[s]
    )
    flags = [1 << node["item"] if node["item"] >= 0 else 0 for node in nodes]

    def shortest(count_walks):
        q = deque([(origin, 0, 0)])
        seen = set()
        while q:
            state, collected, cost = q.popleft()
            key = (state, collected)
            if key in seen:
                continue
            seen.add(key)
            if state // 8 == exit_node and collected == 7:
                return cost
            for dest, walk, flip in links[state]:
                gained = collected | flags[dest // 8]
                if (dest, gained) in seen:
                    continue
                price = walk if count_walks else flip
                item = (dest, gained, cost + price)
                if price:
                    q.append(item)
                else:
                    q.appendleft(item)
        return None

    return (shortest(True), shortest(False))


def build_vault(region, index, root_seed):
    number = index % 8
    source = LEDGER[region][number]
    rng = Random(f"Bellwake vault 4|{region}|{number}|{root_seed}")
    for _ in range(1500):
        vault = candidate(rng, region, number, source)
        if vault is None:
            continue
        distance = measure(vault)
        if distance is None:
            continue
        walk, flips = distance
        act = REGIONS.index(region)
        if 20 + number // 3 + act <= walk <= 40 and 4 <= flips <= 8:
            return vault
    raise ValueError(f"Could not arrange {source['name']} for seed {root_seed}")


def volume(name, brief, switches, records):
    rows = [r.split("|") for r in records.strip().splitlines()]
    assert len(rows) == 3 and len(switches.split("|")) == 3
    return dict(
        name=name,
        brief=brief,
        switches=switches.split("|"),
        items=[r[0] for r in rows],
        chambers=[r[1] for r in rows],
        findings=[r[2] for r in rows],
    )


LEDGER = {r: [] for r in REGIONS}

LEDGER["coast"] = [
    volume(
        "The House Beneath the Berths",
        "Nell needs three pieces of the old harbour register. The tide mechanisms move the partitions of the counting rooms.",
        "Berth chain|Weigh rail|Night shutter",
        """
Half-round key|Coxswain's Niche|A key filed flat on one edge fits the lock behind the counting desk. Nettles grew up around that door whenever a boat was away.
Spoon receipt|Copper Counter|A spoon passed for one meal at this counter; its receipt lists the boat rather than the diner.
Blue tally end|Fiftieth Peg|A blue tag completes the missing row. Nell can give a house on water an address on paper.
""",
    ),
    volume(
        "The Pear Keeper's Cistern",
        "Three rooms of the buried pump house once fed a pear orchard. Mett wants to learn which keeper watered the youngest roots.",
        "Fresh intake|Graft lift|Salt gate",
        """
Child’s dipping cup|Short Handle Bay|The small cup fits the lowest sill. Its owner could draw water before she was tall enough to work the pump.
Notched root fork|Loam Pocket|Two notches in the fork marked the depth of a sapling. The youngest trees were watered by hand, one cup at a time.
Enamel pear|Keeper's Shelf|The little enamel pear is scratched with the same hand as Mett's mother's sewing box. She was the young keeper.
""",
    ),
    volume(
        "The Inverted Sounding Tower",
        "Paz's old chart carries three depths and only two pilots' names. Read the witness instruments below the sounding floor.",
        "Lead brake|Sounding sluice|Pilot vane",
        """
Wax heel|Lead Locker|A tiny scallop shell sits in the wax heel of a lead weight. Its bed can be found again even where a storm has erased the sand bars.
Hauling mitten|Winch Recess|The inside seam is marked with a third pilot's initial. She worked the depth line from the landward side of the winch.
Slate sounding|Bottom Gallery|Three depths are drawn as the tips of three spoons. Paz restores the hauling pilot's name beside the other two.
""",
    ),
    volume(
        "The Locker of Cleared Goods",
        "Edrin can clear the missing shipment if the workers' three seals agree. Each seal was deliberately stored in a different customs room.",
        "Bonded door|Weighbeam|Stamp wheel",
        """
Cloth lead|Weaver's Hatch|Two loose fibres are still trapped in the soft seal. The blanket was finished before the crate was closed.
Tar thumb|Sealer's Hatch|The tar thumb belongs to a sailor who could only sign by touch. His print crosses the duty mark with permission.
Split warrant|Auditor's Hatch|Both halves of the warrant name the relief store. Edrin may clear a gift without inventing a price.
""",
    ),
    volume(
        "The Aquarium After Lamps-Out",
        "Fia finds the lamps burning above an empty display tank. Follow the night plumbing through three observation rooms to see where the fish really lived.",
        "Return flume|Darkroom hood|Pool tongue",
        """
Loose scale|Warm Return|A translucent scale catches on a soft cloth filter. It came from a fish small enough to ride the return flow.
Glass egg spoon|Brood Gallery|The shallow spoon lets a keeper move an egg while it stays under water. The display tank was also a nursery.
Blank name tile|Release Sill|The white label belonged to a release pool. Fia keeps the names of the creatures that went home unwritten.
""",
    ),
    volume(
        "The Brine Widow's Store",
        "Aro has the ticket for a winter delivery but none of the storehouse keys. The old pan keeper left three receipts where only a worker could find them.",
        "Pan rake|Packing screw|Warming vent",
        """
Bread salt|Baker's Bin|The grains are small enough for bread dough. A baker marked off a ration for every oven on the island.
Fish salt|Drying Gallery|A coarse cake has the imprint of a split herring. One part of the winter store kept fish on the table until spring.
Infirmary salt|Blue Crock Room|A stoppered blue crock bears the infirmary's clean-water mark. Aro enters the last part of the missing delivery against the sickroom.
""",
    ),
    volume(
        "The Courier's Sail Loft",
        "Sela brought a map made of patched sailcloth. Somewhere in the loft are the three tools that say how the cloth was meant to be read.",
        "Footrope|Needle frame|Windlass",
        """
Grommet punch|Eyelet Bench|The punch cuts holes the exact size of the safe harbours stitched on the cloth.
Twin reel|Lease Rope Bay|One reel pays out red while the second draws in blue. The different threads mark outward and homeward passages.
Blunt needle|Return Stitch|The last needle has a rounded tip. A pilot could follow the stitches by touch on a black crossing without piercing the cloth.
""",
    ),
    volume(
        "The Wardens' Tide Moot",
        "Venn found an old nesting refuge order without its three witness seals. Recover the objects the wardens stamped into the wet clay.",
        "Nest screen|Boat chain|Quiet bell",
        """
Reed impression|Ledge Clerk|The reed left a narrow line for a nesting cliff. It never marked the whole coast as closed.
Keel impression|Harbour Clerk|A small keel was pressed beside the reed. Working boats had a daylight passage written into the original agreement.
Palm impression|Wardens' Floor|A little hand lies between bird and boat. The refuge included the people who fetched the wardens their supper.
""",
    ),
]

LEDGER["wood"] = [
    volume(
        "The Buried Letterpress",
        "Iri's route crosses the old forest sorting hall. Recover the three ways its post marked an address when ink ran out.",
        "Pollen shutter|Coil drum|Courier lift",
        """
Wax leaf|Seal Pocket|A carrier pressed this leaf into wax so a beekeeper could feel which tree the post had visited.
Knotted tail|String Counter|The tail of a kite doubled as a message cord. Its two lengths separate a waiting letter from a delivered one.
Bee's clay tile|Evening Pigeonhole|Tiny landing dents trace a door through the clay hive. Iri can mark the last house without a street name.
""",
    ),
    volume(
        "The Garden of Banked Coals",
        "Bren's kiln maps show a red mark that nobody can explain. Find what the night burners did before leaving a hearth unwatched.",
        "Draw-hole|Ash slide|Cover chain",
        """
Sod knife|Earth Crown|The short knife cut green squares to seal pinholes in a banked hearth.
Ash cup|Cold Side|Pale ash left a chalky line on the rim. A second burner tested heat on the opposite side before going home.
Red pebble|Morning Turn|The red mark is a thumb-sized pebble, left by the last worker to see the fire safe. It was a promise to one's neighbour.
""",
    ),
    volume(
        "The Springing Timberway",
        "Ors wants a bridge that will last through a flood. In these underground test bays the old crews kept three pieces that failed in very different ways.",
        "Bow brace|Water ram|Lower stay",
        """
Straight split|Deadwood Bay|The split follows the grain from end to end. Rigid timber passed the whole shock to a single peg.
Rope burn|Strain Pocket|The shiny burn extends one handspan before it stops. Rope that slipped the width of a palm spared the peg.
Living peg|Root Collar|Bark still wraps the forked peg on one side. Ors learns where the timber must be left free to grow.
""",
    ),
    volume(
        "The Pocket Stage",
        "Lio's wooden actors once toured in a travelling box larger inside than its lid suggests. Three small props hold cues the witness never spoke aloud.",
        "Fly line|Hush curtain|Footlight",
        """
Tin rain|Storm Rail|Peas in a tin trough made the flood begin. The stagehand could start the rain before either actor moved.
Open hand|Gesture Loft|A wooden thumb is carved wide so a second actor could catch it. The rescue scene was played with two bodies.
Paired stool|Listening Bench|The stool is worn on both edges. The final cue belonged to the listeners sitting together out front.
""",
    ),
    volume(
        "The Colour Vault without a Crown",
        "Yse is returning three colours to the workers who mixed them. The sealed dye yard still carries a different mark for each workshop.",
        "Dye vat|Copper rinse|Drying rope",
        """
Bark crust|Peeling Room|The yellow crust flattens against the back of a peeling knife. Its dye came from the coppice women.
Blue washer|Wheel Bay|A copper washer has a crescent worn out of its rim. The mill donated more to the blue dye than the royal crest admits.
Grey swatch|Moon Rack|Two ordinary colours make the silver swatch when the cloth turns. No moth had to lose a wing to dress the court.
""",
    ),
    volume(
        "The Folded Relief House",
        "Ansel's raised map folds into a narrow box. Recover three separate tools to learn how a flat map could shelter someone walking home in darkness.",
        "Crease beam|Relief press|Return latch",
        """
Bone scorer|Crease Bay|The scorer has a blunt toe to press a valley into bark without cutting through it.
Double roller|Raised Crossing|Two ridges meet but stay separate under a fingertip. This roller marked a bridge above a lower trail.
Soft clasp|Home Fold|A soft clasp fastens on the outside of a mitten. The traveller could reopen the whole forest with one hand.
""",
    ),
    volume(
        "The Winter Borrowers' Cellar",
        "Tess brought the halves of a seed token. Find the three witnesses that distinguish a winter loan from a harvest somebody simply ate.",
        "Nut screen|Damp shutter|Ration chute",
        """
Scored shell|Sorting Bay|A line crosses the shell but stops before the kernel. The seed was counted and set aside alive.
Half ration|Miller's Bay|The miller's half ration bears two thumb marks. He shared a meal to leave another seed for spring.
Grafted tally|Sapling Shelf|A split tally has healed around a twig. The debt came due only when the young tree could shade the path.
""",
    ),
    volume(
        "The Seat across the Stream",
        "The alder moot needs three pieces of testimony before a vote from outside its clearing can stand. Follow the long way a quiet answer travelled.",
        "Hearing shell|Voting line|Return reed",
        """
Hollow cup|Listener's Bank|A speaking cup carries the clerk's full roll to the far side of the water.
Reed sleeve|Ballot Shuttle|A folded reed fits the towing line. Someone barred from the wet crossing sent a vote inside it.
Answer bead|Keeper's Bank|The keeper slid a bead back along the line to acknowledge receipt. The quiet elector was heard and knew it.
""",
    ),
]

LEDGER["glass"] = [
    volume(
        "The Springfinder's Lower Works",
        "Nell has measured the spring from above. Below the terrace, three forgotten trades each kept a record of its first drink.",
        "Pressure hood|Pear-bed valve|Gauge float",
        """
Quenched nail|Smith's Pocket|A fine pale ring on the nail marks the water used to cool the smith's first iron that morning.
Bread stone|Oven Intake|The stone carries the same mineral ring as the nail. Spring water fed the dough before the fountain was built.
Blue dipper|Nursery Spill|Three initials fit the dipper's handle. The spring was shared by working neighbours before any one district named it.
""",
    ),
    volume(
        "The Breath Inside a Bulb",
        "Perrin needs proof that his smallest seed survived the winter. The blowing house tested three kinds of seals before trusting a pip to the glass.",
        "Blower's reed|Wax shelf|Cold bellows",
        """
Burst collar|High-pressure Bay|The broken collar has a sealed lip. The warm breath trapped inside it burst the glass as the room heated.
Porous stopper|Drying Niche|A plain softwood stopper let all the damp escape. The seed beside it cracked like a dry pea.
Wax-bored pin|Breathing Shelf|A hair of brass left the right hole in the wax. Perrin compares it to the pinprick in the one living bulb.
""",
    ),
    volume(
        "The Span under Load",
        "Ami wants to know if the old span could take a rescue cart sideways in a wind. Three test sledges remain in the rigging chambers under its bearings.",
        "Cross-stay|Deadweight|Return leaf",
        """
Bruised runner|Crosswind Bay|Only the outer runner is bruised. The cart tilted toward the railing when the gust came.
Curved guide|Steering Bay|Wear stops halfway along the guide. A short steer turned the load into the wind without straining the axle.
Canvas brake|Landing Bay|The canvas has stretch left in its last seam. Ami fits a yielding brake, leaving the more rigid old chain in its case.
""",
    ),
    volume(
        "The Widow's Lantern Stand",
        "Solvi finds three small places scratched off her grandmother's audience plan. Determine who used them and why their tickets cost nothing.",
        "Scene reel|Little lens|House curtain",
        """
Wooden heel|Back-row Step|The heel is from a child's shoe, wedged under a borrowed stool to stop it rocking during the performance.
Ear trumpet|Whisper Rail|A narrow tin trumpet carries the cue caller's words to the end of the bench for a listener who needed them repeated.
Turned ticket|Window Seat|The ticket is blank toward the audience and punched toward the stage. The free seats belonged to the neighbours who cued the show.
""",
    ),
    volume(
        "The Vanished Lakebed",
        "Ires can outline the ancient quarry pool, but its last drainage is missing from the record. Trace where its water went when the stonecutters moved uphill.",
        "Raft chain|Sump bar|Outlet fan",
        """
Pumice bead|Raft Rung|A line of floating pumice left beads in the highest rung before the lake began to fall.
Wet notch|Sump Lintel|The lowest wet notch points into a side culvert that bypasses every working face of the quarry.
Garden tile|Irrigator's Crypt|A garden tile caps the culvert's far end. The old lake was let into the fields a little at a time.
""",
    ),
    volume(
        "The Night Fireman's Clockhouse",
        "Tollin has heard the silent hours. His last task is to return three parts of the timing mechanism in the order the old shift handed over.",
        "Hour wheel|Damper arm|Glass listen",
        """
Hollow tooth|Clockmaker's Rest|A hollow tooth strikes nothing for one interval. The clock kept counting inside its silence.
Sooted flag|Firing Niche|A copper flag flipped when the damper closed. The next worker could see a change of duty without making a sound.
Cooling spoon|Listener's Turn|A shallow spoon of cooling glass pings before a whole pane cracks. The listener could warn the oven crew in time.
""",
    ),
    volume(
        "The Root Lantern Underhill",
        "The night gardeners lit a signal below the pear roots, but the saplings survived even when nobody saw the light. Find out what warmed them.",
        "Washlight|Warm flue|Root shutter",
        """
Dark shutter|Blackout Bed|With the shutter closed the soot stayed on the outside. No lamp burned among the roots.
Warm tile|Underfloor Run|The tile above the old flue is smooth where the gardener checked it with a bare hand.
Clay pot foot|Cool Corner|The pot foot held the roots one finger above the warm floor. The light marked a safe shelf; warmth, not glare, kept the trees alive.
""",
    ),
    volume(
        "The Far Answering Shaft",
        "Siv has found an answering lens across the pass. Recover the fittings that prove its flash belonged to a listener rather than to the open sky.",
        "Call shaft|Mirror brake|Echo blind",
        """
Shaped stop|Sky Stop|The old stop blocks the sun's whole arc but leaves one notch facing the far pass. A direct glint could never pass it.
Notched mirror|Reply Pocket|The dark scratch on the glass divides the flash into an unmistakable pair.
Listener's loop|Speaking Rail|A loop on the answering cord fits a watcher's hand. The far light was being worked by somebody who had heard the valley.
""",
    ),
]

LEDGER["snow"] = [
    volume(
        "The Shut-in Pass House",
        "Lev shows you a guest register that stays blank through three days of snow. Read the signs of shelter in rooms that never opened onto the main hall.",
        "Storm bolt|Stove duct|Guest latch",
        """
Split crust|Outer Pantry|One loaf was broken from the dry side of the service hatch. Somebody ate without coming into the register room.
Tea leaf|Stove Recess|The old tea strainer hangs under an outside vent. The stove minder could send a warm drink to the far bunk.
Wool loop|Lower Bunk|A mitten loop hung within reach of the guest's good hand. Lev finds evidence of a traveller looked after in private.
""",
    ),
    volume(
        "The Rookery's Night Exchange",
        "Edda knows the birds' route now. Three unopened exchanges decide who the letter was for when it had no person's name.",
        "Perch rail|Letter drum|Dawn shutter",
        """
Folded seed|Feeding Slot|The seed is wrapped in the post office's scrap paper. Children fed the birds without being asked to read the letter.
Roof tag|Open Perch|Three houses share one perch tag. It names the place where a messenger can land rather than anybody living there.
Blank receipt|Last Tube|The receipt is signed by every reader and addressed to the next. Edda recognises a warning meant for a whole hillside.
""",
    ),
    volume(
        "The Stair Inside the Ice",
        "Runa's survey shoes have worn out, but the lowest stair is still under moving ice. Recover three bearings solid enough to put on tomorrow's map.",
        "Staff collar|Melt sluice|Bearing hood",
        """
Stone socket|Fixed Landing|A chipped socket still grips bedrock. It gives the stair a starting point that cannot drift with the ice.
Dragged line|Melt Gallery|The mark curves gradually, without a footprint beside it. The ice itself drew the route of the loose staff.
Summer sight|High Landing|Two notches line up above the fixed socket. Runa can measure tomorrow's drift from a stable pair of sights.
""",
    ),
    volume(
        "The Astronomer's Inside Coat",
        "Ora embroidered one chart on the outside of a coat and another inside. Three fittings show how a traveller actually wore the return sky.",
        "Hem roller|Cuff turner|Star pin",
        """
Two-faced clasp|Fastening Niche|The clasp can fasten from either face without taking off a mitten.
Short sleeve|Cuff Walk|A seam ends a thumb's width early, leaving room to roll the return stars into view.
Little button|Tailor's Niche|The last button covers the wearer's home star. Lift it, then fasten it again, to mark the return bearing by touch.
""",
    ),
    volume(
        "The Relief Sledge Vault",
        "Hedd can account for his supplies and for the people who came back with them. Three pieces of harness show how the same sledge served both journeys.",
        "Runner jack|Harness beam|Relief hatch",
        """
Low hook|Freight Rack|A low hook kept heavy food crates down against the runners on their outward trip.
Soft strap|Passenger Rack|One loop of broad wool spreads a load across a seated person's shoulders without pinching.
Half blanket|Hearth Rack|The ragged half matches a blanket still on the sledge. Nobody was sent outside until both the travellers and the pullers were warm.
""",
    ),
    volume(
        "The Doubled Meridian",
        "The observatory saw two first lights. Mellis wants both observers properly named on the permanent brass plate.",
        "East slit|Relay tilt|Clock release",
        """
Dawn scraper|Lens Keeper's Bay|One observer scraped frost from the true east slit. A curved nick on the tool matches the outer pane.
Brass shim|Mirror Keeper's Bay|A second observer wedged the relay mirror at a low angle to receive the valley's dawn.
Double nib|Registrar's Bay|The old registrar used one pen with two nibs to rule paired entries. Mellis can restore the smaller name without erasing the first.
""",
    ),
    volume(
        "The House beyond the Border",
        "Kes has added a depot to the printed map. Recover the three provisions a traveller could count on past its last horse.",
        "Signal shutter|Supply lift|Sledge catch",
        """
Blue wick|Flame Locker|The blue wick burns slowly enough for one whole night watch. A late walker could wait by the beacon until morning.
Split cake|Trail Locker|A handspan of ration cake was divided while it was still warm. One half stayed for the next traveller.
Copper tag|Return Locker|The tag leaves a bright scratch where a returning sledge hangs it. The depot kept account of arrivals as carefully as departures.
""",
    ),
    volume(
        "The Listening House",
        "The six windows have answered. Carry three small keepsakes through the listening rooms, so Tavi can bring the valley's answers home to Ina.",
        "Hearth light|Ridge echo|Return pane",
        """
Kitchen chip|Near Window|A blue chip fits the missing edge of Ina's saucer. That night somebody kept the pieces when it would have been easier to sweep them out.
Wool winding|Middle Window|A ribbon wound on the relay cord softened its knock. A sleeping child could stay asleep while the watch answered.
Plain ring|Far Window|A plain brass ring has no guild stamp or crest, only the mark of a hand. Tavi closes hers around it and carries it down to the bell.
""",
    ),
]
