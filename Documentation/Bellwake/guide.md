# Bellwake

Tavi made a warning bell during the flood. Her sister Ina gave it a voice for a single night. Twelve years later, the bell still keeps watch. You arrive on the first morning it fails to ring.

| Place | What to do |
| --- | --- |
| Bellmender’s Market | Visit Tavi on the path. Step through the blue courtyard door beside her stall, then return with the programme to receive her commission. The wooden sign leads to the Long Meadow in Unity. |
| Tavi’s Paper Theatre | Read the four keepsakes, set the figure, scenery and property reels and light each scene. Choose how the programme will remember Ina. |
| Saltwake Sound | Find Marn’s three witness posts. At the chart chest, steer the skiff through currents, touch the brass buoy, then reach the white mooring ring. |
| The Pilgrims’ Cut | Restore the Quince Fold, Saffron Kilns, Vellum Walk, Cairnwatch Rise and Rain Court. The road continues to Rowan Hollow. |
| Rowan Hollow | Meet Linn at the sawyer’s hut. Use six listening horns to find and mend the voices of rain, root and wren. The north wicket leads to the Root Choir. |
| The Root Choir | Listen to Moss. Ring the three individually pitched bells in the order described by the forest round. |
| The Rimeway Post | Recover the lost post. Slide the mail sled through the cache and stop it at the landing. |
| Three houses of Sillwater | Meet Ada at ebb. Consult the field map in your witness book, visit the survey stands at both tides and reconstruct the three addresses in the map office. |
| Reedwater Lock | Ask Fen which channel saved the village. Each wheel changes the pair of sluices marked on its station. |
| Drift Fen and Swallow Stair | Use Willa’s sounding fork to find four missing loads, then work Fen’s double lock to return them. |
| Glasscut Gallery | Read Jass’s casting records. Move the bronze miner behind the gem cart and push it onto the white socket. |
| The Cinder Lens | Trace the amber ray from the kiln. Turn the three mirrors and catch the light in the casting cup. |
| The Gloaming Press | Read Ossa’s ledger, turn five silver mirrors, and follow the light to three negatives. The needle beside a shutter moves when its filter is right. Your finished contact sheet stays in the witness book. |
| The Glass Rookery | Meet Orla. Learn the weir and lantern signals, then whistle three different pilot birds along their flight paths. |
| The Lower Works | Sign the night roll below the rookery. Explore the three guild wings in any order, listen to the craftspeople and take their work to the great resonator. |
| Wrenfall Head | The resonator lift emerges on the Pilots’ Coast. Help Mirren bring the flood book through the reef. |
| The Countertide Engine | At the drum house, route the headrace to the chain dock, mould loft and signal loft. Finish Elin’s last dispatches to open the Mercy boat stair. |
| The Mercy Run | Take the boat stair from the Drum House. Follow Bess and the other witnesses across six night berths. Choose the evidence seal and sign one of two accounts at each landing. |
| The Still Belfry | Speak to the keeper. Follow its raised wing to the side seal, or go behind it when it opens both wings. After three misses, speak to it to try again. |
| The morning market | Choose who carries the watch. Both choices change the market and open a final conversation. |

The market, Root Choir, Reedwater, Cinder Lens and belfry each hold a witness leaf. Each of the three witness-road districts has nine dispatches and three witness posts. The compass keys on the chart chest take a trigger or E. The navigator offers a hint, the rewind lever resets the current chart, and the stamping desk certifies a delivery. Current chart positions and sealed dispatches survive a reload. A chapter, puzzle action or recovered leaf updates the checkpoint. Unity stores the journey in PlayerPrefs. The browser edition saves to local storage for its current origin. The epilogue arch takes two deliberate activations to start a fresh journey.

The witness book shows active playtime. Loading, the open journal and unfocused play are excluded. The clock starts with this update for existing checkpoints. Players already past a new district retain their place in the story.

On a fresh journey, the four watershed acts enter the story before the Root Choir, Reedwater, Cinder Lens and Still Belfry. An older save that has already reached the ending can visit from the morning market’s witness book. The three historical **1:56:02–2:14:25** runs covered the earlier valley route. The expanded first-play target is **25–35 hours**. [Watershed chapters, controls and current timing evidence](watershed.md)

## Install the Quest Browser edition

With a developer-enabled Quest connected over USB, run `adb install -r Play/Wizzard-Bellwake-WebXR.apk` from the project folder. Open **Wizzard Bellwake** in **Unknown Sources**, then select **Enter VR** in Meta Quest Browser. The APK stores the game on the headset. The launcher can stop and restart its local game host. Installing over the prior WebXR package keeps the same browser save origin.

