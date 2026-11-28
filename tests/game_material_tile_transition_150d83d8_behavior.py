"""Independent transition model, actual SDK/native32 C, and complete guest body."""
from pathlib import Path
from tools.experiments import game_material_tile_transition_150d83d8_packet as target_packet
from dataclasses import dataclass,replace
import itertools,json,math,random,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
FN='func_150D83D8';ENTRY=0x150d83d8;ACTOR=0x40000;POSE=0x50000;HOLDER=0x60000;COMMANDS=0x70000
TABLE=0x80090298;TICKS=0x800be9e4;COEF=0x800a0b14
u32=lambda n:n&0xffffffff
signed=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
f32=lambda n:floating(bits(n))
@dataclass(frozen=True)
class Case:
 state:int=0;counter:int=50;ticks:int=1;kind:int=0x18d;frame:int=0x42380000;index:int=0;seed:int=0;phase:int=0;realm:int=0
def owner(c):return(0x30000,0x80040000,0xfffc8000)[c.realm]
def fixture(c):
 a=owner(c);m={}
 for base,n in((STACK+c.phase-1024,1536),(a,64),(ACTOR,0x2d4),(POSE,16),(HOLDER,4),(COMMANDS,40*8),(TABLE,32*4),(TICKS,4),(COEF,4)):
  m.update({u32(base+i):(i*29+c.seed*13+0x5a)&255 for i in range(n)})
 put(m,a+0x38,c.state);put(m,a+0x3c,c.counter);put(m,a+0x24,HOLDER);put(m,HOLDER,COMMANDS)
 put(m,ACTOR+0x84,c.kind,2)
 needs_pose=c.state in(0,2)and c.kind==(0x18d if c.state==0 else 0x18e)
 put(m,ACTOR+0x2d0,POSE if needs_pose else 0);put(m,POSE+8,c.frame)
 for i in range(32):put(m,TABLE+4*i,u32(0x89ab1234+i*0x10203+c.seed*0x12345))
 for i in range(40):put(m,COMMANDS+8*i,0xf2ab0fff if i==c.index else 0xe7000000+i);put(m,COMMANDS+8*i+4,u32(0x87654321+i+c.seed))
 put(m,TICKS,c.ticks);put(m,COEF,0x3c23d70a);return m
def reference(initial,c):
 m=dict(initial);a=owner(c);state=signed(read(m,a+0x38));counter=signed(read(m,a+0x3c))
 if state==0:
  put(m,a+0x3c,50);put(m,a+0x18,read(m,TABLE+108),2)
  if read(m,ACTOR+0x84,2)==0x18d and floating(read(m,read(m,ACTOR+0x2d0)+8))>=46.:
   put(m,a+0x38,1);put(m,a+0x18,read(m,TABLE+112),2)
  counter=signed(read(m,a+0x3c))
 elif state==1:
  counter=signed(counter+read(m,TICKS));put(m,a+0x3c,counter)
  if counter>=100:counter=100;put(m,a+0x3c,100);put(m,a+0x38,2)
 elif state==2:
  if read(m,ACTOR+0x84,2)==0x18e and floating(read(m,read(m,ACTOR+0x2d0)+8))>=34.:put(m,a+0x38,3)
  counter=signed(read(m,a+0x3c))
 elif state==3:
  counter=signed(counter-u32(read(m,TICKS)<<2));put(m,a+0x3c,counter)
  if counter<=0:counter=0;put(m,a+0x3c,0);put(m,a+0x38,4)
 fraction=f32(f32(float(counter))*floating(read(m,COEF)));coordinate=f32(f32(120.*fraction)+2.)
 native_valid=math.isfinite(coordinate)and-2147483648<=coordinate<2147483648
 value=math.trunc(coordinate)if native_valid else-2147483648
 commands=read(m,read(m,a+0x24));index=0
 while m[commands+8*index]!=0xf2:index+=1;assert index<40
 put(m,commands+8*index,(value&0xfff)|0xf2002000)
 return m,native_valid
def corpus():
 rows=[]
 for state,counter,ticks in itertools.product((0,1,2,3,4,0xffffffff,0x80000000,0x7fffffff),
  (0,1,49,50,99,100,101,0xffffffff,0x80000000,0x7fffffff,0x40000000),
  (0,1,25,100,0xffffffff,0x80000000,0x7fffffff)):
  n=len(rows);rows.append(Case(state=state,counter=counter,ticks=ticks,kind=(0x18d,0x18e,0)[n%3],index=(0,1,7,31)[n%4],seed=n&255))
 for state,kind,frame,index in itertools.product((0,2),(0,0x18d,0x18e,0xffff),
  (0,0x4207ffff,0x42080000,0x42080001,0x4237ffff,0x42380000,0x42380001,0x7fc12345,0x7f800000,0xff800000),(0,1,7,31)):
  rows.append(Case(state=state,counter=99,kind=kind,frame=frame,index=index,seed=len(rows)&255))
 rng=random.Random(0x150d83d8)
 for i in range(1024):rows.append(Case(state=(1,3,4,0xffffffff)[i%4],counter=rng.getrandbits(32),ticks=rng.getrandbits(32),index=i%32,seed=i&255))
 return rows
