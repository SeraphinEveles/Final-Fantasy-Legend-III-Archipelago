"""Final Fantasy Legend III - enemy scaling for an open-world randomizer.

Every area keeps its own enemies. A small routine rescales them as a battle
loads, using the current map's level.
  install(rom, clean, {map_id: level})   normal enemies (levels 1-30)
  set_boss(rom, clean, boss, level)      a boss's stats and skills (1-30)

rom is a bytearray; clean is the unmodified ROM. Call install() once.
"""
STATS, SPOILS, SKILLS = 0x2CA19, 0x2C70D, 0x2D33D   # 12 / 4 / 9 bytes each
FORMATIONS, PACKS = 0x2F58B, 0xF6C2      # 5 bytes each / 7 bytes each
MAP_POINTERS = 0x1AC58
NORMAL_ENEMIES = 0xB4
BOSS_HP_CAP = 8                          # times a normal enemy's HP at that level

CODE_AT, TABLE_AT = 0x3E6B, 0x2BD9C      # free space in banks 0 and 10
CODE = bytes.fromhex("cd8d1ff5c5d5e5fa8ed6feb43033afcde73e282d214a3f2ab7281ae56f26d67eb7280f5f1600e5cdbd3ee17ab728021eff73e118e22190d6cdb13e2192d6cdb13ee1d1c1f1c95e2356e5cdbd3ee1722b73c9c5210000aff53e10e0a8f12917cb21cb10300319ce00f5f0a83de0a82803f118eaf15c57b320011cc1c957fae8c65f3e0ae7d51600219c7d197ed1b728113d8787825f1600215c7e194e2346afb73cf5eff1c9fa7fc9fe05d8b71fc6d0672e0e30022e8e7efeb4d0fad6c9fe05d03e02cde73ec8fac0c95ffac1c957cb7ac0b3c8cdbd3e7beac0c97aeac1c9c98398999a9bf0f1f2f3bdbebfe5e600")
STAT_HOOK, DAMAGE_HOOK, DAMAGE_DETOUR = 0x2C668, 0x313B3, 0x33FB2
DAMAGE_ENTRY = 0x3F10

# name: (formation, enemy number, level in the unmodified game)
BOSSES = {
    "Jorgandr": (89, 183, 30), "Dogra": (115, 185, 15), "Ashura": (116, 184, 18),
    "Chaos": (117, 186, 20), "Maitreya": (118, 187, 25), "Fenrir": (119, 188, 26),
    "Guha": (120, 189, 28), "Dahak": (121, 190, 30), "Agron": (123, 191, 35),
    "Ballor": (124, 192, 38), "Lara": (127, 182, 12),
}


def level_of(clean, enemy):
    return clean[SPOILS + 4 * enemy] & 0x3F


def enemies_at(clean, level):
    return [e for e in range(NORMAL_ENEMIES) if level_of(clean, e) == level]


def base_hp(clean, enemy):
    o = STATS + 12 * enemy
    return clean[o + 1] | (clean[o + 2] & 0x0F) << 8


def average(clean, level):
    """Average (HP, stat) of the six normal enemies at a level."""
    group = enemies_at(clean, level)
    hp = sum(base_hp(clean, e) for e in group) / len(group)
    st = sum(sum(clean[STATS + 12 * e + 5:STATS + 12 * e + 12]) / 7 for e in group) / len(group)
    return hp, st


def area_level(clean, map_id):
    """Average level of an area's normal encounters, or None if it has none."""
    p = clean[MAP_POINTERS + 2 * map_id] | clean[MAP_POINTERS + 2 * map_id + 1] << 8
    pack = clean[0x18000 + p - 0x4000 + 5]
    if pack >= 76:
        return None
    levels = []
    for f in clean[PACKS + 7 * pack:PACKS + 7 * pack + 7]:
        o = FORMATIONS + 5 * (f & 0x7F)
        levels += [level_of(clean, e) for e in clean[o:o + 3] if e < NORMAL_ENEMIES]
    return round(sum(levels) / len(levels)) if levels else None


def damage_factor(old, new):
    """Enemy skills have power of their own, which stats alone do not cover."""
    if new >= old:
        return 1 - 0.2 * (1 - old / new)
    low = 1 - max(0, 0.6 - new / 12) * min(1, old / 22)
    # Measured: the skills of areas from level 20 on stay too strong for a party of the new level.
    late = 1 - 0.45 * min(1, (old - new) / 4) * min(1, old / 20)
    return max(0.28, (1 - 0.4 * (1 - new / old)) * low * late)


def install(rom, clean, levels):
    slots, index = [], bytearray(192)
    for map_id, new in levels.items():
        old = area_level(clean, map_id)
        if old is None or old == new:
            continue
        pair = (average(clean, new)[1] / average(clean, old)[1], damage_factor(old, new))
        if pair not in slots:
            slots.append(pair)
        index[map_id] = slots.index(pair) + 1
    table = bytearray(index)
    for pair in slots:
        for f in pair:
            table += round(f * 256).to_bytes(2, "little")
    assert len(slots) <= 63 and len(table) <= 0x2BFFF - TABLE_AT, "too many different levels"
    for at, data in ((CODE_AT, CODE), (TABLE_AT, table), (DAMAGE_DETOUR, bytes(12))):
        assert not any(clean[at:at + len(data)]), "free space is in use"
        rom[at:at + len(data)] = data
    rom[STAT_HOOK:STAT_HOOK + 3] = b"\xc3" + CODE_AT.to_bytes(2, "little")
    step = clean[DAMAGE_HOOK:DAMAGE_HOOK + 6]
    rom[DAMAGE_DETOUR:DAMAGE_DETOUR + 12] = (b"\x03" + DAMAGE_ENTRY.to_bytes(2, "little")
                                             + step + b"\x02\xb9\x53")
    rom[DAMAGE_HOOK:DAMAGE_HOOK + 3] = b"\x02\xb2\x7f"


def set_boss(rom, clean, name, level):
    _, enemy, old = BOSSES[name]
    old = min(old, 30)
    (hp0, st0), (hp1, st1) = average(clean, old), average(clean, level)
    unit = 16 if enemy >= 0xBB else 1    # the last bosses store HP / 16
    hp = min(base_hp(clean, enemy) * unit * hp1 / hp0, BOSS_HP_CAP * hp1)
    raw = min(0xFFF, max(1, round(hp / unit)))
    o = STATS + 12 * enemy
    rom[o + 1], rom[o + 2] = raw & 0xFF, (clean[o + 2] & 0xF0) | raw >> 8
    for k in range(5, 12):
        v = clean[o + k]
        rom[o + k] = min(255, max(1, round(v * st1 / st0))) if v else 0
    s = SPOILS + 4 * enemy
    rom[s] = (clean[s] & 0xC0) | level
    group = enemies_at(clean, level)
    if level < old:                      # its own skills hit too hard early on
        src = SKILLS + 9 * group[enemy % len(group)]
        rom[SKILLS + 9 * enemy:SKILLS + 9 * enemy + 9] = clean[src:src + 9]


def level_for_sphere(sphere, last_sphere, first=1, last=30):
    """Spread levels evenly over the order areas open up in."""
    if last_sphere <= 1:
        return last
    return round(first + (last - first) * (sphere - 1) / (last_sphere - 1))
