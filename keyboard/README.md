# Keyboard: layout and switch fit (R6 / GLE-217)

The Model B keyboard at 1:3.5: **5.443 mm pitch**, key field **91.2 × 32.7 mm** (16.75 u × 6 rows).
The layout data is R5 (GLE-216 `keyboard-layout`). The switch comparison is the GLE-217 `switch-shortlist` document.

![The 1:3.5 keyboard, top view](out/keyboard.png)

| File | What |
|---|---|
| `layout.py` | Generates everything below. `python3 layout.py` (needs `rsvg-convert` for the PNGs) |
| `out/keyboard-actual-size.svg` | The key field in real millimetres. **Print at 100 % / "actual size"** and check the 10 mm scale bar with a ruler |
| `out/switch-fit.svg` / `.png` | Each shortlisted switch's body and pads under every key, with the worst pad-to-pad gap (pass ≥ 0.3 mm) |

## Switch fit at 5.443 mm

![Each shortlisted switch under every key](out/switch-fit.png)

| Switch | Body L × W × H (mm) | Land (mm) | Worst pad-to-pad gap | ≥ 0.3 mm? |
|---|---|---|---|---|
| C&K PTS810 / Alps SKRP | 4.2 × 3.2 × 2.5 | 5.2 × 2.8 | 0.24 (either orientation) | no |
| **C&K KMR2 NG** | 4.2 × 2.8 × 1.9 | 5.0 × 2.6 | **0.44** | yes |
| **Panasonic EVP-AA** | 3.5 × 2.9 × 1.7 | 4.5 × 2.5 | **0.94** | yes |
| XUNPU TS-1088, datasheet land | 3.9 × 3.0 × 1.8–2.5 | 5.5 × 2.0 | −0.06 (pads touch) | no |
| XUNPU TS-1088, land trimmed | same | 5.0 × 2.0 | 0.44 | yes |

KMR2 and EVP-AA inner pad extents are estimates. Check them against the datasheet before drawing the footprint in K3.

## Feel test: KMR2 jig + caps (`feeltest.scad`)

![KMR2 feel-test jig with caps](out/feeltest.png)

A 13-key patch of the real keyboard at the real pitch and stagger: QWER, ASDF plus a 2 u key, and ZXCV.
The jig has no electrics. Each KMR2 drops into a pocket (it sinks 1.0 mm), and its cap's 1.2 mm nub sits on the actuator.

| File | Print |
|---|---|
| `out/feeltest-jig.stl` | Flat, 0.2 mm layers. If a switch won't drop in, raise `pocket_clear` |
| `out/feeltest-caps.stl` | 13 caps + 4 spares, **top face down** (the taper then overhangs by only 12°). 0.1–0.12 mm layers, 0.4 mm nozzle is fine; slow outer walls |

Blu-Tack a cap onto each switch if they slide. They will wobble: there's no guide frame yet, on purpose,
so you can feel how much the plate (K4) has to do.

## Choices baked in (all constants at the top of `layout.py`)

* Keycap base = pitch − 0.5 mm (4.94 mm for 1 u), so neighbouring caps have 0.25 mm clearance each side.
* One switch, centred, under every key up to 2 u (TAB, SHIFT, RETURN). The 8 u space bar has a centre switch
  plus two guide posts at ±3 u to stop it rocking. If it still rocks, put a second switch where a post is,
  wired in parallel on the same matrix position.
* Rows are drawn flat (slope frame). On the case they're tilted 9.2°, which `mech/` handles.
