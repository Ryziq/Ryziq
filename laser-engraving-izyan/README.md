# laser-engraving-izyan

Edit TikTok (9:16, ~1:30, 60 fps): tutorial mesin laser engraving oleh Muhammad Izyan Safwan. Suara asal dari `UTEM 2.m4a`
diselaraskan dengan setiap babak, sari kata BM, motion graphics HyperFrames (gaya sama dengan `../laser-engraving-tiktok`).

- Skrip, struktur, perkara untuk disemak: [`SCRIPT.md`](SCRIPT.md)
- Senarai potongan (satu sumber kebenaran): `tools/edl.py`

## Cara bina semula
Perlu: Node 22+, FFmpeg, Python 3 + numpy, `pip install faster-whisper`.

```bash
python3 tools/cuts.py /path/ke/folder-UTEM-2      # -> assets/base.mp4 + assets/base_audio.wav + tools/map.json
# word timestamps untuk sari kata: Whisper (medium, ms) atas assets/base_audio.wav -> tools/words/base.json
python3 tools/build.py                            # -> index.html, compositions/mg.html, compositions/captions.html
npx hyperframes@0.9.102 check
npx hyperframes@0.9.102 render -q draft -o preview.mp4
# final: python3 tools/build.py --final && npx hyperframes@0.9.102 render -q delivery --fps 60 -o master.mp4
```

SFX: Pixabay Content License (`assets/sfx/CREDITS.md`). GSAP dibundle dalam `assets/vendor/`.
