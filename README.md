# Open Rack Supply

An attempt at a comprehensive project aimed at designing and building an open source, hot swappable, regulated lab power supply with four output channels managed by a relay matrix. Current development is focused on the dc/dc board, which is heavily derived from the OpenVVVF inverter project.

## DCDC Board

The general goal is to have an isolated, three phase dc/dc syncronous buck board with (hopefully) high efficiency, a stable output, and that is generally overbuilt for its rated current and usecase.

- Open `Hardware/DCDCBoard/DCDCBoard.kicad_pro` for the single PCB design.
- The self-contained component library is in `PartsLib/`; project library tables use a relative `PartsLib` link.
- `STM32CubeMX/DCDCBoard/DCDCBoard.ioc` is an STM32H743ZIT6 (LQFP144) STM32CubeMX 6.17 project configured for CMake. Pinout and peripheral assignments were intentionally left for the board design.

## Mechanical Assembly

- `Unnamed_HexGrille.FCStd` contains the fan-cooled module tray, translucent printable PSU air shroud, indicator-board bracket, hardware envelopes, and future downstream DCDC board space.
- `Rack3UFrontEnd.FCStd` contains the two-bay 19-inch 3U front-end concept and printable module carriers.
- `Hardware/FrontPanelIndicator/` contains the mechanical five-LED indicator PCB project.
- See `Hardware/Mechanical/ASSEMBLY.md` for dimensions, fabrication notes, design alternatives, and verification limits, and `Hardware/Mechanical/BOM.csv` for sourced hardware.

This project remains licensed under CERN-OHL-W; see `LICENSE` and `NOTICE`. Third-party and derived component-library assets retain their original terms, as described in `PartsLib/README.md`.
