#include "types.h"
#include "native_runtime.h"
#include "cases.h"
extern void *map_region32(u32,u32);
extern Vtx *call_target(u8 *,s16);
extern Vtx *call_registered(u8 *,s32);
QuadCallback150AE36C D_80089E1C[39];
static const TestCase *current;
static u32 calls,copies;
static Vtx **escapedCursor;
static f32 *matrixPointer;
static u8 *const actor=(u8 *)0x30000;
static const u32 bases[5]={0x30000,0x60000,0x70000,0x50000,0x51000};
static const u32 sizes[5]={512,320,320,128,128};
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",(unsigned)line,(unsigned)(current-cases),(unsigned)calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4&&sizeof(Vtx)==16,"SDK32 ABI");
_Static_assert(sizeof(QuadTransform150AE36C)==0x44&&__builtin_offsetof(QuadTransform150AE36C,translation)==0x38,"context ABI");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static const u32 *event(u32 target,u32 count){if(calls>=current->calls||current->targets[calls]!=target||current->argc[calls]!=count)FAIL();return current->argv[calls++];}
static void same(u32 actual,u32 expected){if(actual!=expected)FAIL();}
static void mutate(u32 stage){s16 v=(s16)current->view;if(stage==1){if(current->mutation&1){*(u8 **)(actor+0x100+v*4)=(u8 *)0x70000;*(void **)(actor+0x160)=(void *)0x51000;*(f32 *)(actor+0x2c)=-4.75f;}if(current->redirect)*escapedCursor=(Vtx *)0x70040;}if(stage==2&&(current->mutation&2)){*(f32 *)(actor+0x34)=-7.5f;*(f32 *)(actor+0x38)=2.25f;*(f32 *)(actor+0x3c)=-3.0f;*(f32 *)(actor+0x2c)=4.0f;*(f32 *)(actor+0x30)=-5.0f;D_800DD1D8[v]=-.5f;D_800DD1E8[v]=1.25f;}if(stage==3&&(current->mutation&4)){*(f32 *)(actor+0x2c)=3.25f;*(f32 *)(actor+0x30)=-2.5f;D_800DD1D8[v]=.75f;D_800DD1E8[v]=-1.5f;}}
void func_151D5D60(void *cache,s16 view,s32 bytes,Vtx **cursor,u8 *fresh){const u32 *a=event(0x151d5d60,5);same((u32)cache,a[0]);same((u32)(s32)view,a[1]);same((u32)bytes,a[2]);if(!cursor||!fresh||((u32)cursor&3))FAIL();escapedCursor=cursor;*cursor=current->success?(Vtx *)0x60040:NULL;*fresh=current->fresh;}
/* Fixture memcpy implements the same forward byte order as retail. */
void *memcpy(void *destination,const void *source,u32 bytes){u8 *d=destination;const u8 *s=source;u32 i;if(current&&calls<current->calls&&current->targets[calls]==0x10022ec0){const u32 *a=event(0x10022ec0,3);same((u32)d,a[0]);same((u32)s,a[1]);same(bytes,a[2]);for(i=0;i<bytes;i++)d[i]=s[i];copies++;if(copies==1)mutate(1);}else{for(i=0;i<bytes;i++)d[i]=s[i];}return destination;}
void func_15142914(f32 *m,f32 a,f32 b,f32 c,f32 d,f32 e,f32 f,f32 h,f32 j){const u32 *v=event(0x15142914,9);f32 args[8]={a,b,c,d,e,f,h,j};u32 i;if(!m||((u32)m&3))FAIL();matrixPointer=m;for(i=0;i<8;i++)same(to_bits(args[i]),v[i+1]);for(i=0;i<16;i++)m[i]=from_bits(current->matrix[i]);mutate(2);}
void func_150A7960(f32 *m,f32 x,f32 y,f32 z,f32 *ox,f32 *oy,f32 *oz){const u32 *v=event(0x150a7960,7);if(m!=matrixPointer||!ox||!oy||!oz||ox==oy||oy==oz||ox==oz)FAIL();same(to_bits(x),v[1]);same(to_bits(y),v[2]);same(to_bits(z),v[3]);*ox=from_bits(current->outputs[0]);*oy=from_bits(current->outputs[1]);*oz=from_bits(current->outputs[2]);mutate(3);}
static void copy_raw(void *destination,const void *source,u32 bytes){u32 i;u8 *d=destination;const u8 *s=source;for(i=0;i<bytes;i++)d[i]=s[i];}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper,i;const u8 *inputs[5],*outputs[5];current=NULL;for(i=0;i<5;i++)if((u32)map_region32(bases[i],4096)!=bases[i])return 43;if((u32)map_region32(0x800dd000,0x2000)!=0x800dd000)return 43;fesetround(FE_TONEAREST);D_80089E1C[21]=func_150AE36C;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++){current=&cases[row];inputs[0]=current->actorIn;inputs[1]=current->bufferIn;inputs[2]=current->altIn;inputs[3]=current->contextIn;inputs[4]=current->altContextIn;outputs[0]=current->actorOut;outputs[1]=current->bufferOut;outputs[2]=current->altOut;outputs[3]=current->contextOut;outputs[4]=current->altContextOut;for(wrapper=0;wrapper<2;wrapper++){calls=copies=0;escapedCursor=NULL;matrixPointer=NULL;for(i=0;i<5;i++)copy_raw((void *)bases[i],inputs[i],sizes[i]);for(i=0;i<8;i++)*(f32 *)(0x800dd1d8+i*4)=from_bits(current->axesIn[i]);if((u32)(wrapper?call_registered(actor,current->view):call_target(actor,(s16)current->view))!=current->result)FAIL();if(calls!=current->calls)FAIL();for(i=0;i<5;i++)if(memcmp((void *)bases[i],outputs[i],sizes[i]))FAIL();for(i=0;i<8;i++)same(to_bits(*(f32 *)(0x800dd1d8+i*4)),current->axesOut[i]);}}printf("cases=%u wrappers=2 public_banks=5 helpers=typed\n",(unsigned)row);return 0;}
