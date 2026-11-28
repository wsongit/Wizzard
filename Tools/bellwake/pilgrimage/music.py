"""Original low-polyphony regional scores. Render mono loops with wrap-around reverb."""

import math
from pathlib import Path
import subprocess
import numpy as np

RATE = 24000
DEST = Path(__file__).resolve().parents[3] / "Assets/Resources/Bellwake/Audio"
# scale steps, bass changes, metre and a two-bar call with a complementary answer.
# Negative time values are unnecessary: the pickup is written into the final bar.
SCORES = {
    "PilgrimTide": (
        50,
        [0, 2, 4, 5, 7, 9, 10],
        3,
        92,
        "flute",
        [0, 3, 1, 4, 5, 3, 6, 4, 2, 5, 3, 1, 0, 3, 4, 0],
        [
            (0, 4, 0.7),
            (0.9, 6, 0.38),
            (1.4, 7, 0.92),
            (2.55, 5, 0.44),
            (3.3, 4, 1.23),
            (5, 2, 0.58),
        ],
        [
            (0.35, 7, 1.25),
            (1.95, 9, 0.48),
            (2.5, 8, 0.33),
            (3.15, 4, 1.1),
            (4.6, 3, 0.55),
            (5.4, 1, 0.48),
        ],
    ),
    "PilgrimAlder": (
        48,
        [0, 2, 3, 5, 7, 9, 10],
        4,
        87,
        "wood",
        [0, 4, 3, 0, 5, 1, 3, 4, 2, 6, 1, 3, 5, 2, 4, 0],
        [
            (0.5, 2, 0.6),
            (1.35, 4, 0.45),
            (2, 5, 0.95),
            (3.5, 3, 0.42),
            (4.25, 4, 0.42),
            (5, 1, 1.2),
            (7, 0, 0.5),
        ],
        [
            (0, 6, 0.9),
            (1.5, 7, 0.5),
            (2.25, 5, 0.8),
            (3.35, 2, 0.4),
            (4.5, 4, 0.9),
            (6, 3, 0.55),
            (7, 1, 0.6),
        ],
    ),
    "PilgrimGlass": (
        47,
        [0, 2, 3, 6, 7, 9, 10],
        5,
        103,
        "glass",
        [0, 1, 3, 2, 5, 4, 1, 0, 3, 6, 1, 4, 2, 5, 4, 0],
        [
            (0, 4, 0.8),
            (1.5, 3, 0.42),
            (2.25, 6, 0.73),
            (4, 7, 0.67),
            (5.5, 4, 1.1),
            (7.5, 1, 0.6),
            (9, 2, 0.55),
        ],
        [
            (0.5, 7, 0.98),
            (2.25, 8, 0.6),
            (3.25, 6, 0.49),
            (4.3, 2, 0.56),
            (5, 3, 1.4),
            (7.4, 1, 0.46),
            (8.5, 0, 1),
        ],
    ),
    "PilgrimStars": (
        53,
        [0, 2, 4, 6, 7, 9, 11],
        3,
        74,
        "bell",
        [0, 2, 5, 3, 1, 4, 6, 4, 5, 2, 4, 1, 3, 6, 4, 0],
        [(0.35, 7, 1.12), (1.85, 4, 0.66), (3, 3, 1.38), (5.05, 6, 0.72)],
        [
            (0, 9, 1.23),
            (1.65, 8, 0.66),
            (2.7, 4, 0.61),
            (3.65, 6, 1.02),
            (5.35, 2, 0.52),
        ],
    ),
}


