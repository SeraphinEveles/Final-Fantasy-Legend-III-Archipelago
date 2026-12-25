"""Every item, numbered by the game's own item IDs."""
from BaseClasses import Item, ItemClassification as IC

GAME = "Final Fantasy Legend III"


class FFL3Item(Item):
    game = GAME


AP_ITEM = 0xFA                    # an unused item in the game, shown for other players' items
FIRST_UNIT, LAST_UNIT = 0xD8, 0xE4

P, U, F = IC.progression, IC.useful, IC.filler
# name: (game id, copies in the pool, class)
ITEMS = {
    # magic and tools
    "Float": (0x21, 0, P), "Remote": (0xE7, 0, P), "Radar": (0xE6, 0, F),
    "Dive": (0x20, 1, P), "Morph": (0x25, 1, P), "Rocket": (0xE8, 1, P), "Catnip": (0xF5, 1, P),
    "Shell": (0x01, 1, U), "Heal": (0x0B, 1, U), "Exit": (0x1B, 1, U),
    # keys and quest items
    "South Tower Key": (0xEA, 1, P), "Chaos Key": (0xEB, 1, P), "Prison Key": (0xF7, 1, P),
    "Pass": (0xF8, 1, P), "Katana": (0xF0, 1, P), "Emblem": (0xF1, 1, P), "Crystal": (0xF2, 1, P),
    "Metal": (0xF3, 1, P), "Oil": (0xF4, 1, P), "Muramas": (0x3C, 1, P),
    # Talon units
    "Past": (0xE1, 1, P), "Future": (0xE2, 1, P), "X-Plane": (0xE3, 1, P),
    "Hover": (0xDF, 1, P), "Soar": (0xE0, 1, P), "Missile Unit": (0xD9, 1, U),
    "Laser Unit": (0xDA, 1, U), "E-Ray Unit": (0xDB, 1, U), "Berth Unit": (0xDC, 1, U),
    "Flushex Unit": (0xDD, 1, U), "Rover Unit": (0xDE, 1, F), "Shield Unit": (0xE4, 1, U),
    # Mystic Swords
    "Xcalibr": (0x39, 1, P), "Durend": (0x3A, 1, P), "Masmune": (0x3B, 1, P), "Emperor": (0x38, 1, P),
    # weapons
    "Laser Sword": (0x34, 1, U), "Drain Sword": (0x37, 1, U), "Sun Sword": (0x3F, 1, U),
    "Iron Knuckle": (0x42, 1, F), "Gold Knuckle": (0x43, 1, F), "Poison Axe": (0x49, 1, F),
    "Thunder Staff": (0x4E, 1, F), "X-Fire Staff": (0x54, 1, F), "B-Jack": (0x57, 1, F),
    "Magnum": (0x5D, 1, F), "SMG": (0x5E, 1, F), "Psi Gun": (0x60, 1, U), "Fire Bomb": (0x61, 1, F),
    "Smother": (0x66, 1, F), "TearGas": (0x6E, 1, F), "Star": (0x6F, 1, F), "Nuke": (0x70, 1, U),
    "TNT": (0x71, 2, F), "ATM": (0x74, 1, F), "Vulkan": (0x76, 1, F),
    # armor
    "Fire Shield": (0x7E, 1, F), "Ice Shield": (0x7F, 1, F), "Aegis": (0x83, 1, U),
    "SandMan Helmet": (0x8B, 1, F), "Samurai Helmet": (0x8E, 1, U), "Psi Suit": (0x94, 1, U),
    "Fur Suit": (0x95, 1, F), "Battle Suit": (0x97, 1, F), "Wizard Robe": (0x9C, 2, U),
    "Light Armor": (0x9F, 1, U), "Leather Gloves": (0xA0, 1, F), "Gold Gloves": (0xA3, 1, F),
    "Scarf": (0xB4, 1, F), "Ribbon": (0xB5, 4, U), "Plume": (0xBA, 1, U), "Cool Charm": (0xBE, 1, F),
    "Warm Charm": (0xBF, 1, F),
    # medicine
    "Cure2": (0xC1, 1, F), "Cure3": (0xC2, 8, F), "Soft": (0xC3, 2, F), "Relax": (0xC7, 1, F),
    "Awake": (0xC8, 1, F), "Calm": (0xC9, 1, F), "Elixir": (0xCA, 5, F), "Magic": (0xD1, 2, F),
    # magic stones
    "Earth Stone": (0xD2, 5, F), "Water Stone": (0xD3, 5, F), "Fire Stone": (0xD4, 5, F),
    "Air Stone": (0xD5, 5, F), "Dark Stone": (0xD6, 10, F), "Light Stone": (0xD7, 10, F),
    # not in the game; the client pays these out (code 0x100 and up)
    "5000 Gold": (0x101, 0, F), "20000 Gold": (0x102, 0, F), "50000 Gold": (0x103, 0, F),
}
GOLD = {0x101: 5000, 0x102: 20000, 0x103: 50000}
GOLD_SHOWN = {0x101: 0xED, 0x102: 0xEF, 0x103: 0xF6}   # unused items that show the amounts
FILLER = ["5000 Gold", "20000 Gold", "50000 Gold", "Elixir", "Cure3"]

item_name_to_id = {name: data[0] for name, data in ITEMS.items()}
id_to_name = {v: k for k, v in item_name_to_id.items()}
PROGRESSION_IDS = {i for i, _, c in ITEMS.values() if c == P}

item_name_groups = {
    "Mystic Swords": {"Xcalibr", "Durend", "Masmune", "Emperor"},
    "Talon Units": {n for n, d in ITEMS.items() if FIRST_UNIT <= d[0] <= LAST_UNIT},
    "Keys": {"South Tower Key", "Chaos Key", "Prison Key", "Pass"},
    "Magic Stones": {n for n in ITEMS if n.endswith("Stone")},
}

# item: the story flag its door or quest looks at
ITEM_FLAGS = {0xEA: 0xF0, 0xF8: 0xF1, 0xF0: 0xF2, 0xEB: 0x61, 0xF7: 0x90,
              0x3C: 0xD4, 0xF1: 0xD7, 0xF2: 0xD8, 0xF4: 0xDC, 0xF3: 0xDD}
