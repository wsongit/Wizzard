"""Outdoor field books. Each numbered stop refers to the region's authored landmark index."""

SURVEYS = {}


def survey(key, title, brief, stops):
    rows = [row.split("|") for row in stops.strip().splitlines()]
    route = [int(index) for index, _, _ in rows]
    assert key not in SURVEYS and 3 <= len(route) <= 5
    assert len(set(route)) == len(route) and all(0 <= i < 6 for i in route)
    SURVEYS[key] = dict(
        title=title,
        brief=brief,
        route=route,
        clues=[clue for _, clue, _ in rows],
        records=[finding for _, _, finding in rows],
    )


survey(
    "the-uncounted-quay",
    "The fiftieth bowl",
    "Nell's harbour roll ends one household short. Follow the supper run to find where that household ate.",
    """
0|Find the drying fish in the southwest. The supper accounts were scratched where a cook could read them with wet hands.|Forty-nine strokes cross the rack beam. A fiftieth is shaped like a tiny boat instead of a house.
1|Follow the boat mark to the southeast mooring with the red sail. Look where a cook might pass a bowl aboard.|A flat place has worn into the gunwale at elbow height. Beside it a half-circle of green glaze matches the chip in Nell's supper bowl.
5|The glaze carries a stamp shaped like parted shells. Seek the hanging bell between stone ribs in the northeast.|Under the bell ledge is a narrow berth, with a spoon tucked in the bedding. The keeper slept ashore but always fetched supper by boat; his berth had never counted as a house.
""",
)

survey(
    "the-orchard-under-salt",
    "Where the pear could breathe",
    "Mett needs a sheltered pocket of soil for the last pear scion. His mother's recipe begins with a pinch of earth from the driest-looking hill.",
    """
4|Walk northwest to the white heaps in their shallow pans. Test the earth just outside the crust.|Even above high water the soil tastes of salt. A surviving sprig leans inland, away from spray borne through the gap in the rocks.
2|Read the wind's other trace on the V of timber stakes to the west. Compare their seaward and landward faces.|The seaward faces shine white. The backs carry soft green moss. One discarded stake has kept a thumbprint of dark loam beneath its heel.
0|Find a windbreak made of hanging silver fish on the southwestern trail. Look on its sheltered side for the same loam.|The rack shelters a pocket fed by freshwater drips. Mett presses his scion into the soil; a pear-tree root from the old orchard is already there.
""",
)

survey(
    "the-shoal-of-broken-spoons",
    "Paz's sounding line",
    "Paz has the soundings but the map lacks the pilot's sightline. Recover it from the shore so her rescue skiff can clear the shoal.",
    """
1|Start at the red-sailed hull in the southeast. Find the old angle scratched next to the tiller.|Two notches bracket the tall white tower when you sight from the stern. A third notch has been cut much lower, for a second landmark.
3|Find the pale tower with the red cap to the east. Check its lowest band for signs of a pilot taking bearings.|The band has twin tar thumbprints exactly a tiller span apart. Below them the pilot drew nine small ticks in a V.
2|Look west for the V of stakes from the drawing. Find what would have been visible above a loaded boat's bow.|Only the middle stake has a whitened tip. Keeping that tip below the beacon's cap puts the skiff in the old channel.
4|Check the shallow pans on the northwest rise for the colour of the mud at the channel mouth.|Black grit dusts the lowest pan, matching the grit in Paz's deepest sounding spoon. Her two bearings and a spoonful of mud agree.
""",
)

survey(
    "the-three-key-customs-house",
    "Nothing to declare",
    "The cargo entry has a seal but no price. Edrin wants to know whether the crate was stolen, sold, or given.",
    """
3|Begin at the pale eastern beacon. Its keeper could see which cargo boat left without calling at customs.|The log records a red sail departing with one crate aboard. Beside the cargo weight is a child's drawing of a blanket.
1|Inspect the skiff with the brick-red sail in the southeast. Look for a crate-sized mark where it would stay dry.|The deck shows a dry square under the thwart. Four threads of soft wool are caught in its nail heads; no corner has the bright scratch of a lock.
0|At the southwest fish rack, inspect the cord that held the blanket-makers' receipts out of the rain.|Half a receipt remains. The wool was paid for by the crew, in dried fish, one portion from each share.
5|The receipt bears the shell keeper's mark. Follow it northeast to the bell between the stone ribs.|A blanket patches the old keeper's hammock, and its hem carries every crew member's initial. Edrin files the crate as a gift delivered in full.
""",
)

