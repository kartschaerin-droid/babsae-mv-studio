# Gemini 입력 패키지 — 「이곳에 남은 뱁새」 캐릭터 v4

- 작성: bible-bot · 2026-12-04 · 기준 문서 `01_bible/character_bible.md` v4 (감독 캐릭터시트 기준)
- **첨부할 이미지: `00_inputs/캐릭터시트.webp` 1장 (필수, 매 컷 첨부).** v3의 코드 생성 시트 PNG 3장은 폐기(쉼표 깃·매듭·초승달 포함 구디자인)이므로 첨부하지 않는다.
- 시트에는 정면/3/4/측면/후면 + 얼굴·앉은 모습 + 6색 팔레트가 한 장에 있다. 결과물에 시트 레이아웃·스와치가 나오지 않게 ③ 네거티브를 반드시 붙인다.

---

## 0. 사용 순서 (매 컷 동일)

1. 새 대화(또는 같은 대화 계속)에서 **시트를 첨부**한다. 승인된 이전 컷 이미지가 있으면 2번째 참조로 추가(최대 2장).
2. 아래 **① 고정 블록(캐릭터 → 크기 유지 → 화풍)** 을 그대로 붙인다.
3. **② 장면 문장** 1개만 바꿔 넣는다.
4. 맨 끝에 **③ 네거티브 블록**을 붙인다.
5. 결과가 시트와 다르면 틀린 부분 **1개만** 고쳐 달라고 한다(④ 참고).

---

## ① 고정 블록 — 매번 그대로 붙여 넣기

### 1-A. 캐릭터 고정 문구 (EN)
```
The main character is EXACTLY the bird in the attached character sheet ("Baepsae", a tiny plump white Korean crow-tit office worker). Copy its design, proportions and props from the sheet; do not redesign it.
- Body: one plump, soft, fluffy rounded dumpling-like puff with no neck, head and body merged; body width = 0.82 x its height; warm white (#F6F5F3) with soft pinkish-grey shadows (#ECE6E6, #D1C8CB). The outline is a tufty edge of tiny grey (#A9A5A4) wisps and short colored-pencil strokes, so it looks touchably soft though it is flat 2D (no 3D shading, no realistic individual feathers).
- Face: two SMALL round dot eyes (#262827, diameter 4% of body height) with one tiny white highlight, centered at 28% of the height from the top; a small blunt dark-grey (#3D3D3F) rounded-triangle beak (8.5% wide) at 31%; soft pink (#EFADB1) round blush cheeks, low under the outer lenses, always visible; very faint thin eyebrows. No head tuft, no crest.
- Glasses: thin charcoal (#3D3D3F) wire glasses, two perfectly circular clear lenses (diameter 15.5% of body height) centered on the eyes, short bridge over the beak, temples running back into the fluff. Never missing.
- Lanyard and ID badge: a flat sky-blue (#6B9ED3) lanyard forming a V from under the face (43% height) to a small silver clip at 62%; a vertical blue ID badge holder (width 12.5%, height 16% of body height, center at 76%) at the exact center of the chest, containing only a tiny face icon of the same glasses-wearing white bird with a blue V-shaped smile, no text. No knot.
- Wings: large dark charcoal-grey wings (#736D6D at the front fading to #3D3D3F and #262827 at the feather tips), a long sickle shape sweeping back from the flank with 5-6 pointed feathers; from behind they form a big dark saddle covering the whole back.
- Tail: one long near-black (#3D3D3F / #262827) tail of 2-3 straight pointed feathers, sloping down-back at about 24 degrees, extending about 0.34 x body height beyond the body in side view; hangs straight down behind in back view. Plain tip, no markings.
- Legs: very short thin dark-grey (#3D3D3F) legs, 30% of body height apart in front view, three toes forward and one back; a flat soft grey ground shadow.
```

