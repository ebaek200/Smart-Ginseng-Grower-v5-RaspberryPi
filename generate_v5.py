#!/usr/bin/env python3
"""Smart Ginseng Grower v5 — KiCad 프로젝트 전체 생성
Raspberry Pi Zero 2W / Pi 3B+ HAT PCB (공통 1종)
회로도(.kicad_sch) + 프로젝트(.kicad_pro) + PCB(.kicad_pcb)
모든 부품에 풋프린트(패키지) 할당 포함

모델 명칭 규칙: SGG-{SMPS}{MCU}{CCTV}
  200/300: LED SMPS 용량 (GT200 200W / GT300 300W)
  E/R: MCU (E=ESP32-S3, R=Raspberry Pi)
  C: CCTV 웹캠 탑재 (없으면 미탑재)

R시리즈 (이 파일):
  SGG-200R:  Pi Zero 2W, GT200, 웹캠 없음
  SGG-200RC: Pi 3B+, GT200, 웹캠 3~4대
  SGG-300R:  Pi Zero 2W, GT300, 웹캠 없음 ← 기본 제품
  SGG-300RC: Pi 3B+, GT300, 웹캠 3~4대
PCB는 동일 1종, 조립 시 Pi 종류 + LED SMPS + 웹캠 유무로 모델 구분
"""
import uuid, json, os

BASE = "/Users/sybaek/sy-baek/easyeda/v5-raspberry-pi"
PRJ_NAME = "ginseng-grower-v5"

ROOT_UUID = "b2c3d4e5-f6a7-8901-bcde-f23456789012"

# ============================================================
# 그리드 스냅 (KiCad 회로도 기본 그리드 = 1.27mm)
# ============================================================
G = 1.27

def snap(v):
    """좌표를 1.27mm 그리드에 맞춤"""
    return round(round(v / G) * G, 2)

def uid():
    return str(uuid.uuid4())

# ============================================================
# 풋프린트 매핑
# ============================================================
FOOTPRINTS = {
    "RPi:Pi_Socket_2x20": "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical",
    "ADS1115:ADS1115_Module": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    "Q_NMOS:2N7002": "Package_TO_SOT_SMD:SOT-23",
    "D_SMD:1N4148W": "Diode_SMD:D_SOD-123",
    "Relay:G5LE_1": "Relay_THT:Relay_SPDT_Omron-G5LE-1",
    "DHT_Mod:DHT22_Module": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    "Device:LED": "LED_THT:LED_D3.0mm",
    "Device:R": "Resistor_SMD:R_0805_2012Metric",
    "Device:C": "Capacitor_SMD:C_0805_2012Metric",
    "Device:C_Polar": "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
    "Device:SW_Push": "Button_Switch_THT:SW_PUSH_6mm",
    "Device:Varistor": "Varistor:RV_Disc_D12mm_W4.2mm_P7.5mm",
    "SMPS_Mod:HLK_10M05": "Converter_ACDC:Converter_ACDC_Hi-Link_HLK-10Mxx",
    "IEC_C14:IEC_C14_Socket": "Connector_Molex:Molex_KK-254_AE-6410-05A_1x05_P2.54mm_Vertical",
    "Connector:Conn_01x03_Pin": "Connector_Molex:Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical",
    "Device:Buzzer": "Buzzer_Beeper:Buzzer_12x9.5RM7.6",
    "Connector:Conn_01x04_Pin": "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
}

# ============================================================
# 1. KiCad 프로젝트 파일 (.kicad_pro)
# ============================================================
def gen_project():
    proj = {
        "meta": {"filename": f"{PRJ_NAME}.kicad_pro", "version": 1},
        "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1}}},
        "schematic": {"drawing": {"default_line_thickness": 6.0}},
        "text_variables": {}
    }
    path = os.path.join(BASE, f"{PRJ_NAME}.kicad_pro")
    with open(path, "w") as f:
        json.dump(proj, f, indent=2)
    print(f"Project: {path}")

