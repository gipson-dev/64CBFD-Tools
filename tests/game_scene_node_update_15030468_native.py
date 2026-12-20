"""Compare freestanding 32-bit execution with the retail scene-node trace."""
from pathlib import Path
import struct
import subprocess
import tempfile

from tools.tests.test_game_oriented_record_overlap import START, TYPES


def record(case):
    trace, nodes, joints, outputs = case
    words = []
    for event in trace:
        tag, *args = event
        words.append(('actor', 'callback', 'remove', 'parent', 'resolve', 'convert',
                      'local', 'spin', 'multiply', 'publish', 'refresh').index(tag) + 1)
        for value in args:
            if value is None:
                continue
            if isinstance(value, bytes):
                if len(value) == 1:
                    words.append(value[0])
                else:
                    words.extend(struct.unpack(f'>{len(value) // 4}I', value))
            else:
                words.append(1 if value == 'temporary' else value)
    words.extend([nodes[5], nodes[261], nodes[517], int.from_bytes(nodes[28:30], 'big'),
                  int.from_bytes(nodes[84:88], 'big')])
    words.extend(struct.unpack('>80I', joints + outputs))
    return struct.pack('<' + 'I' * len(words), *words)


PRE = TYPES + r"""
typedef unsigned short u16;
typedef struct { f32 data[4][4]; } Mtx;
#define NULL ((void *)0)
static u8 nodes[768], actorData[512], parentData[128], attachment[1024];
static Mtx joints[3], outputs[2];
static f32 transform[] = {14,-4,5,7,8,9};
static Mtx sample = {{{3,4,0,9},{0,-3,4,8},{2,0,0,7},{11,12,13,6}}};
u8 *D_800C3EE0, D_800BE9C0;
s32 D_800BE9E4 = 3;
static int failure;
static u32 logbuf[512], count;
static void emit(u32 v) {
    if (count >= 512) __builtin_trap();
    logbuf[count++] = v;
}
static void block(void *p) {
    for (int i=0; i<16; i++) emit(((u32 *)p)[i]);
}
static void real32(f32 x) {
    union { f32 f; u32 u; } v = {x};
    emit(v.u);
}
static u32 addr(void *p) {
    u32 v=(u32)p;
    if (!v) return 0;
    if (v-(u32)nodes < sizeof(nodes)) return 0x80100000 + v-(u32)nodes;
    if (p==actorData) return 0x80110000;
    if (v-(u32)joints < sizeof(joints)) return 0x80120000 + v-(u32)joints;
    if (p==parentData) return 0x80130000;
    if (p==attachment) return 0x80140000;
    if (v-(u32)outputs < sizeof(outputs)) return 0x80150000 + v-(u32)outputs;
    return 1; /* A stack-resident converted matrix. */
}
u8 *func_15083E90(s32 key) {
    emit(1); emit(key);
    return key==1 && failure==1 ? NULL : actorData;
}
static s32 callback(u8 *n,u8 *a) {
    emit(2); emit(addr(n)); emit(addr(a)); emit(n[5]);
    return failure==2;
}
s32 (*D_800841C0[])(u8 *, u8 *)={0,0,callback};
void func_15030158(u8 *n,s32 flag) {
    emit(3); emit(addr(n)); emit(flag); emit(n[5]);
    *(u8 **)(n+84)=NULL;
}
s32 func_1503195C(u8 *a, s32 key, u32 ordinal) {
    emit(4); emit(addr(a)); emit(key); emit(ordinal);
    return failure==3 ? 0 : (s32)parentData;
}
s32 func_15031070(u8 *n,u8 *a,Mtx **p,Mtx **q) {
    emit(5); emit(addr(n)); emit(addr(a));
    *p=joints; *q=joints+1;
    return failure!=4;
}
void guMtxL2F(f32 m[4][4],Mtx *p) {
    emit(6); emit(addr(p)); *(Mtx *)m=sample;
}
void func_150A9B0C(f32 m[4][4],f32 a,f32 b,f32 c,f32 x,f32 y,f32 z) {
    emit(7); real32(a); real32(b); real32(c); real32(x); real32(y); real32(z);
    *(Mtx *)m=sample;
}
void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z) {
    emit(8); real32(x); real32(y); real32(z); *(Mtx *)m=sample;
}
void func_150A7A48(f32 a[4][4], f32 b[4][4], f32 c[4][4]) {
    emit(9); block(a); block(b); *(Mtx *)c=*(Mtx *)b;
}
void guMtxF2L(f32 a[4][4],Mtx *p) {
    emit(10); emit(addr(p)); block(a); *p=*(Mtx *)a;
}
void func_1503F4B0(u8 *a) {
    void *p=((void **)(a+0x3e0))[D_800BE9C0];
    emit(11); emit(addr(a)); emit(addr(p)); if(p) block(p);
}
f32 sqrtf(f32 x) { return __builtin_sqrtf(x); }
"""

