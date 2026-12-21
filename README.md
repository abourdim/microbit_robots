# 4wd_microbit_robot_4aa

4WD micro:bit robot board, **4 × AA battery variant** of
[4wd_microbit_robot](https://github.com/abourdim/4wd_microbit_robot).

* Power: 4 × AA (alkaline or NiMH, 4.4–6.4 V) in a holder lying on top of the board, held by two zip ties.
  Fuse, reverse-polarity P-FET, slide switch, TPS565208 5 V buck, AP2112K 3.3 V. No charger on the board.
* Battery level on the ADS7830 (CH6).
* All parts on top, grouped by function, hand-solderable, LCSC parts from the workshop stock where possible.

Status (21 Dec 2026): **routed, DRC clean (0 errors, 0 unconnected), schematic updated (ERC 0 errors).**
Not yet fabricated. See the routing section of the design note for what to check before ordering.

Design note: [docs/design/4aa/4aa_power.md](docs/design/4aa/4aa_power.md)

![placement](docs/design/4aa/placement_4aa.png)

Powered by [workshop-diy.org](https://workshop-diy.org)
