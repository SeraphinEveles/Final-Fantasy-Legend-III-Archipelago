"""Builds the patched ROM from the player's own English ROM. Nothing here copies game data."""
import json
import os

import Utils
from settings import get_settings
from worlds.Files import APPatchExtension, APProcedurePatch

from . import color, logic, scaling
from .items import AP_ITEM, GAME, GOLD, GOLD_SHOWN

MD5 = "db156bc96b528996ce1bf771195171af"
CONTENTS = 0xF629                  # item per check number
SHOPS = 0x7804                     # pointers to the four shop types
SHOP_SIZE = 6
ITEM_NAMES = 0x3AEBB               # 8 letters each, from item 48
HOME_CODE = 0x3F60                 # bank 0, after the scaling routine
SCRIPTS = 0x7F60                   # bank 10, after the scaling tables
FAREWELL = SCRIPTS + 0x10
SLOT_DATA = 0x3BF65                # end of bank 14: marker, then the slot name
MARKER = b"FFL3AP01"
BAG_SLOTS = 32
READY_FLAG = 0x42                  # set as a new game begins


def bank(b, a):
    return a if a < 0x4000 else b * 0x4000 + a - 0x4000


def word(v):
    return bytes([v & 0xFF, v >> 8])


class Patch:
    def __init__(self, clean):
        self.clean, self.rom = clean, bytearray(clean)

    def write(self, at, expect, new):
        """Replace bytes, refusing if the ROM is not what we think it is."""
        old = bytes(self.clean[at:at + len(expect)])
        assert old == expect, "unexpected bytes at %X: %s" % (at, old.hex())
        self.rom[at:at + len(new)] = new

    def free(self, at, new):
        assert not any(self.rom[at:at + len(new)]), "space at %X is in use" % at
        self.rom[at:at + len(new)] = new


def script_ref(a):
    """A pointer to a bank 10 script, as the script engine stores it."""
    return bytes([a & 0xFF, ((a >> 8) & 0x3F) | 0x80])


