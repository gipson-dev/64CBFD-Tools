#include "types.h"
#include "native_runtime.h"
#include "cases.h"
#include <stddef.h>
extern void call_target(void);
extern void collect_impl(const Vtx *,u32);
extern s32 scan_impl(u32 *);
extern void *map_region32(u32,u32);
static const TestCase *active;
static u32 allocations,collected,callHash;
static u8 initialWire[0x20000];
static int bytesEqual;
_Static_assert(sizeof(void *)==4 && sizeof(s32)==4,"O32 widths");
_Static_assert(sizeof(EnvironmentColorBytes)==3,"RGB stride");
_Static_assert(sizeof(Vtx)==16,"vertex stride");
_Static_assert(offsetof(VertexColorControl150127B0,flags)==0x21,"flags offset");
_Static_assert(sizeof(VertexColorSource150127B0)==0xa0,"source stride");
_Static_assert(offsetof(VertexColorSource150127B0,vertexCount)==0x16,"count offset");
_Static_assert(offsetof(VertexColorSource150127B0,vertices)==0x28,"vertices offset");
_Static_assert(sizeof(VertexColorRemap150127B0)==12,"descriptor stride");
_Static_assert(offsetof(VertexColorRemap150127B0,indices)==4 && offsetof(VertexColorRemap150127B0,count)==8,"descriptor fields");
static u32 word(u32 p){u8 *b=(u8 *)p;return (u32)b[0]<<24|(u32)b[1]<<16|(u32)b[2]<<8|b[3];}
static void be(u32 p,u32 v,u32 n){u32 i;for(i=0;i<n;i++)((u8 *)p)[i]=(u8)(v>>(8*(n-i-1)));}
/* The source uses native-endian SDK objects; fixture and digest transport are
 * guest-big-endian. Swap only the typed scalar/pointer fields at that boundary. */
