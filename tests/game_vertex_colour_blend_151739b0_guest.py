"""Four streams with independent full RAM, aliases, literal access/fault states."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests import game_vertex_colour_blend_151739b0_semantics as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case(g.Case):alias:int=0
SAVES=[(reg,8+4*(reg-16)) for reg in range(16,24)]+[(30,0x28),(31,0x2c)]
def fixture(c):
 m=g.fixture(c)
 if not c.alias:return m
 home=g.STACK+c.phase
 outputs={1:g.CURRENT-12,2:g.BASE-12,3:g.OV_DATA-12,4:g.FLAGS+0x21-12,5:g.INDEX+2-12,6:home+0x10-12,7:home-64+8-12}
 out=outputs[c.alias];g.put(m,g.SYMS['D_800B0E10'],out)
 for actor,view in itertools.product(range(2),range(2)):g.put(m,g.ACTORS+actor*160+32+view*4,out)
 for group,record in itertools.product(range(2),range(4)):
  count=1 if c.alias==5 else (0,1,3)[(record+c.seed)%3];g.put(m,g.GROUPS+group*48+record*12+8,count)
  for element in range(4):g.put(m,g.INDEX+group*32+record*8+element*2,0,2)
  if c.alias==4:
   for element in range(4):m[g.CURRENT+group*48+record*12+3*element]=(4,0,7,3)[(element+record)%4]
 return m
def expected(initial,c,registers):
 m=dict(initial);sp=g.STACK+c.phase-64
 for reg,offset in SAVES:g.put(m,sp+offset,registers[reg])
 count=m[g.U(g.read(m,g.SYMS['D_800B0E34'])+c.set)];flags=m[g.U(g.read(m,g.SYMS['D_800B0DF0'])+0x21)] if count else 0
 if count and (flags&4 or not(c.mode==0 and not flags&1 or c.mode==1 and not flags&2)):
  if c.selector==255:g.put(m,sp+0x30,count)
  elif c.selector<count:g.put(m,sp+0x30,g.U(c.selector+1))
 return g.reference(m,c)
class Machine(g.FactoryOracle):
 def __init__(self,words,c,entry=None,initial=None,args=None,connected=None):
  self.c=c;super().__init__(words,fixture(c) if initial is None else initial,c,entry=g.ENTRY if entry is None else entry,s=g.SYMS,connected=connected,arguments=g.args(c) if args is None else args)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.saved_alias_return_checks=0
 def execute(self,w):
  result=super().execute(w)
  if w==0x27bd0040 and self.c.alias==7:
   assert self.r[29]==g.STACK+self.c.phase and self.r[31]==0xdead0000
   self.before[16]=g.read(self.memory,g.STACK+self.c.phase-56);self.saved_alias_return_checks+=1
  return result
 def get(self,a,n):
  if hasattr(self,'memory') and any(g.U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(g.U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):raise AssertionError(('Unexpected service in leaf',hex(t)))
def verify(words,c,entry=None):
 m=Machine(words,c,entry=entry).run();want,writes=expected(m.initial,c,m.initial_regs)
 assert m.memory==want,('Independent full RAM',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12])
 for reg,offset in SAVES:assert m.r[reg]==g.read(want,g.STACK+c.phase-64+offset)
 assert all(m.r[i]==m.initial_regs[i] for i in (28,29)) and m.f==m.initial_fprs and not m.calls
 assert m.saved_alias_return_checks==int(c.alias==7)
 return m,len(writes)
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def streams():return [g.bound_blob(*p.payload(p.O/n,p.FN),g.SYMS) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def cases():
 for c in g.cases():yield Case(**vars(c))
 for i,(alias,mode,flags,selector,weight,phase) in enumerate(itertools.product(range(1,8),(0,1,2),(3,4),(0,255),(0,128,256,-2147483648),(0,8))):yield Case(alias=alias,mode=mode,flags=flags,selector=selector,weight=weight,phase=phase,actor=i%2,view=(i//2)%2,seed=i%7)
def main():
 programs=streams();assert programs[0]==programs[2]==programs[3] and len(programs[1])==172
 assert struct.pack('>172I',*programs[0])==(p.O/'original-target.bin').read_bytes();visited=set();corpus=list(cases())
 for i,c in enumerate(corpus):
  runs=[verify(w,c)[0] for w in programs];visited.update((a-g.ENTRY)//4 for a in runs[0].visits if g.ENTRY<=a<g.ENTRY+688)
  assert state(runs[0])==state(runs[2])==state(runs[3])
  if (i+1)%256==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
 assert visited==set(range(172))-{114}
 prefixes=0
 for c in (Case(count=0),Case(flags=0,mode=1),Case(flags=4,weight=256,seed=3),Case(alias=4,flags=3,weight=256,seed=2),Case(alias=7,flags=4,weight=128)):
  complete=verify(programs[0],c)[0]
  for cut in range(complete.all_accesses+1):
   runs=[]
   for j in (0,2,3):
    m=Machine(programs[j],c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    runs.append(m)
   assert state(runs[0])==state(runs[1])==state(runs[2]);prefixes+=1
 faults=0
 for c,at in ((Case(seed=2),g.INDEX),(Case(),g.GROUPS+8),(Case(),g.FLAGS+0x21),(Case(seed=2,weight=256),g.GLOBAL+12)):
  runs=[];errors=[]
  for j in (0,2,3):
   m=Machine(programs[j],c);del m.memory[at]
   try:m.run()
   except Unmapped as error:runs.append(m);errors.append(error.args);faults+=1
   else:raise AssertionError(('Missing backing fault',c,hex(at)))
  assert errors[0]==errors[1]==errors[2] and state(runs[0])==state(runs[1])==state(runs[2])
 controls=[];original=programs[0]
 specs=[('RGB_alpha',next(i for i,w in enumerate(original) if w>>26==40 and w&65535==14),1,Case(seed=2,weight=256)),('channel_shift',next(i for i,w in enumerate(original) if w>>26==0 and w&63==3 and w>>6&31==8),1<<6,Case(seed=2,weight=128))]
 for label,at,mask,c in specs:
  bad=original[:];bad[at]^=mask
  try:verify(bad,c)
  except AssertionError:controls.append(dict(label=label,index=at))
  else:raise AssertionError(('Ineffective guest semantic control',label))
 out=dict(function=p.FN,cases=len(corpus),executions=4*len(corpus),source_words=172,retail_words=172,frame=64,guard_rows=70,omissions=0,insertions=0,original_words_visited=171,unreachable_indices=[114],all172_literal_words_and_bindings_equal=True,independent_full_RAM_including_private_frame_and_vertex_RGBA_equal=True,original_data_and_flag_aliases_incoming_home_and_saved_slot_checked=True,full_guarded_literal_CPU_RAM_access_and_fault_states_equal=True,void_ABI_pending_full_original_callers=True,return_V0_equality_not_claimed=True,literal_fault_prefix_triples=prefixes,literal_backing_faults=faults,semantic_controls=controls,saved_slot_checked_against_independent_expected_RAM=True,raw_access_and_fault_order_parity_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
