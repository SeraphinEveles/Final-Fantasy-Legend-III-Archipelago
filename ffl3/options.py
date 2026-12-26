from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, PerGameCommonOptions, Toggle


class StartingArea(Choice):
    """What you begin with besides Float and the Remote.

    past, future and x_plane are Talon units; dive opens the sea floor.
    none starts you with only the Present open, which has very few checks. One of the four is then
    placed in a check that can be reached from the start: yours, or another player's."""
    display_name = "Starting Area"
    option_past = 0
    option_future = 1
    option_dive = 2
    option_x_plane = 3
    option_none = 4
    default = "random"


class EnemyScaling(DefaultOnToggle):
    """Set every area's own enemies and bosses to a level that fits when the area comes into logic.

    Off keeps the original levels. Areas can then be in logic long before you can survive them."""
    display_name = "Enemy Scaling"


class ShopScaling(DefaultOnToggle):
    """Shops sell what the original game sells at their area's new level. Needs Enemy Scaling."""
    display_name = "Shop Scaling"


class Experience(Choice):
    """How fast the party levels up. Areas get harder in even steps, so this sets how many battles
    you need between them. At normal speed a late area asks for about 25 battles, at double about 12."""
    display_name = "Experience"
    option_normal = 0
    option_double = 1
    option_quadruple = 2
    default = 1


class MeatAndParts(DefaultOnToggle):
    """Defeated enemies can leave meat or parts, which turn a party member into a beast, monster, cyborg or robot.

    Off means enemies never leave any, so everybody stays what they are."""
    display_name = "Meat and Parts"


class BossChecks(DefaultOnToggle):
    """Beating each of the 11 bosses before Sol also sends an item."""
    display_name = "Boss Checks"


class ColorGraphics(Toggle):
    """Play in full color, with the color hack "Final Fantasy Legend III DX" by Adam Rippon (theadamrippon).

    The hack is open source under the BSD 3-Clause license, Copyright (c) 2025 gameboycolorizations:
    https://github.com/gameboycolorizations/ffl3-color
    The patched game is a Game Boy Color game (.gbc)."""
    display_name = "Color Graphics"


@dataclass
class FFL3Options(PerGameCommonOptions):
    starting_area: StartingArea
    enemy_scaling: EnemyScaling
    shop_scaling: ShopScaling
    experience: Experience
    meat_and_parts: MeatAndParts
    boss_checks: BossChecks
    color_graphics: ColorGraphics
