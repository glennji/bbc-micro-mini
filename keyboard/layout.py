#!/usr/bin/env python3
"""BBC Micro Mini keyboard: true-size layout drawings (R6 / GLE-217). No Python packages needed.

    python3 layout.py          # rsvg-convert on PATH for the PNGs

Outputs (in out/):
  keyboard-actual-size.svg  1:3.5 key field, keycaps and legends, in real millimetres. Print it at 100 %
                            ("actual size", no fit-to-page) and lay switches or a ruler on it.
  switch-fit.svg / .png     the same field with each shortlisted switch's body and pads under every key,
                            and the worst-case copper gap between neighbours
  keyboard.png              preview of keyboard-actual-size.svg

Layout data is R5 (GLE-216 `keyboard-layout`): x in key units from ESCAPE's left edge, row 0 = red
function keys at the rear, row 5 = space bar at the front.
"""
import math, os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

SCALE = 3.5                 # mech/params.scad SCALE
U = 19.05 / SCALE           # 5.443 mm key pitch
CAP_GAP = 0.5               # [choice] gap between keycap bases (two 0.25 mm print clearances)
CAP_TOP_INSET = 0.55        # [estimate] Beeb caps taper: top face this much smaller than the base, each side
COPPER_MIN = 0.3            # R6 acceptance: copper-to-copper clearance between neighbouring switches

COL = {"brown": ("#3b2a22", "#f2efe6"), "red": ("#b3261e", "#f2efe6"), "khaki": ("#8a8458", "#f2efe6")}

# (legend, width in u, colour). Each row starts at the x given in ROWS.
F_ROW = [(f"f{i}", 1, "red") for i in range(10)] + [("BREAK", 1, "brown")]
NUM_ROW = ([("ESC", 1, "brown")] + [(c, 1, "brown") for c in "1234567890"]
           + [("=", 1, "brown"), ("^", 1, "brown"), ("\\", 1, "brown"), ("←", 1, "khaki"), ("→", 1, "khaki")])
TOP_ROW = ([("TAB", 1.5, "brown")] + [(c, 1, "brown") for c in "QWERTYUIOP"]
           + [("@", 1, "brown"), ("[", 1, "brown"), ("£", 1, "brown"), ("↑", 1, "khaki"), ("↓", 1, "khaki")])
HOME_ROW = ([("CAPS", 1, "brown"), ("CTRL", 1, "brown")] + [(c, 1, "brown") for c in "ASDFGHJKL"]
            + [(";", 1, "brown"), (":", 1, "brown"), ("]", 1, "brown"), ("RETURN", 2, "brown")])
BOT_ROW = ([("SHIFT LOCK", 1, "brown"), ("SHIFT", 1.5, "brown")] + [(c, 1, "brown") for c in "ZXCVBNM"]
           + [(",", 1, "brown"), (".", 1, "brown"), ("/", 1, "brown"), ("SHIFT", 1.5, "brown"),
              ("DELETE", 1, "brown"), ("COPY", 1, "khaki")])
SPACE_ROW = [("", 8, "brown")]
ROWS = [(2.25, F_ROW), (0, NUM_ROW), (0, TOP_ROW), (-0.25, HOME_ROW), (-0.25, BOT_ROW), (3.25, SPACE_ROW)]

# Shortlisted switches (GLE-217 `switch-shortlist`). body = (x, y) mm, long axis along the row.
# pads = list of (cx, cy, w, h) mm relative to the switch centre, from each datasheet's land pattern.
SWITCHES = {}


def four_pads(ext_x, ext_y, in_x, in_y):
    """4 corner pads from the land pattern's outer and inner extents (datasheet style)."""
    w, h = (ext_x - in_x) / 2, (ext_y - in_y) / 2
    cx, cy = (ext_x + in_x) / 4, (ext_y + in_y) / 4
    return [(sx * cx, sy * cy, w, h) for sx in (-1, 1) for sy in (-1, 1)]


def two_pads(ext_x, ext_y, in_x):
    w = (ext_x - in_x) / 2
    return [(sx * (ext_x + in_x) / 4, 0, w, ext_y) for sx in (-1, 1)]


def rotated(sw):
    return dict(sw, body=sw["body"][::-1], pads=[(cy, cx, h, w) for cx, cy, w, h in sw["pads"]])


