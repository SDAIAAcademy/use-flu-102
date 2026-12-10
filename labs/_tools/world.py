"""The synthetic world of Rawnaq Waste and Recycling Company: one seed, the same numbers on every run.

Everything here is invented. `build()` returns the tables every lab file is written from and `REF`, the reference
numbers that the answer key, the solution check and the slides quote.
"""
from __future__ import annotations

import math
import random
import statistics
from datetime import date, timedelta

SEED = 1102
MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
PERIODS = [(2024, m) for m in range(9, 13)] + [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 10)]

# name, households, type, commercial tonnes a month, recycling offset, complaint factor, missed per 1,000
DISTRICTS = [
    ("النخيل", 16800, "عمائر", 520, -0.005, 1.00, 2.0),
    ("الميناء", 12400, "عمائر", 610, -0.020, 1.15, 2.1),
    ("المروج", 10500, "فلل", 150, 0.010, 0.85, 1.2),
    ("الروابي", 9600, "فلل", 140, 0.020, 0.80, 1.1),
    ("الياسمين", 8900, "فلل", 120, 0.015, 0.85, 1.2),
    ("الخليج", 8800, "عمائر", 330, -0.015, 1.00, 1.9),
    ("الربوة", 7700, "فلل", 110, 0.000, 0.90, 1.3),
    ("الشاطئ", 6300, "فلل", 260, 0.055, 0.80, 1.1),
    ("السوق القديم", 5200, "عمائر", 690, -0.060, 1.90, 3.2),
    ("القلعة", 4100, "عمائر", 210, -0.030, 1.30, 2.4),
    ("البساتين", 3400, "فلل", 60, 0.030, 0.85, 1.2),
    ("الصفا", 2100, "فلل", 40, 0.020, 0.90, 1.2),
]
SEASON_TONNES = {6: 0.94, 7: 0.92, 8: 0.93, 12: 1.02, 1: 1.02}
SEASON_RATE = {6: -0.030, 7: -0.035, 8: -0.030}
SEASON_COMPLAINTS = {6: 0.92, 7: 0.86, 8: 0.86}


def plabel(y: int, m: int) -> str:
    return f"{MONTHS_AR[m - 1]} {y}"


def pkey(y: int, m: int) -> str:
    return f"{y}-{m:02d}"


def pct(a: float, b: float) -> float:
    return a / b * 100


def moe(p: float, n: int) -> float:
    """Margin of error of a share, in points, at the usual 95% level."""
    return 1.96 * math.sqrt(p * (1 - p) / n) * 100


