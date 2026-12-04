# Shot_02 프롬프트

> 🔒 캐릭터 확정본(character_master.png) 기준. 바이블 v4 확정. 첨부: 01_bible/character_master.png

## 1. 컷 정보
- 번호: Shot_02 / 타임코드: 00:01.23 – 00:05.50
- 길이: 4.27초 = 약 102프레임 (24fps, 102.5 → 102f)
- 오디오 큐: downbeat 1.23 / S2 시작 1.18 / (앞 가사 "끝까지 하면은 된다는 말이 때때론" 이어짐)
- 제작 메모: Gemini 4초 클립 사용(필요 시 마지막 프레임 홀드로 4.27초 확보). 뱁새 첫 등장 컷.

## 2. 이미지 생성 프롬프트 (EN)
16:9 frame, fixed camera at desk level. Center desk with a dark switched-off monitor behind at screen left; at the left third in the foreground a spare pair of thin charcoal wire glasses and a small sky-blue lanyard ID badge (no text, tiny bird-face icon only) lie on the desk, a faint warm glint on one lens (#F3DDB0). End frame: the white Baepsae in strict side view facing screen-left, settled on the keyboard in the right third of the frame, dark wing tips resting on the keys, ground shadow #D5D5D5. Dawn light from upper right through a window (#C9D6EA), wall #F7F2E8, desk lightly tinted #F3DDB0. Mood: tired but earnest. Style: warm, emotional 2D hand-drawn animation, transparent watercolor washes with soft colored-pencil linework on cream cold-press paper, muted pastel, picture-book feel. No text.

## 3. 네거티브 프롬프트
Avoid: redesigning the character, different proportions from the sheet, bigger head, longer body, long legs, neck, human arms or fingers, clothes, missing glasses, square or thick glasses, tinted lenses, big eyes, missing lanyard, missing ID badge, badge on the side or waist, readable or garbled text on the badge, comma-shaped head tuft, crest or head feathers, knot or bow on the lanyard, crescent moon mark on the tail, short or forked or light-grey tail, white or brown wings, sharp or long beak, yellow or orange beak, brown or yellow body, realistic feather rendering, individual hair strands, smooth hard outline instead of fuzzy edge, missing cheek blush, realistic bird anatomy, 3D render, CGI, glossy specular highlights, photographic bokeh, cel-shading hard edges, uniform vector outlines, pure black outlines, neon or fluorescent colors, copying the sheet layout or color swatches or white background, watermark, logo, extra characters that look like Baepsae.

## 4. 영상(모션) 프롬프트
- 카메라: 완전 고정(무빙 없음).
- 0.00–1.0초: 정지. 책상 위 안경·사원증 소품, 렌즈 위 창 빛 반사가 숨 쉬듯 아주 약하게.
- 1.0–1.5초: 오른쪽 프레임 밖에서 뱁새가 폴짝 책상 위로(작은 호, 부드럽게).
- 1.5–2.3초: 키보드 위 화면 오른쪽 1/3에 착지, 몸이 살짝 내려앉음(스쿼시 2~3%).
- 2.3–4.27초: 날개 끝을 키보드에 얹고 몸 1~2% 숨 쉼. 시선 = 화면 왼쪽(모니터). 마지막 프레임 정지.

## 5. 연출 명세 (국문)
- 샷 사이즈: 소품 CU 느낌의 근접 구도 → 뱁새 MS. ⚠️ 가정: 콘티의 CU→MS는 카메라 이동 없이 한 프레임 안의 블로킹으로 처리(고정 컷 규칙 우선).
- 시작 프레임: 책상 위 안경·사원증이 화면 왼쪽 3분할 교차점. 뱁새 없음. 꺼진 모니터 왼쪽 뒤.
- 끝 프레임: 뱁새가 책상 오른쪽 1/3 키보드 위, 270° 측면 L(얼굴 화면 왼쪽), 날개 끝을 키보드에 얹음. 측면: 사원증은 몸 앞 가장자리의 얇은 세로 띠, 목줄 한 가닥, 안경 렌즈 1개 보임.
- 키포즈: ① 빈 책상 소품 ② 1.5초 공중 호 ③ 착지 스쿼시 ④ 날개 얹고 숨 쉼.
- 연기: 지친 성실함. 점 눈(하이라이트 1), 눈썹 바깥 -10°, 볼 50%, 입 없음.
- 조명: 광원 = 창(오른쪽 위) 새벽빛. 컷 1과 방향 일치. 컷 1의 켜진 창 빛 → 소품 렌즈 반사 빛으로 매치컷.
- 시선축: 뱁새 = 화면 왼쪽(모니터)을 향함. 책상 장면 기본축.
- 연결: Shot_01에서 하드컷으로 이어짐. 다음 컷은 뱁새가 고개를 드는 순간으로 연결.

## 6. 체크리스트
- 안경 ☐ / 사원증 ☐ / 순백색 ☐ / 몽글 화풍 ☐
- 직전 컷과 조명 방향 일치(오른쪽 위) ☐
- 측면 270° L, 시선 화면 왼쪽 ☐ / 글자 없음 ☐ / 카메라 고정 ☐

## 7. 수정 이력
- 1회차(2026-12-04): 최초 작성. 콘티 Shot_02 기준. 고정 블록은 gemini_prompt_pack 1-A·1-C·1-E·③ EN 원문 그대로.

- 2회차(2026-12-04): 자체 엔진 렌더 video_v4.mp4 (v1~v3은 소품 위치·잘림 수정 과정). 4.27초 102프레임, 카메라 고정, 1.0초 우측 진입 폴짝 착지.

- 3회차(2026-12-04): 몽글 v2 화풍 전환(감독 지시). 배경 팔레트를 style_mongle 표로 교체, 종이 결(texture) 제거. 렌더 video_v6.mp4, 102프레임. 연출 동일. Gemini 앱 프롬프트 화풍 문장을 MONGLE_STYLE_EN으로 교체.

## Gemini 앱 프롬프트
Create a 16:9 video, about 4 seconds, no dialogue, no on-screen text.
Use the attached character sheet as the one and only design of the main character.
Scene: A quiet pre-dawn office, an empty desk at the center of the frame. In the foreground at the left third of the frame, a spare pair of thin wire glasses and a small blue-lanyard ID badge lie on the desk, with a faint warm window glint resting on one lens. Behind them at the left, a dark switched-off monitor. For the first moment the room is completely still, a held breath. Then, about 1.5 seconds in, the main character hops up onto the desk from just outside the right edge of the frame in one small soft bounce, and settles on the keyboard in the right third of the frame in a side view, facing screen-left toward the monitor. Its body sinks gently as it lands, then it rests the tips of its dark wings on the keys and breathes very slightly. Mood: tired but earnest, quietly diligent. Emotion is carried only by pose, gaze toward the monitor and light. The camera is fixed and does not move for the whole clip. Soft cool dawn light comes through a window at the upper right and lays a faint honey tint on the desk, matching the lit window of the previous shot. Scene-specific avoid: camera movement, text on screen or on the monitor, a second bird, the bird appearing before 1.0 seconds, fast or bouncy motion, harsh lighting.

The main character is EXACTLY the bird in the attached character sheet ("Baepsae", a tiny plump white Korean crow-tit office worker). Copy its design, proportions and props from the sheet; do not redesign it.
- Body: one plump, soft, fluffy rounded dumpling-like puff with no neck, head and body merged; body width = 0.82 x its height; warm white (#F6F5F3) with soft pinkish-grey shadows (#ECE6E6, #D1C8CB). The outline is a tufty edge of tiny grey (#A9A5A4) wisps and short colored-pencil strokes, so it looks touchably soft though it is flat 2D (no 3D shading, no realistic individual feathers).
- Face: two SMALL round dot eyes (#262827, diameter 4% of body height) with one tiny white highlight, centered at 28% of the height from the top; a small blunt dark-grey (#3D3D3F) rounded-triangle beak (8.5% wide) at 31%; soft pink (#EFADB1) round blush cheeks, low under the outer lenses, always visible; very faint thin eyebrows. No head tuft, no crest.
- Glasses: thin charcoal (#3D3D3F) wire glasses, two perfectly circular clear lenses (diameter 15.5% of body height) centered on the eyes, short bridge over the beak, temples running back into the fluff. Never missing.
- Lanyard and ID badge: a flat sky-blue (#6B9ED3) lanyard forming a V from under the face (43% height) to a small silver clip at 62%; a vertical blue ID badge holder (width 12.5%, height 16% of body height, center at 76%) at the exact center of the chest, containing only a tiny face icon of the same glasses-wearing white bird with a blue V-shaped smile, no text. No knot.
- Wings: large dark charcoal-grey wings (#736D6D at the front fading to #3D3D3F and #262827 at the feather tips), a long sickle shape sweeping back from the flank with 5-6 pointed feathers; from behind they form a big dark saddle covering the whole back.
- Tail: one long near-black (#3D3D3F / #262827) tail of 2-3 straight pointed feathers, sloping down-back at about 24 degrees, extending about 0.34 x body height beyond the body in side view; hangs straight down behind in back view. Plain tip, no markings.
- Legs: very short thin dark-grey (#3D3D3F) legs, 30% of body height apart in front view, three toes forward and one back; a flat soft grey ground shadow.

SCALE LOCK: Keep the character at the SAME proportions and the SAME relative size as in the attached sheet. Its height (top of head to toes, excluding the tail) is the unit "100": eyes at 28, beak at 31, lanyard starts at 43, badge center at 76, feet at 100; body width 82. Keep the plump fluffy rounded body, the small dot eyes behind big round glasses, the tiny beak and the very short legs. Do not make the head bigger, the body longer, the legs longer, or the glasses smaller. When it moves (walks, flaps, sits, flies), only the pose changes: body shape, glasses, centered badge, dark wings and dark tail stay identical. Match the viewing angle to the closest view in the sheet (front, three-quarter, side, back; the sheet faces screen-left, so mirror it for screen-right) and follow how the glasses, badge, wings and tail look at that angle.
The bird is about 15 cm tall in the world: slightly taller than a coffee mug.

Style: soft, squishy, cozy pastel picture-book 2D animation ("mongle-mongle" feel). Flat pastel color fills with no texture, every shape rounded with soft corners, gentle hand-drawn outlines in warm brownish grey (#6B5651) that wobble slightly, almost no shading, a soft dreamy glow over the whole frame, bright airy palette (cream #F4EEEA, lavender floor #E9E3E8, sky #DCEBF6, mint #B8DDB0, pink #F4C9CF, warm light #FFE3A3), tiny white highlights on glass, cute small effect marks (sweat drop, sparkle, little wavy trembling lines) when emotion is needed. No watercolor blotches, no paper grain, no pencil texture, no dark vignette, no harsh shadows, no text.

Avoid: redesigning the character, different proportions from the sheet, bigger head, longer body, long legs, neck, human arms or fingers, clothes, missing glasses, square or thick glasses, tinted lenses, big eyes, missing lanyard, missing ID badge, badge on the side or waist, readable or garbled text on the badge, comma-shaped head tuft, crest or head feathers, knot or bow on the lanyard, crescent moon mark on the tail, short or forked or light-grey tail, white or brown wings, sharp or long beak, yellow or orange beak, brown or yellow body, realistic feather rendering, individual hair strands, smooth hard outline instead of fuzzy edge, missing cheek blush, realistic bird anatomy, 3D render, CGI, glossy specular highlights, photographic bokeh, cel-shading hard edges, uniform vector outlines, pure black outlines, neon or fluorescent colors, copying the sheet layout or color swatches or white background, watermark, logo, extra characters that look like Baepsae.

If anything conflicts, the attached character sheet wins. Do not redesign, restyle or simplify the character.
