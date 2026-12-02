# BBC Micro Mini: mechanical skeleton (E1 / GLE-233)

The master layout the PCBs and the case parts are derived from. Change a number in
`params.scad`, run `python3 build.py`, and every output and clearance check regenerates.

## Previews

Rendered from `skeleton.scad` by `build.py` into `previews/`. E2 (GLE-239) added the real Beeb's
**diagonal side seam**: lid and base split on one tilted plane, 3.0 mm up at the front and 16.2 mm at the
back (7.6°), so from the side the base is a thin strip at the front that rises to nearly full height at the rear.
The lid comes down over the front, and only a thin lid strip sits above the rear panel. It's still a rough sketch: no edge
rounding on the top, no keycaps, plain plate.

**Against the real thing** (photos: Wikimedia Commons
[BBC_Micro_Left_Modified.jpg](https://commons.wikimedia.org/wiki/File:BBC_Micro_Left_Modified.jpg) and
[BBC_Micro_rear.jpeg](https://commons.wikimedia.org/wiki/File:BBC_Micro_rear.jpeg), both public domain;
`compare-*.png` were made once by hand, not by `build.py`):

![Real BBC Model B next to the model from a similar angle](previews/compare-real.png)
![Real Model B rear next to the model's rear elevation](previews/compare-rear.png)

| Assembled, front | Assembled, rear |
|---|---|
| ![Assembled case from the front left](previews/assembly-front.png) | ![Assembled case from the rear right, card and USB plug in the rear aperture, black connector and PSU recesses](previews/assembly-rear.png) |
| **Low front-left view** (the seam runs from the base at the front up to the lid at the back) | **Exploded** |
| ![Low view from the front left showing the diagonal seam](previews/assembly-left.png) | ![Exploded view of the case layers](previews/exploded.png) |
| **Left side** (orthographic) | **Right side** (orthographic) |
| ![Left side elevation with the diagonal seam](previews/side-left.png) | ![Right side elevation](previews/side-right.png) |
| **Front elevation** | **Rear elevation** |
| ![Front elevation: thin base strip under the lid](previews/elevation-front.png) | ![Rear elevation: card aperture, black recesses, lid strip on top](previews/elevation-rear.png) |
| **Lid off** (lid flipped over behind the base) | **Cutaway** at the card centre-line |
| ![Lid lifted off and flipped behind the base, carrier and socket in the base](previews/open.png) | ![Cutaway through the assembly](previews/cutaway.png) |

### Lower shell (the E2 depth and fit test print)

| Front | Rear |
|---|---|
| ![Lower shell from the front left: rising side walls, bosses, standoffs, vents, front hook tabs](previews/lower-front.png) | ![Lower shell from the rear: card aperture, black panel recesses](previews/lower-rear.png) |
| **Plan** | **Underside** (flipped): feet, vents, screw counterbores |
| ![Lower shell plan view](previews/lower-plan.png) | ![Lower shell underside](previews/lower-underside.png) |
| **Fit test**: carrier, socket, card, USB plug in place | **Fit test from the rear** |
| ![Lower shell with the carrier, socket and card fitted](previews/lower-fit.png) | ![Fit test from the rear, USB plug through the aperture](previews/lower-fit-rear.png) |
| **Fit-test section** at the card centre-line | **Upper shell underside** (flipped): insert bosses, lip groove, tab pockets |
| ![Section of the fit test](previews/fit-section.png) | ![Upper shell underside](previews/upper-underside.png) |

**Side section** with every clearance dimensioned (also as [SVG](previews/section.svg)):

![Side section at the card centre-line with clearance dimensions and the pass/fail check table](previews/section.png)

## Files

| File | What it is |
|---|---|
| `params.scad` | All dimensions, each tagged [R4]/[R5]/[R7]/[source]/[estimate]/[choice] |
| `skeleton.scad` | Datums, part split, shells (E2), internal volumes, bosses, clearance checks |
| `build.py` | Runs OpenSCAD and writes `out/` (DXFs, STLs, `checks.md`) and `previews/` (renders, section). Exits 1 if any check fails |
| `out/carrier-outline.dxf` | Carrier Edge.Cuts: outline + 4 × M2 holes (case frame) |
| `out/carrier-reference.dxf` | Socket housing/courtyard, pad-1 marker, zone B, card overhang, monitor exit, case inner wall, bosses |
| `out/keyboard-outline.dxf` | Keyboard Edge.Cuts: outline + 4 × M2 holes (slope frame) |
| `out/keyboard-reference.dxf` | Key field, plate opening, ESCAPE-left/row-0 marker |
| `previews/section.png` / `.svg` | Side section at the card centre-line with every clearance dimensioned |
| `previews/*.png` | Coloured OpenSCAD renders, one per entry in `VIEWS` in `build.py` (committed so this README can show them; rerun `build.py` after changing the model) |
| `out/lower.stl` | The lower shell, ready to slice for the E2 fit test (committed; the other STLs are rebuilt by `build.py`) |

Needs: OpenSCAD (2021+; tested with 2026.10.31), Python 3, `rsvg-convert` (for `section.png` only),
ImageMagick `magick` (optional: crops the renders).

## Scale: 1:3.5 (decided by glennji, 2026-11-30)

1:4 doesn't fit. A micro:bit lying flat in the right-angle socket needs **17.09 mm** of body
height (1.6 floor + 1.5 standoff + 1.6 carrier + 9.79 card stack + 1.0 clearance + 1.6 top). A 66 mm
Model B at 1:4 is only 16.5 mm tall. 1:3.5 gives 18.86 mm, which leaves **2.77 mm** above the card
in this model and survives the whole 63.5–68 mm spread between sources (R4 §4). Printed body:
**117.1 × 98.6 × 18.9 mm**, key pitch **5.44 mm**.

## Datums

* **Case frame:** X from the left outer face, Y from the front outer face (towards the rear), Z from the
  underside of the body (feet excluded).
* **Slope frame** (keyboard): u = case X, s = distance up the slope from the front top edge, d = depth
  below the outer top surface. Slope = atan((18.86 − 10.86) / 49.14) = **9.2°** (E2 photo fit; E1 had 11.3°).
* **Socket datum:** carrier top copper (Z = 4.70) = Z 0 in R7's STEP. The card is fully seated (11.43 mm
  into the slot) with its USB edge on the back panel's inner face (Y = 96.57). That fixes the
  socket mouth at Y = 66.00, and the mouth is the carrier's rear board edge (R7 overhang layout).

## Part split (every part fits a 220 × 220 bed; see `out/checks.md`)

| Part | Bounding box (mm) | Notes |
|---|---|---|
| Lower shell | 117.1 × 98.6 × 19.1 (incl. 2.0 mm feet) | Floor, side walls up to the diagonal seam, **rear wall with the card aperture**, 0.8 × 1.0 mm alignment lip, carrier standoffs, case-screw bosses, 2 front hook tabs, 4 feet, 2 vent grilles, black-panel recesses |
| Upper shell | 117.1 × 98.6 × 15.8 | Top + walls above the seam, lip groove, keyboard opening with a 0.8 mm rebate, M2 insert bosses, tab pockets, monitor cable exit |
| Rear inlay | 107.8 × 0.5 × 13.8 | Optional black connector-panel + PSU-plate inlays (print in black, or paint the recesses) |
| Keyboard plate | 96.2 × 43.6 (flat) × 1.6 | Drops into the opening, flush with the top |
| Monitor shell | — | Separate part (E6). Only the cable exit is fixed here |

**Seam:** `z = 3.0 + 0.1339·y` (`seam_front_z`, `seam_rear_z` in `params.scad`). It is constant across X, so the
front edge is level at 3.0 mm and the rear at 16.2 mm. The rear value is the highest that keeps **1.21 mm** of base
above the card aperture. The separate E1 back panel is gone: the rear wall is now part of the two shells, like the
original, with the black panel as a recess.

## Fasteners (all M2)

* **Case closure:** 4 × M2 heat-set inserts (3.2 mm hole, 3 mm long) in upper-shell bosses at
  (4.85, 48.0), (112.29, 48.0), (4.85, 93.32), (112.29, 93.32). Screws go up from underneath through the
  lower-shell bosses (2.4 clearance hole, 4.2 × 1.2 counterbore). The bosses join at the seam, except at the
  rear, where the seam is too close to the top: there the joint drops to z = 13.26 so the insert gets 3 mm + 1 mm.
  **Screws: M2 × 10 at the middle pair, M2 × 14 at the rear pair** (table in `out/checks.md`).
  The front edge is too thin for a boss, so two **hook tabs** (8 × 1 mm, rising 4 mm above the seam, with a 0.5 mm
  catch bump) on the lower shell snap into pockets in the upper front wall.
* **Carrier:** 4 × M2 through the floor and the 1.5 mm standoffs, with nuts on top (each nut is 1.6 mm,
  within zone B). Holes at (12, 31), (105.14, 31), (12, 63), (105.14, 63). The standoffs also take the
  **≤ 90 N card insertion force** (R7), so don't drop them for adhesive.
* **Keyboard PCB:** 4 × M2 into heat-set inserts in 3.0 mm bosses under the sloped top, at the PCB's
  left and right ends (outside the plate opening).

## Keep-ins for the PCB layouts

* **Carrier** 99.14 × 38.00 mm (X 9.00–108.14, Y 28.00–66.00). No bottom-side parts; THT tails trimmed
  to ≤ 0.5 mm.
  * **Zone B** (Y < 42.83, under the keyboard): parts **≤ 3.0 mm** tall.
  * **Zone A** (behind it): up to about 11.5 mm (top wall − 1 mm), except under the card and socket.
  * Socket: KiCad `Connector_PCBEdge:4UCON_10156_2x40_P1.27mm_Socket_Horizontal`, **rotated 180°** so the
    mouth faces the rear. With the DXF imported at its own coordinates, pad 1 is at case (83.34, 45.80) and
    the mouth is on the board edge at Y = 66.00. (In KiCad, Y is flipped on import, so use the
    `SOCKET_PAD1` marker in the reference DXF rather than typing numbers.)
  * ⚠️ Rotating the footprint 180° swaps which end pad 1 is on. Check pin 1 against micro:bit "LEDs UP"
    in C1 before routing.
  * Monitor cable exit is in the top wall above (95, 55), 12 × 3 mm (E2 moved it back 5 mm to clear the longer keyboard well). Put the TFT connector under it.
* **Keyboard PCB** 107.17 × 35.66 mm in the slope frame (u 4.99–112.16, s 7.00–42.66). Switch side faces
  up. Key field 91.17 × 32.66 starts at s = 8.5. R5's x-origin (ESCAPE's left edge) is the marker in
  the reference DXF. Underside parts ≤ 1.0 mm, kept 8 mm in from the ends and 2 mm from the front and rear edges.
  * The rear edge is 56.5 mm from the rear face (R4 limit: ≥ 51.4).
  * 💡 At 107 mm it is just over the 100 × 100 mm cheap tier at most fabs. To get under 100 mm, put the four
    holes between keys instead of in the end tabs (decide in K3).

## Assumptions to revisit (all are parameters)

| Assumption | Value | Revisit when |
|---|---|---|
| Front edge height (orig) | **38 mm** [E2 photo fit: 38.5, range 28–45] | A real Beeb and a ruler. See *Wedge photo fit* below |
| Keyboard well end (orig) | **172 mm** [E2 photo fit: 172, range 167–179] | Same |
| Switch envelope / key gap | 2.5 / 0.5 mm | R6 picks the switch, K4 the keycap stem |
| Keyboard underside parts | ≤ 1.0 mm | K1 (one board or two) |
| USB plug overmould | 11 × 7.5 mm, centre 1.4 mm below the card | Measure your cable; the aperture allows ±19.9 mm sideways |
| USB route | Direct plug into the card through the rear aperture (no extension cable) | R9 (GLE-225) |
| Card B envelope | micro:bit V2 numbers | D1 (GLE-221) measures Pico:ed V2/ESP32 |
| Card seated depth | Full 11.43 mm slot depth | Bench check when the socket arrives (R7 §6) |
| Seam height front / rear | 3.0 / 16.2 mm [estimate from photos] | The real front strip is thinner (~1 mm printed); 3.0 keeps a 1.4 mm lip over the floor |
| Function-key strip | Derived: runs up to the crease (8.2 mm printed, ~29 mm orig) | The photo shows the perspex strip ending at the crease, ~26 mm orig |
| Case colour | Lid and base both beige, as on the original | The E2 brief said "dark-brown lower shell"; set `lower_colour` in `skeleton.scad` if you want that look |

### Wedge photo fit (E2, glennji chose "fit it to photos first")

There's no side-on photo with a scale on Wikimedia Commons, so I solved a pinhole camera instead. The method uses
[File:BBC_Micro.jpeg](https://commons.wikimedia.org/wiki/File:BBC_Micro.jpeg) (public domain, near front-on, from above).

1. At every image row, the case silhouette is the left and right top edges (X = ±205 mm). So half-width `u` gives depth ∝ `f·205/u`,
   and row offset `v` gives lateral position `205·v/u`, which doesn't depend on the focal length `f`.
2. Four edge points, all measured on the centre line: the rear edge, the crease, the front top edge and the front bottom edge. The crease is where
   the silhouette's width-per-row changes slope.
3. Choose `f` so the front face is perpendicular to the flat rear top. Then read off the lengths and angles, and
   rescale so the depth is 345 mm.
4. **Self-check:** the fit predicts a rear height of 67.8 mm (sources: 63.5–66) and front + well·tan(slope) = 66.7 mm.

Sweep over edge picks: **front 38.5 mm (28–45), well 172 mm (167–179), slope 9.3° (7.8–13.1°)**. Used: 38 / 172 →
9.2°. The front height is the loosest number, because the front face is only ~50 px tall in the photo. The lower shell's
print geometry doesn't depend on any of this.

### E2 open design items (before the real print)

* Carrier standoffs are only 1.5 mm, too short for a 3 mm insert, so the carrier keeps E1's M2 bolt + nut. Use inserts only if the standoff grows (needs ≥ 3.5 mm, which costs card-to-lid clearance).
* Cable channels wait for K1 (one board or two) and R9 (USB route). Nothing is routed on the floor yet.
* Upper-shell print orientation: the sloped top won't sit flat either way up. E3 decides (print top-down on supports, or split the well).
* The rear inlay is 0.5 mm. Painting the recess is probably easier than printing it.

