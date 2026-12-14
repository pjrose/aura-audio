# Audio Front Panel — PCB & Firmware Engineering Specification

**Project:** HDMI eARC / XR18 receiver appliance · Front-panel controller (AFP-01)  
**Revision:** 0.1 — design input / agent handoff · 2026-12-13  
**Status:** Requirements and proposed architecture, not an electrically or mechanically validated PCB.  
**Priority:** Reliability > mechanical feel > serviceability > clean layout > cost/size.

## 1. Assignment and definition of done

Design a complete, manufacturable KiCad carrier PCB and associated firmware for the receiver's physical control interface. Use the parts already purchased wherever practical. The result must be suitable for a family living-room appliance: a large smooth volume knob, readable white OLED, and a single standby button. No screen menus or computer interaction should be necessary for normal use. The front panel is a USB peripheral; it does not carry audio, decode HDMI, directly control amplifiers, or replace the XR18.

Deliver editable design files, not merely a diagram or generated Gerbers. Perform independent schematic, footprint, layout, power and mechanical reviews before declaring any manufacturing package ready. Iterate until all non-hardware gates pass. Hardware-dependent gates must remain explicitly pending until measured. Do not order boards or parts or modify purchased modules without the owner's authorization. Work locally in the supplied repository; preserve unrelated work and avoid destructive changes.

### System context / hard constraints

- Host: NXP FRDM-IMX8MPLUS, running Linux. The FRDM USB-A host port is intended for the front panel; the USB-C data port is reserved for the XR18 in host mode; USB-C PD is separate power input. Validate the actual port assignments on hardware. [S7]
- Host communicates with XR18 via OSC over Ethernet. The XR18 handles mixing, speaker routing and analog outputs; two TPA3255EVMs and powered sub remain unchanged. TV is LG C9, eARC + CEC mandatory for the overall receiver. The host's audio pipeline is intended to produce at least discrete 5.1 PCM over USB to XR18; that is NOT a front-panel development task.
- Front panel plugs into the FRDM with the same short USB-A-to-C data cable as the M5Stack Dial. USB device class CDC ACM, not USB host, MIDI, audio, PD, wireless or network. No separate external supply in normal operation.
- Host owns the authoritative volume, mute, standby and eARC status, reconciled with XR18. Panel sends intentions and displays confirmed state. CEC, web UI and external mixer changes all update the panel. Never bypass host gain limits or issue direct mixer commands from MCU.
- The front panel must be optional: unplugging, rebooting or crashing it must not interrupt playback, mixer operation, CEC or the web UI. Host cannot wait for this peripheral to boot.
- M5Stack Dial is a useful independent firmware/protocol test client and interim panel, not part of AFP-01 hardware.

## 2. Purchased parts / procurement control

Assume the owner purchased the BOM proposed in the preceding conversation. Inventory actual labels, quantities and revisions (photos/calipers if available). Do not assert physical verification from a web listing. Use exact parts by default; report necessary additions and substitutions separately.

| Ref. | Part / MPN | Qty | Intended use / qualification |
|---|---|---:|---|
| ENC1 | Bourns EM14A0D-C24-L064N | 1 | 64 PPR optical encoder, axial pins, no detents, no push switch, 1/4 in flatted shaft [S1] |
| DISP1 | Newhaven NHD-3.12-25664UCW2 | 1 | White 256×64 SSD1322 OLED module, 89.2×44 mm, 1×20 header [S2] |
| U1 | Raspberry Pi Pico 2, SC1631 | 1 | RP2350 module, bare version assumed; inspect if headers already fitted [S3] |
| U2 | Nexperia 74LVC2G17GV,125 | 1 | Dual Schmitt buffer, 5 V tolerant inputs, 3.3 V supply, SOT457/TSOP6 [S4] |
| U3 | TI TPS22918DBVR | 1 | Soft-start load switch for OLED boost rail, SOT-23-6 [S5] |
| SW1 | Omron B3F-4055 | 1 | Momentary tactile switch; front-panel actuator/plunger required, verify dimensions [S6] |
| J_DISP | Samtec SSW-120-01-G-S-LL | 1 | 20-position single-row socket; confirm stack, orientation and mating length |
| J_DISP_MATE | Samtec TSW-120-07-G-S | 1 | Matching 20-position header; confirm solder tail / insertion depth |
| KNOB1 | 50 mm aluminum knob, 1/4 in bore | 1 | Actual vendor/MPN unknown; verify bore, set screw, depth, mass and balance |
| HW | M3 chassis hardware, suitable OLED fasteners, button actuator, cable | as needed | OLED board hole size is 2.5 mm nominal; do not force M3 through it |

**New parts required for the carrier USB-C interface:** select an in-production USB 2.0 Type-C receptacle with through-hole shell anchors and accessible footprint; 2 × 5.1 kΩ 1% CC resistors; low-capacitance USB ESD array; VBUS protection and bypass parts as appropriate; decoupling, pull resistors, configuration jumpers, test pads, and power components from Section 4. Example candidates: GCT USB4105 family / USBLC6-2SC6 family (not preapproved; verify exact variant, rating, footprint and availability). Encoder regulated supply may require additional IC/passives. Provide manufacturer/distributor links and purchase quantity for the delta BOM; do not silently substitute parts or claim tariff-free inventory.

## 3. Architecture and MCU integration

