"""Independent actor death/state protocol and original/private MIPS execution."""
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.tests import game_actor_death_state_15053430_fp32 as fp
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15053430;ACTOR=0x30000;DEF=0x40000;ZONES=0x50000;ALT=0x60000;TABLE=0x800d1c90;ZONEPTR=0x800d2110
ARITY={'func_15060F28':2,'func_1505D2B8':2,'func_151669A0':6,'func_1507D754':1,'func_15055B0C':2,'func_15053694':1,'func_150536D0':1}
SPANS=((0,4),(4,1),(0x14,4),(0x18,4),(0x1c,4),(0x10e,1),(0x13f,1))
U=lambda n:n&0xffffffff
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def public(m):return {a:b for a,b in m.items() if not STACK-1024<=a<STACK+1024}
@lru_cache(maxsize=1)
def symbols():return {n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
@dataclass(frozen=True)
class Case:
 identity:int=0;counter:int=0;flags:int=0;answer:int=0;zone:int=0;x:int=0x40fccccd;y:int=0xc0fccccd;z:int=0x3f800000;mutation:int=0;seed:int=0;phase:int=0;rm:int=0
class Env:
 def __init__(self,rm):self.rm=rm;self.flags=0
 def op(self,a,b,fn):v,status=fp.operation(U(a),U(b),fn,self.rm);self.flags|=status;return v
 def value(self):return self.rm,self.flags
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,1024)}
 for a,n in ((ACTOR,812),(DEF,128),(ZONES,512),(ALT,512),(TABLE,187*4),(ZONEPTR,4)):m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(-4,n+4)})
 for i in range(187):put(m,TABLE+4*i,DEF)
 for off,v,n in ((0,0xb6000000+c.seed,4),(4,c.identity,1),(0x14,c.x,4),(0x18,c.y,4),(0x1c,c.z,4),(0x10e,c.counter,1),(0x13f,c.zone,1)):put(m,ACTOR+off,v,n)
 put(m,DEF+0x28,c.flags,1);put(m,ZONEPTR,ZONES);return m
def projection(m):return b''.join(data(m,ACTOR+off,n) for off,n in SPANS)+data(m,DEF+0x28,1)+data(m,ZONEPTR,4)+data(m,ZONES,512)+data(m,ALT,512)
def effect(m,c,name,index,env):
 if c.mutation&1 and name=='func_151669A0':put(m,DEF+0x28,read(m,DEF+0x28,1)^255,1);put(m,ACTOR+0x10e,240,1)
 if c.mutation&2 and name=='func_1507D754':put(m,ZONEPTR,ALT);put(m,ACTOR+0x13f,read(m,ACTOR+0x13f,1)^255,1);put(m,DEF+0x28,read(m,DEF+0x28,1)^255,1)
 if c.mutation&4:
  put(m,ACTOR+4,186,1);put(m,ACTOR+0x10e,239,1);put(m,ACTOR+0x14,fp.bits(-9.));put(m,ACTOR+0x18,fp.bits(8.));put(m,ACTOR+0x1c,fp.bits(-7.))
 if c.mutation&8:env.rm=(c.rm+index)%4;env.flags=1<<(index%6)
 return U(c.answer if name=='func_1507D754' else 0x6abc0000+index*0x100+c.seed)
def reference(initial,c):
 m=dict(initial);env=Env(c.rm);calls=[];obs=[]
 def call(name,args):
  calls.append((symbols()[name],tuple(map(U,args))));obs.append((projection(m),env.value()));return effect(m,c,name,len(calls),env)
 identity=read(m,ACTOR+4,1)
 if identity==255:call('func_15060F28',(ACTOR,1));return m,calls,obs,env.value(),1
 counter=read(m,ACTOR+0x10e,1);flags=read(m,read(m,TABLE+4*identity)+0x28,1)
 if counter!=0 and counter<240:call('func_1505D2B8',(ACTOR,9));return m,calls,obs,env.value(),0
 result=0
 if counter<240 and flags&0x20:
  x=env.op(read(m,ACTOR+0x14),0,13);raised=env.op(read(m,ACTOR+0x18),fp.bits(50.),0);z=env.op(read(m,ACTOR+0x1c),0,13);y=env.op(raised,0,13);call('func_151669A0',(x,y,z,fp.bits(.5),255,0))
 if flags&4:result=call('func_1507D754',(ACTOR,))
 if flags&2:put(m,ACTOR,42);return m,calls,obs,env.value(),1
 if flags&0x80:call('func_15055B0C',(ACTOR,1200));return m,calls,obs,env.value(),1
 if flags&1:call('func_15053694',(ACTOR,));return m,calls,obs,env.value(),1
 if flags&0x40:put(m,read(m,ZONEPTR)+2*read(m,ACTOR+0x13f,1),1250,2);call('func_15060F28',(ACTOR,1));return m,calls,obs,env.value(),1
 if result==1:call('func_150536D0',(ACTOR,))
 elif result==0:call('func_15060F28',(ACTOR,1))
 return m,calls,obs,env.value(),1
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY):
  self.c=c;self.env=Env(c.rm);super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=symbols(),arguments=(ACTOR,));self.initial=dict(self.memory);self.before_f=self.f[:];self.observations=[]
 def execute(self,w):
  op,rs,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and rs==16 and fn in (0,13):self.f[fd]=self.env.op(self.f[fs],self.f[ft] if fn==0 else 0,fn)
  else:super().execute(w)
 def record_call(self,target):
  name=next(n for n in ARITY if symbols()[n]==target);args=tuple(map(U,self.arguments(ARITY[name])));self.calls.append((target,args));self.events.append(('CALL',target,args));self.observations.append((projection(self.memory),self.env.value()))
 def hook(self,target):
  name=next(n for n in ARITY if symbols()[n]==target);v=effect(self.memory,self.c,name,len(self.calls),self.env)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=v
