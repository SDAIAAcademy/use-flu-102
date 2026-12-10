"""Small SVG chart helpers for the Rawnaq file pack: standard library only, the same bytes on every run.

Arabic text is shaped by the browser that shows the file, so nothing is reshaped here. Time runs left to right on
every chart; titles and notes are right-aligned.
"""
from __future__ import annotations

import math
from html import escape

FONT = "'Noto Sans Arabic','Segoe UI',Tahoma,Arial,sans-serif"
NAVY, TEAL, CORAL, GREY, AMBER, PURPLE, LINE = "#14213d", "#0f8f7f", "#d9482b", "#7c8798", "#b7791f", "#6b4fa0", "#d7dce4"


def num(v: float, dec: int = 0) -> str:
    s = f"{v:,.{dec}f}"
    return s


class Svg:
    def __init__(self, w: int = 760, h: int = 440, label: str = ""):
        self.w, self.h, self.label, self.p = w, h, label, []

    def add(self, s: str) -> None:
        self.p.append(s)

    def text(self, x, y, s, size=15, anchor="middle", weight="400", fill=NAVY, rtl=True, rotate=None) -> None:
        d = ' direction="rtl"' if rtl else ' direction="ltr"'
        r = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}"{d}{r}>{escape(str(s))}</text>')

    def line(self, x1, y1, x2, y2, stroke=LINE, width=1.0, dash=None) -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, fill, opacity=1.0, rx=2) -> None:
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" fill="{fill}" '
                 f'fill-opacity="{opacity}" rx="{rx}"/>')

    def circle(self, x, y, r, fill, opacity=1.0, stroke="none") -> None:
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}"/>')

    def poly(self, pts, stroke, width=2.5, fill="none", opacity=1.0, dash=None) -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        tag = "polygon" if fill != "none" else "polyline"
        self.add(f'<{tag} points="{s}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{width}" '
                 f'stroke-linejoin="round" stroke-linecap="round"{d}/>')

    def out(self) -> str:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="{FONT}" role="img" aria-label="{escape(self.label, quote=True)}">\n'
                f'<title>{escape(self.label)}</title>\n<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n')
        return head + "\n".join(self.p) + "\n</svg>\n"


def ticks(lo: float, hi: float, n: int = 5) -> list[float]:
    span = hi - lo
    if span <= 0:
        return [lo]
    mag = 10 ** math.floor(math.log10(span / n))
    step = mag
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if span / step <= n + 0.5:
            break
    out, v = [], math.ceil(lo / step - 1e-9) * step
    while v <= hi + 1e-9:
        out.append(round(v, 6))
        v += step
    return out


class Frame:
    """Plot area with a title block above and a source line below."""

    def __init__(self, title, sub="", src="", w=760, h=440, label="", left=64, right=24, top=None, bottom=None,
                 ymin=0.0, ymax=1.0, dec=0, suffix="", grid=True, yticks=None, y2=None):
        self.s = Svg(w, h, label or title)
        s = self.s
        top = top if top is not None else (78 if sub else 56)
        bottom = bottom if bottom is not None else (74 if src else 50)
        if y2:
            right = 64
        self.x0, self.x1, self.y0, self.y1 = left, w - right, h - bottom, top
        self.ymin, self.ymax = ymin, ymax
        s.text(w - 20, 30, title, size=20, anchor="start", weight="700")
        if sub:
            s.text(w - 20, 54, sub, size=14, anchor="start", fill=GREY)
        if src:
            s.text(w - 20, h - 14, src, size=12, anchor="start", fill=GREY)
        for t in (yticks if yticks is not None else ticks(ymin, ymax)):
            y = self.y(t)
            if grid:
                s.line(self.x0, y, self.x1, y)
            s.text(self.x0 - 8, y + 5, num(t, dec) + suffix, size=13, anchor="end", fill=GREY, rtl=False)
        s.line(self.x0, self.y0, self.x1, self.y0, stroke=GREY, width=1.2)
        if y2:
            lo, hi, dec2, suf2, col = y2
            self.y2lo, self.y2hi = lo, hi
            for t in ticks(lo, hi):
                s.text(self.x1 + 8, self.yy2(t) + 5, num(t, dec2) + suf2, size=13, anchor="start", fill=col, rtl=False)

    def y(self, v):
        return self.y0 - (v - self.ymin) / (self.ymax - self.ymin) * (self.y0 - self.y1)

    def yy2(self, v):
        return self.y0 - (v - self.y2lo) / (self.y2hi - self.y2lo) * (self.y0 - self.y1)

    def xs(self, n, pad=0.5):
        step = (self.x1 - self.x0) / (n - 1 + 2 * pad)
        return [self.x0 + step * (pad + i) for i in range(n)]

    def xlabels(self, xs, labels, every=1, size=13, rotate=None):
        for i, (x, lab) in enumerate(zip(xs, labels)):
            if i % every == 0:
                if rotate:
                    self.s.text(x, self.y0 + 16, lab, size=size, anchor="start", fill=NAVY, rotate=rotate)
                else:
                    self.s.text(x, self.y0 + 20, lab, size=size, fill=NAVY, rtl=not str(lab).replace(" ", "").isascii())


