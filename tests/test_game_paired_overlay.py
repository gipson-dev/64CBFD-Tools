"""Check both actor overlay submissions against the original packet contract."""
from pathlib import Path
import ctypes
import shutil
import subprocess
import tempfile
import unittest

from tools.tests.test_game_actor_paired_overlay_contract import packets

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which('gcc'), 'requires native GCC')
class PairedOverlayNativeTests(unittest.TestCase):
    def test_actor_packets(self):
        source = (ROOT / 'conker/src/game/generated_19A8B0.c').read_text()
        prototype = source.split('void func_1516D99C(', 1)[1].split(') {', 1)[0]
        start = source.index('extern struct127 D_800CC2D0[26];')
        body = source[start:source.index('/* Write a random direction', start)]
        stores = ''.join(f'out[49 * calls + {i}] = arg{i};\n' for i in range(49))
        harness = '''
#include <stdint.h>
typedef int32_t s32;
typedef uint32_t u32;
typedef uint8_t u8;
typedef uint16_t u16;
typedef int16_t s16;
typedef struct { s32 interaction_state; u8 tail[0x328]; } struct127;
struct127 D_800CC2D0[26];
static s32 inherited, reads, calls;
static u32 *out;
s32 pairedOverlayStackWord(s32 offset) {
    if (offset != -4) __builtin_trap();
    reads++;
    return inherited;
}
void func_1516D99C(''' + prototype + ''') {
    if (calls >= 2) __builtin_trap();
''' + stores + '''
    calls++;
}
''' + body + '''
int run(s32 slot, s32 state, s32 width, s32 alpha, s32 context, s32 word, u32 *dest) {
    D_800CC2D0[slot].interaction_state = state;
    out = dest;
    inherited = word;
    reads = calls = 0;
    func_1516FE1C(slot, width, alpha, context);
    return 10 * calls + reads;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'probe.c'
            path.write_text(harness)
            for level in ('0', '2', '3'):
                lib = path.with_name('probe' + level + '.so')
                subprocess.run(['gcc', '-O' + level, '-shared', '-fPIC', '-std=c99',
                                '-Wall', '-Werror', '-fsanitize=undefined',
                                '-fsanitize-undefined-trap-on-error', str(path), '-o', str(lib)],
                               check=True)
                run = ctypes.CDLL(str(lib)).run
                run.argtypes = [ctypes.c_int32] * 6 + [ctypes.POINTER(ctypes.c_uint32)]
                for slot in range(26):
                    for state in (0, 1, -1, 2):
                        for word in (0, 25, 0x123456A5, -1):
                            for args in ((slot, 180, 255, 0), (slot, -7, -128, -3)):
                                values = (ctypes.c_uint32 * 98)()
                                count = run(slot, state, *args[1:], word, values)
                                self.assertEqual(count, 20 + (state != 1))
                                expected = packets(args, state, word)
                                for i, packet in enumerate(expected):
                                    fields = list(packet[1:])
                                    # The factory consumes argument 45 through its u8 formal.
                                    fields[45] &= 255
                                    self.assertEqual(values[i * 49:(i + 1) * 49], fields)
