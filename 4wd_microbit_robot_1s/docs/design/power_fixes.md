# Power section fixes

Written 21 December 2026, after a review of the board as built in
[ip5306_study.md](ip5306_study.md) section 6. Three problems, each with a fix sized below.

**Status (21 December 2026):** all three fixes are in the schematic (ERC clean) and on the PCB (DRC: every
pad connected, no clearance or short errors; see [PCB changes](#pcb-changes)). Not built or tested yet.

Figures marked *(estimate)* are hand calculations, not measurements. Thresholds come from the datasheets listed
under Sources; DW01A values differ between makers, so the range is given.


## Part numbers changed on 22 December 2026

The board was annotated again in KiCad (commit 810baf0): same circuit, same positions, new numbers. The sections below use
the old numbers. The schematic notes, the design rules and the workshop guide use the new ones.

| Kind | Old→new (the others did not change) |
|---|---|
| U | U3→U4, U4→U5, U5→U6, U6→U7, U7→U8, U8→U9, U9→U10, U10→U11, U11→U12, U12→U13, U13→U3 |
| Q | Q3→Q6, Q4→Q7, Q5→Q8, Q6→Q9, Q7→Q11, Q8→Q10, Q9→Q4, Q10→Q5, Q11→Q3 |
| SW | SW3→SW2, SW4→SW3, SW5→SW4, SW6→SW5, SW7→SW6, SW8→SW7 |
| R | R8→R6, R10→R7, R11→R8, R12→R9, R13→R10, R14→R11, R15→R13, R17→R21, R18→R26, R19→R27, R22→R28, R23→R29, R24→R30, R25→R31, R26→R32, R27→R33, R28→R34, R29→R35, R30→R36, R31→R37, R32→R38, R33→R39, R34→R40, R35→R41, R36→R42, R37→R43, R38→R44, R39→R45, R40→R46, R41→R47, R42→R48, R43→R49, R44→R50, R45→R14, R46→R15, R47→R23, R48→R24, R49→R25, R50→R22, R51→R16, R52→R17, R53→R12, R54→R18, R55→R19, R56→R20 |
| C | C1→C4, C2→C9, C3→C11, C4→C8, C5→C14, C6→C16, C7→C17, C8→C18, C9→C19, C10→C20, C11→C21, C12→C22, C13→C23, C14→C24, C15→C25, C16→C26, C17→C27, C18→C28, C19→C29, C20→C30, C21→C31, C22→C32, C23→C33, C24→C34, C25→C35, C26→C36, C27→C37, C28→C38, C29→C39, C30→C40, C31→C41, C32→C42, C33→C43, C34→C44, C35→C45, C36→C46, C37→C47, C38→C48, C39→C49, C40→C50, C41→C51, C42→C52, C43→C53, C44→C54, C45→C55, C46→C56, C47→C57, C48→C58, C49→C59, C50→C60, C51→C61, C52→C62, C53→C63, C54→C64, C55→C65, C56→C66, C57→C67, C58→C68, C59→C69, C60→C70, C61→C71, C62→C72, C63→C73, C64→C74, C65→C75, C66→C76, C67→C77, C68→C78, C69→C79, C70→C80, C71→C10, C72→C1, C73→C2, C74→C3, C75→C12, C76→C15, C77→C5, C78→C6, C79→C13, C80→C7 |
| D | D7→D1, D8→D2, D9→D3, D10→D4, D11→D5, D12→D6, D13→D7, D14→D8, D15→D9, D16→D10, D17→D11, D18→D12, D19→D13, D20→D14, D21→D15, D22→D16, D23→D17, D24→D18, D25→D19, D26→D20, D27→D21, D28→D22, D29→D23, D30→D24, D31→D25, D32→D26, D33→D27, D34→D28, D35→D32, D36→D29, D37→D30, D38→D31, D39→D33, D40→D34, D41→D35, D42→D36, D43→D40, D44→D37, D45→D38, D46→D39, D47→D41 |

## 1. Soft start for the motor switch Q1

### Problem

When the micro:bit sets MOT_EN, Q3 pulls the gate of Q1 straight to GND and Q1 connects BAT+ to VMOT at once.
VMOT carries C12 + C13 (2 × 4700 µF = 9.4 mF; 20 mF with the C14/C15 option). The only things limiting the
current are the cell, Q2, Q4/Q5, Q1 and the capacitor ESR, about 0.15–0.2 Ω in all *(estimate)*:

| | Value *(estimate)* |
|---|---|
| Peak current | 15–20 A |
| Time constant | about 2 ms (9.4 mF × 0.2 Ω) |
| BAT+ at the peak | about 1 V (3.7 V − 18 A × 0.16 Ω) |

BAT+ is the IP5306 battery input, so the 5 V rail and the micro:bit can drop out every time the motors are
turned on. The DW01A may also trip: the current stays above its over-current level (≈ 3 A, see fix 2) for about
4 ms, and the drop across Q4/Q5 at the peak (≈ 0.9 V) is close to the lowest short-circuit threshold (1.0 V).

### Fix

Slow Q1 down with a gate-drain (Miller) capacitor, so VMOT rises at a set rate and the current into the bulk
capacitors stays below 1 A. A gate-source capacitor keeps Q1 off when a cell is put in.

```
BAT+ ─────────┬──────────┬───────── Q1 source
              │          │
            R8 470k   C78 10 µF
              │          │
MOT_G ────────┴──────────┴───────── Q1 gate ──── C77 1 µF ──── VMOT (Q1 drain)
  │
 R50 47k
  │
 Q3 drain   (Q3 gate = MOT_EN, Q3 source = GND, unchanged)
```

| Ref | Change | Value | LCSC |
|---|---|---|---|
| R8 | value | 100k → **470k** | C17709 (already in the BOM) |
| R50 | new, between Q3 drain and MOT_G | **47k** 0805 | C17713 (check) |
| C77 | new, MOT_G to VMOT | **1 µF** 0805 | C344178 (already in the BOM) |
| C78 | new, MOT_G to BAT+ | **10 µF** 0805 | C386085 (already in the BOM) |

Place C77, C78 and R50 next to Q1; the Q3 drain trace now ends at R50.

### How it behaves *(estimate)*

While Q1 turns on, its gate sits at about BAT+ − 1.4 V and the current through R50 flows into C77, so VMOT rises
at (current in R50 − current in R8) / 1 µF. The current into the bulk capacitors is 9.4 mF × that rate.

| Cell | VMOT rise rate | Current into C12 + C13 | Ramp time |
|---|---|---|---|
| 3.0 V | 31 V/s | 0.29 A | ≈ 100 ms |
| 3.7 V | 46 V/s | 0.43 A | ≈ 80 ms |
| 4.2 V | 57 V/s | 0.54 A | ≈ 75 ms |

With the 20 mF option the current roughly doubles (≤ 1.1 A), still under the DW01A level.

- **Turn-on:** about 0.25 s before VMOT starts to rise, 80 ms of ramp, and Q1 fully on (Vgs past −2.5 V) about
  0.75 s after MOT_EN goes high. At the end Vgs = −0.91 × BAT+ (−2.7 V on an empty cell), so Q1 stays below
  85 mΩ.
- **Cell put in:** C78 and C77 divide the step, so Vgs ≈ −BAT+ × 1/11 = −0.38 V at 4.2 V, under the AO3401A's
  lowest threshold (−0.5 V). Q1 stays off.
- **Turn-off:** slow, about 5 s (470k × 11 µF). Q1 passes through its resistive region on the way, so the
  motors must already be stopped. When the robot is switched off this happens by itself: the PCA9685 loses
  power and the L9110S inputs are pulled low by R29–R37.
- **Heat in Q1 during the ramp:** about 0.4 A × 1.9 V ≈ 0.8 W for 80 ms, within the AO3401A's ratings.

Firmware:

1. Set MOT_EN high, then wait **1 s** before driving the motors.
2. Stop all motors (PCA9685 channels 0–7 at 0) **before** setting MOT_EN low.

### Simpler fallback

Fit one 470–1000 µF capacitor on VMOT instead of C12 + C13, with no new parts. The motors no longer share a rail
with the logic, so they do not need 9.4 mF. The peak current is the same, but it lasts about 0.2 ms instead of
2 ms, and the 536 µF on VSYS should ride through it. It is less certain than the soft start, so test it on a
prototype first.

## 2. Raise the DW01A over-current trip

### Problem

The DW01A cuts the battery when the drop across Q4 + Q5 passes 150 mV (120–180 mV) for 10–20 ms. With one
AO3400A on each side (≤ 32 mΩ at 4.5 V, ≤ 48 mΩ at 2.5 V; gate drive = cell voltage):

| | Q4 + Q5 | Trip current |
|---|---|---|
| Typical, full cell | ≈ 50 mΩ | ≈ 3 A |
| Worst, empty cell, warm FETs | ≈ 80 mΩ | ≈ 1.5 A |
| Best | ≈ 44 mΩ | ≈ 4 A |

The IP5306 alone can draw up to about 4 A from the cell at full 5 V output, and the motors add 0.3 A running
and 2–3 A stalled. Bright NeoPixels and a stalled motor will cut the whole robot off, especially on a low cell.

### Fix

Put a second AO3400A in parallel with each of Q4 and Q5. No SOT-23 part on LCSC was found with much lower
resistance (the best, DMN2300U-VB, is 22 mΩ at 4.5 V), so doubling the existing part is the simplest choice.

| Ref | Change | Value | LCSC |
|---|---|---|---|
| Q6 | new, in parallel with Q4 (G = DW_OD, S = BAT−, D = DW_MID2) | AO3400A | C347475 (already in the BOM) |
| Q8 | new, in parallel with Q5 (G = DW_OC, S = GND, D = DW_MID2) | AO3400A | C347475 |

Q6 and Q8 have their own drain node, DW_MID2, instead of sharing DW_MID with Q4/Q5. On the PCB they sit at the
other end of the protection row, past U3, C6, R19 and R18 (see PCB changes), so a DW_MID link between the two
pairs would need a second wide track round those parts. The result is two complete switches side by side
(Q4 + Q5 and Q6 + Q8), both driven by the same DW01A outputs. Electrically this is the same protection: both
pairs turn on and off together, and each pair blocks in both directions.

Result *(estimate)*: about 25 mΩ for the pair, so the trip moves to **about 6 A typical, 3 A worst case**. The
short-circuit trip (1.0–1.7 V) moves above 40 A. The IP5306 has its own output short-circuit cut-off, and VMOT is
behind Q1, so the board is still protected, but the cell must be one that can deliver that current for 0.3 ms
(any branded 18650 can).

How evenly the two pairs share the current depends on the copper between each pair and BAT− / GND, which is not
the same for both. This was not calculated. If one pair carries most of it, the trip current falls back towards
the single-pair figures above, so check it on the prototype: at a steady 3 A load, the drop across Q4 + Q5 and
across Q6 + Q8 should be within about 30 % of each other.

## 3. One battery input, and a charge current the cell can take

### Problem

BT1 (18650 holder), J1 (JST-PH) and J3 (screw terminal) are all fitted and all connect to BAT_RAW / BAT−.

- **Two cells at once:** a cell in BT1 and a pack in J1 or J3 are joined directly. If their charge differs, one
  charges the other with no limit.
- **Charge current:** the IP5306 charges at about 2.1 A. That suits an 18650 (0.6–1 C) but is 2 C or more for a
  small LiPo on J1. The IP5306-I2C can lower it over I2C (sources disagree on the register, 0x24 or 0x01), but its registers reset whenever it powers down,
  after a battery change, or after a DW01A trip. Firmware cannot make a safe charge current stick.
- **Connector rating:** JST-PH is rated 2 A. The robot can draw more than that from the cell, more so after fix 2.

### Fix

*(J1 was put back on 22 December 2026, see [Rear power input](#rear-power-input-22-december-2026).)*

Keep two battery inputs, the 18650 holder and a Phoenix screw terminal, and drop the JST:

| Ref | Change |
|---|---|
| J1 | mark **DNP**. Part field: "do not fit: JST-PH is rated 2 A and the IP5306 charges at 2.1 A" |
| J3 | stays fitted: Phoenix MPT 0.5 screw terminal (C5188442) on BAT_RAW / BAT−, now **next to J1** on the board edge. Description: "use BT1 or J3, never both" |

Only one cell may be connected at a time: either an 18650 in BT1, or a pack wired to J3 that can take a 2 A
charge. The back silkscreen says "BT1 or J3, never both" beside J3; the workshop guide must say it too. J1's
footprint stays on the board.

## Parts after the three fixes

| | Added | Changed | Not fitted |
|---|---|---|---|
| Fix 1 | R50, C77, C78 | R8 100k → 470k | – |
| Fix 2 | Q6, Q8 | – | – |
| Fix 3 | – | J3 moved next to J1 (PCB) | J1 |

New net names in the schematic: MOT_GD (Q3 drain to R50), DW_OD, DW_OC, DW_MID (Q4/Q5 drains) and DW_MID2
(Q6/Q8 drains). DW_OD, DW_OC and DW_MID were unnamed before.

Only R50 (47k) is a new LCSC number; everything else is already in the BOM.

## PCB changes

Made on 21 December 2026 with KiCad 9.0.9. Positions are board coordinates in mm.

| Part | Where |
|---|---|
| R50, C77, C78 | in a column right of Q3: (152.6, 129.4), (152.6, 131.6), (152.6, 133.8) |
| Q6, Q8 | at the right end of the protection row (Q4, Q5, U3, C6, R19, R18, Q6, Q8), at (139.6, 125.0) and (143.6, 125.0), turned like Q4/Q5; drains joined by a 1.2 mm bar |
| J1 | 2.2 mm to the left, to (114.0, 146.6), with its + / − / LIPO labels |
| J3 | from the top-right corner to the bottom edge right of J1, at (123.1, 149.35), wire entry facing out like J1 |
| Q2, R14, R5, R15, C4 | the row moved right to x = 127.0–135.85 to make room for J3 |

Tracks:

- **DW_MID widened from 0.25 mm to 1.2 mm.** This is a fix to the existing board: the Q4–Q5 drain link carries
  the full battery current, and at 0.25 mm it was the thinnest part of the battery path. DW_MID and DW_MID2 are
  in the Power net class (0.8 mm minimum).
- New: MOT_GD, MOT_G and the C77/C78 links (0.3–0.5 mm), DW_OD (70 mm in all, 6 vias) and DW_OC (27 mm, no
  vias) out to Q6/Q8, BAT− to Q6 (0.8 mm). DW_OD loops round under the micro:bit because a wide BAT− track
  splits the row between U3 and Q6 on both layers. It is a gate signal the DW01A switches only on a fault, so
  the length does no harm.
- Q8's source reaches GND through two vias beside its pad, as Q5's does through one. R18's GND pad has a short
  track to the GND via above it, since Q6 took one of its pour spokes.
- Moving Q6/Q8 there re-routed a VMOT section (now 479 mm in all, 23 vias, was 471 mm and 21 vias) and a +3V3
  section (458 mm, 11 vias, was 460 mm and 9 vias).
- Re-routed to make room: MOT_EN (now 68 mm, was 57 mm), one section each of PB_SDA and PB_SCL, and around J1/J3
  BAT_RAW, BAT−, BAT+, BAT_SENSE, NEO_D6 and the Q2 gate.
- Three GND stitching vias added where the new tracks cut off small pieces of the GND pour.

Silkscreen: each functional block has a thin outline (0.12 mm) and a short label on the front: BATTERY, USB-C
(already labelled USB CHG), CHARGER 5V, PROTECTION, MOTOR SW, 3V3 LDO, ADC, MOTOR PWM, I/O EXP, OLED I2C,
BUZZER, I2C + NEO, LIGHT and DRIVER FL/FR/RL/RR. The outlines follow the parts and stop at the board edge. The
17 references a line would have crossed were moved beside their part.

DRC with schematic parity: 0 unconnected pads, 0 footprint differences, no clearance, short or dangling-track
errors. The remaining items were all there before: silkscreen warnings (now 451, was 454), 4 co-located holes
for the C12/C15, C13/C14, J9/J12 and J10/J13 alternative footprints, and 1 footprint that differs from the
library.

Still to check by eye in KiCad: the new tracks and the outlines were placed by a script, so some tracks take
longer paths than a person would draw (DW_OD most of all), and 11 outline segments touch a neighbouring part's
silk in tight spots (J3, U11/C44, Q4, the micro:bit "3V" pin label). Nothing has been checked against a real 18650 or a stalled motor.

## Rear power input (22 December 2026)

The push button in this section was replaced the same day by a slide switch: see "On/off slide switch" below.

Rule for all boards: the JST, the Phoenix terminal and the power switch sit at the rear edge, on the top side,
facing backwards. This replaces the "J1 not fitted" part of fix 3.

| Ref | Now |
|---|---|
| J1 | JST-PH S2B-PH-K-S (C173752), **fitted again**, same place: (114.0, 146.6) |
| J3 | Phoenix MPT 0.5, unchanged: (123.1, 149.35) |
| SW1 | the 12x12 button at the front is replaced by a right-angle push button, C&K PTS645VK39-2 LFS (C285519), at (154.5, 149.8), pressed from the rear |

- SW1 stays a push button, not the slide switch of the 4xAA board: the IP5306 KEY pin needs short presses (one
  press on, two presses within 1 s off). A slide switch would read as one long press and would not cut the battery.
- **Connect only one of BT1, J1 or J3.** The back silkscreen says so.
- **J1 limits:** JST-PH is rated 2 A and the IP5306 charges at about 2.1 A. Only plug in a cell that accepts a
  2.1 A charge, never a small LiPo. BT1 or J3 is the better choice for charging and for full load.
- PWR_BTN re-routed from R49 to the rear (2 vias); the VSYS track on the back moved 1.9 mm forward round the
  button's support pins.
- DRC: 0 errors, 0 unconnected, schematic parity clean. Not built or tested yet.

## Groups, outlines and alignment (22 December 2026)

- Every functional block has its own outline (0.15 mm) and label on the front silkscreen, in the style shared by
  all the robot boards. This replaces the thin outlines listed under PCB changes. MOTOR RL and MOTOR RR are
  L-shaped, because a rectangle would run over the micro:bit rings.
- R1/R2 joined the I2C MUX group; C37 joined MOTOR FL; the ADC parts, the charger resistors and capacitors, the
  reverse-protection and battery-level rows, the PWM pull-downs and the I2C pull-ups were lined up.
- The bottom NeoPixels and their capacitors did not move.
- Moved parts re-routed; 175 GND stitching vias added in the rear half.
- Tested after checking the annotation (218 symbols, none missing or duplicated) and comparing the PCB with the
  schematic (679 pins, no difference): DRC 0 errors, 0 unconnected, parity clean; ERC 0 errors.
- The smallest designators are 0.5 mm tall where parts are tight and may print faintly.

## Compact layout (22 December 2026)

The blocks are packed tightly, and the board is 148.8 mm long instead of 158.0 mm (140 cm² instead of 154 cm²).
The full-size layout is commit 84bb629.

- **Fixed parts, do not move:** the OLED sockets J9, J10, J12 and J13, the VL53L0X socket J22, the sonar mounting
  holes and the ball caster. They are exactly where they were in 84bb629.
- Behind them: one row with the buzzer, I2C multiplexer, buttons, NeoPixel driver and light sensor, then one with the
  ADC, IMU and PWM pull-downs, I/O expander and motor PWM. The outlines in a row share the same top and bottom.
- The battery, the micro:bit and the blocks under it moved 17.7 mm forward. The USB-C, battery inputs and on/off switch
  are still on the rear edge, which is now straight between the two bumper arms.
- The servos and the rear wheels, with their lights, bumpers and capacitors, moved 9.2 mm forward together, as on the
  4WD 2S board. The outline is the one of that board, apart from the rear edge and the battery strap slots.
- The two chassis holes near (88.8, 59.4) and (176, 59.4) are gone, as on the 2S. J5 and J7 moved next to J6 and J8.
- All tracks are new, with 0.8 mm for battery, motor and charger nets, 0.6 mm for VSYS and 0.4 mm for +3V3, narrowed
  to 0.25 mm only close to small pads. Ground is routed as well as poured; 237 stitching vias.
- C25 pin 2, Q5 pin 2 and SW6 pin 3 connect to the ground pour without thermal spokes.
- Connector names and pin names are on both sides. The battery holder covers the last pin names of J4 on the top.

## On/off slide switch (22 December 2026)

No power button any more. SW1 is the slide switch used on the 2S and 4xAA boards, SK12D07VG4 (C393937), at the rear
edge at (153.3, 133.14) with the lever facing backwards. Lever towards SW1 pin 1 is ON.

| Part | Job |
|---|---|
| SW1 | puts SW_ON on BAT+ (on) or GND (off); microamps only, the switch is rated 0.3 A |
| Q10 AO3400A, R52 47k | turn Q9 on when SW_ON is high |
| Q9 AO3401A, R51 470k, C79 100nF | switch the 5 V: V5_RAW (U2 output, C72-C74) to VSYS, with a soft start |
| C80 1µF, R53 470k, Q11 AO3400A | pull KEY low once, about 0.35 to 0.8 s, at each switch-on; R49 stays in series with KEY |
| R54, R55, R56 330 Ω | about 46 mA minimum load on VSYS, only while the switch is on |

- **On:** Q11 gives the IP5306 one short press and Q9 connects the 5 V rail. If the 5 V has stopped (empty cell, light
  load), slide the switch off, wait 2 s, then on. Two off-on moves within 1 s count as a double press and may turn it off.
- **Off:** VSYS and +3V3 are cut, MOT_EN falls, and Q1 cuts the motors. The IP5306 stays on the cell and goes to
  standby after 32 s (50 µA in the datasheet).
- **USB-C:** the IP5306 stays connected to the cell, so charging does not depend on the switch.
- **Firmware:** do not set bit 1 of IP5306 register 0x00 (boost always on). It was needed with the button; now it would
  stop the chip from reaching standby with the switch off. The function was removed from the workshop programs.
- **Cost of the minimum load:** about 0.23 W, roughly 70 mA from the cell while on. Leave R54-R56 out if the measured
  VSYS current is always well above 45 mA without them.
- **From the datasheet:** short press 30 ms to 2 s starts the boost; light-load cut-off at 45 mA for 32 s; standby 50 µA.
- **To test on the first board:** start from the battery alone, also when the cell is inserted with the switch on; no
  cut-off after 32 s; current with the switch off; charging in both positions; unplugging USB-C while on; Q9's
  temperature at full load (about 0.25 W at 2 A).
- Tested after checking the annotation (229 symbols, none missing or duplicated) and comparing the PCB with the
  schematic (705 pins, no difference): DRC 0 errors, 0 unconnected, parity clean; ERC 0 errors.

## Still open from the review

Not covered here: U4 (AP2112K) heat now that it drops 5 V to 3.3 V, the VSYS_SENSE divider reading full scale at
5 V (R23 → 6.8k would fix it), and the micro:bit USB powering the +3V3 rail when the robot is off.

## Sources

- AO3400A and AO3401A datasheets, Alpha & Omega:
  [AO3400A](https://www.aosmd.com/res/datasheets/AO3400A.pdf),
  [AO3401A](https://aosmd.com/sites/default/files/res/data_sheets/AO3401A.pdf)
- DW01A datasheets (thresholds and delays vary by maker):
  [uElectronics copy](https://uelectronics.com/wp-content/uploads/2021/05/Datasheet-DW01A.pdf),
  [DW01-G](https://www.mikrocontroller.net/attachment/200783/DW01-G-DS-10_EN.pdf)
- IP5306 charge current, battery current and register behaviour:
  [done.land IP5306](https://done.land/components/power/powersupplies/battery/chargers/charge-discharge/ip5306/),
  [done.land IP5306-I2C](https://done.land/components/power/powersupplies/battery/chargers/charge-discharge/ip5306/ip5306i2c/),
  [Linux ip5xxx_power IP5306 patch](https://lkml.iu.edu/hypermail/linux/kernel/2411.2/03243.html)
- Low-resistance SOT-23 search: [DMN2300U-VB (C29778956)](https://www.lcsc.com/product-detail/C29778956.html)

## Micro:bit rings (22 December 2026)

Each of the five micro:bit holes (GND, 3V, P2, P1, P0) keeps its plated 3.2 mm hole and 6.0 mm copper ring on both sides,
and now has 8 small plated vias in the ring (0.4 mm drill, 0.8 mm copper, 2.3 mm from the centre), on the net of the ring.
Same footprint as on the 4WD 4xAA board. The holes, parts and tracks did not move.
The rings connect to the copper pours without thermal spokes.

The two mounting tabs of the slide switch SW1 (pads M1 and M2) are now in the schematic, on GND. SW1 pin 2 connects to the
ground pour without thermal spokes.
