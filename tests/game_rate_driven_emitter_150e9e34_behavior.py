"""Emitter SDK32 semantics and complete guest/callback execution.

Position, angle and submission providers are bounded models, not helper
reconstructions. RNG side effects are confined to the real 64-bit seed.
Guest faults qualify emitted instructions, not portable C fault semantics.
"""
from dataclasses import dataclass, replace
from pathlib import Path
from tools.experiments import game_rate_driven_emitter_150e9e34_packet as target_packet
import itertools, json, math, struct, subprocess
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_remaining_donor_candidates import function_span

R=target_packet.ROOT; O=target_packet.OUT
ENTRY=0x150e9e34; PARENT=0x15149264; TIME=0x800be9a4; COEF=0x800a140c
SEED=0x800885b0; TABLE=0x8008a4e8; END_TABLE=0x8008a4c0; TICKS=0x800be9e4
FR,IR,POS,ANGLE,SUBMIT=0x150ada68,0x150ada20,0x1514470c,0x15143794,0x150e9890
RELEASE,ENDING=0x1516972c,0x15149318
u32=lambda n:n&0xffffffff
single=lambda n:floating(bits(n))
def next_seed(seed):
 mixed=(((seed<<63)&0xffffffffffffffff)>>31)|(((seed<<31)&0xffffffffffffffff)>>32)
 mixed^=((seed<<44)&0xffffffffffffffff)>>32
 return ((mixed>>20)&0xfff)^mixed

@dataclass(frozen=True)
class Case:
 rate:float=0.; span:float=0.; scale:float=2.; scale_span:float=1.
 accumulator:float=2.5; time:float=1.; seed:int=0x12345678; mutation:int=0
 identity:int=255; mode:int=128; phase:int=0; realm:int=0
 flags:int=0; timer:int=100; ticks:int=1; callback:int=41; ending:int=-1
 poison:int=0
def actor(c):return (0x30000,0x80020000,0xfffc8000)[c.realm]
def fixture(c):
 m={u32(STACK+c.phase+i):(i*17+0xa5)&255 for i in range(-1024,512)}
 for base,n in((actor(c)-16,112),(TIME-8,24),(COEF-8,24),(SEED-8,24),(TICKS-8,24),(TABLE,416),(END_TABLE,40)):
  m.update({u32(base+i):(i*13+0x5a)&255 for i in range(n)})
 a=actor(c);put(m,a+0x28,0x40000)
 for off,v in((4,c.rate),(8,c.span),(12,c.scale),(16,c.scale_span),(20,c.accumulator)):put(m,a+0x28+off,bits(v))
 m[a+1]=c.identity;m[a+12]=c.mode;m[a+13]=c.flags
 put(m,a+14,c.timer,2);m[a+16]=c.ending&255;m[a+17]=c.callback&255
 put(m,TIME,bits(c.time));put(m,COEF,0x3c23d70a);put(m,SEED,c.seed,8);put(m,TICKS,c.ticks)
 table=(O/'original-callback-table.bin').read_bytes();m.update({TABLE+i:b for i,b in enumerate(table)})
 put(m,END_TABLE,ENDING)
 return m
def mutation(m,c,t,ordinal):
 a=actor(c)
 if c.mutation&1 and t==ANGLE:
  m[a+1]^=0x55;m[a+12]^=0xa3
 if c.mutation&2 and t==SUBMIT:
  put(m,a+0x3c,bits(.25));put(m,a+0x34,bits(-3.));put(m,TIME,bits(-2.))
 if c.mutation&4 and t==SUBMIT:
  put(m,a+0x3c,bits(2.25 if ordinal==1 else .25))
def reference(initial,c):
 m=dict(initial);a=actor(c);s=a+0x28;events=[];counts={}
 def rng(t):
  seed=next_seed(read(m,SEED,8));put(m,SEED,seed,8)
  v=bits(single(float(seed&65535))*floating(0x37800080))if t==FR else seed&0xffffffff
  events.append((t,(v,)));return floating(v)if t==FR else v
 rate=single(floating(read(m,s+4))+single(rng(FR)*floating(read(m,s+8))))
 value=single(floating(read(m,s+20))+single(rate*floating(read(m,TIME))));put(m,s+20,bits(value))
 while floating(read(m,s+20))>1.:
  assert counts.get(SUBMIT,0)<16,('Unbounded fixture',c)
  scale=single(single(rng(FR)*floating(read(m,s+16)))+floating(read(m,s+12)))
  position=(bits(17.25),bits(-3.5),bits(.125));events.append((POS,position))
  x=rng(IR)&255;y=64-rng(IR)%129;speed=bits(single(single(rng(FR)*600.)*floating(0x3c23d70a)))
  events.append((ANGLE,(x,u32(y),speed)));mutation(m,c,ANGLE,0)
  velocity=(bits(float(x)),bits(float(y)),speed)
  events.append((SUBMIT,position+velocity+(bits(scale),m[a+12],m[a+1])))
  counts[SUBMIT]=counts.get(SUBMIT,0)+1;mutation(m,c,SUBMIT,counts[SUBMIT])
  put(m,s+20,bits(single(floating(read(m,s+20))-1.)))
 return m,events
