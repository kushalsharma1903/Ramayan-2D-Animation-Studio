"""Procedural SFX & environmental ambience generator.

Usage:
  1) Generic events JSON:
     python3 sfx.py events.json [total_dur] [--ambience wind|rain|fire|water|cosmic|room]
     where events.json is a list of {"t": 1.2, "kind": "whoosh"} or [[1.2, "whoosh"], ...].
  2) Legacy money_explainer shot list:
     TIMING=timing.json python3 sfx.py
"""
import json
import os
import sys
import wave
import numpy as np

SR = 44100
rng = np.random.default_rng(1)


def env(n, a=0.003, dec=8):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / a) * np.exp(-t * dec)


def snd(kind: str):
    if kind == "pop":
        n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
        return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 30)
    if kind == "whoosh":
        n = int(0.5 * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
        y = np.convolve(x, np.ones(30) / 30, "same"); e = np.sin(np.pi * t / 0.5) ** 2
        return 0.35 * y * e / (np.abs(y).max() + 1e-6)
    if kind == "swish":
        n = int(0.28 * SR); x = rng.standard_normal(n); y = x - np.convolve(x, np.ones(8) / 8, "same")
        t = np.arange(n) / SR
        return 0.14 * y * np.sin(np.pi * t / 0.28) ** 2
    if kind == "thud":
        n = int(0.35 * SR); t = np.arange(n) / SR; f = 140 * np.exp(-t * 12) + 50
        return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 14) + 0.25 * rng.standard_normal(n) * env(n, 0.001, 60)
    if kind == "boom" or kind == "subdrop":
        n = int(0.8 * SR); t = np.arange(n) / SR; f = 105 * np.exp(-t * 5.5) + 38
        return 0.65 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 4.8)
    if kind == "tick":
        n = int(0.03 * SR)
        return 0.18 * rng.standard_normal(n) * env(n, 0.0005, 180)
    if kind == "tock":
        n = int(0.08 * SR); t = np.arange(n) / SR
        return 0.4 * np.sin(2 * np.pi * 1200 * t) * env(n, 0.001, 60)
    if kind == "ding":
        n = int(0.6 * SR); t = np.arange(n) / SR
        return 0.3 * (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 1980 * t)) * env(n, 0.002, 7)
    if kind == "paper":
        n = int(0.25 * SR); x = rng.standard_normal(n); y = x - np.convolve(x, np.ones(4) / 4, "same")
        t = np.arange(n) / SR
        return 0.2 * y * np.sin(np.pi * t / 0.25)
    if kind == "coins":
        out = np.zeros(int(1.0 * SR))
        for k in range(10):
            s = int(k * 0.08 * SR); n = int(0.15 * SR); t = np.arange(n) / SR; fr = rng.uniform(2500, 4200)
            out[s : s + n] += 0.15 * np.sin(2 * np.pi * fr * t) * env(n, 0.001, 30)
        return out
    if kind in ("chime", "shimmer"):
        n = int(1.2 * SR); t = np.arange(n) / SR
        freqs = (1046.5, 1318.5, 1568.0, 2093.0) if kind == "shimmer" else (880.0, 1318.5, 1760.0)
        out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3.2 + k * 0.7)) for k, f in enumerate(freqs))
        return 0.16 * out * np.minimum(1.0, t / 0.015)
    if kind == "thunder":
        n = int(1.4 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        rumble = np.convolve(x, np.ones(120) / 120, "same")
        rumble /= (np.abs(rumble).max() + 1e-6)
        crack = x * np.exp(-t * 22.0) * 0.45
        return 0.48 * (rumble * np.exp(-t * 2.2) + crack) * np.minimum(1.0, t / 0.01)
    if kind == "splash":
        n = int(0.65 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        y = np.convolve(x, np.ones(14) / 14, "same")
        return 0.35 * y / (np.abs(y).max() + 1e-6) * env(n, 0.01, 5.5)
    if kind == "clang":
        n = int(0.55 * SR); t = np.arange(n) / SR
        out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + k * 2)) for k, f in enumerate((620, 940, 1480, 2310)))
        return 0.28 * out * np.minimum(1.0, t / 0.002)
    if kind == "arrow":
        n = int(0.24 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        y = x - np.convolve(x, np.ones(6) / 6, "same")
        return 0.25 * y / (np.abs(y).max() + 1e-6) * np.sin(np.pi * t / 0.24) ** 2
    if kind == "riser":
        n = int(1.2 * SR); t = np.arange(n) / SR; f = 140 + 480 * (t / 1.2) ** 2
        return 0.22 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / 1.2) * np.minimum(1.0, (1.2 - t) / 0.05)
    return np.zeros(int(0.1 * SR))


