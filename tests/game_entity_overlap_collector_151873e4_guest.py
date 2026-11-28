"""Original/raw/both-padder integer machines, sparse aliases and exact fault cuts."""
from pathlib import Path
from tools.experiments import game_entity_overlap_collector_151873e4_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_entity_overlap_collector_151873e4_reference as cases
from tools.experiments import game_entity_overlap_collector_151873e4_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U,S,H=cases.U,cases.S,cases.H
ENTRY=objects.ENTRY;COUNT=0x800dbef0;ENTITYPTR=0x800dbef4;LIST=0x800d37e0;CONTEXT=0x800dbe3c;COPIED=0x800d3690;PUBLISHED=0x800df0e4;BOUNDS=(0x800df0e8,0x800df0ec,0x800df0f0,0x800df0f4)
CONTEXT_CALL,COLLECT,APPEND=0x1510f800,0x150a44f0,0x150a5e44

def pointers(c):
 base=(0x30000,0x80040000,0xfffff000)[c.realm];banks=[U(base),U(base+0x2000)]
 if c.alias==1:banks[c.bank]=LIST-176
 elif c.alias==2:banks[c.bank]=BOUNDS[0]-16
 elif c.alias==3:banks[c.bank]=COUNT-16
 elif c.alias==5:banks[c.bank]=ENTITYPTR-16
 vertex=U(base+0x4000);out=LIST if c.alias==4 else U(vertex+160)
 matrices=(0x800df0f8,0x800df138)if c.caller else(U(base+0x6000),U(base+0x6040))
 return banks,vertex,out,matrices,U(vertex+20*c.limit)

def write_record(m,p,v):
 x,z,w,d,flags,disabled=v
 for off,n,size in((16,x,2),(20,z,2),(80,w,2),(82,d,2),(79,flags,1),(110,disabled,1)):put(m,U(p+off),n,size)

def fixture(c):
 m={U(STACK+c.phase+i):(i*17+c.seed+0xa5)&255 for i in range(-2048,4096)};banks,vertex,out,matrices,limit=pointers(c)
 for b,p in enumerate(banks):
  m.update({U(p+i):(i*29+c.seed+0x5a+b)&255 for i in range(-32,2720)})
  for i in range(16):write_record(m,U(p+i*160),cases.record(c,b,i))
 for p,n in((vertex,2560),(LIST-128,896),(matrices[0],128)):
  for i in range(n):m.setdefault(U(p+i),(i*13+c.seed+0x33)&255)
 for i in range(32):put(m,LIST+i*2,H(0x5500+i+c.seed),2)
 for p,v in((COUNT,c.before),(ENTITYPTR,banks[0]),(CONTEXT,0x13570000^c.seed),(COPIED,0x24680000^c.seed),(PUBLISHED,0x35790000^c.seed)):put(m,p,U(v))
 for i,p in enumerate(BOUNDS):put(m,p,c.seed^(0x11000000+i*4))
 home=STACK+c.phase
 for i,v in enumerate((matrices[c.matrix],limit,c.out_count)):put(m,home+16+4*i,U(v))
 return m

def arguments(c):
 _,_,out,matrices,limit=pointers(c);return tuple(map(U,(c.x,c.z,c.half,out,matrices[c.matrix],limit,c.out_count)))

def home_effect(m,c,stage):
 if c.alias!=stage+5:return
 home=STACK+c.phase;banks,vertex,out,matrices,limit=pointers(c)
 if stage==1:
  for off,v in((4,-2),(8,230),(12,U(out+40)),(16,matrices[1-c.matrix]),(20,U(limit-20)),(24,-2)):put(m,home+off,U(v))
 elif stage==2:
  for off,v in((16,matrices[1-c.matrix]),(20,U(limit-20)),(24,-1)):put(m,home+off,U(v))
 else:
  put(m,home+12,U(read(m,home+12)+20));put(m,home+24,7)

