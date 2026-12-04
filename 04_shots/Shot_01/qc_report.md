판정: REJECT
날짜: 2026-12-04 / 검수 회차: 1회차 (qc-art-bot)
대상: 04_shots/Shot_01/prompt.md (바이블 v4 미승인 초안 기준, 뱁새 미등장 컷)

## 항목별 결과
- ✅ 화풍: 수채 웻온웻+색연필+종이결+그림책 느낌 명시, 3D/CGI/네온/광택 금지 포함
- ✅ 콘티 일치: WS 로우앵글 정면 대칭, 5층×6열, 3F-R2 단일 점등, 정문·가로수·빈 보도, 광원 오른쪽 위, 팔레트 HEX, 타임코드 00:00.00–00:01.23 일치
- ✅ 안경·사원증·순백: 해당없음, 새·사람 금지 명시
- ✅ 직전 컷 연결: 첫 컷, 기준 광원/매치 포인트(→컷2) 기재
- ✅ 네거티브 프롬프트(§3) 존재
- ❌ 카메라 무빙 vs 사용 구간 불일치 (핵심)
- ❌ Gemini 앱 프롬프트의 네거티브 불완전, 뱁새 언급 프라이밍

## REJECT 사유 및 수정 사항 (무엇을 → 어떻게)
1. 푸시인 타이밍 → Gemini 프롬프트는 "about 4 seconds, one slow push-in ... until it fills about 70%"라 푸시인이 4초에 걸쳐 끝난다. 사용 구간은 앞 1.23초뿐이라 트림하면 푸시인이 약 1/3만 진행되어 콘티 끝 프레임(건물 70%, 켜진 창이 오른쪽 3분할선 도착)에 못 닿는다. → "the push-in is completed within the first 1.2 seconds, then the frame holds still"처럼 푸시인이 첫 1.2초 안에 끝나도록 쓰고, §4·제작 메모와 일치시킨다.
2. Gemini 네거티브 보강 → 현재 Avoid가 §3보다 빠졌다(pure black outlines, uniform vector outlines, cel-shading hard edges, realistic photo look, watermark, lit windows other than the one). → §3의 해당 항목을 Gemini Avoid 끝에 추가한다.
3. 뱁새 프라이밍 → "pure-white bird with round glasses and a blue ID badge ... does not appear" 문장은 새를 묘사해 오히려 새가 그려질 위험이 있다. → 이 문장을 삭제하고 "No birds, no people, no animals anywhere in the frame."만 남긴다.

## 참고
- 생성 영상이 아직 없어 프롬프트 문서 기준으로만 검수함. 영상 도착 후 건물 5×6·점등 1개 재검수 필요.
