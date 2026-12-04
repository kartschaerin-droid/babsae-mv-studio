#!/bin/bash
# 더블클릭하면 뱁새 스테이션 AI 오피스가 브라우저에서 열려요.
# 이 창은 닫아도 돼요. 오피스는 뒤에서 계속 켜져 있어요. (끄기: stop_office.command)
cd "$(dirname "$0")"
# 예전에 켜둔 오피스가 남아 있으면 먼저 꺼요 (옛 버전이 계속 보이는 문제 방지)
for pid in $(lsof -t -iTCP:8000-8010 -sTCP:LISTEN 2>/dev/null); do
  if ps -o command= -p "$pid" | grep -q "server.py"; then kill "$pid"; fi
done
for i in $(seq 1 25); do
  lsof -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1 || break
  sleep 0.2
done
python3 scripts/scan_inputs.py              # 00_inputs 자료 자동 인식
python3 scripts/update_usage.py >/dev/null 2>&1   # 에너지(토큰) 최신화
nohup python3 server.py > .office_server.log 2>&1 &
sleep 1.5
echo ""
echo "✅ 오피스가 켜졌어요 → http://localhost:8000"
echo "   이 창은 닫아도 괜찮아요. 끄고 싶으면 stop_office.command 를 더블클릭하세요."
