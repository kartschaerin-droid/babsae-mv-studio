#!/usr/bin/env python3
"""
Gemini 로 컷 그림(키프레임)·영상 만들기  — 웹페이지 '🎥 제작' 탭이 이 스크립트를 실행해요.

  .venv/bin/python scripts/gemini_media.py image --shot 3            # Shot_03 키프레임 그림
  .venv/bin/python scripts/gemini_media.py video --shot 3            # Shot_03 영상 (키프레임 있으면 그걸로 시작)
  .venv/bin/python scripts/gemini_media.py video --prompt "자유 문장"   # 컷과 상관없는 시험 영상
  .venv/bin/python scripts/gemini_media.py models                     # 내 키로 쓸 수 있는 모델 확인

API 키: 프로젝트 폴더의 .env 파일  GEMINI_API_KEY=...   (웹페이지 제작 탭에서 저장)
결과물: 04_shots/Shot_XX/keyframe_vN.png, video_vN.mp4  (자유 영상은 05_postprod/gemini/)
모든 결과는 결재함(approvals)에 카드로 올라가요. 진행 상황은 05_postprod/gemini_jobs.json.
※ Gemini 영상(Veo)·이미지 생성은 Google 유료 사용량이에요.
"""
import argparse
import csv
import glob
import json
import os
import subprocess
import sys
import time
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from office import load_json, save_json, now_iso  # noqa: E402

JOBS = os.path.join(ROOT, "05_postprod", "gemini_jobs.json")
ENV = os.path.join(ROOT, ".env")
IMAGE_MODELS = ["gemini-3-pro-image-preview", "gemini-2.5-flash-image", "gemini-2.5-flash-image-preview"]
VIDEO_MODELS = ["veo-3.1-generate-preview", "veo-3.1-fast-generate-preview", "veo-3.0-generate-001",
                "veo-3.0-fast-generate-001", "veo-2.0-generate-001"]


def api_key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    if os.path.exists(ENV):
        for line in open(ENV, encoding="utf-8"):
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"')
    sys.exit("❌ Gemini API 키가 없어요. 웹페이지 '🎥 제작' 탭에서 키를 저장해 주세요.")


# ---------- 작업 기록 (웹페이지가 읽음) ----------
def job_update(job_id, **kw):
    jobs = load_json(JOBS) if os.path.exists(JOBS) else []
    for j in jobs:
        if j["id"] == job_id:
            j.update(kw, updated_at=now_iso())
            break
    else:
        jobs.append(dict(id=job_id, created_at=now_iso(), updated_at=now_iso(), **kw))
    save_json(JOBS, jobs[-50:])


def office(*args):
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "office.py"), *args],
                   cwd=ROOT, capture_output=True)


# ---------- 프롬프트 만들기 ----------
def read(path):
    p = os.path.join(ROOT, path)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def scenario_row(n):
    p = os.path.join(ROOT, "02_preprod", "scenario_timecode.csv")
    if not os.path.exists(p):
        return None
    for row in csv.DictReader(open(p, encoding="utf-8")):
        if str(row.get("shot_id")).strip() == str(n):
            return row
    return None


def fixed_phrases():
    """gemini_prompt_pack.md 의 캐릭터·화풍·네거티브 고정 문구(영문)를 최대한 찾아 씀"""
    pack = read("01_bible/gemini_prompt_pack.md")
    char = ("A small round white long-tailed tit (baepsae) office worker: egg-shaped fluffy white body, "
            "round charcoal glasses, sky-blue lanyard with a blue ID badge on the chest, dark grey wings and long tail feather, "
            "a small grey comma-shaped tuft on the head, a tiny knot on the left lanyard strand, a white crescent mark at the tail tip.")
    style = ("Warm, emotional 2D animation, watercolor washes with colored-pencil texture, soft paper grain, gentle light.")
    neg = "3D render, photorealistic, harsh black outlines, neon colors, missing glasses, missing ID badge, text, guide lines, watermark"
    return pack, char, style, neg


