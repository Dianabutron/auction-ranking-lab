"""
Small SVG chart writer (no dependencies).

Colors are CSS variables with hex fallbacks: on their own the files use the fallbacks;
inlined in the portfolio site they follow its light and dark themes.
"""

from html import escape

C = {
    "orange": "var(--chart-1, #e8590c)",
    "blue": "var(--chart-2, #2f74c8)",
    "text": "var(--chart-text, #6e6058)",
    "strong": "var(--chart-text-strong, #1c130e)",
    "grid": "var(--chart-grid, #ecdfd3)",
    "surface": "var(--chart-surface, #ffffff)",
}

W, H = 640, 340
M = {"top": 56, "right": 16, "bottom": 44, "left": 56}
PW = W - M["left"] - M["right"]
PH = H - M["top"] - M["bottom"]
FONT = 'font-family="inherit" font-size="12"'


def _svg(label: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">\n'
        f"{body}\n</svg>\n"
    )


def _text(x, y, s, anchor="start", strong=False, color=None):
    fill = color or (C["strong"] if strong else C["text"])
    weight = ' font-weight="600"' if strong else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{weight} style="fill:{fill}" {FONT}>{escape(s)}</text>'


def _legend(items):
    x, out = M["left"], ""
    for label, color in items:
        out += f'<rect x="{x}" y="{M["top"] - 30}" width="12" height="12" rx="3" style="fill:{color}" />'
        out += _text(x + 18, M["top"] - 20, label)
        x += 18 + len(label) * 7 + 20
    return out


def _y_axis(lo, hi, step, fmt):
    out, v = "", lo
    while v <= hi + 1e-9:
        y = M["top"] + PH - (v - lo) / (hi - lo) * PH
        width = 1.5 if abs(v) < 1e-9 and lo < 0 else 1
        out += f'<line x1="{M["left"]}" x2="{W - M["right"]}" y1="{y:.1f}" y2="{y:.1f}" style="stroke:{C["grid"]}" stroke-width="{width}" />'
        out += _text(M["left"] - 8, y + 4, fmt(v), anchor="end")
        v += step
    return out


def bars_vs_baseline(label, categories, series, lo, hi, step):
    """Grouped bars of % change against a baseline; bars grow up or down from zero."""
    def y_of(v):
        return M["top"] + PH - (v - lo) / (hi - lo) * PH

    band = PW / len(categories)
    bw = min(56, band * 0.7 / len(series))
    gap = 2
    group_w = bw * len(series) + gap * (len(series) - 1)
    body = _y_axis(lo, hi, step, lambda v: f"{v:+.0f}%" if v else "0")
    body += _legend([(s["name"], s["color"]) for s in series])
    zero = y_of(0)
    for ci, cat in enumerate(categories):
        gx = M["left"] + band * ci + (band - group_w) / 2
        for si, s in enumerate(series):
            v = s["values"][ci]
            x = gx + si * (bw + gap)
            top, bottom = (y_of(v), zero) if v >= 0 else (zero, y_of(v))
            h = max(bottom - top, 1)
            r = min(4, bw / 2, h)
            if v >= 0:
                d = f"M{x:.1f},{bottom:.1f} V{top + r:.1f} Q{x:.1f},{top:.1f} {x + r:.1f},{top:.1f} H{x + bw - r:.1f} Q{x + bw:.1f},{top:.1f} {x + bw:.1f},{top + r:.1f} V{bottom:.1f} Z"
            else:
                d = f"M{x:.1f},{top:.1f} V{bottom - r:.1f} Q{x:.1f},{bottom:.1f} {x + r:.1f},{bottom:.1f} H{x + bw - r:.1f} Q{x + bw:.1f},{bottom:.1f} {x + bw:.1f},{bottom - r:.1f} V{top:.1f} Z"
            tip = escape("%s · %s: %+.1f%%" % (cat, s["name"], v))
            body += f'<path d="{d}" style="fill:{s["color"]}"><title>{tip}</title></path>'
            ly = top - 8 if v >= 0 else bottom + 16
            body += _text(x + bw / 2, ly, f"{v:+.0f}%", anchor="middle", strong=True)
        body += _text(M["left"] + band * ci + band / 2, M["top"] + PH + 24, cat, anchor="middle")
    return _svg(label, body)


def lines(label, x_values, x_label, series, lo, hi, step, y_fmt, x_fmt, baseline=None):
    """Line chart; each series has a name, color and one value per x."""
    x0, x1 = x_values[0], x_values[-1]

    def px(x):
        return M["left"] + 12 + (x - x0) / (x1 - x0) * (PW - 24)

    def py(v):
        return M["top"] + PH - (v - lo) / (hi - lo) * PH

    body = _y_axis(lo, hi, step, y_fmt)
    body += _legend([(s["name"], s["color"]) for s in series])
    if baseline is not None:
        y = py(baseline)
        body += f'<line x1="{M["left"]}" x2="{W - M["right"]}" y1="{y:.1f}" y2="{y:.1f}" style="stroke:{C["text"]}" stroke-width="1" stroke-dasharray="4 4" />'
    for x in x_values:
        body += _text(px(x), M["top"] + PH + 20, x_fmt(x), anchor="middle")
    body += _text(W - M["right"], M["top"] + PH + 38, x_label, anchor="end")
    for s in series:
        pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(x_values, s["values"]))
        body += f'<polyline points="{pts}" fill="none" style="stroke:{s["color"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" />'
        for x, v in zip(x_values, s["values"]):
            tip = escape("%s at %s: %s" % (s["name"], x_fmt(x), y_fmt(v)))
            body += (
                f'<circle cx="{px(x):.1f}" cy="{py(v):.1f}" r="4" style="fill:{C["surface"]};stroke:{s["color"]}" stroke-width="2">'
                f"<title>{tip}</title></circle>"
            )
        lx, lv = x_values[-1], s["values"][-1]
        body += _text(px(lx) - 6, py(lv) - 10, y_fmt(lv), anchor="end", strong=True)
    return _svg(label, body)
