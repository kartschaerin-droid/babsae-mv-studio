# 🛰️ 뱁새 스테이션 — 「이곳에 남은 뱁새」 MV 스튜디오

## [▶️ 지금 바로 실행하기 (클릭)](https://kartschaerin-droid.github.io/babsae-mv-studio/)

2D 애니메이션 뮤직비디오 **「이곳에 남은 뱁새」**를 Claude Code AI 직원 8명이 만드는 스튜디오이자,
그 진행 상황을 보여주는 **우주 정거장 픽셀 AI 오피스 웹페이지**예요.

- 주인공: 안경과 사원증을 단 **순백색 뱁새**
- 화풍: 수채화 + 색연필 질감의 따뜻한 2D 애니메이션
- 감독(사람)의 승인만이 다음 단계로 넘어가는 유일한 근거

## 켜는 법 (macOS)

```bash
bash run_office.command
```

→ 브라우저에서 `http://localhost:8000` 이 열려요. 끄기: `bash stop_office.command`

| 탭 | 하는 일 |
|---|---|
| 🛰️ 오피스 | 팀별 방에서 직원들이 움직이고, 일하는 중이면 통통 튀어요 |
| 🎬 감독실 | 결재함 — [승인] [수정 요청] [반려] 누르면 직원이 **즉시** 출동 |
| 📂 결과물 | 바이블·시나리오·콘티·컷을 브라우저에서 바로 보기 |
| 🎥 제작 | 컷 콘티 승인 후, 비디오팀 Gemini 프롬프트 복사 → Gemini 앱 → 영상 올리기 |
| 📊 대시보드 | 직원별 에너지(토큰) 사용량, 오늘 완료·승인 대기, 아낀 시간 |
| 💬 지령 | 웹페이지에서 직접 지시 → Claude Code 가 바로 처리 |

## 파이프라인

| Stage | 담당 | 산출물 |
|---|---|---|
| 1 캐릭터 바이블 | `bible-bot` | `01_bible/` |
| 2 음원 분석 | `audio-bot` | `02_preprod/audio_analysis.json` 외 |
| 3 타임코드 시나리오 | `scenario-bot` (+`qc-sync-bot`) | `02_preprod/scenario_timecode.csv` |
| 4 스토리보드 콘티 | `conti-bot` (+`qc-art-bot`) | `02_preprod/storyboard_*.md` |
| 5 컷 제작 (1컷 잠금) | `shot-maker-bot` (+`qc-art-bot`) | `04_shots/Shot_XX/` |
| 6 편집·조립 | `editor-bot` (+`qc-sync-bot`) | `05_postprod/` |

자세한 운영 규칙은 [`CLAUDE.md`](CLAUDE.md), 직원 설정은 [`.claude/agents/`](.claude/agents).

## 폴더

```
00_inputs/     감독 원본 (음원 Music.mp3, 가사, 레퍼런스) — 읽기 전용
01_bible/      캐릭터 바이블·360° 시트
02_preprod/    음원 분석, 시나리오, 콘티
03_progress/   progress.json (단계 관문·컷 잠금), 결정·지령 기록
04_shots/      컷별 프롬프트·영상
05_postprod/   편집
scripts/       office.py(오피스 갱신), analyze_audio.py, dispatch.py(즉시 처리) …
.claude/       AI 직원 8명, /start-work 명령, 스킬
```

## 필요한 것

- Python 3 (+ `.venv`: librosa, faster-whisper, matplotlib, pypdf, pillow), ffmpeg
- [Claude Code](https://claude.com/claude-code) — 감독실 버튼·지령 즉시 처리용

## 사용한 스킬

- [`vibe-creating-prompt`](.claude/skills/vibe-creating-prompt) — [Alisa0808/vibe-creating-skill](https://github.com/Alisa0808/vibe-creating-skill) (MIT). 영상 프롬프트 다듬기.
