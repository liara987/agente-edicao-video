# Example — interview clip pipeline (cold open + question + answer)

A parameterized version of the pipeline used to turn a recorded interview
into short-form clips for Reels (9:16) and LinkedIn (1:1 / 4:5). These are
**reference scripts, not a turnkey tool**: every script starts with a block
of variables (input file, work folder, cut points) that you must set for your
footage. Timestamps below are placeholders.

All scripts run in Git Bash or WSL with ffmpeg + libass (a native Windows full
build works — libass uses fontconfig there, no `fontsdir` needed). Pass them
to bash **as files, never through a pipe** (see rule 2 of the skill).

Common knobs (environment variables):

- `FFMPEG_BIN` / `FFPROBE_BIN` — point at a specific ffmpeg/ffprobe build
  (e.g. a native Windows binary with NVENC).
- `FORCE=1` — final outputs refuse to overwrite existing files by default;
  set this to re-render.
- `LAYOUT=blur|crop` (03/04) — `blur` fits the image and pads with a blurred
  background (no cropping); `crop` fills the canvas with a center crop.
- `TRANSITION=zoomflash|none` (03/04) — `none` is a hard cut: no zoom, no
  flash, no whoosh, audio straight from the source.
- `FONTS_DIR` — libass fontsdir override; auto-set to `/mnt/c/Windows/Fonts`
  only when that directory exists (WSL).

## Pipeline (in execution order)

1. **Probe + inspection frames** — `00-probe.sh`: ffprobe as JSON, one frame
   to LOOK at the real orientation/quality, and a 16 kHz mono WAV for
   transcription.
2. **HDR → SDR test (iPhone HLG only)** — `01-tonemap-test.sh`: renders one
   frame with `hable` and one with `mobius` so you can pick the operator.
3. **Word-level transcription, once, on the ORIGINAL** —
   `../../scripts/word_captions_map.py`: produces `-words.json` with per-word
   timestamps. `--segments "a-b,c-d"` derives the captions of each clip by
   remapping the timeline, without re-transcribing the splice (no boundary
   hallucination, the cold open is never swallowed, N clips = 1
   transcription). The same timestamps plan the cut points on word boundaries.
4. **Frame-accurate segment cut + concat** — `02-cut.sh` (optionally with the
   HDR tonemap chain) and `02b-cut-blurpad.sh` (low-res horizontal source →
   9:16 blurred pad applied while cutting): each segment is re-encoded with
   identical parameters (`-ss/-to` after `-i`) and concatenated without
   re-encoding.
5. **Hook → content transition + caption burn** — `03-render-reels.sh` (9:16)
   and `04-render-linkedin.sh` (1:1, with a 4:5 variant): animated zoom
   100→112% (`zoompan` with per-frame easing) + white flash **per segment**
   (fade out/in before concat, never on the global timeline) + low-end whoosh
   aligned to the cut frame (`../../assets/whoosh-lowend-260ms.wav`), with the
   `.ass` burned in the same filter chain. The LinkedIn version reuses the 9:16
   `.ass` via sed. The input is normalized to the target canvas before any
   trim/split; see `LAYOUT` and `TRANSITION` above.
6. **QA** — `05-qa.sh FILE PRESET [HOOK_LEN]` where PRESET is `reels`
   (1080x1920), `linkedin` (1080x1080) or `linkedin45` (1080x1350): delivery
   checks (h264, profile, yuv420p, size, duration, aac/2ch, a/v sync ≤0.1 s)
   print PASS/FAIL lines and it exits 1 on any FAIL. Optional env:
   `EXPECT_DUR` (±0.15 s), `EXPECT_AUDIO=0`, `QA=<dir>`. It also extracts
   frames at known timestamps (hook ~1 s, mid, end; plus zoom/flash/body and
   a `showspectrumpic` of the cut when HOOK_LEN is given and audio exists).

## Source particularities

- **iPhone 4K HLG (HDR)**: the pipeline uses **tonemap hable** (zscale linear →
  tonemap → bt709) for SDR output without washed-out colors — see the `TM`
  variable in `02-cut.sh`.
- **Low-res / horizontal source**: 9:16 canvas with **blur pad** (blurred
  `gblur` background + centered overlay) — see `02b-cut-blurpad.sh`.

## Files

| File | Role |
|---|---|
| `00-probe.sh` | probe JSON, inspection frame, 16 kHz WAV |
| `01-tonemap-test.sh` | hable vs mobius (HDR → SDR) on one frame |
| `02-cut.sh` | frame-accurate cuts + concat (optional HDR tonemap) |
| `02b-cut-blurpad.sh` | same, with 9:16 blur pad applied during the cut (fg FITS, no crop) |
| `03-render-reels.sh` | zoom + flash + whoosh transition + `.ass` burn, 9:16 |
| `04-render-linkedin.sh` | 1:1 (and 4:5) layout straight to the target canvas, reusing the `.ass` |
| `05-qa.sh` | `FILE PRESET [HOOK_LEN]` — delivery checks + QA frames/spectrogram |
