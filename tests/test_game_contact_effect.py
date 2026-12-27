"""Check the actor contact effect against the US instructions and in native C."""
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY, ACTOR, LITERALS = 'func_150D85AC', 0x150D85AC, 0x200000, 0x800A0B18
SETUP, PROBE, SAMPLE, RANDOM = 0x1504715C, 0x15046C80, 0x150ADA68, 0x150ADA20
GROUND, POINT, EMIT = 0x150E7FEC, 0x150E83AC, 0x15153634
DRAWS = [(0, 0, 0), (85, 250, 61), (86, 251, 62), (0xFFFFFFFF, 0x80000000, 128),
         (0x80000000, 0xFFFFFFFF, 0xFFFFFFFF), (443, 86, 998)]
CASES = [(found, flags, mutate, i) for found, flags in ((0, 1), (1, 0), (1, 2), (1, 1), (-1, 255))
         for mutate in range(4) for i in range(len(DRAWS))]
# The emitter receives a 108-byte structure. Only initialized fields are compared.
FIELDS = [(0, 2), (2, 2), (4, 1), (6, 2), (8, 4), (12, 4), (16, 2), (18, 2),
          (20, 4), (24, 4)] + [(i, 1) for i in range(28, 38)] + [
    (i, 2) for i in range(38, 44, 2)] + [(i, 4) for i in range(44, 68, 4)] + [
    (i, 2) for i in range(68, 76, 2)] + [(i, 4) for i in range(76, 96, 4)] + [
    (i, 1) for i in range(96, 101)] + [(104, 4)]