# ============================================================
# 2. KiCad 회로도 (.kicad_sch) — 풋프린트 포함
# ============================================================
def gen_schematic():
    lines = []
    pwr_n = [0]

    def pwr_ref():
        pwr_n[0] += 1
        return f"#PWR{pwr_n[0]:02d}"

    def add(s):
        lines.append(s)

    def wire(x1, y1, x2, y2):
        add(f'  (wire (pts (xy {snap(x1)} {snap(y1)}) (xy {snap(x2)} {snap(y2)})) (stroke (width 0) (type default)))')

    def label(name, x, y, angle=0):
        jst = "left" if angle == 0 else "right"
        add(f'  (label "{name}" (at {snap(x)} {snap(y)} {angle}) (effects (font (size 1.27 1.27)) (justify {jst})) (uuid "{uid()}"))')

    def power(lib_id, x, y, val):
        r = pwr_ref()
        sym_uuid = uid()
        sx, sy = snap(x), snap(y)
        add(f'''  (symbol (lib_id "{lib_id}") (at {sx} {sy} 0) (unit 1)
    (in_bom no) (on_board no) (dnp no) (uuid "{sym_uuid}")
    (property "Reference" "{r}" (at {sx} {sy-3} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "{val}" (at {sx} {sy-1.5} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at {sx} {sy+2} 0) (effects (font (size 1.27 1.27)) hide))
    (pin "1" (uuid "{uid()}"))
    (instances
      (project "{PRJ_NAME}"
        (path "/{ROOT_UUID}" (reference "{r}") (unit 1))
      )
    )
  )''')

    def text(txt, x, y, sz=1.5, bold=True):
        b = " bold" if bold else ""
        add(f'  (text "{txt}" (at {x} {y} 0) (effects (font (size {sz} {sz}){b}) (justify left)))')

    def comp(lib_id, x, y, rot, ref, val, npins, rx=None, ry=None, vx=None, vy=None, fp_override=None):
        fp = fp_override if fp_override else FOOTPRINTS.get(lib_id, "")
        sx, sy = snap(x), snap(y)
        rx = rx if rx is not None else x
        ry = ry if ry is not None else y - 12
        vx = vx if vx is not None else x
        vy = vy if vy is not None else y + 12
        pins = "\n    ".join(f'(pin "{i+1}" (uuid "{uid()}"))' for i in range(npins))
        rot_s = f" {rot}"
        sym_uuid = uid()
        add(f'''  (symbol (lib_id "{lib_id}") (at {sx} {sy}{rot_s}) (unit 1)
    (in_bom yes) (on_board yes) (dnp no) (uuid "{sym_uuid}")
    (property "Reference" "{ref}" (at {rx} {ry} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{val}" (at {vx} {vy} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {sx} {sy+2} 0) (effects (font (size 1.27 1.27)) hide))
    {pins}
    (instances
      (project "{PRJ_NAME}"
        (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))
      )
    )
  )''')

    # 0° rotation pin absolute position
    def pa(cx, cy, px, py):
        return (cx + px, cy - py)

    # --- Header ---
    add(f'''(kicad_sch
  (version 20231120)
  (generator "gen_v5_rpi")
  (generator_version "9.0")
  (uuid "{ROOT_UUID}")
  (paper "A3")
  (title_block
    (title "Smart Ginseng Grower v5 - Raspberry Pi HAT")
    (date "2026-04-19")
    (rev "5.0")
    (comment 1 "MCU: Raspberry Pi Zero 2W / Pi 3B+ (40-pin GPIO Header)")
    (comment 2 "Single PCB — SGG-200(Pi Zero 2W) / SGG-300(Pi 3B+) 조립 구분")
    (comment 3 "Designer: SY Baek  |  AC Input: IEC C14 (SW+Fuse+Indicator)")
  )''')

    # --- lib_symbols ---
    add('''
  (lib_symbols

    (symbol "RPi:Pi_Socket_2x20" (in_bom yes) (on_board yes)
      (property "Reference" "Pi1" (at 0 29.21 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Raspberry_Pi_40pin" (at 0 -29.21 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical" (at 0 -32 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Pi_Socket_2x20_0_1"
        (rectangle (start -12.7 27.94) (end 12.7 -27.94) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "Pi_Socket_2x20_1_1"
        (pin power_out line (at -15.24 25.4 0) (length 2.54) (name "3V3" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 25.4 180) (length 2.54) (name "***V" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 22.86 0) (length 2.54) (name "GPIO_XX/SDA1" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 22.86 180) (length 2.54) (name "***V" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 20.32 0) (length 2.54) (name "GPIO_XX/SCL1" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 20.32 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 17.78 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "7" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 17.78 180) (length 2.54) (name "GPIO_XX/TXD" (effects (font (size 1.27 1.27)))) (number "8" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -15.24 15.24 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "9" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 15.24 180) (length 2.54) (name "GPIO_XX/RXD" (effects (font (size 1.27 1.27)))) (number "10" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 12.7 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "11" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 12.7 180) (length 2.54) (name "GPIO_XX/PCM_CLK" (effects (font (size 1.27 1.27)))) (number "12" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 10.16 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "13" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 10.16 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "14" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 7.62 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "15" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 7.62 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "16" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at -15.24 5.08 0) (length 2.54) (name "3V3" (effects (font (size 1.27 1.27)))) (number "17" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 5.08 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "18" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 2.54 0) (length 2.54) (name "GPIO_XX/MOSI" (effects (font (size 1.27 1.27)))) (number "19" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 2.54 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "20" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 0 0) (length 2.54) (name "GPIO_XX/MISO" (effects (font (size 1.27 1.27)))) (number "21" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 0 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "22" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -2.54 0) (length 2.54) (name "GPIO_XX/SCLK" (effects (font (size 1.27 1.27)))) (number "23" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -2.54 180) (length 2.54) (name "GPIO_XX/CE0" (effects (font (size 1.27 1.27)))) (number "24" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -15.24 -5.08 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "25" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -5.08 180) (length 2.54) (name "GPIO_XX/CE1" (effects (font (size 1.27 1.27)))) (number "26" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -7.62 0) (length 2.54) (name "ID_SD" (effects (font (size 1.27 1.27)))) (number "27" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -7.62 180) (length 2.54) (name "ID_SC" (effects (font (size 1.27 1.27)))) (number "28" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -10.16 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "29" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 -10.16 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "30" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -12.7 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "31" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -12.7 180) (length 2.54) (name "GPIO_XX/PWM0" (effects (font (size 1.27 1.27)))) (number "32" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -15.24 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "33" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 15.24 -15.24 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "34" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -17.78 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "35" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -17.78 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "36" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -15.24 -20.32 0) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "37" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -20.32 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "38" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -15.24 -22.86 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "39" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at 15.24 -22.86 180) (length 2.54) (name "GPIO_XX" (effects (font (size 1.27 1.27)))) (number "40" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "ADS1115:ADS1115_Module" (in_bom yes) (on_board yes)
      (property "Reference" "U" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
      (property "Value" "ADS1115_Module" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "ADS1115_Module_0_1"
        (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "ADS1115_Module_1_1"
        (pin power_in line (at -10.16 5.08 0) (length 2.54) (name "VCC" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -10.16 2.54 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -10.16 0 0) (length 2.54) (name "SCL" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin bidirectional line (at -10.16 -2.54 0) (length 2.54) (name "SDA" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin input line (at 10.16 5.08 180) (length 2.54) (name "A0" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
        (pin input line (at 10.16 2.54 180) (length 2.54) (name "A1" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Q_NMOS:2N7002" (in_bom yes) (on_board yes)
      (property "Reference" "Q" (at 5.08 0 0) (effects (font (size 1.27 1.27))))
      (property "Value" "2N7002" (at 5.08 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Package_TO_SOT_SMD:SOT-23" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "2N7002_0_1"
        (rectangle (start -2.54 3.81) (end 3.81 -3.81) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "2N7002_1_1"
        (pin input line (at -5.08 0 0) (length 2.54) (name "G" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 2.54 -5.08 90) (length 1.27) (name "S" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 2.54 5.08 270) (length 1.27) (name "D" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "D_SMD:1N4148W" (pin_numbers hide) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "1N4148W" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Diode_SMD:D_SOD-123" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "1N4148W_0_1"
        (polyline (pts (xy -1.27 1.016) (xy -1.27 -1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.27 1.016) (xy -1.27 0) (xy 1.27 -1.016) (xy 1.27 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "1N4148W_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 3.81 0 180) (length 2.54) (name "K" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Relay:G5LE_1" (in_bom yes) (on_board yes)
      (property "Reference" "K" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
      (property "Value" "G5LE-1_5VDC" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Relay_THT:Relay_SPDT_Omron-G5LE-1" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "G5LE_1_0_1"
        (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "G5LE_1_1_1"
        (pin passive line (at -10.16 -2.54 0) (length 2.54) (name "Coil+" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -10.16 2.54 0) (length 2.54) (name "Coil-" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 10.16 -2.54 180) (length 2.54) (name "COM" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 10.16 0 180) (length 2.54) (name "NO" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 10.16 2.54 180) (length 2.54) (name "NC" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "DHT_Mod:DHT22_Module" (in_bom yes) (on_board yes)
      (property "Reference" "U" (at 0 5.08 0) (effects (font (size 1.27 1.27))))
      (property "Value" "DHT22" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "DHT22_Module_0_1"
        (rectangle (start -5.08 3.81) (end 5.08 -3.81) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "DHT22_Module_1_1"
        (pin power_in line (at -7.62 1.27 0) (length 2.54) (name "VCC" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin output line (at 7.62 1.27 180) (length 2.54) (name "DATA" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -7.62 -1.27 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "SMPS_Mod:HLK_10M05" (in_bom yes) (on_board yes)
      (property "Reference" "PS" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
      (property "Value" "HLK-10M05" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Converter_ACDC:Converter_ACDC_Hi-Link_HLK-10Mxx" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "HLK_10M05_0_1"
        (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "HLK_10M05_1_1"
        (pin input line (at -10.16 2.54 0) (length 2.54) (name "AC_L" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin input line (at -10.16 -2.54 0) (length 2.54) (name "AC_N" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at 10.16 2.54 180) (length 2.54) (name "+Vo" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at 10.16 -2.54 180) (length 2.54) (name "-Vo" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:Varistor" (pin_numbers hide) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "RV" (at 2.54 0 90) (effects (font (size 1.27 1.27))))
      (property "Value" "Varistor" (at 0 0 90) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Varistor:RV_Disc_D12mm_W4.2mm_P7.5mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Varistor_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "Varistor_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "IEC_C14:IEC_C14_Socket" (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 12.7 0) (effects (font (size 1.27 1.27))))
      (property "Value" "IEC_C14_SW_FUSE" (at 0 -12.7 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_Molex:Molex_KK-254_AE-6410-05A_1x05_P2.54mm_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "IEC_C14_Socket_0_1"
        (rectangle (start -10.16 10.16) (end 10.16 -10.16) (stroke (width 0.254) (type dash)) (fill (type background)))
        (text "PANEL ASS'Y" (at 0 8.89 0) (effects (font (size 1.0 1.0) bold)))
        (text "AC 220V" (at -3.81 5.08 0) (effects (font (size 0.8 0.8))))
        (text "FUSE (int)" (at -3.81 0 0) (effects (font (size 0.8 0.8))))
        (text "SW" (at -3.81 -5.08 0) (effects (font (size 0.8 0.8))))
      )
      (symbol "IEC_C14_Socket_1_1"
        (pin power_out line (at 12.7 5.08 180) (length 2.54) (name "L" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at 12.7 2.54 180) (length 2.54) (name "N" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 12.7 0 180) (length 2.54) (name "PE" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 12.7 -5.08 180) (length 2.54) (name "SW_1" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 12.7 -7.62 180) (length 2.54) (name "SW_2" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:LED" (pin_numbers hide) (in_bom yes) (on_board yes)
      (property "Reference" "LED" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "LED" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "LED_THT:LED_D3.0mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "LED_0_1"
        (polyline (pts (xy -1.27 1.016) (xy -1.27 -1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.27 1.016) (xy -1.27 0) (xy 1.27 -1.016) (xy 1.27 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "LED_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 3.81 0 180) (length 2.54) (name "K" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:R" (pin_numbers hide) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "R" (at 2.032 0 90) (effects (font (size 1.27 1.27))))
      (property "Value" "R" (at 0 0 90) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Resistor_SMD:R_0805_2012Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "R_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "R_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:C" (pin_numbers hide) (pin_names (offset 0.254)) (in_bom yes) (on_board yes)
      (property "Reference" "C" (at 0.635 2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "C" (at 0.635 -2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "Capacitor_SMD:C_0805_2012Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "C_0_1"
        (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
        (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
      )
      (symbol "C_1_1"
        (pin passive line (at 0 3.81 270) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -3.81 90) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:SW_Push" (pin_numbers hide) (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "SW_Push" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Button_Switch_THT:SW_PUSH_6mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "SW_Push_0_1"
        (circle (center -2.032 0) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))
        (circle (center 2.032 0) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 0 1.524) (xy 0 3.048)) (stroke (width 0) (type default)) (fill (type none)))
      )
      (symbol "SW_Push_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Connector:Conn_01x03_Pin" (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Conn_01x03_Pin" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_Molex:Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Conn_01x03_Pin_0_1"
        (rectangle (start -1.27 2.54) (end 1.27 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "Conn_01x03_Pin_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "Pin_1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -2.54 0) (length 2.54) (name "Pin_2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -5.08 0) (length 2.54) (name "Pin_3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Connector:Conn_01x04_Pin" (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 5.08 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Conn_01x04_Pin" (at 0 -7.62 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Conn_01x04_Pin_0_1"
        (rectangle (start -1.27 3.81) (end 1.27 -6.35) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "Conn_01x04_Pin_1_1"
        (pin passive line (at -3.81 2.54 0) (length 2.54) (name "Pin_1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 0 0) (length 2.54) (name "Pin_2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -2.54 0) (length 2.54) (name "Pin_3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -5.08 0) (length 2.54) (name "Pin_4" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Device:Buzzer" (in_bom yes) (on_board yes)
      (property "Reference" "BZ" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Buzzer" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Buzzer_Beeper:Buzzer_12x9.5RM7.6" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Buzzer_0_1"
        (rectangle (start -2.54 2.54) (end 2.54 -2.54) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "Buzzer_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "Connector:Screw_Terminal_01x03" (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Screw_Terminal_01x03" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "TerminalBlock:TerminalBlock_bornier-3_P5.08mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "Screw_Terminal_01x03_0_1"
        (rectangle (start -1.27 2.54) (end 1.27 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "Screw_Terminal_01x03_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "Pin_1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -2.54 0) (length 2.54) (name "Pin_2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -3.81 -5.08 0) (length 2.54) (name "Pin_3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "power:+5V" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))
      (property "Value" "+5V" (at 0 3.556 0) (effects (font (size 1.27 1.27))))
      (symbol "+5V_0_1"
        (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))
      )
      (symbol "+5V_1_1"
        (pin power_in line (at 0 0 90) (length 0) (name "+5V" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "power:+3V3" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))
      (property "Value" "+3V3" (at 0 3.556 0) (effects (font (size 1.27 1.27))))
      (symbol "+3V3_0_1"
        (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))
      )
      (symbol "+3V3_1_1"
        (pin power_in line (at 0 0 90) (length 0) (name "+3V3" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )

    (symbol "power:GND" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "#PWR" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) hide))
      (property "Value" "GND" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
      (symbol "GND_0_1"
        (polyline (pts (xy 0 0) (xy 0 -1.524) (xy 1.27 -1.524) (xy 0 -2.54) (xy -1.27 -1.524) (xy 0 -1.524)) (stroke (width 0) (type default)) (fill (type none)))
      )
      (symbol "GND_1_1"
        (pin power_in line (at 0 0 270) (length 0) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )

  )''')

    # =========== 섹션 라벨 ===========
    text("Smart Ginseng Grower v5 — Raspberry Pi HAT (SGG-200/300)", 70, 25, 3.0)
    text("=== POWER (IEC_C14 → MOV → SMPS → 5V) ===", 25, 45)
    text("=== Raspberry Pi 40-pin Socket ===", 95, 45)
    text("=== RELAY 1 (LED AC220V) ===", 210, 45)
    text("=== RELAY 2 (Motor AC220V) ===", 210, 108)
    text("=== RELAY 3 (예비) ===", 210, 168)
    text("=== ADS1115 ADC + SENSORS ===", 25, 155)
    text("=== DHT22 ===", 95, 155)
    text("=== BUZZER ===", 25, 208)
    text("=== CONTROLS (MODE SW + WDT LED + PWR LED) ===", 95, 208)

    # =========== POWER (J_IEC → RV1 → PS1 → 5VDC) ===========
    comp("IEC_C14:IEC_C14_Socket", 35, 60, 0, "J_IEC", "IEC_C14_SW_FUSE", 5, 35, 45, 35, 75)
    comp("Device:Varistor", 65, 60, 0, "RV1", "14D471", 2, 69, 60, 65, 60)
    comp("SMPS_Mod:HLK_10M05", 82, 60, 0, "PS1", "HLK-10M05", 4, 82, 48, 82, 72)
    comp("Device:C", 104, 60, 0, "C1", "100uF/16V", 2, 109, 57, 109, 63)
    comp("Device:C", 114, 60, 0, "C2", "***nF", 2, 119, 57, 119, 63)

    # --- J_IEC pin1 L → RV1 top → PS1 AC_L ---
    l_out = pa(35, 60, 12.7, 5.08)
    wire(l_out[0], l_out[1], 53, l_out[1])
    wire(53, l_out[1], 53, 52)
    wire(53, 52, 65, 52)
    wire(65, 56.19, 65, 52)
    ps_acl = pa(82, 60, -10.16, 2.54)
    wire(65, 52, ps_acl[0]-2.54, 52)
    wire(ps_acl[0]-2.54, 52, ps_acl[0]-2.54, ps_acl[1])
    wire(ps_acl[0]-2.54, ps_acl[1], ps_acl[0], ps_acl[1])

    # --- J_IEC pin2 N → RV1 bottom → PS1 AC_N ---
    n_out = pa(35, 60, 12.7, 2.54)
    wire(n_out[0], n_out[1], 53, n_out[1])
    wire(53, n_out[1], 53, 68)
    wire(53, 68, 65, 68)
    wire(65, 63.81, 65, 68)
    ps_acn = pa(82, 60, -10.16, -2.54)
    wire(65, 68, ps_acn[0]-2.54, 68)
    wire(ps_acn[0]-2.54, 68, ps_acn[0]-2.54, ps_acn[1])
    wire(ps_acn[0]-2.54, ps_acn[1], ps_acn[0], ps_acn[1])

    # --- J_IEC pin3 PE → 접지 라벨 ---
    pe = pa(35, 60, 12.7, 0)
    label("PE_EARTH", pe[0]+2.54, pe[1], 0)
    wire(pe[0], pe[1], pe[0]+2.54, pe[1])

    # --- J_IEC pin4,5 SW ---
    sw1 = pa(35, 60, 12.7, -5.08)
    label("AC_L_SW", sw1[0]+2.54, sw1[1], 0)
    wire(sw1[0], sw1[1], sw1[0]+2.54, sw1[1])
    sw2 = pa(35, 60, 12.7, -7.62)
    label("AC_L_SWITCHED", sw2[0]+2.54, sw2[1], 0)
    wire(sw2[0], sw2[1], sw2[0]+2.54, sw2[1])

    # --- PS1 +Vo → +5V rail → C1, C2 ---
    ps_vo = pa(82, 60, 10.16, 2.54)
    wire(ps_vo[0], ps_vo[1], 104, ps_vo[1]); wire(104, ps_vo[1], 104, 56.19)
    power("power:+5V", 104, 53, "+5V"); wire(104, 53, 104, 56.19)
    power("power:+5V", 114, 53, "+5V"); wire(114, 53, 114, 56.19)

    # --- PS1 -Vo → GND rail → C1, C2 ---
    ps_gnd = pa(82, 60, 10.16, -2.54)
    wire(ps_gnd[0], ps_gnd[1], 104, ps_gnd[1]); wire(104, ps_gnd[1], 104, 63.81)
    power("power:GND", 104, 67, "GND"); wire(104, 63.81, 104, 67)
    power("power:GND", 114, 67, "GND"); wire(114, 63.81, 114, 67)

    # =========== Raspberry Pi 40-pin Socket ===========
    M = 130   # Pi center X
    MY = 80   # Pi center Y
    comp("RPi:Pi_Socket_2x20", M, MY, 0, "Pi1", "Raspberry_Pi_40pin", 40, M, MY-32, M, MY+32)

    # Pi power connections (5V from SMPS → Pi pin2,4)
    # Pin2 (5V, right side, y offset 25.4) — 오른쪽으로 충분히 떨어뜨림
    p = pa(M, MY, 15.24, 25.4)
    wire(p[0], p[1], p[0]+7.62, p[1])
    wire(p[0]+7.62, p[1], p[0]+7.62, p[1]-7.62)
    power("power:+5V", p[0]+7.62, p[1]-7.62, "+5V")

    # Pin4 (5V, right side, y offset 22.86) — 더 오른쪽으로
    p = pa(M, MY, 15.24, 22.86)
    wire(p[0], p[1], p[0]+12.7, p[1])
    wire(p[0]+12.7, p[1], p[0]+12.7, p[1]-10.16)
    power("power:+5V", p[0]+12.7, p[1]-10.16, "+5V")

    # Pin1 (3V3, left side, y offset 25.4 — output from Pi regulator) — 왼쪽으로 떨어뜨림
    p = pa(M, MY, -15.24, 25.4)
    wire(p[0], p[1], p[0]-7.62, p[1])
    wire(p[0]-7.62, p[1], p[0]-7.62, p[1]-7.62)
    power("power:+3V3", p[0]-7.62, p[1]-7.62, "+3V3")

    # GND pins: 6,9,14,20,25,30,34,39 — 심볼을 핀에서 8~10mm 떨어뜨림
    gnd_right = [
        (15.24, 20.32),   # pin6
        (15.24, 10.16),   # pin14
        (15.24, 2.54),    # pin20
        (15.24, -10.16),  # pin30
        (15.24, -15.24),  # pin34
    ]
    for i, (px, py) in enumerate(gnd_right):
        p = pa(M, MY, px, py)
        ext = 7.62 + (i % 2) * 5.08  # 교차 길이로 겹침 방지
        wire(p[0], p[1], p[0]+ext, p[1])
        power("power:GND", p[0]+ext, p[1]+3.81, "GND"); wire(p[0]+ext, p[1], p[0]+ext, p[1]+3.81)

    gnd_left = [
        (-15.24, 15.24),  # pin9
        (-15.24, -5.08),  # pin25
        (-15.24, -22.86), # pin39
    ]
    for i, (px, py) in enumerate(gnd_left):
        p = pa(M, MY, px, py)
        ext = 7.62 + (i % 2) * 5.08
        wire(p[0], p[1], p[0]-ext, p[1])
        power("power:GND", p[0]-ext, p[1]+3.81, "GND"); wire(p[0]-ext, p[1], p[0]-ext, p[1]+3.81)

    # GPIO labels — 사용 핀만 연결 (라벨을 핀에서 충분히 떨어뜨림)
    # Left side (odd pins)
    left_gpio = [
        (22.86, "I2C_SDA"),     # pin3: GPIO_XX
        (20.32, "I2C_SCL"),     # pin5: GPIO_XX
        (17.78, "DHT_DATA"),    # pin7: GPIO_XX
        (12.7,  "WDT_LED"),     # pin11: GPIO_XX
        (7.62,  "MODE_SW"),     # pin15: GPIO_XX
        (-10.16, "RELAY1_DRV"), # pin29: GPIO_XX
        (-12.7, "RELAY2_DRV"),  # pin31: GPIO_XX
        (-15.24, "RELAY3_DRV"), # pin33: GPIO_XX
    ]
    for py, net in left_gpio:
        p = pa(M, MY, -15.24, py)
        label(net, p[0]-7.62, p[1], 180)
        wire(p[0]-7.62, p[1], p[0], p[1])

    # Right side (even pins): pin32=GPIO_XX(BUZZER)
    right_gpio = [
        (-12.7, "BUZZER_DRV"),  # pin32: GPIO_XX/PWM0
    ]
    for py, net in right_gpio:
        p = pa(M, MY, 15.24, py)
        label(net, p[0]+7.62, p[1], 0)
        wire(p[0], p[1], p[0]+7.62, p[1])

    # =========== RELAY CH1 (조명) ===========
    comp("Q_NMOS:2N7002", 225, 65, 0, "Q1", "2N7002", 3, 233, 63, 233, 67)
    comp("Device:R", 217, 75, 0, "R1", "***K", 2, 213, 75, 217, 75)
    comp("D_SMD:1N4148W", 237, 58, 270, "D1", "1N4148W", 2, 242, 58, 242, 61)
    comp("Relay:G5LE_1", 260, 65, 0, "K1", "G5LE-1_LED", 5, 260, 53, 260, 77)
    comp("Connector:Screw_Terminal_01x03", 290, 63, 0, "J2", "LED_AC_OUT", 3, 290, 55, 290, 73)

    # Q1 Gate ← RELAY1_DRV
    g = pa(225, 65, -5.08, 0); label("RELAY1_DRV", g[0]-2.54, g[1], 180); wire(g[0]-2.54, g[1], g[0], g[1])
    # R1 top → RELAY1_DRV (pulldown)
    label("RELAY1_DRV", 215, 71.19, 180); wire(215, 71.19, 217, 71.19)
    # R1 bot → GND
    power("power:GND", 217, 82, "GND"); wire(217, 78.81, 217, 82)
    # Q1 Source → GND
    power("power:GND", 227.54, 73.66, "GND"); wire(227.54, 70.08, 227.54, 73.66)
    # Q1 Drain → RLY1_N
    label("RLY1_N", 229.54, 59.92, 0); wire(227.54, 59.92, 229.54, 59.92)
    # D1
    label("RLY1_N", 239, 61.81, 0); wire(237, 61.81, 239, 61.81)
    power("power:+5V", 237, 51, "+5V"); wire(237, 51, 237, 54.19)
    # K1 Coil+ → +5V
    cp = pa(260, 65, -10.16, -2.54); power("power:+5V", cp[0]-3.81, cp[1]-3.81, "+5V")
    wire(cp[0]-3.81, cp[1]-3.81, cp[0]-3.81, cp[1]); wire(cp[0]-3.81, cp[1], cp[0], cp[1])
    # K1 Coil- → RLY1_N
    cm = pa(260, 65, -10.16, 2.54); label("RLY1_N", cm[0]-3.81, cm[1], 180); wire(cm[0]-3.81, cm[1], cm[0], cm[1])
    # K1 contacts → J2
    for tag, kpy, jpy in [("K1_COM",-2.54,0), ("K1_NO",0,-2.54), ("K1_NC",2.54,-5.08)]:
        kp = pa(260, 65, 10.16, kpy); label(tag, kp[0]+2.54, kp[1], 0); wire(kp[0], kp[1], kp[0]+2.54, kp[1])
        jp = pa(290, 63, -3.81, jpy); label(tag, jp[0]-2.54, jp[1], 180); wire(jp[0]-2.54, jp[1], jp[0], jp[1])

    # LED_RLY1: 릴레이 ON 표시 칩 LED
    comp("Device:R", 245, 56, 0, "R4", "***K", 2, 249, 56, 245, 56, fp_override="Resistor_SMD:R_0805_2012Metric")
    comp("Device:LED", 245, 64, 90, "LED_K1", "Red_0805", 2, 249, 64, 245, 64, fp_override="LED_SMD:LED_0805_2012Metric")
    power("power:+5V", 245, 49, "+5V"); wire(245, 49, 245, 52.19)
    wire(245, 59.81, 245, 60.19)
    label("RLY1_N", 247, 67.81, 0); wire(245, 67.81, 247, 67.81)

    # =========== RELAY CH2 (모터) ===========
    comp("Q_NMOS:2N7002", 225, 128, 0, "Q2", "2N7002", 3, 233, 126, 233, 130)
    comp("Device:R", 217, 138, 0, "R2", "***K", 2, 213, 138, 217, 138)
    comp("D_SMD:1N4148W", 237, 121, 270, "D2", "1N4148W", 2, 242, 121, 242, 124)
    comp("Relay:G5LE_1", 260, 128, 0, "K2", "G5LE-1_Motor", 5, 260, 116, 260, 140)
    comp("Connector:Screw_Terminal_01x03", 290, 126, 0, "J3", "Motor_AC_OUT", 3, 290, 118, 290, 136)

    g = pa(225, 128, -5.08, 0); label("RELAY2_DRV", g[0]-2.54, g[1], 180); wire(g[0]-2.54, g[1], g[0], g[1])
    label("RELAY2_DRV", 215, 134.19, 180); wire(215, 134.19, 217, 134.19)
    power("power:GND", 217, 145, "GND"); wire(217, 141.81, 217, 145)
    power("power:GND", 227.54, 136.52, "GND"); wire(227.54, 133.08, 227.54, 136.52)
    label("RLY2_N", 229.54, 122.92, 0); wire(227.54, 122.92, 229.54, 122.92)
    label("RLY2_N", 239, 124.81, 0); wire(237, 124.81, 239, 124.81)
    power("power:+5V", 237, 114, "+5V"); wire(237, 114, 237, 117.19)
    cp = pa(260, 128, -10.16, -2.54); power("power:+5V", cp[0]-3.81, cp[1]-3.81, "+5V")
    wire(cp[0]-3.81, cp[1]-3.81, cp[0]-3.81, cp[1]); wire(cp[0]-3.81, cp[1], cp[0], cp[1])
    cm = pa(260, 128, -10.16, 2.54); label("RLY2_N", cm[0]-3.81, cm[1], 180); wire(cm[0]-3.81, cm[1], cm[0], cm[1])
    for tag, kpy, jpy in [("K2_COM",-2.54,0), ("K2_NO",0,-2.54), ("K2_NC",2.54,-5.08)]:
        kp = pa(260, 128, 10.16, kpy); label(tag, kp[0]+2.54, kp[1], 0); wire(kp[0], kp[1], kp[0]+2.54, kp[1])
        jp = pa(290, 126, -3.81, jpy); label(tag, jp[0]-2.54, jp[1], 180); wire(jp[0]-2.54, jp[1], jp[0], jp[1])

    comp("Device:R", 245, 119, 0, "R5", "***K", 2, 249, 119, 245, 119, fp_override="Resistor_SMD:R_0805_2012Metric")
    comp("Device:LED", 245, 127, 90, "LED_K2", "Red_0805", 2, 249, 127, 245, 127, fp_override="LED_SMD:LED_0805_2012Metric")
    power("power:+5V", 245, 112, "+5V"); wire(245, 112, 245, 115.19)
    wire(245, 122.81, 245, 123.19)
    label("RLY2_N", 247, 130.81, 0); wire(245, 130.81, 247, 130.81)

    # =========== RELAY CH3 (예비) ===========
    comp("Q_NMOS:2N7002", 225, 188, 0, "Q3", "2N7002", 3, 233, 186, 233, 190)
    comp("Device:R", 217, 198, 0, "R3", "***K", 2, 213, 198, 217, 198)
    comp("D_SMD:1N4148W", 237, 181, 270, "D3", "1N4148W", 2, 242, 181, 242, 184)
    comp("Relay:G5LE_1", 260, 188, 0, "K3", "G5LE-1_SPARE", 5, 260, 176, 260, 200)
    comp("Connector:Screw_Terminal_01x03", 290, 186, 0, "J4", "SPARE_AC_OUT", 3, 290, 178, 290, 196)

    g = pa(225, 188, -5.08, 0); label("RELAY3_DRV", g[0]-2.54, g[1], 180); wire(g[0]-2.54, g[1], g[0], g[1])
    label("RELAY3_DRV", 215, 194.19, 180); wire(215, 194.19, 217, 194.19)
    power("power:GND", 217, 205, "GND"); wire(217, 201.81, 217, 205)
    power("power:GND", 227.54, 196.85, "GND"); wire(227.54, 193.08, 227.54, 196.85)
    label("RLY3_N", 229.54, 182.92, 0); wire(227.54, 182.92, 229.54, 182.92)
    label("RLY3_N", 239, 184.81, 0); wire(237, 184.81, 239, 184.81)
    power("power:+5V", 237, 174, "+5V"); wire(237, 174, 237, 177.19)
    cp = pa(260, 188, -10.16, -2.54); power("power:+5V", cp[0]-3.81, cp[1]-3.81, "+5V")
    wire(cp[0]-3.81, cp[1]-3.81, cp[0]-3.81, cp[1]); wire(cp[0]-3.81, cp[1], cp[0], cp[1])
    cm = pa(260, 188, -10.16, 2.54); label("RLY3_N", cm[0]-3.81, cm[1], 180); wire(cm[0]-3.81, cm[1], cm[0], cm[1])
    for tag, kpy, jpy in [("K3_COM",-2.54,0), ("K3_NO",0,-2.54), ("K3_NC",2.54,-5.08)]:
        kp = pa(260, 188, 10.16, kpy); label(tag, kp[0]+2.54, kp[1], 0); wire(kp[0], kp[1], kp[0]+2.54, kp[1])
        jp = pa(290, 186, -3.81, jpy); label(tag, jp[0]-2.54, jp[1], 180); wire(jp[0]-2.54, jp[1], jp[0], jp[1])

    comp("Device:R", 245, 179, 0, "R6", "***K", 2, 249, 179, 245, 179, fp_override="Resistor_SMD:R_0805_2012Metric")
    comp("Device:LED", 245, 187, 90, "LED_K3", "Red_0805", 2, 249, 187, 245, 187, fp_override="LED_SMD:LED_0805_2012Metric")
    power("power:+5V", 245, 172, "+5V"); wire(245, 172, 245, 175.19)
    wire(245, 182.81, 245, 183.19)
    label("RLY3_N", 247, 190.81, 0); wire(245, 190.81, 247, 190.81)

    # =========== ADS1115 ADC + SENSORS ===========
    comp("ADS1115:ADS1115_Module", 50, 170, 0, "U2", "ADS1115", 6, 50, 158, 50, 182)
    # VCC → +3V3
    v = pa(50, 170, -10.16, 5.08); power("power:+3V3", v[0]-3.81, v[1]-3.81, "+3V3")
    wire(v[0]-3.81, v[1]-3.81, v[0]-3.81, v[1]); wire(v[0]-3.81, v[1], v[0], v[1])
    # GND
    g = pa(50, 170, -10.16, 2.54); power("power:GND", g[0]-3.81, g[1]+3.81, "GND")
    wire(g[0]-3.81, g[1]+3.81, g[0]-3.81, g[1]); wire(g[0]-3.81, g[1], g[0], g[1])
    # SCL → I2C_SCL
    s = pa(50, 170, -10.16, 0); label("I2C_SCL", s[0]-2.54, s[1], 180); wire(s[0]-2.54, s[1], s[0], s[1])
    # SDA → I2C_SDA
    s = pa(50, 170, -10.16, -2.54); label("I2C_SDA", s[0]-2.54, s[1], 180); wire(s[0]-2.54, s[1], s[0], s[1])
    # A0 → TDS_SIG
    a = pa(50, 170, 10.16, 5.08); label("TDS_SIG", a[0]+2.54, a[1], 0); wire(a[0], a[1], a[0]+2.54, a[1])
    # A1 → TURB_SIG
    a = pa(50, 170, 10.16, 2.54); label("TURB_SIG", a[0]+2.54, a[1], 0); wire(a[0], a[1], a[0]+2.54, a[1])

    # J5: TDS/EC sensor (3-pin: VCC, GND, SIG)
    comp("Connector:Conn_01x03_Pin", 80, 165, 0, "J5", "TDS_EC_SENSOR", 3, 80, 157, 80, 175)
    j5_p1 = pa(80, 165, -3.81, 0); power("power:+5V", j5_p1[0]-3.81, j5_p1[1]-3.81, "+5V")
    wire(j5_p1[0]-3.81, j5_p1[1]-3.81, j5_p1[0]-3.81, j5_p1[1]); wire(j5_p1[0]-3.81, j5_p1[1], j5_p1[0], j5_p1[1])
    j5_p2 = pa(80, 165, -3.81, -2.54); power("power:GND", j5_p2[0]-3.81, j5_p2[1]+3.81, "GND")
    wire(j5_p2[0]-3.81, j5_p2[1]+3.81, j5_p2[0]-3.81, j5_p2[1]); wire(j5_p2[0]-3.81, j5_p2[1], j5_p2[0], j5_p2[1])
    j5_p3 = pa(80, 165, -3.81, -5.08); label("TDS_SIG", j5_p3[0]-2.54, j5_p3[1], 180); wire(j5_p3[0]-2.54, j5_p3[1], j5_p3[0], j5_p3[1])

    # J6: Turbidity sensor (3-pin: VCC, GND, SIG)
    comp("Connector:Conn_01x03_Pin", 80, 180, 0, "J6", "TURB_SENSOR", 3, 80, 172, 80, 190)
    j6_p1 = pa(80, 180, -3.81, 0); power("power:+5V", j6_p1[0]-3.81, j6_p1[1]-3.81, "+5V")
    wire(j6_p1[0]-3.81, j6_p1[1]-3.81, j6_p1[0]-3.81, j6_p1[1]); wire(j6_p1[0]-3.81, j6_p1[1], j6_p1[0], j6_p1[1])
    j6_p2 = pa(80, 180, -3.81, -2.54); power("power:GND", j6_p2[0]-3.81, j6_p2[1]+3.81, "GND")
    wire(j6_p2[0]-3.81, j6_p2[1]+3.81, j6_p2[0]-3.81, j6_p2[1]); wire(j6_p2[0]-3.81, j6_p2[1], j6_p2[0], j6_p2[1])
    j6_p3 = pa(80, 180, -3.81, -5.08); label("TURB_SIG", j6_p3[0]-2.54, j6_p3[1], 180); wire(j6_p3[0]-2.54, j6_p3[1], j6_p3[0], j6_p3[1])

    # =========== DHT22 ===========
    comp("DHT_Mod:DHT22_Module", 115, 170, 0, "U3", "DHT22", 3, 115, 160, 115, 180)
    v = pa(115, 170, -7.62, 1.27); power("power:+3V3", v[0]-3.81, v[1]-3.81, "+3V3")
    wire(v[0]-3.81, v[1]-3.81, v[0]-3.81, v[1]); wire(v[0]-3.81, v[1], v[0], v[1])
    g = pa(115, 170, -7.62, -1.27); power("power:GND", g[0]-3.81, g[1]+3.81, "GND")
    wire(g[0]-3.81, g[1]+3.81, g[0]-3.81, g[1]); wire(g[0]-3.81, g[1], g[0], g[1])
    d = pa(115, 170, 7.62, 1.27); label("DHT_DATA", d[0]+2.54, d[1], 0); wire(d[0], d[1], d[0]+2.54, d[1])
    # R7: DHT22 풀업 10K
    comp("Device:R", 132, 162, 0, "R7", "***K", 2, 136, 162, 132, 162)
    power("power:+3V3", 132, 155, "+3V3"); wire(132, 155, 132, 158.19)
    label("DHT_DATA", 134.62, 165.81, 0); wire(132, 165.81, 134.62, 165.81)

    # =========== BUZZER (Q4 + R8 + BZ1) ===========
    comp("Q_NMOS:2N7002", 40, 228, 0, "Q4", "2N7002", 3, 48, 226, 48, 230)
    comp("Device:R", 32, 238, 0, "R8", "***K", 2, 28, 238, 32, 238)
    comp("Device:Buzzer", 42.54, 218, 0, "BZ1", "Active_Buzzer", 2, 47, 218, 42.54, 218)
    g = pa(40, 228, -5.08, 0); label("BUZZER_DRV", g[0]-2.54, g[1], 180); wire(g[0]-2.54, g[1], g[0], g[1])
    label("BUZZER_DRV", 30, 234.19, 180); wire(30, 234.19, 32, 234.19)
    power("power:GND", 32, 245, "GND"); wire(32, 241.81, 32, 245)
    power("power:GND", 42.54, 236.66, "GND"); wire(42.54, 233.08, 42.54, 236.66)
    wire(42.54, 222.92, 42.54, 223.08)
    power("power:+5V", 42.54, 210, "+5V"); wire(42.54, 210, 42.54, 212.92)

    # =========== CONTROLS (MODE SW + WDT LED + PWR LED) ===========
    # SW1: MODE 버튼 (GPIO_XX)
    comp("Device:SW_Push", 115, 220, 0, "SW1", "MODE", 2, 115, 214, 115, 224)
    s1 = pa(115, 220, -5.08, 0); label("MODE_SW", s1[0]-2.54, s1[1], 180); wire(s1[0]-2.54, s1[1], s1[0], s1[1])
    s2 = pa(115, 220, 5.08, 0); power("power:GND", s2[0]+3.81, s2[1], "GND"); wire(s2[0], s2[1], s2[0]+3.81, s2[1])
    # R12: MODE 풀업 10K
    comp("Device:R", 105, 213, 0, "R12", "***K", 2, 101, 213, 105, 213)
    power("power:+3V3", 105, 206, "+3V3"); wire(105, 206, 105, 209.19)
    label("MODE_SW", 103, 216.81, 180); wire(103, 216.81, 105, 216.81)

    # R10: WDT LED (GPIO_XX → R10 330Ω → LED1 Green → GND)
    comp("Device:R", 145, 218, 0, "R10", "330", 2, 149, 218, 145, 218, fp_override="Resistor_SMD:R_0805_2012Metric")
    label("WDT_LED", 143, 214.19, 180); wire(143, 214.19, 145, 214.19)
    comp("Device:LED", 145, 226, 0, "LED1", "Green", 2, 149, 226, 145, 226)
    wire(145, 221.81, 145, 222.19)
    power("power:GND", 145, 233, "GND"); wire(145, 229.81, 145, 233)

    # R11 + LED2: 전원 표시 LED (+5V → R11 1K → LED2 Blue → GND)
    comp("Device:R", 165, 218, 0, "R11", "***K", 2, 169, 218, 165, 218, fp_override="Resistor_SMD:R_0805_2012Metric")
    power("power:+5V", 165, 211, "+5V"); wire(165, 211, 165, 214.19)
    comp("Device:LED", 165, 226, 0, "LED2", "Blue_PWR", 2, 169, 226, 165, 226)
    wire(165, 221.81, 165, 222.19)
    power("power:GND", 165, 233, "GND"); wire(165, 229.81, 165, 233)

    # =========== DSI LCD CONNECTOR (옵션) ===========
    text("=== DSI LCD (4.3in/7in 옵션) ===", 170, 208)
    # J_LCD: 4핀 커넥터 (5V, GND, I2C_SDA, I2C_SCL) — LCD 전원+터치 I2C 패스스루
    # DSI 영상 신호는 Pi 보드 15핀 FPC 리본 직결 (PCB 미경유)
    comp("Connector:Conn_01x04_Pin", 185, 228, 0, "J_LCD", "DSI_LCD_4P", 4, 185, 220, 185, 240,
         fp_override="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical")
    # Pin1: +5V (LCD 백라이트 전원)
    jl = pa(185, 228, -3.81, 2.54)
    power("power:+5V", jl[0]-5, jl[1]-5, "+5V"); wire(jl[0]-5, jl[1]-5, jl[0]-5, jl[1]); wire(jl[0]-5, jl[1], jl[0], jl[1])
    # Pin2: GND
    jl2 = pa(185, 228, -3.81, 0)
    power("power:GND", jl2[0]-5, jl2[1]+5, "GND"); wire(jl2[0]-5, jl2[1]+5, jl2[0]-5, jl2[1]); wire(jl2[0]-5, jl2[1], jl2[0], jl2[1])
    # Pin3: I2C_SDA (터치 컨트롤러)
    jl3 = pa(185, 228, -3.81, -2.54)
    label("I2C_SDA", jl3[0]-7, jl3[1], 180); wire(jl3[0]-7, jl3[1], jl3[0], jl3[1])
    # Pin4: I2C_SCL (터치 컨트롤러)
    jl4 = pa(185, 228, -3.81, -5.08)
    label("I2C_SCL", jl4[0]-7, jl4[1], 180); wire(jl4[0]-7, jl4[1], jl4[0], jl4[1])
    # 참고 텍스트
    text("DSI 영상: Pi FPC 리본 직결", 175, 242, 0.8, False)
    text("터치 I2C: ADS1115와 버스 공유", 175, 244, 0.8, False)

    # =========== DECOUPLING CAPS ===========
    text("=== DECOUPLING CAPS ===", 25, 250)
    decap_data = [
        (30,  "C3",  "C4",  "+5V",  "Pi1 5V"),
        (50,  "C5",  "C6",  "+3V3", "U2 ADS1115"),
        (70,  "C7",  "C8",  "+3V3", "U3 DHT22"),
    ]
    dy = 265
    for dx, ref_e, ref_c, rail, lbl in decap_data:
        plib = "power:+5V" if rail == "+5V" else "power:+3V3"
        comp("Device:C", dx, dy, 0, ref_e, "***uF", 2, dx+4, dy-2, dx+4, dy+2)
        power(plib, dx, dy-7, rail); wire(dx, dy-7, dx, dy-3.81)
        power("power:GND", dx, dy+7, "GND"); wire(dx, dy+3.81, dx, dy+7)
        if ref_c:
            comp("Device:C", dx+10, dy, 0, ref_c, "***nF", 2, dx+14, dy-2, dx+14, dy+2)
            power(plib, dx+10, dy-7, rail); wire(dx+10, dy-7, dx+10, dy-3.81)
            power("power:GND", dx+10, dy+7, "GND"); wire(dx+10, dy+3.81, dx+10, dy+7)
        text(lbl, dx-2, dy+10, 1.0, False)

    # =========== Close ===========
    add(")")

    path = os.path.join(BASE, f"{PRJ_NAME}.kicad_sch")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Schematic: {path} ({len(lines)} lines, PWR={pwr_n[0]})")

