from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from analysis import K, R

A = "Arial"; BLUE = Font(name=A, color="0000FF"); BLK = Font(name=A); BOLD = Font(name=A, bold=True)
TITLE = Font(name=A, bold=True, size=13); NOTE = Font(name=A, italic=True, color="666666", size=9)
HEAD = PatternFill("solid", fgColor="D9E1F2"); KEY = PatternFill("solid", fgColor="FFF2CC")


def put(ws, r, c, v, f=BLK, fmt=None, fill=None):
    x = ws.cell(row=r, column=c, value=v); x.font = f
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    return x


def hdr(ws, r, labels):
    for i, t in enumerate(labels):
        x = put(ws, r, 1 + i, t, BOLD, fill=HEAD); x.alignment = Alignment(horizontal="center", wrap_text=True)


wb = Workbook()
ws = wb.active; ws.title = "README"; ws.column_dimensions["A"].width = 120
for i, (t, f) in enumerate([
    ("Duolingo Product Teardown, Opportunity Sizing & Business Case", TITLE),
    ("Reported KPIs come from Duolingo's 8-K shareholder letters on SEC EDGAR (Q1 2023 to Q3 2026). Users and subscribers in millions, $ in millions.", BLK),
    ("Blue = reported figure or stated assumption. Black = formula. Yellow = key output. Change any blue cell to test a different view.", BOLD),
    ("Paid share of MAU here = period-end paid subscribers / quarterly MAUs. Duolingo's own penetration metric uses trailing-12-month MAUs, so values differ.", NOTE),
    ("Independent analysis for learning purposes; not affiliated with Duolingo.", NOTE)], 1):
    put(ws, i, 1, t, f)

# KPIs
ws = wb.create_sheet("KPIs"); ws.column_dimensions["A"].width = 12
for c in range(2, 12): ws.column_dimensions[L(c)].width = 14
put(ws, 1, 1, "Quarterly KPIs reported by Duolingo", TITLE)
hdr(ws, 3, ["Quarter", "DAUs (M)", "MAUs (M)", "Paid subs (M)", "Sub. bookings ($M)", "Revenue ($M)", "DAU / MAU", "Paid subs / DAU", "Paid subs / MAU", "Sub. bookings per sub, annualized ($)", "DAU growth YoY"])
for i, r in K.iterrows():
    row = 4 + i
    put(ws, row, 1, r.quarter)
    for j, col in enumerate(["dau_m", "mau_m", "paid_subs_m", "sub_bookings_musd", "revenue_musd"]):
        put(ws, row, 2 + j, float(r[col]), BLUE, '0.0')
    put(ws, row, 7, f"=B{row}/C{row}", BLK, '0.0%'); put(ws, row, 8, f"=D{row}/B{row}", BLK, '0.0%')
    put(ws, row, 9, f"=D{row}/C{row}", BLK, '0.00%'); put(ws, row, 10, f"=E{row}/D{row}*4", BLK, '$0.00')
    if i >= 4: put(ws, row, 11, f"=B{row}/B{row-4}-1", BLK, '0.0%')
LAST = 3 + len(K)
ws.freeze_panes = "B4"

# Opportunity sizing
ws = wb.create_sheet("Opportunity_Sizing"); ws.column_dimensions["A"].width = 52
for c in "BCDE": ws.column_dimensions[c].width = 16
put(ws, 1, 1, "Business case: value of raising paid share of MAUs", TITLE)
put(ws, 3, 1, "Latest quarterly MAUs (M)"); put(ws, 3, 2, f"=KPIs!C{LAST}", Font(name=A, color="008000"), '0.0')
put(ws, 4, 1, "Subscription bookings, last 4 quarters ($M)"); put(ws, 4, 2, f"=SUM(KPIs!E{LAST-3}:E{LAST})", Font(name=A, color="008000"), '$0.0')
put(ws, 5, 1, "Average paid subscribers, last 4 quarters (M)"); put(ws, 5, 2, f"=AVERAGE(KPIs!D{LAST-3}:D{LAST})", Font(name=A, color="008000"), '0.00')
put(ws, 6, 1, "Annual subscription bookings per subscriber ($)", BOLD); put(ws, 6, 2, "=B4/B5", BOLD, '$0.00', KEY)
hdr(ws, 8, ["Lift in paid share of MAU (pts)", "Value at 80%", "Value at 100%", "Value at 120%"])
put(ws, 9, 1, "Value multiplier (assumption)"); [put(ws, 9, 2 + k, m, BLUE, '0%') for k, m in enumerate([0.8, 1.0, 1.2])]
for k, lift in enumerate([0.25, 0.5, 0.75, 1.0]):
    row = 10 + k
    put(ws, row, 1, lift, BLUE, '+0.00" pts"')
    for j in range(3):
        c = L(2 + j)
        put(ws, row, 2 + j, f"=$B$3*$A{row}/100*$B$6*{c}$9", BLK, '$#,##0.0"M"', KEY if (k == 1 and j == 1) else None)
