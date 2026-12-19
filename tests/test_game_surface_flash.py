"""Check surface flash submission through the retail allocation wrapper."""
import random
import struct
import unittest
from pathlib import Path

ENTRY, WRAPPER, SP = 0x151AF6D4, 0x1513D668, 0x220000
ACTOR, OBJECT, SCRATCH = 0x180000, 0x190000, 0x110000
HEIGHT, COLOR, RANDOM, SAMPLE = 0x151AF5C0, 0x150CCD90, 0x150ADA20, 0x150ADA68
SUBMIT, COPY, SECOND = 0x1513D594, 0x10022EC0, 0x1514C678


def words(*values):
    return struct.pack('>' + 'I'*len(values), *values)


def bits(x):
    return struct.unpack('>I', struct.pack('>f', x))[0]


def fp(x):
    return struct.unpack('>f', struct.pack('>f', x))[0]


def cases():
    rng = random.Random(797)
    for i in range(512):
        side = [1, 2, 257, 0][i % 4]
        heading = rng.randrange(65536)
        tint, success = bool(i & 4), bool(i & 8)
        gate = i % 29
        draws = [rng.getrandbits(32) for _ in range(4)]
        samples = [fp(rng.random()) for _ in range(3)]
        xyz = [fp(rng.uniform(-200, 200)) for _ in range(3)]
        rgb = [fp(rng.uniform(0, 255)) for _ in range(3)]
        height = fp(rng.uniform(-500, 500))
        life = 88 + draws[0] % 61
        scale = fp(fp(fp(samples[0]*21) + 91)*fp(0.001))
        threshold = life - draws[2] % 6 - 8
        rate = fp(fp(fp(fp(samples[1]*40) + 51)*scale)*fp(0.001))
        angle = (heading >> 8) - (-10 if side == 1 else 10)
        size = fp(fp(samples[2]*17) + 29)
        yield (gate, side, heading, tint, success, draws, samples, xyz, rgb, height,
               life, scale, threshold, rate, angle, size)


