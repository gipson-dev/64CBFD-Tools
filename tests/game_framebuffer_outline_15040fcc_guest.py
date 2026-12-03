"""Outline phases, captured bases, legal buffer sharing and guest-only global overlaps."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_framebuffer_outline_15040fcc_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
U=lambda n:n&0xffffffff
BASES=(0x400000,0x600000,0x800000);DEFAULT=dict(D_8002AAE8=0x100000,D_800BE9C0=0x110000,D_800BE620=0x120000,D_800BE9C4=0x130000)
@dataclass(frozen=True)
class Case:
 a:int=0;b:int=1;scratch:int=2;selector:int=0;width:int=320;column:int=17;mode:int=0;seed:int=0;phase:int=0
def corpus(native=False):
 for i,(a,b,c,sel,width,col) in enumerate(itertools.product(range(3),range(3),range(3),(0,1),(0,1,320),(0,17))):yield Case(a,b,c,sel,width,col,seed=i%8,phase=(i&1)*8)
 for i,(width,sel,col) in enumerate(itertools.product((2,16,640),(0,1),(0xffffff38,120))):yield Case(selector=sel,width=width,column=col,seed=i%8,phase=(i&1)*8)
 for i,(width,sel,col) in enumerate(itertools.product((0,1,320,640),(0,1),(0xffffffff,0xfffffffc))):yield Case(selector=sel,width=width,column=col,seed=i%8,phase=(i&1)*8)
 if not native:
  for mode,width,sel in itertools.product(range(1,5),(1,320),(0,1)):yield Case(selector=sel,width=width,mode=mode,seed=mode)
def reference(initial,c,s=None):
 s=DEFAULT if s is None else s;m=dict(initial);writes=[];selector=m[s['D_800BE9C0']]
 bases=(read(m,s['D_8002AAE8']+(not selector)*4),read(m,s['D_8002AAE8']+selector*4),read(m,s['D_800BE9C4']))
 pixels=[(0,x,0xf800) for x in range(8)]
 pixels += [(y,x,0xf800) for y in range(1,7) for x in (0,7)]
 pixels += [(y,x,0) for y in range(1,7) for x in range(1,7)]
 pixels += [(7,x,0xf800) for x in range(8)]
 assert len(pixels)==64
 for y,x,value in pixels:
  index=U(U(c.column+x)+U(read(m,s['D_800BE620'])*(225+y))+200)
  for base,color in zip(bases,(value,value,0)):
   at=U(base+U(index*2));put(m,at,color,2);writes.append((at,color))
 assert len(writes)==192;return m,writes
def fixture(c,s=None):
 s=DEFAULT if s is None else s;m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-256,512)}
 for base,n in ((s['D_8002AAE8'],1024),(s['D_800BE9C0'],1),(s['D_800BE620'],4),(s['D_800BE9C4'],4)):
  m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(-8,n+8)})
 for i in range(256):put(m,s['D_8002AAE8']+4*i,BASES[i%3])
 pointers=[BASES[c.a],BASES[c.b]];first=U(U(c.column+U(c.width*225)+200)*2)
 if c.mode:
  target={1:s['D_800BE9C0'],2:s['D_800BE620'],3:s['D_800BE9C4'],4:s['D_8002AAE8']+c.selector*4}[c.mode];pointers[not c.selector]=U(target-first)
 put(m,s['D_8002AAE8'],pointers[0]);put(m,s['D_8002AAE8']+4,pointers[1]);put(m,s['D_800BE9C0'],c.selector,1);put(m,s['D_800BE620'],c.width);put(m,s['D_800BE9C4'],BASES[c.scratch])
 _,writes=reference(m,c,s)
 for at,value in writes:
  for d in range(-4,6):m.setdefault(U(at+d),(U(at+d)*29+c.seed*11+90)&255)
 return m
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+512}
class Code(TrackedCode):
 def __getitem__(self,pc):
  if self.owner.entry<=pc<self.owner.entry+720:self.owner.visited.add((pc-self.owner.entry)//4)
  return super().__getitem__(pc)
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=q.ENTRY,s=None):
  self.entry=entry;self.visited=set();super().__init__(words,m,c,entry=entry,s={} if s is None else s,arguments=(c.column,0x81234567,0xaabbccdd,0xdeadbeef));self.code=Code(self.code,self)
 def record_call(self,t):raise AssertionError(('Unexpected leaf call',hex(t)))
 def hook(self,t):raise AssertionError(('Unexpected leaf hook',hex(t)))
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def streams(s=None):
 s=DEFAULT if s is None else s;out=[]
 for label,name in [('original','original-target.o'),('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')]:
  data,refs=q.payload(q.O/name,q.FN);out.append((label,tuple(q.bound_blob(data,refs,s))))
 assert all(w==out[0][1] for _,w in out) and len(out[0][1])==180;return out
def run_one(words,c,s=None,entry=q.ENTRY):
 initial=fixture(c,s);expected,writes=reference(initial,c,s);m=Oracle(words,initial,c,entry=entry,s=s);before=m.r[:];f=m.f[:];m.run();assert public(m.memory)==public(expected),(c,'public bytes');assert all(m.r[j]==before[j] for j in (*range(16,24),28,29,30,31)) and m.f==f;assert m.r[2]==U(c.column+8)
 assert [(a,v) for op,a,n,v in m.trace if op=='W' and n==2]==writes
 places=DEFAULT if s is None else s
 assert sum(op=='R' and a==places['D_800BE620'] and n==4 for op,a,n,v in m.trace)==64
 assert sum(op=='R' and a==places['D_800BE9C0'] and n==1 for op,a,n,v in m.trace)==1
 assert sum(op=='R' and a==places['D_800BE9C4'] and n==4 for op,a,n,v in m.trace)==1
 assert sum(op=='R' and a in (places['D_8002AAE8'],places['D_8002AAE8']+4) and n==4 for op,a,n,v in m.trace)==2
 return m
def main():
 cases=list(corpus());code=streams();coverage=[set() for _ in code];aliases=set()
 for c in cases:
  models=[run_one(words,c) for _,words in code]
  assert all(full(m)==full(models[0]) for m in models)
  for i,m in enumerate(models):coverage[i]|=m.visited
  if not c.mode:aliases.add((c.a,c.b,c.scratch,c.selector))
 assert len(cases)==368 and len(aliases)==54 and all(v==set(range(180)) for v in coverage)
 faults=0
 for c in (cases[0],cases[28],cases[99],cases[-1],cases[-8],cases[-16]):
  finished=run_one(code[0][1],c)
  for cut in (0,1,2,3,7,31,63,127,255,finished.all_accesses-1):
   models=[]
   for _,words in code:
    m=Oracle(words,fixture(c),c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Missing access cut',cut))
    models.append(m);faults+=1
   assert all(full(m)==full(models[0]) for m in models)
 original=list(code[0][1]);controls=[];c=Case(selector=1)
 mutations=[('color',next(i for i,w in enumerate(original) if w==0x340df800),lambda w:(w&0xffff0000)|0x7c0),('initial-buffer',next(i for i,w in enumerate(original) if w>>26==11),lambda w:(w&0xffff0000)|2),('row',next(i for i,w in enumerate(original) if w>>26==9 and w&65535==225),lambda w:(w&0xffff0000)|224),('scratch-clear',next(i for i,w in enumerate(original) if w>>26==41 and w>>16&31==0),lambda w:0)]
 for label,i,change in mutations:
  changed=original[:];changed[i]=change(changed[i])
  try:run_one(tuple(changed),c)
  except AssertionError:controls.append(label)
  else:raise AssertionError(('Ineffective word control',label))
 return q.report('guest-screen',dict(function=q.FN,cases=len(cases),executions=len(cases)*4,native_legal_cases=352,buffer_alias_and_selector_combinations=54,guest_only_global_overlap_cases=16,return_value_wraparound_cases=16,coverage_words=[len(v) for v in coverage],fault_prefix_executions=faults,all_memory_access_traces_saved_registers_and_return_V0_equal=True,all192_pixel_stores_checked=True,captured_three_bases_at_entry=True,width_read_once_per_pixel=True,phase_order_checked=True,effective_word_controls=controls,no_invented_original_caller_windows=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
