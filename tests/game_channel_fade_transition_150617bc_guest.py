"""Complete MIPS fade routine, byte model, callback clobbers, aliases and cuts."""
from pathlib import Path
from tools.experiments import game_channel_fade_transition_150617bc_packet as target_packet
from dataclasses import dataclass,replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_channel_fade_transition_150617bc_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150617bc;COUNT=0x80082fa0;GATES=0x800dbff4;HELPER=0x15060f28
u32=lambda n:n&0xffffffff
s32=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
@dataclass(frozen=True)
class Case:
 active:int=1;count:int=3;mask:int=5;level:int=49;current:int=7;target:int=8;step:int=1;mode:int=6;gate:int=0;mutation:int=0;realm:int=0;alias:int=0;phase:int=0;seed:int=0;actor_at:int=0
def owner(c):return u32(c.actor_at or(COUNT-13 if c.alias==1 else GATES-11 if c.alias==2 else(0x30000,0x8001fff0,0xfffca000)[c.realm]))
def fixture(c):
 a=owner(c);m={}
 for base,n in((STACK+c.phase-512,1024),(a-16,0x350),(COUNT-16,48),(GATES-16,48)):
  for i in range(n):m[u32(base+i)]=(i*17+c.seed*13+0x5a)&255
 put(m,a,c.active)
 for off,v in((7,c.current),(8,c.target),(9,c.step),(10,c.mode),(15,c.mask)):m[u32(a+off)]=v&255
 for i in range(4):m[u32(a+11+i)]=(c.level+i*53)&255
 put(m,COUNT,c.count)
 for i in range(4):m[GATES+i]=c.gate&255
 return m
def effect(m,c):
 a=owner(c)
 if c.mutation&1:
  for off,v in((7,0xa3),(8,0x51),(10,0xc7)):m[u32(a+off)]=v
 if c.mutation&2:
  put(m,a,0);m[u32(a+11)]^=0x5a;put(m,COUNT,0xffffffff);put(m,GATES,0xa5b6c7d8)
def reference(initial,c,cached_bound=False,quiet=False):
 m=dict(initial);trace=[];calls=[];a=owner(c)
 def get(p,n):
  p=u32(p);v=int.from_bytes(bytes(m[u32(p+i)]for i in range(n)),'big');trace.append(('R',p,n,v));return v
 def store(p,v,n):
  p=u32(p);put(m,p,v,n);trace.append(('W',p,n,v&((1<<(8*n))-1)))
 if get(a,4):
  limit=s32(get(COUNT,4));slot=0;mask=1
  while slot<=limit:
   assert slot<32,('Unbounded fixture',c,limit)
   selected=get(a+15,1)&mask;mask=u32(mask<<1);level=get(a+11+slot,1)
   if(selected and level>0)or(not selected and level<255):
    flag=get(GATES+slot,1);value=(0 if flag else max(level-50,0))if selected else(255 if flag else min(level+50,255))
    store(a+11+slot,value,1)
    if not cached_bound:limit=s32(get(COUNT,4))
   slot+=1
  if get(a+10,1):
   target=get(a+8,1);current=get(a+7,1)
   if current!=target:
    step=get(a+9,1);value=min(current+step,target)if current<target else max(current-step,target);store(a+7,value,1);target=get(a+8,1);current=value&255
   if current==target:
    mode=get(a+10,1)
    if mode in(5,6):
     calls.append((HELPER,(a,1 if mode==6 else 2)))
     if not quiet:effect(m,c)
    else:store(a+10,0,1)
 return m,trace,calls
def public(m,c):return{a:v for a,v in m.items()if not STACK+c.phase-512<=a<STACK+c.phase+512}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,arguments=None):
  self.before=[]
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(owner(c),)if arguments is None else arguments,connected=connected)
  for reg in range(1,32):
   if reg not in(4,5,6,7,29,31):self.r[reg]=u32(0x87654321+reg*0x1020304+c.seed*0x3157)
  self.f[:]=[u32(0x7fc00000+i*0x1234567+c.seed)for i in range(32)]
  self.fcsr=u32(0x1000000+c.seed);self.condition=bool(c.seed&1);self.hi=0x87654321;self.lo=0x12345678;self.saved_f=self.f[20:]
  self.before=self.r[:];self.before_f=self.f[:];self.before_control=self.hi,self.lo,self.fcsr,self.condition
 def get(self,p,n):
  if getattr(self,'own_instruction',False):assert all(u32(p+i)in self.memory for i in range(n)),('unmapped read',hex(p),n,self.case)
  return super().get(p,n)
 def put(self,p,v,n):
  if getattr(self,'own_instruction',False):assert all(u32(p+i)in self.memory for i in range(n)),('unmapped write',hex(p),n,self.case)
  return super().put(p,v,n)
 def record_call(self,target):
  assert target in(HELPER,ENTRY,0x150623f4),hex(target)
  args=tuple(map(u32,self.arguments(2 if target==HELPER else 1)));self.calls.append((target,args));self.events.append(('CALL',target,args))
 def hook(self,target):
  assert target==HELPER,hex(target);effect(self.memory,self.case)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=u32(0xa5000000+self.case.seed*0x10203+reg)
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.current_pc,m.delay_of,m.calls,m.events,m.trace
def streams():
 paths=[('retail',O/'original-target.o'),('raw',O/'selected-owner.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')]
 result=[]
 for name,p in paths:
  b,refs=payload(p,'func_150617BC');result.append((name,bound_blob(b,refs,objects.symbols(refs))))
 return result
