"""Exercise the three-list ring callback through the original tick dispatcher."""

import struct, tempfile, unittest
from itertools import product
from pathlib import Path
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_surface_particle import put, pack, words
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests import test_game_random_dispatch as native
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY = 0x1519897C
START = 0x15196AAC
SELECT, CHANGE, HEIGHT = 0x15183ACC, 0x15168B10, 0x1510F8D8
A, P, ACT, STATE, RECS = 0x30000, 0x31000, 0x32000, 0x33000, 0x34000
OBJ = 0x60000
assert OBJ in public({OBJ: 0})
POOL, DEPTH, NEXT, DATA = 0x800DCE50, 0x800DD190, 0x800DD198, 0x800DDE80
LISTS, TABLE = 0x8008F8A0, 0x8008F880


class Ring(FactoryOracle):
    def execute(self, w):
        op = w >> 26
        if op not in (38, 46):
            return super().execute(w)
        # lwr/swr copy the three selected list IDs. The fourth byte is untouched.
        p = self.r[w >> 21 & 31] + ((w & 65535) ^ 32768) - 32768
        rt = w >> 16 & 31
        assert p % 4 == 2
        prior = self.own_instruction
        self.own_instruction = True
        self.dispatched_word = w
        try:
            if op == 38:
                self.r[rt] = (self.r[rt] & 0xFF000000) | int.from_bytes(
                    pack(self.memory, p - 2, 3), "big"
                )
            else:
                for i, v in enumerate((self.r[rt] & 0xFFFFFF).to_bytes(3, "big")):
                    self.memory[p - 2 + i] = v
            self.trace.append(
                ("R" if op == 38 else "W", p - 2, 3, self.r[rt] & 0xFFFFFF)
            )
        finally:
            self.own_instruction = prior

    def record_call(self, t):
        args = tuple(self.arguments({ENTRY: 1, SELECT: 1, CHANGE: 2, HEIGHT: 4}[t]))
        self.calls.append((t, args))

    def hook(self, t):
        args = self.calls[-1][1]
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xDC000000 + i
        self.f[:20] = [0xDD000000 + i for i in range(20)]
        if t == CHANGE:
            obj = args[0]
            if self.mutate:
                put(self.memory, obj + 8, 0)
                put(self.memory, obj + 0x98, bits(-7.75))
                put(self.memory, DATA + 108, 0x12345678)
        elif t == HEIGHT:
            self.r[2] = 0xFFFFFF8F
        elif t != SELECT:
            raise AssertionError(hex(t))


def cases():
    return product(range(3), range(4), range(6), [False, True])


