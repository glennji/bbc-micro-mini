// BBC Micro Mini - keyboard feel-test jig + keycaps for C&K KMR2 (R6 / GLE-217)
// No electrics: drop KMR2 switches into the pockets, sit a cap on each and feel the click
// at the real 1:3.5 pitch, with the real row stagger and one 2 u key for the rocking test.
//
//   openscad -D 'mode="jig"'  -o out/feeltest-jig.stl  feeltest.scad
//   openscad -D 'mode="caps"' -o out/feeltest-caps.stl feeltest.scad   (print top face down)
//   openscad feeltest.scad                                             -> assembled preview
//
// Tags as in mech/params.scad: [source] datasheet, [estimate] check with calipers, [choice] tweak freely.

mode = "assembly";

U        = 19.05 / 3.5;   // 5.443 mm pitch (mech/params.scad key_u)
cap_gap  = 0.5;           // [choice] same as keyboard/layout.py CAP_GAP
cap_inset = 0.55;         // [choice] top face this much smaller than the base, each side
cap_h    = 2.5;           // [choice] cap height
nub_d    = 1.2;           // [choice] presses the actuator only
nub_h    = 0.6;           // [choice] keeps the cap's underside clear of the switch body

sw_l = 4.2;  sw_w = 2.8;  // [source] KMR2 body
sw_lead_l = 4.6;          // [source] across the SMD leads
sw_h = 1.9;               // [source] overall height to the actuator top
pocket_clear = 0.15;      // [choice] each side; FDM holes print small
pocket_d = 1.0;           // [choice] how far the switch sinks into the jig
jig_t    = 2.0;
jig_margin = 2.5;
eject_d  = 1.6;           // through-hole under each pocket: push the switch out with a pin

// The test patch: Q W E R / A S D F + a 2 u key / Z X C V, at R5 x-positions (key units from ESCAPE).
keys = [
  [1.5,  0, 1], [2.5,  0, 1], [3.5,  0, 1], [4.5,  0, 1],
  [1.75, 1, 1], [2.75, 1, 1], [3.75, 1, 1], [4.75, 1, 1], [5.75, 1, 2],
  [2.25, 2, 1], [3.25, 2, 1], [4.25, 2, 1], [5.25, 2, 1],
];
x_min = 1.5;  x_max = 7.75;  rows = 3;

function kc(k) = [(k[0] - x_min + k[2] / 2) * U + jig_margin, (rows - 1 - k[1] + 0.5) * U + jig_margin];

module jig() {
  difference() {
    cube([(x_max - x_min) * U + 2 * jig_margin, rows * U + 2 * jig_margin, jig_t]);
    for (k = keys) translate(kc(k)) {
      translate([0, 0, jig_t - pocket_d + 0.01 / 2])
        cube([sw_lead_l + 2 * pocket_clear, sw_w + 2 * pocket_clear, pocket_d + 0.01], center = true);
      cylinder(d = eject_d, h = 3 * jig_t, center = true, $fn = 24);
    }
  }
}

module cap(w_u = 1) {
  b = [w_u * U - cap_gap, U - cap_gap];
  t = [b[0] - 2 * cap_inset, b[1] - 2 * cap_inset];
  hull() {
    translate([-b[0] / 2, -b[1] / 2, 0]) cube([b[0], b[1], 0.01]);
    translate([-t[0] / 2, -t[1] / 2, cap_h - 0.01]) cube([t[0], t[1], 0.01]);
  }
  translate([0, 0, -nub_h]) cylinder(d = nub_d, h = nub_h + 0.01, $fn = 24);
}

// Print plate: one cap per key plus 4 spare 1 u, upside down (top face on the bed).
module caps_plate() {
  n = len(keys) + 4;
  for (i = [0 : n - 1]) {
    w = i < len(keys) ? keys[i][2] : 1;
    translate([(i % 6) * (2.2 * U) + w * U / 2, floor(i / 6) * (1.5 * U), cap_h]) rotate([180, 0, 0]) cap(w);
  }
}

module switch_dummy() {
  color("silver") translate([-sw_l / 2, -sw_w / 2, 0]) cube([sw_l, sw_w, sw_h - 0.4]);
  color("#444") cylinder(d = 1.6, h = sw_h, $fn = 24);
}

if (mode == "jig") jig();
else if (mode == "caps") caps_plate();
else {
  color("#e6dcc3") jig();
  for (k = keys) translate([each kc(k), jig_t - pocket_d]) {
    switch_dummy();
    color("#3b2a22") translate([0, 0, sw_h + nub_h]) cap(k[2]);
  }
}