def apply_base(p):
    h = bytes.fromhex
    code, at = bytearray(), HOME_CODE

    # --- Remote: straight back to the cockpit in the Present -------------
    home = at
    clear = [0x05, 0x8D, 0xCF, 0x82, 0x09]
    for f in clear:
        code += bytes([0x3E, f]) + h("cda63c")
    code += h("3e0ecda03c")                      # era = Present
    code += h("3e0fcda63c")
    code += h("3e56cdb23c") + h("3005") + h("3e0fcda03c")   # ... after Dogra
    code += h("afeac8c7") + h("c9")              # forget the way back out
    # --- item flags, any check -------------------------------------------
    items = at + len(code)
    listing = items + 14
    code += h("fa94ce4f") + b"\x21" + word(listing) + h("2ab7c8b92a20f9")
    assert len(code) == listing - at
    listing += 3
    code[-9:-7] = word(listing)
    code += h("c3a03c") + b"\0"               # empty list: the client sets item flags
    p.free(at, code)
    assert at + len(code) <= 0x4000

    # every check goes through the flag step, not only numbers 97 and up
    p.write(0x0A13, h("fe613802df78"), h("fe610000df78"))
    p.write(0x1A22, h("fe61d8df78"), h("fe6100df78"))
    gift_flags = bytearray(p.clean[0x3FC7E + 32:0x3FC7E + 50])     # 129-146
    gift_flags[131 - 129] = gift_flags[135 - 129] = 0              # starting items
    gift_flags[137 - 129] = 0xF3                                   # was shared with the Tablet quest
    # numbers 129+ also set their own "handed over" flag; then the item flags
    step = h("fe81380a") + h("d681") + b"\x21" + word(0x7C74 + 17) + h("c77ecda03c")
    step += b"\xc3" + word(items)
    assert len(step) == 17
    p.write(0x3FC74, h("217e7cd661c77ec3a03c"), step + gift_flags)

    # doors and quests that now read the moved flags
    p.write(0x2B9A5, h("3a6e60"), h("3a6ef0"))        # South Tower door
    p.write(0x2BC24, h("3abab2"), h("3abaf1"))        # Underworld whirlgate
    p.write(0x2A0CA, h("3adad9"), h("3adaf2"))        # Masa's second sword

    # --- Remote use: on foot, anywhere -----------------------------------
    p.write(0x3FD42, p.clean[0x3FD42:0x3FD42 + 17],
            h("fae3c6b7c2797d") + b"\xcd" + word(home) + h("af21") + word(SCRIPTS + 0x20) + h("c37c7d"))
    # Radio is no longer needed, and using it would strand the story
    p.write(0x3FCBE, h("b7c2797d"), h("b7c3797d"))
    # Rocket works by itself and is kept
    p.write(0x3FD0E, h("3cea91ce"), h("00ea91ce"))
    p.write(0x2A984, h("3ee813"), h("050505"))

    # --- Pureland: the warp keeps X-Plane and Hover, Talon stays usable ---
    p.write(0x6489, h("df9a3e39cda63c"), h("00003e82cda03c"))
    p.write(0x2ADF6, h("361a37123709"), h("361a05053709"))
    # Stepping out of the X-Plane, Dion says goodbye and the guest leaves, on every trip and whoever it is.
    # Only play that while Dion is there (flag 1A: he is not), so that Borgin stays. The nine bytes that
    # make room for the question move to FAREWELL.
    goodbye = bank(10, 0x6D98)
    p.write(goodbye, h("3253141f124ec5d8e7"), b"\x39\x1a" + script_ref(SCRIPTS + 0x08) + script_ref(FAREWELL) + h("370900"))
    # The "Wow!" effect waits for screen line 48 exactly. With two or more crew members in the cockpit,
    # drawing them takes longer than that, and it waited forever. Line 48 or later is fine too.
    p.write(bank(15, 0x7F7F), h("f044fe3020fa"), h("f044fe3038fa"))

    # --- the Talon survives the sandstorm with Jorgandr -------------------
    # The game hides the wreck on another map. Park the Talon next to the party instead.
    # The ending uses the same spot, but never shows this desert.
    p.write(bank(1, 0x6AB8), h("2b3500"), h("1b0301"))
    wreck = bank(10, 0x6CEB)
    p.write(wreck + 6, h("48e3dcd8d6d8e6"), encode_name("beat up"))                 # was "in pieces"
    p.write(wreck + 19, h("cd0eea01e7791ad9e7"), encode_name("Fix it up"))          # was "Take what's left"
    # Buzi used to leave here. Without him nobody can remove Dahak from the Water Ruins.
    leaves = h("6182d5506f4f2afc79e3df74d8fe0b32243b643244369536263720")
    p.write(wreck + 41, leaves, h("fe0b").ljust(len(leaves), b"\x05"))

    # --- the ship from Darius to Knaya ---------------------------------------
    # It runs once Faye is rescued, until the scene with Dion after the Pass is handed over. A party without
    # Hover or Soar could not get back to Knaya then. That scene now leaves the ship alone.
    p.write(0x2B6B6, h("361b37133614371c"), h("361b361b3614371c"))

    # --- people who could skip their gift ----------------------------------
    p.write(0x28450, h("3a6560"), h("3a0260"))        # Cronos: Ashura no longer matters
    cronos = 0x4004 + 2 * 0x1B
    p.write(bank(10, cronos), word(0x4450), word(SCRIPTS + 0x30))

    scripts = bytearray(0x40)
    start = bytes([0x36, READY_FLAG, 0])         # the client hands out the starting items
    go_home = h("14132b0d12") + b"\0"
    first_gift = b"\x39\x3b" + script_ref(0x4450) + word(26549) + b"\0"
    scripts[0:len(start)] = start
    farewell = h("3253141f124ec5d8e7") + b"\x3e" + script_ref(0x6D98 + 9) + b"\0"
    scripts[0x10:0x10 + len(farewell)] = farewell
    scripts[0x20:0x20 + len(go_home)] = go_home
    scripts[0x30:0x30 + len(first_gift)] = first_gift
    p.free(bank(10, SCRIPTS), scripts)
    p.write(0x265A9 - 1, p.clean[0x265A8:0x265AC], p.clean[0x265A8:0x265A9] + b"\x3e" + script_ref(SCRIPTS))

    # --- a new game also resets the chests and the client's counters --------
    p.free(bank(1, 0x7FF3), h("0620df03af062012130520fbc9"))
    p.write(bank(1, 0x7D5B), h("0620df03"), h("cdf37f00"))

    # --- checks only show their item; the client delivers everything ------
    p.write(0x2C000 + 0x2D67, h("df0fd17e"), h("d13e0100"))


def apply_levels(p, levels):
    maps = {m: lv for r, lv in levels.items() for m in logic.REGIONS[r][1]}
    scaling.install(p.rom, p.clean, maps)
    for name in scaling.BOSSES:
        region = next(r for e, (r, _) in logic.EVENTS.items() if e.split()[0] == name)
        scaling.set_boss(p.rom, p.clean, name, min(30, levels[region] + 1))
    return maps


