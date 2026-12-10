#!/usr/bin/env bash
# Reels 9:16 final: hook -> content transition (animated zoom 100->112% over the
# last 0.3 s of the hook, white flash PER SEGMENT, low-end whoosh peaking on the
# cut) + word-level .ass burned in the same filter chain.
#
# Requires: $OUT/$NAME-CUT.mp4 (from 02-cut.sh) and $OUT/$NAME-CUT-words.ass
# (from word_captions_map.py --segments ...). HOOK_LEN is the hook duration
# printed by 02-cut.sh. All arithmetic is pre-computed with awk (bc may be
# missing on WSL).
#
# LAYOUT=blur (default; fg FITS + blurred bg) | crop (fill + center crop).
# TRANSITION=zoomflash (default) | none (hard cut, no whoosh, source audio).
# The input is normalized to the 1080x1920 canvas (fps=30, setsar=1) BEFORE
# any trim/split so concat never sees mismatched sizes.
set -e

FFMPEG="${FFMPEG_BIN:-ffmpeg}"
FFPROBE="${FFPROBE_BIN:-ffprobe}"

OUT="${OUT:-/path/to/output-folder}"
NAME="${NAME:-clip1}"
HOOK_LEN="${HOOK_LEN:-5.25}"                       # seconds, from 02-cut.sh
LAYOUT="${LAYOUT:-blur}"                           # blur | crop
TRANSITION="${TRANSITION:-zoomflash}"              # zoomflash | none
SKILL="${SKILL:-$(cd "$(dirname "$0")/../.." && pwd)}"
WHOOSH="$SKILL/assets/whoosh-lowend-260ms.wav"     # internal peak at ~80 ms
WHOOSH_DB="${WHOOSH_DB:-  -6}"                     # -6 dB reads as "perceptible"; -12 as "subtle"
# WSL: Windows fonts for libass; native Windows libass uses fontconfig (empty).
FONTS_DIR="${FONTS_DIR:-}"
[ -z "$FONTS_DIR" ] && [ -d /mnt/c/Windows/Fonts ] && FONTS_DIR=/mnt/c/Windows/Fonts

IN="$OUT/$NAME-CUT.mp4"
FINAL="$OUT/$NAME-REELS-FINAL.mp4"
if [ -e "$FINAL" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "ERROR: $FINAL exists — set FORCE=1 to overwrite" >&2; exit 1
fi

WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/vedit-$NAME.XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT
cp "$OUT/$NAME-CUT-words.ass" "$WORKDIR/subs.ass"
cd "$WORKDIR"   # relative subs.ass avoids Windows drive-colon escaping in the filter

ASSF="ass=subs.ass"
[ -n "$FONTS_DIR" ] && ASSF="$ASSF:fontsdir=$FONTS_DIR"

DUR=$("$FFPROBE" -v error -show_entries format=duration -of default=nw=1:nk=1 "$IN")

# Normalize to the target canvas FIRST (before any trim/split).
case "$LAYOUT" in
  blur) NORM="[0:v]fps=30,setsar=1,split[n1][n2];\
[n1]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30[nbg];\
[n2]scale=1080:1920:force_original_aspect_ratio=decrease,setsar=1[nfg];\
[nbg][nfg]overlay=(W-w)/2:(H-h)/2[nv]";;
  crop) NORM="[0:v]fps=30,setsar=1,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[nv]";;
  *) echo "ERROR: unknown LAYOUT=$LAYOUT (blur|crop)" >&2; exit 1;;
esac

if [ "$TRANSITION" = "zoomflash" ]; then
  awk "BEGIN{exit !($HOOK_LEN > 0.3 && $HOOK_LEN < $DUR)}" || {
    echo "ERROR: HOOK_LEN=$HOOK_LEN must be numeric and 0.3 < HOOK_LEN < input duration ($DUR)" >&2; exit 1; }
  ZOOM_START=$(awk "BEGIN{print $HOOK_LEN-0.30}")    # zoom runs over the last 0.3 s of the hook
  ADELAY=$(awk "BEGIN{printf \"%d\", ($HOOK_LEN-0.08)*1000}")   # peak lands on the cut frame
  FC="$NORM;\
[nv]split=3[t1][t2][t3];\
[t1]trim=0:$ZOOM_START,setpts=PTS-STARTPTS[va];\
[t2]trim=$ZOOM_START:$HOOK_LEN,setpts=PTS-STARTPTS,zoompan=z='min(1.12,1+0.12*pow(on/8,2))':d=1:x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':s=1080x1920:fps=30,setsar=1,fade=t=out:st=0.15:d=0.15:c=white[vb];\
[t3]trim=$HOOK_LEN,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.15:c=white[vc];\
[va][vb][vc]concat=n=3:v=1:a=0[vcat];\
[vcat]$ASSF,format=yuv420p[vout];\
[1:a]adelay=$ADELAY|$ADELAY,volume=${WHOOSH_DB// /}dB[wh];\
[0:a][wh]amix=inputs=2:duration=first:normalize=0[aout]"
  "$FFMPEG" -nostdin -y -loglevel error -i "$IN" -i "$WHOOSH" -filter_complex "$FC" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -crf 18 -preset slow -r 30 -pix_fmt yuv420p -profile:v high \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$FINAL"
elif [ "$TRANSITION" = "none" ]; then
  # hard cut: no zoom, no flash, no whoosh — audio straight from the source
  FC="$NORM;[nv]$ASSF,format=yuv420p[vout]"
  "$FFMPEG" -nostdin -y -loglevel error -i "$IN" -filter_complex "$FC" \
    -map "[vout]" -map 0:a \
    -c:v libx264 -crf 18 -preset slow -r 30 -pix_fmt yuv420p -profile:v high \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$FINAL"
else
  echo "ERROR: unknown TRANSITION=$TRANSITION (zoomflash|none)" >&2; exit 1
fi

"$FFPROBE" -v error -show_entries format=duration -of default=nw=1 "$FINAL"
echo REELS-DONE
