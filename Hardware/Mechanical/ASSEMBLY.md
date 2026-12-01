# Module mechanical assembly

## Deliverables

- `Unnamed_HexGrille.FCStd`: complete module mechanical assembly, excluding the future DCDC circuit design.
- `Rack3UFrontEnd.FCStd`: 19-inch, 3U front-end concept with four module bays and printed carriers.
- `Hardware/Mechanical/PSU_Air_Shroud.stl`: one-piece dual-supply duct.
- `Hardware/Mechanical/LED_PCB_Bracket.stl`: separate indicator-board bracket.
- `Hardware/Mechanical/Rack_Carrier_Left.stl` and `Rack_Carrier_Right.stl`: mirrored rack-carrier pair.
- `Hardware/DCDCBoard/DCDCBoard.kicad_pcb`: existing routed board with its mechanical outline enlarged to 440 × 110 mm.
- `Hardware/FrontPanelIndicator/`: mechanical indicator PCB project with five LED locations and four M2 mounts.
- `Hardware/Mechanical/BOM.csv`: sourced mechanical hardware and electrical cautions.

The two Python generators in this directory reproduce the FreeCAD deliverables. The original `Unnamed.FCStd` is not modified.

## Coordinate system and major dimensions

The module uses X for front-to-rear airflow, Y across the front panel, and Z vertically. The tray is 450 × 118 × 1 mm. Its front panel is 148 × 46 mm including mounting wings.

- Fans: two Same Sky CFM-4028BH-1350-689-22, 40 × 40 × 28 mm, 32 mm square mounting pattern.
- Supplies: two Mean Well EPP-500-48, each nominally 127 × 76.2 × 41 mm.
- Shroud: X = 33…280 mm, with an 80 mm-wide main airflow channel and separated side cable raceways.
- Indicator board: 24 × 42 × 1.6 mm at X = 6…7.6 mm. Its local KiCad X/Y axes map to global Y/Z; local (0,0) maps to global (Y=46, Z=2).
- Future DCDC board: 440 × 110 × 1.6 mm at Z = -13.6…-12 mm. KiCad (0,0) maps to tray (X=5, Y=4).
- Underside heatsink/cable allowance: 25 mm below the future board.

## Front panel and fan mounting

The fan grilles remain simple through-cuts in the 1 mm sheet. Eight 3.5 mm fan mounting holes were added on the two 32 mm square patterns. Hexagons within one millimeter of a fan mounting hole were removed, leaving 70 complete hex openings. The two 9 mm wing holes are retained for captive thumbscrews.

Eight M3 × 45 screws clamp the front panel, fans, inlet rings, and indicator bracket. Each screw has a 9 mm-OD washer at both ends and a nylon-insert locknut. The modeled stack leaves approximately 3 mm of screw projection beyond the locknut. Same Sky specifies M3 pan-head screws and approximately 0.74 N·m maximum fan mounting torque; the socket-head catalog substitute should not be over-tightened.

Fan datasheet: https://www.farnell.com/datasheets/4632152.pdf

## Air shroud and cable routing

The duct starts behind both fans and ends after the second supply. Its side partitions isolate cable raceways from the main airflow channel. Three access openings per raceway allow cable insertion and service without removing the roof. The rear flanges use two M4 flat-head screws with nuts and oversized washers behind the tray.

Use PETG, ABS, or another temperature-appropriate printed material rather than PLA near the supplies. Start with 3 mm walls, four perimeters, and approximately 30% infill. Print with the roof on the build plate and the duct opening upward; support the inlet-flange overhangs as required. The 247 mm length needs a 250 mm-class bed. The separate LED bracket can be printed without splitting the duct.

The Mean Well datasheet specifies 25 CFM per supply for full forced-air output. Two fans' free-air ratings do not establish 25 CFM through each supply after grille and duct losses. Verify supply component temperatures and airflow direction at worst-case load and inlet temperature.

EPP-500 datasheet: https://www.meanwell.com/Upload/PDF/EPP-500/EPP-500-SPEC.PDF

Each fan has a 3.67 A catalog maximum at 12 V. Use a separate 12 V supply sized for at least 7.34 A combined maximum, plus appropriate startup margin. The EPP-500 auxiliary 12 V/0.5 A output cannot power either fan.