### 1-B. 캐릭터 고정 문구 (KR)
```
주인공은 첨부한 캐릭터 시트의 뱁새와 "완전히 같은" 캐릭터다(작고 통통한 흰 오목눈이 회사원 '뱁새'). 시트의 디자인·비율·소품을 그대로 따르고 새로 디자인하지 않는다.
- 몸: 목 없는 보송하고 통통한 둥근 만두형 한 덩어리(머리와 몸 일체), 몸 폭 = 키의 0.82배, 따뜻한 흰색(#F6F5F3)과 핑크기 도는 회색 그늘(#ECE6E6, #D1C8CB). 외곽은 매끈한 선이 아니라 잔털(#A9A5A4)과 짧은 색연필 결 가장자리 — 2D지만 손끝에 만져질 듯 보송하게(3D 셰이딩·사실적 깃털 한 올 금지).
- 얼굴: 위에서 28% 높이의 작고 동그란 점 눈(#262827, 지름 키의 4%, 작은 흰 하이라이트 1개), 31% 높이의 작고 뭉툭한 짙은 회색(#3D3D3F) 둥근 역삼각 부리(폭 8.5%), 안경 아래쪽 바깥에 항상 보이는 분홍(#EFADB1) 동그란 볼터치, 아주 흐린 얇은 눈썹. 정수리 깃·볏 없음.
- 안경: 얇은 차콜(#3D3D3F) 철사테, 완전한 원형 투명 렌즈 2개(지름 키의 15.5%), 렌즈 중심 = 눈 중심, 부리 위 짧은 브리지, 다리는 솜털 속으로. 절대 빠지지 않음.
- 목줄·사원증: 얼굴 아래(43% 높이)에서 V자로 내려와 62% 높이의 작은 은색 클립에 이어지는 하늘색(#6B9ED3) 납작한 목줄, 가슴 정중앙(중심 76% 높이)의 세로형 파란 사원증(폭 12.5%·높이 16%), 안에는 안경 쓴 흰 뱁새 얼굴 아이콘(파란 V 미소)만, 글자 없음. 매듭 없음.
- 날개: 크고 진한 차콜 회색 날개(앞쪽 #736D6D → 끝 #3D3D3F·#262827), 옆구리에서 뒤로 흐르는 낫 모양, 뾰족한 깃 5~6장. 뒤에서 보면 등 전체를 덮는 큰 진한 안장 무늬.
- 꼬리: 거의 검은(#3D3D3F/#262827) 긴 꼬리, 곧고 뾰족한 깃 2~3장, 약 24° 아래 뒤로, 측면에서 몸 밖으로 키의 0.34배 돌출, 뒤에서는 아래로 곧게. 끝에 무늬 없음.
- 다리: 매우 짧고 가는 짙은 회색(#3D3D3F) 다리, 정면 간격 키의 30%, 앞발가락 3·뒷발가락 1, 납작한 회색 접지 그림자.
```

### 1-C. 크기·비율 유지 지시 (EN)
```
SCALE LOCK: Keep the character at the SAME proportions and the SAME relative size as in the attached sheet. Its height (top of head to toes, excluding the tail) is the unit "100": eyes at 28, beak at 31, lanyard starts at 43, badge center at 76, feet at 100; body width 82. Keep the plump fluffy rounded body, the small dot eyes behind big round glasses, the tiny beak and the very short legs. Do not make the head bigger, the body longer, the legs longer, or the glasses smaller. When it moves (walks, flaps, sits, flies), only the pose changes: body shape, glasses, centered badge, dark wings and dark tail stay identical. Match the viewing angle to the closest view in the sheet (front, three-quarter, side, back; the sheet faces screen-left, so mirror it for screen-right) and follow how the glasses, badge, wings and tail look at that angle.
The bird is about 15 cm tall in the world: slightly taller than a coffee mug.
```

### 1-D. 크기·비율 유지 지시 (KR)
```
크기 고정: 첨부 시트와 같은 비율·같은 상대 크기를 유지한다. 키(정수리~발끝, 꼬리 제외)를 100으로 할 때 눈 28, 부리 31, 목줄 시작 43, 사원증 중심 76, 발 100, 몸 폭 82. 보송한 통통 둥근 몸, 큰 안경 속 작은 점 눈, 작은 부리, 매우 짧은 다리를 유지한다. 머리를 키우거나 몸·다리를 늘이거나 안경을 줄이지 않는다. 행동할 때는 포즈만 바뀌고 몸 형태·안경·가슴 중앙 사원증·진한 날개·진한 꼬리는 그대로다. 보는 각도는 시트의 정면·3/4·측면·후면 중 가장 가까운 그림을 따르고(시트는 화면 왼쪽을 보므로 오른쪽은 좌우 반전), 그 각도에서 안경·사원증·날개·꼬리가 보이는 방식을 시트대로 그린다.
실제 크기는 약 15cm — 머그컵보다 조금 큼.
```

