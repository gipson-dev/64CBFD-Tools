"""Check raw IDO layouts and the retail schedule for the actor dimension switch."""
import hashlib
from pathlib import Path
import struct
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'conker/src/game/generated_A9260.c'
OUT = ROOT / 'conker/build/game-dimension-switch-1507c3e0-study'
NAME = 'func_1507C3E0'
ENTRY = 0x1507C3E0
TABLE = 0x8009B4A0
BOUND_HASH = 'fe948a662ad04128fc0b200bfbe95e4487e2e2067455f71f3bcf09e473ba82b4'
ROM_TABLE = 0x2275E0 + TABLE - 0x80082B20
SITES = (0x1503625C, 0x1503A538, 0x15044680, 0x1505CDCC, 0x1507C3AC,
         0x15085618, 0x150AB2BC, 0x1511A194, 0x1511E4C8, 0x15124E64,
         0x1512A3EC, 0x151C8850, 0x151D4220)
HEIGHT_CALLER = 0x15044660


def rom_offset(pc):
    return pc - 0x15000000 + 0x2D4B0

CANDIDATE = r"""
void func_1507C3E0(struct127 *arg0, u16 *arg1, u16 *arg2, u16 *arg3) {
    enum { CLEAR_SLOT = 11, BASE_RADIUS = 24, HEIGHT = 25 };
    /* Keep the scratch clear and both published floats in their retail stack slots. */
    volatile f32 dims[26];
    f32 height;
    DimensionStateA9260 *state;
    DimensionCameraA9260 *camera;

    f32 radius;
    s32 scaled = 1;
    u16 *volatile baseOutput = arg2;

    dims[CLEAR_SLOT] = 0.0f;
    if (arg0->interaction_state == 0) {
        radius = dims[BASE_RADIUS] = 60.0f;
        dims[HEIGHT] = 180.0f;
        goto publish;
    }
    if (arg0->interaction_state == 0x2D) {
        camera = (DimensionCameraA9260 *)arg0->camera;
        height = camera->unk960;
        radius = camera->unk95C;
        dims[HEIGHT] = height;
        dims[BASE_RADIUS] = radius;
        goto publish;
    }
    if (arg0->interaction_state == 4) {
        height = (f32)arg0->unkE6 * 6.0f;
        radius = (f32)arg0->unkE4 * 3.0f;
        dims[HEIGHT] = height;
        dims[BASE_RADIUS] = radius;
        goto publish;
    }
    if (arg0->interaction_state == 0x2C) {
        radius = dims[BASE_RADIUS] = 80.0f;
        dims[HEIGHT] = 160.0f;
        goto publish;
    }
    if (arg0->unk5 == 5) {
        height = (f32)arg0->unkE6 + (f32)arg0->unkE6;
        radius = (f32)arg0->unkE4;
        dims[BASE_RADIUS] = radius;
        dims[HEIGHT] = height;
        goto publish;
    }

    switch (arg0->id) {
    case 0x00:
    case 0x01:
    case 0x02:
    case 0x03:
    case 0x04:
    case 0x3B:
    case 0x75:
    case 0x80:
    case 0x82:
    case 0x88:
    case 0x90:
    case 0x96:
    case 0x98:
    case 0x9C:
    case 0x9D:
    case 0x9F:
    case 0xA0:
    case 0xB0:
    case 0xB1:
    case 0xB2:
    case 0xB4:
        state = (DimensionStateA9260 *)arg0->unk31C;
        if ((state != NULL) && (state->unk4 != 0)) {
            radius = dims[BASE_RADIUS] = 60.0f;
            height = 80.0f;
        } else if ((state != NULL) && (state->unk17 != 0)) {
            radius = dims[BASE_RADIUS] = 70.0f;
            height = 300.0f;
        } else if (arg0->in_water != 0) {
            /* IDO keeps the integer and float assignments in separate registers. */
            height = 180.0f;
            dims[BASE_RADIUS] = 90;
            radius = 90.0f;
        } else {
            radius = dims[BASE_RADIUS] = 60.0f;
            height = 180.0f;
            if (state != NULL) {
                camera = (DimensionCameraA9260 *)arg0->camera;
                if (((camera != NULL) && (camera->unk73C != 0)) ||
                    (state->unk197 != 0) || (state->unk1B3 != 0)) {
                    /* Both radii double from 60 without reloading the stack slot. */
                    dims[BASE_RADIUS] = radius + radius;
                    radius += 60.0f;
                }
                height += (f32)state->unk1A6;
            }
        }
        if ((state != NULL) && ((state->unk4E & 0xF) == 1) &&
            (state->unk4F == 0) && (arg0->xz_velocity < 40.0f)) {
            radius = dims[BASE_RADIUS] = 110.0f;
            height = 500.0f;
        }
        break;
    case 0x25: case 0x2E:
        height = 70.0f;
        dims[BASE_RADIUS] = 90;
        radius = 90.0f;
        break;
    case 0x36:
        height = D_8009B688;
        dims[BASE_RADIUS] = 90;
        radius = 90.0f;
        break;
    case 0x9A:
        radius = dims[BASE_RADIUS] = 45.0f;
        height = 60.0f;
        scaled = 0;
        break;
    case 0xAC:
        radius = dims[BASE_RADIUS] = 30.0f;
        height = 90.0f;
        scaled = 0;
        break;
    case 0x89: case 0xBA:
        radius = dims[BASE_RADIUS] = 30.0f;
        height = 60.0f;
        scaled = 0;
        break;
    case 0x53:
        if (D_800BE616 != 0) {
            radius = dims[BASE_RADIUS] = 150.0f;
            height = 300.0f;
        } else {
            height = 250.0f;
            dims[BASE_RADIUS] = 90;
            radius = 90.0f;
        }
        break;
    default:
        height = (f32)arg0->unkE6 + (f32)arg0->unkE6;
        radius = dims[BASE_RADIUS] = (f32)arg0->unkE4;
        scaled = 0;
    }

    if ((arg0->unk13C >= 101) &&
        (D_800B85A4[arg0->unk13C * 0x32C] == 0x13)) {
        radius += 120.0f * arg0->xz_scale;
        height += 100.0f * arg0->y_scale;
    }
    dims[HEIGHT] = height;
    if (scaled) {
        f32 xz = arg0->xz_scale;
        f32 y = arg0->y_scale;
        f32 base = dims[BASE_RADIUS];
        dims[HEIGHT] = height * y;
        dims[BASE_RADIUS] = base * xz;
        radius *= xz;
    }

publish:
    {
        u16 *volatile heightOutput = arg1;
        u16 **radiusOutput = &arg3;
        if (heightOutput != NULL) {
            *heightOutput = (u16)(s32)dims[HEIGHT];
        }
        if (baseOutput != NULL) {
            *baseOutput = (u16)(s32)dims[BASE_RADIUS];
        }
        if (*radiusOutput != NULL) {
            **radiusOutput = (u16)(s32)radius;
        }
    }
}""".strip()


