# How long does the Watershed take?

Four known-solution desktop runners finished the first investigation in each region in **13:39–16:10 of active play apiece**. Together they walked 10.30 km and earned four relics. The first-play design target of 25–35 hours still needs blind human playthroughs.

| Investigation | Field | Chambers and floor trial | Vault | Total | Distance |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Uncounted Quay | 2:31 | 5:52 | 5:15 | **13:39** | 2.44 km |
| The Pollen Post | 6:03 | 5:28 | 4:40 | **16:10** | 2.69 km |
| The Upside-Down Spring | 2:14 | 5:01 | 7:05 | **14:20** | 2.61 km |
| The House of Thirteen Mittens | 2:46 | 5:17 | 6:22 | **14:26** | 2.55 km |

Times are minutes and seconds. Each Chromium runner started at its chapter entrance with the puzzle solutions supplied. It sprinted with the normal movement controls, read the survey landmarks, set both mechanisms in each ward, submitted testimony, completed three floor rounds, walked the vault and recovered its three witness objects. Frequent slow frames on the shared cloud software renderer affected travel speed. Physical Quest frame rate and arm-locomotion time remain unmeasured.

At exactly this sample’s average pace, 32 investigations would take **7h 49m**. The three earlier runs through the valley story took 1h 56m to 2h 14m. Later investigations have different routes and puzzles. An uninterrupted first-ending time for the expanded game and a first-time player’s exploration and solving time remain open measurements.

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
