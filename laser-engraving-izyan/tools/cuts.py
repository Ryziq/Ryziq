#!/usr/bin/env python3
"""Cut the raw footage + clean mic audio into one synced base track.

Usage:  python3 tools/cuts.py /path/to/raw-folder
  raw-folder holds IMG_6998.MOV, IMG_1219.MOV and "UTEM 2.m4a".
Writes  assets/base.mp4         (1080x1920, 60 fps, video only)
        assets/base_audio.wav   (48 kHz stereo; voice + room sound, sample-exact with the video)
        tools/map.json          (where every segment lands in the output)
Video and audio of each segment are cut at the same source times (the mic is shifted by MIC_OFFSET),
so the voice matches the picture in every scene.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl  # noqa: E402

RAW = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
W = "assets/.work"
os.makedirs(W, exist_ok=True)
SR = 48000
SRC = {"main": os.path.join(RAW, "IMG_6998.MOV"), "b": os.path.join(RAW, "IMG_1219.MOV")}
MIC = os.path.join(RAW, "UTEM 2.m4a")


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def loudnorm(src, dst, pre, target, start=None, dur=None):
    """Two-pass loudnorm of (a window of) src -> dst (48 kHz stereo wav)."""
    cut = (["-ss", str(start), "-t", str(dur)] if start is not None else [])
    out = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *cut, "-i", src, "-map", "0:a:0", "-af",
                          f"{pre},loudnorm=I={target}:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
    ln = (f"loudnorm=I={target}:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ff(*cut, "-i", src, "-map", "0:a:0", "-af", f"{pre},{ln}", "-ar", str(SR), "-ac", "2", dst)


def read_wav(p):
    w = wave.open(p)
    assert w.getframerate() == SR and w.getnchannels() == 2
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32)


# ---------------------------------------------------------------- audio sources (cleaned once, whole file)
print("audio: cleaning sources")
loudnorm(MIC, f"{W}/mic.wav", "highpass=f=80,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150", -16)
# outro speech exists only on the camera mic: clean harder, level to the same loudness as the mic
CAM_T0 = 124.0
loudnorm(SRC["main"], f"{W}/cam.wav", "highpass=f=110,afftdn=nf=-24,acompressor=threshold=-26dB:ratio=3:attack=8:release=150",
         -17, start=CAM_T0, dur=14.6)
loudnorm(SRC["main"], f"{W}/amb_main.wav", "highpass=f=60", -32)
loudnorm(SRC["b"], f"{W}/amb_b.wav", "highpass=f=60", -32)
pools = {"mic": read_wav(f"{W}/mic.wav"), "cam": read_wav(f"{W}/cam.wav"),
         "amb_main": read_wav(f"{W}/amb_main.wav"), "amb_b": read_wav(f"{W}/amb_b.wav")}
offsets = {"mic": edl.MIC_OFFSET, "cam": -CAM_T0, "amb_main": 0.0, "amb_b": 0.0}


def atempo_chain(k):
    parts = []
    while k > 2.0:
        parts.append("atempo=2.0")
        k /= 2.0
    parts.append(f"atempo={k:.6f}")
    return ",".join(parts)


# ---------------------------------------------------------------- segments
segs, t, audio = [], 0.0, []
listing = open(f"{W}/concat.txt", "w")
for i, row in enumerate(edl.SEGMENTS):
    sec, src, a, b, k, aud = row[:6]
    freeze = row[6] if len(row) > 6 else 0.0
    n_play = round((b - a) / k * edl.FPS)
    n_free = round(freeze * edl.FPS)
    out_d = (n_play + n_free) / edl.FPS
    vf = (f"setpts=(PTS-STARTPTS)/{k},fps={edl.FPS},scale=1080:1920:force_original_aspect_ratio=increase,"
          f"crop=1080:1920,format=yuv420p")
    if n_free:
        vf += f",tpad=stop_mode=clone:stop_duration={freeze}"
    vpath = f"{W}/v{i:02d}.mp4"
    ff("-ss", f"{a:.3f}", "-t", f"{b - a + 0.5:.3f}", "-i", SRC[src], "-an", "-vf", vf, "-frames:v", str(n_play + n_free),
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-g", str(edl.FPS), "-keyint_min", str(edl.FPS), "-sc_threshold", "0",
       "-video_track_timescale", "15360", vpath)
    listing.write(f"file 'v{i:02d}.mp4'\n")

    # audio: same source window, from the cleaned pool
    pool = {"mic": "mic", "cam": "cam", "amb": "amb_" + src}[aud]
    x = pools[pool]
    s0 = int(round((a + offsets[pool]) * SR))
    s1 = int(round((b + offsets[pool]) * SR))
    chunk = x[max(s0, 0):max(s1, 0)]
    if s0 < 0:
        chunk = np.vstack([np.zeros((-s0, 2), np.float32), chunk])
    if k != 1.0:
        tmp_in, tmp_out = f"{W}/a_in.wav", f"{W}/a_out.wav"
        with wave.open(tmp_in, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(chunk.astype(np.int16).tobytes())
        ff("-i", tmp_in, "-af", atempo_chain(k), "-ar", str(SR), tmp_out)
        chunk = read_wav(tmp_out)
    n_out = int(round(out_d * SR))
    chunk = chunk[:n_out]
    if len(chunk) < n_out:
        chunk = np.vstack([chunk, np.zeros((n_out - len(chunk), 2), np.float32)])
    # 12 ms fades at every edit so cuts never click
    f = int(0.012 * SR)
    ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
    chunk[:f] *= ramp
    play_end = int(round(n_play / edl.FPS * SR))
    chunk[max(play_end - f, 0):play_end] *= ramp[::-1][:min(f, play_end)]
    chunk[play_end:] = 0.0  # freeze frame is silent (SFX + end card carry it)
    audio.append(chunk)
    segs.append({"i": i, "section": sec, "src": src, "in": a, "out": b, "speed": k, "audio": aud,
                 "start": round(t, 4), "dur": round(out_d, 4), "play": round(n_play / edl.FPS, 4)})
    print(f"  {i:02d} {sec:5s} {src:4s} {a:7.2f}-{b:7.2f} x{k:<3} -> {t:7.3f} +{out_d:6.3f}")
    t += out_d
listing.close()

ff("-f", "concat", "-safe", "0", "-i", f"{W}/concat.txt", "-c", "copy", "-movflags", "+faststart", "assets/base.mp4")
full = np.clip(np.vstack(audio), -32768, 32767).astype(np.int16)
with wave.open("assets/base_audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(full.tobytes())
json.dump({"duration": round(t, 4), "segments": segs}, open("tools/map.json", "w"), indent=1)
print(f"base: {t:.3f}s ({int(t // 60)}:{t % 60:04.1f}), audio {len(full) / SR:.3f}s")