def check(rom, body, state, layout, style, mutate, window=False):
    mem = {STACK + i: (i * 17 + 53) & 255 for i in range(-640, 256)}
    for a, n in [
        (A, 160),
        (P, 128),
        (ACT, 816),
        (STATE, 100),
        (RECS, 144),
        (NEXT, 24),
        (OBJ, 4 * 256),
    ]:
        mem.update({a + i: 0x57 for i in range(n)})
    for addr, size in ((LISTS, 4), (TABLE, 12)):
        offset = addr - 0x80000000 + 0x1A4AC0
        mem.update({addr + i: b for i, b in enumerate(rom[offset : offset + size])})
    assert pack(mem, LISTS, 3) == bytes((21, 22, 23))
    for a, x in [
        (A + 148, RECS),
        (A + 152, P),
        (P, ACT),
        (ACT + 796, STATE if state else 0),
        (DATA + 108, 0x55556666),
    ]:
        put(mem, a, x)
    put(mem, ACT + 760, 0xBFED, 2)
    mem[STATE + 88] = int(state == 2)
    mem[P + 97] = 1
    mem[DEPTH] = 0xFF if mutate else 2
    start, end = [(2, 2), (0, 1), (3, 1), (0, 3)][layout]
    mem[A + 45] = start
    mem[A + 46] = end
    mem[A + 37] = 4
    heads = (
        [0, 0, 0]
        if style == 0
        else [OBJ, 0, OBJ + 512]
        if style == 1
        else [OBJ, OBJ + 256, OBJ + 512]
    )
    for i, x in enumerate(heads):
        put(mem, POOL + 4 * (21 + i), x)
    for i in range(4):
        obj = OBJ + i * 256
        put(mem, obj + 8, OBJ + 768 if i == 0 else 0)
        for j, v in enumerate((2.5, -3.75, 4.25)):
            put(mem, obj + 152 + 4 * j, bits(v))
        for j, v in enumerate(
            ((32.5 if style in (2, 4) else 33.5 if style == 5 else 2.5), -3.75, 4.25)
        ):
            put(mem, RECS + 36 * i + 4 * j, bits(v))
        put(mem, RECS + 36 * i + 24, bits(1 if style >= 3 else 0))
    expected = dict(mem)
    visited = []
    calls = [(ENTRY, (A,))] if window else []
    if state == 1:
        put(expected, ACT + 760, 0xBEED, 2)
    if state == 2:
        for obj in heads:
            if not obj:
                continue
            cursor = end
            while obj:
                visited.append(obj + 8)
                nxt = int.from_bytes(pack(expected, obj + 8, 4), "big")
                put(expected, NEXT + (0 if mutate else 12), nxt)
                while cursor != start:
                    cursor = cursor - 1 if cursor else 3
                    if style in (2, 5):
                        continue
                    calls.extend(
                        [
                            (SELECT, (5,)),
                            (CHANGE, (obj, 24)),
                            (
                                HEIGHT,
                                ((-7 if mutate else 2) & 0xFFFFFFFF, 0xFFFFFFFD, 4, 0),
                            ),
                        ]
                    )
                    if mutate:
                        put(expected, obj + 8, 0)
                        put(expected, obj + 152, bits(-7.75))
                        put(expected, DATA + 108, 0x12345678)
                    expected[obj + 237] = 5
                    expected[obj + 145] = 4
                    put(expected, obj + 146, 9, 2)
                    for offset, value in [
                        (148, 0x12345678 if mutate else 0x55556666),
                        (168, bits(40)),
                        (184, bits(40)),
                        (180, 0),
                        (200, bits(-113)),
                    ]:
                        put(expected, obj + offset, value)
                obj = nxt
    links = {ENTRY + 4 * i: w for i, w in enumerate(body)} if window else {}
    m = Ring(
        words(rom, START, 13) if window else body,
        mem,
        entry=START if window else ENTRY,
        arguments=(A,),
        connected=links,
    )
    m.mutate = mutate
    if window:
        m.r[7] = P
        m.r[16] = A
        m.r[17] = 0xFFFFFFFF
        m.code = WindowCode(m.code, m)
        m.code.ends = (0x15196AE8 if state == 2 else 0x15196AE0,)
        for pc in m.code.ends:
            m.code[pc] = 0
    try:
        m.run()
    except WindowBoundary:
        assert window
    else:
        assert not window
    assert m.r[29] == STACK and m.r[2] == int(state == 2)
    assert [
        a
        for op, a, n, v in m.trace
        if op == "R" and OBJ <= a < OBJ + 1024 and a % 256 == 8
    ] == visited
    assert m.calls == calls, (m.calls, calls)
    assert public(m.memory) == public(expected), [
        (hex(a), m.memory.get(a), v)
        for a, v in public(expected).items()
        if m.memory.get(a) != v
    ][:10]
    return m


class RingListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for addr, offset, size in [
            (ENTRY, 0x1C5E2C, 740),
            (0x15196748, 0x1C3BF8, 1028),
            (TABLE, 0x234340, 12),
            (LISTS, 0x234360, 4),
        ]:
            start = elf_slot_offset(elf, addr, size)
            if elf[start : start + size] != rom[offset : offset + size]:
                raise AssertionError(hex(addr))
        cls.body = words(rom, ENTRY, 185)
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
            + src[
                src.index(
                    "typedef struct { u8 index[3]; } RingLists1519897C;"
                ) : src.index("s32 func_15198C60(")
            ]
            + r"""
RingLists1519897C D_8008F8A0={{21,22,23}};
u8 D_800DCE50[0x340] __attribute__((aligned(4)));
s8 D_800DD190;
void *D_800DD198[6];
s32 D_800DDE80[55];
static u8 owner[160] __attribute__((aligned(4)));
static u8 actor[816] __attribute__((aligned(4)));
static u8 state[100], objects[4][256] __attribute__((aligned(4)));
static EffectPayload15196438 payload;
static EffectRecord15196748 points[4];
static int stage, calls, error, mutate;
void func_15183ACC(s32 i) {
    if(stage || i!=5)error=1;
    stage=1;
}
void func_15168B10(s32 p,s32 kind) {
    u8 *o=(u8*)p;
    if(stage!=1 || kind!=24 || o==objects[3])error=2;
    if(mutate){
        *(u8**)(o+8)=NULL;
        *(f32*)(o+152)=-7.75f;
        D_800DDE80[27]=55;
    }
    stage=2;
}
s32 func_1510F8D8(s32 x,s32 y,s32 z,u8 **surface) {
    if(stage!=2 || x!=(mutate?-7:2) || y!=-3 || z!=4 || surface)error=3;
    calls++;
    stage=0;
    return -113;
}
"""
        )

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
    _Static_assert(sizeof(EffectRecord15196748)==36 && sizeof(void*)==4,"32-bit layout");
    int starts[4]={2,0,3,0},ends[4]={2,1,1,3},counts[4]={0,1,2,3};
    *(EffectRecord15196748**)(owner+148)=points;
    *(EffectPayload15196438**)(owner+152)=&payload;
    payload.owner=(struct127*)actor;
    for(int active=0;active<3;active++)for(int layout=0;layout<4;layout++)
    for(int style=0;style<6;style++)for(mutate=0;mutate<2;mutate++){
        *(u8**)(actor+796)=active?state:NULL;
        state[88]=active==2;
        *(u16*)(actor+760)=0xbfed;
        owner[45]=starts[layout];owner[46]=ends[layout];owner[37]=4;
        D_800DD190=mutate?-1:2;
        D_800DDE80[27]=44;
        calls=0;
        for(int i=0;i<4;i++){
            u8 *o=objects[i];
            *(u8**)(o+8)=i?NULL:objects[3];
            *(f32*)(o+152)=2.5f;*(f32*)(o+156)=-3.75f;*(f32*)(o+160)=4.25f;
            points[i].point.axis[0]=(style==2 || style==4)?32.5f:style==5?33.5f:2.5f;
            points[i].point.axis[1]=-3.75f;points[i].point.axis[2]=4.25f;
            points[i].size=style>=3?1:0;
            o[145]=0;
            if(i<3)((u8**)D_800DCE50)[21+i]=(!style || (style==1 && i==1))?NULL:o;
        }
        if(func_1519897C(owner)!=(active==2))return 4;
        if(error)return error;
        if(stage || D_800DD190!=(mutate?-1:2) || *(u16*)(actor+760)!=(active==1?0xbeed:0xbfed))return 5;
        int hits=(active==2 && style && style!=2 && style!=5)?counts[layout]:0;
        if(calls!=hits*(style==1?2:3))return 6;
        for(int i=0;i<4;i++){
            u8 *o=objects[i];
            if(!hits || i==3 || (style==1 && i==1)){
                if(o[145])return 7;
            }else if(o[145]!=4 || o[237]!=5 || *(s16*)(o+146)!=9 ||
                     *(s32*)(o+148)!=(mutate?55:44) || *(f32*)(o+168)!=40 ||
                     *(f32*)(o+184)!=40 || *(f32*)(o+180)!=0 || *(f32*)(o+200)!=-113)return 8;
        }
    }
""",
        )