The launcher sources and packager are in `Tools/quest-browser`. To rebuild with your own Android signing key, put the JDK’s `javac` on your path and run `python Tools/quest-browser/build.py --help` for the four required paths. To build the native Unity version, close the editor and run `Build-Quest.cmd` from the project root.


## Quest Browser frame timings

For a device test, open the hosted game as `Play/index.html?timings` and enter VR. The game records up to 360 recent WebXR frame intervals for each district and headset refresh rate. It tracks room loading separately. After leaving immersive mode, open the witness book and select **Save headset timings**. The JSON downloads locally with the median, 95th percentile, worst interval, room load duration and renderer resource counts.

## Tavi’s Paper Theatre

The sisters’ theatre stands in the courtyard behind the blue ticket door. Each scene takes its evidence from an object in the yard. The three reels place a person, a setting and a prop onstage. A correct performance lights another lamp on the marquee. The reels and lit lamps survive a checkpoint reload or a trip back to the market. On the final programme, credit Ina as a bellmender or a lock runner. Tavi recalls your choice in both endings.

Existing market and epilogue saves can visit through the same door. [Courtyard and puppet-stage photographs](paper-theatre.jpg)

## The Pilgrims’ Cut

Mara keeps the orchard shelter on the road out of Saltwake. The flood survey erased a public right of way. An old tree, the tilemakers’ mile and the evidence of the families who used the road can restore it. Each ward has a survey board. Open your witness book to see the same survey with your location marked in red. Each square measures eight metres.

At the grafting bench, take Mara’s brass waywren. Press Q or squeeze the left grip to send it along the lanes toward the next available job. It waits after four junctions. You can call it again wherever you stand. Work yards double as shelter checkpoints. After restoring a ward, ring the return line at the final work yard to reach the entrance. The other bell carries you to the open wicket. Later wards have a return path to the previous one.

On the final morning, an illuminated book is fastened to the west pier of the market arch. Each household has sent a letter. Turn the pages with E or a trigger to learn how your decision at the belfry changed their lives. [The public road book in Bellmarket](public-road-book.jpg)

[Five work yards and the orchard survey as they appear in play](pilgrims-cut.jpg)

## Rowan Hollow

The carved wren beside the Sillwater ticket counter in Bellmarket marks the school path. Use the sign to visit Rowan Hollow at the start or in either ending. On a market visit, the north wicket returns you to the same morning, even before you finish the instruments. The main story enters from Rain Court and continues through the same wicket into the choir. [Find the school path](market-school-path.jpg)

Take the linen field book from Linn outside the sawyer’s hut. Each pair of horns listens to one instrument. Stand close to a horn and press E or a trigger to listen. Turn in place. When the call is straight ahead, press again to draw the bearing. Opening the book shows the lines you have marked so far. The three walks can be taken in any order.

At the spring, follow the carved marks on the high and low watercourses. At the beech, read the notched stave and strike the three hollow drums. On Quest you can tap them with either palm. At the loft, move the bronze poise until the beam lies level, then sound the reed. Once all three instruments sing, the reverse of the linen reveals Linn’s letter to Ina. You can unfold it in the witness book anywhere. Speak to Linn again or follow the north path into the choir. [Four views from the game](rowan-hollow.jpg)

## Three houses of Sillwater

The Sillwater packet counter is to your right when you arrive in Bellmarket. Ring its handbell to visit the parish at any point in the market story, including either ending. Reedwater Lock also sells return tickets. The northeast towpath takes you back to the district you came from. If you seal Ada’s map on an early visit, the Rimeway Post takes you straight to Reedwater later. [The ticket counter in Bellmarket](packet-counter.jpg)

The river changes the route across the parish when you pull either tide bell. At ebb, take the oyster causeway. At flood, use the ferry bridge. The east crossing stays open. Your field sheet shows the instruments and your position at the current tide. Two copies of the survey also hang beside the landings.

Stand beside a brass telescope and press E or a trigger. Follow its barrel to the landmark named in the prompt. Look at the landmark itself and press again to record its bearing. You can begin on either shore or revisit the office between sightings.

In the map office, the registrar has a folio for each lost house. Its red thread follows the ebb bearing and its blue thread follows the flood bearing. Turn the four carriage wheels to move the brass pin to their intersection. Stamp each address and have the title sealed. The signed ledger travels with you to Reedwater and into either ending. [In-game views of the parish and map office](sillwater.jpg)

## Ina’s music box

