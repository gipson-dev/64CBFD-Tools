#include <ultra64.h>
#include "structs.h"
typedef struct { f32 x,y,z; s16 a,b,c,pad; } ClipVertex;
typedef union { ClipVertex vertex; u8 bytes[20]; } ClipInput;
struct127 D_800CC2D0[26];
f32 D_800DE028;
s32 D_800DE038;
u8 D_800BE9C0=1, D_800DF0E1, *D_800DF088=(u8*)0x35000;
f32 D_800DF0F8[8][4][4];
void func_10004074(void *);
Gfx *func_1510B7B4(Gfx *,s32);
Gfx *func_15184FA4(Gfx *,s32,s32,s32);
f32 func_15184368(s32,s32,f32,f32,f32,f32);
s32 func_15184DF0(s32,s32,f32*,f32*,f32*);
s32 func_1518652C(s32,s32,s32,ClipVertex*,f32 [4][4],ClipVertex*);
s32 func_15185F24(ClipInput*,s32,s32,Vtx*,s32*,s32);
#include "candidate.h"

s32 D_8008D3E0, D_800DE01C=100,D_800DE020=60,D_800DE024=24,D_800DE030=1016;
static u16 config[16];
u16 *D_800B0DF0=config;
s32 D_80082FA4=1;
static Vp vp[32];
u8 *D_800BE628=(u8*)vp;
Vp D_800DF090[2];
u8 D_800DF0E0;
void *D_800C48F0[256];
Gfx D_8008D410[1],*D_800BE9C8[2];
s32 D_800BEBA4;
static Vtx vertices[256];
static ClipVertex geometry[128];
static Gfx dl[4096];
static u8 extra[25][256];
static s32 mode;
extern u32 cases[];
__asm__(".data\n.align 4\ncases: .incbin \"scenes272.bin\"\n.text");
static u32 *p;
static union {f32 f; u32 u;} bits;
static void check(int ok) { if (!ok) __builtin_trap(); }
static u32 take(void) {return *p++;}
static void write_data(void *a,u32 n) {
    u32 rc = 4;
    __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1),"c"(a),"d"(n) : "memory");
}
void *memcpy(void *d,const void *s,u32 n) {
    for(u32 i=0;i<n;i++) ((u8*)d)[i]=((const u8*)s)[i];
    return d;
}
s32 allocate_memory(s32 n,s32 kind,s32 a,s32 b) {
    check(a==1 && b==1);
    if(kind==3) {
        check(n==16*(D_8008D3E0+28));
        return mode==1 ? 0 : (s32)vertices;
    }
    check(n==20*D_8008D3E0 && kind==2);
    return mode==2 ? 0 : (s32)geometry;
}
void func_10004074(void *a) { check(a==(mode==2 ? (void*)vertices : (void*)geometry)); }
s32 func_150849CC(u8 *a,s32 *b) {*b=13; return 100;}
s32 func_1503DA9C(u8 *a,s32 b,s32 c,s32 d) {check(b==100 && c==13 && d==0);return 0;}
s32 func_15184DF0(s32 i,s32 v,f32 *a,f32 *b,f32 *c) {
    *a=1.5f; *b=2.5f; *c=3.5f;
    return mode!=9;
}
f32 func_15184368(s32 i,s32 slot,f32 w,f32 h,f32 d,f32 prev) {
    check(w==1.5f && h==2.5f && d==3.5f);
    return mode==10 ? 0 : 0.25f+slot;
}
s32 func_1518652C(s32 a,s32 b,s32 r,ClipVertex *g,f32 m[4][4],ClipVertex *end) {
    check(g==geometry && end==geometry+D_8008D3E0-2 && r==230);
    return take();
}
s32 func_151873E4(s32 a,s32 b,s32 r,ClipVertex *g,f32 m[4][4],ClipVertex *end,s32 n) {
    return n;
}
Gfx *func_15184FA4(Gfx *d,s32 i,s32 slot,s32 v) {check(!v);return d+1;}
Gfx *func_1510B7B4(Gfx *d,s32 v) {check(!v);return d+1;}
s32 func_15185F24(ClipInput *input,s32 n,s32 plane,Vtx *out,s32 *offsets,s32 split) {
    check(n==3 && plane==26 && take()==(u32)split);
    for(int i=0;i<5;i++) offsets[i]=take();
    return offsets[4];
}
void run(void) {
    p=cases;
    for(int k=0;k<272;k++) {
        mode=k%16;
        for(int i=0;i<4096;i++) dl[i].words.w0=dl[i].words.w1=0xdddddddd;
        D_800BE9C8[1]=dl;
        D_800BEBA4=mode==5 ? 2 : 3000;
        D_8008D3E0=take();
        D_800DE028=125;
        D_800DE038=mode==4 ? 0 : 1+k%4;
        D_800DF0E0=take();
        D_800DF0E1=3;
        config[15]=take();
        vp[29].vp.vtrans[2]=30000;
        D_800DF090[0].vp.vtrans[2]=0;
        for(int i=0;i<25;i++) {
            struct127 *a=&D_800CC2D0[i];
            a->interaction_state=take(); a->id=take(); a->unk5=take();
            a->unk65=take(); a->pad66=take(); a->unk74=take(); a->unk84.uh=take();
            a->unk124=take(); a->unk127=take(); a->pad1C8=take(); a->pad288[0x40]=take();
            a->unk1D4=a->interaction_state ? (void*)extra[i] : NULL;
            a->unk31C=take() ? (void*)extra[i] : NULL;
            extra[i][0x95]=take(); extra[i][0x98]=take();
            a->x_position=-5.5f*i; a->z_position=0.25f+i;
            D_800C48F0[a->id]=mode==8 ? NULL : (void*)vertices;
        }
        D_800C48F0[100]=mode==8 ? NULL : (void*)vertices;
        Gfx *end=func_15186794(dl,mode==0);
        bits.f=D_800DE028;
        u32 row[]={0x40000+8*(end-dl),D_8008D3E0,bits.u,D_800DF0E0,D_800DF0E1,
                   config[15],D_800DF090[0].vp.vtrans[2]};
        write_data(row,sizeof(row));
        for(int i=0;i<4096;i++) {
            unsigned int *addr=&dl[i].words.w1;
            if(dl[i].words.w0==0xde000000 && *addr==(u32)D_8008D410) *addr=0x8008D410;
            if(dl[i].words.w0==0xdc080008) {
                if(*addr==(u32)D_800DF090) *addr=0x800DF090;
                else if(*addr==(u32)&vp[29]) *addr=0x241d0;
            }
            if(dl[i].words.w0>>24==1) *addr=0x50000+*addr-(u32)vertices;
        }
        write_data(dl,sizeof(dl));
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
