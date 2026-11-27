#!/usr/bin/env bash
# Cut the raw iPhone footage into the exact segments the edit uses.
#
# Usage:  tools/prepare_clips.sh /path/to/raw-footage-folder
#   The folder must contain IMG_6902.MOV, IMG_6903.MOV and IMG_6905.JPG
#   (IMG_6904.MOV is not used: it repeats the EzCad file browsing).
#
# Output: assets/clips/*.mp4  (1080x1920, 30 fps, keyframe every 1 s so
#         HyperFrames can seek them) and assets/stills/*.jpg
set -euo pipefail

RAW="${1:?give the folder that holds IMG_6902.MOV / IMG_6903.MOV / IMG_6905.JPG}"
cd "$(dirname "$0")/.."
mkdir -p assets/clips assets/stills

# id | source | in (s) | out (s) | what it shows
SEGMENTS=$(cat <<'EOF'
hook_a   IMG_6903 109.20 109.80  finished tray in hand (thumbnail frame)
hook_b   IMG_6903  20.00  21.50  traced sketch, blue selection
hook_c   IMG_6903  94.00  95.00  laser sparks close-up
hook_d   IMG_6903 109.80 111.10  finished tray in hand
intro_a  IMG_6902   0.00   2.84  "Assalamualaikum, nama saya ... bin Azman"
intro_b  IMG_6902   7.30  10.60  "Dalam video ini saya akan menunjukkan cara menggunakan mesin laser"
s1_ai    IMG_6903   0.00   2.90  AI line sketch open in Illustrator
s2_a     IMG_6903   3.40   9.40  Image Trace panel (black & white, threshold, stroke)
s2_b     IMG_6903  21.90  23.90  traced result
s3_a     IMG_6903   9.80  12.60  File menu > Save a Copy
s3_b     IMG_6903  15.90  18.25  Save as type: SVG
s4_a     IMG_6903  25.60  27.60  EzCad File menu
s4_b     IMG_6903  32.60  34.60  EzCad import dialog (file preview)
s4_c     IMG_6903  37.60  39.45  design placed in EzCad workspace
s5_a     IMG_6903  45.80  47.60  brass tray placed on the jig
s5_b     IMG_6903  90.80  92.60  "Warning laser" sign
s6_a     IMG_6903  56.00  58.20  EzCad "Lighting..." (F1 red light)
s6_b     IMG_6903  63.60  67.50  red light preview on the tray
s7_a     IMG_6903  41.50  43.50  EzCad Light(F1) / Mark(F2) buttons
s7_b     IMG_6903  92.90  98.40  laser marking, sparks (F2)
s8_a     IMG_6903 107.60 111.60  result: tray in hand
EOF
)

while read -r id src tin tout _; do
  [ -z "$id" ] && continue
  out="assets/clips/${id}.mp4"
  dur=$(python3 -c "print(round($tout-$tin,3))")
  echo "-> $out  ($src $tin-$tout, ${dur}s)"
  ffmpeg -nostdin -v error -y -ss "$tin" -t "$dur" -i "$RAW/$src.MOV" \
    -map 0:v:0 -map 0:a:0 \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 20 -g 30 -keyint_min 30 -sc_threshold 0 \
    -c:a aac -b:a 160k -ac 2 -ar 48000 -movflags +faststart "$out"
done <<< "$SEGMENTS"

# Audio clean-up where the clip's own sound matters:
#  - the intro speech: cut rumble, reduce room noise, level it to the VO (-16 LUFS)
#  - the laser shot: bring the laser buzz up so the "let it play" moment is heard (-20 LUFS)
fix_audio() {
  local id="$1" af="$2" tmp="assets/clips/.tmp_${1}.mp4"
  ffmpeg -nostdin -v error -y -i "assets/clips/$id.mp4" -c:v copy -af "$af" \
    -c:a aac -b:a 160k -ac 2 -ar 48000 -movflags +faststart "$tmp"
  mv "$tmp" "assets/clips/$id.mp4"
  echo "-> audio fixed: $id"
}
fix_audio intro_a "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11"
fix_audio intro_b "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11"
fix_audio s7_b "loudnorm=I=-20:TP=-1.5:LRA=11"

# Stills: the finished tray photo, and a clean frame of the AI sketch.
ffmpeg -nostdin -v error -y -i "$RAW/IMG_6905.JPG" -vf "scale=1080:-2" -q:v 3 assets/stills/tray_final.jpg
ffmpeg -nostdin -v error -y -ss 1.5 -i "$RAW/IMG_6903.MOV" -frames:v 1 -vf "scale=1080:1920" -q:v 3 assets/stills/sketch_screen.jpg
echo "done"
