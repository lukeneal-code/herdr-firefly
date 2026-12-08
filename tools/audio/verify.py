#!/usr/bin/python3
"""Check the shipped MP3s against limits on length, level and brightness, and each cue's music
against what build.py says it plays.

Usage: /usr/bin/python3 tools/audio/verify.py      (exit 1 on any failure)

Pitch: every note heard in a cue's music stem (tools/audio/out/<cue>.music.wav: the same notes
through the same chain, without any unpitched effect) must be one that cue declared
(tools/audio/out/cues.json), in tune with the recording, and the note the cue stands on must be
among them.
Mood: the set is low and mean on purpose, so only the cues build.py marks light (the galley's
arrival and the two treats) may play the major third above home.
Brightness: where 95% of the energy lies below (roll-off), and how much lies above 4 kHz. These
are acoustic instruments played with some dirt, so they carry more top than a bass and a bleep
would; the limits sit a little above what they measure, so the top end can't creep up unnoticed.
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SOUNDS = os.path.join(ROOT, "mods", "serenity-status", "sounds")
STEMS = os.path.join(HERE, "out")
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
SR = 44100

with open(os.path.join(HERE, "key.json")) as f:
    KEY = json.load(f)
CENTS = KEY["cents"]
with open(os.path.join(HERE, "out", "cues.json")) as f:
    CUES = json.load(f)

# name: (max seconds, max peak dBFS, max roll-off Hz, max share of energy above 4 kHz in dB)
LIMITS = {
    "startup": (4.8, -3.0, 1100, -50),
    "start": (0.9, -6.0, 950, -50),
    "start-treat": (0.9, -6.0, 1250, -45),
    "stop": (1.1, -6.0, 800, -50),
    "stop-treat": (1.1, -6.0, 1400, -49),
    "done": (2.2, -3.0, 1250, -46),
    "blocked": (2.0, -3.0, 700, -47),
    "tab": (0.25, -14.0, 780, -40),
    "space": (0.30, -13.0, 720, -42),
    "panel": (0.25, -14.0, 590, -49),
    "arrive-cargo": (1.0, -8.0, 650, -54),
    "arrive-bridge": (1.0, -8.0, 1150, -40),
    "arrive-engine": (1.0, -8.0, 1650, -34),
    "arrive-galley": (1.0, -8.0, 1550, -42),
    "arrive-shuttle": (1.0, -8.0, 1850, -36),
}


def stem(name):
    with wave.open(os.path.join(STEMS, f"{name}.music.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0


def decode(mp3):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1", mp3, wav], check=True)
        with wave.open(wav) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0


def tone(x):
    """(roll-off Hz: 95% of the energy lies below it, energy above 4 kHz relative to the whole in dB)."""
    spec = np.abs(np.fft.rfft(x)) ** 2
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    total = np.sum(spec)
    rolloff = float(fr[np.searchsorted(np.cumsum(spec), 0.95 * total)])
    high = 10 * np.log10(np.sum(spec[fr > 4000]) / total + 1e-12)
    return rolloff, float(high)


def notes(x):
    """Notes heard: per frame, partials that lead their own semitone neighbourhood and are not
    overtones of a lower partial. Returns [(midi, frames heard)] for notes heard in 3+ frames
    (or any frame, for a tick)."""
    tick = len(x) < 0.3 * SR
    # Long cues: 372 ms frames, fine enough to part notes a tone apart in the low register.
    # Ticks: one frame, and only what is within 6 dB of the strongest partial counts as its note.
    n, hop, pad = (8192, 2048, 1 << 17) if tick else (16384, 2048, 1 << 17)
    floor_db = -6 if tick else -16
    if len(x) < n + hop:
        x = np.concatenate([x, np.zeros(n + hop - len(x))])
    freqs = np.fft.rfftfreq(pad, 1 / SR)
    band = (freqs > 45) & (freqs < 1500)
    frames = [np.where(band, np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n), pad)), 0) for i in range(0, len(x) - n, hop)]
    loud = max(f.max() for f in frames)
    seen = {}
    for seg in frames:
        top = seg.max()
        if top < loud * 10 ** (-30 / 20):
            continue
        loc = np.where((seg[1:-1] > seg[:-2]) & (seg[1:-1] >= seg[2:]) & (seg[1:-1] > top * 10 ** (floor_db / 20)))[0] + 1
        cand = [(freqs[k], seg[k]) for k in loc]
        # Keep a partial only if nothing within a semitone is stronger (window skirts, vibrato sidebands
        # and the splash a loud note makes around a held one when it starts inside the frame).
        cand = [(f, m) for f, m in cand if not any(m2 > m and abs(12 * np.log2(f2 / f)) < 1.0 for f2, m2 in cand)]
        for f, m in cand:
            # An overtone of a lower note, not a note: a steel string's run a little sharp, and a
            # fiddle's box lifts some above the note itself, so the lower note may be as little as a
            # fifth as strong.
            if any(abs(f / f0 - round(f / f0)) < 0.06 and round(f / f0) >= 2 and m0 > m * 0.2 for f0, m0 in cand if f0 < f * 0.75):
                continue
            midi = 69 + 12 * np.log2(f / 440.0) - CENTS / 100
            seen.setdefault(int(round(midi)), []).append(midi)
    need = 1 if tick else 3
    return [(float(np.median(v)), len(v)) for k, v in sorted(seen.items()) if len(v) >= need]


def main():
    failed = False
    print(f"home note {KEY['tonic']}, {CENTS:+.1f} cents from A=440 (measured)")
    for name, (max_s, max_peak, max_rolloff, max_high) in LIMITS.items():
        x = decode(os.path.join(SOUNDS, f"{name}.mp3"))
        declared = {n % 12 for n in CUES[name]["notes"]}
        root = CUES[name]["root_pc"]
        dur = len(x) / SR
        peak = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
        rolloff, high = tone(x)
        tol = 0.3 if dur > 0.5 else 0.6           # semitones; short ticks resolve pitch less finely
        found = notes(stem(name))
        problems = []
        pcs = set()
        for midi, _ in found:
            pc = int(round(midi)) % 12
            off = midi - round(midi)
            pcs.add(pc)
            if pc not in declared:
                problems.append(f"{NAMES[pc]} is not a note this cue plays")
            elif abs(off) > tol:
                problems.append(f"{NAMES[pc]} is {off * 100:+.0f} cents off")
        third = (KEY["tonic_pc"] + 4) % 12
        if third in declared and not CUES[name].get("light"):
            problems.append(f"plays the major third ({NAMES[third]}), which only the light cues may")
        if root not in pcs:
            problems.append(f"its root {NAMES[root]} is not heard")
        if dur > max_s:
            problems.append(f"too long ({dur:.2f} s)")
        if peak > max_peak:
            problems.append(f"too loud ({peak:.1f} dBFS)")
        if rolloff > max_rolloff:
            problems.append(f"too bright (roll-off {rolloff:.0f} Hz > {max_rolloff})")
        if high > max_high:
            problems.append(f"too bright ({high:.0f} dB above 4 kHz > {max_high})")
        heard = " ".join(f"{NAMES[int(round(m)) % 12]}{int(round(m)) // 12 - 1}" for m, _ in found)
        print(f"{'FAIL' if problems else 'ok  '} {name:15s} {dur:5.2f} s  peak {peak:6.1f} dBFS  roll-off {rolloff:4.0f} Hz, "
              f"{high:4.0f} dB above 4 kHz\n       plays {' '.join(NAMES[p] for p in sorted(declared))}; heard {heard}"
              + ("\n       <- " + "; ".join(problems) if problems else ""))
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
