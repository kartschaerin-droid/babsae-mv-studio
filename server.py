#!/usr/bin/env python3
"""
뱁새 스테이션 AI 오피스 — 내 컴퓨터 전용 작은 웹서버

하는 일
  1) 이 폴더의 파일(index.html, data.json, images/ ...)을 브라우저에 보여줘요.
  2) 감독실에서 [승인] [수정 요청] [반려] 버튼을 누르면
     data.json(결재함)과 03_progress/progress.json(컷 잠금 상태)에 저장해요.
     결정 내역은 03_progress/director_decisions.jsonl 에도 한 줄씩 남아서
     AI 직원들이 다음 작업 때 읽을 수 있어요.

실행:  python3 server.py      (또는 run_office.command 더블클릭)
"""
import http.server
import json
import os
import socketserver
import sys
import webbrowser
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from office import load_json, save_json, now_iso, DATA_PATH, PROGRESS_PATH  # noqa: E402

DECISIONS_PATH = os.path.join(ROOT, "03_progress", "director_decisions.jsonl")
LABEL = {"approved": "승인", "revision": "수정 요청", "rejected": "반려"}


def apply_decision(approval_id, decision, note):
    data = load_json(DATA_PATH)
    card = next((a for a in data.get("approvals", []) if a.get("id") == approval_id), None)
    if card is None:
        raise ValueError("결재 카드를 찾지 못했어요: " + approval_id)
    if decision not in LABEL:
        raise ValueError("알 수 없는 결정: " + decision)

    card["status"] = decision
    card["decided_at"] = now_iso()
    if note:
        card["director_note"] = note
    data.setdefault("logs", []).append({
        "time": now_iso(), "employee": card.get("employee", ""), "type": "decision",
        "text": f"감독 {LABEL[decision]}: {card.get('title', '')}" + (f" — {note}" if note else ""),
    })
    data["updated_at"] = now_iso()

    # 컷(Shot) 카드라면 progress.json 의 잠금 상태도 함께 바꿔요
    progress = load_json(PROGRESS_PATH)
    shot_no = card.get("shot")
    if shot_no:
        shot = next((s for s in progress["shots"] if s["id"] == int(shot_no)), None)
        if shot:
            if decision == "approved":
                shot["status"] = "APPROVED"
                shot["approved_at"] = now_iso()
                if progress.get("current_locked_shot") == shot["id"] and shot["id"] < len(progress["shots"]):
                    progress["current_locked_shot"] = shot["id"] + 1
            else:
                shot["status"] = "REVISION"
                shot["revision_count"] = shot.get("revision_count", 0) + 1
    # 단계 관문 카드(gate: "bible_approved" 등)라면 해당 플래그를 켜요
    gate = card.get("gate")
    if gate and decision == "approved" and gate in progress:
        progress[gate] = True

    save_json(PROGRESS_PATH, progress)
    save_json(DATA_PATH, data)
    with open(DECISIONS_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": now_iso(), "approval_id": approval_id, "title": card.get("title"),
                            "shot": shot_no, "decision": decision, "note": note}, ensure_ascii=False) + "\n")


