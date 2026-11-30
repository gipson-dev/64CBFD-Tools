#include "types.h"
#include "native_runtime.h"
#include "cases.h"
extern void *map_region32(u32,u32);
extern s32 call_target(PlanarOscillatorActor150AE2A0 *);
extern u8 call_registered(PlanarOscillatorActor150AE2A0 *,u8);
OscillatorCallback150AE2A0 D_800898B0[25];
static const u32 globals[5]={0x800be9a4,0x8009f750,0x8009f754,0x8009f758,0x8009f75c};
static const TestCase *current;
static u8 *actor;
static u32 calls;
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(PlanarOscillatorActor150AE2A0)==0x180,"actor view extent");
_Static_assert(__builtin_offsetof(PlanarOscillatorActor150AE2A0,oscillator)==0x170,"state base");
_Static_assert(__builtin_offsetof(PlanarOscillatorActor150AE2A0,x)==0x20,"X offset");
_Static_assert(__builtin_offsetof(PlanarOscillatorActor150AE2A0,z)==0x28,"Z offset");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutate(u32 stage){u32 i;if(!(current->mutation&(1u<<(stage-1))))return;*(f32 *)(actor+0x178)=(f32)stage+0.25f;*(f32 *)(actor+0x17c)=-(f32)stage-0.5f;*(f32 *)(actor+0x20)=10.0f+(f32)stage;D_800BE9A4=(f32)stage*0.5f;for(i=0;i<4;i++)*(f32 *)globals[i+1]=i==0?(f32)stage*0.125f:i==1?-(f32)stage*0.25f:i==2?(f32)stage+2.0f:-(f32)stage-3.0f;}
static f32 provider(u32 kind,f32 value){u32 index=calls;if(index>=4||kind!=(index<2?1u:2u)||to_bits(value)!=current->args[index]){printf("argument index=%u got=%x expected=%x actor=%x mutation=%u\n",index,to_bits(value),current->args[index],current->record,current->mutation);FAIL();}calls++;mutate(calls);return from_bits(current->results[index]);}
f32 func_15144B68(f32 value){return provider(1,value);}
f32 sinf(f32 value){return provider(2,value);}
static void initialize(void){u32 i;actor=(u8 *)current->record;calls=0;memcpy(actor,current->actorIn,384);for(i=0;i<5;i++)*(f32 *)globals[i]=from_bits(current->globalsIn[i]);}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper,i;if((u32)map_region32(0x30000,0x1000)!=0x30000||(u32)map_region32(0x8009f000,0x2000)!=0x8009f000||(u32)map_region32(0x800be000,0x3000)!=0x800be000)return 43;fesetround(FE_TONEAREST);D_800898B0[11]=func_150AE2A0;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++){current=&cases[row];for(wrapper=0;wrapper<2;wrapper++){initialize();if(actor[0x71]!=11)FAIL();if(wrapper){if(call_registered((PlanarOscillatorActor150AE2A0 *)actor,current->flag)!=current->flag)FAIL();}else if(call_target((PlanarOscillatorActor150AE2A0 *)actor)!=1)FAIL();if(calls!=4||memcmp(actor,current->actorOut,384))FAIL();for(i=0;i<5;i++)if(to_bits(*(f32 *)globals[i])!=current->globalsOut[i])FAIL();}initialize();actor[0x71]=0;if(call_registered((PlanarOscillatorActor150AE2A0 *)actor,current->flag)!=current->flag||calls)FAIL();actor[0x71]=11;if(memcmp(actor,current->actorIn,384))FAIL();for(i=0;i<5;i++)if(to_bits(*(f32 *)globals[i])!=current->globalsIn[i])FAIL();}printf("cases=%u wrappers=2 bypass=1 fields=4 aliases=live\n",row);return 0;}
