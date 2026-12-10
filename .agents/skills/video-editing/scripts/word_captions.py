# -*- coding: utf-8 -*-
"""Word-level captions (CapCut/Reels style) with faster-whisper on the GPU.

Transcribes with word_timestamps=True, groups into short blocks (2-3 words)
and writes a burn-ready .ass (ffmpeg -vf ass=...) + an .srt of the same blocks.

Usage:
  python word_captions.py VIDEO --out-dir DIR --base NAME [--language en]
      [--prompt "names and jargon"] [--max-words 3] [--max-dur 1.2]
      [--res 1080x1920] [--font "Arial Black"] [--font-size 88]
      [--margin-v 400] [--no-upper]

--language: ISO code (en, pt, ...) or "auto" for autodetect.

IMPORTANT: transcribe the ALREADY-CUT video (timestamps are born correct on the
final timeline). Burn afterwards, e.g. on WSL: ffmpeg -nostdin -y -i cut.mp4
  -vf "ass=/tmp/subs.ass:fontsdir=/mnt/c/Windows/Fonts"
  -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4
(on WSL, fontsdir=/mnt/c/Windows/Fonts gives libass the Windows fonts.)
"""
import argparse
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
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--max-dur", type=float, default=1.2)
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--font", default="Arial Black")
    ap.add_argument("--font-size", type=int, default=88)
    ap.add_argument("--margin-v", type=int, default=400)
    ap.add_argument("--no-upper", action="store_true")
    args = ap.parse_args()

    setup_cuda_dlls()
    from faster_whisper import WhisperModel

    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total",
                            "--format=csv,noheader"], capture_output=True, text=True, timeout=15)
        print(f"[vram] {r.stdout.strip()}", flush=True)
    except Exception:
        pass

    t0 = time.perf_counter()
    model = None
    for ct in ("int8_float16", "int8"):
        try:
            model = WhisperModel("large-v3", device="cuda", compute_type=ct)
            print(f"[load] large-v3 cuda {ct} in {time.perf_counter() - t0:.1f}s", flush=True)
            break
        except Exception as e:
            print(f"[load] {ct} failed: {e}", flush=True)
    if model is None:
        print("[fatal] GPU unavailable — do NOT fall back to CPU without asking the user", flush=True)
        sys.exit(2)

    t1 = time.perf_counter()
    seg_iter, info = model.transcribe(
        args.video, language=None if args.language == "auto" else args.language,
        vad_filter=True,
        beam_size=args.beam, initial_prompt=args.prompt, word_timestamps=True)
    print(f"[audio] {info.duration:.1f}s | language={info.language}", flush=True)

    words = []
    for seg in seg_iter:
        for w in seg.words or []:
            words.append({"start": w.start, "end": w.end, "word": w.word})
    took = time.perf_counter() - t1
    print(f"[done] {took:.1f}s | {len(words)} words | "
          f"{info.duration / took:.1f}x realtime", flush=True)

    blocks = group_words(words, args.max_words, args.max_dur, info.duration)
    if not args.no_upper:
        blocks = [(s, e, t.upper()) for s, e, t in blocks]
    print(f"[blocks] {len(blocks)} blocks (avg {info.duration / max(len(blocks), 1):.1f}s)",
          flush=True)

    ass_path = os.path.join(args.out_dir, f"{args.base}-words.ass")
    write_ass(ass_path, blocks, args.res, args.font, args.font_size, args.margin_v)
    srt_path = os.path.join(args.out_dir, f"{args.base}-words.srt")
    write_srt(srt_path, blocks)

    print(f"[out] {ass_path}", flush=True)
    print(f"[out] {srt_path}", flush=True)


if __name__ == "__main__":
    main()
