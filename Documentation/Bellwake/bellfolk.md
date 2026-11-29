# The bellfolk

The bellrunner is a pine-marten courier. A little bell fastens the rain cape over one shoulder, the message satchel sits on the opposite hip, and the split work mitts leave the fingertips free. On desktop, choose **Your bellrunner** from the title screen or witness book. Drag to turn the model, or use the arrow keys. On Quest you can open the same viewer before entering VR. Look down during play to see the coat and boots. The VR gloves follow your controllers.

![The bellrunner and the people and creatures of the valley, captured in the game](bellfolk-gameplay.jpg)

[Download all 28 full-resolution gameplay pictures](bellfolk-gameplay.zip) · [Compare four characters before and after the redesign](bellfolk-comparison.jpg)

Tavi wears a jeweler’s loupe and a copper-trimmed apron at her stall. Her sister Ina wears a river-tern pin and the split mantle of the flood watch. At the Root Choir, Moss carries a mended ribbon over a collar of bracken. At Reedwater, Fen keeps his sounding key close. The Quiet’s enamel face, feather-shaped brass vanes and folding wings belong to the same moving belfry instrument you solve by ear.

Across 28 districts, 33 residents wear painted faces and working clothes designed for their trades. You can meet Ara in the Mould Loft and Jass at Glasscut.

Each of the 32 investigations has a figure at its reading station. Look for the graft in Mett’s hands, the brass spectacles over Ansel’s chart, and the ladle in Hedd’s raised hand. Nell appears twice, first as a harbour official and later as a spring finder.

[View all 32 witness models with their names and occupations](bellfolk-witnesses.jpg)

The editable source includes the player and Pip in `Blender/Bellwake/Wayfarer.blend`, residents in their district scenes, and the 32 investigation scenes in `Blender/PilgrimKeepers.blend`. The browser uses the same player design for the model viewer and the first-person body. Its glove, sleeve, and courier models share a single painted atlas. Each investigation witness uses one mesh and one material. [Open the witness models](../../Blender/PilgrimKeepers.blend)

## What was tested

All 32 Watershed witnesses answered at their reading stations. The 516 spawn and interaction markers matched the previous release. The full player model opened and turned on three desktop and mobile viewport sizes, and returning from the viewer preserved the current room. Both controller hands planted, pushed and released in emulated WebXR. In the same market view with both hands visible, the updated game issued 102 draw calls and drew 58,194 triangles. The previous build issued 116 draw calls and drew 54,982 triangles.

A fresh-save playthrough with the redesigned cast completed all 32 investigations, delivered 27 dispatches and reached both endings. The known-solution route to the first ending took 26h 35m of simulated active play. The 32 conversations were also checked individually against the final character exports.

A single simulated Quest session visited all 42 districts twice. The renderer released the previous district’s objects at all 84 stops. On both visits each district used the same number of geometries and textures.

The browser loaded a new game and an existing save from the offline edition. An existing Mercy Slip checkpoint also resumed after moving from 2.1 to 2.2 on the same browser origin. The signed Quest Browser package upgraded over 2.1 in an Android emulator and served all 371 packaged files byte-for-byte. The installed APK also supplied the full courier, both gloves and the sleeve for immersive sessions in Bellmarket and the Mercy Slip. A physical Quest playtest is still needed to measure headset frame rate and judge the scale of the hands in person.
