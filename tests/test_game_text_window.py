"""Verify the text-window constructor across both banks and direct requests."""
import struct
import unittest
from pathlib import Path

from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x1516A7B0
ALLOC, SPLIT, LOOKUP, MEASURE = 0x15167A68, 0x1516A770, 0x1516C878, 0x150428D4
WINDOW, REQUEST, TEXT, BANK = 0x21000, 0x22000, 0x23000, 0x24000


def dimensions(i, j):
    return (j * 19 - 5, (i % 7) * 11 - j * 7, -1)


class WindowGuest(AreaOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        result = 0
        a, b, c, d = self.r[4:8]
        if target == ALLOC:
            assert (a, b, c, d) == (81, 0, 116, 0)
            assert self.get(self.r[29] + 16, 4) == self.index + 1
            assert self.get(self.r[29] + 20, 4) == 2
            result = 0 if self.failed else WINDOW
        elif target == SPLIT:
            assert self.bank == 2 and a == TEXT
            result = self.count
        elif target == LOOKUP:
            assert (a, b, c) == (REQUEST, self.segment % max(1, self.count), self.bank)
            result = TEXT + b * 32
        else:
            assert target == MEASURE and a == TEXT + 32 * self.segment
            for address, value in zip((b, c, d), dimensions(self.index, self.segment)):
                self.put(address, value & 0xFFFFFFFF, 4)
            self.segment += 1
        self.f[:20] = [0xDEADBEEF] * 20
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xABCD0000 + reg
        self.r[2] = result


def replay(words, i):
    bank, player = i % 3, i % 4
    count, failed = i // 3 % 5, i % 17 == 0
    key = (255, 0x100, 0xFFFFFFFF)[bank]
    flags = 0x1234F00D | (i & 2)
    duration = (0, 1, 65535, 404)[player]
    active = 0x800CC4B3 + player * 812
    args = (key, player, 0x1AB, 0x87654321, REQUEST if bank == 2 else 0, i + 1)
    mem = dict.fromkeys(range(STACK-256, STACK+128), 0)
    for address, length in [(WINDOW, 116), (REQUEST, 48), (active, 1)]:
        mem.update(dict.fromkeys(range(address, address+length), 0xA5))
    mem.update(enumerate(struct.pack('>ff', 1.15, 1.04), 0x800A6CD0))
    mem.update(enumerate(struct.pack('>II', BANK, BANK + 0x1000), 0x800DD254))
    if bank != 2:
        mem.update(enumerate(struct.pack('>I', REQUEST), BANK + bank*4096 + (key & 255)*8))
    mem.update(enumerate(struct.pack('>IIB', flags, TEXT, 99 if bank == 2 else count), REQUEST))
    mem.update(enumerate(struct.pack('>H', duration), REQUEST+38))
    vm = WindowGuest(words, mem.copy(), args, entry=ENTRY, phase=(i % 2)*8)
    vm.bank, vm.segment, vm.count, vm.index, vm.failed = bank, 0, count, i, failed
    vm.run()
    calls = [ALLOC]
    if not failed:
        if bank == 2:
            calls.append(SPLIT)
        calls += [LOOKUP, MEASURE] * count + [LOOKUP]
        mem[active] = 1
        mem.update(enumerate(struct.pack('>I', flags & ~0x7000), REQUEST))
        mem.update(enumerate([count, player, 0xAB], REQUEST+8))
        mem.update(enumerate(struct.pack('>I', args[3]), REQUEST+44))
        mem.update(enumerate([bank, 0, flags & 15], WINDOW+13))
        mem.update(enumerate(struct.pack('>IBBHHB', REQUEST, bank == 2, 1,
                                        duration if bank == 2 else duration//2, 0, 0), WINDOW+16))
        mem[WINDOW+31] = mem[WINDOW+32] = 0
        mem.update(enumerate(struct.pack('>II', TEXT, 0), WINDOW+36))
        margin = 25 if flags & 2 else 18
        for k, scale in enumerate((1.15, 1.04)):
            largest = max([0] + [dimensions(i, j)[k] for j in range(count)])
            value = (largest + margin * (0.5 if k == 0 else 1)) * floating(bits(scale))
            mem.update(enumerate(struct.pack('>f', value), WINDOW+56+4*k))
    assert vm.calls == calls and vm.r[2] == (0 if failed else WINDOW)
    public = lambda m: {a: v for a, v in m.items() if not STACK-256 <= a < STACK+128}
    assert public(mem) == public(vm.memory), (i, public(mem).items() ^ public(vm.memory).items())
    return set(vm.visits)


class TextWindowTests(unittest.TestCase):
    def test_guest(self):
        words = struct.unpack_from('>176I', (ROOT/'conker/conker.us.bin').read_bytes(), 0x197C60)
        seen = set().union(*(replay(words, i) for i in range(120)))
        self.assertEqual(seen, set(range(ENTRY, ENTRY+704, 4)))

    def test_native(self):
        import subprocess
        import tempfile
        from tools.tests.test_game_projected_packet_draw import native_command
        source = (ROOT / 'conker/src/game/generated_197C20.c').read_text()
        start = source.index('TextWindow *func_1516A7B0(')
        body = source[:source.index('\n}', start) + 2]
        harness = r"""
static TextWindow window;
static TextRequest request;
static TextBankEntry low[256], high[1];
TextBankEntry *D_800DD254 = low, *D_800DD258 = high;
u8 D_800CC4B3[812 * 4];
f32 D_800A6CD0 = 1.15f, D_800A6CD4 = 1.04f;
static int i, bank, n, j, bad, calls;
static u8 text[192];

void *func_15167A68(s32 a, s32 b, s32 c, s32 d, u8 owner, u8 type) {
    if (a != 81 || b || c != 116 || d || owner != i+1 || type != 2 || calls++) bad = 1;
    return i % 17 ? &window : 0;
}
u8 *func_1516C878(TextSegmentSource *r, s32 segment, s16 group) {
    if (r != &request.source || group != bank || segment != (j < n ? j : 0)) bad = 2;
    calls++;
    return text + segment * 32;
}
void func_150428D4(u8 *p, s32 *x, s32 *y, s32 *z) {
    if (p != text + j * 32) bad = 3;
    *x = j * 19 - 5;
    *y = (i % 7) * 11 - j * 7;
    *z = -1;
    j++;
}
static int check(void) {
    low[255].text = high[0].text = (u8 *)&request;
    for (i = 0; i < 120; i++) {
        bank = i % 3;
        n = i / 3 % 5;
        if (bank == 2 && n == 0) n = 1;
        j = calls = 0;
        for (unsigned k = 0; k < sizeof(window); k++) ((u8 *)&window)[k] = 165;
        int player = i % 4;
        D_800CC4B3[player * 812] = 0;
        for (int k = 0; k < n; k++) text[k] = k + 1 == n ? 65 : 0xBD;
        text[n] = 0;
        request.source.flags = 0x1234F00D | (i & 2);
        request.source.value.text = text;
        request.duration = 65535;
        request.count = bank == 2 ? 99 : n;
        request.value = 0;
        TextWindow *p = func_1516A7B0(bank == 0 ? 255 : bank == 1 ? 256 : -1,
                                       player, 0x1AB, 0x87654321, bank == 2 ? &request : 0, i+1);
        if (bad) return 1;
        if (!(i % 17)) {
            if (p || request.value || calls != 1 || D_800CC4B3[player * 812]) return 2;
            continue;
        }
        if (p != &window || j != n || calls != n+2 || request.count != n) return 3;
        if (p->bank != bank || p->direct != (bank == 2) || p->duration != (bank == 2 ? 65535 : 32767)) return 4;
        if (p->request != &request || p->text != text || p->state != 1 || p->scale || p->elapsed ||
            p->initialized || p->textAlpha || p->done || p->step || p->flags != (13 | (i & 2))) return 5;
        if (request.source.flags != (0x1234800Du | (i & 2)) || request.player != player ||
            request.mode != 171 || request.value != 0x87654321 || D_800CC4B3[player * 812] != 1) return 6;
        float margin = i & 2 ? 25 : 18;
        if (p->width != ((n > 1 ? (n-1)*19-5 : 0) + margin/2) * 1.15f ||
            p->height != ((n ? (i%7)*11 : 0) + margin) * 1.04f) return 7;
    }
    return 0;
}
void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(check()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / 'test'
            def run(code, opt):
                subprocess.run(native_command(opt) + ['-x', 'c', '-', '-o', exe],
                               input=code + harness, text=True, check=True, cwd=ROOT)
                return subprocess.run([exe]).returncode
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(run(body, opt), 0)
            for old, new in [('>> 1', '>> 2'), ('~0x7000', '~0x3000'),
                             ('25.0f', '24.0f'), ('w->bank = 1', 'w->bank = 0'),
                             ('0x32C', '0x32B'), ('w->height < height', 'w->height > height')]:
                self.assertIn(old, body)
                self.assertIn(run(body.replace(old, new), '-O2'), range(1, 8))