### 1-E. 화풍 고정 문구 (EN)
```
Style: warm, emotional 2D hand-drawn animation still. Transparent watercolor washes on cream cold-press paper (#F7F2E8) with soft colored-pencil linework; short pencil strokes and tiny soft wisps for the fuzzy, plush, touchable edge of the round bird; white of the paper left for highlights; gentle wet-on-wet blooms; muted pastel palette only (cream #F7F2E8, warm white #F6F5F3, shadow #D1C8CB, wing grey #736D6D, charcoal #3D3D3F, near-black #262827, sky blue #6B9ED3, blush #EFADB1, office sky #C9D6EA, afternoon sun #F3DDB0); soft light from the upper right; visible paper grain; picture-book feel. The attached sheet is a character reference: keep its shapes, colors and soft fuzzy look, but do NOT copy its white background, layout or color swatches.
```

### 1-F. 화풍 고정 문구 (KR)
```
화풍: 따뜻하고 감성적인 2D 손그림 애니메이션 한 장면. 크림색 수채 용지(#F7F2E8) 위 투명 수채 번짐 + 부드러운 색연필 선, 뱁새 솜털 가장자리는 짧은 색연필 결과 잔털, 하이라이트는 종이 흰색 남김, 은은한 웻 온 웻 번짐, 채도 낮은 파스텔 팔레트만 사용, 오른쪽 위의 부드러운 빛, 종이 결이 보이는 그림책 느낌. 첨부 시트는 캐릭터 참고용이므로 형태·색·보송한 느낌은 따르되 흰 배경·레이아웃·색 스와치는 따라 그리지 않는다.
```

---

## ② 행동 장면 예시 프롬프트 10개 (MV 장면용)

각 문장을 ① 고정 블록 뒤에 붙인다. 첨부는 항상 `캐릭터시트.webp`. `[각도]`는 시트의 가장 가까운 뷰(0 정면 / 45 3/4 / 90 측면 / 180 후면).

