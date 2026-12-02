#!/usr/bin/env python3
"""Build every E1 output from skeleton.scad (no Python packages needed).

    python3 build.py            # needs openscad on PATH; rsvg-convert for section.png, magick to crop renders

Outputs (in out/):
  carrier-outline.dxf     Edge.Cuts for the carrier PCB (outline + M2 holes), case frame, mm
  carrier-reference.dxf   socket housing/courtyard, pad-1 marker, keep-in zones (import to User.Drawings)
  keyboard-outline.dxf    Edge.Cuts for the keyboard PCB, slope frame (X = case X, Y = up the slope), mm
  keyboard-reference.dxf  key field, plate opening, first-key origin
  lower.stl upper.stl inlay.stl plate.stl  printed parts (lower = the E2 depth and fit test print)
  checks.md               clearance + bounding-box table (exit code 1 if anything fails)

Previews (in previews/, committed so the READMEs can embed them):
  section.svg / .png      side section at the card centre-line with clearances
  *.png                   coloured OpenSCAD renders, one per entry in VIEWS
"""
import json, math, os, re, shutil, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PREVIEWS = os.path.join(HERE, "previews")
SCAD = os.path.join(HERE, "skeleton.scad")
BED = 220.0


def openscad(mode, out, *extra):
    cmd = ["openscad", "-D", f'mode="{mode}"', "-o", out, *extra, SCAD]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"openscad failed ({mode}):\n{r.stderr}")
    return r.stderr


def report():
    path = os.path.join(OUT, "report.echo")
    openscad("report", path)
    v, checks, boxes = {}, [], []
    for line in open(path):
        m = re.match(r'ECHO: "@([VCBS]) (.*)=(.*)"', line.strip())
        if not m:
            continue
        kind, name, val = m.groups()
        val = json.loads(val)
        if kind == "V":
            v[name] = val
        elif kind == "C":
            checks.append((name, val))
        elif kind == "S":
            v.setdefault("screws", []).append((name, val))
        else:
            boxes.append((name, val))
    return v, checks, boxes


# ---------------------------------------------------------------- DXF (R12 ASCII + $INSUNITS=mm)
class DXF:
    def __init__(self):
        self.ents = []

    def line(self, a, b, layer):
        self.ents += ["0", "LINE", "8", layer, "10", f"{a[0]:.4f}", "20", f"{a[1]:.4f}", "30", "0",
                      "11", f"{b[0]:.4f}", "21", f"{b[1]:.4f}", "31", "0"]

    def poly(self, pts, layer, closed=True):
        seq = pts + ([pts[0]] if closed else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a, b, layer)

    def rect(self, x0, y0, x1, y1, layer):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer)

    def circle(self, c, d, layer):
        self.ents += ["0", "CIRCLE", "8", layer, "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "30", "0", "40", f"{d/2:.4f}"]

    def cross(self, c, size, layer):
        self.line((c[0] - size, c[1]), (c[0] + size, c[1]), layer)
        self.line((c[0], c[1] - size), (c[0], c[1] + size), layer)

    def save(self, path):
        head = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
                "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC",
                "0", "SECTION", "2", "ENTITIES"]
        with open(path, "w") as f:
            f.write("\n".join(head + self.ents + ["0", "ENDSEC", "0", "EOF"]) + "\n")


