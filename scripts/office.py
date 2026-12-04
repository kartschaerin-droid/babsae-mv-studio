#!/usr/bin/env python3
"""
data.json 을 안전하게 고치는 도구 (AI 직원들이 사용)
JSON 을 손으로 고치다 쉼표 하나 빠지면 오피스가 깨지니까, 항상 이 스크립트로 바꿔요.

사용 예
  python3 scripts/office.py start  bible-bot "뱁새 안경 스펙 정리 중"
  python3 scripts/office.py done   bible-bot "character_bible.md 초안 완성"
  python3 scripts/office.py done   editor-bot "요약을 slack에 공유" --deploy
  python3 scripts/office.py idle   audio-bot "바이블 승인 대기 중"
  python3 scripts/office.py log    qc-art-bot "Shot_03 REJECT — 안경 누락"
  python3 scripts/office.py approval bible-bot --title "캐릭터 바이블 v1" --channel notion \
        --preview "핵심 요약..." --stage STAGE_1_BIBLE --file 01_bible/character_bible.md \
        --qc PASS --gate bible_approved
  python3 scripts/office.py approval shot-maker-bot --title "Shot_01 프롬프트" --channel web \
        --preview "..." --stage STAGE_5_SHOTS --shot 1 --image 04_shots/Shot_01/preview.png --qc PASS
  python3 scripts/office.py tokens bible-bot 12000      (에너지 수동 기록, 보통은 update_usage.py 가 자동)
  python3 scripts/office.py morning                       (아침: 모두 idle 로, ✓ 지우기)
  python3 scripts/office.py stage STAGE_2_AUDIO           (현재 단계 표시 변경)
"""
import argparse
import json
import os
import tempfile
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data.json")
PROGRESS_PATH = os.path.join(ROOT, "03_progress", "progress.json")


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def today():
    return datetime.now().strftime("%Y-%m-%d")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, obj):
    """임시 파일에 먼저 쓰고 바꿔치기 → 쓰는 도중 꺼져도 파일이 깨지지 않아요."""
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.chmod(tmp, 0o644)  # 누구나 읽을 수 있는 보통 파일로
    os.replace(tmp, path)


def find_emp(data, emp_id):
    for e in data["employees"]:
        if e["id"] == emp_id:
            return e
    raise SystemExit(f"직원 '{emp_id}' 을(를) data.json 에서 찾지 못했어요.")


def add_log(data, emp_id, text, kind):
    data.setdefault("logs", []).append({"time": now_iso(), "employee": emp_id, "type": kind, "text": text})


def main():
    ap = argparse.ArgumentParser(description="AI 오피스 data.json 업데이트")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("start", "done", "idle", "log"):
        p = sub.add_parser(name)
        p.add_argument("employee")
        p.add_argument("text")
        if name == "done":
            p.add_argument("--deploy", action="store_true", help="자동 배포 건으로 기록")

    p = sub.add_parser("approval")
    p.add_argument("employee")
    p.add_argument("--title", required=True)
    p.add_argument("--channel", choices=["slack", "notion", "web"], required=True)
    p.add_argument("--preview", required=True)
    p.add_argument("--stage", default="")
    p.add_argument("--shot", type=int)
    p.add_argument("--image", default="")
    p.add_argument("--file", action="append", default=[], help="결과물 파일이나 폴더 (여러 번 쓸 수 있어요)")
    p.add_argument("--qc", default="")
    p.add_argument("--gate", default="", help="승인 시 progress.json 에서 true 로 바꿀 항목")

    p = sub.add_parser("tokens")
    p.add_argument("employee")
    p.add_argument("tokens", type=int)

    sub.add_parser("morning")
    p = sub.add_parser("stage")
    p.add_argument("stage")

    a = ap.parse_args()
    data = load_json(DATA_PATH)

    if a.cmd == "start":
        e = find_emp(data, a.employee)
        e["status"], e["current_task"] = "working", a.text
        add_log(data, a.employee, a.text, "start")
    elif a.cmd == "done":
        e = find_emp(data, a.employee)
        e["status"], e["current_task"] = "done", a.text
        add_log(data, a.employee, a.text, "deploy" if a.deploy else "done")
    elif a.cmd == "idle":
        e = find_emp(data, a.employee)
        e["status"], e["current_task"] = "idle", a.text
    elif a.cmd == "log":
        find_emp(data, a.employee)
        add_log(data, a.employee, a.text, "note")
    elif a.cmd == "approval":
        find_emp(data, a.employee)
        n = len(data.setdefault("approvals", [])) + 1
        card = {
            "id": f"apv-{datetime.now():%Y%m%d%H%M%S}-{n}",
            "title": a.title, "employee": a.employee, "stage": a.stage or data["studio"].get("current_stage", ""),
            "shot": a.shot, "channel": a.channel, "qc": a.qc, "preview": a.preview,
            "image": a.image, "file": a.file[0] if a.file else "", "files": a.file, "status": "pending", "created_at": now_iso(),
        }
        if a.gate:
            card["gate"] = a.gate
        data["approvals"].append(card)
        add_log(data, a.employee, f"결재함 등록: {a.title}", "note")
        print("결재 카드 등록:", card["id"])
    elif a.cmd == "tokens":
        e = find_emp(data, a.employee)
        u = e.setdefault("usage", {})
        if u.get("date") != today():
            u.update({"date": today(), "tokens_today": 0})
        u["tokens_today"] = u.get("tokens_today", 0) + a.tokens
        u["source"] = "manual"
    elif a.cmd == "morning":
        for e in data["employees"]:
            e["status"], e["current_task"] = "idle", "출근 완료 ☕"
            if e.get("usage", {}).get("date") != today():
                e["usage"] = {"date": today(), "tokens_today": 0, "source": "reset"}
    elif a.cmd == "stage":
        data["studio"]["current_stage"] = a.stage
        if os.path.exists(PROGRESS_PATH):
            prog = load_json(PROGRESS_PATH)
            prog["current_stage"] = a.stage
            save_json(PROGRESS_PATH, prog)

    data["updated_at"] = now_iso()
    save_json(DATA_PATH, data)
    print("data.json 업데이트 완료 ✓")


if __name__ == "__main__":
    main()
