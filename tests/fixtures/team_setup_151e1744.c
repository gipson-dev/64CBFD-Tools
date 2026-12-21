#include <ultra64.h>
#include <stdarg.h>

u8 D_800E0BB1, D_800E0A95, D_800E0B94, D_8008FD74;
s8 D_800E0A96, *D_8008FDD4, D_800AB691[12], D_8008FE40, D_8008FE44[16];
s8 D_800E0C00[16], D_8008FDA0, D_8008FDC4, D_800E0BB0, D_800E0BC8[4];
s32 D_800BE9E4, D_800E0A88;
s8 D_800AB710[5][12];
u8 D_800AB62C[30];
char D_800AB864[4], D_800AB868[4], D_800AB86C[4], D_800AB870[4], D_800AB874[4];
char D_800AB878[4], D_800AB87C[4], D_800AB880[4], D_800AB884[4], D_800AB88C[4];
u8 D_800AB890[4], D_800AB894[4], D_800AB898[4];
void func_151E4314(void) {}
void func_1504332C(u8,u8,u8,u8);
void func_150432FC(s16,s16);
void func_15042E3C(char *,...);
void func_15042D94(s32,s32,u8,u8 *,...);
u16 func_10010F30(s32,u16,u8,s16,u8);
#include "candidate.h"

extern u32 cases[];
__asm__(".data\n.align 4\ncases: .incbin \"cases.bin\"\n.text");
static u32 *p, result[512], n, numbered;
static u32 take(void) { return *p++; }
static void push(u32 x) {
    if (n == 512) __builtin_trap();
    result[n++] = x;
}
static u32 message(void *ptr) {
#define ADDRESS(k) if(ptr == D_##k) return 0x##k
    ADDRESS(800AB864); ADDRESS(800AB868); ADDRESS(800AB86C); ADDRESS(800AB870);
    ADDRESS(800AB874); ADDRESS(800AB878); ADDRESS(800AB87C); ADDRESS(800AB880);
    ADDRESS(800AB884); ADDRESS(800AB88C); ADDRESS(800AB890); ADDRESS(800AB894); ADDRESS(800AB898);
#undef ADDRESS
    __builtin_trap();
}
void func_1504332C(u8 r,u8 g,u8 b,u8 a) {
    push(0x1504332C); push(r); push(g); push(b); push(a);
}
void func_150432FC(s16 x,s16 y) {
    push(0x150432FC); push(x); push(y);
}
void func_15042E3C(char *msg,...) {
    va_list args;
    va_start(args,msg);
    push(0x15042E3C); push(message(msg)); push(va_arg(args,int));
    va_end(args);
}
void func_15042D94(s32 x,s32 y,u8 flags,u8 *msg,...) {
    va_list args;
    va_start(args,msg);
    push(0x15042D94); push(x); push(y); push(flags); push(message(msg)); push(va_arg(args,int));
    va_end(args);
}
s32 func_151E24F0(s32 *out) {
    push(0x151E24F0);
    out[0]=3; out[1]=1; out[2]=2; out[3]=0;
    return numbered;
}
u16 func_10010F30(s32 sound,u16 rate,u8 vol,s16 pan,u8 flags) {
    push(0x10010F30); push(sound); push(rate); push(vol); push(pan); push(flags);
    return 0;
}
void run(void) {
    u16 state[48];
    p=cases;
    for(int i=0;i<60;i++) D_800AB710[i/12][i%12]=take();
    for(int i=0;i<30;i++) D_800AB62C[i]=take();
    for(int k=0;k<640;k++) {
        n=1;
        numbered=k%2;
        D_8008FDD4=(s8*)state;
        D_8008FDD4[0x42]=1;
        D_8008FDD4[0x3f]=0;
        D_800AB691[10]=take();
        D_8008FE40=take();
        state[16]=take();
        D_800E0A95=take();
        D_800E0A96=take();
        D_800BE9E4=take();
        D_8008FDA0=take();
        D_8008FDC4=take();
        D_800E0BB0=D_800E0BB1=D_800E0B94=D_800E0A88=D_8008FD74=0;
        for(int i=0;i<16;i++) D_8008FE44[i]=D_800E0C00[i]=0;
        for(int i=0;i<4;i++) {
            D_800E0BC8[i]=0;
            state[17+i]=take();
            D_8008FE44[i]=take();
            D_800E0C00[i]=take();
        }
        func_151E1744();
        push(D_800E0A95); push((u8)D_800E0A96); push((u8)D_8008FDA0); push((u8)D_8008FDC4);
        push(D_800E0BB0); push(D_800E0BB1); push(D_800E0B94);
        push(D_800E0A88==(s32)func_151E4314 ? 0x151E4314 : D_800E0A88);
        push(D_8008FD74); push(state[16]); push(D_8008FDD4[0x3f]);
        for(int i=0;i<4;i++) push((u8)D_800E0BC8[i]);
        for(int i=0;i<16;i++) push((u8)D_8008FE44[i]);
        for(int i=0;i<16;i++) push((u8)D_800E0C00[i]);
        result[0]=n;
        u32 rc=4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1),"c"(result),"d"(n*4) : "memory");
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