```
FRDM USB-A host -- A-to-C cable -- J_USB (USB-C UFP, 5 V)
                                      | D+/D- / VBUS / GND
                            +---------v----------+
                            | Pico 2 (RP2350)    |---- SPI ---- OLED module
                            | USB CDC / PIO      |---- GPIO --- standby switch
                            | watchdog           |---- GPIO --- optional status LED
                            +---------^----------+
                                      | A/B, 3.3 V
                          74LVC2G17 <- optical encoder (regulated 5 V)

VBUS --> Pico 2 VBUS pin, existing diode/regulator --> 3V3 logic
     --> qualified 5 V encoder rail --> ENC1
     --> TPS22918 soft-start switch --> OLED BC_VDD (5 V)
```

### USB-C on the carrier, without discarding the purchased Pico 2

The Pico 2 has a Micro-USB connector. Retain it as an SMT module on the carrier and use its manufacturer-documented USB test pads for the carrier USB-C receptacle. [S3] Prefer castellated assembly using the official surface-mount geometry, including underside TP1/TP2/TP3 contacts and USB shell clearance/paste lands. Use the official land pattern and stencil recommendations; verify with a 1:1 print and mechanical model. Confirm Pico 2 exact revision and TP mapping from official files, not Pico W or Pico 1 drawings.

| Signal | Pico 2 connection |
|---|---|
| USB D− | TP2 |
| USB D+ | TP3 |
| USB return | TP1 and board GND |
| Host VBUS | Module pin 40, VBUS (through selected protection arrangement) |
| VSYS | Module pin 39, existing power chain; do not tie directly to VBUS to bypass on-board diode |
| 3.3 V output | Module pin 36, 3V3(OUT), for light logic loads only |
| BOOTSEL | TP6 and/or on-module button, subject to official pinout |
| RUN | Module pin 30, recovery reset access |
| SWD | SWDIO, SWCLK, GND via native pads/header; verify revision geometry |

Never connect two active USB hosts to the module and carrier concurrently; D+/D− and VBUS are shared. The native Micro-USB connector must be physically inaccessible or explicitly blocked/labeled after assembly. Do not provide an external cutout for it. Keep carrier USB-C accessible for BOOTSEL UF2 recovery. Inspect USB native socket stub length; demonstrate link reliability at full speed (12 Mb/s) on both connector orientations. If an already-headered Pico 2 cannot be mounted reliably with underside pads, stop and document alternatives: qualified short internal USB harness using an appropriate compliant interface, or a USB-C RP2350 module with approved BOM change. Do not use improvised loose USB wires, a parallel external Micro-USB port, or a nonstandard Type-C extension as the released design.

### Proposed GPIO map (agent may change with documented pin-map revision)

| Pico GPIO | Role |
|---|---|
| GP2, GP3 | Encoder A, B after U2 (adjacent for PIO quadrature) |
| GP14 | Standby button, external pull-up, active low |
| GP15 | Optional low-current status LED, DNP by default |
| GP16 | OLED D/C |
| GP17 | OLED /CS, software GPIO |
| GP18 | SPI0 SCK |
| GP19 | SPI0 TX / OLED SDIN |
| GP20 | OLED /RES |
| GP21 | OLED boost load-switch enable |
| GP22 | Encoder regulator / power enable if fitted |

Verify all pin muxes, physical pin numbers, reset behavior, boot ROM interactions, and RP2350 errata. Do not repurpose Pico-internal GPIOs. Explicit external biases for enable/reset/CS and switch; do not depend solely on weak internal pull-downs (particularly A2 silicon GPIO leakage erratum E9). Keep outputs safe while MCU is in reset, BOOTSEL or unprogrammed. [S3, S8]

## 4. Detailed electrical requirements

### 4.1 USB 2.0 device interface

- USB-C receptacle is sink/UFP only, fixed 5 V. Independent 5.1 kΩ Rd from CC1 and CC2 to ground; do not join CC pins. Join corresponding A/B D+ pins and corresponding D− pins with short symmetric connections at receptacle, all VBUS and GND contacts correctly connected. SBU and SuperSpeed pins NC if present. No VCONN sourcing or PD circuitry.
- Low-capacitance ESD protection at receptacle for D+/D−; select appropriate VBUS/CC protection and shell bonding. Keep ESD return very short to solid GND / chassis strategy. Receptacle shell mechanical anchor and ground path must tolerate cable forces. Use a common ground reference; avoid arbitrary split ground under USB.
- Route 90 Ω differential nominal, calculated from chosen PCB fab stackup, with short, closely coupled pair, continuous reference plane, balanced geometry and minimal vias/stubs. Do not insert extra series termination blindly; review Pico on-board termination and reference design. USB full speed only; USB 3 host backward compatibility is sufficient. Place connector as close to TP2/TP3 as possible. Verify routing through hidden module pads (no accidental mask/paste omissions).
- Bus-powered USB configuration: declare measured worst-case configured draw (round up in descriptor, maximum 500 mA for this USB 2.0 device). Meet applicable USB 2.0 current before configuration (100 mA) and suspend requirements; do not assume Type-A port provides 900 mA or Type-C 1.5 A by default. Use USB stack mount/unmount/suspend events to gate peripheral loads. No dependency on application host handshake for USB enumeration.
- Verify direct VBUS capacitance including Pico's existing input capacitance against USB attach/inrush requirements; keep bulk capacitance behind controlled switch as needed. Measure current, VBUS droop, ramp and restart. Design for typical 5 V and USB voltage drop; validate host port current and actual cable. Document whether additional USB current limiting is present and how shorts are handled.
- Powered externally only in dedicated, isolated bench test setup. Never backfeed FRDM USB. No additional accessible power jack in production.

### 4.2 Power budget and rail qualification

These are design targets, not measured values. Distinguish maximum published part current from estimates.