survey(
    "the-lanternfish-rooms",
    "The lights under the boat",
    "Fia's guidebook says the fish will answer a lamp. Read the current and the cast shadows before putting the aquarium boat back into service.",
    """
2|Begin where nine stakes in the west split the current. Watch the two sides of the V.|Bright flecks gather only in the slow water. In the swift arm they disappear beneath the stake tips almost at once.
5|At the northeast bell, inspect the dark pocket between its two shell ribs. Compare it with the open shore.|In the shade the flecks are still bright. They move against the current in little groups, unlike reflections shaken off a lamp.
3|Go to the eastern tower with the red cap and read its shutter from the landward steps.|The old shutter has a black stripe that would have cut the beam for a whole watch. The pilots could still read the fish during that interval.
1|From the red-sailed ferry in the southeast, look under the side shaded by its sail.|The fish thread the quiet shadow beneath the hull. Fia's pilot can follow the living line without lighting a lamp that would hide it.
""",
)

survey(
    "the-salt-kiln-covenant",
    "A ration without a cart",
    "Aro remembers a season with no cart tracks, yet a winter's salt went out. Trace the cargo by its residue.",
    """
4|Find the three pans and cone of salt in the northwest. Compare the heap's cart face with its water face.|The cart face hardened untouched. The other face bears neat little bites exactly the size of a fish basket.
0|Follow the basket measure to the fish rack in the southwest. Check the empty baskets as well as the hanging catch.|Salt cakes still crust the weave beneath the fish scales. The cakes were small enough to travel with the day's catch.
2|At the nine-stake weir west of the rack, look for places a loaded basket could be passed from hand to hand.|Each alternate stake has two polished hollows at the same height. A row of waiting hands moved the cakes across without a cart.
1|Go to the southeast boat with the brick sail and compare its salt stains with the oven ticket.|A blue ticket chip fits a hollow under the ferry seat. The boat took small rations to each island, keeping the winter store off the flooded road.
""",
)

survey(
    "the-needle-strait",
    "A seam through the strait",
    "Sela has a patched mail sail and a chart with its coast rubbed pale. Match the repairs to places a pilot could stop to sew.",
    """
5|Start under the northeast shell bell, where its two stone ribs could shelter a needle worker.|The sheltered face holds a bronze needle, curved to pass through sailcloth. Its eye is packed with the same brick-red fibre as the oldest patch.
1|Compare that oldest patch with the red sail on the southeast ferry. Check which of the two faces has faded.|The outer face is sunbleached below a square repair. The patch shadow points to an old signal lamp rather than to the sun.
3|Seek the red-capped beacon in the east. Compare the square patch shadow with the frame of its lowest shutter.|The shutter has a matching square and a day's mail scratched on its rim. It was the southern landing's return signal.
2|From the western V of nine stakes, sight back along the seam's final row of stitches.|The stitches number the safe gaps in the weir. Read from this end, the patched sail is a route home rather than a list of damage.
""",
)

survey(
    "the-parliament-of-gulls",
    "Terms of the nesting shore",
    "Venn's old refuge order has lost a whole line. Observe how fishers and gulls actually share the coast before restoring its words.",
    """
0|Watch from the southwest rack where silver fish hang within reach of gulls. Look for deliberate gaps.|Two fish are always left on a low peg well clear of the nest ledges. The birds take these first when the boats return.
4|Go northwest to the shallow salt pans. Check whether their nearest lip carries feathers or bootprints.|The pans carry both, but no eggshells. The birds drink here and nest elsewhere; a blanket ban on every shore visit would protect the wrong place.
5|At the northeastern shell bell, inspect the ledges above the stone ribs without disturbing them.|The upper ledges hold eggshells and down. The lowest bell rope is wrapped in cloth so a passing hand cannot ring it by accident.
3|At the pale beacon to the east, look for the signal used while the bell stayed quiet.|A white shutter served in nesting season. Venn restores the missing line: pass by daylight and keep the shell bell still.
""",
)

