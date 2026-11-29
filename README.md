# Open Rack Supply

## DCDC Board

KiCad 10 hardware project derived from the InverterGen5 Chassis2 gate driver (`HW-C2-PCB-GD`).

- Open `Hardware/DCDCBoard/DCDCBoard.kicad_pro` for the single PCB design.
- The self-contained InverterGen5 component library is in `PartsLib/`; project library tables use a relative `PartsLib` link.
- `STM32CubeMX/DCDCBoard/DCDCBoard.ioc` is an STM32H743ZIT6 (LQFP144) STM32CubeMX 6.17 project configured for CMake. Pinout and peripheral assignments are intentionally left for the board design.

The original Chassis2 design remains licensed under CERN-OHL-W; see `LICENSE` and `NOTICE`. Third-party and derived component-library assets retain their original terms, as described in `PartsLib/README.md`.
