"""Studio audio mixer & mandatory narration continuity QC.

Usage:
  python3 audio_mix.py --vo voice.mp3 [--sfx sfx.wav] [--music bgm.mp3] [--mood epic|emotional|mysterious|playful] [--out audio_master.m4a]
"""
import argparse
import re
import subprocess
import wave
import numpy as np

SR = 44100


def ffprobe_dur(path: str) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
        ).decode().strip()
    )


def check_narration_continuity(vo_path: str):
    """Run mandatory continuity QC on the narration track."""
    dur = ffprobe_dur(vo_path)
    log = subprocess.run(
        ["ffmpeg", "-i", vo_path, "-af", "silencedetect=n=-36dB:d=0.35", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    long_gaps = [(a, b, round(b - a, 2)) for a, b in zip(st, en) if a > 0.08 and b < dur - 0.2 and (b - a) > 0.55]
    print(f"[Audio QC] Narration duration: {dur:.2f}s | Internal gaps >0.55s: {len(long_gaps)}")
    for a, b, g in long_gaps:
        print(f"  - Gap {g}s at {a:.2f}s -> {b:.2f}s (verify if intentional dramatic pause)")
    if len(long_gaps) >= 3:
        print("  [WARN] Multiple >0.55s gaps detected. Consider running: python3 align.py script.txt voice.mp3 --fix-gaps")


def generate_underscore(dur: float, mood: str, out_wav: str):
    """Synthesize a 4-stage emotional underscore bed when no external music file is given."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR

    palettes = {
        "epic": ([146.83, 220.0, 174.61], [116.54, 174.61, 220.0], [110.0, 164.81, 261.63], [146.83, 220.0, 293.66, 369.99]),
        "emotional": ([130.81, 196.0, 246.94], [110.0, 164.81, 220.0], [116.54, 174.61, 261.63], [130.81, 196.0, 261.63, 329.63]),
        "mysterious": ([110.0, 164.81, 196.0], [103.83, 155.56, 196.0], [98.0, 146.83, 185.0], [110.0, 164.81, 220.0]),
        "playful": ([196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [164.81, 196.0, 246.94], [196.0, 246.94, 293.66]),
    }
    chords = palettes.get(mood, palettes["epic"])
    stages = [(0.0, 0.22), (0.20, 0.55), (0.52, 0.80), (0.76, 1.0)]

    def pad(freqs):
        out = np.zeros_like(t)
        for f in freqs:
            out += 0.45 * np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * f * 2.0 * t + 0.3)
        return (out / max(1, len(freqs))) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))

    music = np.zeros(n, dtype=np.float32)
    for (s0, s1), ch in zip(stages, chords):
        t0, t1 = s0 * dur, s1 * dur
        gate = np.clip((t - t0) / 1.2, 0, 1) * np.clip((t1 - t) / 1.2, 0, 1)
        music += 0.45 * gate * pad(ch)

    music *= np.clip(t / 0.4, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
    music = np.clip(music, -0.95, 0.95)
    with wave.open(out_wav, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((music * 32767.0).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", required=True)
    ap.add_argument("--sfx", default=None)
    ap.add_argument("--music", default=None)
    ap.add_argument("--mood", default="epic", choices=["epic", "emotional", "mysterious", "playful"])
    ap.add_argument("--out", default="audio_master.m4a")
    args = ap.parse_args()

    check_narration_continuity(args.vo)
    dur = ffprobe_dur(args.vo)

    mus_path = args.music
    if not mus_path:
        mus_path = "_underscore_tmp.wav"
        generate_underscore(dur, args.mood, mus_path)

    inputs = ["-i", args.vo, "-i", mus_path]
    if args.sfx:
        inputs += ["-i", args.sfx]
        fc = (
            "[0:a]asplit=2[vo_main][vo_sc];"
            "[1:a]volume=0.34[mus_pre];"
            "[mus_pre][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[mus_ducked];"
            "[2:a]volume=0.75[sfx_lvl];"
            "[vo_main][mus_ducked][sfx_lvl]amix=inputs=3:duration=first:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
        )
    else:
        fc = (
            "[0:a]asplit=2[vo_main][vo_sc];"
            "[1:a]volume=0.34[mus_pre];"
            "[mus_pre][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[mus_ducked];"
            "[vo_main][mus_ducked]amix=inputs=2:duration=first:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
        )

    subprocess.check_call(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[outa]", "-c:a", "aac", "-b:a", "192k", args.out])
    print(f"[Audio Mix] Wrote {args.out} (ducked + normalized to -14 LUFS)")


if __name__ == "__main__":
    main()
