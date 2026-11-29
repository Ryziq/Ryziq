"""Edit decision list - the single source of truth for this edit.

Source footage (Google Drive folder "UTEM 2"):
  main = IMG_6998.MOV   one continuous 2:18 take (intro -> Illustrator -> EzCad -> laser -> result)
  b    = IMG_1219.MOV   10 s beauty shot of the finished tray
  mic  = "UTEM 2.m4a"   clean lapel/phone-mic recording of the SAME take as IMG_6998.
                         Measured by cross-correlation: mic_time = video_time + MIC_OFFSET (constant over 0-88 s).

Every SEGMENT is cut from the video and from its audio at the SAME source times, so the voice always
matches the picture. All times below are IMG_6998 / IMG_1219 video times in seconds.
"""

FPS = 30
MIC_OFFSET = 0.236

NAME = "Muhammad Izyan Safwan"
CLASS = "3 BMIM S2K1"            # as heard in the intro ("3 BMIM S2K1") - check spelling
COURSE_CODE = "BMIM3224"
COURSE = "Surface Aesthetics of Machined Component"
UNI = "FTKIP · UTeM"

# (section, source, v_in, v_out, speed, audio[, freeze_seconds])
#   audio: "mic"  = clean mic track (speech)
#          "cam"  = camera mic, cleaned + levelled for speech (the outro is only on the camera)
#          "amb"  = the clip's own room sound, low (pitch-preserving speed-up for timelapses)
SEGMENTS = [
    ("hook",  "b",    6.60,   9.40, 1.0, "amb"),   # finished tray, front close-up
    ("intro", "main", 0.15,  11.35, 1.0, "mic"),   # "Assalamualaikum ... mesin laser engrave"
    ("walk",  "main", 11.35, 19.00, 5.0, "amb"),   # walks to the PC (speed ramp)
    ("s1",    "main", 19.30, 22.20, 1.0, "mic"),   # "So, mula-mula, first of all,"
    ("s1",    "main", 23.10, 40.95, 1.0, "mic"),   # "kita pilih gambar ... untuk dibawa ke laser"
    ("s2",    "main", 41.40, 42.43, 1.0, "mic"),   # "Dan second,"   (cut: "kita import gambar tu" - said twice)
    ("s2",    "main", 46.08, 49.45, 1.0, "mic"),   # "import gambar daripada SVG file tadi"
    ("s2",    "main", 50.65, 53.10, 1.0, "mic"),   # "dan akan keluar gambar tu dekat sini"
    ("s3",    "main", 53.10, 60.85, 1.0, "mic"),   # "lepas tu kita akan set parameter ... power 70"
    ("s3",    "main", 61.60, 63.35, 1.0, "mic"),   # "dan speed 400"
    ("s4",    "main", 64.05, 67.30, 1.0, "mic"),   # "so lepas kita siap setting parameter semua"  (cut: false start)
    ("s4",    "main", 72.40, 75.95, 1.0, "mic"),   # "kita akan menggunakan F1 untuk tujuan marking" (cut: "tujuan marking ok")
    ("s4",    "main", 78.65, 82.55, 1.0, "mic"),   # "lepas tu kita akan jalan terus menggunakan F2"
    ("mark",  "main", 88.00, 90.00, 1.0, "amb"),   # laser running, real time
    ("mark",  "main", 90.00, 124.00, 8.0, "amb"),  # laser running, 8x timelapse
    ("res",   "main", 126.10, 135.62, 1.0, "cam"), # "So, ini adalah hasil daripada laser engraving tadi"
    ("res",   "b",    0.30,   4.80, 1.0, "amb"),   # beauty shot
    ("end",   "main", 135.62, 137.20, 1.0, "cam"),   # "Sekian, terima kasih."
    ("endcard", "b",  4.80,   9.20, 1.0, "amb"),   # tray again, under the end card
]