def build_prompt(n=None, free=None):
    pack, char, style, neg = fixed_phrases()
    if free:
        return f"{free}\n\nCharacter: {char}\nStyle: {style}", neg, None
    row = scenario_row(n) or {}
    shot_prompt = read(f"04_shots/Shot_{n:02d}/prompt.md")
    dur = float(row.get("duration_sec") or 6)
    scene = (f"Music video shot {n}. Scene: {row.get('action', '')}. Emotion: {row.get('emotion', '')}. "
             f"Lyric at this moment (do not render as text): {row.get('lyric', '')}.")
    if shot_prompt:
        scene += "\n\nDetailed direction from the storyboard/shot spec:\n" + shot_prompt[:3500]
    prompt = (f"{scene}\n\nCharacter (keep exactly as in the attached character sheet: same proportions and size): {char}\n"
              f"Style: {style}\nKeep the character identical to the reference sheet. No text, no guide lines.")
    return prompt, neg, dur

MONGLE_STYLE_EN = ("Style: soft, squishy, cozy pastel picture-book 2D animation (\"mongle-mongle\" feel). Flat pastel color fills with no "
    "texture, every shape rounded with soft corners, gentle hand-drawn outlines in warm brownish grey (#6B5651) that wobble "
    "slightly, almost no shading, a soft dreamy glow over the whole frame, bright airy palette (cream #F4EEEA, lavender floor "
    "#E9E3E8, sky #DCEBF6, mint #B8DDB0, pink #F4C9CF, warm light #FFE3A3), tiny white highlights on glass, cute small effect "
    "marks (sweat drop, sparkle, little wavy trembling lines) when emotion is needed. No watercolor blotches, no paper grain, "
    "no pencil texture, no dark vignette, no harsh shadows, no text.")

FLOW_STYLE_EN = ("Style: a hand-painted 2D animated feature film still. Painterly backgrounds with real depth and gentle depth of "
    "field, soft natural window light, cool blue-grey indoor shadows against warm peach and cream highlights, slightly "
    "desaturated realistic colors, a light atmospheric haze, delicate soft shading on the character's fluffy white feathers, "
    "clean thin linework on the character and props, calm cinematic framing and slow camera movement. Not photorealistic, "
    "not 3D CGI, no thick black outlines, no neon colors, no text, no logos, no watermark.")


def app_prompt(n):
    """Gemini 앱(gemini.google.com)에 그대로 붙여 넣을 영상 프롬프트.
    비디오팀(shot-maker-bot)이 04_shots/Shot_XX/prompt.md 에 '## Gemini 앱 프롬프트' 섹션을 쓰면 그걸 우선 써요."""
    import re as _re
    spec = read(f"04_shots/Shot_{n:02d}/prompt.md") or ""
    m = _re.search(r"##\s*Gemini 앱 프롬프트\s*\n(.*?)(?=\n## |\Z)", spec, _re.S)
    pack0 = read("01_bible/gemini_prompt_pack.md") or ""
    m_e = _re.search(r"###\s*1-E\.[^\n]*\n+```\n(.*?)```", pack0, _re.S)
    old_style = m_e.group(1).strip() if m_e else None
    if m and m.group(1).strip():
        txt = m.group(1).strip().strip("`").strip()
        for old in (old_style, MONGLE_STYLE_EN):   # 예전 화풍 문장은 최종 화풍(Flow 질감)으로 교체
            if old and old in txt:
                txt = txt.replace(old, FLOW_STYLE_EN)
        return txt, "video-team"
    pack = read("01_bible/gemini_prompt_pack.md") or ""
    def blk(title):
        m = _re.search(r"###\s*" + _re.escape(title) + r"[^\n]*\n+```\n(.*?)```", pack, _re.S)
        return m.group(1).strip() if m else ""
    a, c, e = blk("1-A."), blk("1-C."), blk("1-E.")
    negm = _re.search(r"## ③[^\n]*\n+###\s*EN\s*\n+```\n(.*?)```", pack, _re.S)
    if a and c and e:
        row = scenario_row(n) or {}
        dur = float(row.get("duration_sec") or 6)
        sec = max(4, min(8, round(dur)))
        return ("\n\n".join([
            f"Create a 16:9 video, about {sec} seconds, no dialogue, no on-screen text.\n"
            "Use the attached character sheet as the one and only design of the main character.",
            f"Scene: {row.get('action', '')} Mood: {row.get('emotion', '')}.",
            a, c, FLOW_STYLE_EN, (negm.group(1).strip() if negm else ""),
            "If anything conflicts, the attached character sheet wins. Do not redesign, restyle or simplify the character."])), "auto"
    prompt, neg, dur = build_prompt(n)
    prompt = (prompt.replace(" (keep exactly as in the attached character sheet: same proportions and size)", "")
                    .replace("Keep the character identical to the reference sheet. ", ""))
    sec = max(4, min(8, round(dur or 6)))
    return (f"Create a 16:9 video, about {sec} seconds, no dialogue, no on-screen text.\n{prompt}\nAvoid: {neg}."), "auto"


