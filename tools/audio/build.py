#!/usr/bin/python3
"""Synthesise the Firefly layout's sounds on the home note measured by key.py, with the
instruments of the show's score played the way an outlaw would: a steel-string guitar picked hard
by the bridge, a slide on a resonator guitar with some dirt in it, a fiddle scraped on its low
string, an upright bass plucked and bowed, a boot heel and a pistol's hammer. A zheng and a low
string section stand for the eastern half of that 'verse.

Usage: /usr/bin/python3 tools/audio/build.py
Writes WAV masters, music-only stems (<cue>.music.wav) and cues.json to tools/audio/out/, and MP3s
to mods/serenity-status/sounds/. Everything is synthesised here; nothing is sampled, and no cue
quotes the programme's theme or its score.

Harmony: key.py measured the main title's notes as B flat major's, standing on C (the bass is on C
and its fifth), 2.8 cents sharp, with both thirds of C in it: E flat a little more than E. So the
cues take the minor side of it. Home is a bare fifth on C with no third in it, E flat and B flat
colour it, phrases fall to home or are bent up into it from B flat, and G flat (the flat fifth) is
the note that leans: `blocked` stops on it. Those voicings are a choice, not a second measurement.

Mostly it is low and mean. A few cues are light on purpose (LIGHT below): the galley's arrival,
and the treats, which the Director plays now and then in place of `start` and `stop`. Only those
may use the major third or go above A4; `done` earns one high harmonic at its end. The mix is
rolled off above 3.5 kHz throughout.

Dirt goes on one voice at a time (grit), never on the mix: distortion across a chord makes sum and
difference tones, which are notes nobody played and verify.py would say so.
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

def step_up(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def grit(y, amount):
    """One voice played hard enough to break up, with the new top that makes taken off again
    (the dirt is wanted in the middle, not as fizz). Per voice only: see the note at the top."""
    y = y / (np.max(np.abs(y)) + 1e-9)
    if not amount:
        return y
    return lowpass(np.tanh(amount * y) / np.tanh(amount), 3000, order=4)


def body(f):
    """A fiddle's box: what it does to a partial at f Hz (the air and wood resonances, the bridge
    hill, and the top falling away)."""
    g = (0.9 + 1.0 * np.exp(-((f - 285) / 70) ** 2) + 0.9 * np.exp(-((f - 470) / 100) ** 2)
         + 0.5 * np.exp(-((f - 1050) / 320) ** 2) + 0.5 * np.exp(-((f - 2500) / 600) ** 2))
    return g / (1 + (f / 3200) ** 2)


def fiddle(midi, dur, vel=0.5, start=None, vibrato=16.0, bite=0.05, scratch=1.0, shake=0.0, glide=0.045):
    """A fiddle, bowed: the bow takes `bite` seconds to catch, the finger slides into the note from
    `start` (a MIDI note; default a quarter-tone under) over about `glide` seconds, and the vibrato
    comes once it has settled. `scratch` is how much bow hair you hear; `shake` (0 to 1) is a
    tremolo bow, the same note sawed at fast."""
    f0 = hz(midi)
    t = t_axis(dur)
    gap = (midi - 0.5 if start is None else start) - midi
    wave_ = vibrato * np.clip((t - 0.20) / 0.25, 0, 1) * np.sin(2 * np.pi * 5.4 * t)
    cents = 100 * gap * np.exp(-t / glide) + wave_
    ph = phase_of(f0 * 2 ** (cents / 1200))
    y = np.zeros_like(t)
    for h in range(1, 40):
        if f0 * h > 4200:
            break
        y += np.sin(h * ph + 0.7 * h) * body(f0 * h) / h
    y = grit(y, 0.9 * (scratch - 1))
    rosin = bandpass(rng.uniform(-1, 1, len(t)), 700, 2200) * (0.025 + 0.04 * np.exp(-t / 0.05)) * scratch
    env = (1 - np.exp(-t / bite)) * (0.88 + 0.12 * np.sin(2 * np.pi * 5.4 * t + 1.0) * np.clip((t - 0.2) / 0.25, 0, 1))
    env = env * (1 - shake * (0.5 + 0.5 * np.cos(2 * np.pi * 11.5 * t)) ** 2)
    return fade(vel * env * (y + rosin), 0.012, min(0.14, dur / 3))


def guitar(midi, dur, vel=0.6, mute=False, pos=0.21, dirt=0.0, scoop=0.0, bend=0.09, ring=1.5):
    """One string of a steel-string acoustic. `pos` is where along the string it is picked: 0.21 is
    a finger near the sound hole, 0.12 a pick back by the bridge, which is the twang. `mute` rests
    the palm on it: a thump with the note in it, gone at once. `scoop` starts the note that many
    semitones flat and bends it up in `bend` seconds. `dirt` is grit."""
    f0 = hz(midi)
    t = t_axis(dur)
    ph = phase_of(f0 * 2 ** (-scoop * (1 - step_up(t / bend)) / 12))
    y = np.zeros_like(t)
    for h in range(1, 60):
        if f0 * h > 3600:
            break
        stretch = 1 + 0.00004 * h * h
        decay = (0.045 if mute else ring) / (1 + 0.22 * h)
        y += np.sin(h * stretch * ph + 0.9 * h) * abs(np.sin(np.pi * h * pos)) / h * np.exp(-t / decay)
    y = grit(y, dirt)
    y += 0.25 * bandpass(y, 90, 230)                            # the box under the strings
    hard = 1 + 4 * (0.21 - pos)                                 # a pick, not a fingertip
    finger = bandpass(rng.uniform(-1, 1, len(t)), 300, 1200 * hard) * np.exp(-t / 0.005) * (0.35 if mute else 0.14) * hard
    return fade(vel * (1 - np.exp(-t / 0.002)) * (y + finger), 0.001, min(0.20, dur / 3))


def harmonic(midi, dur, vel=0.3):
    """A harmonic touched off a steel string: nearly a pure tone, with the pick in front of it."""
    f0 = hz(midi)
    t = t_axis(dur)
    y = (np.sin(2 * np.pi * f0 * t) + 0.12 * np.sin(2 * np.pi * 2 * f0 * t + 0.4) * np.exp(-t / 0.12)) * np.exp(-t / 0.55)
    pick = bandpass(rng.uniform(-1, 1, len(t)), 900, 2400) * np.exp(-t / 0.003) * 0.10
    return fade(vel * (1 - np.exp(-t / 0.002)) * (y + pick), 0.001, min(0.25, dur / 3))


def slide(midi, dur, vel=0.5, start=None, glide=0.11, dirt=0.0):
    """A bottleneck on a resonator guitar: the note is picked off the pitch (`start`, default a
    tone under) and drawn to it, the cone gives it its nasal ring, and the hand shakes it once it
    is there."""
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
    y = grit(y, dirt)
    pick = bandpass(rng.uniform(-1, 1, len(t)), 500, 1600) * np.exp(-t / 0.006) * 0.14
    return fade(vel * (1 - np.exp(-t / 0.003)) * (y + pick), 0.002, min(0.25, dur / 3))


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


def bowed_bass(midi, dur, vel=0.6, bite=0.07, dirt=1.6):
    """The same bass under the bow, leaned on: a growl, the hair catching and letting go."""
    f0 = hz(midi)
    t = t_axis(dur)
    ph = phase_of(f0 * 2 ** ((-14 * np.exp(-t / 0.05) + 4 * np.sin(2 * np.pi * 0.9 * t)) / 1200))
    y = np.zeros_like(t)
    for h in range(1, 30):
        f = f0 * h
        if f > 1500:
            break
        box = 1 + 0.5 * np.exp(-((f - 110) / 50) ** 2) + 0.4 * np.exp(-((f - 230) / 80) ** 2)
        y += np.sin(h * ph + 0.4 * h) * box / h ** 1.15
    y = grit(y, dirt)
    rasp = bandpass(rng.uniform(-1, 1, len(t)), 180, 900) * (0.5 + 0.5 * np.sin(ph)) * 0.10
    env = (1 - np.exp(-t / bite)) * (0.86 + 0.14 * np.sin(2 * np.pi * 3.3 * t))
    return fade(vel * env * (y + rasp), 0.01, min(0.25, dur / 3))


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


def whistle(midi, dur, vel=0.3, start=None):
    """Somebody whistling while they work: nearly a pure tone, slid into, breath around it."""
    f0 = hz(midi)
    t = t_axis(dur)
    gap = (midi - 1 if start is None else start) - midi
    cents = 100 * gap * np.exp(-t / 0.035) + 14 * np.clip((t - 0.15) / 0.2, 0, 1) * np.sin(2 * np.pi * 5.8 * t)
    ph = phase_of(f0 * 2 ** (cents / 1200))
    y = np.sin(ph) + 0.05 * np.sin(2 * ph) + 0.015 * np.sin(3 * ph)
    breath = bandpass(rng.uniform(-1, 1, len(t)), f0 * 0.8, f0 * 1.25) * 0.10
    return fade(vel * (1 - np.exp(-t / 0.03)) * (y + breath), 0.01, min(0.10, dur / 3))


# ---- things with no note in them (they go on the effects bus) -------------------------------

def stomp(vel=0.7):
    """A boot heel on deck plate."""
    t = t_axis(0.24)
    thud = np.sin(phase_of(52 + 70 * np.exp(-t / 0.018))) * np.exp(-t / 0.055)
    plate = lowpass(rng.uniform(-1, 1, len(t)), 420) * np.exp(-t / 0.030) * 0.9
    heel = bandpass(rng.uniform(-1, 1, len(t)), 700, 2200) * np.exp(-t / 0.005) * 0.30
    return fade(vel * (thud + plate + heel), 0.0005, 0.05)


def hammer(vel=0.6):
    """A pistol's hammer thumbed back: the half cock, then the sear."""
    t = t_axis(0.22)
    y = np.zeros_like(t)
    for at, level, ringing in ((0.0, 0.6, (1730.0, 2410.0)), (0.085, 1.0, (1310.0, 2050.0, 2890.0))):
        i = int(at * SR)
        tt = t[: len(t) - i]
        snap = bandpass(rng.uniform(-1, 1, len(tt)), 1200, 3200) * np.exp(-tt / 0.0025)
        steel = sum(np.sin(2 * np.pi * f * tt + k) for k, f in enumerate(ringing)) / len(ringing) * np.exp(-tt / 0.014)
        y[i:] += level * (snap + 0.5 * steel)
    return fade(vel * y, 0.0003, 0.03)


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
# Degrees are semitones above the home note: 0 root, 3 the blue third, 6 the flat fifth, 7 fifth,
# 10 flat seventh. deg(0, 3) is the C below middle C. TWANG is the guitar as it is played here:
# a pick back by the bridge, and dirt.

