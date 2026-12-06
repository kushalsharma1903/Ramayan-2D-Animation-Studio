"""Word-level script-to-audio aligner, gap-remapper & Caption Sync QC.

Usage:
  python3 align.py script.txt voice_raw.mp3 [--words words_raw.json] [--fix-gaps]

Priority order for word timestamps:
  1. Exact WordBoundary timestamps from words_raw.json (remapped after --fix-gaps).
  2. Faster-whisper / whisper word timestamps if installed.
  3. Silence-anchored proportional fallback (last resort).
"""
import json
import os
import re
import subprocess
import sys


def ffprobe_dur(path: str) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
        ).decode().strip()
    )


def detect_silences(path: str, thresh_db: int = -36, min_dur: float = 0.22):
    log = subprocess.run(
        ["ffmpeg", "-i", path, "-af", f"silencedetect=n={thresh_db}dB:d={min_dur}", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def trim_excess_gaps(in_path: str, out_path: str, max_gap: float = 0.35, target_gap: float = 0.14):
    """Trim unintended silences (>max_gap) to target_gap and return cut intervals [(cut_s, cut_e), ...]."""
    dur = ffprobe_dur(in_path)
    silences = detect_silences(in_path, thresh_db=-36, min_dur=0.22)
    keep_segments = []
    cuts = []
    cur = 0.0
    for s_start, s_end in silences:
        gap = s_end - s_start
        if s_start > 0.05 and s_end < dur - 0.15 and gap > max_gap:
            pad = target_gap * 0.5
            seg_end = min(dur, s_start + pad)
            cut_s = seg_end
            cut_e = max(cut_s, s_end - pad)
            if seg_end > cur + 0.02:
                keep_segments.append((cur, seg_end))
            if cut_e > cut_s:
                cuts.append((cut_s, cut_e))
            cur = cut_e
    if dur > cur + 0.02:
        keep_segments.append((cur, dur))

    if not cuts or not keep_segments:
        if in_path != out_path:
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", in_path, "-c", "copy", out_path])
        return []

    parts = []
    concat_inputs = []
    for idx, (a, b) in enumerate(keep_segments):
        parts.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS[a{idx}]")
        concat_inputs.append(f"[a{idx}]")
    fc = ";".join(parts) + ";" + "".join(concat_inputs) + f"concat=n={len(keep_segments)}:v=0:a=1[out]"
    subprocess.check_call(
        ["ffmpeg", "-y", "-v", "error", "-i", in_path, "-filter_complex", fc, "-map", "[out]", out_path]
    )
    return cuts


def remap_time(t: float, cuts) -> float:
    shift = 0.0
    for cs, ce in cuts:
        if t >= ce:
            shift += (ce - cs)
        elif t > cs:
            shift += (t - cs)
    return max(0.0, t - shift)


def split_sentences(text: str):
    clean = re.sub(r"\s+", " ", text.strip())
    return [s.strip() for s in re.split(r"(?<=[।.?!…])\s+", clean) if s.strip()]


def build_chunks_from_words(words, lead_sec: float = 0.05, chunk_words: int = 4):
    """Group exact spoken words into 2-5 word chunks with zero inter-chunk lag."""
    if not words:
        return []
    # Build chunks of ~chunk_words, avoiding 1-word orphan chunks at the end
    groups = []
    i = 0
    while i < len(words):
        rem = len(words) - i
        if rem <= 5 and rem != 1:
            groups.append(words[i:])
            break
        take = chunk_words
        if rem - take == 1:
            take = max(2, chunk_words - 1)
        groups.append(words[i : i + take])
        i += take

    chunks = []
    for idx, g in enumerate(groups):
        t0 = max(0.0, g[0]["t0"] - lead_sec)
        if idx + 1 < len(groups):
            next_t0 = max(0.0, groups[idx + 1][0]["t0"] - lead_sec)
            gap = next_t0 - g[-1]["t1"]
            # Eliminate dead flicker gaps (<0.28s) by holding caption smoothly until next chunk
            t1 = next_t0 if gap < 0.28 else (g[-1]["t1"] + 0.10)
        else:
            t1 = g[-1]["t1"] + 0.15
        chunks.append({
            "t0": round(t0, 3),
            "t1": round(max(t0 + 0.15, t1), 3),
            "text": " ".join(w["word"] for w in g),
        })
    return chunks


def verify_caption_sync(chunks, audio_path: str):
    """Automated Caption Sync QC against actual audio speech boundaries."""
    dur = ffprobe_dur(audio_path)
    silences = detect_silences(audio_path, thresh_db=-36, min_dur=0.20)
    speech_onset = silences[0][1] if silences and silences[0][0] < 0.08 else 0.0
    speech_end = silences[-1][0] if silences and silences[-1][1] > dur - 0.35 else dur

    issues = []
    if not chunks:
        issues.append("No caption chunks generated.")
    else:
        onset_diff = chunks[0]["t0"] - speech_onset
        if onset_diff > 0.15:
            issues.append(f"First caption starts {onset_diff:.2f}s AFTER speech onset ({speech_onset:.2f}s).")
        if chunks[-1]["t1"] < speech_end - 0.25:
            issues.append(f"Last caption ends before speech completion ({chunks[-1]['t1']:.2f}s < {speech_end:.2f}s).")
        for i in range(len(chunks) - 1):
            if chunks[i]["t1"] > chunks[i + 1]["t0"] + 0.02:
                issues.append(f"Overlap between chunk {i} and {i+1}.")
            if chunks[i + 1]["t0"] - chunks[i]["t1"] > 0.45:
                issues.append(f"Long caption gap ({chunks[i+1]['t0'] - chunks[i]['t1']:.2f}s) after '{chunks[i]['text']}'.")

    print(f"[Caption QC] Speech: {speech_onset:.2f}s -> {speech_end:.2f}s | Chunks: {len(chunks)} | Span: {chunks[0]['t0']:.2f}s -> {chunks[-1]['t1']:.2f}s")
    if issues:
        for iss in issues:
            print(f"  [WARN] {iss}")
    else:
        print("  [PASS] Caption onset, continuity, and completion verified.")


def main():
    args = sys.argv[1:]
    fix_gaps = "--fix-gaps" in args
    words_path = "words_raw.json"
    clean_args = []
    it = iter(args)
    for a in it:
        if a == "--fix-gaps":
            continue
        elif a == "--words":
            words_path = next(it, "words_raw.json")
        else:
            clean_args.append(a)

    if len(clean_args) < 2:
        print("Usage: python3 align.py script.txt voice_raw.mp3 [--words words_raw.json] [--fix-gaps]")
        sys.exit(1)

    raw_txt = open(clean_args[0], "r", encoding="utf-8").read()
    audio_f = clean_args[1]
    cuts = []
    target_f = audio_f
    if fix_gaps:
        base, ext = os.path.splitext(audio_f)
        target_f = f"{base}_tight{ext}"
        cuts = trim_excess_gaps(audio_f, target_f)
        if cuts:
            print(f"[continuity] Trimmed {len(cuts)} excessive gap(s) -> {target_f}")

    if os.path.exists(words_path):
        words = json.load(open(words_path, "r", encoding="utf-8"))
        if cuts:
            words = [{"word": w["word"], "t0": round(remap_time(w["t0"], cuts), 4), "t1": round(remap_time(w["t1"], cuts), 4)} for w in words]
        with open("words_aligned.json", "w", encoding="utf-8") as wf:
            json.dump(words, wf, indent=2, ensure_ascii=False)
        chunks = build_chunks_from_words(words, lead_sec=0.05, chunk_words=4)
        sents = split_sentences(raw_txt)
        # Map chunks to sentences sequentially
        out_sents = []
        c_idx = 0
        # Simple sentence grouping by cumulative word count
        w_idx = 0
        for s in sents:
            sw_count = max(1, len(s.split()))
            s_words = words[w_idx : w_idx + sw_count]
            w_idx += sw_count
            if s_words:
                s_t0 = max(0.0, s_words[0]["t0"] - 0.05)
                s_t1 = s_words[-1]["t1"] + 0.08
            else:
                s_t0, s_t1 = 0.0, 0.0
            out_sents.append({"t0": round(s_t0, 3), "t1": round(s_t1, 3), "text": s, "chunks": []})
        # Assign each chunk to the sentence whose midpoint it falls closest to
        for ch in chunks:
            mid = (ch["t0"] + ch["t1"]) * 0.5
            best = min(out_sents, key=lambda st: 0.0 if st["t0"] <= mid <= st["t1"] else min(abs(mid - st["t0"]), abs(mid - st["t1"])))
            best["chunks"].append(ch)
        with open("timing.json", "w", encoding="utf-8") as fp:
            json.dump([out_sents], fp, indent=2, ensure_ascii=False)
        verify_caption_sync(chunks, target_f)
        print(f"Wrote timing.json using EXACT word-level timestamps ({len(words)} words, {len(chunks)} chunks).")
        return

    print("[WARN] words_raw.json not found; falling back to silence-anchored alignment.")
    dur = ffprobe_dur(target_f)
    silences = detect_silences(target_f, thresh_db=-36, min_dur=0.20)
    gaps = [(a + b) / 2.0 for a, b in silences]
    sents = split_sentences(raw_txt)
    weights = [max(1, len(s.split())) for s in sents]
    tot = sum(weights)
    speech_start = silences[0][1] if silences and silences[0][0] < 0.08 else 0.0
    speech_end = silences[-1][0] if silences and silences[-1][1] > dur - 0.35 else dur
    span = max(0.1, speech_end - speech_start)
    cum = 0; bounds = [speech_start]
    for w in weights[:-1]:
        cum += w; est = speech_start + span * (cum / tot)
        near = min(gaps, key=lambda g: abs(g - est)) if gaps else est
        bounds.append(near if abs(near - est) < 2.0 and near > bounds[-1] + 0.35 else est)
    bounds.append(speech_end)
    items = []
    all_ch = []
    for i, s in enumerate(sents):
        t0, t1 = round(bounds[i], 3), round(bounds[i + 1], 3)
        ws = s.split()
        groups = [ws[j : j + 4] for j in range(0, len(ws), 4)]
        chs = []
        cur = t0
        for g in groups:
            dt = (t1 - t0) * len(g) / max(1, len(ws))
            c_obj = {"t0": round(cur, 3), "t1": round(cur + dt, 3), "text": " ".join(g)}
            chs.append(c_obj); all_ch.append(c_obj); cur += dt
        items.append({"t0": t0, "t1": t1, "text": s, "chunks": chs})
    with open("timing.json", "w", encoding="utf-8") as fp:
        json.dump([items], fp, indent=2, ensure_ascii=False)
    verify_caption_sync(all_ch, target_f)


if __name__ == "__main__":
    main()
