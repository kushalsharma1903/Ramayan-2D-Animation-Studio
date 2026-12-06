"""Continuous single-pass TTS generator with exact WordBoundary timestamps.

Usage:
  python3 tts_vo.py script.txt [--voice hi-IN-SwaraNeural] [--rate +12%] [--out voice_raw.mp3] [--words words_raw.json]
"""
import argparse
import asyncio
import json
import re
import edge_tts


async def generate(text: str, voice: str, rate: str, out_mp3: str, words_json: str):
    # Collapse line breaks so formatting newlines never force artificial pauses
    clean_text = re.sub(r"\s+", " ", text.strip())
    comm = edge_tts.Communicate(clean_text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as af:
        async for msg in comm.stream():
            if msg["type"] == "audio":
                af.write(msg["data"])
            elif msg["type"] == "WordBoundary":
                t0 = msg["offset"] / 1e7
                dur = msg["duration"] / 1e7
                words.append({
                    "word": msg["text"],
                    "t0": round(t0, 4),
                    "t1": round(t0 + dur, 4),
                })
    with open(words_json, "w", encoding="utf-8") as wf:
        json.dump(words, wf, indent=2, ensure_ascii=False)
    print(f"[TTS] Wrote {out_mp3} with {len(words)} exact WordBoundary timestamps -> {words_json}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--voice", default="hi-IN-SwaraNeural")
    ap.add_argument("--rate", default="+12%")
    ap.add_argument("--out", default="voice_raw.mp3")
    ap.add_argument("--words", default="words_raw.json")
    args = ap.parse_args()

    txt = open(args.script, "r", encoding="utf-8").read()
    asyncio.run(generate(txt, args.voice, args.rate, args.out, args.words))


if __name__ == "__main__":
    main()
