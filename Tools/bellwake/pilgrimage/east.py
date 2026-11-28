"""The kilnkeepers' road and the night survey, the eastern half of Bellwake's pilgrimage."""


def dungeon(region, title, keeper, intro, ending, relic, rows):
    wings = []
    mechanisms = ("sluice", "lantern", "balance", "weave", "tide", "chime")
    for row in rows.strip().splitlines():
        name, source, observation, question, choices, result, mechanism = row.split("|")
        options = choices.split("/")
        (correct,) = [j for j, item in enumerate(options) if item.startswith("*")]
        options[correct] = options[correct][1:]
        assert len(options) == 3 and all(options) and mechanism in mechanisms
        wings.append(
            dict(
                name=name,
                source=source,
                observation=observation,
                question=question,
                options=options,
                answer=correct,
                result=result,
                mechanism=mechanism,
            )
        )
    assert len(wings) == 6
    return dict(
        region=region,
        title=title,
        keeper=keeper,
        intro=intro,
        ending=ending,
        relic=relic,
        wings=wings,
    )


DUNGEONS = []

DUNGEONS.append(
    dungeon(
        "glass",
        "The Upside-Down Spring",
        "Nell, spring finder",
        "Water runs down the outside of Nell's tall glass gauge while the beds below it go thirsty. She has brought the only thing the old drawings omit: her grandfather's chipped drinking cup.",
        "The gauge fills from beneath and the first spill finds the beds. Nell hangs the chipped cup by the outlet for whoever comes up the hill tomorrow.",
        "The spring cup",
        """
Cup Stair|Three cups mortared into a step|Each cup has a notch at its lip. Looking downhill, the notches point at the pear bed, the bench, and the bare wall; only the pear bed holds a fourth cup.|Where did the overflow keep going?|The bare wall/*The pear bed/The bench|A damp seam opens between the pear roots and the stair.|sluice
Whistle Neck|The potter's gauge sample|When held under water, the black sample traps a bubble under a closed lip. The white one has a pinhole above the lip; the red one has a hole below the waterline.|Which neck lets trapped air out without draining the gauge?|The red neck/The black neck/*The white neck|The pinhole gives a single high whistle as the column rises.|chime
Borrowed Shade|A tile thrown by three shutters|At noon the mark left by the east shutter lies short of the crack. The west shutter's mark runs past it. The remaining shutter casts a mark halfway between the others; the root lies halfway between their tips.|Which shutter once sheltered that root?|*The middle shutter/The east shutter/The west shutter|Under the restored shadow two tiny leaves uncurl.|lantern
Silt Pocket|A mason's cutaway|Heavy grit rests at the bottom of the little sump. The lowest opening is buried in it; the highest is above the old water stain. Only the side opening lies between the two.|Which opening supplied clean running water?|The bottom opening/*The side opening/The top opening|Clear water pulls a thread of blue dye into the supply line.|tide
Measure Shelf|Four rings on a glazed shelf|A square cup fills two little round cups. A tin ladle fills one little cup. The missing gauge vessel must hold three little cups before its notch spills.|Which pair measures the missing volume?|Two square cups/Two tin ladles/*Square cup and ladle|The replacement vessel overflows at the old chalk mark.|balance
Written Current|A ribbon tied to a root|The washed-out arrows have lost their heads. Along one channel ribbons all lean down toward the village; along the second they lean uphill from a bubbling vent. In the third they hang dry.|Which line needs the mark for spring water entering the works?|*The uphill ribbons/The downhill ribbons/The dry ribbons|Nell paints the small inward curl her grandfather drew on his cup.|weave
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Seedblowers' Treasury",
        "Perrin, bulb keeper",
        "The drawers marked treasure contain hollow seed-bulbs, each hardly bigger than a plum. Perrin asks you to find which ones held a vanished hillside orchard.",
        "Six living seeds leave the treasury in a lunch tin lined with wool. The inventory changes from six treasures under glass to six trees out on loan.",
        "The pip in amber",
        """
Widow's Pip|A peddler's seed bill|The bill promises two seeds from each fruit. Its drawing shows a pear cut in half with one pip in either half; beside it are a three-stoned plum and a seedless little quince.|Which fruit matches the bill?|The plum/The quince/*The pear|Perrin inks the pear's name on the first blank tag.|balance
Bell Jar|A scratch in a jar collar|A stiff seal leaves one continuous scratch; a loose seal leaves skips. One collar has a continuous line above a dust-free ring, one a dashed line, one only the dust of an empty shelf.|Which bulb stayed sealed?|*The ringed collar/The dashed collar/The dusty collar|A single intact pip rattles above the unbroken ring.|chime
Morning Drawer|A faded grafting calendar|The nursery sign says east windows warm first. The first-warm drawer held early pips; the second-warm drawer held late ones. The north store had no window.|Which set belongs by the east window?|Late pips/*Early pips/Windowless stock|A faded sunrise painted on the drawer pull shows through the polish.|lantern
Rain Tally|The roof keeper's cup|One bead on the string stands for one full cup of rain. The shallow bed needs two cups; the deep bed needs four. Three beads hang against a dry fourth knot.|Which bed can take its full measure today?|The deep bed/Both beds/*The shallow bed|The shallow bed takes the water without exposing its roots.|sluice
Twice-Grafted Limb|A split ash label|The first graft wears a red tie. A blue tie joins a new shoot that grows out of the red-tied limb. A green tie belongs to a separate stump.|Which tie belongs to the second graft on the same tree?|The green tie/*The blue tie/The red tie|A small drawing of the second graft completes the orchard family tree.|weave
Return Parcel|An orchardman's parcel net|One parcel carries marks for salt water. Another still holds dried moss that needs fresh water. The third is lined with soot to keep it dry. The pips are labelled for a freshwater planting.|Which parcel can carry the pips as labelled?|*The moss parcel/The soot parcel/The salt parcel|Perrin closes the damp moss around the orchard's youngest branch.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Span of Little Weights",
        "Ami, bridge clerk",
        "Ami has carried kettles over this bridge since she was small enough to ride in one. The old span has folded into the ravine, leaving its six balance houses perched on separate ledges.",
        "Ami crosses with one full kettle and returns with three empty ones from the far bank. The bridge makes the same low note on both journeys.",
        "The brass kettle weight",
        """
Tin Toll|The bridge keeper's scale|A full kettle balances three empty kettles. One empty kettle balances two iron disks. A faded receipt charges toll by disk, even if a kettle has a hole.|How many disks paid for the full kettle?|Three disks/*Six disks/Five disks|The original toll fits a punched row in the oldest receipt.|balance
Returning Chain|A model lifting chain|The round link passes the model guide. The wide link jams it. The split link passes but pulls apart when the model span rises.|Which link can return under tension?|The split link/The wide link/*The round link|The chain climbs back through its guide and stays joined.|weave
Underlook|A bracket with a polished patch|The inspector viewed the underside from the bank. The near mirror shows the parapet; the far mirror shows the sky. The tilted corner mirror shows the missing bracket's shadow under the deck.|Which mirror served the inspector?|*The corner mirror/The near mirror/The far mirror|Ami spots a second bolt hole hidden behind the old bracket.|lantern
Ferry Level|The bridge float's route card|At low water the float lies below both hooks. At the middle line it touches only the short red lifting chain. At the high line it fouls the deck. The card calls for one chain under tension.|At which water mark did they raise the first leaf?|The low line/*The middle line/The high line|The leaf rises just enough to receive its latch.|tide
Sounding Joint|Three wooden pegs|The clerk tapped every peg after the kettle crossed. Two gave the same clear knock before and after; the third changed from a clear knock to a rattle. Her rule says a changing note marks a loose joint.|Which peg did she mark?|The first peg/The second peg/*The third peg|A new shim settles the rattling joint.|chime
Gutter Bend|The folded leaf in rain|The fixed gutter runs toward a wall. Of the two swinging gutters, the outer tips toward the ravine when the leaf rises and the inner tips back into the hinge. Water is meant to clear the hinge.|Which gutter belongs along the rising leaf?|*The outer gutter/The fixed gutter/The inner gutter|Rain leaves the joint in a clean arc over the ravine.|sluice
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Lanterns' Dress Rehearsal",
        "Solvi, slide painter",
        "Behind the shuttered signal theatre, Solvi finds a box of rehearsal slides. Their painted houses look like toys until a moving speck in the corner turns out to be her own grandmother at a window.",
        "The rehearsal throws a ribbon of lantern-light across the roofs. Solvi paints her own window into the final slide, with its shutter open.",
        "The open-window slide",
        """
Left-Hand Wave|A rehearsal slide in its frame|The lens reverses left and right on the screen. The scene needs a wave on the audience's left. A centre figure stays in the middle either way.|Which painted figure supplies the wave?|The left figure/*The right figure/The centre figure|The little hand on screen waves from the correct window.|lantern
A Finger of Rain|A miniature theatre roof|Water follows the downturned edge of a slide. In the flood scene the stream must touch the painted bucket before the black line for the street. The left groove reaches the street first, the centre reaches the bucket first, the right misses both.|Which groove made the stage rain?|The right groove/The left groove/*The centre groove|A bead rolls down the painted roof and hangs above the bucket.|sluice
Lamplighter's Step|A paper actor with two threads|The blue thread raises both feet; the grey thread raises just the right foot. The next painted footprint belongs to the right shoe while the left shoe rests on its old print.|Which thread produces the step?|*The grey thread/The blue thread/Both threads|The paper lamplighter climbs the stair without leaving the ground.|weave
Last Row|The back-row listener's card|A thick curtain swallowed the second note; a thin curtain let both through. With no curtain the falling shutter rattled over the first. The card records two notes and no rattle.|What hung behind the actors?|The thick curtain/*The thin curtain/The bare frame|From the last row both bell strokes carry clearly.|chime
Quiet Descent|A stage counterweight|The moon cutout falls with one lead bean and rises with three. Two beans leave it still when the painter takes her hand away. The dusk scene needs a moon that can be held motionless.|How many beans belong in the dusk bag?|One bean/Three beans/*Two beans|The paper moon hangs still enough to paint its reflection.|balance
Empty Theatre|A score on a tide clock|The matinée started one mark before the highest water. The evening show started two marks after it; the morning rehearsal stopped at low water. The row with the largest audience is stamped two marks after high.|Which show filled the house?|*The evening show/The rehearsal/The matinée|Solvi finds her grandmother's name on the evening cast list.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Quarry That Floated",
        "Ires, raft mason",
        "The quarry ledgers call the mountain an island, though the sea is days away. Ires has found a little boat-shaped chisel box buried upside down in the highest cut.",
        "When the pool returns, six ledges become the shore of a small inland sea. Ires launches the chisel box with a dry towel for a sail.",
        "The mason's toy boat",
        """
Inward Shore|A map cut into a pumice slab|Every inlet on the map is drawn as a notch in the edge. The missing piece has a tongue of stone pointing into the water, with notches on either side. Of three old names, only one describes land sticking out.|What belongs on the missing piece?|The twin inlet/The deep basin/*The long point|A stone tongue meets the map like the last tooth of a comb.|weave
First Float|Two rafts at a mooring|Both rafts have room for four blocks. The striped boatman loads dry pumice; the dotted boatman loads heavier wet paving stone. Dots lie lower on the old landing posts than stripes when both boats carry four.|Which boat needs the deeper berth for the same load?|*The dotted raft/The striped raft/Either raft|The paving raft settles in the deep berth without touching bottom.|tide
Chisel Echo|A chalk map of three galleries|A shout takes one count to reach the fork, then two counts down the rose branch, three down the green, and four down the white. Its echo follows the same path back. Ires hears a return at eight counts.|Which branch is open all the way?|The white branch/*The green branch/The rose branch|Beyond the green gallery a stone mason's lunch cup answers the call.|chime
Yellow Peel|A cut through five beds|A yellow seam lies above red shale and below blue glass. The missing sample held the seam and the bed immediately beneath it. The white grit rests on the blue glass.|Which bed should be in the sample with the yellow?|Blue glass/White grit/*Red shale|Ires pairs the flaking red bed with its thin gold rind.|balance
Water Reader|An oiled page of contour rings|Water floods the lowest ring first. A small ring fully inside another marks a summit when its figures rise inward, a pit when they fall. By the east hoist the figures run nine, six, three toward the centre.|Where does water stand longest as the pool drains?|*Inside the east rings/On the outer ring/On the hoist roof|The east hollow fills a little after the main channel runs dry.|sluice
Stone Boat|An overturned chisel box|One broad face has a cross scratched through the pitch. The other has a tiny moon and a shiny patch where the moon rode against water. In the mason's picture the shiny patch sits at the waterline, under the lid.|Which face belonged below the lid on the toy's maiden voyage?|The cross face/*The moon face/The bare lid|A line of wet pitch traces the old waterline exactly.|lantern
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Kiln of Unequal Hours",
        "Tollin, night fireman",
        "The kiln clock has twelve hours, but its potters went home after only nine bell strokes. Tollin has been blamed for the three missing hours since he was an apprentice.",
        "The kiln once cooled in silence for three strokes so a sleeper could wake to the sound of cooling glass. Tollin crosses out an accusation in his own handwriting and leaves the old clock's silence intact.",
        "The quiet clock pin",
        """
Bead Tooth|Two rings from the kiln clock|The little ring makes three turns while the large ring makes one. A white bead passes the doorway once on each turn of the little ring. The fireman counted six passes.|How many large-ring turns marked that shift?|Three turns/*Two turns/Six turns|Tollin finds a two-turn shift marked in the margin.|chime
Night's Colour|A chipped timing tile|Each hour darkens one stripe. The stripe nearest the hook was shielded on the first hour only. There are five stripes of equal darkness and one paler stripe, now mounted at the bottom.|Where was the hook when the tile was fired?|At the top/Across the middle/*At the bottom|A hook-shaped patch fits the pale stripe with a finger's width to spare.|lantern
Dinner Break|Three clay shift tokens|The bowls were filled after the damper closed and cleared before the pots came out. On the ramp one set of prints crosses the damper rope but lies under the cart tracks that took the pots away.|Which event could have left those prints?|*Bringing dinner/Lighting the first fire/Returning the empty cart|A soup spoon is found just beside the crossing prints.|tide
Clockcloth|A loop of knotted cloth|A loop returns to its starting pin after four steps. On the first step the red knot leaves the pin. After eleven steps the cloth will next bring that knot back in one more step. A loose knot now sits one full loop behind red.|When will the loose knot reach the pin relative to red?|Two steps later/*On the same step/One step earlier|Two knots line up over the single quiet-hour pin.|weave
Singing Pot|A stacker's kitchen scales|An empty singing pot weighs the same as two ordinary lids. A padded lid weighs one ordinary lid and a sand bag. The storeman wants the weight of a singing pot plus a sand bag but has no pot to hand.|Which substitute matches his weight?|Two padded lids/Three ordinary lids/*One ordinary and one padded lid|The balance shows how they tested the timer without wasting a pot.|balance
Last Draw|A clock cup with a sliding weir|Opening either narrow notch empties one cup per stroke. Opening the broad notch empties two. Four cups must drain in precisely two strokes while one narrow notch stays shut for repairs.|Which single notch meets the rule?|*The broad notch/The free narrow notch/The shut narrow notch|The clock resumes its three silent cooling hours.|sluice
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Orchard Under Green Fire",
        "Anet, winter grafter",
        "After dark the orchard glows green from below. Anet suspects the glow once warned her great-aunt when to carry the youngest trees indoors.",
        "What shone under the roots was lamplight passing along the old gardeners' windows. Anet leaves one light burning so the night shift can find its gloves.",
        "The green root window",
        """
Sleepless Pear|A leaf diary in green ink|In this orchard every frost night left a mark on the glass, but only hard frosts curled the lowest leaves. Three nights are recorded: clear glass and flat leaves, marked glass and flat leaves, marked glass and curled leaves.|Which entry demanded a move indoors?|The clear night/The flat marked night/*The curled marked night|Anet adds a little hook beside the entry for hard frost.|lantern
Double Root|A grafter's family tree|Aunt Cella grafted the gold pear to the thorn. Her nephew grafted the green pear to a branch of the gold. The scion you carry has thorn roots, a gold lower join, and a green shoot.|Whose graft is the youngest join?|*The nephew's/Aunt Cella's/The thorn grower's|The green tree gets both family marks on its label.|weave
Window Orchard|A rain-stained pane schedule|Six panes form three pairs, each pair admitting one beam when both are clean. One left pane is already clean in every pair. Anet can clean two right panes before dark.|How many complete beams can she restore?|One beam/*Two beams/Three beams|Two lights reach the roots before the frost comes.|balance
Drain Pearls|Pips set in a drain map|The lower drain joins the cistern directly. The upper drain joins the lower drain. The side drain feeds only the pond. Anet found a pip in the cistern that had passed through two drains in succession.|Where did its journey start?|The side drain/The lower drain/*The upper drain|Anet finds the empty pear skin at the upper grating.|sluice
Cold Bell|A wind bell with an ivy tie|The bell rings only on a north wind if its ivy tie is tight. Last night the bell rang. This morning the tied bell still hangs beside an undisturbed loose bell that rings in any wind.|What can the sound of the tied bell establish?|*North wind reached it/The ivy was loose/No frost was possible|The weather entry gains a wind arrow instead of a guess at the temperature.|chime
The Red Basket|A pan of ice beside three baskets|As ice melted into the pan, a cork floated up until it released the red basket. The green basket releases when the water falls below the cork; the grey basket has no release line. A red basket now hangs open.|Which change released the red basket?|A falling level/*A rising level/An empty pan|The released basket holds the wool wraps for the saplings.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "glass",
        "The Mountain's Second Mouth",
        "Siv, signal listener",
        "Six kiln districts once sent their flood warning through a gap in the mountain. Siv has spent years listening at the gap and heard nothing louder than her own sleeve in the wind.",
        "When Siv holds her bell still, the answering light comes from the far snowfields. The missing half of the warning travelled by sight, and somebody across the pass kept watching for it.",
        "The answering lens",
        """
Six Throats|A mason's tracing of the gap|The speaking tubes join in pairs, then the three pairs join one mouth. A plug in a single pair's shared tube silences exactly two districts. Silencing all the pairs would stop six; a plug before the first joining stops only one.|Where was a plug that silenced precisely two?|The final mouth/*One shared pair tube/A single district tube|Two painted signatures appear on the lifted plug.|chime
Pulse Catcher|A smoked-glass score|A long flash lasts as long as two short ones. A score shows a short, a pause lasting one short, then a long. Four equal boxes are ruled across the film.|Which box must be dark?|The fourth box/The first box/*The second box|A clean dark interval appears between the two messages.|lantern
Messenger's Knot|A glove that grips a signal line|The glove pulls a square knot through its ring, but a bow jams. A single strand runs through without moving the glove. A load must move the glove, then pass cleanly through.|Which binding transmitted the pull?|*The square knot/The bow/The bare strand|Siv feels one firm tug with no snag afterward.|weave
The Missing Ward|A tally of receiver flags|The east, west, north and south wards were paid for four flags. East and west returned theirs. North's flag is stitched into the tally cover. Only one ward could still be flying its original flag.|Which ward should the listener search?|The east ward/*The south ward/The north ward|Beyond the gap a shred of the south ward's flag still lifts in the wind.|balance
Spring Between|Two cisterns and an old spill chart|Water from the upper basin must touch the witness stone before reaching the lower basin. The short route bypasses the stone. The long route passes it on the way down. The ring route returns to the upper basin.|Which path proved a warning had actually passed?|The short route/The ring route/*The long route|The witness stone darkens and a white thread rises at the far end.|sluice
Snow Reply|A message timed against the mountain pool|The snow watch replied after the first rising-water mark but before the second. Of three frames, the first shows dry steps, the next shows one submerged step, and the last shows two. Marks are cut one step apart.|Which frame could hold the reply?|*The one-step frame/The dry frame/The two-step frame|A pale answering flash emerges above the single wet step.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The House of Thirteen Mittens",
        "Lev, stove minder",
        "Thirteen mittens hang over Lev's stove and twelve places are set for supper. Before he gives you a bed at the pass house he wants to know who they kept the odd mitten for.",
        "The thirteenth mitten stayed by the door for the hand that worked the cold outside latch. Lev leaves it there and lays an extra spoon at supper anyway.",
        "The latch mitten",
        """
Hearth Ring|A rack with thirteen pegs|Each of six travellers hung both mittens together. All twelve mittens came back down in pairs; the last peg stands alone beside the outside latch. Its mitten is worn only on the palm.|Who used the odd mitten?|The cook at the hob/The sleeper under the eaves/*The person at the latch|Lev turns the worn palm over. It fits the iron curl outside.|weave
Supper Stone|A cook's slate rubbed with tallow|Two small bowls hold as much as one great bowl. Four small bowls and three great bowls are already filled. Six great bowls' worth of soup stood in the pot before supper.|What is left in the pot?|*One great bowl/Two great bowls/One small bowl|A ladle scrapes up one last complete helping.|balance
Frost Alphabet|The draught keeper's window|Breath frosts the inner pane only. Snow wipes the outer pane only. A crescent stayed clear while the inner pane frosted overnight, and vanished when somebody wiped that pane with a sleeve.|Which side held the crescent mark?|The outer pane/*The inner pane/Between the shutters|A waxy crescent comes off on the sleeve, still smelling of lamp oil.|lantern
Melt Tin|A tin with two hanging cups|The upper cup receives roof drips until it tips into the lower one. Only the lower cup has a spout to the hearth. The hearth is wet and the upper cup presently hangs empty.|Which cup must have held water most recently on its way to the hearth?|The upper cup/Both at the same instant/*The lower cup|A row of splashes points from the lower spout to the cooling stones.|sluice
Door Singer|A loose loop of sleigh bells|The inner door has no bells. The outer door rings once each time it moves through its full arc. From inside you hear one ring entering, then two rings after supper. Lev watched the outer door close before supper.|How many full outer-door movements followed supper?|*Two movements/One movement/Three movements|Lev remembers opening the outer door for the late night messenger and closing it again.|chime
The Borrowed Mark|Two scratched water basins|The left basin holds a ladle at its scratched line. The right basin is twice as wide with straight sides and the same depth. Both begin empty. One ladle is poured into each.|Which waterline sits farther below its own scratched line, if the scratches are at equal heights?|The left basin/*The right basin/Neither basin|A second ladle in the right basin touches the borrowed height.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Rook Post at Blue Hour",
        "Edda, night postmaster",
        "A rook returns to the pass with a letter looped round its leg and no address on the outside. Edda can identify every roof the birds have visited from what clings to their feet.",
        "The address turns out to be a row of roofs rather than one house. As Edda sends the letter onward, every light along the ridge answers in turn.",
        "The blue-hour dispatch",
        """
Ink Foot|A white felt landing pad|The dye shed leaves blue chalk. The orchard leaves pear pollen. Where a foot strode on the pad, blue chalk lies beneath pollen in the same print. The upper dust was picked up later.|Which stop came first?|The orchard/*The dye shed/The white pad|A blue smudge gives Edda the first stop in the letter's journey.|lantern
Short Wing|A postman's model harness|Either one large tube or two small tubes fit a band. This rook needs one small tube for a reply and one for the outward letter. A single large tube takes the whole band even when half empty.|Which loadout can keep the two messages in separate tubes?|A half-filled large tube/One large and one small/*Two small tubes|The two tiny tubes settle under opposite wings.|balance
Roof Weathervane|A string of rooftop badges|Edda flies the route in a loop: pantry, loft, dovecote, pantry. A missed visit crosses out that stop without changing the order of the others. The badges read loft, dovecote, loft.|Which badge is missing between the second and third prints?|*The pantry badge/The loft badge/The dovecote badge|Edda knots the pantry ribbon between the other two.|weave
Wingbeat Window|A bell above the post flap|One arriving bird makes two knocks. One bird leaving makes one knock. Edda saw exactly two birds pass the flap and heard three knocks. There was no other noise.|How many were arriving?|None/*One/Two|One landing is entered in the arrival book and one in departures.|chime
The Long Way Home|A spring-fed drinking station|The white roof's water comes from the upper trough. The green roof's water comes through the white roof. A third roof takes water straight from an independent well. One leaf stained the upper trough but never reached the well.|Which roof's water could remain unstained even if all trough water kept flowing?|The white roof/The green roof/*The well-fed roof|The rook's clean feet fit the well keeper's landing cloth.|sluice
Blue Seal|A letter case with a float latch|At blue hour the water rises through three marks. The first shuts the outward side, the second opens the inward side, and the third shuts both. An incoming letter is inside, dry, with the outward side still latched.|At which mark could the letter have entered?|*The second mark/The first mark/The third mark|The letter bears an inward stamp from the narrow middle opening.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Stair Beneath the Glacier",
        "Runa, ice surveyor",
        "A line of cut steps disappears beneath a lip of blue ice. Runa's mother marked them in summer by tying counting knots in a length of red wool; winter has brought that wool to the surface a full courtyard away.",
        "The tied wool still leads from the bottom landing to the top. Runa marks where the moving ice will carry tomorrow's stair, instead of drawing today's steps a little darker.",
        "The summer counting line",
        """
Red Line|A knot ledger for an old stair|The first knot stands for the landing. Each of the following knots stands for two steps higher. The lost survey peg is tied to the fourth knot, with the landing counted as first.|How far above the landing did the peg stand?|Eight steps/Four steps/*Six steps|An old wedge mark sits six steps up from the landing.|weave
Bowl of Stars|A water bowl in a survey tripod|A stationary bowl shows a star reflection only from one marked viewing peg. Lift that peg too high and the rim blocks the reflected light; too low and the tripod brace blocks it. The preserved sketch shows a rim, a star, and a brace with clear space on both sides.|Which peg height reproduced the sketch?|*The middle notch/The top notch/The bottom notch|Runa sights along the old line and picks out the stair's true bearing.|lantern
Step Singer|Three paths around an ice fin|A call returns along the same path it took out. The left route takes two counts one way, the middle takes four, the right takes five. A return comes after ten counts.|Which opening carried the call?|The left route/*The right route/The middle route|Something hollow under the right fin returns the last note of Runa's call.|chime
Thaw Cut|A groove shared by two channels|The west channel reaches the groove six beats after its gate lifts. The east takes four. For the two streams to meet there at the same moment, the slower stream must start first.|When should the east gate lift?|Six beats before west/Four beats after west/*Two beats after west|The melt streams join without sweeping the red wool off its peg.|sluice
Knife Edge|Two sledges on one counterbalance|The empty red sledge balances the empty blue one. One crate weighs two survey bags. Red now carries a crate; blue carries one survey bag. Runa must level them by adding cargo only to blue.|What must blue take?|*One survey bag/One more crate/Two survey bags|The two empty runners leave matching tracks beside the balanced cargo.|balance
Old New Ice|A roof drip and the top step|The drip only reaches the step while the basin overflows. The overflow line is above the mark left by yesterday's water. Today an icicle hangs from that very drip, and the hollow beneath it holds fresh water.|Which level must have been reached since yesterday?|The yesterday mark only/*The overflow line/The empty basin floor only|The red wool points to a landing that was under water this morning.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Tailor of Falling Stars",
        "Ora, sky embroiderer",
        "Ora stitches the observatory's star charts into coats so a traveller can read them with a mitten on. Her latest coat has a whole constellation tucked into the sleeve where nobody can see it.",
        "The sleeve was meant to be turned back: its hidden stars are the view behind a homeward walker. Ora finishes the cuff with room for one small ordinary button.",
        "The homeward cuff",
        """
Inside Sleeve|Two stitched travelling fish|The pattern shows two fish pointing nose to tail along a straight seam. Turning the entire sleeve end for end turns both fish. Before the turn their two noses pointed toward the cuff.|After the turn, where do both noses point relative to the cloth itself?|Toward the elbow/*Still toward the cuff/Toward each other|Ora keeps the seam intact and turns the whole sleeve for the homeward chart.|weave
Needle Compass|A dial beside a star frame|The dial advances a quarter turn each time the big wheel clicks. It begins at the top, moving clockwise. Five clicks have passed since the needle last stood at the top at the start of the test.|Which side does the needle reach?|The bottom/The left/*The right|The first bright star drops into its buttonhole on the right.|chime
The Missing Button|A child's coat and a box of weights|A moon button weighs three seed buttons. A sun button weighs two moon buttons. The torn flap holds the circular mark of one sun button, but the spare box has only seed buttons.|How many seed buttons replace its weight?|*Six seed buttons/Five seed buttons/Three seed buttons|The repaired coat hangs straight on its peg.|balance
Fox's Dip|A tracing of a star reflected in a pond|A pond reflection reverses up and down. It preserves left and right. On the reflected tracing the fox star lies lower and to the left of the bright eye star.|Where did the fox actually shine relative to the eye?|Below left/*Above left/Above right|A prick of chalk above the eye mends the only misplaced star.|lantern
Running Dye|A narrow dye tray|Clear rinse water must travel over the sleeve before it touches any loose dye. The upper rack feeds the middle rack, which feeds the lower rack; each rack drains freely into the next. The loose dye belongs on the middle rack.|Where should the sleeve go?|On the middle rack/On the lower rack/*On the upper rack|The thread takes its rinse without a second blue stain.|sluice
Harbour Coat|A pilot's tide buttons|The pilot fastened a low button at low water and a high button at high water. Between them his diary says he used the middle button. His route lasted from just after low to just before high, reaching neither extreme.|Which button wore shiny on that journey?|*The middle button/The low button/The high button|A worn middle button matches the one sewn inside the pilot's chart sleeve.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Pantry of Long Winters",
        "Hedd, expedition cook",
        "Hedd's cupboard reaches farther under the mountain than the great telescope does. Between its shelves lie messages from a night when the relief sledges went down the pass with salt and came back laden with people.",
        "The pantry register names everyone who ate and no one who paid. Hedd puts today's soup beside the register and leaves the pencil there for the next cook.",
        "The ladle with two notches",
        """
Empty Places|A cook's sketch of a bench|The first sitting filled every one of five places. Two diners stayed for the second sitting; all the other places filled with new people. No diner changed seats during a sitting.|How many different people ate?|Seven people/*Eight people/Ten people|Eight separate spoon marks run along the bottom of the sketch.|balance
Leftover Light|Three lantern wicks|A long wick lasts two watches, a short wick one. The cook must light three successive watches without a gap. The lamp takes one wick at a time, and the long wick is to be used completely before changing it.|When should the cook fit the short wick?|Before the first watch/After the first watch/*After the second watch|The third watch begins with enough light to read the salt measures.|lantern
Yellow Pot|A cook's sketch of three lids|The yellow pot is never used for tea. Soup takes the blue lid, though it can sit in any pot. The yellow pot presently has the red lid. Of soup, tea and porridge, exactly one food occupies each pot.|What is in the yellow pot?|*Porridge/Soup/Tea|Hedd lifts the red lid and finds a scorched oat stuck to its rim.|chime
One-Way Shelf|A sledge return rail|A spring pushes a crate from the top shelf to the middle and never backward. A second spring sends middle to bottom. A stamped crate reached bottom after passing exactly one spring since its stamp was applied.|On which shelf did it get the stamp?|The top shelf/*The middle shelf/The bottom shelf|A little stamping block is found under the middle rack.|weave
The Spare Pot|The measured broth cask|The cask began with six identical jugs of broth. One jug went to the night watch and two to the sledge crew. A pot must hold all the rest without overflowing. The three pots hold one, two and three jugs.|Which pot is just large enough?|The one-jug pot/The two-jug pot/*The three-jug pot|The last ladle leaves exactly one bright ring around the pot.|sluice
Ration Bell|The landing tide chart|The marker boat floats only from the second mark upward. The pantry sledges can cross the exposed flat only below the third mark. The cook's drawing shows both a floating marker and a sledge on the flat.|At which numbered mark were they together?|*The second mark/The first mark/The third mark|The sledge crew's supper is entered under the same mark as the rescue boat.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Observatory of Two Dawns",
        "Mellis, lens turner",
        "The east observatory records two sunrises on the morning after the flood. Mellis inherited both records from a careful observer who had never once written the same thing twice.",
        "The first sunrise travelled up the mountain in a chain of mirrors, long before the real sun cleared the rim. Mellis files both records under dawn and gives each observer a separate line.",
        "The twin dawn disc",
        """
Lower Rim|Two ruled horizons on a lens plate|One horizon is the rim of the mountain. A second line is the ridge's reflection in an upright mirror. Covering the mirror leaves only the upper line, and the real sun first appears above the surviving line.|Which line shows the true mountain rim?|The lower line/*The upper line/Both lines|Mellis rules a fine copper stroke along the real horizon.|lantern
Three Shutters|An observation log|A light seen directly through the east slit disappears if its shutter closes. A light from the relay mirror survives that closure unless the relay shutter also closes. The first dawn vanished only on closing the relay shutter.|What fed the first dawn?|A direct sunbeam/A lit kitchen hearth/*The relay mirror|A second slit in the wall catches the light from the relay shelf.|chime
Clock Drip|Two bottles scratched at equal heights|The left bottle gains one finger of water per stroke; the right gains two. The right starts empty; the left already stands two fingers up. Both fill at once while Mellis counts.|After how many strokes are they level?|*Two strokes/One stroke/Four strokes|Two floating needles meet at the fourth finger mark.|sluice
The Lower Weight|A lens cradle with two arms|A weight two handspans from the pivot balances twice that weight one handspan away. A lens hangs one handspan from the pivot. One matching weight hangs one handspan from the other side. Mellis replaces the lens with two identical lenses at the same spot.|Where must the single matching weight move?|Half a handspan out/*Two handspans out/Stay one handspan out|The double lens rests level and its two images meet.|balance
Observer's Hem|A stitched morning walk|The silver stitch goes under the blue at the east sill, then over the blue at the west sill. Following a loose end, the first crossing you meet is silver over blue, the second silver under blue.|From which sill are you reading?|The east sill/Both sills together/*The west sill|The log reads in order once its stitched walk begins at the west window.|weave
Winter Sun|A waterline below a hanging mirror|At a low waterline the mirror reflects stone; at a high line it reflects snow. Between the two it catches an amber strip of painted board. The first dawn was amber while snow still lay on the rim.|Where was the waterline for the amber record?|*Between the two lines/At the low line/At the high line|A sample of the amber paint sits in the back of the observer's log.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Beacon Beyond the Map",
        "Kes, ridge walker",
        "The printed map ends at a border of galloping horses, but a real path runs straight through their painted feet. Kes remembers a beacon beyond that border and a stranger walking away from it carrying a bell rope.",
        "From the last beacon you can read the market clock through the great lens. Kes folds the horses out of sight and adds a little square for the town at the bottom of the pass.",
        "The unprinted mile",
        """
The Map Fold|Three pinholes in a folded chart|The chart was folded once along a straight crease through its central pinhole. The two outer holes met when the chart shut. One outer hole lies three squares east of the crease.|Where must its partner lie on the opened sheet?|Six squares west/*Three squares west/Three squares east|The matched pinholes put the beacon just beyond the horse border.|weave
Noonday Relay|A ridge keeper's lantern table|The red lens passes only red light. The blue lens passes only blue light. Clear glass passes either. Two panes lie one after the other; the observer received blue light after both.|Which pair could have carried it?|Red then clear/Red then blue/*Blue then clear|A blue reflection touches the far ridge and stays there.|lantern
Two Messengers|A milekeeper's chart|At each stroke Lio walks one marker onward and An walks two, both toward the ridge. Lio begins three markers ahead. Once their positions match, An takes over the message.|After how many strokes can An take it?|*Three strokes/Two strokes/Six strokes|A pair of bootprints at the sixth marker shows the handover.|chime
Thaw at the Border|A triangular cistern mark|A bucket fills the lower channel in three pours. The upper channel holds twice as much as the lower. Both are dry and the upper must be full before the lower receives any water.|How many pours fill both channels?|Six pours/*Nine pours/Twelve pours|The ninth pour tips the witness cup at the border.|sluice
Dividend|A keeper's oil receipt|After filling two equal lamps the keeper had one flask left. Each filled lamp held two flasks. Nothing was spilled, and nothing else was filled.|How much oil did the keeper bring?|Three flasks/Four flasks/*Five flasks|The five-flask tab fits a pocket in the keeper's saddle blanket.|balance
Beyond the Horses|A water clock beside the last lens|An outward warning was sent at mark one. There are four marks in a cycle: one, two, three, four, then one again. The reply came three changes after the outward signal, while the water was still in its first cycle.|At which mark did the reply arrive?|*Mark four/Mark three/Mark one|A scrap of red rope lies in the drawer under the fourth mark.|tide
""",
    )
)

DUNGEONS.append(
    dungeon(
        "snow",
        "The Gallery of Small Replies",
        "Tavi, at the speaking rail",
        "Six little apertures in the gallery frame the six lights that answered the night of the flood. Tavi brought Ina's chipped breakfast saucer all the way up the pass to catch the last light on something from home.",
        "Six answers reach the saucer, each from a different window. Tavi sets it down and says, 'All this time I thought she called into an empty valley. Wait till I tell her who answered.'",
        "The six-window saucer",
        """
First Shutter|A lens log written in two hands|The hill called before either village replied. The orchard wrote that it answered after the mill; the mill wrote that its answer preceded the orchard. Neither reply was simultaneous with the hill's call.|Which of the three lights came second?|The hill/*The mill/The orchard|The first village window lights up just after the hill's white flash.|lantern
Sleeve and Spool|A mender's knot chart|Ina tied one knot for each outgoing call and two close knots for each reply. A strip reads: single, double, double, single. The knots are in four separated groups, and no group was cut.|How many replies did the strip carry?|One reply/Four replies/*Two replies|Tavi follows the strip with a fingertip and smiles at the second answer.|weave
The Kitchen Note|A saucer and three sample bells|The pantry bell rings twice outward, once on return. The ferry bell rings once whether going out or coming back. The kitchen bell rings twice on return only. The log says the reply came back as a pair of notes.|Which bell sent that paired reply?|*The kitchen bell/The pantry bell/The ferry bell|Tavi taps the saucer rim twice, as somebody in the kitchen did that night.|chime
The Open Door|A tally under the guest shelf|Four families had one room each. Each made space for one extra traveller. Two extra travellers found rooms before sunset and one after midnight. Nobody left before morning.|How many spare places remained at dawn?|Two places/*One place/Three places|A neatly folded spare blanket appears on the last peg.|balance
Shared Stream|Two catch cups fed by one channel|At the fork every second drop takes the left cup, starting with the first drop left. All other drops take the right cup. Five drops have fallen since the cups were emptied.|Which pair of marks is true?|Left two, right three/Left four, right one/*Left three, right two|The uneven pair leaves a tiny line on the saucer like two distant shores.|sluice
Saucer Sky|A tide record pasted inside the lid|The lowest water exposed the ferry sill. The ferry answered while the sill was exposed; the highest water covered the mill stop. The mill answered before its stop was covered. At the peak neither sill nor stop was dry.|Which claim fits both records?|*Both could answer below the peak/The ferry answered only at peak/The mill answered after its stop vanished|The final slit opens. Voices from the valley travel through the speaking rail, each keeping its own pitch.|tide
""",
    )
)