put(ws, 15, 1, "Reading: added subscribers = MAUs x lift; added annual bookings = added subscribers x bookings per subscriber.", NOTE)

# RICE
ws = wb.create_sheet("RICE"); ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 60
for c in "CDEFG": ws.column_dimensions[c].width = 12
ws.column_dimensions["H"].width = 50
put(ws, 1, 1, "Prioritization: RICE = Reach x Impact x Confidence / Effort", TITLE)
hdr(ws, 3, ["Idea", "Problem it solves", "Reach (M)", "Impact", "Confidence", "Effort", "RICE", "Success metric"])
for i, r in R.iterrows():
    row = 4 + i
    put(ws, row, 1, r.idea); put(ws, row, 2, r.problem); put(ws, row, 3, float(r.reach_m), BLUE, '0.0')
    put(ws, row, 4, float(r.impact), BLUE, '0.0'); put(ws, row, 5, float(r.confidence), BLUE, '0%'); put(ws, row, 6, float(r.effort), BLUE, '0.0')
    put(ws, row, 7, f"=C{row}*D{row}*E{row}/F{row}", BOLD, '0.0', KEY); put(ws, row, 8, r.metric)
put(ws, 8, 1, "Reach is based on reported users (share of DAUs, lapsed MAUs or subscribers); impact (0.25 to 3), confidence and effort (person-months) are analyst assumptions.", NOTE)

# A/B test
ws = wb.create_sheet("AB_Test"); ws.column_dimensions["A"].width = 44
for c in "BC": ws.column_dimensions[c].width = 22
put(ws, 1, 1, "A/B test sample size (two-sided, 95% confidence, 80% power)", TITLE)
hdr(ws, 3, ["Input", "Comeback path", "Video Call taste"])
rows = [("Baseline rate (assumption)", 0.20, 0.01, '0.0%'), ("Relative lift to detect", 0.05, 0.10, '0%')]
for i, (lab, a, b, fmt) in enumerate(rows):
    put(ws, 4 + i, 1, lab); put(ws, 4 + i, 2, a, BLUE, fmt); put(ws, 4 + i, 3, b, BLUE, fmt)
put(ws, 6, 1, "Treatment rate"); put(ws, 7, 1, "Learners needed per arm", BOLD)
for c in "BC":
    put(ws, 6, " BC".index(c) + 1, f"={c}4*(1+{c}5)", BLK, '0.00%')
    f = (f"=ROUNDUP((NORMSINV(0.975)*SQRT(2*(({c}4+{c}6)/2)*(1-({c}4+{c}6)/2))"
         f"+NORMSINV(0.8)*SQRT({c}4*(1-{c}4)+{c}6*(1-{c}6)))^2/({c}6-{c}4)^2,0)")
    put(ws, 7, " BC".index(c) + 1, f, BOLD, '#,##0', KEY)
put(ws, 8, 1, "Primary metric"); put(ws, 8, 2, "7-day return of lapsed learners"); put(ws, 8, 3, "4-week free-to-paid conversion")
put(ws, 9, 1, "Guardrails"); put(ws, 9, 2, "Lessons per returner; notification opt-outs"); put(ws, 9, 3, "DAU/MAU; AI cost per learner; refunds")

for w in wb.worksheets: w.sheet_view.showGridLines = False
wb.save("outputs/Duolingo_Teardown_Model.xlsx")
print("ok")