def reference_images():
    refs = []
    for p in ["01_bible/character_sheet_360.png", "01_bible/character_sheet_expressions.png"]:
        if os.path.exists(os.path.join(ROOT, p)):
            refs.append(os.path.join(ROOT, p))
    if not refs:
        refs = sorted(glob.glob(os.path.join(ROOT, "00_inputs", "*.png")))[:1]
    return refs


def next_version(folder, stem, ext):
    v = 1
    while os.path.exists(os.path.join(folder, f"{stem}_v{v}.{ext}")):
        v += 1
    return os.path.join(folder, f"{stem}_v{v}.{ext}"), v


def pick_model(client, prefs, kind):
    try:
        names = [m.name.split("/")[-1] for m in client.models.list()]
    except Exception:
        return prefs[0]
    for p in prefs:
        if p in names:
            return p
    cands = sorted([n for n in names if kind in n], reverse=True)
    if not cands and kind == "veo":
        raise RuntimeError("이 API 키로는 영상(Veo) 모델을 쓸 수 없어요 — Google AI Studio 에서 '결제 설정'을 해서 유료 등급으로 올려야 영상이 열려요.")
    return cands[0] if cands else prefs[0]


# ---------- 실행 ----------
def make_image(client, types, n, job_id):
    from PIL import Image
    prompt, neg, _ = build_prompt(n)
    model = pick_model(client, IMAGE_MODELS, "image")
    job_update(job_id, status="running", message=f"{model} 로 Shot_{n:02d} 그림 그리는 중")
    contents = [prompt + f"\nAvoid: {neg}. 16:9 cinematic frame."] + [Image.open(p) for p in reference_images()]
    resp = client.models.generate_content(model=model, contents=contents)
    folder = os.path.join(ROOT, "04_shots", f"Shot_{n:02d}")
    os.makedirs(folder, exist_ok=True)
    out, v = next_version(folder, "keyframe", "png")
    for part in resp.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            open(out, "wb").write(part.inline_data.data)
            break
    else:
        raise RuntimeError("Gemini 가 그림을 돌려주지 않았어요: " + (resp.text or "")[:300])
    rel = os.path.relpath(out, ROOT)
    office("approval", "shot-maker-bot", "--title", f"Shot_{n:02d} · Gemini 키프레임 v{v}", "--channel", "web",
           "--preview", f"{model} 로 생성한 Shot_{n:02d} 첫 장면 그림. 캐릭터 시트 첨부 생성.",
           "--stage", "STAGE_5_SHOTS", "--shot", str(n), "--file", rel, "--image", rel)
    office("log", "shot-maker-bot", f"Gemini 키프레임 생성: {rel}")
    return rel


