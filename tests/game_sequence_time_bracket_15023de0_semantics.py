"""Independent timestamp-bracketing model against complete retail/private C."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15023de0;DATA=0x50000;COUNTS=0x70000;OUTPUT=0x90000
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
SB=lambda n:((n&255)^128)-128
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 slot:int=0;index:int=0;limit:int=8;pattern:int=0;time:int=30;global_time:int=30;tag:int=5;check:int=0;value:int=30;check4:int=0;value4:int=0;root:int=1;optional:int=0;alias:int=0;phase:int=0;seed:int=0

def root_at(c):return U(SYMS['D_800C3688']+c.slot*120+c.index*4)
def current_time_at(c):return U(SYMS['D_800C35B0']+c.slot*4)
def outputs(c):
 before,after,before_time,after_time=OUTPUT,OUTPUT+4,OUTPUT+8,OUTPUT+12
 if c.optional&1:before=0
 if c.optional&2:before_time=0
 if c.alias==1:before=after
 elif c.alias==2:before_time=after_time
 elif c.alias==3:before_time=current_time_at(c)
 elif c.alias==4:after_time=current_time_at(c)
 elif c.alias==5:before=root_at(c)
 elif c.alias==6:after_time=SYMS['D_800C3640']+c.slot*4
 elif c.alias==7:before_time=DATA+4*8
 elif c.alias==8:after_time=DATA+4*8
 elif c.alias==9:before_time=after
 return before,after,before_time,after_time
def arguments(c):return tuple(map(U,(*outputs(c),c.index,c.tag,c.check,c.value,c.check4,c.value4,c.time,c.slot)))

def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-512,512)}
 for base,size in ((0x800c3500,0x500),(DATA,0x300),(COUNTS,128),(OUTPUT,32)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
 for slot in (0,1):
  put(m,SYMS['D_800C35D8']+slot*4,COUNTS+slot*64)
  put(m,SYMS['D_800C3640']+slot*4,U(-100-slot*12345))
  put(m,SYMS['D_800C35B0']+slot*4,U(c.global_time))
 put(m,root_at(c),DATA if c.root else 0);put(m,COUNTS+c.slot*64+c.index*2,c.limit,2)
 for i in range(65):
  tag,delta,value,f4=5,1,30,0
  if c.pattern==1:tag,delta,value=5,0,32767-i
  elif c.pattern==2:tag,delta,value=(0 if i%3==1 else 5),0,(i*23-150)
  elif c.pattern==3:tag,delta,value,f4=(-128,-1,0,1,3,5,127)[i%7],(0,255,1)[i%3],(-32768,32767,-1,0,30)[i%5],(-128,-1,0,127)[i%4]
  elif c.pattern==4:tag,delta,value=(0 if i==5 else 5),0,-32768 if i==5 else 30
  elif c.pattern==5:tag,delta,value=1,255 if i==c.limit else 0,30
  elif c.pattern==6:tag,delta,value,f4=5,255,32767,-128
  elif c.pattern==7:tag,delta,value=0,0,i*11-45
  elif c.pattern==8:tag,delta,value=(0 if i==5 else 5),0,1234 if i==5 else 30
  elif c.pattern==9:tag,delta,value,f4=(5,3,5,1)[i%4],(1,0,0,255)[i%4],(30,-32768,32767,-1)[i%4],i-8
  at=DATA+i*8;m[at]=tag&255;m[at+1]=delta;put(m,at+2,value&65535,2);m[at+4]=f4&255;m[at+5]=(-f4)&255;put(m,at+6,1,2)
 return m

def cases():
 for i,(slot,index,limit,pattern,time,root) in enumerate(itertools.product((0,1),(0,29),(0,4,5,6,8,16),range(10),(-32769,-1,0,30,32767,2147483647),(0,1))):
  yield Case(slot,index,limit,pattern,time,time,root=root,phase=8*(i&1),seed=i%7,optional=i%4)
 for pattern,flag,which in itertools.product(range(10),(-2147483648,-1,0,1,2,2147483647),range(2)):
  for value in (-32768,-128,-1,0,30,127,32767):
   c=Case(pattern=pattern)
   yield replace(c,**({'check':flag,'value':value} if which==0 else {'check4':flag,'value4':value}))
 for pattern,tag in itertools.product(range(10),(-2147483648,-129,-128,-1,0,1,3,5,127,128,2147483647)):yield Case(pattern=pattern,tag=tag)
 for pattern,time,global_time in itertools.product((1,2,4,7,8,9),(-32768,0,30,1234,32767),(-2147483648,-10,30,2147483647)):yield Case(pattern=pattern,time=time,global_time=global_time)
 for alias,pattern,time,root in itertools.product(range(1,10),range(10),(-32768,0,30,32767),(0,1)):yield Case(alias=alias,pattern=pattern,time=time,global_time=0,root=root)
 # Reach the inner later-event store through an enabled, successful filter4.
 # Earlier enabled-filter cases returned through the outer block instead.
 for optional in range(4):yield Case(pattern=1,time=32767,global_time=-32768,check4=1,value4=0,optional=optional)

def public(memory):return {a:v for a,v in memory.items() if not STACK-512<=a<STACK+512}

def reference(initial,c,control=None,output_override=None):
 m=dict(initial);before,after,before_time,after_time=outputs(c) if output_override is None else output_override;iterations=0;inner=False;found_before=found_after=0
 if before:put(m,before,0)
 put(m,after,0)
 if before_time:put(m,before_time,0)
 put(m,after_time,read(m,SYMS['D_800C3640']+c.slot*4))
 base=read(m,root_at(c))
 if not base:return m,found_before,found_after
 def count():return read(m,read(m,SYMS['D_800C35D8']+4*c.slot)+c.index*2,2)
 def difference(at):return S(U(at-read(m,root_at(c))))
 def match(at):
  return SB(m[at])==S(c.tag) and all(S(flag)==0 or S(flag)==1 and S(value)==actual for flag,value,actual in ((c.check,c.value,H(read(m,at+2,2))),(c.check4,c.value4,SB(m[at+4]))))
 def prior(at,time):
  nonlocal found_before
  found_before=at
  if before:put(m,before,at)
  if before_time:put(m,before_time,U(time))
 def following(at,time):
  nonlocal found_after
  found_after=at;put(m,after,at);put(m,after_time,U(time))
 at=U(base+32);limit=count();offset=S(U(at-base));time=H(read(m,base+2,2))
 while U(offset>>3)<limit:
  iterations+=1;assert iterations<150,('Reference loop bound',c)
  delta=m[at+1]
  if delta==0 and SB(m[at])==0:time=H(read(m,at+2,2))
  else:
   if S(c.time)>=time and match(at):prior(at,time)
   if S(c.time)<time and match(at):following(at,time);return m,found_before,found_after
   limit=count();offset=difference(at);delta=m[at+1]
   while delta==0:
    iterations+=1;assert iterations<150,('Reference inner bound',c)
    if SB(m[at])==0:time=H(read(m,at+2,2));break
    offset=S(U(offset+8));at=U(at+8)
    if U(offset>>3)>=limit:delta=m[at+1];break
    inner_time=S(c.time) if control=='cached-time' else S(read(m,current_time_at(c)))
    if inner_time>=time and match(at):
     prior(at,time);limit=count();offset=difference(at)
    elif inner_time<time and match(at):following(at,time);return m,found_before,found_after
    delta=m[at+1]
   time=S(U(time+delta))
  offset=S(U(offset+8));at=U(at+8)
 return m,found_before,found_after

class Machine(FactoryOracle):
 def __init__(self,words,c,entry=ENTRY,initial=None,connected=None,args=None):
  self.c=c
  super().__init__(words,fixture(c) if initial is None else initial,c,entry=entry,s=SYMS,connected=connected,arguments=arguments(c) if args is None else args)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def get(self,a,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,target):raise AssertionError(('Unexpected service in leaf',hex(target)))

def verify(words,c,entry=None):
 m=Machine(words,c,entry=ENTRY if entry is None else entry).run();expected,before,after=reference(m.initial,c)
 if public(m.memory)!=public(expected):raise Mismatch(('public memory',c,[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:12]))
 for out in outputs(c):
  if out:assert read(m.memory,out)==read(expected,out)
 assert all(m.r[i]==m.initial_regs[i] for i in (*range(16,24),28,29,30,31)) and m.f==m.initial_fprs and not m.calls
 return m,(before,after)

def main():
 names=('original-target.o','selected-owner.o');programs=[bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in names]
 assert struct.pack('>212I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(cases());visited=set();before_success=after_success=0;cached_time_controls=0
 for i,c in enumerate(corpus):
  runs=[verify(w,c) for w in programs];visited.update(runs[0][0].visits);before_success+=bool(runs[0][1][0]);after_success+=bool(runs[0][1][1])
  if c.alias==0 and c.global_time!=c.time:
   incorrect,_,_=reference(runs[0][0].initial,c,control='cached-time');cached_time_controls+=public(incorrect)!=public(runs[0][0].memory)
  if (i+1)%512==0:print(json.dumps(dict(semantic_cases_completed=i+1)),flush=True)
 indexes={(at-ENTRY)//4 for at in visited if ENTRY<=at<ENTRY+848}
 assert set(range(212))-indexes=={116,129,169},('Uncovered reachable original words',sorted(set(range(212))-indexes))
 assert before_success and after_success and cached_time_controls
 report=dict(function=p.FN,semantic_cases=len(corpus),executions=len(corpus)*len(programs),streams=list(names),all_public_bytes_and_four_output_cells_equal=True,void_return_register_ignored=True,twelve_word_argument_and_saved_state_checked=True,guest_output_aliases_to_records_globals_and_other_outputs=True,incoming_home_or_private_stack_aliases_not_yet_qualified=True,successful_before_cases=before_success,successful_after_cases=after_success,effective_cached_inner_time_controls=cached_time_controls,original_words_visited=len(indexes),unvisited_original_indices=sorted(set(range(212))-indexes),raw_candidate_words=len(programs[1]),raw_candidate_byte_exact=False,full_private_or_fault_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'semantic-guest-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
