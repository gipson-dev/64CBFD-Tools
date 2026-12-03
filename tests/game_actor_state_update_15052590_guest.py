"""Independent actor/helper protocol with literal target streams and masked-SSE FP."""
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.tests import game_actor_state_update_15052590_fp32 as fp
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15052590;ACTOR=0x30000;MODE=0x800c35ea;GATE=0x800c3654;CURRENT=0x800c3e78;COEFF=0x80099344
ARITY={'func_150AFC68':6,'func_150229E4':1,'func_15053750':1,'func_1504BB88':1,'func_15056B08':1,'func_150585F0':2,'func_15059140':1,'func_150597FC':1,'func_150562FC':1,'func_15054F74':1,'func_150535F4':1,'func_1502178C':3}
SPANS=((0x25c,4),(0x80,1),(0x104,1),(0x13d,1),(0x7a,2),(0x40,4),(0x28,4),(0x184,4),(0x1ca,1),(0xc4,4))
U=lambda n:n&0xffffffff
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def public(m):return {a:b for a,b in m.items() if not STACK-1024<=a<STACK+1024}
@lru_cache(maxsize=1)
def symbols():return {n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
@lru_cache(maxsize=1)
def coefficient():
 elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,COEFF,4);return int.from_bytes(elf[at:at+4],'big')
@dataclass(frozen=True)
class Case:
 flags:int=0;mode:int=0;gate:int=1;abort:int=0;stun:int=1;kind:int=0;heading:int=0;vertical:int=0;state:int=14;health:int=0x7f;approach:int=0x41200000;final:int=0;mutation:int=0;seed:int=0;phase:int=0;rm:int=0;index:int=0x87
class Env:
 def __init__(self,rm):self.rm=rm;self.flags=0
 def op(self,a,b,fn):v,status=fp.operation(U(a),U(b),fn,self.rm);self.flags|=status;return v
 def value(self):return self.rm,self.flags
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,1024)}
 for a,n in ((ACTOR,812),(MODE,1),(GATE,4),(CURRENT,1),(COEFF,4)):m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(-4,n+4)})
 for off,value,size in ((0x25c,c.flags,4),(0x104,c.stun,1),(0x13d,c.kind,1),(0x7a,c.heading,2),(0x28,c.vertical,4),(0x184,c.state,4),(0x1ca,c.health,1),(0xc4,c.approach,4)):put(m,ACTOR+off,value,size)
 put(m,MODE,c.mode,1);put(m,GATE,c.gate,1);put(m,CURRENT,c.index,1);put(m,COEFF,coefficient());return m
def projection(m):return b''.join(data(m,ACTOR+off,size) for off,size in SPANS)+data(m,MODE,1)+data(m,GATE,4)+data(m,CURRENT,1)+data(m,COEFF,4)
def effect(m,c,name,index,env):
 if c.mutation&1 and name=='func_150AFC68':put(m,CURRENT,read(m,CURRENT,1)+0x45,1)
 if c.mutation&2:
  if name=='func_15053750':put(m,ACTOR+0x104,read(m,ACTOR+0x104,1)^1,1)
  if name=='func_1504BB88':put(m,ACTOR+0x13d,read(m,ACTOR+0x13d,1)^3,1)
  if name in ('func_15056B08','func_150585F0'):put(m,ACTOR+0x7a,read(m,ACTOR+0x7a,2)^0x8001,2)
  if name=='func_15059140':put(m,ACTOR+0x28,(0,0x80000000,fp.bits(2.))[c.seed%3]);put(m,ACTOR+0x184,(14,13,0x8000000e)[c.seed%3])
  if name=='func_150597FC':put(m,ACTOR+0x13d,read(m,ACTOR+0x13d,1)^1,1)
 if c.mutation&4 and name=='func_150AFC68':put(m,MODE,1,1);put(m,GATE,c.seed&1,1)
 if c.mutation&8 and name=='func_150597FC':put(m,ACTOR+0xc4,(fp.bits(-7.),0x80000001,0x7fc12345)[c.seed%3]);put(m,COEFF,fp.bits(.125))
 if c.mutation&16:env.rm=(c.rm+index)%4;env.flags=1<<(index%6)
 return U(c.abort if name=='func_150229E4' else c.final if name=='func_150535F4' else 0x6abc0000+index*0x100+c.seed)
