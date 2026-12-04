"""Independent ordered byte-selection model and literal four-stream o32 execution."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x1507EC38;BASE=0x22000;SIZE=0x600;INPUT=BASE+0x40;OUTPUT=BASE+0x100;KEYS=BASE+0x200;COUNT=BASE+0x300
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
INPUTS=((),(0,),(1,),(255,),tuple(range(1,6)),(5,4,3,2,1),(0,1,1,2,255,128,2),tuple(range(1,13)))
KEYSETS=((0,0,0,0,0),(1,2,3,4,5),(5,4,3,2,1),(1,1,2,2,0),(255,128,127,1,0),(6,7,8,9,10))+tuple(tuple(range(1,n+1))+(0,)*(5-n) for n in range(1,5))
@dataclass(frozen=True)
class Case:
 pattern:int=0
 keys:int=0
 length:int=0
 alias:int=0
 phase:int=0
def addresses(c):
 a,b,k,n=INPUT,OUTPUT,KEYS,COUNT
 if c.alias==1:b=a
 elif c.alias==2:b=a+1
 elif c.alias==3:k=b
 elif c.alias==4:k=a+1
 elif c.alias==5:a=k+1
 elif c.alias==10:b=n+3
 elif c.alias==11:n=k
 elif c.alias==12:n=a
 return a,b,k,n
def arguments(c):
 a,b,k,n=addresses(c);return a,U(c.length),b,n,k
def fixture(c):
 m={BASE+i:(i*17+0x63)&255 for i in range(SIZE)};m.update({STACK+i:(i*29+0xa5)&255 for i in range(-0x200,0x180)})
 a,b,k,n=addresses(c)
 for i,v in enumerate(INPUTS[c.pattern]):m[a+i]=v
 for i,v in enumerate(KEYSETS[c.keys]):m[k+i]=v
 put(m,n,0x11223344);return m
def corpus():
 for pattern,keys in itertools.product(range(len(INPUTS)),range(len(KEYSETS))):
  n=len(INPUTS[pattern]);lengths=sorted({-0x80000000,-1,0,n,min(1,n),max(0,n-1)})
  for length in lengths:
   yield Case(pattern,keys,length)
   if length>0:
    for alias in range(1,6):yield Case(pattern,keys,length,alias)
 for pattern,keys,alias in itertools.product((4,6,7),(0,1,4),(10,11,12)):
  yield Case(pattern,keys,len(INPUTS[pattern]),alias)
 for c in (Case(0,0,0),Case(4,1,5),Case(6,0,7,2),Case(7,2,12,10)):yield replace(c,phase=8)
def reference(initial,c,home=None,addresses_override=None,public_ranges=()):
 m=dict(initial);trace=[];a,b,k,n=addresses(c) if addresses_override is None else addresses_override;length=S(c.length);home=STACK+c.phase if home is None else home
 def public(at):return BASE<=at<BASE+SIZE or any(lo<=at<hi for lo,hi in public_ranges)
 def get(at,width=1):
  assert all(at+i in m for i in range(width)),('model unmapped',hex(at),width)
  v=read(m,at,width)
  if public(at):trace.append(('R',at,width,v))
  return v
 def store(at,v,width=1):
  assert all(at+i in m for i in range(width)),('model unmapped store',hex(at),width)
  put(m,at,U(v),width)
  if public(at):trace.append(('W',at,width,v&((1<<(8*width))-1)))
 store(n,0,4)
 for i in range(max(0,length)):
  limit=S(get(n,4));assert -1024<limit<1024
  found=False
  if limit>0:
   value=get(a+i)
   for j in range(limit):
    if get(b+j)==value:found=True;break
  if not found:
   value=get(a+i)
   for j in range(5):
    if get(k+j)==value:found=True;break
   if not found:store(b+limit,value);store(n,U(get(n,4)+1),4)
 count=S(get(n,4));collected=0;copied=0;result=0
 if count==0:
  for j in range(5):
   key=get(k+j)
   if key!=0 and length>0:
    for i in range(length):
     if get(a+i)==key:store(home-28+collected,key);collected+=1;break
  if collected==0:store(b,0);store(n,1,4)
  else:
   copied=max(1,collected>>1)
   for i in range(collected-1,collected-copied-1,-1):
    at=S(get(n,4));value=get(home-28+i);store(b+at,value);store(n,U(get(n,4)+1),4)
   result=1
 return m,result,trace,dict(collected=collected,copied=copied)
class Machine(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,arguments_override=None,connected=None):
  self.c=c
  super().__init__(words,fixture(c) if initial is None else initial,c,entry=entry,s={},connected=connected,arguments=arguments(c) if arguments_override is None else arguments_override)
  self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:]
 def record_call(self,target):raise AssertionError(('Unexpected service in leaf',hex(target)))
def public_trace(m):return [r for r in m.trace if BASE<=r[1]<BASE+SIZE]
def verify(words,c,entry=ENTRY):
 m=Machine(words,c,entry=entry);expected,value,trace,coverage=reference(m.initial,c);m.run()
 assert m.r[2]==value,('return',c,m.r[2],value)
 assert all(m.memory[at]==v for at,v in expected.items() if BASE<=at<BASE+SIZE),('public RAM',c)
 assert public_trace(m)==trace,('public access order',c,public_trace(m)[:8],trace[:8])
 assert all(m.r[i]==m.before[i] for i in (*range(16,24),28,29,30,31)) and m.f==m.before_f and not m.calls
 assert entry in m.visits
 return m,coverage
def streams():
 return [list(struct.unpack('>136I',p.payload(p.O/name,p.FN)[0])) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def literal_state(m):return m.memory,m.r,m.f,m.trace,m.current_pc,m.delay_of,m.all_accesses
def main():
 programs=streams();assert all(v==programs[0] for v in programs) and struct.pack('>136I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 cases=list(corpus());visited=set();collections=set();copy_counts=set();returns=set();prefixes=0
 for c in cases:
  runs=[verify(words,c) for words in programs];first=runs[0][0]
  assert all(literal_state(m)==literal_state(first) for m,_ in runs[1:])
  visited.update(first.visits);collections.add(runs[0][1]['collected']);copy_counts.add(runs[0][1]['copied']);returns.add(first.r[2])
 samples=(Case(0,0,0),Case(4,1,5),Case(6,0,7,2),Case(7,2,12,10))
 for c in samples:
  complete,_=verify(programs[0],c)
  for cut in range(complete.all_accesses+1):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    runs.append(m)
   assert all(literal_state(m)==literal_state(runs[0]) for m in runs[1:]);prefixes+=1
 controls=[]
 specs=[('positive_input_gate',6,lambda w:w^(1<<26),Case(4,0,5)),('fifth_key_limit',8,lambda w:(w&~65535)|4,Case(4,1,5)),('zero_default_return',4,lambda w:0x24030001,Case(0,0,0)),('half_count',80,lambda w:w^(3<<6),Case(4,1,5)),('reverse_last_key',91,lambda w:w&~65535,Case(4,1,5)),('duplicate_predicate',20,lambda w:w^(1<<26),Case(6,0,7))]
 for label,index,edit,c in specs:
  bad=programs[0][:];bad[index]=edit(bad[index]);assert bad!=programs[0]
  try:verify(bad,c)
  except AssertionError:controls.append(dict(label=label,index=index,case=c.__dict__))
  else:raise AssertionError(('Ineffective semantic control',label))
 indexes={int((at-ENTRY)//4) for at in visited if ENTRY<=at<ENTRY+544}
 assert indexes==set(range(136))-set(range(102,131)),sorted(set(range(136))-indexes)
 assert collections==set(range(6)) and copy_counts=={0,1,2} and returns=={0,1}
 report=dict(function=p.FN,cases=len(cases),executions=4*len(cases),streams=4,ordinary_target_words_visited=len(indexes),unreachable_under_five_key_bound=list(range(102,131)),all136_literal_words_and_bindings_equal=True,matched_key_cardinalities=sorted(collections),copy_counts=sorted(copy_counts),default_zero_and_filtered_results_return0=True,keyed_fallback_returns1=True,public_RAM_and_ordered_accesses_and_full_literal_states_equal=True,ABI_fifth_stack_argument_and_saved_state_checked=True,byte_buffer_aliases_checked=True,counter_byte_aliases_guest_only=True,literal_fault_prefix_quadruples=prefixes,semantic_controls=controls,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
