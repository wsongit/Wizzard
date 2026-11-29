"""Render the four night-road scores. All voices and field tones are synthesized here."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt

DEST = Path(__file__).resolve().parents[2] / "Assets/Resources/Bellwake/Audio"
RATE = 22050

# The unhurried phrases have rests between them. Each road has its own tuning,
# instrument, and weather. Times are seconds from the head of the loop.
ROADS = {
    "NightTide": (
        51,
        1947,
        "tide",
        "harp",
        [
            (1.2, 50, 2.2),
            (3.9, 57, 2.9),
            (7.0, 60, 2.7),
            (17.8, 53, 3.0),
            (21.4, 60, 2.6),
            (22.5, 62, 3.0),
            (36.1, 48, 2.8),
            (38.8, 55, 2.1),
            (42.5, 50, 3.7),
        ],
    ),
    "NightAlder": (
        57,
        1948,
        "alder",
        "wood",
        [
            (2.1, 53, 2.3),
            (3.6, 60, 1.8),
            (5.4, 65, 2.8),
            (20.2, 55, 2.4),
            (23.3, 62, 3.1),
            (39.5, 51, 2.6),
            (41.4, 58, 2.2),
            (44.9, 53, 3.2),
        ],
    ),
    "NightEmber": (
        49,
        1949,
        "ember",
        "glass",
        [
            (1.9, 52, 2.5),
            (4.7, 59, 3.0),
            (9.1, 62, 2.3),
            (17.4, 55, 1.9),
            (18.8, 59, 3.0),
            (23.6, 64, 2.4),
            (35.2, 50, 3.0),
            (38.7, 57, 2.7),
            (42.4, 52, 3.3),
        ],
    ),
    "NightSnow": (
        54,
        1950,
        "snow",
        "felt",
        [
            (1.6, 57, 3.0),
            (5.3, 64, 2.8),
            (10.3, 67, 2.0),
            (22.5, 62, 2.6),
            (25.4, 66, 2.4),
            (38.1, 55, 3.2),
            (42.8, 62, 2.3),
            (46.3, 57, 3.7),
        ],
    ),
}


def seconds(duration, rate):
    return np.arange(round(duration * rate)) / rate


def lay(mix, at, rate, samples, gain):
    start = round(at * rate)
    n = min(len(samples), len(mix) - start)
    if n > 0:
        mix[start : start + n] += samples[:n] * gain


def brushed_air(t, rate, rng, band):
    noise = sosfilt(
        butter(2, band, btype="bandpass", fs=rate, output="sos"),
        rng.normal(size=len(t)),
    )
    return np.sin(np.pi * t / (t[-1] + 1 / rate)) ** 2 * noise


def insect(t, rng):
    phase = rng.uniform(0, 2 * np.pi)
    base = rng.uniform(2470, 2920)
    wing = (0.5 + 0.5 * np.sin(2 * np.pi * 42 * t + phase)) ** 3
    return (
        np.sin(2 * np.pi * (base * t + 16 * t * t))
        * wing
        * np.sin(np.pi * t / t[-1]) ** 2
    )


def owl(t, rate, pitch):
    # A soft falling breath. No keyed rhythm or interval from the pilot puzzles.
    phase = (
        2
        * np.pi
        * np.cumsum(pitch * (1 + 0.10 * np.exp(-7 * t) - 0.06 * t / t[-1]))
        / rate
    )
    return np.sin(np.pi * t / t[-1]) ** 2 * (np.sin(phase) + 0.11 * np.sin(2 * phase))


def field_tones(region, duration, rate, seed):
    rng = np.random.default_rng(seed)
    mix = np.zeros(round(duration * rate))
    bands = {
        "alder": (560, 1460),
        "tide": (190, 1040),
        "ember": (250, 930),
        "snow": (165, 720),
    }
    drift = 0.3
    while drift + 4 < duration:
        t = seconds(rng.uniform(2.8, 5.2), rate)
        lay(mix, drift, rate, brushed_air(t, rate, rng, bands[region]), 0.081)
        drift += rng.uniform(6, 9)
    if region in ("alder", "tide"):
        for at in (2.7, 12.3, 24.9, 40.6):
            for _ in range(rng.integers(2, 5)):
                lay(
                    mix,
                    at,
                    rate,
                    insect(seconds(rng.uniform(0.11, 0.20), rate), rng),
                    0.050,
                )
                at += rng.uniform(0.25, 0.37)
    if region == "alder":
        for at, pitch, length in (
            (16.6, 348, 0.66),
            (17.53, 313, 0.85),
            (48.1, 330, 0.72),
        ):
            call = owl(seconds(length, rate), rate, pitch)
            lay(mix, at, rate, call, 0.113)
            lay(mix, at + 0.28, rate, call, 0.014)
    if region == "ember":
        for at in (7.8, 14.7, 26.4, 42.6):
            t = seconds(0.18, rate)
            ember = brushed_air(t, rate, rng, (400, 2400)) * np.exp(-t * 24)
            lay(mix, at, rate, ember, 0.31)
    return mix


def struck(t, note, length, timbre):
    p = 2 * np.pi * 440 * 2 ** ((note - 69) / 12) * t
    third = {"wood": 3.58, "glass": 2.66, "harp": 3.01, "felt": 2.0}[timbre]
    part = (
        np.sin(p)
        + 0.25 * np.exp(-t * 2) * np.sin(2 * p)
        + 0.14 * np.exp(-t * 3) * np.sin(third * p)
    )
    return (
        part
        * np.minimum(1, t / 0.016)
        * np.exp(-t * 1.7)
        * np.minimum(1, (length - t) / 0.19)
    )


def render(name, spec):
    length, seed, region, timbre, notes = spec
    mix = field_tones(region, length, RATE, seed)
    for at, note, span in notes:
        sound = struck(seconds(span, RATE), note, span, timbre)
        for delay, gain in ((0, 0.38), (0.169, 0.054), (0.401, 0.034)):
            lay(mix, at + delay, RATE, sound, gain)
    pcm = np.rint(32767 * mix).clip(-32768, 32767).astype("<i2")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "s16le",
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-c:a",
            "libvorbis",
            "-q:a",
            "0",
            str(DEST / (name + ".ogg")),
        ],
        input=pcm.tobytes(),
        check=True,
    )


if __name__ == "__main__":
    for song, arrangement in ROADS.items():
        render(song, arrangement)