def reference(initial,c):
 m=dict(initial);env=Env(c.rm);calls=[];observations=[]
 def call(name,args):
  calls.append((symbols()[name],tuple(map(U,args))));observations.append((projection(m),env.value()));return effect(m,c,name,len(calls),env)
 if read(m,ACTOR+0x25c)&0x80:
  put(m,ACTOR+0x25c,read(m,ACTOR+0x25c)&~0x80)
  for channel in (3,2):call('func_150AFC68',(read(m,CURRENT,1),channel,0x3fc,6,255,0))
 if read(m,MODE,1)==1:
  if not read(m,GATE,1):return m,calls,observations,env.value()
  if call('func_150229E4',(ACTOR,))!=0:return m,calls,observations,env.value()
 call('func_15053750',(ACTOR,));call('func_1504BB88',(ACTOR,));put(m,ACTOR+0x80,10,1)
 if not read(m,ACTOR+0x104,1):call('func_15056B08',(ACTOR,))
 elif not read(m,ACTOR+0x13d,1):call('func_150585F0',(ACTOR,0x3d4ccccd))
 heading=((read(m,ACTOR+0x7a,2)+0x4000)&65535)^32768;heading-=32768;rot=env.op(env.op(heading,0,32),0x3bb40000,2);put(m,ACTOR+0x40,rot);call('func_15059140',(ACTOR,))
 if env.op(0,read(m,ACTOR+0x28),50) and read(m,ACTOR+0x184)&31==14:put(m,ACTOR+0x1ca,0,1)
 call('func_150597FC',(ACTOR,))
 if read(m,ACTOR+0x13d,1):call('func_150562FC',(ACTOR,))
 else:
  value=read(m,ACTOR+0xc4);delta=env.op(env.op(0,value,1),read(m,COEFF),2);put(m,ACTOR+0xc4,env.op(value,delta,0))
 call('func_15054F74',(ACTOR,))
 if call('func_150535F4',(ACTOR,))==0:call('func_1502178C',(ACTOR,0,0xffffffff))
 return m,calls,observations,env.value()
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY):
  self.c=c;self.env=Env(c.rm);super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=symbols(),arguments=(ACTOR,));self.initial=dict(self.memory);self.before_f=self.f[:];self.observations=[]
 def execute(self,w):
  op,rs,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and ((rs==16 and fn in (0,1,2,50)) or rs==20 and fn==32):
   if rs==20:self.f[fd]=self.env.op(self.f[fs],0,32)
   elif fn==50:self.condition=bool(self.env.op(self.f[fs],self.f[ft],50))
   else:self.f[fd]=self.env.op(self.f[fs],self.f[ft],fn)
  else:super().execute(w)
 def record_call(self,target):
  name=next(n for n in ARITY if symbols()[n]==target);args=tuple(map(U,self.arguments(ARITY[name])));self.calls.append((target,args));self.events.append(('CALL',target,args));self.observations.append((projection(self.memory),self.env.value()))
 def hook(self,target):
  name=next(n for n in ARITY if symbols()[n]==target);value=effect(self.memory,self.c,name,len(self.calls),self.env)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def programs():
 return [bound_blob(*p.payload(p.O/name,p.FN),symbols()) for name in ('original-target.o','actual-owner-selected-raw.o','owner-selected-generic.o','owner-selected-generated.o')]