| Load | Rail | Budget / source |
|---|---|---|
| Pico 2 and 3.3 V regulator losses | USB VBUS | 65 mA engineering allowance, measure at boot and active |
| ENC1 | 5.0 V | 26 mA max [S1] |
| OLED logic (jumper option 1) | 3.3 V | 0.2 mA max per module spec [S2] |
| OLED boost (jumper option 1) | 5 V | 170 mA max at 5 V, all pixels on [S2] |
| Buffer, LED, biases, losses / margin | various | 35 mA allowance |
| Total nominal design allowance | USB VBUS | ~296 mA; verify at minimum voltage and max brightness, accounting for conversion efficiency |

Configured current target ≤300 mA at nominal 5 V, absolute design ceiling ≤500 mA (or lower actual host limit). If measured current exceeds the target, document and revise descriptors, thermal/current margins and host suitability. Pre-configuration target ≤100 mA including Pico and all unswitched loads; OLED boost off. Encoder may be gated off to meet budget and suspend limits. Verify suspend current against applicable specification including Pico silicon and native LED. If Pico module alone cannot meet the selected limit, redesign power management or state restriction; do not claim USB compliance. No need for USB PD negotiation.

**Encoder supply matters:** the Bourns operating range is 4.75–5.25 V. USB device-end voltage is not guaranteed to stay above 4.75 V under every cable/load condition. Do not blindly assume raw VBUS is a valid 5 V rail. Prefer a small enable-controlled 5.0 V buck-boost rail for the encoder (candidate TPS63030 adjustable or qualified module; choose exact design based on datasheet, tolerance, available current and fab capability). Validate 4.75–5.25 V across host/cable range and transients, with sufficient margin. Provide optional mutually exclusive assembly bypass only if minimum actual VBUS plus tolerances is proven adequate for the defined FRDM/cable combination; do not populate regulator and bypass together. If regulator is used, follow vendor layout, verify startup and switching interference. OLED boost input can use switched VBUS as permitted by its option-1 range; budget actual current at low voltage. Avoid unnecessary shared switcher if one is not needed.

- Rail labels: `VBUS_5V`, `3V3_LOGIC`, `ENC_5V`, `OLED_BC_VDD`. Provide accessible ground and rail test points, plus optional series links / jumper for current measurement and fault isolation. Show electrical path and sequencing in schematic.
- Decouple local ICs: U2 100 nF at VCC; encoder 100 nF + 1–4.7 µF near supply; display logic 100 nF + local bulk per module spec; TPS22918 VIN 1 µF minimum per datasheet and CT/QOD sized from actual output capacitance and inrush target. Capacitor values are starting points, not a substitute for datasheet checks.
- TPS22918 enable has external pull-down (e.g., 10 kΩ; verify) so boost is off in reset/BOOTSEL. Choose CT for controlled startup based on real capacitance; calculate inrush, choose QOD or NC per datasheet and ensure no backfeeding into logic. Prefer high-impedance control pins or defined safe states during sequencing. Keep display supply under control during USB suspend and reset. [S5]

### 4.3 Optical encoder and level translation

- Exact part `EM14A0D-C24-L064N`: 64 pulses/revolution; no detents, no integral switch, 1/4 in flatted metal shaft. A style bushing is 3/8-32 UNEF, nominal thread length 9.53 mm; shaft length from mounting surface 19.05 mm, flat 7.94 mm, not 19 mm beyond panel. `L` axial terminal type, `D` no optional bracket/lug. Encoder body ~14–15 mm square, rear depth ~10 mm before pins; derive actual datum from manufacturer drawing. [S1]
- Rear-view terminal order / markings from exact manufacturer drawing: ground (−), A, switch 1, switch 2, power (+), B. Pin labels, not arbitrary library numbers, are the controlling source. For N variant leave switch positions NC; check whether terminals are physically populated. Create exact footprint (1.27 mm nominal pitch; hole diameter per drawing and fab allowance). Drawing includes optional bracket geometry: do not mistake bracket holes for features present on `D` variant. Print and test-fit actual part; inspect orientation from solder side and front side.
- Powered at qualified 5 V. A/B outputs have internal 10 kΩ pull-ups per schematic; buffer with purchased `74LVC2G17GV,125` powered at 3.3 V. Verify Schmitt thresholds, output-low at actual loading, input voltage range and power sequencing. Do not connect 5 V encoder outputs directly to RP2350 GPIO. Optional DNP series resistors / RC or pull-downs if bench measurements demand, not mandatory filtering. Optical edges are clean; avoid mechanical debounce/filter that loses quadrature transitions. [S1,S4]
- A leads B for clockwise direction; verify using oscilloscope and physical knob. At 120 RPM rating and 256 counts/rev, 512 quadrature transitions/s; PIO/interrupt implementation must have ample margin. Fast spin above encoder's rated speed is not guaranteed. Track invalid transitions; ignore rather than create gain jumps. No simulated push-knob action; SW1 is independent.

### 4.4 OLED module, exact pinout and power conversion

**Critical assembly requirement:** manufacturer redesigned this module in 2022 without changing the orderable MPN. Confirm purchased PCB revision and availability of the R14/R15 jumper option before enabling 5 V pin 3. For the current revision, use jumper option #1: R14 OPEN, R15 CLOSED, R18 OPEN, R1 OPEN. This separates boost from 3.3 V logic. Never apply 5 V to pin 2. The factory default can draw 340 mA at 3.3 V; do not feed that through the Pico's 3.3 V rail. [S2,S9]

Use removable OLED module and a clearly labeled carrier solder bridge or jumper `OLED_5V_ENABLE`, normally open on unverified units; close only after documented inspection and continuity test of display jumper configuration. The unmodified display is not supported at full load without separate qualified 3.3 V supply. Do not modify OLED before confirming PCB revision; if incompatible, redesign regulator or request module substitution. No high-voltage rail generated on the carrier.

