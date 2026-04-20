// v5 뚜껑 + Waveshare 7" HDMI LCD (C) WSH-11199
// ================================================
// Boxco BC-AGS-192810 뚜껑: 280 x 190 x 30mm
// LCD: 164.9 x 107.0 x 8mm (Active: 154.2 x 85.9mm)
// v4 대비 삭제: FND창 x3, IR홀, LED홀 1개
// v5 유지: LCD 개구부, LED x2 (WDT+전원), MODE 버튼, ASS'Y x4
//
// 조정: lcd_x, lcd_y, lcd_rot 수정 → F5 미리보기
// ================================================

// --- 뚜껑 기본 치수 (Boxco BC-AGS-192810 PDF) ---
box_x = 280;
box_y = 190;
box_z = 100;
wall  = 3;
lid_h = 30;
lid_top = 3;
fillet = 12.5;

overlap_h = 8;
lip_w     = 3;
skirt_w   = 2;
inner_fillet = fillet - wall;  // 9.5

lid_z = box_z - lid_h;  // 70
ceil_z = lid_z + lid_h - lid_top;  // 97

// ASS'Y 나사 (210x120 간격)
assy_pitch_x = 210;
assy_pitch_y = 120;
assy_inset_x = (box_x - assy_pitch_x) / 2;  // 35
assy_inset_y = (box_y - assy_pitch_y) / 2;   // 35
assy_d = 5.5;

// --- LCD 파라미터 (Waveshare 7" HDMI LCD (C) WSH-11199) ---
lcd_body_w = 164.9;    // 전체 폭
lcd_body_h = 107.0;    // 전체 높이
lcd_body_t = 8.0;      // 두께
lcd_active_w = 154.2;  // 액티브 영역 폭
lcd_active_h = 85.9;   // 액티브 영역 높이

// --- 조정 파라미터 ---
lcd_x = 140;    // LCD 중심 X (뚜껑 중앙 = 140)
lcd_y = 95;     // LCD 중심 Y (뚜껑 중앙 = 95)
lcd_rot = 0;    // Z축 회전 (0 또는 90)

// --- LED 위치 ---
led1_x = 85;    // WDT LED
led1_y = 60;
led2_x = 115;   // POWER LED
led2_y = 60;

// --- MODE 버튼 ---
mode_x = 185;
mode_y = 60;

// --- 개구부 ---
cut_margin = 1.0;
cut_w = lcd_active_w + cut_margin * 2;  // ~97mm
cut_h = lcd_active_h + cut_margin * 2;  // ~56mm

$fn = 48;

// ============================================================
// 둥근 모서리 박스
// ============================================================
module rounded_box(sx, sy, sz, r) {
    hull() {
        for (x = [r, sx-r])
            for (y = [r, sy-r])
                translate([x, y, 0])
                    cylinder(h=sz, r=r);
    }
}

// ============================================================
// v5 LID (FND/IR/LED3 삭제, LCD 개구부 + LED2 + MODE + ASS'Y만)
// ============================================================
module v5_lid() {
    color([0.80, 0.82, 0.80, 0.7])
    translate([0, 0, lid_z])
    difference() {
        union() {
            // 뚜껑 외벽 (30mm)
            rounded_box(box_x, box_y, lid_h, fillet);
            // 스커트 (본체와 맞물림)
            translate([wall, wall, -overlap_h])
                difference() {
                    rounded_box(box_x - wall*2, box_y - wall*2, overlap_h, inner_fillet);
                    translate([skirt_w, skirt_w, -1])
                        rounded_box(box_x - wall*2 - skirt_w*2, box_y - wall*2 - skirt_w*2, overlap_h + 2, inner_fillet - skirt_w);
                }
        }
        // 내부 비우기 (상판 lid_top=3mm 남김)
        translate([wall, wall, -1])
            rounded_box(box_x - wall*2, box_y - wall*2, lid_h - lid_top + 1, fillet);

        // ===== LCD 개구부 =====
        translate([lcd_x - cut_w/2, lcd_y - cut_h/2, -1])
            cube([cut_w, cut_h, lid_h + 2]);

        // ===== WDT LED (∅3.2mm) =====
        translate([led1_x, led1_y, -1])
            cylinder(h=lid_h + 2, d=3.2);

        // ===== POWER LED (∅3.2mm) =====
        translate([led2_x, led2_y, -1])
            cylinder(h=lid_h + 2, d=3.2);

        // ===== MODE 푸시버튼 (∅12.5mm) =====
        translate([mode_x, mode_y, -1])
            cylinder(h=lid_h + 2, d=12.5);

        // ===== ASS'Y 나사홀 x4 (M5) =====
        for (ax = [assy_inset_x, box_x - assy_inset_x])
            for (ay = [assy_inset_y, box_y - assy_inset_y])
                translate([ax, ay, -1])
                    cylinder(h=lid_h + 2, d=assy_d);
    }
}