def cases():
 values=(0,0x80000000,1,0x80000001,0x00800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345,fp.bits(10.),fp.bits(-7.))
 for i in range(1024):yield Case(flags=(0,0x80,0xffffffff,0x80000080)[i%4],mode=(0,1,2,255)[i//4%4],gate=(0,1,255)[i//16%3],abort=(0,1,0x80000000)[i//48%3],stun=(0,1,128,255)[i//7%4],kind=(0,1,128,255)[i//13%4],heading=(0,0x3fff,0x4000,0x7fff,0x8000,0xbfff,0xc000,0xffff)[i//3%8],vertical=values[i%len(values)],state=(14,13,0x8000000e,0xffffffff)[i//11%4],approach=values[i//5%len(values)],final=(0,1,0xffffffff)[i//17%3],mutation=i%32,seed=i%8,phase=(i&1)*8,rm=i%4,index=i&255)
 for heading,rm,mutation in itertools.product((0,0x3fff,0x4000,0x7fff,0x8000,0xbfff,0xc000,0xffff),range(4),(0,2,16)):yield Case(heading=heading,rm=rm,mutation=mutation)
def reachable(words):
 todo=[0];seen=set();executed=set()
 while todo:
  i=todo.pop()
  if i in seen:continue
  seen.add(i);assert 0<=i<len(words);executed.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==3:executed.add(i+1);todo.append(i+2)
  elif op==0 and fn==8:assert rs==31;executed.add(i+1)
  elif op in (4,5,20,21) or op==17 and rs==8:
   executed.add(i+1);target=i+1+(((w&65535)^32768)-32768)
   # Constant zero/zero branches have only their actual edge; likely delays
   # occur only on the taken edge. No instruction is entered as a delay slot.
   if op in (4,20) and rs==rt:todo.append(target)
   elif op in (5,21) and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op!=2;todo.append(i+1)
 return {ENTRY+4*i for i in executed}
def main():
 streams=programs();assert len(streams[0])==116 and all(words==streams[0] for words in streams);seen=set();count=0;calls=0
 for c in cases():
  models=[]
  for words in streams:
   m=Machine(words,c).run();expected,wanted,obs,env=reference(m.initial,c);assert m.calls==wanted and m.observations==obs,(count,'provider',c);assert public(m.memory)==public(expected) and m.env.value()==env,(count,'public state',c);assert m.r[29]==STACK+c.phase and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:];models.append(m);seen.update(m.visits)
  state=lambda m:(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.observations,m.trace,m.env.value(),m.current_pc,m.delay_of)
  assert all(state(m)==state(models[0]) for m in models[1:]);count+=1;calls+=len(models[0].calls)
 cfg=reachable(streams[0]);dead=set(range(ENTRY,ENTRY+464,4))-cfg;assert dead=={0x15052668,0x15052708} and seen==cfg,(sorted(dead),sorted(cfg-seen))
 prefixes=0
 for c in (Case(flags=0x80),Case(mode=1,gate=0),Case(mutation=31,seed=7,phase=8,rm=3)):
  whole=Machine(streams[0],c).run()
  for cut in range(whole.all_accesses):
   models=[]
   for words in streams:
    m=Machine(words,c);m.cut=cut
    try:m.run();raise AssertionError('Missing access cut')
    except AccessBoundary:models.append(m)
   assert all((m.memory,m.r,m.f,m.trace,m.calls,m.observations,m.current_pc,m.delay_of,m.env.value())==(models[0].memory,models[0].r,models[0].f,models[0].trace,models[0].calls,models[0].observations,models[0].current_pc,models[0].delay_of,models[0].env.value()) for m in models[1:]);prefixes+=1
 report=dict(function=p.FN,cases_per_stream=count,streams=4,executions=count*4,provider_calls_in_reference_corpus=calls,all114_reachable_words_visited=True,unreachable_words_retained_byte_exact=[hex(a) for a in sorted(dead)],unreachable_loads_proved_by_original_constant_branch_CFG=True,literal_116_word_instruction_streams_equal=True,full_public_and_helper_boundary_states_equal=True,full_register_frame_memory_and_access_prefixes_equal=True,access_fault_quadruples=prefixes,rounding_modes=4,provider_mutations=True,raw_binary32_classes=True,FP_backend='Masked SSE binary32 only; not R4300 exception/NaN/denormal/trap emulation',source_installed=False,matching_credit=0)
 (p.O/'guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
