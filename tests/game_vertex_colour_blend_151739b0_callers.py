"""Execute both complete original wrappers and their actual five-word target calls."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests import game_vertex_colour_blend_151739b0_semantics as g
from tools.tests import game_vertex_colour_blend_151739b0_guest as q
LOOKUP=0x151149ac;SECOND_ACTORS=0x42000
@dataclass(frozen=True)
class Case(q.Case):
 caller:int=0;lookup_raw:int=1;lookup_outcome:int=1;lookup_mutation:int=0;group_high_bit:int=0x8000
def fixture(c):
 m=q.fixture(c)
 for actor in range(2):
  for i in range(160):m[SECOND_ACTORS+actor*160+i]=m[g.ACTORS+actor*160+i]
  for pool in (g.ACTORS,SECOND_ACTORS):g.put(m,pool+actor*160+0x54,c.set|c.group_high_bit,2)
 return m
def body(c):
 name=('func_15173C60','func_15173C90')[c.caller];meta=json.loads((p.O/'original-callers.json').read_bytes());row=next(r for r in meta if r['function']==name);blob=(p.O/('original-caller-'+name+'.bin')).read_bytes();assert p.hashlib.sha256(blob).hexdigest()==row['SHA256']
 assert row['words']==(12,28)[c.caller];return int(row['entry'],16),list(struct.unpack('>'+str(row['words'])+'I',blob))
class Machine(q.Machine):
 def __init__(self,c,target,caller=None):
  entry,words=body(c);self.target_args=[];self.target_sites=[];self.model=target is None;self.caller_entry=entry
  code=dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target)) if target is not None else {}
  args=(g.U(c.weight),g.U(c.selector),g.U(c.lookup_raw)) if c.caller else (g.U(c.weight),g.U(c.selector))
  super().__init__(words if caller is None else caller,c,entry=entry,initial=fixture(c),args=args,connected=code)
  self.target_home=g.STACK+c.phase-32
 def record_call(self,target):
  assert target in (g.ENTRY,LOOKUP)
  args=tuple(map(g.U,self.arguments(5 if target==g.ENTRY else 1)))
  if target==LOOKUP:assert self.c.caller and args==(self.c.lookup_raw&255,),'Lookup argument must be narrowed to u8'
  else:
   expected=(self.c.set,1,g.U(self.c.weight),g.U(self.c.selector),self.c.actor) if self.c.caller else (0,0,g.U(self.c.weight),g.U(self.c.selector),0)
   assert args==expected,('Original wrapper five-word call',args,expected)
   site=self.r[31]-8;assert site==(0x15173ce4 if self.c.caller else 0x15173c78)
   self.target_args.append(args);self.target_sites.append(site)
  self.calls.append((target,args));self.events.append(('CALL',target,args))
 def hook(self,target):
  if target==LOOKUP:
   pool=SECOND_ACTORS if self.c.lookup_mutation else g.ACTORS
   if self.c.lookup_mutation:g.put(self.memory,g.SYMS['D_800DBEF4'],pool)
   value=pool+self.c.actor*160 if self.c.lookup_outcome else 0
   for i in range(4):self.put(self.r[29]+4*i,0xa5000000+i,4)
  else:
   assert self.model;a=self.target_args[-1]
   case=replace(self.c,set=g.S(a[0]),mode=g.S(a[1]),weight=g.S(a[2]),selector=g.S(a[3]),actor=g.S(a[4]),phase=self.c.phase-32,alias=0)
   expected,_=q.expected(self.memory,case,self.r);self.memory.clear();self.memory.update(expected);value=0xdeadbeef
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa6000000+reg
  self.f[:20]=[0xa7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=g.U(value)
def observable(m):
 lo=m.target_home-64;hi=m.target_home
 return ({a:v for a,v in m.memory.items() if not lo<=a<hi},m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_args,m.target_sites)
def literal(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.target_args,m.target_sites
def corpus():
 for i,(flags,selector,weight,phase) in enumerate(itertools.product((0,3,4),(0,255),(-2147483648,0,128,256),(0,8))):yield Case(caller=0,flags=flags,selector=selector,weight=weight,phase=phase,seed=i%7)
 for i,(actor,group,flags,selector,weight,outcome,mutation) in enumerate(itertools.product((0,1),(0,1),(0,3,4),(0,255),(-2147483648,0,128,256),(0,1),(0,1))):
  yield Case(caller=1,actor=actor,set=group,flags=flags,selector=selector,weight=weight,lookup_outcome=outcome,lookup_mutation=mutation,lookup_raw=(0x100,0xff,0x12340001)[i%3],view=(i//3)%2,phase=(i&1)*8,seed=i%7,group_high_bit=0x8000 if i&2 else 0)
def main():
 programs=q.streams();corpus_cases=list(corpus());entries=lookup_calls=0;sites=set();visited={0:set(),1:set()};by_caller={0:0,1:0}
 for i,c in enumerate(corpus_cases):
  model=Machine(c,None).run();runs=[Machine(c,w).run() for w in programs]
  assert all(observable(m)==observable(model) for m in runs),('Original wrapper/reference target',c)
  assert literal(runs[0])==literal(runs[2])==literal(runs[3])
  assert all(len(m.target_args)==int(not c.caller or c.lookup_outcome) for m in runs)
  entries+=sum(len(m.target_args) for m in runs);lookup_calls+=sum(t==LOOKUP for t,_ in runs[0].calls);sites.update(runs[0].target_sites);by_caller[c.caller]+=1
  entry,words=body(c);visited[c.caller].update((at-entry)//4 for at in runs[0].visits if entry<=at<entry+len(words)*4)
  if (i+1)%192==0:print(json.dumps(dict(caller_cases_completed=i+1)),flush=True)
 assert sites=={0x15173c78,0x15173ce4} and visited[0]==set(range(12)) and visited[1]==set(range(27))
 out=dict(function=p.FN,full_original_callers={'func_15173C60':12,'func_15173C90':28},cases=len(corpus_cases),cases_by_caller=by_caller,connected_caller_executions=4*len(corpus_cases),reference_callee_caller_executions=len(corpus_cases),target_entries=entries,actual_call_sites_exercised=[hex(v) for v in sorted(sites)],all_five_arguments_stack_home_and_mode_actor_selection_checked=True,lookup_argument_low8_and_group_highbit_mask_checked=True,lookup_null_and_actor_pool_mutation_paths_checked=True,target_return_poisoned_in_reference_and_ignored_by_both_void_wrappers=True,all_memory_except64byte_callee_private_frame_equal=True,complete_literal_guarded_caller_CPU_RAM_states_equal=True,bounded_lookup_service_occurrences=lookup_calls,original_caller_words_visited={str(k):len(v) for k,v in visited.items()},func15173C90_trailing_alignment_word27_not_executable=True,lookup_internal_behavior_or_full_native_callers_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
