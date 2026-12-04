#!/usr/bin/env python3
"""
00_inputs/ 자동 인식 — 감독이 넣어둔 파일을 종류별로 분류해서
00_inputs/inputs_manifest.json 에 목록을 만들어요. (AI 직원들은 이 목록부터 읽어요)

규칙
  🎵 원본 음원(music)  : 파일 이름에 'music' / '음원' / '원곡' 이 들어간 음악 파일.
                         없으면 00_inputs 안의 음악 파일 중 가장 큰 파일.
  📝 가사(lyrics)      : 이름에 'lyric' / '가사' 가 들어간 .txt/.md/.docx/.pdf
  📋 기획안(plan)      : 그 밖의 문서(.pdf .md .txt .docx .hwp .pages .key .pptx)
  🎨 레퍼런스(reference): 이미지·영상 전부. 이름으로 세부 분류
                         character/캐릭터/char/sheet/시트 → character
                         style/화풍/mood/무드              → style
                         bg/배경/background/space/공간     → background
                         그 밖                              → general (바이블봇이 직접 보고 판단)
  하위 폴더도 모두 찾아요. 파일 이름은 자유롭게 지어도 돼요.

실행:  python3 scripts/scan_inputs.py
"""
import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUTS = os.path.join(ROOT, "00_inputs")
MANIFEST = os.path.join(INPUTS, "inputs_manifest.json")

AUDIO = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".aif", ".aiff"}
IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".bmp", ".tif", ".tiff"}
VIDEO = {".mp4", ".mov", ".webm", ".m4v"}
DOCS = {".pdf", ".md", ".txt", ".docx", ".doc", ".hwp", ".hwpx", ".pages", ".key", ".pptx", ".rtf"}
SKIP = {"inputs_manifest.json", "여기에_원본을_넣어주세요.md"}

REF_RULES = [
    ("character", ("character", "캐릭터", "char", "sheet", "시트", "turnaround", "턴어라운드")),
    ("style", ("style", "화풍", "mood", "무드", "texture", "질감", "brush")),
    ("background", ("bg", "배경", "background", "space", "공간", "location")),
]


def has(name, words):
    import unicodedata
    n = unicodedata.normalize("NFC", name).lower()   # 맥의 한글 파일명(자모 분리)도 인식
    return any(w in n for w in words)


def scan():
    files = []
    for dirpath, dirs, names in os.walk(INPUTS):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for n in names:
            if n.startswith(".") or n in SKIP:
                continue
            full = os.path.join(dirpath, n)
            files.append({
                "path": os.path.relpath(full, ROOT),
                "name": n,
                "ext": os.path.splitext(n)[1].lower(),
                "size_mb": round(os.path.getsize(full) / 1_000_000, 2),
                "modified": datetime.fromtimestamp(os.path.getmtime(full)).astimezone().isoformat(timespec="seconds"),
            })

    audios = [f for f in files if f["ext"] in AUDIO]
    named = [f for f in audios if has(f["name"], ("music", "음원", "원곡"))]
    music = (named or sorted(audios, key=lambda f: -f["size_mb"]) or [None])[0]

    out = {"scanned_at": datetime.now().astimezone().isoformat(timespec="seconds"),
           "music": music, "other_audio": [], "lyrics": [], "plan": [],
           "references": {"character": [], "style": [], "background": [], "general": []},
           "unknown": []}
    for f in files:
        if f is music:
            continue
        if f["ext"] in AUDIO:
            out["other_audio"].append(f)
        elif f["ext"] in DOCS and has(f["name"], ("lyric", "가사")):
            out["lyrics"].append(f)
        elif f["ext"] in DOCS:
            out["plan"].append(f)
        elif f["ext"] in IMAGE or f["ext"] in VIDEO:
            kind = next((k for k, words in REF_RULES if has(f["path"], words)), "general")
            out["references"][kind].append(f)
        else:
            out["unknown"].append(f)

    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    return out


def main():
    m = scan()
    refs = sum(len(v) for v in m["references"].values())
    if "--quiet" in sys.argv:
        return
    print("📥 00_inputs 자동 인식 결과")
    print("  🎵 원본 음원 :", m["music"]["path"] if m["music"] else "없음 ⚠️ (파일 이름에 Music 을 넣어주세요)")
    print("  📝 가사      :", ", ".join(f["name"] for f in m["lyrics"]) or "없음 (있으면 가사 타이밍이 더 정확해요)")
    print("  📋 기획안    :", ", ".join(f["name"] for f in m["plan"]) or "없음")
    print(f"  🎨 레퍼런스  : {refs}개", {k: len(v) for k, v in m["references"].items() if v})
    if m["unknown"]:
        print("  ❓ 모르는 형식:", ", ".join(f["name"] for f in m["unknown"]))
    print("  → 00_inputs/inputs_manifest.json 저장")


if __name__ == "__main__":
    main()
