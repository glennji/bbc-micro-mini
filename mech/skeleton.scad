// BBC Micro Mini - case skeleton (E1 / GLE-233)
// Master layout: wedge, walls, part split, keyboard plane, carrier keep-in,
// socket + card volume, rear card aperture, USB plug, monitor cable exit, bosses.
// It is a skeleton: parts are blocky on purpose. E2-E6 add the detail.
//
// Usage (or just run build.py):
//   openscad skeleton.scad                       -> coloured assembly preview
//   openscad -D 'mode="section"' skeleton.scad   -> assembly cut at the card centre
//   openscad -D 'mode="exploded"' skeleton.scad  -> layers pulled apart
//   openscad -D 'mode="lower"' -o lower.stl skeleton.scad   (also upper/back/plate)
//   openscad -D 'mode="report"' -o r.echo skeleton.scad     (numbers for build.py)

include <params.scad>

mode = "assembly";
$fn = 40;

// ================= Derived datums (all in the case frame) =================
function z_top(y) = y <= well_end ? front_h + y * tan(slope) : H;
floor_top = wall;
top_inner = H - wall;
s_end     = well_end / cos(slope);       // slope length from front top edge to well end

// Carrier + socket. The card is fully seated with its USB edge at the back
// panel's inner face, so the card fixes the socket, and the socket fixes the carrier.
z_cb       = floor_top + standoff;        // carrier underside
z_ct       = z_cb + cpcb_t;               // carrier top (socket datum, Z = 0 in R7's STEP)
card_r_y   = D - back_t;                  // card rear (USB) edge
card_f_y   = card_r_y - card_d;           // card finger edge
mouth_y    = card_f_y + sock_slot_d;      // socket mouth = carrier rear board edge (R7 overhang)
sock_b_y   = mouth_y - sock_d;            // housing rear face
pad1_y     = mouth_y - sock_mouth_fp_y;   // footprint Y = 0 row
sock_cy_y  = mouth_y - (sock_mouth_fp_y - sock_cy_y0);   // courtyard edge nearest the keyboard
card_cx    = W / 2;
card_x0    = card_cx - card_w / 2;
card_cl_z  = z_ct + sock_cl;
card_bot_z = card_cl_z - card_t / 2;      // card underside
card_env_top = card_cl_z + card_t / 2 + card_top;
card_env_bot = card_bot_z - card_bot;
sock_x0    = card_cx - sock_len / 2;

usb_cz = card_bot_z - usb_cz_below;
usb_x0 = card_cx + usb_x_off - usb_plug_w / 2;
usb_z0 = usb_cz - usb_plug_h / 2;

ap_x0 = card_x0 - card_aperture_margin;
ap_x1 = card_x0 + card_w + card_aperture_margin;
ap_z0 = floor_top;                         // aperture runs down to the floor top (USB plug clearance)
ap_z1 = card_env_top + card_aperture_margin;

carrier_x0 = carrier_side_inset;
carrier_x1 = W - carrier_side_inset;
carrier_holes = [[carrier_x0 + 3, carrier_front_y + 3], [carrier_x1 - 3, carrier_front_y + 3],
                 [carrier_x0 + 3, mouth_y - 3],         [carrier_x1 - 3, mouth_y - 3]];

// Keyboard, in the slope frame: u = case X, s = distance up the slope from the
// front top edge, d = depth below the outer top surface (normal to the slope).
kf_x0   = (W - kf_w) / 2;
kf_s0   = kf_front_s;
kf_s1   = kf_s0 + kf_d;
open_x0 = kf_x0 - 1;  open_x1 = kf_x0 + kf_w + 1;
open_s0 = kf_s0 - 1;  open_s1 = kf_s1 + fstrip;
kpcb_x0 = kf_x0 - kpcb_margin_end;   kpcb_x1 = kf_x0 + kf_w + kpcb_margin_end;
kpcb_s0 = kf_s0 - kpcb_margin_edge;  kpcb_s1 = kf_s1 + kpcb_margin_edge;
kpcb_holes = [[kpcb_x0 + 3, kpcb_s0 + 3], [kpcb_x1 - 3, kpcb_s0 + 3],
              [kpcb_x0 + 3, kpcb_s1 - 3], [kpcb_x1 - 3, kpcb_s1 - 3]];
