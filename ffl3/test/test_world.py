from test.bases import WorldTestBase

from .. import logic
from ..items import GAME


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
