"""Still-life compositions for the upland and night-survey evidence cards.

Sprites are painted back to front on the 64-pixel square. Coordinates locate
their centres and scale is relative to the shared painted sprite sheet.
"""

from evidence_layout import folio

GLASS = [
    # The Upside-Down Spring: three cups, gauge necks, three shutters, sump, shelf, ribbon.
    folio("""
tile 32 43 1.82 slate;cup 16 32 .65 clay;cup 33 30 .72 ivory;cup 50 28 .75 clay
bottle 16 35 .75 slate;bottle 32 26 1.15 ivory;bottle 49 36 .78 red;pin 37 31 .44 brass
shutter 17 29 .70 wood;shutter 34 23 1.0 wood;shutter 49 28 .67 wood;leaf 36 48 .55 green
pipe 32 26 1.30 slate;water 30 42 1.20 teal;seed 18 50 .4 clay;seed 41 51 .35 slate
cup 22 34 1.18 teal;scoop 44 30 .81 brass;cup 47 47 .51 clay
water 31 40 1.72 blue;rope 20 31 1.05 green;flag 38 30 .66 linen;leaf 50 36 .47 green
"""),
    # The Seedblowers' Treasury.
    folio("""
scroll 28 31 1.55 linen;fruit 22 37 .75 green;seed 42 33 .37 wood;seed 44 42 .36 wood
jar 32 31 1.65 teal;rope 31 22 .69 linen;seed 31 42 .44 brass
shutter 33 27 1.45 brass;slate 24 41 .88 wood;seed 19 43 .42 green;seed 43 43 .52 clay
cup 18 40 .93 teal;rope 36 28 1.28 linen;coin 42 17 .36 brass;coin 45 28 .35 brass;coin 46 39 .35 brass
tree 32 31 1.60 wood;rope 27 38 .51 red;rope 37 24 .51 blue;leaf 45 17 .4 green
basket 31 36 1.49 wood;leaf 25 30 .74 green;seed 39 32 .47 clay;rope 44 42 .55 linen
"""),
    # The Span of Little Weights.
    folio("""
scales 30 29 1.55 brass;cup 17 39 .57 slate;coin 46 39 .44 brass;coin 51 42 .37 brass
frame 31 27 1.54 wood;chain 22 37 .91 brass;chain 42 34 .70 slate
wall 24 27 1.30 slate;frame 43 37 1.05 brass;lens 43 37 .67 blue
water 32 44 1.60 teal;boat 33 36 .99 wood;chain 20 21 .71 red;hook 45 23 .62 slate
tile 31 39 1.50 wood;pin 15 33 .67 wood;pin 32 28 .9 clay;pin 48 35 .60 wood;mallet 42 17 .58 slate
gate 28 32 1.50 wood;pipe 41 29 .87 brass;water 47 48 .69 blue
"""),
    # The Lanterns' Dress Rehearsal.
    folio("""
frame 31 32 1.85 brass;actor 17 34 .60 green;actor 32 33 .65 red;actor 46 31 .69 blue
shutter 25 26 1.21 wood;water 34 34 .78 teal;cup 43 46 .63 clay
rope 22 17 .8 blue;rope 44 18 .92 slate;actor 33 38 1.17 red;boot 48 46 .43 wood
cloth 21 29 1.37 violet;cloth 40 29 .93 linen;bell 44 45 .64 brass
frame 31 27 1.60 wood;star 18 30 .71 ivory;bag 45 39 .92 linen;weight 49 47 .35 brass
clock 27 27 1.26 brass;water 32 44 1.25 blue;letter 47 33 .60 linen
"""),
    # The Quarry That Floated.
    folio("""
tile 31 34 1.72 slate;map 30 31 1.16 linen;pin 45 38 .55 brass
boat 25 30 1.24 wood;boat 39 42 .90 clay;weight 42 40 .42 slate;water 19 48 .69 teal
map 31 32 1.72 linen;bell 12 36 .48 brass;pin 29 22 .44 red;pin 41 39 .45 green
tile 32 43 1.38 red;tile 31 35 1.23 brass;tile 30 27 1.17 blue;ruler 49 29 .65 wood
map 30 31 1.49 linen;bowl 36 39 .91 teal;water 37 37 .54 blue
boat 31 34 1.7 wood;star 23 33 .48 ivory;pin 45 24 .61 brass
"""),
    # The Kiln of Unequal Hours.
    folio("""
clock 25 32 1.48 brass;wheel 44 25 .88 slate;coin 46 26 .34 ivory
tile 31 32 1.68 clay;hook 33 45 .66 slate;flame 49 31 .58 red
rope 22 23 1.0 red;boot 31 36 .97 wood;wheel 48 44 .71 slate
spool 23 27 1.18 wood;cloth 37 38 1.08 linen;rope 41 27 .61 red
scales 32 28 1.68 brass;bowl 14 41 .65 clay;bag 47 41 .70 linen
bottle 22 30 1.23 teal;pipe 37 34 .94 slate;cup 44 47 .62 blue
"""),
    # The Orchard Under Green Fire.
    folio("""
book 27 34 1.42 green;leaf 21 34 .60 green;tile 44 26 .96 teal;seed 47 47 .39 ivory
tree 32 31 1.62 wood;rope 29 34 .52 brass;rope 38 22 .55 green;fruit 45 33 .47 green
frame 18 27 .74 brass;frame 33 29 .74 brass;frame 48 31 .74 brass;cloth 36 46 .62 linen
pipe 22 28 .93 slate;pipe 39 37 .99 clay;jar 46 46 .67 teal;seed 20 41 .40 wood
bell 29 30 1.52 brass;rope 35 20 .67 green;leaf 43 29 .57 green
water 21 43 1.03 blue;bowl 22 44 .84 slate;basket 44 32 .99 red;rope 39 19 .66 linen
"""),
    # The Mountain's Second Mouth.
    folio("""
pipe 16 32 .85 slate;pipe 31 28 1.24 brass;pipe 48 32 .88 slate;rope 35 46 .62 linen
tile 29 31 1.50 slate;shutter 16 32 .58 wood;lamp 34 31 .77 brass;ruler 47 40 .61 linen
mitten 24 32 1.39 clay;rope 41 29 1.04 linen;hook 46 42 .57 brass
book 28 32 1.38 linen;flag 17 33 .65 green;flag 35 25 .73 red;flag 49 38 .61 blue
bowl 16 28 .83 teal;tile 34 36 .80 slate;bowl 48 43 .80 blue;water 34 47 .55 teal
gate 25 31 1.28 slate;water 28 46 1.25 teal;lens 46 24 .8 ivory
"""),
]


