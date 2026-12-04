#!/usr/bin/env python3
"""
Stage 2 · 음원 정밀 분석 (audio-bot 이 실행)

입력 : 00_inputs/ 안의 음원 1개 (.wav .mp3 .m4a .flac .aac .ogg)
       00_inputs/ 안의 가사 텍스트 (.txt, 파일명에 lyric/가사 가 들어가면 우선)
출력 : 02_preprod/audio_analysis.json   (모든 시간 0.01초 단위)
       02_preprod/audio_cue_sheet.md
       02_preprod/waveform_map.png

실행 : .venv/bin/python scripts/analyze_audio.py [--no-lyrics] [--model small]
"""
import argparse
import difflib
import glob
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUTS = os.path.join(ROOT, "00_inputs")
OUT = os.path.join(ROOT, "02_preprod")
AUDIO_EXT = (".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg")


def r2(x):
    return round(float(x), 2)


def find_audio():
    # 1순위: scan_inputs.py 가 정한 원본 음원 (파일 이름에 Music/음원/원곡)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from scan_inputs import scan
        m = scan().get("music")
        if m:
            return os.path.join(ROOT, m["path"])
    except Exception as e:
        print("ℹ️ 자동 인식 실패, 직접 찾을게요:", e)
    files = sorted(f for f in glob.glob(os.path.join(INPUTS, "**", "*"), recursive=True)
                   if f.lower().endswith(AUDIO_EXT))
    if not files:
        sys.exit("❌ 00_inputs/ 에 음원 파일(.wav/.mp3/.m4a 등)이 없어요.")
    if len(files) > 1:
        print("ℹ️ 음원이 여러 개라 첫 번째 파일을 사용해요:", os.path.basename(files[0]))
    return files[0]


def read_text_any(path):
    """txt/md 는 그대로, pdf 는 pypdf 로 글자만 뽑아요."""
    if path.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def find_lyrics(explicit=None):
    import unicodedata
    if not explicit:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from scan_inputs import scan
            lyr = scan().get("lyrics") or []
            if lyr:
                explicit = os.path.join(ROOT, lyr[0]["path"])
        except Exception:
            pass
    if explicit:
        text = unicodedata.normalize("NFC", read_text_any(explicit))
        lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
        return explicit, lines
    txts = sorted(t for t in glob.glob(os.path.join(INPUTS, "**", "*.txt"), recursive=True)
                  if not os.path.basename(t).startswith("여기에_"))
    pref = [t for t in txts if any(k in os.path.basename(t).lower() for k in ("lyric", "가사"))]
    path = (pref or txts or [None])[0]
    if not path:
        return None, []
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
    return path, lines


def detect_sections(y, sr, duration):
    import librosa
    import numpy as np
    hop = 512
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, hop_length=hop)
    feat = np.vstack([librosa.util.normalize(chroma, axis=1), librosa.util.normalize(mfcc, axis=1)])
    k = int(max(4, min(12, round(duration / 15))))  # 대략 15초에 한 번 전환
    bounds = librosa.segment.agglomerative(feat, k)
    times = sorted(set([0.0] + list(librosa.frames_to_time(bounds, sr=sr, hop_length=hop)) + [duration]))
    sections = []
    for i in range(len(times) - 1):
        if times[i + 1] - times[i] < 1.0:
            continue
        sections.append({"index": len(sections) + 1, "label": f"S{len(sections) + 1}",
                         "start": r2(times[i]), "end": r2(times[i + 1])})
    return sections


def transcribe(audio_path, model_name):
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio_path, language="ko", word_timestamps=True, vad_filter=False,
                               condition_on_previous_text=False, beam_size=5, no_speech_threshold=0.9)
    out = []
    for s in segs:
        out.append({"start": r2(s.start), "end": r2(s.end), "text": s.text.strip(),
                    "words": [{"start": r2(w.start), "end": r2(w.end), "word": w.word.strip()} for w in (s.words or [])]})
    return out


def _norm(t):
    import re
    return re.sub(r"[^0-9A-Za-z가-힣]", "", t)


