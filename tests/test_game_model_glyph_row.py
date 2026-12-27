"""Exercise the model and eight glyph requests, retail caller window and memcpy."""
import csv
from pathlib import Path
import shlex
import subprocess
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put

from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode

ENTRY, WINDOW, END = 0x150FAE18, 0x15027AD0, 0x15029BA4
MODEL, GLYPH, COPY = 0x15157010, 0x1515548C, 0x10022EC0
TABLE, ORIGIN = 0x800A1D20, 0x800A5480
OUTPUT = 0x30000
MASK = 0xFFFFFFFF


class GlyphMachine(FactoryOracle):
    def record_call(self, target):
        count = {ENTRY: 3, COPY: 3, MODEL: 8, GLYPH: 7}[target]
        args = tuple(x & MASK for x in self.arguments(count))
        self.calls.append((target, args))

    def hook(self, target):
        assert target in (MODEL, GLYPH)
        index = len(self.descriptors)
        self.descriptors.append(data(self.memory, self.calls[-1][1][0], 88))
        if self.mutate and index in (0, 1):
            # Changes before the snapshot should be observed, later ones ignored.
            for i in range(8):
                put(self.memory, TABLE+2*i, (0xAB40 if index == 0 else 0x1248)+i, 2)
        result = OUTPUT+512*index if self.mask & (1 << index) else 0
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]


class ModelGlyphTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, size):
            start = elf_slot_offset(elf, addr, size)
            raw = elf[start:start+size]
            if raw != rom[off:off+size]:
                raise AssertionError(hex(addr))
            return raw

        cls.body = struct.unpack('>220I', original(ENTRY, 0x1282C8, 880))
        cls.copy = struct.unpack('>11I', original(COPY, 0x22EC0, 44))
        # Exercise just the six instructions of the dispatcher case.
        cls.window = struct.unpack('>6I', original(WINDOW, 0x54F80, 24))
        if cls.window != (0x87A40662, 0x93A50773, 0x0D43EB86, 0x24060001, 0x10000830, 0x24020001):
            raise AssertionError('Changed dispatcher case')
        cls.globals = {}
        for addr, off, size in ((ORIGIN, 0x249F40, 12), (TABLE, 0x2467E0, 16)):
            cls.globals.update({addr+i: x for i, x in enumerate(original(addr, off, size))})

    def check(self, mask, link, lifetime, mutate):
        channel, context = (mask & 255, 1) if link else (0xE7, 0xABCD0021)
        home = STACK-288
        mem = {STACK+i: (i*17+mask) & 255 for i in range(-384, 64)}
        mem.update(self.globals)
        put(mem, STACK+0x662, lifetime & 65535, 2)
        mem[STACK+0x773] = channel
        code = {COPY+4*i: w for i, w in enumerate(self.copy)}
        if link:
            code.update({ENTRY+4*i: w for i, w in enumerate(self.body)})
            code[END] = 0
        for i in range(9):
            base = OUTPUT+512*i+(0x70 if i else 0x120)
            mem.update({base+j: 0xAA for j in range(-4, 6)})
        want = dict(mem)
        vm = GlyphMachine(self.window if link else self.body, mem, entry=WINDOW if link else ENTRY,
                          connected=code, arguments=() if link else
                          (0xDEAD0000 | (lifetime & 65535), 0xCAFE0000 | channel, context))
        vm.mask, vm.descriptors, vm.mutate = mask, [], mutate
        saved = vm.r[16:24], vm.f[20:24]
        if link:
            vm.code = WindowCode(vm.code, vm)
            vm.code.ends = (END,)
            with self.assertRaises(WindowBoundary):
                vm.run()
            self.assertEqual(vm.r[2], 1)
        else:
            vm.run()
        self.assertEqual(vm.r[29], STACK)
        self.assertEqual((vm.r[16:24], vm.f[20:24]), saved)
        calls = [(ENTRY, (lifetime & MASK, channel, context))] if link else []
        calls.append((MODEL, (home+0xC4, 0, bits(1.), 0, 0, 2, channel, context)))
        model = bytearray(data(want, home+0xC4, 88))
        model[:5] = bytes((97, 3, 4, 2, 0))
        struct.pack_into('>h9I2B', model, 6, lifetime, 165, 23, 0, 0x200405, 0x60200,
                         1, 56, 128, 32, 0, 8)
        model[48:57] = bytes([255])*8 + bytes(1)
        struct.pack_into('>IBB', model, 60, 0, 0, 1)
        model[68:80] = data(want, ORIGIN, 12)
        struct.pack_into('>hh', model, 84, 10, 25)
        self.assertEqual(vm.descriptors[0], model)
        ids = struct.unpack('>8h', data(want, TABLE, 16))
        for i in range(9):
            if i:
                calls.append((GLYPH, (home+0x68, 14, 0, 0, 2, channel, context)))
                j = i-1
                resource = 0x40+j if mutate else ids[j] & 255
                glyph = bytearray(data(want, home+0x68, 88))
                struct.pack_into('>4fB', glyph, 0, 24.75*j-65, 62, 16, 16, resource)
                struct.pack_into('>4hB', glyph, 18, lifetime, 41, 10, 25, 0)
                glyph[27:36] = bytes([255])*9
                struct.pack_into('>7I2B', glyph, 36, 0, 0x200405, 0x60200, 25, 34, 128, 32, 0, 7)
                glyph[68] = 0
                struct.pack_into('>4f', glyph, 72, 1, 1, 0, 0)
                self.assertEqual(vm.descriptors[i], glyph)
                if mutate:
                    put(want, TABLE+2*j, 0x1248+j, 2)
            if mask & (1 << i):
                dst = OUTPUT+512*i+(0x70 if i else 0x120)
                calls.append((COPY, (dst, home+0x11C, 2)))
                put(want, dst, lifetime & 65535, 2)
        self.assertEqual(vm.calls, calls)
        self.assertEqual(public(vm.memory), public(want))

    def check_allocations(self):
        for mask in range(512):
            self.check(mask, False, (-32768, -1, 0, 32767)[mask % 4], bool(mask & 4))

    def check_dispatcher(self):
        for mask in (0, 1, 0xAA, 0x155, 0x1FE, 0x1FF):
            for lifetime in (-32768, -1, 0, 32767):
                self.check(mask, True, lifetime, mask % 2)

    def test_constructor(self):
        self.check_allocations()

    def test_dispatcher_window(self):
        self.check_dispatcher()

    def test_raw_schedule(self):
        name = 'func_150FAE18'
        obj = 'build/src/game/generated_126F60.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=self.conker, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        raw = self.path / 'glyph.o'
        subprocess.run([*args[:-2], raw, args[-1]], cwd=self.conker, check=True)
        code, refs = payload(raw, name)
        self.assertEqual((len(code), len(refs)), (880, 8))
        symbols = dict(D_800A5480=ORIGIN, D_800A1D20=TABLE, func_15157010=MODEL,
                       func_1515548C=GLYPH, memcpy=COPY)
        self.body = tuple(bound_blob(code, refs, symbols))
        with (self.conker / 'retail_word_patches.us.csv').open(newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == name]
        offsets = {int(row['offset'], 0) for row in rows}
        self.assertLessEqual(len(rows), 112)
        self.assertEqual(len(rows), len(offsets))
        self.assertTrue(offsets.isdisjoint(range(57 * 4, 62 * 4, 4)))
        for i, (actual, original) in enumerate(zip(self.body, type(self).body)):
            if i * 4 not in offsets:
                self.assertEqual(actual, original, i)
        self.check_allocations()
        self.check_dispatcher()

    def test_native(self):
        source = (self.conker/'src/game/generated_126F60.c').read_text()
        start = source.rindex('typedef struct {', 0, source.index('} ModelAE18;'))
        body = source[start:source.index('\n}', source.index('void func_150FAE18('))+2]
        self.fixture = r'''
#include <ultra64.h>
#include "structs.h"
void *memcpy(void *, const void *, u32);
struct17 D_800A5480 = {3, -4, 5};
''' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static struct { u8 prefix[0x120]; s16 value; u16 after; } modelOutput;
static struct { u8 prefix[0x70]; s16 value; u16 after; } glyphOutput[8];
static int mask, step, error;
static s16 duration;
const GlyphTableAE18 D_800A1D20 = {{-1, 256, 999, -32768, 4, 5, 6, 7}};

