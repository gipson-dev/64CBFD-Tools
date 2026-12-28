"""Exercise the three-list ring callback through the original tick dispatcher."""

import csv
import struct, subprocess, tempfile, unittest
from itertools import product
from pathlib import Path
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_surface_particle import put, pack, words
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests import test_game_random_dispatch as native
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, START = 0x15198110, 0x1519687C
RANDOM, ANGLE, CREATE, COPY = 0x150ADA20, 0x151423D8, 0x1513D524, 0x10022EC0
A, P, RECS, OUT = 0x30000, 0x31000, 0x32000, 0x60000
TABLE, CONSTANTS = 0x800A8710, 0x800A8AB0
REQUEST, MOTION = STACK - 104, STACK - 196
DRAWS = (0, 255, 64, 0xFFFFFFFF, 1, 0x80000000, 63, 0x81234567, 0x12345678)
RATES = ((0, -1), (0.5, 0.5), (1, 0.125), (0.25, 1.75), (1.75, 1.5))
assert OUT in public({OUT: 0})


def cases():
    return product(range(2), range(4), range(len(RATES)), range(3), range(2))


def angle(arg):
    return ((arg * 13 % 97) - 48) / 64.0


def single(x):
    return floating(bits(x))


class Spawn(FactoryOracle):
    def execute(self, word):
        if word & 0xFFFF003F == 0x46000007:  # neg.s
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        else:
            super().execute(word)

    def record_call(self, t):
        counts = {ENTRY: 2, RANDOM: 0, ANGLE: 1, CREATE: 9, COPY: 3}
        args = tuple(self.arguments(counts[t]))
        self.calls.append((t, args))
        if t == CREATE:
            self.packets.append(pack(self.memory, args[0], 88))

    def hook(self, t):
        args = self.calls[-1][1]
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xD0000000 + reg
        self.f[:20] = [0xDC000000 + i for i in range(20)]
        if t == RANDOM:
            self.r[2] = next(self.draws)
        elif t == ANGLE:
            self.f[0] = bits(angle(args[0]))
        elif t == CREATE:
            self.r[2] = next(self.allocations)
        elif t == COPY:
            dst, src, size = args
            assert src == MOTION and size == 92
            for i, b in enumerate(pack(self.memory, src, size)):
                self.memory[dst + i] = b
            self.r[2] = dst
        else:
            raise AssertionError(hex(t))