survey(
    "the-pollen-post",
    "An address that blooms",
    "Iri's newest envelope has no ink on its corner, only a dusting of pollen. Find the tree the post was meant for before the season changes.",
    """
4|Watch the bees at the three wicker hexagons in the northwest. Inspect the yellow dust they leave in the first opening.|The pollen there makes an ochre smudge. The envelope holds pale green dust with longer grains; its messenger visited a different bloom.
1|Try the joined alder trunks under the rope in the southeast. Look beneath the sheltered second trunk.|A pale catkin brushes the stamp exactly where a carrier's thumb would rest. A loose fibre on the envelope is too long to have come from the tree.
3|Find the ochre kite over the eastern perch. Compare its long tow thread with the fibre beside the stamp.|One length of the kite's tow line runs through a loop for letters. Iri sends the reply along the same line while the alder is still flowering.
""",
)

survey(
    "the-charcoal-almanac",
    "One hearth, many hands",
    "A fence follows the charcoal burner’s survey marks straight across an old path. Trace what those marks measured before the fence went up.",
    """
2|Start with the round kiln and amber opening on the western trail. Compare its breadth with the rings on Bren's lid.|The smallest ring is exactly a hearth wide. Its two holes are soot-black from a cord pulled across hot charcoal.
5|Find the pale stone fern to the northeast. Look on its broad curl for another use of the measuring cord.|Two holes sit one cord-width apart. The land between the fern and the kiln is many cords wider, far too broad for the line claimed on the survey.
1|Inspect the binding on the two joined trunks in the southeast. Find the face of the rope that saw heat.|Only the loose end is charred; the bark and the tied end stayed cool. The burners reused the same cord at one hearth after another.
0|Finish at the southwest waterwheel and open flume. Check the old miller's fire ledger.|The mill charged one cooling pail per ring of coals. Bren's marks measured the workers' water shares, giving the fence no claim on the path.
""",
)

survey(
    "the-river-in-the-roots",
    "What held the first bridge",
    "Ors has rebuilt every plank of his bridge. Follow the old bridge’s strain through the living wood to see which part he never replaced.",
    """
0|Examine the open flume below the southwest mill wheel. Find the line where the last flood pulled on the wood.|The flume boards carry straight scratches; the loose peg in Ors's pocket has a curved scar. It belonged to something that moved.
1|Seek the two living trunks bound by rope in the southeast. Feel where the rope rides over their fork.|When the fork flexes, the rope slides a little without losing its hold. A peg cradled in the fork would wear exactly Ors's crescent scar.
2|From the western kiln's amber mouth, read the cut ends of the bridge wood stacked beside the old hearth.|Freshly cut plank ends are square. One saved end is bowed and still wears living bark: the first bridge bent with the current instead of pushing against it.
""",
)

survey(
    "the-woundwood-theatre",
    "A step remembered",
    "Lio knows the witness paused before the play's final line. Recover the reason for the pause from the stagehands' marks along the woodland tour.",
    """
3|Start with the ochre kite above the eastern perch. Its control line was borrowed by the touring puppet crew.|One loop is knotted for a raised hand and one for a bowed head. Between them the line is bare for a whole armspan: the pause was deliberate.
5|Find the curled stone fern northeast of the perch. Look for the places where an audience could set its feet.|Two scuffed hollows face one another instead of the stage. The audience turned to face a partner during the silent measure.
4|Check the three wicker openings in the northwest. Compare the marks left by a speaker and by two listeners.|Two smooth rims flank one rough rim; people leaned toward one another through the outside openings. The witness waited for the audience to answer.
1|At the bound twin trunks in the southeast, look for a final cue someone could feel without seeing the puppet.|Two little cuts in the rope are a handspan apart. Joining hands was the missing cue. Lio can finish the scene even if the witness forgets every word.
""",
)

