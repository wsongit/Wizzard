# How long does the Watershed take?

The 32 Watershed chapters took **6h 04m 56s of active desktop play** when a runner knew each puzzle solution and started at each chapter entrance. Across the four regions it earned all 32 relics, walked 90.47 km and made 7,146 interactions. The 25–35-hour first-play target still needs blind human playthroughs.

## All 32 timed chapters

| Region | Chapters | Active time | Distance |
| --- | ---: | ---: | ---: |
| Salt Coast | 8 | 1h 49m 16s | 22.77 km |
| Alder Wood | 8 | 1h 44m 04s | 23.08 km |
| Kilnkeepers’ road | 8 | 1h 18m 44s | 22.50 km |
| Night survey | 8 | 1h 12m 52s | 22.12 km |

The clock ran at normal speed with graphics enabled on the version 1.6 timing build, before the vault-inscription and modeled-relic updates. Individual chapter median frame intervals ranged from 16.7 to 83.3 ms as the cloud workload changed. Movement slows when a frame exceeds the physics step cap, so some of the variation between chapters comes from the host. Each run used its own entrance save and supplied answers. The earlier valley campaign took 1h 56m 02s to 2h 14m 25s in three regular-control runs. Adding those separate measurements gives **8h 00m 58s to 8h 19m 22s** at the tested pace. No single uninterrupted regular-clock run underlies that sum. The full continuous fixed-step test below checks the four story gates and both endings. [Per-chapter times and build fingerprints](pilgrimage-test-results.json)

## Regional opening chapters

Four known-solution desktop runners finished the first investigation in each region in **13:39–16:10 of active play apiece**. Together they walked 10.30 km and earned four relics.

| Investigation | Field | Chambers and floor trial | Vault | Total | Distance |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Uncounted Quay | 2:31 | 5:52 | 5:15 | **13:39** | 2.44 km |
| The Pollen Post | 6:03 | 5:28 | 4:40 | **16:10** | 2.69 km |
| The Upside-Down Spring | 2:14 | 5:01 | 7:05 | **14:20** | 2.61 km |
| The House of Thirteen Mittens | 2:46 | 5:17 | 6:22 | **14:26** | 2.55 km |

Times are minutes and seconds. Each Chromium runner started at its chapter entrance with the puzzle solutions supplied. It sprinted with the normal movement controls, read the survey landmarks, set both mechanisms in each ward, submitted testimony, completed three floor rounds, walked the vault and recovered its three witness objects. Frequent slow frames on the shared cloud software renderer affected travel speed. Physical Quest frame rate and arm-locomotion time remain unmeasured.

The four openers initially suggested 7h 49m for the expansion. Timing the remaining chapters replaced that projection with the complete measurement above. An uninterrupted first-ending time for the expanded game and a first-time player’s exploration and solving time remain open measurements.

The eight **Salt Coast** chapters have also been timed individually from entrance to relic. Together they took **1h 49m 16s** of active desktop play and covered **22.77 km** with the solutions supplied. That includes the harbour survey, hearings, floor and vault of each chapter. The runs began at the chapter entrances, so time spent between acts in the valley is separate.

## What was verified

All 32 investigations passed independent rules checks. The browser replay made 7,146 inputs, restored 450 checkpoints, collected 96 vault objects and reached the original finale. The collision-aware routes used for the timing samples include the actual ramps and bridges. The timed build and retail release share all 36 collision triangle sets and the same campaign catalogue. The release loads precomputed copies of those collision trees. Four additional keyboard walks through the coast and snow vaults exercised the release loader, including the elevated gallery and two approaches to the south arch.

The measurements include phase splits, walked distances, observed frame intervals and build fingerprints. [Machine-readable test results](pilgrimage-test-results.json)

## What the route covers

Four invitations interrupt the original story at successive wards. Each takes the player through eight volumes. The full pilgrimage has 192 hearings, 384 three-control mechanisms, 96 floor puzzles, 120 outdoor survey stops and 32 switch vaults. The 438 vault sectors contain ramps and galleries with gates on different levels. All 96 vault items are required.

An independent search found a winning sequence of 7,146 inputs. It checked all 35,972 machine states, 6,704 trial frames and 22,067 reachable vault configurations. Its chosen room route includes 2,595 arch crossings. Every tested vault configuration could still reach the relic, including configurations reached by toggling a switch in the wrong order. The browser replay repeated 450 saves and restores along that route. It also tried wrong answers, early exits and incomplete altars. The posted readings for all 25 witness locks identified one code each among the 64 possibilities. The route calculation optimizes the mechanisms, then finishes each wing before choosing the next one. A player can visit several wings in parallel.

## Interpreting the hours

Three earlier regular-control runs of the original campaign took 1h56m, 2h11m and 2h14m to reach a first ending. They predate this expansion. The pilgrimage route models 30.90 km of chamber movement, 10.33 km between field survey destinations and 28.10 km between vault destinations. Blender’s four-directional walk graphs give 47.13 km through the vaults when capsule clearance, bridge approaches and changes of level are included. The other distances join interaction points directly. Players can turn in place to read adjacent controls and may approach an arch from several positions.

The new hearings, mechanism instructions, survey records and trial rules contain over 29,000 fixed prompt words. Reading those at 160–200 words per minute would take about 2h27m–3h03m. Some texts share instructions, and playtesters may skim or reread them. Time spent deducing solutions, navigating unfamiliar rooms and exploring optional story spaces is still unmeasured.

## Loading and returning

