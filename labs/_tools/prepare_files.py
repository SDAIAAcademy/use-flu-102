# /// script
# requires-python = ">=3.11"
# dependencies = ["xlsxwriter>=3.2"]
# ///
"""Write the Rawnaq file pack that every lab starts from, the chart images of the decks and the solutions.

    uv run labs/_tools/prepare_files.py

Deterministic: seed 1102, no network, no clock. The six public series are real (labs/_tools/public_data.json,
fetched once from World Bank Open Data and Our World in Data, CC BY 4.0); everything about Rawnaq is invented.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import xlsxwriter

sys.path.insert(0, str(Path(__file__).parent))
import svgcharts as C  # noqa: E402
import world as W  # noqa: E402
import pages as P  # noqa: E402

LABS = Path(__file__).resolve().parents[1]
ROOT = LABS.parent
FILES, SOL, ASSETS = LABS / "files", LABS / "solutions", ROOT / "assets" / "charts"
FIXED = datetime(2026, 10, 5)
SRC_R = "المصدر: بيانات اصطناعية لشركة رونق (تدريب)"


def n0(v):
    return f"{v:,.0f}"


def n1(v):
    return f"{v:,.1f}"


def days_ar(v):
    """A whole number of days in Arabic: يوم واحد، يومان، ثلاثة أيام، 11 يومًا."""
    v = int(round(v))
    return {1: "يوم واحد", 2: "يومين"}.get(v, f"{v} أيام" if 3 <= v <= 10 else f"{v:,} يومًا")


def put(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def book(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(str(path))
    wb.set_properties({"author": "Rawnaq (training, synthetic)", "created": FIXED})
    f = {
        "h": wb.add_format({"bold": True, "bg_color": "#14213d", "font_color": "#ffffff", "border": 1, "text_wrap": True, "valign": "vcenter", "reading_order": 2}),
        "c": wb.add_format({"border": 1, "text_wrap": True, "valign": "top", "reading_order": 2}),
        "n": wb.add_format({"border": 1, "num_format": "#,##0"}),
        "n1": wb.add_format({"border": 1, "num_format": "#,##0.0"}),
        "p1": wb.add_format({"border": 1, "num_format": '0.0"%"'}),
        "d": wb.add_format({"border": 1, "num_format": "yyyy-mm-dd"}),
        "fill": wb.add_format({"border": 1, "bg_color": "#fff6d6", "text_wrap": True, "valign": "top", "reading_order": 2}),
        "filln": wb.add_format({"border": 1, "bg_color": "#fff6d6", "num_format": "#,##0.0"}),
        "t": wb.add_format({"bold": True, "font_size": 14, "reading_order": 2}),
        "note": wb.add_format({"italic": True, "font_color": "#5b6577", "text_wrap": True, "reading_order": 2}),
        "ok": wb.add_format({"border": 1, "bg_color": "#dff3ee", "text_wrap": True, "valign": "top", "reading_order": 2}),
        "okn": wb.add_format({"border": 1, "bg_color": "#dff3ee", "num_format": "#,##0.0"}),
    }
    return wb, f


def sheet(wb, name, widths):
    ws = wb.add_worksheet(name)
    ws.right_to_left()
    for i, w in enumerate(widths):
        ws.set_column(i, i, w)
    return ws


# ============================================================ lab 1.1
PUBLIC = [
    # key, file, title, sub, kind, scale, dec, suffix, first year, card answers
    ("SP.DYN.LE00.IN", "public_0_example", "العمر المتوقع عند الولادة في المملكة العربية السعودية", "بالسنوات", "line", 1, 0, "", 2000,
     ["شعبة السكان في الأمم المتحدة (World Population Prospects)، مع مكاتب الإحصاء الوطنية", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2024؛ آخر تحديث للمؤشر 2026-11-11", "سنة", "عدد السنين التي يُتوقع أن يعيشها مولود لو بقيت أنماط الوفيات عند ولادته على حالها",
      "المملكة كلها، الجنسان معًا؛ الرسم يبدأ من سنة 2000 والمحور الرأسي لا يبدأ من الصفر"]),
    ("SP.POP.TOTL", "public_1_population", "عدد السكان في المملكة العربية السعودية", "بالمليون نسمة", "line", 1e-6, 0, "", 2000,
     ["شعبة السكان في الأمم المتحدة (World Population Prospects)، مع مكاتب الإحصاء الوطنية", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2025؛ آخر تحديث للمؤشر 2026-11-11", "مليون نسمة (الرسم حوّل العدد إلى ملايين)", "كل المقيمين مهما كان وضعهم القانوني أو جنسيتهم، تقدير منتصف السنة",
      "المملكة كلها، مواطنون ومقيمون"]),
    ("SL.UEM.TOTL.ZS", "public_2_unemployment", "معدل البطالة في المملكة العربية السعودية", "% من إجمالي قوة العمل", "line", 1, 0, "%", 2005,
     ["منظمة العمل الدولية، قاعدة التقديرات النموذجية (ILOEST)", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2025؛ آخر تحديث للمؤشر 2026-11-11", "نسبة مئوية من قوة العمل، لا من السكان", "من لا يعمل وهو متاح للعمل ويبحث عنه؛ تقدير نموذجي لا مسح وطني مباشر",
      "إجمالي قوة العمل في المملكة، كل الجنسيات والجنسين"]),
    ("SL.TLF.CACT.FE.ZS", "public_3_female_participation", "مشاركة المرأة في قوة العمل في المملكة العربية السعودية", "% من الإناث في سن 15 فأكثر", "line", 1, 0, "%", 2005,
     ["منظمة العمل الدولية، قاعدة التقديرات النموذجية (ILOEST)", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2025؛ آخر تحديث للمؤشر 2026-11-11", "نسبة مئوية من الإناث في سن 15 فأكثر", "العاملات والباحثات عن عمل معًا مقسومات على الإناث في سن 15 فأكثر؛ تقدير نموذجي",
      "الإناث فقط، كل الجنسيات، سن 15 فأكثر"]),
    ("IS.AIR.PSGR", "public_4_air_passengers", "المسافرون جوًا: المملكة العربية السعودية", "بالمليون مسافر", "bar", 1e-6, 0, "", 2010,
     ["منظمة الطيران المدني الدولي (ICAO)", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2023؛ آخر تحديث للمؤشر 2026-11-11", "مليون مسافر", "المسافرون على متن شركات الطيران المسجلة في البلد، أيًّا كانت وجهتهم؛ ليس عدد من مرّوا بمطارات البلد",
      "شركات الطيران المسجلة في المملكة، رحلات داخلية ودولية"]),
    ("OWID.INTERNET", "public_5_internet", "نسبة مستخدمي الإنترنت في المملكة العربية السعودية", "% من السكان", "line", 1, 0, "%", 2005,
     ["الاتحاد الدولي للاتصالات (ITU)، عن طريق البنك الدولي", "Our World in Data (ناشر أعاد النشر والمعالجة، لا مصدر أصلي)",
      "آخر سنة 2024؛ آخر تحديث لدى الناشر 2026-07-27", "نسبة مئوية من السكان", "من استخدم الإنترنت من أي مكان وأي جهاز خلال الأشهر الثلاثة الأخيرة",
      "كل السكان في المملكة"]),
    ("NY.GDP.MKTP.KD.ZG", "public_6_gdp_growth", "نمو الناتج المحلي الإجمالي في المملكة العربية السعودية", "% سنويًا", "bar", 1, 1, "%", 2010,
     ["الإحصاءات الرسمية للدول (مكاتب الإحصاء والبنوك المركزية)، وتقديرات البنك الدولي", "البنك الدولي، مؤشرات التنمية العالمية",
      "آخر سنة 2025؛ آخر تحديث للمؤشر 2026-11-11", "نسبة تغير مئوية عن السنة السابقة، لا قيمة الناتج نفسه", "التغير السنوي في الناتج بالأسعار الثابتة (سنة الأساس 2015)",
      "اقتصاد المملكة كله؛ القيم السالبة سنوات انكماش"]),
]
CARD_COLS = ["العرض", "المصدر الأصلي", "المالك أو الناشر", "تاريخ البيانات وآخر تحديث", "الوحدة", "التعريف", "نطاق التصفية", "هل أستخدم الرقم؟ ولأي سؤال؟"]
DASH_CARDS = [
    ["اللوحة أ: الأداء الشهري للجمع وإعادة التدوير", "نظام موازين الشاحنات ونظام البلاغات في رونق", "إدارة الأداء والتقارير (إعداد: محلل البيانات)",
     "بيانات حتى 30 سبتمبر 2026؛ آخر تحديث 5 أكتوبر 2026، وتُحدَّث شهريًا", "ألف طن للكمية؛ % للمعدل؛ لكل 1,000 جولة أو أسرة للبقية",
     "معدل إعادة التدوير = المواد المفروزة ÷ النفايات المنزلية المجموعة؛ لا يشمل التجاري",
     "الوضع الافتراضي: سبتمبر 2026، كل الأحياء، «سكني فقط»"],
    ["اللوحة ب: البلاغات ورضا السكان", "نظام البلاغات؛ والاستطلاع السنوي للسكان", "إدارة الأداء والتقارير؛ والاستطلاع تملكه مسؤولة مشاركة الأسر",
     "البلاغات حتى 30 سبتمبر 2026 (تحديث 5 أكتوبر 2026)؛ الاستطلاع من يونيو 2026 ويُحدَّث سنويًا", "عدد؛ بلاغ لكل 1,000 أسرة؛ يوم؛ % للرضا مع هامش خطأ",
     "متوسط أيام الإغلاق يُحسب على البلاغات المغلقة فقط؛ الرضا = راضٍ أو راضٍ جدًا من 1,050 مجيبًا",
     "الوضع الافتراضي: الربع الثالث 2026، كل الأحياء، «المغلقة فقط»؛ بلاطة الرضا لا تتأثر بأي مرشّح"],
]


def public_chart(pub: dict, key, title, sub, kind, scale, dec, suffix, first):
    s = pub["series"][key]
    years = [y for y in sorted(s["values"]) if int(y) >= first]
    vals = [s["values"][y] * scale for y in years]
    pubname = "Our World in Data" if key.startswith("OWID") else "البنك الدولي"
    src = f"الناشر: {pubname} · رُسم لأغراض التدريب"
    every = 5 if len(years) > 18 else (2 if len(years) > 12 else 1)
    if kind == "bar":
        return C.bar_chart(years, vals, title, sub, src, dec=dec, suffix=suffix, value_dec=dec, every=every,
                           show_values=len(years) <= 16, label=f"{title}، {sub}، من {years[0]} إلى {years[-1]}")
    lo = 0 if min(vals) < 40 else int(min(vals) / 10) * 10
    return C.line_chart(years, [("", vals, C.TEAL, 1, None)], title, sub, src, ymin=lo, ymax=max(vals) * 1.08, dec=dec,
                        suffix=suffix, every=every, legend=False, end_labels=True,
                        label=f"{title}، {sub}، من {years[0]} إلى {years[-1]}")


def lab11(w, pub):
    for key, fname, title, sub, kind, scale, dec, suffix, first, _ in PUBLIC:
        put(FILES / "charts" / f"{fname}.svg", public_chart(pub, key, title, sub, kind, scale, dec, suffix, first))
    put(ASSETS / "m1_air.svg", (FILES / "charts" / "public_4_air_passengers.svg").read_text(encoding="utf-8"))
    put(FILES / "public_charts.html", P.public_page(PUBLIC, pub))
    put(FILES / "dashboards" / "dashboard_a_operations.html", P.dashboard_a(w))
    put(FILES / "dashboards" / "dashboard_b_complaints.html", P.dashboard_b(w))
    for solved in (False, True):
        wb, f = book((SOL / "files" / "reading_cards_solution.xlsx") if solved else (FILES / "reading_cards.xlsx"))
        ws = sheet(wb, "بطاقات القراءة", [34, 34, 30, 30, 24, 44, 36, 40])
        ws.write(0, 0, "بطاقات القراءة: ستة رسوم من الإحصاءات العامة ولوحتان من رونق", f["t"])
        ws.write(1, 0, "املأ الخلايا الصفراء. البطاقة مكتملة حين لا يبقى فيها حقل فارغ. الصف الأول مثال محلول.", f["note"])
        for j, h in enumerate(CARD_COLS):
            ws.write(3, j, h, f["h"])
        r = 4
        use = ["مثال: نعم لسؤال «كيف تغيّر العمر المتوقع؟»؛ لا لسؤال عن منطقة بعينها",
               "نعم لحجم السكان الإجمالي؛ لا لعدد المواطنين وحدهم", "نعم للمقارنة بين السنوات والدول؛ قد يخالف الرقم الوطني المنشور لاختلاف المنهجية",
               "نعم لاتجاه المشاركة؛ المقام الإناث 15 فأكثر لا كل السكان", "نعم لحجم نشاط الناقلات الوطنية؛ لا لعدد المسافرين عبر المطارات",
               "نعم بحذر: القفزة بين 2016 و2017 تستحق سؤالًا عن تغيّر المنهجية", "نعم لسرعة النمو؛ لا لحجم الاقتصاد"]
        for i, (key, fname, title, *_rest, ans) in enumerate(PUBLIC):
            ws.write(r, 0, ("مثال محلول: " if i == 0 else f"الرسم {i}: ") + title, f["c"])
            for j, a in enumerate(ans + [use[i]], start=1):
                ws.write(r, j, a if (solved or i == 0) else "", f["ok"] if (solved or i == 0) else f["fill"])
            ws.set_row(r, 78)
            r += 1
        duse = ["نعم لأداء سبتمبر المنزلي؛ لا لإجمالي ما جمعته الشركة قبل تغيير المرشّح إلى «سكني وتجاري»",
                "نعم لسرعة إغلاق ما أُغلق؛ لا لعمر البلاغات المفتوحة؛ والرضا رقم يونيو لا سبتمبر"]
        for i, ans in enumerate(DASH_CARDS):
            ws.write(r, 0, ans[0], f["c"])
            for j, a in enumerate(ans[1:] + [duse[i]], start=1):
                ws.write(r, j, a if solved else "", f["ok"] if solved else f["fill"])
            ws.set_row(r, 78)
            r += 1
        ws.write(r + 1, 0, "سؤال مديرة الأداء والتقارير: «كم طنًّا جمعنا في سبتمبر؟» اكتب الرقم مع وحدته ونطاقه:", f["c"])
        s26 = w["ref"]["sep26"]
        ws.merge_range(r + 1, 1, r + 1, 4, (f"{n1(s26['res_t'] / 1000)} ألف طن من النفايات المنزلية (سكني فقط)، و{n1(w['ref']['total_t_sep26'] / 1000)} ألف طن مع التجاري؛ "
                                             "سبتمبر 2026، كل الأحياء، تحديث 5 أكتوبر 2026") if solved else "", f["ok"] if solved else f["fill"])
        ws.set_row(r + 1, 48)
        ws.freeze_panes(4, 1)
        wb.close()


# ============================================================ lab 2.1
def lab21(w):
    ref = w["ref"]
    cl = w["closed"]
    s25, s26 = ref["sep25"], ref["sep26"]
    headline = (f"في سبتمبر: إغلاق بلاغ الحاوية التالفة يستغرق في المعتاد {n1(ref['closing']['mean'])} يوم، "
                f"ومعدل إعادة التدوير يقفز {n1(ref['rate_points'])}%")
    fixed = (f"في سبتمبر: نصف بلاغات الحاويات التالفة أُغلق خلال {days_ar(ref['closing']['median'])} أو أقل، و{ref['closing']['over30']} بلاغات من {ref['closing']['n']} "
             f"تجاوزت 30 يومًا فرفعت المتوسط إلى {n1(ref['closing']['mean'])} يوم؛ ومعدل إعادة التدوير ارتفع {n1(ref['rate_points'])} نقطة مئوية، "
             f"من {n1(ref['rate_sep25'])}% إلى {n1(ref['rate_sep26'])}%")
    ref["headline_draft"], ref["headline_fixed"] = headline, fixed
    for solved in (False, True):
        wb, f = book((SOL / "files" / "headline_check_solution.xlsx") if solved else (FILES / "headline_check.xlsx"))
        ws = sheet(wb, "البلاغات المغلقة", [16, 18, 16, 16, 14])
        for j, h in enumerate(["رقم البلاغ", "الحي", "تاريخ الفتح", "تاريخ الإغلاق", "أيام الإغلاق"]):
            ws.write(0, j, h, f["h"])
        for i, c in enumerate(cl, start=1):
            ws.write(i, 0, c["id"], f["c"])
            ws.write(i, 1, c["district"], f["c"])
            ws.write_datetime(i, 2, datetime(c["opened"].year, c["opened"].month, c["opened"].day), f["d"])
            ws.write_datetime(i, 3, datetime(c["closed"].year, c["closed"].month, c["closed"].day), f["d"])
            ws.write(i, 4, c["days"], f["n"])
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, len(cl), 4)
        w2 = sheet(wb, "إعادة التدوير", [34, 18, 18])
        for j, h in enumerate(["البند (كل الأحياء، سكني فقط)", "سبتمبر 2025", "سبتمبر 2026"]):
            w2.write(0, j, h, f["h"])
        w2.write(1, 0, "النفايات المنزلية المجموعة (طن)", f["c"])
        w2.write(1, 1, s25["res_t"], f["n"])
        w2.write(1, 2, s26["res_t"], f["n"])
        w2.write(2, 0, "المواد المفروزة لإعادة التدوير (طن)", f["c"])
        w2.write(2, 1, s25["rec_t"], f["n"])
        w2.write(2, 2, s26["rec_t"], f["n"])
        w3 = sheet(wb, "التحقق", [52, 20, 60])
        w3.write(0, 0, "العنوان المقترح للنشرة (كتبته مسؤولة الاتصال):", f["t"])
        w3.write(1, 0, headline, f["c"])
        w3.set_row(1, 40)
        for j, h in enumerate(["ما أحسبه", "الناتج", "الصيغة التي استخدمتها أو ملاحظتي"]):
            w3.write(3, j, h, f["h"])
        c = ref["closing"]
        items = [
            ("عدد البلاغات", "=COUNT('البلاغات المغلقة'!E2:E61)", c["n"], "n"),
            ("متوسط أيام الإغلاق", "=AVERAGE('البلاغات المغلقة'!E2:E61)", sum(x["days"] for x in cl) / len(cl), "n1"),
            ("وسيط أيام الإغلاق", "=MEDIAN('البلاغات المغلقة'!E2:E61)", c["median"], "n1"),
            ("عدد البلاغات التي تجاوزت 30 يومًا", "=COUNTIF('البلاغات المغلقة'!E2:E61,\">30\")", c["over30"], "n"),
            ("عدد البلاغات التي أُغلقت خلال 4 أيام أو أقل", "=COUNTIF('البلاغات المغلقة'!E2:E61,\"<=4\")", c["within4"], "n"),
            ("معدل إعادة التدوير في سبتمبر 2025 (%)", "='إعادة التدوير'!B3/'إعادة التدوير'!B2*100", s25["rate"], "n1"),
            ("معدل إعادة التدوير في سبتمبر 2026 (%)", "='إعادة التدوير'!C3/'إعادة التدوير'!C2*100", s26["rate"], "n1"),
            ("التغير بالنقاط المئوية", "=B11-B10", s26["rate"] - s25["rate"], "n1"),
            ("التغير بالنسبة المئوية (%)", "=(B11-B10)/B10*100", (s26["rate"] - s25["rate"]) / s25["rate"] * 100, "n1"),
        ]
        for i, (lab, formula, val, fm) in enumerate(items, start=4):
            w3.write(i, 0, lab, f["c"])
            if solved:
                w3.write_formula(i, 1, formula, f["okn"], val)
                w3.write(i, 2, formula.lstrip("="), f["ok"])
            else:
                w3.write(i, 1, "", f["filln"])
                w3.write(i, 2, "", f["fill"])
        w3.write(14, 0, "العنوان المصحَّح:", f["t"])
        w3.merge_range(15, 0, 15, 2, fixed if solved else "", f["ok"] if solved else f["fill"])
        w3.set_row(15, 60)
        w3.write(16, 0, "اكتب صيغك في العمود «الناتج» حتى تبقى خطوات الحساب ظاهرة: هذا الملف هو دليل عملك.", f["note"])
        wb.close()


# ============================================================ lab 3.1
def claims(w):
    ref = w["ref"]
    a = w["app"]
    sp = ref["simpson"]
    return [
        ("تقرير داخلي، إدارة العمليات", f"«الأحياء التي فيها حاويات أكثر تأتي منها بلاغات أكثر (معامل الارتباط {ref['corr_bins_complaints']}). تقليل عدد الحاويات سيقلل البلاغات.»",
         "الجدول «بيانات 1»: الأسر والحاويات والبلاغات في 12 حيًّا، الربع الثالث 2026",
         "متغير مربك: عدد الأسر. الحي الأكبر فيه حاويات أكثر وبلاغات أكثر معًا.",
         f"أقسم على الأسر: بين الحاويات لكل 1,000 أسرة والبلاغات لكل 1,000 أسرة يكاد الارتباط يختفي ({ref['corr_rates']})."),
        ("عرض داخلي، فريق مشاركة الأسر", f"«{ref['app']['users_pct']}% من الأسر التي تستخدم تطبيق رونق تفرز نفاياتها، مقابل {ref['app']['non_users_pct']}% من غير المستخدمين. التطبيق يضاعف الفرز مرتين ونصفًا.»",
         f"استطلاع يونيو 2026: {n0(a['users'][0])} أسرة تستخدم التطبيق و{n0(a['non_users'][0])} لا تستخدمه؛ {round(a['users_sorted_before'] * 100)}% من المستخدمين قالوا إنهم كانوا يفرزون قبل تنزيله",
         "أثر انتقاء: من ينزّل التطبيق مهتم بالفرز أصلًا، فالمجموعتان مختلفتان قبل التطبيق.",
         "أحتاج مقارنة الأسر نفسها قبل التطبيق وبعده، أو أسرًا متشابهة عُرض التطبيق على بعضها عشوائيًا."),
        ("خبر على نمط الصحافة (مكتوب للتدريب)", "«دراسة: سكان المدن التي تكثر فيها مراكز إعادة التدوير يعيشون أطول. الخبراء: إعادة التدوير تطيل العمر.»",
         "الخبر لا يذكر دخل المدن ولا خدماتها الصحية",
         "متغير مربك: الدخل ومستوى الخدمات. المدن الأغنى تبني مراكز أكثر، وسكانها أطول عمرًا لأسباب أخرى.",
         "أحتاج مقارنة مدن متقاربة في الدخل والخدمات الصحية، وما لا يستطيع الخبر إثباته هو السببية."),
        ("تقرير داخلي، برنامج الفرز من المصدر", "«كل الأحياء المشاركة في البرنامج تجاوزت هدف 25%. نسبة نجاح البرنامج 100%.»",
         "الجدول «بيانات 4»: سبعة أحياء بدأت البرنامج في 2024؛ ثلاثة انسحبت خلال ستة أشهر",
         "أثر انتقاء (انحياز البقاء): الأحياء التي تعثرت انسحبت فلم تعد تُحسب.",
         "أحسب على السبعة التي بدأت: أربعة من سبعة تجاوزت الهدف، أي 57% لا 100%."),
        ("مذكرة داخلية، إدارة العقود", f"«المقاول ب أفضل من المقاول أ: {sp['ب']['الكل']}% من جولاته في موعدها مقابل {sp['أ']['الكل']}%. نوصي بتوسيع عقد ب.»",
         "الجدول «بيانات 5»: الجولات في موعدها لكل مقاول بحسب نوع الحي",
         "متغير مربك: نوع الحي. المقاول أ يعمل غالبًا في أحياء العمائر الأصعب.",
         f"داخل كل نوع المقاول أ أفضل: فلل {sp['أ']['فلل']}% مقابل {sp['ب']['فلل']}%، وعمائر {sp['أ']['عمائر']}% مقابل {sp['ب']['عمائر']}%. الترتيب ينعكس عند الجمع."),
    ]


def lab31(w):
    cs = claims(w)
    for solved in (False, True):
        wb, f = book((SOL / "files" / "claim_clinic_solution.xlsx") if solved else (FILES / "claim_clinic.xlsx"))
        ws = sheet(wb, "الادعاءات", [6, 24, 56, 40, 46, 46])
        ws.write(0, 0, "عيادة الادعاءات: خمسة روابط، وملاحظة من سطرين لكل منها", f["t"])
        for j, h in enumerate(["#", "أين ورد", "الادعاء", "ما بين يديك", "السطر 1: ما الذي قد يفسّر الرابط غير ما يقوله الادعاء؟", "السطر 2: ما الذي أحتاجه أو أحسبه لأتحقق؟ وما الذي لا يثبته العرض؟"]):
            ws.write(2, j, h, f["h"])
        for i, (where, claim, have, l1, l2) in enumerate(cs, start=1):
            ws.write(2 + i, 0, i, f["n"])
            ws.write(2 + i, 1, where, f["c"])
            ws.write(2 + i, 2, claim, f["c"])
            ws.write(2 + i, 3, have, f["c"])
            ws.write(2 + i, 4, l1 if solved else "", f["ok"] if solved else f["fill"])
            ws.write(2 + i, 5, l2 if solved else "", f["ok"] if solved else f["fill"])
            ws.set_row(2 + i, 96)
        w1 = sheet(wb, "بيانات 1", [18, 12, 14, 14, 16, 22, 22])
        heads = ["الحي", "النوع", "عدد الأسر", "عدد الحاويات", "البلاغات (الربع الثالث 2026)", "حاويات لكل 1,000 أسرة", "بلاغات لكل 1,000 أسرة"]
        for j, h in enumerate(heads):
            w1.write(0, j, h, f["h"])
        for i, d in enumerate(w["q3"], start=1):
            w1.write(i, 0, d["district"], f["c"])
            w1.write(i, 1, d["type"], f["c"])
            w1.write(i, 2, d["households"], f["n"])
            w1.write(i, 3, d["bins"], f["n"])
            w1.write(i, 4, d["complaints"], f["n"])
            if solved:
                w1.write_formula(i, 5, f"=D{i + 1}/C{i + 1}*1000", f["okn"], d["bins"] / d["households"] * 1000)
                w1.write_formula(i, 6, f"=E{i + 1}/C{i + 1}*1000", f["okn"], d["per1000"])
            else:
                w1.write(i, 5, "", f["filln"])
                w1.write(i, 6, "", f["filln"])
        w4 = sheet(wb, "بيانات 4", [18, 22, 30])
        for j, h in enumerate(["الحي", "الحالة اليوم", "معدل الفرز عند آخر قياس (%)"]):
            w4.write(0, j, h, f["h"])
        for i, (name, state, rate) in enumerate(w["pilot"], start=1):
            w4.write(i, 0, name, f["c"])
            w4.write(i, 1, state, f["c"])
            w4.write(i, 2, rate, f["n"])
        w5 = sheet(wb, "بيانات 5", [14, 14, 18, 18, 18])
        for j, h in enumerate(["المقاول", "نوع الحي", "الجولات المجدولة", "الجولات في موعدها", "النسبة في الموعد (%)"]):
            w5.write(0, j, h, f["h"])
        r = 1
        for k, v in w["simpson"].items():
            for kind, (tot, ok) in v.items():
                w5.write(r, 0, k, f["c"])
                w5.write(r, 1, kind, f["c"])
                w5.write(r, 2, tot, f["n"])
                w5.write(r, 3, ok, f["n"])
                if solved:
                    w5.write_formula(r, 4, f"=D{r + 1}/C{r + 1}*100", f["okn"], ok / tot * 100)
                else:
                    w5.write(r, 4, "", f["filln"])
                r += 1
        wb.close()


# ============================================================ lab 5.1
def lab51(w):
    ref = w["ref"]
    ser = w["series"]
    ont = w["ontime"]
    q3 = w["q3"]
    last4, all25 = ser[-4:], ser
    labels25 = [s["label"] for s in all25]
    short25 = [f"{s['period'][5:]}/{s['period'][2:4]}" for s in all25]
    # the four misleading pictures and their honest versions
    mis = {
        "mis_1_truncated": C.bar_chart([q for q, _ in ont], [v for _, v in ont], "الالتزام بمواعيد الجمع يقفز!", "% من الجولات في موعدها", SRC_R,
                                       ymin=94.0, ymax=95.6, dec=1, suffix="%", value_dec=1, label="رسم مضلل: أعمدة الالتزام بالمواعيد على محور يبدأ من 94%"),
        "mis_2_dual": C.line_chart(short25, [("عدد البلاغات", [s["complaints"] for s in all25], C.CORAL, 1, None),
                                             ("عدد الشاحنات العاملة", w["trucks"], C.TEAL, 2, None)],
                                   "كلما زادت الشاحنات انخفضت البلاغات", "سبتمبر 2024 إلى سبتمبر 2026", SRC_R, ymin=340, ymax=530, every=3,
                                   y2=(37, 47, 0, "", C.TEAL), dots=False, label="رسم مضلل: خطان على محورين مختلفين، البلاغات والشاحنات"),
        "mis_3_window": C.line_chart([s["label"] for s in last4], [("", [round(s["rate"], 1) for s in last4], C.TEAL, 1, None)],
                                     "معدل إعادة التدوير يرتفع بقوة", "% من النفايات المنزلية", SRC_R, ymin=17, ymax=23, dec=0, suffix="%",
                                     legend=False, end_labels=True, label="رسم مضلل: معدل إعادة التدوير في آخر أربعة أشهر فقط"),
        "mis_4_counts": C.bar_chart([d["district"] for d in q3], [d["complaints"] for d in q3], "حي النخيل أسوأ الأحياء في البلاغات", "عدد البلاغات، الربع الثالث 2026", SRC_R,
                                    hl=[0], label_size=11, label="رسم مضلل: عدد البلاغات لكل حي دون قسمة على عدد الأسر"),
    }
    rate_sorted = sorted(q3, key=lambda d: -d["per1000"])
    fix = {
        "fix_1_truncated": C.bar_chart([q for q, _ in ont], [v for _, v in ont], "الالتزام بمواعيد الجمع: تحسّن 1.3 نقطة في سنة", "% من الجولات في موعدها، المحور من الصفر", SRC_R,
                                       ymin=0, ymax=100, dec=0, suffix="%", value_dec=1, label="الرسم الأمين: الأعمدة من الصفر، والفرق 1.3 نقطة"),
        "fix_2_dual_a": C.line_chart(short25, [("", [s["complaints"] for s in all25], C.CORAL, 1, None)], "عدد البلاغات شهريًا", "سبتمبر 2024 إلى سبتمبر 2026، المحور من الصفر", SRC_R,
                                     ymin=0, ymax=560, every=3, legend=False, dots=False, label="الرسم الأمين: البلاغات وحدها على محور من الصفر"),
        "fix_2_dual_b": C.line_chart(short25, [("", w["trucks"], C.TEAL, 1, None)], "عدد الشاحنات العاملة", "سبتمبر 2024 إلى سبتمبر 2026، المحور من الصفر", SRC_R,
                                     ymin=0, ymax=50, every=3, legend=False, dots=False, label="الرسم الأمين: الشاحنات وحدها على محور من الصفر"),
        "fix_3_window": C.line_chart(short25, [("", [round(s["rate"], 1) for s in all25], C.TEAL, 1, None)], "معدل إعادة التدوير: اتجاه صاعد مع هبوط كل صيف", "% من النفايات المنزلية، 25 شهرًا", SRC_R,
                                     ymin=0, ymax=25, dec=0, suffix="%", every=3, legend=False, end_labels=True, label="الرسم الأمين: 25 شهرًا تُظهر الهبوط الموسمي كل صيف"),
        "fix_4_counts": C.bar_chart([d["district"] for d in rate_sorted], [round(d["per1000"], 1) for d in rate_sorted], "البلاغات لكل 1,000 أسرة: السوق القديم في الصدارة", "الربع الثالث 2026", SRC_R,
                                    dec=0, value_dec=1, hl=[0], label_size=11, label="الرسم الأمين: البلاغات مقسومة على عدد الأسر"),
    }
    for k, v in mis.items():
        put(FILES / "charts" / f"{k}.svg", v)
    for k, v in fix.items():
        put(SOL / "files" / "charts" / f"{k}.svg", v)
    fixes = [
        "المحور يبدأ من 94% فيبدو فرق 1.3 نقطة كأنه تضاعف؛ الأعمدة تبدأ من الصفر (أو يُكتب الفرق رقمًا).",
        "محوران بوحدتين ومقياسين اختيرا ليتقاطع الخطان؛ يُرسم كل مؤشر وحده من الصفر، والتزامن لا يثبت السبب.",
        "النافذة تبدأ من قاع الصيف فتُظهر صعودًا حادًّا؛ تُعرض الأشهر الخمسة والعشرون كلها ليظهر الهبوط الموسمي.",
        "أعداد بلا مقام تعاقب الحي الأكبر؛ تُقسم البلاغات على عدد الأسر (لكل 1,000 أسرة).",
    ]
    ref["chart_fixes"] = fixes
    for solved in (False, True):
        wb, f = book((SOL / "files" / "misleading_charts_solution.xlsx") if solved else (FILES / "misleading_charts.xlsx"))
        w0 = sheet(wb, "اقرأني", [110])
        w0.write(0, 0, "أربعة رسوم مضللة، وبيانات كل منها في ورقته", f["t"])
        w0.write(1, 0, "في كل ورقة: الجدول، والرسم المضلل كما ورد في العرض. أعد رسمه بأمانة في الورقة نفسها، واكتب في الخلية الصفراء سطرًا واحدًا يشرح التصحيح.", f["note"])
        # 1 truncated
        ws = sheet(wb, "1 محور مقتطع", [22, 22])
        ws.write_row(0, 0, ["الربع", "الجولات في موعدها (%)"], f["h"])
        for i, (q, v) in enumerate(ont, start=1):
            ws.write(i, 0, q, f["c"])
            ws.write(i, 1, v, f["n1"])
        ch = wb.add_chart({"type": "column"})
        ch.add_series({"categories": ["1 محور مقتطع", 1, 0, 4, 0], "values": ["1 محور مقتطع", 1, 1, 4, 1], "name": "الجولات في موعدها (%)"})
        ch.set_title({"name": "الالتزام بمواعيد الجمع: تحسّن 1.3 نقطة في سنة" if solved else "الالتزام بمواعيد الجمع يقفز!"})
        ch.set_y_axis({"min": 0, "max": 100} if solved else {"min": 94, "max": 95.6})
        ch.set_legend({"none": True})
        ws.insert_chart("D2", ch)
        # 2 dual
        ws = sheet(wb, "2 محوران", [18, 16, 20])
        ws.write_row(0, 0, ["الشهر", "عدد البلاغات", "عدد الشاحنات العاملة"], f["h"])
        for i, s in enumerate(all25, start=1):
            ws.write(i, 0, s["label"], f["c"])
            ws.write(i, 1, s["complaints"], f["n"])
            ws.write(i, 2, w["trucks"][i - 1], f["n"])
        if solved:
            for col, title, anchor in ((1, "عدد البلاغات شهريًا (المحور من الصفر)", "E2"), (2, "عدد الشاحنات العاملة (المحور من الصفر)", "E18")):
                ch = wb.add_chart({"type": "line"})
                ch.add_series({"categories": ["2 محوران", 1, 0, 25, 0], "values": ["2 محوران", 1, col, 25, col]})
                ch.set_title({"name": title})
                ch.set_y_axis({"min": 0})
                ch.set_legend({"none": True})
                ws.insert_chart(anchor, ch)
        else:
            ch = wb.add_chart({"type": "line"})
            ch.add_series({"categories": ["2 محوران", 1, 0, 25, 0], "values": ["2 محوران", 1, 1, 25, 1], "name": "عدد البلاغات"})
            ch.add_series({"categories": ["2 محوران", 1, 0, 25, 0], "values": ["2 محوران", 1, 2, 25, 2], "name": "عدد الشاحنات العاملة", "y2_axis": True})
            ch.set_title({"name": "كلما زادت الشاحنات انخفضت البلاغات"})
            ch.set_y_axis({"min": 340, "max": 530})
            ch.set_y2_axis({"min": 37, "max": 47})
            ws.insert_chart("E2", ch)
        # 3 window
        ws = sheet(wb, "3 نافذة زمنية", [18, 26])
        ws.write_row(0, 0, ["الشهر", "معدل إعادة التدوير (%)"], f["h"])
        for i, s in enumerate(all25, start=1):
            ws.write(i, 0, s["label"], f["c"])
            ws.write(i, 1, round(s["rate"], 1), f["n1"])
        ch = wb.add_chart({"type": "line"})
        first = 1 if solved else 22
        ch.add_series({"categories": ["3 نافذة زمنية", first, 0, 25, 0], "values": ["3 نافذة زمنية", first, 1, 25, 1]})
        ch.set_title({"name": "معدل إعادة التدوير: اتجاه صاعد مع هبوط كل صيف" if solved else "معدل إعادة التدوير يرتفع بقوة"})
        ch.set_y_axis({"min": 0} if solved else {"min": 17, "max": 23})
        ch.set_legend({"none": True})
        ws.insert_chart("D2", ch)
        # 4 denominator
        ws = sheet(wb, "4 مقام غائب", [18, 14, 26, 24])
        ws.write_row(0, 0, ["الحي", "عدد الأسر", "البلاغات (الربع الثالث 2026)", "بلاغات لكل 1,000 أسرة"], f["h"])
        for i, d in enumerate(q3, start=1):
            ws.write(i, 0, d["district"], f["c"])
            ws.write(i, 1, d["households"], f["n"])
            ws.write(i, 2, d["complaints"], f["n"])
            if solved:
                ws.write_formula(i, 3, f"=C{i + 1}/B{i + 1}*1000", f["okn"], d["per1000"])
            else:
                ws.write(i, 3, "", f["filln"])
        ch = wb.add_chart({"type": "column"})
        col = 3 if solved else 2
        ch.add_series({"categories": ["4 مقام غائب", 1, 0, 12, 0], "values": ["4 مقام غائب", 1, col, 12, col]})
        ch.set_title({"name": "البلاغات لكل 1,000 أسرة" if solved else "حي النخيل أسوأ الأحياء في البلاغات"})
        ch.set_y_axis({"min": 0})
        ch.set_legend({"none": True})
        ws.insert_chart("F2", ch)
        for idx, name in enumerate(["1 محور مقتطع", "2 محوران", "3 نافذة زمنية", "4 مقام غائب"]):
            wsx = wb.get_worksheet_by_name(name)
            wsx.write(30, 0, "سطر واحد يشرح التصحيح:", f["c"])
            wsx.merge_range(31, 0, 31, 3, fixes[idx] if solved else "", f["ok"] if solved else f["fill"])
            wsx.set_row(31, 44)
        wb.close()
    return labels25


# ============================================================ lab 6.1
def statements(w):
    ref = w["ref"]
    s26 = ref["sep26"]
    # who, text, type, AI-generated, factual check, verdict, value in the table
    return [
        ("مسؤولة الاتصال", "كان سبتمبر شهرًا ممتازًا لفرق الجمع.", "رأي", "لا", "", "لا يُختبر بالجدول: حكم قيمة"),
        ("وجيز", f"جمعت رونق {n0(s26['res_t'])} طنًّا من النفايات المنزلية في سبتمبر 2026.", "حقيقة", "نعم", f"{n0(s26['res_t'])} طن", "مطابق"),
        ("وجيز", f"بلغ معدل إعادة التدوير {n1(ref['rate_sep26'])}%، مقابل {n1(ref['rate_sep25'])}% في سبتمبر 2025، أي بزيادة {n1(ref['rate_points'])} نقطة مئوية.", "حقيقة", "نعم",
         f"{n1(ref['rate_sep26'])}% و{n1(ref['rate_sep25'])}%", "مطابق"),
        ("وجيز", "سجّل حي النخيل أعلى معدل لإعادة التدوير بين الأحياء.", "حقيقة", "نعم",
         f"الأعلى حي {ref['top_rate'][0]} ({n1(ref['top_rate'][1])}%)؛ النخيل {n1(ref['nakheel_rate'])}% وهو الأعلى في الأطنان لا في المعدل", "خطأ 1: الحي غير الصحيح"),
        ("وجيز", f"انخفض عدد البلاغات {n1(abs(ref['complaints_vs_sep25_pct']))}% مقارنة بأغسطس 2026.", "حقيقة", "نعم",
         f"مقارنة بأغسطس 2026 ارتفع {n1(ref['complaints_vs_aug_pct'])}% (من {n0(ref['aug26']['complaints'])} إلى {n0(s26['complaints'])})؛ الانخفاض {n1(abs(ref['complaints_vs_sep25_pct']))}% هو عن سبتمبر 2025", "خطأ 2: أساس المقارنة غير صحيح"),
        ("وجيز", f"سجّل حي {ref['top_complaint_rate'][0]} أعلى معدل بلاغات: {n1(ref['top_complaint_rate'][1])} بلاغ لكل 1,000 أسرة.", "حقيقة", "نعم",
         f"{n1(ref['top_complaint_rate'][1])} لكل 1,000 أسرة", "مطابق"),
        ("وجيز", f"فاتت {n0(s26['missed'])} جولة جمع من أصل {n0(s26['scheduled'])}، أي {ref['missed_per1000_sep26']} لكل 1,000 جولة.", "حقيقة", "نعم",
         f"{n0(s26['missed'])} من {n0(s26['scheduled'])}", "مطابق"),
        ("وجيز", "وبلغ رضا السكان عن الخدمة 82%.", "حقيقة", "نعم", "لا أصل له في الجدول الشهري؛ واللوحة ب تذكر 71% من استطلاع يونيو 2026", "خطأ 3: رقم بلا مصدر"),
        ("وجيز", "يعود تحسّن إعادة التدوير إلى حملة التوعية التي بدأت في الربيع.", "افتراض", "نعم", "", "لا يثبته الجدول: سبب مفترض"),
        ("وجيز", "إذا استمر الاتجاه نفسه، سيتجاوز المعدل 25% في سبتمبر 2027.", "تنبؤ", "نعم", "", "لا يُختبر اليوم: يقوم على افتراض استمرار الاتجاه"),
        ("وجيز", "هذه نتائج مبشّرة تستحق الإشادة.", "رأي", "نعم", "", "لا يُختبر بالجدول: حكم قيمة"),
        ("مدير عمليات الجمع", "«أتوقع أن نبلغ 25% قبل نهاية 2027 إذا افتُتحت محطات الفرز الأربع في موعدها.»", "تنبؤ", "لا", "", "لا يُختبر اليوم: تنبؤ بشرط معلن"),
    ]


def lab61(w):
    ref = w["ref"]
    st = statements(w)
    ref["statements"] = [{"n": i, "who": s[0], "text": s[1], "type": s[2], "ai": s[3], "table": s[4], "verdict": s[5]} for i, s in enumerate(st, start=1)]
    put(FILES / "bulletin_sept.html", P.bulletin(st))
    retry = (f"ملخص بديل كتبه مساعد آخر عن الجدول نفسه (للخطوة 5 إن لم يتوفر لك مساعد):\n\n"
             f"1. جمعت رونق {n1(ref['total_t_sep26'] / 1000)} ألف طن من النفايات المنزلية في سبتمبر 2026.\n"
             f"2. بلغ معدل إعادة التدوير {n1(ref['rate_sep26'])}%.\n"
             f"3. ورد {n0(ref['sep26']['complaints'])} بلاغًا، أي {n1(ref['complaints_per1000_sep26'])} بلاغ لكل 1,000 أسرة.\n"
             f"4. حي {ref['top_rate'][0]} هو الأعلى في معدل إعادة التدوير.\n")
    put(FILES / "summary_retry.txt", retry)
    ref["retry_error"] = (f"الجملة 1: {n1(ref['total_t_sep26'] / 1000)} ألف طن هو المنزلي والتجاري معًا؛ المنزلي وحده {n1(ref['sep26']['res_t'] / 1000)} ألف طن.")
    # the monthly table behind dashboard A
    wb, f = book(FILES / "rawnaq_monthly.xlsx")
    ws = sheet(wb, "الجدول الشهري", [16, 16, 12, 12, 16, 16, 18, 16, 14, 12])
    heads = ["الشهر", "الحي", "النوع", "عدد الأسر", "منزلي (طن)", "تجاري (طن)", "مفروز لإعادة التدوير (طن)", "جولات مجدولة", "جولات فائتة", "البلاغات"]
    ws.write_row(0, 0, heads, f["h"])
    last13 = [r for r in w["rows"] if r["period"] >= "2025-09"]
    for i, r in enumerate(last13, start=1):
        ws.write(i, 0, r["label"], f["c"])
        ws.write(i, 1, r["district"], f["c"])
        ws.write(i, 2, r["type"], f["c"])
        for j, k in enumerate(["households", "res_t", "com_t", "rec_t", "scheduled", "missed", "complaints"], start=3):
            ws.write(i, j, r[k], f["n"])
    ws.autofilter(0, 0, len(last13), 9)
    ws.freeze_panes(1, 0)
    w2 = sheet(wb, "ملخص ثلاثة أشهر", [16, 14, 14, 20, 16, 14, 14, 22, 24])
    heads2 = ["الشهر", "منزلي (طن)", "تجاري (طن)", "مفروز لإعادة التدوير (طن)", "جولات مجدولة", "جولات فائتة", "البلاغات", "معدل إعادة التدوير (%)", "بلاغات لكل 1,000 أسرة"]
    w2.write_row(0, 0, heads2, f["h"])
    for i, key in enumerate(["sep25", "aug26", "sep26"], start=1):
        c = ref[key]
        w2.write(i, 0, ["سبتمبر 2025", "أغسطس 2026", "سبتمبر 2026"][i - 1], f["c"])
        for j, k in enumerate(["res_t", "com_t", "rec_t", "scheduled", "missed", "complaints"], start=1):
            w2.write(i, j, c[k], f["n"])
        w2.write_formula(i, 7, f"=D{i + 1}/B{i + 1}*100", f["n1"], c["rate"])
        w2.write_formula(i, 8, f"=G{i + 1}/{ref['households']}*1000", f["n1"], c["complaints"] / ref["households"] * 1000)
    w2.write(5, 0, f"عدد الأسر في كل الأحياء: {n0(ref['households'])}. الأرقام لكل الأحياء معًا، ومصدرها ورقة «الجدول الشهري».", f["note"])
    w3 = sheet(wb, "سبتمبر 2026 بالأحياء", [16, 12, 14, 22, 12, 24, 24])
    w3.write_row(0, 0, ["الحي", "عدد الأسر", "منزلي (طن)", "مفروز لإعادة التدوير (طن)", "البلاغات", "معدل إعادة التدوير (%)", "بلاغات لكل 1,000 أسرة"], f["h"])
    for i, r in enumerate([r for r in w["rows"] if r["period"] == "2026-09"], start=1):
        w3.write(i, 0, r["district"], f["c"])
        for j, k in enumerate(["households", "res_t", "rec_t", "complaints"], start=1):
            w3.write(i, j, r[k], f["n"])
        w3.write_formula(i, 5, f"=D{i + 1}/C{i + 1}*100", f["n1"], r["rec_t"] / r["res_t"] * 100)
        w3.write_formula(i, 6, f"=E{i + 1}/B{i + 1}*1000", f["n1"], r["complaints"] / r["households"] * 1000)
    wb.close()
    for solved in (False, True):
        wb, f = book((SOL / "files" / "summary_markup_solution.xlsx") if solved else (FILES / "summary_markup.xlsx"))
        ws = sheet(wb, "التأشير", [5, 16, 60, 16, 20, 48, 30])
        ws.write(0, 0, "تأشير نشرة سبتمبر: صنّف كل عبارة، واختبر كل حقيقة بالجدول", f["t"])
        ws.write(1, 0, "النوع: حقيقة · رأي · تنبؤ · افتراض. ثم: هل العبارة محتوى مولَّد بالذكاء الاصطناعي؟ ثم للحقائق فقط: الرقم في الجدول والحكم (مطابق · خطأ · لا أصل له).", f["note"])
        ws.write_row(3, 0, ["#", "القائل", "العبارة", "النوع", "مولَّد بالذكاء الاصطناعي؟", "ما وجدته في الجدول", "الحكم"], f["h"])
        for i, s in enumerate(st, start=1):
            ws.write(3 + i, 0, i, f["n"])
            ws.write(3 + i, 1, s[0], f["c"])
            ws.write(3 + i, 2, s[1], f["c"])
            for j, v in enumerate(s[2:], start=3):
                ws.write(3 + i, j, v if solved else "", f["ok"] if solved else f["fill"])
            ws.set_row(3 + i, 52)
        ws.data_validation(4, 3, 3 + len(st), 3, {"validate": "list", "source": ["حقيقة", "رأي", "تنبؤ", "افتراض"]})
        ws.data_validation(4, 4, 3 + len(st), 4, {"validate": "list", "source": ["نعم", "لا"]})
        wb.close()


# ============================================================ deck charts
def deck_charts(w):
    ref = w["ref"]
    ser = w["series"]
    b = ref["bins_requests"]
    put(ASSETS / "m2_skew.svg", C.histogram(w["bins_days"], "أيام تنفيذ 80 طلب حاوية جديدة", "عدد الطلبات لكل مدة", SRC_R, max_x=60, xlabel="أيام التنفيذ",
                                             marks=[(b["median"], f"الوسيط {n0(b['median'])} أيام", C.NAVY), (b["mean"], f"المتوسط {n1(b['mean'])} يوم", C.CORAL)],
                                             label=f"توزيع ملتوٍ: أغلب الطلبات تُنفذ خلال أيام قليلة وثمانية تتجاوز 20 يومًا؛ الوسيط {n0(b['median'])} والمتوسط {n1(b['mean'])}"))
    d = sorted(w["q3"], key=lambda x: x["bins"])
    put(ASSETS / "m3_scatter.svg", C.scatter_chart([x["bins"] for x in d], [x["complaints"] for x in d], "حاويات أكثر، بلاغات أكثر؟", "12 حيًّا، الربع الثالث 2026", SRC_R,
                                                   xlabel="عدد الحاويات في الحي", ylabel="عدد البلاغات",
                                                   label=f"نقاط 12 حيًّا تصعد معًا: معامل الارتباط {ref['corr_bins_complaints']}"))
    fc = ref["forecast"]
    hist = [round(sum(s["res_t"] for s in ser[i:i + 12]) / 1000, 1) for i in (1, 13)]
    put(ASSETS / "m4_fan.svg", C.line_chart(["2025", "2026", "2027"], [("الفعلي", [hist[0], hist[1], None], C.NAVY, 1, None), ("التنبؤ", [None, hist[1], fc["point"]], C.CORAL, 1, "6 5")],
                                            "النفايات المنزلية المتوقعة في 2027", "ألف طن في السنة؛ المساحة المظللة نطاق 80%", SRC_R, ymin=90, ymax=130, dec=0,
                                            band=([None, hist[1], fc["lo"]], [None, hist[1], fc["hi"]], C.CORAL),
                                            label=f"تنبؤ 2027: {fc['point']} ألف طن، ونطاق 80% من {fc['lo']} إلى {fc['hi']}"))
    ref["annual_kt"] = hist
    yrs = list(range(2023, 2040))
    actual = {y: v for y, v in w["participation"]}
    put(ASSETS / "m4_trend.svg", C.line_chart([str(y) for y in yrs], [("المقاس", [actual.get(y) for y in yrs], C.NAVY, 1, None),
                                                                     ("خط الاتجاه", [8 + 6 * (y - 2023) for y in yrs], C.CORAL, 1, "6 5")],
                                              "خط الاتجاه لا يعرف أن 100% سقف", "% من الأسر المشاركة في الفرز من المصدر", SRC_R, ymin=0, ymax=110, suffix="%", every=2,
                                              vmarks=[(16, "2039: 104%", C.CORAL)],
                                              label="أربع نقاط مقاسة من 8% إلى 26%، وخط مستقيم يمتد حتى 104% في 2039"))
    sv = ref["survey"]
    put(ASSETS / "m4_survey.svg", C.error_chart(["استطلاع 2025", "استطلاع 2026"], [sv["2025"]["pct"], sv["2026"]["pct"]], [sv["2025"]["moe"], sv["2026"]["moe"]],
                                                "رضا السكان: 69% ثم 71%", "% راضٍ أو راضٍ جدًا، مع هامش الخطأ", SRC_R, ymin=60, ymax=80,
                                                notes=[f"العينة: {n0(sv['2025']['n'])}", f"العينة: {n0(sv['2026']['n'])}"],
                                                label="نتيجتا استطلاعين بهامشي خطأ متداخلين: 69% و71%"))
    put(ASSETS / "m4_district.svg", C.error_chart(["حي الصفا", "حي النخيل"], [sv["الصفا"]["pct"], sv["النخيل"]["pct"]], [sv["الصفا"]["moe"], sv["النخيل"]["moe"]],
                                                  "هل حي الصفا أرضى من حي النخيل؟", "% راضٍ أو راضٍ جدًا، مع هامش الخطأ", SRC_R, ymin=50, ymax=100,
                                                  notes=[f"العينة: {sv['الصفا']['n']}", f"العينة: {sv['النخيل']['n']}"],
                                                  label="حي الصفا 85% بهامش 11 نقطة من 40 مجيبًا، وحي النخيل 74% بهامش 5 نقاط من 260"))
    yr = [("سبتمبر 2024", round(ser[0]["rate"], 1)), ("سبتمبر 2025", round(ser[12]["rate"], 1)), ("سبتمبر 2026", round(ser[24]["rate"], 1))]
    ref["rate_three_septembers"] = [v for _, v in yr]
    for name, lo, title in (("m5_trunc_bad", 14, "معدل إعادة التدوير يتضاعف مرات!"), ("m5_trunc_ok", 0, "معدل إعادة التدوير: من 15% إلى 22% في سنتين")):
        put(ASSETS / f"{name}.svg", C.bar_chart([a for a, _ in yr], [v for _, v in yr], title, "% من النفايات المنزلية" + ("" if lo else "، المحور من الصفر"), SRC_R,
                                                ymin=lo, ymax=23 if lo else 25, dec=0, suffix="%", value_dec=1, w=560, h=400,
                                                label=("المحور يبدأ من 14%: العمود الأخير يبدو ثمانية أضعاف الأول" if lo else "المحور من الصفر: العمود الأخير أطول من الأول بنحو النصف")))
    short = [f"{s['period'][5:]}/{s['period'][2:4]}" for s in ser]
    budget = [round(2.10 + 0.035 * i, 2) for i in range(25)]
    ref["budget_first_last"] = [budget[0], budget[-1]]
    put(ASSETS / "m5_dual.svg", C.line_chart(short, [("معدل إعادة التدوير (%)", [round(s["rate"], 1) for s in ser], C.TEAL, 1, None), ("ميزانية التوعية (مليون ريال)", budget, C.CORAL, 2, None)],
                                             "الميزانية ترفع المعدل؟", "محوران بمقياسين مختلفين", SRC_R, ymin=13, ymax=23, suffix="%", every=3, y2=(2.0, 3.1, 1, "", C.CORAL), dots=False,
                                             label="خطان على محورين مختلفين يبدوان متلازمين لأن المقياسين اختيرا لذلك"))
    comp = [s["complaints"] for s in ser]
    put(ASSETS / "m5_window_bad.svg", C.line_chart([s["label"] for s in ser[-3:]], [("", comp[-3:], C.CORAL, 1, None)], "البلاغات ترتفع!", "آخر ثلاثة أشهر", SRC_R, ymin=340, ymax=410,
                                                   legend=False, end_labels=True, w=560, h=400, label="ثلاثة أشهر فقط: البلاغات تصعد من 357 إلى 402"))
    put(ASSETS / "m5_window_ok.svg", C.line_chart(short, [("", comp, C.CORAL, 1, None)], "البلاغات: اتجاه هابط مع قاع كل صيف", "25 شهرًا، المحور من الصفر", SRC_R, ymin=0, ymax=560, every=4,
                                                  legend=False, dots=False, w=560, h=400, label="25 شهرًا: البلاغات تهبط من 514 إلى 402 مع انخفاض موسمي كل صيف"))
    rec = [s["rec_t"] for s in ser[-12:]]
    cum = [sum(rec[:i + 1]) for i in range(12)]
    ref["rec_last12"] = rec
    lab12 = [f"{s['period'][5:]}/{s['period'][2:4]}" for s in ser[-12:]]
    put(ASSETS / "m5_cum_bad.svg", C.line_chart(lab12, [("", [c / 1000 for c in cum], C.TEAL, 1, None)], "المواد المفروزة في صعود متواصل", "ألف طن، تراكمي", SRC_R, ymin=0, dec=0, legend=False, dots=False,
                                                every=2, w=560, h=400, label="خط تراكمي يصعد دائمًا مهما حدث في كل شهر"))
    put(ASSETS / "m5_cum_ok.svg", C.bar_chart(lab12, rec, "المواد المفروزة شهريًا: هبوط في الصيف", "طن في الشهر", SRC_R, ymin=0, every=2, show_values=False, w=560, h=400,
                                              hl=[8, 9, 10], label="أعمدة شهرية تُظهر هبوط أشهر الصيف الثلاثة الذي يخفيه الخط التراكمي"))
    put(ASSETS / "m5_area.svg", C.circles_chart("القيمة تضاعفت، فكم يكبر الرمز؟", "200 طن ثم 400 طن", [
        ("مضلل: القطر تضاعف، فالمساحة أربعة أضعاف", [("200", 38, C.CORAL), ("400", 76, C.CORAL)]),
        ("أمين: المساحة تضاعفت", [("200", 38, C.TEAL), ("400", 53.7, C.TEAL)])], label="دائرتان لقيمتين 200 و400: مضاعفة القطر تضخّم المساحة أربع مرات"))


def answer_key(w):
    ref = w["ref"]
    c, sv, fc, b = ref["closing"], ref["survey"], ref["forecast"], ref["dash_b_q3"]
    lines = [
        "# مفتاح الإجابة: ملفات رونق", "",
        "للمدرب. كل الأرقام من المولّد `labs/_tools/prepare_files.py` ببذرة ثابتة (1102)، ويعيد `labs/solutions/check.py` حسابها من ملفات المشارك.", "",
        "## المختبر 1.1: بطاقات القراءة", "",
        "الحل الكامل في `files/reading_cards_solution.xlsx`. الفخاخ المزروعة:", "",
        "- الرسم 1: المحور بالملايين، والعدد يشمل كل المقيمين.",
        "- الرسم 2 والرسم 3: المقام قوة العمل في الأول، والإناث في سن 15 فأكثر في الثاني؛ وكلاهما تقدير نموذجي.",
        "- الرسم 4: التعريف شركات الطيران المسجلة في البلد لا المطارات؛ وآخر سنة 2023.",
        "- الرسم 5: الناشر Our World in Data والمصدر الاتحاد الدولي للاتصالات عن طريق البنك الدولي؛ قفزة بين 2016 و2017.",
        "- الرسم 6: الوحدة نسبة تغير لا قيمة.",
        f"- اللوحة أ: الوضع الافتراضي «سكني فقط»: {n1(ref['sep26']['res_t'] / 1000)} ألف طن؛ مع التجاري {n1(ref['total_t_sep26'] / 1000)} ألف طن. الوحدة ألف طن.",
        f"- اللوحة ب: الوضع الافتراضي «المغلقة فقط»: متوسط الإغلاق {b['mean_closed']} يوم؛ مع المفتوحة {b['mean_all']} يوم. بلاطة الرضا من يونيو 2026.", "",
        "## المختبر 2.1: العنوان", "",
        f"- العنوان المقترح: «{ref['headline_draft']}»",
        f"- العدد {c['n']}، المتوسط {c['mean']} يوم، الوسيط {days_ar(c['median']).replace('يومين', 'يومان')}، {c['over30']} بلاغات فوق 30 يومًا، {c['within4']} ({c['within4_pct']}%) خلال 4 أيام أو أقل، الأطول {c['max']} يومًا.",
        f"- معدل إعادة التدوير: {ref['rate_sep25']}% في سبتمبر 2025 و{ref['rate_sep26']}% في سبتمبر 2026: {ref['rate_points']} نقطة مئوية، أي {ref['rate_pct_change']}% تغيرًا نسبيًّا.",
        f"- العنوان المصحَّح: «{ref['headline_fixed']}»", "",
        "## المختبر 3.1: عيادة الادعاءات", "",
    ]
    for i, (_, claim, _, l1, l2) in enumerate(claims(w), start=1):
        lines += [f"{i}. {claim}", f"   - {l1}", f"   - {l2}"]
    lines += ["", "المطابقة: تُقبل الملاحظة حين تسمّي المتغير المربك أو أثر الانتقاء نفسه بأي صياغة. المطلوب أربعة من خمسة.", "",
              "## الوحدة 4: التنبؤات والاستطلاعات (بلا مختبر)", "",
              f"- تنبؤ 2027: {fc['point']} ألف طن، نطاق 80% من {fc['lo']} إلى {fc['hi']}؛ السنة الأخيرة {fc['base_year_t']} ألف طن.",
              "- السيناريوهات: 22% و25% و28% بحسب محطات الفرز وبرنامج الاسترداد.",
              f"- خط الاتجاه: 6 نقاط في السنة، فيبلغ {ref['participation_2030']}% في 2030 و{ref['participation_2039']}% في 2039.",
              f"- الاستطلاع: {sv['2025']['pct']}% ± {sv['2025']['moe']} (العينة {sv['2025']['n']}) ثم {sv['2026']['pct']}% ± {sv['2026']['moe']} (العينة {sv['2026']['n']}): الفرق داخل الهامش.",
              f"- الأحياء: الصفا {sv['الصفا']['pct']}% ± {sv['الصفا']['moe']} (العينة {sv['الصفا']['n']})، النخيل {sv['النخيل']['pct']}% ± {sv['النخيل']['moe']} (العينة {sv['النخيل']['n']}).", "",
              "## المختبر 5.1: الرسوم الأربعة", ""]
    lines += [f"{i}. {t}" for i, t in enumerate(ref["chart_fixes"], start=1)]
    lines += ["", f"الرسم 4 بعد القسمة: الأعلى حي {ref['q3_top_rate'][0]} ({ref['q3_top_rate'][1]} لكل 1,000 أسرة)؛ النخيل {ref['q3_nakheel_rate']} مع أنه الأعلى عددًا ({ref['q3_top_count'][1]}).",
              "الحل في `files/misleading_charts_solution.xlsx` وصوره في `files/charts/`.", "",
              "## المختبر 6.1: البحث عن الأخطاء", "", "| # | القائل | النوع | مولَّد؟ | الحكم | ما في الجدول |", "|---|---|---|---|---|---|"]
    lines += [f"| {s['n']} | {s['who']} | {s['type']} | {s['ai']} | {s['verdict']} | {s['table']} |" for s in ref["statements"]]
    lines += ["", "الأخطاء الثلاثة المزروعة في العبارات 4 و5 و8. في التمرين يُعدّ اكتشاف اثنين منها على الأقل مستوى النجاح.", "",
              "هذه النشرة للتدريب، ومفتاحها منشور مع المقرر. البحث عن الأخطاء المحسوب في التقييم (15%) يُجرى على نشرة أخرى من النوع نفسه وبأخطاء مزروعة أخرى، تُحفظ مع أسئلة اختبار المواقف خارج هذا المستودع.", "", f"الملخص البديل (`summary_retry.txt`): {ref['retry_error']}", ""]
    put(SOL / "answer_key.md", "\n".join(lines))


def main():
    pub = json.loads((Path(__file__).parent / "public_data.json").read_text(encoding="utf-8"))
    w = W.build()
    w["ref"]["risk_example"] = {"before_per1000": 4, "after_per1000": 2, "relative_pct": -50, "absolute_points": -0.2}
    lab11(w, pub)
    lab21(w)
    lab31(w)
    lab51(w)
    lab61(w)
    deck_charts(w)
    answer_key(w)
    put(SOL / "reference.json", json.dumps(w["ref"], ensure_ascii=False, indent=1) + "\n")
    print("files written; seed", W.SEED)


if __name__ == "__main__":
    main()
