#!/usr/bin/env bash
# From the Gear3 Planet Engine root, after rendering all eight native plates.
set -euo pipefail
dir=build/cast-studio
for cut in ardea_end clouds sunset moon mars jupiter hole ardea_start; do
    test -s "$dir/$cut.mov"
    printf "file '%s.mov'\n" "$cut"
done > "$dir/master.txt"
ffmpeg -nostdin -hide_banner -loglevel error -y -f concat -safe 1 -i "$dir/master.txt" \
    -c copy -an -movflags +faststart -metadata title='Cast A Planet | 4K Master' \
    "$dir/Cast-A-Planet-4K-Master.tmp.mov"
mv "$dir/Cast-A-Planet-4K-Master.tmp.mov" "$dir/Cast-A-Planet-4K-Master.mov"
ffmpeg -nostdin -hide_banner -loglevel error -y -threads 5 \
    -i "$dir/Cast-A-Planet-4K-Master.mov" -map 0:v:0 -an -pix_fmt yuv420p \
    -vf 'scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd' \
    -c:v libx264 -preset fast -threads 7 -crf 17 -maxrate 7400k -bufsize 7400k \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \
    "$dir/Cast-A-Planet-4K.tmp.mp4"
mv "$dir/Cast-A-Planet-4K.tmp.mp4" "$dir/Cast-A-Planet-4K.mp4"
ffmpeg -nostdin -hide_banner -loglevel error -y -ss 0 -i "$dir/Cast-A-Planet-4K-Master.mov" \
    -vf 'scale=1920:1080:flags=lanczos' -frames:v 1 -q:v 2 "$dir/studio-poster.jpg"
for name in Cast-A-Planet-4K-Master.mov Cast-A-Planet-4K.mp4; do
    ffprobe -v error -count_frames -select_streams v:0 -show_streams -show_format -of json \
        "$dir/$name" > "$dir/$name.json"
    ffmpeg -nostdin -threads 4 -v error -i "$dir/$name" -f null -
done
python3 - <<'PY'
from pathlib import Path
import json
d=Path('build/cast-studio')
for name in ['Cast-A-Planet-4K-Master.mov','Cast-A-Planet-4K.mp4']:
    f=d/name
    p=json.loads((d/(name+'.json')).read_text())
    s,=p['streams']
    assert (s['width'],s['height'],s['nb_read_frames'],s['r_frame_rate'])==(3840,2160,'528','24/1')
    assert abs(float(p['format']['duration'])-22)<.001
    if f.suffix=='.mp4':
        assert f.stat().st_size < 25*1024**2
    print(name,s['codec_name'],s['pix_fmt'],f.stat().st_size)
PY
