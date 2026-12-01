# Module mechanical assembly

## Deliverables

- `Unnamed_HexGrille.FCStd`: module tray, fans, visible Mean Well supplies, translucent shroud, indicator assembly, hardware, and downstream DCDC envelope.
- `Rack3UFrontEnd.FCStd`: 19-inch, 3U front-end concept with two module bays and printed carriers.
- `Hardware/Mechanical/PSU_Air_Shroud.stl`: one-piece dual-supply duct for a 300 mm-class printer.
- `Hardware/Mechanical/Fan_Spacer.stl`: rigid sealing spacer used behind each fan.
- `Hardware/Mechanical/LED_PCB_Bracket.stl`: separate indicator-board bracket.
- `Hardware/Mechanical/Rack_Carrier_Left.stl` and `Rack_Carrier_Right.stl`: mirrored rack-carrier pair.
- `Hardware/DCDCBoard/DCDCBoard.kicad_pcb`: existing circuit data with a 133 × 110 mm downstream mechanical outline.
- `Hardware/FrontPanelIndicator/`: indicator PCB with five Kingbright LED positions, four M2 mounts, and a Samtec connector.
- `Hardware/Mechanical/BOM.csv`: McMaster mechanical hardware and Mouser electronics selections.

The two Python generators reproduce the FreeCAD deliverables. `Unnamed.FCStd` remains the untouched original reference. McMaster part numbers are embedded in mechanical hardware objects; electronics carry manufacturer and Mouser metadata in KiCad and FreeCAD.

## Coordinates and module layout

X is front-to-rear airflow, Y is across the front panel, and Z is vertically above the tray. The tray is 450 × 118 × 1 mm. Its front panel is 148 × 46 mm including wings.

- Fans: two Same Sky CFM-4028BH-1350-689-22, 40 × 40 × 28 mm, 32 mm square mounting pattern.
- Supplies: two Mean Well EPP-500-48, each nominally 127 × 76.2 × 41 mm, sequentially arranged along +X.
- Shroud: X = 33…312 mm, with an 82 mm-wide main channel at Y = 18.25…100.25 and separated side cable raceways.
- Indicator board: 16 × 42 × 1.6 mm at X = 6…7.6 mm. Local KiCad X/Y map to global Y/Z; local (0,0) maps to global (Y=51, Z=2).
- Future DCDC board: 133 × 110 × 1.6 mm at X = 312…445, Y = 4…114, Z = 13…14.6 mm. KiCad (0,0) maps to tray (312,4).
- DCDC heatsink/cable allowance: 25 mm above the board, excluding the four mounting positions.

The DCDC board is downstream of the supplies on the tray top, not underneath the tray. The saved module view restores the original Mean Well component colors and uses a 65%-transparent shroud so both supplies remain visible.

## PSU mounting

Each supply has four 3.5 mm mounting holes on approximately 115.57 × 64.77 mm centers. The tray contains eight matching PartDesign through-holes and eight 90-degree subtractive countersinks.

Eight M3 × 14 flat-head screws insert from the underside, with an oversized washer at Z = 7.6…8.6 mm and an M3 nut at Z = 8.6…11.0 mm above each supply PCB. Screw tips reach Z = 12.9 mm, leaving 1.9 mm protrusion beyond the nuts. The true 90-degree countersinks are limited to 0.6 mm depth to respect SendCutSend's 60%-of-thickness guideline. The screw heads extend 1.1 mm below the tray, so the sliding bay must provide at least 1.2 mm underside clearance.

- Screw: McMaster `92125A133`
- Nut: McMaster `91828A211`
- Washer: McMaster `91116A120`
- Countersinking reference: https://sendcutsend.com/services/countersinking/

## Front panel and fans

The fan grilles are through-cuts in the 1 mm sheet. Eight 3.5 mm fan mounting holes use the two 32 mm square patterns. Four independent 3.4 mm indicator-bracket holes and two 4 mm fan-wiring reliefs are also included. Seventy complete hex openings remain, with at least 1 mm design web around the mounting and wiring cutouts. The two 9 mm wing holes remain for captive thumbscrews.

Two 4.822 mm rigid printed spacer rings close the original panel-to-fan axial gap. They include the fan-hole pattern, rotor opening, and wiring relief. A 0.178 mm fan-rear/inlet-ring allowance is reserved for a thin compressible gasket. Dress fan leads away from the front washers.

Eight M3 × 45 screws clamp the panel, spacers, fans, and inlet rings. Each has two 9 mm-OD washers and a nylon-insert locknut, with approximately 3 mm projection beyond the locknut. Same Sky specifies M3 pan-head screws and approximately 0.74 N·m maximum fan mounting torque; do not over-tighten the socket-head catalog substitutes.

Fan datasheet: https://www.farnell.com/datasheets/4632152.pdf

## Air shroud and cable routing

The duct covers both supplies through their world-space rear extent at approximately X = 306.5 mm. The main channel provides at least 2.64 mm side clearance and 2.7 mm roof clearance around the imported supply envelopes. Rear flanges are trimmed to the channel boundaries. Three access openings per isolated side raceway support cable insertion and service.

Use PETG, ABS, or another temperature-appropriate printed material rather than PLA. Start with 3 mm walls, four perimeters, and approximately 30% infill. Print with the roof on the build plate and duct opening upward. The 279 mm shroud requires a 300 mm-class bed; the indicator bracket and fan spacers print separately.

