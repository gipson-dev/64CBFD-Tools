"""Complete original826-word caller on the target's actual type5 command path."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.tests import game_sequence_time_bracket_15023de0_semantics as g
DRAW=0x1517ee40;PALETTE=0x80084110;COMMAND=0xa0000;CALLER=0x15029bb8
@dataclass(frozen=True)
class Case(g.Case):
 active:int=1;mode:int=0
def fixture(c):
 m=g.fixture(c);m.update({COMMAND+i:0 for i in range(16)});m.update({PALETTE+i:(i*17+11)&255 for i in range(-384,384)});m.update({0x800c3c80+i:(i*13+0x6a)&255 for i in range(48)})
 m[COMMAND]=5;g.put(m,COMMAND+2,1,2);m[COMMAND+4]=1;m[COMMAND+5]=c.seed%3;g.put(m,COMMAND+6,c.mode,2)
 for i in range(4,65):
  at=g.DATA+i*8
  if m[at]:g.put(m,at+2,1,2)
  m[at+4]=0;m[at+5]=(i+c.seed)%3;g.put(m,at+6,c.mode,2)
 return m
def body():
 meta=json.loads((p.O/'original-callers.json').read_bytes());assert len(meta)==1 and meta[0]['words']==826
 blob=(p.O/'original-caller-func_15029BB8.bin').read_bytes();assert p.hashlib.sha256(blob).hexdigest()==meta[0]['SHA256'];return list(struct.unpack('>826I',blob))
class Machine(g.Machine):
 def __init__(self,c,target):
  self.case=c;self.target_args=[];self.target_sites=[];self.model=target is None
  code=dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target)) if target is not None else {}
  super().__init__(body(),c,initial=fixture(c),entry=CALLER,connected=code,args=(COMMAND,c.index,0,0,c.slot,0,0,0,0,c.active))
  self.caller_home=g.STACK+c.phase;self.target_home=self.caller_home-208
 def record_call(self,target):
  assert target in (g.ENTRY,DRAW),('Unexpected original caller service',hex(target),hex(self.r[31]-8))
  args=tuple(map(g.U,self.arguments(12 if target==g.ENTRY else 6)))
  if target==g.ENTRY:
   self.target_args.append(args);self.target_sites.append(self.r[31]-8)
   expected=(self.target_home+0x7c,self.target_home+0x84,0,self.target_home+0x78,self.case.index,5,1,1,1,0,g.U(self.case.global_time),self.case.slot)
   assert args==expected,('Twelve-word actual call ABI',args,expected)
  self.calls.append((target,args));self.events.append(('CALL',target,args))
 def hook(self,target):
  args=self.calls[-1][1]
  if target==g.ENTRY:
   assert self.model
   c=g.replace(self.case,index=g.S(args[4]),tag=g.S(args[5]),check=g.S(args[6]),value=g.S(args[7]),check4=g.S(args[8]),value4=g.S(args[9]),time=g.S(args[10]),slot=g.S(args[11]))
   g.put(self.memory,self.target_home+4,args[1]);g.put(self.memory,self.target_home+12,args[3])
   expected,_,_=g.reference(self.memory,c,output_override=args[:4]);self.memory.clear();self.memory.update(expected);value=0xdeadbeef
  else:
   for i in range(4):self.put(self.r[29]+4*i,0xa5000000+i,4)
   self.f[:20]=[0xa7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;value=0x1234abcd
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa6000000+reg
  self.r[2]=g.U(value)
def observable(m):
 lo=m.target_home-32;hi=m.target_home
 return ({a:v for a,v in m.memory.items() if not lo<=a<hi},m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_args,m.target_sites)
def literal(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.target_args,m.target_sites
def corpus():
 for i,(slot,index,pattern,time,root,active,phase,mode) in enumerate(itertools.product((0,1),(0,29),(0,1,2,3,4,8),(-32768,0,30,32767),(0,1),(0,1),(0,8),(0,1))):
  yield Case(slot=slot,index=index,pattern=pattern,time=time,global_time=time,root=root,active=active,phase=phase,mode=mode,limit=12,seed=i%7)
def main():
 names=('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o');programs=[g.bound_blob(*p.payload(p.O/name,p.FN),g.SYMS) for name in names]
 corpus_cases=list(corpus());target_entries=colors=0;sites=set();visited=set();before_results=after_results=0
 for i,c in enumerate(corpus_cases):
  model=Machine(c,None).run();runs=[Machine(c,words).run() for words in programs]
  assert all(observable(m)==observable(model) for m in runs),('Original full caller/reference callee',c)
  assert literal(runs[0])==literal(runs[2])==literal(runs[3])
  target_entries+=sum(len(m.target_args) for m in runs);sites.update(runs[0].target_sites);visited.update(at for at in runs[0].visits if CALLER<=at<CALLER+826*4);colors+=sum(t==DRAW for t,_ in runs[0].calls)
  if runs[0].target_args:
   before_results+=bool(g.read(runs[0].memory,runs[0].target_home+0x7c));after_results+=bool(g.read(runs[0].memory,runs[0].target_home+0x84))
  if (i+1)%256==0:print(json.dumps(dict(caller_cases_completed=i+1)),flush=True)
 assert sites=={0x1502a440} and colors and before_results and after_results
 report=dict(function=p.FN,full_original_caller=dict(function='func_15029BB8',words=826),cases=len(corpus_cases),connected_caller_executions=4*len(corpus_cases),reference_callee_caller_executions=len(corpus_cases),target_entries=target_entries,actual_call_sites_exercised=[hex(v) for v in sorted(sites)],all_twelve_arguments_and_published_output_consumer_checked=True,void_return_poisoned_in_reference_and_unused=True,all_memory_except32byte_callee_private_frame_equal=True,complete_literal_guarded_caller_states_equal=True,bounded_color_service_occurrences=colors,before_results=before_results,after_results=after_results,original_caller_words_visited=len(visited),only_target_type5_command_path_qualified=True,other_caller_command_paths_not_executed=True,color_rendering_or_full_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
