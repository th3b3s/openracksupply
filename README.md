# Open Rack Supply

An attempt at a comprehensive project aimed at designing and building an open source, hot swappable, regulated lab power supply with four output channels managed by a relay matrix. Current development is focused on the dc/dc board, which is derived from the [OpenVVVF inverter project](https://github.com/OpenVVVF/Hardware/edit/main/README.md).

The chassis (4u*~800mm deep) can be roughly divided into three sections. the hotswap blades, the interposer board, and the relay matrix/additional control circuitery. 
- Each blade will share a common form factor, connector, and cooling solution. These blades will slot into the interposer board.
- The interposer board is responsible for briding the blades to the relay matrix (it is necessary due to the orientation of mounts and to reduce the unit cost). It handles communications between the blades and control, distributing ac power to any blades that may need it, as well as connecting the blades to the relay matrix. 
- The relay matrix will be able to arbitrarily series and parallel the output of any of the blades in any desired configuration. The beneift of this is you can achieve higher currents and voltages for cheaper than you could with one monolithic supply, as well as having four independant outputs.

## DC/DC Board

![dcdcboard](dcdc3dkicad.png)

The general goal is to have an isolated, interleaved three phase dc/dc synchronous buck converter with (hopefully) high efficiency, a stable output, and that is generally overbuilt for its rated current and usecase. It is intended to be a cheaper alternative to high voltage/high power lab grade power supplies that cost an order of magnitude more. 

The general specifications are listed below 

- Designed for 150v input with a varaible 0-140v output. Mosfets and capacitors 200v parts.
- Varaible 0-15a output. Inductors saturation past ~28a is unmanable so the intended output is quite conservative.
- Sigma-delta adcs for a measurement resolution of up to 9mV (0-155v) and 1.2mA (0-20a). These are a common footprint and can be swapped out for adcs with more than the current 14 ENOBs.
- Stm32 MCU running intended to run [RTE and OpenVVVF Firmware](https://github.com/OpenVVVF/RTE). Has canbus, uart, and usb exposed to the backplane connector.
- Desat!

The 150v input requirement comes from the three Meanwell EPP-500-48s in series that will be taking ac and feeding the board dc. 

## Mechanical Assembly
There are some rudimentary attempts at a blade/chassis design which are the few scattered freecad files that can be found floating around. The end goal is to design and manufacture a chassis that houses up to eight blades, the relay matrix, interposer board and main control board. In addition to this, there will be a configurable display with a keypad and encoder knobs on the front for basic operation though the intended UX will be through a a seperate computer. 

<br>
This project remains licensed under CERN-OHL-W; see `LICENSE` and `NOTICE`. Third-party and derived component-library assets retain their original terms, as described in `PartsLib/README.md`.
<br>
<br>
<br>
Many thanks to all the people who have helped me with this! You know who you are :)