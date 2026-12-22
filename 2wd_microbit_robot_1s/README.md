# 2wd_microbit_robot_1s

2WD version of 4wd_microbit_robot (84bb629), same parts. Power: one 18650 cell, IP5306-I2C charger and 5 V boost, DW01A protection.

- Rear motors M5 (RL) and M6 (RR) stay; ball caster CST1 at the front.
- Removed: M3, M4, drivers U8 and U9, J5-J8, R29-R32, the 20 front NeoPixels with their capacitors, C25-C30, C37, and the front side arms of the board.
- NeoPixel chain: 20 LEDs. 0-9 rear right, 10-19 rear left.
- PCA9685: channels 0-3 are free; 4-7 still drive the rear motors as on the 4WD.
- Use plain 43 mm wheels, not mecanum.

## Compact board (22 Dec 2026)

The blocks are packed in tight rows and the front end moves back 20 mm. The full-size board is commit 7dda3ab.

| | full size (7dda3ab) | compact |
|---|---|---|
| board length | 158 mm | 138 mm |
| board width | 135 mm | 135 mm |
| board area | 149 cm2 | 132 cm2 |
| bare board, 1.6 mm (calculated) | 44 g | 39 g |

What limits it now: the 79.6 mm battery holder sets the body width, the servo mounts set the overall board width, and the two block rows fill the space between the front sensors and the battery. The ball caster is 20 mm closer to the wheels.

Every connector has its name and pin names on top and, mirrored, on the bottom. `kicad/scripts/2wd/compact/run.sh` rebuilds this board from the full-size one.

Before the slide switch replaced the power button:

![full size and compact](2wd_1s_compact_vs_full.png)

## Rear edge (22 Dec 2026)

All power connectors are on top at the rear edge, facing backwards. Seen from above, left to right: USB-C charge port J2, JST-PH J1, Phoenix screw terminal J3, on/off slide switch SW1.

- There is no power button. SW1 is a slide switch, SK12D07VG4 (LCSC C393937), lever backwards: left is ON, right is OFF, seen from above with the front away from you. The labels are beside it and on the bottom.
- ON: Q9 connects the 5 V rail (V5_RAW to VSYS), and Q11 presses the IP5306 KEY once for about 0.5 to 0.8 s. OFF: the 5 V, 3.3 V and motor supplies are cut, and the IP5306 goes to standby after 32 s.
- USB-C charges with SW1 on or off.
- Do not slide it off and on twice within 1 second: the charger chip reads that as a double press and turns off. If the 5 V has stopped, slide off, wait 2 s, slide on.
- Firmware must not set the IP5306 "boost stays on" bit (register 0x00 bit 1), or the chip never reaches standby with SW1 off.
- R54-R56 draw about 46 mA while SW1 is on, so the IP5306 does not stop at light load.
- This circuit is the same as on the 4WD 1S board. It has not been tested on a bench yet.
- Use only one battery at a time: BT1, J1 or J3. They are wired in parallel.
- J1 is now fitted. JST-PH is rated 2 A and the IP5306 charges at about 2.1 A, so use BT1 or J3 for charging and full load.
- Tighten the J3 screws before plugging in the micro:bit, which covers them.
- The only parts soldered on the bottom side are the bottom NeoPixels and their capacitors.

![rear edge, micro:bit hidden](2wd_1s_rear_edge.png)

## Groups

Parts with the same function sit together in aligned rows, inside a labelled outline on the top silkscreen. Every check starts with `kicad/scripts/2wd/annotate_check.py` (references, then board against schematic).

![groups](2wd_1s_groups.png)

Each of the five micro:bit rings (GND, 3V, P2, P1, P0) has 8 plated vias, 0.4 mm drill, inside its copper and on the net of the ring. The holes themselves did not move.

![micro:bit rings, top and bottom](2wd_1s_microbit_vias.png)

![rear view, parts fitted](2wd_1s_rear_view.png)

Checks (22 Dec 2026, KiCad 9.0.6): ERC 0 errors, DRC 0 errors, 0 unconnected. Not fabricated.

![top and bottom](2wd_1s_top_bottom.png)
