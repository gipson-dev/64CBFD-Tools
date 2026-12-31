"""Exercise phase locking, damping and packed channel selection on native actors."""
from pathlib import Path
import csv
import shlex
import shutil
import struct
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("gcc"), "requires GCC")
class AngularChannelTests(unittest.TestCase):
    def test_phase_and_channel(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_142560.c").read_text()
        start = text.index("void func_1511B51C(")
        end = text.index("\n}", start) + 2
        program = """#include <assert.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
typedef float f32;
typedef int32_t s32;
typedef int16_t s16;
typedef uint8_t u8;
u8 D_800BE9B4;
float D_800A31BC=.625f,D_800A31C0=.75f,D_800A31C4=.25f,D_800A31C8=.125f;
unsigned events[10],n;
unsigned asbits(float a){unsigned v;memcpy(&v,&a,4);return v;}
void emit(unsigned addr,unsigned a,unsigned b){if(n>6)__builtin_trap();events[n++]=addr;events[n++]=a;events[n++]=b;}
float func_15048A70(float a,float b){
 emit(0x15048a70,asbits(a),asbits(b));
 float d=a-b;if(d>180)a-=360;else if(d<=-180)b-=360;return b-a;
}
void func_1518804C(int i,float w){emit(0x1518804c,i,asbits(w));}
void func_15173C60(int v,int i){emit(0x15173c60,v,i);}
""" + text[start:end] + """
int main(void) {
    _Alignas(4) u8 actor[144] = {0};
    float *angle = (float *)(actor + 8);
    float *velocity = (float *)(actor + 0x84);
    int16_t *extent = (int16_t *)(actor + 0x3e);
    actor[0x3c] = 5;
    actor[0x3d] = 0xa5;
    actor[0x73] = 0xb3;
    *extent = 90;
    *velocity = 1.0f;
    func_1511B51C(actor);
    assert(*angle == 90 && *velocity == 0 && actor[0x73] == 0xb3);
    assert(n == 6 && events[0] == 0x1518804c && events[1] == 4 && events[2] == 0);
    assert(events[3] == 0x15173c60 && events[4] == 255 && events[5] == 4);
    n = 0;
    func_1511B51C(actor);
    assert(n == 0);
    D_800BE9B4 = 1;
    *extent = 0;
    func_1511B51C(actor);
    assert(n == 0 && *angle == 0);
    *extent = 90;
    actor[0x73] = 0xb2;
    *angle = 89.75f;
    *velocity = 0.25f;
    func_1511B51C(actor);
    assert(n == 9 && events[0] == 0x15048a70 && actor[0x73] == 0xb3);
    assert(*angle == 90 && *velocity == 0);
    actor[0x3c] = 0;
    actor[0x73] = 0xb1;
    *angle = 1;
    *velocity = -4;
    n = 0;
    func_1511B51C(actor);
    assert(n == 3 && *angle == 357 && *velocity == 2.5f && actor[0x73] == 0xb1);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "angles"
            for opt in ("-O0", "-O2", "-O3"):
                with self.subTest(opt=opt):
                    subprocess.run(["gcc", "-std=c11", opt, "-fno-strict-aliasing",
                                    "-x", "c", "-", "-o", str(exe), "-lm"],
                                   input=program, text=True, check=True)
                    subprocess.run([str(exe)], check=True)


class AngularScheduleTests(unittest.TestCase):
    def test_channel_profile(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        game = Path(__file__).resolve().parents[2] / "conker"
        unit = "src/game/generated_142560.c"
        target = "build/" + unit + ".o"
        name = "func_1511B51C"
        plan = subprocess.check_output(["make", "-n", "-W", unit, target], cwd=game, text=True)
        paired = target + ".paired.compact"
        self.assertIn(f"--function-object {name}={paired}", plan)
        elf = (game / "build/conker.us.elf").read_bytes()
        symbols = {key: row[1] for _, key, row, _ in symbol_rows(elf) if key}
        self.assertEqual(symbols[name], 0x1511B51C)

        def words(obj):
            blob, refs = payload(obj, name)
            self.assertEqual(len(blob), 696)
            self.assertEqual(len(refs), 13)
            return tuple(bound_blob(blob, refs, symbols))

        with (game / "conker.us.bin").open("rb") as rom:
            rom.seek(0x1489CC)
            retail = rom.read(696)
        pos = elf_slot_offset(elf, symbols[name], len(retail))
        self.assertEqual(elf[pos:pos + len(retail)], retail)
        expected = struct.unpack(">174I", retail)
        self.assertEqual(words(game / target), expected)

        def differences(output):
            cmd, = [shlex.split(line) for line in plan.splitlines()
                    if "/cc -c " in line and f" -o {output} " in line]
            self.assertEqual("-Wo,-nordstore" in cmd, output == paired)
            with tempfile.TemporaryDirectory() as folder:
                obj = Path(folder) / "channel.o"
                subprocess.run([*cmd[:-2], obj, unit], cwd=game, check=True)
                return {i for i, word in enumerate(words(obj)) if word != expected[i]}

        default = differences(target + ".compact")
        selected = differences(paired)
        # The paired build changes one neg.s destination but recovers 17 other words.
        self.assertEqual(selected - default, {71})
        self.assertEqual(default - selected, {74, 77, 80, 81, 84, 92, 93, 95, 101,
                                              102, 104, 106, 107, 108, 109, 136, 148})
        with (game / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == name]
        self.assertEqual(len(rows), 108)
        self.assertEqual([int(r["offset"], 0) // 4 for r in rows], sorted(selected))