After the final seal, look for the little walnut music box to the keeper’s left. Wind its brass handle. The pins play a three-note phrase, the three pearls light in order, and Ina names the notes in the dialogue. Answer on the Leaf, Ember and Tide seals. Each verse you finish stays on the cylinder when you leave. You can wind the crank to hear the current verse again. Both mornings remember the finished song. [The keeper and the music box](the-quiet.jpg)

## The Glass Rookery

Leave the Gloaming Press through the pilot gardens gate. Orla is waiting at the lodge with a carved whistle. Her flight book shows a different chart for each bird. A solid blue line means running water, and a broken ochre line means quiet water. Read the numbered stone at the next perch, stand within calling distance and press Q or squeeze the left grip. You can hear the bird answer before it lands.

Pip, the little grebe, carries the first tube. Slate, a grey heron, follows a different watercourse. For Ash, the copper tern, match the destination’s shutter letter on the lantern console as well. Once a bird reaches its home perch, return to Orla’s sending desk. The last tube holds something Ina made for Tavi. Open the witness book to unfold her charcoal portrait. On Quest, turn the pages with a trigger. The letter stays with you through either ending.

[Pip, Slate, Ash and the glasshouse as they appear in play](glass-rookery.jpg)

## Beneath the village

In the Court of Three Trades, stand by the night roll and look toward the doors. West leads to the waterworks, east to the foundry and north to the lampmakers. Each wing has two chambers. Follow their service stairs to move between trades. A return to the court preserves your work at every machine.

At the intake, the narrow and wide tanks measure three and five. Use the gauges while drawing, transferring and emptying water. The archive records what people heard when the flood arrived. In the weigh house, the old western pan already carries a burden. The casting bed beyond it holds a cold mould. In the lampworks, follow both beams and read the bearings beside the orrery windows. When all three guilds have entrusted you with their work, fit the artifacts in the rotunda, play the testimony and hear Ina before taking the final lift.

**The Fourth Hand** is optional. Ask Nema in the court whose name was left off the night roll. Fen knows the rope knot, Orrel kept the pay leaf and Brannic kept a spare wage. Ossa can cast the three proofs into a nameplate. Bring it to Nema. On your final return to Bellmarket you can read it at the way arch in either ending.

## The Pilots’ Coast

Mirren waits outside the chart shelter. The large survey beside her shows where the paths meet. The western chapel records the water level the cutter needs. At Split Stone, use the sighting rail, face the bell on the distant stack and press E or a trigger to record the bearing. The northern lookout has a glass trained on a second mark. You can walk a few steps around each instrument for a clearer view. The journal records each observation.

At the eastern mast, pull the halyards in the order the pilots recorded. The flags above you show how many signals the cutter has acknowledged. Haul the harbour capstan, watch the Linnet round the reef, then meet her skipper at the landing to reach the Countertide Engine. Her signed flood book stays in your journal. At the morning market, the harbour crew has a different part in each ending.

[Four views from the headland](wrenfall.jpg)

## The Countertide Engine

In the Drum House, the arrow on the spindle points to the gallery it serves. Index the headrace at the centre, then approach the illuminated arch. The three workshops can be completed in any order. Each control saves its mechanism and a nearby checkpoint.

- At **Chainwater Dock**, each capstan advances two ferries around three berths. Read the dispatch card in cedar, rush, wick order. When all three hulls match the order, sound the gong.
- In **the Mould Loft**, touch a rack to hook its top collar and another rack to lower it. A narrow collar can sit on a wider one. Pull the testing chain when the complete assembly is on the rack pictured on the card.
- In **the Signal Loft**, read each sampler from the top. The filled squares identify raised warps. Set the treadles and beat the shuttle. Each treadle stays where you left it for the next row. The journal also names the required threads.

When the four cargoes, three moulds and four signal flags are entered, return to the drum house and take the keeper’s ascent.

## The Supper Call

The mess stair on the east side of the Drum House leads to Iona’s kitchen. Listen to Nell’s dented lunch tin, Ara’s measuring cups and Wen’s embroidered tea cloth in their respective workshops. Each plays a three-note phrase and adds the pitches to your witness book. Play the phrases on the three hanging pans in the order Iona remembers. The shelf above the pans fills a bowl for every completed phrase. You can leave mid-song and pick it up when you return.

Set out supper to bring the three night workers to the table. Look for their contribution in the market after either ending.

![The four engine rooms, Iona’s kitchen and the returning mess crew](countertide.jpg)

## Controls

