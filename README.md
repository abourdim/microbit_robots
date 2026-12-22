# 2wd_microbit_robot_1s

2WD version of 4wd_microbit_robot (84bb629), same parts. Power: one 18650 cell, IP5306-I2C charger and 5 V boost, DW01A protection.

- Rear motors M5 (RL) and M6 (RR) stay; ball caster CST1 at the front.
- Removed: M3, M4, drivers U8 and U9, J5-J8, R29-R32, the 20 front NeoPixels with their capacitors, C25-C30, C37, and the front side arms of the board.
- NeoPixel chain: 20 LEDs. 0-9 rear right, 10-19 rear left.
- PCA9685: channels 0-3 are free; 4-7 still drive the rear motors as on the 4WD.
- Use plain 43 mm wheels, not mecanum.

## Compact board (22 Dec 2026, branch `compact`)

The blocks are packed in tight rows and the front end moves back 20 mm. The schematic is the same as on `main`, which keeps the full-size board.

| | full size (`main`) | compact |
|---|---|---|
| board length | 158 mm | 138 mm |
| board width | 135 mm | 135 mm |
| board area | 149 cm2 | 132 cm2 |
| bare board, 1.6 mm (calculated) | 44 g | 39 g |

What limits it now: the 79.6 mm battery holder sets the body width, the servo mounts set the overall board width, and the two block rows fill the space between the front sensors and the battery. The ball caster is 20 mm closer to the wheels.

Every connector has its name and pin names on top and, mirrored, on the bottom. `kicad/scripts/2wd/compact/run.sh` rebuilds this board from the one on `main`.

![full size and compact](2wd_1s_compact_vs_full.png)

## Rear edge (22 Dec 2026)

All power connectors are on top at the rear edge, facing backwards. Seen from above, left to right: USB-C charge port J2, JST-PH J1, Phoenix screw terminal J3, POWER push button SW1.

- SW1 is now a side-press button, C&K PTS645VK39-2 LFS (LCSC C285519). It replaces the 12x12 button at the front. Same circuit: it drives the IP5306 KEY pin (short press on, two presses within 1 s off).
- Use only one battery at a time: BT1, J1 or J3. They are wired in parallel.
- J1 is now fitted. JST-PH is rated 2 A and the IP5306 charges at about 2.1 A, so use BT1 or J3 for charging and full load.
- Tighten the J3 screws before plugging in the micro:bit, which covers them.
- The only parts soldered on the bottom side are the bottom NeoPixels and their capacitors.

![rear edge, micro:bit hidden](2wd_1s_rear_edge.png)

## Groups

Parts with the same function sit together in aligned rows, inside a labelled outline on the top silkscreen. Every check starts with `kicad/scripts/2wd/annotate_check.py` (references, then board against schematic).

![groups](2wd_1s_groups.png)

Checks (22 Dec 2026, KiCad 9.0.6): ERC 0 errors, DRC 0 errors, 0 unconnected. Not fabricated.

![top and bottom](2wd_1s_top_bottom.png)
