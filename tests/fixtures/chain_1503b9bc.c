#include "candidate.h"
extern const u8 cases[];
__asm__(".pushsection .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.popsection");
static const u8 *cursor = cases;
static void take(void *p, u32 n) {
  for (u32 j = 0; j < n; j++)
    ((u8 *)p)[j] = *cursor++;
}
static u32 next(void) {
  u32 v;
  take(&v, 4);
  return v;
}
static void emit(void *p, u32 n) {
  while (n) {
    s32 rc = 4;
    __asm__ volatile("int $0x80"
                     : "+a"(rc)
                     : "b"(1), "c"(p), "d"(n)
                     : "memory");
    if (rc <= 0)
      __builtin_trap();
    n -= rc;
    p = (u8 *)p + rc;
  }
}
static u32 logbuf[1024], pos;
static void push(u32 v) {
  if (pos >= 1024)
    __builtin_trap();
  logbuf[pos++] = v;
}

_Static_assert(sizeof(ChainState1503CB98)==80,"size");
_Static_assert(sizeof(struct127)==812,"actor");
static struct126 motion;
static ChainState1503CB98 state;
static ChainMatrix matrices[28];
static struct108 camera;
struct127 D_800CC2D0[26];
u8 D_800CC5CB[26*812];
u8 D_800C4000,D_800BEAC0,D_800BEA0C,D_800C35EA,D_800C3C9D;
s32 D_800BE9E4,D_800DBFF4;
struct17 D_800C4008;
f32 D_800986F0[4],D_80098700[4],D_80098710[4],D_80098720[4],D_80098730[4],D_80098740[5],D_80098754[5],D_80098768[5];
f32 D_80098838,D_8009883C,D_80098840,D_80098844,D_80098848,D_8009884C,D_80098850,D_80098854,D_80098858,D_8009885C;
static u32 seed;
static u32 bits(f32 f){union{f32 f;u32 w;}v={f};return v.w;}
static f32 real(u32 w){union{u32 w;f32 f;}v={w};return v.f;}
static u32 random_word(void){seed=seed*1664525+1013904223;return seed;}
s32 func_150ADA20(void){u32 x=random_word();push(0x150ada20);push(x);return x;}
void func_1503B7C0(struct127 *obj){
 push(0x1503b7c0);push(0x800cc2d0+812*(obj-D_800CC2D0));
 for(u32 j=0;j<80;j++)((u8 *)&state)[j]=0;
 state.step=30;state.delay=random_word()%30;motion.unk11C=&state;
}
void func_1503CB98(s32 slot,s32 mode,f32 blend,ChainState1503CB98 *s){
 if(s!=&state)__builtin_trap();
 push(0x1503cb98);push(slot);push(mode);push(mode==2?bits(blend):0);push(0x80300000);
}
f32 sinf(f32 x){push(0x15047d60);push(bits(x));return real(next());}
f32 cosf(f32 x){push(0x15047c00);push(bits(x));return real(next());}
f32 sqrtf(f32 x){__asm__("sqrtss %0,%0":"+x"(x));return x;}
f32 fabsf(f32 x){return __builtin_fabsf(x);}
static f32 angle(u32 pc,f32 x,f32 y){
 push(pc);push(bits(x));if(pc!=0x15048360)push(bits(y));u32 out=next();push(out);return real(out);
}
f32 func_15048360(f32 x){return angle(0x15048360,x,0);}
f32 func_150484A0(f32 x,f32 y){return angle(0x150484a0,x,y);}
f32 func_15048A70(f32 x,f32 y){return angle(0x15048a70,x,y);}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nud2");
void run(void){
 u32 n=next();
 /*TABLES*/
 for(s32 j=0;j<28;j++){matrices[j][3][0]=j+4;matrices[j][3][1]=j/2.0f-3;matrices[j][3][2]=10-j;}
 while(n--){
 u32 slot=next();struct127 *obj=&D_800CC2D0[slot];
 take(obj,812);take(&state,80);take(&camera,0x9a0);
 D_800CC5CB[slot*812]=obj->unk2FB;
 if(obj->camera)obj->camera=&camera;
 if(obj->unk31C)obj->unk31C=&motion;
 if(obj->unk1D4)obj->unk1D4=(struct255 *)matrices;
 D_800BE9E4=next();D_800BEAC0=next();D_800BEA0C=next();D_800DBFF4=next();
 motion.unk11C=next()?0:&state;D_800C4000=128|(next()<<slot);
 motion.unk78=next();D_800C35EA=next();D_800C3C9D=next();seed=next();
 D_800C4008.unk0=D_800C4008.unk4=D_800C4008.unk8=0;
 func_1503B9BC(slot);
 emit(logbuf,pos*4);pos=0;emit(&state,80);emit(&D_800C4000,1);emit(&D_800C4008,12);
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
 __builtin_unreachable();
}