| Action | Quest controllers | Unity desktop | Browser desktop |
| --- | --- | --- | --- |
| Move and jump | Plant a palm on a surface, push and release | WASD and Space | WASD and Space, Shift to run |
| Look or turn | Head tracking and right-stick snap turn | Middle click to capture the mouse, Escape to release | Drag or use the arrow keys, double click to capture the mouse |
| Speak, ring or turn | Face a nearby station and press a trigger. The Root Choir bells, belfry seals and kitchen pans also sound when struck with either tracked palm. Withdraw your hand between notes. | E | E |
| Open or close the witness book | A or X | J | J |
| Call Mara’s waywren in the five wards | Left grip | Q | Q |
| Read a collected leaf | With the book open, a trigger turns the page | E with the book open | Collected leaves appear in the book |

## Starting a native Quest journey

Select a file using either thumbstick and a trigger. On desktop, use the arrow keys and Enter. For a new file, spell your name with the controller alphabet and select **Begin**, or type it on your keyboard. The original checkpoint appears in File 1. The other two files have their own story, inventory and clock.

**Settings** controls floor reach assist, snap turn, volume and dialogue speed. With assist enabled, lowering either controller extends that arm towards the floor. NPC dialogue appears one letter at a time. Press a trigger or E to reveal the rest, then press again to continue.

![Pip finds the bellrunner under the bellroot](bellroot-waking.jpg)

The camera stays with your head while Pip flies down to wake you. A trigger or E skips the prologue. In Bellmarket and Reedwater, walk up to the provisions counter. You start with 12 ferry marks.

| Action | Quest | Desktop |
| --- | --- | --- |
| Browse stock or cycle carried items away from a counter | Y | R |
| Buy the selected item | B | F |
| Attack with your equipped sword or staff | Swing the right hand or press B | F |
| Guard with an owned shield | Hold left grip | Hold left Shift |
| Eat an equipped pear to restore one heart | B | F |

The toll sword costs 6 marks, the shield 4, the staff 8 and a pear 2. Local creatures drop marks once per encounter. Your purchases, hearts and cleared encounters are saved. A full day lasts 16 minutes of active play. The journal pauses combat and the final encounter’s countdown.

## Direct browser play

Double-click `Play/Bellwake.html` in the downloaded project or extract the standalone play ZIP and open its HTML file. Geometry, textures, music and the JavaScript player are embedded. The browser edition includes the entire Bellwake campaign and the optional harbour kitchen. The large meadow and Mossbell Village are accessible through the Unity edition.

For Quest Browser, serve the entire `Play` directory over HTTPS and open `index.html` for on-demand chapter downloads and choose **Enter VR**. With a USB-connected developer-mode Quest, a local alternative uses Python and Android platform tools on the PC. From the repository root, run these in separate terminals.

```shell
py -m http.server 8090 --bind 127.0.0.1 --directory Play
```

```shell
adb reverse tcp:8090 tcp:8090
```

Open `http://localhost:8090/index.html` in Quest Browser while USB forwarding is active. A compatible browser offers **Enter VR** on the opening screen.

## Editable art and sound

The packed Blender sources in `Blender/Bellwake` contain the forty-two campaign districts and the Highroad, the meadow trail sign, the runner’s arms, the two individually modeled hands, the meadow outcrop and the mountain gate. Moss wears Ina’s mended ribbon, Fen carries a brass gauge key, and Ossa wears glassworker’s goggles. Each keeper has an original Blender model with head and arm pivots. Some background props and creatures use the supplied Wizzard Themed Library. The cottages use the existing Mossbell Blender artwork. The court geometry, interactive mechanisms, bell tower, escarpments, banners, floor paintings, skies and score were authored for this campaign.

The Bellmarket windlass has a suspended pail and a grate over the spring. Follow the crowned steps to the north gate for a clear view of the sails. In Reedwater, watch the paddles as you open and close the mill channel. The night sky, windows and yard sounds follow the clock outdoors. The kiln keeps its indoor lighting. [Player-height art views](bellwake-valley.jpg)

Ground and path share one continuous mesh. Lighting includes baked ground contact shadows. Buildings, clothing, brass and foliage use their own paintings and UV atlases. The Unity player loads one campaign room at a time and adds mesh colliders to the terrain, visible static set, rim and solid cores.

After editing the source, regenerate the FBX and GLB for that room from the project root. Blender 4.3.2 was used for the release.

```sh
blender -b --python-exit-code 1 --python Tools/bellwake/export.py -- RootChoir
```

The procedural authoring scripts are in `Tools/bellwake`. Rebuilding from those scripts uses the original Wizzard Themed Library folder. Editing and exporting the packed Blender scenes works independently of that download. The PNG paintings are under `Assets/Resources/Bellwake/Textures`. The original music loops and four bell cues are under `Assets/Resources/Bellwake/Audio`.

