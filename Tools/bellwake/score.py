"""Render six original looping chamber arrangements plus the bell cues, to mono Vorbis."""

from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import subprocess, tempfile, sys

from night_music import field_tones

dst = Path(__file__).resolve().parents[2] / "Assets/Resources/Bellwake/Audio"
rate = 22050


def voice(note, duration, kind):
    t = np.arange(round(duration * rate)) / rate
    freq = 440 * 2 ** ((note - 69) / 12)
    if kind == "reed":
        phase = 2 * np.pi * freq * t + 0.09 * np.sin(2 * np.pi * 4.8 * t)
        return (
            (0.82 * np.sin(phase) + 0.15 * np.sin(2 * phase) + 0.09 * np.sin(3 * phase))
            * np.minimum(1, t / 0.08)
            * np.minimum(1, (duration - t) / 0.18)
            * np.exp(-t * 0.38)
        )
    ratios, amps = {
        "bronze": ([1, 2.01, 2.71, 4.13], [0.69, 0.19, 0.15, 0.07]),
        "lute": ([1, 2, 3, 4], [0.7, 0.2, 0.13, 0.06]),
        "bass": ([1, 2, 3], [0.84, 0.12, 0.045]),
    }[kind]
    return (
        sum(
            a
            * np.sin(2 * np.pi * freq * r * t)
            * np.exp(-t * (1 + i * 0.62) * (2.1 if kind == "lute" else 1.35))
            for i, (r, a) in enumerate(zip(ratios, amps))
        )
        * np.minimum(1, t / 0.012)
        * np.minimum(1, (duration - t) / 0.12)
    )


def save(name, data):
    peak = max(abs(data))
    audio = (data / max(0.7, peak) * 26000).astype("int16")
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, rate, audio)
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-i",
                f.name,
                "-c:a",
                "libvorbis",
                "-q:a",
                "3",
                str(dst / (name + ".ogg")),
            ],
            check=True,
        )


