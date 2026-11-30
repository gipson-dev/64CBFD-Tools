#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4,D_800BE9F0;
f32 D_800DCD90;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[64];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record;
static u32 calls;
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(sizeof(StripSpanDescriptor150156F4)==36,"descriptor size");
_Static_assert(__builtin_offsetof(StripSpanDescriptor150156F4,upper)==4,"upper");
_Static_assert(__builtin_offsetof(StripSpanDescriptor150156F4,lower)==16,"lower");
_Static_assert(__builtin_offsetof(StripSpanDescriptor150156F4,height)==28,"height");
_Static_assert(__builtin_offsetof(StripSpanDescriptor150156F4,flags)==32,"flags");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
f32 fabsf(f32 v){return from_bits(to_bits(v)&0x7fffffff);}
static void mutate(u32 stage){u32 i;s16 a[3]={-32768,32767,-1},b[3]={32767,-32768,1234};if(!(current->mutation&stage))return;for(i=0;i<3;i++)*(s16 *)(record+2*i)=(stage==1?a:b)[i];*(s16 *)(record+8)=stage==1?123:-123;*(u32 *)(record+24)=stage==1?0xabcdef12:0x987654e3;D_800BE9F0=stage==1?44:11;}
void func_150A8050(f32 matrix[4][4],f32 a,f32 b,f32 zero){u32 i;if(calls++||to_bits(a)!=current->angles[0]||to_bits(b)!=current->angles[1]||to_bits(zero))FAIL();for(i=0;i<16;i++)((f32 *)matrix)[i]=i+1;mutate(1);}
void func_150A7960(f32 matrix[4][4],f32 zero,f32 height,f32 zero2,f32 *x,f32 *y,f32 *z){u32 i;if(calls++!=1||to_bits(zero)||to_bits(zero2)||height!=*(s16 *)(record+8))FAIL();for(i=0;i<16;i++)if(to_bits(((f32 *)matrix)[i])!=current->matrix[i])FAIL();*x=from_bits(current->endpoint[0]);*y=from_bits(current->endpoint[1]);*z=from_bits(current->endpoint[2]);mutate(2);}
s32 func_151ACBD4(void *descriptor,s32 extra){u8 canonical[30];const u8 *raw=descriptor;u32 i,j,k=0;if(calls++!=2||extra)FAIL();canonical[k++]=raw[0];for(i=4;i<32;i+=4)for(j=0;j<4;j++)canonical[k++]=raw[i+3-j];canonical[k++]=raw[32];if(k!=30||memcmp(canonical,current->packet,30))FAIL();return current->result;}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper;record=map_region32(0x30000,0x1000);if((u32)record!=0x30000)return 43;fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[44]=func_150156F4;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){current=&cases[row];calls=0;memcpy(record,current->recordIn,128);D_800BE9F0=current->mode;D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();if(calls!=current->calls||memcmp(record,current->recordOut,128)||(u32)D_800BE9F0!=current->modeOut)FAIL();}printf("cases=%u wrappers=2 initialized_bytes=30 descriptor_bytes=36\n",row);return 0;}