HOME = [deg(0, 2), deg(7, 2), deg(0, 3)]                       # C G C: a bare fifth, no third
TWANG = dict(pos=0.12, dirt=1.8)
LIGHT = {"arrive-galley", "start-treat", "stop-treat"}         # may use the major third, may go high


def cue_startup():
    """She lifts, and nobody is smiling: a boot on the deck, the bass growling on home under the
    bow, the guitar walking C, G, B flat, C and leaning on E flat; the slide falls from E flat to
    C; then the heel again, home struck bare, and the fiddle scraping a fourth over it."""
    m = Mix(4.7, root=0)
    m.effect(0.00, stomp(0.8))
    m.play(0.02, bowed_bass, deg(0, 2), 2.7, 0.42)
    for at, n, dur in ((0.16, deg(0, 2), 0.9), (0.52, deg(7, 2), 0.6), (0.78, deg(10, 2), 0.5), (1.04, deg(0, 3), 0.7)):
        m.play(at, guitar, n, dur, 0.55, **TWANG)
    m.play(1.42, guitar, deg(3, 3), 0.55, 0.6, scoop=1.0, bend=0.07, **TWANG)
    m.play(1.92, slide, deg(12, 3), 1.25, 0.46, start=deg(15, 3), glide=0.22, dirt=1.6)
    m.effect(3.00, stomp(0.9))
    m.play(3.00, bass, deg(0, 2), 1.6, 0.7)
    m.chord(3.01, guitar, HOME, 1.6, 0.55, spread=0.020, **TWANG)
    m.play(3.02, bowed_bass, deg(0, 2), 1.6, 0.36)
    m.play(3.06, fiddle, deg(7, 3), 1.55, 0.26, scratch=1.8)   # the open string
    m.play(3.10, fiddle, deg(12, 3), 1.50, 0.32, start=deg(15, 3), scratch=1.8, glide=0.07)
    return master(m, -4.0, rt60=1.3, wet=0.18, tail=0.9)


