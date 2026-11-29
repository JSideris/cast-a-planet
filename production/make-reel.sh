#!/usr/bin/env bash
# Assemble verified native playback shots. Run from Gear3 Planet Engine root.
set -euo pipefail
here=build/cast-reel
catalog=build/cast-catalog
mkdir -p "$here/edit"
list="$here/edit/concat.txt"
: > "$list"
edit() {
  local number="$1" source="$2" start="$3" frames="$4"
  ffmpeg -nostdin -hide_banner -loglevel error -y -threads 2 -ss "$start" -i "$source" \
      -map 0:v:0 -an -sn -dn -frames:v "$frames" \
      -vf 'fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p' \
      -c:v libx264 -threads 3 -preset fast -crf 20 -maxrate 6000k -bufsize 12000k \
      "$here/edit/${number}.mp4"
  printf "file '%s.mp4'\n" "$number" >> "$list"
}
ardea=build/giants/final-flight/flight.mp4
water=build/neris-release/proof/sunset.mp4
edit 01 "$ardea" 1.500 36
edit 02 "$water" 17.500 84
edit 03 "$water" 35.000 96
edit 04 "$catalog/moon-pass.mp4" 0 72
edit 05 "$catalog/mars-pass.mp4" 0 72
edit 06 "$here/jupiter.mp4" 0 60
edit 07 "$here/quiet-hole.mp4" 0 72
edit 08 "$ardea" 0.000 36
ffmpeg -nostdin -hide_banner -loglevel error -y -f concat -safe 1 -i "$list" -c copy \
    -movflags +faststart -metadata title='Cast A Planet | Gear3 Planet Engine' \
    "$here/cast-planet-loop.mp4"
ffmpeg -nostdin -hide_banner -loglevel error -y -ss 0 -i "$here/cast-planet-loop.mp4" \
    -frames:v 1 -q:v 2 "$here/cast-planet-poster.jpg"
ffprobe -v error -count_frames -show_streams -show_format -of json \
    "$here/cast-planet-loop.mp4" > "$here/verified-ffprobe.json"
ffmpeg -nostdin -v error -i "$here/cast-planet-loop.mp4" -f null -
