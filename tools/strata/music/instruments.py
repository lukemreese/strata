"""Every instrument Strata's music uses, synthesised from nothing: 8-bit mono wavs at the GBA
mixer's 13379 Hz. A looped one holds a whole number of cycles, so the loop is seamless."""

import math
import random
import struct

RATE = 13379
C4 = 261.6256


def _norm(x, peak=0.92):
    m = max(abs(v) for v in x) or 1
    return [v / m * peak for v in x]


def _loop(cycles, partials, detune=0.0, breath=0.0, seed=1):
    """A steady tone at about C4: `cycles` periods, partials [(ratio, level)]. Detune adds a second
    voice that is a whole number of cycles off, so it beats but still loops."""
    n = round(cycles * RATE / C4)
    rng = random.Random(seed)
    out = [0.0] * n
    for r, a in partials:
        for k, g in ((round(cycles * r), 1.0), (round(cycles * r) + (1 if detune else 0), detune)):
            if g:
                ph = rng.random() * 2 * math.pi
                w = 2 * math.pi * k / n
                for i in range(n):
                    out[i] += a * g * math.sin(w * i + ph)
    if breath:  # looped noise: random partials between 1 and 4 kHz
        for _ in range(60):
            k = rng.randrange(int(1000 * n / RATE), int(4000 * n / RATE))
            ph = rng.random() * 2 * math.pi
            for i in range(n):
                out[i] += breath * math.sin(2 * math.pi * k * i / n + ph) / 8
    return _norm(out, 0.8), n


def _decay(sec, partials, noise=0.0, noise_decay=60.0, seed=2, bend=0.0):
    """A struck or plucked tone at C4: partials [(ratio, level, decay per second)]."""
    n = int(sec * RATE)
    rng = random.Random(seed)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        p = t + (bend * (1 - math.exp(-30 * t)) / 30 if bend else 0)
        v = sum(a * math.exp(-d * t) * math.sin(2 * math.pi * C4 * r * p) for r, a, d in partials)
        if noise:
            lp += 0.5 * (rng.uniform(-1, 1) - lp)
            v += noise * lp * math.exp(-noise_decay * t)
        out.append(v * min(1.0, i / 12) * min(1.0, (n - i) / 300))
    return _norm(out)


def _drum(sec, f0, f1, sweep, decay, noise, noise_decay, colour=0.5, seed=3):
    n = int(sec * RATE)
    rng = random.Random(seed)
    ph = lp = 0.0
    out = []
    for i in range(n):
        t = i / RATE
        ph += 2 * math.pi * (f1 + (f0 - f1) * math.exp(-sweep * t)) / RATE
        lp += colour * (rng.uniform(-1, 1) - lp)
        out.append((math.sin(ph) * math.exp(-decay * t) + noise * lp * math.exp(-noise_decay * t))
                   * min(1.0, (n - i) / 200))
    return _norm(out)


def _shaker():
    n = int(0.09 * RATE)
    rng = random.Random(5)
    last = 0.0
    out = []
    for i in range(n):
        w = rng.uniform(-1, 1)
        out.append((w - last) * min(1, i / 120) * math.exp(-38 * max(0, i - 120) / RATE))
        last = w
    return _norm(out, 0.6)


# name: (samples, loop start or None). Built on demand.
def build():
    pad, _ = _loop(105, [(1, 1), (2, .45), (3, .28), (4, .12), (5, .06)], detune=.8, seed=11)
    strings, _ = _loop(79, [(k, 1 / k ** 1.05) for k in range(1, 13)], detune=.7, seed=12)
    flute, _ = _loop(53, [(1, 1), (2, .28), (3, .10), (4, .03)], breath=.10, seed=13)
    horn, _ = _loop(47, [(1, 1), (2, .8), (3, .5), (4, .28), (5, .14), (6, .07)], seed=14)
    bass, _ = _loop(24, [(1, 1), (2, .55), (3, .22), (4, .10)], seed=15)
    return {
        "pad": (pad, 0), "strings": (strings, 0), "flute": (flute, 0), "horn": (horn, 0), "bass": (bass, 0),
        "pluck": (_decay(1.0, [(1, 1, 4.5), (2, .5, 6.5), (3, .33, 9), (4, .12, 11), (5, .16, 14), (7, .05, 20)],
                         noise=.25, noise_decay=140), None),
        "kalimba": (_decay(.8, [(1, 1, 5), (2.0, .08, 8), (5.4, .30, 22), (8.9, .10, 40)], noise=.18,
                           noise_decay=200, seed=6), None),
        "bell": (_decay(1.7, [(1, 1, 2.2), (2.0, .55, 3), (2.76, .35, 4.5), (5.4, .22, 7), (3.0, .2, 4)]), None),
        "kick": (_drum(.45, 130, 42, 26, 8, .15, 90, seed=21), None),
        "tom": (_drum(.42, 190, 95, 16, 9, .22, 60, seed=22), None),
        "tomhi": (_drum(.32, 290, 150, 18, 12, .25, 70, seed=23), None),
        "frame": (_drum(.22, 330, 210, 30, 24, 1.2, 34, colour=.7, seed=24), None),
        "clave": (_drum(.10, 1480, 1450, 10, 55, .1, 200, seed=25), None),
        "shaker": (_shaker(), None),
        "swell": ([v * math.sin(math.pi * i / (1.5 * RATE)) ** 2 for i, v in
                   enumerate(_drum(1.5, 40, 40, 1, .1, 6, .1, colour=.35, seed=26))], None),
    }


def wav_bytes(samples, loop):
    data = bytes(max(0, min(255, round(v * 127) + 128)) for v in samples)
    # A looped wav needs a smpl chunk (root key C4, one loop to the end).
    pad = b"\x80" if len(data) % 2 else b""
    chunks = b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, RATE, RATE, 1, 8)
    chunks += b"data" + struct.pack("<I", len(data)) + data + pad
    smpl = struct.pack("<9I", 0, 0, 1000000000 // RATE, 60, 0, 0, 0, 0 if loop is None else 1, 0)
    if loop is not None:
        smpl += struct.pack("<6I", 0, 0, loop, len(data) - 1, 0, 0)
    chunks += b"smpl" + struct.pack("<I", len(smpl)) + smpl
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


# MIDI program -> (instrument, attack, decay, sustain, release) for the voice group.
PROGRAMS = {
    0: ("pad", 14, 0, 255, 244), 1: ("strings", 26, 0, 255, 236), 2: ("flute", 60, 0, 255, 215),
    3: ("horn", 70, 0, 255, 220), 4: ("bass", 255, 246, 90, 190), 5: ("pluck", 255, 0, 255, 226),
    6: ("kalimba", 255, 0, 255, 230), 7: ("bell", 255, 0, 255, 240),
    # The GBA's own tone generators: soft square arpeggios and a round low wave.
    8: ("square1", 0, 2, 4, 2), 9: ("square2", 0, 3, 2, 3),
}
DRUM_PROGRAM = 10
DRUMS = {36: "kick", 38: "frame", 37: "clave", 42: "shaker", 45: "tom", 47: "tomhi", 49: "swell"}