The Quest Browser edition reads a collision tree baked from each Blender layout. A replay of 105,814 supported walking positions matched the earlier runtime, including the snow gallery’s bridge edge. Across 24 repeated transfers per version in Chromium, the chamber entrance returned to five geometries and five textures. The field and vault each returned to two of each. In two coast vaults, median total transition time fell from 742 to 568 ms and from 672 to 546 ms. The coast field measured 1,564 ms before the change and 1,547 ms after. These runs used a shared software renderer; physical Quest frame and thermal measurements are still open. [Recorded measurements](pilgrimage-test-results.json)

## Returning to a vault in version 1.6.1

The update adds inscriptions to 182 stands that previously displayed only a room title. A tester read five of the new inscriptions across the four regions using the ordinary interact key. A version 1.6 checkpoint reopened at Frost Well with the same inventory, room, switches and progress. The updated browser and Unity catalogues produced the same 7,146-input solution as version 1.6. All 317 files in the signed Quest Browser package were read back and compared with the original bytes. [Recorded checks and build hashes](pilgrimage-test-results.json)

## Measured build checkpoints

The numbers below are active minutes and seconds from real-time desktop play with known solutions. The first column of times comes from the chamber-and-trial build. The next two come from its survey-enabled successor, before the switch vaults were added. Each run earned the six seals and finished all three trial rounds. Several Chromium instances shared the cloud machine during the survey runs.

| Volume | Chambers and trial | Survey phase | Survey build total |
| --- | ---: | ---: | ---: |
| The Uncounted Quay | 2m44s | 1m00s | 3m45s |
| The Pollen Post | 2m50s | 1m39s | 6m45s |
| The Upside-Down Spring | 2m51s | 52s | 3m46s |
| The House of Thirteen Mittens | 2m45s | — | — |

Two cases were also checked by reading the player-facing clues before consulting their answer tables. The six hearings in *The Orchard Under Green Fire* could be answered from their six observations. In *The Tailor of Falling Stars*, landmark descriptions distinguished three map locations, and the three readings at its witness lock identified a single code. These checks establish that those clues can be interpreted. Human solve times remain an open measurement.

## Reproducing the checks

From the project root, generate the input trace and replay it against the production browser progression code.

```sh
python Tools/bellwake/pilgrimage/audit.py --replay /tmp/bell-inputs.json --report /tmp/bell-audit.json
node Tools/bellwake/pilgrimage/check_journey.mjs Assets/Resources/Bellwake/Pilgrimage/Journey.json /tmp/bell-inputs.json
```

Build the collision-aware vault walk graphs with Blender. The browser driver compares each graph with the geometry served by the game. It walks with sprint, turns toward the target and presses the normal interaction button. Its debug probe is read-only. A single-volume run starts at the specified volume's entrance.

```sh
blender -b -t 2 --python-exit-code 1 --python Tools/bellwake/pilgrimage/art/check_vaults.py -- --walk-maps /tmp/bellwake-vault-walk
python Tools/bellwake/pilgrimage/walk_volume.py http://localhost:8000/index.html 0 --output /tmp/first-volume.json
python Tools/bellwake/pilgrimage/walk_campaign.py http://localhost:8000/index.html /tmp/bell-timings --workers 4
```

Serve a streamed browser package built with the project's `--test` option. The all-volume sampler saves each result separately, including its browser bundle hash, and reuses successful samples on retry. See the original campaign’s navigation-grid build instructions in [validation.md](validation.md). For a whole campaign use `Tools/bellwake/web/playtest.py URL NAV_DIRECTORY RESULTS --timed --compact`. The ordinary run starts at Bellmarket and earns all four invitations. It opens the chart, takes the normal Highroad crossings and uses the original campaign's own earned save/reload checkpoints. `--resume` continues from a saved chapter entry. `--legacy-story` seeds a completed pilgrimage explicitly for isolated regression tests of the original chapters.

## Walking every chapter

A fixed-step Chromium check of version 1.6 walked from the entrance to the relic of all 32 chapters. Across 7,146 interactions, the player crossed the survey fields, climbed the gated vaults, completed the six wings in each chapter and walked the floor puzzles. The first pass covered 90.33 km of simulated movement and recorded zero browser errors. Each chapter started with its own entrance save. A second pass read the resulting save after every relic and confirmed 31 chapter advances and the final completion flag.

A separate run started at Bellmarket with empty storage. It earned all 32 relics in story order through the four regional invitations, finished the 27 dispatches and collected five witness leaves. It reached the first ending, restored its earned save at the final choice, and reached the other ending. The resulting save retained the completed pilgrimage. The run visited 74 named places, resumed from earned checkpoints and finished with zero browser errors.

The test uses the released room files, collision trees, controller and game rules. Its private test page advances physics by 1/60 second per step and updates the scene and camera matrices for aiming. It skips GPU drawing, so the resulting clock and frame counts cannot establish a time to beat or headset performance. The harness verifies the normal runtime rebuild against the shipping HTML before enabling its test clock. [Test results and artifact hashes](pilgrimage-test-results.json)

Use the Blender walk graphs described above for the independent chapter checks. The second command also needs the original story's district navigation grids. It keeps a separate save, starting at Bellmarket in a new output directory and resuming from an earned checkpoint on later runs.

```sh
python Tools/bellwake/pilgrimage/check_walks.py /tmp/bell-chapter-walks
python Tools/bellwake/pilgrimage/check_walks.py /tmp/bell-story-walk --campaign-nav /tmp/bellwake-final-nav
```