def make_video(client, types, n, free, job_id):
    prompt, neg, dur = build_prompt(n, free)
    model = pick_model(client, VIDEO_MODELS, "veo")
    job_update(job_id, status="running", message=f"{model} 에 영상 요청 중")
    start_img = None
    if n:
        kfs = sorted(glob.glob(os.path.join(ROOT, "04_shots", f"Shot_{n:02d}", "keyframe_v*.png")), key=os.path.getmtime)
        if kfs:
            start_img = kfs[-1]
    secs = min([4, 6, 8], key=lambda s: abs(s - (dur or 8)))
    cfg = dict(aspect_ratio="16:9", negative_prompt=neg, duration_seconds=secs, number_of_videos=1)
    kwargs = dict(model=model, prompt=prompt)
    if start_img:
        kwargs["image"] = types.Image(image_bytes=open(start_img, "rb").read(), mime_type="image/png")
    else:
        # 키프레임이 없으면 캐릭터 시트를 '참조 이미지'로 (지원하는 모델만)
        try:
            refs = [types.VideoGenerationReferenceImage(
                image=types.Image(image_bytes=open(p, "rb").read(), mime_type="image/png"), reference_type="asset")
                for p in reference_images()[:3]]
            cfg["reference_images"] = refs
        except Exception:
            pass
    try:
        op = client.models.generate_videos(config=types.GenerateVideosConfig(**cfg), **kwargs)
    except Exception as e:
        # 모델이 지원하지 않는 옵션이면 빼고 다시
        print("옵션 줄여서 재시도:", e)
        for k in ("reference_images", "duration_seconds", "negative_prompt"):
            cfg.pop(k, None)
        op = client.models.generate_videos(config=types.GenerateVideosConfig(**cfg), **kwargs)
    t0 = time.time()
    while not op.done:
        job_update(job_id, status="running", message=f"{model} 영상 만드는 중… {int(time.time() - t0)}초")
        time.sleep(10)
        op = client.operations.get(op)
    if getattr(op, "error", None):
        raise RuntimeError(str(op.error))
    vids = (op.response.generated_videos if op.response else None) or []
    if not vids:
        raise RuntimeError("영상이 만들어지지 않았어요 (안전 필터 등). 문장을 바꿔 다시 시도해 주세요.")
    folder = os.path.join(ROOT, "04_shots", f"Shot_{n:02d}") if n else os.path.join(ROOT, "05_postprod", "gemini")
    os.makedirs(folder, exist_ok=True)
    out, v = next_version(folder, "video", "mp4")
    client.files.download(file=vids[0].video)
    vids[0].video.save(out)
    rel = os.path.relpath(out, ROOT)
    title = f"Shot_{n:02d} · Gemini 영상 v{v} ({secs}초)" if n else f"Gemini 시험 영상 v{v}"
    args = ["approval", "editor-bot" if not n else "shot-maker-bot", "--title", title, "--channel", "web",
            "--preview", f"{model} 생성 · {'키프레임에서 시작' if start_img else '캐릭터 시트 참조'} · 프롬프트: {(free or prompt)[:200]}",
            "--stage", "STAGE_5_SHOTS", "--file", rel]
    if n:
        args += ["--shot", str(n)]
    office(*args)
    office("log", "shot-maker-bot", f"Gemini 영상 생성: {rel}")
    return rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["image", "video", "models"])
    ap.add_argument("--shot", type=int)
    ap.add_argument("--prompt")
    ap.add_argument("--job", default=f"job-{datetime.now():%H%M%S}")
    a = ap.parse_args()
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key())
    if a.kind == "models":
        for m in client.models.list():
            n = m.name.split("/")[-1]
            if "veo" in n or "image" in n:
                print(n)
        return
    label = f"Shot_{a.shot:02d}" if a.shot else "자유 프롬프트"
    job_update(a.job, kind=a.kind, shot=a.shot, label=label, status="running", message="시작")
    office("start", "shot-maker-bot", f"Gemini {('그림' if a.kind == 'image' else '영상')} 생성 중 · {label}")
    try:
        if a.kind == "image":
            if not a.shot:
                sys.exit("--shot 번호가 필요해요")
            rel = make_image(client, types, a.shot, a.job)
        else:
            rel = make_video(client, types, a.shot, a.prompt, a.job)
        job_update(a.job, status="done", message="완료 → 결재함에 올렸어요", file=rel)
        office("done", "shot-maker-bot", f"Gemini {label} 완료")
        print("✅", rel)
    except Exception as e:
        msg = str(e)
        if "API key" in msg or "PERMISSION" in msg or "401" in msg or "403" in msg:
            msg = "API 키가 틀렸거나 권한이 없어요: " + msg[:200]
        elif "429" in msg or "quota" in msg.lower() or "billing" in msg.lower():
            msg = "사용 한도/결제 설정 문제예요 (Google AI Studio 결제 확인): " + msg[:200]
        job_update(a.job, status="error", message=msg[:400])
        office("idle", "shot-maker-bot", "Gemini 작업 실패 — 제작 탭 확인")
        print("❌", msg)
        sys.exit(1)


if __name__ == "__main__":
    main()
