"""BizHawk client: sends checks, delivers items."""
import logging
from typing import TYPE_CHECKING

from NetUtils import ClientStatus
import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from . import logic
from .items import (AP_ITEM, FIRST_UNIT, GAME, GOLD, ITEM_FLAGS, LAST_UNIT, PROGRESSION_IDS, id_to_name,
                    item_name_to_id)
from .locations import BOSS_FLAGS, GOAL_FLAG

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

logger = logging.getLogger("Client")

# work RAM, as offsets from C000
SAVED, SAVED_SIZE = 0x500, 0x2D2      # everything the game writes to its save
MONEY, UNITS, BAG = 0x6E0, 0x6F8, 0x6FF
FLAGS, CHESTS = 0x760, 0x780
KEYS_GIVEN, REST_GIVEN = 0x790, 0x792  # unused by the game, but saved with it
BUSY = 0xA14                          # 1 in battles and while a map loads
SLOTS, STACK = 24, 9                 # bag slots in the original game
SLOTS_AT = 0x2F03E                    # the game's own number, 32 since the bag was enlarged
PARTY, PARTY_SIZE = 0x500, 0x60
MAX_GOLD = 999999
READY_FLAG = 0x42
PASSWORD_FLAG = 0x7B                  # the old man in New Dharm told the Rebel Base password
SLOT_DATA, MARKER = 0x3BF65, b"FFL3AP01"

# checks that have their own story flag; the rest are chests and bosses
GIFT_FLAGS = {130: 0x3B, 133: 0x74, 134: 0x76, 136: 0xB2, 137: 0xF3, 138: 0xDE, 139: 0xD5, 140: 0xDA,
              141: 0xD9, 142: 0x52, 143: 0x34, 144: 0x60, 145: 0x91, 146: 0x62}
# The game marks an installed unit twice: its bit, and this story flag. The Talon's movement
# (Rover, Hover, Soar) and its extra rooms only look at the flag.
UNIT_FLAGS = {0xD8: 0x30, 0xD9: 0x31, 0xDA: 0x32, 0xDB: 0x33, 0xDC: 0x36, 0xDD: 0x37,
              0xDE: 0x38, 0xDF: 0x39, 0xE0: 0x3A}
GUHA_BEATEN, BUZI_ABOARD, BUZI_AWAY = 0x99, 0x20, (0x26, 0x95)
GUEST = PARTY + PARTY_SIZE * 4        # the fifth party member; byte 3 is FF while there is none
BORGIN_AT = 0x1FDE1                   # what the game copies there when Borgin joins
BORGIN_JOINED, XAGOR_BEATEN = 0x15, 0xC8
KEEP = [item_name_to_id[n] for n in ("Remote", "Rocket")]     # put back if thrown away
FLAG_ONLY_OK = set(ITEM_FLAGS)        # their door works without the item in the bag


