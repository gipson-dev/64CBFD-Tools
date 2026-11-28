"""Literal four-stream execution with ordered finite FP and opaque provider effects."""
from pathlib import Path
from tools.experiments import game_reference_distance_vector_gate_15184df0_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_reference_distance_vector_gate_15184df0_reference as cases
from tools.experiments import game_reference_distance_vector_gate_15184df0_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=objects.ENTRY;ACTORS=0x800cc2d0;STATE=0x800dbff0;COEF=0x800a7378;NEAR=0x800d3688;FAR=0x800d368c;NORM=0x150ad9a0;VECTOR=0x15184150;U=cases.U
def addresses(c,outputs=None):
 base=(0x30000,0x80040000,0xfffc8000)[c.realm];actor=U(ACTORS+c.actor*812);record=U(base+c.record*2464)
 return tuple(U(actor+20+i*4)for i in range(3))+tuple(U(record+760+i*4)for i in range(3))+(tuple(outputs)if outputs is not None else(0x50000,0x50004,0x50008))+(COEF,NEAR,FAR)
def pointers(c,outputs=None):
 a=addresses(c,outputs)
 if c.alias<10:return tuple(a[i]for i in cases.ALIASES[c.alias])
 return((STACK+c.phase,0x50004,0x50008)if c.alias==10 else(STATE,0x50004,0x50008))
def fixture(c,outputs=None):
 m={STACK+i:(i*17+0xa5)&255 for i in range(-1024,2304)};a=addresses(c,outputs)
 for p in a:
  for i in range(-4,8):m[U(p+i)]=(p+i*29+0x5a)&255
 for p,v in zip(a,cases.initial(c)):put(m,p,v)
 put(m,STATE,(0x30000,0x80040000,0xfffc8000)[c.realm]);put(m,COEF+4,cases.bits(2.));put(m,STACK+c.phase+16,pointers(c,outputs)[2]);return m
def effects(memory,c,stage,ps,outputs=None):
 a=addresses(c,outputs)
 if stage==1 and c.mutation:
  for p,v in zip(a[:6],map(cases.bits,(32.,-64.,128.,-8.,16.,-32.))):put(memory,p,v)
  for p,v in zip(a[9:],map(cases.bits,(1.5,3.25,-17.))):put(memory,p,v)
  put(memory,STATE,U((0x30000,0x80040000,0xfffc8000)[c.realm]+2464))
 if stage==2:
  if c.mutation:
   for p,v in zip(a[9:],map(cases.bits,(-.5,11.25,-9.5))):put(memory,p,v)
  for p,v in zip(ps,cases.OUTPUTS[c.vector]):put(memory,p,v)
