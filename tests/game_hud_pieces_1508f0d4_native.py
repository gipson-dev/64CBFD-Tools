"""Compare the HUD update against the guest trace using 32-bit SDK layouts."""
from pathlib import Path
import subprocess
import tempfile

from tools.tests.test_game_projected_packet_draw import native_command


HEAD = r"""
#include <ultra64.h>
#include "structs.h"
struct256 *D_800D245C;
struct17 D_800D2890;
u8 D_800D2456, D_800D2457, D_800CC49A;
s32 D_800D2444, D_800BE9E4;
f32 D_800D2410[6], D_800D2428[3], D_800D2438[3];
s16 D_8009DCBA=-600, D_8009DCB4[6]={-1500,580,-1668,-600,580,-1668};
f32 D_8009DD04=.85f, D_8009DD08=-.1f, D_8009DD0C=.01f, D_8009DD10=.1f;
f32 D_8009DD14=.03f, D_8009DD18=.03f;
void func_1508F9C4(void);
"""

TAIL = r"""
static struct256 nodes[3];
static u8 tags[3];
static u32 trace[512*90], n;
static int bad;
static void put(u32 x) {trace[n++]=x;}
static void putf(f32 x) {union {f32 f; u32 u;} v={x}; put(v.u);}
static int id(struct256 *p) {return p ? p-nodes+1 : 0;}

void func_100043B4(s32 *p, u32 tag) {
    int j=id((struct256 *)p);
    tags[j-1]=tag;
    put(10+j);
}
void func_1508F7BC(void) { D_800D2456--; put(20); }
void func_1508F9C4(void) { D_800D2410[D_800D2456++]=0; put(30); }
u16 func_10010F30(s32 code, u16 volume, u8 pan, s16 a, u8 b) {
    if(code!=0x1A6 || volume!=0x7FFF || pan!=0x40 || a || b) bad=1;
    put(40);
    return 0;
}
void _start(void) {
    for (int c=0;c<512;c++) {
        int begin=n++;
        D_800BE9E4=(int[]){0,1,2,5}[c%4];
        D_800D2444=(int[]){0,1,9,240}[c/4%4];
        D_800D2428[0]=(f32[]){-600,-625,-1400,-1500}[c/16%4];
        D_800D2456=c/64%7;
        D_800D2457=(c%5 || c/16%4==0) ? D_800D2456 : 3;
        D_800CC49A=c%3 ? D_800D2456 : c/11%7;
        for(int i=0;i<6;i++)
            D_800D2410[i]=(f32[]){0,.25f,.98f,1,1.25f,.8f}[(c+i)%6];
        D_800D245C=c%9 ? nodes : 0;
        for(int i=0;i<3;i++) {
            D_800D2438[i]=i*7.5f-4;
            ((f32 *)&D_800D2890)[i]=i*.25f-1;
            tags[i]=0;
            nodes[i].unk80=i<2 ? &nodes[i+1] : 0;
            for(int j=0;j<12;j++) (&nodes[i].unk84)[j]=i*3.5f+j-5;
            nodes[i].unkB4=(c/7+i*2)%7;
        }
        func_1508F0D4();
        trace[begin]=n-begin-1;
        put(id(D_800D245C)); put(D_800D2456); put(D_800D2457);
        put(D_800D2444); putf(D_800D2428[0]);
        for(int i=0;i<6;i++) putf(D_800D2410[i]);
        for(int i=0;i<3;i++) putf(D_800D2438[i]);
        for(int i=0;i<3;i++) putf(((f32 *)&D_800D2890)[i]);
        for(int i=0;i<3;i++) {
            put(tags[i]); put(id(nodes[i].unk80)); put(nodes[i].unkB4);
            for(int j=0;j<12;j++) putf((&nodes[i].unk84)[j]);
        }
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(4*n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"(bad || (u32)written!=4*n));
    __builtin_unreachable();
}
"""


def native(body, opt):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'hud.c'
        exe = path.with_suffix('')
        path.write_text(HEAD + body + TAIL)
        command = native_command(opt, False) + ['-fno-strict-aliasing', '-fwrapv', '-mstackrealign',
                                               str(path), '-o', str(exe)]
        result = subprocess.run(command, capture_output=True, cwd=Path(__file__).resolve().parents[2])
        if result.returncode:
            raise RuntimeError(result.stderr.decode()[-1500:])
        return subprocess.check_output([str(exe)])
