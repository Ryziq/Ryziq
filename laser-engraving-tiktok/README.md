# laser-engraving-tiktok

Edit TikTok (9:16, 60.8 s) untuk assignment laser engraving: gambar → AI sketch → Illustrator (Image Trace, SVG) → EzCad → F1 red light → F2 mark.
Dibina guna [HyperFrames](https://hyperframes.heygen.com) (HTML → video).

- **Skrip, transkrip, senarai potongan, cue MG/SFX:** [`SCRIPT.md`](SCRIPT.md)
- **Frame preview:** `preview/storyboard.jpg`

## Cara jalankan semula

Perlu: Node 22+, FFmpeg, Python 3.

```bash
# 1. Potong klip dari footage asal (IMG_6902.MOV, IMG_6903.MOV, IMG_6905.JPG)
tools/prepare_clips.sh /path/ke/folder-footage

# 2. (lepas tukar timing dalam tools/edl.py) generate semula index.html + caption
python3 tools/build_edit.py

# 3. Check, lepas tu preview dalam browser (Studio)
npx hyperframes@0.9.102 check
npx hyperframes@0.9.102 preview

# 4. Render PREVIEW resolusi rendah (ada badge preview + suara sementara)
npx hyperframes@0.9.102 render -q draft -o preview/PREVIEW_draft_full.mp4
```

## Sebelum render FINAL (belum buat lagi)

1. Tukar suara AI: letak recording kau dalam `assets/vo/guide/` guna nama fail yang sama
   (`03_step1.wav` … `11_cta.wav`; `01_hook.wav` pun), kemudian refresh `assets/vo/guide/words.json`
   (word timestamp dari Whisper) dan jalankan `python3 tools/build_edit.py`, supaya caption ikut suara kau.
2. Confirm nama / kursus dalam lower third: `VAR_VALUES` dalam `tools/build_edit.py`.
3. (pilihan) Gambar asal → `assets/stills/photo.jpg`, dan tukar `src` untuk `#ai-photo` dalam `compositions/ai.html`.
4. Tutup label preview: dalam `tools/build_edit.py` set `"enabled": false` pada host `#guides`, lepas tu build semula.
5. `npx hyperframes@0.9.102 render -q delivery -o final.mp4`

SFX: Pixabay Content License (lihat `assets/sfx/CREDITS.md`). GSAP di-bundle dalam `assets/vendor/` (CDN tak boleh dicapai dalam sesetengah environment).
