"""Check the paired effect constructor against the US instructions and in native C."""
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
FN, ENTRY = 'func_151994B8', 0x151994B8
INPUT, OWNER, CREATED, PAYLOAD, CHILD, BANK = (i << 16 for i in range(32, 38))
TRANSFORM, CREATE, COPY, ATTACH = 0x15145EA4, 0x15147A80, 0x10022EC0, 0x1519C09C
SETUP, SOUND = 0x1519C970, 0x1519BF8C
CASES = [(flags, mode, change) for flags in (*range(32), 0xFF, 0xE0)
         for mode in range(6) for change in (0, 1)]


class EffectGuest(GridGuest):
    def execute(self, w):
        if w >> 26 == 32:
            index = self.get(self.r[w >> 21 & 31]+half(w), 1)
            self.r[w >> 16 & 31] = ((index ^ 128)-128) & 0xFFFFFFFF
        else:
            super().execute(w)

    def intercept(self, target):
        sp = self.STACK-480
        assert self.r[29] == sp
        self.events.append(target)
        a, b, c, d = self.r[4:8]
        args = [self.get(sp+k, 4) for k in range(16, 44, 4)]
        result = 0
        if target == TRANSFORM:
            assert (a, b, c, d) == (sp+96, sp+88, BANK+192, 2)
            for i in range(2):
                src, dst = self.get(a+i*4, 4), self.get(b+i*4, 4)
                assert (src, dst) == (sp+116+12*i, sp+380+12*i)
                for j in range(3):
                    assert self.get(src+4*j, 4) == bits(float(i*3+j+1))
                    self.put(dst+4*j, bits(float(10*i+j-5)), 4)
            if self.change:
                self.put(INPUT+0x54, self.flags ^ 8, 1)
                self.put(INPUT+0x3E, 7, 1)
                self.put(INPUT+0x58, 77, 1)
        elif target == CREATE:
            assert (a, b, c, d) == (sp+448, 344+8*self.change, 40, 12)
            assert args == [12, 12, 0, 0, 0, self.priority, 0x81234567]
            assert [self.get(a+4*j, 4) for j in range(3)] == [bits(float(j-5)) for j in range(3)]
            assert [self.get(a+k, n) for k, n in ((12, 2), (14, 2), (16, 4), (20, 1), (21, 1))] == [
                300, 18, 14, 0, 0xEF]
            result = CREATED if self.mode >= 2 else 0
        elif target == COPY:
            assert (a, b, c) == (PAYLOAD, sp+108, 340)
            for i in range(c):
                self.memory[a+i] = self.memory[b+i]
            result = a
        elif target == SOUND:
            result = 0x1234F00D
        elif target == SETUP:
            assert a == CREATED
            assert self.get(PAYLOAD+304, 2) == (0xF00D if self.mode == 5 else 0)
            if self.change:
                self.put(CREATED+152, PAYLOAD+512, 4)
                self.put(INPUT+84, self.get(INPUT+84, 1) ^ 1, 1)
                self.put(INPUT+81, 254, 1)
        elif target == ATTACH:
            assert (a, b, c, d) == (CREATED, sp+448, 17, self.get(INPUT+81, 1))
            assert args[:4] == [51, 244, self.priority, 0x81234567]
            result = CHILD
        else:
            raise AssertionError(hex(target))
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        self.r[2] = result

    def simulate(self, words, case):
        self.flags, self.mode, self.change = case
        self.priority = 129 if self.change else 255
        self.r[4:8] = [8*self.change, INPUT, 0xAAAA0000+self.priority, 0x81234567]
        self.memory.update(enumerate(bytes([165])*496, self.STACK-480))
        self.memory.update(enumerate(bytes(i & 255 for i in range(284)), INPUT))
        self.put(INPUT, 0x12EF, 4)
        self.put(INPUT+4, OWNER, 4)
        self.put(INPUT+9, 3, 1)
        self.put(OWNER+468, BANK if self.mode else 0, 4)
        self.put(CREATED+152, PAYLOAD, 4)
        self.put(0x8008F8AC, SETUP, 4)
        self.put(0x8008F8B8, SOUND, 4)
        self.put(INPUT+56, 2 if self.mode >= 4 else 255, 1)
        self.put(INPUT+59, 0 if self.mode in (3, 5) else 255, 1)
        self.put(INPUT+62, 250, 1)
        self.put(INPUT+80, 0x112233F4, 4)
        self.put(INPUT+84, self.flags, 1)
        for j in range(6):
            self.put(INPUT+12+4*j, bits(float(j+1)), 4)
        self.writes.clear()
        pc = 0
        for _ in range(600):
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5):
                take = (self.r[rs] < 0x80000000 if op == 1 else
                        (self.r[rs] == self.r[rt]) == (op == 4))
                self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif op == 3 or w == 0x0320F809:
                target = 0x10000000 | (w & 0x3FFFFFF)*4 if op == 3 else self.r[25]
                self.r[31] = ENTRY+pc*4+8
                self.execute(words[pc+1])
                self.intercept(target)
                pc += 2
            elif w == 0x03E00008:
                self.execute(words[pc+1])
                break
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('constructor failed to return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.f[20:] == self.saved
        assert all(self.STACK-480 <= a <= self.STACK+16-n or
                   (a, n) in ((PAYLOAD+304, 2), (PAYLOAD+328, 4)) for a, n in self.writes)
        assert self.r[2] == (CREATED if self.mode >= 2 else 0)
        if self.mode < 2:
            return self.events, 0, 0, 0
        for start, base, count in ((76, 88, 68), (144, 156, 68), (212, 224, 60)):
            assert all(self.memory[PAYLOAD+start+i] == self.memory[INPUT+base+i] for i in range(count))
        assert self.get(PAYLOAD+320, 4) == bits(250.)
        assert self.get(PAYLOAD+324, 4) == bits(-16384.)
        assert all(self.get(PAYLOAD+k, 4) == 0 for k in (296, 300, 308, 312, 316, 332))
        assert self.get(PAYLOAD+337, 3) == 0
        return (self.events, self.get(PAYLOAD+336, 1), self.get(PAYLOAD+304, 2),
                self.get(PAYLOAD+328, 4))


class EffectConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>223I', cls.rom, 0x1C6968))
        source = (C/'src/game/generated_1C2C60.c').read_text()
        cls.types = source[source.index('typedef struct { f32 axis[3]; } EffectPoint15196438;'):
                           source.index('extern EffectPreset15196438')]
        start = source.rindex('typedef struct {', 0, source.index('} EffectHeader151994B8;'))
        cls.fragment = source[start:source.index('\n}', source.index('u8 *func_151994B8(', start))+2]

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        raw, refs = payload(C/'build/src/game/generated_1C2C60.c.o', FN)
        self.assertEqual((syms[FN], len(refs)), (ENTRY, 8))
        self.assertEqual(bound_blob(raw, refs, syms), self.words)
        for addr, size in ((ENTRY, 223), (TRANSFORM, 117), (CREATE, 115), (COPY, 11), (ATTACH, 89)):
            start = addr-0x15000000+0x2D4B0 if addr >= 0x15000000 else addr-0x10000000
            offset = elf_slot_offset(self.elf, addr, size*4)
            self.assertEqual(self.elf[offset:offset+size*4], self.rom[start:start+size*4])
        for site, delay in ((0x1506F50C, 0xE7AA0130), (0x1506F8A8, 0xE7B20130),
                            (0x15070C00, 0xE7A80130), (0x1519CD30, 0x9306000C)):
            self.assertEqual(struct.unpack_from('>2I', self.rom, site-0x15000000+0x2D4B0),
                             (0x0D46652E, delay))
        for address, target in ((0x8008F8AC, SETUP), (0x8008F8B8, SOUND)):
            self.assertEqual(struct.unpack_from('>I', self.elf, elf_slot_offset(self.elf, address, 4))[0], target)

    @classmethod
    def oracle(cls, case):
        return EffectGuest([0., 0., 0.]).simulate(cls.words, case)

    def test_guest(self):
        for case in CASES:
            flags, mode, change = case
            events, final, sound, child = self.oracle(case)
            calls = [TRANSFORM, CREATE] if mode else []
            if mode >= 2:
                calls.append(COPY)
                if mode in (3, 5):
                    calls.append(SOUND)
                if mode >= 4:
                    calls.append(SETUP)
                if (flags & 1) ^ (change and mode >= 4):
                    calls.append(ATTACH)
                self.assertEqual(final, ((flags ^ (change*8)) & 14) | ((flags & 16) << 1))
            self.assertEqual(events, calls)
            self.assertEqual(sound, 0xF00D if SOUND in calls else 0)
            self.assertEqual(child, CHILD if ATTACH in calls else 0)

    def test_native(self):
        if not hasattr(type(self), 'fixtures'):
            rows = []
            for case in CASES:
                events, final, sound, child = self.oracle(case)
                rows.append((*case, final, sound, int(bool(child)), len(events), events or [0]))
            type(self).fixtures = array(rows)
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+self.types
        source += 'u8 *func_15147A80(void *, s32, s32, s32, s32, s32, s32, s32, void *, u8, s32);\n'
        source += self.fragment+"""
static const struct Fixture {
    u32 flags, mode, change, final, sound, child, count, calls[6];
} fixtures[] = """+self.fixtures+""";
static const struct Fixture *row;
static EffectInput151994B8 input;
static EffectPayload151994B8 data, other;
static struct127 actor;
static struct { u32 pad[38]; EffectPayload151994B8 *payload; } created;
static u8 bank[256], token;
static u32 step, bad;
static u8 priority;
static void check(u32 target) {
    if(step >= row->count || row->calls[step++] != target) bad=1;
}
void *memcpy(void *out, const void *in, size_t size) {
    check(0x10022EC0);
    if(out!=&data || size!=340) bad=1;
    for(size_t i=0;i<size;i++) ((u8 *)out)[i]=((const u8 *)in)[i];
    return out;
}
void func_15145EA4(struct17 **src, struct17 **dst, u8 *matrix, s32 count) {
    check(0x15145EA4);
    if(matrix!=bank+192 || count!=2) bad=1;
    for(int i=0;i<2;i++) for(int j=0;j<3;j++) {
        if(((EffectPoint15196438 *)src[i])->axis[j]!=i*3+j+1) bad=1;
        ((EffectPoint15196438 *)dst[i])->axis[j]=10*i+j-5;
    }
    if(row->change) {
        input.flags^=8;
        input.header.initialValue=7;
        ((u8 *)&input.first)[0]=77;
    }
}
u8 *func_15147A80(void *ptr, s32 size, s32 type, s32 a, s32 b, s32 c, s32 d, s32 e,
                  void *f, u8 p, s32 context) {
    EffectRequest15196438 *request=ptr;
    check(0x15147A80);
    if(size!=344+(int)row->change*8 || type!=40 || a!=12 || b!=12 || c!=12 ||
       d || e || f || p!=priority || (u32)context!=0x81234567 ||
       request->lifetime!=300 || request->flags!=18 || request->kind!=14 ||
       request->field14 || request->count!=0xEF) bad=1;
    for(int j=0;j<3;j++) if(request->point.axis[j]!=j-5) bad=1;
    return row->mode>=2 ? (u8 *)&created : NULL;
}
static s32 sound(void) { check(0x1519BF8C); return 0x1234F00D; }
static void setup(u8 *p) {
    check(0x1519C970);
    if(p!=(u8 *)&created || (u16)data.soundHandle!=row->sound) bad=1;
    if(row->change) {
        created.payload=&other;
        input.flags^=1;
        input.childB=254;
    }
}
void (*D_8008F8A4[])(u8 *)={NULL,NULL,setup};
s32 (*D_8008F8B8[])(void)={sound};
struct225 *func_1519C09C(void *p, f32 *point, u8 a, u8 b, u8 c, u8 d, u8 pri, s32 ctx) {
    check(0x1519C09C);
    if(p!=&created || a!=17 || b!=input.childB || c!=51 || d!=244 ||
       pri!=priority || (u32)ctx!=0x81234567) bad=1;
    for(int j=0;j<3;j++) if(point[j]!=j-5) bad=1;
    return (struct225 *)&token;
}
static int run(void) {
    if(sizeof(data)!=340 || sizeof(input)!=284 || sizeof(EffectRequest15196438)!=28) return 1;
    for(row=fixtures;row<fixtures+sizeof(fixtures)/sizeof(*fixtures);row++) {
        step=bad=0;
        priority=row->change?129:255;
        actor.unk1D4=row->mode?(void *)bank:NULL;
        created.payload=&data;
        for(int i=0;i<284;i++) ((u8 *)&input)[i]=i;
        for(int i=0;i<340;i++) ((u8 *)&data)[i]=165;
        input.count=0x12EF;
        input.header.owner=&actor;
        input.header.matrixIndex=3;
        input.header.setupIndex=row->mode>=4?2:-1;
        input.header.soundIndex=row->mode==3 || row->mode==5?0:-1;
        input.header.initialValue=250;
        input.childA=17; input.childB=34; input.childC=51; input.childD=244;
        input.flags=row->flags;
        for(int j=0;j<3;j++) {
            input.header.localPoint.axis[j]=j+1;
            input.header.localEnd.axis[j]=j+4;
        }
        u8 *result=func_151994B8(row->change*8,&input,priority,0x81234567);
        if(bad || step!=row->count || result!=(row->mode>=2?(u8 *)&created:NULL)) return 2;
        if(!result) continue;
        if(data.header.owner!=&actor || data.header.initialValue!=250 ||
           data.flags!=row->final || (u16)data.soundHandle!=row->sound ||
           data.child!=(row->child?(struct225 *)&token:NULL) ||
           data.field128 || data.field12C || data.field134 || data.field138 || data.field13C ||
           data.field140!=250 || data.field144!=-16384 || data.field14C ||
           data.field151 || data.field152) return 3;
        for(int i=0;i<196;i++) if(((u8 *)&data)[76+i]!=((u8 *)&input)[88+i]) return 4;
        for(int j=0;j<3;j++) if(data.point.axis[j]!=j-5 || data.end.axis[j]!=j+5) return 5;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'effect.c', Path(temp)/'effect'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', '-fno-strict-aliasing',
                                   str(src), '-o', str(exe)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native effect constructor fixture failed')