static u32 hash_step(u32 h,u32 v){return(h^v)*16777619u;}
static void record(u32 target,u32 n,const u32 *a){u32 i;callHash=hash_step(callHash,target);callHash=hash_step(callHash,n);for(i=0;i<n;i++)callHash=hash_step(callHash,a[i]);}
static void effect(u32 t,u32 ordinal){
 u32 i,m=active->mutation;
 if(m==1 && t==0x10003c40u && ordinal==1)D_800B0DF0->flags=active->flags^3;
 if(m==2 && t==0x15012c84u && ordinal==1){D_800B0E10[1]=(const Vtx *)0x34100;D_800B0E40[1]=2;D_800B0DF0->flags=active->flags^2;}
 if(m==3 && t==0x15012c84u && ordinal==1){D_800DBEF0=1;D_800DBEF4=(VertexColorSource150127B0 *)0x320a0;}
 if(m==4 && t==0x10003c40u && ordinal==2)D_800B0E38[0]=active->groups<8?active->groups+1:8;
 if(m==5 && t==0x100226f0u)D_800B0E38[0]=active->groups?active->groups-1:0;
 if(m==6 && t==0x10003c40u && ordinal>=3){D_800B0E34=(u8 *)0x38008;for(i=0;i<8;i++)D_800B0E34[i]=1;}
 if(m==7 && t==0x10003c40u && ordinal>=4){D_800B0E30=(VertexColorRemap150127B0 **)0x38120;for(i=0;i<8;i++)D_800B0E30[i]=(VertexColorRemap150127B0 *)(0x3900c+i*0x100);}
 if(m==8 && t==0x10003c40u && ordinal>=4){D_800B0E10[0]=(const Vtx *)0x34100;D_800DBEF4=(VertexColorSource150127B0 *)0x320a0;}
}
s32 allocate_memory(s32 size,s32 pool,s32 alignment,s32 flags){u32 a[4]={(u32)size,(u32)pool,(u32)alignment,(u32)flags};record(0x10003c40,4,a);allocations++;effect(0x10003c40,allocations);return(s32)(0x50000+(allocations-1)*0x1000);}
void bzero(void *out,int n){u32 a[2]={(u32)out,(u32)n},i;record(0x100226f0,2,a);for(i=0;i<(u32)n;i++)((u8 *)out)[i]=0;effect(0x100226f0,1);}
void func_15012C84(const Vtx *p,u32 n){u32 a[2]={(u32)p,n};record(0x15012c84,2,a);collect_impl(p,n);effect(0x15012c84,++collected);}
s32 func_15012ED8(u32 *p){u32 a[1]={(u32)p};record(0x15012ed8,1,a);return scan_impl(p);}
static void convert(u32 p,u32 n){u32 v=word(p);if(n==2)v=(u32)((u8 *)p)[0]<<8|((u8 *)p)[1];if(n==4)*(u32 *)p=v;else *(u16 *)p=(u16)v;}
static void init(void){
 u32 i,j,k,p,n,cnt;static const u32 first[4]={2,0,1,3},counts[7]={2,0,1,3,0,2,1},indices[4]={2,0,1,2};
 for(i=0;i<sizeof(fills)/sizeof(fills[0]);i++)for(j=0;j<fills[i][1];j++)((u8 *)fills[i][0])[j]=(u8)(j*29+active->seed*13+90);
 for(i=0;i<sizeof(words)/sizeof(words[0]);i++)be(words[i][0],words[i][1],4);
 be(0x800dbef0,active->actors,4);((u8 *)0x30000)[33]=active->flags;*(u8 *)0x800b0e38=active->groups;be(0x800be528,0xa5f0,2);*(u8 *)0x800be564=0xa5;
 for(i=0;i<4;i++){be(0x800b0e10+4*i,(active->mask>>i&1)?0x34000+i*0x100:0,4);be(0x800b0e40+4*i,first[i],4);}
 for(i=0;i<7;i++){be(0x32000+160*i+22,counts[(i+active->pattern)%7],2);be(0x32000+160*i+40,0x34400+i*0x100,4);}
 for(i=0;i<8;i++){
  *(u8 *)(0x38000+i)=(i+active->pattern)%3;be(0x38100+4*i,0x39000+i*0x100,4);
  for(j=0;j<2;j++){p=0x39000+i*0x100+12*j;be(p,0xface0000+i*16+j,4);be(p+4,0x3b000+i*0x100+j*0x40,4);cnt=(u32[]){0,1,3,0xffffffff}[(i+j+active->pattern)%4];be(p+8,cnt,4);for(k=0;k<4;k++)be(0x3b000+i*0x100+j*0x40+2*k,indices[k],2);}
 }
 for(i=0;i<4;i++){be(0x3c000+8*i,(u32[]){0xe7000000,0xfb000000,0xfb000000,0xdf000000}[i],4);be(0x3c004+8*i,(u32[]){0,0x12345678,0x9abcdef0,0}[i],4);}
 /* Only fields that the semantic C accesses as native integers/pointers. */
 k=0;for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++)for(j=0;j<regions[i][1];j++)initialWire[k++]=*(u8 *)(regions[i][0]+j);
 for(i=0;i<sizeof(scalars)/sizeof(scalars[0]);i++)convert(scalars[i][0],scalars[i][1]);
}
static u32 digest(void){
 u32 i,j,h=2166136261u,p,n,v,patch=0,index=0,wanted;
 /* Return all accessed scalar fields to the guest wire format for comparison. */
 for(i=0;i<sizeof(scalars)/sizeof(scalars[0]);i++){p=scalars[i][0];n=scalars[i][1];v=n==4?*(u32 *)p:*(u16 *)p;be(p,v,n);}
 /* Allocation results comprise typed pointer arrays and offset halfwords.
 * The expected byte stream normalizes these independently below. */
 for(i=0;i<active->normalizedCount;i++){p=active->normalize[i][0];n=active->normalize[i][1];v=n==4?*(u32 *)p:*(u16 *)p;be(p,v,n);}
 bytesEqual=1;
 for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++)for(j=0;j<regions[i][1];j++){
  p=regions[i][0]+j;v=*(u8 *)p;wanted=initialWire[index++];
  if(patch<active->changedCount && active->changes[patch][0]==p)wanted=active->changes[patch++][1];
  if(v!=wanted)bytesEqual=0;
  h=hash_step(h,v);
 }
 if(patch!=active->changedCount)bytesEqual=0;
 return h;
}
__attribute__((used,externally_visible)) int main(void){
 u32 i,j;for(i=0;i<sizeof(maps)/sizeof(maps[0]);i++)if((u32)map_region32(maps[i][0],maps[i][1])!=maps[i][0])return 43;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  active=&cases[i];allocations=collected=0;callHash=2166136261u;init();call_target();
  if(callHash!=active->callsHash || digest()!=active->memoryHash || !bytesEqual){printf("case %u failed calls %u expected %u\n",i,callHash,active->callsHash);return 42;}
 }
 printf("%u SDK32 cases passed\n",(u32)(sizeof(cases)/sizeof(cases[0])));return 0;
}
