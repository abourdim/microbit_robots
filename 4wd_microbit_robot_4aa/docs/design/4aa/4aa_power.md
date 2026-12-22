# 4 × AA variant: power section and placement

Variant of [`4wd_microbit_robot`](https://github.com/abourdim/microbit_robots/tree/main/4wd_microbit_robot_1s) (commit 3a4a080) that runs on
**4 AA cells (alkaline 1.5 V or NiMH 1.2 V)** instead of one 18650 cell. Same rules as the 2S variant: simple power
chain, battery charged (or replaced) off the board, battery level read by the ADS7830, all parts on top, grouped by
function inside silkscreen frames, hand-solderable parts, LCSC parts only, from the workshop stock where possible.

Status (21 December 2026): **routed and DRC clean, schematic updated.** Not fabricated yet. Figures marked *(estimate)* are not measured.

## 1. Pack voltage

| Cells | Full | Nominal | Empty (stop) |
|---|---|---|---|
| 4 × alkaline | 6.4 V (fresh, no load) | 6.0 V | 4.4 V (1.1 V/cell) |
| 4 × NiMH | 5.6 V (off the charger) | 4.8 V | 4.4 V (1.1 V/cell) |

So the pack is **4.4–6.4 V**: sometimes above and sometimes below 5 V.

## 2. Power chain (chosen 21 Dec 2026: TPS565208 buck, as on the 2S board)

```
4×AA holder BT1 ──lead──► J1 (JST-PH) ──► F1 4 A ──► Q2 AO3401A (reverse block) ──► Q4 AO3401A ──► BAT+ (4.4–6.4 V)
                                                                                   gate ◄── SW1 slide switch (ON = gate to GND)
BAT+ ──► Q1 AO3401A (MOT_EN, as before) ──► VMOT ──► 4 × L9110S ──► N20 motors
BAT+ ──► U2 TPS565208 + L1 4.7 µH ──► VSYS 5 V ──► servos, 40 NeoPixels, U13, PWM header
                                       VSYS ──► U4 AP2112K-3.3 ──► +3V3 ──► micro:bit, logic
BAT+ ──► R5 470k / R15 150k ──► BAT_SENSE (ADS7830 CH6)
```

* **Above ~5.4 V** in, VSYS is a steady 5 V.
* **Below that** the buck runs at its maximum duty cycle and VSYS follows the pack, about 0.85–0.9 × V_pack
  *(estimate)*: ≈ 4.3 V at a 4.8 V NiMH pack. Servos and NeoPixels are fine there (NeoPixels need ≥ 3.5 V).
  AP2112K still gives 3.3 V down to ≈ 3.6 V on VSYS.
* The TPS565208 needs **≥ 4.5 V in**, so the board stops at about 1.12 V per cell. That is the end of a NiMH
  cell anyway; an alkaline cell still has some charge left at that point (most of it is used by 1.1 V under load).
* A true buck-boost would give 5 V right to empty, but the parts that do 2 A+ are QFN packages, not hand-solderable
  and not in stock (option turned down 21 Dec 2026).

### Parts (power section only)

| Ref | Part | LCSC | Stock |
|---|---|---|---|
| BT1 | MYOUNG BH-AA-B5BJ008 4×AA holder, 150 mm lead, PH2.0 plug | C5290187 | yes (200) |
| J1 | JST S2B-PH-K-S, 2-pin PH side entry (the holder plugs in from the rear) | C173752 | yes |
| J3 | Phoenix MPT 0,5/2-2,54 screw terminal, side entry | C5188442 | yes |
| F1 | Littelfuse 0440004.WR 4 A 1206 fast SMD fuse, **on the bottom side** (user choice, 21 Dec 2026) | C206971 | **buy** |
| Q2, Q4 | AO3401A (reverse block, main switch) | C347476 | yes |
| R14, R10 | 10k gate resistors | C2930231 | yes |
| SW1 | SK12D07VG4 slide switch (carries gate current only) | C393937 | yes |
| U2 | TI TPS565208, SOT-23-6 | C2650336 | yes (5) |
| L1 | Bourns SRP7028A-4R7M 4.7 µH | C840529 | yes |
| C2, C6 | 22 µF 25 V 0805 (buck input; C3 is a third one on BAT+) | C45783 | yes |
| C71, C72 | 22 µF 10 V 0805 (buck output) | C29277 | yes |
| C73 | 100 nF (boot, VBST–SW) | C314285 | yes |
| R13 / R18 | 51k / 9.1k feedback, 0.76 V × (1 + 51/9.1) ≈ 5.02 V | C325782 / C325830 | yes |
| R19 | 100k EN pull-up to BAT+ | C149504 | yes |
| R15 | changed 470k → **150k** (BAT_SENSE: 6.4 V → 1.55 V at the ADC) | C286598 | yes |

Removed from the 1-cell board: 18650 holder, IP5306-I2C (U2) and its L1/R45–R49/C2/C71–C75, DW01A (U3) with
Q4/Q5/R18/R19/C6, USB-C charge port J2 and its CC resistors, screw terminal J3, 12 × 12 POWER button SW1, the
duplicate top-side QR code G2 (G1 on the bottom stays). C8 and C10 (second 100 nF and 22 µF on the LDO) are
dropped to make room; C7 10 µF and C9 22 µF stay.

Things to check:
* **Holder size**: 62 × 58 × 15 mm assumed for BH-AA-B5BJ008. Measure one from stock before ordering boards.
* **Holder plug polarity**: LCSC calls the plug a "reverse connector". Q2 protects the board if it is wired the
  other way, but check with a meter and mark the + side.
* Bulk caps C12–C15 on VMOT are 16 V parts: fine at 6.4 V.

## 3. Firmware changes

1. Remove the IP5306 I²C set-up.
2. Battery: V_pack = ADC_V × (470 + 150) / 150. Levels: alkaline full 6.4 V / NiMH full 5.6 V, warn 4.8 V,
   stop motors 4.6 V, everything off 4.4 V. Show the level per cell (V_pack / 4) on the LED matrix.
3. Motors: the 3 V N20 motors see up to 6.4 V. Cap PWM at about 50 % with 3 V motors, or fit 6 V N20 motors
   and cap at 100 %.
4. Keep the 25 % NeoPixel brightness cap.

## 4. Placement (proposal, waiting for approval)

![placement](placement_4aa.png)

* The holder lies flat on top in the middle of the board (x 101–163, y 51.5–109.5 mm), held by **two zip ties**
  through four 2.5 × 5 mm slots. It ends 0.8 mm before the micro:bit outline: the micro:bit sits on 10 mm
  standoffs and the holder is about 15 mm tall, so they must not overlap.
* About 45 parts that were under the holder area moved: the I²C mux to the front strip, the front motor drivers
  beside the holder, buttons/IMU/NeoPixel driver on the right strip, battery plug and switch on the left strip,
  and the 5 V buck, ADC, PWM, I/O expander, motor switch, 3V3 LDO and power path under the micro:bit (as the
  IP5306 was on the 1-cell board).
* All parts on top except F1 (SMD fuse, moved to the bottom on request), and the 20 NeoPixels under the wheels and
  the G1 QR code, which are on the bottom by design on the original board.
* DRC before routing: no clearance or courtyard errors.

## Routing (21 December 2026)

* Signals autorouted with Freerouting 1.9 (GND left to the pours), then a second rip-up pass. The last few
  connections and the GND links in dense spots were made with a small grid router
  (`kicad/scripts/4aa/routing/lroute.py`).
* GND: pours on both layers, about 340 stitching vias on a 3 mm grid plus short links for pads the pours could
  not reach. SMD pads connect solid to the pour, THT pads keep thermal reliefs (easier hand soldering).
* The exposed-copper art on the back (B.Mask openings) moved 15 mm right / 24 mm up so no track runs under it.
* Copper-to-edge clearance lowered from 0.5 to 0.4 mm: the zip-tie slots of the holder narrow the corridor on the
  right side. JLCPCB asks for 0.3 mm, so this is still inside their rules.
* Schematic: power section redrawn for 4xAA (F1, Q2, Q4/SW1/R10, TPS565208 buck), ERC 0 errors, board and
  schematic in parity.
* DRC (`drc_routed.rpt`): 0 errors, 0 unconnected. Remaining warnings: the alternate electrolytic footprints
  (C12/C15, C13/C14) share holes on purpose, SW1's two metal tabs are tied to GND on the board but have no pin in
  the symbol, silkscreen cosmetics inherited from the original board, and 5 tiny dead-end track stubs left by
  the rear-edge reroute (harmless, can be deleted in KiCad).

## Battery input (rule: always keep the switch, the Phoenix terminal and the JST)

All three sit on the top side at the rear edge, under the raised micro:bit, and face backwards (user choice,
22 Dec 2026: "all components on top"). The board ends at the micro:bit's rear edge (y 152.4), so the micro:bit and
the board are flush at the back. Seen from the top, left to right:
* J3 Phoenix MPT 2-pin screw terminal (2.54 mm, LCSC C5188442) at (103.5, 149.0), wire entry to the rear.
  The screws are partly under the micro:bit: tighten the wires before plugging the micro:bit in.
* SW1 slide switch SK12D07VG4 (main power cut-off) at (146.5, 150.9), lever sticking out about 2 mm at the rear.
* J1 JST-PH 2-pin side-entry socket (S2B-PH-K-S, LCSC C173752, the original board's part) at (157.0, 146.0),
  plug from the rear.

+ and - are printed on the top silkscreen next to each connector. Every part of the power input is now on the top
side. To make room: the fuse F1 moved to the top at (101.2, 139.5), C9 to (147.0, 140.0), C11 (470 uF) to
(96.0, 106.0), C22 to (161.7, 142.6), C16 to (138.75, 138.0) and C4 0.12 mm left. The battery feed (BAT_RAW) runs
on the bottom layer along the rear edge, from J3 to the switch, so the I/O expander lines can still leave upwards.

J3 and J1 are in parallel on BAT_RAW / GND, both go through the fuse F1, so the AA pack can be screwed or plugged.

Before ordering: measure the holder (62 x 58 x 15 mm assumed) and check the plug polarity with a meter.

Scripts: `kicad/scripts/4aa/` (`place.py` applies `layout.json` to the 1-cell board, `fit.py` places reference
designators and draws the group frames; run with KiCad 9's Python).

## Silkscreen groups (22 Dec 2026)

Every function has its own outline and label on the top silkscreen (0.15 mm line, label 1.0 mm where it fits,
smaller only in the crowded rear strip). The battery input is split into three outlines because the parts sit at
both ends of the rear edge: SCREW IN (J3, F1), MAIN SWITCH (SW1) and JST IN (J1). The bumper filter caps
C21 and C22 have small BUMP RL / BUMP RR outlines, the motor connectors J14 and J16 sit in their MOTOR RR / RL
outlines, and C16 is inside I/O EXPANDER. Parts inside groups were nudged onto common rows and columns (PWM
pull-downs on a 2.0 mm pitch, motor capacitors, U12, SW3); the neopixel column, C7 and C42/C43 stay put because a
nudge would hit neighbouring tracks. 3V3 LDO is U4, C7 and
C9; the 470 uF bulk capacitor C11 has its own VSYS BULK outline. Group lists: `kicad/scripts/4aa/layout.json`.
Before each check the schematic is annotated (no missing or duplicate references, existing ones kept) and the PCB
fields are synced from the schematic netlist (`routing/sync.py`), then ERC, DRC and parity are run.

## Connector labels (22 Dec 2026)

Every connector and bumper switch is labelled on both sides, by `kicad/scripts/4aa/routing/conlbl.py`:
pin names 0.8 mm high, written across the pin row just outside the part outline (0.6 mm along the row where a
3-character name has no room across it), and the connector name 1.0 mm high along the row on the other side.
The bottom copy is mirrored so it reads from below. The servo names that were shifted by one (J18/J19) are fixed.
