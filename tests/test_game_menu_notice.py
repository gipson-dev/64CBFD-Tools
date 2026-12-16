"""Compare menu fades, calls and descriptor changes against US MIPS and native SDK32."""
import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import signed, bits, floating
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
FN, ENTRY = 'func_151EBB50', 0x151EBB50
CLEAR, SCALE, COLOR, TEXT, DRAW = 0x1501A6CC, 0x150432BC, 0x1504332C, 0x15042D94, 0x151ED430
IMAGE, PANEL, TITLE = 0x80090060, 0x800917F8, 0x800917EC
OUT, TABLE, TIMER = 0x200000, 0x300000, 0x800E0A90
FILL, SYNC, ENV = 0xA5A5A5A5, 0xE7000000, 0xFB000000
INITIAL = (42, 11, 12, 2, 1)
TIMES = (-1, 0, 1, 134, 135, 136, 179, 180, 181, 211, 212, 239, 240, 241,
         271, 272, 299, 300, 479, 480, 481, 511, 512, 539, 540, 541, 571,
         572, 599, 600, 779, 780, 781, 811, 812, 900)
CASES = list(itertools.product(TIMES, (0, 1, 2)))


def expected(t, tv):
    data = [SYNC, 0, 0xEF082C3F, 0x504340, 0xFCFFFFFF, 0xFFFEFB7D, ENV, 255] + [FILL]*6
    events = [(CLEAR, 4, 0, 0, 320, 240)]
    desc = INITIAL

    def draw(img, x, y, w, h):
        events.append((DRAW, len(data)//2, img, x, y, w, h, bits(1.), 0, *desc))
        data.extend([FILL]*4)

    if not tv:
        return events, data, desc
    data.extend([0xDE000000, 0x80090028])
    if t < 240:
        scale = min(1.5, floating(bits(t/180.)) + .75)
        alpha = min(255, max(0, 255-8*(t-180)))
        events.extend([(SCALE, bits(scale)), (COLOR, 255, 0, 0, alpha),
                       (TEXT, 148, 105, 1, 142), (SCALE, bits(1.))])
    else:
        elapsed = t - (240 if t < 540 else 540)
        alpha = max(0, min(255, 8*elapsed, 255-8*(elapsed-240)))
        if t < 540:
            data.extend([SYNC, 0, ENV, 0xFFFFFF00 | (alpha//4)])
            draw(PANEL, 146, 103, 5, 6)
            data.extend([SYNC, 0, ENV, 0xFFFFFF00 | alpha])
            draw(TITLE, 146, 28, 2, 1)
            events.append((COLOR, 255, 255, 255, alpha))
            events.extend((TEXT, 148, y, 1, i) for i, y in enumerate((157, 170, 188), 129))
            events.append((SCALE, bits(.9)))
            events.extend((TEXT, 148, y, 1, i) for i, y in enumerate(range(45, 136, 10), 132))
            events.append((SCALE, bits(1.)))
            data.extend([SYNC, 0, ENV, 0xFFFFFF00 | alpha])
            desc = (0x89C, 16, 16, 2, 1)
            draw(IMAGE, 199, 176, 1, 1)
            desc = (0x89C, 32, 32, 2, 1)
        else:
            data.extend([ENV, 0xFF000000 | alpha])
            desc = (0x85D, 64, 64, 4, 1)
            draw(IMAGE, 148, 105, 3, 1)
            desc = (0x85D, 32, 32, 0, 3)
    return events, data, desc


class NoticeGuest(GridGuest):
    def execute(self, w):
        if w >> 21 == 0x230 and w & 63 == 60:
            self.less = floating(self.f[w >> 11 & 31]) < floating(self.f[w >> 16 & 31])
        else:
            super().execute(w)

    def descriptor(self):
        assert self.get(IMAGE+4, 2) == 0xA55A
        return tuple(self.get(IMAGE+i, size) for i, size in ((0, 4), (6, 2), (8, 2), (10, 1), (11, 1)))

    def intercept(self, target):
        a, b, c, d = self.r[4:8]
        sp = self.r[29]
        assert sp == self.STACK-112
        result = 0xBAD0
        if target == CLEAR:
            self.events.append((CLEAR, (a-OUT)//8, b, c, d, self.get(sp+16, 4)))
            self.put(TIMER, self.timer & 0xFFFFFFFF, 4)
            result = a+24
        elif target == SCALE:
            self.events.append((SCALE, self.f[12]))
        elif target == COLOR:
            self.events.append((COLOR, a, b, c, d))
        elif target == TEXT:
            self.events.append((TEXT, a, b, c, d-0x400000))
        else:
            assert target == DRAW
            rest = [self.get(sp+i, 4) for i in range(16, 32, 4)]
            self.events.append((DRAW, (a-OUT)//8, b, c, d, *rest, *self.descriptor()))
            result = a+16
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        self.r[2] = result

    def simulate(self, rom, timer, tv):
        self.timer = timer
        self.memory.update(enumerate(struct.pack('>IHHHBB', 42, 0xA55A, *INITIAL[1:]), IMAGE))
        self.memory.update(enumerate(bytes([165])*200, OUT))
        for addr, value in ((TIMER, 123), (0x80000300, tv), (0x800BE620, 320),
                            (0x800BE624, 240), (0x800E0BD8, TABLE), (0x800ABAE8, bits(.9))):
            self.put(addr, value, 4)
        for i in range(129, 143):
            self.put(TABLE+4*i, 0x400000+i, 4)
        self.writes.clear()
        self.r[4] = OUT
        pc = ENTRY
        for _ in range(400):
            assert ENTRY <= pc < ENTRY+1576 and pc % 4 == 0
            w, delay = struct.unpack_from('>2I', rom, 0x219000+pc-ENTRY)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 21) or w >> 16 == 0x4500:
                if op == 1:
                    assert rt in (1, 3)
                    take = signed(self.r[rs]) >= 0
                elif op == 17:
                    take = not self.less
                else:
                    take = (self.r[rs] == self.r[rt]) == (op == 4)
                if take or not (op == 21 or (op == 1 and rt == 3)):
                    self.execute(delay)
                pc += 4+4*half(w) if take else 8
            elif w == 0x03E00008:
                self.execute(delay)
                break
            elif op == 3:
                self.r[31] = pc+8
                self.execute(delay)
                self.intercept(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 8
            else:
                self.execute(w)
                pc += 4
        else:
            raise AssertionError('menu did not return')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert OUT <= self.r[2] <= OUT+200 and self.r[2] % 8 == 0
        for addr, width in self.writes:
            assert (self.STACK-112 <= addr <= self.STACK-width or OUT <= addr <= self.r[2]-width
                    or IMAGE <= addr <= IMAGE+12-width or (addr, width) == (TIMER, 4))
        return self.events, [self.get(p, 4) for p in range(OUT, self.r[2], 4)], self.descriptor()


class NoticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        src = (C/'src/game/generated_215960.c').read_text()
        start = src.index('Gfx *func_151EBB50(Gfx *commands)')
        # The pause overlay shares this descriptor but owns a separate callback.
        descriptor = src.index('} HudPanelImage151EC3E8;')
        decl = src.rindex('typedef struct {', 0, descriptor)
        end = src.index(';', src.index('extern HudPanelImage151EC3E8 D_80090060;')) + 1
        grid = src.index('Gfx *func_151ED430(Gfx *,')
        notice = src.index('extern u8 D_89C, D_85D;')
        cls.fragment = (src[decl:end] + '\n' + src[grid:src.index(';', grid)+1] + '\n' +
                        src[notice:src.index('\n}', start)+2])

    def test_linked_notice(self):
        elf = (C/'build/conker.us.elf').read_bytes()
        syms = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        raw, refs = payload(C/'build/src/game/generated_215960.c.o', FN)
        self.assertEqual(len(refs), 83)
        self.assertEqual(tuple(bound_blob(raw, refs, syms)), struct.unpack_from('>394I', self.rom, 0x219000))
        for addr, n in ((ENTRY, 1576), (0x151E8620, 196), (DRAW, 1244), (CLEAR, 152),
                        (COLOR, 88), (TEXT, 168), (SCALE, 16)):
            start = elf_slot_offset(elf, addr, n)
            pos = addr-0x15000000+0x2D4B0
            self.assertEqual(elf[start:start+n], self.rom[pos:pos+n])
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x234AAC)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x2505A8)[0], bits(.9))

    def test_guest(self):
        for args in CASES:
            vm = NoticeGuest([0., 0., 0.])
            self.assertEqual(vm.simulate(self.rom, *args), expected(*args), args)

    def test_native(self):
        fixtures = []
        for case in CASES:
            events, data, desc = expected(*case)
            fixtures.append((*case, len(events), events, len(data), data, desc))
        source = """
#include <ultra64.h>
s32 D_800E0A90, D_80000300;
Gfx D_80090028;
static u8 *lines[143];
u8 **D_800E0BD8 = lines;
void func_1504332C(u8, u8, u8, u8);
void func_15042D94(s32, s32, u8, u8 *, ...);
""" + self.fragment + """
HudPanelImage151EC3E8 D_80090060;
u8 D_89C, D_85D, D_800917EC[12], D_800917F8[12];
s32 D_800BE620 = 320, D_800BE624 = 240;
f32 D_800ABAE8 = 0.9f;
static const struct {
    int timer, tv, count;
    u32 events[20][14];
    int words;
    u32 data[40], desc[5];
} cases[] = FIXTURES;
static Gfx output[22];
static int k, calls, error;
static void record(u32 *words, int n) {
    if (calls >= cases[k].count) { error = 1; return; }
    for (int i=0; i<n; i++) if (cases[k].events[calls][i] != words[i]) error = 2;
    calls++;
}
static void descriptor(u32 *out) {
    HudPanelImage151EC3E8 d = D_80090060;
    if (d.pad04[0] != 0xA5 || d.pad04[1] != 0x5A) error = 3;
    out[0] = d.resource == (u32)&D_89C ? 0x89C : d.resource == (u32)&D_85D ? 0x85D : d.resource;
    out[1] = d.width;
    out[2] = d.height;
    out[3] = d.format;
    out[4] = d.size;
}
Gfx *func_1501A6CC(Gfx *p, s32 l, s32 t, s32 r, s32 b) {
    u32 args[] = {0x1501A6CC, p-output-1, l, t, r, b};
    record(args, 6);
    D_800E0A90 = cases[k].timer;
    return p+3;
}
void func_150432BC(f32 scale) {
    union { f32 f; u32 word; } x = {scale};
    u32 args[] = {0x150432BC, x.word};
    record(args, 2);
}
void func_1504332C(u8 r, u8 g, u8 b, u8 a) {
    u32 args[] = {0x1504332C, r, g, b, a};
    record(args, 5);
}
void func_15042D94(s32 x, s32 y, u8 style, u8 *line, ...) {
    u32 args[] = {0x15042D94, x, y, style, (u32)line-0x400000};
    record(args, 5);
}
Gfx *func_151ED430(Gfx *p, u8 *img, s32 x, s32 y, s32 w, s32 h, f32 scale, s32 flags) {
    u32 id = img == D_800917F8 ? 0x800917F8 : img == D_800917EC ? 0x800917EC :
             img == (u8 *)&D_80090060 ? 0x80090060 : 0;
    u32 args[14] = {0x151ED430, p-output-1, id, x, y, w, h, scale == 1.f ? 0x3F800000 : 0, flags};
    descriptor(args+9);
    record(args, 14);
    return p+2;
}
int run(void) {
    for (int i=129; i<143; i++) lines[i] = (u8 *)(0x400000+i);
    for (k=0; k<(int)(sizeof(cases)/sizeof(cases[0])); k++) {
        calls = error = 0;
        D_800E0A90 = 123;
        D_80000300 = cases[k].tv;
        D_80090060 = (HudPanelImage151EC3E8){42, {0xA5, 0x5A}, 11, 12, 2, 1};
        for (int i=0; i<22; i++) output[i].words.w0 = output[i].words.w1 = 0xA5A5A5A5;
        Gfx *result = func_151EBB50(output+1);
        u32 state[5];
        descriptor(state);
        if (error || calls != cases[k].count) return 1;
        if (result != output+1+cases[k].words/2) return 2;
        for (int i=0; i<5; i++) if (state[i] != cases[k].desc[i]) return 3;
        for (int j=0; j<44; j++) {
            u32 value = j>=2 && j<cases[k].words+2 ? cases[k].data[j-2] : 0xA5A5A5A5;
            if (value == 0x80090028) value = (u32)&D_80090028;
            if ((j%2 ? output[j/2].words.w1 : output[j/2].words.w0) != value) return 4;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'notice.c', Path(temp)/'notice'
            src.write_text(source.replace('FIXTURES', array(fixtures))+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, 'native notice case failed')
