# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl>=3.1", "formulas>=1.2"]
# ///
"""Run the solutions of the five labs against the files a participant starts from.

    uv run labs/solutions/check.py

For each lab it recomputes the reference numbers from the participant's files with plain Python, evaluates the
formulas of the solution workbook with a spreadsheet formula engine, and compares both with reference.json.
It prints one line per check and ends with PASS or with the first difference.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import warnings
import zipfile
from pathlib import Path

warnings.filterwarnings("ignore")
import formulas  # noqa: E402
import openpyxl  # noqa: E402

LABS = Path(__file__).resolve().parents[1]
FILES, SOL = LABS / "files", LABS / "solutions" / "files"
REF = json.loads((LABS / "solutions" / "reference.json").read_text(encoding="utf-8"))
DONE = []


def ok(lab: str, what: str, got, want, tol: float = 0.051) -> None:
    same = abs(got - want) <= tol if isinstance(got, (int, float)) and isinstance(want, (int, float)) else got == want
    if not same:
        print(f"FAIL  {lab}  {what}: got {got!r}, expected {want!r}")
        sys.exit(1)
    DONE.append(lab)
    print(f"ok    {lab}  {what}: {got}")


def rows(path: Path, sheet: str, first: int = 2):
    ws = openpyxl.load_workbook(path, data_only=False)[sheet]
    return [list(r) for r in ws.iter_rows(min_row=first, values_only=True) if r[0] is not None and len(r) > 1 and r[1] is not None]


def evaluate(path: Path) -> dict:
    """Every cell of a workbook after its formulas ran, keyed 'SHEET!A1'."""
    model = formulas.ExcelModel().loads(str(path)).finish()
    out = {}
    for key, cell in model.calculate().items():
        m = re.match(r"'\[[^\]]+\](.+)'!([A-Z]+[0-9]+)$", key)
        if m:
            v = cell.value[0][0]
            out[f"{m.group(1)}!{m.group(2)}"] = float(v) if hasattr(v, "dtype") else v
    return out


def blanks(path: Path, sheet: str, cells) -> int:
    ws = openpyxl.load_workbook(path)[sheet]
    return sum(1 for r, c in cells if ws.cell(r, c).value in (None, ""))


def chart_xml(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        return [z.read(n).decode("utf-8") for n in sorted(z.namelist()) if n.startswith("xl/charts/chart")]


def lab11() -> None:
    cells = [(r, c) for r in range(6, 14) for c in range(2, 9)]
    ok("1.1", "empty card fields in the start file (8 displays x 7 fields)", blanks(FILES / "reading_cards.xlsx", "بطاقات القراءة", cells), 56)
    ok("1.1", "empty card fields in the solution", blanks(SOL / "reading_cards_solution.xlsx", "بطاقات القراءة", cells), 0)
    for name in ("dashboard_a_operations.html", "dashboard_b_complaints.html"):
        text = (FILES / "dashboards" / name).read_text(encoding="utf-8")
        data = json.loads(re.search(r"const D=(\[.*?\]);const", text, re.S).group(1))
        if "operations" in name:
            sep = [r for r in data if r[0] == "سبتمبر 2026"]
            ok("1.1", "dashboard A, default tile, thousand tonnes (residential only)", round(sum(r[3] for r in sep) / 1000, 1), round(REF["sep26"]["res_t"] / 1000, 1))
            ok("1.1", "dashboard A, with commercial, thousand tonnes", round(sum(r[3] + r[4] for r in sep) / 1000, 1), round(REF["total_t_sep26"] / 1000, 1))
            ok("1.1", "dashboard A, recycling rate, %", round(sum(r[5] for r in sep) / sum(r[3] for r in sep) * 100, 1), REF["rate_sep26"])
        else:
            q = [r for r in data if r[0] == "الربع الثالث 2026"]
            ok("1.1", "dashboard B, default tile, mean days to close (closed only)", round(sum(r[5] for r in q) / sum(r[3] for r in q), 1), REF["dash_b_q3"]["mean_closed"])
            ok("1.1", "dashboard B, all complaints, mean days", round(sum(r[5] + r[6] for r in q) / sum(r[3] + r[4] for r in q), 1), REF["dash_b_q3"]["mean_all"])
    for i in range(7):
        n = len(list((FILES / "charts").glob(f"public_{i}_*.svg")))
        ok("1.1", f"public chart {i} is in the pack", n, 1)


def lab21() -> None:
    days = [r[4] for r in rows(FILES / "headline_check.xlsx", "البلاغات المغلقة")]
    rec = rows(FILES / "headline_check.xlsx", "إعادة التدوير")
    r25, r26 = rec[1][1] / rec[0][1] * 100, rec[1][2] / rec[0][2] * 100
    plain = {"B5": len(days), "B6": statistics.mean(days), "B7": statistics.median(days), "B8": sum(d > 30 for d in days),
             "B9": sum(d <= 4 for d in days), "B10": r25, "B11": r26, "B12": r26 - r25, "B13": (r26 - r25) / r25 * 100}
    cells = evaluate(SOL / "headline_check_solution.xlsx")
    for k, v in plain.items():
        ok("2.1", f"solution formula in {k} against a plain recomputation", round(cells[f"التحقق!{k}"], 4), round(v, 4), tol=1e-6)
    c = REF["closing"]
    ok("2.1", "mean days", round(plain["B6"], 1), c["mean"])
    ok("2.1", "median days", plain["B7"], c["median"])
    ok("2.1", "complaints over 30 days", plain["B8"], c["over30"])
    ok("2.1", "change in percentage points", round(plain["B12"], 1), REF["rate_points"])
    ok("2.1", "change in per cent", round(plain["B13"], 1), REF["rate_pct_change"])
    ok("2.1", "the draft headline quotes the mean as the usual time", f"{c['mean']:.1f} يوم" in REF["headline_draft"], True)
    ok("2.1", "the draft headline calls points per cent", f"{REF['rate_points']:.1f}%" in REF["headline_draft"], True)
    ok("2.1", "empty working cells in the start file", blanks(FILES / "headline_check.xlsx", "التحقق", [(r, 2) for r in range(5, 14)]), 9)


def lab31() -> None:
    d = rows(FILES / "claim_clinic.xlsx", "بيانات 1")
    bins, comp, hh = [r[3] for r in d], [r[4] for r in d], [r[2] for r in d]
    ok("3.1", "claim 1: correlation of bins and complaints", round(statistics.correlation(bins, comp), 2), REF["corr_bins_complaints"])
    ok("3.1", "claim 1: correlation once both are per 1,000 households", round(statistics.correlation([b / h for b, h in zip(bins, hh)], [c / h for c, h in zip(comp, hh)]), 2), REF["corr_rates"])
    cells = evaluate(SOL / "claim_clinic_solution.xlsx")
    ok("3.1", "claim 1: solution formula G2 (complaints per 1,000 households)", round(cells["بيانات 1!G2"], 4), round(comp[0] / hh[0] * 1000, 4), tol=1e-6)
    p = rows(FILES / "claim_clinic.xlsx", "بيانات 4")
    ok("3.1", "claim 4: districts that started", len(p), 7)
    ok("3.1", "claim 4: districts above the 25% target", sum(r[2] > 25 for r in p), 4)
    ok("3.1", "claim 4: every district still in the programme is above the target", all(r[2] > 25 for r in p if r[1] == "مستمر"), True)
    s = rows(FILES / "claim_clinic.xlsx", "بيانات 5")
    rate = {(r[0], r[1]): r[3] / r[2] * 100 for r in s}
    tot = {k: sum(r[3] for r in s if r[0] == k) / sum(r[2] for r in s if r[0] == k) * 100 for k in ("أ", "ب")}
    ok("3.1", "claim 5: contractor B is ahead overall", tot["ب"] > tot["أ"], True)
    ok("3.1", "claim 5: contractor A is ahead in villas and in blocks", rate[("أ", "فلل")] > rate[("ب", "فلل")] and rate[("أ", "عمائر")] > rate[("ب", "عمائر")], True)
    ok("3.1", "claim 5: solution formula E2", round(cells["بيانات 5!E2"], 4), round(rate[("أ", "فلل")], 4), tol=1e-6)
    ok("3.1", "empty note cells in the start file", blanks(FILES / "claim_clinic.xlsx", "الادعاءات", [(r, c) for r in range(4, 9) for c in (5, 6)]), 10)
    ok("3.1", "empty note cells in the solution", blanks(SOL / "claim_clinic_solution.xlsx", "الادعاءات", [(r, c) for r in range(4, 9) for c in (5, 6)]), 0)


def lab51() -> None:
    bad, good = chart_xml(FILES / "misleading_charts.xlsx"), chart_xml(SOL / "misleading_charts_solution.xlsx")
    ok("5.1", "charts in the start workbook", len(bad), 4)
    ok("5.1", "charts in the solution workbook (the dual-axis chart becomes two)", len(good), 5)
    ok("5.1", "start chart 1 has its axis cut at 94", '<c:min val="94"/>' in bad[0], True)
    ok("5.1", "start chart 2 has two value axes", bad[1].count("<c:valAx>"), 2)
    ok("5.1", "start chart 3 plots only the last four months", "$A$23:$A$26" in bad[2], True)
    ok("5.1", "start chart 4 plots counts", "$C$2:$C$13" in bad[3], True)
    ok("5.1", "every solution chart starts its value axis at zero", all('<c:min val="0"/>' in x for x in good), True)
    ok("5.1", "no solution chart has two value axes", max(x.count("<c:valAx>") for x in good), 1)
    ok("5.1", "solution chart 3 plots all 25 months", any("$A$2:$A$26" in x and "3 نافذة" in x for x in good), True)
    d = rows(FILES / "misleading_charts.xlsx", "4 مقام غائب")
    per = sorted(((r[2] / r[1] * 1000, r[0]) for r in d), reverse=True)
    cnt = sorted(((r[2], r[0]) for r in d), reverse=True)
    ok("5.1", "chart 4: highest count", cnt[0][1], REF["q3_top_count"][0])
    ok("5.1", "chart 4: highest rate per 1,000 households", per[0][1], REF["q3_top_rate"][0])
    ok("5.1", "chart 4: that rate", round(per[0][0], 1), REF["q3_top_rate"][1])
    cells = evaluate(SOL / "misleading_charts_solution.xlsx")
    ok("5.1", "chart 4: solution formula D2", round(cells["4 مقام غائب!D2"], 4), round(d[0][2] / d[0][1] * 1000, 4), tol=1e-6)
    o = rows(FILES / "misleading_charts.xlsx", "1 محور مقتطع")
    ok("5.1", "chart 1: the real change over the year, points", round(o[-1][1] - o[0][1], 1), 1.3)
    r = [x[1] for x in rows(FILES / "misleading_charts.xlsx", "3 نافذة زمنية")]
    ok("5.1", "chart 3: every summer month is below the May before it", all(r[i] < r[8] for i in (9, 10, 11)) and all(r[i] < r[20] for i in (21, 22, 23)), True)


def lab61() -> None:
    t = rows(FILES / "rawnaq_monthly.xlsx", "الجدول الشهري")
    head = [c.value for c in openpyxl.load_workbook(FILES / "rawnaq_monthly.xlsx")["الجدول الشهري"][1]]

    def month(m):
        return [r for r in t if r[0] == m]

    def total(m, col):
        return sum(r[col] for r in month(m))

    sep, aug, s25 = "سبتمبر 2026", "أغسطس 2026", "سبتمبر 2025"
    bulletin = (FILES / "bulletin_sept.html").read_text(encoding="utf-8")
    truth = {
        2: f"{total(sep, 4):,}" in bulletin,
        3: round(total(sep, 6) / total(sep, 4) * 100, 1) == REF["rate_sep26"] and round(total(s25, 6) / total(s25, 4) * 100, 1) == REF["rate_sep25"],
        4: max(month(sep), key=lambda r: r[6] / r[4])[1] == "النخيل",
        5: total(sep, 9) < total(aug, 9),
        6: max(month(sep), key=lambda r: r[9] / r[3])[1] == REF["top_complaint_rate"][0],
        7: f"{total(sep, 8):,}" in bulletin and f"{total(sep, 7):,}" in bulletin,
        8: any("رضا" in str(h) for h in head),
    }
    wrong = sorted(k for k, v in truth.items() if not v)
    ok("6.1", "factual statements that fail against the table", wrong, [4, 5, 8])
    ok("6.1", "statement 4: the district with the highest rate", max(month(sep), key=lambda r: r[6] / r[4])[1], REF["top_rate"][0])
    ok("6.1", "statement 5: complaints against August 2026, %", round((total(sep, 9) - total(aug, 9)) / total(aug, 9) * 100, 1), REF["complaints_vs_aug_pct"])
    ok("6.1", "statement 5: complaints against September 2025, %", round((total(sep, 9) - total(s25, 9)) / total(s25, 9) * 100, 1), REF["complaints_vs_sep25_pct"])
    key = rows(SOL / "summary_markup_solution.xlsx", "التأشير", first=5)
    ok("6.1", "statements in the solution", len(key), 12)
    ok("6.1", "planted errors marked in the solution", [r[0] for r in key if str(r[6]).startswith("خطأ")], [4, 5, 8])
    ok("6.1", "statements marked as AI-generated in the solution", sum(r[4] == "نعم" for r in key), 10)
    ok("6.1", "empty cells in the start file", blanks(FILES / "summary_markup.xlsx", "التأشير", [(r, c) for r in range(5, 17) for c in (4, 5)]), 24)
    cells = evaluate(FILES / "rawnaq_monthly.xlsx")
    ok("6.1", "summary sheet formula H4 (September 2026 rate)", round(cells["ملخص ثلاثة أشهر!H4"], 1), REF["rate_sep26"])
    retry = (FILES / "summary_retry.txt").read_text(encoding="utf-8")
    ok("6.1", "the fallback summary gives the total with commercial waste as household waste", f"{REF['total_t_sep26'] / 1000:,.1f} ألف طن من النفايات المنزلية" in retry, True)


if __name__ == "__main__":
    for lab in (lab11, lab21, lab31, lab51, lab61):
        lab()
    print(f"PASS  {len(DONE)} checks over labs {', '.join(sorted(set(DONE)))}")
