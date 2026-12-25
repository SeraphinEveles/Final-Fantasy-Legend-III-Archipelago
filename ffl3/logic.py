"""Final Fantasy Legend III - open-world logic.

The player starts in the Present with the Talon, Float and Remote.
Remote takes the party back to the Talon's cockpit from any place on foot.

Checks are numbered with the game's own table: 1-128 are chests, 130-146 are
items handed over by people.
"""

GOAL = "Xagor beaten"

# region: (enemy level in the unmodified game, maps)
REGIONS = {
    "Present": (1, [2, 3, 10, 11, 12, 13, 14, 15, 16, 17, 22, 23, 24, 25, 26, 50, 51]),
    "Elan (Present)": (3, [32, 33, 34, 35, 36, 37]),
    "Past": (6, [4, 38, 39, 40, 41, 42, 43, 64, 65, 66, 67]),
    "Undersea (Past)": (7, [7, 55, 56, 57]),
    "Undersea (Present)": (9, [6, 52, 53, 54, 61, 62, 71, 72, 105, 106, 107]),
    "South Tower": (11, [68, 69, 70]),
    "Chaos' Castle": (12, [73, 74]),
    "Future": (13, [5, 44, 45, 46, 47, 48, 49, 75, 76, 77, 78, 79, 80, 81, 82, 83]),
    "Undersea (Future)": (14, [8, 58, 59, 60, 63, 87, 88, 108, 109, 110]),
    "Floatland": (17, [0] + list(range(89, 105))),
    "Pureland East": (20, [1, 119, 120, 121, 122, 136, 137, 138, 139, 140]),
    "North Maze": (20, [127]),
    "Knaya": (21, [111, 112, 113, 114, 115, 116, 117, 118, 128, 129]),
    "Ruins": (22, [123, 124, 125, 126, 130, 131, 132]),
    "Talonburg": (22, [133, 134, 135]),
    "Cirrus and Porle": (23, [141, 142, 143, 144, 145, 146, 147, 148, 149]),
    "Lost Caves": (24, [187, 188, 189]),
    "Underworld": (26, [9] + list(range(150, 173))),
    "Goht": (28, [173, 174, 175, 176, 177, 178, 179]),
    "Lost Cave (barrier)": (28, [190]),
    "Lost Cave (mountains)": (28, [191]),
    "Xagor's Castle": (29, [180, 181, 182, 183, 184, 185, 186]),
}

CHESTS = {
    "Present": [3, 4, 97],
    "Past": [8, 9, 98, 99],
    "Undersea (Present)": [5, 6, 13, 14, 15, 38, 39, 40, 41, 100, 103, 109, 110],
    "South Tower": [10, 11, 12, 102],
    "Chaos' Castle": [16, 17, 18, 101, 104],
    "Future": [19, 20, 21, 105],
    "Undersea (Future)": [7, 42, 43, 44, 45, 46, 47, 106],
    "Floatland": list(range(22, 38)) + [107, 108],
    "Pureland East": [48, 58, 111],
    "North Maze": [49, 112, 113],
    "Knaya": [50, 51, 114, 115],
    "Ruins": [52, 53, 54, 55, 56, 57, 116],
    "Talonburg": [117, 118],
    "Cirrus and Porle": [59, 60, 61, 119],
    "Lost Caves": [84, 85, 86, 87, 88, 89, 90, 127, 128],
    "Underworld": [1, 2] + list(range(62, 74)) + [120, 121, 122, 123, 124],
    "Goht": [74, 75, 76, 77, 78, 125],
    "Lost Cave (barrier)": [91, 93, 126],
    "Lost Cave (mountains)": [94, 95, 96],
    "Xagor's Castle": [79, 80, 81, 82, 83, 92],
}

# chests with somebody standing in front of them
CHEST_NEEDS = {48: ("Fenrir beaten",)}      # a man in Eitar's Town who goes home after that

# number: (region, who, needs)
GIFTS = {
    130: ("Elan (Present)", "Cronos, first gift", ()),
    144: ("Elan (Present)", "Cronos, second gift", ("Dogra beaten",)),
    142: ("Past", "Granny in Elan", ()),
    143: ("Past", "Lae shopkeeper", ()),
    146: ("Future", "Granny in Elan's inn", ()),
    133: ("Future", "Dion at the rebel base", ()),
    134: ("Undersea (Future)", "Dr. Pulcer", ("Float",)),
    145: ("Pureland East", "Eitar's town tree", ()),
    137: ("Cirrus and Porle", "Porle sword stone", ()),
    136: ("Cirrus and Porle", "King Clamin", ("Xcalibr drawn",)),
    141: ("Goht", "Captain", ()),
    138: ("Cirrus and Porle", "Juba's armor", ("Oil", "Metal")),
    139: ("Cirrus and Porle", "Masa, first sword", ("Xcalibr drawn", "Muramas")),
    140: ("Cirrus and Porle", "Masa, second sword",
          ("Xcalibr drawn", "Muramas", "Emblem", "Crystal", "Katana")),
}

