"""Synthesize the bakery and lamplighter's room as two mono, circular ambiences.

Run with the same NumPy/SciPy/FFmpeg toolchain as gloam_sounds.py. Each room
has a continuous noise bed, locally placed events and short wall reflections.
"""

import numpy as np

from gloam_sounds import RATE, clock, grain, taper, write


def air(rng, t, low, high):
    """Shape a *periodic* random signal, so the room tone runs through the join."""
    freq = np.fft.rfftfreq(len(t), d=1 / RATE)
    freq[0] = 1
    curve = ((1 + (low / freq) ** 6) * (1 + (freq / high) ** 8)) ** -0.5
    curve[0] = 0
    bed = np.fft.irfft(np.fft.rfft(rng.normal(size=len(t))) * curve, n=len(t))
    return bed / np.std(bed)


def breaths(rng, t, rates):
    """Slow air movement. Each sine completes a whole number of cycles."""
    angle = 2 * np.pi * t / (len(t) / RATE)
    weights = rng.uniform(0.35, 1.0, len(rates))
    phases = rng.uniform(0, 2 * np.pi, len(rates))
    return sum(
        w * np.sin(n * angle + phi) for n, w, phi in zip(rates, weights, phases)
    ) / sum(weights)


def place(room, at, sound):
    start = round(at * RATE)
    room[start : start + len(sound)] += sound


def hit(rng, duration, bands, modes, attack=0.0015):
    """A contact excites a little noise and the odd resonances of its material."""
    t = clock(duration)
    sound = np.zeros_like(t)
    for level, low, high, decay in bands:
        sound += level * grain(rng, t, low, high) * np.exp(-t / decay)
    for level, hz, decay in modes:
        sound += level * np.sin(2 * np.pi * hz * t) * np.exp(-t / decay)
    return sound * taper(t, duration, attack, min(0.025, duration / 4))


def close_room(signal, walls):
    mixed = signal.copy()
    for delay, strength in walls:
        mixed += strength * np.roll(signal, round(delay * RATE))
    # Cut a natural crossing in a stationary passage. The surrounding bed keeps
    # playing at full energy, including the samples either side of the loop.
    segment = signal[: round(0.12 * RATE)]
    index = np.argmin(
        np.abs(mixed[: len(segment)]) + 2 * np.abs(np.diff(mixed[: len(segment) + 1]))
    )
    return np.roll(mixed, -index)


def oven_room():
    rng = np.random.default_rng(19841)
    t = clock(12.80)
    # The air underneath the ash, a slow breath in the stone throat, and a
    # thinner layer along the grain of a nearly spent log.
    sound = 0.066 * air(rng, t, 54, 237) * (1 + 0.34 * breaths(rng, t, (2, 4, 7)))
    sound += 0.025 * air(rng, t, 185, 730) * (1 + 0.55 * breaths(rng, t, (3, 6, 13)))
    sound += 0.009 * air(rng, t, 520, 1770) * (1 + 0.52 * breaths(rng, t, (1, 9, 24)))

    # Tiny clusters breathe out of the embers with space between them. A coal
    # shifting at the front of the oven has a much more hollow and woody reply.
    for center, count in ((0.8, 7), (3.1, 11), (5.9, 5), (7.3, 8), (10.6, 14)):
        for _ in range(count):
            when = center + rng.uniform(-0.37, 0.37)
            crackle = hit(
                rng,
                0.065,
                ((0.65, 580, 2650, rng.uniform(0.004, 0.013)),),
                ((0.18, rng.uniform(510, 920), 0.013),),
            )
            place(sound, when, rng.uniform(0.12, 0.46) * crackle)
    for when, energy, pitch in (
        (2.25, 0.53, 1.0),
        (2.34, 0.19, 1.10),
        (8.84, 0.46, 0.87),
    ):
        tick = hit(
            rng,
            0.225,
            ((0.56, 380, 1880, 0.014),),
            (
                (0.31, 158 * pitch, 0.048),
                (0.19, 482 * pitch, 0.024),
                (0.11, 843 * pitch, 0.013),
            ),
        )
        place(sound, when, energy * tick)
    return close_room(sound, ((0.009, 0.13), (0.025, 0.075), (0.041, 0.04))), 0.51


def lamp_room():
    rng = np.random.default_rng(86272)
    t = clock(11.84)
    # The closed sash softens the fen outside. Close to the ear the wick passes
    # little pulses of air and oil; its flutter has no fixed pitch.
    sound = 0.026 * air(rng, t, 106, 385) * (1 + 0.18 * breaths(rng, t, (2, 4, 9)))
    sound += 0.024 * air(rng, t, 420, 1380) * (1 + 0.38 * breaths(rng, t, (1, 6, 11)))
    wick = air(rng, t, 870, 2450)
    sound += 0.010 * wick * (1 + 0.52 * breaths(rng, t, (5, 18, 38, 59)))
    for onset, count in ((0.59, 3), (3.62, 4), (7.74, 5), (10.18, 3)):
        for j in range(count):
            length = rng.uniform(0.037, 0.071)
            u = clock(length)
            hiss = grain(rng, u, 570, 2160)
            flutter = 0.64 + 0.36 * np.cos(2 * np.pi * rng.uniform(28, 53) * u)
            place(
                sound,
                onset + j * 0.073,
                0.23 * hiss * flutter * np.sin(np.pi * u / length) ** 2,
            )

    # Two drops take the same trip down a pane before reaching the wood sill.
    # The muted metal catch picks up just one of them; its split partials fade
    # at different rates, with the low copper tone outliving the thin glass.
    for when, power, ring in (
        (1.42, 0.28, 1.03),
        (1.78, 0.14, 1.13),
        (4.81, 0.23, 0.94),
        (6.22, 0.38, 1.02),
        (6.44, 0.16, 1.07),
        (9.05, 0.24, 0.89),
        (10.91, 0.17, 1.04),
    ):
        drop = hit(
            rng,
            0.19,
            ((0.49, 670, 2300, 0.009),),
            (
                (0.47, 419 * ring, 0.022),
                (0.19, 775 * ring, 0.041),
                (0.085, 1434 * ring, 0.017),
            ),
            attack=0.0022,
        )
        place(sound, when, power * drop)
    glass = hit(
        rng,
        0.77,
        ((0.12, 570, 1350, 0.021),),
        ((0.30, 504, 0.14), (0.12, 781, 0.19), (0.07, 1192, 0.105)),
        attack=0.012,
    )
    place(sound, 6.23, 0.27 * glass)
    return close_room(sound, ((0.013, 0.105), (0.031, 0.05))), 0.42


if __name__ == "__main__":
    write("OvenRoom", oven_room)
    write("LampRoom", lamp_room)
