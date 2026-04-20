// v5 PCB + Boxco 인클로저 공간배치 확인
// translate/rotate 조정하며 확인

color("green", 0.9)
    translate([0, 0, 0])
        import("abc222_lite.stl");

color("gray", 0.4)
    translate([0, 0, 0])
        import("enclosure-boxco_lite.stl");
