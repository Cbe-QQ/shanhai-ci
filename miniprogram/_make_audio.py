# -*- coding: utf-8 -*-
"""Original shrine music for 山海祠: one looping BGM and one cue per evolution."""
from __future__ import annotations

import json
from pathlib import Path

import lameenc
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "audio"
SR = 22050

# D pentatonic, close to a Chinese five-tone color.
PENTA = {
    "D3": 146.83, "E3": 164.81, "G3": 196.00, "A3": 220.00, "B3": 246.94,
    "D4": 293.66, "E4": 329.63, "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "D5": 587.33, "E5": 659.25, "G5": 783.99, "A5": 880.00, "B5": 987.77,
}

LINES = [
    ("01", "火", ["赤鹤", "毕方"], ["A4", "D5", "E5", "A4"], "crane"),
    ("02", "火", ["翼蛇", "肥遗"], ["D3", "G3", "A3", "D4"], "serpent"),
    ("03", "火", ["五采凤", "凤皇"], ["E5", "G5", "A5", "B5", "A5"], "phoenix"),
    ("04", "水", ["翼鱼", "文鳐"], ["E4", "G4", "B4", "E5"], "flight"),
    ("05", "水", ["四首吴", "天吴"], ["A3", "A3", "D4", "E4", "A3"], "storm"),
    ("06", "水", ["炎鸟", "精卫"], ["D4", "D4", "A4", "G4"], "resolve"),
    ("07", "木", ["九尾", "九尾狐"], ["G4", "B4", "D5", "B4", "G4"], "fox"),
    ("08", "木", ["长尾鸾", "鸾鸟"], ["E4", "A4", "B4", "E5", "B4"], "luan"),
    ("09", "木", ["三尾讙", "讙"], ["B3", "E4", "B3", "G4"], "odd"),
    ("10", "金", ["角马", "驳"], ["D4", "G4", "D4", "A4"], "gallop"),
    ("11", "金", ["猬牛", "穷奇"], ["G3", "G3", "D4", "B3"], "quill"),
    ("12", "金", ["无首", "刑天"], ["D3", "D4", "A3", "D4"], "war"),
    ("13", "土", ["腋目羊", "狍鸮"], ["E3", "G3", "E3", "B3"], "uncanny"),
    ("14", "土", ["牙豚", "当康"], ["G3", "A3", "D4", "G4"], "harvest"),
    ("15", "土", ["双角羊", "土蝼"], ["A3", "D4", "A3", "E4", "A3"], "ram"),
]


def env(n, attack=0.01, release=0.2):
    t = np.linspace(0, 1, n, endpoint=False)
    a = min(n, max(1, int(attack * SR)))
    r = min(n, max(1, int(release * SR)))
    curve = np.ones(n)
    curve[:a] = np.linspace(0, 1, a)
    curve[-r:] *= np.linspace(1, 0, r)
    return curve


def tone(freq, dur, kind="pluck", vol=0.2):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    if kind == "pluck":
        wave = (
            np.sin(2 * np.pi * freq * t)
            + 0.35 * np.sin(4 * np.pi * freq * t)
            + 0.12 * np.sin(6 * np.pi * freq * t)
        )
        wave *= np.exp(-t * 3.2)
    elif kind == "flute":
        vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * t)
        wave = np.sin(2 * np.pi * freq * vib * t) + 0.15 * np.sin(4 * np.pi * freq * t)
        wave *= env(n, 0.04, 0.18)
    elif kind == "bell":
        wave = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.76 * t)
        wave *= np.exp(-t * 2.4)
    else:
        wave = np.sin(2 * np.pi * freq * t) * env(n, 0.08, 0.3)
    return (wave * vol).astype(np.float64)


def drum(dur=0.28, vol=0.28, bright=False):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = np.random.default_rng(7).uniform(-1, 1, n) * np.exp(-t * (18 if bright else 10))
    body = np.sin(2 * np.pi * (180 if bright else 90) * t) * np.exp(-t * 8)
    return ((0.45 * noise + body) * vol).astype(np.float64)


def place(buf, sound, at):
    start = int(at * SR)
    end = min(len(buf), start + len(sound))
    if start >= len(buf) or end <= start:
        return
    buf[start:end] += sound[: end - start]