def shop_at(clean, shop):
    kind, n = (shop - 1) >> 4, (shop - 1) & 15
    t = clean[SHOPS + 2 * kind] | clean[SHOPS + 2 * kind + 1] << 8
    return t + SHOP_SIZE * n


def apply_shops(p, maps):
    """Each shop sells what the unmodified game sells at that level."""
    vanilla_level = {m: lv for lv, ms in logic.REGIONS.values() for m in ms}
    where = {}
    for m in vanilla_level:
        o = 0x18000 + (p.clean[0x1AC58 + 2 * m] | p.clean[0x1AC59 + 2 * m] << 8) - 0x4000 + 6
        while p.clean[o] != 0xFF:
            shop = p.clean[o + 1]
            if p.clean[o + 4] >> 6 == 2 and 1 <= shop <= 0x40:
                where.setdefault(shop, []).append(m)
            o += 6
    old = {s: min(vanilla_level[m] for m in ms) for s, ms in where.items()}
    for s, ms in where.items():
        want = min(maps[m] for m in ms)
        same = [t for t in where if (t - 1) >> 4 == (s - 1) >> 4]
        source = min(same, key=lambda t: (abs(old[t] - want), t != s, t))
        a, b = shop_at(p.clean, s), shop_at(p.clean, source)
        p.rom[a:a + SHOP_SIZE] = p.clean[b:b + SHOP_SIZE]


def fix_checksums(rom):
    x = 0
    for b in rom[0x134:0x14D]:
        x = (x - b - 1) & 0xFF
    rom[0x14D] = x
    total = (sum(rom) - rom[0x14E] - rom[0x14F]) & 0xFFFF
    rom[0x14E], rom[0x14F] = total >> 8, total & 0xFF


def apply_experience(p, shift):
    """Halve what the next level costs, once per step."""
    if not shift:
        return
    code = bytes.fromhex("cd992406") + bytes([shift])
    code += bytes.fromhex("2148cd b7 cb1e 2b cb1e 2b cb1e 05 20f1 c9")
    at = 0x7FD0
    p.free(bank(15, at), code)
    p.write(0x3FA01, bytes.fromhex("cd9924"), b"\xcd" + word(at))


def bag_list(prefix, line, codes):
    """One of the game's item lists, as text: a line per bag slot. Code 11 switches the scroll arrows."""
    out = bytearray()
    for slot in range(BAG_SLOTS):
        out += b"\x4c" + prefix.get(slot, b"") + codes.get(slot, b"")
        out += b"".join(bytes([slot]) if part is None else part for part in line) + b"\x06"
    out[-1] = 0
    return bytes(out)


BIG_NUMBERS = 0x3FC0               # bank 0, after the Remote routine


def show_big_stats(p):
    """Stats go up to 255, but the menus print 99 for anything higher. Print the real number.
    There are only two columns for it, so the third digit takes the column before them:
    a space after Attack and Magic, the last letter of Defence and Agility."""
    h = bytes.fromhex
    p.write(0x3101, h("210631"), b"\xc3" + word(BIG_NUMBERS))
    p.free(BIG_NUMBERS, h("fa3acd" "b7" "2006" "210631" "c30f31"       # not in a menu window: 99 as before
                          "1b" "04" "2b" "0e03" "c30f31"))             # one column back, three digits


