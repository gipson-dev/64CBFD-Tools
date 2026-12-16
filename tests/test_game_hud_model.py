"""Check HUD model commands, o32 helper arguments and optional resource bindings."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, OUT, STATE, BANK = 0x150911F4, 0x120000, 0x800d24c8, 0x800be9c0
TRANSFORM, LOAD = 0x15043d90, 0x1510d0ec
RESOURCES = (0x1234, 0x8001, 0x2222, 0xffff)
CASES = [(alpha, bank, mask, change) for alpha in (0, 1, 254, 255)
         for bank in (0, 1) for mask in range(16) for change in (0, 1)]


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


class ModelGuest(CameraRibbonOracle):
    def __init__(self, code, case):
        alpha, self.bank, mask, self.change = case
        memory = {}
        for addr, size in ((STACK-192, 240), (OUT-8, 152), (STATE, 192), (BANK, 1), (0x8009dd40, 12)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0x5a))
        super().__init__(code, memory, entry=ENTRY, args=(OUT,))
        self.put(BANK, self.bank, 1)
        self.put(STATE+0xba, alpha, 1)
        self.put(STATE+0x80, 0x80001234, 4)
        for i in range(2):
            self.put(STATE+0x84+4*i, 0x200000+256*i, 4)
        for i, v in enumerate(RESOURCES):
            self.put(STATE+0xb0+2*i, v if mask & (1 << i) else 0, 2)
        self.put(STATE+0xa0, bits(-12.25 if self.change else 2.5), 4)
        self.put(STATE+0xa8, bits(8.5 if self.change else -3.25), 4)
        for i, v in enumerate((4.05, 667, -1668)):
            self.put(0x8009dd40+4*i, bits(v), 4)
        self.events.clear()

    def record_call(self, target):
        if target == TRANSFORM:
            self.calls.append((target, *self.arguments(10)))
        else:
            assert target == LOAD
            resource, ptr, priority, retain = self.arguments(4)
            assert ptr == STACK-0xa8+0x90
            self.calls.append((target, resource, priority, retain))

    def hook(self, target):
        if target == TRANSFORM:
            if self.change:
                self.put(BANK, 1-self.bank, 1)
                self.put(STATE+0xba, 0x45, 1)
        else:
            self.put(self.r[5], 0x31415926, 4)
            if self.change:
                self.put(STATE+0x80, 0x80005678, 4)
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xbad00000 + reg
        self.f[:20] = [0xbad00000]*20
        if target == LOAD:
            resource = self.calls[-1][1]
            self.r[2] = 0x80000000 if resource == 0x8001 else 0x81000000 + resource

    def output(self):
        return [self.get(OUT+i, 4) for i in range(-8, 144, 4)]


class HudModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 208)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150911F4'], ENTRY)
        for pc, n in ((ENTRY, 208), (0x1508fd38, 238), (TRANSFORM, 54), (LOAD, 162)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        self.assertEqual(words(self.rom, 0x15090068, 4), [0x0d42447d, 0x02002025, 0x0d4253d0, 0x00402025])
        pos = elf_slot_offset(elf, 0x8009dd40, 12)
        self.assertEqual(elf[pos:pos+12], struct.pack('>fff', 4.05, 667, -1668))
        data, refs = payload(C/'build/src/game_BC510.c.o', 'func_150911F4')
        self.assertEqual(len(refs), 25)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150911F4']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows],
                         [1, 2, 3, 4, 5, 6, 62, 71, 74, 78, 79, 82, 83, 84])

    def test_paths(self):
        visited = set()
        for case in CASES:
            alpha, bank, mask, change = case
            guest = ModelGuest(self.code, case).run()
            visited.update(guest.visits)
            calls, commands = [], []
            if alpha:
                calls.append((TRANSFORM, STATE+64*bank, bits(11.25 if change else -3.5),
                              bits(-2.5 if change else -14.25), 0, *([bits(4.05)]*3),
                              bits(667), bits(152), bits(-1668)))
                current = bank ^ change
                matrix = STATE+64*current
                commands = [0xde000000, 0x80084160, 0xd9ffffff, 0x400,
                            0xd9f1fdfe, 0, 0xd9bdffff, 0, 0xdb060020,
                            0x80083440 if alpha < 255 else 0x800835c0,
                            0xda380003, matrix, 0xf8000000, 255, 0xfa00f200, 0,
                            0xfb000000, 0x45 if change else alpha, 0xdb06000c, matrix,
                            0xdb060004, 0x200000+256*current]
                for i, segment in enumerate((6, 7, 10, 11)):
                    if mask & (1 << i):
                        resource = RESOURCES[i]
                        calls.append((LOAD, resource, 3, 0))
                        commands.extend([0xdb060000 + segment*4,
                                         0x80000000 if i == 1 else 0x81000000 + resource])
                commands.extend([0xde000000, 0x80005678 if change and mask else 0x80001234,
                                 0xde000000, 0x80084190])
            self.assertEqual(guest.calls, calls, case)
            self.assertEqual(guest.r[2], OUT+4*len(commands), case)
            expected = [0x5a5a5a5a]*38
            expected[2:2+len(commands)] = commands
            self.assertEqual(guest.output(), expected, case)
        self.assertEqual(visited, set(range(ENTRY, ENTRY+832, 4)))


    def test_native(self):
        owner = (C/'src/game_BC510.c').read_text()
        start = owner.index('Gfx *func_150911F4(Gfx *cursor)')
        fragment = owner[owner.rindex('typedef struct {', 0, start):owner.index('\n}', start)+2]
        rows = []
        for case in CASES:
            guest = ModelGuest(self.code, case).run()
            trace = [v for call in guest.calls for v in call]
            rows.append('{%d,%d,%d,%d,%d,%d,{%s},{%s}}' %
                        (*case, len(trace), (guest.r[2]-OUT)//8,
                         ','.join(map(str, trace)) or '0', ','.join(map(str, guest.output()))))
        source = """