def public(m,c):return{a:v for a,v in m.items()if not STACK+c.phase-1024<=a<STACK+c.phase+512}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(owner(c),ACTOR),connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):raise AssertionError(('unexpected helper',hex(t)))
def streams():
 rows=[]
 for name,path in(('retail','original-target.o'),('raw','selected-owner.o'),('generic','qualified-owner/selected-generic.o'),('generated','qualified-owner/selected-generated.o')):
  raw,refs=payload(O/path,FN);syms={n:int(n.split('_',1)[1],16)for rr in refs.values()for _,n in rr};rows.append((name,bound_blob(raw,refs,syms)))
 return rows
def machine_state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.events,m.trace,m.current_pc,m.delay_of
def guest():
 target_packet.prepare()
 routes=streams();rows=corpus();sampled=rows[::7]+rows[616:936];chosen=[c for c in sampled if reference(fixture(c),c)[1]];coverage=set();runs=0;faults=0
 for i,c in enumerate(chosen):
  c=replace(c,phase=(i&1)*8,realm=i%3);initial=fixture(c);wanted,_=reference(initial,c);models=[Oracle(w,c,initial).run()for _,w in routes]
  for(name,_),m in zip(routes,models):
   assert public(m.memory,c)==public(wanted,c),('public',c,name)
   assert m.r[2]==0 and m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
   coverage.update(m.visits);runs+=1
  assert models[0].trace==models[1].trace,('raw public access order',c)
  assert all(machine_state(m)==machine_state(models[0])for m in models[2:])
  if i<16:
   for cut in range(models[0].all_accesses):
    stopped=[]
    for name,w in routes:
     m=Oracle(w,c,initial);m.cut=cut
     try:m.run()
     except AccessBoundary:pass
     else:raise AssertionError(('fault not fired',cut,c,name))
     stopped.append(m)
    assert stopped[0].trace==stopped[1].trace
    assert all(machine_state(m)==machine_state(stopped[0])for m in stopped[2:]);faults+=1
 q=dict(cases=len(chosen),streams=4,runs=runs,all_words_executed=sum(ENTRY+4*i in coverage for i in range(110)),normalized_fault_quadruples=faults,
  raw_access_order_equal=True,normalized_complete_state_equal=True,three_owner_domains=True,both_stack_phases=True,
  excluded_invalid_float_conversions=len(sampled)-len(chosen),invalid_float_conversions_qualified=False,floating_exception_flags_emulated=False,source_installed=target_packet.installed(),matching_credit=0)
 assert q['all_words_executed']==110
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def native():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,FN);body='extern s32 D_80090298[];\nextern s32 D_800BE9E4;\nextern f32 D_800A0B14;\n'+source[a:z]
 header='''#include <ultra64.h>
typedef struct {u32 state,counter,ticks,kind,frame,index,seed,wstate,wcounter,wtexture,wcommand;} Case;
s32 func_150D83D8(u8 *,u8 *);void setup(const Case*);u8*material(void);u8*actor(void);u32 finish(void);
'''
 provider='''#include "native-transition.h"
typedef struct {u8 first[0x18];s16 texture;u8 next[10];Gfx **descriptor;u8 opaque[16];s32 state,counter;} Material;
typedef struct {f32 first,second,frame;} Pose;
typedef struct {u8 first[0x84];u16 kind;u8 opaque[0x24a];Pose *pose;} Actor;
typedef char CheckMat[(sizeof(Material)==64&&__builtin_offsetof(Material,counter)==60)?1:-1];
typedef char CheckActor[(__builtin_offsetof(Actor,pose)==0x2d0)?1:-1];
s32 D_80090298[32],D_800BE9E4;f32 D_800A0B14;
static Material m,expected;static Actor a;static Pose p;static Gfx commands[40],expectedCommands[40];static Gfx*list;
static u32 actorHash,poseHash,tableHash,ticksHash,coefHash;
static f32 real(u32 bits){union{u32 u;f32 f;}v;v.u=bits;return v.f;}
static u32 digest(const void*p,u32 n){u32 i,v=2166136261u;for(i=0;i<n;i++)v=(v^((const u8*)p)[i])*16777619u;return v;}
__attribute__((noipa))void setup(const Case*c){u32 i;
 for(i=0;i<sizeof(m);i++)((u8*)&m)[i]=(u8)(i*29+c->seed*13+0x5a);
 for(i=0;i<sizeof(a);i++)((u8*)&a)[i]=(u8)(i*29+c->seed*13+0x5a);
 m.state=(s32)c->state;m.counter=(s32)c->counter;list=commands;m.descriptor=&list;a.kind=(u16)c->kind;
 a.pose=((c->state==0&&c->kind==0x18d)||(c->state==2&&c->kind==0x18e))?&p:0;p.first=p.second=0.f;p.frame=real(c->frame);
 for(i=0;i<32;i++)D_80090298[i]=(s32)(0x89ab1234u+i*0x10203u+c->seed*0x12345u);
 for(i=0;i<40;i++){commands[i].words.w0=0xe7ab1234u+i;commands[i].words.w1=0x87654321u+i+c->seed;((u8*)(commands+i))[0]=(u8)(i==c->index?0xf2:0xe7);}
 D_800BE9E4=(s32)c->ticks;D_800A0B14=real(0x3c23d70a);
 for(i=0;i<sizeof(m);i++)((u8*)&expected)[i]=((u8*)&m)[i];
 expected.state=(s32)c->wstate;expected.counter=(s32)c->wcounter;if(c->state==0)expected.texture=(s16)c->wtexture;
 for(i=0;i<sizeof(commands);i++)((u8*)expectedCommands)[i]=((u8*)commands)[i];expectedCommands[c->index].words.w0=c->wcommand;
 actorHash=digest(&a,sizeof(a));poseHash=digest(&p,sizeof(p));tableHash=digest(D_80090298,sizeof(D_80090298));ticksHash=digest(&D_800BE9E4,4);coefHash=digest(&D_800A0B14,4);}
__attribute__((noipa))u8*material(void){return(u8*)&m;}
__attribute__((noipa))u8*actor(void){return(u8*)&a;}
__attribute__((noipa))u32 finish(void){u32 i;for(i=0;i<sizeof(m);i++)if(((u8*)&m)[i]!=((u8*)&expected)[i])return 1;
 for(i=0;i<sizeof(commands);i++)if(((u8*)commands)[i]!=((u8*)expectedCommands)[i])return 2;
 return actorHash!=digest(&a,sizeof(a))||poseHash!=digest(&p,sizeof(p))||tableHash!=digest(D_80090298,sizeof(D_80090298))||ticksHash!=digest(&D_800BE9E4,4)||coefHash!=digest(&D_800A0B14,4)||list!=commands||m.descriptor!=&list;}
'''
 rows=[];excluded=0
 for c in corpus():
  m,valid=reference(fixture(c),c)
  if not valid:excluded+=1;continue
  values=(c.state,c.counter,c.ticks,c.kind,c.frame,c.index,c.seed,read(m,owner(c)+0x38),read(m,owner(c)+0x3c),read(m,owner(c)+0x18,2),read(m,COMMANDS+8*c.index))
  rows.append('{'+','.join(str(u32(v))+'u'for v in values)+'}')
 harness='#include "native-transition.h"\nstatic const Case cases[]={'+','.join(rows)+'};\n'+'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);if(func_150D83D8(material(),actor())!=0||finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 (O/'native-transition.h').write_text(header);(O/'native-provider.c').write_text(provider);(O/'native-harness.c').write_text(harness)
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-transition.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode,q.stderr);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 variants={'wrong-anim':body.replace('== 0x18D','== 0x18C'),'wrong-upper-threshold':body.replace('>= 46.0f','> 46.0f'),
  'wrong-lower-threshold':body.replace('>= 34.0f','> 34.0f'),'wrong-clamp':body.replace('>= 100','> 100'),
  'wrong-table':body.replace('D_80090298[28]','D_80090298[27]'),'wrong-fall-rate':body.replace('<< 2','<< 1'),
  'wrong-mask':body.replace('coordinate & 0xFFF','coordinate & 0x7FF'),'wrong-result':body.replace('return 0;','return 1;')}
 controls=[]
 for name,text in variants.items():assert text!=body;controls.append(run('control-'+name,text,'-O2',42))
 q=dict(cases_per_profile=len(rows),excluded_invalid_float_conversions=excluded,profiles=profiles,effective_controls=controls,SDK32_layout=True,
  strict_aliasing_trapping_UBSan_LTO_types=True,all_unwritten_material_and_command_bytes_checked=True,other_public_objects_checked=True,
  native_command_fixture_uses_first_byte_opcode=True,host_port_or_gameplay_acceptance=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':
 for name in sys.argv[1:]or('native','guest'):globals()[name]()
