"""N193 separate SDK32 translation units, complete byte projection and controls."""
from dataclasses import astuple
import struct,subprocess
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q
from tools.tests import game_resource_slot_activity_1517de5c_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 cases=list(g.corpus());blob=bytearray()
 for c in cases:
  initial=g.fixture(c);after,calls,obs=g.reference(initial,c);h=2166136261
  for call in calls:
   for v in call[1]:h=g.U((h^v)*16777619)
  blob.extend(struct.pack('<12I',*(g.U(v) for v in (*astuple(c),g.digest(after),h,obs[0] if obs else 0,len(calls),0))))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 text=(q.O/'selected-source.c').read_text();a=text.index('typedef struct {\n    void *destination;');b=text.index('} ResourceDestination1A89B0;',a)+len('} ResourceDestination1A89B0;');view=text[a:b]
 header='''#include <ultra64.h>
#include "structs.h"
#include "resource_slots.h"
'''+view+'''
struct SlotStorage {u8 pre[4];ResourceDestination1A89B0 destinations[15];ResourceSlot slots[15];u8 post[4];};
struct CountStorage {u8 pre[4];s32 value;u8 post[4];};
struct ActorStorage {u8 pre[4];struct127 value[1];u8 post[4];};
struct ViewStorage {u8 pre[4];struct108 value;u8 post[4];};
struct PointerStorage {u8 pre[4];struct108 *value;u8 post[4];};
extern struct SlotStorage slot_storage;
extern struct CountStorage count_storage;
extern struct ActorStorage actor_storage;
extern struct PointerStorage pointer_storage;
#undef D_800DDA90
#define D_800DDA90 (slot_storage.slots)
#define D_800DDB80 ((u8 *)(slot_storage.slots+15))
#define D_800DD478 (slot_storage.destinations)
#define D_800DDD20 (count_storage.value)
#define D_800CC2D0 (actor_storage.value)
#define D_800DBFF0 (pointer_storage.value)
s32 func_1517BBAC(s32,s32,s32,s32,f32,s32,s32,s32);
void func_1517DE5C(void);
'''
 (q.O/'native-view.h').write_text(header)
 fixture=r'''#include "native-view.h"
struct Row {u32 gate,pattern,state,mode,seed,phase,float_case,digest,args_hash,observation,calls,retained;};
extern const struct Row fixture_rows[];
struct SlotStorage slot_storage;
struct CountStorage count_storage;
struct ActorStorage actor_storage;
struct PointerStorage pointer_storage;
static struct ViewStorage view_storage,other_storage;
static const struct Row *c;
static u32 ordinal,observed,argshash;
static const u32 angles[]={0,0x80000000u,0x3fc00000u,0xbf800000u,0x7f800000u,0xff800000u,0x7fc12345u,1};
static const f32 floats[]={0.0f,-0.0f,1.75f,-1.75f,32768.75f,-65537.5f,2147483520.0f,-2147483648.0f,1.e-40f,-1.e-40f,1234567.875f};
static u32 fb(f32 v){union{f32 f;u32 u;}x;x.f=v;return x.u;}
static f32 bf(u32 v){union{f32 f;u32 u;}x;x.u=v;return x.f;}
static u32 big(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void fill(void*p,u32 n){u32 j;u8*b=p;for(j=0;j<n+8;j++)b[j]=(u8)(((s32)j-4)*29+c->seed*11u+90u);}
static void setup(void){u32 i,v;u8*b;fill(&slot_storage,1800);fill(&count_storage,4);fill(&actor_storage,0x32c);fill(&pointer_storage,4);fill(&view_storage,0x9a0);fill(&other_storage,0x9a0);
 for(i=0;i<15;i++){static const u32 handles[]={0,0x12348001u,0x80000000u,0xffffffffu};
  slot_storage.destinations[i].destination=(void*)handles[(i+c->pattern)%4];
  b=(u8*)&slot_storage.slots[i];v=big(b);slot_storage.slots[i].address=v;v=big(b+4);slot_storage.slots[i].alignedSize=v;
  slot_storage.slots[i].pending=(void*)((i+c->seed)%3?(0x90000000u+4*i):0);slot_storage.slots[i].state=(u8)(c->state+i*17);}
 count_storage.value=(s32)c->gate;pointer_storage.value=&view_storage.value;
 actor_storage.value[0].x_position=floats[c->float_case%11];actor_storage.value[0].y_position=floats[(c->float_case+1)%11];actor_storage.value[0].z_position=floats[(c->float_case+2)%11];
 view_storage.value.unk2F8=other_storage.value.unk2F8=floats[(c->float_case+3)%11];view_storage.value.unk2FC=other_storage.value.unk2FC=floats[(c->float_case+4)%11];view_storage.value.unk300=other_storage.value.unk300=floats[(c->float_case+5)%11];
 view_storage.value.unk380=other_storage.value.unk380=bf(angles[c->float_case%8]);ordinal=0;observed=0;argshash=2166136261u;}
static u32 hash_byte(u32 h,u8 b){return (h^b)*16777619u;}
static u8 numeric(u32 v,u32 byte){return (u8)(v>>(24-8*byte));}
static u32 digest(void){u32 h=2166136261u,r,j,n,off,byte,word=0;const u8*p;
 for(r=0;r<6;r++){n=(r==0?1800:r==1||r==3?4:r==2?0x32c:0x9a0);
  p=r==0?(const u8*)&slot_storage:r==1?(const u8*)&count_storage:r==2?(const u8*)&actor_storage:r==3?(const u8*)&pointer_storage:r==4?(const u8*)&view_storage:(const u8*)&other_storage;
  for(j=0;j<n+8;j++){byte=p[j];if(j>=4&&j<n+4){off=j-4;
   if(r==0&&off<1560&&off%104<4){word=(u32)slot_storage.destinations[off/104].destination;byte=numeric(word,off%104);}
   else if(r==0&&off>=1560&&(off-1560)%16<12){u32 slot=(off-1560)/16,k=(off-1560)%16;word=k<4?slot_storage.slots[slot].address:k<8?slot_storage.slots[slot].alignedSize:(u32)slot_storage.slots[slot].pending;byte=numeric(word,k%4);}
   else if(r==1){byte=numeric((u32)count_storage.value,off);}
   else if(r==2&&off>=20&&off<32){word=fb(off<24?actor_storage.value[0].x_position:off<28?actor_storage.value[0].y_position:actor_storage.value[0].z_position);byte=numeric(word,off%4);}
   else if(r==3){word=pointer_storage.value==&view_storage.value?0x60000u:0x62000u;byte=numeric(word,off);}
   else if((r==4||r==5)&&((off>=0x2f8&&off<0x304)||(off>=0x380&&off<0x384))){const struct108*v=r==4?&view_storage.value:&other_storage.value;word=fb(off<0x2fc?v->unk2F8:off<0x300?v->unk2FC:off<0x304?v->unk300:v->unk380);byte=numeric(word,off%4);}
  }h=hash_byte(h,(u8)byte);}}
 return h;}
s32 func_1517BBAC(s32 x,s32 y,s32 z,s32 radius,f32 angle,s32 vx,s32 vy,s32 vz){u32 i,a[8],t;static const u8 states[]={0,0,1,128,255};
 a[0]=(u32)x;a[1]=(u32)y;a[2]=(u32)z;a[3]=(u32)radius;a[4]=fb(angle);a[5]=(u32)vx;a[6]=(u32)vy;a[7]=(u32)vz;
 for(i=0;i<8;i++)argshash=(argshash^a[i])*16777619u;ordinal++;observed=digest();
 if(c->mode&1)for(i=0;i<15;i++){t=(i+c->pattern)%5;slot_storage.slots[i].state=(u8)(t==1?c->state:states[t]);}
 if(c->mode&2)for(i=0;i<15;i++){slot_storage.destinations[i].destination=(void*)((i+c->seed)%3?0xa0000001u+8*i:0);slot_storage.slots[i].pending=(void*)(0xb0000003u+4*i);}
 if(c->mode&4){count_storage.value=0;pointer_storage.value=&other_storage.value;actor_storage.value[0].x_position=12345.f;actor_storage.value[0].y_position=12346.f;actor_storage.value[0].z_position=12347.f;view_storage.value.unk380=bf(0xffc54321u);}
 if(c->mode&8)for(i=0;i<15;i++){slot_storage.slots[i].retained0D[0]^=0xa5;slot_storage.destinations[i].retained[0]^=0x5a;}
 return (s32)0x87654321u;}
int run_fixture(void){u32 row;
 if(sizeof(void*)!=4||sizeof(ResourceSlot)!=16||sizeof(ResourceDestination1A89B0)!=104||sizeof(struct127)!=0x32c||sizeof(struct108)!=0x9a0||sizeof(slot_storage)!=1808||sizeof(count_storage)!=12||sizeof(pointer_storage)!=12||sizeof(actor_storage)!=0x334||sizeof(view_storage)!=0x9a8||
 __builtin_offsetof(struct SlotStorage,slots)!=1564||__builtin_offsetof(ResourceSlot,pending)!=8||__builtin_offsetof(ResourceSlot,state)!=12||__builtin_offsetof(struct127,x_position)!=20||__builtin_offsetof(struct127,y_position)!=24||__builtin_offsetof(struct127,z_position)!=28||__builtin_offsetof(struct108,unk2F8)!=0x2f8||__builtin_offsetof(struct108,unk2FC)!=0x2fc||__builtin_offsetof(struct108,unk300)!=0x300||__builtin_offsetof(struct108,unk380)!=0x380)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();func_1517DE5C();if(ordinal!=c->calls||observed!=c->observation||argshash!=c->args_hash||digest()!=c->digest)return 20;}return 0;}
__attribute__((naked,noreturn)) void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@CASES@@',str(len(cases)))
 harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
 controls={
 'byte-gate':body.replace('D_800DDD20 != 0','(u8)D_800DDD20 != 0'),
 'missing-clear':body.replace('record->state = 0;','record->state = record->state;'),
 'missing-pending-clear':body.replace('D_800DDA90[index].pending = NULL;',''),
 'missing-destination-clear':body.replace('D_800DD478[index].destination = NULL;',''),
 'inverted-activity':body.replace('state == 0','state != 0'),
 'omitted-final-slot':body.replace('index < 15','index < 14'),
 'gate-recheck':body.replace('for (index = 0;', 'if (D_800DDD20 == 0) return;\n        for (index = 0;'),
 'narrow-coordinate':body.replace('(s32)D_800CC2D0[0].x_position','(s16)D_800CC2D0[0].x_position'),
 'wrong-camera-field':body.replace('D_800DBFF0->unk2FC','D_800DBFF0->unk2F8'),
 'wrong-radius':body.replace('z_position, 1500','z_position, 1499')}
 assert all(v!=body for v in controls.values());results=[]
 for opt,label,source_body in [(o,'selected',body) for o in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+source_body);binary=source.with_suffix('');q.run(native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)],log=binary.name+'-compile.log')
  p=subprocess.run([str(binary)],capture_output=True,timeout=30);assert p.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,p.returncode,p.stderr)
  results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,SDK32_canonical_actor_camera_slot_fields_and_extents_asserted=True,real_parent_destinations_and_slots_adjacent=True,separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,all_public_and_retained_bytes_and_guards_projected=True,eight_physical_argument_words_and_pre_call_clears_observed=True,float_cast_domain='finite s32 representable truncations',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