STORE_HASH = '9d66afbbf094b342437d9297d901bb92afb610157c626a53838d4347c8124187'


def store_candidate():
    """Keep all three stores aligned while testing direct stack-relative floats."""
    prefix = CANDIDATE.split('publish:')[0]
    start = prefix.index('    enum {')
    end = prefix.index('    f32 height;', start)
    prefix = prefix[:start] + """    /* Experimental IDO layout only. Preserve sp+0x9C, 0x98 and 0x64. */
    volatile f32 publishedHeight, baseRadius;
    u8 gap[48];
    volatile f32 clear[1];
    u8 reserved[36];
""" + prefix[end:]
    prefix = prefix.replace('u16 *volatile baseOutput = arg2;', 'u16 *radiusAddress = arg3;')
    prefix = prefix.replace('dims[CLEAR_SLOT]', 'clear[0]').replace(
        'dims[HEIGHT]', 'publishedHeight').replace('dims[BASE_RADIUS]', 'baseRadius')
    return prefix + """publish:
    {
        u16 **heightOutput = &arg1;
        u16 **baseOutput = &arg2;
        u16 **radiusOutput = &arg3;
        if (*heightOutput != NULL) **heightOutput = (u16)(s32)publishedHeight;
        if (*baseOutput != NULL) **baseOutput = (u16)(s32)baseRadius;
        if (*radiusOutput != NULL) *radiusAddress = (u16)(s32)radius;
    }
}"""


def output_candidate():
    """Isolate the output branch placement without replacing the closer register match."""
    prefix = CANDIDATE.split('publish:')[0]
    prefix = prefix.replace('CLEAR_SLOT = 11, BASE_RADIUS = 24, HEIGHT = 25',
                            'CLEAR_SLOT = 9, BASE_RADIUS = 22, HEIGHT = 23')
    prefix = prefix.replace('dims[26]', 'dims[24]').replace(
        'u16 *volatile baseOutput = arg2;', 'u16 *heightAddress = arg1;')
    return prefix + """publish:
    {
        u16 **heightOutput = &arg1;
        u16 **baseOutput = &arg2;
        u16 **radiusOutput = &arg3;
        if (*heightOutput != NULL) *heightAddress = (u16)(s32)dims[HEIGHT];
        if (*baseOutput != NULL) **baseOutput = (u16)(s32)dims[BASE_RADIUS];
        {
            u16 *volatile expanded = *radiusOutput;
            if (expanded != NULL) *expanded = (u16)(s32)radius;
        }
    }
}"""


OUTPUT_HASH = '6b8b8d2fa7da7fef3e8bff2771b0c69ad1bd6bf9b52e65315c7700d492adc270'


