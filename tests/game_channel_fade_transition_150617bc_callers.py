"""Original 105-word actor updater connected to the complete 108-word child."""
from pathlib import Path
from tools.experiments import game_channel_fade_transition_150617bc_packet as target_packet
from dataclasses import replace
import hashlib,itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_channel_fade_transition_150617bc_guest as child
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
PARENT=0x150619a8;POOL=0x800cc2d0;OTHER=0x50000;CLASSIFY=0x150623f4;LOOKUP=0x15083e90
def pin():
 s=(B/'conker/asm/nonmatchings/game_83300/func_150619A8.s').read_text();rows=[tuple(int(v,16)for v in q)for q in re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',s)]
 assert len(rows)==105 and rows[0][1]==PARENT
 blob=struct.pack('>105I',*[w for _,_,w in rows]);rom=R/'conker/conker.us.bin';fp=json.loads((B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom.read_bytes()).hexdigest()==fp['inputs']['conker/conker.us.bin'];assert rom.read_bytes()[rows[0][0]:rows[-1][0]+4]==blob
 return[w for _,_,w in rows],hashlib.sha256(blob).hexdigest()
def fixture(c,pattern):
 m=child.fixture(c)
 for i in range(25*0x32c):m[POOL+i]=(i*17+c.seed*13+0x5a)&255
 for i in range(0x32c):m[OTHER+i]=(i*13+pattern)&255
 for slot in range(25):
  a=POOL+slot*0x32c;active=(pattern!=0 and(pattern!=1 or slot==0)and(pattern!=2 or slot&1))
  child.put(m,a,int(active));m[a+7]=slot%3*4;m[a+8]=8;m[a+9]=32;m[a+10]=(5,6,1,0)[slot%4];m[a+15]=(slot*37)&255;m[a+0x2fd]=slot%3
  for i in range(4):m[a+11+i]=(slot*11+i*53)&255;m[a+0x20b+i]=(slot+i)%5
 m[OTHER+0x2fa]=pattern&1
 return m
def result623(slot,pattern):return(slot+pattern)%3==0
def result83(identifier,pattern):return OTHER if(identifier+pattern)&1 else 0
def reference(initial,c,pattern):
 m=dict(initial);calls=[];pending=[]
 for slot in range(25):
  a=POOL+slot*0x32c
  if not child.read(m,a):continue
  if m[a+0x2fd]:m[a+0x2fd]-=1
  calls.append((child.ENTRY,(a,)));m,_,nested=child.reference(m,replace(c,actor_at=a));calls+=nested
  calls.append((CLASSIFY,(a,)))
  if result623(slot,pattern):m[a+0x2fa]|=1
  else:
   m[a+0x2fa]&=254
   if any(m[a+0x20b+i]for i in range(4)):pending.append(slot)
 for slot in pending:
  a=POOL+slot*0x32c
  for i in range(4):
   value=m[a+0x20b+i]
   if value:
    calls.append((LOOKUP,(value,)));found=result83(value,pattern)
    if found and m[found+0x2fa]&1:m[a+0x2fa]|=1;break
 return child.public(m,c),calls
class PoisonCode(TrackedCode):
 def __getitem__(self,pc):
  if pc==0x15061a08:self.owner.r[2]=self.owner.poison;self.owner.poisoned+=1
  return super().__getitem__(pc)
class Connected(child.Oracle):
 def __init__(self,parent,words,c,memory,pattern,poison):
  super().__init__(parent,c,memory,entry=PARENT,connected=dict(zip(range(child.ENTRY,child.ENTRY+432,4),words)),arguments=(0x12345678,))
  self.pattern=pattern;self.poison=poison;self.poisoned=0
  self.code=PoisonCode(self.code,self)
 def record_call(self,t):
  super().record_call(t)if t!=LOOKUP else self.lookup_record(t)
  if t==child.ENTRY:self.case=replace(self.case,actor_at=self.calls[-1][1][0])
 def lookup_record(self,t):
  args=tuple(map(child.u32,self.arguments(1)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  if t==child.HELPER:return super().hook(t)
  assert t in(CLASSIFY,LOOKUP)
  args=self.calls[-1][1]
  answer=int(result623((args[0]-POOL)//0x32c,self.pattern))if t==CLASSIFY else result83(args[0],self.pattern)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=child.u32(0xa5000000+self.case.seed*0x10203+reg)
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=answer
def main():
 target_packet.prepare()
 parent,sha=pin();progs=child.streams();runs=0;cases=0;seen=set();child_seen=set();poisons=(0,0xffffffff,0x76543210)
 for pattern,mutation,count,phase in itertools.product(range(4),(0,3),(-1,3),(0,8)):
  c=child.Case(mutation=mutation,count=count,phase=phase,seed=pattern);initial=fixture(c,pattern);want,calls=reference(initial,c,pattern)
  for poison in poisons:
   models=[]
   for name,words in progs:
    m=Connected(parent,words,c,initial,pattern,poison);m.run();assert(child.public(m.memory,c),m.calls)==(want,calls),(pattern,mutation,count,phase,name,'parent model')
    assert m.poisoned==sum(t==child.ENTRY for t,_ in calls),(pattern,'poison count')
    seen.update(m.visits);child_seen.update(pc for pc in m.visits if child.ENTRY<=pc<child.ENTRY+432);models.append(m);runs+=1
   assert all(child.state(m)==child.state(models[0])for m in models[1:]),(pattern,mutation,poison,'terminal state')
  cases+=1
 controls=[];c=child.Case(count=3);initial=fixture(c,1);want,calls=reference(initial,c,1)
 for label,index,value in(('wrong-child-argument',parent.index(0x02002025),0x02202025),('consume-child-V0',(0x15061a0c-PARENT)//4,0x00402025)):
  bad=parent[:];bad[index]=value
  try:m=Connected(bad,progs[0][1],c,initial,1,0);m.run();badresult=(child.public(m.memory,c),m.calls)
  except(AssertionError,KeyError):pass
  else:assert badresult!=(want,calls),label
  controls.append(label)
 q=dict(original_parent_words_pinned=105,parent_sha256=sha,complete_original_parent_connected=True,parent_words_executed=sum(PARENT+4*i in seen for i in range(105)),child_body_words=108,child_words_executed=len(child_seen),parent_cases=cases,connected_runs=runs,streams=4,return_poisons=3,original_child_one_word_owner_argument=True,parent_ignores_child_V0_before_independent_classifier_call=True,original_25_actor_loop_and_pending_four_link_loop=True,independent_public_memory_and_calls_equal=True,all_complete_terminal_states_equal=True,opaque_classifier_and_lookup_models_bounded=True,effective_controls=controls,no_helper_matching_credit=True,no_whole_program_or_hardware_acceptance=True,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
