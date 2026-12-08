#!/usr/bin/python3
"""Synthesise the Firefly layout's sounds on the home note measured by key.py, with the
instruments of the show's score: a fiddle, a fingerpicked steel-string guitar, a slide on a
resonator guitar, an upright bass, a string section held low, and a plucked zheng for the
eastern half of that 'verse. Everything is kept low and warm: nothing is pitched above A4 and
the mix is rolled off above 3.5 kHz.

Usage: /usr/bin/python3 tools/audio/build.py
Writes WAV masters, music-only stems (<cue>.music.wav) and cues.json to tools/audio/out/, and MP3s
to mods/serenity-status/sounds/. Everything is synthesised here; nothing is sampled, and no cue
quotes the programme's theme or its score.

Harmony: key.py measured the main title's notes as B flat major's, standing on C (the bass is on C
and its fifth), 2.8 cents sharp, with both thirds of C in it: E flat a little more than E. That is
a folk tune on C with a flat seventh and a blue third, which is also how it is usually written
out (chords of C, B flat, F, G minor and E flat). So here home is a C major chord, the cadence is
B flat to C, and E flat is the note that leans: the slide and the fiddle come up through it to E,
and the `blocked` cue stops on it. Those voicings are a choice, not a second measurement.
"""
import json
import os
import shutil
import subprocess
import wave

import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_WAV = os.path.join(HERE, "out")
OUT_MP3 = os.path.join(ROOT, "mods", "serenity-status", "sounds")
SR = 44100
rng = np.random.default_rng(2517)

with open(os.path.join(HERE, "key.json")) as f:
    KEY = json.load(f)
TONIC_PC = KEY["tonic_pc"]
CENTS = KEY["cents"]


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12 + CENTS / 1200)


def deg(semitones, octave):
    """MIDI note `semitones` above the tonic, in the octave numbered like the tonic's (D2 = deg(0, 2))."""
    return 12 * (octave + 1) + TONIC_PC + semitones


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def fade(x, a=0.003, r=0.02):
    n_a, n_r = int(a * SR), int(r * SR)
    y = x.copy()
    if n_a:
        y[:n_a] *= np.linspace(0, 1, n_a)
    if n_r:
        y[-n_r:] *= np.linspace(1, 0, n_r)
    return y