survey(
    "the-moths-treasury",
    "A colour without a crest",
    "Yse wants to return a stolen colour to the woods. Decide whether the royal moth on the dye mark ever supplied the pigment.",
    """
5|Inspect the pale curled fern stone in the northeast. Compare the crest's green dust with the stone in good light.|On pale stone the dust turns blue at the edges, like wet dye dried into grain. The fine scales from a real moth wing stay silver when tilted.
2|Seek the round charcoal kiln on the western trail. Examine the underside of a lid that has never touched a wing.|A trial swatch is dyed the same blue-green. The charcoal master's tally names the ingredients: bark, spring water, and a pinch from the mill.
0|At the southwest flume and waterwheel, follow the green stain to where the mill water settles.|A copper washer lies in the settling groove. Copper from a broken wheel fitting deepened the dye; the moth was only the buyer's badge.
4|Visit the three wicker honeycombs in the northwest and look beyond the painted crest.|A dyer's mark survives under the crest: two broom handles crossed above a bucket. Yse copies the makers' mark back onto the colour fan.
""",
)

survey(
    "the-house-of-bark-maps",
    "A route for a mittened hand",
    "Ansel draws by touch. Walk a route that someone could describe without colour or a single printed letter.",
    """
1|Begin where two trunks join beneath a rope in the southeast. Trace the junction with a mittened hand.|Smooth bark splits around one knot, then joins again. Ansel's first raised line uses that very fork to mark the parting of two paths.
3|Listen for the line humming beneath the kite east of the fork. Check the carved perch where the line comes down.|A shallow groove runs toward the kiln side of the map, but the hand naturally follows a deeper groove across it. The shallow groove means a path overhead.
2|At the low round kiln in the west, compare its domed lid with the bumps on the bark map.|The dome marks shelter. Small pinpricks that might have looked like decoration trace its open, cooler side.
5|End with the stone fern in the northeast. Follow the curl from its outside tip toward the centre.|The curl turns a reader's hand back toward all three earlier marks. The box's last fold is a return route, readable even wearing a thick mitten.
""",
)

survey(
    "the-winter-loan",
    "A loan paid in shade",
    "Tess's ledger calls a strip of forest both borrower and lender. Find out what the winter actually took and how the trees repaid it.",
    """
4|Visit the wicker honeycomb gate in the northwest. Examine what was stored in its driest cell.|The wicker protected a handful of nuts. Three have shell notches but are otherwise intact; they were counted for planting, never cracked for supper.
2|Read the ash at the mouth of the western charcoal kiln. Compare the nutshells there with those from the gate.|These shells are broken halves and burned clean. The hungry families ate the unmarked nuts while the notched ones stayed on loan.
0|Check the mill's open flume in the southwest for the water that carried the planting loan downstream.|Below the last board a little nursery bed catches drifting nuts. Two shells there still bear Tess's counting notch.
1|Seek the twin alders tied in the southeast and inspect the soil on the shaded side.|Fresh seedlings grow larger under the borrowed shade. Tess records the return as living saplings left standing for the next winter.
""",
)

survey(
    "the-alder-moot",
    "The absent bench",
    "The woodland moot has a vote recorded against a seat that nobody occupied. Reconstruct how someone beyond the clearing made herself heard.",
    """
5|Begin at the pale stone fern in the northeast. Its curled frond once served the moot as a sounding board.|The fern carries sound across its smooth inner curve. A listener seated beyond the clearing could hear the roll without stepping into the crowd.
3|Look east for the open perch with the ochre kite. Inspect the underside of the flying line.|A tiny reed case hangs where a hand below the ridge could clip a folded vote. Its clasp has a notch shaped like a fern tip.
1|At the southeast rope between two trunks, compare the clasp with the marks in the binding.|The same clasp was run along this rope to the meeting. Little pulls on the line let the sender know that someone had received it.
4|Read the tally on the three hexagonal openings in the northwest, including the mark cut into their back.|One vote is carved on the side facing the runner rather than the council. The unoccupied seat belonged to a listener who voted from home.
""",
)