## Indicator PCB

The indicator bracket attaches through the inner four fan screws. Four M2 × 6 screws and M2 heat-set inserts support the 24 × 42 mm board. Provide at least 5 mm total screw/insert depth and a small bottom relief. The five LED centers line up with the 3.2 mm front-panel holes at 7 mm vertical pitch. The large bracket opening and shroud raceways provide a wiring path.

The indicator KiCad project is mechanical only: footprints are placed, but circuitry and routing are intentionally left for later.

## Captive thumbscrews

Selected prototype assembly, using the existing 9 mm holes:

`thumb head → 12 mm front washer → 1 mm panel → 12 mm rear washer → M4 retainer`

The receiving M4 nut is trapped in the printed rack carrier with its front face approximately 14.5 mm behind the module panel datum. Prototype the travel and engagement before fabrication; this is a catalog-parts assembly rather than a single manufacturer-qualified captive-fastener kit.

A cleaner production alternative is PEM PF7M-M3-0CN. It requires reducing each panel hole to 5.56 +0.08 mm, compatible sheet hardness, and a 6.7 kN installation press for tested 5052 aluminum. That option was not applied to the panel.

## Rack front end

The rack front is a flat 2 mm aluminum plate, 482.6 × 132.55 mm, with 14.7 × 6.8 mm ear slots on 465.1 mm horizontal centers. Four 150 × 50 mm bays accept the 148 × 46 mm module fronts. Each module uses a left/right printed carrier pair with a 1.4 mm blade slot, M4 thumbscrew nut traps, and two M3 button-head carrier-to-rack joints per carrier. Rack-sheet joints use simple 3.4 mm through-holes and 9.5 mm-deep printed screw reliefs; no sheet countersinking is required. This avoids exceeding SendCutSend's guideline that countersink depth not exceed 60% of material thickness: https://sendcutsend.com/services/countersinking/

The two-by-two layout leaves real carrier and service space. Three 148 mm modules across the approximately 450 mm clear rack opening is only a theoretical width fit and was rejected for this iteration.

Rack depth is not standardized. The current module is 450 mm deep and needs a measured cabinet with additional rear connector and cable-bend clearance. The hidden `Rack_Interior_Envelope` object shows a 447.675 × 128 × 450 mm reference volume, not a guaranteed fit in any particular cabinet.

Rack references:

- https://www.ibm.com/docs/en/power10/9080-HEX?topic=hss-rack-installation-specifications-racks-that-are-not-purchased-from
- https://lzxindustries.net/eis/spec/rack.html

## Iteration and option history

1. Commit `0ba6fbb`: hex fan grilles and five front-panel LED holes.
2. Mechanical iteration 1: fan holes/hardware, dual-supply shroud, cable raceways, LED bracket, underside envelopes.
3. Mechanical iteration 2: catalog M4 captive thumbscrew stack, corrected locknut/countersink details, 3U rack front and carriers.
4. Review iteration: independent mechanical and KiCad review findings are applied before the final commit.

Choices kept reversible:

- One-piece 250 mm-bed shroud versus a future split duct for smaller printers.
- Existing 9 mm thumbscrew holes with washers versus a 5.56 mm PEM production redesign.
- Four practical rack bays versus three-across theoretical packing.
- M4 rear shroud attachments for stiffness; M3 is possible for a lighter duct.

## Verification limits

The FCStd solids are checked programmatically and the STL files are regenerated from the single-solid printable masters. All four exported STLs are also reopened as watertight meshes with no non-manifold edges or detected self-intersections. The KiCad outlines are checked as parsed geometry. Independent static review confirmed that the main board retains all 190 footprints, 746 tracks, 322 vias, 27 zones, and all placements, with no unexpected diff beyond the outline. Its cached zone fills still represent the old outline: open the board in KiCad 10, run **Fill All Zones**, save, and run complete DRC before fabrication. Refilling does not enlarge zone-definition polygons into the newly added board area; that is a separate circuit-design decision.

Native KiCad 10 open, zone refill, and DRC remain necessary because `kicad-cli` is unavailable in this environment. Existing DCDC footprints and routing are preserved; enlarging the mechanical outline does not constitute electrical validation or a completed thermal/mechanical board integration.
