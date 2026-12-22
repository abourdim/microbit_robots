# Study: replace the power section with an IP5306

Question (18 December 2026): what would an **IP5306** "power bank on a chip" bring to the micro:bit robot,
and what would it cost?

**Decided on 19 December 2026:** the board now uses the **IP5306-I2C**. Section 6 describes what was built;
sections 1–5 are the original study (part numbers there are from before the renumbering).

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

**Update, 19 December 2026: the board now has 40 NeoPixels** (5 on top and 5 underneath each wheel). At full
white they alone draw about **2.4 A**, the whole IP5306 output, and the worst case on 5 V becomes about 3.9 A.
The firmware must cap NeoPixel brightness: at 25 % they draw about 0.6 A, and the worst case drops to
about 2.1 A.

## 6. What was built (19 December 2026)

```
USB-C J2 ──VBUS──► IP5306-I2C U2 ◄──BAT+──► Q2 ──► 18650 (DW01A U3 + Q4/Q5 kept)
                     │  SW ──L1 1 µH──► BAT+
                     │  KEY ◄── R49 ◄── POWER button SW1
                     │  SCL/SDA ◄──► PCA9546 channel 2 (pull-ups R47/R48 to BAT+)
                     └─ VOUT 5 V = VSYS ──► 40 NeoPixels, servos J18–J21, J4 pin 9, U4 → +3V3 → micro:bit
BAT+ ──Q1 (on when XL9535 P07 MOT_EN is high)──► VMOT ──► 4 × L9110S ──► N20 motors (+ C12–C15)
micro:bit P0 ──► U13 74AHCT1G125 (3.3 V → 5 V) ──► R12 ──► first NeoPixel
```

| Part | Value | LCSC | Job |
|---|---|---|---|
| U2 | IP5306-I2C | C488349 | On the old TP4056 footprint (ESOP-8, exposed pad to GND) |
| L1 | 1 µH, 9 A saturation (YSPI0518S-1R0M) | C46595822 | Boost and charger inductor |
| C2, C71 + R45 | 10 µF, 10 µF + 2 Ω | C386085, C17606 | VIN capacitor and snubber (datasheet fig. 8) |
| C72–C74 | 3 × 22 µF | C45783 | VOUT (VSYS) capacitors |
| C3, C75 + R46 | 22 µF, 22 µF + 0.5 Ω | C45783, C28319 | BAT capacitor and snubber |
| R47, R48 | 3k | C17661 | I²C pull-ups to BAT+, as the datasheet asks |
| R49 | 10k | C2930231 | KEY to the POWER button |
| U13 + C76 | 74AHCT1G125 + 100 nF | C7484 | NeoPixel data from 3.3 V to 5 V |

- **USB input:** the B5819W D1 is gone. Its drop of about 0.4 V would take USB below the IP5306's 4.75 V
  input minimum.
- **Motors:** stay on the cell (VMOT). Q1 and Q3, once the soft-power latch, now switch the motor drivers,
  driven by XL9535 P07 (MOT_EN). R17 keeps them off until the micro:bit turns them on.
- **Kept:** DW01A U3 with Q4/Q5, reverse-battery block Q2, battery divider R5/R15 to the ADS7830, bulk
  capacitors C12–C15 (now on VMOT) and C11 (on VSYS).
- **Removed:** TP4056 resistor R16, charge LEDs D4/D5 with R6/R7, D1, load sharing D6/Q6/R20/R21, soft-power
  diodes D2/D3 and R9, slide switch SW2.
- **Not connected:** IP5306 INT.

Firmware:

1. At start-up, select PCA9546 channel 2 and set bit 1 of register 0x00 (boost stays on at light load).
   Read the register first and write it back with only that bit changed. The registers reset at every
   power-up.
2. Set XL9535 P07 (MOT_EN) high before driving the motors, low to save the battery.
3. Cap the NeoPixel brightness at about 25 %.
4. Show the charge state on the LED matrix (it replaces the CHG/FULL LEDs): 0x70 bit 3 = charging,
   0x71 bit 3 = full.
5. Off: two presses on the POWER button within 1 s.

Points 1 and 5 no longer apply: since 22 December 2026 a slide switch replaces the button, see "On/off slide switch" in
[power_fixes.md](power_fixes.md).

Still to check on the first board: whether VSYS drops when USB is plugged in or out, the low-battery
cut-off voltage, and the IP5306's temperature with the LEDs and servos at full load.

## 7. Recommendation (original, 18 December 2026)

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
- Parts: [YJYCOIN YSPI0518S-1R0M (C46595822)](https://datasheet.lcsc.com/datasheet/pdf/cc8c58ae6ea0a0aa532e2aa8bf2ba871.pdf?productCode=C46595822),
  [SN74AHCT1G125DBVR (C7484)](https://www.lcsc.com/product-detail/C7484.html),
  [0.5 Ω 0805 (C28319)](https://lcsc.com/product-detail/Chip-Resistor-Surface-Mount_UNI-ROYAL-Uniroyal-Elec-0805W8F500LT5E_C28319.html),
  [2 Ω 0805 (C17606)](https://jlcpcb.com/partdetail/18294-0805W8F200KT5E/C17606),
  [3 kΩ 0805 (C17661)](https://jlcpcb.com/partdetail/0805W8F3001T5E/C17661)