def build() -> dict:
    rng = random.Random(SEED)
    rows = []
    for t, (y, m) in enumerate(PERIODS):
        for name, hh, kind, com, off, cf, mr in DISTRICTS:
            res = hh * 0.100 * SEASON_TONNES.get(m, 1.0) * rng.uniform(0.97, 1.03)
            comt = com * SEASON_TONNES.get(m, 1.0) * rng.uniform(0.95, 1.05)
            rate = 0.150 + 0.0029 * t + SEASON_RATE.get(m, 0.0) + off + rng.uniform(-0.004, 0.004)
            sched = hh * 9
            missed = sched * mr / 1000 * rng.uniform(0.85, 1.15)
            trend = 1.0 - 0.12 * (t - 12) / 12
            comp = hh / 1000 * 4.8 * cf * trend * SEASON_COMPLAINTS.get(m, 1.0) * rng.uniform(0.96, 1.04)
            rows.append({"period": pkey(y, m), "label": plabel(y, m), "year": y, "month": m, "district": name, "type": kind,
                         "households": hh, "res_t": round(res), "com_t": round(comt), "rec_t": round(res * rate),
                         "scheduled": sched, "missed": round(missed), "complaints": round(comp)})

    def city(period: str) -> dict:
        sel = [r for r in rows if r["period"] == period]
        out = {k: sum(r[k] for r in sel) for k in ("households", "res_t", "com_t", "rec_t", "scheduled", "missed", "complaints")}
        out["rate"] = pct(out["rec_t"], out["res_t"])
        return out

    def drow(period: str, name: str) -> dict:
        return next(r for r in rows if r["period"] == period and r["district"] == name)

    S26, A26, S25 = city("2026-09"), city("2026-08"), city("2025-09")
    series = [dict(city(pkey(y, m)), label=plabel(y, m), period=pkey(y, m)) for y, m in PERIODS]

    # ---- lab 2.1: sixty damaged-bin complaints closed in September 2026, skewed
    r2 = random.Random(SEED + 2)
    days = [r2.choice([1, 1, 1, 2, 2, 2, 2, 3, 3, 4]) for _ in range(54)] + [31, 34, 38, 42, 47, 58]
    r2.shuffle(days)
    names = [d[0] for d in DISTRICTS]
    closed = []
    for i, dd in enumerate(days, start=1):
        cl = date(2026, 9, 1) + timedelta(days=r2.randrange(0, 30))
        closed.append({"id": f"B-2609-{i:03d}", "district": r2.choice(names), "opened": cl - timedelta(days=dd),
                       "closed": cl, "days": dd})
    closed.sort(key=lambda c: c["closed"])
    for i, c in enumerate(closed, start=1):
        c["id"] = f"B-2609-{i:03d}"
    dvals = [c["days"] for c in closed]

    # ---- the deck's own skewed example: eighty new-bin requests
    r3 = random.Random(SEED + 3)
    bins_days = [r3.choice([1, 2, 2, 3, 3, 3, 4, 4, 5, 6]) for _ in range(72)] + [24, 27, 33, 36, 41, 45, 52, 60]

    # ---- district table for the quarter (July to September 2026)
    q3 = []
    r4 = random.Random(SEED + 4)
    for name, hh, kind, *_ in DISTRICTS:
        comp = sum(drow(p, name)["complaints"] for p in ("2026-07", "2026-08", "2026-09"))
        q3.append({"district": name, "type": kind, "households": hh, "bins": round(hh / 14 * r4.uniform(0.92, 1.08)),
                   "complaints": comp, "per1000": comp / hh * 1000})
    xs, ys = [d["bins"] for d in q3], [d["complaints"] for d in q3]
    corr_bins = statistics.correlation(xs, ys)
    corr_rate = statistics.correlation([d["bins"] / d["households"] * 1000 for d in q3], [d["per1000"] for d in q3])

    # ---- dashboard B: complaints by quarter, closed and open
    r5 = random.Random(SEED + 5)
    quarters = {"الربع الأول 2026": ("2026-01", "2026-02", "2026-03"), "الربع الثاني 2026": ("2026-04", "2026-05", "2026-06"),
                "الربع الثالث 2026": ("2026-07", "2026-08", "2026-09")}
    dashb = []
    for q, ps in quarters.items():
        for name, hh, *_ in DISTRICTS:
            total = sum(drow(p, name)["complaints"] for p in ps)
            open_n = max(1, round(total * r5.uniform(0.05, 0.09)))
            closed_n = total - open_n
            dashb.append({"quarter": q, "district": name, "households": hh, "closed": closed_n, "open": open_n,
                          "closed_days": round(closed_n * r5.uniform(3.0, 3.8)), "open_days": round(open_n * r5.uniform(34, 48))})
    b3 = [r for r in dashb if r["quarter"] == "الربع الثالث 2026"]
    b_closed, b_open = sum(r["closed"] for r in b3), sum(r["open"] for r in b3)
    b_cd, b_od = sum(r["closed_days"] for r in b3), sum(r["open_days"] for r in b3)

    # ---- fixed small tables
    ontime = [("الربع الرابع 2025", 94.1), ("الربع الأول 2026", 94.5), ("الربع الثاني 2026", 94.9), ("الربع الثالث 2026", 95.4)]
    trucks = [38 + min(8, t // 3) for t in range(len(PERIODS))]
    simpson = {"أ": {"فلل": (1000, 960), "عمائر": (4000, 3520)}, "ب": {"فلل": (4000, 3800), "عمائر": (1000, 850)}}
    stations = {"محطة الشمال": {"ورق وكرتون": (900, 846), "بلاستيك": (2100, 1512)},
                "محطة الجنوب": {"ورق وكرتون": (2400, 2208), "بلاستيك": (600, 414)}}
    pilot = [("الشاطئ", "مستمر", 31), ("البساتين", "مستمر", 28), ("الروابي", "مستمر", 27), ("الياسمين", "مستمر", 26),
             ("السوق القديم", "انسحب بعد 4 أشهر", 12), ("القلعة", "انسحب بعد 5 أشهر", 14), ("الميناء", "انسحب بعد 6 أشهر", 15)]
    app = {"users": (1240, 756), "non_users": (4180, 1003), "users_sorted_before": 0.70}
    survey = {"2025": (0.69, 1020), "2026": (0.71, 1050), "الصفا": (0.85, 40), "النخيل": (0.74, 260)}
    reasons = [("لا توجد حاوية فرز قريبة", 48), ("لا أعرف ما يُفرز", 37), ("لا وقت لدي", 29), ("لا أرى فائدة", 23)]
    participation = [(2023, 8), (2024, 14), (2025, 20), (2026, 26)]

    year_res = sum(s["res_t"] for s in series[-12:])
    forecast = {"base_year_t": year_res, "point": year_res * 1.03, "lo": year_res * 1.03 * 0.94, "hi": year_res * 1.03 * 1.06}
    scenarios = [("منخفض", 22, "لا محطات فرز جديدة"), ("أساسي", 25, "أربع محطات فرز جديدة في موعدها"),
                 ("مرتفع", 28, "المحطات الأربع مع برنامج استرداد العبوات")]

    by_rate = sorted(((pct(drow("2026-09", n)["rec_t"], drow("2026-09", n)["res_t"]), n) for n in names), reverse=True)
    by_rec = sorted(((drow("2026-09", n)["rec_t"], n) for n in names), reverse=True)
    by_comp_rate = sorted(((drow("2026-09", n)["complaints"] / drow("2026-09", n)["households"] * 1000, n) for n in names), reverse=True)
    by_comp = sorted(((drow("2026-09", n)["complaints"], n) for n in names), reverse=True)
    q3_rate = sorted(((d["per1000"], d["district"]) for d in q3), reverse=True)
    q3_count = sorted(((d["complaints"], d["district"]) for d in q3), reverse=True)

    def tot(c):
        return sum(v[0] for v in c.values()), sum(v[1] for v in c.values())

    ref = {
        "seed": SEED,
        "households": sum(d[1] for d in DISTRICTS),
        "sep26": S26, "aug26": A26, "sep25": S25,
        "rate_sep26": round(S26["rate"], 1), "rate_sep25": round(S25["rate"], 1),
        "rate_points": round(S26["rate"] - S25["rate"], 1),
        "rate_pct_change": round((S26["rate"] - S25["rate"]) / S25["rate"] * 100, 1),
        "complaints_vs_aug_pct": round((S26["complaints"] - A26["complaints"]) / A26["complaints"] * 100, 1),
        "complaints_vs_sep25_pct": round((S26["complaints"] - S25["complaints"]) / S25["complaints"] * 100, 1),
        "complaints_per1000_sep26": round(S26["complaints"] / S26["households"] * 1000, 1),
        "missed_per1000_sep26": round(S26["missed"] / S26["scheduled"] * 1000, 2),
        "missed_per1000_sep25": round(S25["missed"] / S25["scheduled"] * 1000, 2),
        "total_t_sep26": S26["res_t"] + S26["com_t"],
        "top_rate": [by_rate[0][1], round(by_rate[0][0], 1)], "top_rec_tonnes": [by_rec[0][1], by_rec[0][0]],
        "nakheel_rate": round(next(v for v, n in by_rate if n == "النخيل"), 1),
        "top_complaint_rate": [by_comp_rate[0][1], round(by_comp_rate[0][0], 1)], "top_complaints": [by_comp[0][1], by_comp[0][0]],
        "q3_top_rate": [q3_rate[0][1], round(q3_rate[0][0], 1)], "q3_top_count": [q3_count[0][1], q3_count[0][0]],
        "q3_nakheel_rate": round(next(v for v, n in q3_rate if n == "النخيل"), 1),
        "closing": {"n": len(dvals), "mean": round(statistics.mean(dvals), 1), "median": statistics.median(dvals),
                    "over30": sum(1 for v in dvals if v > 30), "within4": sum(1 for v in dvals if v <= 4),
                    "within4_pct": round(sum(1 for v in dvals if v <= 4) / len(dvals) * 100), "max": max(dvals),
                    "mean_without_long": round(statistics.mean([v for v in dvals if v <= 30]), 1)},
        "bins_requests": {"n": len(bins_days), "mean": round(statistics.mean(bins_days), 1), "median": statistics.median(bins_days),
                          "over20": sum(1 for v in bins_days if v > 20)},
        "corr_bins_complaints": round(corr_bins, 2), "corr_rates": round(corr_rate, 2),
        "dash_b_q3": {"closed": b_closed, "open": b_open, "mean_closed": round(b_cd / b_closed, 1),
                      "mean_all": round((b_cd + b_od) / (b_closed + b_open), 1),
                      "per1000": round((b_closed + b_open) / sum(d[1] for d in DISTRICTS) * 1000, 1),
                      "per1000_closed": round(b_closed / sum(d[1] for d in DISTRICTS) * 1000, 1)},
        "simpson": {k: {"فلل": round(pct(v["فلل"][1], v["فلل"][0]), 1), "عمائر": round(pct(v["عمائر"][1], v["عمائر"][0]), 1),
                        "الكل": round(pct(tot(v)[1], tot(v)[0]), 1)} for k, v in simpson.items()},
        "stations": {k: {m: round(pct(x[1], x[0]), 1) for m, x in v.items()} | {"الكل": round(pct(tot(v)[1], tot(v)[0]), 1)}
                     for k, v in stations.items()},
        "app": {"users_pct": round(pct(app["users"][1], app["users"][0])), "non_users_pct": round(pct(app["non_users"][1], app["non_users"][0]))},
        "survey": {k: {"pct": round(p * 100), "n": n, "moe": round(moe(p, n), 1)} for k, (p, n) in survey.items()},
        "reasons_sum": sum(v for _, v in reasons),
        "forecast": {k: round(v / 1000, 1) for k, v in forecast.items()},
        "participation_slope": 6, "participation_2030": 26 + 6 * 4, "participation_2039": 26 + 6 * 13,
        "trucks_first_last": [trucks[0], trucks[-1]],
        "risk": {"before": round(S25["missed"] / S25["scheduled"] * 1000, 2), "after": round(S26["missed"] / S26["scheduled"] * 1000, 2)},
    }
    ref["risk"]["relative_pct"] = round((ref["risk"]["after"] - ref["risk"]["before"]) / ref["risk"]["before"] * 100, 1)
    ref["risk"]["absolute_per1000"] = round(ref["risk"]["after"] - ref["risk"]["before"], 2)
    return {"rows": rows, "series": series, "closed": closed, "bins_days": bins_days, "q3": q3, "dashb": dashb,
            "ontime": ontime, "trucks": trucks, "simpson": simpson, "stations": stations, "pilot": pilot, "app": app,
            "survey": survey, "reasons": reasons, "participation": participation, "forecast": forecast,
            "scenarios": scenarios, "ref": ref, "city": city, "drow": drow}


if __name__ == "__main__":
    import json
    print(json.dumps(build()["ref"], ensure_ascii=False, indent=1))
