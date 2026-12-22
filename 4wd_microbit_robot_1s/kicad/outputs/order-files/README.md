# Order files: 4WD 1S board

**Out of date since 22 December 2026, 14:50 UTC. Do not order from these files:** the QR codes on the board have changed. New files are being made.

Made from commit 6a9e630 of `microbit_robots` (22 December 2026). Nothing has been ordered.

The QR codes on both sides open https://abourdim.github.io/microbit_robots/4wd_microbit_robot_1s/. Order files made earlier have old QR codes: do not use them.

## Before ordering: measure one 18650 holder

These measurements are for the holder BH-18650-A1AJ006 (C5290175). Its drawing could not be checked.

- Distance between the two solder pins, centre to centre: the board has **72.0 mm**. Between 71.5 and 72.5 mm fits.
- Pins: they must pass through a 2.0 mm hole.
- Plastic pegs underneath, if any: the board has two 3.2 mm holes, 55.6 mm apart.

If it doesn't match, the board can be changed before ordering, or powered from J1 (JST) or J3 (screw terminal) with no holder fitted.

## Settings at the fab

| Setting | Choose |
|---|---|
| File | `4wd_microbit_robot_gerbers.zip` |
| Material | FR-4 |
| Layers | 2 |
| Size | 135.1 x 148.8 mm (should fill in by itself) |
| Different designs | 1 |
| Delivery format | Single board |
| Thickness | 1.6 mm |
| Colour | Any dark colour, such as blue, green or black. The QR codes need white print on a dark board |
| Surface finish | HASL lead-free (plain HASL also works) |
| Outer copper | 1 oz |
| Vias | Tented (covered) |
| Smallest hole / via diameter | 0.3 mm / 0.6 mm or the nearest option that allows it |
| Confirm production file | Yes |
| Everything else | Leave the default |

The smallest track is 0.25 mm. These limits were compared with JLCPCB's published 2-layer limits.

Small printed text: many part numbers are 0.5 to 0.8 mm high, below JLCPCB's 1.0 mm minimum, so some may print faint. This doesn't affect how the board works. The assembly guide (`4wd_1s/docs/assembly`) shows where each part goes.

## Files

- `4wd_microbit_robot_gerbers.zip`: what the fab needs to make the board.
- `parts_list_all.csv`: every part, with LCSC numbers.
- `assembly_bom_smd.csv` and `assembly_placement_smd.csv`: only if the fab solders the small parts. 157 are on top and 36 underneath, so choose assembly on both sides. Check each chip's rotation in the fab's preview, because it can differ from KiCad's. Connectors, switches, big capacitors, bumpers, the buzzer and the holder are still soldered by hand.
- `preview_top.png` and `preview_bottom.png`: drawn from the Gerber files.

## Test the first board before making more

The slide switch circuit has not been tested on a real board.

1. It starts from the battery alone.
2. It stays on for more than 32 seconds.
3. It charges with the switch on, and with it off.
