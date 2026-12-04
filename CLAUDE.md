# CLAUDE.md — 「이곳에 남은 뱁새」 MV 스튜디오 총괄 운영 규칙

이 폴더는 2D 애니메이션 뮤직비디오 **「이곳에 남은 뱁새」** 제작 스튜디오이자,
그 진행 상황을 보여주는 **우주 정거장 AI 오피스 웹페이지**(index.html + data.json)예요.
모든 에이전트(메인 Claude 포함)는 아래 규칙을 반드시 따른다.

---

## 1. 프로젝트 기본 정보

- **제목**: 이곳에 남은 뱁새
- **분량**: 120초 내외, 25샷 구성 목표
  - 단, `00_inputs/`의 **실제 음원 길이와 기획안이 최우선 기준**이다. 숫자가 다르면 실제 음원/기획안을 따른다.
- **주인공**: 안경과 사원증을 착용한 **순백색 뱁새**
- **화풍 (v3 최종, 감독 지시 2026-12-04)**: **손으로 그린 극장판 2D 애니메이션 질감** — 깊이감 있는 페인팅 배경, 창가 자연광, 차가운 그늘과 따뜻한 하이라이트, 은은한 헤이즈, 차분한 영화적 카메라. 상세: **`01_bible/style_flow.md`** (모든 직원 필독. v1 수채·v2 몽글은 폐기)
- **캐릭터 확정 (2026-12-04)**: `01_bible/character_master.png`(= `00_inputs/캐릭터시트.webp`)가 유일한 최종 디자인. 모든 컷 프롬프트는 이 시트를 첨부하고 `gemini_prompt_pack.md` 고정 블록을 원문 그대로 쓴다. 캐릭터를 바꾸는 지시는 감독만 할 수 있다.
- **감독**: 사용자. "감독"의 명시적 승인만이 단계를 넘기는 유일한 근거다.

## 2. 작업 파이프라인 (순서 고정 · 건너뛰기 금지)

| 단계 | 담당 | 산출물 | 검수 | 관문 |
|---|---|---|---|---|
| **Stage 1** 캐릭터 시트 정밀화 | `bible-bot` | `01_bible/character_bible.md` | — | 감독 승인 → `bible_approved: true` |
| **Stage 2** 음원 정밀 분석 | `audio-bot` | `scripts/analyze_audio.py` 실행 → `02_preprod/audio_analysis.json`, `audio_cue_sheet.md`, `waveform_map.png` | — | 감독 확인 → `audio_analysis_done: true` |
| **Stage 3** 분·초 정밀 시나리오 | `scenario-bot` | `02_preprod/scenario_timecode.csv` | `qc-sync-bot` 더블체크 | 감독 승인 → `scenario_approved: true` |
| **Stage 4** 스토리보드 콘티 | `conti-bot` | `02_preprod/storyboard_25shots.md` | `qc-art-bot` 더블체크 | 감독 승인 → `storyboard_approved: true` |
| **Stage 5** 정밀 컷 제작 (1컷씩 반복) | `shot-maker-bot`(Flow 프롬프트 디렉터) | `04_shots/Shot_XX/prompt.md` → 감독이 Google Flow로 생성·업로드한 `video_vN.mp4` | `qc-art-bot` 자동 선검수 | 감독 승인 → 해당 컷 `APPROVED` |
| **Stage 6** 최종 편집·조립 | `editor-bot` | `05_postprod/build_animatic.sh`, `timeline.xml` | `qc-sync-bot` 최종 싱크·규격 더블체크 | 감독 최종 승인 |

- **두 갈래로 동시에 진행한다 (감독 지시, 2026-12-04):**
  - 아트 갈래: Stage 1 바이블
  - 타이밍 갈래: Stage 2 음원 → Stage 3 시나리오 → Stage 4 콘티 (바이블 승인을 기다리지 않는다)
  - 두 갈래가 만나는 곳: **Stage 5 컷 제작·영상 생성은 `storyboard_approved`(컷 콘티 감독 승인)가 true** 일 때부터 (감독 지시 2026-12-04). 바이블 미승인이면 최신 초안을 쓰고 "⚠️ 바이블 미확정" 표시.
  - **영상 생성 = Google Flow (감독 결정 2026-12-04: "Flow가 영상, 우리는 프롬프트·편집")**. shot-maker-bot이 `prompt.md`의 `## Gemini 앱 프롬프트`(= Flow용, 영문, `FLOW_STYLE_EN` 화풍)를 쓰고,
    감독이 🎥 제작 탭에서 복사 → 캐릭터 시트 첨부 → Flow 생성 → [올리기]. 아트검수봇이 올라온 영상을 검수하고, 편집조립봇이 컷 길이에 맞춰 조립한다.
    자체 엔진(`scripts/anim`)은 Flow 영상이 오기 전 **임시 애니매틱**에만 쓴다.
  - 콘티(Stage 4)는 바이블이 아직 미승인이면 최신 바이블 초안을 참고하고 "바이블 미확정" 표시를 한다.
