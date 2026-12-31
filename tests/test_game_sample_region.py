"""Exercise the region sampler with controlled counter, RNG and trig helpers."""
import math, random, shlex, struct, subprocess, tempfile, unittest
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
E, R, G, SP = (0x15008340, 0x120000, 0x110000, 0x180000)
SIN, COS, COUNT, RNG = (0x15047d60, 0x15047c00, 0x10024770, 0x150ada20)

def pack(*a):
    return struct.pack('>' + len(a) * 'I', *a)

def fp(x):
    return struct.unpack('>f', struct.pack('>f', x))[0]

class SampleRegionTests(unittest.TestCase):

    def test_sample_region(self):
        self.run_region()

    def test_raw_region(self):
        from tools.experiments.game_actor_state_tick_integration import symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        root = Path(__file__).resolve().parents[2] / 'conker'
        unit = 'src/game_357F0.c'
        target = 'build/' + unit + '.o'
        plan = subprocess.check_output(['make', '-n', '-W', unit, target], cwd=root, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if '/cc -c ' in line and f' -o {target}.compact ' in line]
        with tempfile.TemporaryDirectory() as td:
            obj = Path(td) / 'region.o'
            subprocess.run([*cmd[:-2], obj, cmd[-1]], cwd=root, check=True)
            raw, refs = payload(obj, 'func_15008340')
        fitted, linked = payload(root / target, 'func_15008340')
        self.assertEqual((len(raw), len(fitted), len(refs)), (1276, 1272, 36))
        self.assertEqual({i - (4 if i > 0x30 else 0): r for i, r in refs.items()}, linked)
        elf = (root / 'build/conker.us.elf').read_bytes()
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        words = list(bound_blob(raw, refs, symbols))
        self.assertEqual([i for i, word in enumerate(words) if word == 0x8FBF001C],
                         [150, 231, 314])
        self.run_region(pack(*words))
        # Remove the dispatch nop and compare every word outside the remaining
        # unsigned conversion and cosine argument schedules.
        self.assertEqual(words.pop(12), 0)
        self.assertEqual(words[9:12], [0x24010001, 0x322E0003, 0x11C0008B])
        words[9:12] = words[10:12] + words[9:10]
        for i in (155, 181, 236, 262):
            self.assertEqual(words[i+5], 0x3C014F80)
            words[i+3] -= 1
            words.insert(i, words.pop(i+5))
        for i in (173, 254):
            words[i], words[i+2] = words[i+2], words[i]
        self.assertEqual(tuple(words), tuple(bound_blob(fitted, linked, symbols)))
        with (root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x357F0)
            self.assertEqual(pack(*words, 0, 0), rom.read(1280))

    def run_region(self, raw=None):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_PC,
                                             UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0)
        except ImportError:
            self.skipTest('Requires Unicorn')
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires local ELF and retail image')
        rom = binary.read_bytes()
        elf = image.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos + size]
        code = read(E, 1280)
        self.assertEqual(code, rom[0x357f0:0x35cf0])
        self.assertEqual(read(0x80095b10, 36), rom[0x23a5d0:0x23a5f4])
        for offset in [0x398d8, 0x3a0b4, 0x3a45c, 0x3a988, 0x3aed8, 0x3b6c4]:
            self.assertEqual(rom[offset:offset + 4], pack(0xd4020d0))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_map(0x10024000, 4096)
        u.mem_write(E, code if raw is None else raw)
        u.mem_write(0x95b10, rom[0x23a5d0:0x23a5f4])

        # Trig stubs spill f12 and reload the controlled result into f0.
        def hook(u, addr, size, data):
            if data in (SIN, COS):
                ang = struct.unpack('>f', u.mem_read(G + 32, 4))[0]
                calls.append((data, ang))
                u.mem_write(G + 36, struct.pack('>f', (math.sin if data == SIN else math.cos)(ang)))
            else:
                calls.append((data, nums[len([v for v in calls if v[0] in (COUNT, RNG)])]))
                u.reg_write(UC_MIPS_REG_V0, calls[-1][1])
        for a in (SIN, COS, COUNT, RNG):
            isfp = a in (SIN, COS)
            u.mem_write(a, pack(0x3c080011, 0xe50c0020, 0x3e00008, 0xc5000024) if isfp else pack(0x3e00008, 0))
            u.hook_add(UC_HOOK_CODE, hook, a, a + 8 * isfp, a + 8 * isfp)
        rng = random.Random(795)
        for i in range(2048):
            calls = []
            mode = i % 4
            nums = [rng.getrandbits(32) for _ in range(4)]
            if i < 12:
                nums = [1, [0, 65535, 32768][i // 4]] * 2
            fields = [rng.randint(-32768, 32767) for _ in range(6)]
            if i < 12:
                fields = [-32768, 32767, 0, 32767, -32768, 0]
            x, y, z, r, h, d = fields
            heading = fp(rng.uniform(-720, 720))
            inputs = struct.pack('>6h4xfBB2x', *fields, heading, 170, i & 255)
            u.mem_write(R, inputs)
            u.mem_write(G, b'\xcc' * 32)
            u.mem_write(SP + 16, pack(G + 24))
            for reg, val in [(UC_MIPS_REG_SP, SP), (UC_MIPS_REG_RA, E + 2048), (UC_MIPS_REG_A0, R), (UC_MIPS_REG_A1, G),
                             (UC_MIPS_REG_A2, G + 8), (UC_MIPS_REG_A3, G + 16)]:
                u.reg_write(reg, val)
            u.emu_start(E, E + 2048, count=600)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), E + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(u.mem_read(R, 24), inputs)
            a, b = [fp((nums[j] * nums[j + 1] & 65535) * fp(1 / 65535)) for j in (0, 2)]
            expected = []
            if mode != 3:
                angle = fp(heading * fp(math.pi / 180)) if mode == 2 else fp((a + a) * fp(math.pi))
                sn = fp(math.sin(angle))
                cs = fp(math.cos(angle))
                trig = [(SIN, angle), (COS, angle)]
                rand = list(zip([COUNT, RNG] * 2, nums))
                expected = trig + rand if mode == 2 else rand[:2] + trig + rand[2:]
                if mode == 2:
                    dx = fp(fp(a * (2 * r)) - r)
                    dz = fp(fp(b * (2 * d)) - d)
                    x = fp(x + fp(fp(dx * cs) + fp(dz * sn)))
                    z = fp(z + fp(fp(dz * cs) - fp(dx * sn)))
                else:
                    radius = fp(b * r)
                    x = fp(x + fp(radius * cs))
                    z = fp(z - fp(radius * sn))
            self.assertEqual(calls, expected, i)
            vals = (x, z, y + (r if mode == 1 else h), y - (h if mode == 3 else r if mode == 1 else 0))
            out = b''.join((struct.pack('>f', v) + b'\xcc' * 4 for v in vals))
            self.assertEqual(u.mem_read(G, 32), out, i)
