「이곳에 남은 뱁새」 MV 스튜디오의 감독 결재와 💬 웹 지령을 처리한다.

프로젝트 폴더: /Users/kimchaerin/Downloads/AI 비서 (경로에 공백이 있으니 셸에서는 항상 큰따옴표로 감싼다. 모든 명령은 이 폴더 기준.)

1. `python3 scripts/pending_decisions.py` 와 `python3 scripts/chat.py pending` 을 각각 실행한다. (이미 프로젝트 폴더에서 실행 중이니 cd 하지 말고, 셸 명령은 `&&`로 잇지 말고 하나씩 실행한다.)
   - 둘 다 `[]`(새 결정·새 지령 없음)이면 **아무것도 하지 말고 "새 결재·지령 없음" 한 줄만 남기고 즉시 끝낸다.**
2. 새 것이 있으면 먼저 `CLAUDE.md`와 `.claude/commands/start-work.md`를 읽고 규칙(두 갈래 진행, 1컷 잠금·HARD STOP, data.json은 scripts/office.py로만 수정, 결과물은 결재함에만 등록)을 따른다.
3. **💬 웹 지령** (chat.py pending 의 각 항목 = 감독이 웹페이지 채팅창에 직접 쓴 지시. 감독 본인의 지시로 취급):
   - 처리 시작 즉시 `python3 scripts/chat.py working <id>` 와 `python3 scripts/chat.py reply "접수했어요: <무엇을 누구에게 맡겼는지 한 줄>"`.
   - 지령 내용대로 담당 직원(Agent 도구, subagent_type=직원 id)에게 맡기거나 직접 처리한다. 영상 요청이면 (storyboard_approved 가 true일 때만) shot-maker-bot(Flow 프롬프트 디렉터)에게 그 컷 prompt.md 의 `## Gemini 앱 프롬프트`(Flow용, FLOW_STYLE_EN 화풍) 작성을 맡기고, reply 로 "🎥 제작 탭 → 프롬프트 복사 → 캐릭터 시트 첨부 → Google Flow → 영상 올리기" 안내. 감독이 영상을 올리면(결재함에 영상 카드가 생기면) qc-art-bot 검수. 영상은 Google Flow로 만든다(감독 결정).
   - 끝나면 `python3 scripts/chat.py reply "<결과 요약 3줄 이내, 결재함에 올린 것 포함>"` 후 `python3 scripts/chat.py done <id>`.
   - 지령이 위험하거나(파일 대량 삭제, 외부 발송 등) 애매하면 실행하지 말고 reply 로 되묻고 done 처리하지 않는다(working 유지).
4. **결재 결정** (pending_decisions.py 의 각 항목, `approval_id`로 data.json approvals 카드 확인):
   - revision/rejected: 카드의 담당 직원에게 감독 메모(`note`) 원문을 그대로 전달해 그 결과물만 수정, 새 결재 카드(v2, v3…) 등록.
   - approved: start-work.md 표에 따라 그 갈래의 **다음 단계 하나만** 진행(필요하면 `python3 scripts/office.py stage <단계>`). 이미 pending 결과물이 있으면 새로 만들지 않는다. Stage 5 컷 승인 시 다음 잠금 컷 1개만.
   - 처리를 시작한 직후 `python3 scripts/pending_decisions.py --mark`.
   - 결재 처리 결과도 `python3 scripts/chat.py reply "..."` 로 한 줄 남긴다.
5. 서로 기다릴 필요 없는 일은 동시에 맡긴다.
6. 마지막에 `python3 scripts/update_usage.py` 실행 후 한국어로 5줄 이내 보고하고 멈춘다.
7. 프로젝트 폴더나 data.json이 없으면 아무것도 만들지 말고 "프로젝트 폴더를 찾지 못했어요"라고만 보고하고 끝낸다.