d_ptop  = plate_t + key_gap + switch_h;        // keyboard PCB top, below the surface
d_stack = d_ptop + kpcb_t + kpcb_bot;          // bottom of the keyboard envelope
// slope frame (s, d) -> case (y, z)
function sl(s, d) = [s * cos(slope) + d * sin(slope), front_h + s * sin(slope) - d * cos(slope)];
// lowest z of the keyboard envelope at case depth y (plane, valid over the PCB)
function kb_bot_z(y) = z_top(y) - d_stack / cos(slope);
kpcb_rear_y = sl(kpcb_s1, 0)[0];
kpcb_front  = sl(kpcb_s0, d_stack);
kpcb_corner = sl(kpcb_s1, d_ptop + kpcb_t);    // rear-bottom edge of the keyboard PCB (nearest the socket)
// distance in the YZ section from point p to a block occupying y >= ymin, z <= zmax
function ydist(p, ymin, zmax) = norm([max(0, ymin - p[0]), max(0, p[1] - zmax)]);

case_bosses = [[boss_inset, case_boss_y_mid], [W - boss_inset, case_boss_y_mid],
               [boss_inset, D - back_t - boss_od/2 - 0.5], [W - boss_inset, D - back_t - boss_od/2 - 0.5]];

// The carrier can't go further forward than this without its zone-B parts
// coming within clear_min of the keyboard envelope.
carrier_front_min = (z_ct + carrier_topB_max + clear_min - front_h + d_stack / cos(slope)) / tan(slope);

// ================= Clearance checks (acceptance: all >= clear_min) =================
checks = [
  ["card+parts to top wall",            top_inner - card_env_top],
  ["card+parts (JST) to floor",         card_env_bot - floor_top],
  ["card edge to side wall",            card_x0 - wall],
  ["socket top to top wall",            top_inner - (z_ct + sock_h)],
  ["socket courtyard to keyboard PCB (Y)", sock_cy_y - kpcb_rear_y],
  ["socket tails to keyboard PCB corner", ydist(kpcb_corner, sock_cy_y, z_ct + sock_tail_h)],
  ["socket housing to keyboard PCB corner", ydist(kpcb_corner, sock_b_y, z_ct + sock_h)],
  ["USB plug to aperture bottom",       usb_z0 - ap_z0],
  ["USB plug to aperture top",          ap_z1 - (usb_z0 + usb_plug_h)],
  ["USB plug to aperture sides",        min(usb_x0 - ap_x0, ap_x1 - (usb_x0 + usb_plug_w))],
  ["keyboard envelope to floor",        kpcb_front[1] - floor_top],
  ["keyboard envelope to front wall",   kpcb_front[0] - wall],
  ["keyboard PCB end to side wall",     kpcb_x0 - wall],
  ["keyboard envelope to carrier zone-B parts", kb_bot_z(carrier_front_y) - (z_ct + carrier_topB_max)],
  ["carrier underside to floor",        z_cb - floor_top - 0.5],   // 0.5 = trimmed THT tails
  ["carrier edge to case boss",         carrier_x0 - (boss_inset + boss_od/2)],
  ["keyboard opening to case boss (X)", open_x0 - kb_plate_lip - (boss_inset + boss_od/2)],
  ["monitor exit to card (X)",          (mon_exit_cx - mon_exit_w/2) - (card_x0 + card_w)],
];

// ================= Geometry helpers =================
module wedge(inset = 0, x0 = 0, x1 = W) {
  translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0)
    offset(delta = -inset)
      polygon([[0, 0], [D, 0], [D, H], [well_end, H], [0, front_h]]);
}
module in_slope() { translate([0, 0, front_h]) rotate([slope, 0, 0]) children(); }
// box in the slope frame: u (x), s range, depth range below the surface
module sbox(x0, x1, s0, s1, d0, d1) { in_slope() translate([x0, s0, -d1]) cube([x1 - x0, s1 - s0, d1 - d0]); }
module zcyl(x, y, z0, z1, d) { translate([x, y, z0]) cylinder(d = d, h = z1 - z0); }

// ================= Parts =================
module shell_raw() {
  difference() {
    wedge();
    wedge(wall, wall, W - wall);
    translate([-1, D - back_t, -1]) cube([W + 2, back_t + 2, H + 2]);   // back panel is its own part
  }
}

module lower_shell() {
  difference() {
    union() {
      intersection() { shell_raw(); translate([-1, -1, -1]) cube([W + 2, D + 2, split_z + 1]); }
      for (b = case_bosses) zcyl(b[0], b[1], 0, split_z, boss_od);
      for (h = carrier_holes) zcyl(h[0], h[1], 0, z_cb, 4.5);           // carrier standoffs
    }
    for (b = case_bosses) { zcyl(b[0], b[1], -1, split_z + 1, screw_clear); zcyl(b[0], b[1], -1, 1.2, 4.2); }
    for (h = carrier_holes) { zcyl(h[0], h[1], -1, z_cb + 1, screw_clear); zcyl(h[0], h[1], -1, 1.2, 4.2); }
  }
}