def align_lyrics(whisper_segs, lyric_lines):
    """원본 가사 순서를 지키며(앞으로만 진행) whisper 단어 타이밍에 맞춰요.
    반복되는 후렴도 나올 때마다 따로 맞추고, 못 들은 줄은 앞뒤 사이에 글자 수 비례로 배분(estimated)."""
    words = [w for s in whisper_segs for w in (s.get("words") or []) if _norm(w["word"])]
    for w in words:
        w["n"] = _norm(w["word"])
    out, pos = [], 0
    for no, line in enumerate(lyric_lines, 1):
        target = _norm(line)
        best = (0.0, None, None)
        for i in range(pos, min(len(words), pos + 80)):
            acc = ""
            for j in range(i, min(len(words), i + 30)):
                acc += words[j]["n"]
                if len(acc) < len(target) * 0.5:
                    continue
                if len(acc) > len(target) * 1.7:
                    break
                sc = difflib.SequenceMatcher(None, acc, target).ratio() - 0.002 * (i - pos)
                if sc > best[0]:
                    best = (sc, i, j)
        row = {"line_no": no, "text": line, "start": None, "end": None, "heard": "", "match": r2(max(best[0], 0)), "estimated": True}
        if best[0] >= 0.45:
            _, i, j = best
            row.update({"start": r2(words[i]["start"]), "end": r2(words[j]["end"]),
                        "heard": " ".join(w["word"] for w in words[i:j + 1]), "estimated": False})
            pos = j + 1
        out.append(row)
    # 못 맞춘 줄: 앞뒤로 맞춘 줄 사이에 배분
    anchors = [k for k, r in enumerate(out) if not r["estimated"]]
    total_end = whisper_segs[-1]["end"] if whisper_segs else 0
    k = 0
    while k < len(out):
        if not out[k]["estimated"]:
            k += 1
            continue
        g0 = k
        while k < len(out) and out[k]["estimated"]:
            k += 1
        prev_end = out[g0 - 1]["end"] if g0 > 0 else (whisper_segs[0]["start"] if whisper_segs else 0)
        next_start = out[k]["start"] if k < len(out) else total_end
        gap = out[g0:k]
        span = max(next_start - prev_end, 0.5 * len(gap))
        chars = sum(max(len(_norm(r["text"])), 2) for r in gap)
        t = prev_end
        for r in gap:
            d = span * max(len(_norm(r["text"])), 2) / chars
            r["start"], r["end"] = r2(t), r2(t + d)
            t += d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-lyrics", action="store_true", help="가사 추출(faster-whisper) 건너뛰기")
    ap.add_argument("--lyrics", default=None, help="원본 가사 파일 경로(.txt/.md/.pdf)")
    ap.add_argument("--model", default="small", help="faster-whisper 모델 (tiny/base/small/medium)")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("❌ ffmpeg 가 없어요. 터미널에서  brew install ffmpeg  로 설치한 뒤 다시 실행해 주세요.")

    import librosa
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(OUT, exist_ok=True)
    audio_path = find_audio()
    print("🎵 분석할 음원:", os.path.relpath(audio_path, ROOT))
    y, sr = librosa.load(audio_path, sr=22050, mono=True)
    duration = librosa.get_duration(y=y, sr=sr)

    # 1) 템포·비트·다운비트(4/4 가정: 4비트마다, 가장 센 위상을 1박으로)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    beats = librosa.frames_to_time(beat_frames, sr=sr)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    strengths = onset[np.clip(beat_frames, 0, len(onset) - 1)] if len(beat_frames) else np.array([])
    phase = int(np.argmax([strengths[p::4].mean() if len(strengths[p::4]) else 0 for p in range(4)])) if len(strengths) else 0
    downbeats = beats[phase::4]

    # 2) 0.5초 단위 RMS 음압 곡선
    win = int(sr * 0.5)
    energy = []
    for i in range(0, len(y), win):
        chunk = y[i:i + win]
        rms = float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0
        energy.append({"t": r2(i / sr), "rms": round(rms, 4), "db": r2(20 * np.log10(rms + 1e-9))})

    # 3) 호흡·정적 구간 (최대 음압 대비 -35dB 아래가 0.3초 이상)
    hop = 256
    rms_f = librosa.feature.rms(y=y, hop_length=hop)[0]
    db_f = librosa.amplitude_to_db(rms_f, ref=np.max)
    quiet = db_f < -35
    silences, start = [], None
    for i, q in enumerate(np.append(quiet, False)):
        t = i * hop / sr
        if q and start is None:
            start = t
        elif not q and start is not None:
            if t - start >= 0.3:
                silences.append({"start": r2(start), "end": r2(min(t, duration)), "duration": r2(min(t, duration) - start)})
            start = None

    # 4) 곡 구조 전환점
    sections = detect_sections(y, sr, duration)

    # 5) 가사 타임스탬프
    lyric_path, lyric_lines = find_lyrics(args.lyrics)
    lyrics = []
    if not args.no_lyrics:
        try:
            print("🗣️ faster-whisper 로 한국어 가사 추출 중… (처음엔 모델 다운로드로 몇 분 걸려요)")
            cache = os.path.join(OUT, f"whisper_raw_{args.model}.json")
            if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(audio_path):
                segs = json.load(open(cache, encoding="utf-8"))
                print("⚡ 저장해 둔 whisper 결과 사용:", os.path.basename(cache))
            else:
                segs = transcribe(audio_path, args.model)
                json.dump(segs, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
            lyrics = align_lyrics(segs, lyric_lines) if lyric_lines else [
                {"start": s["start"], "end": s["end"], "text": s["text"], "corrected": False} for s in segs]
        except Exception as e:
            print("⚠️ 가사 추출 실패(나머지 분석은 계속):", e)

    result = {
        "source_file": os.path.relpath(audio_path, ROOT),
        "lyrics_file": os.path.relpath(lyric_path, ROOT) if lyric_path else None,
        "duration_sec": r2(duration),
        "bpm": r2(tempo),
        "time_signature_assumed": "4/4",
        "beats": [r2(b) for b in beats],
        "downbeats": [r2(b) for b in downbeats],
        "energy_curve": energy,
        "silence_segments": silences,
        "sections": sections,
        "lyrics_timestamps": lyrics,
        "lyrics_verified_against_original": bool(lyric_lines),
    }
    with open(os.path.join(OUT, "audio_analysis.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # 큐시트(사람이 읽는 표)
    def tc(s):
        return f"{int(s // 60):02d}:{s % 60:05.2f}"
    md = [f"# 음원 큐시트 — {os.path.basename(audio_path)}", "",
          f"- 총 길이: **{tc(duration)}** ({r2(duration)}초)", f"- BPM: **{r2(tempo)}** (4/4 가정)",
          f"- 비트 {len(beats)}개 · 마디(다운비트) {len(downbeats)}개 · 정적 구간 {len(silences)}개",
          f"- 가사 원본: {os.path.relpath(lyric_path, ROOT) if lyric_path else '**원본 가사 대조 안 됨** (00_inputs 에 가사 파일 없음 — faster-whisper 추출 결과 그대로, 오인식 가능)'}", "",
          "## 곡 구조(섹션)", "", "| 섹션 | 시작 | 끝 | 길이 | 평균 음압(dB) |", "|---|---|---|---|---|"]
    for s in sections:
        vals = [e["db"] for e in energy if s["start"] <= e["t"] < s["end"]] or [0]
        md.append(f"| {s['label']} | {tc(s['start'])} | {tc(s['end'])} | {r2(s['end'] - s['start'])}s | {r2(np.mean(vals))} |")
    md += ["", "## 호흡·정적 구간 (컷 전환 후보)", ""]
    md += [f"- {tc(s['start'])} → {tc(s['end'])} ({s['duration']}s)" for s in silences] or ["- 없음"]
    md += ["", "## 가사 타이밍", "", "| # | 시작 | 끝 | 가사 | 원본 대조 |", "|---|---|---|---|---|"]
    md += [f"| {l.get('line_no', '')} | {tc(l['start'])} | {tc(l['end'])} | {l['text']} | {('추정 ⚠️' if l.get('estimated') else '검출 ✓ ' + str(l.get('match', ''))) if lyric_lines else '원본 가사 대조 안 됨'} |"
           for l in lyrics] or ["| - | - | (가사 추출 안 함) | - |"]
    with open(os.path.join(OUT, "audio_cue_sheet.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    # 파형 맵
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 6), sharex=True)
    t = np.arange(len(y)) / sr
    ax1.plot(t[::20], y[::20], linewidth=0.4, color="#2B3A67")
    for b in downbeats:
        ax1.axvline(b, color="#5EE6C0", alpha=0.25, linewidth=0.6)
    for s in sections:
        ax1.axvline(s["start"], color="#ff5d73", linewidth=1.4)
        ax1.text(s["start"] + 0.3, ax1.get_ylim()[1] * 0.8, s["label"], color="#ff5d73", fontsize=8)
    for s in silences:
        ax1.axvspan(s["start"], s["end"], color="#ffd45e", alpha=0.3)
    ax1.set_title("Waveform · sections(red) · downbeats(mint) · silence(yellow)")
    ax2.plot([e["t"] for e in energy], [e["db"] for e in energy], color="#b18cff")
    ax2.set_ylabel("RMS dB (0.5s)")
    ax2.set_xlabel("seconds")
    ax2.set_xticks(np.arange(0, duration + 1, 10))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "waveform_map.png"), dpi=120)

    print(f"✅ 완료: 길이 {r2(duration)}초 · BPM {r2(tempo)} · 섹션 {len(sections)}개 · 가사 {len(lyrics)}줄")
    print("   → 02_preprod/audio_analysis.json, audio_cue_sheet.md, waveform_map.png")


if __name__ == "__main__":
    main()
