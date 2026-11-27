# TikTok: Tutorial Laser Engraving (versi 2: BM, terperinci)

**Pelajar:** Mohamad Haziq Fikri bin Azman
**Subjek:** BMIM3224 Surface Aesthetics of Machined Component (FTKIP, UTeM)
**Panjang:** 2:36.9 (sasaran 2–3 min) · 9:16 (1080x1920) · 30 fps
**Status:** v4 (tambah parameter) = PREVIEW, belum render final. Final sebelum ni (v3) → `final/TikTok_Laser_Engraving_BMIM3224_Haziq_FINAL.mp4` (1080x1920, 30 fps, H.264, audio −14.7 LUFS / −1.5 dBTP). Fail video tak masuk git (terlalu besar).

**Apa yang berubah dari versi 1:**
- VO, sari kata dan semua teks atas skrin kini dalam **Bahasa Melayu**.
- Suara: AI Malaysia (Malaysian F5-TTS, mesolitica), lelaki, **dalam (deep)**, dengan pitch direndahkan sedikit.
- **Intro penuh**: nama + "dari BMIM, FTKIP, UTeM" (kenalkan program bachelor kau). Cuma senyap 1.2 s di tengah dan senyap di hujung yang dibuang.
- Lebih **terperinci**: overview 4 langkah, Langkah 1 ikut cara lecturer (snap gambar → Google Gemini, prompt "sketch line", buang background → pilih versi → download), Image Trace (Black & White, Threshold, Noise, Stroke, Expand), simpan SVG ke pendrive, EzCad (Import Vector File, preview, ubah saiz/kedudukan, parameter pen), setup (jig, jarak fokus, cermin mata keselamatan), F1, F2 (amaran keselamatan, ulang mark), recap 5 langkah.

---

## 1. Rujukan: video lecturer

TikTok **CikguHadz (@btechmachiningwelding)**, 5:59, #laserengraving. Caption video tu promosi program BTech → MPP/DPP (FTKIP UTeM). Demo dalam video:
1. Snap gambar pelajar guna phone.
2. Masukkan dalam **Google Gemini** (akaun percuma), prompt **"sketch line"** dan **buang background** ("sebab kita tak nak complicated").
3. Gemini boleh hasilkan banyak gambar (20–30), pilih yang cantik.
4. Download, edit sikit untuk laser engraver.
5. Laser mark atas plat logam.

Langkah 1 dalam video kau ikut aliran ni.

---

## 2. Skrip VO (BM): ini yang suara AI baca

| Bahagian | Baris VO |
| --- | --- |
| **Hook** | Ini asalnya cuma gambar dalam phone. Sekarang, dah terukir atas brass. |
| **Intro** | *(suara asal kau)* Assalamualaikum, nama saya Mohamad Haziq Fikri bin Azman dari BMIM, FTKIP, UTeM. Dalam video ini saya akan menunjukkan cara menggunakan mesin laser. |
| **Overview** | Untuk subjek Surface Aesthetics of Machined Component, saya ukir gambar atas tray brass, guna mesin laser. · Ada empat langkah. Lakaran AI, Illustrator, EzCad, dan akhir sekali, laser. |
| **Langkah 1: AI** | Langkah pertama. Snap gambar guna phone. Pastikan subjek jelas, dan cahaya cukup. · Lepas tu, masukkan gambar dalam Google Gemini. Akaun percuma pun boleh. · Bagi prompt, contohnya: tukarkan gambar ni jadi sketch line hitam putih, dan buang background. · Buang background tu penting, sebab laser cuma perlukan garisan yang ringkas, bukan gambar yang complicated. · AI boleh hasilkan banyak versi. Pilih yang paling cantik, dan download. |
| **Langkah 2: Illustrator** | Langkah kedua. Buka lakaran tu dalam Adobe Illustrator, dan buka panel Image Trace. · Set mode kepada Black and White. Threshold tentukan berapa banyak bahagian yang jadi hitam. · Naikkan Noise untuk buang titik-titik kecil, supaya hasil laser lebih bersih. · Kemudian, laraskan stroke untuk tetapkan ketebalan garisan. Kalau terlalu nipis, ukiran nanti tak jelas. · Lepas trace, klik Expand, supaya lakaran tu jadi vector sepenuhnya. |
| **Simpan SVG** | Seterusnya, pergi File, Save As, dan pilih format SVG. · Simpan dalam pendrive, untuk bawa ke komputer mesin laser. SVG ni fail vector, jadi garisan kekal tajam walaupun saiz diubah. |
| **Langkah 3: EzCad** | Langkah ketiga. Buka perisian EzCad, di komputer mesin laser. · Pergi File, Import Vector File, dan pilih fail SVG tadi. Ada preview, jadi senang nak pastikan fail yang betul. · Lakaran akan muncul dalam workspace. Ubah saiz dan kedudukan, supaya muat dalam kawasan tray. |
| **Parameter marking** *(baru)* | Ini parameter yang saya guna untuk tray brass ni. · Speed 400 mm/s, power 50%, dan frequency 20 kHz. · Untuk Mark Loop, saya letak 1. Maksudnya, laser tanda sekali sahaja. · Laser On TC 300, Laser Off TC 100, End TC 300, dan Polygon TC 100 mikrosaat. Ni delay masa laser hidup dan padam, biasanya biar default. · Kalau nak ukiran lebih jelas, perlahankan speed atau naikkan power sedikit, dan cuba dulu atas bahan lebihan. |
| **Langkah 4: Setup** | Langkah keempat. Letak tray brass atas jig, dan pastikan dia tak bergerak masa laser berjalan. · Pastikan juga jarak fokus betul, antara kepala laser dengan permukaan tray. · Dan yang paling penting, pakai cermin mata keselamatan laser. |
| **F1** | Tekan F1 untuk Light. Mesin akan tunjuk outline lampu merah atas tray, tanpa tembak laser. · Guna outline ni untuk selaraskan kedudukan. Kalau tak tepat, laraskan tray, dan tekan F1 sekali lagi. |
| **F2** | Bila dah puas hati, tekan F2 untuk Mark. Laser akan mula mengukir, ikut garisan lakaran. · Masa proses berjalan, jangan sentuh tray, dan jangan tengok terus pada cahaya laser. · Kalau nak ukiran lebih dalam, boleh ulang mark beberapa kali. *(lepas tu ~3 s bunyi laser sebenar)* |
| **Hasil + CTA** | Siap! Dari sekeping gambar dalam phone, jadi tray brass yang diukir dengan laser. · Ringkasnya: lakaran AI, Image Trace dan SVG, import ke EzCad, F1 untuk preview, dan F2 untuk mark. · Nak cuba ukir gambar sendiri? Komen kat bawah! |