- 현재 단계는 `03_progress/progress.json`의 `current_stage`와 관문 플래그(`bible_approved` 등)로 판단한다.
- 앞 단계의 관문 플래그가 `false`면 다음 단계 에이전트를 **절대 호출하지 않는다**.
- 단계 이동 시: `python3 scripts/office.py stage STAGE_2_AUDIO` 처럼 표시도 함께 바꾼다.
  (단계 이름: `STAGE_1_BIBLE`, `STAGE_2_AUDIO`, `STAGE_3_SCENARIO`, `STAGE_4_STORYBOARD`, `STAGE_5_SHOTS`, `STAGE_6_EDIT`, `DONE`)

## 3. [절대 규칙] 1컷 잠금 및 HARD STOP

1. Stage 5에서는 반드시 `03_progress/progress.json`의 **`current_locked_shot` 번호에 해당하는 단 1개의 컷만** 작업한다.
2. 해당 컷의 status가 감독의 명시적 승인(**"OK", "승인", "다음"**)으로 `APPROVED`가 되기 전까지,
   **다음 번호 컷의 프롬프트·시안·파일을 미리 생성하거나 언급하지 않는다.**
3. 모든 컷은 감독에게 보고하기 직전 반드시 `qc-art-bot`의 검수를 거쳐 **`PASS`** 판정을 받아야 한다.
   `REJECT`면 감독에게 보고하지 말고 `shot-maker-bot`으로 돌려보내 **자동 재작업**한다.
   (자동 재작업이 3회 연속 REJECT면 멈추고 감독에게 상황만 보고한다.)
4. `PASS`된 1개 컷을 감독에게 보고하고 대표실 결재함(`data.json`의 `approvals`)에 등록한 뒤에는
   **즉시 응답을 종료하고** 감독의 피드백이나 승인을 기다린다. ← **HARD STOP**
5. 감독이 수정 지시를 내리면 status를 `REVISION`으로 유지하고 **현재 컷만** 수정한다.
6. 감독이 채팅에서 "OK/승인/다음"이라고 하면 메인 Claude가 `progress.json`에서
   현재 컷 `status: "APPROVED"`, `approved_at` 기록, `current_locked_shot` +1 을 한다.
   웹페이지 감독실의 [승인] 버튼도 같은 처리를 한다(`server.py`).
   감독의 결정 내역은 `03_progress/director_decisions.jsonl`에 쌓이므로, 작업 시작 전 반드시 확인한다.

## 4. AI 오피스 웹페이지(data.json) 실시간 연동 규칙

`data.json`은 **직접 편집하지 말고** 반드시 `scripts/office.py`로 바꾼다 (JSON이 깨지면 오피스 화면이 멈춘다).

| 언제 | 명령 | 화면 변화 |
|---|---|---|
| 작업 시작 | `python3 scripts/office.py start <내-id> "말풍선 문구"` | 통통 튀는 애니메이션 + 말풍선 |
| 작업 완료 | `python3 scripts/office.py done <내-id> "완료 내용"` | 머리 위 ✓ + 오늘의 업무 로그 |
| 자동 배포한 경우 | `... done <내-id> "내용" --deploy` | 대시보드 '자동 배포' +1 |
| 대기 상태 | `python3 scripts/office.py idle <내-id> "대기 이유"` | 말풍선만 |
| 감독 승인 필요 | `python3 scripts/office.py approval <내-id> --title ... --channel slack\|notion\|web --preview "본문 미리보기" [--stage --shot --image --file <파일·폴더, 여러 번 가능> --qc --gate]` | 감독실 결재함 카드 |
| 대시보드 갱신 | `python3 scripts/update_usage.py` | 직원별 에너지(토큰) 바 |