| Display pin | Connection in 4-wire SPI, option #1 |
|---:|---|
| 1 | GND (VSS) |
| 2 | 3V3_LOGIC (VDD) |
| 3 | Switched VBUS / BC_VDD via assembly enable (after jumper verification) |
| 4 | OLED_D/C (GP16) |
| 5–6 | GND |
| 7 | SPI0 SCK (GP18) |
| 8 | SPI0 TX (GP19), SDIN |
| 9 | NC |
| 10–14 | GND |
| 15 | NC (VCC external panel supply only if different option; do not connect) |
| 16 | OLED_RESET_N (GP20) |
| 17 | OLED_CS_N (GP17) |
| 18 | NC (G_VDD for different option; do not connect) |
| 19–20 | GND (BS1=0, BS0=0 for 4-wire SPI); inspect module's on-board interface straps for conflicts |

Use Newhaven interface and initialization sequence as authority. [S2] Start with conservative SPI clock (e.g. 2 MHz; increase only within documented timing and after verification). Optional source series damping footprints at SCK/SDIN. Reset/CS external bias to safe states; no SPI transactions until supplies and reset timing valid. Framebuffer 8192 bytes at 4 bits/pixel, SSD1322 addressing/column offset validated on exact display. Respect panel power-on/off sequence and suspend: display OFF, stop updates, disable boost, maintain logic as appropriate; reinitialize on resume or brownout. No back-power path from SPI or boost supply. Use a readable large numeral font and anti-burn-in dim/blank policy. Module mounting holes nominal Ø2.5 mm, board outline 89.2×44 mm, active area 76.78×19.18 mm. Header orientation is reversed between front/rear views; verify against actual pin 1, not a generic header symbol. [S2]

### 4.5 Button / service interfaces

- SW1 B3F-4055 normally open momentary, external pull-up (e.g., 10 kΩ) to 3.3 V, active low; confirm pin-pair connectivity and actuator length from datasheet. Debounce in firmware (~30 ms). Use separate mechanical plunger/metal cap guided by enclosure; prevent excessive force on PCB and ensure usable travel. A panel-mounted momentary switch connector is an optional footprint, not additional exposed control.
- Front panel button short press toggles mute; long press ≥1.5 s toggles software standby. No hard cutoff of Linux or amplifier power. Never emit both events for one press. User can change short-press mapping later. OLED should show standby/mute separately.
- Provide SWD pads, RUN and BOOTSEL access, rail test points, A/B and SPI test points as practical. Recovery buttons internal or accessible via recessed service hole. Use purchased Pico 2 built-in BOOTSEL when physically accessible and safe. No additional user-facing controls required.

## 5. Mechanical / enclosure / appearance

### Starting constraints (not frozen fabrication geometry)

- Front panel target 180×60 mm, carrier envelope ≤180×60 mm if mechanically feasible; allow 65–70 mm panel height if needed for tolerances, a taller knob or OLED supports. Keep enclosure dimensions parameterized. Depth to be set by measured encoder, stacked OLED, Pico, USB connector and cable bend radius. No forced dimensions if parts interfere.
- Front elevation concept (left to right): standby button center near x=15 mm; OLED region center near x=68 mm; knob center near x=148 mm; nominal vertical center y=30 mm (OLED active area not necessarily centered on PCB). Verify with CAD. OLED body and knob must not overlap; provide sufficient finger clearance at bezel edge and sides. Target panel/knob gap 1–2 mm minimum after tolerance and shaft stack. Knob nominal Ø50 mm, mechanically balanced.
- Panel-mounted encoder bushing and nut/washer carry operator loads. PCB and solder joints are not a cantilevered knob support. `D` variant has no anti-rotation lug/bracket; use proper panel clamping and optionally non-loading body restraint. Do not drill holes for nonexistent brackets. Do not over-torque nut or set screw. Source allowable torque / radial and axial shaft load from manufacturer if available; otherwise mark unverified and test a moderate-weight knob before release. No heavy flywheel or unsupported extension. If necessary, add a separately supported shaft/bearing coupling with documented alignment, not arbitrary radial loading.
- Make mechanical stack drawing from front surface to PCB and mounting bosses: encoder mounting face, bushing length, nut/washer stack, available flat engagement, pin length and board thickness; OLED header/socket height, bezel depth, glass clearance and four support points; SW1 plunger travel; Pico underside/topside clearance. Avoid using OLED header alone as mechanical support. OLED PCB mounting holes are Ø2.5 mm; use correctly sized nonconductive or insulated fasteners/standoffs, typically M2, with measured fit. No force on glass, flex tail or bezel. Verify optional OLED bezel/mounting-ground jumpers against chassis strategy.
- Provide 4 carrier mounting points nominal M3 clearance with keepouts; target corner standoffs, add mid-span support if front button/USB insertion flexes board. Determine exact locations from layout rather than forcing interference. Enclosure should support insertion/removal of USB cable and keep unplug forces off module header. USB-C is on rear/side of front-panel assembly (internal if shared enclosure), not visible to users. Accessible disassembly and replacement of display; no adhesives required for PCB retention.
- Design a PETG printable bezel/enclosure or panel adapter, using parameterized FreeCAD/OpenSCAD source or available CAD, STEP and STL outputs. Prusa MK3S build envelope is sufficient for nominal panel; verify print orientation, inserts, wall thickness and cable access. If metal front plate desired, provide separate DXF drilling/cutout drawing and bonding/isolation instructions. No enclosure manufacture until fit review.
- Visual style: black face, white grayscale OLED, low-profile standby button, prominent smooth aluminum knob, restrained labels. No unnecessary bright LEDs. Display numeral readable at 2–3 m target (human test). Prefer large volume (~32–42 pixel glyph height), top/bottom lines for eARC/codec/channel count. OLED window should reveal active area with margin without exposing PCB. Use actual glass/active position in CAD.