def reachable(words):
 todo=[(0,None)];seen=set();indices=set()
 while todo:
  i,pending=todo.pop()
  if i==-1 or(i,pending)in seen:continue
  assert 0<=i<len(words);seen.add((i,pending));indices.add(i)
  w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
  if pending is not None:todo.append((pending,None));continue
  if op==0 and w&63==8:assert rs==31;todo.append((i+1,-1))
  elif op==3:todo.append((i+1,i+2))
  elif op in(1,4,5,6,7,20,21,22,23):
   target=i+1+(((w&65535)^32768)-32768);likely=op in(20,21,22,23)or(op==1 and rt in(2,3))
   if op in(4,20)and rs==rt:todo.append((i+1,target))
   elif op in(5,21)and rs==rt:todo.append((i+2,None)if likely else(i+1,i+2))
   else:todo.extend(((i+1,target),(i+2,None)if likely else(i+1,i+2)))
  else:todo.append((i+1,None))
 return indices
def corpus():
 rows=[]
 for byte in range(256):
  rows.extend((Case(level=byte,gate=byte,mask=byte,mode=byte,current=byte,target=255-byte,step=byte,mutation=byte&3,realm=byte%3),Case(count=byte%5-1,mask=byte,level=byte,gate=0,mode=5,current=byte,target=0,step=255,mutation=3)))
 edge=(0,1,7,8,49,50,51,205,206,254,255)
 for current,target,step,mode in itertools.product(edge,edge,(0,1,8,32,255),(0,1,5,6,255)):
  rows.append(Case(current=current,target=target,step=step,mode=mode,mask=(current*17+target)&255,level=(current+target)&255,gate=255 if step&1 else 0,mutation=3,phase=(target&1)*8,realm=current%3))
 for active,count,gate,alias in itertools.product((0,1,0x80000000),(0,1,3,-1,-0x80000000),(0,255),(0,1,2)):
  # The count-byte alias is a bounded guest probe: instant gates make the
  # overwritten high byte negative. A non-instant positive high byte would
  # deliberately grow the loop beyond the mapped actor/gate fixture.
  if alias==1 and(count<0 or(gate==0 and count>=2)):continue
  rows.append(Case(active=active,count=count,gate=gate,alias=alias,mask=0,mode=6,current=1,target=0,step=255,mutation=3))
 # Exercise both clamp directions and complete all static return/delay words.
 rows.extend(Case(mask=mask,level=level,gate=gate,mode=mode,current=8,target=8)for mask,level,gate,mode in itertools.product((0,255),(0,1,49,50,205,206,254,255),(0,1),(0,1,5,6)))
 return rows
def main():
 target_packet.prepare()
 progs=streams();rows=corpus();visits={n:set()for n,_ in progs}
 for i,c in enumerate(rows):
  initial=fixture(c);want,trace,calls=reference(initial,c);models=[]
  for name,words in progs:
   m=Oracle(words,c,initial);m.run();assert public(m.memory,c)==public(want,c)and m.calls==calls,(i,c,name,'public/calls')
   real_trace=[e for e in m.trace if not STACK+c.phase-512<=e[1]<STACK+c.phase+512]
   assert real_trace==trace,(i,c,name,real_trace,trace)
   assert all(m.r[r]==m.before[r]for r in(*range(16,24),26,27,28,29,30,31)),(i,name,'saved ABI')
   assert m.f[20:]==m.before_f[20:]and(m.fcsr,m.condition)==m.before_control[2:]
   models.append(m);visits[name].update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]),(i,c,'complete terminal states')
  if i%512==0:print(json.dumps(dict(guest_cases=i+1,total=len(rows))),flush=True)
 cuts=0
 for c in(Case(active=0),Case(count=-1),Case(count=0,gate=255),Case(mask=255,level=1,mode=1,current=8,target=8),Case(alias=1,gate=255),Case(alias=2,mutation=3)):
  full=Oracle(progs[0][1],c);full.run()
  for cut in range(full.all_accesses):
   models=[]
   for name,words in(progs[0],progs[2],progs[3]):
    m=Oracle(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Missing access cut',cut))
    models.append(m)
   assert all(state(m)==state(models[0])for m in models[1:]),(c,cut);cuts+=1
 executed={};dead={}
 for name,words in progs:
  possible=reachable(words);assert set(range(108))-possible=={75,95},(name,possible)
  actual={i for i in range(108)if ENTRY+4*i in visits[name]};assert actual==possible,(name,sorted(possible-actual))
  executed[name]=len(actual);dead[name]=[75,95]
 # This alias makes the freshly stored byte flip the bound's sign mid-loop.
 c=Case(alias=1,gate=255,mode=0);initial=fixture(c);good=reference(initial,c)[0];bad=reference(initial,c,cached_bound=True)[0];assert good!=bad
 result=dict(cases_per_stream=len(rows),streams=4,guest_runs=len(rows)*4,body_words=108,executed_words=executed,unreachable_word_indices=dead,all_CFG_reachable_words_executed=True,normalized_fault_triples=cuts,independent_public_bytes_ordered_trace_and_call_arguments=True,all_terminal_registers_memory_and_machine_V0_equal=True,all256_channel_gate_mask_mode_and_step_bytes=True,negative_and_INT_MIN_view_bound=True,high_bit_pointer_domains=3,global_bound_and_gate_aliases_guest_only=True,effective_cached_bound_alias_control=True,raw_literal_fault_PC_or_full_scratch_state_parity_claimed=False,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'guest.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True);return result
if __name__=='__main__':main()
