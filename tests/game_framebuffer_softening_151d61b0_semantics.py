"""Independent original-image kernel versus complete retail and private C streams."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x151d61b0;DATA=0x50000;CAPACITY=1024
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
WIDTH=SYMS['D_800BE620'];HEIGHT=SYMS['D_800BE624']
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 width:int=5;height:int=2;pattern:int=0;alias:int=0;phase:int=0;seed:int=0
def base(c):return (DATA,WIDTH,HEIGHT,STACK+c.phase+64,STACK+c.phase-12,0)[c.alias]
def arguments(c):return (U(base(c)),)
def pixel(i,c):
 if c.pattern==0:return 0
 if c.pattern==1:return 65535
 if c.pattern==2:return 65535 if i&1 else 0
 if c.pattern==3:return ((i*13&31)<<11)|((i*7&31)<<6)|((i*3&31)<<1)|(i&1)
 if c.pattern==4:return (0xf801,0x07c0,0x003f,0x8000,0x0421)[i%5]
 if c.pattern==5:return i&1
 if c.pattern==6:return ((i*1664525+c.seed*1013904223+0xa51c0de)&0xffffffff)>>8&65535
 return (1<<(i%16))&65535
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-512,2304)}
 for at in range(DATA-32,DATA+CAPACITY*2+32):m[at]=(at*29+c.seed*11+0x5a)&255
 for i in range(CAPACITY):put(m,DATA+2*i,pixel(i,c),2)
 for i in range(-128,512):m[WIDTH+i]=(i*37+0x3d)&255
 put(m,WIDTH,U(c.width));put(m,HEIGHT,U(c.height));return m
def kernel(left,center,right):
 # Independent scalar channel extraction; each output uses original samples.
 channels=[]
 for shift in (11,6,1):
  value=((center>>shift)&31)+((left>>(shift+1))&15)+((right>>(shift+1))&15)
  channels.append((value&62)>>1)
 return channels[0]<<11|channels[1]<<6|channels[2]<<1|1
def reference(initial,c,registers):
 m=dict(initial);home=STACK+c.phase
 for reg,offset in ((18,-4),(17,-8),(16,-12)):put(m,home+offset,registers[reg])
 source=dict(m);width=S(read(source,WIDTH));height=S(read(source,HEIGHT));buf=base(c);reads=[];writes=[]
 if height>0:
  for y in range(height):
   row=U(buf+2*width*y)
   # These preloads remain observable even for widths0,1,2 or negative.
   for i in (1,2):reads.append(U(row+i*2));read(source,U(row+i*2),2)
   for x in range(2,width):
    at=U(row+2*x);value=kernel(read(source,U(at-2),2),read(source,at,2),read(source,U(at+2),2))
    reads.append(U(at+2));put(m,at,value,2);writes.append(at)
 return m,U(width),reads,writes
def cases():
 for i,(width,height,pattern,phase) in enumerate(itertools.product((0,1,2,3,4,5,6,7,8,9,16,17),(-2,0,1,2,3),range(8),(0,8))):yield Case(width,height,pattern,phase=phase,seed=i%7)
 for i,(alias,width,height,pattern,phase) in enumerate(itertools.product((1,2,3,4),(0,1,2,3,4,5,9),(0,1,2),(0,3,4,6),(0,8))):yield Case(width,height,pattern,alias,phase,i%7)
 for width,height,pattern,phase in itertools.product((31,32,319,320),(1,2),(0,3,4,6),(0,8)):yield Case(width,height,pattern,phase=phase)
 for width,height,phase in itertools.product((-2147483648,-32768,-2,-1,2147483647),(-1,0),(0,8)):yield Case(width,height,6,alias=5,phase=phase)
 for width,height,phase in itertools.product((-2,-1),(1,2),(0,8)):yield Case(width,height,4,phase=phase)
class Machine(FactoryOracle):
 def __init__(self,words,c,entry=ENTRY,initial=None,connected=None,args=None):
  self.c=c
  super().__init__(words,fixture(c) if initial is None else initial,c,entry=entry,s=SYMS,connected=connected,arguments=arguments(c) if args is None else args)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.saved_alias_return_checks=0
 def execute(self,word):
  result=super().execute(word)
  if word==0x27bd0010 and self.c.alias==4:
   # The borrowed runner asserts the ordinary ABI after the return delay slot.
   # This explicit guest-only domain overwrites saved RAM through the buffer.
   # Check against the word that must actually be reloaded, never the observed
   # register value itself. verify() independently checks those words/values.
   assert self.r[29]==STACK+self.c.phase and self.r[31]==0xdead0000
   for reg,offset in ((16,-12),(17,-8),(18,-4)):self.before[reg]=read(self.memory,STACK+self.c.phase+offset)
   self.saved_alias_return_checks+=1
  return result
 def get(self,a,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,target):raise AssertionError(('Unexpected service in pixel leaf',hex(target)))
def verify(words,c,entry=None):
 m=Machine(words,c,entry=ENTRY if entry is None else entry).run();expected,value,reads,writes=reference(m.initial,c,m.initial_regs)
 if m.r[2]!=value:raise Mismatch(('width return',c,hex(m.r[2]),hex(value)))
 if m.memory!=expected:raise Mismatch(('full memory',c,[hex(a) for a in expected if m.memory.get(a)!=expected[a]][:12]))
 for reg,offset in ((16,-12),(17,-8),(18,-4)):assert m.r[reg]==read(expected,STACK+c.phase+offset)
 assert all(m.r[i]==m.initial_regs[i] for i in (*range(19,24),28,29,30,31)) and m.f==m.initial_fprs and not m.calls
 assert m.saved_alias_return_checks==(1 if c.alias==4 else 0)
 return m,len(writes)
def main():
 names=('original-target.o','candidate01.o','candidate05-head-short-green-blue.o','selected-owner.o');programs=[bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in names]
 assert struct.pack('>154I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(cases());visited=set();writes=0
 for i,c in enumerate(corpus):
  runs=[verify(words,c) for words in programs];visited.update(runs[0][0].visits);writes+=runs[0][1]
  if (i+1)%128==0:print(json.dumps(dict(semantic_cases_completed=i+1)),flush=True)
 indexes={(at-ENTRY)//4 for at in visited if ENTRY<=at<ENTRY+616}
 report=dict(function=p.FN,semantic_cases=len(corpus),executions=len(corpus)*4,streams=list(names),source_words=[len(w) for w in programs],retail_words=154,frame=16,all_memory_and_width_return_equal=True,independent_original_pixel_kernel=True,cached_original_neighbors_not_filtered_feedback=True,two_leading_pixels_preserved=True,small_width_unconditional_preloads_and_backed_tail=True,guest_global_stack_home_and_saved_slot_aliases=True,guest_saved_slot_returns_checked_against_independent_expected_memory=True,ordinary_preserved_register_assertions_unchanged=True,native_incompatible_aliases_not_claimed=True,FP_and_preserved_state_checked=True,original_pixel_stores=writes,original_words_visited=len(indexes),unvisited_original_indices=sorted(set(range(154))-indexes),raw_instruction_order_and_fault_register_state_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'semantic-guest-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
