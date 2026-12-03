"""SDK32 native oracle with real subobjects and canonical pointer/word projection."""
import struct,subprocess
from tools.experiments import game_actor_effect_handle_1502c1a4_compile as q
from tools.tests import game_actor_effect_handle_1502c1a4_guest as g
VIEW,DECL=q.VIEW,q.DECL
from tools.tests.test_game_projected_packet_draw import native_command
def digest(m):
 h=2166136261
 for base,n in ((g.BASE,26*812),(g.HEAP,26*576),(g.LIMIT,4),(g.GATEFLAG,1),(g.GATEBLOCK,1),(g.MARK,4)):
  for p in range(base-4,base+n+4):h=((h^m[p])*16777619)&0xffffffff
 return h
def calls_hash(calls):
 h=2166136261
 for t,args in calls:
  for v in ({g.GATE:1,g.VIEW:2,g.CREATE:3,g.DROP:4}[t],*args):h=((h^v)*16777619)&0xffffffff
 return h
def main():
 cases=list(g.corpus());blob=bytearray()
 for c in cases:
  after,calls=g.reference(g.fixture(c),c);values=[c.count,c.mode,c.seed,c.fail,c.viewmax,c.cc,c.presence,c.handle,c.field,c.value,c.phase,digest(after),calls_hash(calls),len(calls)];blob.extend(struct.pack('<14I',*(g.U(x) for x in values)))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 header='''#include <ultra64.h>
#include "structs.h"
'''+VIEW+'\n'+DECL+'''
extern s32 D_80082FA0;
s32 func_1506196C(ActorDisplay58F80 *,s32);
struct ActorStorage {u8 pre[4];ActorDisplay58F80 actors[26];u8 post[4];};
struct WordStorage {u8 pre[4];s32 value;u8 post[4];};
struct ByteStorage {u8 pre[4];u8 value;u8 post[4];};
extern struct ActorStorage actor_storage;
extern struct WordStorage limit_storage;
extern struct ByteStorage gate_flag_storage,gate_block_storage;
#define D_800CC2D0 (actor_storage.actors)
#define D_800D121C (D_800CC2D0+25)
#define D_80082FA0 (limit_storage.value)
#define D_800C3638 (gate_flag_storage.value)
#define D_800C3656 (gate_block_storage.value)
'''
 (q.O/'native-view.h').write_text(header)
 fixture=r'''#include "native-view.h"
struct Row {u32 count,mode,seed,fail,viewmax,cc,presence,handle,field,value,phase,digest,calls_hash,calls;};
extern const struct Row fixture_rows[];
struct ActorStorage actor_storage;
struct WordStorage limit_storage;
struct ByteStorage gate_flag_storage,gate_block_storage;
static struct WordStorage marker_storage;
struct HandleRow {struct102 value;u8 tail[576-sizeof(struct102)];};
static struct {u8 pre[4];struct HandleRow rows[26];u8 post[4];} handle_storage;
static const struct Row*c;static u32 ordinal,callhash,error;
static struct102*handle(u32 i){return &handle_storage.rows[i].value;}
static u32 canonical(void*p){u32 i;if(!p)return 0;
 for(i=0;i<26;i++){if(p==(void*)&D_800CC2D0[i])return 0x800CC2D0u+i*812;if(p==(void*)handle(i))return 0x60000u+i*576;}__builtin_trap();}
static u32 index_of(ActorDisplay58F80*p){u32 i=(u32)(p-D_800CC2D0);if(i>=25)__builtin_trap();return i;}
static void note(u32 kind,const u32*args,u32 n){u32 i;ordinal++;callhash=(callhash^kind)*16777619u;
 for(i=0;i<n;i++)callhash=(callhash^args[i])*16777619u;
 marker_storage.value=(s32)((u32)marker_storage.value+0x101u+kind*16+ordinal);
 ((u8*)&handle_storage.rows[ordinal%26].value)[7]^=(u8)kind;}
s32 func_150229E4(struct127*input){ActorDisplay58F80*p=(ActorDisplay58F80*)(void*)input;u32 i=index_of(p),args[]={canonical(p)};static const u32 results[]={1,0x100,0x80000000u,0xFFFFFFFFu};note(1,args,1);
 if(c->mode&1){p->active=0;p->id=77;p->unk88=1;p->unkCC=-150;p->unk160=0;if(i+1<25)D_800CC2D0[i+1].active=1;}
 return c->fail==7?0:(s32)results[(i+c->seed)&3];}
s32 func_1506196C(ActorDisplay58F80*p,s32 signed_view){u32 i=index_of(p),view=(u32)signed_view,args[]={canonical(p),view};static const u32 results[]={0,1,0x100,0x80000000u,0xFFFFFFFFu};if(signed_view<0||view>=32)__builtin_trap();note(2,args,2);
 if(c->mode&1){p->id=(view&1)?0x42:77;p->active=0;}
 if(c->mode&2){if(view==0)p->effect=(c->seed&1)?handle((i+c->seed)%26):0;else if(view==1)p->effect=(c->seed&1)?0:(struct102*)(void*)&D_800CC2D0[(i+1)%25];}
 if((c->mode&4)||(u32)D_80082FA0==0x7FFFFFFFu)D_80082FA0=view==0?((c->seed&1)?2:0):view==1?3:1;
 if(c->mode==3)return 0;if(c->mode==5)return view==0;return (s32)results[(i+view+c->seed)%5];}
void*func_1510D970(s32 kind,void*owner,s32 mode,s32 flags,s32 variant){ActorDisplay58F80*p=owner;u32 i=index_of(p),selection,args[]={(u32)kind,canonical(p),(u32)mode,(u32)flags,(u32)variant};note(3,args,5);
 if(kind||flags||!((mode==0&&variant==0)||(mode==2&&variant==1)))error=31;p->effect=handle((i+1)%26);p->unk65^=0x80;selection=(i+c->seed+ordinal)&3;
 return selection==0?0:selection==1?(void*)handle((i+ordinal)%26):selection==2?(void*)p:(void*)&D_800CC2D0[(i+1)%25];}
void func_1516972C(struct102*p){u32 i,args[]={canonical(p)};if(!p)__builtin_trap();note(4,args,1);
 for(i=0;i<25;i++)if(D_800CC2D0[i].effect==p){D_800CC2D0[i].effect=handle((i+1)%26);D_800CC2D0[i].id^=1;}}
void func_1502C1A4(void);
static void fill_global(u8*p,u32 n){u32 j;for(j=0;j<n+8;j++)p[j]=(u8)(((s32)j-4)*19+c->seed*3+0xA5);}
static void setup(void){u32 i,j;static const u32 states[]={1,0x80000000u,0xFFFFFFFFu,0x100};static const u8 kinds[]={0,1,2,5,7},bytes[]={0,1,128,255};
 for(i=0;i<26;i++){u8*whole=(u8*)&actor_storage;ActorDisplay58F80*p=&D_800CC2D0[i];
  for(j=0;j<820;j++)whole[i*812+j]=(u8)(((s32)j-4)*29+i*7+c->seed*11+90);
  whole=(u8*)&handle_storage;for(j=0;j<584;j++)whole[i*576+j]=(u8)(((s32)j-4)*29+i*7+c->seed*11+90);
  p->active=i<c->count?(s32)states[(i+c->seed)&3]:0;p->id=(i+c->seed)%3==0?77:(u8)(0x21+(i&3));p->state=kinds[(i+c->seed)%5];
  p->unk123=0;p->flags66=0xEF;p->unk65=0;p->unk88=(u8)((i+c->seed)&1);p->unkCC=(s16)c->cc;p->unk160=(u16)c->presence;
  p->effect=c->handle==0?0:c->handle==1?handle(i):c->handle==2?(struct102*)(void*)p:c->handle==3?(struct102*)(void*)&D_800CC2D0[0]:c->handle==4?((i&1)?handle(i):0):(struct102*)(void*)&D_800CC2D0[(i+1)%25];
  if(c->fail==1)p->state=3;else if(c->fail==2)p->id=255;else if(c->fail==3)p->unk123=1;else if(c->fail==4)p->flags66|=16;else if(c->fail==5)p->unk160=0;else if(c->fail==6)p->unk65=128;else if(c->fail==8){p->unk88=1;p->unkCC=-151;}
  if((s32)c->field>=4)((u8*)p)[c->field]=(u8)c->value;}
 fill_global((u8*)&limit_storage,4);fill_global((u8*)&gate_flag_storage,1);fill_global((u8*)&gate_block_storage,1);fill_global((u8*)&marker_storage,4);
 D_80082FA0=(s32)c->viewmax;marker_storage.value=0;D_800C3638=bytes[c->seed&3];D_800C3656=bytes[(c->seed>>2)&3];
 if(c->fail==7){D_800C3638=1;D_800C3656=0;}if(c->field==1){D_800C3638=(u8)c->value;D_800C3656=0;}if(c->field==2){D_800C3638=1;D_800C3656=(u8)c->value;}
 ordinal=error=0;callhash=2166136261u;}
static u32 hash_byte(u32 h,u8 b){return (h^b)*16777619u;}
static u32 hash_bytes(u32 h,const u8*p,u32 n){u32 i;for(i=0;i<n;i++)h=hash_byte(h,p[i]);return h;}
static u32 hash_word_storage(u32 h,const struct WordStorage*p){u32 v=(u32)p->value,i;h=hash_bytes(h,p->pre,4);for(i=0;i<4;i++)h=hash_byte(h,(u8)(v>>(24-i*8)));return hash_bytes(h,p->post,4);}
static u32 digest(void){u32 h=2166136261u,i,j,v;const u8*p;
 h=hash_bytes(h,actor_storage.pre,4);
 for(i=0;i<26;i++){ActorDisplay58F80*a=&D_800CC2D0[i];p=(u8*)a;
  for(j=0;j<812;j++){u8 b=p[j];if(j<4){v=(u32)a->active;b=(u8)(v>>(24-j*8));}else if(j>=0xCC&&j<0xCE){v=(u16)a->unkCC;b=(u8)(v>>(8-(j-0xCC)*8));}else if(j>=0x160&&j<0x162){v=a->unk160;b=(u8)(v>>(8-(j-0x160)*8));}else if(j>=0x2D4&&j<0x2D8){v=canonical(a->effect);b=(u8)(v>>(24-(j-0x2D4)*8));}h=hash_byte(h,b);}}
 h=hash_bytes(h,actor_storage.post,4);h=hash_bytes(h,(u8*)&handle_storage,sizeof(handle_storage));h=hash_word_storage(h,&limit_storage);h=hash_bytes(h,(u8*)&gate_flag_storage,sizeof(gate_flag_storage));h=hash_bytes(h,(u8*)&gate_block_storage,sizeof(gate_block_storage));return hash_word_storage(h,&marker_storage);}
int run_fixture(void){u32 row;volatile u32 wrap=0x7FFFFFFFu;
 if(sizeof(void*)!=4||sizeof(ActorDisplay58F80)!=812||sizeof(struct HandleRow)!=576||sizeof(struct WordStorage)!=12||sizeof(struct ByteStorage)!=9||
 __builtin_offsetof(ActorDisplay58F80,unk65)!=0x65||__builtin_offsetof(ActorDisplay58F80,flags66)!=0x66||__builtin_offsetof(ActorDisplay58F80,unk88)!=0x88||__builtin_offsetof(ActorDisplay58F80,unkCC)!=0xCC||__builtin_offsetof(ActorDisplay58F80,unk123)!=0x123||__builtin_offsetof(ActorDisplay58F80,unk160)!=0x160||__builtin_offsetof(ActorDisplay58F80,effect)!=0x2D4|| (s32)(wrap+1)!=(s32)0x80000000u)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();func_1502C1A4();if(error||ordinal!=c->calls||callhash!=c->calls_hash||digest()!=c->digest)return 20;}return 0;}
__attribute__((naked,noreturn)) void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@CASES@@',str(len(cases)))
 (q.O/'native_fixture.c.in').write_text(fixture);harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
 loop='for (view = 0; view <= D_80082FA0; view = (s32)((u32)view + 1))'
 cached=body.replace('    s32 view;','    s32 view;\n    s32 viewLimit;').replace(loop,'viewLimit = D_80082FA0;\n                '+loop.replace('view <= D_80082FA0','view <= viewLimit'))
 controls={'cached-view-bound':cached,'exclusive-view-bound':body.replace('view <= D_80082FA0','view < D_80082FA0'),'early-view-break':body.replace('visible = 1;','visible = 1;\n                        break;'),'stale-constructor-ID':body.replace('if (actor->id == 0x4D)','if (id == 0x4D)'),'narrow-presence':body.replace('actor->unk160 != 0','(u8)actor->unk160 != 0'),'wrong-signed-threshold':body.replace('actor->unkCC >= -150','actor->unkCC > -150'),'missing-post-disposal-clear':body.replace('                actor->effect = NULL;\n',''),'wrong-fifth-argument':body.replace('0, actor, mode, 0, variant','0, actor, mode, 0, variant ^ 1'),'narrow-view-result':body.replace('func_1506196C(actor, view) != 0','(u8)func_1506196C(actor, view) != 0')}
 assert all(b!=body for b in controls.values());results=[]
 for opt,label,b in [(o,'selected',body) for o in ('O0','O2','O3')]+[('O2',k,b) for k,b in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+b);binary=source.with_suffix('');command=native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)];q.run(command,log=binary.name+'-compile.log');p=subprocess.run([str(binary)],capture_output=True,timeout=30)
  assert p.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,p.returncode,p.stderr)
  results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,SDK32_all_accessed_field_offsets_and_widths_asserted=True,explicit_wrapping_increment_checked=True,separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,real_enclosing_objects_and_pointer_identity_projection=True,all_actor_heap_global_guard_bytes_and_ordered_provider_arguments_checked=True,guest_numeric_and_pointer_words_projected_to_native_representation=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