module upper_shell() {
  difference() {
    union() {
      intersection() { shell_raw(); translate([-1, -1, split_z]) cube([W + 2, D + 2, H]); }
      for (b = case_bosses) zcyl(b[0], b[1], split_z, top_inner + 0.01, boss_od);
      // keyboard PCB bosses hang from the sloped top
      for (h = kpcb_holes) sbox(h[0] - boss_od/2, h[0] + boss_od/2, h[1] - boss_od/2, h[1] + boss_od/2, wall - 0.01, d_ptop);
    }
    for (b = case_bosses) zcyl(b[0], b[1], split_z - 1, split_z + insert_len + 0.5, insert_od);
    for (h = kpcb_holes) sbox(h[0] - insert_od/2, h[0] + insert_od/2, h[1] - insert_od/2, h[1] + insert_od/2, d_ptop - insert_len - 0.5, d_ptop + 1);
    sbox(open_x0, open_x1, open_s0, open_s1, -1, wall + 1);                                  // keyboard opening
    sbox(open_x0 - kb_plate_lip, open_x1 + kb_plate_lip, open_s0 - kb_plate_lip, open_s1 + kb_plate_lip, -1, plate_t / 2); // plate rebate
    translate([mon_exit_cx - mon_exit_w/2, mon_exit_cy - mon_exit_d/2, top_inner - 1]) cube([mon_exit_w, mon_exit_d, wall + 2]);
  }
}

module back_panel() {
  difference() {
    intersection() { wedge(); translate([-1, D - back_t, -1]) cube([W + 2, back_t + 1, H + 2]); }
    translate([ap_x0, D - back_t - 1, ap_z0]) cube([ap_x1 - ap_x0, back_t + 2, ap_z1 - ap_z0]);
  }
}

module kb_plate() {
  sbox(open_x0 + 0.15, open_x1 - 0.15, open_s0 + 0.15, open_s1 - 0.15, 0, plate_t);
  sbox(open_x0 - kb_plate_lip + 0.15, open_x1 + kb_plate_lip - 0.15,
       open_s0 - kb_plate_lip + 0.15, open_s1 + kb_plate_lip - 0.15, 0, plate_t / 2);
}

// ================= Internal volumes (not printed) =================
module carrier_pcb() {
  difference() {
    translate([carrier_x0, carrier_front_y, z_cb]) cube([carrier_x1 - carrier_x0, mouth_y - carrier_front_y, cpcb_t]);
    for (h = carrier_holes) zcyl(h[0], h[1], z_cb - 1, z_ct + 1, pcb_hole_d);
  }
}
module socket() {
  translate([sock_x0, sock_b_y, z_ct]) cube([sock_len, sock_d, sock_h]);
  translate([sock_x0 + 3.2, sock_cy_y, z_ct]) cube([49.53 + 1, sock_b_y - sock_cy_y, sock_tail_h]);  // tails
}
module card()       { translate([card_x0, card_f_y, card_bot_z]) cube([card_w, card_d, card_t]); }
module card_env()   { translate([card_x0, card_f_y + sock_slot_d, card_env_bot]) cube([card_w, card_d - sock_slot_d, card_env_top - card_env_bot]); }
module usb_plug()   { translate([usb_x0, card_r_y + 0.5, usb_z0]) cube([usb_plug_w, 25, usb_plug_h]); }
module kb_stack() {
  sbox(kf_x0, kf_x0 + kf_w, kf_s0, kf_s1, plate_t + key_gap, plate_t + key_gap + switch_h);   // switches
  sbox(kpcb_x0, kpcb_x1, kpcb_s0, kpcb_s1, d_ptop, d_ptop + kpcb_t);                           // PCB
  sbox(kpcb_x0 + 8, kpcb_x1 - 8, kpcb_s0 + 2, kpcb_s1 - 2, d_ptop + kpcb_t, d_stack);          // underside parts allowance
}

// e > 0 pulls the layers apart (exploded view); e = 0 is the assembled case.
module assembly(e = 0) {
  color("tan")          lower_shell();
  translate([0, 0, 3 * e]) color("wheat")        upper_shell();
  translate([0, e, e])     color("saddlebrown")  back_panel();
  translate([0, 0, 4 * e]) color("dimgray")      kb_plate();
  translate([0, 0, e]) {
    color("green")        carrier_pcb();
    color("black")        socket();
    color("darkgreen")    card();
    color("lime", 0.25)   card_env();
    color("silver")       usb_plug();
  }
  translate([0, 0, 2 * e]) color("royalblue")    kb_stack();
}