EVENTS = {
    "Dogra beaten": ("Past", ()), "Lara rescued": ("Past", ()),
    "Ashura beaten": ("South Tower", ()), "Chaos beaten": ("Chaos' Castle", ()),
    "Maitreya beaten": ("Floatland", ()), "Fenrir beaten": ("North Maze", ()),
    "Faye rescued": ("North Maze", ("Prison Key",)),
    "Buzi joined": ("Knaya", ()), "Guha beaten": ("Knaya", ()),
    "Dahak beaten": ("Ruins", ()), "Jorgandr beaten": ("Talonburg", ()),
    "Talon2 ready": ("Talonburg", ()), "Xcalibr drawn": ("Cirrus and Porle", ()),
    "Agron beaten": ("Goht", ()), "Ballor beaten": ("Xagor's Castle", ()),
    "Xagor beaten": ("Xagor's Castle", ()),
}

SWORDS = ("Xcalibr", "Durend", "Masmune", "Emperor")


def fly(has):
    return has("X-Plane") and (has("Hover") or has("Soar"))


def knaya(has):
    return fly(has) or (has("X-Plane") and has("Faye rescued"))


def ruins(has):
    return knaya(has) and has("Buzi joined")


def underworld(has):
    return has("Pass") and (fly(has) or (knaya(has) and has("Talon2 ready")))


# region: rule, where has(name) tells whether the player owns an item or event
RULES = {
    "Present": lambda has: True,
    "Elan (Present)": lambda has: has("Float"),
    "South Tower": lambda has: has("Float") and has("South Tower Key"),
    "Undersea (Present)": lambda has: has("Dive"),
    "Chaos' Castle": lambda has: has("Dive") and has("Chaos Key"),
    "Past": lambda has: has("Past") and has("Float"),
    "Undersea (Past)": lambda has: has("Past") and has("Dive"),
    "Future": lambda has: has("Future") and has("Float"),
    "Undersea (Future)": lambda has: has("Future") and has("Dive"),
    "Floatland": lambda has: has("Future") and has("Rocket"),
    "Pureland East": lambda has: has("X-Plane"),
    "North Maze": lambda has: has("X-Plane") and has("Catnip"),
    "Knaya": knaya,
    "Ruins": ruins,
    "Talonburg": lambda has: fly(has) or ruins(has),
    "Cirrus and Porle": fly,
    "Lost Caves": fly,
    "Underworld": underworld,
    "Goht": lambda has: underworld(has) and has("Morph"),
    "Lost Cave (barrier)": lambda has: fly(has) and has("Agron beaten"),
    "Lost Cave (mountains)": lambda has: has("X-Plane") and has("Soar"),
    # Nobody should be asked to face Xagor without all four Mystic Swords, or without
    # enough other areas open to have trained in. Neither is enforced by the game.
    "Xagor's Castle": lambda has: (has("X-Plane") and has("Soar") and has("Agron beaten")
                                   and all(has(s) for s in SWORDS) and open_areas(has) >= TRAINING_AREAS),
}
TRAINING_AREAS = 18                # of the 20 others


def open_areas(has):
    return sum(rule(has) for name, rule in RULES.items() if name != "Xagor's Castle")


def two_swords(has):
    """Ordinary weapons do about a third of a Mystic Sword's damage to Agron."""
    return sum(has(s) for s in SWORDS) >= 2


# place name: chests there, by the game's own chest number
CHEST_PLACES = {
    'Underworld': [1, 2, 120],
    'North Tower': [3, 4, 97],
    'Sunken Town': [5, 6, 7, 100],
    "Dogra's Cavern": [8, 9, 98, 99],
    'South Tower': [10, 11, 12, 102],
    "Chaos' Castle": [13, 14, 15, 16, 17, 18, 101, 103, 104],
    'Rebel Base': [19, 20, 21, 105],
    'Floatland Ruins': [22, 23, 24, 25, 26, 27, 28, 29, 107],
    "Maitreya's Tower": [30, 31, 32, 33, 34, 35, 36, 37, 108],
    'Sunken Ships': [38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 109, 110],
    "Eitar's Town": [48],
    'North Maze': [49, 112, 113],
    'Mt. Hasid': [50, 51, 114, 115],
    'Water Ruins': [52, 53, 54, 55, 56, 57, 116],
    'Darius': [58, 111],
    'Cirrus Palace': [59, 119],
    'Porle': [60, 61],
    'Underworld Caves': [62, 63, 64, 65, 121],
    'Underworld Vault': [66, 67, 68, 69, 122, 123],
    'West Tower': [70, 71, 72, 73, 124],
    "Agron's Ruins": [74, 75, 76, 77, 78, 125],
    "Xagor's Castle": [79, 80, 81, 82, 83, 92],
    'Lost Cave 1': [84, 85, 127],
    'Lost Cave 2': [86, 87, 128],
    'Lost Cave 3': [88, 89, 90],
    'Lost Cave 4': [91, 93, 126],
    'Lost Cave 5': [94, 95, 96],
    "Pulcer's Shelter": [106],
    "Quacer's Lab": [117, 118],
}
