# 4wd_microbit_robot_4aa

4WD micro:bit robot board, **4 × AA battery variant** of
[4wd_microbit_robot](https://github.com/abourdim/4wd_microbit_robot).

* Power: 4 × AA (alkaline or NiMH, 4.4–6.4 V) in a holder lying on top of the board, held by two zip ties.
  Fuse, reverse-polarity P-FET, slide switch, TPS565208 5 V buck, AP2112K 3.3 V. No charger on the board.
* Battery level on the ADS7830 (CH6).
* All parts on top, grouped by function, hand-solderable, LCSC parts from the workshop stock where possible.

Status: **placement proposal, not routed yet.** The schematic is still the one of the 1-cell board and is updated
after the placement is approved.

Design note: [docs/design/4aa/4aa_power.md](docs/design/4aa/4aa_power.md)

![placement](docs/design/4aa/placement_4aa.png)

Powered by [workshop-diy.org](https://workshop-diy.org)
