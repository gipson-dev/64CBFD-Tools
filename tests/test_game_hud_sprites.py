"""Check Both HUD sprite passes, helper arguments, timer stores and display-list output."""
import csv
import shlex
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
ENTRY, OUT, STATE, DELTA = 0x15090630, 0x120000, 0x800d2460, 0x800be9e4
LOAD, BIND, WAVE, DRAW, RANDOM = 0x1510d0ec, 0x15094f70, 0x15048a40, 0x15095a48, 0x150ada20
FIRST, SECOND = 0x800903d4, 0x80091840
PACKET = STACK - 0xb8 + 0xa4
TIMERS = (0, 1, 3, 7, 32000, -1)
SIZES = (37, -51, 42, 0, 1025, 17)
PHASES = (0, 1, 63, 128, 254, 255)
WAVES = (-1., 0., 1., 0.5, -0.5, 0.25)
DRAWS = (0x100, 0x17f, 0x180, 0xffffffff, 0x7f, 0x80, 0xff, 0)
GROUPS = [(k,)*6 for k in (0, 1, 2, 3, 4, 255)]
GROUPS += [tuple(k if j == i else 0 for j in range(6)) for k in (1, 2, 3) for i in range(6)]
GROUPS += [(3, 1, 3, 2, 255, 3), (2, 3, 0, 1, 3, 1), (1, 2, 3, 3, 2, 1)]
CASES = [(kinds, delta, seed) for kinds in GROUPS for delta in (0, 3, 32767) for seed in (0, 1, 2, 3)]
COMMANDS = [0xe7000000, 0, 0xfcffb5ff, 0xfffcfe38, 0xef102c0f, 0x0c184244]


def words(rom, pc, n):
    return list(struct.unpack_from('>%dI' % n, rom, pc-0x15000000+0x2d4b0))


class SpriteGuest(CameraRibbonOracle):
    def __init__(self, code, case):
        kinds, delta, self.seed = case
        memory = {}
        for addr, size in ((STACK-200, 248), (OUT-8, 128), (STATE, 100), (DELTA, 4),
                           (0x8009dd20, 8), (SECOND, 4)):
            memory.update(dict.fromkeys(range(addr, addr+size), 0x5a))
        super().__init__(code, memory, entry=ENTRY, args=(OUT,))
        self.put(DELTA, delta, 4)
        self.put(SECOND, 0x4b5, 4)
        self.put(0x8009dd20, bits(-0.2), 4)
        self.put(0x8009dd24, bits(0.2), 4)
        for i, kind in enumerate(kinds):
            addr = STATE + 16*i
            for off, value in ((0, -321+i), (2, 400-i), (6, SIZES[i]), (10, TIMERS[i])):
                self.put(addr+off, value & 65535, 2)
            self.put(addr+13, kind, 1)
            self.put(addr+15, PHASES[i], 1)
        self.events.clear()

    def record_call(self, target):
        if target == LOAD:
            resource, ptr, priority, retain = self.arguments(4)
            assert ptr == STACK-0xb8+0x84
            self.calls.append((target, resource, priority, retain))
        elif target == BIND:
            cursor, source, index, packet, *options = self.arguments(9)
            assert packet == PACKET
            self.calls.append((target, cursor, source, index, *options))
        elif target == WAVE:
            self.calls.append((target, self.r[4]))
        elif target == RANDOM:
            self.calls.append((target,))
        else:
            assert target == DRAW and self.r[5] == PACKET
            self.calls.append((target, self.r[4], self.r[6], self.r[7],
                               self.get(PACKET+6, 2), self.get(PACKET+8, 2),
                               self.get(PACKET+10, 1), self.get(PACKET+13, 1),
                               self.get(PACKET+16, 4)))

    def hook(self, target):
        result = 0xbad00002
        if target == LOAD:
            self.put(self.r[5], 0x5678, 4)
            result = 0x80000000
        elif target == BIND:
            self.put(PACKET+16, 0x800d2c90, 4)
            result = self.r[4]+16
        elif target == DRAW:
            result = self.r[4]+8
        elif target == RANDOM:
            result = DRAWS[self.seed % len(DRAWS)]
            self.seed += 1
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xbad00000 + reg
        self.f[:20] = [0xbad00000]*20
        self.r[2] = result
        if target == WAVE:
            self.f[0] = bits(WAVES[PHASES.index(self.calls[-1][1])])


class HudSpriteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.code = words(cls.rom, ENTRY, 195)

    def test_linked(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_15090630'], ENTRY)
        self.assertEqual(syms['D_800D24C0']-syms['D_800D2460'], 6*16)
        for pc, n in ((ENTRY, 195), (0x1508fd38, 238), (LOAD, 162), (BIND, 30),
                      (WAVE, 12), (DRAW, 18), (RANDOM, 18)):
            start = elf_slot_offset(elf, pc, n*4)
            self.assertEqual(elf[start:start+n*4], struct.pack('>%dI' % n, *words(self.rom, pc, n)))
        self.assertEqual(words(self.rom, 0x15090078, 4), [0x0d42418c, 0x00402025, 0x0d425a4d, 0x00402025])
        pos = elf_slot_offset(elf, 0x8009dd20, 8)
        self.assertEqual(elf[pos:pos+8], struct.pack('>ff', -0.2, 0.2))
        for addr, resource in ((FIRST, 0x4b2), (SECOND, 0x4b5)):
            self.assertEqual(struct.unpack_from('>I', elf, elf_slot_offset(elf, addr, 4))[0], resource)
        data, refs = payload(C/'build/src/game_BC510.c.o', 'func_15090630')
        self.assertEqual(len(refs), 26)
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        with (C/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15090630']
        self.assertEqual([int(r['offset'], 16)//4 for r in rows],
                         [48, 49, 89, 98])

    def test_compiler_paths(self):
        plan = subprocess.run(["make", "-Bn", "build/src/game_BC510.c.o"], cwd=C,
                              capture_output=True, text=True, check=True).stdout
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if line.endswith(" src/game/translation_units/hud_sprites.c") and "/cc -c " in line]
        with tempfile.TemporaryDirectory() as temp:
            obj = Path(temp)/"game_BC510.c.o.sprites.compact"
            subprocess.run(cmd[:-2]+[obj, cmd[-1]], cwd=C, check=True)
            subprocess.run(["python3", "../scripts/verify-game-effect-pools.py",
                            "D_8009DD20", obj], cwd=C, check=True)
            data, refs = payload(obj, "func_15090630")
        elf = (C/"build/conker.us.elf").read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(syms["D_8009DD20"], 0x8009dd20)
        syms[".rodata"] = syms["D_8009DD20"]
        self.assertEqual(len(refs), 26)
        code = bound_blob(data, refs, syms, elf_order=True)
        expected = self.code.copy()
        expected[48], expected[49] = expected[49], expected[48]
        for i in (89, 98):
            # Interchange only the fs and ft fields of mul.s.
            word = expected[i]
            self.assertEqual(word & 0xffe0003f, 0x46000002)
            expected[i] ^= ((word >> 11 ^ word >> 16) & 31) * 0x10800
        self.assertEqual(code, expected)
        self.check_paths(code)

    def test_paths(self):
        self.check_paths(self.code)

    def check_paths(self, code):
        visited = set()
        flips = set()
        for case in CASES:
            kinds, delta, seed = case
            guest = SpriteGuest(code, case)
            expected = [guest.get(STATE+i, 1) for i in range(100)]
            guest.run()
            visited.update(guest.visits)
            calls, cursor = [], OUT+24
            for source, active in ((FIRST, (1, 2)), (SECOND, (3,))):
                slots = [i for i, k in enumerate(kinds) if k in active]
                for index, i in enumerate(slots):
                    x = y = SIZES[i]
                    flags = 0
                    if source == FIRST:
                        if not index:
                            calls.append((LOAD, 0x4b5, 3, 0))
                    else:
                        for bit in (1, 2):
                            calls.append((RANDOM,))
                            if (DRAWS[seed % len(DRAWS)] & 255) < 128:
                                flags |= bit
                            seed += 1
                        flips.add(flags)
                        expected[16*i+10:16*i+12] = struct.pack('>H', max(0, TIMERS[i]-delta))
                    if not index:
                        calls.append((BIND, cursor, source, 0, 0, 0, 0, 2, 3))
                        cursor += 16
                    if source == FIRST:
                        calls.append((WAVE, PHASES[i]))
                        x, y = (int(x*(1+k*WAVES[i])) for k in (0.2, -0.2))
                    calls.append((DRAW, cursor, bits(-321+i), bits(400-i), x & 65535, y & 65535,
                                  255, flags, 0x800d2c90))
                    cursor += 8
            self.assertEqual(guest.calls, calls, case)
            self.assertEqual(guest.r[2], cursor, case)
            self.assertEqual([guest.get(STATE+i, 1) for i in range(100)], expected, case)
            self.assertEqual([guest.get(OUT+i, 4) for i in range(-8, 120, 4)],
                             [0x5a5a5a5a]*2 + COMMANDS + [0x5a5a5a5a]*24)
        self.assertEqual(flips, set(range(4)))
        self.assertEqual(visited, set(range(ENTRY, ENTRY+780, 4)))


    def test_native(self):
        owner = (C/'src/game/translation_units/hud_sprites.c').read_text()
        start = owner.index('Gfx *func_15090630(Gfx *cursor)')
        fragment = owner[owner.index('typedef struct {\n    u32 unk0;'):owner.index('\n}', start)+2]
        rows = []
        for case in CASES:
            kinds, delta, seed = case
            guest = SpriteGuest(self.code, case).run()
            trace = [v for call in guest.calls for v in call]
            rows.append('{{%s},%d,%d,%d,%d,{%s},{%s}}' %
                        (','.join(map(str, kinds)), delta, seed, len(trace), (guest.r[2]-OUT)//8,
                         ','.join(map(str, trace)) or '0',
                         ','.join(str(guest.get(STATE+16*i+10, 2)) for i in range(6))))
        source = """
#include <ultra64.h>
f32 func_15048A40(u8);
s32 func_150ADA20(void);
""" + (C/"include/game/hud_sprite.h").read_text() + fragment[:fragment.index('/* Draw pulsing')] + """
typedef char SpriteSize[sizeof(HudSprite)==16?1:-1];
typedef char PacketSize[sizeof(ProjectedPacket95B08)==20?1:-1];
static HudSprite D_800D2460[6];
/* The retail linker places this symbol exactly one past the sprite array. */
#define D_800D24C0 D_800D2460[6]
""" + fragment[fragment.index('/* Draw pulsing'):] + """
structC1D70Source D_800903D4, D_80091840;
s32 D_800BE9E4;
static Gfx out[16];
static const struct Case {
    int kinds[6], delta, seed, n, count;
    u32 trace[96], timers[6];
} cases[] = {
""" + ',\n'.join(rows) + """
};
static const struct Case *row;
static int pos, failed, seed;
static ProjectedPacket95B08 *packet;
static u8 phases[6]={0,1,63,128,254,255};
static void check(u32 value) {
    if(pos>=row->n || row->trace[pos++]!=value) failed=1;
}
static u32 cursor(Gfx *p) {return 0x120000+(u32)p-(u32)(out+1);}
u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain) {
    check(0x1510d0ec); check(id); check(priority); check(retain);
    if(!extent) failed=1; else *extent=0x5678;
    return 0x80000000;
}
s32 func_15094F70(s32 p, structC1D70Source *s, s32 i, u8 *pkt,
                  s32 a, s32 b, s32 c, s32 d, s32 e) {
    check(0x15094f70); check(cursor((Gfx *)p));
    check(s==&D_800903D4 ? 0x800903d4 : s==&D_80091840 ? 0x80091840 : 0);
    check(i); check(a); check(b); check(c); check(d); check(e);
    if(!pkt || (packet && (u8 *)packet!=pkt)) {failed=1; return p;}
    packet=(ProjectedPacket95B08 *)pkt;
    packet->descriptor=(structC1D70Descriptor *)0x800d2c90;
    return p+16;
}
f32 func_15048A40(u8 phase) {
    f32 waves[]={-1,0,1,0.5f,-0.5f,0.25f};
    check(0x15048a40); check(phase);
    for(int i=0;i<6;i++) if(phases[i]==phase) return waves[i];
    failed=1; return 0;
}
s32 func_150ADA20(void) {
    s32 draws[]={256,383,384,-1,127,128,255,0};
    check(0x150ada20);
    return draws[seed++ % 8];
}
Gfx *func_15095A48(Gfx *p, ProjectedPacket95B08 *pkt, f32 x, f32 y) {
    union {f32 f; u32 u;} v;
    if(pkt!=packet || !pkt) {failed=1; return p;}
    check(0x15095a48); check(cursor(p));
    v.f=x; check(v.u); v.f=y; check(v.u);
    check((u16)pkt->extentX); check((u16)pkt->extentY);
    check(pkt->alpha); check(pkt->flipFlags); check((u32)pkt->descriptor);
    return p+1;
}
static int run(void) {
    s16 sizes[]={37,-51,42,0,1025,17}, timers[]={0,1,3,7,32000,-1};
    u32 cmds[]={0xe7000000,0,0xfcffb5ff,0xfffcfe38,0xef102c0f,0x0c184244};
    D_80091840.unk0=0x4b5; D_800903D4.unk0=0x4b2;
    for(row=cases;row<cases+sizeof(cases)/sizeof(*row);row++) {
        for(int i=0;i<16;i++) out[i].words.w0=out[i].words.w1=0x5a5a5a5a;
        pos=failed=0; packet=0; seed=row->seed;
        D_800BE9E4=row->delta;
        for(int i=0;i<6;i++) {
            HudSprite *s=D_800D2460+i;
            s->x=-321+i; s->y=400-i; s->size=sizes[i]; s->timer=timers[i];
            s->kind=row->kinds[i]; s->phase=phases[i];
        }
        if(func_15090630(out+1)!=out+1+row->count || failed || pos!=row->n) return 1;
        for(int i=0;i<6;i++) if((u16)D_800D2460[i].timer!=row->timers[i]) return 1;
        for(int i=0;i<16;i++) {
            if(out[i].words.w0!=(i>0 && i<=3 ? cmds[2*i-2] : 0x5a5a5a5a)) return 1;
            if(out[i].words.w1!=(i>0 && i<=3 ? cmds[2*i-1] : 0x5a5a5a5a)) return 1;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'sprites.c', Path(temp)/'sprites'
            src.write_text(source+START)
            for opt in ('-O0', '-O2', '-O3'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
