# Study: replace the power section with an IP5306

Question (18 December 2026): what would an **IP5306** "power bank on a chip" bring to the micro:bit robot,
and what would it cost? Nothing here is decided and the board is unchanged.

Figures marked *(estimate)* are typical values, not measured on this robot. IP5306 values come from
distributor pages and third-party copies of the datasheet (see Sources); check them against the current
Injoinic datasheet before designing.

## 1. Today

One 18650 cell (1S, 3.0–4.2 V). Everything except logic runs at battery voltage.

| Job | Parts today |
|---|---|
| Charging from USB-C (charge only) | TP4056 U3 (linear, 1 A) + program resistor, CHG/FULL LEDs D5, D6 |
| Cell protection | DW01A U4 + Q4, Q5 (AO3400A, FS8205A-style) |
| Reverse-battery block | Q2 (AO3401A) |
| Run from USB while charging | Q6 load-sharing P-FET |
| Soft power | Q1 main switch (AO3401A), Q3 hold, POWER button SW2, SW3 slide switch to force on |
| 3.3 V for the micro:bit and logic | AP2112K-3.3 U6 (LDO, 600 mA) |
| System rail VSYS (3.0–4.2 V) | 4 × L9110S → 4 × N20 **3 V** motors, 2 × SG90 servos, 14 × WS2812 (XL-5050RGBC-2812B), 4700 µF or 10000 µF bulk caps C13–C16 |

Weak points of running everything at cell voltage:

- **SG90 servos** are rated 4.8–6 V. At 3.5 V they are slower and weaker, and they get worse as the cell
  runs down.
- **WS2812 NeoPixels** are specified for about 3.5–5.3 V. Near an empty cell the blue (and white) gets dim
  and colours shift; the data line at 3.3 V is fine either way.
- **Motors** are 3 V N20s, so battery voltage suits them (a full cell overdrives them a little).

## 2. What the IP5306 is

An 8-pin chip (ESOP-8 with exposed pad) from Injoinic that combines:

- a **switching charger** for one Li-ion cell, up to about **2.1 A**;
- a **synchronous boost** to **5 V**, about **2.4 A** (some copies of the datasheet say 2.1 A out);
- a **KEY** input for one push button (short press on, double press off);
- **battery-level LEDs** (3 pins, up to 4 LEDs);
- over-discharge, output short-circuit and over-temperature protection, and running the load while it
  charges.

| Version | LCSC | Price, 5+ pcs | Extra |
|---|---|---|---|
| IP5306 | C181692 | ≈ $0.27 | – |
| IP5306-I2C | C488349 | ≈ $0.27 | I²C registers: charge state, 4-step battery level, turn off auto-standby |

Prices are from cached LCSC pages and moved between snapshots; check the live page.

The I²C version's address is **0x75** *(from community libraries; check the datasheet)*. The bus already has
XL9535 0x20, VL53L0X 0x29, ADS7830 0x48, MPU6050 0x68, PCA9685 0x40 (all-call 0x70) and PCA9546 **0x71**
(A0 tied high). The OLEDs (0x3C) sit behind the PCA9546, so **no clash**.

## 3. Benefits for this robot

1. **A steady 5 V rail** for the servos and the NeoPixels: full servo torque and speed, steady NeoPixel
   colours, from a full cell down to an empty one.
2. **Fewer parts.** It replaces U3 + its resistor, U4 + Q4 + Q5, Q6, Q1 + Q3 and their resistors, and
   the two charge LEDs: **about 12–15 parts**, for 1 chip, 1 inductor and a few capacitors.
3. **Faster, cooler charging:** about 2 A switching, against 1 A linear (the TP4056 turns the difference
   between USB and cell voltage into heat).
4. **Same button, simpler logic.** SW2 goes straight to KEY. The hold transistor and its firmware go away.
5. **Battery gauge** on LEDs, and with the I²C version a level the micro:bit can show on its LED matrix.
6. **Cheap and common:** about $0.27, and widely used in power banks and small robots.

## 4. Drawbacks and risks

