#!/usr/bin/env python3
"""Build index.html, compositions/captions.html and compositions/guides.html from tools/edl.py.

Run from the project folder:  python3 tools/build_edit.py
Re-run it after changing any timing in tools/edl.py or after replacing the guide VO
(then also refresh assets/vo/guide/words.json; see README.md).
"""
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import edl  # noqa: E402

os.chdir(ROOT)


def dur(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
    )
    return float(out.strip())


def r(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def rich(text):
    """**word** -> <b>word</b>, everything else escaped."""
    parts = re.split(r"(\*\*.+?\*\*)", text)
    out = []
    for p in parts:
        if p.startswith("**") and p.endswith("**"):
            out.append(f"<b>{html.escape(p[2:-2])}</b>")
        else:
            out.append(html.escape(p))
    return "".join(out)


# ------------------------------------------------------------------ index.html
lines = []
z = 1
media = []
for cid, start, d, vol in edl.CLIPS:
    src = f"assets/clips/{cid}.mp4"
    assert dur(src) + 0.05 >= d, f"{cid}: clip shorter than its slot"
    media.append(
        f'    <div class="vwrap" id="w-{cid}" style="z-index:{z}">\n'
        f'      <video id="v-{cid}" class="clip" src="{src}" data-start="{r(start)}" '
        f'data-duration="{r(d)}" data-track-index="0" data-has-audio="true" '
        f'data-volume="{r(vol)}" playsinline></video>\n    </div>'
    )
    z += 1
for sid, src, start, d in edl.STILLS:
    media.append(
        f'    <div class="vwrap" id="w-{sid}" style="z-index:{z}">\n'
        f'      <img id="i-{sid}" class="clip" src="{src}" data-start="{r(start)}" '
        f'data-duration="{r(d)}" data-track-index="0" alt="" />\n    </div>'
    )
    z += 1

scene_z = 50
scenes = []
VAR_VALUES = {
    "intro": {"name": "Fikri bin Azman", "info": "UTeM · Laser Marking"},
}
for sid, start, d in edl.SCENES:
    vv = ""
    if sid in VAR_VALUES:
        vv = f" data-variable-values='{json.dumps(VAR_VALUES[sid], ensure_ascii=False)}'"
    scenes.append(
        f'    <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{r(start)}" data-duration="{r(d)}" data-track-index="1" data-track-kind="graphics" '
        f'data-width="1080" data-height="1920"{vv} style="z-index:{scene_z}"></div>'
    )
scenes.append(
    f'    <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
    f'data-start="0" data-duration="{r(edl.DURATION)}" data-track-index="2" data-track-kind="captions" '
    f'data-width="1080" data-height="1920" style="z-index:80"></div>'
)
scenes.append(
    f'    <div id="guides" data-composition-id="guides" data-composition-src="compositions/guides.html" '
    f'data-start="0" data-duration="{r(edl.DURATION)}" data-track-index="3" data-track-kind="graphics" '
    f"data-width=\"1080\" data-height=\"1920\" data-variable-values='{{\"enabled\": true}}' "
    f'style="z-index:90"></div>'
)

audio = []
for stem, start, vol in edl.VO:
    src = f"assets/vo/guide/{stem}.wav"
    d = dur(src)
    assert start + d <= edl.DURATION, stem
    audio.append(
        f'    <audio id="vo-{stem}" class="clip" src="{src}" data-start="{r(start)}" '
        f'data-duration="{r(d)}" data-track-index="4" data-volume="{r(vol)}"></audio>'
    )

# SFX: land each file's peak on its cue, two lanes so overlaps stay readable in Studio
lane_end = {}
sfx_rows = []
for i, (name, hit, vol, why) in enumerate(edl.SFX):
    src = f"assets/sfx/{name}.mp3"
    full = dur(src)
    start = hit - edl.SFX_PEAK[name]
    mstart = 0.0
    if start < 0:
        mstart, start = -start, 0.0
    d = min(full - mstart, edl.DURATION - start)
    sfx_rows.append((start, i, name, vol, why, src, mstart, d))
for start, i, name, vol, why, src, mstart, d in sorted(sfx_rows):
    lane = 5
    while lane_end.get(lane, -1.0) > start:
        lane += 1
    lane_end[lane] = start + d
    ms = f' data-media-start="{r(mstart)}"' if mstart else ""
    audio.append(
        f'    <!-- {html.escape(why)} -->\n'
        f'    <audio id="sfx-{i:02d}-{name}" class="clip" src="{src}" data-start="{r(start)}" '
        f'data-duration="{r(d)}"{ms} data-track-index="{lane}" data-volume="{r(vol)}"></audio>'
    )

moves = []
clip_slots = {c[0]: (c[1], c[2]) for c in edl.CLIPS}
clip_slots.update({s[0]: (s[2], s[3]) for s in edl.STILLS})
for cid, (origin, a, b) in edl.MOVES.items():
    start, d = clip_slots[cid]
    moves.append(
        f'      tl.set("#w-{cid}", {{ transformOrigin: "{origin}" }}, 0);\n'
        f'      tl.fromTo("#w-{cid}", {{ scale: {a} }}, {{ scale: {b}, duration: {r(d)}, ease: "none" }}, {r(start)});'
    )

index = f"""<!doctype html>
<!-- GENERATED by tools/build_edit.py from tools/edl.py. Edit those, then re-run the builder. -->
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Laser engraving tutorial - TikTok edit</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }}
      html,
      body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0b0b0d;
      }}
      #root {{
        position: relative;
        width: 100%;
        height: 100%;
        overflow: hidden;
      }}
      #bg {{
        position: absolute;
        inset: 0;
        background: #0b0b0d;
      }}
      .vwrap {{
        position: absolute;
        left: 0;
        top: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }}
      .vwrap video,
      .vwrap img {{
        position: absolute;
        left: 0;
        top: 0;
        width: 1080px;
        height: 1920px;
        object-fit: cover;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{r(edl.DURATION)}"
      data-width="1080"
      data-height="1920"
      data-fps="{edl.FPS}"
    >
    <div id="bg"></div>

    <!-- ===== PICTURE (V1): trimmed segments of IMG_6902 / IMG_6903 + final photo ===== -->
{chr(10).join(media)}

    <!-- ===== MOTION GRAPHICS, one scene per beat ===== -->
{chr(10).join(scenes)}

    <!-- ===== VOICE (guide VO, replace with your own recording) + SFX ===== -->
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      // Punch-ins and slow pushes on the footage (wrappers, never the timed media)
{chr(10).join(moves)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)

# ------------------------------------------------------------------ captions.html
words = json.load(open("assets/vo/guide/words.json"))
vo_start = {stem: start for stem, start, _ in edl.VO}
groups = []  # (start, end, html)
for stem, gs in edl.CAPTIONS_VO.items():
    ws = words[stem]
    for a, b, text in gs:
        s = vo_start[stem] + ws[a]["s"] - 0.05
        e = vo_start[stem] + ws[b]["e"] + 0.12
        groups.append([s, e, rich(text)])
for s, e, text in edl.CAPTIONS_INTRO:
    groups.append([s, e, rich(text.replace("{name}", VAR_VALUES["intro"]["name"]))])
groups.sort()
# one group on screen at a time: close each group before the next one opens
for i in range(len(groups) - 1):
    if groups[i][1] > groups[i + 1][0] - 0.02:
        groups[i][1] = groups[i + 1][0] - 0.02
cap_html = "\n".join(
    f'    <div class="cg" id="cap-{i:02d}"><span class="cg-in">{h}</span></div>'
    for i, (s, e, h) in enumerate(groups)
)
cap_js = json.dumps([[f"#cap-{i:02d}", round(s, 3), round(e, 3)] for i, (s, e, h) in enumerate(groups)])
captions = f"""<!-- GENERATED by tools/build_edit.py: caption groups timed from the VO word timestamps. -->
<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
    }}
    .cg {{
      position: absolute;
      left: 120px;
      top: 1040px;
      width: 720px;
      height: 208px;
      display: flex;
      align-items: flex-end;
      justify-content: center;
      overflow: visible;
      visibility: hidden;
    }}
    .cg-in {{
      display: inline-block;
      max-width: 660px;
      padding: 10px 24px 14px;
      border-radius: 18px;
      background: rgba(0, 0, 0, 0.42);
      color: #ffffff;
      font-family: "Inter", sans-serif;
      font-weight: 900;
      font-size: 56px;
      line-height: 1.1;
      letter-spacing: -0.01em;
      text-align: center;
      text-shadow: 0 4px 0 rgba(0, 0, 0, 0.55);
      opacity: 0;
    }}
    .cg-in b {{
      color: #ffc83d;
      font-weight: 900;
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{cap_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const groups = {cap_js};
    groups.forEach(([sel, s, e]) => {{
      tl.set(sel, {{ visibility: "visible" }}, s);
      tl.fromTo(
        sel + " .cg-in",
        {{ opacity: 0, scale: 0.9, y: 14 }},
        {{ opacity: 1, scale: 1, y: 0, duration: 0.16, ease: "back.out(1.6)" }},
        s,
      );
      tl.to(sel + " .cg-in", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, e - 0.08);
      tl.set(sel, {{ visibility: "hidden" }}, e);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open("compositions/captions.html", "w").write(captions)

# ------------------------------------------------------------------ guides.html
sec = edl.SECTION_LABELS + [(edl.DURATION, None)]
sec_html, sec_js = [], []
for i, (t, label) in enumerate(edl.SECTION_LABELS):
    sec_html.append(f'      <div class="g-sec" id="g-sec-{i}">{html.escape(label)}</div>')
    sec_js.append([f"#g-sec-{i}", t, sec[i + 1][0]])
sfx_html, sfx_js = [], []
for i, (name, hit, vol, why) in enumerate(edl.SFX):
    sfx_html.append(f'      <div class="g-sfx" id="g-sfx-{i}">SFX {html.escape(name)} - {html.escape(why)}</div>')
    sfx_js.append([f"#g-sfx-{i}", hit, min(hit + 0.9, edl.DURATION)])
guides = f"""<!-- GENERATED by tools/build_edit.py: preview-only labels. Set "enabled": false on the
     #guides host in index.html (or delete the host) before the final render. -->
<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
    }}
    #g-wrap {{
      position: absolute;
      left: 40px;
      top: 70px;
      width: 1000px;
      height: 200px;
    }}
    #g-badge {{
      position: absolute;
      left: 0;
      top: 0;
      padding: 6px 14px;
      border-radius: 8px;
      background: #ff3b30;
      color: #fff;
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      font-size: 24px;
      letter-spacing: 0.04em;
    }}
    .g-sec,
    .g-sfx {{
      position: absolute;
      left: 0;
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      color: #fff;
      text-shadow: 0 2px 4px rgba(0, 0, 0, 0.8);
      opacity: 0;
      white-space: nowrap;
    }}
    .g-sec {{
      top: 56px;
      font-size: 26px;
    }}
    .g-sfx {{
      top: 98px;
      font-size: 22px;
      color: #8fe3ff;
    }}
  </style>
  <div
    id="root"
    data-composition-id="guides"
    data-width="1080"
    data-height="1920"
    data-composition-variables='[{{"id":"enabled","type":"boolean","label":"Show preview guides","default":true}}]'
  >
    <div id="g-wrap" data-layout-ignore>
      <div id="g-badge">PREVIEW - TEMP AI VOICE - NOT FINAL</div>
{chr(10).join(sec_html)}
{chr(10).join(sfx_html)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const {{ enabled }} = window.__hyperframes.getVariables();
    tl.set("#g-wrap", {{ opacity: enabled ? 1 : 0 }}, 0);
    {json.dumps(sec_js)}.forEach(([sel, s, e]) => {{
      tl.set(sel, {{ opacity: 1 }}, s);
      tl.set(sel, {{ opacity: 0 }}, e);
    }});
    {json.dumps(sfx_js)}.forEach(([sel, s, e]) => {{
      tl.set(sel, {{ opacity: 1 }}, s);
      tl.set(sel, {{ opacity: 0 }}, e);
    }});
    window.__timelines["guides"] = tl;
  </script>
</template>
"""
open("compositions/guides.html", "w").write(guides)
print(f"index.html: {len(edl.CLIPS)} clips, {len(edl.STILLS)} stills, {len(edl.SCENES)} scenes, "
      f"{len(edl.VO)} VO lines, {len(edl.SFX)} SFX; captions: {len(groups)} groups")