POST = r"""
static void clear(u8 *p, int len) {
    while (len--) *p++=0;
}
static int run(void) {
    static u16 times[]={0,1,3,10,65535};
    for (int k=0;k<512;k++) {
        int kind=(k>>1)&7;
        failure=k>>6;
        count=0;
        D_800BE9C0=k&1;
        clear(nodes,sizeof(nodes));
        clear((u8 *)outputs,sizeof(outputs));
        clear(attachment,sizeof(attachment));
        for(int i=0;i<3;i++) {
            joints[i]=sample;
            u8 *n=nodes+256*i;
            n[0]=i+1;
            *(u8 **)(n+84)=i==2 ? NULL : n+256;
            *(u16 *)(n+28)=65535;
        }
        D_800C3EE0=k ? nodes : NULL;
        *(Mtx **)(actorData+0x1d4)=failure==5 ? NULL : joints;
        *(u16 *)(actorData+0x84)=12;
        *(u8 **)(parentData+72)=k&32 ? attachment : NULL;
        nodes[2]=1; nodes[7]=2;
        *(u16 *)(nodes+30)=k&16 ? 7 : 0;
        *(u16 *)(nodes+32)=2;
        *(u16 *)(nodes+28)=times[k%5];
        if (failure>=6) {
            *(u16 *)(nodes+10)=3;
            *(u16 *)(nodes+((k&1)?12:14))=failure==6 ? 12 : 15;
        }
        *(Mtx **)(nodes+52)=kind>=2 ? outputs : NULL;
        *(u8 **)(nodes+72)=kind%2 ? attachment : NULL;
        *(f32 **)(nodes+68)=kind>=6 ? transform : NULL;
        nodes[22]=kind==4 || kind==5 ? 4 : 1;
        *(s16 *)(nodes+34)=k&32 ? -16384 : 0;
        *(f32 *)(nodes+64)=2.5f;
        func_15030468();
        emit(nodes[5]); emit(nodes[261]); emit(nodes[517]); emit(*(u16 *)(nodes+28));
        emit(addr(*(u8 **)(nodes+84)));
        for (int i=0;i<3;i++) block(joints+i);
        block(outputs); block(outputs+1);
        int written;
        __asm__ volatile("int $0x80" : "=a"(written) :
            "a"(4),"b"(1),"c"(logbuf),"d"(count*4) : "memory");
        if (written!=count*4) return 1;
    }
    return 0;
}
"""


def native(candidate, opt):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        src = root / 'node.c'
        src.write_text(PRE + candidate + POST + START)
        binary = root / 'node'
        subprocess.run(['cc', '-m32', opt, '-std=c99', '-ffreestanding', '-nostdlib',
                        '-static', '-fno-pie', '-no-pie', '-fno-stack-protector',
                        '-fno-strict-aliasing', '-msse2', '-mfpmath=sse', '-ffp-contract=off',
                        '-fno-math-errno', str(src), '-o', str(binary)], check=True)
        return subprocess.check_output([binary], timeout=10)