| # | 장면 (가사 흐름 기준 가정) | 각도 | EN 장면 문장 | KR 장면 문장 |
|---|---|---|---|---|
| 1 | 아침, 출근해 책상에 앉아 타이핑 | 45 | `Scene: early morning office, Baepsae sits on a light-wood desk typing on a keyboard with both wing tips, focused neutral face, monitor glow on its glasses, medium shot, eye level.` | `장면: 이른 아침 사무실, 밝은 원목 책상 위에 앉아 날개 끝 두 개로 키보드를 치는 뱁새, 집중한 기본 표정, 안경에 모니터 빛, 미디엄 샷, 눈높이.` |
| 2 | 날카로운 말을 듣고 움츠림 | 0 | `Scene: Baepsae stands on the desk facing camera, scared expression (bigger eyes, blue gloom over the top of its head, trembling lines), sharp paper speech-bubble shapes flying toward it without any text, close-up.` | `장면: 책상 위 정면의 뱁새, '겁먹음' 표정(커진 눈, 머리 위 푸른 그늘, 떨림선), 글자 없는 날카로운 종이 말풍선 조각들이 날아옴, 클로즈업.` |
| 3 | 결심, 다시 해 보기 | 0 | `Scene: Baepsae on a pile of documents, determined expression (half eyes with a firm look, wing tips held together in front of the chest), warm afternoon light, low angle.` | `장면: 서류 더미 위 뱁새, '결심' 표정(단단한 반눈, 가슴 앞에 모은 날개 끝), 오후 햇살, 로우 앵글.` |
| 4 | 동료들이 하나둘 떠남 | 180 | `Scene: Baepsae stands on the edge of the desk seen from behind (back view as in the sheet: big dark wing saddle, long dark tail hanging down, blue lanyard line across the back of its neck), watching blurred human silhouettes with boxes walk out of the office door, wide shot.` | `장면: 책상 끝에 선 뱁새의 뒷모습(시트의 후면: 큰 진한 날개 안장, 아래로 늘어진 길고 진한 꼬리, 목 뒤 파란 목줄), 상자를 든 흐릿한 사람 실루엣들이 사무실 문으로 나감, 와이드 샷.` |
| 5 | 떠나는 동료를 응원(괜찮은 척) | 45 | `Scene: Baepsae waves one dark wing toward the door with a gentle happy closed-eye smile, but a tiny tear at the corner of one eye, empty desks around, medium shot.` | `장면: 문 쪽으로 한쪽 날개를 흔드는 뱁새, 눈 감고 웃는 기쁨 표정이지만 한쪽 눈가에 작은 눈물, 주변 빈 책상, 미디엄 샷.` |
| 6 | 혼자 남은 밤 사무실, 커피 | 45 | `Scene: night, empty office lit by one desk lamp, Baepsae holds a white mug with a blue band in one wing tip, steam rising, soft tired smile, everything else dark blue-grey, medium close-up.` | `장면: 밤, 스탠드 하나만 켜진 빈 사무실, 파란 띠 흰 머그를 한쪽 날개 끝으로 든 뱁새, 김이 오름, 지쳤지만 부드러운 표정, 나머지는 어두운 청회색, 미디엄 클로즈업.` |
| 7 | 창밖 밤하늘 바라보기 (후렴 "이곳에 남은") | 180 | `Scene: Baepsae stands on the window sill seen from behind (back view as in the sheet), looking out at a deep night sky with a crescent moon and white pollen-like specks drifting, the blue lanyard line across the back of its neck, the long dark tail hanging over the sill, wide shot, quiet and lonely.` | `장면: 창턱 위 뱁새의 뒷모습(시트 후면), 초승달과 하얀 꽃가루 같은 입자가 흩날리는 깊은 밤하늘을 바라봄, 목 뒤 파란 목줄, 창턱 아래로 늘어진 길고 진한 꼬리, 와이드 샷, 고요하고 외로운 분위기.` |
| 8 | 유리색 바다 회상 (상상 장면) | 45 | `Scene: dreamlike memory, Baepsae stands on a glass-like pale blue sea shore with white petals and pollen drifting in the air, longing expression (heavy upper lids, eyes looking up, a tear held at the eye corner), soft backlight, wide shot.` | `장면: 꿈같은 회상, 유리처럼 맑은 연하늘 바닷가에 선 뱁새, 하얀 꽃잎·꽃가루가 흩날림, '그리움' 표정(처진 눈꺼풀, 위를 보는 눈, 눈가에 맺힌 눈물), 부드러운 역광, 와이드 샷.` |
| 9 | 절벽 끝, 붙잡아 준 손 | 90 | `Scene: Baepsae at the edge of a cliff two steps from the drop, side view as in the sheet (facing screen-left), a large gentle human hand (only the hand, warm sunlight color) reaching in from the left to catch it, badge swinging, long dark tail straight back, dramatic but soft watercolor sky.` | `장면: 낭떠러지 두 걸음 앞 절벽 끝의 뱁새, 시트의 측면(화면 왼쪽을 봄), 왼쪽에서 커다랗고 다정한 사람 손(손만, 따뜻한 햇살색)이 붙잡으려 들어옴, 사원증 흔들림, 길고 진한 꼬리 뒤로 곧게, 극적이지만 부드러운 수채 하늘.` |
| 10 | 마지막, 날아오르기 | 90 | `Scene: Baepsae flies across a dawn sky above the office buildings, side view, body tilted forward, dark wings spread up and back with pointed feathers, legs tucked in, long dark tail streaming back, badge trailing behind on the lanyard, glasses still on, wide shot.` | `장면: 사무실 건물 위 새벽 하늘을 날아가는 뱁새, 측면, 몸 앞으로 기울임, 뾰족한 깃의 진한 날개를 위·뒤로 펼침, 다리 접음, 길고 진한 꼬리가 뒤로, 목줄의 사원증이 뒤로 날림, 안경은 그대로, 와이드 샷.` |

> ⚠️ 가정: 장면 배치는 가사 흐름(떠남 → 혼자 남음 → 회상 → 붙잡아 준 손)에 맞춘 예시다. 실제 컷 순서·길이는 Stage 3 시나리오와 Stage 4 콘티가 정한다.