def lowpass(x, fc, order=2):
    sos = signal.butter(order, fc, btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def bandpass(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def phase_of(freq):
    """Running phase for a frequency that moves (slides, scoops, vibrato)."""
    return 2 * np.pi * np.cumsum(freq) / SR


# ---- the instruments ------------------------------------------------------------------------

def body(f):
    """A fiddle's box: what it does to a partial at f Hz (the air and wood resonances, the bridge
    hill, and the top falling away)."""
    g = (0.9 + 1.0 * np.exp(-((f - 285) / 70) ** 2) + 0.9 * np.exp(-((f - 470) / 100) ** 2)
         + 0.5 * np.exp(-((f - 1050) / 320) ** 2) + 0.5 * np.exp(-((f - 2500) / 600) ** 2))
    return g / (1 + (f / 3200) ** 2)


def fiddle(midi, dur, vel=0.5, start=None, vibrato=16.0, bite=0.05):
    """A fiddle, bowed: the bow takes `bite` seconds to catch, the finger slides into the note from
    `start` (a MIDI note; default a quarter-tone under) and the vibrato comes once it has settled."""
    f0 = hz(midi)
    t = t_axis(dur)
    gap = (midi - 0.5 if start is None else start) - midi
    wave_ = vibrato * np.clip((t - 0.20) / 0.25, 0, 1) * np.sin(2 * np.pi * 5.4 * t)
    cents = 100 * gap * np.exp(-t / 0.045) + wave_
    ph = phase_of(f0 * 2 ** (cents / 1200))
    y = np.zeros_like(t)
    for h in range(1, 40):
        if f0 * h > 4200:
            break
        y += np.sin(h * ph + 0.7 * h) * body(f0 * h) / h
    y /= np.max(np.abs(y)) + 1e-9
    rosin = bandpass(rng.uniform(-1, 1, len(t)), 700, 2200) * (0.025 + 0.04 * np.exp(-t / 0.05))
    env = (1 - np.exp(-t / bite)) * (0.88 + 0.12 * np.sin(2 * np.pi * 5.4 * t + 1.0) * np.clip((t - 0.2) / 0.25, 0, 1))
    return fade(vel * env * (y + rosin), 0.012, min(0.14, dur / 3))


def guitar(midi, dur, vel=0.6, mute=False):
    """One string of a steel-string acoustic, picked with a finger near the sound hole. `mute`
    rests the palm on it: a thump with the note in it, gone at once."""
    f0 = hz(midi)
    t = t_axis(dur)
    y = np.zeros_like(t)
    for h in range(1, 30):
        if f0 * h > 3600:
            break
        stretch = 1 + 0.00004 * h * h
        ring = (0.045 if mute else 1.5) / (1 + 0.22 * h)
        y += np.sin(2 * np.pi * h * f0 * stretch * t + 0.9 * h) * abs(np.sin(np.pi * h * 0.21)) / h * np.exp(-t / ring)
    y /= np.max(np.abs(y)) + 1e-9
    y += 0.25 * bandpass(y, 90, 230)                            # the box under the strings
    finger = bandpass(rng.uniform(-1, 1, len(t)), 300, 1200) * np.exp(-t / 0.005) * (0.35 if mute else 0.14)
    return fade(vel * (1 - np.exp(-t / 0.002)) * (y + finger), 0.001, min(0.20, dur / 3))


def slide(midi, dur, vel=0.5, start=None, glide=0.11):
    """A bottleneck on a resonator guitar: the note is picked under the pitch and drawn up to it,
    the cone gives it its nasal ring, and the hand shakes it once it is there."""
    f0 = hz(midi)
    t = t_axis(dur)
    gap = (midi - 2 if start is None else start) - midi
    shake = 22 * np.clip((t - glide - 0.10) / 0.25, 0, 1) * np.sin(2 * np.pi * 4.6 * t)
    cents = 100 * gap * (1 - step_up(t / glide)) + shake
    ph = phase_of(f0 * 2 ** (cents / 1200))
    y = np.zeros_like(t)
    for h in range(1, 30):
        f = f0 * h
        if f > 3400:
            break
        cone = 0.8 + 1.1 * np.exp(-((f - 1000) / 420) ** 2) + 0.4 * np.exp(-((f - 2000) / 450) ** 2)
        y += np.sin(h * ph + 0.5 * h) * abs(np.sin(np.pi * h * 0.13)) / h ** 0.9 * cone * np.exp(-t * (0.55 + 0.07 * h))
    y /= np.max(np.abs(y)) + 1e-9
    pick = bandpass(rng.uniform(-1, 1, len(t)), 500, 1600) * np.exp(-t / 0.006) * 0.14
    return fade(vel * (1 - np.exp(-t / 0.003)) * (y + pick), 0.002, min(0.25, dur / 3))


def step_up(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def bass(midi, dur, vel=0.8, slide_in=90.0):
    """Upright bass, plucked: the finger slides up into the note, the body rings long and round.
    The fundamental alone vanishes on small speakers, so the second and third harmonics carry it."""
    f0 = hz(midi)
    t = t_axis(dur)
    ph = phase_of(f0 * 2 ** (-slide_in * np.exp(-t / 0.030) / 1200))
    tau = 1.25
    box = (0.7 * np.sin(ph)
           + 0.8 * np.sin(2 * ph) * np.exp(-t / (tau * 0.8))
           + 0.32 * np.sin(3 * ph) * np.exp(-t / (tau * 0.45))
           + 0.10 * np.sin(4 * ph) * np.exp(-t / (tau * 0.25))) * np.exp(-t / tau)
    thump = lowpass(rng.uniform(-1, 1, len(t)), 240) * np.exp(-t / 0.014) * 0.35
    return fade(vel * (0.62 * box + thump), 0.005, min(0.08, dur / 4))


def strings(midi, dur, vel=0.3):
    """The section, held under everything: three desks a few cents apart, bows changing slowly."""
    f0 = hz(midi)
    t = t_axis(dur)
    y = np.zeros_like(t)
    for detune in (-6.0, 0.0, 5.0):
        fd = f0 * 2 ** (detune / 1200)
        for h in range(1, 12):
            if fd * h > 1800:
                break
            y += np.sin(2 * np.pi * h * fd * t + detune + h) * body(fd * h) / h ** 1.4
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    return fade(vel * env * y / (np.max(np.abs(y)) + 1e-9), 0.06, min(0.3, dur / 3))


def zheng(midi, dur, vel=0.5, bend=70.0):
    """A zheng's string, plucked near the bridge with a nail and pressed behind it: the note
    dips, comes up `bend` cents and settles, bright for an instant and then thin and clear."""
    f0 = hz(midi)
    t = t_axis(dur)
    cents = bend * np.exp(-((t - 0.10) / 0.05) ** 2) - 0.6 * bend * np.exp(-t / 0.02)
    ph = phase_of(f0 * 2 ** (cents / 1200))
    y = np.zeros_like(t)
    for h in range(1, 24):
        if f0 * h > 3000:
            break
        y += np.sin(h * ph + 0.3 * h) * abs(np.sin(np.pi * h * 0.09)) / h * np.exp(-t * (1.3 + 0.32 * h))
    y /= np.max(np.abs(y)) + 1e-9
    nail = bandpass(rng.uniform(-1, 1, len(t)), 700, 2000) * np.exp(-t / 0.004) * 0.10
    return fade(vel * (1 - np.exp(-t / 0.0015)) * (y + nail), 0.001, min(0.20, dur / 3))


# ---- mixing ------------------------------------------------------------------------------

class Mix:
    """A cue being put together, on two buses: music (every pitched note, through play(), which
    also notes down what was played so verify.py can hold the stem to it) and effects."""

    def __init__(self, dur, root):
        self.x = np.zeros(int(dur * SR))
        self.fx = np.zeros(int(dur * SR))
        self.notes = set()
        self.root = root

    def _add(self, bus, at, y, gain):
        i = int(at * SR)
        y = y[: max(0, len(bus) - i)]
        bus[i:i + len(y)] += gain * y

    def effect(self, at, y, gain=1.0):
        self._add(self.fx, at, y, gain)
        return self

    def play(self, at, voice, midi, dur, *args, gain=1.0, **kw):
        self.notes.add(int(midi))
        self._add(self.x, at, voice(midi, dur, *args, **kw), gain)
        return self

    def chord(self, at, voice, notes, dur, *args, spread=0.012, gain=1.0, **kw):
        for k, n in enumerate(notes):                          # strummed, low string first
            self.play(at + spread * k, voice, n, dur, *args, gain=gain, **kw)
        return self


def reverb(x, rt60, wet):
    """A wooden room: decaying noise, 20 ms before the first reflection."""
    n = int(rt60 * SR)
    t = np.arange(n) / SR
    ir = lowpass(np.random.default_rng(12).standard_normal(n), 3200) * 10 ** (-3 * t / rt60)
    ir /= np.sqrt(np.sum(ir ** 2))
    pre = int(0.020 * SR)
    tail = signal.fftconvolve(x, ir)[: len(x)]
    tail = np.concatenate([np.zeros(pre), tail])[: len(x)]
    return x + wet * tail


def master(m, peak_db, rt60=1.0, wet=0.20, drive=1.2, tail=0.3, top=3500):
    """The finished cue, and the same chain run on the music bus alone (for verify.py)."""
    def chain(x):
        x = lowpass(x, top, order=3)
        x = reverb(x, rt60, wet)
        x = x / (np.max(np.abs(x)) + 1e-9)
        x = np.tanh(drive * x) / np.tanh(drive)
        x = fade(x, 0.003, tail)
        return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    return chain(m.x + m.fx), chain(m.x), m


# ---- the cues ----------------------------------------------------------------------------
# Degrees are semitones above the home note: 0 root, 3 the blue third, 4 the third, 7 fifth,
# 8 flat sixth, 10 flat seventh. deg(0, 3) is the C below middle C.

HOME = [deg(0, 3), deg(7, 3), deg(12, 3), deg(16, 3)]          # C G C E
FLAT7 = [deg(10, 2), deg(5, 3), deg(10, 3), deg(14, 3)]        # B flat F B flat D


def cue_startup():
    """She lifts: the guitar picks out home over a held fifth, the fiddle walks up it, leans on the
    flat seventh's chord and comes back down to sit on C."""
    m = Mix(4.7, root=0)
    m.play(0.00, strings, deg(0, 2), 4.6, 0.20)
    m.play(0.00, strings, deg(7, 2), 4.6, 0.16)
    m.play(0.12, bass, deg(0, 2), 1.9, 0.6)
    for k, n in enumerate(HOME):                               # one string at a time
        m.play(0.14 + 0.24 * k, guitar, n, 1.7, 0.5)
    m.play(0.92, fiddle, deg(12, 3), 0.42, 0.30)
    m.play(1.32, fiddle, deg(16, 3), 0.24, 0.30, start=deg(15, 3))
    m.play(1.54, fiddle, deg(19, 3), 0.62, 0.34)
    m.play(2.14, bass, deg(10, 2), 0.80, 0.6)                  # up an octave, clear of the held C
    m.chord(2.14, guitar, FLAT7, 0.82, 0.45, spread=0.022)
    m.play(2.16, fiddle, deg(17, 3), 0.46, 0.32)
    m.play(2.60, fiddle, deg(14, 3), 0.46, 0.30)
    m.play(3.04, bass, deg(0, 2), 1.6, 0.65)
    m.chord(3.04, guitar, HOME, 1.6, 0.5, spread=0.022)
    m.play(3.06, fiddle, deg(12, 3), 1.55, 0.36, start=deg(14, 3))
    m.play(3.10, fiddle, deg(7, 3), 1.50, 0.22)                # the open string under it
    return master(m, -4.0, rt60=1.5, wet=0.22, tail=0.9)


def cue_start():
    """An agent gets to work: two picked notes, home and up to the fifth."""
    m = Mix(0.78, root=0)
    m.play(0.02, guitar, deg(0, 3), 0.70, 0.7)
    m.play(0.22, guitar, deg(7, 3), 0.54, 0.6)
    return master(m, -7.0, rt60=0.6, wet=0.14, tail=0.25)


def cue_stop():
    """Work done while you watched: the fifth, and the bass and the guitar step down to home."""
    m = Mix(1.0, root=0)
    m.play(0.02, guitar, deg(7, 3), 0.40, 0.6)
    m.play(0.24, bass, deg(0, 2), 0.74, 0.7)
    m.play(0.24, guitar, deg(0, 3), 0.74, 0.65)
    return master(m, -7.0, rt60=0.7, wet=0.16, tail=0.3)


def cue_done():
    """Finished while you were away: the flat seventh strummed, then home, left to ring; the
    fiddle climbs A, B flat, C and stays, the open G under it."""
    m = Mix(2.1, root=0)
    m.play(0.00, bass, deg(10, 1), 0.30, 0.55)
    m.chord(0.00, guitar, FLAT7, 0.34, 0.50, spread=0.018)
    m.play(0.02, fiddle, deg(10, 3), 0.28, 0.28)
    m.play(0.30, bass, deg(0, 2), 1.7, 0.6)
    m.chord(0.30, guitar, HOME, 1.75, 0.55, spread=0.018)
    m.play(0.32, fiddle, deg(9, 3), 0.20, 0.30)
    m.play(0.50, fiddle, deg(10, 3), 0.20, 0.30)
    m.play(0.68, fiddle, deg(12, 3), 1.36, 0.38, start=deg(10, 3))
    m.play(0.74, fiddle, deg(7, 3), 1.30, 0.22)
    return master(m, -4.0, rt60=1.3, wet=0.22, tail=0.6)


def cue_blocked():
    """Needs you: the bass sounds the dominant twice under a held fifth, and the fiddle leans on
    the flat sixth above it and stays there. A question nobody answers."""
    m = Mix(1.95, root=7)
    m.play(0.00, strings, deg(7, 2), 1.9, 0.26)
    m.play(0.00, strings, deg(14, 2), 1.9, 0.20)
    for at, vel in ((0.0, 0.7), (0.88, 0.55)):
        m.play(at, bass, deg(7, 1), 1.95 - at, vel)
    m.play(0.30, fiddle, deg(15, 3), 1.55, 0.30, start=deg(14, 3), vibrato=24.0, bite=0.09)
    return master(m, -4.0, rt60=1.5, wet=0.26, tail=0.5)


def cue_tab():
    """Another tab: one muted string, on home."""
    m = Mix(0.20, root=0)
    m.play(0.0, guitar, deg(0, 3), 0.17, 0.6, mute=True)
    return master(m, -16.0, rt60=0.22, wet=0.08, tail=0.05)


def cue_space():
    """Another space: two muted strings, fifth then home."""
    m = Mix(0.27, root=0)
    m.play(0.00, guitar, deg(7, 2), 0.11, 0.5, mute=True)
    m.play(0.08, guitar, deg(0, 3), 0.17, 0.6, mute=True)
    return master(m, -15.0, rt60=0.24, wet=0.08, tail=0.05)


def cue_panel():
    """A side panel opens or closes: one muted string on the fifth."""
    m = Mix(0.20, root=7)
    m.play(0.0, guitar, deg(7, 2), 0.17, 0.55, mute=True)
    return master(m, -17.0, rt60=0.22, wet=0.08, tail=0.05)


# ---- arrivals: the same two notes, fifth to home, on a different instrument for each room. They
# play on entering a space that is another room than the one left. None quotes the programme's music.

def arrive_cargo():
    """The cargo bay: the bass walks fifth to home and the guitar lands on it with her."""
    m = Mix(0.95, root=0)
    m.play(0.00, bass, deg(7, 1), 0.26, 0.7)
    m.play(0.24, bass, deg(0, 2), 0.70, 0.8)
    m.chord(0.25, guitar, HOME[:3], 0.68, 0.42, spread=0.016)
    return master(m, -9.0, rt60=0.7, wet=0.16, tail=0.3)


def arrive_bridge():
    """The bridge: the fiddle alone, the open G and up to C."""
    m = Mix(0.95, root=0)
    m.play(0.00, fiddle, deg(7, 3), 0.30, 0.34, bite=0.03)
    m.play(0.27, fiddle, deg(12, 3), 0.66, 0.40, start=deg(10, 3))
    return master(m, -9.0, rt60=0.9, wet=0.20, tail=0.35)


def arrive_engine():
    """The engine room: a slide drawn up from the fifth to home over one low string."""
    m = Mix(0.95, root=0)
    m.play(0.00, guitar, deg(0, 3), 0.90, 0.40)
    m.play(0.04, slide, deg(12, 3), 0.88, 0.50, start=deg(7, 3), glide=0.22)
    return master(m, -9.0, rt60=0.8, wet=0.18, tail=0.35)


def arrive_galley():
    """The galley: the guitar, fingerpicked, fifth, home and the third on top. Supper."""
    m = Mix(0.95, root=0)
    m.play(0.00, guitar, deg(7, 3), 0.90, 0.5)
    m.play(0.15, guitar, deg(12, 3), 0.78, 0.55)
    m.play(0.30, guitar, deg(16, 3), 0.62, 0.45)
    return master(m, -9.0, rt60=0.7, wet=0.16, tail=0.3)


def arrive_shuttle():
    """Inara's shuttle: the zheng, fifth then home, each bent as it sounds, over a breath of strings."""
    m = Mix(0.95, root=0)
    m.play(0.00, strings, deg(0, 3), 0.92, 0.16)
    m.play(0.00, strings, deg(7, 3), 0.92, 0.12)
    m.play(0.02, zheng, deg(7, 3), 0.50, 0.50)
    m.play(0.26, zheng, deg(12, 3), 0.66, 0.55)
    return master(m, -9.0, rt60=0.9, wet=0.22, tail=0.35)


CUES = {
    "arrive-cargo": arrive_cargo,
    "arrive-bridge": arrive_bridge,
    "arrive-engine": arrive_engine,
    "arrive-galley": arrive_galley,
    "arrive-shuttle": arrive_shuttle,
    "startup": cue_startup,
    "start": cue_start,
    "stop": cue_stop,
    "done": cue_done,
    "blocked": cue_blocked,
    "tab": cue_tab,
    "space": cue_space,
    "panel": cue_panel,
}


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def encode(wav, mp3):
    lame = shutil.which("lame")
    if not lame:
        raise SystemExit("lame not found: brew install lame")
    subprocess.run([lame, "--quiet", "-m", "m", "-b", "128", "-q", "2", "--resample", "44.1", wav, mp3], check=True)


def main():
    os.makedirs(OUT_WAV, exist_ok=True)
    os.makedirs(OUT_MP3, exist_ok=True)
    written = {}
    for name, make in CUES.items():
        x, music, m = make()
        wav = os.path.join(OUT_WAV, f"{name}.wav")
        write_wav(wav, x)
        write_wav(os.path.join(OUT_WAV, f"{name}.music.wav"), music)
        encode(wav, os.path.join(OUT_MP3, f"{name}.mp3"))
        # What the cue plays, for verify.py: its notes and the note it stands on.
        written[name] = {"notes": sorted(m.notes), "root_pc": (TONIC_PC + m.root) % 12}
        print(f"{name:15s} {len(x) / SR:5.2f} s  peak {20 * np.log10(np.max(np.abs(x))):6.1f} dBFS  {len(m.notes)} notes")
    with open(os.path.join(OUT_WAV, "cues.json"), "w") as f:
        json.dump(written, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
