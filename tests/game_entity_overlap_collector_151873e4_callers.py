"""Actual 45-word original caller, seven arguments, result use and context wrapper."""
from pathlib import Path
from tools.experiments import game_entity_overlap_collector_151873e4_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_entity_overlap_collector_151873e4_guest as child
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW,CALL,SUCCESS,REJECT,SKIP=0x15186ba4,0x15186c48,0x15186c58,0x1518710c,0x1518714c
PRIOR=0x1518652c;QUOTA=0x8008d3e0;ACTOR=0x60000;SET_CONTEXT=0x150a49f4
class Code(WindowCode):
 def __getitem__(self,p):
  if p==CALL+8 and self.owner.control=='return':self.owner.r[2]=0
  if p in self.ends:self.owner.boundary=p;raise WindowBoundary
  return super().__getitem__(p)
def floatword(x):return struct.unpack('>I',struct.pack('>f',x))[0]
def run(window,words,c,control=None,skip=False):
 c=replace(c,caller=1,half=230,alias=0);initial=child.fixture(c);home=child.STACK+c.phase;banks,vertex,out,matrices,limit=child.pointers(c)
 for i in range(64):initial[ACTOR+i]=(i*17+c.seed)&255
 child.put(initial,ACTOR+20,floatword(3.75));child.put(initial,ACTOR+28,floatword(-2.5));child.put(initial,QUOTA,c.limit-7);child.put(initial,home+0x74,ACTOR);child.put(initial,home+0xf4,c.matrix)
 wanted=dict(initial)
 if not skip:
  child.put(wanted,ACTOR+20,floatword(c.x+(.5 if c.x>=0 else-.5)));child.put(wanted,ACTOR+28,floatword(c.z+(.5 if c.z>=0 else-.5)));child.put(wanted,QUOTA,c.limit-6)
  wanted,answer,expectedcalls,_=child.reference(wanted,c)
 ws=window[:]
 if control=='seventh-argument':ws[(CALL+4-WINDOW)//4]=0xafa00018
 if control=='matrix-stride':i=ws.index(0x00197180);ws[i]=0x00197140
 if control=='limit-reserve':i=ws.index(0x2719ffd8);ws[i]=0x2719ffec
 connected={child.ENTRY+4*i:w for i,w in enumerate(words)};m=child.Oracle(ws,c,initial,entry=WINDOW,connected=connected,args=());m.r[2]=ACTOR;m.r[30]=QUOTA;m.r[21]=out;m.condition=skip;m.control=control;m.before=m.r[:];m.before_f=m.f[:];m.saved_f=m.f[:];m.code=Code(m.code,m);m.code.ends=(SUCCESS,REJECT,SKIP)
 record=m.record_call;hook=m.hook
 def record_call(t):
  if t in(PRIOR,child.ENTRY):
   a=tuple(map(child.U,m.arguments(6 if t==PRIOR else 7)));expected=(3,child.U(-2),230,out,matrices[c.matrix],child.U(limit-20))if t==PRIOR else child.arguments(c);assert a==expected,('Caller argument word',t,a,expected)
   m.calls.append((t,a));m.events.append(('CALL',t,a))
  else:record(t)
 def provider(t):
  if t!=PRIOR:return hook(t)
  child.put(m.memory,ACTOR+20,floatword(c.x+(.5 if c.x>=0 else-.5)));child.put(m.memory,ACTOR+28,floatword(c.z+(.5 if c.z>=0 else-.5)));child.put(m.memory,QUOTA,c.limit-6)
  for i in range(4):child.put(m.memory,m.r[29]+i*4,0xb5000000+i)
  for r in(1,2,3,*range(4,16),24,25):m.r[r]=0xa5000000+r
  m.f[:20]=[0xa5000000+i for i in range(20)];m.hi,m.lo=0xa5000010,0xa5000011;m.r[2]=child.U(c.out_count)
 m.record_call=record_call;m.hook=provider
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('Caller did not stop at a scoped boundary')
 if skip:assert m.boundary==SKIP and not m.calls and child.public(m.memory)==child.public(initial);return m
 assert m.boundary==(SUCCESS if answer else REJECT)and m.r[2]==answer and child.read(m.memory,home+0x130)==answer,(c,m.boundary,answer,m.r[2])
 assert child.public(m.memory)==child.public(wanted)
 assert m.calls[2:]==expectedcalls and m.calls[1]==(child.ENTRY,child.arguments(c))
 assert all(m.r[i]==m.before[i]for i in(16,18,19,20,21,22,23))and m.r[17]==matrices[c.matrix]and m.r[29]==home and m.r[30]==ACTOR
 return m

def wrapper_test():
 words=list(struct.unpack('>8I',(O/'func_1510F800-original.bin').read_bytes()));seen=set()
 for mutation,phase in itertools.product(range(8),(0,8)):
  c=child.cases.Case(mutation=mutation,phase=phase);initial=child.fixture(c);wanted=dict(initial);child.effect(wanted,c,1,(2,));m=child.Oracle(words,c,initial,entry=child.CONTEXT_CALL,args=(2,))
  def record(t):assert t==SET_CONTEXT and tuple(m.arguments(1))==(2,);m.calls.append((t,(2,)));m.events.append(('CALL',t,(2,)))
  hook=m.hook;m.record_call=record
  def provider(t):assert t==SET_CONTEXT;hook(child.CONTEXT_CALL)
  m.hook=provider;m.run();assert child.public(m.memory)==child.public(wanted)and m.r[2]==0x87654321;seen.update(m.visits)
 assert {child.CONTEXT_CALL+4*i for i in range(8)}<=seen
 return dict(fixtures=16,original_words=8,all_words_executed=True,actual_A0_forwarding_qualified=True,large_setter_opaque=True)

def main():
 target_packet.prepare()
 abi=json.loads((O/'ABI.json').read_bytes());window=list(struct.unpack('>45I',(O/'original-caller-window.bin').read_bytes()));routes=child.streams();rows=[];seen=set()
 for before,after,pattern,mutation,matrix,phase in itertools.product((0,-1,2),(0,2,8),(0,1,2,3,5,8,15),(0,3,7),(0,1),(0,8)):
  i=len(rows);rows.append(child.cases.Case(x=(0,10,-10,32767,-32768)[i%5],z=(10,-10,0)[i%3],half=230,before=before,after=after,pattern=pattern,mutation=mutation,matrix=matrix,phase=phase,realm=i%3,bank=i%2,out_count=(0,1,7)[i%3],delta=(-1,0,3)[i%3],limit=(80,96,112)[i%3],seed=i,caller=1))
 for c in rows:
  models=[run(window,ws,c)for _,ws in routes];assert all(child.state(m)==child.state(models[0])and m.boundary==models[0].boundary for m in models[1:]);seen.update(models[0].visits)
 for _,ws in routes:run(window,ws,child.cases.Case(caller=1),skip=True)
 controls=[];base=child.cases.Case(before=2,after=2,pattern=5,matrix=1,out_count=1,delta=3,caller=1)
 for label in ('seventh-argument','matrix-stride','limit-reserve','return'):
  try:run(window,routes[0][1],base,label)
  except AssertionError:controls.append(label)
  else:raise AssertionError(('Ineffective caller control',label))
 window_seen={i for i in range(45)if WINDOW+4*i in seen};child_seen={i for i in range(127)if child.ENTRY+4*i in seen};assert len(window_seen)==45 and child_seen==child.CFG(routes[0][1]),(len(window_seen),sorted(child.CFG(routes[0][1])-child_seen))
 q=dict(original_parent_words_pinned=abi['original_parent_words'],original_window_words=45,original_window_words_executed=45,child_reachable_words_executed=len(child_seen),caller_cases=len(rows),connected_executions=4*len(rows),seven_original_argument_words_qualified=True,matrix_stride64_and_limit_stride20_qualified=True,caller_consumes_count_and_stores_result=True,pre_provider_mutation_and_post_provider_reload_qualified=True,effective_controls=controls,original_context_wrapper=wrapper_test(),complete_original_parent_qualified=False,provider_boundaries_opaque=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