PTS810 = dict(body=(4.2, 3.2), round=1.6, pads=four_pads(5.2, 2.8, 3.1, 1.5))      # also Alps SKRP
KMR2 = dict(body=(4.2, 2.8), round=1.4, pads=four_pads(5.0, 2.6, 3.0, 1.0))        # [inner extents estimated]
EVPAA = dict(body=(3.5, 2.9), round=1.4, pads=four_pads(4.5, 2.5, 2.2, 1.7))       # [inner Y estimated: 0.4 pads]
TS1088 = dict(body=(3.9, 3.0), round=1.2, pads=two_pads(5.5, 2.0, 3.4))
TS1088_TRIM = dict(TS1088, pads=two_pads(5.0, 2.0, 3.4))
SWITCHES = {
    "C&K PTS810 / Alps SKRP (land 5.2 x 2.8)": PTS810,
    "PTS810 rotated 90°": rotated(PTS810),
    "C&K KMR2 NG (land 5.0 x 2.6)": KMR2,
    "Panasonic EVP-AA (land 4.5 x 2.5)": EVPAA,
    "XUNPU TS-1088 (datasheet land 5.5 x 2.0)": TS1088,
    "TS-1088, land trimmed to 5.0 x 2.0": TS1088_TRIM,
}


def keys():
    """Yield (legend, colour, x0, y0, w) in mm. x0 from the key field's left edge (CAPS LOCK), y0 from the rear."""
    for r, (start, row) in enumerate(ROWS):
        x = start + 0.25
        for legend, w, colour in row:
            yield legend, colour, x * U, r * U, w * U
            x += w


def switch_points(x0, y0, w):
    """Where the switches go under one key. 1-2 u: one, centred. Space bar: one centred + two guide posts."""
    cy = y0 + U / 2
    if w > 2.5 * U:
        return [(x0 + w / 2, cy)], [(x0 + w / 2 - 3 * U, cy), (x0 + w / 2 + 3 * U, cy)]
    return [(x0 + w / 2, cy)], []


FIELD_W = 16.75 * U
FIELD_D = 6 * U
M = 4.0  # drawing margin, mm


def svg_open(w, h, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" '
            f'viewBox="0 0 {w:.3f} {h:.3f}" font-family="DejaVu Sans, sans-serif">',
            f'<title>{title}</title>', f'<rect width="{w:.3f}" height="{h:.3f}" fill="white"/>']


def legend_size(legend, w):
    if len(legend) <= 1:
        return 1.5
    longest = max(len(p) for p in legend.split())
    return min(0.85, 0.95 * (w - 2 * CAP_TOP_INSET - 0.4) / (0.6 * longest))


def draw_cap(s, ox, oy, legend, colour, x0, y0, w):
    body, ink = COL[colour]
    bx, by, bw, bh = ox + x0 + CAP_GAP / 2, oy + y0 + CAP_GAP / 2, w - CAP_GAP, U - CAP_GAP
    t = CAP_TOP_INSET
    s.append(f'<rect x="{bx:.3f}" y="{by:.3f}" width="{bw:.3f}" height="{bh:.3f}" rx="0.35" fill="{body}"/>')
    s.append(f'<rect x="{bx + t:.3f}" y="{by + t * 0.6:.3f}" width="{bw - 2 * t:.3f}" height="{bh - 1.6 * t:.3f}" '
             f'rx="0.3" fill="white" fill-opacity="0.10"/>')
    if legend:
        fs = legend_size(legend, w)
        lines = legend.split() if len(legend) > 6 else [legend]
        cx, cy = bx + bw / 2, by + bh / 2 - (len(lines) - 1) * fs * 0.55
        for i, line in enumerate(lines):
            s.append(f'<text x="{cx:.3f}" y="{cy + i * fs * 1.1 + fs * 0.35:.3f}" font-size="{fs:.2f}" '
                     f'fill="{ink}" text-anchor="middle">{line.replace("&", "&amp;").replace("<", "&lt;")}</text>')


def scale_bar(s, x, y):
    s.append(f'<path d="M{x},{y} h10 M{x},{y - 0.6} v1.2 M{x + 10},{y - 0.6} v1.2 M{x + 5},{y - 0.4} v0.8" '
             f'stroke="black" stroke-width="0.15" fill="none"/>')
    s.append(f'<text x="{x + 11}" y="{y + 0.6}" font-size="1.6">10 mm: check this with a ruler after printing</text>')


def keyboard_svg():
    w, h = FIELD_W + 2 * M, FIELD_D + 2 * M + 10
    s = svg_open(w, h, "BBC Micro Mini keyboard, 1:3.5, actual size")
    # function-key strip (perspex on the original) behind the f-row: a cream band with the card slot
    s.append(f'<text x="{M}" y="{M - 1.2}" font-size="1.8">BBC Micro Mini keyboard, 1:3.5 '
             f'(pitch {U:.3f} mm, field {FIELD_W:.1f} × {FIELD_D:.1f} mm). Print at 100 %.</text>')
    s.append(f'<rect x="{M - 1}" y="{M - 0.5}" width="{FIELD_W + 2}" height="{FIELD_D + 1.5}" rx="0.6" '
             f'fill="#e9e1c9" stroke="#b9ad8c" stroke-width="0.15"/>')
    for k in keys():
        draw_cap(s, M, M, *k)
    scale_bar(s, M, M + FIELD_D + 5)
    s.append(f'<text x="{M}" y="{M + FIELD_D + 8.5}" font-size="1.5">Key caps {U - CAP_GAP:.2f} mm across '
             f'with a {CAP_GAP} mm gap. Legends on the real caps are ~1 mm tall at this scale (waterslide decals).</text>')
    s.append("</svg>")
    return "\n".join(s)


