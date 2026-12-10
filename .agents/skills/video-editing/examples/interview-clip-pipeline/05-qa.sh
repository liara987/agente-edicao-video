#!/usr/bin/env bash
# QA without watching the whole thing: delivery checks (codec / profile /
# pix_fmt / size / duration / audio sync) + frames at known moments (hook,
# zoom, flash, body, end) and a spectrogram around the cut to see the whoosh.
#
# Usage: 05-qa.sh FILE PRESET [HOOK_LEN]
#   PRESET  = reels (1080x1920) | linkedin (1080x1080) | linkedin45 (1080x1350)
#   HOOK_LEN optional — enables zoom/flash/body frames + whoosh spectrogram
# Env: EXPECT_DUR (±0.15 s), EXPECT_AUDIO (default 1), QA (output dir,
# default "${FILE%.*}-qa").
set -e

FFMPEG="${FFMPEG_BIN:-ffmpeg}"
FFPROBE="${FFPROBE_BIN:-ffprobe}"

FILE="$1"
PRESET="$2"
HOOK_LEN="${3:-}"
EXPECT_DUR="${EXPECT_DUR:-}"
EXPECT_AUDIO="${EXPECT_AUDIO:-1}"
QA="${QA:-${FILE%.*}-qa}"

FAILS=()
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1"; FAILS+=("$1"); }

[ -f "$FILE" ] || { echo "FAIL file missing: $FILE"; exit 1; }

case "$PRESET" in
  reels)      W=1080; H=1920;;
  linkedin)   W=1080; H=1080;;
  linkedin45) W=1080; H=1350;;
  *) echo "FAIL unknown preset: $PRESET (reels|linkedin|linkedin45)"; exit 1;;
esac

mkdir -p "$QA"
WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/vedit-qa.XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT

VINFO=$("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=codec_name,profile,pix_fmt,width,height,duration \
  -of default=noprint_wrappers=1 "$FILE")
VCODEC=$(echo "$VINFO" | grep '^codec_name=' | cut -d= -f2)
PROFILE=$(echo "$VINFO" | grep '^profile=' | cut -d= -f2)
PIXFMT=$(echo "$VINFO" | grep '^pix_fmt=' | cut -d= -f2)
VW=$(echo "$VINFO" | grep '^width=' | cut -d= -f2)
VH=$(echo "$VINFO" | grep '^height=' | cut -d= -f2)
VDUR=$(echo "$VINFO" | grep '^duration=' | cut -d= -f2)
FDUR=$("$FFPROBE" -v error -show_entries format=duration -of default=nw=1:nk=1 "$FILE")

[ "$VCODEC" = "h264" ] && pass "codec=h264" || fail "codec=$VCODEC (want h264)"
case "$PROFILE" in
  Baseline|"Constrained Baseline"|Main|High) pass "profile=$PROFILE";;
  *) fail "profile=$PROFILE (want Baseline/Main/High)";;
esac
[ "$PIXFMT" = "yuv420p" ] && pass "pix_fmt=yuv420p" || fail "pix_fmt=$PIXFMT (want yuv420p)"
[ "$VW" = "$W" ] && [ "$VH" = "$H" ] && pass "size=${VW}x${VH}" || fail "size=${VW}x${VH} (want ${W}x${H})"

if awk "BEGIN{exit !($FDUR > 0)}" 2>/dev/null; then
  pass "duration=$FDUR"
else
  fail "duration=$FDUR (<=0 or missing)"
fi
if [ -n "$EXPECT_DUR" ]; then
  awk "BEGIN{exit !(($FDUR - $EXPECT_DUR < 0.15) && ($EXPECT_DUR - $FDUR < 0.15))}" \
    && pass "duration≈$EXPECT_DUR" || fail "duration=$FDUR outside EXPECT_DUR=$EXPECT_DUR ±0.15"
fi

ASTREAMS=$("$FFPROBE" -v error -select_streams a -show_entries stream=codec_name,channels,duration \
  -of default=noprint_wrappers=1 "$FILE" || true)
if [ "$EXPECT_AUDIO" = "1" ]; then
  if [ -z "$ASTREAMS" ]; then
    fail "no audio stream"
  else
    ACODEC=$(echo "$ASTREAMS" | grep '^codec_name=' | cut -d= -f2 | head -1)
    ACH=$(echo "$ASTREAMS" | grep '^channels=' | cut -d= -f2 | head -1)
    ADUR=$(echo "$ASTREAMS" | grep '^duration=' | cut -d= -f2 | head -1)
    [ "$ACODEC" = "aac" ] && [ "$ACH" = "2" ] && pass "audio=aac/2ch" \
      || fail "audio=$ACODEC/${ACH}ch (want aac/2ch)"
    if [ -n "$VDUR" ] && [ -n "$ADUR" ]; then
      awk "BEGIN{exit !(($VDUR - $ADUR < 0.1) && ($ADUR - $VDUR < 0.1))}" \
        && pass "a/v sync |$VDUR-$ADUR|<=0.1" || fail "a/v drift v=$VDUR a=$ADUR >0.1"
    fi
  fi
fi

# Frames: hook (~1s), mid, end — always.
END=$(awk "BEGIN{print $FDUR-0.2}")
MID=$(awk "BEGIN{print $FDUR/2}")
"$FFMPEG" -nostdin -y -loglevel error -ss 1.0  -i "$FILE" -frames:v 1 "$QA/hook.jpg"
"$FFMPEG" -nostdin -y -loglevel error -ss "$MID" -i "$FILE" -frames:v 1 "$QA/mid.jpg"
"$FFMPEG" -nostdin -y -loglevel error -ss "$END" -i "$FILE" -frames:v 1 "$QA/end.jpg"

# Zoom / flash / body + whoosh spectrogram only when HOOK_LEN is given and
# audio exists.
if [ -n "$HOOK_LEN" ] && [ -n "$ASTREAMS" ]; then
  ZOOM=$(awk "BEGIN{print $HOOK_LEN-0.20}")      # mid zoom
  FLASH=$(awk "BEGIN{print $HOOK_LEN-0.07}")     # inside the white flash
  BODY=$(awk "BEGIN{print $HOOK_LEN+0.75}")      # first body frame after the fade-in
  SPEC_FROM=$(awk "BEGIN{print $HOOK_LEN-0.75}")
  SPEC_TO=$(awk "BEGIN{print $HOOK_LEN+0.75}")
  "$FFMPEG" -nostdin -y -loglevel error -ss "$ZOOM"  -i "$FILE" -frames:v 1 "$QA/zoom.jpg"
  "$FFMPEG" -nostdin -y -loglevel error -ss "$FLASH" -i "$FILE" -frames:v 1 "$QA/flash.jpg"
  "$FFMPEG" -nostdin -y -loglevel error -ss "$BODY"  -i "$FILE" -frames:v 1 "$QA/body.jpg"
  "$FFMPEG" -nostdin -y -loglevel error -ss "$SPEC_FROM" -to "$SPEC_TO" -i "$FILE" \
    -filter_complex "[0:a]showspectrumpic=s=800x400:legend=1[o]" -map "[o]" -frames:v 1 "$QA/spectrum.png"
fi

if [ "${#FAILS[@]}" -gt 0 ]; then
  echo "QA-FAIL (${#FAILS[@]}): ${FAILS[*]}"
  exit 1
fi
echo QA-PASS