def write_dxfs(v):
    # Carrier, in the case frame: X from the left outer face, Y from the front outer face.
    c = DXF()
    c.rect(v["carrier_x0"], v["carrier_front_y"], v["carrier_x1"], v["mouth_y"], "EDGE_CUTS")
    for h in v["carrier_holes"]:
        c.circle(h, v["pcb_hole_d"], "EDGE_CUTS")
    c.save(os.path.join(OUT, "carrier-outline.dxf"))

    r = DXF()
    x0, slen = v["sock_x0"], v["sock_len"]
    r.rect(x0, v["sock_b_y"], x0 + slen, v["mouth_y"], "SOCKET_HOUSING")
    # Footprint rotated 180 deg so the mouth faces the rear, which puts pad 1 at the +X end
    # of the pin field. Courtyard in footprint coords is X -4.18..53.71, Y -1.67..20.70 (R7).
    pad1_x = v["pin_cx"] + v["pin_half"]
    r.rect(pad1_x - 53.71, v["sock_cy_y"], pad1_x + 4.18, v["mouth_y"] + 0.5, "SOCKET_COURTYARD")
    r.cross((pad1_x, v["pad1_y"]), 1.5, "SOCKET_PAD1")
    r.rect(v["carrier_x0"], v["carrier_front_y"], v["carrier_x1"], v["kpcb_rear_y"] + 1.0, "ZONE_B_MAX3MM")
    r.rect(v["card_x0"], v["mouth_y"], v["card_x0"] + v["card_w"], v["card_r_y"], "CARD_OVERHANG")
    mx, my, mw, md = v["mon_exit"]
    r.rect(mx - mw / 2, my - md / 2, mx + mw / 2, my + md / 2, "MONITOR_EXIT_ABOVE")
    r.rect(v["wall"], v["wall"], v["W"] - v["wall"], v["D"] - v["back_t"], "CASE_INNER")
    for b in v["case_bosses"]:
        r.circle(b, v["boss_od"], "CASE_BOSS")
    r.save(os.path.join(OUT, "carrier-reference.dxf"))

    # Keyboard, in the slope frame: X = case X, Y = distance up the slope from the front top edge.
    k = DXF()
    k.rect(v["kpcb_x0"], v["kpcb_s0"], v["kpcb_x1"], v["kpcb_s1"], "EDGE_CUTS")
    for h in v["kpcb_holes"]:
        k.circle(h, v["pcb_hole_d"], "EDGE_CUTS")
    k.save(os.path.join(OUT, "keyboard-outline.dxf"))

    kr = DXF()
    kr.rect(v["kf_x0"], v["kf_s0"], v["kf_x0"] + v["kf_w"], v["kf_s1"], "KEY_FIELD")
    kr.rect(v["open_x0"], v["open_s0"], v["open_x1"], v["open_s1"], "PLATE_OPENING")
    u = v["key_u"]
    # R5 x origin is ESCAPE's left edge, 0.25 u right of the key-field edge (CAPS LOCK sticks out)
    kr.cross((v["kf_x0"] + 0.25 * u, v["kf_s1"]), 1.0, "ESCAPE_LEFT_EDGE_ROW0_TOP")
    kr.save(os.path.join(OUT, "keyboard-reference.dxf"))


# ---------------------------------------------------------------- section SVG
def inset_convex(pts, d):
    """Offset a CCW convex polygon inward by d."""
    n, lines = len(pts), []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L          # inward normal for CCW
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        den = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append((p[0] + t * r[0], p[1] + t * r[1]))
    return out


