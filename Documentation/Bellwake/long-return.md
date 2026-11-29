# The Long Return

The flood book first asks Tavi to count a missing household. On the new coast road she finds a cook setting fifty bowls while the harbour clerk writes down forty-nine names. A repair in each of the 32 Watershed chapters follows one ordinary consequence of the flood, all the way to the six lights Ina was watching for in the mountains.

| District | Work on the road | A wayside worth finding |
| --- | --- | --- |
| Brineward Sound | Mark a family’s ferry bowl, repair a salt pan, make a signal visible without dazzling the boats below. | A stranded keel that carries the old high-water line. |
| The Alder Commons | Fit a bridge joint that moves after rain, set up a shadow play and make a route that can be read by touch. | The barrow that carried the same play to both sides of the river. |
| The Ember March | Clear a springhead, balance the night shift’s rations and quiet a striking clock without stopping its hands. | A bell cast without a clapper for the night crew. |
| Winterwatch Basin | Protect the sorting hut’s letters, raise a handline above the snow and repair the final blue window. | A mitten line left for the next generation of travellers. |

At the north gate of each field survey, take the road into the district. There are six named workshops. The field book shows your position, workshop numbers, and the two gates. Use **J** on desktop or the controller’s primary button to open it. Aim at a workshop’s plaque and press **E** or the trigger to work there. Each station saves your place and the current job. You can return to the south gate or quit during a job.

The crews offer eight commissions per chapter. On deliveries you choose which consignment to carry first. On signal jobs the sign explains which lights each control changes. Keep both witness statements before deciding where the break lies. For a repair, three workshops offer different treatments. A failed treatment explains what went wrong and lets you try again. After the handover the north gate opens into the investigation.

The small squares on the district map are optional wayside registers. Read one and its story appears in the browser field book or the Unity map page on your next visit to the district. Progress on the six workshops is local to the chapter. Wayside discoveries stay with the save across all four districts.

All four environments, the 24 workshops and the 16 roadside exhibits are in the multi-scene Blender source. The same exports supply the browser and Unity geometry and collision. Existing saves keep their current room and earned relics. A save already beyond the new district can finish its current investigation there. [Open the Blender source](../../Blender/LongReturn.blend)

![Ten first-person views of the Long Return, including the Tern Beacon, Spindle Mill and the six-star window](long-return-gameplay.jpg)

[Download the full-size gameplay screenshots](long-return-gameplay.zip)


## Time to beat

A fresh desktop save reached its first ending in **26h 42m 02s of active game time**. That run travelled from Bellmarket through all four acts, earned the 32 relics, and made the final story choice. Reloading the last choice also reached the second ending. It used normal sprint, aim and interaction with the puzzle solutions supplied and the physics clock fixed at 60 Hz. Loading screens and reading the open field book are excluded.

All 32 chapters took **25h 23m 08s** on a 60 Hz simulation of the desktop game. The route used normal look, sprint and interaction inputs and knew the puzzle solutions. The runner opened each chapter at its entrance, performed 8,297 interactions, and covered 588 km. The regional commissions account for about **21h 19m** of that chapter time. Most of the added playtime is spent travelling between workshops. The route skips the optional wayside stories.

| Eight chapters in each region | Game-clock time |
| --- | ---: |
| Brineward Sound | 6h 12m |
| The Alder Commons | 6h 29m |
| The Ember March | 6h 22m |
| Winterwatch Basin | 6h 20m |

The chapter clock pauses during loading and while the book is open. The computer can run these physics steps faster than real time by suppressing GPU draws. The original valley took 1h 56m to 2h 14m in earlier real-clock runs with solutions known. No first-time human or physical-headset time has been measured. [Chapter results and release hashes](long-return-tests.json) · [Earlier valley and Watershed measurements](pilgrimage-timing.md)

## World and streaming checks

Every district contains 7,200 walkable terrain triangles. Its interior edges meet in pairs and the path markings sit on the same surface as the grass. All 40 workshop and register sites have level ground. Tests drove the character into each of the 16 district boundaries at its highest accessible stretch. The final change raised the outer wall tops to 160 m. Gameplay positions, ground and collision inside the wall match the version used for chapter timing.

The browser crossed between each field and its road eight times. After warmup the number of resident textures and geometries stayed level across return visits. Road views used three desktop draws with between 32,846 and 82,180 triangles at those test positions. Emulated Quest controllers opened each region’s field book, read a wayside entry, and recovered the discovery after reloading. Hardware Quest performance remains unmeasured.


The final Quest Browser APK upgraded the preceding v1.7 release in an Android API 28 emulator. Android preserved the package user ID and first installation time. The installed app served all 357 packaged files, including the index, from Android loopback. The launcher test used a browser-intent receiver in the emulator. [APK fingerprint and test results](long-return-tests.json)

## Real-clock comparison

All 32 chapter runs together took **26h 28m 33s** with the browser clock running at normal speed. The runner supplied known solutions through normal movement and interactions. Independent sessions started at each entrance. GPU drawing was suppressed during this timing pass. Chapter 18 was repeated with the overhead gate read from 1.9 m away. That chapter used the final shipping collision. The other sessions used the same interior collision and the earlier outer wall height.

Adding the three earlier real-clock valley runs (1h 56m 02s through 2h 14m 25s) gives a combined first-ending estimate of **28h 25m to 28h 43m**. The continuous fresh-save benchmark above is the measurement for one complete route. A separate pass also rendered the first chapter throughout and took 1h 11m on the shared cloud machine. Human first-play and physical Quest results are still open. [Per-chapter figures](long-return-tests.json)
