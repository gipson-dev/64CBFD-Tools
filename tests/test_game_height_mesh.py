"""Exercise the height mesh through both record dispatch paths and the original matrix helpers."""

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


ENTRY, ROTATE, SAMPLE, TRANSFORM = 0x15182C5C, 0x150A8050, 0x15182F58, 0x150A7960
MESH, SRC, DST, OTHER, DATA, CURVE = 0x30000, 0x50000, 0x60000, 0x70000, 0x80000, 0x90000
COS, SIN = 0x150AD780, 0x150AD78C


def f(x):
    return floating(bits(x))


class MeshOracle(FactoryOracle):
    def get(self, addr, size):
        if CURVE <= addr < CURVE + 512:
            self.curve_reads.append((addr, size))
        return super().get(addr, size)

    def execute(self, w):
        # neg.s flips only the sign bit.
        if w >> 21 == 0x230 and w & 63 == 7:
            self.f[(w >> 6) & 31] = self.f[(w >> 11) & 31] ^ 0x80000000
        else:
            super().execute(w)

    def record_call(self, target):
        args = (
            (self.f[12],)
            if target in (COS, SIN)
            else tuple(self.arguments({ENTRY: 1, ROTATE: 4, SAMPLE: 2, TRANSFORM: 7}[target]))
        )
        self.calls.append((target, args))

    def hook(self, target):
        args = self.calls[-1][1]
        for i in (1, *range(2, 16), 24, 25):
            self.r[i] = 0xAC000000 + i
        self.f[:20] = [0xAD000000 + i for i in range(20)]
        assert target in (COS, SIN)
        if self.switch:
            # A change during matrix setup must not retarget the saved destination.
            self.memory[0x800BE9C0] ^= 1
            self.switch = False
        self.f[0] = bits((math.cos if target == COS else math.sin)(floating(args[0])))


def half(mem, a, x):
    mem[a] = x >> 8 & 255
    mem[a + 1] = x & 255


def check(rom, body, channel, buffer, count, group, switch=False):
    factor = struct.unpack_from(">I", rom, 0x1A4AC0 + 0x9F6C0)[0]
    deg = [29, 118][1 - channel]
    angle = f(-deg * floating(factor))
    co = f(math.cos(angle))
    si = f(math.sin(angle))
    m = {STACK + i: (i * 53 + 3) & 255 for i in range(-512, 256)}
    put(m, 0x8009F6C0, factor)
    for base in [MESH, SRC, DST, OTHER, DATA, CURVE]:
        m.update({base + i: (i * 17 + 19) & 255 for i in range(-3, 512)})
    put(m, MESH + 0x3C, channel)
    for i, n in enumerate([7, -9, 16]):
        half(m, MESH + 16 + i * 2, n)
    put(m, MESH + 32 + 4 * buffer, DST)
    put(m, MESH + 36 - 4 * buffer, OTHER)
    put(m, MESH + 40, SRC)
    m[0x800BE9C0] = buffer
    m[0x800DDE54 + channel] = 1 - channel
    addr = 0x8008D058 + 24 * (1 - channel)
    m.update({addr + i: rom[addr - 0x80000000 + 0x1A4AC0 + i] for i in range(12)})
    assert struct.unpack_from(">Ihh", bytes(m[addr + i] for i in range(12)), 0)[0] == 0xBAC30C31
    assert struct.unpack(">hh", bytes(m[addr + i] for i in range(8, 12))) == (deg, 1 - channel)
    put(m, 0x800DBEF4, MESH)
    half(m, MESH + 160 * (1 - channel) + 22, count)
    put(m, 0x800DDE60 + channel * 4, CURVE)
    for i in range(40):
        put(m, CURVE + i * 12 + 8, bits((i - 2) * 16))
    # Cover both clamps, a negative offset and interpolation near sample 39.
    zs = [1, 0, -8, -647, -700]
    dy = [-2, -2, -2, 36, 37]
    for i, z in enumerate(zs):
        for j, v in enumerate([i - 3, i * 2, z]):
            half(m, SRC + i * 16 + 2 * j, v)
    put(m, 0x800DBEF0, 1 - group)
    put(m, 0x800DBF98, 0)
    put(m, 0x80087380, group)
    put(m, 0x800D23C0, DATA)
    half(m, DATA + 2, 1)
    half(m, DATA + 8, 0x2000)
    m[MESH + 0x6F] = 0x40
    m[MESH + 0x6E] = 0
    preset = struct.unpack_from(">III", rom, 0x22D750 + 12 * 58)
    assert preset == (ENTRY, 0, 1)
    put(m, MESH + 0x38, preset[0])
    put(m, MESH + 0x78, preset[1])
    m[MESH + 0x92] = preset[2]
    want = dict(m)
    mtx = STACK - 96 - 64
    calls = [(ENTRY, (MESH,)), (ROTATE, (mtx, 0, bits(-deg), 0))]
    for a in (0, angle, 0):
        calls.extend([(COS, (bits(a),)), (SIN, (bits(a),))])
    for i in range(count):
        calls.append((SAMPLE, (zs[i] & 0xFFFFFFFF, channel)))
        calls.append(
            (
                TRANSFORM,
                (mtx, bits(i - 3), bits(2 * i + dy[i]), bits(zs[i]), mtx - 4, mtx - 8, mtx - 12),
            )
        )
        for j, v in enumerate(
            [
                int(f(7 + f(f((i - 3) * co) + f(zs[i] * si)))),
                2 * i + dy[i] - 9,
                int(f(16 + f(f((i - 3) * -si) + f(zs[i] * co)))),
            ]
        ):
            half(want, DST + i * 16 + 2 * j, v)
    conn = {SAMPLE + i * 4: w for i, w in enumerate(struct.unpack_from(">33I", rom, 0x1B0408))}
    conn.update({ENTRY + i * 4: w for i, w in enumerate(body)})
    for a, n in [(ROTATE, 84), (TRANSFORM, 40)]:
        conn.update(
            {
                a + 4 * i: w
                for i, w in enumerate(struct.unpack_from(">%dI" % n, rom, a - 0x15000000 + 0x2D4B0))
            }
        )
    parent = struct.unpack_from(">127I", rom, 0x141304)
    t = MeshOracle(parent, m, entry=0x15113E54, arguments=(0,), connected=conn)
    t.curve_reads = []
    t.switch = switch
    if switch:
        want[0x800BE9C0] ^= 1
    t.run()
    assert (0x15113FC0 if group else 0x15113EE8) in t.visits
    # Even at a clamped endpoint with zero fractional weight, both reads must stay in bounds.
    indices = [0, 1, 0, 1, 0, 1, 38, 39, 39, 39][: 2 * count]
    assert t.curve_reads == [(CURVE + 12 * i + 8, 4) for i in indices], t.curve_reads
    assert t.r[29] == STACK and t.calls == calls, (t.calls, calls)
    assert public(want) == public(t.memory), [
        (hex(i), want[i], t.memory.get(i)) for i in want if want[i] != t.memory.get(i)
    ][:12]


class HeightMeshTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, size in [
            (ENTRY, 764),
            (ROTATE, 336),
            (TRANSFORM, 160),
            (SAMPLE, 132),
            (0x15113E54, 508),
            (0x1509E900, 1140),
            (0x80088F48, 12),
            (0x8008D058, 12),
            (0x8008D070, 12),
            (0x8009F6C0, 4),
        ]:
            offset = (
                addr - 0x15000000 + 0x2D4B0 if addr < 0x80000000 else addr - 0x80000000 + 0x1A4AC0
            )
            p = elf_slot_offset(elf, addr, size)
            if elf[p : p + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.body = struct.unpack_from(">191I", elf, elf_slot_offset(elf, ENTRY, 764))
        cls.fixture = (root / "src/game/generated_1AFC80.c").read_text().split("s32 func_15182FDC")[
            0
        ] + DRIVER

    def test_dispatch(self):
        for channel in [0, 1]:
            for buffer in [0, 1]:
                for count in range(6):
                    for group in [0, 1]:
                        check(self.rom, self.body, channel, buffer, count, group)

    def test_buffer_selection(self):
        for channel in [0, 1]:
            for buffer in [0, 1]:
                for group in [0, 1]:
                    check(self.rom, self.body, channel, buffer, 5, group, True)

    def test_native(self):
        self.run_host(CASES)


DRIVER = r"""
u8 D_800DDE54[2], D_800BE9C0;
s16 D_8008D060[2][12], D_8008D062[2][12];
struct1AFC80Coefficient D_8008D058[2];
HeightMesh15182C5C *D_800DBEF4;
HeightSample15182C5C *D_800DDE60[2];
static HeightSample15182C5C curve[40];
static HeightMesh15182C5C info[2];
static HeightMesh15182C5C mesh;
static Vtx v[3][5];
static int calls,initial,err;
static f32 (*active)[4];
void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z){
    if(x||z||y!=-70.0f||initial++)err=1;
    active=m;
}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c){
    if(m!=active||!initial||calls>=5)err=2;
    if(calls>=5)return;
    if(x!=calls-3||z!=v[2][calls].v.ob[2])err=3;
    *a=x+1.5f;*b=y-0.5f;*c=z*2;
    calls++;
}
"""
CASES = r"""
int i,j,k,n;
int zs[5]={-1,0,1,77,100};
int dy[5]={-2,-2,-2,36,37};
if(sizeof(mesh)!=160||sizeof(*info)!=160||sizeof(Vtx)!=16)return 4;
for(i=0;i<40;i++)curve[i].height=(i-2)*16;
mesh.x=7;mesh.y=-9;mesh.z=16;
mesh.buffers[0]=v[0];mesh.buffers[1]=v[1];mesh.source=v[2];
D_800DBEF4=info;
for(i=0;i<5;i++){
 v[2][i].v.ob[0]=i-3;v[2][i].v.ob[1]=2*i;v[2][i].v.ob[2]=zs[i];
}
for(j=0;j<2;j++)for(k=0;k<2;k++)for(n=0;n<=5;n++){
 for(i=0;i<5;i++){
  v[0][i].v.ob[0]=v[1][i].v.ob[0]=99;
  v[0][i].v.flag=v[1][i].v.flag=0x5555;
 }
 mesh.channel=j;D_800DDE54[j]=1-j;
 D_800DDE60[j]=curve;D_800DDE60[1-j]=0;
 D_8008D058[1-j].coefficient=0.0125f;
 D_8008D060[1-j][0]=70;D_8008D062[1-j][0]=j;
 info[j].vertexCount=n;D_800BE9C0=k;
 calls=initial=err=0;
 func_15182C5C(&mesh);
 if(err)return err;
 if(calls!=n||initial!=1)return 5;
 for(i=0;i<5;i++){
  if(v[1-k][i].v.ob[0]!=99||v[k][i].v.flag!=0x5555)return 6;
  if(i>=n){if(v[k][i].v.ob[0]!=99)return 7;continue;}
  if(v[k][i].v.ob[0]!=i+5)return 8;
  if(v[k][i].v.ob[1]!=(int)(2*i+dy[i]-9.5f))return 9;
  if(v[k][i].v.ob[2]!=16+zs[i]*2)return 10;
 }
}
"""
