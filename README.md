# 2wd_microbit_robot_1s

2WD version of 4wd_microbit_robot (cb9a746), same parts. Power: one 18650 cell, IP5306-I2C charger and 5 V boost, DW01A protection.

- Rear motors M5 (RL) and M6 (RR) stay; ball caster CST1 at the front.
- Removed: M3, M4, drivers U8 and U9, J5-J8, R29-R32, the 20 front NeoPixels with their capacitors, C25-C30, C37, and the front side arms of the board.
- NeoPixel chain: 20 LEDs. 0-9 rear right, 10-19 rear left.
- PCA9685: channels 0-3 are free; 4-7 still drive the rear motors as on the 4WD.
- Use plain 43 mm wheels, not mecanum.

Checks (21 Dec 2026, KiCad 9.0.6): ERC 0 errors, DRC 0 errors, 0 unconnected. Not fabricated.

![top and bottom](2wd_1s_top_bottom.png)