// ============================================================
// RENDER
// ============================================================

// 뚜껑
v5_lid();

// LCD 모듈 (뚜껑 내면에 매달림)
color([0.15, 0.20, 0.25, 0.9])
translate([lcd_x, lcd_y, ceil_z])
    rotate([0, 0, lcd_rot])
        translate([-lcd_body_w/2, -lcd_body_h/2, -lcd_body_t])
            cube([lcd_body_w, lcd_body_h, lcd_body_t]);

// LCD 액티브 영역 (밝은 파랑)
color([0.3, 0.5, 0.9, 0.8])
translate([lcd_x, lcd_y, ceil_z + 0.1])
    rotate([0, 0, lcd_rot])
        translate([-lcd_active_w/2, -lcd_active_h/2, 0])
            cube([lcd_active_w, lcd_active_h, 0.3]);

// HDMI + micro-USB 커넥터 영역 (주황)
color([0.95, 0.55, 0.15, 0.6])
translate([lcd_x, lcd_y, ceil_z - lcd_body_t])
    rotate([0, 0, lcd_rot])
        translate([-lcd_body_w/2 - 5, -20, 0])
            cube([5, 40, lcd_body_t]);

// 개구부 가이드 (빨강 윤곽)
color("Red", 0.5)
translate([lcd_x - cut_w/2, lcd_y - cut_h/2, lid_z + lid_h + 0.1])
    difference() {
        cube([cut_w, cut_h, 0.5]);
        translate([1, 1, -0.5])
            cube([cut_w-2, cut_h-2, 2]);
    }

// LED 마커
color([0.2, 0.8, 0.3, 1])
translate([led1_x, led1_y, lid_z + lid_h]) sphere(d=4);   // WDT (녹)

color([0.2, 0.4, 0.9, 1])
translate([led2_x, led2_y, lid_z + lid_h]) sphere(d=4);   // POWER (청)

// MODE 버튼 마커 (주황)
color([0.95, 0.55, 0.15, 1])
translate([mode_x, mode_y, lid_z + lid_h]) sphere(d=13);

// ASS'Y 나사 마커 (빨강)
color([0.9, 0.2, 0.2, 0.8])
for (ax = [assy_inset_x, box_x - assy_inset_x])
    for (ay = [assy_inset_y, box_y - assy_inset_y])
        translate([ax, ay, lid_z + lid_h]) cylinder(h=1, d=8);

// 치수 라벨
color([1, 1, 0, 1])
translate([lcd_x, lcd_y + cut_h/2 + 8, lid_z + lid_h + 1])
    linear_extrude(0.3)
        text(str("LCD 7in ", lcd_body_w, " x ", lcd_body_h),
             size=5, halign="center",
             font="Liberation Sans:style=Bold");

color([1, 0.3, 0.2, 1])
translate([lcd_x, lcd_y + cut_h/2 + 2, lid_z + lid_h + 1])
    linear_extrude(0.3)
        text(str("CUT ", cut_w, " x ", cut_h),
             size=4, halign="center",
             font="Liberation Sans:style=Bold");

color([0.95, 0.75, 0.1, 1])
translate([box_x/2, 12, lid_z + lid_h + 1])
    linear_extrude(0.3)
        text("Smart Ginseng Grower v5", size=6, halign="center",
             font="Liberation Sans:style=Bold");
