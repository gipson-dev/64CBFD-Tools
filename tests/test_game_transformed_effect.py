"""Test transformed endpoint effects and the original index-zero dispatch window."""

import math
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode


ENTRY, WINDOW, END = 0x150DAE70, 0x150295FC, 0x15029BA4
POINT, CREATE = 0x15143134, 0x1513D524
CONVERT, TRANSFORM, FACTORY = 0x151EFEB8, 0x150A7960, 0x1513D2F0
STATUS, FLAG = 0x800DCA00, 0x800C3E90
ACTOR, MATRIX, OUT = 0x30000, 0x40000, 0x50000


def f(x):
    return floating(bits(x))


def vec(m, at, xyz):
    for i, v in enumerate(xyz):
        put(m, at + 4 * i, bits(v))


class EffectMachine(FactoryOracle):
    def execute(self, w):
        if w >> 21 == 0x230 and w & 63 in (4, 5):
            value = self.f[w >> 11 & 31]
            self.f[w >> 6 & 31] = (
                bits(math.sqrt(floating(value))) if w & 63 == 4 else value & 0x7FFFFFFF
            )
        else:
            super().execute(w)

    def record_call(self, target):
        if target in (TRANSFORM, CONVERT):
            self.inner.append((target, tuple(self.arguments(7 if target == TRANSFORM else 2))))
        else:
            self.calls.append(
                (
                    target,
                    tuple(self.arguments({ENTRY: 4, POINT: 3, CREATE: 9, FACTORY: 12}[target])),
                )
            )

    def hook(self, target):
        args = self.calls[-1][1]
        if target == POINT:
            vec(self.memory, args[1], self.points.pop(0))
        else:
            assert target == FACTORY
            self.request = bytes(self.memory[args[0] + i] for i in range(88))
        for i in (1, *range(2, 16), 24, 25):
            self.r[i] = 0xAC000000 + i
        self.f[:20] = [0xAD000000 + i for i in range(20)]
        self.r[2] = self.result if target == FACTORY else 0x1234


