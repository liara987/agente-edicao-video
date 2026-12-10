#!/usr/bin/env bash
# Variant of 02-cut.sh for a LOW-RES HORIZONTAL source: apply the 9:16 blurred
# pad while cutting each segment (one encode instead of two). Supports N
# segments; concat without re-encoding.
# The foreground FITS the canvas (decrease) — no cropping of the image.
set -e

FFMPEG="${FFMPEG_BIN:-ffmpeg}"
FFPROBE="${FFPROBE_BIN:-ffprobe}"

IN="${IN:-/path/to/ORIGINAL-horizontal.mp4}"
OUT="${OUT:-/path/to/output-folder}"
NAME="${NAME:-clip2}"

# "from-to" pairs on the ORIGINAL timeline, in order of appearance in the clip.
# First pair = cold open (hook). Placeholders — set yours.
SEGMENTS="${SEGMENTS:-146.05-152.00,52.24-63.70,76.30-134.20}"

# bg = fill+blur, fg = FIT (no crop), centered overlay
FC='[0:v]fps=30,setsar=1,split[s1][s2];[s1]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30[bg];[s2]scale=1080:1920:force_original_aspect_ratio=decrease,setsar=1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]'
ENC=(-c:v libx264 -preset slow -crf 18 -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2)

FINAL="$OUT/$NAME-CUT.mp4"
if [ -e "$FINAL" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "ERROR: $FINAL exists — set FORCE=1 to overwrite" >&2; exit 1
fi

mkdir -p "$OUT"
WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/vedit-$NAME.XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT
cd "$WORKDIR"
: > list.txt
i=0
IFS=',' read -ra PAIRS <<< "$SEGMENTS"
for pair in "${PAIRS[@]}"; do
  from="${pair%-*}"; to="${pair#*-}"; i=$((i+1))
  extra=()
  if [ "$i" -eq "${#PAIRS[@]}" ]; then   # fade the audio out on the last segment
    extra=(-af "afade=t=out:st=$(awk "BEGIN{print $to-$from-0.25}"):d=0.25")
  fi
  "$FFMPEG" -nostdin -y -loglevel error -i "$IN" -ss "$from" -to "$to" -filter_complex "$FC" \
    -map '[v]' -map 0:a "${extra[@]}" "${ENC[@]}" "s$i.mp4"
  echo "file 's$i.mp4'" >> list.txt
  echo "S$i-OK ($from-$to)"
done

"$FFMPEG" -nostdin -y -loglevel error -f concat -safe 0 -i list.txt -c copy -movflags +faststart "$FINAL"
echo "duration: $("$FFPROBE" -v error -show_entries format=duration -of default=nw=1:nk=1 "$FINAL")"
# Speech level of the body, to calibrate the whoosh volume later
"$FFMPEG" -nostdin -i "$FINAL" -vn -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
echo CUT-DONE