survey(
    "the-upside-down-spring",
    "The water under the ash",
    "Nell's spring rises from beneath a dry mantle of ash. Find a route for it to the beds without trusting the slopes drawn on the old map.",
    """
0|Look for the copper-coloured kiln mouth on the southwestern trail. Compare the ash above the arch with the ash at its foot.|The upper ash powders away. The lower ash sticks to the rim of Nell's cup, though no water has run down the face of the kiln.
2|At the low bridge above the red fissure in the west, feel the stone on each side of the crossing.|The fissure side is warm and dry; clear beads gather on the cool outer edge. The water vein keeps to the cool stone.
4|Find the turquoise Rain Bottle to the northwest and check where its overflow meets that cool rock.|A seam runs uphill from the bottle toward the kiln. The spring has enough head to rise through the ash; Nell marks its source below the line of the street.
""",
)

survey(
    "the-seedblowers-treasury",
    "A journey inside glass",
    "Perrin has found a seed-bulb in the wrong drawer. Trace the journey it took before summer to learn when to open it.",
    """
1|Begin at the green spires around the southeast spindle. Inspect an old turner's chuck for a bulb-sized dent.|A green thread is wound into the glass, not painted on it. Bulbs with a thread this thick could be rolled against a cradle without breaking.
3|At the eastern crane, compare the bulb with the grooves beneath the six hanging weights.|One groove is lined with wool to carry precious bulbs. A grain of pear pollen lies between the fibres despite the quarry dust outside.
4|Find the turquoise cistern in the northwest. Test the wool for the same blue mineral crust that lines the bottle.|The underside of the wool stayed damp in transit. The bulb carried a living seed that needed to breathe during the journey.
5|Use the dark disc in the northeast brass ring as a backing and hold the bulb up to its edge.|A tiny air hole shines through the glass, plugged with wax only for winter. Perrin eases it open: the seed inside is already pale green.
""",
)

survey(
    "the-span-of-little-weights",
    "The missing crossing",
    "Ami finds a gap in the toll book on the night of the evacuation. Follow the bridge's load to discover who crossed without paying.",
    """
2|Inspect the low bridge over the western red fissure. Look for a wheel mark in the strip between old cart ruts.|A narrow pair of tracks runs straight along the bridge. The inside track skips every few feet, as if one wheel had a patch.
3|Seek the six weights of the eastern hoist. Check the wheel on the smallest barrow kept beside its foot.|One wheel carries a thin leather patch. The barrow has only an infant-sized pad where a basket of stone ought to have sat.
0|At the southwest kiln with the copper mouth, find the nearest dry ledge and check the charcoal tally.|The night fireman registered one warm blanket and no coal against this journey. Ami leaves the toll blank and enters a passenger instead.
""",
)

survey(
    "the-lanterns-dress-rehearsal",
    "The view from the last row",
    "Solvi's miniature houses once played to a whole neighbourhood. Walk the light backward from the farthest place a spectator could see it.",
    """
5|Start at the northeast frame with the black disc. Inspect its brass rim from the outside, as a spectator would.|The brass shows a bright square, although the disc itself is round. A square image was projected onto the rim from across the plain.
2|Look for the lantern bridge above the red western fissure. Inspect the low parapet for a matching square.|A square outline ends at the top stone. A short spectator could see it in the brass but not over the parapet itself.
1|Go to the green glass spindle toward the southeast. Find the handle a child could reach from the lower path.|The lower handle tipped a tiny mirror without disturbing the main lens. Children adjusted their own view from below the wall.
0|At the copper kiln in the southwest, find the maker’s thumbprint on the foot of the little mirror bracket.|Beside the adult thumbprint is a much smaller one. Solvi recognises her grandmother as the little stagehand who brought the show to the last row.
""",
)