def section_svg(v, checks):
    k, mx, my = 12.0, 70.0, 70.0
    Hmax = v["H"] + 2
    W_px = (v["D"] + 18) * k + 2 * mx

    def P(y, z):
        return (mx + y * k, my + (Hmax - z) * k)

    def path(pts):
        return "M" + " L".join(f"{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for p in pts) + " Z"

    a = math.radians(v["slope"])

    def sl(s, d):
        return (s * math.cos(a) + d * math.sin(a), v["front_h"] + s * math.sin(a) - d * math.cos(a))

    def sbox(s0, s1, d0, d1):
        return [sl(s0, d0), sl(s1, d0), sl(s1, d1), sl(s0, d1)]

    def box(y0, y1, z0, z1):
        return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]

    D, H, bt = v["D"], v["H"], v["back_t"]
    outer = [(0, 0), (D, 0), (D, H), (v["well_end"], H), (0, v["front_h"])]
    inner = inset_convex(outer, v["wall"])
    inner = [(D - bt if p[0] > D / 2 else p[0], p[1]) for p in inner]

    e = []
    add = e.append
    add(f'<path d="{path(outer)} {path(inner)}" fill="#efe6cc" fill-rule="evenodd" stroke="#555" stroke-width="1"/>')
    # keyboard opening + rebate removed from the shell, plate drawn in
    lip = v["kb_plate_lip"]
    add(f'<path d="{path(sbox(v["open_s0"], v["open_s1"], -0.3, v["wall"]))}" fill="white"/>')
    add(f'<path d="{path(sbox(v["open_s0"] - lip, v["open_s1"] + lip, -0.3, v["plate_t"] / 2))}" fill="white"/>')
    add(f'<path d="{path(sbox(v["open_s0"] + .15, v["open_s1"] - .15, 0, v["plate_t"]))}" fill="#666" stroke="#333"/>')
    add(f'<path d="{path(sbox(v["open_s0"] - lip + .15, v["open_s1"] + lip - .15, 0, v["plate_t"] / 2))}" fill="#666" stroke="#333"/>')
    # rear wall (part of the shells since E2; the section passes through the card aperture)
    add(f'<path d="{path(box(D - bt, D, 0, v["ap_z0"]))}" fill="#efe6cc" stroke="#555"/>')
    add(f'<path d="{path(box(D - bt, D, v["ap_z1"], H))}" fill="#efe6cc" stroke="#555"/>')
    # diagonal seam: one tilted plane, low at the front, high at the back
    sf, sr = v["seam_front_z"], v["seam_rear_z"]
    x0, y0 = P(-3, sf - 3 * (sr - sf) / D); x1, y1 = P(D + 3, sr + 3 * (sr - sf) / D)
    add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#c00" stroke-dasharray="8,5" stroke-width="1.2"/>')
    add(f'<text x="{x1 + 4:.1f}" y="{y1 + 4:.1f}" font-size="13" fill="#c00">seam z={sf:.1f}→{sr:.1f} ({v["seam_angle"]:.1f}°)</text>')
    # keyboard stack
    add(f'<path d="{path(sbox(v["kf_s0"], v["kf_s1"], v["plate_t"] + v["key_gap"], v["d_ptop"]))}" fill="#9db7e8" stroke="#36c"/>')
    add(f'<path d="{path(sbox(v["kpcb_s0"], v["kpcb_s1"], v["d_ptop"], v["d_ptop"] + v["kpcb_t"]))}" fill="#2a52be"/>')
    add(f'<path d="{path(sbox(v["kpcb_s0"] + 2, v["kpcb_s1"] - 2, v["d_ptop"] + v["kpcb_t"], v["d_stack"]))}" fill="none" stroke="#2a52be" stroke-dasharray="4,3"/>')
    # carrier + zone B allowance
    add(f'<path d="{path(box(v["carrier_front_y"], v["mouth_y"], v["z_cb"], v["z_ct"]))}" fill="#2e8b57"/>')
    add(f'<path d="{path(box(v["carrier_front_y"], v["kpcb_rear_y"] + 1, v["z_ct"], v["z_ct"] + v["carrier_topB_max"]))}" fill="none" stroke="#2e8b57" stroke-dasharray="4,3"/>')
    # socket: tails then housing
    add(f'<path d="{path(box(v["sock_cy_y"], v["sock_b_y"], v["z_ct"], v["z_ct"] + v["sock_tail_h"]))}" fill="#c8a951" fill-opacity=".6" stroke="#8a7030"/>')
    add(f'<path d="{path(box(v["sock_b_y"], v["mouth_y"], v["z_ct"], v["z_ct"] + v["sock_h"]))}" fill="#222"/>')
    # card + component envelope + USB plug
    add(f'<path d="{path(box(v["mouth_y"], v["card_r_y"], v["card_env_bot"], v["card_env_top"]))}" fill="#7fff7f" fill-opacity=".25" stroke="#2a2" stroke-dasharray="5,3"/>')
    add(f'<path d="{path(box(v["card_f_y"], v["card_r_y"], v["card_bot_z"], v["card_bot_z"] + v["card_t"]))}" fill="#0a6"/>')
    add(f'<path d="{path(box(v["card_r_y"] + 0.5, D + 14, v["usb_z0"], v["usb_z0"] + v["usb_plug_h"]))}" fill="#bbb" stroke="#666"/>')

    # clearance dimensions: (label, (y, z_from), (y, z_to)) or diagonal points
    def dim(p, q, label, dx=6, dy=0):
        (ax, ay), (bx, by) = P(*p), P(*q)
        add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#d40" stroke-width="1.5" marker-start="url(#a)" marker-end="url(#a)"/>')
        add(f'<text x="{(ax + bx) / 2 + dx:.1f}" y="{(ay + by) / 2 + 4 + dy:.1f}" font-size="12" fill="#d40">{label}</text>')

    c = dict(checks)
    yc = 82
    dim((yc, v["card_env_top"]), (yc, v["top_inner"]), f'{c["card+parts to top wall"]:.2f}')
    dim((yc, v["floor_top"]), (yc, v["card_env_bot"]), f'{c["card+parts (JST) to floor"]:.2f}')
    ys = 64
    dim((ys, v["z_ct"] + v["sock_h"]), (ys, v["top_inner"]), f'{c["socket top to top wall"]:.2f}')
    yu = D - bt / 2
    dim((yu + 3, v["ap_z0"]), (yu + 3, v["usb_z0"]), f'{c["USB plug to aperture bottom"]:.2f}', dx=6, dy=10)
    kc = sl(v["kpcb_s1"], v["d_ptop"] + v["kpcb_t"])
    dim(kc, (v["sock_cy_y"], v["z_ct"] + v["sock_tail_h"]), f'{c["socket tails to keyboard PCB corner"]:.2f}', dx=4, dy=-14)
    yb = v["carrier_front_y"] + 1
    kb_z = (v["front_h"] + yb * math.tan(a)) - v["d_stack"] / math.cos(a)
    dim((yb, v["z_ct"] + v["carrier_topB_max"]), (yb, kb_z), f'{c["keyboard envelope to carrier zone-B parts"]:.2f}', dx=-40, dy=-8)
    kf = sl(v["kpcb_s0"] + 2, v["d_stack"])
    dim((kf[0], v["floor_top"]), kf, f'{c["keyboard envelope to floor"]:.2f}', dx=-36)

    # labels
    def lab(y, z, text, color="#222", size=12):
        x, yy = P(y, z)
        add(f'<text x="{x:.1f}" y="{yy:.1f}" font-size="{size}" fill="{color}">{text}</text>')

    lab(2, H + 3.2, f"BBC Micro Mini - case - side section at X = {v['card_cx']:.2f} (card centre-line) - scale 1:{v['scale']}  -  printed mm", size=15)
    lab(4, 16.0, f"keyboard plate + stack, slope {v['slope']:.1f}°", "#2a52be")
    lab(30, 2.2, "carrier PCB", "#2e8b57")
    lab(30, -1.6, "dashed green = zone B: carrier parts ≤ 3.0 mm under the keyboard", "#2e8b57", 11)
    lab(44.5, 15.0, "socket", "#000")
    lab(67, 11.2, "card + parts envelope (micro:bit V2)", "#0a6")
    lab(D + 1, 12.2, "USB plug", "#555")
    lab(D - 4, -1.6, "rear wall + card aperture", "#555", 11)
    lab(0, -1.6, "front", "#555", 11)
    lab(45, -3.4, "orange = clearance (mm), target ≥ 1.0", "#d40", 11)

    # scale bar 10 mm
    sx, sy = P(0, -3.0)
    add(f'<line x1="{sx}" y1="{sy}" x2="{sx + 10 * k}" y2="{sy}" stroke="#000" stroke-width="3"/>')
    add(f'<text x="{sx + 10 * k + 6}" y="{sy + 4}" font-size="11">10 mm</text>')

    # check table
    ty = my + (Hmax + 6) * k
    add(f'<text x="{mx}" y="{ty}" font-size="14" font-weight="bold">Clearance checks (target ≥ {v["clear_min"]:.1f} mm)</text>')
    for i, (name, val) in enumerate(checks):
        col, row = i % 2, i // 2
        ok = val >= v["clear_min"] - 1e-9
        add(f'<text x="{mx + col * 620}" y="{ty + 20 + row * 17}" font-size="12" fill="{"#060" if ok else "#c00"}">'
            f'{"PASS" if ok else "FAIL"}  {val:6.2f}  {name}</text>')
    h_px = ty + 30 + ((len(checks) + 1) // 2) * 17
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_px:.0f}" height="{h_px:.0f}" font-family="DejaVu Sans, sans-serif">'
            '<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            '<path d="M0,5 L5,0 L10,5 L5,10 z" fill="#d40"/></marker></defs>'
            f'<rect width="100%" height="100%" fill="white"/>')
    svg = head + "".join(e) + "</svg>"
    p = os.path.join(PREVIEWS, "section.svg")
    open(p, "w").write(svg)
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-o", os.path.join(PREVIEWS, "section.png"), p], check=True)
    else:
        print("rsvg-convert not found: section.png skipped (open section.svg instead)")


