"""Exercise the actor transition loop, including the per-view fade callbacks."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle

ENTRY, BASE, STATE = 0x1507C8FC, 0x800CC2D0, 0x80020000
FADE, DONE, RESOLVE, ADVANCE = 0x1517EE40, 0x1517EFAC, 0x1507D4F8, 0x1507CD0C
COMMAND, STATUS, POSITION, VIEW = 0x1506160C, 0x150859AC, 0x1507E1D0, 0x1517F814
XYZ = (0x3f800000, 0xc0000000, 0x40400000)


class TransitionOracle(EffectOracle):
    def execute(self, word):
        rs, rt = (word >> 21) & 31, (word >> 16) & 31
        if word >> 26 == 32:
            addr = self.r[rs] + ((word & 65535) ^ 32768) - 32768
            self.r[rt] = ((self.get(addr, 1) ^ 128) - 128) & 0xffffffff
        elif word >> 26 == 0 and word & 63 == 4:
            self.r[(word >> 11) & 31] = (self.r[rt] << (self.r[rs] & 31)) & 0xffffffff
        else:
            super().execute(word)

    def record_call(self, target):
        counts = {FADE: 6, DONE: 1, RESOLVE: 1, ADVANCE: 1,
                  COMMAND: 5, STATUS: 2, POSITION: 4, VIEW: 5}
        self.calls.append((target, tuple(self.arguments(counts[target]))))

    def hook(self, target):
        _, args = self.calls[-1]
        if target == POSITION:
            for p, value in zip(args[1:], XYZ):
                self.put(p, value, 4)
        if target == ADVANCE:
            self.put(STATE + 0x120, 3, 1)
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = self.response


def simulate(words, slot, player, state, ticks, flags, response):
    actor = BASE + 812 * slot
    mem = {}

    def put(addr, value, size=4):
        mem.update(enumerate(value.to_bytes(size, 'big'), addr))

    for index in range(slot):
        put(BASE + 812*index + 796, 0)
    put(actor+796, STATE)
    put(actor+7, 255, 1)
    put(STATE+132, flags & 1, 1)
    put(STATE+288, state, 1)
    put(STATE+290, 0, 1)
    put(STATE+292, ticks & 1, 2)
    put(STATE+294, ticks, 2)
    put(0x800BEAC0, flags >> 5, 1)
    put(0x8008FD8C, slot+1, 1)
    put(0x80082FA0, slot if player else 0xffffffff)
    put(0x800BE616, (flags >> 1) & 1, 1)
    put(0x800D18A2, (1 << slot) if flags & 4 else 0, 2)
    put(0x800BE9E4, 2)
    put(0x800BE710+2*slot, 32768 if flags & 8 else 0, 2)
    put(0x8008FDBC, 129 if flags & 16 else 1, 2)
    cpu = TransitionOracle(words, mem, phase=0, entry=ENTRY, arguments=())
    cpu.response = response
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.run()
    return (cpu.get(STATE+288, 1), cpu.get(STATE+290, 1), cpu.get(STATE+292, 2),
            cpu.get(STATE+294, 2), cpu.get(0x8008FDBC, 2),
            tuple((t, a[:1] if t == POSITION else a) for t, a in cpu.calls))


def fixtures():
    return product((0, 3), (0, 1), (0, 1, 2, 5, 7, 9, 10, 11, 12),
                   (0, 159, 178, 179, 32767, 65535), (0, 1, 2, 6, 8, 16, 48), (0, 2))


def expected(slot, player, state, ticks, flags, response):
    actor = BASE + 812 * slot
    delay, ready = ticks & 1, 0
    calls = []
    if flags & 32:
        return state, ready, delay, ticks, 129, ()
    if state == 0:
        ticks = 0
    elif state != 1:
        if player and flags & 6 == 6:
            state, delay = 2, 60
        if state == 11 and player:
            calls.append((FADE, (0, 0, 0, 15, 1, slot)))
            state = 12
        elif state == 12 and player:
            calls.append((DONE, (slot,)))
            if response:
                calls.append((RESOLVE, (slot,)))
        elif state == 11:
            calls.append((RESOLVE, (slot,)))
        else:
            count = player or state != 2
            if state == 2 or (player and state == 7):
                if delay:
                    delay = (delay - 2) & 65535
                elif not player:
                    state = 7
                elif state == 2:
                    state = 3
                    calls.append((ADVANCE, (actor,)))
                else:
                    state = 8
                    calls.append((COMMAND, (actor, 2, 0, 60, 0)))
            if count:
                ticks = (ticks + 2) & 65535
                elapsed = (ticks ^ 32768) - 32768
                if player:
                    if flags & 8 or flags & 3 == 2:
                        ready = 1
                    else:
                        calls.append((STATUS, (slot, 3)))
                        ready = int(response < 2 or (flags & 1 and elapsed > 180))
                    if flags & 16:
                        ready = 0
                    calls.extend(((POSITION, (actor,)), (VIEW, (0, *XYZ, slot))))
                    if ready and state == 5:
                        state = 6
                    if state == 9:
                        calls.append((RESOLVE, (slot,)))
                else:
                    if elapsed > 160:
                        calls.append((COMMAND, (actor, 2, 0, 60, 0)))
                    if elapsed > 180 and state != 10:
                        calls.append((RESOLVE, (slot,)))
    return state, ready, delay, ticks, 1, tuple(calls)


class TransitionTests(unittest.TestCase):
    def test_actor_transitions(self):
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1040)
        code = elf[start:start+1040]
        self.assertEqual(code, binary.read_bytes()[0xA9DAC:0xAA1BC])
        words = struct.unpack(">260I", code)
        for case in fixtures():
            with self.subTest(case=case):
                self.assertEqual(simulate(words, *case), expected(*case))