## 6. PCB implementation standards

Default: 4-layer FR-4, 1.6 mm nominal, outer 1 oz copper, black solder mask / white legend, standard finish (ENIG preferred if cost reasonable). The initial concept was two layers; four layers are a deliberate quality preference for continuous ground and simple USB routing, not a functional necessity. A two-layer version is acceptable only if the agent can show equally clean return paths, feasible USB geometry and comparable cost/DFM. Choose fab stackup before controlled-impedance routing. Suggested four-layer topology: L1 components/signals, L2 uninterrupted GND, L3 power distribution with return-aware islands, L4 secondary signals/ground fill. Avoid unnecessary layer changes; do not route fast signals across plane gaps.

- KiCad version: use installed stable version, pin/document version. Keep project-local symbol/footprint/3D libraries with portable relative paths, no missing models or absolute machine paths. Manufacturer drawings override library metadata. Create custom exact footprints for encoder, Pico underside USB pads, OLED module/keepouts as needed. Include courtyard, fabrication outline, pin-1 indicator and mechanical features.
- Conservative fab rules as starting values: signal trace/space ≥0.20 mm, power ≥0.5 mm where practical, drill ≥0.30 mm for ordinary vias, annular rings per chosen fab. Fine-pitch USB escape exceptions only with fab approval and documented geometry. Use impedance-derived dimensions rather than forcing these defaults onto USB pair. No blind/buried vias, microvias, via-in-pad or exotic fabrication without justification. Verify edge copper clearance, soldermask slivers and panelized board dimensions against selected fab.
- Layout by functional zones: USB/protection at connector; Pico adjacent with shortest USB data path; power switch/regulated encoder close to loads, switch nodes compact and away from USB/SPI/encoder paths; OLED header near display; buffer near encoder; button/LED accessible at panel. Use one solid ground reference with short returns and sensible stitching near board edges/connector. Power planes/traces with appropriate current capacity. No thermal bottlenecks, no components under metal or moving parts. Do not put regulator directly behind OLED glass if avoidable.
- Readable silk: refdes, connector purpose, rail polarity, display pin 1, jumper state warning (`VERIFY R14/R15 BEFORE 5V`), test pad names, board revision, USB-C device label. Mark native Pico Micro-USB `DO NOT CONNECT` or cover mechanically. Keep labels outside pads/courtyards. Provide top/bottom assembly drawings and BOM DNP map.
- Perform at least two placement/layout review passes: inspect top/bottom copper, plane integrity, USB transitions, mechanical 3D, return paths and rework access. Prefer clear routing and generous clearance over unnecessarily dense board. Export high-resolution actual board renders and annotated placement, not invented renderings. Do not waive ERC/DRC errors to make counts zero; justify any benign warning in writing with evidence.

## 7. Firmware: standalone, deterministic USB peripheral

Use C/C++ with pinned Raspberry Pi Pico SDK and TinyUSB (or equally reliable documented alternative). CMake reproducible build; no Arduino IDE GUI dependency required. Use Pico 2 ARM build by default. Maintain clean HAL for encoder, button, display, power, USB transport, protocol and application state. Include host-native testable pure logic, and a fake host Python CLI. Do not require the Linux eARC pipeline to exist to test the PCB.

- PIO quadrature or validated hardware/interrupt state table, signed count accumulation, invalid-transition counter. Debounce only the physical pushbutton. Encoder motion slow target: 16 dB/rev (16/256=0.0625 dB/count), with configurable 1–3× acceleration based on filtered counts/s. Group into 0.5 dB logical steps using signed fixed-point accumulation (8 slow counts/step); maintain remainder to avoid bias. Clamp speed multipliers and maximum message delta, reset accumulator on reconnect/standby. No volume ramp from queued stale encoder motion. Tune actual mechanical feel with user. Do not impose a separate persistent volume setting on panel.
- Host round-trip controls display: show confirmed gain, not stale optimistic values. An immediate visual activity indicator is fine. Target P95 local input-to-message <20 ms, end-to-end input-to-confirmed display <100 ms on healthy host, goal <50 ms. Avoid flooding host with 256 separate messages per rev: coalesce changes over 10–25 ms while preserving direction/net count. Host enforces gain range, safe cap, max slew, and reconciles with OSC readback.
- Run nonblocking tasks. Button and USB handling must continue even if display fails. Bound queues and memory; watchdog serviced only on application health, not from unrelated timer IRQ. Use USB reset/unmount/suspend callbacks to clear pending commands and manage power. Detect reconnect automatically without requiring user intervention. BOOTSEL and SWD recovery independent of main firmware. No field updates during audio playback; provide offline UF2 with release metadata, no cloud service.
- OLED screen states: `CONNECTING`, actual volume and `eARC / ARC / DISCONNECTED` plus confirmed codec/channel count, `MUTED`, `STANDBY`, `HOST OFFLINE`, `MIXER OFFLINE`. Display state freshness explicitly. No false Dolby/Atmos indicators from advertised capability; codec label reflects received/decoded stream. Distinguish eARC negotiated but no audio from faults. Unknown values use em dash or `--`, not 0 or an invented volume. Dim after ~60 s inactivity; blank after configurable 5–10 min (or in standby) to reduce burn-in; knob/button/confirmed volume change wakes display. Prefer movement/pixel shifts and low brightness; demonstrate full-white test at bench, not as normal UI. Optional LED indicates link/offline only, disabled/dim by default.

