"""Environment blend, including selectors, overlapping destinations and defaults."""
import struct
import unittest
from pathlib import Path

from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_state_byte_publisher_oracle import Case, public

ROOT = Path(__file__).resolve().parents[2]
ENTRY, HELPER = 0x151733E4, 0x15173994
TABLE, LIVE, SCENE = 0x8008CC70, 0x800DD2E4, 0x23000
ROW = struct.Struct('>4B4H2h')


class BlendMachine(FactoryOracle):
    def record_call(self, target):
        assert target == HELPER
        self.calls.append(self.r[4])

    def hook(self, target):
        for i in (1, *range(3, 16), 24, 25):
            self.r[i] = 0xBAD00000 + i
        self.r[2] = 3


def cases():
    for i in range(192):
        first = (0, 124, 125, 126, 127, 8, 3, 1)[i % 8]
        second = (126, 0, 127, 124, 125, 6)[i // 8 % 6]
        indices = [dict(enumerate((1, 2, 3, 2), 124)).get(v, v) for v in (first, second)]
        dest = (-1, indices[0], indices[1], 7)[i // 48]
        mix = (-701, 0, 1, 2048, 4095, 4096, 5011)[i % 7]
        args = (first, second, 0x12345678 + i, mix, dest)
        rows = []
        for j in range(9):
            k = i * 17 + j * 61
            rows.append([((k + p * 75) & 255) for p in range(4)] +
                        [((k * 137 + p * 31451) & 65535) for p in range(4)] +
                        [-1 if (i + j) & 1 else k - 1911,
                         -1 if (i ^ j) & 2 else 3012 - k])
        a, b = [rows[j] for j in indices]
        result = []
        for p, (x, y) in enumerate(zip(a, b)):
            if p >= 8:
                default = (-30123, 28111)[p - 8]
                x = default if x == -1 else x
                y = default if y == -1 else y
            product = (y - x) * mix
            value = x + (abs(product) // 4096) * (-1 if product < 0 else 1)
            result.append(value & (255 if p < 4 else 65535))
        yield args, rows, result


def replay(words):
    seen = set()
    for args, rows, result in cases():
        first, second, context, mix, dest = args
        memory = dict.fromkeys(range(0x3ff00, 0x40100), 0)

        def store(addr, data):
            memory.update(enumerate(data, addr))

        store(TABLE, b''.join(ROW.pack(*row) for row in rows))
        store(LIVE, bytes([0xA5]) * 18)
        store(0x800B0DF0, struct.pack('>I', SCENE))
        store(SCENE, struct.pack('>hh', 28111, -30123))
        m = BlendMachine(words, memory.copy(), Case(), entry=ENTRY, arguments=args).run()
        seen.update(m.visits)
        store(LIVE + 12, struct.pack('>h', mix))
        data = struct.pack('>4B6H', *result)
        if dest == -1:
            store(LIVE, data[:4] + data[8:12] + data[4:8])
            store(LIVE + 14, data[12:])
        else:
            store(TABLE + 16 * dest, data)
        assert m.calls == [context] * (first, second).count(126)
        assert public(m.memory) == public(memory), (args, set(public(m.memory).items()) ^ set(memory.items()))
    return set(range(ENTRY, ENTRY + 1248, 4)) - seen


class EnvironmentBlendTests(unittest.TestCase):
    def test_retail(self):
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        self.assertEqual(replay(struct.unpack_from('>312I', rom, 0x1A0894)), {0x15173544, 0x15173860})


    def test_native(self):
        import subprocess
        import tempfile
        source = (ROOT / 'conker/src/game/generated_1A0790.c').read_text()
        prefix = source[source.index('typedef struct'):source.index('/* Snapshot')]
        body = source[source.index('extern u8 D_800DD2E4[];'):source.index('extern u8 *D_800DBFF0;')]
        harness = """
typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef short s16;
typedef int s32;
""" + prefix + body + """
Generated1A0790State scene, *D_800B0DF0 = &scene;
EnvironmentSnapshot151732E0 D_8008CC70[9];
u8 D_800DD2E4[4];
u16 D_800DD2EC, D_800DD2EE, D_800DD2E8, D_800DD2EA;
s16 D_800DD2F0, D_800DD2F2, D_800DD2F4;
int count, context;
s8 func_15173994(s32 arg) { count++; return arg == context ? 3 : 0; }
struct Input { int a,b,c,m,d; EnvironmentSnapshot151732E0 rows[9], want; };
static struct Input inputs[] = {
"""
        def row(values):
            return '{' + ','.join(map(str, values)) + '}'
        for args, rows, result in cases():
            harness += '{' + ','.join(map(str, args)) + ',{' + ','.join(map(row, rows)) + '},' + row(result) + '},\n'
        harness += """
};
void *memcpy(void *d,const void *s,unsigned n) {
    for(unsigned i=0;i<n;i++) ((u8*)d)[i]=((const u8*)s)[i];
    return d;
}
int memcmp(const void *a,const void *b,unsigned n) {
    for(unsigned i=0;i<n;i++) if(((const u8*)a)[i]!=((const u8*)b)[i]) return 1;
    return 0;
}
int main(void);
void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(main()) : "memory");
}
int main(void) {
    scene.selectedValue = -30123;
    scene.fallbackValue = 28111;
    for (unsigned i = 0; i < sizeof(inputs)/sizeof(inputs[0]); i++) {
        struct Input *p = inputs+i;
        __builtin_memcpy(D_8008CC70, p->rows, sizeof(p->rows));
        context = p->c;
        count = 0;
        func_151733E4(p->a,p->b,p->c,p->m,p->d);
        if (count != (p->a == 126) + (p->b == 126) || D_800DD2F0 != p->m) return 1;
        EnvironmentSnapshot151732E0 live = {
            D_800DD2E4[0],D_800DD2E4[1],D_800DD2E4[2],D_800DD2E4[3],
            D_800DD2EC,D_800DD2EE,D_800DD2E8,D_800DD2EA,D_800DD2F2,D_800DD2F4
        };
        if (p->d == -1) {
            if (__builtin_memcmp(&p->want,&live,16)) return 2;
        } else p->rows[p->d] = p->want;
        if (__builtin_memcmp(p->rows,D_8008CC70,sizeof(p->rows))) return 3;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / 'check'
            def run(code, opt):
                subprocess.run(['gcc', '-m32', '-nostdlib', '-ffreestanding', '-no-pie', '-O'+opt, '-x', 'c', '-', '-o', exe],
                               input=code, text=True, check=True)
                return subprocess.run([exe]).returncode
            for opt in '023':
                self.assertEqual(run(harness, opt), 0)
            for old, new in [('case 124:', 'case 123:'), ('/ 4096', '/ 4095'),
                             ('D_800B0DF0->selectedValue','D_800B0DF0->fallbackValue'),
                             ('&D_800DD2EC','&D_800DD2E8')]:
                self.assertIn(old, body)
                self.assertIn(run(harness.replace(old, new), '2'), (1, 2, 3))