| Risk | Effect on this robot | Way round |
|---|---|---|
| **Auto-standby**: below ≈ 45 mA for ≈ 32 s the 5 V output turns off | An idle robot (micro:bit only, LEDs off) cuts out after half a minute | IP5306-I2C: turn auto-standby off at start-up; or a keep-alive load (wastes power) |
| **5 V output limit ≈ 2.4 A** | Worst case on 5 V is about 2.3 A (see section 5): close to the limit, so the micro:bit may brown out | Keep the **motors on the cell**, not on 5 V; dim NeoPixels in firmware |
| Output may **drop briefly when USB is plugged in or out** *(reported by users, check)* | micro:bit reset when you plug in the charger | Enough bulk capacitance on 5 V; test on a prototype |
| **Not a cell protector** like the DW01A | Over-discharge stops the boost, but the motors on the cell keep draining it | Keep DW01A + Q4/Q5, or use a protected 18650, plus a firmware cut-off with the ADS7830 |
| Low-battery cut-off voltage | Not found in the sources checked | Read it in the Injoinic datasheet |
| Switching converter, 1 µH inductor, exposed pad | Layout care next to the IMU and the I²C lines; exposed pad must be soldered to GND | Short loop, ground pour, vias under the pad (same pad type as the TP4056 today) |
| 3.3 V from 5 V through the AP2112 LDO | 1.7 V × current lost as heat (≈ 0.2 W at 120 mA) | Fine for the logic; or keep U6 fed from the cell |
| Board rework | The rear power section, just re-routed, changes again | – |

## 5. Rough 5 V power budget *(estimates)*

| Load | Typical | Worst case |
|---|---|---|
| 14 × WS2812 | ≈ 280 mA (20 mA each, mid brightness) | ≈ 840 mA (60 mA each, full white) |
| 2 × SG90 | ≈ 300 mA moving | ≈ 1.3 A (both stalled) |
| 3.3 V logic through U6 (micro:bit, OLEDs, PCA9685, XL9535, sensors) | ≈ 100 mA | ≈ 200 mA |
| **Total on 5 V** | **≈ 0.7 A** | **≈ 2.3 A** |
| 4 × N20 motors (stay on the cell) | ≈ 0.3 A running | 2–4 A stalled |

So the 5 V rail is fine in normal use, but **the motors must stay on the cell**.

## 6. Proposed layout if we go ahead

```
USB-C (charge) ──VIN──► IP5306 ◄──BAT──► Q2 ──► 18650 (+ DW01A/Q4/Q5 if kept)
                          │  KEY ◄── SW2 (POWER)
                          │  LED1..3 ──► 2–4 gauge LEDs (reuse D5/D6 spots)
                          └─ VOUT 5 V ──► servos, WS2812s, U6 → +3V3 → micro:bit 3V ring
cell ──► L9110S × 4 ──► N20 motors (+ C13–C16 bulk caps)
```

Remove: U3 and its resistor, Q6, Q1, Q3 and their resistors (and U4, Q4, Q5 only with a protected cell).
Add: IP5306 (or IP5306-I2C), 1 µH inductor (saturation ≥ 4 A), input and output capacitors (about
10 µF on VIN, 22 µF + 22 µF on VOUT, 10 µF on BAT; datasheet values to confirm).

Firmware changes: drop the soft-power hold; with the I²C version, write the "no auto-standby" bit at start-up
and read the battery level.

## 7. Recommendation

- **Worth it if** you want strong servos and steady NeoPixels, and fewer parts in the power section. Pick
  the **IP5306-I2C**: it fixes the auto-standby problem, and the micro:bit can show the battery level.
- **Keep the motors on the cell**, and keep the DW01A unless the kit ships with protected cells.
- **Not worth it if** the servos and NeoPixels are good enough at cell voltage today: the current design
  works, is fully routed and passes DRC.
- Before changing the board: try an IP5306 power-bank module (a few dollars) wired to the current board's
  servo and NeoPixel rail, and check auto-standby and plug-in resets with the real loads.

## Sources

- [LCSC: INJOINIC IP5306 (C181692)](https://www.lcsc.com/product-detail/C181692.html) and its
  [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_INJOINIC-IP5306_C181692.pdf)
- [LCSC: INJOINIC IP5306-I2C (C488349)](https://www.lcsc.com/product-detail/C488349.html) and its
  [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2002201407_INJOINIC-IP5306-I2C_C488349.pdf)
- [IP5306 datasheet copy (Electrokit)](https://electrokit.com/upload/quick/12/91/662c_IP5306.pdf)
- [IP5306-I2C register list (Scribd)](https://www.scribd.com/document/724849128/IP5306-I2C-registers)