survey(
    "the-quarry-that-floated",
    "A shore drawn in chalk",
    "Ires says a quarry raft could once tie up far above today's dry cut. Find the waterline and decide which of the workers' chalk marks was a real mooring.",
    """
4|Find the turquoise cistern in the northwest. Take the height of the pale ring just inside its neck.|A mineral line circles the bottle at the same height on both sides. A splash would have left a sloping mark: the water once stood still here.
3|At the six-weight crane in the east, compare the mineral line with the stains under the lowest hoist.|One worn ring lies level with the mineral band. Its rope rubbed sideways, as a moored raft would pull, instead of straight down under a load.
2|Finish at the bridge over the western red cleft. Look at the chalk line from the low side.|The chalk line meets both the mooring and the bottle ring. Ires marks a former shoreline that ran clean across what is now a road.
""",
)

survey(
    "the-kiln-of-unequal-hours",
    "A night heard from outside",
    "Tollin has tested the kiln clock from his own stool. Listen at three other places to find out whose silence it kept.",
    """
0|Begin by the glowing copper mouth in the southwest. Compare the clock's hanging pin with the marks in the outer step.|There are twelve pin marks but only nine bell pits. Three smooth spaces were left intentionally when the fittings were new.
4|Listen beside the turquoise Rain Bottle northwest of the kiln. Its open neck carries sounds that the busy hearth drowns.|Between two drips you can hear a thin ping from cooling glass. It has quite a different note from the heavy shift bell.
1|Find the southeast spindle with the green spires. Inspect the cradle where a finished pane was left to cool.|A listener's stool faces the cradle and turns away from the clock. During the three quiet hours the listener could hear a crack before it spread.
3|At the east crane with six loose weights, look for anything a worker did to keep the foundry quiet.|Cloth was tied around every weight to stop them clashing at night. The whole yard kept the silence that Tollin was blamed for leaving.
""",
)

survey(
    "the-orchard-under-green-fire",
    "The frost line",
    "Anet knows which saplings survived a hard frost. Mark a route through the coppice that can tell the next night keeper when to move the new trees.",
    """
1|Find the glass spires around the southeast spindle. Check the height of frost scratches on their shady side.|Fine scars stop just below the lowest green tip. Only plants shorter than that tip would have stood entirely inside the cold air.
5|Go northeast to the dark sun in its open brass ring. Compare frost on the lower rim with the top.|The low rim is pitted, the top smooth. The cold pooled in hollows rather than falling uniformly across the valley.
4|Inspect the Rain Bottle in the northwest from close to its lowest blue band.|A row of clay pots once stood at the level of that band. A pale line on each seat shows the gardener had lifted the pots together in one trip.
2|At the low western lantern bridge, find a shelf high enough to clear both the frost line and the fissure's heat.|The outer parapet is cool and dry at just that height. Anet marks a sheltered night stand for the youngest trees.
""",
)

survey(
    "the-mountain-s-second-mouth",
    "The signal that crossed the pass",
    "Siv heard nothing when she called across the gap. Try the call at near, middle and far points, watching for an answer each time.",
    """
0|Call once from the southwest kiln with its copper mouth. Listen behind you as well as ahead.|A short echo comes back from the warm outer wall. No echo from this distance could tell Siv anything about the snowfields.
2|Call again from the low stone bridge above the western red seam. Watch the bright edge of the parapet.|The bridge returns a longer note. At the same instant a red mark on its outer edge catches sunlight and throws it uphill.
3|Climb toward the six-weight crane to the east and sight along its high spar across the gap.|The spar lines up with a dark disc on the far side. A cord in the sighting groove is worn by turning a mirror, not by ringing a bell.
5|Go to the black sun in the brass frame to the northeast. Turn back toward the ridge where the snow begins.|A white flash answers beside the horizon after the last echo has died. Siv marks the two halves of the relay as sound up the valley and light across the pass.
""",
)

