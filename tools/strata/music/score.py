"""The score language. A song is sections of bars over a scale; everything is written in scale
degrees, so a theme can be recast in another mode, which is how the main theme follows the ages.

melody "1:1.5 5:.5 4 3 | r:2 1':2"   degree[' octave up , octave down][:beats]; default 1 beat; r rest
chords "1 7 6 4"                      one per bar, triads on that degree; "4/5" splits the bar
arp    "1 2 3 4 3 2 4 3"              chord tones spread evenly over the bar (4 = octave)
drums  {"kick": "x...o..."}           a bar split evenly: x loud, o soft
"""

MODES = {"ionian": (0, 2, 4, 5, 7, 9, 11), "dorian": (0, 2, 3, 5, 7, 9, 10), "phrygian": (0, 1, 3, 5, 7, 8, 10),
         "lydian": (0, 2, 4, 6, 7, 9, 11), "mixolydian": (0, 2, 4, 5, 7, 9, 10), "aeolian": (0, 2, 3, 5, 7, 8, 10)}
NAMES = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
PPQ = 24


class Song:
    def __init__(self, name, title, bpm, key, mode, sections, beats=4, loop=0, volume=80, reverb=45, player="BGM"):
        self.name, self.title, self.bpm, self.beats = name, title, bpm, beats
        self.root = 60 + NAMES[key] - (12 if NAMES[key] > 6 else 0)
        self.scale = MODES[mode]
        self.loop, self.volume, self.reverb, self.player = loop, volume, reverb, player  # loop: bar or None
        self.notes = []   # (track name, program, pan, start beat, beats, midi key, velocity)
        self.checks = []  # (bar, beat, midi, chord pitch classes): melody notes on strong beats
        self.bars = 0
        for s in sections:
            self._section(**s)

    def pitch(self, degree, octave=0):
        d = degree - 1
        return self.root + self.scale[d % 7] + 12 * (d // 7 + octave)

    def _parse(self, text):
        t = 0.0
        for tok in text.replace("|", " ").split():
            tok, _, d = tok.partition(":")
            d = float(d) if d else 1.0
            if tok != "r":
                yield t, d, int(tok.rstrip("',")), tok.count("'") - tok.count(",")
            t += d
        self._len = t

    def _section(self, chords, melody=None, lead="flute", counter=None, second="strings", arp=None, arp_on="pluck",
                 bass="1:%(b)s", drums=None, pad="pad", fill=None, lead_oct=0, counter_oct=0, arp_oct=0,
                 lead_vel=104, arp_vel=74, pad_vel=58, counter_vel=70, bass_vel=88):
        B, at = self.beats, self.bars * self.beats
        bars = chords.split()
        tones = []
        for i, c in enumerate(bars):
            parts = c.split("/")
            for j, p in enumerate(parts):
                tones.append((at + (i + j / len(parts)) * B, B / len(parts), int(p)))

        def chord_at(beat):
            return next(c for s, d, c in reversed(tones) if s <= beat + 1e-6)

        def line(text, inst, octv, vel, pan, check):
            for t, d, deg, o in self._parse(text):
                key = self.pitch(deg, o + octv)
                accent = 8 if t % B == 0 else 0
                self.notes.append((inst + ("" if check else "2"), inst, pan, at + t, d, key, vel + accent))
                if check and d >= 1 and t % 1 == 0:
                    c = chord_at(at + t)
                    self.checks.append((self.bars + int(t // B) + 1, t % B + 1, key,
                                        {self.pitch(c + k) % 12 for k in (0, 2, 4, 6)}))
            assert abs(self._len - len(bars) * B) < 1e-6, \
                f"{self.name}: a line of {self._len} beats over {len(bars) * B} ({text[:40]})"

        if melody:
            line(melody, lead, lead_oct, lead_vel, 64, True)
        if counter:
            line(counter, second, counter_oct, counter_vel, 44, False)
        for i, (s, d, c) in enumerate(tones):
            if pad:  # two voices, root position folded into one octave, close to the last chord
                ks = sorted(48 + (self.pitch(c + k) % 12) + (12 if (self.pitch(c + k) % 12) < 5 else 0) for k in (2, 4))
                for v, k in enumerate(ks):
                    self.notes.append((f"{pad}_{v}", pad, 40 + 48 * v, s, d, k, pad_vel))
            low = self.pitch(c)
            while low > 47:
                low -= 12
            if bass:
                n = 0.0
                for tok in (bass % dict(b=d)).split():
                    p, _, bd = tok.partition(":")
                    bd = float(bd) if bd else 1.0
                    if n >= d - 1e-6:
                        break
                    if p != "r":
                        k = low + {"1": 0, "5": 7, "8": 12, "3": self.pitch(c + 2) - self.pitch(c)}[p]
                        self.notes.append(("bass", "bass", 64, s + n, min(bd, d - n), k, bass_vel + (8 if n == 0 else 0)))
                    n += bd
            if arp:
                pat = arp.split()
                k = round(len(pat) * d / B)
                for n in range(k):
                    if pat[n] == "r":
                        continue
                    deg = {1: c, 2: c + 2, 3: c + 4, 4: c + 7, 5: c + 9, 6: c + 1}[int(pat[n])]
                    key = self.pitch(deg, arp_oct)
                    while key > 76 + 12 * max(0, arp_oct):
                        key -= 12
                    step = B / len(pat)
                    self.notes.append(("arp", arp_on, 84, s + n * step, step * 1.6 if arp_on in ("pluck", "kalimba", "bell")
                                       else step * .8, key, arp_vel + (14 if n % (len(pat) // 2 or 1) == 0 else 0)))
        for name, pat in (drums or {}).items():
            for i in range(len(bars)):
                p = fill[name] if fill and i == len(bars) - 1 and name in fill else pat
                for n, ch in enumerate(p):
                    if ch in "xo":
                        self.notes.append(("drums", "drums:" + name, 64, at + (i + n / len(p)) * B, .25, None,
                                           112 if ch == "x" else 70))
        self.bars += len(bars)

    @property
    def seconds(self):
        return self.bars * self.beats * 60 / self.bpm

    def problems(self):
        """Melody notes on a beat, held a beat or more, that clash with their chord."""
        out = []
        for n, (bar, beat, key, chord) in enumerate(self.checks):
            after = self.checks[n + 1][2] if n + 1 < len(self.checks) else key
            if 0 < abs(after - key) <= 2 and beat != 1:
                continue  # a passing note or suspension that resolves by step
            if beat in (1, 1 + self.beats // 2) and key % 12 not in chord \
                    and any((key - c) % 12 in (1, 6) or (c - key) % 12 == 1 for c in chord):
                out.append(f"{self.name} bar {bar} beat {beat:g}: {key} against {sorted(chord)}")
        return out


# ---------------------------------------------------------------------------- midi
def _var(n):
    out = [n & 0x7F]
    while n > 0x7F:
        n >>= 7
        out.insert(0, (n & 0x7F) | 0x80)
    return bytes(out)


def _track(events):
    data, last = b"", 0
    for t, _, raw in sorted(events, key=lambda e: (e[0], e[1])):
        data += _var(t - last) + raw
        last = t
    data += b"\x00\xff\x2f\x00"
    return b"MTrk" + len(data).to_bytes(4, "big") + data


def midi(song, programs, drum_program, drum_keys):
    end = round(song.bars * song.beats * PPQ)
    head = [(0, 0, b"\xff\x51\x03" + round(60e6 / song.bpm).to_bytes(3, "big")),
            (0, 0, b"\xff\x58\x04" + bytes((song.beats, 2, 24, 8)))]
    if song.loop is not None:
        head += [(round(song.loop * song.beats * PPQ), 1, b"\xff\x06\x01["), (end, 1, b"\xff\x06\x01]")]
    tracks = {}
    for tr, inst, pan, s, d, key, vel in song.notes:
        tracks.setdefault(tr, []).append((inst, pan, s, d, key, vel))
    prog = {v[0]: k for k, v in programs.items()}
    dkey = {v: k for k, v in drum_keys.items()}
    out = [_track(head)]
    assert len(tracks) <= 10, f"{song.name}: {len(tracks)} tracks"
    for ch, (tr, notes) in enumerate(tracks.items()):
        ev = []
        p = drum_program if tr == "drums" else prog[notes[0][0]]
        ev += [(0, 0, bytes((0xC0 | ch, p))), (0, 0, bytes((0xB0 | ch, 7, 127))), (0, 0, bytes((0xB0 | ch, 10, notes[0][1])))]
        for inst, pan, s, d, key, vel in notes:
            k = dkey[inst.split(":")[1]] if tr == "drums" else key
            a = round(s * PPQ)
            b = min(end, max(a + 1, round((s + d) * PPQ) - (0 if tr == "drums" else 1)))
            ev += [(a, 2, bytes((0x90 | ch, k, min(127, vel)))), (b, 1, bytes((0x80 | ch, k, 0)))]
        if song.loop is None:
            ev.append((end, 3, bytes((0xB0 | ch, 7, 127))))
        out.append(_track(ev))
    return b"MThd" + (6).to_bytes(4, "big") + (1).to_bytes(2, "big") + len(out).to_bytes(2, "big") \
        + PPQ.to_bytes(2, "big") + b"".join(out)