# Melodic contours and harmony change with the people inhabiting each place.
sets = [
    ("Bellmarket", 0.49, [62, 67, 65, 60], [7, 9, 12, None, 10, 7, None, 5, 4, None, 2, 0], "lute"),
    ("RootChoir", 0.57, [62, 58, 65, 60], [12, None, 7, 5, None, 3, 7, None, 5, 3, None, 0], "reed"),
    (
        "Reedwater",
        0.64,
        [57, 60, 53, 55],
        [7, None, None, 10, 9, None, 5, None, 2, None, 0, None],
        "reed",
    ),
    ("CinderLens", 0.44, [52, 55, 50, 52], [0, 7, None, 10, 7, 3, None, 5, 7, None, 2, None], "bronze"),
    (
        "StillBelfry",
        0.68,
        [50, 46, 48, 45],
        [12, None, None, 7, None, None, 3, None, 2, 0, None, None],
        "bronze",
    ),
    ("Morning", 0.55, [62, 67, 69, 62], [4, 7, 9, 12, None, 11, 7, 9, None, 4, 2, 0], "reed"),
    ("LowerWorks",.65,[50,55,57,52],[0,None,7,5,None,3,10,None,7,5,None,2],"bronze"),
    ("Waterworks",.56,[62,57,60,55],[5,7,None,10,9,None,5,2,None,3,2,0],"reed"),
    ("Bronzeworks",.47,[48,55,51,53],[0,7,3,None,12,10,None,7,3,None,2,0],"lute"),
    ("Lampworks",.71,[59,62,55,57],[12,None,7,9,None,5,2,None,3,7,None,0],"bronze"),
    ("Saltwake", .53,[59,62,64,57],[7,None,5,3,7,10,None,9,5,None,3,2],"lute"),
    ("RimePost", .72,[65,60,62,58],[12,None,None,7,8,None,5,3,None,5,None,0],"bronze"),
    ("Glasscut", .48,[54,57,52,59],[0,7,None,12,3,10,None,5,7,2,None,3],"reed"),
]
sets.append(("Wrenfall", .48, [62, 69, 67, 64], [12, 10, 7, None, 5, 9, 7, None, 4, 2, None, 0], "reed"))
sets.extend([
    ("QuinceFold",.54,[57,62,60,55],[0,7,None,9,7,5,None,4,2,4,None,7],"lute"),
    ("SaffronKilns",.46,[50,55,53,57],[0,None,3,7,None,10,7,5,3,None,2,0],"bronze"),
    ("VellumWalk",.72,[64,60,57,59],[7,4,None,2,0,None,5,4,None,7,9,4],"reed"),
    ("Cairnwatch",.59,[55,58,62,53],[12,None,7,3,5,None,10,7,5,None,2,0],"reed"),
    ("RainCourt",.64,[60,65,62,67],[4,7,None,9,7,None,5,2,0,None,4,7],"bronze"),
])
sets.extend([
    ("Countertide",.63,[52,57,55,59],[0,None,7,4,9,None,5,7,None,3,2,0],"bronze"),
    ("Chainwater",.50,[55,60,57,62],[7,9,None,7,4,None,2,5,7,None,4,0],"lute"),
    ("SignalCloth",.61,[62,60,65,57],[4,7,5,None,9,7,None,4,2,None,3,0],"reed"),
    ("SaltMud",.58,[55,58,60,53],[0,3,7,None,5,2,None,3,0,None,7,5],"reed"),
    ("SillRain",.67,[55,60,58,65],[7,None,3,5,None,0,3,7,None,5,2,None],"reed"),
    ("ParishInk",.45,[62,57,65,60],[0,7,5,2,None,0,3,None,7,0,None,2],"lute"),
    ("SwallowWater",.40,[57,62,60,64],[0,None,7,3,None,5,2,None,0,7,5,None],"reed"),
    ("PaperLight",.48,[60,65,57,67],[0,4,7,None,2,5,4,0,None,7,5,2],"lute"),
    ("KettleLight",.67,[55,60,57,55],[0,7,0,None,4,4,7,None,7,0,4,None],"lute"),
])
for idx, (name, beat, roots, line, instr) in enumerate(sets):
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    # Preserve the original atmosphere seeds for existing witness-road districts.
    idx = {"Saltwake": 6, "RimePost": 7, "Glasscut": 8}.get(name, idx)
    n = round(48 * beat * rate)
    audio = np.zeros(n)

    def mix(at, sig, amp):
        pos = int(at * beat * rate) % n
        l = min(n - pos, len(sig))
        audio[pos : pos + l] += amp * sig[:l]
        if l < len(sig):
            audio[: len(sig) - l] += amp * sig[l:]

    for bar, base in enumerate(roots):
        for i, interval in enumerate(line):
            if interval is not None:
                sig = voice(base + interval, beat * (1.65 if instr == "reed" else 3.7), instr)
                mix(bar * 12 + i, sig, 0.30)
                mix(bar * 12 + i + 0.48, sig, 0.052)
        for i in (0, 4, 8):
            mix(bar * 12 + i, voice(base - 12, beat * 3.6, "bass"), 0.24)
            mix(bar * 12 + i + 2, voice(base + [7, 12, 5][i // 4], beat * 2.7, "lute"), 0.14)
    noise = np.random.default_rng(904 + idx).normal(0, 1, n)
    air = sosfilt(butter(2, [160, 1250], btype="bandpass", fs=rate, output="sos"), noise)
    audio += air * 0.023 * (0.65 + 0.35 * np.cos(np.arange(n) * 2 * np.pi / n))
    if name in ("Bellmarket", "RootChoir"):
        region = "alder" if name == "RootChoir" else "tide"
        audio += .52 * field_tones(region, n / rate, rate, 561 + idx)
    save(name, audio)
for name, note in [("Leaf", 67), ("Ember", 62), ("Tide", 57), ("Toll", 39)]:
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    save(name, voice(note, 2.6, "bronze"))

# Field calls for the three pilot birds. Frequency envelopes follow the breath
# through each individual syllable; the heron's throat has a noisy second formant.
for i,phrases in enumerate((((0,.13,1020,1330),(.16,.12,1110,1400),(.31,.19,1280,990)),
                            ((0,.36,252,173),(.47,.24,207,151)),
                            ((0,.21,1570,2130),(.27,.30,1970,1360)))):
    name=f"Pilot{i}Call"
    if sys.argv[1:] and name not in sys.argv[1:]:continue
    sound=np.zeros(round(rate*.92));rng=np.random.default_rng(814+i)
    for start,duration,lo,hi in phrases:
        t=np.arange(round(rate*duration))/rate;p=t/duration
        frequency=lo+(hi-lo)*p+.06*lo*np.sin(2*np.pi*p)+lo*.022*np.sin(2*np.pi*32*t)
        phase=2*np.pi*np.cumsum(frequency)/rate
        breath=np.sin(np.pi*p)**.85
        call=np.sin(phase)+(.46 if i==1 else .15)*np.sin(2*phase)+(.28 if i==1 else .06)*np.sin(3*phase)
        if i==1:call=call*(.78+.22*np.sin(2*np.pi*45*t))+.11*sosfilt(butter(2,[390,2100],btype="bandpass",fs=rate,output="sos"),rng.normal(size=len(t)))
        n=round(start*rate);sound[n:n+len(t)]+=.62*breath*call
    save(name,sound)

from field_music import field_score

for name in ("GlassPilots", "AlderFerry"):
    if not sys.argv[1:] or name in sys.argv[1:]:
        save(name, field_score(name, rate, voice))

if not sys.argv[1:] or "SilverBath" in sys.argv[1:]:
    from field_music import silver_bath
    save("SilverBath", silver_bath(rate, voice))

# Leave quiet space between phrases so a listener can compare the next head angle.
for family, notes in (("Rain", (72, 76, 79)), ("Root", (67, 62, 55, 67)), ("Wren", (84, 88, 84, 91))):
    name = family + "WoodCall"
    strikes = ["BeechHigh", "BeechMiddle", "BeechLow"] if family == "Root" else []
    wanted = sys.argv[1:]
    if wanted and name not in wanted and not any(key in wanted for key in strikes):
        continue
    sound = np.zeros(rate * 3)
    for i, note in enumerate(notes):
        duration = {"Rain": .56, "Root": .38, "Wren": .24}[family]
        t = np.arange(round(duration * rate)) / rate
        frequency = 440 * 2 ** ((note - 69) / 12)
        phase = 2 * np.pi * frequency * t
        if family == "Wren":
            phase += 1.9 * np.sin(2 * np.pi * 20 * t)
            pulse = np.sin(np.pi * t / duration) * (.8 * np.sin(phase) + .15 * np.sin(2 * phase))
        elif family == "Root":
            pulse = (np.sin(phase) + .42 * np.sin(2.57 * phase)) * np.exp(-15*t) * np.minimum(1, t/.004)
        else:
            pulse = voice(note, duration, "reed") + .18 * np.sin(phase*3.17) * np.exp(-8*t)
        if i < len(strikes) and (not wanted or strikes[i] in wanted):
            save(strikes[i],pulse)
        at = round((.10 + i * (.27 if family == "Wren" else .41)) * rate)
        sound[at:at+len(t)] += .72 * pulse
    if not wanted or name in wanted:
        save(name, sound)
