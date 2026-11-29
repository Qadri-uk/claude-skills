#!/usr/bin/env bash
# Encode a clip for scroll scrubbing: every frame a keyframe, no audio, fast start.
#
#   encode-scrub.sh input.mov public/film/pour            # pour.mp4 + pour.jpg (1600 wide)
#   encode-scrub.sh input.mov public/film/pour 0.5        # also pour-portrait.mp4 (720x1280),
#                                                         # cropped around x = 50% of the frame
# Optional env: WIDTH=1600 CRF=27 FPS=30
set -euo pipefail

in=${1:?input clip}
out=${2:?output path without extension}
focus=${3:-}
width=${WIDTH:-1600}
crf=${CRF:-27}
fps=${FPS:-30}

mkdir -p "$(dirname "$out")"

# -g 1: a keyframe every frame, so any seek lands on a full picture (no judder).
# -bf 0: no B-frames. yuv420p + high profile: plays everywhere, iOS included.
common=(-an -c:v libx264 -preset slow -crf "$crf" -g 1 -bf 0 -profile:v high
        -pix_fmt yuv420p -movflags +faststart -r "$fps")

ffmpeg -y -loglevel error -i "$in" -vf "scale=${width}:-2:flags=lanczos" "${common[@]}" "$out.mp4"
ffmpeg -y -loglevel error -i "$out.mp4" -frames:v 1 -q:v 3 "$out.jpg"

if [[ -n "$focus" ]]; then
  # 9:16 crop centred on the focus point, clamped to the frame.
  crop="crop=ih*9/16:ih:min(max(iw*${focus}-ih*9/32\,0)\,iw-ih*9/16):0"
  ffmpeg -y -loglevel error -i "$in" -vf "${crop},scale=720:1280:flags=lanczos" "${common[@]}" "$out-portrait.mp4"
  ffmpeg -y -loglevel error -i "$out-portrait.mp4" -frames:v 1 -q:v 3 "$out-portrait.jpg"
fi

for f in "$out".mp4 "$out"-portrait.mp4; do
  [[ -f $f ]] || continue
  mb=$(( $(stat -c%s "$f" 2>/dev/null || stat -f%z "$f") / 1048576 ))
  notI=$(ffprobe -v error -select_streams v -show_entries frame=pict_type -of default=nw=1:nk=1 "$f" | grep -vc '^I' || true)
  if (( notI == 0 )); then echo "$f: ${mb} MB, every frame a keyframe"
  else echo "$f: ${mb} MB, ERROR: ${notI} frames are not keyframes" >&2; exit 1; fi
  (( mb <= 8 )) || echo "  warning: over 8 MB. Shorten the clip, lower WIDTH or raise CRF." >&2
done