## 8. Shared USB CDC protocol v1 (M5Stack / AFP-01)

Transport: USB CDC ACM, newline-delimited UTF-8 JSON, bounded 512-byte frame, LF delimiters (tolerate CRLF), discard oversized/malformed frames without execution. USB line coding 115200 8N1 convention only; CDC does not need UART bitrate. No shell commands, network credentials, audio or arbitrary GPIO commands. Validate types, finite ranges, versions and enums. Use MCU stable USB serial number (unique chip ID), SDK-supported legitimate VID/PID (verify terms; do not invent another company's identity). Linux host identifies by stable serial/path rather than `/dev/ttyACM0`; handle DTR behavior and hotplug. Developer mode may use a mock host over USB.

Handshake examples (schema and units frozen after integration review; values below illustrative):

```json
{"v":1,"type":"hello","device":"AFP-01","fw":"0.1.0","boot_id":"a123","cap":["encoder","button","oled"]}
{"v":1,"type":"welcome","session":"h81f","heartbeat_ms":1000}
{"v":1,"type":"state","session":"h81f","rev":43,"volume_db_x10":-325,"muted":false,"standby":false,"mixer":"online","earc":"earc","codec":"EAC3","channels":6,"sample_rate_hz":48000,"audio_active":true}
{"v":1,"type":"command","session":"h81f","seq":1,"action":"volume_delta","delta_db_x10":5}
{"v":1,"type":"command","session":"h81f","seq":2,"action":"toggle_mute"}
{"v":1,"type":"command","session":"h81f","seq":3,"action":"toggle_standby"}
{"v":1,"type":"ack","session":"h81f","seq":3,"result":"applied","rev":44}
{"v":1,"type":"ping","session":"h81f","seq":4}
{"v":1,"type":"pong","session":"h81f","seq":4}
```

- `volume_db_x10` and `delta_db_x10` are signed integer tenths of a dB; display `−32.5 dB` from −325. Gain is the host's logical master, not a raw OSC normalized fader; map mixer gain in host using tested transfer curve. State may use null for unavailable gain and channel metadata; use integer channel count plus future optional layout string. Enumerate `earc`: `earc`, `arc`, `disconnected`, `negotiating`, `unknown`; `codec`: `PCM`, `AC3`, `EAC3`, `DTS`, `TRUEHD`, `ATMOS`, `UNKNOWN` with actual detection only; `mixer`: `online`, `offline`, `unknown`. Define sample rates and bounds in protocol schema.
- Host sends full state at handshake and on changes, with periodic snapshot/heartbeat ≤1 s. Monotonic `rev` per session, panel ignores older revisions and wrong-session frames. Host accepts only known session and unique monotonic command `seq` and deduplicates before applying non-idempotent deltas/toggles. ACK after verified mixer write/state or report rejected/unavailable; state can precede/follow ACK, and both must be handled. Do not blindly retry a toggle or delta if acknowledgement is lost; retry same seq only while valid dedup window/session exists or request fresh state. Drop uncertain old commands on session changes. Host and panel timeouts use monotonic clocks.
- On loss of heartbeat for 3 s: mark offline, clear queued deltas, show disconnected state, reject new input until handshake and full fresh snapshot. On standby, host defines whether knob rotation wakes or is ignored; default rotation does not unmute by surprise. Button event can request wake. No automatic volume change on boot, reconnect or firmware upgrade. Host stays authoritative and enforces volume cap for all clients.
- Long press triggers one event, suppress short-press event. Startup button held: no command until released then pressed again. Encoder initial state sampled without generating delta; on reconnect establish fresh baseline. Ensure misordered ACK/state cannot regress displayed gain.
- Ship documented JSON schema, integration examples, test vectors, fake host with CLI for state, scripted disconnects and malformed inputs. Reuse protocol for M5Stack if that firmware exists; do not assume it has already been implemented. Host application changes outside this scope except minimal adapter/mock and interface contract.

## 9. Work packages and gates

Progress through phases in order. Commit small coherent changes to a dedicated branch, preserve a decision log and validation evidence. If local tools are unavailable, state what failed and keep the relevant gate open. No synthetic passing logs.

| Gate | Required work / evidence | Release criteria |
|---|---|---|
| G0 — inventory/reference | Exact parts, datasheet versions, photos/dimensions where available, purchased vs delta BOM, confirmed Pico variant and OLED revision | No unresolved pinout assumptions; unavailable physical data recorded as blocking later release |
| G1 — architecture/power | Pin table, rail budget, USB attach/suspend plan, stackup selection, encoder supply qualification plan, mechanical datum sketch | Schematic architecture independently reviewed; no direct 5 V MCU input, no dual-host hazard |
| G2 — schematic | Complete KiCad schematic with symbols, decoupling, power/protection, bias, straps, test pads; generated netlist and PDF | `kicad-cli sch erc` no unresolved errors, warnings reviewed; independent pin-to-pin check against sources |
| G3 — footprint & mechanics | Official Pico USB pad pattern; exact encoder/display/connector footprints; full mechanical assembly, 1:1 drawings, STEP and top/bottom previews | No collision, enough shaft flat engagement, confirmed display jumper access, correct pin orientations, cable access; physical-fit assumptions explicitly pending |
| G4 — placement/routing | PCB routed, stackup and USB impedance estimate, continuous returns, high-resolution images, two review passes, DFM checks | `kicad-cli pcb drc` zero unresolved errors/unconnected nets; warnings individually justified; no mechanical/thermal/ground path issue |
| G5 — firmware | Build UF2/ELF, unit tests, host simulator, protocol examples, power sequencing and recovery logic | Reproducible build and all applicable automated tests pass; no invented hardware results |
| G6 — fabrication review | Gerber/drill previews, BOM/positions, assembly drawings, 3D mechanical files, design report | Manufacturing package marked REVIEW until owner approves exact parts/fit and fabrication; never order autonomously |
| G7 — bench bring-up | Actual board measurement, USB/power/signal and encoder/display tests | Hardware results logged and pass Section 10; fixes incorporated into next revision |
| G8 — system acceptance | Real FRDM + XR18 and LG C9 integration, power-cycle/long-run family operation | Pass relevant Section 10 tests, no unsafe behavior, unresolved HDMI host issues remain separate and explicitly tracked |

Agent should complete G0–G6 to the extent tool access allows, and produce a concrete G7–G8 test plan. Where physical inspection is absent, distinguish 'design verified against drawing' from 'physically verified'. If necessary provide a fabrication candidate with blockers, not a release declaration. Require owner review before manufacturing or irreversible module modification.

## 10. Bring-up and acceptance checklist (hardware evidence required)

1. Incoming inspection: actual part labels and OLED PCB revision; check connector orientation and socket engagement. Verify encoder fit/shaft/knob mass, nut, flat, faceplate and display mounts. Ensure no metal-to-component shorts. Do not connect OLED boost until jumper configuration verified. Do not plug into FRDM until bench checks pass.
2. Unpowered: continuity from USB-C to Pico D+/D− and GND, CC Rd independently, no shorts VBUS/GND or power rails, encoder 5 V versus logic isolation, verify no default 5 V on display logic. Inspect module underside assembly. Check DNP/jumpers. Verify only one accessible USB input.
3. Current-limited USB/bench fixture: rail startup and reset states, enumeration at default USB current, preconfiguration draw ≤100 mA, configured current and descriptor margin, suspend current, max brightness load, VBUS/rail drop, switch ramp/inrush, MCU brownout behavior. Verify regulated encoder 4.75–5.25 V over input/cable range and transients. Record oscilloscope traces; no reverse current or back-power with USB disconnected. Test 5 V boost enable only after logic initialized as required. Verify both USB-C orientations, PC and FRDM USB-A host.
4. Display: correct 256×64 image and column offset, no clipped or mirrored text, all pixels white test / temperature, grayscale, dim/blank/wake, power sequence, reset and reinit after power loss. Test removal/reinstall with power off. Confirm readable at 2–3 m in actual living room. No static bright page left on for burn-in endurance.
5. Encoder: scope 5 V A/B and 3.3 V translated signals, confirm CW A leads B, exact 256 signed counts per full rotation within rated speed, 20 revolutions each direction at slow/medium/near 120 RPM, no phantom counts while stationary, acceleration/reversal and invalid transition tests. Verify mechanically no rubbing, loose knob, wobble or PCB flex. Do not force beyond rated speed/load. Record actual knob feel; seek owner approval.
6. Button: 100 short and 100 long presses without double event, test held at boot/reconnect, no accidental standby from ordinary turning. Verify actuator travel/no PCB flex. Test service BOOTSEL, RUN and SWD access; recover from interrupted firmware update without host audio dependency.
7. Protocol: use fake host and automated test vectors for malformed/oversize JSON, missing fields, invalid ranges, repeated seq, lost ACK, out-of-order rev, old session, disconnect while turning, held button, rapid changes, standby/mute and unknown metadata. No stale command execution and no gain jump. Measure P95 local input-to-message and integration response; capture actual timestamps and test environment.
8. Integration with NXP: 100 random panel power cycles/unplug-replug with audio streaming, no audio interruption, no manual serial device selection; reconnect and display fresh state within 5 s once host service ready. Restart host control service repeatedly; no runaway gain or stale display. 100 concurrent CEC/web/knob changes, reconcile to actual XR18 state. Test mixer disconnected/unreachable, TV on/off, ARC/eARC state and format changes. Panel must not alter source routing. Confirm volume cap with amplifiers muted or test load first. Validate host standby behavior for TV/music/mic before family deployment.
9. Reliability: 72 h continuous bench operation with repeated volume/status updates and dim/blank cycles, then 30-day living-room trial as part of complete receiver. Test random power interruptions, long idle, network outage, host reboot and recovery. No unnecessary firmware writes, no memory growth, no thermal or unexpected reset faults. Log all failure/recovery counts and observed limitations. No claim of months-long field reliability until actual deployment evidence.

## 11. Deliverables / directory layout

Suggested new folder inside the owner's chosen repository (adapt to existing conventions, do not overwrite unrelated project):

```
front-panel/
  README.md                       # build, programming, bench hookup
  docs/
    SPEC.md                       # this specification + versioned decisions
    design-decisions.md
    pin-map.md
    power-budget.md               # measured vs calculated separately
    mechanical-stack.md
    protocol-v1.md
    protocol-v1.schema.json
    verification-matrix.md        # pass/fail/pending, commands, evidence paths
    refs/README.md                # source links/revisions, no proprietary dumps required
  hardware/
    AFP-01.kicad_pro
    AFP-01.kicad_sch
    AFP-01.kicad_pcb
    sym-lib-table
    fp-lib-table
    libraries/                    # local symbols, footprints, STEP as permitted
    bom.csv                       # exact MPN, manufacturer, quantity, DNI/DNP, supplier
    bom-delta.csv                 # additional purchases only, with verified links
  mechanical/
    source/                       # editable CAD
    assembly.step
    front-panel.dxf
    enclosure.stl
  firmware/
    CMakeLists.txt
    src/                          # HAL and protocol implementation
    tests/
  tools/
    mock_host.py
    check_design.*                # repeatable ERC/DRC / exports
  artifacts/revA/
    schematic.pdf
    placement-top.png
    placement-bottom.png
    copper-and-plane-review/
    assembly-top.pdf
    assembly-bottom.pdf
    renders/                      # actual 3D, front/back/inside
    fab/                          # Gerbers, drill, fab notes, optional IPC netlist
    assembly/                     # BOM, centroid/PnP, DNP and manual assembly notes
    firmware/                     # UF2, ELF, map, hashes, build metadata
    checks/                       # actual ERC/DRC, build, tests, report
```

For KiCad use `kicad-cli sch erc`, `kicad-cli pcb drc` and supported export commands; check installed CLI help for version-specific flags, capture command lines/exit codes, and verify exported files are nonempty and correct. Inspect actual Gerbers in viewer (including solder paste for Pico TP contacts and hidden pads), drill file PTH/NPTH distinction and polarity. Provide assembly sequencing: SMT before module insertion where appropriate, Pico module solder procedure, OLED jumper rework/inspection, through-hole encoder, socket alignment, panel fit. Include design change log and fabrication assumptions. Report actual working directory, branch, commit hash, deliverables and remaining blockers. Never claim Gerber readiness solely from a render or zero DRC errors.

## 12. Source references (primary manufacturer documentation)

- **S1** Bourns EM14 series datasheet, rev 11/22: https://www.bourns.com/docs/Product-Datasheets/em14.pdf — exact ordering code, supply, mechanical drawing, terminal labels, quadrature diagram. Distributor exact MPN: https://www.digikey.com/en/products/detail/bourns-inc/EM14A0D-C24-L064N/2537991 .
- **S2** Newhaven exact OLED module datasheet, rev 7 (2024-08-25 drawing): https://newhavendisplay.com/content/specs/NHD-3.12-25664UCW2.pdf — mechanical drawing, 4-wire SPI wiring, jumper option #1, power, controller and init. Check current revision.
- **S3** Raspberry Pi Pico 2 official product documents: https://pip.raspberrypi.com/categories/1005-raspberry-pi-pico-2 ; Pico 2 datasheet: https://pip-assets.raspberrypi.com/categories/1005-raspberry-pi-pico-2/documents/RP-008299-DS-3-pico-2-datasheet.pdf — test point access, footprint, stencil, power chain, GPIO. Download exact Pico 2 STEP and design files from official portal.
- **S4** Nexperia 74LVC2G17: https://assets.nexperia.com/documents/data-sheet/74LVC2G17.pdf — 5 V tolerant inputs, Ioff, exact GV package. https://www.nexperia.com/products/analog-logic-ics/logic/buffers-inverters-transceivers/buffers/serie/74lvc2g17
- **S5** TI TPS22918: https://www.ti.com/lit/ds/symlink/tps22918.pdf — load switch, CT, QOD, sequencing and layout. Candidate encoder regulator: https://www.ti.com/product/TPS63030 (not a locked BOM item).
- **S6** Omron B3F switch series: https://components.omron.com/ — retrieve exact B3F-4055 drawing and dimensions from manufacturer before footprint signoff. Samtec connector drawings: https://www.samtec.com/ — retrieve exact SSW/TSW drawings and stack height.
- **S7** NXP FRDM-IMX8MPLUS: https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-IMX8MPLUS — actual USB host port and current budget must be tested on target. Behringer X AIR OSC protocol: https://mediadl.musictribe.com/download/software/behringer/XAIR/X%20AIR%20Remote%20Control%20Protocol.pdf (host integration only).
- **S8** RP2350 errata and silicon stepping: https://www.raspberrypi.com/news/rp2350-a4-rp2354-and-a-new-hacking-challenge/ ; retrieve latest RP2350 datasheet/errata and verify purchased module stepping. Use official Pico SDK / TinyUSB documentation, pinned versions.
- **S9** Newhaven 2022 PCB redesign / jumper change: https://support.newhavendisplay.com/hc/en-us/articles/7889450889367-08-01-22-NHD-3-12-25664UC — same MPN across revisions, verify before applying power.
- **S10** USB-IF specifications: https://www.usb.org/documents — USB 2.0 and Type-C cable/connector specification; retrieve applicable versions and confirm UFP Rd, device power, suspend, attach/inrush rules for this implementation. Do not claim certification.

## 13. Open decisions / risks (must not be hidden)

- Actual OLED revision, module jumper modification authorization, and interface straps not yet physically verified.
- Exact knob bore/depth/mass, panel thickness, permissible Bourns shaft load, assembly stack and mechanical fit pending measurements; no universal shaft load rating inferred.
- Pico 2 purchased variant / header population and underside pad assembly capability pending inspection. USB-C receptacle, protection and encoder regulator are additional BOM items, not assumed purchased.
- USB power/current at actual FRDM port and actual cable, Pico suspend behavior and load-switch timing remain to be measured; 300 mA is a design target, not a guarantee.
- Four-layer board chosen as quality default versus previously proposed two-layer board; final dimensions/stackup and fabrication cost subject to fab/owner review.
- Host unified master gain semantics across XR18 routing, CEC and web not yet implemented/verified. Panel protocol is proposed; align with host and M5Stack firmware before release. HDMI eARC and CEC functionality of receiver is independent and still an integration risk.
- No PCB has been designed/routed or tested by the author of this specification. The local agent must produce and verify those outputs. Do not mark pending hardware results as passed.
