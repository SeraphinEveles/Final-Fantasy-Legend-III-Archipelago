# Final Fantasy Legend III

## Where is the options page?

The [player options page for this game](../player-options) has everything you need to make a yaml file.

## What does randomization do to this game?

The game is an open world from the first minute. You begin in the Talon with Float, the Remote and,
unless you turn it off, one way out of the Present. Every other era, area and dungeon opens when you receive its unit, key or spell. Story scenes that used to
lock you in or out are changed so you can go anywhere in any order.

The Remote takes you straight back to the Talon from anywhere on foot.

## What is the goal?

Beat Sol and Xagor. Logic only expects that of you once you have all four Mystic Swords (Xcalibr, Durend, Masmune
and Emperor), Soar, and at least 18 other areas to train in.

## What are the checks?

- 128 chests
- 14 items that people hand over
- 11 bosses, if Boss Checks is on

## How hard are the areas?

Every area keeps its own enemies. Their level follows the order in which areas come into logic in your seed, so an
early area is easy wherever it is in the original game. The same goes for bosses and shops. Sol and Xagor always keep
their full strength.

Type `/areas` in the client to see which areas are open to you, easiest first, with their enemy level and the checks
left. The spoiler log has the full list.

## What does another player's item look like?

A chest or person gives you an "AP Item". The client tells you what it was.

## How do items arrive?

The client puts them in your bag while you are walking around, not during battles, menus, shops or text boxes. Talon
units are installed directly. If your bag is full, ordinary items wait until there is room. Keys are always counted,
even with a full bag.

## Client commands

- `/areas` lists your open areas with enemy levels
- `/restore` gives back key items you sold or threw away

## Can I play in color?

Yes, turn on Color Graphics in your options. It is set when the seed is made, so a run in progress cannot switch.

The Color Graphics option uses **Final Fantasy Legend III DX** by **Adam Rippon (theadamrippon)**, a color hack of the game:
[source](https://github.com/gameboycolorizations/ffl3-color), [romhacking.net](https://www.romhacking.net/hacks/9130/).
It is open source under the BSD 3-Clause license, Copyright (c) 2025 gameboycolorizations. The license is included as
`LICENSE-ffl3-color.txt`. Its author is not involved in this project, so please report problems here and not to him.
One thing is changed from the original hack: six bosses that stay gray in it (Jorgandr, Fenrir, Guha, Dahak, Agron and
Ballor) show the colors its author chose for them.