def reference(initial,c,outputs=None):
 m=dict(initial);a=addresses(c,outputs);ps=pointers(c,outputs);args=tuple(U(int(cases.floating(cases.bits(cases.floating(read(m,a[i]))-cases.floating(read(m,a[i+3]))))))for i in range(3));effects(m,c,1,ps,outputs)
 if cases.signed(c.distance)>=2001:put(m,NEAR,0);put(m,FAR,read(m,NEAR));return m,0,[(NORM,args)]
 effects(m,c,2,ps,outputs);scale=cases.floating(read(m,COEF))
 for p in ps:put(m,p,cases.bits(cases.floating(read(m,p))*scale))
 value=U(c.distance)
 if any(cases.floating(read(m,p))==0. for p in ps):put(m,NEAR,0);put(m,FAR,read(m,NEAR));value=0
 return m,value,[(NORM,args),(VECTOR,(U(c.actor),*ps))]
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+2304}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,arguments=None,outputs=None):
  self.output_cells=outputs;self.expected_pointers=pointers(c,outputs);super().__init__(words,fixture(c,outputs)if initial is None else initial,c,entry=entry,arguments=(U(c.actor),U(c.record),*self.expected_pointers)if arguments is None else arguments,connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  old=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=old
 def record_call(self,t):
  assert t in(NORM,VECTOR),hex(t);args=tuple(map(U,self.arguments(3 if t==NORM else 4)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  c=self.case;effects(self.memory,c,1 if t==NORM else 2,self.expected_pointers,self.output_cells)
  for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(c.distance)if t==NORM else 0x87654321
def streams():
 out=[('retail',list(struct.unpack_from('>109I',objects.prior.sections(O/'original-linked.elf')['.text'][1])))]
 for label,path in(('raw','selected-owner.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):out.append((label,objects.bound(O/path)))
 assert all(words==out[0][1]for _,words in out);return out
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of,m.all_accesses
def CFG(words):
 todo=[0];seen=set();starts=set()
 while todo:
  i=todo.pop()
  if i in starts:continue
  assert 0<=i<len(words);starts.add(i);seen.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==0 and fn==8:assert rs==31;seen.add(i+1);continue
  if op==3:seen.add(i+1);todo.append(i+2);continue
  if op in(4,5,20,21)or op==17 and rs==8:
   seen.add(i+1);target=i+1+(((w&65535)^32768)-32768)
   if op in(4,20)and rs==rt:todo.append(target)
   elif op in(5,21)and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op!=2;todo.append(i+1)
 return seen
def corpus():
 rows=[replace(c,phase=(i%2)*8,realm=i%3)for i,c in enumerate(cases.corpus())]
 for distance,alias,vector,phase,mutation in itertools.product(cases.DISTANCES,(10,11),(0,2,6),(0,8),(0,1)):rows.append(cases.Case(1,1,6,distance,alias,0,vector,mutation,phase,vector%3))
 for actor,record,distance,phase in itertools.product((-1,0x7fffffff),(-1,0x7fffffff),(1,2001),(0,8)):rows.append(cases.Case(actor,record,6,distance,0,0,0,1,phase,2))
 return rows
def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];seen=set();reachable=CFG(words);rows=corpus();faults=0
 for i,c in enumerate(rows):
  initial=fixture(c);wanted,value,calls=reference(initial,c);models=[Oracle(ws,c,initial).run()for _,ws in routes]
  for(label,_),m in zip(routes,models):
   assert public(m.memory)==public(wanted)and m.r[2]==value and m.calls==calls,(i,c,label,m.calls,calls,hex(m.r[2]),value)
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];seen.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]),('literal-state',i,c)
 for distance,alias,vector,mutation,phase in itertools.product((2000,2001),(0,3,4,10,11),(0,2,6),(0,1),(0,8)):
  c=cases.Case(1,1,6,distance,alias,0,vector,mutation,phase,1);total=Oracle(words,c).run().all_accesses
  for cut in range(total):
   stopped=[]
   for _,ws in routes:
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('access cut did not fire')
    stopped.append(m)
   assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 visited={(p-ENTRY)//4 for p in seen if ENTRY<=p<ENTRY+436};assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 load=next(i for i,w in enumerate(words)if w>>26==49 and w>>21&31==2 and w&65535==20);cutoff=words.index(0x284107d1);branch=next(i for i,w in enumerate(words)if w>>16==0x4501);coef=next(i for i,w in enumerate(words)if w>>26==49 and w&65535==0x7378)
 controls={};mutations={'wrong-actor-field':(load,(words[load]&0xffff0000)|24),'wrong-cutoff':(cutoff,(words[cutoff]&0xffff0000)|2000),'wrong-zero-branch':(branch,words[branch]^0x10000),'wrong-coefficient':(coef,(words[coef]&0xffff0000)|0x737c)}
 for label,(at,value)in mutations.items():
  bad=words[:];bad[at]=value
  for c in rows:
   initial=fixture(c);wanted,answer,calls=reference(initial,c);m=Oracle(bad,c,initial).run()
   if public(m.memory)!=public(wanted)or m.r[2]!=answer or m.calls!=calls:controls[label]=at;break
  else:raise AssertionError(('ineffective semantic control',label))
 q=dict(cases=len(rows),streams=4,executions=4*len(rows),retail_words=109,reachable_words=len(reachable),unreachable_word_indices=sorted(set(range(109))-reachable),all_CFG_reachable_words_executed=True,literal_complete_normal_states_equal=True,literal_fault_prefix_states_equal=True,access_fault_quadruples=faults,alias_modes=12,guest_only_home_and_pointer_alias_cases=sum(c.alias>=10 for c in rows),sparse_pointer_domains=3,stack_phases=2,provider_boundaries_opaque=True,FP_hardware_exception_flags_claimed=False,native_invalid_conversion_claimed=False,effective_semantic_controls=controls,source_installed=target_packet.installed(),matching_credit=0);(O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
