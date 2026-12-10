# -*- coding: utf-8 -*-
"""CPU variant of the video-editing skill's word_captions.py.

CPU int8 variant for when the GPU is busy or absent; --device cuda opts into
the GPU (int8_float16 first, then int8).

Differences vs. the original:
- device=cpu int8 by default (a deliberate choice for short audio when the GPU
  is taken); --device cuda enables GPU transcription
- dumps -words.json (raw words, for planning cut points)
- --segments "a-b,c-d": remaps words from the ORIGINAL timeline to the timeline
  of the concatenated cut (transcribe the original once, derive the captions of
  the cut without re-transcribing the splice — avoids boundary hallucinations
  and a swallowed cold open; see recipe 5 of the skill).
"""
import argparse
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from captions_common import group_words, setup_cuda_dlls, write_ass, write_srt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--language", default="en",
                    help="ISO code (en, pt, ...) or 'auto' for autodetect")
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu",
                    help="transcription device (default cpu)")
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--max-dur", type=float, default=1.2)
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--font", default="Arial Black")
    ap.add_argument("--font-size", type=int, default=88)
    ap.add_argument("--margin-v", type=int, default=400)
    ap.add_argument("--no-upper", action="store_true")
    ap.add_argument("--words-json", default=None,
                    help="skip transcription and use this words JSON")
    ap.add_argument("--segments", default=None,
                    help='e.g. "41.52-47.50,25.20-56.00" — remap to the cut timeline')
    args = ap.parse_args()

    if args.words_json:
        with open(args.words_json, encoding="utf-8") as jf:
            words = json.load(jf)
        print(f"[words] {len(words)} words from {args.words_json}", flush=True)
    else:
        if args.device == "cuda":
            setup_cuda_dlls()
        from faster_whisper import WhisperModel
        t0 = time.perf_counter()
        model = None
        if args.device == "cuda":
            try:
                r = subprocess.run(
                    ["nvidia-smi", "--query-gpu=memory.used,memory.total",
                     "--format=csv,noheader"],
                    capture_output=True, text=True, timeout=15)
                print(f"[vram] {r.stdout.strip()}", flush=True)
            except Exception:
                pass
            for ct in ("int8_float16", "int8"):
                try:
                    model = WhisperModel("large-v3", device="cuda",
                                         compute_type=ct)
                    print(f"[load] large-v3 cuda {ct} in "
                          f"{time.perf_counter() - t0:.1f}s", flush=True)
                    break
                except Exception as e:
                    print(f"[load] {ct} failed: {e}", flush=True)
            if model is None:
                print("[fatal] GPU unavailable — do NOT fall back to CPU "
                      "without asking the user", flush=True)
                sys.exit(2)
        else:
            model = WhisperModel("large-v3", device="cpu", compute_type="int8",
                                 cpu_threads=max(4, os.cpu_count() or 4))
            print(f"[load] large-v3 cpu int8 in "
                  f"{time.perf_counter() - t0:.1f}s", flush=True)
        t1 = time.perf_counter()
        seg_iter, info = model.transcribe(
            args.video, language=None if args.language == "auto" else args.language,
            vad_filter=True,
            beam_size=args.beam, initial_prompt=args.prompt, word_timestamps=True)
        print(f"[audio] {info.duration:.1f}s | language={info.language}", flush=True)
        words = []
        for seg in seg_iter:
            for w in seg.words or []:
                words.append({"start": round(w.start, 3), "end": round(w.end, 3),
                              "word": w.word})
        took = time.perf_counter() - t1
        print(f"[done] {took:.1f}s | {len(words)} words | "
              f"{info.duration / took:.2f}x realtime", flush=True)
        jpath = os.path.join(args.out_dir, f"{args.base}-words.json")
        with open(jpath, "w", encoding="utf-8") as jf:
            json.dump(words, jf, ensure_ascii=False, indent=1)
        print(f"[out] {jpath}", flush=True)

    seg_ends = None
    if not words:
        print("[fatal] no words", flush=True)
        sys.exit(2)

    if args.segments:
        segs = []
        for part in args.segments.split(","):
            a, b = part.split("-")
            a, b = float(a), float(b)
            if a >= b:
                print(f"[fatal] invalid segment '{part}': start must be < end",
                      flush=True)
                sys.exit(2)
            segs.append((a, b))
        mapped = []
        seg_ends = []
        offset = 0.0
        for i, (a, b) in enumerate(segs):
            for w in words:
                mid = (w["start"] + w["end"]) / 2
                if a <= mid < b:
                    mapped.append({"start": round(max(0.0, w["start"] - a) + offset, 3),
                                   "end": round(min(b - a, w["end"] - a) + offset, 3),
                                   "word": w["word"], "seg": i})
            offset += b - a
            seg_ends.append(round(offset, 3))
        words = mapped
        timeline_end = offset
        print(f"[segments] {len(segs)} segments -> {len(words)} words, "
              f"timeline {offset:.2f}s", flush=True)
    else:
        timeline_end = words[-1]["end"] + 0.3

    blocks = group_words(words, args.max_words, args.max_dur, timeline_end,
                         seg_ends=seg_ends)
    if not args.no_upper:
        blocks = [(s, e, t.upper()) for s, e, t in blocks]
    print(f"[blocks] {len(blocks)} blocks", flush=True)

    ass_path = os.path.join(args.out_dir, f"{args.base}-words.ass")
    write_ass(ass_path, blocks, args.res, args.font, args.font_size, args.margin_v)
    srt_path = os.path.join(args.out_dir, f"{args.base}-words.srt")
    write_srt(srt_path, blocks)

    print(f"[out] {ass_path}", flush=True)
    print(f"[out] {srt_path}", flush=True)


if __name__ == "__main__":
    main()
