# Final Fantasy Legend III Setup Guide

## What you need

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.7 or newer
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.7 or newer
- Your own English Final Fantasy Legend III ROM (MD5 `db156bc96b528996ce1bf771195171af`)
- `ffl3.apworld`

## Install

1. Double-click `ffl3.apworld`, or use "Install APWorld" in the Archipelago Launcher. Restart the Launcher.
2. Use "Generate Template Options" in the Launcher and edit the Final Fantasy Legend III file.

## Play

1. Open your `.apffl3` file with the Archipelago Launcher. The first time, it asks for your ROM and for EmuHawk.
   It then makes the patched ROM and starts the client and BizHawk.
2. If BizHawk does not start by itself, open the patched ROM in it. Then choose Tools > Lua Console and open
   `data/lua/connector_bizhawk_generic.lua` from your Archipelago folder.
3. Enter the server address in the client and connect. Your slot name is read from the ROM.
4. Start a new game. Float, the Remote and your starting unit, if you chose one, arrive as soon as you can walk around. Use Float from
   the bag to teach it to somebody.

Save inside the game as usual. Loading an older save is safe: the client gives you back what that save is missing.