# ---------------------------------------------------------------- STL bounding boxes
def stl_bbox(path):
    data = open(path, "rb").read()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        nums = [list(map(float, m.groups())) for m in re.finditer(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)]
    else:
        n = struct.unpack("<I", data[80:84])[0]
        nums = []
        for i in range(n):
            f = struct.unpack("<12f", data[84 + 50 * i: 84 + 50 * i + 48])
            nums += [f[3:6], f[6:9], f[9:12]]
    lo = [min(p[i] for p in nums) for i in range(3)]
    hi = [max(p[i] for p in nums) for i in range(3)]
    return [h - l for h, l in zip(hi, lo)]


# ---------------------------------------------------------------- rendered previews
# (file, mode, camera eye x,y,z + centre x,y,z, orthographic?)
VIEWS = [
    ("assembly-front.png", "assembly",    "-90,-140,150,58,49,6", False),
    ("assembly-rear.png",  "assembly",    "230,250,140,58,49,6", False),
    ("assembly-left.png",  "assembly",    "-160,-40,40,58,49,8", False),   # low, from the front-left: the diagonal seam
    ("side-left.png",      "assembly",    "-300,49,9,58,49,9", True),
    ("side-right.png",     "assembly",    "420,49,9,58,49,9", True),
    ("elevation-front.png", "assembly",   "58,-300,9,58,49,9", True),
    ("elevation-rear.png", "assembly",    "58,400,9,58,49,9", True),
    ("exploded.png",       "exploded",    "-170,-140,170,58,49,36", False),
    ("open.png",           "open",        "-120,-200,220,58,100,6", False),
    ("cutaway.png",        "section",     "260,-60,90,30,49,8", False),
    ("lower-front.png",    "lower_view",  "-60,-120,170,58,49,6", False),
    ("lower-rear.png",     "lower_view",  "200,260,150,58,49,6", False),
    ("lower-plan.png",     "lower_view",  "58,48.9,300,58,49,0", True),
    ("lower-underside.png", "lower_flip", "-30,-110,150,-58,49,0", False),
    ("lower-fit.png",      "lower_fit",   "-60,-120,170,58,49,6", False),
    ("lower-fit-rear.png", "lower_fit",   "200,260,150,58,49,6", False),
    ("fit-section.png",    "fit_section", "260,-60,90,30,49,8", False),
    ("upper-underside.png", "upper_flip", "-30,-110,150,-58,49,-8", False),
]