SNOW = [
    # The House of Thirteen Mittens.
    folio("""
pin 25 23 .89 wood;mitten 19 37 1.05 red;mitten 35 40 .85 linen;hook 49 30 .79 slate
bowl 17 33 .76 wood;bowl 32 43 .58 clay;bowl 43 29 1.07 teal;scoop 47 46 .64 brass
frame 30 30 1.63 blue;tile 29 30 1.05 teal;cloth 46 41 .85 linen
cup 19 21 .78 slate;cup 30 35 .88 teal;water 40 47 .67 blue
gate 25 32 1.55 wood;rope 40 21 .78 linen;bell 43 38 .82 brass
bowl 18 39 .79 clay;bowl 42 37 1.24 teal;scoop 29 21 .76 brass
"""),
    # The Rook Post at Blue Hour.
    folio("""
cloth 31 36 1.45 ivory;feather 21 27 .93 slate;seed 39 35 .49 brass;tile 47 45 .48 blue
rope 33 29 1.21 linen;letter 16 38 .73 ivory;letter 47 35 .72 blue;feather 37 48 .64 slate
gate 30 34 1.25 wood;flag 18 25 .69 green;flag 36 20 .69 blue;flag 46 36 .56 red
frame 29 33 1.43 wood;bell 34 24 .78 brass;feather 20 44 .74 slate
pipe 29 29 1.40 slate;cup 16 44 .65 teal;bottle 45 42 .78 blue;leaf 33 37 .54 green
letter 28 32 1.37 linen;water 32 46 1.10 teal;stamp 44 28 .79 blue
"""),
    # The Stair Beneath the Glacier.
    folio("""
rope 28 31 1.55 red;pin 45 24 .72 wood;ruler 45 44 .64 slate
frame 29 31 1.49 slate;bowl 31 37 1.08 teal;star 21 19 .62 ivory
map 27 32 1.39 blue;tile 43 28 .81 teal;bell 20 41 .55 brass
pipe 19 26 .89 slate;pipe 43 26 .90 teal;water 31 42 1.15 blue;rope 45 45 .57 red
sled 19 39 1.04 red;sled 44 40 1.00 blue;weight 20 36 .51 slate;bag 45 38 .42 linen
tile 35 25 1.30 teal;water 26 43 .97 blue;rope 44 35 .66 red
"""),
    # The Tailor of Falling Stars.
    folio("""
coat 31 33 1.62 blue;fish 24 37 .54 brass;fish 38 29 .52 brass
clock 29 30 1.49 slate;star 45 22 .71 ivory;pin 39 37 .57 brass
coat 23 34 1.38 red;coin 42 25 .72 brass;seed 47 40 .43 ivory;seed 38 45 .38 ivory
slate 27 26 1.12 blue;star 18 22 .61 ivory;star 40 37 .48 brass;water 32 47 1.13 teal
cloth 21 25 1.12 linen;pipe 36 33 .92 slate;bowl 44 45 .86 violet
coat 30 32 1.55 green;coin 31 32 .39 brass;coin 31 41 .43 brass;water 48 46 .56 blue
"""),
    # The Pantry of Long Winters.
    folio("""
slate 28 30 1.46 wood;bowl 15 40 .52 teal;bowl 32 42 .56 ivory;bowl 48 39 .64 clay
lamp 21 36 1.18 brass;rope 39 24 .95 linen;rope 49 42 .49 linen
bowl 18 36 .85 brass;bowl 33 28 .77 blue;bowl 47 38 .79 red;scoop 38 46 .5 wood
gate 30 32 1.40 wood;basket 19 26 .70 clay;stamp 38 33 .75 brass;basket 48 44 .58 linen
jar 20 32 1.29 clay;cup 36 36 .75 teal;cup 48 43 .58 ivory
boat 21 28 1.00 wood;sled 42 42 1.04 red;water 21 47 .82 blue
"""),
    # The Observatory of Two Dawns.
    folio("""
lens 28 31 1.6 blue;ruler 32 39 .83 brass;star 46 19 .54 ivory
frame 18 31 .78 wood;shutter 33 29 1.11 slate;frame 47 31 .78 brass
bottle 20 35 1.17 blue;bottle 43 31 1.33 teal;pin 31 43 .56 brass
scales 30 28 1.60 brass;lens 17 39 .64 blue;weight 46 40 .60 slate
cloth 32 35 1.54 linen;rope 24 29 .88 slate;rope 40 32 1.00 blue
frame 27 29 1.42 brass;lens 29 27 .88 blue;water 39 46 .98 teal;tile 49 31 .43 brass
"""),
    # The Beacon Beyond the Map.
    folio("""
map 29 32 1.70 linen;pin 17 34 .50 slate;pin 33 30 .54 brass;pin 47 28 .46 slate
lamp 14 34 .85 brass;lens 29 30 .84 blue;lens 45 27 .84 teal
ruler 30 38 1.38 wood;boot 20 32 .7 slate;boot 43 24 .89 red
jar 20 33 1.21 blue;bowl 43 38 1.04 teal;water 38 48 .66 blue
scroll 24 33 1.32 linen;bottle 40 37 .79 teal;lamp 48 24 .69 brass
clock 28 31 1.48 blue;rope 43 38 .85 red;pin 45 22 .52 ivory
"""),
    # The Gallery of Small Replies.
    folio("""
shutter 24 30 1.23 wood;scroll 38 39 .93 linen;lamp 48 22 .65 ivory
spool 22 32 1.16 wood;rope 40 31 1.01 red;rope 47 44 .62 red
bell 21 28 .96 brass;bell 43 28 .83 slate;bowl 32 44 .97 ivory
book 24 31 1.32 linen;cloth 42 39 1.02 blue;pin 45 24 .46 brass
pipe 32 21 1.08 slate;cup 18 42 .82 teal;cup 46 42 .82 blue
scroll 31 29 1.3 linen;water 30 44 .99 blue;bowl 44 34 .85 ivory;star 18 26 .49 brass
"""),
]


EAST = {"glass": GLASS, "snow": SNOW}
