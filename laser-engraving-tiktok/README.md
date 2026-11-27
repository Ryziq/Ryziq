# laser-engraving-tiktok

Edit TikTok (9:16, ~2:37) untuk tugasan **BMIM3224 Surface Aesthetics of Machined Component**: tutorial laser engraving dari gambar → AI sketch (Google Gemini) → Illustrator (Image Trace, SVG) → EzCad → F1 lampu merah → F2 mark.
Dibina guna [HyperFrames](https://hyperframes.heygen.com) (HTML → video). Versi 2: VO, sari kata dan teks dalam Bahasa Melayu.

- **Skrip, rujukan lecturer, apa yang perlu disemak:** [`SCRIPT.md`](SCRIPT.md)
- **Masa setiap bahagian / shot / cue:** `tools/timeline.json` (dijana)
- **Frame preview:** `preview/storyboard_v2.jpg`

## Cara bina semula

Perlu: Node 22+, FFmpeg (dengan rubberband), Python 3, `pip install f5-tts faster-whisper`.

```bash
# 1. Potong footage asal (IMG_6902/6903/6904.MOV, IMG_6905.JPG)
tools/prepare_clips.sh /path/ke/folder-footage

# 2. Suara BM (Malaysian F5-TTS v3, mesolitica, CC-BY-NC-4.0), satu fail setiap baris
#    ckpt: hf://mesolitica/Malaysian-F5-TTS-v3/checkpoints/model_220000.pt
#    ref : sampel "husein" dari mesolitica/Malaysian-TTS-0.6B-v1 (24 kHz mono)
python3 tools/tts_malay.py <ckpt.pt> <ref.wav>          # semua baris
python3 tools/tts_malay.py <ckpt.pt> <ref.wav> a1 e4     # ulang baris tertentu
#    lepas tu kemas kini assets/vo/ms/words.json (word timestamps Whisper untuk setiap baris)

# 3. Jana index.html + compositions/ (scene template dalam tools/scenes/)
python3 tools/build_edit.py

# 4. Semak, kemudian preview resolusi rendah
npx hyperframes@0.9.102 check
npx hyperframes@0.9.102 render -q draft -o preview.mp4
```

## Render FINAL (dah dibuat)

1. Semak `INTRO_PROGRAMME` dalam `tools/edl.py` ("BMIM, FTKIP, UTeM").
2. Gambar asal (muka di-blur) ada di `assets/stills/photo_original.jpg`, dipakai dalam hook dan Langkah 1.
3. `python3 tools/build_edit.py --final` (buang badge + label preview)
4. `npx hyperframes@0.9.102 render -q delivery -o master.mp4`
5. Export TikTok: H.264 CRF 19 (max 9 Mbps), audio loudnorm ke ~−14 LUFS / −1.5 dBTP → `final/TikTok_Laser_Engraving_BMIM3224_Haziq_FINAL.mp4`

SFX: Pixabay Content License (`assets/sfx/CREDITS.md`). GSAP dibundle dalam `assets/vendor/`.
