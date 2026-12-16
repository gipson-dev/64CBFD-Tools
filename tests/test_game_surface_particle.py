"""Exercise the surface particle through the retail caller, allocator wrapper and copies."""

from pathlib import Path
from itertools import product
import tempfile, struct, unittest
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, RAND, FRAND, CREATE, FACTORY, ALLOC, COPY = (
    0x1519203C,
    0x150ADA20,
    0x150ADA68,
    0x15130374,
    0x15130280,
    0x15167A68,
    0x10022EC0,
)
OUT, BASE, SOURCE, OWNER = 0x50000, 0x30000, 0x70000, 0x60000
SELECT = 0x8008FCD0
START, END = 0x15191EF4, 0x15191FAC


def pack(mem, a, n):
    return bytes(mem[a + i] for i in range(n))


def f(x):
    return floating(bits(x))


def words(rom, addr, n):
    offset = addr - 0x15000000 + 0x2D4B0 if addr >= 0x15000000 else addr - 0x10000000
    return struct.unpack_from(">%dI" % n, rom, offset)


class Particle(FactoryOracle):
    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op not in (34, 38, 42, 46):
            return super().execute(w)
        # Big-endian left/right word transfers can touch just two bytes of a word.
        p = (self.r[rs] + ((w & 65535) ^ 32768) - 32768) & 0xFFFFFFFF
        left = op in (34, 42)
        start = p if left else p & ~3
        count = 4 - p % 4 if left else p % 4 + 1
        shift = 8 * (4 - count) if left else 0
        mask = (1 << (8 * count)) - 1
        prior = self.own_instruction
        self.own_instruction = True
        self.dispatched_word = w
        try:
            assert count in (2, 4)
            if op in (34, 38):
                self.r[rt] = (self.r[rt] & ~(mask << shift)) | (
                    self.get(start, count) << shift
                )
            else:
                self.put(start, (self.r[rt] >> shift) & mask, count)
        finally:
            self.own_instruction = prior

    def record_call(self, target):
        args = tuple(
            self.arguments(
                {
                    ENTRY: 13,
                    RAND: 0,
                    FRAND: 0,
                    CREATE: 5,
                    FACTORY: 6,
                    ALLOC: 6,
                    COPY: 3,
                    self.callback: 0,
                }[target]
            )
        )
        self.calls.append((target, args))
        if target == CREATE:
            self.descriptor = pack(self.memory, args[0], 112)
        if target == COPY and args[2] == 40:
            self.payload = pack(self.memory, args[1], 40)

    def hook(self, target):
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xDA000000 + i
        self.f[:20] = [0xDB000000 + i for i in range(20)]
        if target == RAND:
            self.r[2] = self.draws.pop(0)
        elif target == FRAND:
            self.f[0] = bits(self.sizes.pop(0))
        elif target == self.callback:
            self.r[2] = self.effect
        elif target == ALLOC:
            self.r[2] = self.result
        else:
            raise AssertionError(hex(target))


