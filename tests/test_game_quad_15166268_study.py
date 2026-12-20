"""Private rotating quad study. Compile the owner before running the MIPS test."""
import hashlib
from pathlib import Path
import random
import subprocess
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'conker/src/game/generated_193430.c'
OUT = ROOT / 'conker/build/game-quad-15166268-study'
NAME = 'func_15166268'
ENTRY = 0x15166268
BOUND_HASH = '0f1a1597d273aef3beec6f5eeb7357170e3bea051924bdf839887edc9da9f930'
# Retail MIPS output in case order, 64 command bytes then the entire 168-byte record.
OUTPUT_HASH = 'fa5058f4d80416d1ddb590d3531d5ae8874c9c1168e091074302f84bff77500d'
CANDIDATE = r"""
typedef struct {
    u8 pad[16];
    Vtx v[2][4];
    s8 dx, dz;
    u8 life, total, mode, plane;
    s16 step, x, y, z, radius;
    u8 pitch, yaw;
    u8 tail[6]; /* Both constructors allocate 0xA8 bytes. */
} Quad193430;

typedef struct { f32 x, y, z; } Point193430;
extern u8 D_800BE9C0;
f32 func_15048A40(u8);
f32 func_150489B0(u8);

/* Emit a double-buffered quad in the horizontal, directed or rotated plane. */
Gfx *func_15166268(Gfx *dl, Quad193430 *q, s16 unused) {
    s32 life, x, y, z, r, alpha, half, fade, dx, dz, i;
    Point193430 p[4];
    f32 sx;
    enum { SIN_YAW, COS_PITCH };
    f32 trig[2];
    f32 cy, temp, tz;

    life = q->life;
    if (life) {
        /* Keep this load group together for IDO -g3 scheduling. */
        x = q->x; y = q->y; r = q->radius; z = q->z;
        half = q->total >> 1;
        fade = q->total * 3 / 4;
        if (life < half) {
            q->step = q->step * 14 / 15;
            if (q->step <= 0) q->step = 1;
        }
        life = q->life;
        if (life < fade) alpha = life * 255 / fade;
        else alpha = 255;

        if (q->plane == 0) {
            q->v[D_800BE9C0][0].v.ob[0] = x - r;
            q->v[D_800BE9C0][0].v.ob[2] = z - r;
            q->v[D_800BE9C0][1].v.ob[0] = x + r;
            q->v[D_800BE9C0][1].v.ob[2] = z - r;
            q->v[D_800BE9C0][2].v.ob[0] = x + r;
            q->v[D_800BE9C0][2].v.ob[2] = z + r;
            q->v[D_800BE9C0][3].v.ob[0] = x - r;
            q->v[D_800BE9C0][3].v.ob[2] = z + r;
        } else if (q->plane == 1) {
            dx = q->dx * r / 127;
            dz = q->dz * r / 127;
            q->v[D_800BE9C0][0].v.ob[0] = x - dx;
            q->v[D_800BE9C0][0].v.ob[1] = y + r;
            q->v[D_800BE9C0][0].v.ob[2] = z - dz;
            q->v[D_800BE9C0][1].v.ob[0] = x + dx;
            q->v[D_800BE9C0][1].v.ob[1] = y + r;
            q->v[D_800BE9C0][1].v.ob[2] = z + dz;
            q->v[D_800BE9C0][2].v.ob[0] = x + dx;
            q->v[D_800BE9C0][2].v.ob[1] = y - r;
            q->v[D_800BE9C0][2].v.ob[2] = z + dz;
            q->v[D_800BE9C0][3].v.ob[0] = x - dx;
            q->v[D_800BE9C0][3].v.ob[1] = y - r;
            q->v[D_800BE9C0][3].v.ob[2] = z - dz;
        } else {
            p[0].x = -r; p[0].y = r;  p[0].z = 0;
            p[1].x = r;  p[1].y = r;  p[1].z = 0;
            p[2].x = r;  p[2].y = -r; p[2].z = 0;
            p[3].x = -r; p[3].y = -r; p[3].z = 0;
            sx = func_15048A40(q->pitch);
            /* Stage the next angle before spilling the preceding result.
             * The scratch integer becomes the vertex index after the calls. */
            temp = func_15048A40(q->yaw);
            i = q->pitch;
            trig[SIN_YAW] = temp;
            tz = func_150489B0(i);
            i = q->yaw;
            trig[COS_PITCH] = tz;
            cy = func_150489B0(i);
            {
                Point193430 *pt;
                for (i = 0, pt = p; pt < p + 4; i++, pt++) {
                    /* Carry the pitched depth into both yaw expressions. */
                    temp = trig[COS_PITCH];
                    tz = temp * pt->z + sx * pt->y;
                    pt->y = temp * pt->y - sx * pt->z;
                    temp = trig[SIN_YAW];
                    pt->z = cy * tz + temp * pt->x;
                    pt->x = cy * pt->x - temp * tz;
                    /* Retail truncates to a word before storing the low half. */
                    q->v[D_800BE9C0][i].v.ob[0] = (s16)(s32)(pt->x + x);
                    q->v[D_800BE9C0][i].v.ob[1] = (s16)(s32)(pt->y + y);
                    q->v[D_800BE9C0][i].v.ob[2] = (s16)(s32)(pt->z + z);
                }
            }
        }
        gDPPipeSync(dl++);
        gDPSetPrimColor(dl++, 0, 0, 255, 255, 255, alpha);
        gSPVertex(dl++, q->v[D_800BE9C0], 4, 0);
        gSP1Triangle(dl++, 0, 1, 2, 0);
        gSP1Triangle(dl++, 0, 2, 3, 0);
    }
    return dl;
}
"""


