#!/bin/bash
# 더블클릭하면 뒤에서 켜져 있는 AI 오피스를 꺼요.
for pid in $(lsof -t -iTCP:8000-8010 -sTCP:LISTEN 2>/dev/null); do
  if ps -o command= -p "$pid" | grep -q "server.py"; then kill "$pid"; echo "오피스를 껐어요 (번호 $pid)"; fi
done
echo "끝! 이 창은 닫아도 돼요."
