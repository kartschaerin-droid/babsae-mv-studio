#!/usr/bin/env python3
"""
감독실에서 내린 결정 중 '아직 직원들이 처리하지 않은 것'만 보여줘요.

  python3 scripts/pending_decisions.py          → 새 결정 목록(JSON). 없으면 []
  python3 scripts/pending_decisions.py --mark   → 지금까지의 결정을 '처리 완료'로 표시

결정 기록: 03_progress/director_decisions.jsonl (server.py 가 버튼 누를 때마다 한 줄씩 씀)
처리 위치: 03_progress/decisions_cursor.txt (몇 줄까지 처리했는지)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "03_progress", "director_decisions.jsonl")
CURSOR = os.path.join(ROOT, "03_progress", "decisions_cursor.txt")


def read_lines():
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding="utf-8") as f:
        return [l for l in f if l.strip()]


def cursor():
    try:
        return int(open(CURSOR).read().strip() or 0)
    except Exception:
        return 0


def main():
    lines = read_lines()
    if "--mark" in sys.argv:
        with open(CURSOR, "w") as f:
            f.write(str(len(lines)))
        print(f"결정 {len(lines)}건까지 처리 완료로 표시했어요.")
        return
    new = [json.loads(l) for l in lines[cursor():]]
    print(json.dumps(new, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
