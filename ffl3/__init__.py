"""Final Fantasy Legend III (Game Boy) for Archipelago."""
import json
import os

import settings
from BaseClasses import CollectionState, ItemClassification, Region, Tutorial
from worlds.AutoWorld import WebWorld, World

from . import logic
from .client import FFL3Client  # noqa: F401, registers the client
from .items import AP_ITEM, FILLER, GAME, GOLD, GOLD_SHOWN, ITEMS, FFL3Item, item_name_groups, item_name_to_id
from .locations import BOSS_LOCATIONS, LOCATIONS, FFL3Location, location_name_groups, location_name_to_id
from .options import FFL3Options
from .rom import MD5, FFL3ProcedurePatch

START = ("Float", "Remote", "Radar")
STARTING_AREAS = ("Past", "Future", "Dive", "X-Plane")
LAST_AREA = "Xagor's Castle"


class FFL3Settings(settings.Group):
    class RomFile(settings.UserFilePath):
        """File name of the English Final Fantasy Legend III ROM"""
        description = "Final Fantasy Legend III (USA) ROM File"
        copy_to = "Final Fantasy Legend III (USA).gb"
        md5s = [MD5]

    rom_file: RomFile = RomFile(RomFile.copy_to)


class FFL3Web(WebWorld):
    theme = "stone"
    tutorials = [Tutorial("Multiworld Setup Guide", "How to play Final Fantasy Legend III in Archipelago.",
                          "English", "setup_en.md", "setup/en", [])]


class FFL3World(World):
    """Final Fantasy Legend III sends the time-travelling fighter Talon after the masters of Pureland.
    Here the Talon can go anywhere from the start, as soon as you find the units and keys for it."""
    game = GAME
    web = FFL3Web()
    options_dataclass = FFL3Options
    options: FFL3Options
    settings_key = "final_fantasy_legend_iii_options"
    settings: FFL3Settings
    item_name_to_id = item_name_to_id
    location_name_to_id = location_name_to_id
    item_name_groups = item_name_groups
    location_name_groups = location_name_groups
    origin_region_name = "Menu"

    def generate_early(self) -> None:
        self.levels: dict[str, int] = {}
        self.opened: dict[str, int] = {}
        for name in START:
            self.push_precollected(self.create_item(name))
        if self.options.starting_area == "none":
            self.starting_area = None
            self.multiworld.early_items[self.player][self.random.choice(STARTING_AREAS)] = 1
        else:
            self.starting_area = STARTING_AREAS[self.options.starting_area.value]
            self.push_precollected(self.create_item(self.starting_area))

    def create_item(self, name: str) -> FFL3Item:
        code, _, kind = ITEMS[name]
        return FFL3Item(name, kind, code, self.player)

    def get_filler_item_name(self) -> str:
        return self.random.choice(FILLER)

    def active_locations(self) -> list[str]:
        return [n for n in LOCATIONS if self.options.boss_checks or n not in BOSS_LOCATIONS]

    def has(self, state: CollectionState):
        return lambda name: state.has(name, self.player)

    def create_regions(self) -> None:
        menu = Region("Menu", self.player, self.multiworld)
        regions = {r: Region(r, self.player, self.multiworld) for r in logic.REGIONS}
        self.multiworld.regions += [menu, *regions.values()]
        for name, region in regions.items():
            menu.connect(region, name, lambda state, rule=logic.RULES[name]: rule(self.has(state)))

        def needs(names):
            return lambda state: state.has_all(names, self.player)

        def agron(state):
            return logic.two_swords(self.has(state))

        for name in self.active_locations():
            code, region, wants = LOCATIONS[name]
            loc = FFL3Location(self.player, name, code, regions[region])
            if name == "Boss - Agron":
                loc.access_rule = agron
            elif wants:
                loc.access_rule = needs(wants)
            regions[region].locations.append(loc)
        for event, (region, wants) in logic.EVENTS.items():
            loc = FFL3Location(self.player, event, None, regions[region])
            loc.place_locked_item(FFL3Item(event, ItemClassification.progression, None, self.player))
            if event == "Agron beaten":
                loc.access_rule = agron
            elif wants:
                loc.access_rule = needs(wants)
            regions[region].locations.append(loc)

    def create_items(self) -> None:
        pool = [name for name, (_, count, _) in ITEMS.items() for _ in range(count)]
        if self.starting_area:
            pool.remove(self.starting_area)
        while len(pool) < len(self.active_locations()):
            pool.append(self.get_filler_item_name())
        self.multiworld.itempool += [self.create_item(name) for name in pool]

    def set_rules(self) -> None:
        self.multiworld.completion_condition[self.player] = lambda state: state.has(logic.GOAL, self.player)

    @classmethod
    def stage_finalize_multiworld(cls, multiworld) -> None:
        """Note in which sphere every area opens, then level the areas in that order."""
        worlds = multiworld.get_game_worlds(cls.game)
        state = CollectionState(multiworld)
        spheres = multiworld.get_spheres()
        for number in range(1, 10000):
            for world in worlds:
                has = world.has(state)
                for region, rule in logic.RULES.items():
                    if region not in world.opened and rule(has):
                        world.opened[region] = number
            sphere = next(spheres, None)
            if not sphere:
                break
            for location in sphere:
                state.collect(location.item, True, location)
        for world in worlds:
            world.levels = world.make_levels()

    def make_levels(self) -> dict[str, int]:
        if not self.options.enemy_scaling:
            return {}
        order = sorted((r for r in logic.REGIONS if r != LAST_AREA),
                       key=lambda r: (self.opened.get(r, 9999), logic.REGIONS[r][0]))
        levels = {r: 1 + round(28 * i / (len(order) - 1)) for i, r in enumerate(order)}
        levels[LAST_AREA] = 30                      # Sol and Xagor keep their strength
        return levels

    def shown_item(self, location) -> int:
        """What the game shows at a check. Everything is delivered by the client."""
        item = location.item
        if item.player == self.player and item.game == self.game:
            return GOLD_SHOWN[item.code] if item.code in GOLD else item.code
        return AP_ITEM

    def generate_output(self, output_directory: str) -> None:
        contents = {}
        for name in self.active_locations():
            if name not in BOSS_LOCATIONS:
                loc = self.get_location(name)
                contents[loc.address] = self.shown_item(loc)
        data = {
            "contents": contents, "levels": self.levels, "shops": bool(self.options.shop_scaling),
            "experience": self.options.experience.value, "name": self.player_name,
            "meat_and_parts": bool(self.options.meat_and_parts),
            "color": bool(self.options.color_graphics),
        }
        patch = FFL3ProcedurePatch(player=self.player, player_name=self.player_name)
        patch.write_file("seed.json", json.dumps(data).encode("utf-8"))
        patch.write(os.path.join(output_directory, self.multiworld.get_out_file_name_base(self.player)
                                 + patch.patch_file_ending))

    def write_spoiler(self, spoiler_handle) -> None:
        if self.levels:
            spoiler_handle.write(f"\nEnemy levels ({self.player_name}):\n")
            for region in sorted(self.levels, key=self.levels.get):
                spoiler_handle.write(f"  level {self.levels[region]:>2}  {region}"
                                     f" (opens in sphere {self.opened.get(region, '-')})\n")

    def fill_slot_data(self) -> dict:
        return {"levels": self.levels, "starting_area": self.starting_area,
                "boss_checks": bool(self.options.boss_checks),
                "color_graphics": bool(self.options.color_graphics)}
