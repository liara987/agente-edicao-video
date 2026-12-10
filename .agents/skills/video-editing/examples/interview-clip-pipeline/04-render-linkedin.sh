#!/usr/bin/env bash
# LinkedIn final from the SAME cut: 1:1 (1080x1080) by default, or 4:5
# (1080x1350) with RATIO=45. Reuses the 9:16 .ass via sed (keeps the QA
# corrections — never re-transcribe), softer transition (zoom 10%, whoosh -9 dB).
# The layout goes STRAIGHT to the target canvas (no 9:16 intermediate); the
# input is normalized to 1080x$H (fps=30, setsar=1) BEFORE any trim/split, and
# zoom/flash run on the composited frame so the flash covers the whole frame.
#
# LAYOUT=blur (default; fg FITS + blurred bg) | crop (fill + center crop).
# TRANSITION=zoomflash (default) | none (hard cut, no whoosh, source audio).
set -e

FFMPEG="${FFMPEG_BIN:-ffmpeg}"
FFPROBE="${FFPROBE_BIN:-ffprobe}"

OUT="${OUT:-/path/to/output-folder}"
NAME="${NAME:-clip1}"
HOOK_LEN="${HOOK_LEN:-5.25}"
RATIO="${RATIO:-11}"                               # 11 = 1:1, 45 = 4:5
LAYOUT="${LAYOUT:-blur}"                           # blur | crop
TRANSITION="${TRANSITION:-zoomflash}"              # zoomflash | none
SKILL="${SKILL:-$(cd "$(dirname "$0")/../.." && pwd)}"
WHOOSH="$SKILL/assets/whoosh-lowend-260ms.wav"
FONTS_DIR="${FONTS_DIR:-}"
[ -z "$FONTS_DIR" ] && [ -d /mnt/c/Windows/Fonts ] && FONTS_DIR=/mnt/c/Windows/Fonts

if [ "$RATIO" = "45" ]; then
  H=1350; SED='s/PlayResY: 1920/PlayResY: 1350/; s/,88,/,72,/; s/,60,60,400,1/,60,60,140,1/'; TAG=LINKEDIN45
else
  H=1080; SED='s/PlayResY: 1920/PlayResY: 1080/; s/,88,/,64,/; s/,60,60,400,1/,60,60,90,1/';  TAG=LINKEDIN
fi

IN="$OUT/$NAME-CUT.mp4"
FINAL="$OUT/$NAME-$TAG-FINAL.mp4"
if [ -e "$FINAL" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "ERROR: $FINAL exists — set FORCE=1 to overwrite" >&2; exit 1
fi

WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/vedit-$NAME.XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT
sed "$SED" "$OUT/$NAME-CUT-words.ass" > "$OUT/$NAME-$TAG-words.ass"
cp "$OUT/$NAME-$TAG-words.ass" "$WORKDIR/subs.ass"
cd "$WORKDIR"   # relative subs.ass avoids Windows drive-colon escaping in the filter

ASSF="ass=subs.ass"
[ -n "$FONTS_DIR" ] && ASSF="$ASSF:fontsdir=$FONTS_DIR"

DUR=$("$FFPROBE" -v error -show_entries format=duration -of default=nw=1:nk=1 "$IN")

# Normalize STRAIGHT to the target canvas (before any trim/split).
case "$LAYOUT" in
  blur) NORM="[0:v]fps=30,setsar=1,split[n1][n2];\
[n1]scale=1080:$H:force_original_aspect_ratio=increase,crop=1080:$H,gblur=sigma=30[nbg];\
[n2]scale=1080:$H:force_original_aspect_ratio=decrease,setsar=1[nfg];\
[nbg][nfg]overlay=(W-w)/2:(H-h)/2[nv]";;
  crop) NORM="[0:v]fps=30,setsar=1,scale=1080:$H:force_original_aspect_ratio=increase,crop=1080:$H,setsar=1[nv]";;
  *) echo "ERROR: unknown LAYOUT=$LAYOUT (blur|crop)" >&2; exit 1;;
esac

if [ "$TRANSITION" = "zoomflash" ]; then
  awk "BEGIN{exit !($HOOK_LEN > 0.3 && $HOOK_LEN < $DUR)}" || {
    echo "ERROR: HOOK_LEN=$HOOK_LEN must be numeric and 0.3 < HOOK_LEN < input duration ($DUR)" >&2; exit 1; }
  ZOOM_START=$(awk "BEGIN{print $HOOK_LEN-0.30}")
  ADELAY=$(awk "BEGIN{printf \"%d\", ($HOOK_LEN-0.08)*1000}")
  FC="$NORM;\
[nv]split=3[t1][t2][t3];\
[t1]trim=0:$ZOOM_START,setpts=PTS-STARTPTS[va];\
[t2]trim=$ZOOM_START:$HOOK_LEN,setpts=PTS-STARTPTS,zoompan=z='min(1.10,1+0.10*pow(on/8,2))':d=1:x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':s=1080x$H:fps=30,setsar=1,fade=t=out:st=0.15:d=0.15:c=white[vb];\
[t3]trim=$HOOK_LEN,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.15:c=white[vc];\
[va][vb][vc]concat=n=3:v=1:a=0[vcat];\
[vcat]$ASSF,format=yuv420p[vout];\
[1:a]adelay=$ADELAY|$ADELAY,volume=-9dB[wh];\
[0:a][wh]amix=inputs=2:duration=first:normalize=0[aout]"
  "$FFMPEG" -nostdin -y -loglevel error -i "$IN" -i "$WHOOSH" -filter_complex "$FC" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -crf 18 -preset slow -r 30 -pix_fmt yuv420p -profile:v high \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$FINAL"
elif [ "$TRANSITION" = "none" ]; then
  FC="$NORM;[nv]$ASSF,format=yuv420p[vout]"
  "$FFMPEG" -nostdin -y -loglevel error -i "$IN" -filter_complex "$FC" \
    -map "[vout]" -map 0:a \
    -c:v libx264 -crf 18 -preset slow -r 30 -pix_fmt yuv420p -profile:v high \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$FINAL"
else
  echo "ERROR: unknown TRANSITION=$TRANSITION (zoomflash|none)" >&2; exit 1
fi

"$FFPROBE" -v error -show_entries format=duration -of default=nw=1 "$FINAL"
echo LINKEDIN-DONE