def cue_start():
    """An agent gets to work: a hammer thumbed back, and one low C bent up into from B flat."""
    m = Mix(0.82, root=0)
    m.effect(0.00, hammer(0.55))
    m.play(0.20, guitar, deg(0, 2), 0.60, 0.7, scoop=2.0, bend=0.10, **TWANG)
    m.play(0.20, guitar, deg(0, 3), 0.60, 0.6, scoop=2.0, bend=0.10, **TWANG)
    return master(m, -7.0, rt60=0.5, wet=0.12, tail=0.25)


def cue_stop():
    """Work done while you watched: E flat pulled off to C, the bass and a heel under it."""
    m = Mix(1.0, root=0)
    m.play(0.02, guitar, deg(3, 3), 0.17, 0.6, **TWANG)
    m.effect(0.18, stomp(0.6))
    m.play(0.18, bass, deg(0, 2), 0.78, 0.7)
    m.play(0.18, guitar, deg(0, 3), 0.78, 0.6, ring=0.6, **TWANG)
    return master(m, -7.0, rt60=0.6, wet=0.14, tail=0.3)


def cue_done():
    """Finished while you were away. The job is done and you got paid: the guitar walks G, B flat,
    C, home is struck bare on a boot heel, the slide answers falling from E flat to C, and one
    high harmonic at the end is the coin."""
    m = Mix(2.1, root=0)
    m.play(0.00, guitar, deg(7, 2), 0.22, 0.55, **TWANG)
    m.play(0.17, guitar, deg(10, 2), 0.16, 0.55, **TWANG)
    m.effect(0.34, stomp(0.8))
    m.play(0.34, bass, deg(0, 2), 1.7, 0.65)
    m.chord(0.34, guitar, HOME, 1.7, 0.55, spread=0.018, **TWANG)
    m.play(0.62, slide, deg(12, 3), 1.40, 0.46, start=deg(15, 3), glide=0.20, dirt=1.6)
    m.play(1.22, harmonic, deg(7, 5), 0.85, 0.16)
    return master(m, -4.0, rt60=1.2, wet=0.20, tail=0.6)


