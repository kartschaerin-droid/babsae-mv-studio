#!/usr/bin/env python3
"""
웹페이지 💬 채팅창 ↔ Claude 연결
감독이 웹페이지에서 보낸 지령은 03_progress/director_chat.jsonl 에 쌓이고,
Claude(10분마다 자동 실행 또는 대화 중인 Claude)가 처리한 뒤 답장을 남겨요.

  python3 scripts/chat.py pending              → 아직 처리 안 한 감독 지령(JSON)
  python3 scripts/chat.py reply "답장 내용"      → 채팅창에 Claude 답장 남기기
  python3 scripts/chat.py working <id>          → 그 지령을 '처리 중'으로 표시
  python3 scripts/chat.py done <id>             → 그 지령을 '처리 완료'로 표시
"""
import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "03_progress", "director_chat.jsonl")


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read_all():
    if not os.path.exists(LOG):
        return []
    out = []
    for l in open(LOG, encoding="utf-8"):
        try:
            out.append(json.loads(l))
        except Exception:
            pass
    return out


def write_all(rows):
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, LOG)


def add(sender, text):
    rows = read_all()
    msg = {"id": f"m{datetime.now():%m%d%H%M%S%f}"[:15], "time": now(), "from": sender, "text": text,
           "status": "new" if sender == "director" else "done"}
    rows.append(msg)
    write_all(rows)
    return msg


def set_status(mid, status):
    rows = read_all()
    for r in rows:
        if r["id"] == mid:
            r["status"] = status
    write_all(rows)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pending"
    if cmd == "pending":
        print(json.dumps([r for r in read_all() if r["from"] == "director" and r["status"] in ("new", "working")],
                         ensure_ascii=False, indent=2))
    elif cmd == "reply":
        add("claude", " ".join(sys.argv[2:]))
        print("답장을 남겼어요.")
    elif cmd in ("working", "done"):
        set_status(sys.argv[2], cmd)
        print("표시 완료:", sys.argv[2], cmd)