def programs():return [bound_blob(*p.payload(p.O/name,p.FN),symbols()) for name in ('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','actual-selected-raw.o')]
def cases():
 for flags,answer in itertools.product(range(256),(0,1,2,-1)):yield Case(flags=flags,answer=answer,zone=(flags*17)&255,mutation=flags%16,seed=flags%8,phase=(flags&1)*8,rm=flags%4)
 for counter,identity,rm in itertools.product((0,1,239,240,255),(0,1,186,255),range(4)):yield Case(counter=counter,identity=identity,flags=0xff,answer=-1,mutation=15,phase=8,rm=rm)
 values=(0,0x80000000,1,0x80000001,0x00800000,0x4effffff,0xcf000000,0x7f7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345,fp.bits(7.9),fp.bits(-7.9))
 for i,v in enumerate(values):
  for rm in range(4):yield Case(flags=0x20,x=v,y=v,z=v,rm=rm,zone=i,seed=i%8)
def main():
 streams=programs();assert list(map(len,streams))==[113,113,113,113,111] and all(s==streams[0] for s in streams[:4]);count=calls=0;seen=[set() for _ in streams]
 for c in cases():
  models=[]
  for i,words in enumerate(streams):
   m=Machine(words,c).run();expected,wanted,obs,env,value=reference(m.initial,c);assert m.calls==wanted and m.observations==obs,(count,c,'provider');assert public(m.memory)==public(expected) and m.env.value()==env and m.r[2]==value,(count,c,'result');assert m.r[29]==STACK+c.phase and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:];models.append(m);seen[i].update(m.visits)
  a=models[0]
  for b in models[1:]:assert (a.memory,a.r,a.f,a.hi,a.lo,a.calls,a.observations,a.trace,a.env.value())==(b.memory,b.r,b.f,b.hi,b.lo,b.calls,b.observations,b.trace,b.env.value())
  for b in models[1:4]:assert (a.current_pc,a.delay_of,a.visits)==(b.current_pc,b.delay_of,b.visits)
  count+=1;calls+=len(a.calls)
 assert all(set(range(ENTRY,ENTRY+452,4))-s=={ENTRY+107*4} for s in seen[:4]);assert seen[4]==set(range(ENTRY,ENTRY+444,4))
 prefixes=0
 for c in (Case(identity=255),Case(counter=1),Case(flags=0x64,mutation=15,answer=2,phase=8,rm=3)):
  whole=Machine(streams[0],c).run()
  for cut in range(whole.all_accesses):
   models=[]
   for words in streams:
    m=Machine(words,c);m.cut=cut
    try:m.run();raise AssertionError('Missing access cut')
    except AccessBoundary:models.append(m)
   a=models[0]
   for b in models[1:]:assert (a.memory,a.r,a.f,a.trace,a.calls,a.observations,a.env.value())==(b.memory,b.r,b.f,b.trace,b.calls,b.observations,b.env.value())
   for b in models[1:4]:assert (a.current_pc,a.delay_of)==(b.current_pc,b.delay_of)
   prefixes+=1
 report=dict(function=p.FN,cases_per_stream=count,streams=5,executions=count*5,provider_calls_in_reference_corpus=calls,original_reachable_words=112,unreachable_original_zero_return_index=107,all111_candidate_words_visited=True,full_register_frame_memory_and_access_traces_equal=True,four_literal_retail_streams_PC_and_delay_equal=True,raw_and_original_PC_or_instruction_count_equal=False,access_fault_quintuples=prefixes,all256_flag_values=True,all_four_RMs=True,helper_mutations_and_volatile_clobbers=True,FP_backend='Masked SSE binary32/truncation only; no R4300 hardware exception or NaN payload claim',native_cast_domain_not_yet_qualified=True,source_installed=False,matching_credit=0)
 (p.O/'guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