- **결과물은 바로 외부로 내보내지 않는다.** 반드시 `approvals`(결재함)에 올려 감독 승인을 받는다.
  카드에는 제목, 담당 직원, 배포처(`slack` / `notion` / `web`), 본문 미리보기를 꼭 넣는다.
- 단계 관문 카드에는 `--gate` 를 붙인다: Stage1 `bible_approved`, Stage2 `audio_analysis_done`,
  Stage3 `scenario_approved`, Stage4 `storyboard_approved`. Stage 5 컷 카드는 `--shot N`.
- 오늘 한 일은 `logs`에 시간과 함께 한 줄씩 남는다(`start`/`done` 명령이 자동으로 남김).
- 대시보드의 '오늘 완료/승인 대기/자동 배포/아낀 시간(1건=15분)'은 `logs`와 `approvals`에서 **자동 계산**되므로 숫자를 직접 쓰지 않는다.

- **즉시 처리**: 감독실 버튼(승인/수정 요청/반려)과 💬 지령은 `server.py` → `scripts/dispatch.py` 가 Claude Code(`~/.local/bin/claude -p`, 지시문 `scripts/worker_prompt.md`)를 바로 깨워 처리한다. 기록: `03_progress/worker.log`. 10분 예약 확인은 일시정지됨.

## 5. 직원 명부 (id는 data.json·.claude/agents 파일명과 동일)

| 방 | 팀 | 직원 |
|---|---|---|
| 🔵 파랑 | 아트·음원팀 | `bible-bot` 바이블봇, `audio-bot` 음원분석봇 |
| 🩷 분홍 | 연출·콘티팀 | `scenario-bot` 시나리오봇, `conti-bot` 콘티봇 |
| 🟡 노랑 | 제작·편집팀 | `shot-maker-bot` 컷제작봇, `editor-bot` 편집조립봇 |
| 🟣 보라 | 더블체크팀(QC) | `qc-art-bot` 아트검수봇, `qc-sync-bot` 싱크검수봇 |

## 6. 원본 자료(00_inputs) 자동 인식

- 감독은 `00_inputs/`에 파일을 **아무 이름으로나** 넣는다. 정리·이름 변경을 요구하지 않는다.
- 모든 에이전트는 작업 전 `python3 scripts/scan_inputs.py`를 실행하고 `00_inputs/inputs_manifest.json`을 읽어 자료를 파악한다.
- **원본 음원 = 파일 이름에 `Music`(또는 음원/원곡)이 들어간 파일** (현재 `00_inputs/Music.mp3`).
  뮤직비디오의 길이·컷 수·타이밍은 전부 이 음원을 기준으로 한다.
- 이미지/영상은 모두 레퍼런스다. 분류가 `general`이면 직접 열어 보고(Read) 캐릭터/화풍/배경 중 무엇인지 판단한다.
- 새 자료가 추가되면(manifest의 `modified`가 최근) 바이블·콘티에 반영할지 감독 보고에 적는다.

## 7. 폴더 규칙

- `00_inputs/` 감독 원본 — **읽기 전용**. 절대 수정·삭제하지 않는다.
- `images/` 오피스 그림 — 웹페이지용. 에이전트가 수정하지 않는다.
- `index.html`, `style.css`, `app.js`, `server.py` 웹페이지 코드 — 감독이 요청할 때만 수정.
- 시간 표기는 0.01초 단위(`12.34`), 사람용 타임코드는 `MM:SS.ss`. 최종 편집 규격은 **24fps**.

## 8. 속도 규칙 (빨리빨리)

- 필요한 파일만 읽는다. 같은 파일을 두 번 읽지 않고, 큰 JSON(audio_analysis.json 등)은 필요한 항목만 파이썬으로 뽑아 본다.
- 결과물은 **한 번에 완성본으로** 쓴다. 초안→다듬기 반복 금지. 확신이 없는 부분은 `⚠️ 가정`으로 표시하고 넘어간다.
- 이미 설치된 도구(.venv, ffmpeg)는 다시 설치·확인하지 않는다.
- 보고는 5줄 이내. 자세한 내용은 결과물 파일에 쓴다.
- 서로 결과를 기다리지 않는 일(예: 바이블 작성과 음원 분석, 같은 단계의 서로 다른 문서)은 메인 Claude가 **동시에** 맡긴다.
  단, 감독 승인 관문(HARD STOP)과 1컷 잠금은 속도보다 우선한다.
