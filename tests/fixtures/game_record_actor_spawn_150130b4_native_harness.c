#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4;
f32 D_800DCD90;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[64];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record,*output,*follow;
static u32 calls;
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(sizeof(ActorSource150130B4)==92&&sizeof(ActorDescriptor150130B4)==88,"packet sizes");
_Static_assert(sizeof(ActorLowerWorkspace150130B4)==136,"lower workspace size");
_Static_assert(__builtin_offsetof(ActorDescriptor150130B4,leaf)==72,"leaf offset");
_Static_assert(sizeof(FollowPayload150130B4)==24&&sizeof(ActorIDs150130B4)==6,"extra sizes");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
f32 fabsf(f32 v){return from_bits(to_bits(v)&0x7fffffff);}
static void observe(u32 t,u32 n,const u32 *a){u32 i;if(calls>=current->calls||current->types[calls]!=t)FAIL();for(i=0;i<n;i++)if(current->mask[calls][i]&&a[i]!=current->args[calls][i])FAIL();calls++;}
static void mutate(u32 stage){u32 i;s16 v[5]={-32768,32767,-1,123,-234};if(!(current->mutation&stage))return;for(i=0;i<5;i++)*(s16 *)(record+2*i)=v[i];*(u32 *)(record+24)=0x01fedcba;*(u32 *)(record+28)=19;*(u32 *)(record+32)=0xff001020;}
void func_150A8050(f32 matrix[4][4],f32 x,f32 y,f32 z){u32 a[4]={(u32)matrix,to_bits(x),to_bits(y),to_bits(z)},i;observe(1,4,a);for(i=0;i<16;i++)((f32 *)matrix)[i]=(f32)(i+1);mutate(1);}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32 *a0,f32 *a1,f32 *a2){u32 a[7]={(u32)matrix,to_bits(x),to_bits(y),to_bits(z),(u32)a0,(u32)a1,(u32)a2},i;observe(2,7,a);for(i=0;i<16;i++)if(((f32 *)matrix)[i]!=(f32)(i+1))FAIL();if(a1!=a0+1||a2!=a0+2)FAIL();*a0=100.0f;*a1=-50.0f;*a2=25.0f;mutate(2);}
void func_1510F800(s32 context){u32 a[1]={context};observe(3,1,a);mutate(4);}
u8 *func_1510FD20(s32 x,s32 z){u32 a[2]={x,z};observe(4,2,a);mutate(8);return follow;}
u8 *func_151149AC(u8 id){u32 a[1]={id};observe(5,1,a);mutate(16);return current->found?follow:0;}
static u32 initialized(u32 i){return i<36||(i>=72&&i<76)||(i>=84&&i<=88);}
static u8 canonical_byte(const u8 *p,u32 off,u32 size){return p[(off&~(size-1))+(size-1)-(off&(size-1))];}
u8 *func_151407D0(void *source,s32 size,u8 *descriptor,u8 kind,u8 mode,u8 first,u8 variant,s8 selector,u8 channel,s32 context){u32 a[10]={(u32)source,size,(u32)descriptor,kind,mode,first,variant,selector,channel,context},i;const u8 *p=source;observe(6,10,a);for(i=0;i<76;i++){u8 b;if(i==6||i==7)continue;b=(i>=2&&i<6)?canonical_byte(descriptor,i,2):(i>=8&&i<16)||(i>=20&&i<68)||i>=72?canonical_byte(descriptor,i,4):descriptor[i];if(b!=current->descriptor[i])FAIL();}for(i=0;i<92;i++)if(initialized(i)){u8 b=i<36||(i>=72&&i<76)?canonical_byte(p,i,4):p[i];if(b!=current->source[i])FAIL();}mutate(32);descriptor[1]=3;*(u32 *)(descriptor+64)|=0x40400000;if(!current->outcome)return 0;/* Only defined source bytes are read natively; the guest checks the full retail overread. */for(i=0;i<92;i++)if(initialized(i))output[0x110+i]=p[i];*(u32 *)(output+0x154)=0;output[0x169]=255;(*(u32 *)0x800dc9f0)++;return output;}
void *traced_memcpy(void *dst,const void *src,size_t n){u32 a[3]={(u32)dst,(u32)src,n},i;const u8 *p=src;observe(7,3,a);if(dst!=output+0x170||(n!=16&&n!=24))FAIL();for(i=0;i<n;i++)if(canonical_byte(p,i,4)!=current->extra[i])FAIL();return memcpy(dst,src,n);}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper,i;record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);follow=map_region32(0x60000,0x1000);if((u32)record!=0x30000||(u32)output!=0x50000||(u32)follow!=0x60000||(u32)map_region32(0x80082000,0x1000)!=0x80082000||(u32)map_region32(0x80096000,0x2000)!=0x80096000||(u32)map_region32(0x800dc000,0x1000)!=0x800dc000)return 43;fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[17]=func_150130B4;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){current=&cases[row];calls=0;memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,608);memcpy(follow,current->followIn,224);memcpy((void *)0x80096580,current->tableIn,1280);memcpy((void *)0x80082e98,current->idsIn,8);*(u32 *)0x800dc9f0=0x12345678;D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(follow,current->followIn,224)||memcmp((void *)0x80096580,current->tableIn,1280)||memcmp((void *)0x80082e98,current->idsIn,8)||*(u32 *)0x800dc9f0!=current->countOut)FAIL();for(i=0;i<608;i++){u8 expected=current->outputOut[i];if(current->outcome&&current->factoryCalled&&i>=0x110&&i<0x110+current->size&&!initialized(i-0x110)&&i!=0x154&&i!=0x155&&i!=0x156&&i!=0x157&&i!=0x169&&!(current->extraSize&&i>=0x170&&i<0x170+current->extraSize))continue;if(output[i]!=expected)FAIL();}}printf("cases=%u wrappers=2 source_initialized_bytes=45 descriptor_initialized_bytes=74\n",row);return 0;}