def flag(ram, number, base=FLAGS):
    return bool(ram[base + number // 8] >> (7 - number % 8) & 1)


def set_bit(ram, number, base=FLAGS):
    ram[base + number // 8] |= 1 << (7 - number % 8)


def clear_bit(ram, number, base=FLAGS):
    ram[base + number // 8] &= ~(1 << (7 - number % 8)) & 0xFF


def bag_add(ram, item, keep_free=0, slots=SLOTS):
    """Same as the game's own routine. False if there is no room."""
    free = [s for s in range(slots) if ram[BAG + 2 * s] == 0xFF]
    for s in range(slots):
        if ram[BAG + 2 * s] == item:
            if ram[BAG + 2 * s + 1] >= STACK:
                return False
            ram[BAG + 2 * s + 1] += 1
            return True
    if len(free) <= keep_free:
        return False
    ram[BAG + 2 * free[0]], ram[BAG + 2 * free[0] + 1] = item, 1
    return True


def in_bag(ram, item, slots=SLOTS):
    return any(ram[BAG + 2 * s] == item for s in range(slots))


def carried(ram, item, slots=SLOTS):
    """In the bag, or in somebody's equipment."""
    return in_bag(ram, item, slots) or any(
        item in ram[PARTY + PARTY_SIZE * i + 0x40:PARTY + PARTY_SIZE * i + 0x48] for i in range(4))


def add_gold(ram, amount):
    money = min(MAX_GOLD, int.from_bytes(ram[MONEY:MONEY + 3], "little") + amount)
    ram[MONEY:MONEY + 3] = money.to_bytes(3, "little")


def give(ram, item, slots=SLOTS):
    """Put one item into the game's memory. False if it has to wait for room in the bag."""
    if item in GOLD:
        add_gold(ram, GOLD[item])
        return True
    if FIRST_UNIT <= item <= LAST_UNIT:
        set_bit(ram, item - FIRST_UNIT, UNITS)
        return True
    if item in ITEM_FLAGS:
        set_bit(ram, ITEM_FLAGS[item])
    if item in PROGRESSION_IDS:
        return bag_add(ram, item, 0, slots) or in_bag(ram, item, slots) or item in FLAG_ONLY_OK
    if any(ram[BAG + 2 * s] == item and ram[BAG + 2 * s + 1] >= STACK for s in range(slots)):
        add_gold(ram, 500)            # a full stack: paid out instead
        return True
    return bag_add(ram, item, 2, slots)


def deliver(ram, received, slots=SLOTS):
    """Give the next items. Keys have a queue of their own, so junk can never block them.
    Returns the name of an item that is stuck because the bag is full, or None."""
    stuck = None
    for item in received:             # units go into the Talon, not the bag: never let a full bag hold them up
        if FIRST_UNIT <= item <= LAST_UNIT:
            give(ram, item)
    for counter, queue in ((KEYS_GIVEN, [i for i in received if i in PROGRESSION_IDS]),
                           (REST_GIVEN, [i for i in received if i not in PROGRESSION_IDS])):
        done = int.from_bytes(ram[counter:counter + 2], "little")
        while done < len(queue):
            if not give(ram, queue[done], slots):
                stuck = stuck or id_to_name[queue[done]]
                break
            done += 1
        ram[counter:counter + 2] = done.to_bytes(2, "little")
    for unit, number in UNIT_FLAGS.items():
        if flag(ram, unit - FIRST_UNIT, UNITS):
            set_bit(ram, number)
    # Buzi joins after Guha, but leaves again if the party meets Jorgandr. Only he can remove Dahak
    # from the Water Ruins, so he stays aboard. New seeds also have this in the game itself.
    if flag(ram, GUHA_BEATEN):
        set_bit(ram, BUZI_ABOARD)
        for number in BUZI_AWAY:
            clear_bit(ram, number)
    given = int.from_bytes(ram[KEYS_GIVEN:KEYS_GIVEN + 2], "little")
    keys = [i for i in received if i in PROGRESSION_IDS][:given]
    for item in KEEP:
        if item in keys and not in_bag(ram, item, slots):
            bag_add(ram, item, 0, slots)
    return stuck


def return_borgin(ram, borgin):
    """Every trip with the X-Plane used to send the guest away, whoever it was. Borgin joins only once,
    so bring him back. True if he was missing."""
    if not flag(ram, BORGIN_JOINED) or flag(ram, XAGOR_BEATEN) or ram[GUEST + 3] != 0xFF:
        return False
    ram[GUEST:GUEST + PARTY_SIZE] = borgin
    return True


def checked(ram):
    out = {c for c in range(1, 129) if flag(ram, c - 1, CHESTS)}
    out |= {c for c, f in GIFT_FLAGS.items() if flag(ram, f)}
    out |= {200 + i for i, f in enumerate(BOSS_FLAGS.values()) if flag(ram, f)}
    return out


def cmd_areas(self):
    """List the areas your items open, easiest first, with their enemy level."""
    handler, ctx = self.ctx.client_handler, self.ctx
    names = {id_to_name.get(i.item) for i in ctx.items_received} | handler.events
    levels = (ctx.slot_data or {}).get("levels") or {r: lv for r, (lv, _) in logic.REGIONS.items()}
    left = {}
    from .locations import LOCATIONS
    for _, (code, region, _) in LOCATIONS.items():
        if code in ctx.missing_locations:
            left[region] = left.get(region, 0) + 1
    for region in sorted(levels, key=levels.get):
        if logic.RULES[region](names.__contains__):
            logger.info(f"Level {levels[region]:>2}  {region} ({left.get(region, 0)} checks left)")


def cmd_restore(self):
    """Get back key items that were sold or thrown away."""
    self.ctx.client_handler.restore = True


class FFL3Client(BizHawkClient):
    game = GAME
    system = ("GB", "SGB", "GBC")
    patch_suffix = ".apffl3"

    def __init__(self):
        super().__init__()
        self.reset()

    def reset(self):
        self.events, self.restore, self.told, self.password_sent = set(), False, None, False

    async def validate_rom(self, ctx: "BizHawkClientContext") -> bool:
        try:
            data, size, borgin = await bizhawk.read(ctx.bizhawk_ctx, [
                (SLOT_DATA, 160, "ROM"), (SLOTS_AT, 1, "ROM"), (BORGIN_AT, PARTY_SIZE, "ROM")])
        except bizhawk.RequestFailedError:
            return False
        if data[:len(MARKER)] != MARKER:
            for name in ("areas", "restore"):
                ctx.command_processor.commands.pop(name, None)
            return False
        n = data[len(MARKER)]
        self.slot = data[len(MARKER) + 1:len(MARKER) + 1 + n].decode("utf-8")
        self.slots, self.borgin = size[0], borgin
        self.reset()
        ctx.game = self.game
        ctx.items_handling = 0b111
        ctx.want_slot_data = True
        ctx.command_processor.commands["areas"] = cmd_areas
        ctx.command_processor.commands["restore"] = cmd_restore
        return True

    async def set_auth(self, ctx: "BizHawkClientContext") -> None:
        ctx.auth = self.slot

    async def game_watcher(self, ctx: "BizHawkClientContext") -> None:
        if ctx.server is None or ctx.server.socket.closed or ctx.slot is None:
            self.password_sent = False
            return
        try:
            saved, busy, lcdc = await bizhawk.read(ctx.bizhawk_ctx, [
                (SAVED, SAVED_SIZE, "WRAM"), (BUSY, 1, "WRAM"), (0xFF40, 1, "System Bus")])
        except bizhawk.RequestFailedError:
            return
        ram = bytearray(SAVED) + bytearray(saved)
        if not flag(ram, READY_FLAG) or ram[0x501] or ram[0x502]:
            return                                  # title screen or intro

        self.events = {n for n, f in (("Dogra beaten", 0x56), ("Agron beaten", 0xC4), ("Buzi joined", 0x99),
                                      ("Talon2 ready", 0xAD)) if flag(ram, f)}
        if flag(ram, 0x97) and not flag(ram, 0x5F):
            self.events.add("Faye rescued")
        new = checked(ram) & ctx.missing_locations - ctx.locations_checked
        if new:
            ctx.locations_checked |= new
            await ctx.send_msgs([{"cmd": "LocationChecks", "locations": sorted(new)}])
        if flag(ram, GOAL_FLAG) and not ctx.finished_game:
            ctx.finished_game = True
            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])

        # for the tracker; it is not a check
        if flag(ram, PASSWORD_FLAG) and not self.password_sent:
            self.password_sent = True
            await ctx.send_msgs([{"cmd": "Set", "key": f"ffl3_password_{ctx.team}_{ctx.slot}", "default": False,
                                  "want_reply": False, "operations": [{"operation": "replace", "value": True}]}])

        if busy[0] or lcdc[0] & 0x20:
            return                                  # in a battle, menu, shop or text box
        before = bytes(ram)
        received = [i.item for i in ctx.items_received]
        stuck = deliver(ram, received, self.slots)
        if return_borgin(ram, self.borgin):
            logger.info("Borgin is back in your party.")
        if self.restore:
            self.restore = False
            for item in sorted({i for i in received if i in PROGRESSION_IDS and not FIRST_UNIT <= i <= LAST_UNIT}):
                if not carried(ram, item, self.slots):
                    if not bag_add(ram, item, 0, self.slots):
                        logger.info("Your bag is full. Make room, then use /restore again.")
                        break
                    logger.info(f"Restored {id_to_name[item]}")
        # write only the parts that change, and only if the game has not moved on since we looked
        parts = [(a, n) for a, n in ((MONEY, 3), (UNITS, 2), (BAG, 2 * self.slots), (FLAGS, 32), (KEYS_GIVEN, 4),
                                      (GUEST, PARTY_SIZE))
                 if ram[a:a + n] != before[a:a + n]]
        if parts:
            guards = [(a, before[a:a + n], "WRAM") for a, n in parts]
            guards += [(BUSY, busy, "WRAM"), (0xFF40, lcdc, "System Bus")]
            await bizhawk.guarded_write(ctx.bizhawk_ctx, [(a, bytes(ram[a:a + n]), "WRAM") for a, n in parts], guards)
        if stuck and stuck != self.told:
            logger.info(f"Your bag is full. {stuck} is waiting for room.")
            await bizhawk.display_message(ctx.bizhawk_ctx, f"Bag full: {stuck} is waiting")
        self.told = stuck