def check(rom, body, variant, success, alignment, window=False, cut=None):
    mem = {STACK + i: (i * 53 + variant * 11 + 7) & 255 for i in range(-768, 256)}
    mem.update({OUT + i: 0x57 for i in range(-8, 216)})
    mem.update({BASE + i: (i * 11 + variant) & 255 for i in range(128)})
    pos, vel, tri = SOURCE, SOURCE + 16, BASE + 40 + alignment
    for i, v in enumerate((2.5, -3.75, 4.25, 0, -8.0, 1.25, -2.5)):
        put(mem, SOURCE + 4 * i, bits(v))
    for a, off, n in [(SELECT, 0x234790, 48), (0x800A80F4, 0x24CBB4, 8)]:
        mem.update({a + i: x for i, x in enumerate(rom[off : off + n])})
    callback = struct.unpack_from(">I", rom, 0x234790 + 4 * variant)[0]
    args = (
        pos,
        vel,
        bits(4.0),
        0xFFFFFFF9,
        0x92,
        0xFF,
        bits(-2.0),
        1,
        bits(0.75),
        tri,
        variant,
        0xD5,
        0x83,
    )
    if window:
        assert not alignment
        for off, val in ((0x48, 2.0), (0x4C, 4.0), (0x58, -3.0), (0x5C, 2.0)):
            put(mem, BASE + off, bits(val))
        put(mem, BASE + 0x50, 0xFFF7, 2)
        put(mem, BASE + 0x52, 4, 2)
        mem[BASE + 0x54] = 0x90
        mem[BASE + 0x55] = 3
        mem[BASE + 0x64] = variant
        mem[OWNER + 12] = 0xD5
        mem[OWNER + 1] = 0x83
    else:
        for i, v in enumerate(args[4:], 4):
            put(mem, STACK + 4 * i, v)
    initial = dict(mem)
    connected = {}
    for addr, n in [(CREATE, 18), (FACTORY, 61), (COPY, 11)]:
        connected.update({addr + 4 * i: x for i, x in enumerate(words(rom, addr, n))})
    if window:
        connected.update({ENTRY + 4 * i: x for i, x in enumerate(body)})
    m = Particle(
        words(rom, START, (END - START) // 4) if window else body,
        mem,
        entry=START if window else ENTRY,
        arguments=(0,) * 4 if window else args,
        connected=connected,
    )
    m.cut = cut
    m.callback = callback
    m.effect = 0x90 + variant
    m.result = OUT if success else 0
    draws = [variant & 1, (variant >> 1) & 1, 0x1234ABCD, 0x9E, 0xFFFFFFFF, variant]
    m.draws = list(draws)
    m.sizes = [0.5, -0.75]
    if window:
        m.r[16:24] = [BASE, 1, 7, 6, OWNER, tri, vel, pos]
        m.f[0] = m.f[20] = bits(0.5)
        m.f[26] = bits(0.75)
        m.code = WindowCode(m.code, m)
        m.code.ends = (END,)
        m.code[END] = 0
    try:
        m.run()
    except AccessBoundary:
        assert cut is not None
        return m
    except WindowBoundary:
        assert window
    else:
        assert not window
    assert cut is None
    sp = STACK - 200
    pkt = sp + 84
    data = sp + 44
    assert m.r[29] == STACK and m.r[2] == m.result
    assert not m.draws and not m.sizes
    calls = (
        ([(ENTRY, args)] if window else [])
        + [(RAND, ())] * 4
        + [(callback, ())]
        + [(RAND, ())] * 2
        + [(FRAND, ())] * 2
    )
    calls.extend(
        [
            (CREATE, (pkt, 1, 40, 0xD5, 0x83)),
            (FACTORY, (pkt, 1, 0, 40, 0xD5, 0x83)),
            (ALLOC, (82, 0x83, 208, 1, 0xD5, 1)),
        ]
    )
    if success:
        calls.extend([(COPY, (OUT + 16, pkt, 112)), (COPY, (OUT + 168, data, 40))])
    assert m.calls == calls, (m.calls, calls)
    desc = bytearray(pack(initial, pkt, 112))
    struct.pack_into(
        ">IIhhII10Bhhhfff",
        desc,
        0,
        0x200005,
        0,
        0x4401,
        11,
        0,
        0,
        0,
        0,
        0,
        255,
        0,
        0,
        0,
        0x92,
        255,
        m.effect,
        18,
        14,
        1,
        1.0,
        -2.0,
        -2.0,
    )
    desc[48:60] = pack(initial, pos, 12)
    desc[60:72] = bytes(12)
    desc[72:84] = pack(initial, vel, 12)
    struct.pack_into(">fI", desc, 84, 4.0, 0x1C207 | ((variant & 3) << 6))
    desc[96:102] = bytes([6, 8, 15, 255, 255, 3])
    assert m.descriptor == desc, (m.descriptor.hex(), desc.hex())
    payload = bytearray(pack(initial, data, 40))
    struct.pack_into(
        ">f4Bfff",
        payload,
        0,
        -2.0,
        0xCD,
        0x9E,
        8,
        variant % 6 + 5,
        f(f(0.125 + f(0.2)) * -2),
        f(f(-0.1875 + f(0.2)) * -2),
        0.75,
    )
    payload[20:38] = pack(initial, tri, 18)
    payload[38] = variant
    assert pack(m.memory, data, 40) == payload
    if success:
        assert m.payload == payload
        initial[OUT + 0x9C] = 0
        for off, value in ((16, desc), (168, payload)):
            initial.update({OUT + off + i: x for i, x in enumerate(value)})
    assert public(m.memory) == public(initial)
    return m


class SurfaceParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, size in [
            (ENTRY, 716),
            (CREATE, 72),
            (FACTORY, 244),
            (COPY, 44),
            (SELECT, 48),
            (0x800A80F4, 8),
        ]:
            offset = (
                addr
                if addr < 0x15000000
                else addr - 0x15000000 + 0x2D4B0
                if addr < 0x80000000
                else addr - 0x80000000 + 0x1A4AC0
            )
            if addr < 0x15000000:
                offset -= 0x10000000
            p = elf_slot_offset(elf, addr, size)
            if elf[p : p + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.body = words(rom, ENTRY, 179)
        src = (root / "src/game/generated_1BF090.c").read_text()
        cls.fixture = (
            r"""
#define NULL ((void*)0)
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
static u8 buffer[216];
static int copied, error, step, variant, success;
static void *memcpy(void *dst, const void *src, unsigned n) {
    if (dst != buffer + 168 || n != 40 || step != 10 || !success) error=1;
    ++copied;
    for (unsigned i=0;i<n;++i) ((u8*)dst)[i]=((const u8*)src)[i];
    return dst;
}
"""
            + next(
                line
                for line in src.splitlines()
                if line.endswith("} GroundEffectPosition1BF090;")
            )
            + "\n"
            + next(
                line
                for line in src.splitlines()
                if line.endswith("} SurfaceTriangle1519203C;")
            )
            + "\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n"
            + src[
                src.index("typedef struct {\n    u32 type, field04;") : src.index(
                    "s32 func_15192308"
                )
            ]
            + r"""
f32 D_800A80F4=0.2f, D_800A80F8=0.2f;
s32 func_150ADA20(void) {
    switch(step++) {
        case 0: return variant & 1;
        case 1: return variant >> 1;
        case 2: return 0x1234abcd;
        case 3: return 0x9e;
        case 5: return -1;
        case 6: return variant;
        default: error=1; return 0;
    }
}
f32 func_150ADA68(void) {
    if (step != 7 && step != 8) error=1;
    return step++ == 7 ? 0.5f : -0.75f;
}
static u8 choose(void) {
    if (step++ != 4) error=1;
    return 0x90+variant;
}
static u8 unexpected(void) { error=1; return 0; }
u8 (*D_8008FCD0[12])(void);
void *func_15130374(void *p, u8 kind, s32 size, u8 slot, s32 context) {
    SurfaceDescriptor1519203C *d=p;
    if (step++ != 9 || kind!=1 || size!=40 || slot!=213 || context!=131 ||
        sizeof(*d)!=112 || d->type!=0x200005 || d->mode!=0x4401 || d->lifetime!=11 ||
        d->flags!=(0x1c207u|((variant&3u)<<6)) || d->effectId!=0x90+variant ||
        d->field1B!=146 || d->field1C!=255 || d->width!=-2 || d->height!=-2 ||
        d->position.y!=-3.75f || d->offset.x!=0 || d->velocity.z!=-2.5f || d->value54!=4) error=1;
    return success ? buffer : NULL;
}
"""
        )

    def test_complete(self):
        for v in range(12):
            for success in (True, False):
                for alignment in (0, 2):
                    check(self.rom, self.body, v, success, alignment)

    def test_caller_window(self):
        # Isolate the argument setup from the surrounding dispatch loop.
        for v in range(12):
            for success in (True, False):
                check(self.rom, self.body, v, success, 0, True)

    def test_native(self):
        native.GameRandomDispatchTests.run_host(
            self,
            r"""
    GroundEffectPosition1BF090 pos={2.5f,-3.75f,4.25f}, vel={-8,1.25f,-2.5f};
    struct { s16 pad; SurfaceTriangle1519203C triangle; } __attribute__((aligned(4))) input;
    SurfacePayload1519203C data;
    for (int i=0;i<9;i++) input.triangle.vertices[i]=i*7000-30000;
    for (variant=0;variant<12;variant++) for (success=0;success<=1;success++) {
        for (int i=0;i<12;i++) D_8008FCD0[i]=i==variant?choose:unexpected;
        for (int i=0;i<216;i++) buffer[i]=0x57;
        step=copied=0;
        void *p=func_1519203C(&pos,&vel,4,-7,146,255,-2,1,0.75f,&input.triangle,variant,213,131);
        if (error || step!=10 || copied!=success || p!=(success?buffer:NULL)) return 1;
        for (int i=0;i<216;i++)
            if ((!success || i<168 || i>=208) && buffer[i]!=0x57) return 2;
        if (!success) continue;
        if (sizeof(data)!=40) return 3;
        for (int i=0;i<39;i++) ((u8*)&data)[i]=buffer[168+i];
        if (data.scale!=-2 || data.seedX!=205 || data.seedY!=158 || data.rateX!=8 ||
            data.rateY!=variant%6+5 || data.sizeX!=(0.125f+0.2f)*-2 ||
            data.sizeY!=(-0.1875f+0.2f)*-2 || data.value10!=0.75f || data.variant!=variant) return 4;
        for (int i=0;i<9;i++) if (data.triangle.vertices[i]!=input.triangle.vertices[i]) return 5;
    }
""",
        )


EMITTER = 0x15191D54
A, OWNER, MAT = 0x30000, 0x40000, 0x50000
D = A + 40
FR, R, T, CL, H, SPAWN = (
    0x150ADA68,
    0x150ADA20,
    0x15143134,
    0x1514672C,
    0x15046F84,
    0x1519203C,
)
X, V = STACK - 20, STACK - 36


class Emitter(FactoryOracle):
    def record_call(self, t):
        args = tuple(self.arguments({FR: 0, R: 0, T: 3, CL: 1, H: 4, SPAWN: 13}[t]))
        self.calls.append((t, args))
        if t == SPAWN:
            assert pack(self.memory, X, 12) == struct.pack(">fff", 2, 3, -4) and pack(
                self.memory, V, 12
            ) == bytes(12)
            self.units.append(pack(self.memory, D + 24, 4))

    def hook(self, t):
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xDC000000 + i
        self.f[:20] = [0xDD000000 + i for i in range(20)]
        if t == FR:
            self.f[0] = bits(self.floats.pop(0))
        elif t == R:
            self.r[2] = self.ints.pop(0)
        elif t == T:
            for j, num in enumerate([2, 3, -4]):
                put(self.memory, X + j * 4, bits(num))
        elif t == CL:
            self.r[2] = self.valid
        elif t == H:
            put(self.memory, D + 36, bits(17))
            self.r[2] = self.hit
        elif t == SPAWN:
            self.r[2] = 0
        else:
            raise ValueError(t)


def check_emitter(rom, b, owner, transform, tick, branch):
    mem = {STACK + i: (i * 17 + 0xC2) & 255 for i in range(-640, 256)}
    mem.update({A + i: 0x57 for i in range(168)})
    mem.update({OWNER + i: 0x84 for i in range(480)})
    for i in range(12):
        mem[0x800A80E8 + i] = rom[0x24CBA8 + i]
    val = [0, 0.5, 1.0, 2.75][tick]
    prob = [0, 0.25, 0.75, 0.75, 0.75][branch]
    for a, n in [(A + 14, 1234), (D + 0x50, 0xFFF7), (D + 0x52, 4)]:
        put(mem, a, n, 2)
    for a, n in [
        (A + 12, 213),
        (A + 1, 131),
        (OWNER + 59, 77),
        (D + 4, 77 if owner == 2 else 78),
        (D + 0x54, 144),
        (D + 0x55, 3),
        (D + 0x64, 8),
    ]:
        mem[a] = n
    for a, n in [
        (D, OWNER),
        (OWNER, int(owner != 0)),
        (OWNER + 468, MAT if transform else 0),
        (D + 20, 64),
    ]:
        put(mem, a, n)
    for a, n in [
        (0x800BE9A4, 0.5),
        (D + 24, val),
        (D + 28, 0.5),
        (D + 32, 1),
        (D + 72, 2),
        (D + 76, 4),
        (D + 88, -3),
        (D + 92, 2),
        (D + 96, prob),
    ]:
        put(mem, a, bits(n))
    expected = dict(mem)
    m = Emitter(b, mem, entry=EMITTER, arguments=(A,))
    m.units = []
    m.valid = int(branch > 1)
    m.hit = int(branch > 2)
    m.ints = [0xFFFFFFFF, 6] * 3
    m.floats = [0.5] + [0.25, 0.5, 0.75] * 3
    calls = []
    units = []
    if owner != 2:
        put(expected, A + 14, 0xFFFF, 2)
    else:
        calls.append((FR, ()))
        val += 0.5
        if val > 1 and transform:
            calls.append((T, (D + 8, X, MAT + 64)))
            height = pack(mem, 0x800A80F0, 4)
            if prob > 0:
                calls.append((CL, (X,)))
                height = pack(mem, 0x800A80E8, 4)
                if m.valid:
                    height = pack(mem, 0x800A80EC, 4)
                    calls.append((H, (X, 0, int.from_bytes(height, "big"), D + 36)))
                    put(expected, D + 36, bits(17))
                    if m.hit:
                        height = struct.pack(">f", 17)
        while val > 1:
            if transform:
                units.append(struct.pack(">f", val))
                calls.extend([(FR, ()), (FR, ()), (R, ()), (R, ()), (FR, ())])
                calls.append(
                    (
                        SPAWN,
                        (
                            X,
                            V,
                            bits(4),
                            0xFFFFFFF7,
                            146,
                            255,
                            bits(-1.5),
                            int(prob > 0.25),
                            int.from_bytes(height, "big"),
                            D + 40,
                            8,
                            213,
                            131,
                        ),
                    )
                )
            val -= 1
        put(expected, D + 24, bits(val))
    m.run()
    assert m.calls == calls, (m.calls, calls)
    assert m.units == units
    assert public(m.memory) == public(expected)
    assert m.r[29] == STACK
    return m


class GroundEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, offset, size in [
            (EMITTER, 0x1BF204, 744),
            (0x15149264, 0x176714, 180),
            (0x8008A55C, 0x22F01C, 4),
            (0x800A80E8, 0x24CBA8, 12),
        ]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start : start + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.source = (root / "src/game/generated_1BF090.c").read_text()
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)

    def test_ground_effect(self):
        self.assertEqual(struct.unpack_from(">I", self.rom, 0x22F01C)[0], EMITTER)
        for args in product(range(3), range(2), range(4), range(5)):
            check_emitter(self.rom, words(self.rom, EMITTER, 186), *args)

    def test_host_draw_order(self):
        src = self.source
        self.fixture = (
            r"""
typedef unsigned char u8;
typedef signed char s8;
typedef short s16;
typedef unsigned short u16;
typedef unsigned int u32;
typedef int s32;
typedef float f32;
typedef struct { u8 pad[14]; s16 unkE; } struct260;
typedef struct { f32 x,y,z; } struct17;
#define NULL ((void *)0)
"""
            + src[
                src.index("typedef struct { f32 x, y, z;") : src.index(
                    "void func_1504715C"
                )
            ]
            + src[
                src.index(
                    "typedef struct { s16 vertices[9]; } SurfaceTriangle1519203C;"
                ) : src.index("typedef struct {\n    u32 type, field04;")
            ]
            + r"""
f32 D_800A80E8=-10, D_800A80EC=-20, D_800A80F0=-30, D_800BE9A4=0.5f;
struct {struct260 e; u8 pad[24]; OwnerGroundEffect1BF090 s;} record;
struct {s32 active; u8 pad[464]; u8 *matrix;} actor;
static u8 matrices[128];
static int valid, hit, error, trace, emitted, transformed, clipped, queried;
static f32 expectedHeight;
f32 func_150ADA68(void){
    int i=trace++;
    if(!i)return 0.5f;
    switch((i-1)%5){
        case 0:return 0.25f;
        case 1:return 0.5f;
        case 4:return 0.75f;
        default:error=1;return 0;
    }
}
s32 func_150ADA20(void){
    int i=(trace++-1)%5;
    if(i==2)return -1;
    if(i==3)return 6;
    error=2;
    return 0;
}
void func_15143134(f32 *p,f32 *q,u8 *m) {
    if (p!=&record.s.position.x || m!=matrices+64 || trace!=1) error=3;
    q[0]=2;q[1]=3;q[2]=-4;transformed++;
}
s32 func_1514672C(struct17 *p) {
    if (!transformed || p->x!=2 || p->z!=-4) error=4;
    clipped++;return valid;
}
s32 func_15046F84(f32 *p, u16 a, f32 b, HeightResult71820 *result) {
    if(!clipped || !valid || p[1]!=3 || a || b!=-20 || result!=&record.s.surface)error=5;
    queried++;result->height=17;return hit;
}
void *func_1519203C(GroundEffectPosition1BF090 *p,GroundEffectPosition1BF090 *v,
 f32 value,s16 life,u8 a,u8 b,f32 scale,s32 mode,f32 h,SurfaceTriangle1519203C *tri,u8 variant,u8 slot,s32 context) {
    emitted++;
    if(trace!=1+5*emitted || p->x!=2 || p->y!=3 || p->z!=-4 || v->x || v->y || v->z)error=6;
    if(value!=4 || life!=-9 || a!=146 || b!=255 || scale!=-1.5f || mode!=(record.s.value60>0.25f))error=7;
    if(h!=expectedHeight || (void*)tri!=record.s.surface.vertices || variant!=8 || slot!=213 || context!=131)error=8;
    return NULL;
}
"""
        )
        native.GameRandomDispatchTests.run_host(
            self,
            r"""
    _Static_assert(__builtin_offsetof(__typeof__(record),s)==40 && __builtin_offsetof(__typeof__(actor),matrix)==0x1D4,"layout");
    for (int owner=0;owner<3;owner++) for(int transform=0;transform<2;transform++)
    for(int tick=0;tick<4;tick++) for(int branch=0;branch<5;branch++) {
        OwnerGroundEffect1BF090 *s=&record.s;
        u8 *raw=(u8*)&record;
        trace=emitted=transformed=clipped=queried=0;
        raw[12]=213;raw[1]=131;record.e.unkE=1234;
        actor.active=owner!=0;actor.matrix=transform ? matrices : NULL;
        ((u8*)&actor)[0x3B]=77;
        s->owner=(u8*)&actor;s->identity=owner==2?77:78;s->channel=64;
        s->zero=tick==0?0:tick==1?0.5f:tick==2?1:2.75f;
        s->value1C=0.5f;s->value20=1;
        s->value48=2;s->value4C=4;s->value50=-9;s->value52=4;s->value54=144;s->value55=3;
        s->value58=-3;s->value5C=2;s->value60=branch==0?0:branch==1?0.25f:0.75f;s->value64=8;
        valid=branch>1;hit=branch>2;
        expectedHeight=branch==0?-30:!valid?-10:!hit?-20:17;
        f32 end=s->zero;
        if (owner==2) end+=0.5f;
        int n=0;
        while (owner==2 && end>1) {end-=1;n++;}
        if(!transform)n=0;
        func_15191D54(&record.e);
        if(error)return error;
        if(record.e.unkE!=(owner==2?1234:-1) || end!=s->zero)return 9;
        if(emitted!=n || trace!=(owner==2)+5*n || transformed!=!!n)return 10;
        if(clipped!=(n && branch!=0) || queried!=(n && valid))return 11;
    }
""",
        )
