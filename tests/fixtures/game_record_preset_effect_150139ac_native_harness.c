#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4;
f32 D_800DCD90,D_80096648,D_8009664C;
EffectPreset150139AC D_80095FA0[6];
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[64];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record,*output;
static u32 calls;
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52&&sizeof(EffectPreset150139AC)==56,"input strides");
_Static_assert(sizeof(PresetEffectPayload150139AC)==112,"payload size");
_Static_assert(__builtin_offsetof(PresetEffectPayload150139AC,color)==64,"color");
_Static_assert(__builtin_offsetof(PresetEffectPayload150139AC,sound)==68,"sound");
_Static_assert(__builtin_offsetof(PresetEffectPayload150139AC,leaf)==108,"leaf");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void observe(u32 t,u32 n,const u32 *a){u32 i;if(calls>=current->calls||current->types[calls]!=t)FAIL();for(i=0;i<n;i++)if(a[i]!=current->args[calls][i])FAIL();calls++;}
static void mutate(u32 stage){u32 i;u8 *p=(u8 *)&D_80095FA0[current->index];s16 a[3]={-32768,32767,-1},b[3]={32767,-32768,1234};if(!(current->mutation&stage))return;for(i=0;i<3;i++)*(s16 *)(record+2*i)=(stage==1?a:b)[i];*(u32 *)(record+24)=5;p[51]=stage==1?0:255;*(f32 *)(p+4)=stage;p[48]=stage*17;D_8009664C=-(f32)stage;}
void func_1510F800(s32 context){u32 a[1]={context};observe(1,1,a);mutate(1);}
u8 *func_1510FD20(s32 x,s32 z){u32 a[2]={x,z};observe(2,2,a);mutate(2);return(u8 *)current->leaf;}
u16 func_1000FA64(u16 id,s16 x,s16 y,s16 z,s32 a4,u16 a5,s16 a6,s32 a7,void *a8,s32 a9,s32 aA,s32 aB){u32 a[12]={id,x,y,z,a4,a5,a6,a7,(u32)a8,a9,aA,aB};observe(3,12,a);mutate(4);return current->soundResult;}
struct260 *func_151491F4(s16 a0,s8 a1,s8 a2,u8 a3,u8 a4,s32 a5,u8 a6,s32 a7){u32 a[8]={a0,a1,a2,a3,a4,a5,a6,a7};s32 i;observe(4,8,a);mutate(8);if(!current->outcome)return 0;*(u16 *)(output+14)=300;output[13]=0;output[16]=255;output[17]=6;output[18]=255;output[19]=10;for(i=0;i<16;i++)output[20+i]=0;return(struct260 *)output;}
static u32 hole(u32 off){return off==67||off==70||off==71||(off>=76&&off<96)||off==102||off==103;}
void *traced_memcpy(void *dst,const void *src,size_t n){u8 canonical[112],selected[87];const u8 *raw=src;u32 a[3]={(u32)dst,current->args[calls][1],n},i,j,k=0;observe(5,3,a);if(dst!=output+40||n!=112)FAIL();memcpy(canonical,raw,112);for(i=0;i<112;i+=4){if((i<=32)||(i>=40&&i<=60)||i==72||i==96||i==104||i==108)for(j=0;j<4;j++)canonical[i+j]=raw[i+3-j];}for(i=36;i<=38;i+=2){canonical[i]=raw[i+1];canonical[i+1]=raw[i];}canonical[68]=raw[69];canonical[69]=raw[68];for(i=0;i<112;i++)if(!hole(i))selected[k++]=canonical[i];if(k!=87||memcmp(selected,current->packet,87))FAIL();return memcpy(dst,src,n);}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper,i;record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);if((u32)record!=0x30000||(u32)output!=0x50000)return 43;fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[42]=func_150139AC;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){current=&cases[row];calls=0;memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,192);memcpy(D_80095FA0,current->tableIn,336);D_80096648=from_bits(current->globalsIn[0]);D_8009664C=from_bits(current->globalsIn[1]);D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(D_80095FA0,current->tableOut,336)||to_bits(D_80096648)!=current->globalsOut[0]||to_bits(D_8009664C)!=current->globalsOut[1])FAIL();for(i=0;i<192;i++)if(!(current->outcome&&i>=40&&i<152&&hole(i-40))&&output[i]!=current->outputOut[i])FAIL();}printf("cases=%u wrappers=2 initialized_bytes=87 copied_bytes=112 presets=6\n",row);return 0;}