def proposed(source, candidate=None):
    signature = CANDIDATE.split(' {', 1)[0]
    if source.count(signature) != 2 or source.count(signature + ';') != 1:
        raise ValueError('Unexpected dimension helper declaration or definition')
    start = source.index(signature + ' {')
    end = source.index('\n}', start) + 2
    return source[:start] + (CANDIDATE if candidate is None else candidate) + source[end:]


class DimensionLayout(unittest.TestCase):
    def test_retail_switch_tables(self):
        self.check_layout(CANDIDATE, OUT, BOUND_HASH)

    def test_store_layout(self):
        self.check_layout(store_candidate(), OUT / 'stores', STORE_HASH)

    def test_z_guest_stores(self):
        self.check_guest(OUT / 'stores', STORE_HASH)

    def test_output_branch_layout(self):
        self.check_layout(output_candidate(), OUT / 'outputs', OUTPUT_HASH)

    def check_layout(self, candidate, out, digest):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.pad_generated_object import parse_object
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset

        out.mkdir(parents=True, exist_ok=True)
        original = SOURCE.read_bytes()
        source = original.decode().replace('\r\n', '\n')
        control, _ = compile_owner(ROOT, out, source, 'control')
        obj, _ = compile_owner(ROOT, out, proposed(source, candidate), 'trial')
        self.assertGreater(same_functions(control, obj, (NAME,)), 0)
        text, functions, relocations = parse_object(obj)
        start = functions[NAME]['value']
        size = functions[NAME]['size']
        stores = digest == STORE_HASH
        self.assertEqual(size, (314 if stores else 317) * 4)
        body = bytearray(text[start:start + size])
        self.assertEqual(body[:4], bytes.fromhex('27bdff60'))
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        elf = (ROOT / 'conker/build/conker.us.elf').read_bytes()
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))
        self.assertEqual(tuple(pc for pc in range(0x15000000, 0x15200000, 4)
                               if rom.startswith(jal, rom_offset(pc))), SITES)
        for pc, span in [(p, 8) for p in SITES] + [(HEIGHT_CALLER, 0x270)]:
            pos = elf_slot_offset(elf, pc, span)
            self.assertEqual(elf[pos:pos + span], rom[rom_offset(pc):rom_offset(pc) + span])
        caller = elf_slot_offset(elf, ENTRY - 0x70, 0x70)
        self.assertEqual(elf[caller:caller + 0x70], rom[0xA9820:0xA9890])
        data = subprocess.check_output(['mips-linux-gnu-objcopy', '-O', 'binary',
                                        '--only-section=.rodata', str(obj), '/dev/stdout'])
        offsets = struct.unpack_from('>122I', data)
        targets = [ENTRY + offset - start for offset in offsets]
        self.assertEqual(sorted(set(targets)), [ENTRY + 4 * i for i in
                         (101, 189, 196, 203, 210, 217, 224, 241)])
        self.assertEqual(struct.pack('>122I', *targets), rom[ROM_TABLE:ROM_TABLE + 488])

        # Bind the three original table loads and three named global references.
        refs = {p - start: v for p, v in relocations.items() if start <= p < start + size}
        expected = {}
        for hi, lo, symbol, addend in (
                (77, 79, '.rodata', 0), (88, 90, '.rodata', 280), (96, 98, '.rodata', 468),
                (196, 197, 'D_8009B688', 0), (224, 225, 'D_800BE616', 0),
                (251, 264, 'D_800B85A4', 0)):
            address = (TABLE if symbol == '.rodata' else int(symbol[2:], 16)) + addend
            for index, kind, raw, bound in ((hi, 'HI16', 0, (address + 0x8000) >> 16),
                                             (lo, 'LO16', addend, address & 0xFFFF)):
                expected[index * 4] = [('R_MIPS_' + kind, symbol)]
                self.assertEqual(struct.unpack_from('>H', body, index * 4 + 2)[0], raw)
                struct.pack_into('>H', body, index * 4 + 2, bound)
        self.assertEqual(refs, expected)
        if digest == BOUND_HASH:
            from tools.tests.game_dimension_1507c3e0_schedule import schedule
            scheduled = schedule(body)
            self.assertEqual(scheduled, rom[0xA9890:0xA9D84])
            self.assertEqual(scheduled + bytes(12), rom[0xA9890:0xA9D90])
            if ',func_1507C3E0,' in (ROOT / 'conker/retail_word_patches.us.csv').read_text():
                self.assertIn(CANDIDATE.strip(), source)
                pos = elf_slot_offset(elf, ENTRY, 1280)
                self.assertEqual(elf[pos:pos + 1280], scheduled + bytes(12))
        retail = struct.unpack_from('>317I', rom, 0xA9890)
        words = struct.unpack(f'>{size // 4}I', body)
        outputs = digest == OUTPUT_HASH
        expected = 105 if stores else (92 if outputs else 131)
        self.assertEqual(sum(x == y for x, y in zip(retail, words)), expected)
        if stores:
            scratch, displacement = 29, 0
            self.assertEqual(words[6:8], (0x27AE0064, 0xE5C40000))
            self.assertEqual([i for i, w in enumerate(words) if w >> 26 == 0x29],
                             [296, 304, 311])
            self.assertEqual(words[-2:], (0x03E00008, 0x27BD00A0))
        else:
            base_index, scratch = (2, 7) if outputs else (4, 8)
            self.assertEqual(words[base_index] >> 16, 0x27A0 | scratch)
            displacement = words[base_index] & 0xFFFF
        # These four paths transfer 90.0f to two different FPRs and store
        # the first one in the branch delay slot at sp + 0x98.
        for index in (131, 192, 199, 237):
            self.assertEqual(words[index - 1], 0x3C0142B4)
            for pos in (index, index + 1):
                self.assertEqual(words[pos] & 0xFFFF07FF, 0x44810000)
            first = words[index] >> 11 & 31
            self.assertNotEqual(first, words[index + 1] >> 11 & 31)
            self.assertEqual(words[index + 2], retail[index + 2])
            store = words[index + 3]
            self.assertEqual(store >> 16, 0xE400 | scratch << 5 | first)
            self.assertEqual(displacement + (store & 0xFFFF), 0x98)

        # Camera and state 4 publish height first. Type 5 reverses the
        # stores, but still reads the signed height before the radius.
        if stores:
            self.assertEqual(words[60:62], (0x848800E6, 0x848900E4))
        elif outputs:
            self.assertEqual(words[60:62], (0x849900E6, 0x848800E4))
        else:
            self.assertEqual(words[60:62], retail[60:62])
        for code, reg, offset in ((retail, 29, 0), (words, scratch, displacement)):
            for index, field in ((23, 0x960), (24, 0x95C)):
                self.assertEqual(code[index] >> 26, 0x31)  # lwc1
                self.assertEqual(code[index] & 0xFFFF, field)
            for index, load, slot in ((25, 23, 0x9C), (27, 24, 0x98),
                                      (44, 23, 0x9C), (46, 24, 0x98),
                                      (67, 24, 0x98), (69, 23, 0x9C)):
                fpr = (code[load] >> 16) & 31
                self.assertEqual(code[index], 0xE4000000 | reg << 21 | fpr << 16 | (slot - offset))

        # The scaled path reads each scale once. Both radii consume the
        # same horizontal scale register, even when the attachment is active.
        for code, base_reg, offset in ((retail, 29, 0), (words, scratch, displacement)):
            for index, reg, disp in ((279, 4, 0x150), (280, 4, 0x14C),
                                     (281, base_reg, 0x98 - offset)):
                self.assertEqual(code[index] & 0xFFE0FFFF, 0xC4000000 | reg << 21 | disp)
            self.assertEqual(code[283], 0)
            for index, scale in ((282, 279), (284, 280), (286, 280)):
                self.assertEqual(code[index] & 0xFFE0003F, 0x46000002)  # mul.s
                self.assertEqual(code[index] >> 16 & 31, code[scale] >> 16 & 31)
            self.assertEqual(code[284] >> 11 & 31, code[281] >> 16 & 31)
            self.assertEqual(code[286] >> 11 & 31, code[286] >> 6 & 31)
            self.assertEqual(code[288], 0xE4000000 | base_reg << 21 |
                             (code[284] >> 6 & 31) << 16 | (0x98 - offset))

        # Compare branch locations, primary opcodes and targets independently
        # of the remaining register allocation differences.
        def branches(body):
            return {(i, w >> 26, i + 1 + struct.unpack('>h', struct.pack('>H', w & 0xFFFF))[0])
                    for i, w in enumerate(body)
                    if w >> 26 in (1, 4, 5, 6, 7, 20, 21, 22, 23) or w >> 21 == 0x228}

        expected_branches = branches(retail)
        actual_branches = branches(words)
        self.assertEqual({i for i, _, _ in expected_branches - actual_branches},
                         {287, 306} if outputs or stores else {287, 290, 298, 306})
        self.assertEqual({i for i, _, _ in actual_branches - expected_branches},
                         {306} if stores else ({308} if outputs else {291, 300, 309}))
        if outputs or stores:
            # Taken branches fetch the next pointer even when this destination is NULL.
            for index, dst, offset in ((290, 298, 168), (298, 306, 172)):
                self.assertIn((index, 20, dst), actual_branches)
                self.assertEqual(words[index + 1], words[dst - 1])
                self.assertEqual(words[index + 1] & 0xFFE0FFFF, 0x8FA00000 | offset)
                self.assertEqual(words[dst - 2] >> 26, 0x29)  # sh
        # The camera and two state flags share a radius-doubling path.
        for index, target in ((140, 166), (144, 150), (147, 156), (150, 156), (153, 159)):
            self.assertEqual(words[index] & 0xFC00FFFF, retail[index] & 0xFC00FFFF)
            self.assertEqual(index + 1 + (words[index] & 0xFFFF), target)
        # The two taken delay slots and the fallthrough compute the same sum.
        # A second add feeds the expanded radius before the base store.
        for code in (retail, words):
            self.assertEqual(code[148], code[155])
            self.assertEqual(code[151], code[155])
            for insn in code[155:157]:
                self.assertEqual(insn & 0xFFE0003F, 0x46000000)
                self.assertEqual((insn >> 16) & 31, (insn >> 11) & 31)
            self.assertEqual(code[155] >> 11, code[156] >> 11)
            self.assertNotEqual(code[155], code[156])
            self.assertEqual(code[157], 0xE7A00098 | ((code[155] >> 6) & 31) << 16)
        # Five early exits and the unscaled path converge at the retail output block.
        for index in (18, 26, 45, 54, 68, 277):
            self.assertEqual(words[index] >> 26, 4)
            self.assertEqual(index + 1 + (words[index] & 0xFFFF), 289)
            self.assertEqual(words[index] & 0xFC00FFFF, retail[index] & 0xFC00FFFF)
        self.assertEqual(hashlib.sha256(body).hexdigest(), digest)
        self.assertEqual(SOURCE.read_bytes(), original)
        (out / 'bound.bin').write_bytes(body)

    def test_z_guest_outputs(self):
        self.check_guest(OUT, BOUND_HASH)

    def test_z_guest_output_branches(self):
        self.check_guest(OUT / 'outputs', OUTPUT_HASH)

    def check_guest(self, out, digest):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Run this method with Unicorn after the IDO layout check')
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        candidate = (out / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(candidate).hexdigest(), digest)

        def execute(code):
            machine = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_MIPS32 | uc.UC_MODE_BIG_ENDIAN)
            machine.mem_map(0, 0x400000)
            machine.mem_map(0x15000000, 0x200000)
            machine.mem_write(0x82B20, rom[0x2275E0:0x2575E0])
            machine.mem_write(ENTRY, code)
            actor, camera, state = 0x80110000, 0x80120000, 0x80130000
            stack, stop = 0x80300000, 0x151FFF00

            def put(address, value, size=4):
                mask = (1 << (size * 8)) - 1
                machine.mem_write(address & 0xFFFFFF, (value & mask).to_bytes(size, 'big'))

            def put_float(address, value):
                machine.mem_write(address & 0xFFFFFF, struct.pack('>f', value))

            def run_case(omitted_mask=0):
                machine.reg_write(reg.UC_MIPS_REG_SP, stack)
                machine.reg_write(reg.UC_MIPS_REG_RA, stop)
                machine.reg_write(reg.UC_MIPS_REG_A0, actor)
                for n in range(3):
                    put(0x140000 + 2 * n, 0x5555, 2)
                    omitted = omitted_mask & (1 << n)
                    machine.reg_write(reg.UC_MIPS_REG_A1 + n, 0 if omitted else 0x80140000 + 2 * n)
                frame = (stack & 0xFFFFFF) - 160
                machine.mem_write(frame, b'\xCD' * 160)
                machine.emu_start(ENTRY, stop, count=500)
                self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_PC), stop)
                self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_SP), stack)
                self.assertEqual(machine.mem_read(frame + 0x64, 4), bytes(4))
                return frame

            entries = None
            visited = set()
            observed = set()

            def record_path(emu, address, size, data):
                index = (address - ENTRY) // 4
                if index == 0 and entries is not None:
                    entries.append(tuple(emu.reg_read(reg.UC_MIPS_REG_A0 + n) for n in range(4)))
                visited.add(index)
                if 101 <= index <= 139:
                    observed.add(index)

            machine.hook_add(uc.UC_HOOK_CODE, record_path,
                             begin=ENTRY, end=ENTRY + 316 * 4)

            scale_reads = []

            def observe_scale(emu, access, address, size, value, data):
                scale_reads.append((address - (actor & 0xFFFFFF), size))

            scale_hook = machine.hook_add(uc.UC_HOOK_MEM_READ, observe_scale,
                                          begin=0x11014C, end=0x110153)

            results = []
            for k in range(32):
                put(actor, (1, 0, 45, 4, 44, 1)[k - 26] if k >= 26 else 1)
                put(actor + 5, int(k == 31) * 5, 1)
                put(actor + 0x318, camera if k != 14 else 0)
                put(actor + 0x31C, state if k != 1 else 0)
                put(actor + 0xE6, -37 if k % 2 else 99, 2)
                put(actor + 0xE4, 40, 2)
                put(actor + 0xAD, k == 4, 1)
                put_float(actor + 0x3C, (20, 40, -1, 41)[k % 4])
                put_float(actor + 0x14C, 1.5 if k % 2 else 1)
                put_float(actor + 0x150, 0.75 if k % 3 else 1)
                index = (100, 101, 103, 102)[k % 4]
                put(actor + 0x13C, index, 1)
                put(0xB85A4 + 812 * index, 19 if k % 5 else 0, 1)
                put(camera + 0x73C, k == 5, 2)
                put_float(camera + 0x95C, 77.25)
                put_float(camera + 0x960, 88.75)
                put(state + 4, k == 2)
                for off, condition in ((0x17, 3), (0x197, 6), (0x1B3, 7), (0x4F, 12)):
                    put(state + off, k == condition, 1)
                put(state + 0x1A6, 23, 2)
                put(state + 0x4E, 17 if 8 <= k <= 12 else 0, 1)
                put(0xBE616, k % 2, 1)
                for subtype in range(256):
                    put(actor + 4, subtype, 1)
                    frame = run_case(k if 16 <= k < 24 else 0)
                    outputs = bytes(machine.mem_read(0x140000, 6))
                    dimensions = bytes(machine.mem_read(frame + 0x98, 8))
                    results.append((outputs, dimensions))
                if k == 1:
                    # A scaled attachment gives three distinct truncated results.
                    # Test every combination of NULL, shared and separate pointers.
                    from itertools import product
                    put(actor + 4, 0, 1)
                    shim = stop - 0x100
                    # ldc1 f20,0(sp) / jal helper / nop / j stop / sdc1 f20,8(sp)
                    machine.mem_write(shim, struct.pack('>5I', 0xD7B40000,
                                      0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF), 0,
                                      0x08000000 | ((stop >> 2) & 0x3FFFFFF), 0xF7B40008))
                    writes = []
                    def observe_output(emu, access, address, size, value, data):
                        writes.append((address & 0xFFFFFF, size, value & 0xFFFF))

                    hook = machine.hook_add(uc.UC_HOOK_MEM_WRITE, observe_output,
                                            begin=0x140000, end=0x140005)
                    for case, slots in enumerate(product(range(4), repeat=3)):
                        sentinel = struct.pack('>II', 0x40212345 + case, 0x41890123 - case)
                        machine.mem_write(stack & 0xFFFFFF, sentinel + bytes(8))
                        machine.mem_write(0x140000, b'\x55' * 6)
                        machine.reg_write(reg.UC_MIPS_REG_SP, stack)
                        machine.reg_write(reg.UC_MIPS_REG_A0, actor)
                        expected = []
                        result = [0x5555] * 3
                        for n, (slot, value) in enumerate(zip(slots, (191, 90, 360))):
                            pointer = 0x80140000 + 2 * (slot - 1) if slot else 0
                            machine.reg_write(reg.UC_MIPS_REG_A1 + n, pointer)
                            if slot:
                                expected.append((pointer & 0xFFFFFF, 2, value))
                                result[slot - 1] = value
                        scale_reads.clear()
                        writes.clear()
                        machine.emu_start(shim, stop, count=500)
                        self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_PC), stop)
                        self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_SP), stack)
                        self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_RA), shim + 12)
                        self.assertEqual(machine.mem_read((stack & 0xFFFFFF) + 8, 8), sentinel)
                        self.assertEqual(scale_reads, [(0x14C, 4), (0x150, 4),
                                                       (0x150, 4), (0x14C, 4)], slots)
                        self.assertEqual(writes, expected, slots)
                        self.assertEqual(machine.mem_read(0x140000, 6), struct.pack('>3H', *result))
                    machine.hook_del(hook)
                    machine.hook_del(scale_hook)
            # Isolate the three independent doubling triggers without attachment
            # or scale adjustments. A missing camera must suppress only its flag.
            put(actor, 1)
            put(actor + 4, 0, 1)
            put(actor + 5, 0, 1)
            put(actor + 0xAD, 0, 1)
            put(actor + 0x13C, 0, 1)
            put_float(actor + 0x14C, 1)
            put_float(actor + 0x150, 1)
            put(state + 4, 0)
            put(state + 0x17, 0, 1)
            put(state + 0x4E, 0, 1)
            for flags in range(32):
                has_state = bool(flags & 1)
                has_camera = bool(flags & 2)
                put(actor + 0x31C, state if has_state else 0)
                put(actor + 0x318, camera if has_camera else 0)
                put(camera + 0x73C, int(bool(flags & 4)), 2)
                put(state + 0x197, int(bool(flags & 8)), 1)
                put(state + 0x1B3, int(bool(flags & 16)), 1)
                doubled = has_state and ((has_camera and flags & 4) or flags & 24)
                radius = 120 if doubled else 60
                for extra in (0, 23, 0x8000, 0xFFFF):
                    put(state + 0x1A6, extra, 2)
                    height = 180 + (extra if has_state else 0)
                    frame = run_case()
                    self.assertEqual(machine.mem_read(frame + 0x98, 8),
                                     struct.pack('>ff', radius, height), (flags, extra))
                    self.assertEqual(machine.mem_read(0x140000, 6),
                                     struct.pack('>HHH', height & 0xFFFF, radius, radius), (flags, extra))
            # Verify priority when several state and water flags are active.
            # Trace a distinct instruction in each outcome, beyond the delay slots.
            put(state + 0x197, 0, 1)
            put(state + 0x1B3, 0, 1)
            put(state + 0x1A6, 0, 2)
            put(actor + 0x318, 0)
            for mask in range(32):
                present = bool(mask & 1)
                put(actor + 0x31C, state if present else 0)
                put(state + 4, int(bool(mask & 2)))
                put(state + 0x17, int(bool(mask & 4)), 1)
                put(actor + 0xAD, int(bool(mask & 8)), 1)
                put(state + 0x4E, 1 if mask & 16 else 0, 1)
                put(state + 0x4F, 0, 1)
                if present and mask & 2:
                    path, radius, height = 108, 60, 80
                elif present and mask & 4:
                    path, radius, height = 119, 70, 300
                elif mask & 8:
                    path, radius, height = 128, 90, 180
                else:
                    path, radius, height = 136, 60, 180
                for speed in (39.0, 40.0):
                    put_float(actor + 0x3C, speed)
                    observed.clear()
                    frame = run_case()
                    self.assertEqual(observed & {108, 119, 128, 136}, {path}, mask)
                    override = present and mask & 16 and speed < 40.0
                    r, h = (110, 500) if override else (radius, height)
                    self.assertEqual(machine.mem_read(frame + 0x98, 8), struct.pack('>ff', r, h))
                    self.assertEqual(machine.mem_read(0x140000, 6), struct.pack('>HHH', h, r, r))
            # Six duplicated instructions and the unsigned-conversion correction after
            # a zero-extending halfword load were not reached in these fixtures.
            self.assertEqual(set(range(314 if digest == STORE_HASH and code == candidate else 317)) - visited,
                             {28, 47, 70, 124, 135, 162, 163, 164, 235})
            # Execute the complete original list walker with sparse state pointers.
            caller = ENTRY - 0x70
            machine.mem_write(caller, rom[0xA9820:0xA9890])
            actors = 0x800CC2D0
            expected_rows = ((180, 60, 60), (160, 80, 80), (60, 45, 45), (140, 135, 135))
            entries = []

            for count in (-1, 0, 1, 2, 3, 4):
                for mask in range(16):
                    entries.clear()
                    put(0x8FD8C, count, 1)
                    expected_calls = []
                    expected_memory = []
                    for i, row in enumerate(expected_rows):
                        obj = actors + i * 0x32C
                        record = state + i * 0x400
                        put(obj, (0, 0x2C, 1, 1)[i])
                        put(obj + 4, (0, 0, 0x9A, 0x25)[i], 1)
                        put(obj + 5, 0, 1)
                        put(obj + 0x13C, 0, 1)
                        put_float(obj + 0x14C, 1.5)
                        put_float(obj + 0x150, 2.0)
                        put(obj + 0x31C, record if mask & (1 << i) else 0)
                        base = record + 0x114
                        machine.mem_write((base & 0xFFFFFF) - 2, b'\xA5' * 10)
                        active = i < count and mask & (1 << i)
                        if active:
                            expected_calls.append((obj, base, base + 2, base + 4))
                        payload = struct.pack('>HHH', *row) if active else b'\xA5' * 6
                        expected_memory.append(((base & 0xFFFFFF) - 2, b'\xA5' * 2 + payload + b'\xA5' * 2))
                    machine.reg_write(reg.UC_MIPS_REG_SP, stack)
                    machine.reg_write(reg.UC_MIPS_REG_RA, stop)
                    machine.reg_write(reg.UC_MIPS_REG_S0, 0x12345678)
                    machine.reg_write(reg.UC_MIPS_REG_S1, 0x23456789)
                    machine.emu_start(caller, stop, count=2500)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_PC), stop)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_SP), stack)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_RA), stop)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_S0), 0x12345678)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_S1), 0x23456789)
                    self.assertEqual(entries, expected_calls, (count, mask))
                    for address, expected in expected_memory:
                        self.assertEqual(machine.mem_read(address, 10), expected, (count, mask))
            # Exercise each real call and its delay slot with controlled live-ins.
            # Only the list and height callers run from entry through return.
            for pc in SITES:
                off = rom_offset(pc)
                machine.mem_write(pc, rom[off:off + 12])
                machine.ctl_remove_cache(pc, pc + 12)
                for interaction, h, r in ((0, 180, 60), (44, 160, 80)):
                    put(actor, interaction)
                    entries.clear()
                    output = state + 0x114
                    machine.mem_write(output & 0xFFFFFF, bytes(6))
                    machine.reg_write(reg.UC_MIPS_REG_SP, stack)
                    for n, arg in enumerate((actor, output, output + 2, output + 4)):
                        machine.reg_write(reg.UC_MIPS_REG_A0 + n, arg)
                    machine.reg_write(reg.UC_MIPS_REG_V0, state)
                    machine.reg_write(reg.UC_MIPS_REG_S0, actor)
                    machine.reg_write(reg.UC_MIPS_REG_S5, output + 4)
                    put(actor + 976, actor)
                    put(stack + 88, actor)
                    put(stack + 74, 0xFFFF, 2)
                    omitted = pc in (0x1505CDCC, 0x151D4220)
                    machine.emu_start(pc, pc + 8, count=500)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_PC), pc + 8)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_SP), stack)
                    radius_ptr = stack + 74 if pc == 0x1511A194 else output + 4
                    self.assertEqual(entries, [(actor, output, output + 2, 0 if omitted else radius_ptr)])
                    self.assertEqual(machine.mem_read(output & 0xFFFFFF, 6),
                                     struct.pack('>HHH', h, r, r if not omitted and radius_ptr == output + 4 else 0))
                    if not omitted:
                        self.assertEqual(machine.mem_read(radius_ptr & 0xFFFFFF, 2), struct.pack('>H', r))

            off = rom_offset(HEIGHT_CALLER)
            machine.mem_write(HEIGHT_CALLER, rom[off:off + 0x270])
            machine.ctl_remove_cache(HEIGHT_CALLER, HEIGHT_CALLER + 0x270)
            put(0x8FD8C, 1, 1)
            put(actors + 0x318, camera)
            put(actors + 0x31C, 0)
            put(actors + 0x13C, 0, 1)
            put(actors + 0xE6, 50, 2)
            put(actors + 0xE4, 30, 2)
            put_float(actors + 0x18, 10)
            put_float(actors + 0x28, 0)
            put_float(actors + 0x14C, 1)
            put_float(actors + 0x150, 1)
            put_float(camera + 0x960, 88.75)
            put_float(camera + 0x95C, 77.25)
            put(0xBE616, 0, 1)
            for interaction, subtype, kind, water, height in (
                    (44, 0, 0, 0, 160), (45, 0, 0, 0, 88), (46, 0x9A, 0, 0, 60),
                    (1, 0x9A, 5, 0, 100), (1, 0, 0, 1, 180), (1, 0x53, 0, 0, 250),
                    (1, 0x28, 0, 0, 100), (1, 0x25, 0, 0, 70), (1, 0x9A, 0, 0, 60)):
                put(actors, interaction)
                put(actors + 4, subtype, 1)
                put(actors + 5, kind, 1)
                put(actors + 0xAD, water, 1)
                for y in (-3.5, 10.0, 17.25):
                    entries.clear()
                    machine.reg_write(reg.UC_MIPS_REG_SP, stack)
                    machine.reg_write(reg.UC_MIPS_REG_RA, stop)
                    machine.reg_write(reg.UC_MIPS_REG_A0, actors)
                    machine.reg_write(reg.UC_MIPS_REG_A2, int.from_bytes(struct.pack('>f', y), 'big'))
                    machine.mem_write(0xCBDD8, b'\xCD' * 8)
                    machine.emu_start(HEIGHT_CALLER, stop, count=800)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_PC), stop)
                    self.assertEqual(machine.reg_read(reg.UC_MIPS_REG_SP), stack)
                    self.assertEqual(entries, [(actors, stack - 2, stack - 4, stack - 6)])
                    full = height if interaction in (44, 45, 46) else int(height + abs(y - 10))
                    upper, center = full, full // 2
                    if kind == 5:
                        center = 0
                    elif subtype == 0x28:
                        upper = full - 20
                        center = 20 + upper * 0.5
                    elif subtype == 0x25:
                        upper = full - full // 2
                        center = full // 2 + upper * 0.5
                    self.assertEqual(machine.mem_read(0xCBDD8, 8), struct.pack('>ff', upper, center),
                                     (interaction, subtype, kind, water, y))
            return results

        retail = execute(rom[0xA9890:0xA9D90])
        self.assertEqual((len(retail), len({row[0] for row in retail})), (8192, 106))
        actual = execute(candidate)
        for index, (reference, trial) in enumerate(zip(retail, actual, strict=True)):
            self.assertEqual(reference, trial, divmod(index, 256))

if __name__ == '__main__':
    unittest.main()