# Subtitles (Malay, as spoken; Whisper's mishearings corrected). **x** = highlighted word.
# (source words, video-time window, phrases)   - timed automatically against Whisper word timestamps.
CAPTIONS = [
    ("mic", (0.0, 11.4), [
        "Assalamualaikum,", "saya **Muhammad Izyan Safwan**", "dari **3 BMIM S2K1**.",
        "Hari ini saya nak explain", "cara-cara menggunakan", "**mesin laser engrave**."]),
    ("mic", (19.0, 41.2), [
        "So, mula-mula, first of all,", "kita pilih gambar", "dan masukkan ke dalam", "**Adobe Illustrator**",
        "untuk convert gambar tu", "menjadi **SVG file**", "dan edit gambar tu", "ke **sketch art**,",
        "supaya outline-outline", "daripada gambar tu keluar", "untuk dibawa ke **laser**."]),
    ("mic", (41.2, 53.15), [
        "Dan second,", "import gambar daripada", "**SVG file** tadi,", "dan akan keluar gambar tu", "dekat sini."]),
    ("mic", (53.15, 63.5), [
        "Dan lepas tu kita akan set", "**parameter** machine,", "power berapa.", "Kat sini saya menggunakan",
        "**power 70**", "dan **speed 400**."]),
    ("mic", (63.5, 82.6), [
        "So lepas kita siap", "setting parameter semua,", "kita akan menggunakan **F1**", "untuk tujuan marking.",
        "Lepas tu kita akan jalan terus", "menggunakan **F2**."]),
    ("cam", (126.0, 135.62), [
        "So, ini adalah hasil daripada", "**laser engraving** tadi."]),
    ("cam", (135.62, 137.2), ["Sekian, terima kasih."]),
]

# Motion-graphic cue points, in source (video) time -> mapped to output time by the builder.
CUES = {
    "hook": 6.60, "intro_card": 0.9,
    "s1": 19.30, "illustrator": 27.87, "svg": 31.49, "sketch": 35.21, "trace": 36.6,
    "s2": 41.40, "import": 46.27, "sini": 52.40,
    "s3": 53.10, "param": 55.35, "power": 59.47, "speed": 62.05,
    "s4": 64.05, "f1": 73.99, "f2": 81.60,
    "mark": 88.00, "tl": 90.00,
    "res": 126.10, "beauty": ("b", 0.30), "end": 135.62,
}

SFX_PEAK = {
    "whoosh": 0.162, "whoosh-short": 0.162, "whoosh-cinematic": 2.503, "pop": 0.120, "click": 0.073,
    "click-soft": 0.073, "key-press": 0.076, "impact-bass-1": 0.073, "impact-bass-2": 1.986,
    "sparkle": 0.027, "ping": 0.324, "glitch-3": 1.823,
}
# (cue, offset_s, sfx, volume)  - the sfx PEAK lands on cue+offset
SFX = [
    ("hook", 0.03, "impact-bass-1", 0.35), ("hook", 0.55, "whoosh-short", 0.45), ("hook", 1.20, "sparkle", 0.30),
    ("intro_card", -0.9, "whoosh", 0.45), ("intro_card", 0.0, "pop", 0.6),
    ("walk", 0.0, "whoosh-short", 0.5), ("walk_end", 0.0, "whoosh", 0.45),
    ("s1", 0.25, "pop", 0.55), ("illustrator", 0.0, "click-soft", 0.75), ("svg", 0.0, "pop", 0.5),
    ("sketch", 0.0, "pop", 0.5),
    ("s2", 0.0, "whoosh", 0.4), ("s2", 0.25, "pop", 0.55), ("import", 0.0, "click", 0.75), ("sini", 0.0, "ping", 0.35),
    ("s3", 0.0, "whoosh", 0.4), ("s3", 0.25, "pop", 0.55), ("power", 0.0, "click-soft", 0.8), ("speed", 0.0, "click-soft", 0.8),
    ("s4", 0.0, "whoosh", 0.4), ("s4", 0.25, "pop", 0.55), ("f1", 0.0, "key-press", 0.9), ("f2", 0.0, "key-press", 0.9),
    ("mark", 0.0, "impact-bass-1", 0.3), ("tl", 0.0, "whoosh-cinematic", 0.30),
    ("res", 0.0, "whoosh", 0.45), ("beauty", 0.0, "sparkle", 0.35), ("beauty", 0.1, "ping", 0.3),
    ("end", 0.0, "whoosh-short", 0.4), ("end_card", 0.0, "pop", 0.6),
]