#include <ultra64.h>
u32 func_1510D0EC(s32, s32 *, s32, s32);
u8 D_800BE9C0;
void func_15043D90(Mtx *, f32, f32, f32, f32, f32, f32, f32, f32, f32);
""" + fragment + """
HudModelState D_800D24C8[1];
typedef char Size[sizeof(HudModelState)==0xc0?1:-1];
f32 D_8009DD40=4.05f, D_8009DD44=667, D_8009DD48=-1668;
static Gfx out[19];
static const struct Case {
    int alpha, bank, mask, change, n, count;
    u32 trace[27], words[38];
} cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed;
static s32 *slot;
static void check(u32 value) {
    if(pos>=row->n || row->trace[pos++]!=value) failed=1;
}
static u32 address(u32 p) {
    u32 off=p-(u32)D_800D24C8;
    return off<128 ? 0x800d24c8+off : p;
}
void func_15043D90(Mtx *p, f32 a, f32 b, f32 c, f32 d, f32 e, f32 f, f32 g, f32 h, f32 i) {
    union {f32 f; u32 u;} v;
    f32 params[]={a,b,c,d,e,f,g,h,i};
    check(0x15043d90); check(address((u32)p));
    for(int j=0;j<9;j++) {v.f=params[j]; check(v.u);}
    if(row->change) {D_800BE9C0^=1; D_800D24C8->alpha=0x45;}
}
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    check(0x1510d0ec); check(id); check(priority); check(retain);
    if(!extent || (slot && slot!=extent)) {failed=1; return 0;}
    slot=extent; *extent=0x31415926;
    if(row->change) D_800D24C8->displayList=(Gfx *)0x80005678;
    return id==0x8001 ? 0x80000000 : 0x81000000+id;
}
static int run(void) {
    u16 ids[]={0x1234,0x8001,0x2222,0xffff};
    HudModelState *s=D_800D24C8;
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        for(int i=0;i<19;i++) out[i].words.w0=out[i].words.w1=0x5a5a5a5a;
        pos=failed=0; slot=0;
        D_800BE9C0=row->bank; s->alpha=row->alpha;
        s->angleX=row->change?-12.25f:2.5f; s->angleY=row->change?8.5f:-3.25f;
        s->displayList=(Gfx *)0x80001234;
        s->buffers[0]=(void *)0x200000; s->buffers[1]=(void *)0x200100;
        for(int i=0;i<4;i++) s->resources[i]=(row->mask & (1<<i)) ? ids[i] : 0;
        if(func_150911F4(out+1)!=out+1+row->count || failed || pos!=row->n) return 1;
        for(int i=0;i<19;i++) {
            if(out[i].words.w0!=row->words[2*i] || address(out[i].words.w1)!=row->words[2*i+1]) return 1;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'hud.c', Path(temp)/'hud'
            src.write_text(source+START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', '-Wno-unused-variable',
                                       *['-Wl,--defsym,D_'+n+'=0x'+n for n in
                                         ('80084160', '80084190', '80083440', '800835C0')],
                                        str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
