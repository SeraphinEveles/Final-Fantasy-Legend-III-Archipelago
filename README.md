# Final Fantasy Legend III - Archipelago world

An [Archipelago](https://archipelago.gg) multiworld implementation for **Final Fantasy Legend III** (Game Boy, English
version), played in BizHawk.

**Version 1.1.0.** If something goes wrong, please report it as an issue. Generation is tested on Archipelago
0.6.8 and 0.6.9, and a seed has been played from start to finish in BizHawk. The late game is the part most likely to need
balancing.

## What is randomized

The game is an open world from the first minute. You begin in the Talon with Float and the Remote, which always takes you
back to the Talon. Every other era, area and dungeon opens when you receive its unit, key or spell.

- **Checks:** 128 chests, 14 items that people hand over, and 11 bosses (optional).
- **Items:** Talon units, keys, magic, the Mystic Swords, and the weapons, armor and medicine found in the original game.
- **Goal:** beat Sol and Xagor. Logic only expects that once you have all four Mystic Swords (Xcalibr, Durend, Masmune and
  Emperor), the X-Plane and Soar, and can beat Agron.

## Difficulty

Every area keeps its own enemies. Their level follows the order in which areas come into logic in your seed, so an early
area is meant to be survivable wherever it is in the original game. Bosses and shops follow the same levels. Sol and
Xagor keep their full strength.

## Options

| Option | What it does |
| --- | --- |
| Starting Area | Start with Past, Future, Dive or X-Plane, or with none. With none, one of them is placed in an early check. |
| Enemy Scaling | Sets area and boss levels as described above. |
| Shop Scaling | Shops sell what fits their area's new level. |
| Experience | Normal, double (default) or quadruple. |
| Meat and Parts | Off means enemies never leave meat or parts. |
| Boss Checks | Bosses also send an item. |
| Color Graphics | Play in full color with Final Fantasy Legend III DX by Adam Rippon (see Credits). Off by default. |

An example is in `examples/Final Fantasy Legend III.yaml`, and the player guides are in `ffl3/docs/`.

## Requirements

- Archipelago 0.6.7 or newer
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.7 or newer
- Your own English Final Fantasy Legend III ROM (MD5 `db156bc96b528996ce1bf771195171af`)

The apworld contains no game files.

## Install

1. Download `ffl3.apworld` from the [releases page](https://github.com/SeraphinEveles/Final-Fantasy-Legend-III-Archipelago/releases)
   and put it in the `custom_worlds` folder of your Archipelago install, or double-click it to install it.
2. Copy the example YAML to your `Players` folder and edit it.
3. Restart the Launcher and generate a game as usual.

## Play

1. Open your `.apffl3` file with the Archipelago Launcher. The first time, it asks for your ROM and for EmuHawk. It then
   makes the patched ROM and starts the client and BizHawk.
2. Connect the client to the server.
3. Start a new game. Your starting items arrive as soon as you can walk around.

Client commands:

- `/areas` lists the areas open to you, easiest first, with their enemy level and the checks left.
- `/restore` gives back key items you sold or threw away.

Items arrive while you are walking around, not during battles, menus, shops or text boxes. If your bag is full, ordinary
items wait until there is room.

## Tracker

There is a map tracker for [PopTracker](https://poptracker.github.io) with the in-game maps, automatic tracking and your
seed's enemy levels.

1. Download `ffl3-poptracker.zip` from the newest tracker release on the
   [releases page](https://github.com/SeraphinEveles/Final-Fantasy-Legend-III-Archipelago/releases) and put it in
   PopTracker's `packs` folder.
2. Load the pack, click "AP" at the top and connect with your slot name.

From version 0.1.1 on, PopTracker offers new versions of the pack when you load it.

## Build the .apworld

The `.apworld` is a zip of the `ffl3` folder with the folder itself at the top level of the zip. You can also use the
Archipelago Launcher's "Build APWorlds" tool with this folder in `worlds/`.

## Changelog

See the `changelog/` folder.

## Credits

The Color Graphics option uses **Final Fantasy Legend III DX** by **Adam Rippon (theadamrippon)**, a color hack of the game:
[source](https://github.com/gameboycolorizations/ffl3-color), [romhacking.net](https://www.romhacking.net/hacks/9130/).
It is open source under the BSD 3-Clause license, Copyright (c) 2025 gameboycolorizations. The license is included as
`ffl3/LICENSE-ffl3-color.txt`. Its author is not involved in this project, so please report problems here and not to him.
One thing is changed from the original hack: six bosses that stay gray in it (Jorgandr, Fenrir, Guha, Dahak, Agron and
Ballor) show the colors its author chose for them.
The boss pictures and the color maps in the tracker use its colors too.

## License

The code and documentation in this repository are released under the [MIT License](LICENSE), except the color hack's data in
`ffl3/color.bin`, which keeps its own license in [`ffl3/LICENSE-ffl3-color.txt`](ffl3/LICENSE-ffl3-color.txt). The license does
not cover the game or anything from it, such as the maps and pictures in the tracker pack: Final Fantasy Legend III belongs to
Square Enix.

## AI disclosure

This project was made with the help of AI. The Claude AI assistant by Anthropic helped write the world, the client, the
game patch and the documentation. The work was directed by the project owner.

## Notes

This is a fan project. It is not made by, affiliated with or endorsed by Square Enix or the Archipelago project. Final
Fantasy Legend III belongs to Square Enix. The apworld includes nothing from the game itself; its
color data comes from the color hack credited above. The optional tracker pack shows
maps and icons from the game, which belong to Square Enix.
