"""Actor-specific countdown, projection and state transitions for func_15054F74."""
from pathlib import Path
import csv
import shlex
import shutil
import struct
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("gcc"), "requires GCC")
class ActorResponseTests(unittest.TestCase):
    def test_response_and_countdown(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_77AD0.c").read_text()
        start = text.index("void func_15054F74(struct127 *actor)")
        end = text.index("\n}", start) + 2
        program = """#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef float f32;
typedef int32_t s32;
typedef uint32_t u32;
typedef uint16_t u16;
typedef int16_t s16;
typedef uint8_t u8;
typedef struct {
 u8 pad[4],id,p5[15];
 float x_position,y_position,z_position;
 u8 p20[32]; float unk40;
 u8 p44[33],unk65,p66[20]; u16 unk7A;
 u8 p7c[8]; union { u16 uh; } unk84;
 u8 p86[158],unk124,p125[39];
 float xz_scale,y_scale;
 u8 p154[196]; u32 unk218;
 u8 p21c[22],unk232,p233[41]; s32 unk25C;
 u8 p260[132]; s32 unk2E4; u32 gap,unk2EC;
 u8 tail[60];
} struct127;
_Static_assert(sizeof(struct127)==812,"actor stride");
struct127 D_800CC2D0[26];
u8 D_800C3E78=2,D_800BE616;
s32 D_800CC268,D_800BE9E4;
u32 events[20],n;u16 target;
static u32 bits(float x){u32 b;memcpy(&b,&x,4);return b;}
#define PUSH(x) events[n++]=(x)
void func_15052F9C(struct127 *p,float f,int a,int b,int c,int d,int e,int g,int h,int i){
 PUSH(0x15052f9c);PUSH(bits(f));PUSH(a);PUSH(b);PUSH(c);PUSH(d);PUSH(e);PUSH(g);PUSH(h);PUSH(i);
}
void func_1505327C(struct127 *p,float f,float g,int a,int b){
 assert(!p->unk124);PUSH(0x1505327c);PUSH(bits(f));PUSH(bits(g));PUSH(a);PUSH(b);
}
void func_1505A184(u16 a,float b,float c,float*x,float*z,float*y){
 PUSH(0x1505a184);PUSH(a);PUSH(bits(b));PUSH(bits(c));*x=-25.25f;*z=6.75f;*y=9;
}
u16 func_1505A630(float a,float b,int c){
 PUSH(0x1505a630);PUSH(bits(a));PUSH(bits(b));PUSH(c);return target;
}
void func_1508B20C(float a,float b,float c,float d){
 PUSH(0x1508b20c);PUSH(bits(a));PUSH(bits(b));PUSH(bits(c));PUSH(bits(d));
}
int func_10010154(u16 a,void *p,u16 b,s16 c,u16 d){
 PUSH(0x10010154);PUSH(a);PUSH(b);PUSH(c);PUSH(d);return 0;
}
""" + text[start:end] + """
void simulate(struct127 *a,unsigned k,int ticks){
 D_800CC2D0[3].unk65=(k&4)?3:2;
 D_800CC2D0->x_position=20;D_800CC2D0->z_position=-35;
 D_800BE616=(k>>6)&1;D_800CC268=(k>>3)&1;
 D_800BE9E4=ticks;target=k*12347;n=0;
 func_15054F74(a);
}

int main(void) {
    struct127 a = {0};
    a.id = 12;
    a.unk124 = 3;
    a.unk232 = 18;
    simulate(&a, 4, 1);
    assert(!n);
    simulate(&a, 0, 1);
    assert(n == 10 && events[0] == 0x15052f9c && events[1] == bits(50));
    a.unk232 = 0;
    a.unk25C = 1024;
    simulate(&a, 8, 1);
    assert(!a.unk124 && events[0] == 0x1505327c);
    a.id = 75;
    a.unk84.uh = 15;
    a.x_position = 10.75f;
    a.z_position = -11.25f;
    simulate(&a, 0, 1);
    assert(n == 4 && a.unk2EC == 0xfff1fffc && a.unk7A == (u16)-682);
    assert(a.y_scale == 2 && a.xz_scale == 2 && a.unk40 == 90);
    /* Cover all 16-bit heading differences, including -32768 and wraparound. */
    a.unk84.uh = 2;
    for (unsigned delta = 0; delta <= 65535; ++delta) {
        u16 initial = (u16)(delta * 7199);
        target = (u16)(initial + delta);
        a.unk7A = initial;
        n = 0;
        func_15054F74(&a);
        int error = delta < 32768 ? (int)delta : (int)delta - 65536;
        assert(a.unk7A == (u16)(initial + error / 3));
        assert(n == 8 && events[4] == 0x1505a630);
    }
    a.id = 27;
    a.unk2E4 = 124;
    simulate(&a, 64, 4);
    assert(n == 5 && events[0] == 0x1508b20c && events[3] == bits(a.z_position));
    assert(a.unk2E4 == 120);
    simulate(&a, 0, 4);
    assert(events[0] == 0x10010154 && events[1] == 0x3a1 && a.unk2E4 == 116);
    simulate(&a, 0, 4);
    assert(!n && a.unk2E4 == 112);
    a.id = 126;
    a.unk218 = 1;
    a.unk2E4 = 4;
    simulate(&a, 0, 4);
    assert(!a.unk218 && a.unk232 == 6 && a.unk2E4 == 4);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "response"
            subprocess.run(["gcc", "-std=c11", "-O2", "-ffp-contract=off",
                            "-x", "c", "-", "-o", str(exe)],
                           input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)


class ActorScheduleTests(unittest.TestCase):
    def test_projection_registers(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        game = Path(__file__).resolve().parents[2] / "conker"
        unit = "src/game_77AD0.c"
        target = "build/" + unit + ".o"
        name = "func_15054F74"
        plan = subprocess.check_output(["make", "-n", "-W", unit, target], cwd=game, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if "/cc -c " in line and f" -o {target}.compact " in line]
        proc = ["python3", "../tools/asm-processor/asm_processor.py", "-O2", "-g3", unit]
        with tempfile.TemporaryDirectory() as folder:
            obj = Path(folder) / "owner.o"
            source = obj.with_suffix(".c")
            source.write_bytes(subprocess.check_output(proc, cwd=game))
            subprocess.run([*cmd[:-2], obj, source], cwd=game, check=True)
            subprocess.run([*proc, "--post-process", obj, "--assembler",
                            "mips-linux-gnu-as -EB -mtune=vr4300 -march=vr4300 -mabi=32 -I include",
                            "--asm-prelude", "include/asm_processor_prelude.inc"], cwd=game, check=True)
            raw, refs = payload(obj, name)
        fitted, bindings = payload(game / target, name)
        self.assertEqual(refs, bindings)
        self.assertEqual(len(refs), 20)
        words = list(struct.unpack(">187I", raw))
        self.assertEqual(words[138], 0x8FBF0034)

        # Each temporary has a single producer and one use. Check both
        # ends of its live range without replacing an instruction.
        moves = [
            (25, 8, (98, 16), (100, 16)),    # X
            (8, 24, (100, 11), (104, 21)),   # high half
            (13, 14, (101, 16), (103, 21)),  # Z
            (14, 25, (103, 16), (104, 16)),  # low half
            (24, 8, (104, 11), (106, 16)),   # packed point
            (24, 25, (131, 11), (132, 16)),  # signed step
            (25, 8, (132, 11), (133, 16)),   # updated heading
        ]
        changed = set()
        for old, new, producer, consumer in moves:
            for i, shift in (producer, consumer):
                self.assertEqual((words[i] >> shift) & 31, old)
                words[i] ^= (old ^ new) << shift
                changed.add(i * 4)
        self.assertEqual(struct.pack(">187I", *words), fitted)
        with (game / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == name]
        self.assertEqual([int(r["offset"], 0) for r in rows], sorted(changed))
        self.assertTrue(all(not r["insert_after"] and r["omit"] == "false" for r in rows))

        elf = (game / "build/conker.us.elf").read_bytes()
        symbols = {key: row[1] for _, key, row, _ in symbol_rows(elf) if key}
        self.assertEqual(symbols[name], 0x15054F74)
        code = struct.pack(">187I", *bound_blob(fitted, refs, symbols))
        for address, blob in [(symbols[name], code),
                              (0x15052728, struct.pack(">I", 0x0C000000 | (symbols[name] >> 2 & 0x3FFFFFF)))]:
            pos = elf_slot_offset(elf, address, len(blob))
            self.assertEqual(elf[pos:pos+len(blob)], blob)
            with (game / "conker.us.bin").open("rb") as rom:
                rom.seek(address - 0x15000000 + 0x2D4B0)
                self.assertEqual(rom.read(len(blob)), blob)
