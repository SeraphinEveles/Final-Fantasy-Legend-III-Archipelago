from unittest import TestCase

from ..client import (BAG, FIRST_UNIT, GUEST, PARTY_SIZE, SAVED, SAVED_SIZE, SLOTS, UNIT_FLAGS, UNITS, deliver, flag,
                      return_borgin, set_bit)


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

    def test_bigger_bag(self) -> None:
        """Items go into slots 25 to 32 only if the game file has them."""
        for slots, fits in ((24, False), (32, True)):
            ram = bytearray(SAVED + SAVED_SIZE)
            for slot in range(32):
                ram[BAG + 2 * slot:BAG + 2 * slot + 2] = bytes([0x40 + slot, 1]) if slot < 24 else b"\xff\xff"
            self.assertEqual(deliver(ram, [0x70], slots) is None, fits)
            self.assertEqual(ram[BAG + 48], 0x70 if fits else 0xFF)

    def test_borgin_comes_back(self) -> None:
        borgin = bytes([0x41, 0, 0, 0x28]) + bytes(PARTY_SIZE - 4)
        ram = bytearray(SAVED + SAVED_SIZE)
        ram[GUEST + 3] = 0xFF
        self.assertFalse(return_borgin(ram, borgin))        # he has not joined yet
        set_bit(ram, 0x15)
        self.assertTrue(return_borgin(ram, borgin))
        self.assertEqual(ram[GUEST:GUEST + PARTY_SIZE], borgin)
        ram[GUEST + 5] = 1
        self.assertFalse(return_borgin(ram, borgin))        # there already: leave his HP alone
        ram[GUEST + 3] = 0xFF
        set_bit(ram, 0xC8)
        self.assertFalse(return_borgin(ram, borgin))        # the ending
