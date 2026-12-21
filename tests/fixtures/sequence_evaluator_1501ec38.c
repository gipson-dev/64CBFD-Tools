#include <ultra64.h>
u8 D_800C35EA[2], D_800C3638, D_800C363A[2];
u16 *D_800C35C8[2], *D_800C35D0[2];
u8 *D_800C3868[2][30], *D_800C35F0[2], *D_800C3958[2];
u8 *D_800C3778[2][30], *D_800C3960[2][30];
s32 D_800C35B0[2];
f32 D_800C35A4 = 9.25f;
#include "candidate.h"

struct Case {
    s32 group, active, size, frame;
    struct {
        u16 positions, kind, num, active;
        s16 xyz[3];
        u8 angle, pad;
        SequenceKey49D30 keys[75];
    } track[7];
};
extern struct Case cases[];
__asm__(".data\n.align 4\ncases: .incbin \"cases.bin\"\n.text");
static u16 positions[7], num[7], kinds[7][4];
static struct {
    u32 ready;
    f32 track[7][17];
    u32 used;
    u32 calls[1024];
} result;
static void emit(u32 x) { result.calls[result.used++] = x; }
static void emitf(f32 x) { union {f32 f;u32 u;} v = {x}; emit(v.u); }
static u32 addr(f32 *p) {return 0x33000 + (u32)p - (u32)result.track;}
f32 func_150497E0(f32 *p,s32 index,f32 f) {
    emit(0x150497E0);
    for (s32 i=0;i<4;i++) emitf(p[i]);
    emit(index); emitf(f);
    return -p[1];
}
void func_1501FE68(s32 i,f32 f,f32 *out,s32 g) {
    emit(0x1501FE68); emit(i); emitf(f); emit(addr(out)); emit(g);
    *out=77.5f;
}
void func_1501FC8C(s32 i,f32 f,f32 *x,f32 *y,f32 *z,s32 g) {
    emit(0x1501FC8C); emit(i); emitf(f); emit(addr(x)); emit(addr(y)); emit(addr(z)); emit(g);
    *x=-4.5f; *y=7.25f; *z=8;
}
void run(void) {
    for(s32 k=0;k<256;k++) {
        struct Case *c=&cases[k];
        s32 g=c->group;
        result.used=0;
        for(u32 j=0;j<sizeof(result.track);j++) ((u8*)result.track)[j]=0x55;
        D_800C3638=0x88;
        D_800C35EA[g]=c->active;
        D_800C363A[g]=c->size;
        D_800C35B0[g]=c->frame;
        D_800C35C8[g]=positions;
        D_800C35D0[g]=num;
        D_800C35F0[g]=(u8*)kinds;
        D_800C3958[g]=(u8*)result.track;
        for(s32 i=0;i<c->size;i++) {
            positions[i]=c->track[i].positions;
            kinds[i][0]=c->track[i].kind;
            num[i]=c->track[i].num;
            D_800C3868[g][i]=(u8*)c->track[i].xyz;
            D_800C3960[g][i]=&c->track[i].angle;
            D_800C3778[g][i]=c->track[i].active ? (u8*)c->track[i].keys : NULL;
        }
        func_1501EC38(g);
        result.ready=D_800C3638;
        __asm__ volatile("int $0x80" : : "a"(4),"b"(1),"c"(&result),"d"(sizeof(result)) : "memory");
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