def ambience_bed(n_samples: int, mode: str = "room"):
    noise = rng.standard_normal(n_samples)
    if mode == "wind":
        y = np.convolve(noise, np.ones(160) / 160, "same")
        t = np.arange(n_samples) / SR
        mod = 0.65 + 0.35 * np.sin(2 * np.pi * 0.18 * t)
        return (y / (np.abs(y).max() + 1e-6)) * 0.03 * mod
    if mode == "rain":
        y = np.convolve(noise, np.ones(10) / 10, "same")
        return (y / (np.abs(y).max() + 1e-6)) * 0.035
    if mode == "fire":
        base = np.convolve(noise, np.ones(80) / 80, "same") * 0.025
        pops = (rng.uniform(0, 1, n_samples) > 0.9994).astype(float) * rng.uniform(0.05, 0.18, n_samples)
        return base + pops
    if mode == "water":
        y = np.convolve(noise, np.ones(220) / 220, "same")
        return (y / (np.abs(y).max() + 1e-6)) * 0.03
    if mode == "cosmic":
        t = np.arange(n_samples) / SR
        return 0.025 * (np.sin(2 * np.pi * 65 * t) + 0.5 * np.sin(2 * np.pi * 97.5 * t))
    return np.convolve(noise, np.ones(200) / 200, "same") * 0.02


def render_sfx(events, total: float, out_wav: str = "sfx.wav", amb_mode: str = "room"):
    track = np.zeros(int((total + 1) * SR))
    seen = set()
    for t, k in sorted(events):
        key = (round(t, 2), k)
        if key in seen or t < 0:
            continue
        seen.add(key)
        s = snd(k)
        i = int(t * SR)
        if i < len(track):
            track[i : i + len(s)] += s[: len(track) - i]
    track += ambience_bed(len(track), amb_mode)
    track = np.clip(track, -1, 1)
    with wave.open(out_wav, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((track * 32767 * 0.9).astype(np.int16).tobytes())
    return seen


def main():
    amb_mode = "room"
    args = []
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--ambience":
            amb_mode = next(it, "room")
        else:
            args.append(a)

    if args and args[0].endswith(".json"):
        raw = json.load(open(args[0], "r", encoding="utf-8"))
        events = [(e["t"], e["kind"]) if isinstance(e, dict) else (e[0], e[1]) for e in raw]
        total = float(args[1]) if len(args) > 1 else (max((t for t, _ in events), default=10.0) + 2.0)
        seen = render_sfx(events, total, "sfx.wav", amb_mode)
        print(f"Wrote sfx.wav ({len(seen)} events, {total:.1f}s, ambience={amb_mode})")
        return

    # Legacy money_explainer mode
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples"))
    import money_explainer as S
    events = []

    def collect(shots, off):
        for i, sh in enumerate(shots):
            if i > 0:
                events.append((off + sh.t0 - 0.15, "whoosh"))
            if not sh.ov:
                continue
            cur = {"t0": sh.t0}

            def mk(kind, idx):
                def f(*a, **k):
                    events.append((off + cur["t0"] + a[idx], kind))
                return f

            saved = {n: getattr(S, n) for n in ("tag", "stamp", "icon", "bigword", "caption", "card", "counter", "arrow_label", "speech", "qlist", "flow")}
            S.tag = mk("pop", 2); S.stamp = mk("thud", 2); S.icon = mk("pop", 2); S.bigword = mk("boom", 2); S.caption = mk("swish", 2)
            S.card = mk("paper", 2); S.counter = mk("coins", 2); S.arrow_label = mk("swish", 2)

            def sp(c, lt, ch, t0, t1, txt, **k):
                events.append((off + cur["t0"] + t0, "pop"))
                n = min(len(txt), 40); d = min(1.2, (t1 - t0) * 0.4)
                for j in range(0, n, 3):
                    events.append((off + cur["t0"] + t0 + 0.1 + d * j / n, "tick"))

            S.speech = sp

            def ql(c, lt, x, y, title, items, **k):
                t0 = k.get("t0", 0); events.append((off + cur["t0"] + t0, "paper"))
                for item in items:
                    events.append((off + cur["t0"] + item[0], "ding" if item[2] == "check" else "tock"))

            S.qlist = ql

            def fl(c, lt, t0, t1, *a, **k):
                events.append((off + cur["t0"] + t0, "paper")); events.append((off + cur["t0"] + t1, "paper"))

            S.flow = fl
            sh.ov(None, 1e6)
            for n, v in saved.items():
                setattr(S, n, v)

    p1 = S.part1(); p2 = S.part2(); off2 = S.TIM[0][-1]["t1"]
    collect(p1, 0); collect(p2, off2)
    total = off2 + S.TIM[1][-1]["t1"]
    seen = render_sfx(events, total, "sfx.wav", amb_mode)
    from collections import Counter
    print(len(seen), Counter(k for _, k in seen), total)


if __name__ == "__main__":
    main()