socketserver.TCPServer.allow_reuse_address = True


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        from urllib.parse import urlparse, unquote
        # 숨김 파일(.env 의 API 키, .venv 등)은 절대 브라우저로 내보내지 않아요
        if any(part.startswith(".") for part in unquote(urlparse(self.path).path).split("/") if part):
            self.send_error(404)
            return
        if self.path.startswith("/api/chat"):
            import chat
            return self.send_json(chat.read_all()[-150:])
        if self.path.startswith("/api/gemini/status"):
            has_key = os.path.exists(os.path.join(ROOT, ".env")) and "GEMINI_API_KEY=" in open(os.path.join(ROOT, ".env"), encoding="utf-8").read()
            return self.send_json({"connected": has_key})
        if self.path.startswith("/api/gemini/jobs"):
            p = os.path.join(ROOT, "05_postprod", "gemini_jobs.json")
            return self.send_json(json.load(open(p, encoding="utf-8")) if os.path.exists(p) else [])
        if self.path.startswith("/api/make/prompt"):
            from urllib.parse import urlparse, parse_qs
            prog = load_json(PROGRESS_PATH)
            if not prog.get("storyboard_approved"):
                return self.send_json({"locked": True, "message": "컷 콘티(Stage 4)를 감독님이 승인하면 열려요."})
            n = int(parse_qs(urlparse(self.path).query).get("shot", ["1"])[0])
            import gemini_media
            text, source = gemini_media.app_prompt(n)
            files = sorted(os.listdir(os.path.join(ROOT, "04_shots", f"Shot_{n:02d}"))) if os.path.isdir(os.path.join(ROOT, "04_shots", f"Shot_{n:02d}")) else []
            return self.send_json({"locked": False, "shot": n, "prompt": text, "source": source,
                                   "current_locked_shot": prog.get("current_locked_shot"),
                                   "files": [f"04_shots/Shot_{n:02d}/{f}" for f in files if not f.startswith(".")]})
        if self.path.startswith("/api/shots"):
            import csv
            p = os.path.join(ROOT, "02_preprod", "scenario_timecode.csv")
            rows = list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
            return self.send_json(rows)
        # /api/list?paths=["01_bible/character_bible.md", "04_shots/Shot_01/"]
        # → 결재 카드에 적힌 파일·폴더 안의 실제 파일 목록(JSON)
        if self.path.startswith("/api/inputs"):
            # 00_inputs 를 그때그때 다시 훑어서 새로 넣은 파일도 바로 인식
            from scan_inputs import scan
            body = json.dumps(scan(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.startswith("/api/outputs"):
            # 직원 결과물 폴더의 파일 목록 (최근 것 먼저)
            out = []
            for top in ("01_bible", "02_preprod", "03_progress", "04_shots", "05_postprod"):
                for dirpath, dirs, files in os.walk(os.path.join(ROOT, top)):
                    dirs[:] = [d for d in dirs if not d.startswith(".")]
                    for f in files:
                        if f.startswith(".") or f.endswith(".tmp"):
                            continue
                        full = os.path.join(dirpath, f)
                        out.append({"path": os.path.relpath(full, ROOT), "mtime": int(os.path.getmtime(full)),
                                    "size": os.path.getsize(full)})
            out.sort(key=lambda x: -x["mtime"])
            body = json.dumps(out[:500], ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.startswith("/api/list"):
            from urllib.parse import urlparse, parse_qs
            try:
                paths = json.loads(parse_qs(urlparse(self.path).query).get("paths", ["[]"])[0])
            except Exception:
                paths = []
            out = []
            for rel in paths:
                full = os.path.realpath(os.path.join(ROOT, rel))
                if not full.startswith(ROOT + os.sep):
                    continue  # 프로젝트 폴더 밖은 보여주지 않아요
                if os.path.isdir(full):
                    for dirpath, dirs, files in os.walk(full):
                        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
                        for f in sorted(files):
                            if not f.startswith("."):
                                out.append(os.path.relpath(os.path.join(dirpath, f), ROOT))
                elif os.path.isfile(full):
                    out.append(os.path.relpath(full, ROOT))
            body = json.dumps(out[:200], ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    # Gemini 앱(gemini.google.com)에서 만든 영상을 오피스로 바로 가져오기
    # 다른 사이트는 못 쓰게 Origin 을 gemini.google.com 으로만 제한해요
    IMPORT_ORIGINS = ("https://gemini.google.com", "https://contribution.usercontent.google.com")

    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin in self.IMPORT_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def import_media(self):
        from urllib.parse import urlparse, parse_qs
        import subprocess
        o = self.headers.get("Origin", "")
        if not (o == "" or o in self.IMPORT_ORIGINS or o.startswith(("http://localhost:", "http://127.0.0.1:"))):
            self.send_response(403); self.end_headers(); return
        if not load_json(PROGRESS_PATH).get("storyboard_approved"):
            self.send_response(403); self._cors(); self.end_headers()
            self.wfile.write("컷 콘티 승인 전이라 아직 올릴 수 없어요.".encode("utf-8")); return
        q = parse_qs(urlparse(self.path).query)
        shot = int(q.get("shot", ["0"])[0] or 0)
        ext = ".png" if q.get("kind", ["video"])[0] == "image" else ".mp4"
        length = int(self.headers.get("Content-Length", 0))
        if not 0 < length < 300_000_000:
            self.send_response(400); self._cors(); self.end_headers(); return
        data = self.rfile.read(length)
        folder = os.path.join(ROOT, "04_shots", f"Shot_{shot:02d}") if shot else os.path.join(ROOT, "05_postprod", "gemini")
        os.makedirs(folder, exist_ok=True)
        stem = "video" if ext == ".mp4" else "keyframe"
        n = 1
        while os.path.exists(os.path.join(folder, f"{stem}_v{n}{ext}")):
            n += 1
        out = os.path.join(folder, f"{stem}_v{n}{ext}")
        with open(out, "wb") as f:
            f.write(data)
        rel = os.path.relpath(out, ROOT)
        title = (f"Shot_{shot:02d} 영상 v{n} (Gemini 앱)" if shot else f"Gemini 앱 영상 v{n}")
        cmd = [sys.executable, os.path.join(ROOT, "scripts", "office.py"), "approval", "shot-maker-bot",
               "--title", title, "--channel", "web",
               "--preview", "Gemini 앱에서 만든 영상을 가져왔어요. 결과물에서 재생해 보고 승인/수정 요청해 주세요.",
               "--file", rel]
        if shot:
            cmd += ["--shot", str(shot), "--stage", "STAGE_5_SHOTS"]
        subprocess.run(cmd, cwd=ROOT)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"saved": rel}, ensure_ascii=False).encode("utf-8"))

    def do_POST(self):
        if self.path.startswith("/api/import"):
            return self.import_media()
        if self.path == "/api/chat":
            import chat
            text = (self.read_body().get("text") or "").strip()
            if not text:
                return self.send_json({"error": "빈 메시지"}, 400)
            msg = chat.add("director", text[:4000])
            import dispatch
            msg["worker"] = dispatch.kick()   # 💬 지령 → 직원 즉시 출동
            return self.send_json(msg)
        if self.path == "/api/gemini/key":
            key = (self.read_body().get("key") or "").strip()
            if len(key) < 20 or "\n" in key or " " in key:
                return self.send_json({"error": "키 모양이 이상해요. Google AI Studio 에서 복사한 키를 그대로 붙여 넣어 주세요."}, 400)
            env = os.path.join(ROOT, ".env")
            lines = [l for l in (open(env, encoding="utf-8").read().splitlines() if os.path.exists(env) else [])
                     if not l.startswith("GEMINI_API_KEY=")]
            lines.append("GEMINI_API_KEY=" + key)
            with open(env, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            os.chmod(env, 0o600)
            return self.send_json({"connected": True})
        if self.path == "/api/gemini/run":
            import subprocess
            b = self.read_body()
            kind = b.get("kind")
            if kind not in ("image", "video"):
                return self.send_json({"error": "kind 는 image 또는 video"}, 400)
            job = f"job-{datetime.now():%H%M%S%f}"[:14]
            cmd = [os.path.join(ROOT, ".venv", "bin", "python"), os.path.join(ROOT, "scripts", "gemini_media.py"), kind, "--job", job]
            if b.get("shot"):
                cmd += ["--shot", str(int(b["shot"]))]
            if b.get("prompt"):
                cmd += ["--prompt", str(b["prompt"])[:3000]]
            log = open(os.path.join(ROOT, "05_postprod", f"gemini_{job}.log"), "w")
            subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            return self.send_json({"job": job})
        if self.path != "/api/decision":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            apply_decision(body.get("id", ""), body.get("decision", ""), (body.get("note") or "").strip())
            import dispatch
            dispatch.kick()   # 승인·수정 요청·반려 → 직원 즉시 출동 (10분 대기 없음)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        except Exception as e:  # 초보자도 볼 수 있게 에러 문장을 그대로 돌려줘요
            self.send_response(400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(str(e).encode("utf-8"))

    def log_message(self, fmt, *args):  # 터미널을 조용하게
        if self.command == "POST":
            sys.stderr.write(f"[{datetime.now():%H:%M:%S}] 결재 처리: {args[0]}\n")


def main():
    port = 8000
    for p in range(8000, 8011):
        try:
            httpd = socketserver.ThreadingTCPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue
    else:
        print("8000~8010 포트가 모두 사용 중이에요. 다른 오피스 창을 닫고 다시 실행해 주세요.")
        sys.exit(1)
    url = f"http://localhost:{port}"
    print(f"\n🛰️  뱁새 스테이션 AI 오피스가 열렸어요 → {url}")
    print("   이 창을 닫거나 Ctrl+C 를 누르면 오피스가 꺼져요.\n")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    with httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    main()