def normalize(buf, peak=0.86):
    m = np.max(np.abs(buf)) or 1
    return buf / m * peak


def write_mp3(path: Path, buf: np.ndarray):
    pcm = np.clip(buf, -1, 1)
    pcm = (pcm * 32767).astype(np.int16)
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(64)
    encoder.set_in_sample_rate(SR)
    encoder.set_channels(1)
    encoder.set_quality(2)
    data = encoder.encode(pcm.tobytes()) + encoder.flush()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def make_bgm():
    bpm = 72
    beat = 60 / bpm
    bars = 16
    length = bars * 4 * beat
    buf = np.zeros(int(length * SR) + SR)
    melody = ["D4", "E4", "G4", "A4", "G4", "E4", "D4", "A3", "B3", "D4", "E4", "G4", "E4", "D4", "B3", "A3"]
    bass = ["D3", "D3", "A3", "A3", "B3", "B3", "G3", "A3"]
    for bar in range(bars):
        root = bass[bar % len(bass)]
        place(buf, tone(PENTA[root], beat * 3.6, "pad", 0.08), bar * 4 * beat)
        place(buf, drum(0.32, 0.16), bar * 4 * beat)
        place(buf, drum(0.18, 0.08, True), bar * 4 * beat + 2 * beat)
        for step in range(4):
            note = melody[(bar * 2 + step) % len(melody)]
            place(buf, tone(PENTA[note], beat * 0.9, "pluck", 0.16), (bar * 4 + step) * beat)
            if step % 2 == 0:
                place(buf, tone(PENTA[root] * 2, beat * 0.7, "pluck", 0.07), (bar * 4 + step) * beat + beat * 0.5)
    # Crossfade the tail into the head so the loop does not click.
    fade = int(0.8 * SR)
    out = buf[: int(length * SR)].copy()
    ramp = np.linspace(0, 1, fade)
    out[:fade] = out[:fade] * ramp + buf[int(length * SR) : int(length * SR) + fade] * (1 - ramp)
    return normalize(out, 0.72)


def make_cue(motif, stage, color):
    final = stage == 3
    beat = 0.28 if not final else 0.32
    length = 2.6 if not final else 3.8
    buf = np.zeros(int(length * SR))
    kind = "bell" if color in ("金", "水") else "flute" if color in ("木", "火") else "pluck"
    place(buf, drum(0.22, 0.22 if final else 0.16, bright=color == "金"), 0.0)
    for i, name in enumerate(motif):
        place(buf, tone(PENTA[name], beat * 1.4, kind, 0.22), 0.12 + i * beat)
    if final:
        for name in motif:
            place(buf, tone(PENTA[name] * 0.5, 1.4, "pad", 0.08), 0.9)
        place(buf, tone(PENTA[motif[-1]], 1.2, "bell", 0.18), 0.12 + len(motif) * beat)
        place(buf, drum(0.4, 0.26), 0.12 + len(motif) * beat)
    else:
        place(buf, tone(PENTA[motif[0]], 0.8, "pad", 0.07), 0.4)
    return normalize(buf, 0.84)


def main():
    np.random.seed(3)
    write_mp3(OUT / "bgm.mp3", make_bgm())
    manifest = {"bgm": "audio/bgm.mp3", "evolve": {}}
    for key, color, names, motif, _style in LINES:
        for stage, name in enumerate(names, start=2):
            rel = f"audio/evolve/{key}_{stage}.mp3"
            write_mp3(ROOT / rel, make_cue(motif, stage, color))
            manifest["evolve"][name] = rel
    (OUT / "manifest.js").write_text(
        "var SHANHAI_AUDIO = " + json.dumps(manifest, ensure_ascii=False) + ";\n"
        "if (typeof module !== 'undefined' && module.exports) module.exports = SHANHAI_AUDIO;\n"
        "if (typeof window !== 'undefined') window.SHANHAI_AUDIO = SHANHAI_AUDIO;\n",
        encoding="utf-8",
    )
    files = list(OUT.rglob("*.mp3"))
    total = sum(p.stat().st_size for p in files)
    print("files", len(files), "kb", round(total / 1024, 1))


if __name__ == "__main__":
    main()