# ============================================================
# 3. KiCad PCB 파일 (.kicad_pcb) — v4 동일 120x80mm
# ============================================================
def gen_pcb():
    """120x80mm 보드 아웃라인 (v4와 동일 외곽)"""
    pcb = f'''(kicad_pcb
  (version 20240108)
  (generator "gen_v5_pcb")
  (generator_version "9.0")
  (general
    (thickness 1.6)
    (legacy_teardrops no)
  )
  (paper "A4")
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user "B.Mask")
    (39 "F.Mask" user "F.Mask")
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (44 "Edge.Cuts" user)
  )
  (setup
    (pad_to_mask_clearance 0)
    (allow_soldermask_bridges_in_footprints no)
    (pcbplotparams
      (layerselection 0x00010fc_ffffffff)
      (plot_on_all_layers_selection 0x0000000_00000000)
    )
  )
  (net 0 "")
  (net 1 "+5V")
  (net 2 "GND")
  (net 3 "+3V3")
  (net 4 "RELAY1_DRV")
  (net 5 "RELAY2_DRV")
  (net 6 "RELAY3_DRV")
  (net 7 "RLY1_N")
  (net 8 "RLY2_N")
  (net 9 "RLY3_N")
  (net 10 "I2C_SDA")
  (net 11 "I2C_SCL")
  (net 12 "DHT_DATA")
  (net 13 "MODE_SW")
  (net 14 "WDT_LED")
  (net 15 "BUZZER_DRV")
  (net 16 "TDS_SIG")
  (net 17 "TURB_SIG")
  (net 18 "K1_COM")
  (net 19 "K1_NO")
  (net 20 "K1_NC")
  (net 21 "K2_COM")
  (net 22 "K2_NO")
  (net 23 "K2_NC")
  (net 24 "K3_COM")
  (net 25 "K3_NO")
  (net 26 "K3_NC")
  (net 27 "AC_L")
  (net 28 "AC_N")
  (net 29 "PE_EARTH")

  (gr_poly
    (pts
      (xy 24 85) (xy 24 49) (xy 54 19) (xy 244 19) (xy 274 49) (xy 274 85)
    )
    (stroke (width 0.1) (type solid))
    (fill no)
    (layer "Edge.Cuts")
    (uuid "{uid()}")
  )
  (gr_circle
    (center 44 39)
    (end 44 36.5)
    (stroke (width 0.1) (type default))
    (fill no)
    (layer "Edge.Cuts")
    (uuid "{uid()}")
  )
  (gr_circle
    (center 254 39)
    (end 254 36.5)
    (stroke (width 0.1) (type default))
    (fill no)
    (layer "Edge.Cuts")
    (uuid "{uid()}")
  )

  (gr_text "Smart Ginseng Grower v5 - RPi HAT" (at 149 80.5) (layer "F.SilkS")
    (effects (font (size 2 2) (thickness 0.3)))
    (uuid "{uid()}")
  )
)
'''
    path = os.path.join(BASE, f"{PRJ_NAME}.kicad_pcb")
    with open(path, "w", encoding="utf-8") as f:
        f.write(pcb)
    print(f"PCB: {path}")

