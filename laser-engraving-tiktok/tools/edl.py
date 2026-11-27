"""Edit decision list, version 2: detailed Malay tutorial (~2:50).

The VOICE is the clock. Each section lists its voice lines (assets/vo/ms/<id>.wav); the
section lasts as long as its lines + gaps, and its shots are stretched (playback rate) to
fill it. Motion-graphic cues point at a WORD in a voice line, so a label lands exactly when
that word is spoken (word times from Whisper, assets/vo/ms/words.json).

`python3 tools/build_edit.py` turns this into index.html + compositions/*.html
(scene templates live in tools/scenes/).
"""

FPS = 30
VO_DIR = "assets/vo/ms"
NAME = "Mohamad Haziq Fikri bin Azman"
COURSE = "BMIM3224 Surface Aesthetics of Machined Component"
INTRO_PROGRAMME = "BMIM, FTKIP, UTeM"  # Whisper heard "MIM FTK-18 UTeM"; FTKIP = the faculty

# Raw footage segments (cut by tools/prepare_clips.sh): id -> (source, in, out)
SOURCES = {
    "hook_a": ("IMG_6903", 109.20, 109.80),
    "hook_b": ("IMG_6903", 20.00, 21.50),
    "hook_c": ("IMG_6903", 94.00, 95.00),
    "hook_d": ("IMG_6903", 109.80, 111.10),
    "intro_a": ("IMG_6902", 0.00, 6.10),
    "intro_b": ("IMG_6902", 7.25, 10.60),
    "il_open": ("IMG_6903", 0.00, 2.90),     # AI sketch opened in Illustrator
    "il_panel": ("IMG_6903", 3.40, 9.40),    # Image Trace panel
    "il_traced": ("IMG_6903", 19.90, 24.00), # traced result (blue selection)
    "sv_menu": ("IMG_6903", 9.60, 12.60),    # File > Save
    "sv_dialog": ("IMG_6903", 15.60, 19.90), # Save as type: SVG, USB drive
    "ez_menu": ("IMG_6903", 24.50, 28.00),   # EzCad File menu
    "ez_import": ("IMG_6903", 31.00, 37.60), # Import dialog with previews
    "ez_placed": ("IMG_6903", 37.60, 41.50), # design in the workspace
    "ez_params": ("IMG_6903", 41.50, 44.00), # Light(F1)/Mark(F2) + parameters
    "ez_pens": ("IMG_6903", 50.00, 51.80),   # pen list
    "par": ("PARAMS", 0.30, 18.90),          # EzCad Mark parameter panel (cursor points at each field)
    "st_tray": ("IMG_6903", 45.80, 47.60),   # tray onto the jig
    "st_head": ("IMG_6903", 52.00, 55.00),   # laser head above the tray (focus)
    "st_goggles": ("IMG_6904", 4.00, 5.90),  # safety glasses on the desk
    "st_warn": ("IMG_6903", 90.80, 92.60),   # "Warning laser" sign
    "f1_screen": ("IMG_6903", 56.00, 58.20), # EzCad "Lighting..."
    "f1_tray": ("IMG_6903", 63.60, 74.00),   # red light on the tray
    "f2_screen": ("IMG_6903", 75.00, 79.50), # EzCad "Marking..."
    "f2_prog": ("IMG_6903", 80.00, 89.50),   # engraving appears
    "f2_sparks": ("IMG_6903", 92.90, 98.40), # sparks (real laser sound)
    "rs_hand": ("IMG_6903", 106.40, 111.60), # open and hold the result
}
STILLS = {"tray": "assets/stills/tray_final.jpg"}