class SurfaceFlashTests(unittest.TestCase):
    def test_surface_flash(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
            from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2
            from unicorn.mips_const import UC_MIPS_REG_PC, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = root/'build/conker.us.elf', root/'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local ELF and retail image")
        rom, elf = binary.read_bytes(), image.read_bytes()

        def linked(addr, n):
            offset = elf_slot_offset(elf, addr, n)
            return elf[offset:offset+n]

        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x240000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 4096)
        for addr, offset, n in [(ENTRY, 0x1DCB84, 1280), (WRAPPER, 0x16AB18, 148)]:
            code = linked(addr, n)
            self.assertEqual(code, rom[offset:offset+n])
            cpu.mem_write(addr, code)
        self.assertEqual(linked(0x8008A0B4 + 12*8, 8), words(ENTRY, 0xFFFFFFFF))
        cpu.mem_write(0xAA108, linked(0x800AA108, 8))

        def observe(u, pc, length, addr):
            reg = u.reg_read
            args = [reg(UC_MIPS_REG_A0+j) for j in range(4)]
            stack = reg(UC_MIPS_REG_SP)
            if addr == HEIGHT:
                self.assertEqual(args[1], ACTOR)
                self.assertEqual(args[3], side & 255)
                u.mem_write(args[0], words(*map(bits, xyz)))
                u.mem_write(args[2], words(bits(height)) + bytes(range(32)))
                u.reg_write(UC_MIPS_REG_V0, int(gate != 2))
            elif addr == COLOR:
                self.assertEqual(u.mem_read(SCRATCH, 4), words(bits(xyz[2])))
                for dest, value in zip(args[1:], rgb):
                    u.mem_write(dest, words(bits(value)))
            elif addr == RANDOM:
                u.reg_write(UC_MIPS_REG_V0, draws[events.count(RANDOM)])
            elif addr == SAMPLE:
                u.mem_write(SCRATCH+8, words(bits(samples[events.count(SAMPLE)])))
            elif addr == SUBMIT:
                args.extend(struct.unpack('>13I', u.mem_read(stack+16, 52)))
                self.assertEqual(args[2:10], [0, 22, 0, 0, angle & 0xFFFFFFFF, bits(500), bits(500), 0])
                self.assertEqual(args[11:], [0, 0, 1, 8, 255, 0])
                self.assertEqual(u.mem_read(args[10], 18), bytes(range(18)))
                color = list(map(int, rgb)) if tint else [255]*3
                self.assertEqual(u.mem_read(args[1], 40), struct.pack('>5h', *color, 180, 0)*4)
                data = u.mem_read(args[0], 72)
                self.assertEqual(data[0], 80)
                self.assertEqual(data[2:6], struct.pack('>hh', 0x2502, life))
                self.assertEqual(data[8:20], words(0, 0, 0xFFFFFFFF))
                self.assertEqual(data[20:64], words(*map(bits, [scale, scale, xyz[0], height, xyz[2],
                                                               0, 0, 0, 1, 1, 1])))
                self.assertEqual(data[64:], words(0x401C0001) + bytes([80+draws[1]%41, 255, 0, 6]))
                u.reg_write(UC_MIPS_REG_V0, OBJECT if success else 0)
            elif addr == COPY:
                self.assertEqual((args[0], args[2]), (OBJECT+0x128, 8))
                u.mem_write(args[0], bytes(u.mem_read(args[1], args[2])))
            elif addr == SECOND:
                self.assertEqual(u.mem_read(SCRATCH, 8), words(bits(xyz[0]), bits(xyz[1])))
                self.assertEqual(args[2:], [bits(xyz[2]), bits(size)])
                self.assertEqual(u.mem_read(stack+16, 32), words(0, 255, 5+draws[3]%11, 16, 0, 0, 0, 255))
            events.append(addr)

        for addr in [HEIGHT, COLOR, RANDOM, SAMPLE, SUBMIT, COPY, SECOND]:
            # Spill float arguments and reload the controlled sample in f0.
            cpu.mem_write(addr, words(0x3C080011, 0xE50C0000, 0xE50E0004, 0x03E00008, 0xC5000008))
            cpu.hook_add(UC_HOOK_CODE, observe, addr, addr+12, addr+12)
        for row in cases():
            gate, side, heading, tint, success, draws, samples, xyz, rgb, height = row[:10]
            life, scale, threshold, rate, angle, size = row[10:]
            events = []
            cpu.mem_write(ACTOR+0x1D4, words(0 if gate == 1 else 1))
            cpu.mem_write(ACTOR+0x7A, struct.pack('>H', heading))
            cpu.mem_write(0xBE9F0, words(20 if tint else 0))
            cpu.mem_write(OBJECT+0x124, b'X'*16)
            cpu.reg_write(UC_MIPS_REG_A0, 0 if gate == 0 else ACTOR)
            cpu.reg_write(UC_MIPS_REG_A1, side)
            cpu.reg_write(UC_MIPS_REG_A2, 99)
            cpu.reg_write(UC_MIPS_REG_SP, SP)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            cpu.emu_start(ENTRY, ENTRY+2048, count=600)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            expected = [HEIGHT] if gate >= 2 else []
            if gate > 2:
                if tint:
                    expected.append(COLOR)
                expected.extend([RANDOM, SAMPLE, RANDOM, RANDOM, SAMPLE, SUBMIT])
                if success:
                    expected.append(COPY)
                expected.extend([RANDOM, SAMPLE, SECOND])
            self.assertEqual(events, expected)
            result = cpu.mem_read(OBJECT+0x124, 16)
            if gate > 2 and success:
                self.assertEqual(result[:6], b'X'*4 + struct.pack('>h', threshold))
                self.assertEqual(result[8:], words(bits(rate)) + b'X'*4)
            else:
                self.assertEqual(result, b'X'*16)