def enlarge_bag(p):
    """32 slots instead of 24. The game reserves and clears the memory for 32, and draws and saves them,
    but its lists and searches stop at 24."""
    h = bytes.fromhex
    for at in (0x66C1, 0x703D, 0x704C, 0x7075):          # clean up, add to a stack, find a free slot, remove
        p.write(bank(11, at), b"\x06\x18", bytes([6, BAG_SLOTS]))
    p.write(bank(1, 0x730C), b"\xfe\x17", bytes([0xFE, BAG_SLOTS - 1]))         # last line when selling

    # The lists are texts in bank 9, and longer ones need more room.
    top, up, down, end = b"\x11\x01", b"\x11\x00", b"\x11\x02", b"\x11\x03"      # scroll arrows
    last = BAG_SLOTS - 1
    line = (b"\x09\x03\x1e", None, b"\xff\x2f", None)     # three spaces, name, space, number
    # The item menu shows eight lines and draws the trash can every eight.
    menu = bag_list({slot: b"\x43\x90\x50\x0a" for slot in range(0, BAG_SLOTS, 8)}, line,
                    {0: top, 8: up, last - 8: down, last: end})
    # Equipping, battles and selling show four.
    other = bag_list({}, line, {0: top, 4: up, last - 4: down, last: end})
    MENU, SHORT, SHORT_END, OTHER, NEW_OTHER = 0x6D00, 0x6E04, 0x6E46, 0x7033, 0x7E99   # 7E98 ends another text
    assert MENU + len(menu) <= SHORT_END and NEW_OTHER + len(other) <= 0x8000
    p.free(bank(9, NEW_OTHER), other)
    # three short texts after the item menu's list move to where the other list was
    p.rom[bank(9, OTHER):bank(9, OTHER) + SHORT_END - SHORT] = p.clean[bank(9, SHORT):bank(9, SHORT_END)]
    p.rom[bank(9, MENU):bank(9, MENU) + len(menu)] = menu
    for at, old in ((0x45BD, 0x6E04), (0x4551, 0x6E09), (0x455B, 0x6E09), (0x4562, 0x6E2F)):
        p.write(bank(9, at), word(old), word(old - SHORT + OTHER))
    # the save screen knows the text of its first file by the last byte of the address
    p.write(bank(9, 0x50AD), h("fe2f"), bytes([0xFE, (0x6E2F - SHORT + OTHER) & 0xFF]))

    for b, at in ((9, 0x4645), (11, 0x5FC2), (11, 0x6300)):
        p.write(bank(b, at), word(OTHER), word(NEW_OTHER))
    low, high = word(NEW_OTHER)                                             # and twice as two single bytes
    p.write(bank(9, 0x4615), h("3e33223670"), bytes([0x3E, low, 0x22, 0x36, high]))
    p.write(bank(1, 0x732D), h("3633233670"), bytes([0x36, low, 0x23, 0x36, high]))


def remove_meat_and_parts(p):
    """Seven of ten drops are meat or parts, the rest equipment. The first kind now ends the search for a drop.

    The battle script jumps to 598F for meat or parts. It jumps to a "return" at 5962 instead."""
    p.write(bank(12, 0x5962), bytes.fromhex("06a164cd461f028f59"), bytes.fromhex("06a164cd461f026259"))


def encode_name(text):
    """The game's own letters."""
    out = bytearray()
    for ch in text:
        out.append(0xB0 + int(ch) if ch.isdigit() else 0xBA + ord(ch) - 65 if "A" <= ch <= "Z" else 0xD4 + ord(ch) - 97 if "a" <= ch <= "z" else 0xFF)
    return bytes(out)


def build(clean, data):
    """data: contents {check: item id}, levels {region: 1-30} or None, shops, experience, name,
    meat_and_parts and color (older patch files do not have them)"""
    p = Patch(clean)
    apply_base(p)
    if data["levels"]:
        maps = apply_levels(p, data["levels"])
        if data["shops"]:
            apply_shops(p, maps)
    enlarge_bag(p)
    show_big_stats(p)
    apply_experience(p, data["experience"])
    if not data.get("meat_and_parts", True):
        remove_meat_and_parts(p)
    for c, i in data["contents"].items():
        p.rom[CONTENTS + int(c)] = i
    names = {AP_ITEM: "AP Item"}
    names.update((GOLD_SHOWN[code], f"{amount} G") for code, amount in GOLD.items())
    for item, name in names.items():
        p.write(ITEM_NAMES + 8 * (item - 48), b"\xff" * 8, encode_name(name.ljust(8)))
    name = data["name"].encode("utf-8")
    p.free(SLOT_DATA, MARKER + bytes([len(name)]) + name)
    if data.get("color", False):
        p.rom = color.apply(p.rom)
    fix_checksums(p.rom)
    return bytes(p.rom)


class FFL3PatchExtension(APPatchExtension):
    game = GAME

    @staticmethod
    def build_rom(caller, rom, data_file):
        return build(rom, json.loads(caller.get_file(data_file)))


class FFL3ProcedurePatch(APProcedurePatch):
    game = GAME
    hash = MD5
    patch_file_ending = ".apffl3"
    procedure = [("build_rom", ["seed.json"])]

    @property
    def result_file_ending(self) -> str:
        """BizHawk only starts a Game Boy Color when the file is called .gbc."""
        return ".gbc" if json.loads(self.get_file("seed.json")).get("color", False) else ".gb"

    @classmethod
    def get_source_data(cls) -> bytes:
        path = get_settings()["final_fantasy_legend_iii_options"]["rom_file"]
        if not os.path.exists(path):
            path = Utils.user_path(path)
        with open(path, "rb") as f:
            return f.read()