def render_previews():
    # --render does the full geometry evaluation; the default OpenCSG preview
    # gets the part colours wrong (the upper shell comes out brown).
    cam = ["--imgsize=2000,1250", "--viewall", "--autocenter", "--colorscheme=Tomorrow", "--render=true"]
    magick = shutil.which("magick")
    for name, mode, eye, ortho in VIEWS:
        png = os.path.join(PREVIEWS, name)
        openscad(mode, png, f"--camera={eye}", *cam, *(["--projection=o"] if ortho else []))
        if magick:   # crop the empty background --viewall leaves around the model
            # no date chunks, so an unchanged model rebuilds byte-identical PNGs (no git churn)
            subprocess.run([magick, png, "-trim", "+repage", "-bordercolor", "#f8f8f8", "-border", "30",
                            "-define", "png:exclude-chunks=date,time", png], check=True)
    if not magick:
        print("magick not found: previews left uncropped")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PREVIEWS, exist_ok=True)
    v, checks, _ = report()
    write_dxfs(v)
    section_svg(v, checks)
    render_previews()

    rows = []
    for part in ("lower", "upper", "inlay", "plate"):
        stl = os.path.join(OUT, f"{part}.stl")
        openscad(part, stl)
        bb = stl_bbox(stl)
        # every part can lie flat, so the bed footprint is the two largest extents
        a, b = sorted(bb, reverse=True)[:2]
        rows.append((part, bb, a <= BED and b <= BED))

    fails = [n for n, val in checks if val < v["clear_min"] - 1e-9] + [p for p, _, ok in rows if not ok]
    with open(os.path.join(OUT, "checks.md"), "w") as f:
        f.write(f"# Case checks (scale 1:{v['scale']}, slope {v['slope']:.2f}°, seam {v['seam_front_z']:.1f}→{v['seam_rear_z']:.1f} mm at {v['seam_angle']:.1f}°)\n\n| Check | mm | Result |\n|---|---|---|\n")
        for n, val in checks:
            f.write(f"| {n} | {val:.2f} | {'PASS' if val >= v['clear_min'] - 1e-9 else 'FAIL'} |\n")
        f.write(f"\n| Printed part | Bounding box X × Y × Z (mm) | Fits {BED:.0f}×{BED:.0f} bed |\n|---|---|---|\n")
        for p, bb, ok in rows:
            f.write(f"| {p} | {bb[0]:.1f} × {bb[1]:.1f} × {bb[2]:.1f} | {'PASS' if ok else 'FAIL'} |\n")
        f.write("\n| Case screw boss (x, y) | Joint z (mm) | M2 screw from below (mm) |\n|---|---|---|\n")
        for name, (jz, ln) in v.get("screws", []):
            f.write(f"| {name.replace('boss ', '')} | {jz:.2f} | {ln:.1f} → use M2 × {int(ln)} |\n")
    print(open(os.path.join(OUT, "checks.md")).read())
    if fails:
        sys.exit("FAILED: " + ", ".join(fails))


if __name__ == "__main__":
    main()
