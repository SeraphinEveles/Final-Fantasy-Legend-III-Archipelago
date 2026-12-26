"""Optional color graphics: "Final Fantasy Legend III DX" by Adam Rippon (theadamrippon), BSD 3-Clause.

Source: https://github.com/gameboycolorizations/ffl3-color
color.bin holds what that hack, built from its source, changes in the English ROM. License: LICENSE-ffl3-color.txt.

The hack and the randomizer hook into different places, but put their new code in the same unused corners of the
ROM. The hack doubles the ROM, so with color on the randomizer's code moves to one of the new banks, and only
short entrances to it stay in bank 0.
"""
import pkgutil
import zlib

HOME_BANK = 0x11                   # the hack uses 10 and 16
SHIFT = 0x1000                     # bank 0 code at 3E6B moves to 11:4E6B
TABLE = (0x2BD9C, 0x2BF60)         # level table; stays at the same address in the new bank
# what the randomizer added: (start, end)
SCALING, HOME, BIG = (0x3E6B, 0x3F57), (0x3F60, 0x3FA5 + 0x0B), (0x3FC0, 0x3FD4)
NEW_GAME, SHIFT_BITS = (0x7FF3, 0x8000), (0x3FFD0, 0x3FFE5)
SHIFT_BITS_TO, BIG_TO = 0x5000, 0x5020


# The game draws its two biggest enemy sizes (six bosses) with routines of their own, which the hack does not
# hook. It has colors for these bosses, but they stay gray. Sending the routines through the hack's own
# enemy routine at b:7FEB shows them.
DRAW_TILE, DRAW_COLOR_TILE = b"\x22\x3c\x0d", b"\xcd\xeb\x7f"
BIG_ROWS = (0x2C267, 0x2C28F, 0x2C2A7)
BIG_TOP_ROW = (0x2C254, bytes.fromhex("36ff23" + "223c" * 6 + "36ff23"),
               bytes.fromhex("36ff23" "0e06" "cdeb7f" "20fb" "36ff23" "0e08" "000000"))


def word(v):
    return bytes([v & 0xFF, v >> 8])


def changes():
    data = zlib.decompress(pkgutil.get_data(__name__, "color.bin"))
    at = 0
    while at < len(data):
        start, size = int.from_bytes(data[at:at + 3], "little"), int.from_bytes(data[at + 3:at + 5], "little")
        yield start, data[at + 5:at + 5 + size]
        at += 5 + size


def apply(rom):
    """rom: the finished randomizer ROM as a bytearray, without checksums. Returns the color version."""
    new = rom + bytes(0x80000 - len(rom))
    scaled = any(rom[SCALING[0]:SCALING[1]])
    home = HOME_BANK * 0x4000 - 0x4000

    def move(block, to):
        new[home + to:home + to + block[1] - block[0]] = rom[block[0]:block[1]]
        new[block[0]:block[1]] = bytes(block[1] - block[0])

    def patch(at, old, value):
        assert new[at:at + len(old)] == old, "unexpected bytes at %X: %s" % (at, new[at:at + len(old)].hex())
        new[at:at + len(value)] = value

    def moved(at, opcode):         # an address inside the moved code
        target = new[home + at + SHIFT + 1] | new[home + at + SHIFT + 2] << 8
        assert new[home + at + SHIFT] == opcode and SCALING[0] <= target < BIG[0]
        new[home + at + SHIFT + 1:home + at + SHIFT + 3] = word(target + SHIFT)

    def enter(target, after=b"\xc9", before=b""):
        return before + bytes([0x3E, HOME_BANK, 0xE7]) + b"\xcd" + word(target) + b"\xef" + after

    move(HOME, HOME[0] + SHIFT)
    moved(0x3F98, 0x21)
    move(SHIFT_BITS, SHIFT_BITS_TO)
    new_game = bytes(rom[NEW_GAME[0]:NEW_GAME[1]])
    new[NEW_GAME[0]:NEW_GAME[1]] = bytes(len(new_game))
    new[BIG[0]:BIG[1]] = bytes(BIG[1] - BIG[0])
    big = bytes.fromhex("fa3acd" "b7" "2004" "210631" "c9" "1b" "04" "2b" "0e03" "c9")
    new[home + BIG_TO:home + BIG_TO + len(big)] = big
    if scaled:
        move(SCALING, SCALING[0] + SHIFT)
        for at in (0x3E7A, 0x3E92, 0x3EA3, 0x3EA9, 0x3EB5, 0x3F2D, 0x3F3E):
            moved(at, 0xCD)
        moved(0x3E7F, 0x21)
        patch(home + 0x3EEC + SHIFT, b"\x3e\x0a", bytes([0x3E, HOME_BANK]))
        new[home + (TABLE[0] & 0x3FFF) + 0x4000:home + (TABLE[1] & 0x3FFF) + 0x4000] = rom[TABLE[0]:TABLE[1]]

    for start, data in changes():
        new[start:start + len(data)] = data

    for at in BIG_ROWS:
        patch(at, DRAW_TILE, DRAW_COLOR_TILE)
    patch(*BIG_TOP_ROW)

    entrances = {}
    at = 0x3FD1
    for name, code in (("damage", enter(0x3F10 + SHIFT)), ("new game", new_game),
                       ("big", enter(BIG_TO, b"\xc3\x0f\x31")),
                       ("bits", b"\xf5" + bytes([0x3E, HOME_BANK, 0xE7, 0xF1]) + b"\xcd" + word(SHIFT_BITS_TO) + b"\xef\xc9")):
        entrances[name] = (at, code)
        at += len(code)
    entrances["home"] = (0x000D, enter(HOME[0] + SHIFT))
    entrances["stats"] = (0x0033, b"\xcd\x8d\x1f\xf5" + enter(SCALING[0] + 3 + SHIFT, b"\xf1\xc9"))
    entrances["units"] = (0x00F8, enter(0x3F94 + SHIFT))
    for at, code in entrances.values():
        assert not any(new[at:at + len(code)]) and at + len(code) <= 0x4000, "no room at %X" % at
        new[at:at + len(code)] = code

    def go(at, opcode, old, name):
        patch(at, bytes([opcode]) + word(old), bytes([opcode]) + word(entrances[name][0]))
    go(0x3101, 0xC3, BIG[0], "big")
    go(0x7D5B, 0xCD, NEW_GAME[0], "new game")
    go(0x3FA01, 0xCD, 0x7FD0, "bits")
    go(0x3FC82, 0xC3, 0x3F94, "units")
    go(0x3FD49, 0xCD, HOME[0], "home")
    if scaled:
        go(0x2C668, 0xC3, SCALING[0], "stats")
        go(0x33FB2, 0x03, 0x3F10, "damage")
    return new
