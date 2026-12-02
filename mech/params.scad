// BBC Micro Mini - master parameters (E1 / GLE-233)
// Single source of truth for the case skeleton. Every other file reads these.
//
// Frame (the "case datum"):
//   X = width, 0 at the LEFT outer face, + to the right (viewed from the front)
//   Y = depth, 0 at the FRONT outer face, + towards the rear
//   Z = height, 0 at the underside of the body (feet excluded), + up
// All values in printed millimetres unless the name ends in _orig (full-size mm).
//
// Tags in comments: [source] cited doc, [R4]/[R5]/[R7] earlier task docs,
// [estimate] guessed - refine from photos, [choice] a design decision you can change.

// ---------- Scale (decided by glennji 2026-11-30, R4/GLE-215) ----------
SCALE   = 3.5;            // 1:3.5. 1:4 is NO-GO: micro:bit stack needs 17.09 mm, 1:4 body is 16.5
W_orig  = 410;            // [R4] Model B width
D_orig  = 345;            // [R4] depth
H_orig  = 66;             // [R4] body height excluding feet
W = W_orig / SCALE;       // 117.14
D = D_orig / SCALE;       //  98.57
H = H_orig / SCALE;       //  18.86

// ---------- Wedge profile ----------
// E2 (GLE-239) photo fit: pinhole-camera solve on the public-domain front photo
// commons.wikimedia.org File:BBC_Micro.jpeg, scaled by W = 410 and checked against D = 345
// (the fit predicts a 67.8 mm rear height vs 66 known). Sweep over edge picks:
// front 38.5 mm (28-45), well 172 mm (167-179), slope 9.3 deg (7.8-13.1). E1 had 35 / 155 / 11.3.
front_h_orig  = 38;       // [photo fit] front edge height
well_end_orig = 172;      // [photo fit] keyboard well rear edge (the crease behind the f-key strip) from the front
front_h  = front_h_orig / SCALE;             // 10.00
well_end = well_end_orig / SCALE;            // 44.29
slope    = atan((H - front_h) / well_end);   // derived: ~9.2 deg (photo fit 9.3)

// ---------- Walls and split ----------
wall      = 1.6;          // side, front, floor and top walls [R4]
back_t    = 2.0;          // back panel thickness [R4 depth calc]
// ---------- Shell split: the Beeb's diagonal side seam (E2 / GLE-239) ----------
// On the real case the seam is a straight line along each side: a thin strip of base
// at the front, a thin strip of lid at the back (above the black connector panel).
// Reference photos: commons.wikimedia.org File:BBC_Micro_Left_Modified.jpg (left side)
// and File:BBC_Micro_rear.jpeg (rear), both public domain. The split is one tilted plane.
seam_front_z = 3.0;       // [estimate + choice] photo shows ~1 mm printed; 3.0 leaves a 1.4 mm lip above the floor
seam_rear_z  = 16.2;      // [estimate] ~0.8-0.86 H from the rear photo; kept >= 1 mm above the card aperture
corner_r     = 2.0;       // [estimate] vertical corner radius
lip_t        = 0.8;       // alignment lip on the lower shell: inner half of the wall...
lip_h        = 1.0;       // ...standing this far above the seam (upper shell has a matching groove)
lip_clear    = 0.15;      // groove clearance each side
seam_groove  = 0.4;       // decorative/shadow groove depth at the seam line
seam_groove_h = 0.6;      // ...and height
foot_h       = 2.0;       // [source-ish] 73 incl. feet - 66 body = 7 mm orig -> 2.0 printed
foot_w       = 14.0;      // [estimate] foot pad X
foot_d       = 5.0;       // [estimate] foot pad Y
// black rear connector panel + PSU plate, as recesses in the lower shell's rear wall
rp_x0 = 0.04 * W;  rp_x1 = 0.76 * W;   // [photo] connector panel spans ~4-74% of the width (widened to clear the card)
psu_x0 = 0.81 * W; psu_x1 = 0.96 * W;  // [photo] PSU plate ~81-96%
rp_z0  = 1.2;                         // [estimate] panel bottom above the base underside
rp_depth = 0.5;                       // recess depth (print a black inlay, or paint)
tab_w  = 8.0;             // front hook tabs (the front is too thin for a screw boss)
tab_t  = 1.0;
tab_up = 4.0;             // tab height above the seam
tab_bump = 0.5;           // catch bump that snaps into a pocket in the upper front wall

