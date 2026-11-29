"""Paint Bellwake's 2:1 night skies. Pass sky names to regenerate a selection."""

import json
import sys
from pathlib import Path

from PIL import Image
from pilgrimage.art.nightfall import (
    HEIGHT,
    WIDTH,
    courtyard_panorama,
    district,
    panorama,
    star_chart,
)

SKIES = Path(__file__).resolve().parents[2] / "Assets/Resources/Bellwake/Skies"

# Courtyards and interiors seen through a window keep a fixed moon and stars.
COURTYARDS = {
    "CinderLens": "kiln",
    "StillBelfry": "valley",
    "LowerWorks": "marsh",
    "Waterworks": "coast",
    "Bronzeworks": "kiln",
    "Lampworks": "valley",
    "Glasscut": "snow",
    "Countertide": "coast",
    "SignalCloth": "marsh",
    "ParishInk": "wood",
}


def paint(selected):
    biomes = json.loads((SKIES.parent / "OutdoorSkies.json").read_text())
    for biome, names in biomes.items():
        for name in names:
            if not selected or name in selected:
                scene = panorama(name, district(name, biome))
                scene.save(SKIES / (name + ".jpg"), quality=91)

    courtyards = COURTYARDS.keys() & selected if selected else COURTYARDS.keys()
    if courtyards or not selected or "HillStars" in selected:
        chart = star_chart()
        if not selected or "HillStars" in selected:
            chart.save(SKIES / "HillStars.png", optimize=True)
        stars = chart.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        for name in sorted(courtyards):
            scene = courtyard_panorama(name, COURTYARDS[name], stars)
            scene.save(SKIES / (name + ".jpg"), quality=91)


if __name__ == "__main__":
    SKIES.mkdir(exist_ok=True)
    paint(set(sys.argv[1:]))