def retail(pc, size):
    with (ROOT / 'conker/conker.us.bin').open('rb') as rom:
        rom.seek(pc - 0x15000000 + 0x2D4B0)
        return rom.read(size)


def records():
    rng = random.Random(1093)
    for i in range(4096 + 65536):
        buf = bytearray(rng.randbytes(168))
        buf[146] = (0, 1, 4, 8, 15, 16, 22, 255)[i // 8 % 8]
        buf[147] = (20, 0, 255, 1)[i // 64 % 4]
        buf[149] = (0, 1, 2, 255)[i // 2 % 4]
        buf[160:162] = bytes((i // 8 % 256, (i // 8 * 73) % 256))
        if i >= 4096:
            buf[146] = 1 + i % 255
            buf[149] = 2
            buf[160:162] = struct.pack('>H', i - 4096)
        yield buf


class QuadLayout(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.pad_generated_object import parse_object
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset

        # The type-4 descriptor and the caller slice must also be live in the build.
        elf = (ROOT / 'conker/build/conker.us.elf').read_bytes()
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        for pc, expected in ((0x151677A8, retail(0x151677A8, 0x138)),
                             (0x8008B578, rom[0x230038:0x23006C])):
            offset = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[offset:offset + len(expected)], expected)
        OUT.mkdir(parents=True, exist_ok=True)
        source = SOURCE.read_text()
        stub = 's32 func_15166268() {\n    return 0;\n}'
        self.assertEqual(source.count(stub), 1)
        control, _ = compile_owner(ROOT, OUT, source, 'control')
        obj, _ = compile_owner(ROOT, OUT, source.replace(stub, CANDIDATE), 'trial')
        self.assertGreater(same_functions(control, obj, (NAME,)), 0)
        text, functions, relocations = parse_object(obj)
        start = functions[NAME]['value']
        self.assertEqual(functions[NAME]['size'], 1616)
        body = bytearray(text[start:start + 1616])
        for offset, refs in relocations.items():
            if start <= offset < start + len(body):
                ((kind, symbol),) = refs
                addr = {'D_800BE9C0': 0x800BE9C0, 'func_15048A40': 0x15048A40,
                        'func_150489B0': 0x150489B0}[symbol]
                add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                       'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                word, = struct.unpack_from('>I', body, offset - start)
                struct.pack_into('>I', body, offset - start, word + add)
        words = struct.unpack('>404I', body)
        original = struct.unpack('>404I', retail(ENTRY, 1616))
        diff = [i for i in range(404) if words[i] != original[i]]
        self.assertEqual([i for i in diff if i < 200], [107])
        self.assertEqual(words[357:], original[357:])
        # The two cosine calls now spill the prior results in their delay slots.
        self.assertEqual(words[223:232], original[223:232])
        self.assertEqual((words[228], words[231]), (0xE7A00078, 0xE7A0007C))
        # Track the remaining gap to retail's two pre-loop coefficient loads.
        def coefficient_loads(code):
            return [(i, w & 0xFFFF) for i, w in enumerate(code)
                    if w >> 26 == 0x31 and (w >> 21) & 31 == 29 and (w & 0xFFFF) in (120, 124)]

        self.assertEqual(coefficient_loads(original), [(239, 120), (240, 124)])
        self.assertEqual(coefficient_loads(words), [(249, 124), (263, 120), (304, 124), (318, 120)])
        self.assertEqual(len(diff), 116)
        self.assertEqual(hashlib.sha256(body).hexdigest(), BOUND_HASH)
        (OUT / 'bound.bin').write_bytes(body)

    def test_z_guest(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Run with Unicorn after the owner test')
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND_HASH)
        helpers = retail(0x150489B0, 0xC0)
        with (ROOT / 'conker/conker.us.bin').open('rb') as rom:
            rom.seek(0x2275E0 + 0x9A220 - 0x82B20)
            table = rom.read(260)
        self.assertEqual(hashlib.sha256(table).hexdigest(),
                         '63d5e433f26fc064a7de67354337d256cd4b91ffcfa8cff53bcf92e1181adf46')

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_write(ENTRY, body)
            cpu.mem_write(0x150489B0, helpers)
            cpu.mem_write(0x9A220, table)

            def record(machine, pc, size, data):
                trace.append((pc, machine.reg_read(reg.UC_MIPS_REG_A0) & 255))

            for pc in (0x15048A40, 0x150489B0):
                cpu.hook_add(uc.UC_HOOK_CODE, record, begin=pc, end=pc)
            for i, buf in enumerate(records()):
                trace = []
                cpu.mem_write(0xBE9C0, bytes([i % 2]))
                cpu.mem_write(0x101000, bytes(buf))
                cpu.mem_write(0x100000, b'X' * 64)
                cpu.reg_write(reg.UC_MIPS_REG_A0, 0x80100000)
                cpu.reg_write(reg.UC_MIPS_REG_A1, 0x80101000)
                cpu.reg_write(reg.UC_MIPS_REG_A2, 0)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x180000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, ENTRY + 4096)
                cpu.emu_start(ENTRY, ENTRY + 4096, count=1000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), ENTRY + 4096)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x180000)
                live = bool(buf[146])
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_V0), 0x80100000 + 40 * live)
                self.assertEqual(len(trace), 6 if live and buf[149] > 1 else 0)
                dl = bytes(cpu.mem_read(0x100000, 64))
                self.assertEqual(dl[40 * live:], b'X' * (64 - 40 * live))
                if live:
                    self.assertEqual(int.from_bytes(dl[20:24], 'big'), 0x80101010 + 64 * (i % 2))
                    fade = buf[147] * 3 // 4
                    self.assertEqual(dl[15], buf[146] * 255 // fade if buf[146] < fade else 255)
                yield dl, bytes(cpu.mem_read(0x101000, 168)), trace

        digest = hashlib.sha256()
        reference = simulate(retail(ENTRY, 1616))
        for i, pair in enumerate(zip(reference, simulate(trial), strict=True)):
            digest.update(pair[0][0] + pair[0][1])
            self.assertEqual(*pair, msg=f'quad case {i}')
        self.assertEqual(i + 1, 69632)
        self.assertEqual(digest.hexdigest(), OUTPUT_HASH)

    @unittest.skipUnless(sys.platform == 'linux', 'Needs 32-bit Linux GCC and i386 execution')
    def test_native(self):
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        pos = 0x2275E0 + 0x9A220 - 0x82B20
        table = struct.pack('<65I', *struct.unpack_from('>65I', rom, pos))
        payload = table + b''.join(records())
        source = '#include <ultra64.h>\n' + CANDIDATE + NATIVE
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'quad'
            for opt in ('-O0', '-O2'):
                cmd = ['gcc', opt, '-m32', '-mstackrealign', '-mincoming-stack-boundary=2',
                       '-msse2', '-mfpmath=sse', '-fno-strict-aliasing', '-fno-stack-protector',
                       '-no-pie', '-nostdlib', '-static', '-fno-builtin', '-fsanitize=float-cast-overflow',
                       '-fsanitize-undefined-trap-on-error', '-Iconker/include', '-Iconker/include/2.0L',
                       '-D_LANGUAGE_C', '-DF3DEX_GBI_2', '-D_MIPS_SZLONG=32', '-x', 'c', '-', '-o', exe]
                build = subprocess.run(cmd, cwd=ROOT, input=source.encode(), capture_output=True)
                self.assertEqual(build.returncode, 0, build.stderr.decode()[-1200:])
                result = subprocess.check_output([exe], input=payload)
                self.assertEqual(len(result), 69632 * 232)
                self.assertEqual(hashlib.sha256(result).hexdigest(), OUTPUT_HASH, opt)

    def test_z_dispatch(self):
        """Run the original type-4 list walk with controlled live-in registers."""
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Run with Unicorn after the owner test')
        begin, end = 0x151677A8, 0x151678E0
        descriptor = 0x8008B4A8 + 4 * 0x34
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND_HASH)
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()

        def data(addr, length):
            pos = 0x2275E0 + addr - 0x80082B20
            return rom[pos:pos + length]

        row = data(descriptor, 0x34)
        self.assertEqual(struct.unpack_from('>I', row, 8)[0], ENTRY)
        self.assertEqual(row[0x30], 1)
        dl, head = 0x80100000, 0x80101000

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_write(ENTRY, body)
            cpu.mem_write(begin, retail(begin, end - begin))
            cpu.mem_write(descriptor & 0x1FFFFFFF, row)
            cpu.mem_write(0x150489B0, retail(0x150489B0, 0xC0))
            cpu.mem_write(0x9A220, data(0x8009A220, 260))

            def capture(machine, pc, size, user):
                calls.append(tuple(machine.reg_read(r) for r in
                                   (reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2)))

            cpu.hook_add(uc.UC_HOOK_CODE, capture, begin=ENTRY, end=ENTRY)
            for bank in (0, 1):
                for param in (0, 0x7FFF, 0x8000, 0xFFFF):
                    for budget in (4, 5, 9, 10, 15):
                        calls = []
                        cpu.mem_write(0xBE9C0, bytes([bank]))
                        cpu.mem_write(0xBE9C8 + 4 * bank, struct.pack('>I', dl))
                        cpu.mem_write(0xBEBA4, struct.pack('>I', budget))
                        cpu.mem_write(0x100000, b'X' * 128)
                        cpu.mem_write(0x102000, struct.pack('>II', head, 0))
                        cpu.mem_write(0x103000, b'\0')
                        expected = []
                        cursor = dl
                        for j, plane in enumerate((0, 1, 2, 2)):
                            addr = head + j * 0xA8
                            buf = bytearray(0xA8)
                            struct.pack_into('>I', buf, 8, addr + 0xA8 if j < 3 else 0)
                            buf[144:150] = bytes([63, 192, 0 if j == 1 else 8, 20, 0, plane])
                            struct.pack_into('>5hBB', buf, 150, 12, -15, 23, 31, 17, 32, 96)
                            cpu.mem_write(addr & 0x1FFFFFFF, bytes(buf))
                            expected.append((cursor, addr, param if param < 0x8000 else param | 0xFFFF0000))
                            if j != 1 and cursor + 40 <= dl + budget * 8:
                                cursor += 40
                        for r, value in ((reg.UC_MIPS_REG_S1, 0x80102000),
                                         (reg.UC_MIPS_REG_S3, dl), (reg.UC_MIPS_REG_S4, descriptor),
                                         (reg.UC_MIPS_REG_S5, 0x80103000), (reg.UC_MIPS_REG_S6, param),
                                         (reg.UC_MIPS_REG_S7, 0x80102000), (reg.UC_MIPS_REG_S8, 0),
                                         (reg.UC_MIPS_REG_SP, 0x180000)):
                            cpu.reg_write(r, value)
                        cpu.emu_start(begin, end, count=4000)
                        self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), end)
                        self.assertEqual(calls, expected)
                        self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_S3), cursor)
                        self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_S8), int(budget < 15))
                        self.assertEqual(cpu.mem_read(0x103000, 1), b'\0')
                        self.assertEqual(cpu.mem_read(0x102004, 4), bytes(4))
                        yield bytes(cpu.mem_read(0x100000, 128)), bytes(cpu.mem_read(0x101000, 4 * 0xA8))

        reference = list(simulate(retail(ENTRY, 1616)))
        self.assertEqual(len(reference), 40)
        self.assertEqual(list(simulate(trial)), reference)