// ---------- Keyboard (R5 layout, R6 switch envelope) ----------
key_u       = 19.05 / SCALE;     // 5.443 mm pitch
kf_w        = 16.75 * key_u;     // [R5] key field width (CAPS LOCK -0.25u .. down-arrow 16.5u) = 91.17
kf_rows     = 6;                 // [R5] f-row + 5 rows
kf_d        = kf_rows * key_u;   // 32.66, measured along the slope
kf_front_s  = 8.5;               // [choice] front of key field, along slope from the front top edge
plate_t     = 1.6;               // keyboard plate thickness
key_gap     = 0.5;               // plate underside to switch top (stem/actuator space; K4 sets this)
switch_h    = 2.5;               // [R4/R6] tactile switch envelope height
kpcb_t      = 1.0;               // keyboard PCB thickness [R4]
kpcb_bot    = 1.0;               // allowance for parts on the keyboard PCB underside (TCA8418, LED expander)
kpcb_margin_end   = 8.0;         // extra PCB at left/right ends for mounting holes
kpcb_margin_edge  = 1.5;         // PCB beyond key field at front/rear
kb_plate_lip      = 1.5;         // plate overlaps the upper-shell opening by this much
// function-key strip holder behind f0-f9 (along slope). On the real case the perspex strip runs right
// up to the crease (~26 mm original), so it is derived: the plate rebate stops 0.2 mm short of the crease.
fstrip = well_end / cos(slope) - kb_plate_lip - 0.2 - (kf_front_s + kf_d);

// ---------- Carrier PCB + edge socket (R4, R7) ----------
standoff    = 1.5;        // [R4] floor top to carrier underside (THT tails trimmed to 0.5)
cpcb_t      = 1.6;
carrier_side_inset = 9.0; // [choice] carrier edge from the outer side faces (clears the case bosses)
carrier_front_y    = 28.0;// [derived, see checks] front edge: keeps the keyboard stack 1 mm above zone-B parts
carrier_topB_max   = 3.0; // [choice] max part height on carrier under the keyboard (zone B)

sock_h      = 8.88;       // [R7] housing height
sock_d      = 14.0;       // [R7] housing depth
sock_len    = 56.89;      // [R7] housing length
sock_cl     = 4.44;       // [R7] card centre-line above carrier top
sock_slot_d = 11.43;      // [R7] slot depth: card fully seated bottoms out here
sock_mouth_fp_y = 20.2;   // [R7] mouth line in footprint coords (carrier board edge)
sock_cy_y0  = -1.67;      // [R7] courtyard rear limit in footprint coords
sock_pin_cx = 49.53 / 2;  // pin-field centre from pad 1, footprint X
sock_tail_h = 6.1;        // [R7 make_step.py] tails above carrier behind the housing

// ---------- Card (micro:bit V2 envelope, R4) ----------
card_w   = 51.6;
card_d   = 42.0;
card_t   = 1.6;
card_top = 4.55;          // [source] buttons above PCB (front)
card_bot = 5.50;          // [source] battery JST below PCB (back)
usb_plug_w = 11.0;        // [estimate] micro-USB overmould, generous
usb_plug_h = 7.5;         // [estimate]
usb_cz_below = 1.4;       // [estimate] receptacle centre below card underside
usb_x_off  = 0;           // [estimate] plug centre offset from card centre (aperture allows +/-19.9)
card_aperture_margin = 0.5; // sliding fit each side in the back panel

// ---------- Fasteners (all M2) ----------
insert_od   = 3.2;        // [choice] M2 x 3 heat-set insert hole (check your insert's spec)
insert_len  = 3.0;
boss_od     = 5.5;
screw_clear = 2.4;        // M2 clearance hole
boss_inset  = wall + boss_od/2 + 0.5;   // boss centre from outer faces = 4.85
case_boss_y_mid = 48.0;   // [choice] mid-side bosses: behind the keyboard well, ahead of the socket
pcb_hole_d  = 2.2;        // M2 PCB mounting hole

// ---------- Monitor cable exit ----------
mon_exit_w = 12.0;        // [choice] fits an 8-10 way 1.0 mm FFC or a flat ribbon + 1 mm
mon_exit_d = 3.0;
mon_exit_cx = 95.0;       // right of the socket, over carrier zone A
mon_exit_cy = 55.0;       // E2: moved back from 50 so it clears the longer keyboard well + plate rebate

clear_min = 1.0;          // acceptance: >= 1 mm everywhere that matters