def check(rom, body, mode, actor, matrix, delta, out, channel, live=None):
    mem = {STACK + i: (i * 53 + 3) & 255 for i in range(-512, 2048)}
    mem.update({OUT + i: (17 * i + 5) & 255 for i in range(-4, 332)})
    for a, n in ((0x80088910, 60), (0x800A0BE0, 4)):
        q = a - 0x80000000 + 0x1A4AC0
        mem.update({a + i: rom[q + i] for i in range(n)})
    put(mem, ACTOR + 0x1D4, matrix)
    put(mem, STACK + 0x764, actor)
    mem[STACK + 0x773] = channel
    if live is not None:
        fixed, dx, dz = live
        mem[FLAG] = fixed
        mem.update({STATUS + i: 0xA5 for i in range(20)})
        values = [1, 0, 0, 0, 0, 1, 0, 0, dx, 0, dz, 0, 1.25, 2.0, -2.0, 1]
        if fixed:
            v = [int(x * 65536) & 0xFFFFFFFF for x in values]
            buf = struct.pack(">32H", *[x >> 16 for x in v], *[x & 65535 for x in v])
        else:
            buf = struct.pack(">16f", *values)
        mem.update({MATRIX + 15 * 64 + i: x for i, x in enumerate(buf)})
    want = dict(mem)
    first = (1.25, 2.0, -2.0)
    second = [f(u + v) for u, v in zip(first, delta)]
    if live is not None:
        first = (1.25 + 40 * dx, -31.0, 40 * dz - 2)
        second = (1.25 + 98 * dx, -72.0, 98 * dz - 2)
        put(want, STATUS, 0)
        put(want, STATUS + 4, MATRIX + 15 * 64)
        vec(want, STATUS + 8, (0, -74, 98))
    ctx = 0 if mode else 12345
    args = (actor, 0, channel, ctx)
    window = struct.unpack_from(">9I", rom, 0x56AAC)
    code = {ENTRY + 4 * i: w for i, w in enumerate(body)} if mode else {}
    # Keep the original factory wrapper. The allocator below it is simulated.
    helpers = [(CREATE, 28)]
    if live is not None:
        helpers.extend([(POINT, 98), (TRANSFORM, 40), (CONVERT, 46)])
    for addr, count in helpers:
        data = struct.unpack_from(">%dI" % count, rom, addr - 0x15000000 + 0x2D4B0)
        code.update({addr + 4 * i: w for i, w in enumerate(data)})
    m = EffectMachine(
        window if mode else body,
        mem,
        entry=WINDOW if mode else ENTRY,
        connected=code,
        arguments=args,
    )
    m.inner = []
    m.points = [first, second]
    m.result = out
    calls = []
    if mode:
        m.r[2] = 0x31
        code = m.code = WindowCode(m.code, m)
        code.ends = (END,)
        try:
            m.run()
        except WindowBoundary:
            pass
        else:
            raise AssertionError
        calls.append((ENTRY, args))
        assert m.r[2] == 1
    else:
        m.run()
    assert m.r[29] == STACK
    if actor and matrix:
        calls += [
            (POINT, (0x80088910, STACK - 16, MATRIX + 15 * 64)),
            (POINT, (0x8008891C, STACK - 28, MATRIX + 15 * 64)),
        ]
        velocity = [f(f(v - u) * floating(0x3DDD2F1B)) for u, v in zip(first, second)]
        x, y, z = velocity
        length = f(f(x * x) + f(z * z))
        if length >= floating(0x38D1B717):
            calls.append((CREATE, (STACK - 128, 9, 0, 0, 7, 0, 44, channel, ctx)))
            calls.append(
                (FACTORY, (STACK - 128, 0x800A4AA0, 9, 0, 0, 7, 0, 0, 0, 44, channel, ctx))
            )
            inv = f(1 / f(math.sqrt(length)))
            req = m.request
            # Verify the gaps in the descriptor against the incoming stack pattern.
            for lo, hi in ((1, 2), (6, 8), (20, 28), (70, 88)):
                assert req[lo:hi] == bytes(want[STACK - 128 + i] for i in range(lo, hi))
            assert req[0] == 23 and struct.unpack_from(">Hh", req, 2) == (0x401, 100)
            assert struct.unpack_from(">III", req, 8) == (0, 0x243A, 0xC8C8C8C8)
            assert struct.unpack_from(">IH", req, 64) == (0x401, 65535)
            assert req[28:64] == struct.pack(">9f", *first, f(z * inv), 0, f(x * inv), 1, 1, 1)
            if out:
                vec(want, OUT + 0x110, velocity + [8.11, 0.7, 1, 1, 0.007, 0.012, 0.948])
                want[OUT + 0x138] = 4
    if live is not None:
        assert [x[0] for x in m.inner] == ([CONVERT, TRANSFORM] if fixed else [TRANSFORM]) * 2
    assert calls == m.calls, (calls, m.calls)
    assert public(want) == public(m.memory), [hex(i) for i in want if want[i] != m.memory.get(i)][
        :12
    ]


class EndpointTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.source = (root / "src/game/generated_108320.c").read_text()
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, size in [
            (ENTRY, 676),
            (POINT, 392),
            (CREATE, 112),
            (CONVERT, 184),
            (TRANSFORM, 160),
            (0x80088910, 60),
            (0x800A0BE0, 16),
        ]:
            offset = (
                addr - 0x15000000 + 0x2D4B0 if addr < 0x80000000 else addr - 0x80000000 + 0x1A4AC0
            )
            start = elf_slot_offset(elf, addr, size)
            if elf[start : start + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.body = struct.unpack_from(">169I", rom, 0x108320)
        assert struct.unpack_from(">9I", rom, 0x56AAC) == (
            0x24010031,
            0x14410007,
            0x8FA40764,
            0x2825,
            0x93A60773,
            0x0D436B9C,
            0x3825,
            0x10000162,
            0x24020001,
        )

    def exercise(self, mode):
        for actor, matrix in [(0, 0), (ACTOR, 0), (ACTOR, MATRIX)]:
            for delta in [
                (0, 4, 0),
                (0.01, 0.5, 0),
                (3, 2, 4),
                (-10, 2, -4),
                (0, 0, -5),
                (8, -3, 0),
            ]:
                for out in (0, OUT):
                    for channel in (0, 255):
                        check(self.rom, self.body, mode, actor, matrix, delta, out, channel)

    def test_direct(self):
        self.exercise(False)

    def test_retail_window(self):
        self.exercise(True)

    def test_transforms(self):
        for mode in (False, True):
            for fixed in (0, 1):
                for x, z in [(0, 0), (1, 0), (0, 1), (-0.5, 0.25)]:
                    for out in (0, OUT):
                        check(
                            self.rom,
                            self.body,
                            mode,
                            ACTOR,
                            MATRIX,
                            (0, 0, 0),
                            out,
                            0xAB,
                            (fixed, x, z),
                        )

    def test_native(self):
        self.fixture = (
            self.source.split("typedef struct {\n    f32 velocityX")[0].replace(
                "#pragma intrinsic (fabsf)", ""
            )
            + DRIVER
        )
        self.run_host(CASES)


DRIVER = r"""
f32 D_80088910[1][3], D_8008891C[1][3];
s32 D_80088928[] = {15};
f32 D_8008892C[] = {0.5f}, D_80088934[] = {8.11f}, D_80088938[] = {0.7f};
f32 D_80088944[] = {0.007f}, D_80088948[] = {0.012f}, D_8008893C[] = {0.948f};
s16 D_80088930[] = {100};
u8 D_80088940[] = {4};
f32 D_800A0BE0 = 0.0001f;
static struct {u8 reserved[0x1D4]; u8 *matrix;} actor;
static EffectResult150DAE70 record;
static int calls, error, create, result, channel, context, mode;
static u8 matrices[16*64];
f32 fabsf(f32 v){return v<0?-v:v;}
f32 sqrtf(f32 v){if(v!=25.0f)error=3; return 5.0f;}
void func_15143134(f32 *v, f32 *out, u8 *matrix) {
    f32 *p=out;
    if (matrix!=matrices+960 || v!=(calls?D_8008891C[0]:D_80088910[0])) error=1;
    p[0]=1; p[1]=2; p[2]=3;
    if(calls++){
        p[0]+=mode?6:0;
        p[1]-=2;
        p[2]+=mode?-8:0;
    }
}
void *func_1513D524(void *q,u8 a,u8 b,u8 c,u8 d,u8 e,s32 size,u8 ch,s32 ctx){
    EffectRequest150DAE70 *p=q;
    if(calls!=2||create++||a!=9||b||c||d!=7||e||size!=44||ch!=channel||ctx!=context)error=2;
    if(p->kind!=23||p->mode!=0x401||p->duration!=100||p->value||p->flags!=0x243a||
       p->red!=200||p->green!=200||p->blue!=200||p->alpha!=200||p->allocationFlags!=0x401||
       p->first!=255||p->second!=255)error=4;
    if(p->position.xyz[0]!=1||p->position.xyz[1]!=2||p->position.xyz[2]!=3||p->direction.x!=-0.8f||
       p->direction.y||p->direction.z!=0.6f||p->scale.x!=1||p->scale.y!=1||p->scale.z!=1)error=5;
    return result ? &record : 0;
}
"""
CASES = r"""
int i,j,k;
for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<4;k++){
    calls=error=create=0;
    result=j&1; mode=j&2;
    channel=k*85; context=k-1;
    record.fadeStep=127;
    actor.matrix=i==2?matrices:0;
    func_150DAE70(i?(u8*)&actor:0,0,channel,context);
    if(error)return error;
    if(calls!=(i==2?2:0)||create!=(i==2&&mode))return 6;
    if(i==2&&mode&&result) {
        if(record.velocity.x!=3||record.velocity.y!=-1||record.velocity.z!=-4||
           record.scale!=8.11f||record.scaleRate!=0.7f||record.stretchY!=1||record.stretchZ!=1||
           record.rateY!=0.007f||record.rateZ!=0.012f||record.damping!=0.948f||record.fadeStep!=4)return 7;
    } else if(record.fadeStep!=127)return 8;
}
"""
