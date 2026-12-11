"""Generate the 3 redistributable PDF reference manuals in ``testdata/manuals/``."""

from __future__ import annotations

import io
from pathlib import Path

import pymupdf  # type: ignore[import-not-found]
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
MANUALS_DIR = REPO_ROOT / "testdata" / "manuals"


def _write_pdf_pages(out_path: Path, pages: list[tuple[str, list[str], Image.Image | None]]) -> None:
    doc = pymupdf.open()
    for heading, lines, embedded_img in pages:
        page = doc.new_page(width=612, height=792)
        y = 56
        if heading:
            page.insert_text((50, y), heading, fontsize=14, fontname="helv")
            y += 28
        for line in lines:
            if y > 740:
                break
            font = "cour" if line.startswith("|") or line.startswith("   ") else "helv"
            size = 9.5 if font == "cour" else 10.5
            page.insert_text((50, y), line, fontsize=size, fontname=font)
            y += 16
        if embedded_img is not None:
            buf = io.BytesIO()
            embedded_img.save(buf, format="PNG")
            rect = pymupdf.Rect(50, max(y + 12, 90), 560, max(y + 260, 420))
            page.insert_image(rect, stream=buf.getvalue())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    doc.close()


def _make_interlock_diagram_png() -> Image.Image:
    """Create a clean raster wiring/interlock diagram image with minimal vector text."""
    img = Image.new("RGB", (900, 520), "white")
    draw = ImageDraw.Draw(img)
    boxes = [
        (40, 70, 260, 170, "GVL_Plant.bEStopActive"),
        (320, 70, 550, 170, "FB_Interlock (Tripped)"),
        (610, 70, 860, 170, "FB_Conveyor.bJammed"),
        (320, 290, 560, 390, "FB_Vfd (Overcurrent 0x7300)"),
        (610, 290, 860, 390, "HighLevelAlarm -> alarm_log"),
    ]
    for x1, y1, x2, y2, label in boxes:
        draw.rectangle([x1, y1, x2, y2], outline="black", width=3)
        draw.text((x1 + 14, y1 + 42), label, fill="black")
    draw.line([(260, 120), (320, 120)], fill="black", width=3)
    draw.line([(550, 120), (610, 120)], fill="black", width=3)
    draw.line([(435, 170), (435, 290)], fill="black", width=3)
    draw.line([(560, 340), (610, 340)], fill="black", width=3)
    return img


def build_fanuc_pdf() -> None:
    pages = [
        (
            "1 FANUC R-30iB Industrial Robot & Conveyor Cell Alarm Reference",
            [
                "Document ID: REF-R30IB-2026 | Applies to PlantLine Palletizer & Infeed Cell",
                "",
                "1.1 Scope & Safety Architecture",
                "This troubleshooting reference covers servo, teach-pendant, and PLC cell interface",
                "alarms raised on the R-30iB cell integrated with PlantLine_PLC (FB_AlarmManager,",
                "FB_Conveyor, and GVL_Alarms). Always verify physical gate safety and PLC emergency",
                "stop status (GVL_Plant.bEStopActive) before cycling servo power. See Section 3.2",
                "for encoder battery BZAL recovery and Section 4.1 for conveyor jam interlocks.",
            ],
            None,
        ),
        (
            "2 Servo & Encoder Fault Code Matrix",
            [
                "2.1 Primary Cell Alarm Table",
                "| Code     | Severity | Probable Cause                 | Recovery Action        |",
                "| SRVO-062 | Critical | Pulse coder BZAL battery low   | Replace 6V pack Sec 3.2|",
                "| SRVO-075 | Critical | Pulse not established (DTERR)  | Jog axis 1 rev Sec 3.3 |",
                "| SYST-045 | Major    | Infeed conveyor jam timeout    | Check FB_Conveyor S4.1 |",
                "| INTP-127 | Critical | Power loss mid-cycle in pallet | Cold start & re-home   |",
                "| HOST-218 | Warning  | ADS/MES telemetry socket drop  | Inspect alarm_log      |",
                "",
                "All critical faults assert PLC FaultCode word and increment GVL_Alarms.nActiveAlarmCount.",
                "See Section 3.2 for exact SRVO-062 mastering steps.",
            ],
            None,
        ),
        (
            "3 Servo Encoder Recovery Procedures",
            [
                "3.1 Pre-Check & Lockout Verification",
                "Confirm E-Stop loops are open (GVL_Plant.bEStopActive = TRUE) prior to opening cabinet.",
                "",
                "3.2 SRVO-062 BZAL Recovery & Zero-Position Mastering",
                "Symptom: SRVO-062 BZAL occurs when the robot APC backup voltage drops below 2.5V.",
                "Procedure:",
                "  1. Power ON controller while keeping robot inside safe zone.",
                "  2. Replace 4x D-cell alkaline batteries with controller power STILL ON.",
                "  3. Open System -> Master/Cal -> RES_PCA -> YES to clear pulse coder latch.",
                "  4. Jog witness marks into alignment and execute Quick Master + Calibrate.",
                "  5. Clear HMI FaultCode via FB_AlarmManager.AcknowledgeAll (GVL_Alarms.bGlobalAck).",
                "",
                "3.3 SRVO-075 Pulse Establishment",
                "Jog each flagged axis at least 15 degrees in JOINT mode until DTERR clears.",
            ],
            None,
        ),
        (
            "4 PLC Cell Interlocks & Infeed Synchronization",
            [
                "4.1 Conveyor Jam & Infeed Fault Handshake (SYST-045)",
                "When PRG_Infeed detects photo-eye blockage or FB_Conveyor asserts bJammed,",
                "the cell supervisor halts robot pick cycles and raises SYST-045.",
                "Troubleshooting path:",
                "  - Inspect FB_Sensor_Discrete debounce timer and VFD overload in FB_Vfd.",
                "  - Check InTouch HMI FaultCode tag and MySQL plant.alarm_log entry.",
                "  - See Section 2.1 for severity classification and Section 3.2 for reset rules.",
            ],
            None,
        ),
    ]
    _write_pdf_pages(MANUALS_DIR / "FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf", pages)