// ================= Report for build.py =================
module report() {
  vals = [
    ["scale", SCALE], ["W", W], ["D", D], ["H", H], ["front_h", front_h], ["well_end", well_end], ["slope", slope],
    ["wall", wall], ["back_t", back_t], ["split_z", split_z], ["floor_top", floor_top], ["top_inner", top_inner],
    ["z_cb", z_cb], ["z_ct", z_ct], ["card_r_y", card_r_y], ["card_f_y", card_f_y], ["mouth_y", mouth_y],
    ["sock_b_y", sock_b_y], ["sock_h", sock_h], ["sock_tail_h", sock_tail_h], ["sock_cy_y", sock_cy_y], ["pad1_y", pad1_y],
    ["sock_x0", sock_x0], ["sock_len", sock_len], ["pin_cx", card_cx], ["pin_half", sock_pin_cx],
    ["card_cx", card_cx], ["card_x0", card_x0], ["card_w", card_w], ["card_bot_z", card_bot_z], ["card_t", card_t],
    ["card_env_top", card_env_top], ["card_env_bot", card_env_bot], ["sock_slot_d", sock_slot_d],
    ["usb_z0", usb_z0], ["usb_plug_h", usb_plug_h], ["usb_x0", usb_x0], ["usb_plug_w", usb_plug_w],
    ["ap_x0", ap_x0], ["ap_x1", ap_x1], ["ap_z0", ap_z0], ["ap_z1", ap_z1],
    ["carrier_x0", carrier_x0], ["carrier_x1", carrier_x1], ["carrier_front_y", carrier_front_y],
    ["carrier_front_min", carrier_front_min], ["carrier_topB_max", carrier_topB_max], ["carrier_holes", carrier_holes],
    ["pcb_hole_d", pcb_hole_d], ["kf_x0", kf_x0], ["kf_w", kf_w], ["kf_s0", kf_s0], ["kf_s1", kf_s1], ["key_u", key_u],
    ["open_x0", open_x0], ["open_x1", open_x1], ["open_s0", open_s0], ["open_s1", open_s1], ["kb_plate_lip", kb_plate_lip],
    ["kpcb_x0", kpcb_x0], ["kpcb_x1", kpcb_x1], ["kpcb_s0", kpcb_s0], ["kpcb_s1", kpcb_s1], ["kpcb_holes", kpcb_holes],
    ["plate_t", plate_t], ["key_gap", key_gap], ["switch_h", switch_h], ["kpcb_t", kpcb_t], ["kpcb_bot", kpcb_bot],
    ["d_ptop", d_ptop], ["d_stack", d_stack], ["s_end", s_end], ["kpcb_rear_y", kpcb_rear_y],
    ["case_bosses", case_bosses], ["boss_od", boss_od], ["insert_od", insert_od],
    ["mon_exit", [mon_exit_cx, mon_exit_cy, mon_exit_w, mon_exit_d]], ["clear_min", clear_min],
  ];
  for (v = vals) echo(str("@V ", v[0], "=", v[1]));
  for (c = checks) echo(str("@C ", c[0], "=", c[1]));
  // bounding boxes of the printed parts (X, Y, Z extents)
  echo(str("@B lower shell=", [W, D - back_t, split_z]));
  echo(str("@B upper shell=", [W, D - back_t, H - split_z]));
  echo(str("@B back panel=", [W, back_t, H]));
  echo(str("@B keyboard plate=", [open_x1 - open_x0 + 2 * kb_plate_lip, (open_s1 - open_s0 + 2 * kb_plate_lip), plate_t]));
}

assert(carrier_front_y >= carrier_front_min, str("carrier_front_y must be >= ", carrier_front_min));
assert(D - kpcb_rear_y >= 51.4, "R4: keyboard PCB rear edge must be >= 51.4 mm from the rear face");

if (mode == "report") report();
else if (mode == "assembly") assembly();
else if (mode == "exploded") assembly(e = 18);
// the cutting block's colour becomes the colour of the cut faces in a full render
else if (mode == "section") intersection() { assembly(); color("lightcoral") translate([-1, -1, -1]) cube([card_cx + 1, D + 30, H + 10]); }
else if (mode == "lower") lower_shell();
else if (mode == "upper") upper_shell();
else if (mode == "back") back_panel();
else if (mode == "plate") kb_plate();