# Sections in order. vo: (line id, gap BEFORE it in s). shots: (source id | "card" | "still:<id>", weight)
# fixed: section length in s (otherwise lead + voice + tail). exact: shots play at their own length.
# anchors: {shot: "<vo line>[+offset]"} = that shot starts when the line starts (picture follows the words).
SECTIONS = [
    dict(id="hook", fixed=4.40, lead=0.15, vo=[("h1", 0)],
         shots=[("hook_a", 0.6), ("hook_b", 1.5), ("hook_c", 1.0), ("hook_d", 1.3)], exact=True),
    dict(id="intro", fixed=9.45, vo=[], shots=[("intro_a", 6.10), ("intro_b", 3.35)], exact=True),
    dict(id="overview", lead=0.3, tail=1.2, vo=[("o1", 0), ("o2", 0.35)], shots=[("still:tray", 1)]),
    dict(id="ai", lead=0.3, tail=0.4, vo=[("a1", 0), ("a2", 0.35), ("a3", 0.35), ("a4", 0.35), ("a5", 0.35)],
         shots=[("card", 1)]),
    dict(id="trace", lead=0.2, tail=0.4, vo=[("i1", 0), ("i2", 0.3), ("i3", 0.3), ("i4", 0.3), ("i5", 0.3)],
         shots=[("il_open", 2.9), ("il_panel", 9.0), ("il_traced", 7.0)], anchors={"il_panel": "i1+2.0", "il_traced": "i4"}),
    dict(id="svg", lead=0.2, tail=0.4, vo=[("s1", 0), ("s2", 0.3)], shots=[("sv_menu", 3.0), ("sv_dialog", 4.3)]),
    dict(id="ezcad", lead=0.2, tail=0.4, vo=[("e1", 0), ("e2", 0.3), ("e3", 0.3)],  # e4 ("periksa parameter pen") replaced by the param section
         shots=[("ez_menu", 3.5), ("ez_import", 6.6), ("ez_placed", 3.9), ("ez_params", 2.5), ("ez_pens", 1.8)]),
    dict(id="param", lead=0.2, tail=0.5, vo=[("p1", 0), ("p2", 0.3), ("p3", 0.3), ("p4", 0.3), ("p5", 0.35)],
         shots=[("par", 1)]),
    dict(id="setup", lead=0.2, tail=0.4, vo=[("t1", 0), ("t2", 0.3), ("t3", 0.3)],
         shots=[("st_tray", 2.4), ("st_head", 3.0), ("st_goggles", 1.8), ("st_warn", 1.8)],
         anchors={"st_head": "t2", "st_goggles": "t3"}),
    dict(id="f1", lead=0.2, tail=0.4, vo=[("f1", 0), ("f2", 0.35)], shots=[("f1_screen", 2.2), ("f1_tray", 10.4)]),
    dict(id="f2", lead=0.2, tail=2.8, vo=[("m1", 0), ("m2", 0.35), ("m3", 0.35)],
         shots=[("f2_screen", 3.5), ("f2_prog", 8.0), ("f2_sparks", 5.5)], sound_up="f2_sparks",
         anchors={"f2_prog": "m1+3.0", "f2_sparks": "m3"}),
    dict(id="result", lead=0.3, tail=0.9, vo=[("r1", 0), ("r2", 0.4), ("r3", 0.4)],
         shots=[("rs_hand", 5.0), ("still:tray", 8.0)]),
]
AMBIENT_VOLUME = 0.18   # lab sound under the voice
SILENT_SHOTS = {"par"}  # footage recorded without sound: played muted
SOUND_UP_VOLUME = 1.0   # the real laser sound when it's let through
RATE_RANGE = (0.3, 1.6)

# Push-ins: shot id -> (transform-origin, from scale, to scale)
MOVES = {
    "hook_b": ("50% 45%", 1.00, 1.08), "hook_d": ("50% 50%", 1.15, 1.00),
    "intro_b": ("40% 32%", 1.12, 1.12), "still:tray": ("50% 55%", 1.06, 1.18),
    "il_panel": ("62% 50%", 1.00, 1.20), "sv_dialog": ("40% 70%", 1.08, 1.22),
    "ez_placed": ("50% 50%", 1.00, 1.10), "ez_params": ("18% 88%", 1.00, 1.60),
    "st_head": ("50% 50%", 1.00, 1.10), "f1_tray": ("50% 100%", 1.22, 1.30),
    "f2_prog": ("50% 50%", 1.00, 1.12), "rs_hand": ("50% 50%", 1.00, 1.08),
    "par": ("62% 45%", 1.00, 1.10),
}

