# 2wd_microbit_robot_2s

2WD version of 4wd_microbit_robot_2s (b588fb5), same parts. Power: two 18650 cells in series, TPS565208 5 V buck, POWER slide switch (SW1), Phoenix (J3) and JST (J1) on top at the rear edge, under the micro:bit, facing backwards. Charge the cells off the board.

- Rear motors M5 (RL) and M6 (RR) stay; ball caster CST1 at the front.
- Removed: M3, M4, drivers U8 and U9, J5-J8, R29-R32, the 20 front NeoPixels with their capacitors, C25-C30, C37, and the front side arms of the board.
- NeoPixel chain: 20 LEDs. 0-9 rear right, 10-19 rear left.
- PCA9685: channels 0-3 are free; 4-7 still drive the rear motors as on the 4WD.
- Use plain 43 mm wheels, not mecanum.
- Rerouted compared with b588fb5: BUZZ and PWM9 no longer pass under the back logo, and the open GND pins of U5, U7, U10 and C16 now reach the ground plane.

- The fuse and reverse-protection parts (F1, Q2, Q4, R14, R18) sit just above the rear connectors. SW1 is now an SK12D07VG4 slide switch: the 12x12 push button cannot be pressed under the micro:bit. Steps: `kicad/scripts/2wd/rear`.
- Tighten the J3 wires before plugging in the micro:bit.

Checks (22 Dec 2026, KiCad 9.0.6): ERC 0 errors, DRC 0 errors, 0 unconnected. Not fabricated.

Parts are grouped by function; each group has a silkscreen outline and a name. The bottom NeoPixels and their capacitors have not moved. Steps, in `kicad/scripts/2wd/groups`: `run_groups.sh` (annotation check, update from the schematic, place, route), `run_gnd.sh` (ground connections, run twice), `tidy.py` (labels, leftover tracks).

![top and bottom](2wd_2s_top_bottom.png)