def bar_chart(cats, vals, title, sub="", src="", ymin=0.0, ymax=None, dec=0, suffix="", color=TEAL, hl=None,
              hl_color=CORAL, value_dec=None, w=760, h=440, every=1, label="", show_values=True, rotate=None,
              label_size=13, broken_axis_note=""):
    ymax = ymax if ymax is not None else max(vals) * 1.15
    lo = min(ymin, min(vals) * 1.15) if min(vals) < 0 else ymin
    f = Frame(title, sub, src, w, h, label, ymin=lo, ymax=ymax, dec=dec, suffix=suffix,
              bottom=(110 if rotate else None))
    xs = f.xs(len(cats))
    bw = (xs[1] - xs[0]) * 0.62 if len(xs) > 1 else 80
    base = f.y(max(lo, 0.0) if lo < 0 else lo)
    if lo < 0:
        f.s.line(f.x0, f.y(0), f.x1, f.y(0), stroke=NAVY, width=1.2)
        base = f.y(0)
    vd = dec if value_dec is None else value_dec
    for i, (x, v) in enumerate(zip(xs, vals)):
        c = hl_color if hl is not None and i in hl else color
        y = f.y(v)
        f.s.rect(x - bw / 2, min(y, base), bw, abs(base - y), c)
        if show_values:
            f.s.text(x, (y - 7) if v >= 0 else (y + 18), num(v, vd) + suffix, size=13, weight="700", rtl=False)
    f.xlabels(xs, cats, every=every, size=label_size, rotate=rotate)
    if broken_axis_note:
        f.s.text(f.x0 + 6, f.y0 - 8, broken_axis_note, size=12, anchor="end", fill=CORAL)
    return f.s.out()


def line_chart(labels, series, title, sub="", src="", ymin=0.0, ymax=None, dec=0, suffix="", w=760, h=440, every=1,
               label="", y2=None, band=None, vmarks=None, legend=True, dots=True, end_labels=False, rotate=None):
    """series: list of (name, values or None gaps, color, axis 1|2, dash). band: (lo values, hi values, color)."""
    allv = [v for _, vals, _, ax, _ in series if ax == 1 for v in vals if v is not None]
    if band:
        allv += [v for v in band[0] + band[1] if v is not None]
    ymax = ymax if ymax is not None else max(allv) * 1.1
    f = Frame(title, sub, src, w, h, label, ymin=ymin, ymax=ymax, dec=dec, suffix=suffix, y2=y2,
              bottom=(110 if rotate else None))
    xs = f.xs(len(labels), pad=0.3)
    if band:
        lo, hi, col = band
        pts = [(x, f.y(v)) for x, v in zip(xs, hi) if v is not None] + \
              [(x, f.y(v)) for x, v in reversed(list(zip(xs, lo))) if v is not None]
        f.s.poly(pts, stroke="none", width=0, fill=col, opacity=0.22)
    for name, vals, col, ax, dash in series:
        fy = f.y if ax == 1 else f.yy2
        pts = [(x, fy(v)) for x, v in zip(xs, vals) if v is not None]
        f.s.poly(pts, stroke=col, dash=dash)
        if dots:
            for x, y in pts:
                f.s.circle(x, y, 3.2, col)
        if end_labels and pts:
            last = [v for v in vals if v is not None][-1]
            f.s.text(pts[-1][0] - 6, pts[-1][1] - 10, num(last, dec if ax == 1 else y2[2]) + (suffix if ax == 1 else y2[3]),
                     size=13, weight="700", fill=col, rtl=False)
    for i, text, col in (vmarks or []):
        f.s.line(xs[i], f.y1, xs[i], f.y0, stroke=col, width=1.2, dash="5 4")
        f.s.text(xs[i] - 6, f.y1 + 14, text, size=12, anchor="start", fill=col)
    f.xlabels(xs, labels, every=every, rotate=rotate)
    if legend and len(series) > 1:
        x = f.x0 + 10
        for name, _, col, _, dash in series:
            f.s.line(x, f.y1 - 10, x + 26, f.y1 - 10, stroke=col, width=3, dash=dash)
            f.s.text(x + 32, f.y1 - 5, name, size=13, anchor="end", fill=col)
            x += 46 + 9 * len(name)
    return f.s.out()


