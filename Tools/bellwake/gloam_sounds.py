"""Render the Gloam Watch's worn handbell and heavy paper leaf at 24 kHz."""

import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

RATE = 24000
DEST = Path(__file__).resolve().parents[2] / "Assets/Resources/Bellwake/Audio"


def clock(duration):
    return np.arange(round(duration * RATE)) / RATE


def taper(t, length, attack, release):
    """A smooth attack and release with zero slope at either end."""
    rise = np.sin(np.pi / 2 * np.clip(t / attack, 0, 1)) ** 2
    fall = np.sin(np.pi / 2 * np.clip((length - t) / release, 0, 1)) ** 2
    return rise * fall


def grain(rng, t, low, high):
    filters = butter(2, (low, high), fs=RATE, btype="bandpass", output="sos")
    return sosfilt(filters, rng.normal(0, 1, len(t)))


def chime():
    t = clock(1.94)
    ring = np.zeros_like(t)
    rng = np.random.default_rng(727)
    # Two strokes of the same bell, followed by a dying clapper rebound. The
    # non-harmonic shell modes drift against the hum. There is no note sequence.
    modes = (
        (186.8, 0.39, 0.48),
        (375.7, 0.62, 0.40),
        (451.9, 0.27, 0.37),
        (746.1, 0.21, 0.27),
        (999.7, 0.17, 0.20),
        (1372.0, 0.10, 0.13),
        (1968.6, 0.055, 0.067),
    )
    for onset, energy, color in (
        (0.038, 0.84, 0.70),
        (0.495, 0.65, 1.05),
        (0.675, 0.19, 0.39),
    ):
        i = round(onset * RATE)
        u = t[: len(t) - i]
        stroke = np.zeros_like(u)
        for j, (hz, strength, decay) in enumerate(modes):
            # Small frequency splitting gives the copper a living, uneven tail.
            overtone = np.sin(2 * np.pi * hz * u + 0.08 * j)
            overtone += 0.17 * np.sin(2 * np.pi * (hz + 1.5 + j * 0.37) * u + 0.18 * j)
            stroke += strength * color ** (j / 5) * np.exp(-u / decay) * overtone
        knock = grain(rng, u, 580, 3300) * np.exp(-u / 0.009)
        ring[i:] += (
            energy * taper(u, t[-1] - onset, 0.005, 0.18) * (stroke + 0.19 * knock)
        )
    echo = ring.copy()
    for delay, level in ((0.033, 0.065), (0.081, 0.035)):
        n = round(delay * RATE)
        ring[n:] += level * echo[:-n]
    return ring * taper(t, 1.902, 0.009, 0.245), 0.63


def paper():
    t = clock(0.418)
    wave = np.zeros_like(t)
    rng = np.random.default_rng(2902)
    # Thumb picks up fibres, the leaf bows over, then the thick edge rolls flat.
    for onset, duration, level, low, high in (
        (0.022, 0.105, 0.19, 1050, 4200),
        (0.076, 0.219, 0.48, 440, 3400),
        (0.224, 0.124, 0.32, 760, 5200),
    ):
        m = clock(duration)
        puff = grain(rng, m, low, high)
        # Ribs across the grain break up the broadband sound of the page.
        ridges = np.interp(m, np.linspace(0, m[-1], 18), rng.uniform(0.43, 1, 18))
        envelope = np.sin(np.pi * m / duration) ** 1.6
        start = round(onset * RATE)
        wave[start : start + len(m)] += level * puff * ridges * envelope
    for onset, strength, low, high in (
        (0.046, 0.09, 1230, 4400),
        (0.061, 0.06, 1230, 3500),
        (0.112, 0.07, 990, 4900),
        (0.204, 0.042, 1230, 3500),
        (0.278, 0.08, 1110, 4100),
        (0.320, 0.055, 1100, 3500),
    ):
        m = clock(0.024)
        tick = (
            grain(rng, m, low, high)
            * np.exp(-m / 0.005)
            * taper(m, 0.024, 0.002, 0.005)
        )
        i = round(onset * RATE)
        wave[i : i + len(m)] += strength * tick
    m = clock(0.074)
    # Damped low bend, broadband impact, and a final light brush.
    slap = 0.28 * np.sin(2 * np.pi * (198 * m - 610 * m * m)) + 0.31 * grain(
        rng, m, 250, 1200
    )
    slap *= np.exp(-m / 0.013) * taper(m, 0.074, 0.004, 0.016)
    i = round(0.324 * RATE)
    wave[i : i + len(m)] += slap
    return wave * taper(t, 0.393, 0.012, 0.025), 0.50


def write(name, sound):
    shape, peak = sound()
    pcm = np.int16(np.rint(shape * (32767 * peak / np.max(np.abs(shape)))))
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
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
            "-map_metadata",
            "-1",
            "-c:a",
            "libvorbis",
            "-q:a",
            "3",
            "-flags:a",
            "+bitexact",
            "-fflags",
            "+bitexact",
            str(DEST / (name + ".ogg")),
        ],
        input=pcm.astype("<i2").tobytes(),
        check=True,
    )


if __name__ == "__main__":
    write("GloamChime", chime)
    write("GloamPaper", paper)