NATIVE = r"""
u8 D_800BE9C0;
static f32 table[65];
f32 func_150489B0(u8 angle) {
    if (angle <= 64) return table[angle];
    if (angle <= 128) return -table[128 - angle];
    if (angle <= 192) return -table[angle - 128];
    return table[256 - angle];
}
f32 func_15048A40(u8 angle) { return func_150489B0((u8)(angle - 64)); }

static void transfer(int op, void *data, int size) {
    u8 *p = data;
    while (size > 0) {
        int n;
        __asm__ volatile("int $0x80" : "=a"(n) : "0"(op), "b"(op == 4), "c"(p), "d"(size) : "memory");
        if (n <= 0) __builtin_trap();
        p += n;
        size -= n;
    }
}

/* Flip only the halfword fields consumed or written by this callback. */
static void swap_quad(Quad193430 *q) {
    for (int bank = 0; bank < 2; bank++)
        for (int v = 0; v < 4; v++)
            for (int j = 0; j < 3; j++) {
                s16 *coord = &q->v[bank][v].v.ob[j];
                *coord = __builtin_bswap16(*coord);
            }
    q->step = __builtin_bswap16(q->step);
    q->x = __builtin_bswap16(q->x);
    q->y = __builtin_bswap16(q->y);
    q->z = __builtin_bswap16(q->z);
    q->radius = __builtin_bswap16(q->radius);
}

void _start(void) {
    static Quad193430 batch[256];
    static struct { Gfx dl[8]; Quad193430 q; } out[256];
    _Static_assert(sizeof(out[0]) == 232 && sizeof(Quad193430) == 168, "quad ABI");
    transfer(3, table, sizeof(table));
    for (int base = 0; base < 69632; base += 256) {
        transfer(3, batch, sizeof(batch));
        for (int j = 0; j < 256; j++) {
            Quad193430 *q = &out[j].q;
            Gfx *dl = out[j].dl;
            *q = batch[j];
            swap_quad(q);
            D_800BE9C0 = j & 1;
            for (int n = 0; n < 8; n++)
                dl[n].words.w0 = dl[n].words.w1 = 0x58585858;
            Gfx *end = func_15166268(dl, q, 0);
            if (end != dl + (q->life ? 5 : 0)) __builtin_trap();
            if (q->life) {
                /* Rebase the emitted pointer without changing its buffer offset. */
                dl[2].words.w1 += 0x80101000U - (u32)q;
            }
            for (int n = 0; n < 8; n++) {
                dl[n].words.w0 = __builtin_bswap32(dl[n].words.w0);
                dl[n].words.w1 = __builtin_bswap32(dl[n].words.w1);
            }
            swap_quad(q);
        }
        transfer(4, out, sizeof(out));
    }
    __asm__ volatile("int $0x80" :: "a"(1), "b"(0));
}
"""