# ============================================================
# 실행
# ============================================================
if __name__ == "__main__":
    gen_project()
    gen_schematic()
    gen_pcb()
    print(f"\n=== 완료 ===")
    print(f"프로젝트: {BASE}/{PRJ_NAME}.kicad_pro")
    print(f"회로도:   {BASE}/{PRJ_NAME}.kicad_sch")
    print(f"PCB:      {BASE}/{PRJ_NAME}.kicad_pcb")
    print(f"\n부품 목록 (49개):")
    print(f"  전원: J_IEC, RV1, PS1, C1, C2")
    print(f"  MCU: Pi1 (2x20 소켓)")
    print(f"  릴레이 CH1: Q1, R1, R4, D1, K1, LED_K1, J2")
    print(f"  릴레이 CH2: Q2, R2, R5, D2, K2, LED_K2, J3")
    print(f"  릴레이 CH3: Q3, R3, R6, D3, K3, LED_K3, J4")
    print(f"  센서: U2(ADS1115), U3(DHT22), R7, J5(TDS), J6(탁도)")
    print(f"  부저: Q4, R8, BZ1")
    print(f"  LED/SW: R10, LED1(WDT), R11, LED2(PWR), SW1, R12")
    print(f"  LCD: J_LCD (DSI LCD 4P 커넥터, 옵션)")
    print(f"  디커플링: C3~C8")
    print(f"  PCB 넷: 29개")