# Motion-graphic cues: scene -> {cue: (vo line, word, nth match)}. Alternatives with "|".
CUES = {
    "hook": {},
    "intro": {},
    "overview": {"course": ("o1", "Surface", 1), "s1": ("o2", "Lakaran", 1), "s2": ("o2", "Illustrator", 1),
                 "s3": ("o2", "Easy|EzCad|Cad|Easycad", 1), "s4": ("o2", "laser", 1)},
    "ai": {"snap": ("a1", "Snap", 1), "jelas": ("a1", "jelas", 1), "cahaya": ("a1", "cahaya", 1),
           "gemini": ("a2", "Gemini", 1), "percuma": ("a2", "percuma", 1),
           "prompt": ("a3", "prompt", 1), "buang": ("a4", "Buang", 1), "ringkas": ("a4", "ringkas", 1),
           "versi": ("a5", "versi", 1), "pilih": ("a5", "Pilih", 1), "download": ("a5", "download", 1)},
    "trace": {"illustrator": ("i1", "Illustrator", 1), "imagetrace": ("i1", "Image", 1),
              "bw": ("i2", "Black", 1), "threshold": ("i2", "Threshold", 1), "noise": ("i3", "Noise", 1),
              "stroke": ("i4", "stroke", 1), "nipis": ("i4", "nipis", 1), "expand": ("i5", "Expand", 1)},
    "svg": {"file": ("s1", "File", 1), "svg": ("s1", "SVG|S", 1), "pendrive": ("s2", "pendrive|pen", 1),
            "vector": ("s2", "vector|vektor", 1)},
    "ezcad": {"ezcad": ("e1", "Easy|EzCad|Cad|Easycad", 1), "import": ("e2", "Import", 1),
              "preview": ("e2", "preview", 1), "ubah": ("e3", "Ubah", 1)},
    "param": {"p_speed": ("p2", "Speed", 1), "p_power": ("p2", "power", 1), "p_freq": ("p2", "frequency|frekuensi", 1),
              "p_loop": ("p3", "Loop|Mark", 1), "p_on": ("p4", "On", 1), "p_off": ("p4", "Off", 1),
              "p_end": ("p4", "End|ntc300|ntc", 1), "p_poly": ("p4", "Polygon|poligon", 1), "p_delay": ("p4", "delay", 1),
              "p_tip": ("p5", "jelas", 1), "p_scrap": ("p5", "lebihan", 1)},
    "setup": {"jig": ("t1", "jig", 1), "fokus": ("t2", "fokus", 1), "safety": ("t3", "cermin", 1)},
    "f1": {"key": ("f1", "F1|F|one", 1), "outline": ("f1", "outline", 1), "tanpa": ("f1", "tanpa", 1),
           "selaras": ("f2", "selaraskan", 1), "lagi": ("f2", "sekali", 1)},
    "f2": {"key": ("m1", "F2|F|two", 1), "ukir": ("m1", "mengukir", 1), "jangan": ("m2", "jangan", 1),
           "ulang": ("m3", "ulang", 1)},
    "result": {"gambar": ("r1", "gambar", 1), "brass": ("r1", "brass", 1),
               "rc1": ("r2", "lakaran", 1), "rc2": ("r2", "Image", 1), "rc3": ("r2", "import", 1),
               "rc4": ("r2", "preview", 1), "rc5": ("r2", "mark", 1), "komen": ("r3", "Komen", 1)},
}