def check(rom, body, preset, layout, rate, seed, policy, window=False):
    mem = {STACK + i: (i * 17 + 53) & 255 for i in range(-640, 256)}
    for addr, size in [(A, 160), (P, 144), (RECS, 144), (OUT, 1536)]:
        mem.update({addr + i: 0x57 for i in range(size)})
    for addr, size in ((TABLE, 24), (CONSTANTS, 44)):
        off = addr - 0x80000000 + 0x1A4AC0
        mem.update({addr + i: b for i, b in enumerate(rom[off:off + size])})
    i, end = [(0, 1), (1, 0), (3, 2), (2, 255)][layout]
    j = (i + 1) % 4
    put(mem, A + 148, RECS)
    put(mem, A + 152, P)
    mem[A + 37], mem[A + 46], mem[P + 105] = 4, end, preset
    put(mem, P + 64, bits(-3.25))
    initial, increment = RATES[rate]
    put(mem, P + 112, bits(initial))
    put(mem, P + 108, bits(increment))
    for k in range(4):
        for n in range(7):
            put(mem, RECS + k * 36 + n * 4, bits(4 * k - n + 0.75))
        mem[RECS + k * 36 + 33] = 0
    expected = dict(mem)
    phase = initial + increment
    expected[RECS + i * 36 + 33] = 1
    calls = [(ENTRY, (A, i))] if window else []
    packets = []
    draws = DRAWS[seed:] + DRAWS[:seed] + DRAWS
    allocations = [OUT + k * 512 if (k + policy) % 2 else 0 for k in range(3)]
    if phase > 1 and j != end:
        calls.append((RANDOM, ()))
        w, h, life, span = struct.unpack(">ffhh", pack(mem, TABLE + 12 * preset, 12))
        c = struct.unpack(">11f", pack(mem, CONSTANTS, 44))
        assert c[:2] == (25137, 6733) and c[-1] == single(0.8)
        a, b = single(w * c[5]), single(w * c[6])
        d, e = single(h * c[7]), single(h * c[8])
        width, height = single((a + b) / 2), single((d + e) / 2)
        motion = bytearray(pack(mem, MOTION, 92))
        struct.pack_into(">7fhhff", motion, 0, a, b, width, d, e, h * c[9], height, 0, 0, *c[:2])
        struct.pack_into(">h", motion, 44, 0)
        motion[48:72] = b"".join(pack(mem, RECS + k * 36 + 12, 12) for k in (j, i))
        struct.pack_into(">4fhh", motion, 72, -3.25, *c[2:5], 8, 32)
        request = bytearray(pack(mem, REQUEST, 88))
        request[0] = 20 - (draws[0] & 1)
        struct.pack_into(">h", request, 2, 0x301)
        struct.pack_into(">ii4Bff", request, 8, 0, 15935, 0, 0, 0, 104, width, height)
        struct.pack_into(">fffIBB", request, 52, 1, 0, 1, 0x40000001, 255, 255)
        for k, result in enumerate(allocations):
            yaw, pitch, delta, flip = draws[1 + 4*k:5 + 4*k]
            args = [(x & 255) for x in (yaw - 64, yaw, pitch - 64, pitch)]
            calls.extend([(RANDOM, ()), (RANDOM, ())])
            calls.extend((ANGLE, (arg,)) for arg in args)
            calls.extend([(RANDOM, ()), (RANDOM, ())])
            calls.append((CREATE, (REQUEST, 10, 11, 0, 9, 2 | (flip & 1), 92, 255, 0)))
            struct.pack_into(">h", request, 4, life + delta % (span + 1))
            u, v, s, t = map(angle, args)
            radius = single((4 * j - 5.25) * c[10])
            planar = single(radius * t)
            offset = [single(planar * u), single(-radius * s), single(planar * v)]
            for idx, point in enumerate((j, i)):
                for axis, value in enumerate(offset):
                    struct.pack_into(">f", request, 28 + 12 * idx + 4 * axis, 4 * point - axis + 0.75 + value)
            packets.append(bytes(request))
            if result:
                calls.append((COPY, (result + 272, MOTION, 92)))
                expected.update({result + 272 + n: byte for n, byte in enumerate(motion)})
            phase -= 1
            if phase <= 1:
                break
    put(expected, P + 112, bits(phase))
    links = {ENTRY + 4 * k: w for k, w in enumerate(body)} if window else {}
    m = Spawn(words(rom, START, 9) if window else body, mem, entry=START if window else ENTRY,
              arguments=(A, i), connected=links)
    m.draws = iter(draws)
    m.allocations = iter(allocations)
    m.packets = []
    if window:
        m.r[2], m.r[7], m.r[16], m.r[17] = RECS + 36 * i, P, A, i
        m.code = WindowCode(m.code, m)
        m.code.ends = (0x151968A0,)
        m.code[0x151968A0] = 0
    try:
        m.run()
    except WindowBoundary:
        assert window
    else:
        assert not window
    assert m.r[29] == STACK
    assert m.calls == calls, (m.calls, calls)
    assert m.packets == packets, (m.packets, packets)
    assert public(m.memory) == public(expected), [
        (hex(a), m.memory.get(a), v) for a, v in public(expected).items() if m.memory.get(a) != v
    ][:10]
    return m


class RingSpawnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, offset, size in [
            (ENTRY, 0x1C55C0, 1120),
            (0x15196748, 0x1C3BF8, 1028),
            (TABLE, 0x24D1D0, 24),
            (CONSTANTS, 0x24D570, 44),
        ]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start : start + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.body = words(rom, ENTRY, 280)
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        src = (root / "src/game/generated_1C2C60.c").read_text()
        cls.fixture = (
            r"""
#define NULL ((void*)0)
typedef unsigned char u8;
typedef signed char s8;
typedef short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned int u32;
void *memcpy(void *, const void *, u32);
s32 func_150ADA20(void);
typedef float f32;
typedef struct {u8 unused[812];} struct127;
"""
            + src[
                src.index(
                    "typedef struct { f32 axis[3]; } EffectPoint15196438;"
                ) : src.index("} EffectPayload15196438;")
                + len("} EffectPayload15196438;")
            ]
            + src[
                src.index(
                    "typedef struct {\n    EffectPoint15196438 point;\n    f32 velocity"
                ) : src.index("} EffectRecord15196748;")
                + len("} EffectRecord15196748;")
            ]
            + "f32 func_151423D8(u8);\n"
            + src[src.index("typedef struct {\n    f32 widthScale, heightScale;") :
                  src.index("\n}", src.index("void func_15198110(u8 *owner,")) + 2]
            + r"""
static u8 owner[160] __attribute__((aligned(8)));
static EffectPayload15196438 payload;
static EffectRecord15196748 records[4];
static u8 output[3][400] __attribute__((aligned(8)));
static int error,seed,draw,emitted,policy,angles,idx,next;
static u32 randoms[]={0,255,64,0xffffffff,1,0x80000000,63,0x81234567,0x12345678};
RingSpawnPreset15198110 D_800A8710[]={{1,1,9,12},{0x1.4fdf3cp-1f,1.3f,5,12}};
f32 D_800A8AB8=.828f,D_800A8ABC=.753f,D_800A8AC0=-.012f;
f32 D_800A8AC4=30.090544f,D_800A8AC8=18.355232f,D_800A8ACC=3.96174f;
f32 D_800A8AD0=2.919177f,D_800A8AD4=8.116549f;
static u32 at(int n){return randoms[(seed+n)%9];}
static f32 angle(u8 a){return (int)((a*13)%97-48)/64.f;}
s32 func_150ADA20(void){return (s32)at(draw++);}
f32 func_151423D8(u8 a){
    int k=angles++;
    if(a!=(u8)(at(1+4*(k/4)+(k%4)/2)-((k&1)?0:64)))error=3;
    return angle(a);
}
void *func_1513D524(void *p,u8 kind,u8 mode,u8 first,u8 setup,u8 flags,s32 size,u8 channel,s32 ctx){
    RingSpawnRequest15198110 *r=p;
    int k=emitted++, start=1+4*k;
    u8 yaw=at(start),pitch=at(start+1);
    f32 radius=records[next].size*.8f, plane=radius*angle(pitch);
    f32 offset[3]={plane*angle(yaw-64),-radius*angle(pitch-64),plane*angle(yaw)};
    if(k>=3 || draw!=start+4 || angles!=4*k+4 || kind!=10 || mode!=11 || first || setup!=9 ||
       flags!=(2|(at(start+3)&1)) || size!=92 || channel!=255 || ctx)error=4;
    if(r->kind!=20-(at(0)&1) || r->mode!=0x301 || r->lifetime!=D_800A8710[payload.field69].lifetime+ (s32)(at(start+2)%13) ||
       r->field08 || r->field0C!=15935 || r->flags!=0x40000001 || r->alpha!=104 ||
       r->subtype!=255 || r->opacity!=255 || r->red || r->green || r->blue)error=5;
    for(int j=0;j<3;j++){
        if(r->start.axis[j]!=records[next].point.axis[j]+offset[j] ||
           r->end.axis[j]!=records[idx].point.axis[j]+offset[j])error=6;
    }
    return k<3 && (k+policy)%2 ? output[k] : NULL;
}
void *memcpy(void *d,const void *s,u32 n){
    for(u32 i=0;i<n;i++)((u8*)d)[i]=((const u8*)s)[i];
    return d;
}
"""
        )

    def test_segment_literal_pool(self):
        from tools import check_actor_ring_proximity_151987cc_pool as binder

        root = Path(__file__).resolve().parents[2]
        profile = root / "conker/game_flamethrower_15198570_owner.json"
        obj = self.path / "owner.o"
        args = (
            "-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared "
            "-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 "
            "-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR "
            "-I include/libc -I src/libultra/os -I src/libultra/audio -I src/libultra/io "
            "-O2 -g3 -mips2 -o32"
        )
        self.assertFalse(any(c.isspace() for c in str(obj)))
        subprocess.run(
            ["../ido/ido5.3_recomp/cc", *args.split(), "-o", str(obj), "src/game/generated_1C2C60.c"],
            cwd=root / "conker", check=True,
        )
        result = binder.verify(obj, profile)
        self.assertEqual(result["literal_bytes"], 24)
        self.assertEqual(result["discarded_zero_alignment_bytes"], 8)
        self.assertEqual(result["retail_symbols"][-3:], ["D_800A8AB0", "D_800A8AB4", "D_800A8AD8"])
        # Compare IDO after literal binding, before the word patch stage.
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob
        from tools.experiments.game_actor_state_tick_integration import symbol_rows

        assembly = self.path / "bound.s"
        bound = self.path / "bound.o"
        assembly.write_text(binder.bind_assembly(obj, profile))
        subprocess.run(["mips-linux-gnu-as", "-EB", "-march=vr4300", "-mabi=32",
                        "-o", bound, assembly], check=True)
        name = "func_15198110"
        game = root / "conker"
        code, refs = payload(bound, name)
        self.assertEqual((len(code), len(refs)), (1120, 35))
        self.assertEqual((code, refs), payload(game / "build/src/game/generated_1C2C60.c.o", name))
        elf = (game / "build/conker.us.elf").read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        self.assertEqual(tuple(bound_blob(code, refs, symbols)), tuple(self.body))
        with (game / "retail_word_patches.us.csv").open(newline="") as stream:
            self.assertFalse(any(row["function"] == name for row in csv.DictReader(stream)))

        data = obj.read_bytes()
        start = data.index(bytes.fromhex("451c40003dcccccd3d4ccccd46c4620045d268003f4ccccd"))
        for offset in range(32):
            changed = bytearray(data)
            changed[start + offset] ^= 1
            obj.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "Literal bits"):
                binder.verify(obj, profile)

    def test_guest(self):
        for case in cases():
            check(self.rom, self.body, *case)

    def test_tick_dispatch(self):
        for case in cases():
            check(self.rom, self.body, *case, window=True)

    def test_native(self):
        native.GameRandomDispatchTests.run_host(
            self,
            r"""
    _Static_assert(sizeof(RingSpawnMotion15198110)==92 && sizeof(RingSpawnRequest15198110)==88,"packet layout");
    _Static_assert(sizeof(void*)==4 && sizeof(EffectRecord15196748)==36,"o32");
    *(EffectRecord15196748**)(owner+148)=records;
    *(EffectPayload15196438**)(owner+152)=&payload;
    owner[37]=4;
    payload.firstScale=-3.25f;
    int indices[]={0,1,3,2},ends[]={1,0,2,255};
    f32 init[]={0,.5f,1,.25f,1.75f},rate[]={-1,.5f,.125f,1.75f,1.5f};
    for(int p=0;p<2;p++)for(int i=0;i<4;i++)for(int r=0;r<5;r++)
    for(seed=0;seed<3;seed++)for(policy=0;policy<2;policy++){
        idx=indices[i];next=(idx+1)%4;owner[46]=ends[i];
        payload.field69=p;payload.field70=init[r];payload.field6C=rate[r];
        for(int k=0;k<4;k++){
            records[k].field21=0;
            records[k].size=4*k-5.25f;
            for(int j=0;j<3;j++){
                records[k].point.axis[j]=4*k-j+.75f;
                records[k].velocity[j]=4*k-j-2.25f;
            }
        }
        for(int k=0;k<3;k++)for(int j=0;j<400;j++)output[k][j]=87;
        f32 remaining=init[r]+rate[r];
        draw=angles=emitted=0;
        func_15198110(owner,idx);
        if(error)return error;
        int n=0;
        while(remaining>1 && next!=ends[i]){remaining--;n++;}
        if(payload.field70!=remaining || emitted!=n || draw!=(n?n*4+1:0))return 7;
        for(int k=0;k<4;k++)if(records[k].field21!=(k==idx))return 8;
        for(int k=0;k<3;k++){
            int copied=k<n && (k+policy)%2;
            for(int j=0;j<400;j++)if((!copied || j<272 || j>=364) && output[k][j]!=87)return 9;
            if(!copied)continue;
            RingSpawnMotion15198110 *m=(void *)(output[k]+272);
            if(m->startValue!=25137 || m->endValue!=6733 || m->scale!=-3.25f ||
               m->field58!=8 || m->field5A!=32 || m->field2C || m->field1C || m->field1E ||
               m->width!=(m->startWidth+m->endWidth)*.5f ||
               m->height!=(m->startHeight+m->endHeight)*.5f)return 10;
            for(int j=0;j<3;j++)if(m->startVelocity.axis[j]!=records[next].velocity[j] ||
                m->endVelocity.axis[j]!=records[idx].velocity[j])return 11;
        }
    }
""",
        )