def build_conveyor_spec_pdf() -> None:
    pages = [
        (
            "1 PlantLine Conveyor & Infeed Control Functional Specification",
            [
                "System: PlantLine_PLC | Authoritative Functional Spec v2.4",
                "",
                "1.1 Modular Device Control Overview",
                "Conveyor lanes are driven by FB_Conveyor, coordinating FB_Sensor_Discrete (part detect),",
                "FB_Interlock (downstream trip latching), and FB_Vfd (variable-frequency drive ramp).",
                "PRG_Infeed schedules belt speed setpoints whenever GVL_Plant.bLineRunning is TRUE and",
                "GVL_Plant.bEStopActive is FALSE. See Section 2.2 for jam detection logic.",
            ],
            None,
        ),
        (
            "2 Interlock Logic & Jam Detection",
            [
                "2.1 Safety Permissives & FB_Interlock",
                "Every actuator enable bit passes through FB_Interlock.bTripped. Any active safety relay",
                "open or tank HighLevelAlarm from InTouch forces immediate decelerated coast.",
                "",
                "2.2 Conveyor Jam Detection (FB_Conveyor.bJammed)",
                "FB_Conveyor raises bJammed := fbVfd.stStatus.bFault AND fbSensor.bDetected.",
                "When latched, FB_AlarmManager logs an E_AlarmSeverity.Critical record to GVL_Alarms",
                "and notifies C# Plant.Control.Conveyor via ADS notification. See Section 3.1 for",
                "the optical safety-chain wiring diagram.",
            ],
            None,
        ),
        (
            "",
            [],
            _make_interlock_diagram_png(),
        ),
    ]
    _write_pdf_pages(MANUALS_DIR / "PlantLine_Conveyor_Functional_Spec.pdf", pages)


def build_beckhoff_pdf() -> None:
    pages = [
        (
            "1 Beckhoff TwinCAT 3 ADS & VFD Fieldbus Reference",
            [
                "Controller Target: TwinCAT PLC Runtime | Default ADS AMS Port: 851",
                "",
                "1.1 ADS Server Endpoints & Variable Symbols",
                "External supervisory apps (C# Conveyor host and R2-AI Live SITL Sandbox) connect over",
                "TCP/ADS Port 48898 targeting AMS NetId 127.0.0.1.1.1:851. Global symbols live under",
                "GVL_Plant, GVL_Alarms, GVL_Io, and GVL_Cip. See Section 2.1 for ADS error codes and",
                "Section 3.1 for FB_Vfd and FB_Pump drive fault registers.",
            ],
            None,
        ),
        (
            "2 Industrial Fieldbus Protocols (Modbus / OPC-UA / ADS)",
            [
                "2.1 Protocol Adapters (FB_ModbusClient & FB_OpcUaPublisher)",
                "FB_ModbusClient polls remote tank manifold registers 300001..400012 (matching InTouch",
                "PumpRunning, TankLevel, LineFlow, and FaultCode). FB_OpcUaPublisher exposes batch telemetry",
                "sourced from PRG_Filler and FB_Totalizer for MES batch insertion into batch and line.",
                "",
                "2.2 Common ADS Error Return Codes",
                "| ADS Code | Hex    | Symbolic Reason               | Action                     |",
                "| 1808     | 0x0710 | ADSERR_DEVICE_SYMBOLNOTFOUND  | Re-verify GVL symbol table |",
                "| 1861     | 0x0745 | ADSERR_CLIENT_SYNCTIMEOUT     | Check AMS route & runtime  |",
            ],
            None,
        ),
        (
            "3 Variable Frequency Drive (FB_Vfd) & Pump (FB_Pump) Diagnostics",
            [
                "3.1 Drive Fault Register Map",
                "FB_Vfd reports drive status word ST_MotorStatus. When over-current fault 0x7300 trips",
                "on an infeed belt or pump cavitation triggers 0x2220 on FB_Pump, stStatus.bFault becomes",
                "TRUE and PLC FaultCode writes the hex code to HMI. Clearing requires resolving mechanical",
                "binding and pulsing GVL_Alarms.bGlobalAck. See Section 2.1 for telemetry polling.",
            ],
            None,
        ),
    ]
    _write_pdf_pages(MANUALS_DIR / "Beckhoff_TwinCAT3_ADS_Drive_Manual.pdf", pages)


def main() -> None:
    build_fanuc_pdf()
    build_conveyor_spec_pdf()
    build_beckhoff_pdf()
    print("GENERATED_REFERENCE_PDFS_OK")


if __name__ == "__main__":
    main()