def wave(note, seconds, timbre):
    t = np.arange(max(1, round(seconds * RATE)), dtype=float) / RATE
    f = 440 * 2 ** ((note - 69) / 12)
    phase = 2 * math.pi * f * t
    if timbre == "flute":
        p = phase + 0.085 * np.sin(2 * math.pi * 4.9 * t)
        signal = np.sin(p) + 0.13 * np.sin(2 * p) + 0.07 * np.sin(3 * p)
        envelope = (1 - np.exp(-t * 12)) * np.exp(-t * 0.5)
    elif timbre == "bow":
        p = phase + 0.055 * np.sin(2 * math.pi * 3.1 * t)
        signal = np.sin(p) + 0.28 * np.sin(2 * p) + 0.11 * np.sin(3 * p)
        envelope = (1 - np.exp(-t * 4)) * np.exp(-t * 0.55)
    elif timbre == "drum":
        signal = np.sin(phase + 7 * (1 - np.exp(-22 * t)))
        envelope = np.exp(-t * 14)
    elif timbre == "wood":
        signal = np.sin(phase) + 0.28 * np.sin(2.62 * phase) * np.exp(-4 * t)
        envelope = np.exp(-3.5 * t)
    elif timbre in ("glass", "bell"):
        inharmonic = 2.42 if timbre == "glass" else 2.69
        signal = (
            np.sin(phase)
            + 0.33 * np.sin(phase * inharmonic) * np.exp(-2 * t)
            + 0.10 * np.sin(phase * 4.1)
        )
        envelope = np.exp(-t * (2.5 if timbre == "glass" else 1.8))
    else:
        signal = (
            np.sin(phase)
            + 0.38 * np.sin(2 * phase) * np.exp(-3 * t)
            + 0.2 * np.sin(3 * phase) * np.exp(-5 * t)
        )
        envelope = np.exp(-t * 2.1)
    return (
        signal
        * envelope
        * np.minimum(1, t / 0.008)
        * np.minimum(1, (seconds - t) / min(seconds * 0.28, 0.17))
    )


def generate(name, score):
    root, scale, meter, bpm, lead, chords, first, answer = score
    beat = 60 / bpm
    bars = 48
    audio = np.zeros(round(bars * meter * beat * RATE))

    def pitch(degree):
        return root + 12 * (degree // 7) + scale[degree % 7]

    def play(bar, offset, degree, length, voice, gain):
        signal = wave(pitch(degree), length * beat, voice) * gain
        first_sample = round((bar * meter + offset) * beat * RATE) % len(audio)
        take = min(len(signal), len(audio) - first_sample)
        audio[first_sample : first_sample + take] += signal[:take]
        if take < len(signal):
            audio[: len(signal) - take] += signal[take:]

    for bar in range(bars):
        cycle = bar // 16
        phrase = bar % 16
        chord = chords[phrase]
        play(bar, 0, chord - 7, meter * 0.91, "bow", 0.20)
        for j, offset in enumerate(
            [0, 0.66 * meter, 0.83 * meter]
            if lead == "flute"
            else [0.20, 0.46 * meter, 0.72 * meter]
        ):
            play(
                bar,
                offset,
                chord + [0, 4, 2][j],
                1.12,
                "lute" if lead != "wood" else "wood",
                0.13 if j else 0.17,
            )
        if cycle != 1 and lead not in ("bell",):
            play(bar, 0, -14, 0.52, "drum", 0.08)
            if phrase % 2 == 1:
                play(bar, meter - 0.5, -10, 0.34, "drum", 0.06)
        if phrase % 2 == 0 and (cycle != 1 or phrase in (2, 6, 10, 14)):
            melody = first if phrase in (0, 6, 10, 12) else answer
            shift = 0 if phrase in (0, 2, 8, 14) else 2 if phrase < 8 else -2
            for offset, degree, length in melody:
                play(bar, offset, degree + 7 + shift, length, lead, 0.31)
                if cycle == 2 and phrase % 4 == 2:
                    play(bar, offset + 0.17, degree + shift, length * 1.1, "bow", 0.12)
        if cycle == 1 and phrase % 2 == 1:
            play(
                bar,
                0.5,
                chord + 9,
                meter * 0.64,
                "flute" if lead == "bell" else "bell",
                0.14,
            )
    dry = audio.copy()
    for offset, gain in [(0.139, 0.12), (0.286, 0.075), (0.397, 0.048), (0.619, 0.027)]:
        audio += gain * np.roll(dry, round(offset * RATE))
    audio *= 0.81 / np.max(np.abs(audio))
    payload = np.asarray(audio * 32767, dtype="<i2").tobytes()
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
            "1",
            str(DEST / (name + ".ogg")),
        ],
        input=payload,
        check=True,
    )
    print(name, round(len(audio) / RATE, 1), "seconds")


if __name__ == "__main__":
    for key, config in SCORES.items():
        generate(key, config)
