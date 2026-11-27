"""Edit decision list: the single source of truth for every timing in the film.

`python3 tools/build_edit.py` turns this into index.html, compositions/captions.html
and compositions/guides.html. The motion-graphic scenes (compositions/s*.html) are
hand-written and use times local to their own scene.

All times are seconds on the final TikTok timeline unless a field says otherwise.
"""

FPS = 30
DURATION = 60.8

# ---------------------------------------------------------------- picture (V1)
# id, start, duration, volume of the clip's own sound
CLIPS = [
    # 0  HOOK ---------------------------------------------------------------
    ("hook_a", 0.00, 0.60, 0.35),   # result in hand = thumbnail frame
    ("hook_b", 0.60, 1.50, 0.20),   # traced sketch (blue) + laser scan line
    ("hook_c", 2.10, 1.00, 0.45),   # laser sparks
    ("hook_d", 3.10, 1.30, 0.30),   # result in hand
    # 1  INTRO (original Malay audio, jump cut removes "dari MIM FTK-18 UTeM" + 1.4 s pause)
    ("intro_a", 4.40, 2.84, 1.00),
    ("intro_b", 7.24, 3.30, 1.00),
    # 2  STEP 1 AI sketch (10.54-14.54 is a full-frame motion-graphic card)
    ("s1_ai", 14.54, 1.86, 0.15),
    # 3  STEP 2 Illustrator Image Trace
    ("s2_a", 16.40, 6.00, 0.15),
    ("s2_b", 22.40, 2.00, 0.15),
    # 4  Save as SVG
    ("s3_a", 24.40, 2.80, 0.15),
    ("s3_b", 27.20, 2.35, 0.15),
    # 5  STEP 3 EzCad import
    ("s4_a", 29.55, 2.00, 0.15),
    ("s4_b", 31.55, 2.00, 0.15),
    ("s4_c", 33.55, 1.85, 0.15),
    # 6  Setup + safety
    ("s5_a", 35.40, 1.80, 0.25),
    ("s5_b", 37.20, 1.80, 0.25),
    # 7  STEP 4 F1 red light
    ("s6_a", 39.00, 2.20, 0.15),
    ("s6_b", 41.20, 3.90, 0.25),
    # 8  F2 mark (real laser sound is let through after the voice ends)
    ("s7_a", 45.10, 2.00, 0.15),
    ("s7_b", 47.10, 5.50, 1.00),
    # 9  RESULT + CTA
    ("s8_a", 52.60, 4.00, 0.30),
]
STILLS = [
    # id, src, start, duration
    ("tray", "assets/stills/tray_final.jpg", 56.60, 4.20),
]

# Punch-ins / pushes on the picture wrappers: id -> (origin, from-scale, to-scale)
MOVES = {
    "hook_b": ("50% 45%", 1.00, 1.08),
    "hook_d": ("50% 50%", 1.15, 1.00),
    "intro_b": ("40% 32%", 1.14, 1.14),   # static punch-in hides the jump cut
    "s2_a": ("62% 50%", 1.00, 1.18),       # push into the Image Trace panel
    "s3_b": ("40% 70%", 1.10, 1.25),       # toward "Save as type: SVG"
    "s4_c": ("50% 50%", 1.00, 1.10),
    "s6_b": ("50% 100%", 1.22, 1.30),     # bottom anchor lifts the tray above the captions
    "s7_a": ("18% 88%", 1.00, 1.70),       # into the Light(F1) / Mark(F2) buttons
    "s8_a": ("50% 50%", 1.00, 1.08),
    "tray": ("50% 55%", 1.06, 1.16),
}

# ---------------------------------------------------------------- scenes (graphics)
SCENES = [
    # id, start, duration
    ("hook", 0.00, 4.40),
    ("intro", 4.40, 6.14),
    ("ai", 10.54, 5.86),
    ("trace", 16.40, 8.00),
    ("svg", 24.40, 5.15),
    ("ezcad", 29.55, 5.85),
    ("setup", 35.40, 3.60),
    ("f1", 39.00, 6.10),
    ("f2", 45.10, 7.50),
    ("result", 52.60, 8.20),
]

# ---------------------------------------------------------------- voice (guide VO)
# file stem, start, volume. Re-record these lines yourself; keep the starts.
VO = [
    ("01_hook", 0.15, 2.0),
    ("03_step1", 10.70, 2.0),
    ("04_step2", 16.55, 2.0),
    ("05_svg", 24.50, 2.0),
    ("06_step3", 29.65, 2.0),
    ("07_setup", 35.50, 2.0),
    ("08_f1", 39.10, 2.0),
    ("09_f2", 45.20, 2.0),
    ("10_result", 52.75, 2.0),
    ("11_cta", 57.30, 2.0),
]

