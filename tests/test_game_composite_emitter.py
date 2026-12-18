"""Native phase and packet checks for the profile-driven composite emitter."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("gcc"), "requires native GCC")
class CompositeEmitterTests(unittest.TestCase):
    def test_threshold_and_packet(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_1897A0.c").read_text()
        state = text[text.index("typedef struct {\n    void *source;"):
                     text.index("} SelectorCallbackPayload;") + len("} SelectorCallbackPayload;")]
        start = text.index("typedef struct {\n    s32 baseCount;")
        end = text.index("\n}", text.index("void func_1515D130(struct260 *owner)")) + 2
        program = """#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef float f32;
typedef int32_t s32;
typedef uint16_t u16;
typedef int16_t s16;
typedef uint8_t u8;
typedef int8_t s8;
typedef struct { f32 x,y,z; } vertex;
typedef struct { u8 pad0[13]; } struct260;
float func_150ADA68(void);
int func_150ADA20(void);
""" + state + text[start:end] + """
EmissionProfile D_800A64A0[2];
_Static_assert(sizeof(EmissionProfile)==64,"profile");
_Static_assert(sizeof(CompositeEffectInput)==116,"packet");
unsigned samples[32],j,n;
float draw;
u8 packets[16][116];
s16 point[4];
u8 channel,group;
float func_150ADA68(void){assert(j==0);return draw;}
int func_150ADA20(void){assert(j<32);return samples[j++];}
void func_15143794(s16 a,s16 b,f32 c,vertex *v){
    assert(j==n*2+2 && a==(samples[j-2]&255) && b==64-(int)(samples[j-1]&127) && c==point[3]);
    v->x=a+.25f;v->y=b-.5f;v->z=c+.125f;
}
void func_15152B38(CompositeEffectInput *p,u8 a,s32 b){
    assert(n<16 && a==channel && b==group);
    memcpy(packets[n++],p,116);
}
float simulate(int index,float amount){
    _Alignas(8) u8 owner[72]={0};
    SelectorCallbackPayload *s=(SelectorCallbackPayload *)(owner+40);
    j=n=0;owner[12]=channel;owner[1]=group;
    s->source=point;s->value=amount;s->selector=index;
    func_1515D130((struct260 *)owner);
    return s->value;
}

int main(void) {
    CompositeEffectInput packet;
    D_800A64A0[0].rate = .5f;
    D_800A64A0[1].rate = 1.5f;
    D_800A64A0[1].spread = 2;
    D_800A64A0[1].baseCount = 17;
    D_800A64A0[1].field68 = -55;
    draw = .5f;
    channel = 241;
    group = 159;
    point[0] = -32;
    point[1] = 27;
    point[2] = 11;
    point[3] = -9;
    samples[0] = 0x1ff;
    samples[1] = 255;
    assert(simulate(0, .5f) == 1 && n == 0 && j == 0);
    assert(simulate(1, .5f) == 1 && n == 2 && j == 4);
    memcpy(&packet, packets[0], sizeof(packet));
    assert(packet.position.x == 223.25f && packet.position.y == -36.5f);
    assert(packet.position.z == 2.125f && packet.baseCount == 17);
    assert(packet.field68 == -55 && packet.field70 == -1 && packet.field71 == 0);
    assert(packet.field5C == 0x200005 && packet.field60 == 0x60600);
    assert(packet.firstRange == 255 && packet.secondBase == -63);
    assert(simulate(0, .75f) == .25f && n == 1 && j == 2);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "emitter"
            subprocess.run(["gcc", "-std=c11", "-O2", "-fno-strict-aliasing",
                            "-x", "c", "-", "-o", str(exe)],
                           input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)