void *memcpy(void *dest, const void *src, u32 size) {
    u8 *out=dest;
    const u8 *in=src;
    if (size!=2) error=18;
    while (size--) *out++=*in++;
    return dest;
}

s32 func_15157010(s32 desc, s32 selector, f32 scale, s32 records,
                  s32 field, s32 extra, u8 channel, s32 context) {
    ModelAE18 *p=(ModelAE18 *)desc;
    if (step++ || selector || scale!=1 || records || field || extra!=2 ||
        channel!=231 || context!=-17) error=11;
    if (p->flags!=97 || p->callback!=3 || p->resource!=165 || p->lifetime!=duration ||
        p->flags14!=0x200405 || p->flags18!=0x60200 || p->width!=56 || p->count!=32 ||
        p->position.unk0!=3 || p->position.unk4!=-4 || p->position.unk8!=5 ||
        p->firstColor[0]!=255 || p->secondColor[3]!=255) error=12;
    return mask&1 ? (s32)&modelOutput : 0;
}

void *func_1515548C(u8 *desc, s32 callback, s32 *pair, s32 pairCount,
                    s32 extra, u8 channel, s32 context) {
    GlyphAE18 *g=(GlyphAE18 *)desc;
    int i=step++-1;
    if (i<0 || i>=8) { error=13; return NULL; }
    if (callback!=14 || pair || pairCount || extra!=2 || channel!=231 || context!=-17 ||
        g->resource!=(u8)D_800A1D20.ids[i] || g->x!=i*24.75f-65 || g->y!=62 ||
        g->lifetime!=duration || g->flags!=41 || g->scaleX!=1 || g->scaleY!=1 ||
        g->width!=16 || g->height!=16 || g->velocityX || g->velocityY) error=14;
    if (i==0 && modelOutput.value!=(mask&1 ? duration : 77)) error=15;
    return mask&(2<<i) ? &glyphOutput[i] : NULL;
}
'''

CASES = r'''
int i;
if (sizeof(ModelAE18)!=88 || sizeof(GlyphAE18)!=88 || sizeof(GlyphTableAE18)!=16) return 10;
for (mask=0; mask<512; mask++) {
    step=error=0;
    duration=(mask&2) ? -32768 : 32767;
    modelOutput.value=77;
    modelOutput.after=0xCDEF;
    for (i=0;i<8;i++) {
        glyphOutput[i].value=77;
        glyphOutput[i].after=0xCDEF;
    }
    func_150FAE18(duration,231,-17);
    if (error) return error;
    if (step!=9 || modelOutput.after!=0xCDEF) return 16;
    for (i=0;i<8;i++) {
        if (glyphOutput[i].value!=(mask&(2<<i) ? duration : 77) ||
            glyphOutput[i].after!=0xCDEF) return 17;
    }
}
'''
