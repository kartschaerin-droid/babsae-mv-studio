import csv
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

pdfmetrics.registerFont(TTFont("K", "/System/Library/Fonts/Supplemental/AppleGothic.ttf"))
rows = list(csv.DictReader(open("02_preprod/scenario_timecode.csv", encoding="utf-8")))


def tc(s):
    s = float(s)
    return "%02d:%05.2f" % (int(s // 60), s - 60 * int(s // 60))


SEC = [("S1", 0, 1.18, "무음 프롤로그"), ("S2", 1.18, 18.04, "도입부 · 반복되는 좌절"), ("S3", 18.04, 22.76, "불안의 점멸"),
       ("S4", 22.76, 42.05, "고립과 소외"), ("S5", 42.05, 60.58, "멀어지는 기대 · 말없는 위로"),
       ("S6", 60.58, 117.54, "이별과 남겨짐 · 첫 후렴"), ("S7", 117.54, 125.71, "브리지 · 닿지 않는 위로"),
       ("S8", 125.71, 194.77, "버팀 · 두 번째 후렴 · 갈림길"), ("S9", 194.77, 203.96, "회상 · 붙잡아 준 손"),
       ("S10", 203.96, 245.06, "편지와 결단 · 새 출발"), ("S11", 245.06, 251.96, "조용한 확신"),
       ("S12", 251.96, 256.28, "아웃트로 · 여운")]


def sec_of(r):
    t = float(r["start_time"]) + 0.5  # 경계 근처 컷은 컷 안쪽 시점으로 판정
    for s in SEC:
        if s[1] <= t < s[2]:
            return s
    return SEC[-1]


total = float(rows[-1]["end_time"])
n = len(rows)
groups = {}
for r in rows:
    groups.setdefault(sec_of(r)[0], []).append(r)

md = ["# 이곳에 남은 뱁새 — 전체 시나리오 (타임코드 포함)\n",
      f"- 총 길이: {tc(total)} ({total:.2f}초)\n- 컷 수: {n}컷\n- 화풍: 수채화·색연필 질감의 따뜻한 2D 애니메이션 / 주인공: 안경과 사원증을 착용한 순백색 뱁새\n- 기준: 승인된 scenario_timecode.csv (Stage 3 v2)\n",
      "## 구간 요약\n", "| 구간 | 시간 | 컷 | 요약 |", "|---|---|---|---|"]
for s in SEC:
    g = groups.get(s[0], [])
    if g:
        md.append(f"| {s[0]} | {tc(g[0]['start_time'])}–{tc(g[-1]['end_time'])} | #{g[0]['shot_id']}–#{g[-1]['shot_id']} ({len(g)}컷) | {s[3]} |")
for s in SEC:
    g = groups.get(s[0], [])
    if not g:
        continue
    md.append(f"\n## {s[0]} {s[3]} ({tc(g[0]['start_time'])}–{tc(g[-1]['end_time'])})\n")
    for r in g:
        md.append(f"### 컷 {r['shot_id']} | {tc(r['start_time'])}–{tc(r['end_time'])} | {float(r['duration_sec']):.2f}초\n- 가사: {r['lyric'] or '(없음)'}\n- 장면: {r['action']}\n- 감정: {r['emotion']}\n- 연출 메모(싱크): {r['audio_cue']}\n")
open("02_preprod/scenario_full.md", "w", encoding="utf-8").write("\n".join(md))


def st(name, size, **k):
    return ParagraphStyle(name, fontName="K", fontSize=size, leading=size * 1.45, **k)


T = st("t", 30, alignment=1)
Sub = st("s", 13, alignment=1, textColor=colors.HexColor("#555555"))
H = st("h", 14, textColor=colors.HexColor("#b0446a"), spaceBefore=8, spaceAfter=4)
B = st("b", 9.5)


def esc(x):
    return x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def foot(c, d):
    c.setFont("K", 8)
    c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 10 * mm, f"이곳에 남은 뱁새 · 전체 시나리오 · {d.page}")


doc = SimpleDocTemplate("02_preprod/scenario_full.pdf", pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                        topMargin=16 * mm, bottomMargin=18 * mm, title="이곳에 남은 뱁새 전체 시나리오", author="scenario-bot")
f = [Spacer(1, 70 * mm), Paragraph("이곳에 남은 뱁새", T), Spacer(1, 8 * mm),
     Paragraph("2D 애니메이션 뮤직비디오 · 전체 시나리오 (타임코드 포함)", Sub), Spacer(1, 14 * mm),
     Paragraph(f"총 길이 {tc(total)} ({total:.2f}초) · {n}컷 · 24fps", Sub), Spacer(1, 4 * mm),
     Paragraph("수채화·색연필 질감 / 안경과 사원증을 착용한 순백색 뱁새", Sub), Spacer(1, 4 * mm),
     Paragraph("연출·콘티팀 시나리오봇 · Stage 3 승인본 기준", Sub), PageBreak(), Paragraph("구간 요약", H)]
data = [["구간", "시간", "컷", "요약"]]
for s in SEC:
    g = groups.get(s[0], [])
    if g:
        data.append([s[0], f"{tc(g[0]['start_time'])}–{tc(g[-1]['end_time'])}",
                     f"#{g[0]['shot_id']}–#{g[-1]['shot_id']} ({len(g)})", Paragraph(s[3], B)])
t = Table(data, colWidths=[18 * mm, 42 * mm, 30 * mm, 86 * mm])
t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "K", 9), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f4d6e0")),
                       ("GRID", (0, 0), (-1, -1), .4, colors.lightgrey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
f += [t, Spacer(1, 4 * mm)]
for s in SEC:
    g = groups.get(s[0], [])
    if not g:
        continue
    f.append(Paragraph(f"{s[0]} · {s[3]}  ({tc(g[0]['start_time'])}–{tc(g[-1]['end_time'])})", H))
    for r in g:
        head = Paragraph(f"<b>컷 {r['shot_id']}</b> &nbsp; {tc(r['start_time'])} – {tc(r['end_time'])} &nbsp; ({float(r['duration_sec']):.2f}초)", B)
        body = Paragraph(f"<b>가사</b> {esc(r['lyric'] or '(없음)')}<br/><b>장면</b> {esc(r['action'])}<br/><b>감정</b> {esc(r['emotion'])}<br/><font color='#777777'>싱크 {esc(r['audio_cue'])}</font>", B)
        tb = Table([[head], [body]], colWidths=[176 * mm])
        tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#fbeaf0")),
                                ("BOX", (0, 0), (-1, -1), .5, colors.HexColor("#e2b4c6")),
                                ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        f += [KeepTogether([tb]), Spacer(1, 2.5 * mm)]
doc.build(f, onFirstPage=lambda c, d: None, onLaterPages=foot)
print("ok", n, total)
