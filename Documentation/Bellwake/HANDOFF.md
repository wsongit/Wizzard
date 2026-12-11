# Wizzard · Bellwake shared handoff

The cloud and Windows chats use this page to pick up each other's work. The baseline below describes game revision `0b80a8b`. When new work changes an answer, update the current status and add a dated entry under **Recent work**. The latest copy is on the game's main branch. [Open this handoff on GitHub](https://github.com/wsongit/Wizzard/blob/main/Documentation/Bellwake/HANDOFF.md)

## Prompt for either chat

> You're working with me, Winston, on Wizzard · Bellwake. I use two chats, one in Codex Cloud and one on my Windows PC. Before doing any game work, open wsongit/Wizzard on GitHub, read AGENTS.md and Documentation/Bellwake/HANDOFF.md from the latest main, then check the current branch and any local edits. Do this again when resuming the conversation. If you have web access only, read both files on GitHub. If you cannot reach them, tell me which revision you have.
>
> I'm making a standalone Meta Quest game in Unity 2022.3.20f1 with OpenXR and gorilla-style palm locomotion. Use original Blender models and pixelated image textures for a cozy, dark-fantasy forest inspired by the N64 Ocarina of Time. Keep foliage texture readable, give buildings and props their own materials, and preserve the physical bark inventory with recessed slots, grabbable items and page turns.
>
> Use the handoff to see what's already implemented and tested. Work on my latest request. When testing, say exactly where each result came from: Blender, Unity compilation, desktop browser, emulated Quest controllers, Android emulator, or a physical Quest. The WebXR APK and the native Unity APK are separate builds. I want the native Unity APK on my headset.
>
> After meaningful work, update the shared handoff with the changes, files or commit, commands, results, blockers and next check. Fetch the latest main again before sharing your update so both chats' entries survive. If you can't write to the repo, give me the exact entry to pass back. Tell me when a result exists only on this computer.

## Current status for the Windows chat

The native build and USB launch command is on `main`. The cloud build attempt on December 9, 2026 stopped at **“No valid Unity Editor license found. Please activate your license.”** It produced no native APK. The next native check is a build in an activated editor followed by a launch on a physical Quest. A successful export alone does not measure headset performance. [Build script](../../Build-Quest.cmd) · [Unity build entry point](../../Assets/Editor/VRProjectSetup.cs) · [APK content checks](../../Assets/Editor/QuestApk.cs)

1. In Winston's Windows checkout, usually `C:\Users\Winston\Desktop\Wizzard Unity`, inspect local changes and fetch the shared branch. If `Packages/manifest.json` has local edits that block a pull, inspect the diff and preserve them while reconciling with main.
2. With Unity 2022.3.20f1 activated and Android Build Support, SDK, NDK and OpenJDK installed, close the editor. Connect a developer-enabled Quest over USB and accept its debugging prompt. Run `Build-Quest.cmd run` from the project folder. Use `Build-Quest.cmd` for the APK alone.
3. On success, the root output is `Wizzard-Bellwake-Quest.apk`. Launch **Wizzard Bellwake** from the headset library, disconnect USB and confirm that the Unity game opens directly. On failure, record the first actionable error from `Builds/Quest-build.log`. The existing `Play/Wizzard-Bellwake-WebXR.apk` launches Quest Browser.
4. On the headset, start a new save, plant and push off with each palm, open the case with a stick click, grip and release an item, turn a page, then stow it and resume movement. Cross a district boundary and return several times. Record headset model, build revision, frame timing, memory behavior and any collision or tracking issues actually observed. [Native play and profiling notes](validation.md)

## What is already in the game

| Area | Work to build on |
| --- | --- |
| World and art | The two-kilometre Long Meadow, Mossbell Village, Bellmarket and the Bellwake Highroad. Blender landscapes and characters, low-resolution painted images, moonlit forests, horn-glass lamps and warm interiors. Bellmarket has enterable houses and cursive signs for public buildings. [Village and materials](workshops.md) · [Image textures](image-textures.md) · [Forest night](forest-night.md) |
| Story and progression | Tavi investigates her sister Ina's flood bell. The route reaches 41 main locations with a 42nd optional stop. The Watershed adds 32 investigations, the Long Return adds deliveries and repairs, and the story has two endings. The Gloam Watch adds three illustrated accounts and an earned lantern. [Watershed](watershed.md) · [Long Return](long-return.md) · [Gloam Watch](gloam-watch.md) |
| Player and movement | A pine-marten bellrunner, original village creatures, tracked palms and arm-driven locomotion. Native code handles the opening, three save slots, district travel and house entry. [Cast and Blender sources](bellfolk.md) · [Locomotion](../../Assets/Scripts/GorillaPlayer.cs) · [Native field](native-field.md) |
| Physical inventory | Painted bark folio with a pixel portrait, six recessed pockets, faceted keepsakes and pages for letters and relics. Either stick opens it. Reach and grip to lift an item, release to return it, grip a side tab to page, then stow it to move. [Unity interaction](../../Assets/Scripts/BarkInventory.cs) · [Editable Blender case](../../Blender/BarkCase.blend) · [Inventory image](bark-case.jpg) |

## What the tests establish

| Evidence | Result and scope |
| --- | --- |
| Campaign length | An automated known-solution desktop route reached the first ending in **26h 42m of simulated active play** and then checked the other ending. The documented combined real-clock estimate is **28h 25m–28h 43m**. First-time human playtime and native Quest completion time are unmeasured. [Timing method](long-return.md) · [Full-route record](known-route.json) |
| District streaming | In a simulated Quest browser session, all 42 districts were visited twice. At all 84 stops, the previous district's objects were released, and repeat visits had matching geometry and texture counts. Native headset frame times and memory still need measurement. [Streaming and cast checks](bellfolk.md) |
| World geometry | The documented terrain audit checked paired interior edges and the placement of 40 workshop and register sites. Boundary tests and collision audits cover the tested locations and inputs. Small player-accessible hiding gaps still merit in-headset testing. [World checks](long-return.md) · [Collision and artwork audit](image-textures.md) |
| Unity rendering | The forest-night revision's native runtime compiled against Unity 2022.3.20f1 and 148 shader compiler cases passed, including stereo and fog. A licensed editor playthrough and physical Quest test remain open. [Compiler results](forest-night.md) |

## Recent work

- **December 11, 2026 · Windows · purple wizard artwork.** Saved the standalone `Purple-Wizard.blend` on Windows (SHA-256 `36372606384388af15dd42d3365c0ba2ca52e2abffb3d78a1cfe16fc5c336eba`). Reopened it in Blender 5.2.2 LTS, checked all 25 editable meshes, 14 packed material textures and 14,400 evaluated triangles, and rendered ten cameras against the supplied turnaround. The front silhouette had about 96% intersection over union. The hood depth and sleeve pose differ most in the rear oblique views. The source and comparison sheet are local to Windows. Shared game baseline `4d30cc6`. Unity integration and Quest testing for this character are open.
- **December 10, 2026 · Cloud · inventory retest.** On game revision `0b80a8b`, generated the instrumented web game with `python Tools/bellwake/web/package.py OUTPUT/index.html --streamed --test`, served that output over localhost, and ran `python Tools/bellwake/web/bark_case_test.py URL/index.html`. Desktop checks passed for movement lock, mouse pickup, book use, empty and earned pockets, all 32 relic meshes and page wrap. Emulated Quest checks passed for both palms, grip release, tracking loss, page tab, stowing without a movement impulse, and ending the XR session. The next comparison is the same sequence in the native build on a physical headset. [Test source](../../Tools/bellwake/web/bark_case_test.py)
- **December 9, 2026 · Cloud · native launch.** Revision `0b80a8b` added `Build-Quest.cmd run` and Unity's **Build and Run on Quest**. A build from that revision stopped during Unity licensing before game compilation. The Windows build and headset launch above are the next checks. [Change](https://github.com/wsongit/Wizzard/commit/0b80a8b)
- **December 2, 2026 · Cloud · inventory.** Revision `bc7e001` rebuilt the bark case in Blender, painted its pixel-art atlas and updated Unity interactions and the browser edition. [Change](https://github.com/wsongit/Wizzard/commit/bc7e001) · [Inventory test](../../Tools/bellwake/web/bark_case_test.py)

For future entries, include the date and workspace, what changed, the revision tested, the command or test procedure, the observed result and the next open check. Link evidence that both chats can reach. Cloud-only paths and Windows-only paths should be labeled as such.

## Separate workstation tooling

Studio Link is a companion project outside the game repository. The cloud workspace holds its source at `/workspace/StudioLink` and its packaged worker at `/workspace/shared/StudioLink-Windows-x64.zip`. Eleven automated tests passed. Windows Python and Windows Blender under Wine completed an approved render and returned a PNG, editable scene, GLB, comparison image and log. Pairing with Winston's physical PC still needs a reachable HTTPS relay and its privately configured credentials. Studio Link is optional for building Wizzard on Windows.