def effect(m,c,stage,args):
 banks,vertex,out,matrices,limit=pointers(c);home=STACK+c.phase
 if stage==1:
  put(m,COUNT,U(c.after));put(m,ENTITYPTR,banks[c.bank])
  if c.mutation&1:write_record(m,banks[c.bank],cases.record(c,c.bank,0,True));put(m,CONTEXT,U(0xa1000000^c.seed))
 elif stage==2:
  n=U(args[0])
  if c.mutation&2:
   put(m,CONTEXT,U(0xb2000000^c.seed));put(m,COUNT,U(-7));put(m,LIST,H(read(m,LIST,2)^0x4000),2)
   for i in range(4):m[U(matrices[c.matrix]+i)]=0xa0+i
  if c.mutation&4:
   for i,p in enumerate(BOUNDS):put(m,p,0x76543210+i)
   put(m,ENTITYPTR,banks[1-c.bank]);put(m,U(banks[1-c.bank]+160+20),-123,2)
 else:
  for i in range(20):m[U(args[1]+i)]=(c.seed+i*7+0xa0)&255
  if c.mutation&4:put(m,CONTEXT,U(0xc3000000^c.seed));put(m,PUBLISHED,0x51415141)
  if c.mutation&4:
   # The provider knows the selected list count as published on entry.
   n=effect.selected_count;put(m,LIST+n*2,-12345,2)
 home_effect(m,c,stage)

