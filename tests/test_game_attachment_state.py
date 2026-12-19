"""Check the linked actor callback, animation transitions and effect latches."""
import random
import struct
import unittest
from pathlib import Path

ENTRY, SP, ACTOR = 0x15054A94, 0x220000, 0x180000
TABLE, INPUT = 0x800CC2D0, 0x800BE728
ANIM, OTHER, PLAYER, PADS, PAD = 0x181000, 0x182000, 0x183000, 0x184000, 0x185000
REMOVE, TIMER, CHANGE, DETACH = 0x15060F28, 0x15188810, 0x1505E650, 0x15054A5C
START, STOP, FOLLOW, ENABLE, DISABLE = 0x15083568, 0x150836CC, 0x1507C324, 0x151026BC, 0x151027E8
ARITY = {REMOVE: 2, TIMER: 3, CHANGE: 7, DETACH: 2, START: 4, STOP: 2, FOLLOW: 2, ENABLE: 6, DISABLE: 1}
ONE = 0x3F800000


def pack(*values):
    return struct.pack('>' + 'I'*len(values), *values)


def cases():
    rng = random.Random(796)
    actions = {29: (196, 199, 57), 110: (251, 252, 81), 47: (712, 713, 81)}
    for i in range(4096):
        kind = (29, 110, 47, 65)[i % 4] if i % 37 else 0
        idle, trigger, effect = actions.get(kind, (0, 0, 0))
        slot = rng.randrange(6)
        owner = TABLE + slot*812
        state = rng.choice([0, 0, 1, 2])
        action = rng.choice([72, 75, 75, 1] if kind == 65 else
                            [trigger, trigger, trigger, idle, 198, 266, 266, 42])
        frame = rng.choice([0, 5.999, 6, 10.999, 11, 12])
        latch, enabled = rng.randrange(2), rng.randrange(2)
        mode = rng.choice([18, 24, 65, 1])
        held, extra, gate, flag, pad = [rng.randrange(2) for _ in range(5)]
        timer = rng.choice([-1, 0, 0, 1])
        invalid = i % 43
        row = (kind, slot, state, action, frame, latch, enabled, mode, held, extra, gate, flag, pad, timer, invalid)
        calls = []
        if invalid > 2 and kind == 65:
            if action not in (72, 75):
                calls.append((REMOVE, ACTOR, 0))
            elif state == 0:
                if frame == 0:
                    calls.append((TIMER, ACTOR, 100, 0))
                if action == 75:
                    calls.append((CHANGE, ACTOR, 1, ONE, 0x40400000, 0, 0, 0))
            elif state == 1 and frame >= 11:
                calls.append((REMOVE, ACTOR, 0))
        elif invalid > 2 and kind in actions:
            if invalid in (3, 4, 5) or (invalid == 6 and kind == 29) or (mode == 1 and not held):
                calls.append((DETACH, ACTOR, owner))
            else:
                if action == trigger and not latch and 6 <= frame < 11:
                    latch = 1
                    calls.append((START, ACTOR, effect, ONE, 0))
                elif latch and (action != trigger or frame >= 11):
                    latch = 0
                    calls.append((STOP, ACTOR, effect))
                target = {idle: 0, trigger: 2, 198: 3}.get(action, 1)
                calls.append((CHANGE, ACTOR, target, ONE, 0, 0, 0, 0))
                if target != 1:
                    calls.append((FOLLOW, ACTOR, owner))
                active = mode == 18 or (extra and (gate or slot >= 4 or pad))
                wanted = int(action == 266 and timer <= 0 and active and flag)
                if wanted != enabled:
                    enabled = wanted
                    calls.append((ENABLE, owner, 0xFFFFFFFF, 3, 1, 255, 1) if wanted else (DISABLE, owner))
        yield row, calls, latch, enabled


class AttachmentTests(unittest.TestCase):
    def test_attachment(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
            from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_S0
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = root/'build/conker.us.elf', root/'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local ELF and retail image")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        rom, elf = binary.read_bytes(), image.read_bytes()
        pos = elf_slot_offset(elf, ENTRY, 1248)
        code = elf[pos:pos+1248]
        self.assertEqual(code, rom[0x81F44:0x82424])
        pos = elf_slot_offset(elf, 0x80086084, 4)
        self.assertEqual(elf[pos:pos+4], pack(ENTRY))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x240000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(INPUT & 0x1FFFFFFF, pack(PADS))

        def observe(cpu, addr, size, n):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            if n > 4:
                args.extend(struct.unpack('>3I', cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP)+16, 12)))
            calls.append((addr, *args[:n]))

        for addr, n in ARITY.items():
            u.mem_write(addr, pack(0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, observe, n, addr, addr)
        # Enter the retail dispatch window after its 0x200 skip gate.
        dispatch = 0x1504AB10
        u.mem_write(dispatch, rom[0x77FC0:0x77FE4])
        u.mem_write(0x86084, pack(ENTRY))
        seen = set()
        for row, expected, final, on in cases():
            kind, slot, state, action, frame, latch, enabled, mode, held, extra, gate, flag, pad, timer, invalid = row
            actor, owner, player = bytearray(812), bytearray(812), bytearray(512)
            actor[:4] = pack(28)
            actor[4], actor[101] = kind, slot+1 if invalid != 1 else 0
            struct.pack_into('>H', actor, 132, state)
            struct.pack_into('>I', actor, 720, ANIM if invalid != 0 else 0)
            struct.pack_into('>II', actor, 740, latch, enabled)
            owner[101], owner[458], owner[316], owner[260] = invalid == 3, invalid != 4, invalid == 5, invalid == 6
            struct.pack_into('>H', owner, 132, action)
            struct.pack_into('>I', owner, 720, OTHER if invalid != 2 else 0)
            struct.pack_into('>I', owner, 796, PLAYER)
            player[120], player[282], player[407], player[132], player[138] = mode, held*3, extra, gate, flag*32
            u.mem_write(ACTOR, bytes(actor))
            u.mem_write((TABLE & 0x1FFFFFFF)+slot*812, bytes(owner))
            u.mem_write(PLAYER, bytes(player))
            u.mem_write(ANIM+8, struct.pack('>f', frame))
            u.mem_write(ANIM+24, struct.pack('>f', 12))
            u.mem_write(OTHER+8, struct.pack('>f', frame))
            u.mem_write(OTHER+60, struct.pack('>h', timer))
            u.mem_write(PADS+slot*4, pack(PAD))
            u.mem_write(PAD, struct.pack('>H', pad*16))
            calls = []
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.reg_write(UC_MIPS_REG_S0, ACTOR)
            u.reg_write(UC_MIPS_REG_A0, 0)
            u.emu_start(dispatch, dispatch+36, count=500)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), dispatch+36)
            self.assertEqual(u.reg_read(UC_MIPS_REG_RA), dispatch+36)
            self.assertEqual(u.reg_read(UC_MIPS_REG_S0), ACTOR)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(calls, expected, row)
            seen.update(c[0] for c in calls)
            struct.pack_into('>II', actor, 740, final, on)
            self.assertEqual(u.mem_read(ACTOR, 812), actor, row)
        self.assertEqual(seen, set(ARITY))
