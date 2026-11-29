/* SDK32 vertex/color storage, cursor narrowing and independent full-array model. */
#include "types.h"
#include "native_runtime.h"
extern void call_target(const Vtx *,u32);
EnvironmentColorBytes *D_800BE510[4];
u16 D_800BE528;
static EnvironmentColorBytes colors[65536],expected[65536];
static Vtx vertices[65540];
_Static_assert(sizeof(void *)==4 && sizeof(long)==4 && sizeof(Vtx)==16 && sizeof(EnvironmentColorBytes)==3 && sizeof(u16)==2,"SDK32 sizes");
_Static_assert(__builtin_offsetof(Vtx,v.cn)==12,"vertex RGB offsets");
static u32 checks;
static int one(u32 count,u16 start,u32 seed){
    u32 i,j,slot=start;u8 *p;
    for(i=0;i<65536;++i){colors[i].red=expected[i].red=(u8)(i*3+seed);colors[i].green=expected[i].green=(u8)(i*5+seed+1);colors[i].blue=expected[i].blue=(u8)(i*7+seed+2);}
    for(i=0;i<=count;++i){p=(u8 *)&vertices[i];for(j=0;j<16;++j)p[j]=(u8)(i*13+j*29+seed*7+90);}
    for(i=0;i<count;++i){
        expected[slot].red=vertices[i].v.cn[0];expected[slot].green=vertices[i].v.cn[1];expected[slot].blue=vertices[i].v.cn[2];slot=(slot+1)&65535;
    }
    D_800BE510[0]=colors;D_800BE510[1]=colors+1;D_800BE510[2]=colors+2;D_800BE510[3]=colors+3;D_800BE528=start;
    call_target(count?vertices:0,count);++checks;
    if(D_800BE528!=slot || memcmp(colors,expected,sizeof(colors)) || D_800BE510[0]!=colors || D_800BE510[1]!=colors+1 || D_800BE510[2]!=colors+2 || D_800BE510[3]!=colors+3)return 42;
    return 0;
}
__attribute__((used,externally_visible)) int main(int argc,char **argv){
    static const u16 starts[]={0,1,255,32767,65534,65535};static const u32 counts[]={65535,65536,65539};u32 n,i,s;int code;
    (void)argc;(void)argv;
    for(n=0;n<=20;++n)for(i=0;i<6;++i)for(s=0;s<3;++s)if((code=one(n,starts[i],s)))return code;
    for(n=0;n<3;++n)for(i=0;i<3;++i)if((code=one(counts[n],starts[i+3],n+i)))return code;
    printf("passed %u SDK32 vertex color cases\n",checks);return checks==387?0:43;
}
