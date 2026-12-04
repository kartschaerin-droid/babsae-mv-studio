#!/usr/bin/env python3
"""
감독이 웹페이지에서 [승인]/[수정 요청]/[반려]를 누르거나 💬 지령을 보내면
server.py 가 kick() 을 불러 Claude Code(헤드리스)를 즉시 깨워요. → 10분 대기 없음.

  - 이미 일하는 중이면 '한 번 더' 표시만 남기고, 끝나자마자 다시 확인해요(겹쳐 실행 안 함).
  - 작업 기록: 03_progress/worker.log
  - 수동 실행: python3 scripts/dispatch.py
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "03_progress")
LOCK = os.path.join(PROG, ".worker.lock")
RERUN = os.path.join(PROG, ".worker.rerun")
LOG = os.path.join(PROG, "worker.log")
CLAUDE = os.path.expanduser("~/.local/bin/claude")
ALLOWED = ["Read", "Write", "Edit", "Glob", "Grep", "Agent",
           "Bash(python3:*)", "Bash(.venv/bin/python:*)", "Bash(ffmpeg:*)", "Bash(ffprobe:*)",
           "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(grep:*)", "Bash(mkdir:*)",
           "Bash(cp:*)", "Bash(mv:*)", "Bash(cd:*)", "Bash(wc:*)"]


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except Exception:
        return False


def available():
    return os.path.exists(CLAUDE)


def kick():
    """서버에서 부르는 함수: 일꾼이 없으면 띄우고, 있으면 '한 번 더' 표시."""
    if not available():
        return "no-claude"
    try:
        pid = int(open(LOCK).read().strip())
        if alive(pid):
            open(RERUN, "w").write(str(time.time()))
            return "queued"
    except Exception:
        pass
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--loop"], cwd=ROOT,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return "started"


def has_work():
    out = subprocess.run([sys.executable, "scripts/pending_decisions.py"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    chat = subprocess.run([sys.executable, "scripts/chat.py", "pending"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return out not in ("", "[]") or chat not in ("", "[]")


def loop():
    open(LOCK, "w").write(str(os.getpid()))
    prompt = open(os.path.join(ROOT, "scripts", "worker_prompt.md"), encoding="utf-8").read()
    try:
        for _ in range(5):  # 연달아 최대 5번까지 이어서 처리
            if os.path.exists(RERUN):
                os.remove(RERUN)
            if not has_work():
                break
            with open(LOG, "a", encoding="utf-8") as log:
                log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} 즉시 처리 시작 =====\n")
                log.flush()
                subprocess.run([CLAUDE, "-p", prompt, "--allowedTools", *ALLOWED],
                               cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
            if not os.path.exists(RERUN) and not has_work():
                break
    finally:
        try:
            os.remove(LOCK)
        except Exception:
            pass


if __name__ == "__main__":
    loop() if "--loop" in sys.argv else print(kick())