# Captions per voice line ("~" = spoken but not captioned). **word** = gold keyword.
CAPTIONS = {
    "o1": ["Untuk subjek **Surface Aesthetics**", "**of Machined Component,**", "saya ukir gambar atas **tray brass,**", "guna **mesin laser.**"],
    "o2": ["Ada **empat langkah.**", "**Lakaran AI, Illustrator,**", "**EzCad,** dan akhir sekali, **laser.**"],
    "a1": ["~Langkah pertama.", "**Snap gambar** guna phone.", "Pastikan subjek **jelas,**", "dan **cahaya cukup.**"],
    "a2": ["Lepas tu, masukkan gambar", "dalam **Google Gemini.**", "Akaun **percuma** pun boleh."],
    "a3": ["Bagi **prompt,** contohnya:", "tukarkan gambar ni jadi", "**sketch line** hitam putih,", "dan **buang background.**"],
    "a4": ["**Buang background** tu penting,", "sebab laser cuma perlukan", "**garisan yang ringkas,**", "bukan gambar yang complicated."],
    "a5": ["AI boleh hasilkan **banyak versi.**", "Pilih yang paling cantik,", "dan **download.**"],
    "i1": ["~Langkah kedua.", "Buka lakaran tu dalam", "**Adobe Illustrator,**", "dan buka panel **Image Trace.**"],
    "i2": ["Set mode kepada **Black and White.**", "**Threshold** tentukan", "berapa banyak bahagian", "yang jadi hitam."],
    "i3": ["Naikkan **Noise**", "untuk buang titik-titik kecil,", "supaya hasil laser lebih bersih."],
    "i4": ["Kemudian, laraskan **stroke**", "untuk tetapkan **ketebalan garisan.**", "Kalau terlalu nipis,", "ukiran nanti tak jelas."],
    "i5": ["Lepas trace, klik **Expand,**", "supaya lakaran tu", "jadi **vector** sepenuhnya."],
    "s1": ["Seterusnya, pergi **File, Save As,**", "dan pilih format **SVG.**"],
    "s2": ["Simpan dalam **pendrive,**", "untuk bawa ke komputer mesin laser.", "**SVG** ni fail **vector,**", "jadi garisan kekal tajam", "walaupun saiz diubah."],
    "e1": ["~Langkah ketiga.", "Buka perisian **EzCad,**", "di komputer mesin laser."],
    "e2": ["Pergi **File, Import Vector File,**", "dan pilih fail **SVG** tadi.", "Ada **preview,**", "jadi senang nak pastikan fail yang betul."],
    "e3": ["Lakaran akan muncul dalam workspace.", "**Ubah saiz dan kedudukan,**", "supaya muat dalam kawasan tray."],
    "e4": ["Kemudian, periksa **parameter pen,**", "macam **speed** dan **power,**", "ikut jenis bahan."],
    "p1": ["Ini **parameter** yang saya guna", "untuk tray brass ni."],
    "p2": ["**Speed 400 mm/s,**", "**power 50%,**", "dan **frequency 20 kHz.**"],
    "p3": ["Untuk **Mark Loop,** saya letak **1.**", "Maksudnya, laser tanda sekali sahaja."],
    "p4": ["**Laser On TC 300,**", "**Laser Off TC 100,**", "**End TC 300,**", "dan **Polygon TC 100** mikrosaat.", "Ni delay masa laser hidup dan padam,", "biasanya biar **default.**"],
    "p5": ["Kalau nak ukiran **lebih jelas,**", "**perlahankan speed**", "atau **naikkan power** sedikit,", "dan cuba dulu atas **bahan lebihan.**"],
    "t1": ["~Langkah keempat.", "Letak **tray brass** atas **jig,**", "dan pastikan dia tak bergerak", "masa laser berjalan."],
    "t2": ["Pastikan juga **jarak fokus** betul,", "antara kepala laser", "dengan permukaan tray."],
    "t3": ["Dan yang paling penting,", "pakai **cermin mata keselamatan laser.**"],
    "f1": ["Tekan **F1** untuk **Light.**", "Mesin akan tunjuk **outline lampu merah**", "atas tray,", "**tanpa tembak laser.**"],
    "f2": ["Guna outline ni", "untuk **selaraskan kedudukan.**", "Kalau tak tepat, laraskan tray,", "dan tekan **F1** sekali lagi."],
    "m1": ["Bila dah puas hati,", "tekan **F2** untuk **Mark.**", "Laser akan mula mengukir,", "ikut garisan lakaran."],
    "m2": ["Masa proses berjalan,", "**jangan sentuh tray,**", "dan **jangan tengok terus**", "pada cahaya laser."],
    "m3": ["Kalau nak ukiran **lebih dalam,**", "boleh **ulang mark** beberapa kali."],
    "r1": ["**Siap!**", "Dari sekeping gambar dalam phone,", "jadi **tray brass**", "yang diukir dengan laser."],
    "r2": ["Ringkasnya:", "**lakaran AI,**", "**Image Trace** dan **SVG,**", "import ke **EzCad,**", "**F1** untuk preview,", "dan **F2** untuk mark."],
    "r3": ["Nak cuba ukir gambar sendiri?", "**Komen kat bawah!**"],
}
CAPTIONS_INTRO = [  # Malay subtitles over the original intro, local to the intro section
    (0.05, 0.62, "Assalamualaikum,"),
    (0.72, 2.84, "nama saya **{name}**"),
    (2.86, 6.02, "dari **{programme}.**"),
    (6.22, 7.32, "Dalam video ini,"),
    (7.32, 8.24, "saya akan menunjukkan"),
    (8.24, 9.40, "cara menggunakan **mesin laser.**"),
]

