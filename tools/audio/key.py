#!/usr/bin/python3
"""Measure the key and tuning of the Firefly main title (Sonny Rhodes, on the original television
soundtrack), from its 30 s store preview.

Usage: /usr/bin/python3 tools/audio/key.py [--track "Firefly Main Title"] [--file local.wav|m4a]
Writes tools/audio/key.json: { tonic, mode, scale, thirds, cents, confidence, ... }.
The preview is downloaded to a temp folder, analysed and deleted; nothing is kept.
"""
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
ARTIST = "Sonny Rhodes"
ALBUM = "Firefly (Original Television Soundtrack)"
SR = 22050

# Krumhansl-Kessler key profiles.
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def find_preview(track):
    q = urllib.parse.urlencode({"term": "firefly main title sonny rhodes", "entity": "song", "limit": 50})
    with urllib.request.urlopen(f"https://itunes.apple.com/search?{q}", timeout=30) as r:
        data = json.load(r)
    for item in data["results"]:
        if (str(item.get("trackName", "")).startswith(track) and ARTIST in str(item.get("artistName", ""))
                and item.get("collectionName") == ALBUM):
            print(f"preview: {item.get('trackName')} / {item.get('collectionName')}")
            return item["previewUrl"]
    raise SystemExit(f"no preview found for {track!r}")


def load(path):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1", path, wav], check=True)
        with wave.open(wav) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return x


def spectra(x, n=8192, hop=2048):
    win = np.hanning(n)
    frames = [x[i:i + n] * win for i in range(0, len(x) - n, hop)]
    return np.abs(np.fft.rfft(np.array(frames), axis=1)), np.fft.rfftfreq(n, 1 / SR)


def peaks(mag, freqs, lo, hi, per_frame=12):
    """Parabolic-interpolated spectral peaks as (freq, magnitude)."""
    out = []
    band = (freqs >= lo) & (freqs <= hi)
    idx = np.where(band)[0]
    step = freqs[1] - freqs[0]
    for row in mag:
        seg = row[idx]
        loc = np.where((seg[1:-1] > seg[:-2]) & (seg[1:-1] >= seg[2:]))[0] + 1
        if len(loc) == 0:
            continue
        loc = loc[np.argsort(seg[loc])[-per_frame:]]
        for k in loc:
            a, b, c = np.log(seg[k - 1] + 1e-12), np.log(seg[k] + 1e-12), np.log(seg[k + 1] + 1e-12)
            d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
            out.append((freqs[idx[k]] + d * step, seg[k]))
    return np.array(out)


def analyse(x):
    mag, freqs = spectra(x)
    pk = peaks(mag, freqs, 110, 2000)
    midi = 69 + 12 * np.log2(pk[:, 0] / 440.0)
    # Tuning: circular mean of each peak's deviation from the nearest semitone, weighted by magnitude.
    dev = (midi - np.round(midi)) * 2 * np.pi
    w = pk[:, 1]
    cents = float(np.angle(np.sum(w * np.exp(1j * dev))) / (2 * np.pi) * 100)
    midi_t = midi - cents / 100
    chroma = np.zeros(12)
    for m, mg in zip(midi_t, w):
        chroma[int(np.round(m)) % 12] += mg
    chroma /= chroma.sum()

    scores = []
    for tonic in range(12):
        for mode, prof in (("major", MAJOR), ("minor", MINOR)):
            scores.append((float(np.corrcoef(np.roll(prof, tonic), chroma)[0, 1]), tonic, mode))
    scores.sort(reverse=True)

    # Bass: strongest low peak per frame, as a pitch-class histogram.
    bass = np.zeros(12)
    lowband = (freqs >= 36) & (freqs <= 180)
    for row in mag:
        seg = row[lowband]
        k = int(np.argmax(seg))
        f = freqs[lowband][k]
        m = 69 + 12 * np.log2(f / 440.0) - cents / 100
        bass[int(np.round(m)) % 12] += seg[k]
    bass /= bass.sum()
    return cents, chroma, scores, bass


def main():
    args = sys.argv[1:]
    track = "Firefly Main Title"
    local = None
    if "--track" in args:
        track = args[args.index("--track") + 1]
    if "--file" in args:
        local = args[args.index("--file") + 1]
    quiet_write = "--no-write" in args

    if local:
        x = load(local)
    else:
        url = find_preview(track)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preview.m4a")
            urllib.request.urlretrieve(url, path)
            x = load(path)

    cents, chroma, scores, bass = analyse(x)
    best, second = scores[0], scores[1]
    print(f"track: {track}   ({len(x) / SR:.1f} s analysed)")
    print(f"tuning: {cents:+.1f} cents from A=440")
    print("chroma: " + "  ".join(f"{NAMES[i]}:{chroma[i]:.3f}" for i in range(12)))
    print("bass:   " + "  ".join(f"{NAMES[i]}:{bass[i]:.3f}" for i in range(12)))
    for s, t, m in scores[:5]:
        print(f"  {NAMES[t]:>2} {m:<5} r={s:.3f}")
    # The profiles above only know major and minor, and a folk or blues tune is often neither: it
    # sits on another note of the same scale. So take the best-fitting scale as a set of notes, and
    # for home take whichever of its notes the bass stands on most, with its fifth.
    major_tonic = best[1] if best[2] == "major" else (best[1] + 3) % 12
    scale = [(major_tonic + d) % 12 for d in (0, 2, 4, 5, 7, 9, 11)]
    modes = ["major", "dorian", "phrygian", "lydian", "mixolydian", "minor", "locrian"]
    stands = sorted(((float(bass[pc] + bass[(pc + 7) % 12]), pc, modes[i]) for i, pc in enumerate(scale)), reverse=True)
    weight, home, mode = stands[0]
    for w, pc, m in stands[:3]:
        print(f"  home {NAMES[pc]:>2} {m:<10} bass on it and its fifth: {w:.3f}")
    result = {
        "track": track,
        "tonic": NAMES[home],
        "tonic_pc": home,
        "mode": mode,
        "scale": f"{NAMES[major_tonic]} major's notes",
        "thirds": {"minor": round(float(chroma[(home + 3) % 12]), 3), "major": round(float(chroma[(home + 4) % 12]), 3)},
        "cents": round(cents, 1),
        "confidence": round(stands[0][0] - stands[1][0], 3),
        "runner_up": f"{NAMES[stands[1][1]]} {stands[1][2]}",
        "bass_top": NAMES[int(np.argmax(bass))],
    }
    print(json.dumps(result))
    if not quiet_write:
        with open(os.path.join(HERE, "key.json"), "w") as f:
            json.dump(result, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    main()
