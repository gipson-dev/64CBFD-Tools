"""Check burst decay, pulse scheduling and helper ordering on native records."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("gcc"), "requires GCC")
class BurstTimerTests(unittest.TestCase):
    def test_decay_and_pulses(self):
        root = Path(__file__).resolve().parents[2] / "conker"
        text = (root / "src/game_18D770.c").read_text()
        h = (root / "include/structs.h").read_text()
        end = h.index("} struct241;")
        state = h[h.rindex("typedef struct {", 0, end):end + len("} struct241;")]
        start = text.index("s32 func_151630F4(struct225 *record)")
        end = text.index("\n}", start) + 2
        prefix = """#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef float f32;
typedef int32_t s32;
typedef uint32_t u32;
typedef uint8_t u8;
""" + state + """
typedef struct { u8 pad[20]; u8 *unk14; struct241 unk18; } struct225;
s32 D_800BE9E4;
f32 D_800BE9A4 = 1;
s32 draws,n;
s32 events[8];
struct241 snapshots[8];
struct225 actor;
u8 output[48];
static void trace(s32 id){
    assert(n<8);
    snapshots[n]=actor.unk18;
    events[n++]=id;
}
float func_150ADA68(void){trace(0x150ada68);return draws++ ? .75f : .25f;}
int func_151EF610(void){trace(0x151ef610);return -1259;}
int func_150ADA20(void){trace(0x150ada20);return (int)0xf1020304;}
int func_1000E770(int *a,int *b){assert(!a && !b);trace(0x1000e770);return 17;}
"""
        suffix = """
int simulate(int ticks, int mode, void *data){
    draws=n=0;
    D_800BE9E4=ticks;
    actor.unk14=output;
    output[9]=mode;
    output[47]=85;
    memcpy(&actor.unk18,data,sizeof(struct241));
    assert(func_151630F4(&actor)==1);
    memcpy(data,&actor.unk18,sizeof(struct241));
    return output[47];
}
"""
        program = prefix + text[start:end] + suffix + """
int main(void) {
    struct241 s = {255.75f, .5f, 1, 4, 8, 0, 2, 4, 0, .5f, 2, 1, 40};
    assert(simulate(4, 1, &s) == 85 && n == 0 && s.unk0 == 255.75f);
    assert(simulate(5, 0, &s) == 255 && n == 0);
    assert(s.unk0 == 255.75f / 32 && s.unk8 == 0);
    assert(simulate(0, 0, &s) == 7 && n == 2);
    assert(events[0] == 0x150ada20 && events[1] == 0x150ada68);
    assert(s.unk8 == 6 && s.unk14 == 2 + 0xf1020304U % 5 && s.unk20 == 0);
    int pulses = s.unk14;
    assert(simulate(1, 2, &s) == 7 && n == 4);
    assert(events[0] == 0x150ada68 && events[1] == 0x150ada68);
    assert(events[2] == 0x151ef610 && events[3] == 0x1000e770);
    assert(snapshots[3].unk14 == pulses && s.unk14 == pulses - 1);
    assert(s.unk0 == 11 && s.unk20 == 2);
    assert(simulate(2, 0, &s) == 11 && n == 0 && s.unk20 == 1);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "timer"
            subprocess.run(["gcc", "-std=c11", "-O2", "-ffp-contract=off",
                            "-x", "c", "-", "-o", str(exe)],
                           input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)