# ---------------------------------------------------------------- sound effects
# file, the moment the sound should HIT, volume, what causes it on screen.
# The builder subtracts each file's measured peak so the hit lands on the picture.
SFX_PEAK = {  # measured with `npx hyperframes audio assets/sfx/*.mp3 --json`
    "whoosh": 0.162, "whoosh-short": 0.162, "whoosh-cinematic": 2.503,
    "pop": 0.120, "click": 0.073, "click-soft": 0.073, "key-press": 0.076,
    "impact-bass-1": 0.073, "impact-bass-2": 1.986, "sparkle": 0.027,
    "ping": 0.324, "glitch-3": 1.823,
}
SFX = [
    ("impact-bass-1", 0.03, 0.30, "hook: result on screen"),
    ("whoosh-short", 0.60, 0.50, "cut to sketch"),
    ("glitch-3", 2.10, 0.55, "laser sparks"),
    ("whoosh", 3.10, 0.50, "cut to result"),
    ("whoosh-short", 4.40, 0.45, "cut to intro"),
    ("pop", 4.85, 0.70, "name lower-third lands"),
    ("whoosh", 10.54, 0.50, "step 1 card"),
    ("sparkle", 12.55, 0.35, "AI turns photo into sketch"),
    ("whoosh-short", 14.54, 0.40, "card out, footage in"),
    ("whoosh", 16.40, 0.45, "step 2"),
    ("click-soft", 19.70, 0.80, "IMAGE TRACE label"),
    ("click-soft", 20.65, 0.80, "BLACK & WHITE label"),
    ("pop", 22.35, 0.60, "STROKE = THICKNESS card"),
    ("whoosh-short", 24.40, 0.40, "cut to File menu"),
    ("click", 25.05, 0.80, "menu click"),
    ("pop", 25.60, 0.70, ".SVG chip"),
    ("whoosh", 29.55, 0.45, "step 3"),
    ("click", 31.95, 0.80, "import"),
    ("pop", 33.95, 0.60, "RESIZE TO FIT"),
    ("whoosh-short", 35.40, 0.40, "cut to the machine"),
    ("ping", 37.45, 0.60, "SAFETY GLASSES ON badge"),
    ("whoosh", 39.00, 0.45, "step 4"),
    ("key-press", 40.62, 2.50, "F1 keycap pressed"),
    ("pop", 42.40, 0.55, "red preview outline"),
    ("key-press", 46.12, 2.50, "F2 keycap pressed"),
    ("impact-bass-2", 47.10, 0.35, "laser fires (the payoff)"),
    ("whoosh-cinematic", 52.60, 0.40, "to the result"),
    ("sparkle", 53.05, 0.35, "brass catches the light"),
    ("whoosh-short", 56.60, 0.40, "cut to final photo"),
    ("pop", 56.85, 0.50, "recap 1"),
    ("click-soft", 57.15, 0.70, "recap 2"),
    ("pop", 57.45, 0.50, "recap 3"),
    ("click-soft", 57.75, 0.70, "recap 4"),
]

# ---------------------------------------------------------------- captions
# Burned-in captions. The hook and the "Step N" words are left out: the on-screen
# headline / step header already says them. Each group: (vo stem or None, first word index, last word index,
# text shown) for the guide VO, word times come from assets/vo/guide/words.json.
# For the Malay intro the times are absolute. **word** = highlighted keyword.
CAPTIONS_VO = {
    "03_step1": [(2, 4, "take a photo"), (5, 9, "and let **AI** turn it"), (10, 17, "into a clean black & white **line sketch.**")],
    "04_step2": [(2, 5, "open it in **Illustrator,**"), (6, 12, "run **Image Trace** in black & white,"), (13, 17, "and adjust the **stroke**"), (18, 21, "to set your **line thickness.**")],
    "05_svg": [(0, 5, "Then save it as an **SVG,**"), (6, 8, "so the laser"), (9, 12, "reads clean **vector lines.**")],
    "06_step3": [(2, 3, "open **EzCad,**"), (4, 6, "import the **SVG,**"), (7, 13, "and resize it to fit your tray.")],
    "07_setup": [(0, 5, "Place the tray on the **jig.**"), (6, 9, "And, **safety glasses on.**")],
    "08_f1": [(2, 3, "Press **F1**"), (4, 8, "for the **red light preview,**"), (9, 11, "and line up"), (12, 16, "exactly where it will mark.")],
    "09_f2": [(0, 1, "Looks good?"), (2, 3, "Press **F2...**"), (4, 10, "and let the laser do the work.")],
    "10_result": [(0, 2, "And that's it."), (3, 5, "From a **photo**"), (6, 11, "to a laser-engraved **brass tray.**")],
    "11_cta": [(0, 5, "Would you engrave your own **photo?**"), (6, 10, "Tell me in the **comments!**")],
}
CAPTIONS_INTRO = [  # English subtitles over the original Malay intro (absolute times)
    (4.45, 5.02, "Assalamualaikum,"),
    (5.10, 7.20, "my name is **{name}.**"),
    (7.32, 8.10, "In this video,"),
    (8.10, 9.30, "I'll show you"),
    (9.30, 10.50, "how to use the **laser machine.**"),
]

# ---------------------------------------------------------------- preview guide labels
SECTION_LABELS = [
    (0.00, "00 HOOK"),
    (4.40, "01 INTRO - original audio (MS) + EN subs"),
    (10.54, "02 STEP 1 - AI sketch"),
    (16.40, "03 STEP 2 - Illustrator Image Trace"),
    (24.40, "04 Save as SVG"),
    (29.55, "05 STEP 3 - EzCad import"),
    (35.40, "06 Setup + safety"),
    (39.00, "07 STEP 4 - F1 red light"),
    (45.10, "08 F2 mark"),
    (52.60, "09 RESULT + CTA"),
]