survey(
    "the-house-of-thirteen-mittens",
    "One hand in the snow",
    "Lev counts paired mittens but the lone one has travelled. Follow its wear from the pass house to the spot where somebody needed just one covered hand.",
    """
1|Begin at the open shelter and hanging kettle in the southeast. Compare the worn palm with the handle of the kettle.|The kettle's round handle leaves a narrow line. The lone mitten has a broad square worn into it, with a rough edge at one corner.
0|Examine the red streamers on the southwest wool post. One was cut from the same broad weave as the lone mitten.|The cloth was dyed after it frayed, yet the square wear mark has no dye. Something outside kept rubbing the palm after the spare was hung up.
2|Find the silver staff on the low western steps and feel the square grip beneath it.|The grip is the same width but its corners are smooth; the rough iron curl on the attached gate latch is a perfect match. The lone mitten belonged to everyone who opened the cold pass gate.
""",
)

survey(
    "the-rook-post-at-blue-hour",
    "No name on the envelope",
    "Edda's letter reached every house on its route despite having no name outside. Reconstruct what the rooks learnt to look for.",
    """
0|Start at the red cloth streamers in the southwest and inspect the lee side of their post.|All the landing scratches face the same red strip. A small blue thread in a scratch came from the letter tube rather than from the perch.
3|Find the long telescope on an eastern tripod. Look for the tiny blue thread caught in its shoulder strap.|A keeper had tied a strip of red cuff to the strap. The birds used the patch, not the shape of the telescope, to find a fresh perch.
4|Inspect the paired blue dishes in the northwest. Compare their red reflections from the front and rear.|Both dishes show the same distant streamer. Birds landed only on the one whose rim carried a real strip they could grip.
5|Go to the northeast pavilion with six lit panes. Look past their reflections to the outer sill.|The final strip is sewn to the letter bag itself. The address was a chain of red landing places, ending wherever the last keeper hung the bag.
""",
)

survey(
    "the-stair-beneath-the-glacier",
    "A moveable benchmark",
    "Runa has two summer sketches of a single staff on opposite sides of the pass. Check which object moved before blaming either surveyor.",
    """
2|Start at the silver staff among the western terraces. Compare the packed ground at its foot with its socket.|The socket is worn on every side. The staff could be lifted cleanly for a survey, but the stone step below it has never turned.
4|At the twin blue reflector dishes in the northwest, sight back toward the terraces from between the bowls.|Their fixed gap frames the old socket, not the loose staff in Runa's sketch. The stonework still has the bearing it had in summer.
0|Look for the red wool streamers on the southwest post. Inspect the ragged end of the longest tie.|A red strand has frozen into a ribbon of old ice. It curves past the fixed socket toward the place the staff appears in the second sketch.
3|Finish at the bent telescope on its tripod to the east. Compare the sketched staff with the edge of its sighting vane.|The moving ice carried a second staff and its wool line past a fixed telescope. Runa marks which benchmark was stone and which was ice.
""",
)

survey(
    "the-tailor-of-falling-stars",
    "A star you can touch",
    "Ora wants to put directions on a coat that can be read in a snow squall. Walk the course using each kind of mark her needle could make.",
    """
0|The red strips on the southwest wool post are visible first. Feel the different hems without undoing their knots.|The uphill strip has a rolled hem. The strip for the return path is plain. Colour would be useless to a traveller with a face full of snow.
2|Follow the western terraces to their silver staff. Examine the three highest step edges for Ora's second stitch.|A thick ridge precedes each turn. Ora uses a raised stitch before a change of direction, leaving the smooth length for an ordinary straight path.
5|Find the six glowing panes on the northeastern pavilion. Count their lower mullions by touch from the outside.|The frame makes a final set of six small ridges that end at a broad sill. Ora gives the cuff one broad fold to mean shelter reached.
""",
)

