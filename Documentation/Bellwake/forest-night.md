# Bellwake after sundown

Two horn-glass lanterns mark the path through Bellmarket. Their light falls across the grass, the dirt lane and Tavi’s face. The Root Choir is darker under the branches. In the bakery you can see the pines through blue glass and read the bread tally by the oven.

![Ten screenshots from the playable forest-night update](forest-night-gameplay.jpg)

[Open the full-size screenshots](forest-night-gameplay.zip) · [Compare the same viewpoints before and after](forest-night-comparison.jpg)

The 18 open-sky panoramas follow the moon across the game clock. The ten fixed backdrops cover courtyards, workshops and views through windows. The forge has a copper horizon, and the snow roads have steeper, colder ridges. The original bell schedules still govern the market yard. Four quiet scores accompany the alder, tide, kiln and snow roads. Inside a chamber, its own music and listening clues take over.

## What was tested

- **Story.** One fresh save crossed all 32 investigations, completed 27 dispatches and collected all five witness leaves. Both endings and their return-to-market epilogues passed with zero reported browser errors. The automated route reached its first ending in 26h 36m of simulated active play. The tester knew the solutions and accelerated the simulation.
- **Travel and memory.** Leaving Rowan Hollow for the pilgrimage used to keep the last district’s sky texture in memory. A browser heap check reproduced the problem and confirmed the old texture was collected after the fix. Repeated road crossings exercised all four regional scores and checked that only the current room and music remained active.
- **Visuals.** Matched camera views in Bellmarket, the Root Choir, Rowan Hollow, Saltwake, the intake, the press and the Cinder Lens had the same draw counts, triangle counts and live texture counts as the prior build. Bellmarket drew 25,169 triangles in 44 calls at the matched camera and the Root Choir drew 21,853 in 30. Bellmarket used one additional shader program for lantern light on characters. The moving moon cleared the painted ridges in 25,920 clock and direction samples.
- **Controls and saves.** Emulated Quest controllers opened journals and resumed from saves in all four road regions. The browser tests also exercised missing or damaged checkpoints, graphics-context restoration, head obstructions and floor recovery. A long witness-book caption that used to clip now expands to fit at the original type size.
- **Launcher.** Stopping the game host now cancels a pending browser-open request. The launcher can also cancel the start before the service posts a notification. The listener releases its port before the next launch. A rapid open/close test reproduced 347 bind failures in 800 cycles on the old host and zero in 800 cycles on the revised host. On Android, tapping Open and Stop in the same event previously crashed the launcher. The corrected APK passed that case and 12 immediate Stop/Open cycles, with the expected browser intent and a working host every time.
- **Doors.** The browser test visited all 80 addresses, read each record and walked back outside. Blender collision probes also checked all 37 Unity street entrances and all 17 furnished layouts.
- **Desktop and Android.** The offline HTML opened both a new market save and an existing snow-road save with no external asset requests. The signed WebXR build contains the same game code, UI and 360 assets as the desktop and streamed editions. The Android emulator upgraded the installed 2.0 app to 2.1 with the same signer and installation ID, then served all 361 packaged files byte-for-byte. A browser checkpoint at the Mercy Slip resumed in the same chapter across the APK update.
- **Unity.** The native runtime compiled against Unity 2022.3.20f1. All 148 shader compiler cases passed, including stereo and fog. An editor playthrough and native APK export require an activated Unity editor. Physical Quest frame timing, visual comfort and speaker balance still need testing on a headset.

[Download the Quest Browser APK](https://github.com/wsongit/Wizzard/raw/refs/heads/main/Play/Wizzard-Bellwake-WebXR.apk) · [Campaign timing and route](long-return.md)
