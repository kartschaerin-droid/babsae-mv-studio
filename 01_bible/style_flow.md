# 🎞️ 화풍 v3 — "Flow 질감" 스타일 가이드 (최종)

- 감독 지시 (2026-12-04): 감독이 Google Flow로 만든 Shot 2 영상 화면("Bird sitting on office desk")을 보여주며 "이런식의 질감이 좋을것같은데.."라고 했다.
  제작 방식은 "Flow가 영상, 우리는 프롬프트·편집"으로 정했다.
- **이 문서가 최우선이다.** 이전 화풍인 v1(수채+색연필)과 v2(몽글, `style_mongle.md`)는 폐기한다.
- 주인공 뱁새 디자인은 그대로다. `character_master.png`를 **매 컷 Flow에 첨부**한다.

## 1. 핵심 느낌 (한 줄)
**손으로 그린 극장판 2D 애니메이션 한 장면.** 붓으로 칠한 듯한 깊이감 있는 배경에 창으로 부드러운 자연광이 들어오고, 차분한 영화 같은 구도를 쓴다.

## 2. 레퍼런스 화면(Shot 2, Flow)에서 본 것

| 항목 | 이렇게 |
|---|---|
| 배경 | 손으로 칠한 듯한 페인팅 배경. 책상·모니터·창틀이 실제 비례이고 깊이가 있다. 먼 곳은 살짝 흐리게(얕은 피사계 심도) |
| 빛 | 창가 자연광. 새벽·아침엔 파스텔 하늘빛과 따뜻한 살구빛이 섞인다. 빛이 닿는 면은 부드럽게 밝고, 실내 그늘은 차분한 청회색이다 |
| 색 | 채도를 살짝 낮춘 현실적인 색. 차가운 그늘(청회·남색)과 따뜻한 하이라이트(살구·크림)의 대비 |
| 캐릭터 | 시트 그대로. 보송한 흰 깃털에 부드러운 명암, 진한 날개·꼬리, 동그란 안경, 하늘색 목줄과 사원증. 배경 빛 방향을 받아 은은한 그림자가 생긴다 |
| 선 | 캐릭터와 소품은 가늘고 깔끔한 선. 배경은 선보다 면과 빛으로 표현 |
| 분위기 | 조용하고 공기감 있는 화면. 옅은 빛 번짐(헤이즈) |
| 카메라 | 영화처럼 차분하게. 천천히 밀고 들어가기, 고정, 살짝 패닝. 급한 움직임 없음 |
| 금지 | 사실적인 실사·3D 렌더, 굵은 검은 외곽선, 형광색, 글자·로고·워터마크, 캐릭터 재디자인 |

## 3. 영문 화풍 고정 문구 (`scripts/gemini_media.py`의 `FLOW_STYLE_EN`, 프롬프트에 그대로)
> Style: a hand-painted 2D animated feature film still. Painterly backgrounds with real depth and gentle depth of field, soft natural window light, cool blue-grey indoor shadows against warm peach and cream highlights, slightly desaturated realistic colors, a light atmospheric haze, delicate soft shading on the character's fluffy white feathers, clean thin linework on the character and props, calm cinematic framing and slow camera movement. Not photorealistic, not 3D CGI, no thick black outlines, no neon colors, no text, no logos, no watermark.

## 4. 제작 흐름

1. **컷제작봇(Flow 프롬프트 디렉터)**
   - `04_shots/Shot_N/prompt.md`의 `## Gemini 앱 프롬프트` 섹션(= Flow·영상 AI용, 영문)을 쓴다.
   - 순서는 다음과 같다.
     1. 첫 줄: 길이와 형식
     2. 시트 첨부 문장
     3. 장면 문장 (vibe-creating 원칙)
     4. 캐릭터 고정 블록 1-A·1-C (원문 그대로)
     5. `FLOW_STYLE_EN`
     6. 네거티브 ③
     7. "sheet wins" 문장
2. **감독**
   - 🎥 제작 탭에서 프롬프트를 복사하고 캐릭터 시트를 첨부한 뒤 **Google Flow**에서 생성한다.
   - 다운로드한 영상을 제작 탭 [올리기]로 넣는다.
3. **아트검수봇**: 올라온 영상의 프레임을 뽑아 시트·이 가이드·콘티와 대조해 PASS 또는 REJECT를 준다.
4. **결재함**: 감독이 승인한다.
5. **편집조립봇**: Flow 영상(보통 4~8초)을 시나리오 컷 길이에 맞게 잘라 음원 타임라인에 조립한다.

- 우리 엔진(`scripts/anim`)은 **임시 애니매틱**(Flow 영상이 오기 전 자리 채우기와 타이밍 확인)에만 쓴다.