Each EPP-500-48 requires 25 CFM for its full forced-air rating. Free-air fan ratings do not establish delivered PSU airflow after grille and duct losses. The second supply receives preheated air from the first. Verify component temperatures and actual flow direction at worst-case load and inlet temperature.

EPP-500 datasheet: https://www.meanwell.com/Upload/PDF/EPP-500/EPP-500-SPEC.PDF

Each fan has a 3.67 A catalog maximum at 12 V. Use a separate 12 V supply sized for at least 7.34 A combined maximum plus startup margin. The EPP-500 auxiliary 12 V/0.5 A output cannot power either fan.

## Indicator PCB and electronics sourcing

The bracket uses four independent M3 × 6 button-head screws through the front panel into M3 inserts. The shafts stop before the PCB. Four M2 × 6 screws and M2 inserts support the board on a separate pattern with 5.787 mm minimum M3/M2 mounting-center spacing. The bracket starts at Z = 1.0 mm and has zero PCB/tray interference.

LEDs are electronics, not McMaster mechanical hardware. KiCad and FreeCAD identify these Mouser/Kingbright selections:

- D1, D2, D4: `WP7104SGC`, green, Mouser `604-WP7104SGC`
- D3: `WP7104SYD`, yellow, Mouser `604-WP7104SYD`
- D5: `WP7104SRD`, red, Mouser `604-WP7104SRD`
- J1: Samtec `SSW-105-01-F-D`, 2×5, 2.54 mm socket, Mouser `200-SSW10501FD`

J1's origin is local `(13.19, 21)`. All pads, holes, and courtyards remain inside the 16 × 42 mm outline without courtyard overlaps. The indicator project is mechanical only; circuitry and routing are left for later.

## Captive thumbscrews

The selected prototype stack uses the existing 9 mm holes:

`thumb head → 12 mm front washer → 1 mm panel → 12 mm rear washer → M4 retainer`

The receiving M4 nut is trapped in the rack carrier with its front face approximately 14.5 mm behind the module panel datum. Prototype travel and engagement before fabrication; this is a catalog-parts assembly, not a single manufacturer-qualified captive-fastener kit.

A cleaner production alternative is PEM PF7M-M3-0CN, requiring 5.56 +0.08 mm panel holes, compatible sheet hardness, and a suitable installation press. That option was not applied.

## Rack front end

The rack front is a flat 2 mm aluminum plate, 482.6 × 132.55 mm, with open-edge 14.7 × 6.8 mm ear slots on 465.1 mm horizontal centers. Two 150 × 50 mm bays accept the 148 × 46 mm module fronts. Each module uses a left/right printed rear-clamp pair with lower support shelves, M4 thumbscrew nut traps, and two M3 button-head carrier-to-rack joints per carrier.

Carrier joints use simple 3.4 mm rack-sheet holes and 9.5 mm-deep printed reliefs. M3 insert pockets provide 5.8 mm actual depth for 5.7 mm inserts. M4 nut traps are 7.3 mm across flats and 3.5 mm deep. No rack-sheet countersinking is required.

The single-row, two-module layout preserves service space and the downstream DCDC/heatsink volume. Three 148 mm modules across the approximately 450 mm clear rack opening is only a theoretical width fit without practical carrier and service clearance.

Rack depth is not standardized. The 450 mm-deep module needs a measured cabinet with additional rear connector and cable-bend clearance. The hidden `Rack_Interior_Envelope` is a 447.675 × 128 × 450 mm reference volume, not a fit guarantee.

Rack references:

- https://www.ibm.com/docs/en/power10/9080-HEX?topic=hss-rack-installation-specifications-racks-that-are-not-purchased-from
- https://lzxindustries.net/eis/spec/rack.html

## Iteration history

1. `0ba6fbb`: hex fan grilles and five front-panel LED holes.
2. `e67f311`: initial shroud, hardware, PCB, and rack concept.
3. `4064167`: fabrication and fastener-stack corrections.
4. `94533cc`: collision and rack-layout corrections.
5. `4092b49`: reviewed single-solid prints, carrier fit, and indicator PCB.
6. `45a7778`: downstream DCDC placement, visible/color-restored Mean Wells, underside PSU mounting, and Mouser electronics metadata.
7. Final review follow-up: true 90-degree PSU countersinks, PCB-clear washer/nut stack, M3 × 14 screws, and Samtec SSW-105-01-F-D metadata matching the 2×5 footprint.

Nested PSU shapes must be evaluated in world coordinates with their 32 mm parent transform. The original local-coordinate PSU collision report was corrected by this transform audit.

## Verification and limits

All five exported STLs are watertight single-component meshes with no non-manifold edges or detected self-intersections. Targeted checks found zero bracket/PCB/tray, bracket-screw/PCB, rear fan washer/nut-shroud, carrier/sheet, carrier/module, and adjacent-carrier intersections. The PSU countersinks and downstream board are valid PartDesign/Part geometry.

The main DCDC file retains the existing 190 footprints, 746 tracks, 322 vias, and 27 zones for reference, but that placed circuitry predates the new 133 × 110 mm downstream outline and must be rearranged during board redesign. Do not fabricate the existing routed layout as-is. Open it in KiCad 10, place circuitry within the mechanical envelope, refill all zones, and run complete DRC.

Native KiCad 10 loading, zone refill, and DRC could not be run here because `kicad-cli` is unavailable. Thermal performance, thumbscrew travel, gasket compression, insert fit, and rack depth require physical validation.