## Rebuild the portable edition

Run the packed-scene exporter without a room argument to prepare all GLBs. Compile `Tools/bellwake/StoryGraph.cs` together with `Assets/Scripts/BellwakeJourney.cs`, `Assets/Scripts/BellwakeSatchel.cs`, `Assets/Scripts/BellwakePassage.cs` and `Assets/Scripts/BellwakeWorks.cs` using Mono’s C# compiler and `System.Web.Extensions`. The resulting executable accepts the destination of the JSON story table. It checks that both endings are reachable from every unfinished state before writing the file.

```sh
blender -b --python-exit-code 1 --python Tools/bellwake/export.py
mcs -r:System.Web.Extensions -out:/tmp/BellwakeStory.exe Tools/bellwake/StoryGraph.cs Assets/Scripts/BellwakeJourney.cs Assets/Scripts/BellwakeSatchel.cs Assets/Scripts/BellwakePassage.cs Assets/Scripts/BellwakeWorks.cs
mono /tmp/BellwakeStory.exe Tools/bellwake/.web-assets/story.json
npm ci --prefix Tools/bellwake/web
python Tools/bellwake/web/package.py Play/Bellwake.html
```

The browser uses Three.js under the MIT license, included in the HTML. Meta’s IWER is a development-only dependency for the emulated headset checks.

## Swallow Stair

After solving Reedwater’s three sluices, go through its arch and take the watch from Fen. Read the sailing chit for the prevailing tides, the designated crane and its loading mark. Open the headwater feed to raise the fore chamber. The bucket chain transfers one mark from fore to aft. The tail sluice drains the aft chamber. A gate lifts when the water on both sides matches. Haul the boat one reach east or west at a time, use the crane, then stamp the receipt at the opposite landing. All four jobs share the same water and boat. On the fourth crossing, the night-watch tin reveals Ina’s slip. File it by name or by her swallow mark before leaving for Glasscut.

![The school organ aboard the Swallow, the two operating boards and the lock from the towpath](swallow-stair.jpg)

## Drift Fen

For an immediate visit from Bellmarket, take the red Drift Fen fare beside the Sillwater counter. To get back, leave the fen for Swallow Stair and use its northeast towpath. You can also enter during the main story. Fen’s western footpath leads to the damaged settlements along Alder Stream. Willa keeps the sounding fork at the ferry. Ring it with Q on desktop or the left grip in VR. Its pitch and Willa’s bearing tell you when to turn and when you are close. Once the fork gives a clear reply, look down and lift the uncovered object with E or a trigger. The field sheet in your journal marks both fords and all four settlements.

You can recover the metal pieces in any order. At the school, read the names behind the missing bass reed. At the old bakehouse, look for Brindle’s tally. Pella’s clasp and the watchman’s key lead to the two remaining loads. Each discovery survives leaving the fen, closing the game or returning to the lock. The heavy cargo travels by crane.

![Penny School, Pella’s ward, the signal tower and Brindle’s bakery in the playable floodplain](drift-fen.jpg)

## The Mercy Run

Bess built a barge that carried thirty people the night the village flooded. The ledger lists twenty-nine fares. The surviving passengers take you from the Mercy Slip to Wickwater Fen, the Linen Courts, Kite Crag, Sounding Bay and the Supper Steps. Each landing has a different piece of physical evidence, from Dot’s mark on a timber to the crescent an oven brick left on Nan’s bread.

Open the witness book with **J** or **A/X** to see the numbered chart. Call the brass waywren with **Q** or the left grip for the next stretch. The work yards save progress as you go. At the final desk, turn the press until the die matches what the witness showed you. The desk beside it lets you credit a second account. Signing either one seals the page. Ring the paired bells to reach the onward passage. Reopen the witness book after the ending to read the reply to each signature. [Six exhibits photographed in the game](mercy-run.jpg)


## Visiting houses

Stand outside a front door, look at it and press **E** on desktop or a **controller trigger** in VR. Use the same control on the inside of the street door to return to your doorstep. Public halls that you can already walk into have a sign you can inspect at the entrance.

![The First Loaf in Bellmarket, with the bakery’s cursive sign above its front door](doors/bakery-sign.jpg)

The bakery has a stone oven. Wrenfall’s tide chapel keeps votives, and the school at Penny Reach has slate desks. Inside, look for the open book and inkwell. Reading a record is optional. One baker’s tally remembers how the village told time before there were mileposts.

![The oven and worktable inside The First Loaf](doors/bakery-interior.jpg)

![Examining the bread tally in the bakery](doors/bread-tally.jpg)