def public(m,c):return {a:v for a,v in m.items()if not STACK+c.phase-1024<=a<STACK+c.phase+512}

class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None):
  self.observed=[];self.submitted=0;self.provider_positions=[]
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(actor(c),),connected=connected)
  self.f[:]=[u32(0x87654321+i*0x10203+c.poison)for i in range(32)]
  self.saved_f=self.f[20:].copy();self.fcsr=0x1000000;self.condition=False;self.hi=0x12345678;self.lo=0x87654321
  self.before=self.r[:]
 def execute(self,w):
  # FactoryOracle's 64-bit FP save path bypasses its own_instruction marker.
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):
  counts={FR:0,IR:0,POS:2,ANGLE:4,SUBMIT:5,ENTRY:1,ENDING:1,RELEASE:1}
  assert t in counts,hex(t)
  args=tuple(map(u32,self.arguments(counts[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  args=self.calls[-1][1];value=u32(0xdead0000+self.case.poison);result=None
  if t in(FR,IR):
   seed=next_seed(read(self.memory,SEED,8));put(self.memory,SEED,seed,8)
   value=bits(single(float(seed&65535))*floating(0x37800080))if t==FR else seed&0xffffffff
   self.observed.append((t,(value,)));result=value if t==FR else None
  elif t==POS:
   assert args[0]==0x40000
   data=(bits(17.25),bits(-3.5),bits(.125));self.observed.append((t,data));self.provider_positions.append(args[1])
   for i,v in enumerate(data):put(self.memory,args[1]+4*i,v)
  elif t==ANGLE:
   x,y,speed,p=args;self.observed.append((t,(x,y,speed)))
   assert 0<=x<=255 and -64<=((y^0x80000000)-0x80000000)<=64
   for i,v in enumerate((bits(float(x)),bits(float((y^0x80000000)-0x80000000)),speed)):put(self.memory,p+4*i,v)
   mutation(self.memory,self.case,t,0)
  elif t==SUBMIT:
   pos,vel,scale,mode,identity=args;assert pos==self.provider_positions[-1] and abs(pos-vel)>=12
   data=tuple(read(self.memory,p+i*4)for p in(pos,vel)for i in range(3))
   self.observed.append((t,data+(scale,mode,identity)));self.submitted+=1;mutation(self.memory,self.case,t,self.submitted)
  else:assert t in(ENDING,RELEASE)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=u32(0xa5000000+r+self.case.poison)
  self.f[:20]=[u32(0xa5000000+i+self.case.poison)for i in range(20)]
  self.hi,self.lo=0xdead1234,0xbeef5678;self.r[2]=value
  if result is not None:self.f[0]=result

def streams():
 result=[]
 for name,p in(('retail',O/'original-target.o'),('raw-bound',O/'selected-bound.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  b,refs=payload(p,'func_150E9E34');syms={n:int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
  result.append((name,bound_blob(b,refs,syms)))
 return result
def corpus():
 rows=[]
 for acc,rate,time,seed,mut in itertools.product((0.,1.,1.0000001192092896,2.,3.25,-1.),(0.,.25,1.),(0.,.5,1.),(0,1,0x12345678,0xffffffffffffffff),range(4)):
  rows.append(Case(accumulator=acc,rate=rate,time=time,seed=seed,span=.25,mutation=mut,identity=(seed+mut)&255,mode=(mut*83)&255))
 for v in (0x80000000,0x7fc00001,0xff800000):rows.append(Case(accumulator=floating(v)))
 for b in range(256):rows.append(Case(identity=b,mode=255-b,seed=b*0x1020304,mutation=4,accumulator=2.))
 return rows
def guest():
 target_packet.prepare()
 routes=streams();assert all(w==routes[0][1]for _,w in routes);coverage=set();count=0
 for i,c in enumerate(corpus()):
  c=replace(c,phase=(i&1)*8,realm=i%3);initial=fixture(c);expected,events=reference(initial,c)
  models=[Oracle(w,c,initial).run()for _,w in routes]
  for m in models:
   assert public(m.memory,c)==public(expected,c),(i,'public')
   assert m.observed==events,(i,'events',m.observed,events)
   coverage.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]);count+=1
 faults=0
 for c in(Case(accumulator=1.),Case(accumulator=3.,mutation=3),Case(mutation=4)):
  complete=Oracle(routes[0][1],c).run()
  for cut in range(complete.all_accesses):
   models=[]
   for _,w in routes:
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('ineffective cut')
    except AccessBoundary:models.append(m)
   assert all(state(m)==state(models[0])for m in models[1:]);faults+=1
 covered={int((p-ENTRY)//4)for p in coverage if ENTRY<=p<ENTRY+420}
 assert covered==set(range(105))-{70},sorted(set(range(105))-covered)
 q=dict(cases=count,streams=len(routes),executed_body_words=len(covered),unreachable_break_word=70,all_words_raw_bound_equal=True,full_terminal_machine_state_equal=True,all_access_fault_quadruples=faults,bounded_providers=True,FCSR_exceptions_not_emulated=True,RNG_seed_only_side_effects=True)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.observed,m.current_pc,m.delay_of

def callers():
 target_packet.prepare()
 raw=(O/'original-parent.bin').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes()
 assert raw==rom[0x176714:0x1767c8] and len(raw)==180
 table=(O/'original-callback-table.bin').read_bytes();assert table==rom[0x22efa8:0x22f148] and struct.unpack_from('>I',table,41*4)[0]==ENTRY
 parent=struct.unpack('>45I',raw);routes=streams();runs=0;covered=set()
 for flags,timer,callback,ending,mut,poison in itertools.product((0,1),(0,-1,1),(-1,41),(-1,0),(0,3),(0,1,0x7fffffff)):
  c=Case(flags=flags,timer=timer,callback=callback,ending=ending,mutation=mut,poison=poison)
  initial=fixture(c);expected=dict(initial)
  if flags&1:put(expected,actor(c)+14,timer-c.ticks,2)
  expected,events=reference(expected,c)if callback!=-1 else(expected,[])
  releases=((read(expected,actor(c)+14,2)^0x8000)-0x8000)<0
  models=[]
  for _,w in routes:
   connected=dict(zip(range(ENTRY,ENTRY+4*len(w),4),w));m=Oracle(parent,c,initial,entry=PARENT,connected=connected).run();models.append(m)
   assert m.observed==events and public(m.memory,c)==public(expected,c)
   assert sum(t==ENTRY for t,_ in m.calls)==(callback!=-1)
   assert sum(t==RELEASE for t,_ in m.calls)==releases
   assert sum(t==ENDING for t,_ in m.calls)==(releases and ending!=-1)
   covered.update(m.visits);runs+=1
  assert all(state(m)==state(models[0])for m in models[1:])
 q=dict(connected_runs=runs,original_parent_words=45,original_callback_table_entries=104,index=41,parent_executed_words=len({p for p in covered if PARENT<=p<PARENT+180}),typed_void_callback=True,three_child_return_poisons=True,all_signed_sentinel_timer_release_paths=True,whole_real_helpers_not_claimed=True)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q

def native():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_150E9E34');body=source[a:z]
 head=source[:source.index('/* The particle provider')]
 head+='\nvoid func_150E9E34(struct260*);\n'
 head+='typedef char ABI[(sizeof(void*)==4&&sizeof(struct260)==0x24&&__builtin_offsetof(EmitterOwner116D40,emitter)==0x28&&sizeof(vertex)==12)?1:-1];\n'
 rows=[];events=[]
 for c in corpus():
  initial=fixture(c);wanted,trace=reference(initial,c);start=len(events)
  for t,args in trace:events.append('{0x%Xu,{%s}}'%(t,','.join('0x%Xu'%v for v in args)))
  rows.append('{%d,%d,{%s},0x%Xu,0x%Xu,%du,%du,%du,0x%Xu}'%(start,len(trace),','.join('0x%Xu'%bits(v)for v in(c.rate,c.span,c.scale,c.scale_span,c.accumulator,c.time)),c.seed&0xffffffff,c.seed>>32,c.identity,c.mode,c.mutation,read(wanted,actor(c)+0x3c)))
 header=head+r'''
typedef struct{u32 kind,v[9];}Event;
typedef struct{u32 start,count,words[6],seedlo,seedhi,identity,mode,mutation,final;}Case;
void setup(EmitterOwner116D40*,const Case*,const Event*);u32 finish(void);
'''
 provider=r'''
#include "native-emitter.h"
f32 D_800BE9A4;static EmitterOwner116D40*owner;static const Case*c;static const Event*events;
static u32 cursor,error,submitted;static u64 seed;static vertex*position;
static u32 word(f32 x){union{f32 f;u32 w;}u;u.f=x;return u.w;}
static f32 real(u32 x){union{f32 f;u32 w;}u;u.w=x;return u.f;}
static const Event*event(u32 kind){const Event*e=events+cursor;if(cursor++>=c->count||e->kind!=kind)error=1;return e;}
static u32 randomword(void){u64 mixed=((seed<<63)>>31)|((seed<<31)>>32);mixed^=(seed<<44)>>32;seed=((mixed>>20)&0xfff)^mixed;return(u32)seed;}
__attribute__((noipa))f32 func_150ADA68(void){f32 v=(f32)(randomword()&65535)*real(0x37800080);if(word(v)!=event(0x150ada68)->v[0])error=1;return v;}
__attribute__((noipa))s32 func_150ADA20(void){u32 v=randomword();if(v!=event(0x150ada20)->v[0])error=1;return(s32)v;}
__attribute__((noipa))void func_1514470C(void*d,void*p){const Event*e=event(0x1514470c);vertex*v=p;if(d!=owner)error=1;position=p;v->x=real(e->v[0]);v->y=real(e->v[1]);v->z=real(e->v[2]);}
__attribute__((noipa))void func_15143794(s16 x,s16 y,f32 speed,vertex*p){const Event*e=event(0x15143794);if((u32)(s32)x!=e->v[0]||(u32)(s32)y!=e->v[1]||word(speed)!=e->v[2])error=1;p->x=(f32)x;p->y=(f32)y;p->z=speed;
 if(c->mutation&1){owner->header.pad0[1]^=0x55;owner->header.pad0[12]^=0xa3;}}
__attribute__((noipa))s32 func_150E9890(vertex*p,vertex*v,f32 scale,u32 mode,u32 identity){const Event*e=event(0x150e9890);if(p!=position||p==v)error=1;
 if(word(p->x)!=e->v[0]||word(p->y)!=e->v[1]||word(p->z)!=e->v[2]||word(v->x)!=e->v[3]||word(v->y)!=e->v[4]||word(v->z)!=e->v[5])error=1;
 if(word(scale)!=e->v[6]||mode!=e->v[7]||identity!=e->v[8])error=1;submitted++;
 if(c->mutation&2){owner->emitter.accumulator=.25f;owner->emitter.baseScale=-3.f;D_800BE9A4=-2.f;}
 if(c->mutation&4)owner->emitter.accumulator=submitted==1?2.25f:.25f;return 0;}
__attribute__((noipa))void setup(EmitterOwner116D40*p,const Case*k,const Event*e){u32 i;owner=p;c=k;events=e;cursor=error=submitted=0;seed=((u64)c->seedhi<<32)|c->seedlo;
 for(i=0;i<sizeof(*p);i++)((u8*)p)[i]=0xa5;p->header.pad0[1]=(u8)c->identity;p->header.pad0[12]=(u8)c->mode;p->emitter.descriptor=p;
 p->emitter.baseRate=real(c->words[0]);p->emitter.rateRange=real(c->words[1]);p->emitter.baseScale=real(c->words[2]);p->emitter.scaleRange=real(c->words[3]);p->emitter.accumulator=real(c->words[4]);D_800BE9A4=real(c->words[5]);}
__attribute__((noipa))u32 finish(void){u32 w=word(owner->emitter.accumulator);if((w&0x7fffffff)>0x7f800000&& (c->final&0x7fffffff)>0x7f800000)w=c->final;return error||cursor!=c->count||w!=c->final;}
'''
 harness='#include "native-emitter.h"\nstatic const Event events[]={'+','.join(events)+'};\nstatic const Case cases[]={'+','.join(rows)+'};\n'+r'''
static EmitterOwner116D40 owner;
static int run(void){u32 i;void(*callback)(struct260*)=func_150E9E34;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(&owner,cases+i,events+cases[i].start);callback(&owner.header);if(finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r):"memory");__builtin_unreachable();}
'''
 (O/'native-emitter.h').write_text(header);(O/'native-provider.c').write_text(provider);(O/'native-harness.c').write_text(harness)
 def run(label,text,opt,expected):
  p=O/(label+'.c');p.write_text('#include "native-emitter.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(p),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==expected,(label,q.returncode,q.stderr);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 controls={'gate-equality':body.replace('> 1.0f','>= 1.0f'),'wrong-period':body.replace('% 129','% 128'),'signed-remainder':body.replace('second % 129','(s32)second % 129'),'wrong-angle-scale':body.replace('0.01f','0.02f'),'wrong-identity':body.replace('pad0[1]','pad0[2]'),'wrong-rate-range':body.replace('state->rateRange','state->baseRate'),'extra-decrement':body.replace('-= 1.0f','-= 2.0f')}
 negatives=[]
 for name,text in controls.items():assert text!=body;negatives.append(run('control-'+name,text,'-O2',42))
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=negatives,separate_translation_units=True,real_SDK32_first_member_callback=True,strict_aliasing_UBSan_LTO_types=True,finite_and_quiet_NaN_gate_cases=True,actual_RNG_transition_and_literal=True,bounded_helper_models=True)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q

def main():
 for name,fn in(('native',native),('guest',guest),('callers',callers)):
  print(name,flush=True);print(json.dumps(fn()),flush=True)
if __name__=='__main__':main()