def histogram(values, title, sub="", src="", marks=None, w=760, h=440, label="", max_x=None, xlabel=""):
    """One bar per whole value from 1 to max_x. marks: list of (value, text, color)."""
    max_x = max_x or max(values)
    counts = [sum(1 for v in values if v == k) for k in range(1, max_x + 1)]
    f = Frame(title, sub, src, w, h, label, ymin=0, ymax=max(counts) * 1.2, bottom=86)
    step = (f.x1 - f.x0) / max_x
    for k, c in enumerate(counts, start=1):
        if c:
            f.s.rect(f.x0 + step * (k - 1) + 1, f.y(c), step - 2, f.y0 - f.y(c), TEAL)
    for k in range(5, max_x + 1, 5):
        f.s.text(f.x0 + step * (k - 0.5), f.y0 + 20, str(k), size=13, rtl=False)
    f.s.text((f.x0 + f.x1) / 2, f.y0 + 42, xlabel, size=13, fill=GREY)
    for i, (v, text, col) in enumerate(marks or []):
        x = f.x0 + step * (v - 0.5)
        f.s.line(x, f.y1 + 4, x, f.y0, stroke=col, width=2, dash="6 4")
        f.s.text(f.x1 - 12, f.y1 + 22 + 24 * i, text, size=15, anchor="start", weight="700", fill=col)
    return f.s.out()


def error_chart(cats, vals, errs, title, sub="", src="", ymin=0.0, ymax=100.0, suffix="%", w=760, h=440, label="",
                notes=None):
    f = Frame(title, sub, src, w, h, label, ymin=ymin, ymax=ymax, suffix=suffix)
    xs = f.xs(len(cats), pad=1.0)
    for i, (x, v, e) in enumerate(zip(xs, vals, errs)):
        f.s.line(x, f.y(v - e), x, f.y(v + e), stroke=NAVY, width=3)
        f.s.line(x - 12, f.y(v - e), x + 12, f.y(v - e), stroke=NAVY, width=3)
        f.s.line(x - 12, f.y(v + e), x + 12, f.y(v + e), stroke=NAVY, width=3)
        f.s.circle(x, f.y(v), 8, CORAL)
        f.s.text(x + 18, f.y(v) + 5, f"{num(v)}{suffix}", size=16, anchor="end", weight="700", fill=CORAL)
        f.s.text(x + 18, f.y(v + e) + 5, f"{num(v + e)}{suffix}", size=12, anchor="end", fill=GREY)
        f.s.text(x + 18, f.y(v - e) + 5, f"{num(v - e)}{suffix}", size=12, anchor="end", fill=GREY)
        if notes:
            f.s.text(x, f.y0 + 40, notes[i], size=12, fill=GREY)
    f.xlabels(xs, cats, size=14)
    return f.s.out()


def scatter_chart(xsv, ysv, title, sub="", src="", xlabel="", ylabel="", w=760, h=440, label="", names=None):
    f = Frame(title, sub, src, w, h, label, ymin=0, ymax=max(ysv) * 1.15, bottom=96)
    xmax = max(xsv) * 1.1
    for t in ticks(0, xmax):
        x = f.x0 + t / xmax * (f.x1 - f.x0)
        f.s.text(x, f.y0 + 20, num(t), size=13, fill=GREY, rtl=False)
    for i, (a, b) in enumerate(zip(xsv, ysv)):
        x = f.x0 + a / xmax * (f.x1 - f.x0)
        f.s.circle(x, f.y(b), 7, TEAL, opacity=0.85)
        if names:
            f.s.text(x - 10, f.y(b) + 4, names[i], size=11, anchor="start", fill=GREY)
    f.s.text((f.x0 + f.x1) / 2, f.y0 + 44, xlabel, size=13, fill=GREY)
    f.s.text(f.x0 + 4, f.y1 - 8, ylabel, size=13, anchor="end", fill=GREY)
    return f.s.out()


def circles_chart(title, sub, items, w=760, h=440, label=""):
    """items: list of (caption, [(name, radius, color)])."""
    s = Svg(w, h, label or title)
    s.text(w - 20, 30, title, size=20, anchor="start", weight="700")
    s.text(w - 20, 54, sub, size=14, anchor="start", fill=GREY)
    colw = w / len(items)
    for k, (cap, circs) in enumerate(items):
        cx = w - colw * (k + 0.5)
        x = cx + 90
        for name, r, col in circs:
            s.circle(x, 250, r, col, opacity=0.85)
            s.text(x, 250 + r + 22, name, size=13)
            x -= 190
        s.text(cx, h - 24, cap, size=14, weight="700", fill=NAVY)
    return s.out()
