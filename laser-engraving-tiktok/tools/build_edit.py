#!/usr/bin/env python3
"""Build index.html and compositions/*.html from tools/edl.py (version 2, voice-clocked).

Run from anywhere:  python3 tools/build_edit.py            (preview: badge + section/SFX labels)
                    python3 tools/build_edit.py --final    (final: no preview labels)
Needs: assets/clips/<shot>.mp4 (tools/prepare_clips.sh), assets/vo/ms/<line>.wav and
assets/vo/ms/words.json (Whisper word timestamps of those lines).
"""
import difflib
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
FINAL = "--final" in sys.argv  # final render: leave out the preview badge / labels (#guides)
nl = "\n"


def dur(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.strip())


def r(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def rich(text):
    parts = re.split(r"(\*\*.+?\*\*)", text)
    return "".join(f"<b>{html.escape(p[2:-2])}</b>" if p.startswith("**") and p.endswith("**") else html.escape(p.replace("**", "")) for p in parts)


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


words = json.load(open(f"{edl.VO_DIR}/words.json"))
vo_len = {vid: dur(f"{edl.VO_DIR}/{vid}.wav") for sec in edl.SECTIONS for vid, _ in sec["vo"]}
warnings = []

# ------------------------------------------------------------------ layout on the voice clock
def place(sec, shot_list, start, length):
    lo, hi = edl.RATE_RANGE
    foot = [(sid, edl.SOURCES[sid][2] - edl.SOURCES[sid][1]) for sid, _ in shot_list if sid in edl.SOURCES]
    fill = [(sid, w) for sid, w in shot_list if sid not in edl.SOURCES]
    src_total = sum(l for _, l in foot)
    if fill:
        rate = 1.0 if src_total < length * 0.8 else src_total / (length * 0.8)
    else:
        rate = src_total / length if foot else 1.0
    if foot and not lo <= rate <= hi:
        warnings.append(f"{sec['id']}: footage rate {rate:.2f} clamped (last shot holds its frame)")
    rate = min(max(rate, lo), hi)
    rest = length - src_total / rate
    tw = sum(w for _, w in fill) or 1
    out, c = [], start
    for sid, w in shot_list:
        slot = (edl.SOURCES[sid][2] - edl.SOURCES[sid][1]) / rate if sid in edl.SOURCES else rest * w / tw
        out.append((sid, c, slot, rate if sid in edl.SOURCES else 1.0))
        c += slot
    if out and abs(c - (start + length)) > 0.01:
        sid, s0, slot, rr = out[-1]
        out[-1] = (sid, s0, start + length - s0, rr)
    return out


t = 0.0
layout = []
for sec in edl.SECTIONS:
    start = t
    cur = start + sec.get("lead", 0.0)
    vos = []
    for vid, gap in sec["vo"]:
        cur += gap
        vos.append((vid, cur))
        cur += vo_len[vid]
    length = sec.get("fixed") or (cur - start + sec.get("tail", 0.0))
    if sec.get("fixed") and cur > start + length + 1e-6:
        warnings.append(f"{sec['id']}: voice ends at {cur - start:.2f}s, section is {length}s")
    shots = []
    if sec.get("exact"):
        c = start
        for sid, d in sec["shots"]:
            shots.append((sid, c, d, 1.0))
            c += d
    else:
        # anchors cut the section into segments; inside a segment footage shares ONE playback rate
        # (even pace) and stills/cards fill the rest by weight
        vstart = dict(vos)
        bounds = [(0, start)]
        for k, (sid, _) in enumerate(sec["shots"]):
            if sid in sec.get("anchors", {}):
                vid, _, off = sec["anchors"][sid].partition("+")
                bounds.append((k, vstart[vid] + float(off or 0)))
        bounds.append((len(sec["shots"]), start + length))
        for (k0, a), (k1, b) in zip(bounds, bounds[1:]):
            shots += place(sec, sec["shots"][k0:k1], a, b - a)
    layout.append(dict(id=sec["id"], start=start, length=length, vo=vos, shots=shots, sec=sec))
    t = start + length

DURATION = round(t, 2)
vo_start = {vid: s for L in layout for vid, s in L["vo"]}
sec_of = {L["id"]: L for L in layout}


# ------------------------------------------------------------------ cues (scene-local seconds)
def find_word(vid, spec, nth=1):
    alts = [norm(a) for a in spec.split("|")]
    seen = 0
    for w in words[vid]:
        n = norm(w["w"])
        if n in alts or any(len(a) > 3 and n.startswith(a) for a in alts):
            seen += 1
            if seen == nth:
                return w["s"]
    return None


cues = {}
for L in layout:
    c = {"start": 0.0, "dur": round(L["length"], 3)}
    for shot, s0, slot, rate in L["shots"]:
        c[shot.replace(":", "_")] = round(s0 - L["start"], 3)
    for vid, s in L["vo"]:
        c["vo_" + vid] = round(s - L["start"], 3)
        c["vo_" + vid + "_end"] = round(s + vo_len[vid] - L["start"], 3)
    for name, (vid, spec, nth) in edl.CUES.get(L["id"], {}).items():
        w = find_word(vid, spec, nth)
        if w is None:
            warnings.append(f"cue {L['id']}.{name}: '{spec}' not heard in {vid}; using the line start")
            w = 0.0
        c[name] = round(vo_start[vid] + w - L["start"], 3)
    cues[L["id"]] = c

# ------------------------------------------------------------------ index.html
media, moves, audio = [], [], []
z = 1
for L in layout:
    for shot, s0, slot, rate in L["shots"]:
        if shot == "card":
            continue
        uid = f"{L['id']}-{shot.replace(':', '_')}"
        if shot.startswith("still:"):
            src = edl.STILLS[shot.split(":", 1)[1]]
            media.append(f'    <div class="vwrap" id="w-{uid}" style="z-index:{z}">\n'
                         f'      <img id="m-{uid}" class="clip" src="{src}" data-start="{r(s0)}" data-duration="{r(slot)}" '
                         f'data-track-index="0" alt="" />\n    </div>')
        else:
            vol = 1.0 if L["id"] == "intro" else (edl.SOUND_UP_VOLUME if L["sec"].get("sound_up") == shot else edl.AMBIENT_VOLUME)
            pr = f' data-playback-rate="{r(rate)}"' if abs(rate - 1) > 1e-3 else ""
            snd = "muted" if shot in getattr(edl, "SILENT_SHOTS", ()) else f'data-has-audio="true" data-volume="{r(vol)}"'
            media.append(f'    <div class="vwrap" id="w-{uid}" style="z-index:{z}">\n'
                         f'      <video id="m-{uid}" class="clip" src="assets/clips/{shot}.mp4" data-start="{r(s0)}" '
                         f'data-duration="{r(slot)}"{pr} data-track-index="0" {snd} '
                         f'playsinline></video>\n    </div>')
        z += 1
        if shot in edl.MOVES:
            o, a, b = edl.MOVES[shot]
            moves.append(f'      tl.set("#w-{uid}", {{ transformOrigin: "{o}" }}, 0);\n'
                         f'      tl.fromTo("#w-{uid}", {{ scale: {a} }}, {{ scale: {b}, duration: {r(slot)}, ease: "none" }}, {r(s0)});')

scenes = [f'    <div id="{L["id"]}" data-composition-id="{L["id"]}" data-composition-src="compositions/{L["id"]}.html" '
          f'data-start="{r(L["start"])}" data-duration="{r(L["length"])}" data-track-index="1" data-track-kind="graphics" '
          f'data-width="1080" data-height="1920" style="z-index:50"></div>' for L in layout]
scenes.append(f'    <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
              f'data-start="0" data-duration="{r(DURATION)}" data-track-index="2" data-track-kind="captions" '
              f'data-width="1080" data-height="1920" style="z-index:80"></div>')
if not FINAL:
    scenes.append(f'    <div id="guides" data-composition-id="guides" data-composition-src="compositions/guides.html" '
              f'data-start="0" data-duration="{r(DURATION)}" data-track-index="3" data-track-kind="graphics" '
                  f"data-width=\"1080\" data-height=\"1920\" data-variable-values='{{\"enabled\": true}}' style=\"z-index:90\"></div>")

for vid, s in vo_start.items():
    audio.append(f'    <audio id="vo-{vid}" class="clip" src="{edl.VO_DIR}/{vid}.wav" data-start="{r(s)}" '
                 f'data-duration="{r(vo_len[vid])}" data-track-index="4" data-volume="1"></audio>')

sfx_rows = []
for i, (scene, cue, off, name, vol) in enumerate(edl.SFX):
    key = cue.replace(":", "_")
    if key not in cues[scene]:
        warnings.append(f"sfx {scene}.{cue}: no such cue")
        continue
    hit = sec_of[scene]["start"] + cues[scene][key] + off
    st = hit - edl.SFX_PEAK[name]
    ms = 0.0
    if st < 0:
        ms, st = -st, 0.0
    d = min(dur(f"assets/sfx/{name}.mp3") - ms, DURATION - st)
    sfx_rows.append((st, i, name, vol, f"{scene}.{cue}", ms, d, hit))
lane_end = {}
for st, i, name, vol, why, ms, d, hit in sorted(sfx_rows):
    lane = 5
    while lane_end.get(lane, -1) > st:
        lane += 1
    lane_end[lane] = st + d
    msa = f' data-media-start="{r(ms)}"' if ms else ""
    audio.append(f'    <!-- {why} -->\n    <audio id="sfx-{i:02d}-{name}" class="clip" src="assets/sfx/{name}.mp3" '
                 f'data-start="{r(st)}" data-duration="{r(d)}"{msa} data-track-index="{lane}" data-volume="{r(vol)}"></audio>')

open("index.html", "w").write(f"""<!doctype html>
<!-- GENERATED by tools/build_edit.py from tools/edl.py. Edit those, then re-run the builder. -->
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Tutorial laser engraving - TikTok (BM)</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0d; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #bg {{ position: absolute; inset: 0; background: #0b0b0d; }}
      .vwrap {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      .vwrap video, .vwrap img {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r(DURATION)}" data-width="1080" data-height="1920" data-fps="{edl.FPS}">
    <div id="bg"></div>
{nl.join(media)}
{nl.join(scenes)}
{nl.join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{nl.join(moves)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")

# ------------------------------------------------------------------ scenes from templates
common = open(os.path.join(HERE, "scenes", "_common.css")).read()
for L in layout:
    tpl = open(os.path.join(HERE, "scenes", f"{L['id']}.html")).read()
    out = (tpl.replace("__COMMON_CSS__", common).replace("__CUES__", json.dumps(cues[L["id"]]))
              .replace("__NAME__", html.escape(edl.NAME)).replace("__COURSE__", html.escape(edl.COURSE)))
    open(f"compositions/{L['id']}.html", "w").write("<!-- GENERATED from tools/scenes/ by tools/build_edit.py (cue times come from the voice). -->\n" + out)


# ------------------------------------------------------------------ captions
def align(tokens, ws):
    a, b = [norm(x) for x in tokens], [norm(w["w"]) for w in ws]
    times = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (ws[blk.b + k]["s"], ws[blk.b + k]["e"])
    t0, t1 = ws[0]["s"], ws[-1]["e"]
    known = [(-1, (t0, t0))] + [(i, x) for i, x in enumerate(times) if x] + [(len(a), (t1, t1))]
    for (i, ti), (j, tj) in zip(known, known[1:]):
        for k in range(i + 1, j):
            times[k] = (ti[1] + (tj[0] - ti[1]) * (k - i) / (j - i), ti[1] + (tj[0] - ti[1]) * (k + 1 - i) / (j - i))
    return times


def chunks(phrase, n=5):
    toks = phrase.split()
    if len(toks) <= n:
        return [phrase]
    k = (len(toks) + n - 1) // n
    size = (len(toks) + k - 1) // k
    return [" ".join(toks[i:i + size]) for i in range(0, len(toks), size)]


groups = []
for vid, phrases in edl.CAPTIONS.items():
    if vid not in vo_start:
        continue
    flat = []
    for ph in phrases:
        flat += [("~", ph[1:])] if ph.startswith("~") else [("", c) for c in chunks(ph)]
    tokens, owner = [], []
    for gi, (_, ph) in enumerate(flat):
        for tok in ph.replace("**", "").split():
            tokens.append(tok)
            owner.append(gi)
    times = align(tokens, words[vid])
    for gi, (flag, ph) in enumerate(flat):
        if flag:
            continue
        idx = [k for k, o in enumerate(owner) if o == gi]
        groups.append([vo_start[vid] + times[idx[0]][0] - 0.05, vo_start[vid] + times[idx[-1]][1] + 0.12, rich(ph)])
i0 = sec_of["intro"]["start"]
for s, e, text in edl.CAPTIONS_INTRO:
    groups.append([i0 + s, i0 + e, rich(text.replace("{name}", edl.NAME).replace("{programme}", edl.INTRO_PROGRAMME))])
groups.sort()
for i in range(len(groups) - 1):
    groups[i][1] = min(groups[i][1], groups[i + 1][0] - 0.02)
cap_html = nl.join(f'    <div class="cg" id="cap-{i:03d}"><span class="cg-in">{h}</span></div>' for i, (s, e, h) in enumerate(groups))
cap_js = json.dumps([[f"#cap-{i:03d}", round(s, 3), round(e, 3)] for i, (s, e, h) in enumerate(groups)])
open("compositions/captions.html", "w").write(f"""<!-- GENERATED by tools/build_edit.py: Malay caption groups timed from the voice. -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .cg {{ position: absolute; left: 120px; top: 1040px; width: 720px; height: 208px; display: flex;
          align-items: flex-end; justify-content: center; overflow: visible; visibility: hidden; }}
    .cg-in {{ display: inline-block; max-width: 660px; padding: 10px 24px 14px; border-radius: 18px;
             background: rgba(0, 0, 0, 0.42); color: #fff; font-family: "Inter", sans-serif; font-weight: 900;
             font-size: 54px; line-height: 1.1; letter-spacing: -0.01em; text-align: center;
             text-shadow: 0 4px 0 rgba(0, 0, 0, 0.55); opacity: 0; }}
    .cg-in b {{ color: #ffc83d; font-weight: 900; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{cap_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {cap_js}.forEach(([sel, s, e]) => {{
      tl.set(sel, {{ visibility: "visible" }}, s);
      tl.fromTo(sel + " .cg-in", {{ opacity: 0, scale: 0.9, y: 14 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.16, ease: "back.out(1.6)" }}, s);
      tl.to(sel + " .cg-in", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, e - 0.08);
      tl.set(sel, {{ visibility: "hidden" }}, e);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
""")

# ------------------------------------------------------------------ guides (preview-only labels)
sec_html, sfx_html, spans = [], [], []
for i, L in enumerate(layout):
    sec_html.append(f'      <div class="g-sec" id="g-sec-{i}">{html.escape(edl.SECTION_LABELS[L["id"]])}</div>')
    spans.append([f"#g-sec-{i}", round(L["start"], 3), round(L["start"] + L["length"], 3)])
for k, row in enumerate(sorted(sfx_rows, key=lambda x: x[7])):
    sfx_html.append(f'      <div class="g-sfx" id="g-sfx-{k}">SFX {html.escape(row[2])} ({html.escape(row[4])})</div>')
    spans.append([f"#g-sfx-{k}", round(row[7], 3), round(min(row[7] + 0.8, DURATION), 3)])
open("compositions/guides.html", "w").write(f"""<!-- GENERATED by tools/build_edit.py: preview-only labels; set "enabled": false on the #guides host for the final. -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    #g-wrap {{ position: absolute; left: 40px; top: 70px; width: 1000px; height: 200px; }}
    #g-badge {{ position: absolute; left: 0; top: 0; padding: 6px 14px; border-radius: 8px; background: #ff3b30; color: #fff;
               font-family: "JetBrains Mono", monospace; font-weight: 700; font-size: 24px; letter-spacing: 0.04em; }}
    .g-sec, .g-sfx {{ position: absolute; left: 0; font-family: "JetBrains Mono", monospace; font-weight: 700; color: #fff;
                     text-shadow: 0 2px 4px rgba(0, 0, 0, 0.8); opacity: 0; white-space: nowrap; }}
    .g-sec {{ top: 56px; font-size: 26px; }}
    .g-sfx {{ top: 98px; font-size: 22px; color: #8fe3ff; }}
  </style>
  <div id="root" data-composition-id="guides" data-width="1080" data-height="1920"
    data-composition-variables='[{{"id":"enabled","type":"boolean","label":"Show preview guides","default":true}}]'>
    <div id="g-wrap" data-layout-ignore>
      <div id="g-badge">PREVIEW - SUARA AI - BELUM FINAL</div>
{nl.join(sec_html)}
{nl.join(sfx_html)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const {{ enabled }} = window.__hyperframes.getVariables();
    tl.set("#g-wrap", {{ opacity: enabled ? 1 : 0 }}, 0);
    {json.dumps(spans)}.forEach(([sel, s, e]) => {{ tl.set(sel, {{ opacity: 1 }}, s); tl.set(sel, {{ opacity: 0 }}, e); }});
    window.__timelines["guides"] = tl;
  </script>
</template>
""")

json.dump({"duration": DURATION, "sections": [{"id": L["id"], "start": round(L["start"], 2), "length": round(L["length"], 2),
           "vo": [(v, round(s, 2)) for v, s in L["vo"]],
           "shots": [(a, round(b, 2), round(c, 2), round(d, 2)) for a, b, c, d in L["shots"]]} for L in layout],
           "cues": cues}, open("tools/timeline.json", "w"), indent=1)
print(f"duration {DURATION:.2f}s ({int(DURATION // 60)}:{DURATION % 60:04.1f}), {len(groups)} caption groups, {len(sfx_rows)} sfx")
for L in layout:
    print(f"  {L['id']:9s} {L['start']:7.2f} +{L['length']:6.2f}  " + " ".join(f"{s[0]}@{s[3]:.2f}x" for s in L["shots"]))
for w in warnings:
    print("WARN", w)
