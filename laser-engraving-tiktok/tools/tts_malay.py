#!/usr/bin/env python3
"""Generate the Malay voiceover with Malaysian F5-TTS v3 (mesolitica, CC-BY-NC-4.0).

Voice: cloned from mesolitica's public "husein" demo sample (deep male, median pitch ~109 Hz).
Usage:  python3 tools/tts_malay.py <ckpt.pt> <ref.wav> [line_id ...]
Writes assets/vo/ms/<line_id>.wav (24 kHz mono, trimmed, -16 LUFS).
"""
import os
import subprocess
import sys

LINES = {
    # Written the way a Malaysian narrator says it: English tech words stay English,
    # "F1" -> "F one", "SVG" -> "S V G", "AI" -> "A I", "EzCad" -> "Easy Cad".
    # Version 2: detailed tutorial (~2:50), structure follows the lecturer's demo
    # (snap photo -> Google Gemini "sketch line" + remove background -> edit -> laser).
    "h1": "Ini asalnya cuma gambar dalam phone. Sekarang, dah terukir atas brass.",
    "o1": "Untuk subjek Surface Aesthetics of Machined Component, saya ukir gambar atas tray brass, guna mesin laser.",
    "o2": "Ada empat langkah. Lakaran A I, Illustrator, Easy Cad, dan akhir sekali, laser.",
    "a1": "Langkah pertama. Snap gambar guna phone. Pastikan subjek jelas, dan cahaya cukup.",
    "a2": "Lepas tu, masukkan gambar dalam Google Gemini. Akaun percuma pun boleh.",
    "a3": "Bagi prompt, contohnya: tukarkan gambar ni jadi sketch line hitam putih, dan buang background.",
    "a4": "Buang background tu penting, sebab laser cuma perlukan garisan yang ringkas, bukan gambar yang complicated.",
    "a5": "A I boleh hasilkan banyak versi. Pilih yang paling cantik, dan download.",
    "i1": "Langkah kedua. Buka lakaran tu dalam Adobe Illustrator, dan buka panel Image Trace.",
    "i2": "Set mode kepada Black and White. Threshold tentukan berapa banyak bahagian yang jadi hitam.",
    "i3": "Naikkan Noise untuk buang titik-titik kecil, supaya hasil laser lebih bersih.",
    "i4": "Kemudian, laraskan stroke untuk tetapkan ketebalan garisan. Kalau terlalu nipis, ukiran nanti tak jelas.",
    "i5": "Lepas trace, klik Expand, supaya lakaran tu jadi vector sepenuhnya.",
    "s1": "Seterusnya, pergi File, Save As, dan pilih format S V G.",
    "s2": "Simpan dalam pendrive, untuk bawa ke komputer mesin laser. S V G ni fail vector, jadi garisan kekal tajam walaupun saiz diubah.",
    "e1": "Langkah ketiga. Buka perisian Easy Cad, di komputer mesin laser.",
    "e2": "Pergi File, Import Vector File, dan pilih fail S V G tadi. Ada preview, jadi senang nak pastikan fail yang betul.",
    "e3": "Lakaran akan muncul dalam workspace. Ubah saiz dan kedudukan, supaya muat dalam kawasan tray.",
    "e4": "Kemudian, periksa parameter pen, macam speed dan power, ikut jenis bahan.",
    # Parameter marking (footage: "parameters marking lazer.mov"), values read off the EzCad panel
    "p1": "Ini parameter yang saya guna untuk tray brass ni.",
    "p2": "Speed empat ratus milimeter sesaat, power lima puluh peratus, dan frequency dua puluh kilohertz.",
    "p3": "Untuk Mark Loop, saya letak satu. Maksudnya, laser tanda sekali sahaja.",
    "p4": "Laser On T C tiga ratus, Laser Off T C seratus, End T C tiga ratus, dan Polygon T C seratus mikrosaat. Ni delay masa laser hidup dan padam, biasanya biar default.",
    "p5": "Kalau nak ukiran lebih jelas, perlahankan speed atau naikkan power sedikit, dan cuba dulu atas bahan lebihan.",
    "t1": "Langkah keempat. Letak tray brass atas jig, dan pastikan dia tak bergerak masa laser berjalan.",
    "t2": "Pastikan juga jarak fokus betul, antara kepala laser dengan permukaan tray.",
    "t3": "Dan yang paling penting, pakai cermin mata keselamatan laser.",
    "f1": "Tekan F one untuk Light. Mesin akan tunjuk outline lampu merah atas tray, tanpa tembak laser.",
    "f2": "Guna outline ni untuk selaraskan kedudukan. Kalau tak tepat, laraskan tray, dan tekan F one sekali lagi.",
    "m1": "Bila dah puas hati, tekan F two untuk Mark. Laser akan mula mengukir, ikut garisan lakaran.",
    "m2": "Masa proses berjalan, jangan sentuh tray, dan jangan tengok terus pada cahaya laser.",
    "m3": "Kalau nak ukiran lebih dalam, boleh ulang mark beberapa kali.",
    "r1": "Siap! Dari sekeping gambar dalam phone, jadi tray brass yang diukir dengan laser.",
    "r2": "Ringkasnya: lakaran A I, Image Trace dan S V G, import ke Easy Cad, F one untuk preview, dan F two untuk mark.",
    "r3": "Nak cuba ukir gambar sendiri? Komen kat bawah!",
}
REF_TEXT = (
    "IC saya adalah, sembilan enam, kosong tiga, satu empat, one, one, one, one, "
    "A, B, C, D, and yes, what can I help you sir?"
)
SPEED = {}
SEED = {"a1": 23, "e4": 11, "r3": 5, "p3": 3}  # re-takes after a Whisper check (default seed 7)


DEEPEN = "rubberband=pitch=0.93:formant=preserved:pitchq=quality"  # ~-1.3 semitones, deeper but natural


def deepen(path):
    """Second pass, run after generation: lower the pitch slightly, re-level to -16 LUFS."""
    tmp = path + ".tmp.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-af",
                    DEEPEN + ",loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "1", tmp], check=True)
    os.replace(tmp, path)


def main():
    if sys.argv[1] == "--deepen":
        for p in sys.argv[2:]:
            deepen(p)
        return
    ckpt, ref = sys.argv[1], sys.argv[2]
    only = sys.argv[3:]
    from f5_tts.api import F5TTS

    tts = F5TTS(model="F5TTS_v1_Base", ckpt_file=ckpt, device="cpu")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "assets/vo/ms")
    os.makedirs(out_dir, exist_ok=True)
    for lid, text in LINES.items():
        if only and lid not in only:
            continue
        out = os.path.join(out_dir, f"{lid}.wav")
        if os.path.exists(out) and not only:
            continue
        raw = os.path.join(out_dir, f".raw_{lid}.wav")
        tts.infer(ref_file=ref, ref_text=REF_TEXT, gen_text=text, file_wave=raw,
                  nfe_step=32, cfg_strength=2, speed=SPEED.get(lid, 1.0), seed=SEED.get(lid, 7), remove_silence=False)
        out = os.path.join(out_dir, f"{lid}.wav")
        # trim head/tail silence, warm low end a touch, level to -16 LUFS
        af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
              "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse,"
              + DEEPEN + ",highpass=f=60,bass=g=2.5:f=140,"
              "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
              "loudnorm=I=-16:TP=-1.5:LRA=9")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", af,
                        "-ar", "48000", "-ac", "1", out], check=True)
        os.remove(raw)
        d = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", out]).decode().strip()
        print(lid, d, flush=True)


if __name__ == "__main__":
    main()