---

## ③ 네거티브 블록 — 매번 맨 끝에

### EN
```
Avoid: redesigning the character, different proportions from the sheet, bigger head, longer body, long legs, neck, human arms or fingers, clothes, missing glasses, square or thick glasses, tinted lenses, big eyes, missing lanyard, missing ID badge, badge on the side or waist, readable or garbled text on the badge, comma-shaped head tuft, crest or head feathers, knot or bow on the lanyard, crescent moon mark on the tail, short or forked or light-grey tail, white or brown wings, sharp or long beak, yellow or orange beak, brown or yellow body, realistic feather rendering, individual hair strands, smooth hard outline instead of fuzzy edge, missing cheek blush, realistic bird anatomy, 3D render, CGI, glossy specular highlights, photographic bokeh, cel-shading hard edges, uniform vector outlines, pure black outlines, neon or fluorescent colors, copying the sheet layout or color swatches or white background, watermark, logo, extra characters that look like Baepsae.
```

### KR
```
피할 것: 캐릭터 재디자인, 시트와 다른 비율, 큰 머리, 긴 몸통, 긴 다리, 목, 사람 팔·손가락, 옷, 안경 누락, 사각·굵은 안경, 색 렌즈, 큰 눈, 목줄·사원증 누락, 옆구리·허리의 사원증, 사원증 위 읽히는/깨진 글자, 쉼표 모양 정수리 깃·볏·머리깃, 목줄 매듭·리본, 꼬리 끝 초승달 무늬, 짧거나 갈라지거나 연한 회색인 꼬리, 흰색·갈색 날개, 날카롭거나 긴 부리, 노란·주황 부리, 갈색·노란 몸, 사실적 깃털, 털 한 올 묘사, 매끈한 하드 외곽선, 볼터치 누락, 실제 새 해부학, 3D 렌더, CGI, 광택 하이라이트, 사진식 보케, 셀 셰이딩, 균일 벡터선, 순흑 외곽선, 형광·네온색, 시트의 레이아웃·색 스와치·흰 배경 따라 그리기, 워터마크, 로고, 뱁새 닮은 다른 캐릭터.
```

---

## ④ 일관성 유지 팁

1. **시트(`00_inputs/캐릭터시트.webp`)는 매 컷 첨부한다.** 대화가 길어지면 앞 이미지를 덜 참조한다.
2. **첨부는 2장 이하**: 시트 + 승인된 이전 컷 1장. 3장 이상이면 구도가 시트 레이아웃을 따라 하는 경우가 있다.
3. **승인된 컷을 참조로 연결**: `Keep the same character rendering as the previous approved frame.` 를 추가(화풍 튐 방지).
4. **시드 고정**: 시드를 쓸 수 있는 환경이면 컷마다 시드를 `04_shots/Shot_XX/prompt.md`에 남긴다. Gemini 앱에는 시드가 없으므로 3번으로 대신한다.
5. **각도를 시트 용어로 말한다**: `side view as in the sheet`, `back view with the big dark wing saddle and the long tail hanging down`. 오른쪽을 보는 컷은 `mirrored (facing screen-right)` 를 명시.
6. **틀린 곳은 1개씩 고친다**: `Use the attached sheet again. Fix only the glasses: two perfectly round thin charcoal lenses, diameter 15.5% of the body height.`
7. **시트 레이아웃 방지**: 결과에 흰 배경·스와치가 나오면 `Do not draw the sheet layout, color swatches or white background.` 추가.
8. **16:9**: `16:9 frame` 을 장면 문장에 넣는다. 캐릭터 화면 높이는 콘티 샷 사이즈(와이드 15~25%, 미디엄 40~55%, 클로즈업 70% 이상)를 따른다.
9. **검수 체크 5개**: ① 안경(얇은 원형) ② 가슴 중앙 사원증+목줄(매듭 없음) ③ 작은 점 눈+작은 부리+핑크 볼 ④ 진한 날개·길고 검은 꼬리 ⑤ 보송한 잔털 외곽(정수리 깃·꼬리 초승달 없음). 하나라도 어긋나면 재생성(qc-art-bot 기준).
