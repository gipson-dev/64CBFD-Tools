#include "types.h"
#include "native_runtime.h"
#include "cases.h"
#include <stddef.h>
DirectionSample150124A0 D_800DCA30[30] __attribute__((used,externally_visible));
DirectionSampleConfig150124A0 D_8009F920[3];
f32 D_80096570;
__asm__(".globl D_800DCC10\n.set D_800DCC10,D_800DCA30+480");
static const SampleCase *active;
static u32 nr,ns,nq,nf;
static u8 object[128] __attribute__((aligned(8)));
static u8 initial[480];
extern void call_target(void);
_Static_assert(sizeof(void*)==4,"O32 pointer width");
_Static_assert(sizeof(DirectionSample150124A0)==16,"record stride");
_Static_assert(sizeof(DirectionSampleConfig150124A0)==16,"config stride");
_Static_assert(offsetof(DirectionSampleConfig150124A0,heading)==12,"heading offset");
static void require(int yes) { if(!yes)exit(42); }
static u32 bits(f32 f) { u32 b;memcpy(&b,&f,4);return b; }
static f32 floating(u32 b) { f32 f;memcpy(&f,&b,4);return f; }
s32 func_150ADA20(void) {
    static const u32 words[8]={0,1,12,13,0x7fffffff,0x80000000u,0xfffffffeu,0xffffffffu};
    u32 i=nr++,v;
    if(active->mutation && !(i&1))D_8009F920[i/20].heading+=7;
    v=i<8?words[(active->seed+i)%8]:(active->seed+i*0x9e3779b9u)*0x85ebca6bu;
    return (s32)v;
}
f32 func_151423D8(u8 angle) {
    u32 index,v;
    require(ns<120 && active->angles[ns++]==angle);
    index=(angle&64)?64-(angle&63):(angle&63);v=sine_table[index];
    if((angle&192)!=0 && (angle&192)!=192)v^=0x80000000u;
    return floating(v);
}
s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 a6,void *a7,
        f32 *hx,f32 *hy,f32 *hz,f32 *a11,s32 *a12,s32 a13,f32 a14) {
    u32 i=nq++,k;u32 observed[6]={bits(x),bits(y),bits(z),bits(dx),bits(dy),bits(dz)};
    require(i<30 && !a6 && !a7 && hx && hy && hz && !a11 && !a12 && !a13 && bits(a14)==0);
    for(k=0;k<6;k++)require(observed[k]==active->rays[i][k]);
    *hx=((s32)(i*17+active->seed)-240)*.25f;
    *hy=((s32)(i*17+31+active->seed)-240)*.25f;
    *hz=((s32)(i*17+62+active->seed)-240)*.25f;
    if(active->mutation)D_80096570=2.f;
    if(active->status==0 || (active->status==2 && i%3==0))return 0;
    return active->status==3?-1:1;
}
struct260 *func_151491F4(s16 a,s8 b,s8 c,u8 d,u8 e,s32 f,u8 g,s32 h) {
    require(nf++==0 && a==300 && b==-1 && c==7 && !d && !e && f==6 && g==255 && !h);
    return active->outcome?(struct260*)object:0;
}
__attribute__((used,externally_visible)) int main(void) {
    unsigned c,i,j;u16 packet[3];
    for(c=0;c<sizeof(cases)/sizeof(cases[0]);c++) {
        active=&cases[c];nr=ns=nq=nf=0;
        require(fesetround((int[]){0,3,2,1}[active->rm])==0);
        for(i=0;i<480;i++)((u8*)D_800DCA30)[i]=(u8)(i*29+active->seed*11+90);
        memcpy(initial,D_800DCA30,480);memcpy(D_8009F920,config_initial,48);
        D_80096570=floating(0x3f7851ec);memset(object,0xa5,sizeof(object));
        call_target();require(nr==60 && ns==120 && nq==30 && nf==1);
        for(i=0;i<30;i++) {
            require(bits(D_800DCA30[i].x)==active->outputs[i][0]);
            require(bits(D_800DCA30[i].y)==active->outputs[i][1]);
            require(bits(D_800DCA30[i].z)==active->outputs[i][2]);
            for(j=12;j<16;j++)require(((u8*)D_800DCA30)[16*i+j]==initial[16*i+j]);
        }
        if(active->outcome) {
            memcpy(packet,object+40,6);require(packet[0]==20 && packet[1]==50 && packet[2]==0);
        }
        for(i=0;i<128;i++)if(!active->outcome || i<40 || i>=46)require(object[i]==0xa5);
    }
    printf("%u SDK32 sample-grid cases passed\n",c);return 0;
}
