# -*- coding: utf-8 -*-
"""Shared caption helpers for word_captions.py and word_captions_map.py.

Blocks are quantized to integer centiseconds ONCE and both outputs (.ass and
.srt) are written from the same values, so the two files can never disagree
or overlap.
"""
import ctypes
import glob
import os
import site


def setup_cuda_dlls():
    """Windows: ctranslate2 cannot find NVIDIA's pip DLLs on its own — it needs
    PATH + a ctypes preload BEFORE the import (add_dll_directory is not enough)."""
    roots = []
    for sp in site.getsitepackages() + [site.getusersitepackages()]:
        if sp and os.path.isdir(os.path.join(sp, "nvidia")):
            roots.append(sp)
    dll_dirs = []
    for root in roots:
        for sub in ("cublas", "cudnn", "cuda_nvrtc"):
            for d in glob.glob(os.path.join(root, "nvidia", sub, "bin")):
                os.add_dll_directory(d)
                dll_dirs.append(d)
    if dll_dirs:
        os.environ["PATH"] = os.pathsep.join(dll_dirs) + os.pathsep + os.environ.get("PATH", "")
    preload = [
        "cublasLt64_12.dll", "cublas64_12.dll", "nvrtc64_120_0.dll",
        "cudnn64_9.dll", "cudnn_graph64_9.dll", "cudnn_ops64_9.dll",
        "cudnn_engines_precompiled64_9.dll", "cudnn_engines_runtime_compiled64_9.dll",
        "cudnn_engines_tensor_ir64_9.dll", "cudnn_heuristic64_9.dll",
        "cudnn_cnn64_9.dll", "cudnn_adv64_9.dll", "cudnn_ext64_9.dll",
    ]
    for name in preload:
        for d in dll_dirs:
            p = os.path.join(d, name)
            if os.path.exists(p):
                try:
                    ctypes.WinDLL(p)
                except OSError as e:
                    print(f"[setup] preload FAILED {name}: {e}", flush=True)
                break


def fmt_ass_cs(cs):
    """Centiseconds -> ASS h:mm:ss.cc"""
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt_cs(cs):
    """Centiseconds -> SRT hh:mm:ss,mmm (ms = cs*10)"""
    ms = cs * 10
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def group_words(words, max_words, max_dur, timeline_end, seg_ends=None, max_gap=0.6):
    """Group words into short blocks; break on strong punctuation, word limit,
    duration, pause, or segment change. Extend the end up to the next word
    (no flicker). Returns [(start_cs, end_cs, text)] — centiseconds, never
    overlapping, never exceeding the segment/timeline bound.

    words: dicts with start,end,word and optional "seg" (segment index on the
    concat timeline). seg_ends[i] = cumulative end of segment i; a block never
    crosses its segment boundary. timeline_end bounds the last block.
    """
    blocks = []
    cur = []
    for w in words:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            dur = w["end"] - cur[0]["start"]
            prev_txt = cur[-1]["word"]
            seg_changed = (w.get("seg") is not None
                           and w.get("seg") != cur[-1].get("seg"))
            if (len(cur) >= max_words or dur >= max_dur or gap > max_gap
                    or seg_changed
                    or prev_txt.rstrip().endswith((".", "?", "!", ",", ";", ":"))):
                blocks.append(cur)
                cur = []
        cur.append(w)
    if cur:
        blocks.append(cur)

    out = []
    for i, b in enumerate(blocks):
        start = b[0]["start"]
        last_end = b[-1]["end"]
        next_start = blocks[i + 1][0]["start"] if i + 1 < len(blocks) else None
        if next_start is not None:
            desired = next_start if (next_start - last_end) < 0.5 else last_end + 0.2
        else:
            desired = last_end + 0.3
        desired = max(desired, start + 0.3)
        seg = b[-1].get("seg")
        bound = seg_ends[seg] if (seg is not None and seg_ends) else timeline_end
        end = desired
        if next_start is not None:
            end = min(end, next_start)
        end = min(end, bound)

        s = round(start * 100)
        e = round(end * 100)
        limit = round(bound * 100)
        if next_start is not None:
            limit = min(limit, round(next_start * 100))
        e = min(e, limit)
        if e <= s:
            if s + 1 <= limit:
                e = s + 1
            else:
                text = " ".join(w["word"].strip() for w in b)
                print(f"[warn] skipping zero/negative-duration block: {text!r}",
                      flush=True)
                continue
        text = " ".join(w["word"].strip() for w in b)
        out.append((s, e, text))
    return out


def write_ass(path, blocks, res, font, font_size, margin_v):
    """Burn-ready .ass. blocks = [(start_cs, end_cs, text)]."""
    w, h = res.lower().split("x")
    with open(path, "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\n"
                f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\n\n"
                "[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
                "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding\n"
                f"Style: Reels,{font},{font_size},&H00FFFFFF,&H00FFFFFF,"
                "&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,0,2,60,60,"
                f"{margin_v},1\n\n"
                "[Events]\n"
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
                "Effect, Text\n")
        for s, e, txt in blocks:
            f.write(f"Dialogue: 0,{fmt_ass_cs(s)},{fmt_ass_cs(e)},Reels,,0,0,0,,{txt}\n")


def write_srt(path, blocks):
    """.srt from the SAME centisecond blocks (ms = cs*10)."""
    with open(path, "w", encoding="utf-8") as f:
        for i, (s, e, txt) in enumerate(blocks, 1):
            f.write(f"{i}\n{fmt_srt_cs(s)} --> {fmt_srt_cs(e)}\n{txt}\n\n")
