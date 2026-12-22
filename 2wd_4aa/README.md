# 2wd_microbit_robot_4aa

2WD version of 4wd_microbit_robot_4aa (f0c4c7b), same parts. Power: 4 x AA holder, TPS565208 5 V buck, switch + Phoenix + JST on top at the rear edge, under the micro:bit. Tighten the Phoenix wires before plugging in the micro:bit.

- Rear motors M5 (RL) and M6 (RR) stay; ball caster CST1 at the front.
- Removed: M3, M4, drivers U8 and U9, J5-J8, R29-R32, the 20 front NeoPixels with their capacitors, C25-C30, C37, and the front side arms of the board.
- NeoPixel chain: 20 LEDs. 0-9 rear right, 10-19 rear left.
- PCA9685: channels 0-3 are free; 4-7 still drive the rear motors as on the 4WD.
- Parts with the same function are grouped, outlined and labelled on the top silkscreen.
- Each of the 5 micro:bit holes has 8 small plated holes (0.4 mm) in its ring, on the same net.
- Connectors are named on both sides, pin by pin; the bottom labels read from below.
- Compact layout: the buzzer, I2C mux and light sit beside the front sensor sockets and everything behind them moved 14 mm forward. Outline 135.1 x 144.0 mm (was 158.0), board area 137 cm2 (was 149). The longer version is commit a397e0c.
- Use plain 43 mm wheels, not mecanum.

Checks (22 Dec 2026, KiCad 9.0.6): ERC 0 errors, DRC 0 errors, 0 unconnected. Not fabricated.

![top and bottom](2wd_4aa_top_bottom.png)

![labels, top and bottom](2wd_4aa_labels.png)