*(Dalam fail suara, sebutan ditulis macam "Easy Cad", "S V G", "F one" supaya AI sebut betul. Sari kata tetap tulis EzCad / SVG / F1.)*

---

## 3. Footage yang dipakai (lebih banyak dari versi 1)

**Baru:** `parameters marking lazer.mov` (19 s, panel *Mark parameter* EzCad). Nilai dibaca terus dari skrin: Pen 0, Mark Loop 1, Speed 400 mm/s, Power 50 %, Frequency 20 kHz, Laser On TC 300 µs, Laser Off TC 100 µs, End TC 300 µs, Polygon TC 100 µs (param name: Default). Kad parameter sebelah panel sebenar, setiap baris menyala masa disebut.

Hampir semua bahagian IMG_6903 yang jelas kini dipakai. Bahagian skrin (Illustrator / EzCad) diperlahankan sikit (0.55–1x) supaya sempat dibaca. Yang masih dibuang: kamera kabur (58–63 s), tangan tutup kamera (~48 s), pengulangan skrin selepas marking (99–106 s). Dari IMG_6904, cuma 1.8 s shot **cermin mata keselamatan atas meja** yang dipakai (untuk baris keselamatan). Langkah 1 (Gemini) takde footage, jadi ia dibuat sepenuhnya dengan motion graphics.

---

## 4. Jadual masa, motion graphics & SFX

| Bahagian | Masa | Panjang |
| --- | --- | --- |
| Hook | 0:00.0 | 4.4 s |
| Intro (penuh, audio asal) | 0:04.4 | 9.4 s |
| Overview 4 langkah | 0:13.8 | 11.8 s |
| Langkah 1: Lakaran AI (Gemini) | 0:25.6 | 24.2 s |
| Langkah 2: Illustrator | 0:49.8 | 23.7 s |
| Simpan SVG | 1:13.5 | 10.3 s |
| Langkah 3: EzCad | 1:23.9 | 19.1 s |
| Langkah 4: Setup + keselamatan | 1:43.0 | 12.6 s |
| F1 lampu merah | 1:55.6 | 11.5 s |
| F2 mark | 2:07.0 | 15.9 s |
| Hasil + recap + CTA | 2:22.9 | 13.9 s |
| **Jumlah** | | **2:36.9** |

Masa tepat setiap shot dan cue ada dalam `tools/timeline.json` (dijana). Ringkasnya: setiap label/animasi muncul **tepat pada perkataan** yang disebut (cth. kad THRESHOLD muncul masa perkataan "Threshold"), dan setiap SFX ada sebab atas skrin (whoosh = tukar bahagian, pop/click = label keluar, key press = F1/F2 ditekan, bass impact = laser mula tembak).

---

## 5. Perlu kau semak

1. **"BMIM, FTKIP, UTeM"** dalam sari kata intro: Whisper dengar "MIM FTK-18 UTeM". Aku anggap "FTK-18" tu sebenarnya **FTKIP** (fakulti dalam video lecturer). Betulkan kalau salah.
2. **Gambar asal dah dimasukkan** (muka di-blur): dalam hook (gambar asal → scan laser → lakaran) dan Langkah 1 (phone, Gemini, sebelum/selepas). Kalau ada screenshot Gemini sebenar, boleh hantar.
3. Suara AI ni **lesen CC-BY-NC-4.0** (bukan komersial). Okay untuk assignment, bukan untuk iklan berbayar.
4. Muzik: tambah dalam app TikTok (~10–15% volume).

---

## 6. Caption TikTok (cadangan)

> Dari gambar dalam phone → tray brass diukir laser ✨ Lakaran AI (Gemini) → Illustrator Image Trace → SVG → EzCad → F1 preview, F2 mark. Tugasan BMIM3224 Surface Aesthetics of Machined Component.
> #laserengraving #lasermarking #ezcad #utem #ftkip #tvetmalaysia #fyp