class ContactGuest(GridGuest):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            self.lo, self.hi = divmod(self.r[word >> 21 & 31], self.r[word >> 16 & 31])
        else:
            super().execute(word)

    def intercept(self, fn):
        a, b, c, d = self.r[4:8]
        sp, draw = self.STACK-240, self.case[3]
        assert self.r[29] == sp
        ground, probe, pos = sp+180, sp+216, sp+228
        found, flags, mutate, _ = self.case
        result = 0xDEADBEEF
        args = []
        if fn == SETUP:
            assert (a, b) == (ground, ACTOR)
            self.put(ground+4, 0xCAFE, 2)
            self.put(ground+28, 0, 1)
            self.put(ACTOR+0x180, bits(-77.), 4)
        elif fn == PROBE:
            assert (a, b, d) == (probe, 0, ground)
            args = [self.get(a+i, 4) for i in (0, 4, 8)]+[c]
            self.put(ground+28, flags, 1)
            self.put(ground, bits(-14.5), 4)
            self.put(probe, bits(98.), 4)
            self.put(probe+8, bits(99.), 4)
            result = found & 0xFFFFFFFF
        elif fn == SAMPLE:
            result = bits(draw/8.)
        elif fn == RANDOM:
            result = DRAWS[draw][self.draws]
            self.draws += 1
        elif fn == GROUND:
            assert (c, d) == (ground+4, pos)
            args = [self.f[12], b, self.get(c, 2)]+[self.get(d+i, 4) for i in (0, 4, 8)]
            args += [self.get(sp+i, 4) for i in range(16, 48, 4)]
            if mutate & 1:
                self.put(pos+4, bits(89.), 4)
        elif fn == POINT:
            assert a == pos
            args = [self.get(a+i, 4) for i in (0, 4, 8)]+[b, c, d]
            if mutate & 2:
                for i, f in enumerate((1.25, -45.5, 333.)):
                    self.put(a+i*4, bits(f), 4)
        else:
            assert fn == EMIT and a == sp+72
            args = [b, c, d]+[self.get(a+i, n) for i, n in FIELDS]
            for i in (5, 101, 102, 103):
                assert self.get(a+i, 1) == 165
        self.events.append([fn, *args])
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        if fn == SAMPLE:
            self.f[0] = result
        else:
            self.r[2] = result

    def simulate(self, words, values, case):
        self.case, self.draws, self.r[4] = case, 0, ACTOR
        self.memory.update(enumerate(bytes([165])*240, self.STACK-240))
        for off, f in ((0x14, 23.5), (0x18, 901.), (0x1C, -7.25), (0x180, 42.5)):
            self.put(ACTOR+off, bits(f), 4)
        for i, val in enumerate(values):
            self.put(LITERALS+i*4, val, 4)
        pc = 0
        for _ in range(200):
            word = words[pc]
            op = word >> 26
            if op == 4:
                take = self.r[word >> 21 & 31] == self.r[word >> 16 & 31]
                self.execute(words[pc+1])
                pc += 1+half(word) if take else 2
            elif op == 3:
                self.r[31] = ENTRY+pc*4+8
                self.execute(words[pc+1])
                self.intercept(0x10000000 | (word & 0x3FFFFFF)*4)
                pc += 2
            elif word == 0x03E00008:
                self.execute(words[pc+1])
                break
            else:
                self.execute(word)
                pc += 1
        else:
            raise AssertionError('contact effect did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.f[20:] == self.saved
        assert all(self.STACK-240 <= a <= self.STACK-n for a, n in self.writes)
        return self.events



class ContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>192I', cls.rom, 0x105A5C))
        cls.values = struct.unpack_from('>4I', cls.rom, 0x2455D8)
        src = (C/'src/game/generated_105760.c').read_text()
        cls.fragment = src[src.index('typedef struct HeightResult71820'):src.index('s32 func_150D88AC')]

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms[FN], ENTRY)
        from tools.tests.game_surface_effect_compiler import raw_surface_effect
        retail = struct.pack(">192I", *self.words)
        self.assertEqual(raw_surface_effect(self, C, self.elf, "105760", FN, retail, 17, []), retail)
        raw, refs = payload(C/'build/src/game/generated_105760.c.o', FN)
        self.assertEqual(len(refs), 17)
        self.assertEqual(bound_blob(raw, refs, syms), self.words)
        for addr, size in ((ENTRY, 192), (0x1507D754, 252), (SETUP, 89), (PROBE, 32),
                           (SAMPLE, 25), (RANDOM, 18), (GROUND, 111), (POINT, 49), (EMIT, 224)):
            start = addr-0x15000000+0x2D4B0
            offset = elf_slot_offset(self.elf, addr, size*4)
            self.assertEqual(self.elf[offset:offset+size*4], self.rom[start:start+size*4])
        table = elf_slot_offset(self.elf, 0x8009B748, 79*4)
        calls = struct.unpack_from('>79I', self.elf, table)
        self.assertEqual([i+5 for i, site in enumerate(calls) if site == 0x1507D820], [0x3A, 0x3D])
        self.assertEqual(struct.unpack_from('>4I', self.rom, 0xAACD0),
                         (0x0D43616B, 0x02002025, 0x100000BD, 0x00001025))
        self.assertEqual(struct.unpack_from('>4I', self.elf, elf_slot_offset(self.elf, LITERALS, 16)),
                         self.values)

    def oracle(self, case):
        return ContactGuest([0., 0., 0.]).simulate(self.words, self.values, case)

    def test_guest(self):
        self.assertEqual(len(CASES), 120)
        for case in CASES:
            found, flags, mutate, i = case
            hit = found and (flags & 1)
            events = self.oracle(case)
            extra = [SAMPLE, RANDOM, RANDOM, GROUND] if hit else []
            self.assertEqual([e[0] for e in events], [SETUP, PROBE]+extra+[RANDOM, POINT, EMIT])
            self.assertEqual(events[1][1:], list(map(bits, (23.5, 142.5, -7.25, -157.5))))
            y = (89. if mutate & 1 else -14.5) if hit else 42.5
            self.assertEqual(events[-2][2], bits(y))
            self.assertEqual(events[-2][4:], [DRAWS[i][2 if hit else 0] % 62+120, 255, 1])
            self.assertEqual(len(events[-1]), 48)

    def test_native(self):
        rows = []
        for case in CASES:
            events = self.oracle(case)
            rows.append((case, DRAWS[case[3]], len(events), events))
        source = '#include <ultra64.h>\n#include "structs.h"\n'+self.fragment
        source += """
static const struct Fixture {
    int input[4];
    u32 draws[3], count, events[9][48];
} fixtures[] = """+array(rows)+""";
static const int fields[][2] = """+array(FIELDS)+""";
static const u32 literals[] = """+array(self.values)+""";
f32 D_800A0B18, D_800A0B1C, D_800A0B20, D_800A0B24;
static HeightActor71820 actor;
static HeightResult71820 *ground;
static struct17 *point;
static const struct Fixture *row;
static int bad, draws;
static u32 step;
typedef union { f32 f; u32 u; } FloatBits;
static u32 raw(f32 f) { return (FloatBits){.f=f}.u; }
static void event(const u32 *args, int n) {
    if(step>=row->count) { bad=1; return; }
    for(int i=0;i<n;i++) if(row->events[step][i]!=args[i]) bad=1;
    step++;
}
#define EVENT(...) do { const u32 data[]={__VA_ARGS__}; event(data,sizeof(data)/4); } while(0)
void func_1504715C(HeightResult71820 *g, HeightActor71820 *a) {
    EVENT(0x1504715C);
    if(a!=&actor) bad=1;
    ground=g;
    g->vertices[0]=(s16)0xCAFE;
    g->flags=0;
    a->height=-77;
}
s32 func_15046C80(f32 *v, u16 mode, f32 limit, HeightResult71820 *g) {
    EVENT(0x15046C80,raw(v[0]),raw(v[1]),raw(v[2]),raw(limit));
    if(g!=ground || mode) bad=1;
    g->flags=row->input[1];
    g->height=-14.5f;
    v[0]=98;
    v[2]=99;
    return row->input[0];
}
f32 func_150ADA68(void) {
    EVENT(0x150ADA68);
    return row->input[3]*0.125f;
}
s32 func_150ADA20(void) {
    EVENT(0x150ADA20);
    if(draws>=3) { bad=1; return 0; }
    return row->draws[draws++];
}
void func_150E7FEC(f32 a,u8 b,s16 *v,void *position,s16 e,u8 f,u8 g,u8 h,u8 i,u8 j,u8 k,s32 l) {
    struct17 *p = position;
    EVENT(0x150E7FEC,raw(a),b,(u16)*v,raw(p->unk0),raw(p->unk4),raw(p->unk8),e,f,g,h,i,j,k,l);
    if(v!=ground->vertices) bad=1;
    point=p;
    if(row->input[2]&1) p->unk4=89;
}
void func_150E83AC(struct17 *p,s16 b,u8 c,s32 d) {
    EVENT(0x150E83AC,raw(p->unk0),raw(p->unk4),raw(p->unk8),b,c,d);
    if(point && point!=p) bad=1;
    if(row->input[2]&2) *p=(struct17){1.25f,-45.5f,333};
}
void func_15153634(Emission150D85AC *packet,u8 b,u8 c,s32 d) {
    const u8 *p=(const u8 *)packet;
    u32 args[48];
    args[0]=0x15153634; args[1]=b; args[2]=c; args[3]=d;
    for(int i=0;i<44;i++) {
        u32 val=0;
        for(int j=fields[i][1]-1;j>=0;j--) val=val*256+p[fields[i][0]+j];
        args[i+4]=val;
    }
    event(args,48);
}
int run(void) {
    if(sizeof(Emission150D85AC)!=108 || sizeof(HeightResult71820)!=36 || sizeof(fields)/8!=44) return 1;
    D_800A0B18=(FloatBits){.u=literals[0]}.f;
    D_800A0B1C=(FloatBits){.u=literals[1]}.f;
    D_800A0B20=(FloatBits){.u=literals[2]}.f;
    D_800A0B24=(FloatBits){.u=literals[3]}.f;
    for(row=fixtures;row<fixtures+120;row++) {
        bad=step=draws=0;
        point=0;
        actor.x=23.5f;
        actor.height=42.5f;
        actor.z=-7.25f;
        func_150D85AC(&actor);
        if(bad || step!=row->count) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'contact.c', Path(temp)/'contact'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native contact fixture failed')
