"""Literal normalized streams; raw public equivalence has explicit spill limits."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_actor_matrix_extents_15184150_sequenced_reference as cases
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=cases.U;ENTRY=objects.ENTRY;ACTORS=0x800cc2d0;TABLE=0x800d1c90;GATE=0x800c3e90;COUNT=0x1502db20

def bases(c):return U(ACTORS+c.actor*812),(0x30000,0x80040000,0xfffc8000)[c.realm],(0x60000,0x80060000,0xfffc6000)[c.realm]
def cells(c):
 actor,bank,desc=bases(c);return tuple(U(actor+i)for i in(20,24,28,332,336))+tuple(U(bank+b*512+r*64+48+4*i)for b,r,i in itertools.product(range(2),range(8),range(3)))+(0x50000,0x50004,0x50008)
def pointers(c):
 actor,bank,desc=bases(c);home=STACK+c.phase
 if c.alias<12:return tuple(cells(c)[i]for i in cases.ALIASES[c.alias])
 x={12:home+4,13:GATE,14:actor+4,15:desc+(c.model%2)*44+28,16:actor+468,17:home-4,18:home-36}[c.alias]
 return U(x),0x50004,0x50008

def fixture(c):
 actor,bank,desc=bases(c);m={STACK+i:(i*17+0xa5)&255 for i in range(-1024,2304)}
 for base,n in((actor-16,844),(bank,1024),(desc,132),(GATE-4,16),(0x50000,16),(0,64)):
  m.update({U(base+i):(i*29+0x5a)&255 for i in range(n)})
 for i in range(256):put(m,TABLE+i*4,desc+(i%2)*44)
 for j in range(3):
  for i,value in enumerate(cases.dimensions(c)[j*3:j*3+3]):put(m,desc+j*44+26+i*2,value&65535,2)
 for p,value in zip(cells(c),cases.initial(c)):put(m,p,value)
 m[U(actor+4)]=c.model;put(m,U(actor+468),bank if c.has else 0);m[GATE]=c.gate
 return m

def effects(m,c):
 if not c.mutation:return
 actor,bank,desc=bases(c)
 for p,value in zip(cells(c)[:5],cases.MUTATION):put(m,p,value)
 identity=(c.model+1)%187;m[U(actor+4)]=identity;put(m,U(actor+468),bank+512);put(m,TABLE+identity*4,desc+88);m[GATE]=7

def reference(initial,c):
 m=dict(initial);actor,bank,desc=bases(c);ps=pointers(c);model=m[U(actor+4)];calls=[]
 for p in reversed(ps):put(m,p,0)
 if not read(m,U(actor+468))or m[GATE]:return m,calls
 calls.append((COUNT,(model,)));effects(m,c)
 for row in range(max(c.count,0)):
  record=U(read(m,U(actor+468))+row*64);delta=[cases.bits(cases.floating(read(m,U(record+48+i*4)))-cases.floating(read(m,U(actor+20+i*4))))for i in range(3)]
  for p,value in zip(ps,delta):
   if cases.floating(value)<0.:value^=0x80000000
   if cases.floating(read(m,p))<cases.floating(value):put(m,p,value)
 if any(cases.floating(read(m,p))==0. for p in ps):
  d=read(m,TABLE+m[U(actor+4)]*4);width=(read(m,d+26,2)^32768)-32768;value=cases.bits(cases.floating(read(m,U(actor+332)))*float(width));put(m,ps[2],value);put(m,ps[0],value)
  d=read(m,TABLE+m[U(actor+4)]*4);height=((read(m,d+30,2)^32768)-32768)+((read(m,d+28,2)^32768)-32768);put(m,ps[1],cases.bits(cases.floating(read(m,U(actor+336)))*float(height)))
 return m,calls

def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+2304}
def public_trace(m):return[e for e in m.trace if not STACK-1024<=e[1]<STACK+2304]
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,arguments=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(U(c.actor),*pointers(c))if arguments is None else arguments,connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  old=self.own_instruction;self.own_instruction=True
  try:
   if w>>26==17 and (w>>21)&31==16 and w&63==7:
    self.f[(w>>6)&31]=self.f[(w>>11)&31]^0x80000000;return
   return super().execute(w)
  finally:self.own_instruction=old
 def record_call(self,t):
  assert t==COUNT,hex(t);args=tuple(map(U,self.arguments(1)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t==COUNT;effects(self.memory,self.case)
  for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(self.case.count)

def streams():
 retail=list(struct.unpack_from('>134I',objects.prior.sections(O/'original-linked.elf')['.text'][1]));out=[('retail',retail),('raw-with-two-guards',objects.normalized_bound(O/'selected-owner.o'))]
 for label,path in(('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):out.append((label,objects.bound(O/path)))
 assert all(words==retail for _,words in out);return out

def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of,m.all_accesses

def CFG(words):
 todo=[0];seen=set();starts=set()
 while todo:
  i=todo.pop()
  if i in starts:continue
  assert 0<=i<len(words);starts.add(i);seen.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==0 and fn==8:assert rs==31;seen.add(i+1);continue
  if op==3:seen.add(i+1);todo.append(i+2);continue
  if op in(4,5,6,7,20,21,22,23)or op==17 and rs==8:
   seen.add(i+1);target=i+1+(((w&65535)^32768)-32768)
   if op in(4,20)and rs==rt:todo.append(target)
   elif op in(5,21)and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op!=2;todo.append(i+1)
 return seen

def corpus():
 rows=[replace(c,phase=(i%2)*8,realm=i%3)for i,c in enumerate(cases.corpus())]
 for alias,count,pattern,mutation,gate,phase in itertools.product(range(12,19),(-4,0,2,8),(0,1,2,6),(0,1),(0,1),(0,8)):rows.append(cases.Case(1,59,1,gate,count,alias,mutation,pattern,phase,pattern%3))
 for actor,count,alias,mutation,phase in itertools.product((-1,0x7fffffff),(0,2),(0,3),(0,1),(0,8)):rows.append(cases.Case(actor,59,1,0,count,alias,mutation,1,phase,2))
 for model,count,mutation in itertools.product(range(187,256),(0,2),(0,1)):rows.append(cases.Case(1,model,1,0,count,0,mutation,model%7,(model%2)*8,model%3))
 return rows

def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];raw=objects.bound(O/'selected-owner.o');reachable=CFG(words);seen=set();raw_public=0;rows=corpus()
 for i,c in enumerate(rows):
  initial=fixture(c)
  try:models=[Oracle(ws,c,initial).run()for _,ws in routes]
  except Exception as error:raise AssertionError(('normalized-run',i,c))from error
  assert all(state(m)==state(models[0])for m in models[1:]),('normalized-literal-state',i,c)
  for m in models:
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];seen.update(m.visits)
  if c.alias<12:
   wanted,calls=reference(initial,c);assert public(models[0].memory)==public(wanted)and models[0].calls==calls,('reference',i,c)
   original=models[0];m=Oracle(raw,c,initial).run();assert public(m.memory)==public(original.memory)and m.r==original.r and m.f==original.f and m.calls==original.calls and public_trace(m)==public_trace(original),('raw-public',i,c);raw_public+=1
 faults=0;cuts=[cases.Case(1,59,1,0,n,a,mu,1,ph,1)for n,a,mu,ph in itertools.product((0,2),(0,4,12,14,17,18),(0,1),(0,8))]+[cases.Case(1,59,1,0,8,a,0,1,0,2)for a in(0,4)]
 for c in cuts:
  total=Oracle(words,c).run().all_accesses
  for cut in range(total):
   stopped=[]
   for _,ws in routes:
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Access cut did not fire')
    stopped.append(m)
   assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 visited={(p-ENTRY)//4 for p in seen if ENTRY<=p<ENTRY+536};assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 mutations={'missing-y-negation':(words.index(0x46001087),0),'wrong-width-field':(words.index(0x85f8001a),0x85f8001c),'double-record-stride':(words.index(0x24840040),0x24840080),'wrong-model-spill':(17,0xafb80038)};controls={}
 for label,(at,value)in mutations.items():
  bad=words[:];bad[at]=value
  for c in rows:
   if c.alias>=12:continue
   initial=fixture(c);wanted,calls=reference(initial,c)
   try:m=Oracle(bad,c,initial).run();failed=public(m.memory)!=public(wanted)or m.calls!=calls
   except(AssertionError,KeyError):failed=True
   if failed:controls[label]=at;break
  else:raise AssertionError(('Ineffective guest control',label))
 q=dict(cases=len(rows),normalized_streams=4,normalized_executions=4*len(rows),reachable_words=len(reachable),unreachable_word_indices=sorted(set(range(134))-reachable),all_CFG_reachable_words_executed=True,literal_normalized_complete_normal_states_equal=True,literal_normalized_fault_prefix_states_equal=True,normalized_access_fault_quadruples=faults,raw_public_equivalence_cases=raw_public,raw_private_fault_order_claimed=False,raw_literal_private_stack_state_claimed=False,private_spill_store_reload_pairs=1,guards=2,alias_modes=19,guest_only_alias_cases=sum(c.alias>=12 for c in rows),sparse_pointer_domains=3,stack_phases=2,opaque_count_provider=True,hardware_FP_exception_flags_claimed=False,native_out_of_bounds_or_private_aliases_claimed=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()