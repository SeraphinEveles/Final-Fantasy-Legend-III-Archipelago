import json
import pkgutil

from test.bases import WorldTestBase

from .. import logic
from ..items import GAME
from ..rom import FFL3ProcedurePatch


class FFL3TestBase(WorldTestBase):
    game = GAME


class TestDefault(FFL3TestBase):
    def test_four_swords_for_xagor(self) -> None:
        """The last castle stays out of logic until all four Mystic Swords are there."""
        self.collect_all_but(list(logic.SWORDS) + [logic.GOAL])
        swords = self.get_items_by_name(logic.SWORDS)
        self.assertEqual(len(swords), 4)
        for sword in swords:
            self.assertFalse(self.can_reach_region("Xagor's Castle"))
            self.collect(sword)
        self.multiworld.state.sweep_for_advancements()
        self.assertTrue(self.can_reach_region("Xagor's Castle"))


    def test_eitars_town_chest(self) -> None:
        """The man in front of this chest only leaves once Fenrir is beaten."""
        self.collect_all_but(["Catnip", "Fenrir beaten"])
        self.assertFalse(self.can_reach_location("Eitar's Town - Chest 1"))
        self.collect_by_name("Catnip")
        self.multiworld.state.sweep_for_advancements()
        self.assertTrue(self.can_reach_location("Eitar's Town - Chest 1"))


class TestPast(FFL3TestBase):
    options = {"starting_area": "past", "boss_checks": False}


class TestFuture(FFL3TestBase):
    options = {"starting_area": "future", "enemy_scaling": False}


class TestDive(FFL3TestBase):
    options = {"starting_area": "dive"}


class TestXPlane(FFL3TestBase):
    options = {"starting_area": "x_plane"}


class TestNoStartingArea(FFL3TestBase):
    options = {"starting_area": "none"}


class TestColor(FFL3TestBase):
    options = {"color_graphics": True}

    def test_creator_is_credited(self) -> None:
        """The option names the color hack's creator, and its license ships with the world."""
        doc = type(self.world.options.color_graphics).__doc__
        for text in ("Adam Rippon", "BSD 3-Clause", "github.com/gameboycolorizations/ffl3-color"):
            self.assertIn(text, doc)
        data = pkgutil.get_data(logic.__package__, "LICENSE-ffl3-color.txt")
        self.assertIn(b"Copyright (c) 2025", data)

    def test_file_ending(self) -> None:
        """BizHawk picks the console by the file ending, so color games have to be .gbc."""
        for color, ending in ((True, ".gbc"), (False, ".gb")):
            patch = FFL3ProcedurePatch()
            patch.write_file("seed.json", json.dumps({"color": color}).encode())
            self.assertEqual(patch.result_file_ending, ending)
            self.assertEqual(patch.get_manifest()["result_file_ending"], ending)

    def test_tracker_is_told(self) -> None:
        """The tracker shows color maps when the seed is in color."""
        self.assertIs(self.world.fill_slot_data()["color_graphics"], True)
