from unittest import TestCase

from ..client import BAG, FIRST_UNIT, SAVED, SAVED_SIZE, SLOTS, UNIT_FLAGS, UNITS, deliver, flag, set_bit


class TestDeliver(TestCase):
    def test_buzi_stays_aboard(self) -> None:
        """Jorgandr sends Buzi away, but only he can open the Water Ruins."""
        ram = bytearray(SAVED + SAVED_SIZE)
        for number in (0x26, 0x95):
            set_bit(ram, number)
        deliver(ram, [])
        self.assertFalse(flag(ram, 0x20))           # Guha not beaten yet: nothing changes
        self.assertTrue(flag(ram, 0x26))
        set_bit(ram, 0x99)
        deliver(ram, [])
        self.assertTrue(flag(ram, 0x20))
        self.assertFalse(flag(ram, 0x26) or flag(ram, 0x95))

    def test_units_set_their_marker(self) -> None:
        """Hover and the others do nothing without it."""
        for unit, number in UNIT_FLAGS.items():
            ram = bytearray(SAVED + SAVED_SIZE)
            deliver(ram, [unit])
            self.assertTrue(flag(ram, number))

    def test_full_bag_does_not_hold_up_units(self) -> None:
        ram = bytearray(SAVED + SAVED_SIZE)
        for slot in range(SLOTS):
            ram[BAG + 2 * slot], ram[BAG + 2 * slot + 1] = 0x40 + slot, 1
        flushex, waiting = 0xDD, 0x70
        self.assertIsNotNone(deliver(ram, [waiting, flushex]))
        self.assertTrue(flag(ram, flushex - FIRST_UNIT, UNITS) and flag(ram, UNIT_FLAGS[flushex]))