# Sound effects: (scene, cue or "start" or a shot id, offset s, file, volume)
SFX_PEAK = {
    "whoosh": 0.162, "whoosh-short": 0.162, "whoosh-cinematic": 2.503, "pop": 0.120, "click": 0.073,
    "click-soft": 0.073, "key-press": 0.076, "impact-bass-1": 0.073, "impact-bass-2": 1.986,
    "sparkle": 0.027, "ping": 0.324, "glitch-3": 1.823,
}
SFX = [
    ("hook", "start", 0.03, "impact-bass-1", 0.30), ("hook", "start", 0.60, "whoosh-short", 0.50),
    ("hook", "start", 2.10, "glitch-3", 0.55), ("hook", "start", 3.10, "whoosh", 0.50),
    ("intro", "start", 0.0, "whoosh-short", 0.45), ("intro", "start", 0.45, "pop", 0.70),
    ("overview", "start", 0.0, "whoosh", 0.45), ("overview", "s1", 0, "pop", 0.55),
    ("overview", "s2", 0, "click-soft", 0.75), ("overview", "s3", 0, "pop", 0.55), ("overview", "s4", 0, "click-soft", 0.75),
    ("ai", "start", 0.0, "whoosh", 0.45), ("ai", "snap", 0, "click", 0.8), ("ai", "gemini", 0, "pop", 0.6),
    ("ai", "prompt", 0.1, "click-soft", 0.7), ("ai", "buang", 0, "sparkle", 0.3), ("ai", "pilih", 0, "pop", 0.55),
    ("ai", "download", 0, "click", 0.8),
    ("trace", "start", 0.0, "whoosh", 0.45), ("trace", "imagetrace", 0, "click-soft", 0.8),
    ("trace", "bw", 0, "click-soft", 0.8), ("trace", "threshold", 0, "pop", 0.5), ("trace", "noise", 0, "pop", 0.5),
    ("trace", "stroke", 0, "pop", 0.55), ("trace", "expand", 0, "click", 0.8),
    ("svg", "start", 0.0, "whoosh-short", 0.40), ("svg", "file", 0, "click", 0.8), ("svg", "svg", 0, "pop", 0.65),
    ("svg", "pendrive", 0, "click-soft", 0.75),
    ("ezcad", "start", 0.0, "whoosh", 0.45), ("ezcad", "import", 0, "click", 0.8), ("ezcad", "ubah", 0, "pop", 0.55),
    ("param", "start", 0.0, "whoosh", 0.45), ("param", "p_speed", 0, "click-soft", 0.7), ("param", "p_power", 0, "click-soft", 0.7),
    ("param", "p_freq", 0, "click-soft", 0.7), ("param", "p_loop", 0, "pop", 0.5), ("param", "p_on", 0, "click-soft", 0.6),
    ("param", "p_end", 0, "click-soft", 0.6), ("param", "p_tip", 0, "pop", 0.55),
    ("setup", "start", 0.0, "whoosh", 0.45), ("setup", "fokus", 0, "click-soft", 0.75), ("setup", "safety", 0, "ping", 0.6),
    ("f1", "start", 0.0, "whoosh", 0.45), ("f1", "key", 0, "key-press", 2.5), ("f1", "outline", 0.2, "pop", 0.55),
    ("f2", "start", 0.0, "whoosh-short", 0.40), ("f2", "key", 0, "key-press", 2.5),
    ("f2", "f2_sparks", 0.0, "impact-bass-2", 0.35), ("f2", "jangan", 0, "ping", 0.5),
    ("result", "start", 0.0, "whoosh-cinematic", 0.40), ("result", "start", 0.5, "sparkle", 0.35),
    ("result", "rc1", 0, "pop", 0.5), ("result", "rc2", 0, "click-soft", 0.7), ("result", "rc3", 0, "pop", 0.5),
    ("result", "rc4", 0, "click-soft", 0.7), ("result", "rc5", 0, "pop", 0.5),
]

SECTION_LABELS = {
    "hook": "00 HOOK", "intro": "01 INTRO - audio asal + sari kata", "overview": "02 OVERVIEW 4 langkah",
    "ai": "03 LANGKAH 1 - AI (Gemini)", "trace": "04 LANGKAH 2 - Illustrator", "svg": "05 Simpan SVG",
    "ezcad": "06 LANGKAH 3 - EzCad", "param": "06b PARAMETER MARKING", "setup": "07 LANGKAH 4 - Setup + keselamatan", "f1": "08 F1 lampu merah",
    "f2": "09 F2 mark", "result": "10 HASIL + recap + CTA",
}
