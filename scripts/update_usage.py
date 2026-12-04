#!/usr/bin/env python3
"""
클로드 코드 사용량(토큰) → 직원별 '에너지' 로 기록

방법 1 (기본, 설치 필요 없음)
  클로드 코드는 대화 기록을 ~/.claude/projects/ 에 .jsonl 파일로 저장해요.
  서브에이전트(직원)를 부를 때마다 "이 직원이 토큰을 몇 개 썼는지(totalTokens)"가
  기록에 남기 때문에, 오늘 날짜 기록만 골라 직원별로 더해요.

방법 2 (선택) ccusage
  Node.js 가 설치되어 있으면 무료 도구 ccusage 로 '오늘 전체 사용량'도 함께 기록해요.
  (npx ccusage@latest daily --json)

실행:  python3 scripts/update_usage.py
"""
import glob
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from office import load_json, save_json, now_iso, today, DATA_PATH  # noqa: E402

CLAUDE_DIR = os.path.expanduser("~/.claude/projects")


def local_day(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
    except Exception:
        return ""


def scan_transcripts(employee_ids, day):
    tokens = {e: 0 for e in employee_ids}
    start_of_day = datetime.strptime(day, "%Y-%m-%d").timestamp()
    files = [f for f in glob.glob(os.path.join(CLAUDE_DIR, "**", "*.jsonl"), recursive=True)
             if os.path.getmtime(f) >= start_of_day]
    seen = set()
    for path in files:
        call_owner = {}  # tool_use_id -> 직원 id
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    try:
                        row = json.loads(line)
                    except Exception:
                        continue
                    msg = row.get("message") or {}
                    content = msg.get("content") if isinstance(msg, dict) else None
                    if not isinstance(content, list):
                        continue
                    if row.get("type") == "assistant":
                        for c in content:
                            if c.get("type") == "tool_use":
                                st = (c.get("input") or {}).get("subagent_type")
                                if st in tokens:
                                    call_owner[c.get("id")] = st
                    elif row.get("type") == "user":
                        result = row.get("toolUseResult")
                        if not isinstance(result, dict) or "totalTokens" not in result:
                            continue
                        if local_day(row.get("timestamp", "")) != day:
                            continue
                        for c in content:
                            tid = c.get("tool_use_id") if isinstance(c, dict) else None
                            if tid in call_owner and tid not in seen:
                                seen.add(tid)
                                tokens[call_owner[tid]] += int(result.get("totalTokens") or 0)
        except OSError:
            continue
    return tokens, len(files)


def ccusage_total(day):
    npx = shutil.which("npx")
    if not npx:
        return None
    try:
        out = subprocess.run([npx, "-y", "ccusage@latest", "daily", "--json", "--since", day.replace("-", "")],
                             capture_output=True, text=True, timeout=120)
        js = json.loads(out.stdout)
        rows = js.get("daily", js if isinstance(js, list) else [])
        for r in rows:
            if r.get("date") == day:
                return int(r.get("totalTokens") or 0)
    except Exception:
        return None
    return None


def main():
    day = today()
    data = load_json(DATA_PATH)
    ids = [e["id"] for e in data["employees"]]
    tokens, nfiles = scan_transcripts(ids, day)

    for e in data["employees"]:
        u = e.get("usage") or {}
        if u.get("source") == "manual" and u.get("date") == day:
            # 직원이 직접 기록한 값과 자동 측정값 중 큰 값을 사용
            e["usage"]["tokens_today"] = max(u.get("tokens_today", 0), tokens[e["id"]])
        else:
            e["usage"] = {"date": day, "tokens_today": tokens[e["id"]], "source": "transcripts"}

    total = ccusage_total(day)
    data["usage_summary"] = {
        "updated_at": now_iso(),
        "total_tokens_today": total,
        "source": "ccusage" if total is not None else "transcripts",
        "files_scanned": nfiles,
    }
    data["updated_at"] = now_iso()
    save_json(DATA_PATH, data)

    print(f"오늘({day}) 직원별 토큰 사용량 — 기록 파일 {nfiles}개 확인")
    for e in data["employees"]:
        print(f"  {e['name']:<8} {e['usage']['tokens_today']:>9,} 토큰")
    if total is None:
        print("  (ccusage 전체 합계는 건너뜀: Node.js 가 없거나 실행 실패)")
    else:
        print(f"  오늘 전체(ccusage): {total:,} 토큰")


if __name__ == "__main__":
    main()