def cue_blocked():
    """Needs you: the bass growls on home twice, and the fiddle shakes on the flat fifth against
    it and does not move. Nobody is going anywhere."""
    m = Mix(1.95, root=0)
    for at, vel in ((0.0, 0.62), (0.92, 0.52)):
        m.play(at, bowed_bass, deg(0, 2), 0.90 if at == 0 else 1.0, vel, dirt=2.2)
    m.play(0.28, fiddle, deg(18, 3), 1.60, 0.34, start=deg(17, 3), vibrato=10.0, bite=0.06, scratch=2.2, shake=0.7)
    return master(m, -4.0, rt60=1.3, wet=0.22, tail=0.5)


def cue_tab():
    """Another tab: one dead string, on home."""
    m = Mix(0.20, root=0)
    m.play(0.0, guitar, deg(0, 3), 0.17, 0.6, mute=True, pos=0.12, dirt=1.2)
    return master(m, -16.0, rt60=0.16, wet=0.05, tail=0.05)


def cue_space():
    """Another space: two dead strings, the flat seventh then home."""
    m = Mix(0.27, root=0)
    m.play(0.00, guitar, deg(10, 2), 0.11, 0.5, mute=True, pos=0.12, dirt=1.2)
    m.play(0.08, guitar, deg(0, 3), 0.17, 0.6, mute=True, pos=0.12, dirt=1.2)
    return master(m, -15.0, rt60=0.18, wet=0.05, tail=0.05)


def cue_panel():
    """A side panel opens or closes: one dead string on the fifth."""
    m = Mix(0.20, root=7)
    m.play(0.0, guitar, deg(7, 2), 0.17, 0.55, mute=True, pos=0.12, dirt=1.2)
    return master(m, -17.0, rt60=0.16, wet=0.05, tail=0.05)


# ---- the treats: now and then the Director plays one of these in place of `start` or `stop`.

def treat_start():
    """Somebody is in a good mood: two picked notes, home and the fifth, and a whistle up to home."""
    m = Mix(0.88, root=0)
    m.play(0.02, guitar, deg(0, 3), 0.80, 0.6)
    m.play(0.20, guitar, deg(7, 3), 0.66, 0.5)
    m.play(0.06, whistle, deg(7, 5), 0.20, 0.22)
    m.play(0.26, whistle, deg(12, 5), 0.50, 0.26, start=deg(9, 5))
    return master(m, -8.0, rt60=0.7, wet=0.16, tail=0.25)


