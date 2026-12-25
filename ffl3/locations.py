"""Chests, gifts and bosses. IDs: chest and gift numbers as in the game, bosses at 200+."""
from BaseClasses import Location

from . import logic
from .items import GAME


class FFL3Location(Location):
    game = GAME


PLACE_OF = {c: place for place, chests in logic.CHEST_PLACES.items() for c in chests}

# boss event: the story flag that stays set once it is beaten
BOSS_FLAGS = {
    "Lara": 0x53, "Dogra": 0x56, "Ashura": 0x65, "Chaos": 0x67, "Maitreya": 0x81, "Fenrir": 0x97,
    "Guha": 0x99, "Dahak": 0x9B, "Jorgandr": 0xAD, "Agron": 0xC4, "Ballor": 0xC6,
}
GOAL_FLAG = 0xC8


def _build():
    """name: (id, region, needs)"""
    out = {}
    for region, chests in logic.CHESTS.items():
        for c in chests:
            place = PLACE_OF[c]
            out["%s - Chest %d" % (place, logic.CHEST_PLACES[place].index(c) + 1)] = (c, region, logic.CHEST_NEEDS.get(c, ()))
    for c, (region, who, needs) in logic.GIFTS.items():
        out["Gift - " + who] = (c, region, needs)
    for i, name in enumerate(BOSS_FLAGS):
        event = next(e for e in logic.EVENTS if e.split()[0] == name)
        out["Boss - " + name] = (200 + i, logic.EVENTS[event][0], logic.EVENTS[event][1])
    return out


LOCATIONS = _build()
location_name_to_id = {n: d[0] for n, d in LOCATIONS.items()}
BOSS_LOCATIONS = {n for n in LOCATIONS if n.startswith("Boss - ")}
location_name_groups = {
    "Bosses": BOSS_LOCATIONS,
    "Gifts": {n for n in LOCATIONS if n.startswith("Gift - ")},
}
for _region in logic.REGIONS:
    location_name_groups[_region] = {n for n, d in LOCATIONS.items() if d[1] == _region}
