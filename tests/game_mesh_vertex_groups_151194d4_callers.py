"""Complete original mesh caller on grouping and bounded zero-angle paths."""
import itertools,json,struct
from tools.tests import game_mesh_vertex_groups_151194d4_guest as g
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
CALLER,ANGLE=0x151196D4,0x150484A0
SCALE=g.SYMS['D_800A315C'];elf=(p.B/'conker/build/conker.us.elf').read_bytes();SCALE_BITS=struct.unpack_from('>I',elf,elf_slot_offset(elf,SCALE,4))[0]
float_bits=lambda x:struct.unpack('>I',struct.pack('>f',float(x)))[0]
class Caller(g.Machine):
 def __init__(self,program,c,count,kind,answer=None):
  memory=g.fixture(c);g.put(memory,g.MESH+0x16,count,2);g.put(memory,g.MESH+0x54,kind,2);g.put(memory,SCALE,SCALE_BITS)
  self.outer_calls=[];self.angle_calls=[];self.override=answer;self.overrides=0
  words=struct.unpack('>153I',(p.O/'original-caller-func_151196D4.bin').read_bytes())
  super().__init__(words,c,memory=memory,entry=CALLER,arguments=(g.MESH,),connected=dict(zip(range(g.ENTRY,g.ENTRY+512,4),program)))
  self.target_home-=64
 def record_call(self,t):
  if t==g.ENTRY:
   if self.current_pc==0x15119790:self.outer_calls.append(tuple(map(g.U,self.arguments(4))))
   return super().record_call(t)
  assert t==ANGLE,('Unbounded caller service',hex(t));a=(self.f[12],self.f[14]);self.angle_calls.append(a)
  self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  assert t==ANGLE
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=0;self.hi,self.lo=0x87654321,0x12345678
 def execute(self,w):
  returning=w==0x27bd0050 and self.r[29]==g.STACK+self.c.phase-64-80
  super().execute(w)
  if returning and self.override is not None:self.r[2]=self.override;self.overrides+=1
def reference(initial,c,count,kind):
 m=dict(initial);calls=[];outer=[];angles=[];g.put(m,g.MESH+0x84,1);groups=0
 threshold=400 if kind in (0x21,0x22) else 100;vertex=g.read(m,g.MESH+0x28)
 for i in range(count):
  point=vertex+16*i
  if g.read(m,point+6,2):continue
  x,z=g.H(g.read(m,point,2)),g.H(g.read(m,point+4,2))
  if threshold<g.S(g.U(x*x+z*z)):
   groups+=1;g.put(m,point+6,groups,2);a=(g.MESH,point,threshold,groups);outer.append(a);calls.append((g.ENTRY,a))
   m,recursive,stores,entries=g.reference(m,c,arguments=a,home=g.STACK+c.phase-64);calls+=recursive
 for group in range(groups,0,-1):
  x=z=0
  for i in range(count):
   point=vertex+16*i
   if g.read(m,point+6,2)==group:
    x=g.S(g.U(x+g.H(g.read(m,point,2))));z=g.S(g.U(z+g.H(g.read(m,point+4,2))))
  if x or z:
   a=(float_bits(x),float_bits(z));angles.append(a);calls.append((ANGLE,a))
   # The bounded service returns +0. Multiplication/truncation yields byte0,
   # which cannot exceed this positive group index; rotation stays gated off.
 return m,calls,outer,angles
def verify(program,c,count,kind,answer=None):
 m=Caller(program,c,count,kind,answer).run();end,calls,outer,angles=reference(m.initial,c,count,kind)
 assert m.calls==calls and m.outer_calls==outer and m.angle_calls==angles,('caller ABI/services',c,count,kind,m.outer_calls,outer,m.angle_calls,angles)
 assert g.public(m.memory)==g.public(end),('caller public memory',c,count,kind)
 if answer is not None:assert m.overrides==len(outer)>0
 return m
def state(m):return (g.state(m),m.outer_calls,m.angle_calls)
def main():
 programs=g.streams();seen=set();cases=entries=0
 for i,(pattern,count,kind,preflags,phase) in enumerate(itertools.product(range(8),(0,1,3,6),(0,0x21,0x22),range(2),(0,8))):
  c=g.Case(pattern=pattern,preflags=preflags,phase=phase,seed=i%7)
  first=verify(programs[0],c,count,kind);seen.update(first.visits);entries+=len(first.outer_calls)
  for program in programs[1:]:assert state(verify(program,c,count,kind))==state(first)
  cases+=1
 controls=0
 for i in range(8):
  c=g.Case(pattern=0 if i%2==0 else 1,phase=i%2*8,seed=i%7)
  for kind in (0,0x21):
   before=verify(programs[0],c,6,kind);assert before.outer_calls
   for value in (0,0xffffffff,0xdeadbeef,0x80000000):
    after=verify(programs[0],c,6,kind,answer=value)
    assert (after.r,after.f,after.memory,after.calls)==(before.r,before.f,before.memory,before.calls)
    controls+=1
 helper=(p.B/'conker/src/game/done/game_75950.c').read_text();assert 'f32 func_150484A0(f32 arg0, f32 arg1)' in helper
 report=dict(function=p.FN,original_caller='func_151196D4',complete_caller_words=153,caller_frame=64,cases=cases,executions=cases*4,
  outer_target_entries=entries*4,caller_words_visited=len(seen&set(range(CALLER,CALLER+612,4))),
  threshold_100_and_400_types_21_22_checked=True,zero_vertex_and_preflagged_gates_checked=True,
  real_four_argument_callsite_checked=True,ignored_return_controls=controls,
  angle_service_is_bounded_to_positive_zero=True,actual_angle_and_trigonometric_helpers_not_executed=True,
  later_rotation_paths_not_claimed=True,finite_exact_sum_conversions_and_zero_product_only=True,
  real_scale_bits='0x%08X'%SCALE_BITS,original_native_caller_not_claimed=True,hardware_FP_acceptance=False,
  source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