def treat_stop():
    """And it went well: the fifth, then home with its major third on top and a harmonic over it."""
    m = Mix(1.05, root=0)
    m.play(0.02, guitar, deg(7, 3), 0.30, 0.55)
    m.play(0.22, bass, deg(0, 2), 0.80, 0.6)
    m.chord(0.22, guitar, [deg(0, 3), deg(7, 3), deg(16, 3)], 0.80, 0.5, spread=0.030)
    m.play(0.40, harmonic, deg(12, 4), 0.62, 0.22)
    return master(m, -8.0, rt60=0.8, wet=0.18, tail=0.3)


# ---- arrivals: one short figure that comes home, on a different instrument for each room. They
# play on entering a space that is another room than the one left. None quotes the programme's music.

def arrive_cargo():
    """The cargo bay: the bass walks the flat seventh up to home, a heel lands with it, and the
    guitar strikes home bare."""
    m = Mix(0.95, root=0)
    m.play(0.00, bass, deg(10, 1), 0.26, 0.7)
    m.effect(0.24, stomp(0.7))
    m.play(0.24, bass, deg(0, 2), 0.70, 0.8)
    m.chord(0.25, guitar, HOME, 0.68, 0.42, spread=0.016, **TWANG)
    return master(m, -9.0, rt60=0.6, wet=0.14, tail=0.3)


def arrive_bridge():
    """The bridge: the fiddle alone on its low strings, E flat falling to C over the open G."""
    m = Mix(0.95, root=0)
    m.play(0.00, fiddle, deg(7, 3), 0.92, 0.22, bite=0.03, scratch=1.6)
    m.play(0.02, fiddle, deg(15, 3), 0.30, 0.36, bite=0.03, scratch=1.6)
    m.play(0.29, fiddle, deg(12, 3), 0.64, 0.40, start=deg(15, 3), scratch=1.6, glide=0.06)
    return master(m, -9.0, rt60=0.8, wet=0.18, tail=0.35)


def arrive_engine():
    """The engine room: a dead chug on low C, and the slide growls up from the flat seventh to home."""
    m = Mix(0.95, root=0)
    m.play(0.00, guitar, deg(0, 2), 0.14, 0.6, mute=True, pos=0.12, dirt=1.6)
    m.play(0.05, slide, deg(0, 3), 0.89, 0.55, start=deg(10, 2), glide=0.13, dirt=1.7)
    return master(m, -9.0, rt60=0.7, wet=0.16, tail=0.35)


def arrive_galley():
    """The galley, the one room where they laugh: the guitar fingerpicked clean, fifth, home and
    the major third, and a harmonic over it. Supper."""
    m = Mix(0.95, root=0)
    m.play(0.00, guitar, deg(7, 3), 0.90, 0.5)
    m.play(0.15, guitar, deg(12, 3), 0.78, 0.55)
    m.play(0.30, guitar, deg(16, 3), 0.62, 0.45)
    m.play(0.46, harmonic, deg(7, 5), 0.48, 0.14)
    return master(m, -9.0, rt60=0.7, wet=0.16, tail=0.3)


def arrive_shuttle():
    """Inara's shuttle: the zheng, the fifth, up to E flat and down to home, each pressed as it
    sounds, over a bare fifth held low."""
    m = Mix(0.95, root=0)
    m.play(0.00, strings, deg(0, 2), 0.92, 0.18)
    m.play(0.00, strings, deg(7, 2), 0.92, 0.13)
    m.play(0.02, zheng, deg(7, 3), 0.40, 0.48)
    m.play(0.20, zheng, deg(15, 3), 0.30, 0.48, bend=30.0)
    m.play(0.40, zheng, deg(12, 3), 0.54, 0.55, bend=30.0)
    return master(m, -9.0, rt60=0.9, wet=0.22, tail=0.35)


CUES = {
    "arrive-cargo": arrive_cargo,
    "arrive-bridge": arrive_bridge,
    "arrive-engine": arrive_engine,
    "arrive-galley": arrive_galley,
    "arrive-shuttle": arrive_shuttle,
    "startup": cue_startup,
    "start": cue_start,
    "start-treat": treat_start,
    "stop": cue_stop,
    "stop-treat": treat_stop,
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
        written[name] = {"notes": sorted(m.notes), "root_pc": (TONIC_PC + m.root) % 12, "light": name in LIGHT}
        print(f"{name:15s} {len(x) / SR:5.2f} s  peak {20 * np.log10(np.max(np.abs(x))):6.1f} dBFS  {len(m.notes)} notes")
    with open(os.path.join(OUT_WAV, "cues.json"), "w") as f:
        json.dump(written, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
