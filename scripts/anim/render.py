#!/usr/bin/env python3
"""
컷 설계도 → 영상.   .venv/bin/python scripts/anim/render.py 04_shots/Shot_01/shot.json [--no-audio]

만드는 것 (같은 컷 폴더 안)
  video_vN.mp4          24fps 1920×1080, 길이 = 시나리오 컷 길이, 해당 구간 음원 포함
  stills_vN/still_*.jpg 처음·중간·끝 프레임 (아트검수용)
"""
import csv
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import ROOT, render  # noqa: E402


def scenario_row(n):
    p = os.path.join(ROOT, "02_preprod", "scenario_timecode.csv")
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if int(r["shot_id"]) == n:
            return r
    return None


def main():
    spec_path = os.path.abspath(sys.argv[1])
    folder = os.path.dirname(spec_path)
    spec = json.load(open(spec_path, encoding="utf-8"))
    shot = spec.get("shot")
    row = scenario_row(int(shot)) if shot else None
    if row and "duration" not in spec:
        spec["duration"] = float(row["duration_sec"])
    v = 1
    while os.path.exists(os.path.join(folder, f"video_v{v}.mp4")):
        v += 1
    out = os.path.join(folder, f"video_v{v}.mp4")
    silent = out.replace(".mp4", "_silent.mp4")
    stills = os.path.join(folder, f"stills_v{v}")
    os.makedirs(stills, exist_ok=True)
    n = render(spec, silent, stills)
    music = os.path.join(ROOT, "00_inputs", "Music.mp3")
    if row and "--no-audio" not in sys.argv and os.path.exists(music):
        exact = n / spec.get("fps", 24)   # 영상 프레임 수에 딱 맞춘 길이 (자르지 않음)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-ss", row["start_time"], "-t", f"{exact:.4f}",
                        "-i", music, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "apad", "-t", f"{exact:.4f}", out], check=True)
        os.remove(silent)
    else:
        os.replace(silent, out)
    print(json.dumps({"video": os.path.relpath(out, ROOT), "frames": n, "stills": os.path.relpath(stills, ROOT),
                      "duration": spec["duration"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
