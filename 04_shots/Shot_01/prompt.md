# Shot_01 프롬프트

> ⚠️ 바이블 미확정 (character_bible v4 감독 미승인 초안 기준). 이 컷은 뱁새 미등장이라 영향 적음.

## 1. 컷 정보
- 번호: Shot_01 / 타임코드: 00:00.00 – 00:01.23
- 길이: 1.23초 = 약 30프레임 (24fps, 29.5 → 30f)
- 오디오 큐: 음원 시작 / 무음 구간 0.00–1.16 / 가사 "끝까지 하면은 된다는 말이 때때론"(다음 컷으로 이어짐)
- 제작 메모: Gemini는 4~8초 클립을 만들므로 **앞 1.23초(약 30프레임)만 사용·트림**. 첫 컷이자 **건물 외경 기준 프레임**(컷 7·8·9·55·81·85 재사용).

## 2. 이미지 생성 프롬프트 (EN)
16:9 frame. Wide shot of a lone glass-walled office building at pre-dawn, seen from a slightly low eye level looking up, perfectly frontal and symmetrical. The building is 5 floors by 6 columns of windows, filling the lower two thirds of the frame, with pale dawn sky in the top third. Every window is a dark blue-grey (#8C8590 / #BDB5BD) except ONE warm lit window on the 3rd floor, 2nd column from the right (#F3DDB0), sitting near the right third line. A small glass front door at the right third of the ground floor with a very faint warm glow. A single tree silhouette at lower right, empty pavement at lower left. Dawn light comes from the horizon at upper right; glass reflects sky (#C9D6EA); sky fades from #C9D6EA to #F7F2E8 downward; soft shadows #D9D2DE. Mood: silent, a held breath, quietly lonely but hopeful. Style: warm, emotional 2D hand-drawn animation still, transparent watercolor washes with gentle wet-on-wet blooms on cream cold-press paper, soft colored-pencil linework, visible paper grain, muted pastel palette, picture-book feel. No people, no birds, no text.

## 3. 네거티브 프롬프트
Avoid: any bird or person, readable or garbled text, signs, logos, watermark, 3D render, CGI, glossy highlights, photographic bokeh, cel-shading hard edges, uniform vector outlines, pure black outlines, neon or fluorescent colors, many lit windows, lit windows other than 3F-R2, harsh sunlight, realistic photo look.

## 4. 영상(모션) 프롬프트
- 푸시인은 첫 1.2초 안에 완료되고 이후 프레임 정지(트림 구간 0.00–1.23초와 일치). 줌 인 약 5%. 시작 = 건물 하단 2/3·하늘 상단 1/3 / 끝 = 건물이 화면의 약 70%, 켜진 창(3F-R2)이 오른쪽 3분할선 근처 도착. 
- 켜진 창 빛만 숨 쉬듯 아주 약하게 깜박(밝기 ±3%). 그 외 정지. 구름·새·사람 움직임 없음.

## 5. 연출 명세 (국문)
- 샷 사이즈: WS 건물 외경 (로우 아이레벨, 살짝 올려다봄), 정면 대칭.
- 시작 프레임: 5층×6열 유리벽 건물이 화면 하단 2/3, 윗 1/3 새벽 하늘. 3F-R2 창만 따뜻하게 켜짐.
- 끝 프레임: 푸시인 완료, 건물 70%, 켜진 창이 오른쪽 3분할선 근처.
- 블로킹: 1층 오른쪽 1/3 작은 유리 정문(#F3DDB0 아주 약하게), 우하단 가로수 실루엣 한 그루, 좌하단 빈 보도. 인물·새·글자 없음.
- 조명·색감: 광원 = 화면 오른쪽 위 수평선 새벽 하늘(5시 직전). 하늘 #C9D6EA→#F7F2E8, 벽 #BDB5BD·#8C8590, 켜진 창 #F3DDB0, 그림자 #D9D2DE.
- 감정: 정적, 숨 고르기.
- 연결: 영상 첫 컷(앞 컷 없음). 다음 컷 = 하드컷. 매치 포인트 = 켜진 창의 직사각 빛(오른쪽 3분할선) → 컷 2 안경 렌즈 위 같은 위치 반사 빛.

## 6. 체크리스트
- 안경: 해당없음(뱁새 미등장) ☐ / 사원증: 해당없음 ☐ / 순백색: 해당없음 ☐
- 수채·색연필 질감 ☐
- 직전 컷과 조명 방향 일치: 첫 컷, 기준 광원 = 오른쪽 위 ☐
- 켜진 창 1개(3F-R2)만 ☐ / 글자·새·사람 없음 ☐ / 건물 5×6 배치 ☐

## 7. 수정 이력
- 1회차(2026-12-04): 최초 작성. 콘티 Shot_01 기준, 바이블 v4 미승인 표시.
- v2(2026-12-04, qc-art-bot REJECT 1회차 반영): ① 푸시인을 첫 1.2초 안에 끝내고 이후 정지하도록 Gemini·모션 명세 수정 ② Gemini Avoid에 §3 네거티브 전부 반영 ③ 뱁새 묘사 문장 삭제, 'No birds, no people'만 유지.

## Gemini 앱 프롬프트
Create a 16:9 video, about 4 seconds, no dialogue, no on-screen text. A quiet pre-dawn scene: a lone glass-walled office building seen straight on from a slightly low angle, five floors by six columns of windows, filling the lower two thirds of the frame under a pale dawn sky. Every window is a dark blue-grey except one: a single warm, honey-colored window on the third floor, second from the right, glowing near the right third of the frame and breathing very faintly in brightness. A small glass front door at lower right gives off a barely-there warm glow, a single tree silhouette stands at the lower right, and the pavement at lower left is empty. Soft dawn light comes from the horizon at the upper right, the sky fades from misty blue to cream, and the glass mirrors it. The camera does one slow, gentle push-in toward the building, and the push-in is completed within the first 1.2 seconds, ending with the building filling about 70% of the frame and the lit window resting at the right third line; after that the frame holds perfectly still for the rest of the clip. Mood: silence, a held breath, lonely but hopeful. Style: warm, emotional 2D hand-drawn animation in transparent watercolor washes with soft wet-on-wet blooms and delicate colored-pencil texture on cream paper, muted pastel colors, picture-book feel. No birds, no people, no animals anywhere in the frame. Avoid: any text, signs, logos or watermark, 3D render or CGI look, glossy highlights, photographic bokeh, realistic photo look, cel-shading hard edges, uniform vector outlines, pure black outlines, neon or fluorescent colors, many lit windows, lit windows other than the one on the third floor second from the right, harsh sunlight, cuts, fast motion.