def reference(initial,c):
 m=dict(initial);home=STACK+c.phase;args=arguments(c);calls=[];chosen=[]
 if read(m,COUNT)==0:return m,U(c.out_count),calls,chosen
 # The target spills these original argument registers before calling context.
 for off,v in((4,args[1]),(8,args[2]),(12,args[3])):put(m,home+off,v)
 calls.append((CONTEXT_CALL,(2,)));effect(m,c,1,(2,))
 z,half,out,count=read(m,home+4),read(m,home+8),read(m,home+12),read(m,home+24);out=U(out+count*20);put(m,home+12,out)
 for p,v in zip(BOUNDS,(U(args[0]-half),U(args[0]+half),U(z-half),U(z+half))):put(m,p,v)
 length=S(read(m,COUNT));base=read(m,ENTITYPTR)
 assert -7<=length<=16,('Fixture count escaped backing',c,length)
 for i in range(max(0,length)):
  p=U(base+i*160)
  if read(m,U(p+110),1)or read(m,U(p+79),1)&96:continue
  r=max(read(m,U(p+80),2),read(m,U(p+82),2));x,z=H(read(m,U(p+16),2)),H(read(m,U(p+20),2))
  if x-r<=S(read(m,BOUNDS[1]))and S(read(m,BOUNDS[0]))<=x+r and z-r<=S(read(m,BOUNDS[3]))and S(read(m,BOUNDS[2]))<=z+r:
   put(m,LIST+2*len(chosen),i,2);chosen.append(i)
 if chosen:
  a=(len(chosen),LIST,0);calls.append((COLLECT,a));put(m,home+24,count);effect(m,c,2,a)
  put(m,COPIED,read(m,CONTEXT));put(m,PUBLISHED,len(chosen));a=(LIST,read(m,home+12),read(m,home+16),read(m,home+20));calls.append((APPEND,a));effect.selected_count=len(chosen);effect(m,c,3,a)
  result=U(a[1]+c.delta*20);difference=S(U(result-read(m,home+12)));quotient=(abs(difference)//20)*(-1 if difference<0 else 1);count=U(read(m,home+24)+quotient)
 return m,count,calls,chosen

def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+4104}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,args=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=arguments(c)if args is None else args,connected=connected);self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False;self.selected_count=0
 def execute(self,w):
  old=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=old
 def record_call(self,t):
  counts={CONTEXT_CALL:1,COLLECT:3,APPEND:4};assert t in counts,hex(t);a=tuple(map(U,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==COLLECT:self.selected_count=a[0]
 def hook(self,t):
  stage={CONTEXT_CALL:1,COLLECT:2,APPEND:3}[t];a=self.calls[-1][1];effect.selected_count=self.selected_count;effect(self.memory,self.case,stage,a)
  for i in range(4):put(self.memory,self.r[29]+i*4,0xb5000000+i)
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(a[1]+self.case.delta*20)if t==APPEND else 0x87654321

def streams():
 out=[('retail',list(struct.unpack_from('>127I',objects.prior.sections(O/'original-linked.elf')['.text'][1])))]
 for label,path in(('raw','selected-owner.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):out.append((label,objects.bound(O/path)))
 assert all(ws==out[0][1]for _,ws in out);return out
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of,m.all_accesses
def CFG(words):
 todo=[0];seen=set();starts=set()
 while todo:
  i=todo.pop()
  if i in starts:continue
  assert 0<=i<len(words);starts.add(i);seen.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==0 and fn==8:assert rs==31;seen.add(i+1);continue
  if op==3:seen.add(i+1);todo.append(i+2);continue
  if op in(4,5,6,7,20,21,22,23):
   seen.add(i+1);target=i+1+(((w&65535)^32768)-32768)
   if op in(4,20)and rs==rt:todo.append(target)
   elif op in(5,21)and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op!=2;todo.append(i+1)
 return seen
def corpus():
 rows=[replace(c,phase=i%2*8,realm=i%3)for i,c in enumerate(cases.corpus()[::4])]
 for alias,p,phase,realm in itertools.product(range(1,9),(0,1,2,3,4,5,8,15),(0,8),range(3)):
  rows.append(cases.Case(half=230,before=2,after=2,pattern=p,mutation=0 if alias in(3,5)else p%8,bank=0,out_count=1,delta=3,matrix=1,phase=phase,realm=realm,alias=alias,seed=len(rows)))
 return rows
def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];seen=set();rows=corpus();faults=0
 for i,c in enumerate(rows):
  initial=fixture(c);wanted,answer,calls,chosen=reference(initial,c);models=[Oracle(ws,c,initial).run()for _,ws in routes]
  for(label,_),m in zip(routes,models):
   assert public(m.memory)==public(wanted)and m.r[2]==answer and m.calls==calls,(i,c,label,hex(m.r[2]),answer,m.calls,calls)
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];seen.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]),('literal-state',i,c)
  if c.alias==0:assert chosen==cases.selected(c)and answer==cases.expected(c)['answer'],('independent fixture agreement',i,c)
 for alias,pattern,phase in itertools.product((0,1,2,3,4,5,6,7,8),(0,1,2,5),(0,8)):
  c=cases.Case(before=2,after=2,pattern=pattern,half=230,mutation=0 if alias in(3,5)else 7,alias=alias,phase=phase);total=Oracle(words,c).run().all_accesses
  for cut in range(total):
   stopped=[]
   for _,ws in routes:
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('access cut did not fire')
    stopped.append(m)
   assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 visited={(p-ENTRY)//4 for p in seen if ENTRY<=p<ENTRY+508};reachable=CFG(words);assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 controls={};stride=next(i for i,w in enumerate(words)if w==0x250800a0);mask=words.index(0x31f80060);width=words.index(0x94450050);ret=words.index(0x01b96821)
 for label,index,value in(('wrong-entity-stride',stride,0x250800a4),('wrong-flag-mask',mask,0x31f80020),('signed-width-load',width,0x84450050),('lost-initial-count',ret,0x03206825)):
  bad=words[:];bad[index]=value
  for c in rows[:512]:
   initial=fixture(c);wanted,answer,calls,_=reference(initial,c)
   try:m=Oracle(bad,c,initial).run()
   except AssertionError:controls[label]=index;break
   if public(m.memory)!=public(wanted)or m.r[2]!=answer or m.calls!=calls:controls[label]=index;break
  else:raise AssertionError(('Ineffective machine control',label))
 q=dict(cases=len(rows),streams=4,executions=4*len(rows),retail_words=127,reachable_words=len(reachable),unreachable_word_indices=sorted(set(range(127))-reachable),all_CFG_reachable_words_executed=True,literal_complete_normal_states_equal=True,literal_fault_prefix_states_equal=True,access_fault_quadruples=faults,alias_modes=9,guest_only_alias_cases=sum(c.alias!=0 for c in rows),sparse_pointer_domains=3,stack_phases=2,provider_boundaries_opaque=True,native_private_or_invalid_typed_aliases_claimed=False,effective_semantic_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
