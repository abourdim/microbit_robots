# microbit_robots

Six robot boards for the BBC micro:bit V2, made at [workshop-diy.org](https://workshop-diy.org). The name of a board gives its driven wheels and its battery.

Website: https://abourdim.github.io/microbit_robots/

| Board | Wheels | Power | Size (mm) | KiCad project |
|---|---|---|---|---|
| [4wd_1s](4wd_1s) | 4 driven | one 18650, charged over USB-C | 134.9 x 148.6 | [4wd_microbit_robot](4wd_1s/kicad/4wd_microbit_robot.kicad_pro) |
| [4wd_2s](4wd_2s) | 4 driven | two 18650 in series, charged off the board | 134.9 x 150.1 | [4wd_microbit_robot](4wd_2s/kicad/4wd_microbit_robot.kicad_pro) |
| [4wd_4aa](4wd_4aa) | 4 driven | four AA, alkaline or NiMH | 134.9 x 157.8 | [4wd_microbit_robot_4aa](4wd_4aa/kicad/4wd_microbit_robot_4aa.kicad_pro) |
| [2wd_1s](2wd_1s) | 2 driven, ball caster | one 18650, charged over USB-C | 134.9 x 137.8 | [2wd_microbit_robot_1s](2wd_1s/kicad/2wd_microbit_robot_1s.kicad_pro) |
| [2wd_2s](2wd_2s) | 2 driven, ball caster | two 18650 in series, charged off the board | 134.9 x 146.4 | [2wd_microbit_robot_2s](2wd_2s/kicad/2wd_microbit_robot_2s.kicad_pro) |
| [2wd_4aa](2wd_4aa) | 2 driven, ball caster | four AA, alkaline or NiMH | 134.9 x 143.8 | [2wd_microbit_robot_4aa](2wd_4aa/kicad/2wd_microbit_robot_4aa.kicad_pro) |

None of the boards has been fabricated yet. On 22 December 2026, after the QR code change, each project was checked from its folder here with KiCad 9.0.6: ERC 0 errors, DRC 0 errors, 0 unconnected, board matches schematic.

- Order files for the 4WD 1S: [4wd_1s/kicad/outputs/order-files](4wd_1s/kicad/outputs/order-files)
- Workshop guide for the 4WD 1S (12 missions, in French, English and Arabic): [open the guide](https://abourdim.github.io/microbit_robots/4wd_1s/docs/assembly/atelier.html)

The guides in `4wd_2s/docs/assembly` and `4wd_4aa/docs/assembly` are older copies of the 4WD 1S guide. They do not describe those boards' own power section, so the website does not link to them.

## Folder names are web addresses

The QR codes printed on the boards open `https://abourdim.github.io/microbit_robots/<folder>/`, for example `.../4wd_1s/`. **Do not rename the six folders or this repository**: a printed code cannot be changed. What the page shows can be changed at any time, in `site/site.js`.

The QR codes on the workshop posters open `https://abourdim.github.io/microbit_robots/missions/`, which leads to the workshop guide. Keep that folder too. If the guide moves, change the address in `missions/index.html`.

GitHub Pages serves the `main` branch from the root folder.

## History

Each folder was added with `git subtree` from its own repository, with all its commits. Commit numbers quoted in the board READMEs still work here.

| Folder | Came from | At commit |
|---|---|---|
| 4wd_1s | [4wd_microbit_robot_1s](https://github.com/abourdim/4wd_microbit_robot_1s) | f70e762 |
| 4wd_2s | [4wd_microbit_robot_2s](https://github.com/abourdim/4wd_microbit_robot_2s) | 673b72e |
| 4wd_4aa | [4wd_microbit_robot_4aa](https://github.com/abourdim/4wd_microbit_robot_4aa) | 5a7dfe4 |
| 2wd_1s | [2wd_microbit_robot_1s](https://github.com/abourdim/2wd_microbit_robot_1s) | c4610a9 |
| 2wd_2s | [2wd_microbit_robot_2s](https://github.com/abourdim/2wd_microbit_robot_2s) | 21fcb84 |
| 2wd_4aa | [2wd_microbit_robot_4aa](https://github.com/abourdim/2wd_microbit_robot_4aa) | fa0b0f8 |

To bring in a later commit from one of them: `git subtree pull --prefix=4wd_1s https://github.com/abourdim/4wd_microbit_robot_1s main`