survey(
    "the-pantry-of-long-winters",
    "The return load",
    "Hedd's supplies travelled out on a heavy sledge. Read the marks on the return route to learn why the runners sank deeper on the trip home.",
    """
1|At the open southeastern shelter, look under the copper kettle for the old departure tally.|Salt and lantern oil went downhill in six small packets. The outgoing cargo was light enough that one person pulled the sledge from here.
2|Go to the western stairs and inspect the bottom of the silver staff where the return party stopped.|Two sets of pulling tracks begin under the staff. Both runners sank deeper, though the salt packets should have been empty.
0|At the southwestern wool post, compare the return tracks with the highest strip of red cloth.|The strip is looped like a handhold low enough to reach while seated. A child waiting on the sledge left a little mitten print in the soft wood.
5|Check the six-pane pavilion in the northeast for the tally of those who came inside at the far end.|The supper tally added six people, exactly one for each packet sent out. The extra weight returning to Hedd was the reason the pantry stood open.
""",
)

survey(
    "the-observatory-of-two-dawns",
    "Which window saw morning?",
    "Mellis believes both observers told the truth about sunrise. Walk their sightlines while keeping the mountain rim in view.",
    """
3|Begin at the long transit telescope on its eastern tripod. Compare the edge in its eyepiece with the actual mountain.|The two edges coincide at the high notch. The telescope would not have seen an ordinary sunrise below that notch.
4|At the twin blue dishes in the northwest, look along the rims until a second line of mountains appears.|In the first dish the ridge looks lower because its sightline catches a valley nearer the sun. The second takes that light and sends it along the pass.
1|Seek the hanging copper kettle on the southeastern shelter. Look for the second ridge on its polished flank.|The kettle caught a spot of light while the real rim was dark. A cook drew a tiny sun beside the breakfast tally to mark the surprise.
5|Find the northeast pavilion with six lit panes and check which sill carries the first observer's scratched mark.|One sill faces the dishes; the next faces the sky. Both observers kept good time. They were looking out of different windows.
""",
)

survey(
    "the-beacon-beyond-the-map",
    "What lay past the horses",
    "Kes's mapmaker filled the blank north with painted horses. Follow the practical marks the ridge walkers used after the printing ran out.",
    """
0|Go to the red streamers in the southwest. Find the mark that points past the printed horse border.|The last strip is doubled back and sewn shut around a paper corner. Opened, the corner shows a silver stair mount instead of a horse's hoof.
2|Inspect the staff above the stepped terraces in the west. Sight along the flat cut beside its silver head.|The cut points toward the paired reflectors. A runner's pencil has extended one of the map's roads along that sightline.
4|Find the two blue mirror dishes in the northwest. Inspect the sheltered valley between their bases.|A tin of lamp oil stood here under canvas. Farther along the tin's round ring is repeated beside the frame of a real window.
5|Try the northeast pavilion's six lit windows. Look inside the ledge facing the ridge rather than the road.|A mule bell and a folded receipt mark a supply depot beyond the painted border. Kes inks a modest square where the horses once galloped.
""",
)

survey(
    "the-gallery-of-small-replies",
    "The saucer comes home",
    "Tavi remembers a saucer left in a dark kitchen. Carry its white face across the pass and find the people who answered the kitchen light.",
    """
1|First go to the southeastern shelter with the copper kettle. Find a place a small saucer could stand level.|A pale circle on the hearth fits its rim. One lamp could shine on a dish here without spilling glare into the sleepers' eyes.
0|Go to the red wool streamers in the southwest. Face the strip that anybody coming from the kitchen would have followed.|One strand carries a tiny brass bell under the cloth. A keeper felt the signal shake the ribbon, even when the wind was too loud to hear it.
3|At the eastern telescope, look back along the low fore-end rather than through its glass.|The fore-end rests on an old notch facing the kitchen. A night watcher used the telescope's body as a sight even when the lens fogged over.
4|From the narrow space between the northwest reflector dishes, hold the white saucer toward their blue faces.|Two bright spots meet on the glaze; these answers travelled up from different sides of the valley. The reply was already many voices wide.
5|Take the saucer to the six glowing panes in the northeast. Choose the sill where all the other stops can be witnessed together.|Six small lights fall across the chipped rim. There is room in the middle for the kitchen's light too. Tavi leaves the watcher a message: we saw you.
""",
)
