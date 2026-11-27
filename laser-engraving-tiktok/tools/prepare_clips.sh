#!/usr/bin/env bash
# Cut the raw footage into the segments listed in tools/edl.py (SOURCES).
#
# Usage:  tools/prepare_clips.sh /path/to/raw-footage-folder
#   The folder must contain IMG_6902.MOV, IMG_6903.MOV, IMG_6904.MOV, IMG_6905.JPG and
#   "parameters marking lazer.mov" (EzCad Mark parameter panel; source id PARAMS).
# Output: assets/clips/<id>.mp4 (1080x1920, 30 fps, keyframe every 1 s) and assets/stills/*.jpg
set -euo pipefail

RAW="${1:?give the folder that holds IMG_6902.MOV / IMG_6903.MOV / IMG_6904.MOV / IMG_6905.JPG}"
cd "$(dirname "$0")/.."
mkdir -p assets/clips assets/stills

python3 -c '
import sys; sys.path.insert(0, "tools"); import edl
for k, (src, a, b) in edl.SOURCES.items(): print(k, src, a, b)
' | while read -r id src tin tout; do
  out="assets/clips/${id}.mp4"
  dur=$(python3 -c "print(round($tout-$tin,3))")
  af="anull"
  case "$id" in
    intro_*) af="highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" ;;  # speech: clean + level to the VO
    f2_sparks|hook_c) af="loudnorm=I=-20:TP=-1.5:LRA=11" ;;                      # let the laser buzz be heard
  esac
  file="$RAW/$src.MOV"
  [ "$src" = "PARAMS" ] && file="$RAW/parameters marking lazer.mov"
  echo "-> $out  ($src $tin-$tout, ${dur}s)"
  # clips without sound get a silent track so every clip has the same layout
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$file" | grep -q .; then
    ain=(); amap=(-map 0:a:0)
  else
    ain=(-f lavfi -t "$dur" -i anullsrc=r=48000:cl=stereo); amap=(-map 1:a:0)
  fi
  ffmpeg -nostdin -v error -y -ss "$tin" -t "$dur" -i "$file" "${ain[@]}" \
    -map 0:v:0 "${amap[@]}" \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 20 -g 30 -keyint_min 30 -sc_threshold 0 \
    -af "$af" -c:a aac -b:a 160k -ac 2 -ar 48000 -movflags +faststart "$out"
done

# Stills: the finished tray photo, and the AI sketch (screen frame + crop for the cards).
ffmpeg -nostdin -v error -y -i "$RAW/IMG_6905.JPG" -vf "scale=1080:-2" -q:v 3 assets/stills/tray_final.jpg
ffmpeg -nostdin -v error -y -ss 1.5 -i "$RAW/IMG_6903.MOV" -frames:v 1 -vf "scale=1080:1920" -q:v 3 assets/stills/sketch_screen.jpg
ffmpeg -nostdin -v error -y -i assets/stills/sketch_screen.jpg -vf "crop=690:920:195:600,scale=660:880,eq=contrast=1.15:brightness=0.03" -q:v 3 assets/stills/sketch_crop.jpg
echo "done"