def gap_between(a, b):
    """Edge-to-edge gap between two axis-aligned rects (x0, y0, x1, y1); negative = overlap."""
    dx = max(b[0] - a[2], a[0] - b[2])
    dy = max(b[1] - a[3], a[1] - b[3])
    if dx > 0 and dy > 0:
        return math.hypot(dx, dy)
    return max(dx, dy)


def fit_panel(s, ox, oy, name, sw):
    """One switch candidate under every key. Returns the worst pad-to-pad gap between neighbouring switches."""
    s.append(f'<rect x="{ox}" y="{oy}" width="{FIELD_W}" height="{FIELD_D}" fill="#f7f5ef" stroke="#999" stroke-width="0.1"/>')
    pads = []
    for legend, colour, x0, y0, w in keys():
        s.append(f'<rect x="{ox + x0 + CAP_GAP / 2:.3f}" y="{oy + y0 + CAP_GAP / 2:.3f}" width="{w - CAP_GAP:.3f}" '
                 f'height="{U - CAP_GAP:.3f}" rx="0.35" fill="none" stroke="#c9bfa5" stroke-width="0.12"/>')
        sws, posts = switch_points(x0, y0, w)
        for px, py in posts:
            s.append(f'<circle cx="{ox + px:.3f}" cy="{oy + py:.3f}" r="0.6" fill="none" stroke="#2a52be" '
                     f'stroke-width="0.15" stroke-dasharray="0.3 0.2"/>')
        for px, py in sws:
            bx, by = sw["body"]
            s.append(f'<rect x="{ox + px - bx / 2:.3f}" y="{oy + py - by / 2:.3f}" width="{bx}" height="{by}" '
                     f'fill="#cfcfcf" stroke="#555" stroke-width="0.08"/>')
            if sw.get("round"):
                s.append(f'<circle cx="{ox + px:.3f}" cy="{oy + py:.3f}" r="{sw["round"] / 2}" fill="#888"/>')
            mine = []
            for cx, cy, pw, ph in sw["pads"]:
                r = (px + cx - pw / 2, py + cy - ph / 2, px + cx + pw / 2, py + cy + ph / 2)
                mine.append(r)
                s.append(f'<rect x="{ox + r[0]:.3f}" y="{oy + r[1]:.3f}" width="{pw}" height="{ph}" '
                         f'fill="#d08a2c" fill-opacity="0.85"/>')
            pads.append(mine)
    worst = min(gap_between(a, b) for i, pa in enumerate(pads) for pb in pads[i + 1:] for a in pa for b in pb)
    ok = worst >= COPPER_MIN
    s.append(f'<text x="{ox}" y="{oy - 1}" font-size="1.9" font-weight="bold">{name.replace("&", "&amp;")}</text>')
    s.append(f'<text x="{ox + FIELD_W}" y="{oy - 1}" font-size="1.7" text-anchor="end" '
             f'fill="{"#1b7d2f" if ok else "#b3261e"}">worst pad-to-pad gap {worst:.2f} mm '
             f'({"PASS" if ok else "FAIL"} ≥ {COPPER_MIN})</text>')
    return worst


def switch_fit_svg():
    gap = 8
    w = FIELD_W + 2 * M
    h = len(SWITCHES) * (FIELD_D + gap) + 2 * M + 4
    s = svg_open(w, h, "Switch footprints under the 1:3.5 key field")
    results = {}
    for i, (name, sw) in enumerate(SWITCHES.items()):
        results[name] = fit_panel(s, M, M + 4 + i * (FIELD_D + gap), name, sw)
    s.append(f'<text x="{M}" y="{h - 1.5}" font-size="1.5">Grey = switch body, orange = pads, beige = keycap outline, '
             f'blue dashed = space-bar guide posts. Actual size at 100 %.</text>')
    s.append("</svg>")
    return "\n".join(s), results


def png(svg_path, png_path, dpi):
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-d", str(dpi), "-p", str(dpi), "-o", png_path, svg_path], check=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "keyboard-actual-size.svg")
    open(p, "w").write(keyboard_svg())
    png(p, os.path.join(OUT, "keyboard.png"), 600)
    if SWITCHES:
        svg, results = switch_fit_svg()
        p = os.path.join(OUT, "switch-fit.svg")
        open(p, "w").write(svg)
        png(p, os.path.join(OUT, "switch-fit.png"), 400)
        for name, worst in results.items():
            print(f"{name:40s} worst pad gap {worst:5.2f} mm  {'PASS' if worst >= COPPER_MIN else 'FAIL'}")
    print(f"pitch {U:.3f} mm, field {FIELD_W:.2f} x {FIELD_D:.2f} mm")
