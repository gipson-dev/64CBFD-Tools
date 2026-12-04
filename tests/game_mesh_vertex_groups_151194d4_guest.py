"""Recursive mesh model, original/raw/padded execution and literal fault prefixes."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY,MESH,VERTS,COMMANDS,POSITION=0x151194D4,0x30000,0x50000,0x70000,0x90000
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
H=lambda x:((x&65535)^32768)-32768
THRESHOLDS=(0,1,99,100,101,399,400,401,0x7fffffff,0x80000000,0xffffffff)
GROUPS=(1,3,0x10001,0xffffffff)
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 pattern:int=0;threshold_index:int=3;group_index:int=1;preflags:int=0;position:int=0;alias:int=0;phase:int=0;seed:int=0
 @property
 def threshold(self):return THRESHOLDS[self.threshold_index]
 @property
 def group(self):return GROUPS[self.group_index]
def cases():
 for i,args in enumerate(itertools.product(range(8),range(11),range(4),range(2))):
  yield Case(*args,position=i//7%4,phase=i%2*8,seed=i%7)
 for alias in (1,2,3):
  for phase in (0,8):yield Case(alias=alias,phase=phase,seed=3)
 yield Case(position=4)
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def public(m):return {a:b for a,b in m.items() if not STACK-4096<=a<STACK+512}
def command_rows(c):
 rows=[(1,0x04000000),(5,0x80140a00),(5,0xff281e14),(5,0x00322800),(0xdf,0)]
 if c.pattern==1:rows=[(1,0x04000000),(5,0x00140a00),(5,0x00321e00),(0xdf,0)]
 if c.pattern==5:rows=[(1,0x04000030),(5,0x00140a00),(1,0x04000000),(5,0x00321e00),(0xdf,0)]
 if c.pattern==6:rows=[(0xaa,0x13579bdf),*rows]
 if c.pattern==7:rows=[(0xdf,0)]
 if c.alias==1:rows=[(1,0x04000000),(5,0x00140a00),(0xdf,0)]
 if c.alias==3:rows=[(5,0x00140a00),(0xdf,0)]
 return rows
def coordinates(c):
 out=[(20+i*10,i,0) for i in range(6)]
 if c.pattern==1:out=[(0,0,0),(0,0,0),(30,0,0),(0,0,0),(40,1,0),(50,0,0)]
 if c.pattern==2:out=[(-32768,0,-32768),(-32768,-32768,32767),(32767,32767,32767),(-1,1,-1),(0,0,0),(32767,-1,-32768)]
 if c.pattern==3:out=[(20,i,20) for i in range(6)]
 if c.pattern==4:out=[(i,i%2,-i) for i in range(6)]
 if c.alias==2:out[0]=(0,1,2);out[1]=(3,1,2)
 return out
def position(c):return VERTS+(0,2,5)[c.position]*16 if c.position<3 else POSITION
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-4096,512)}
 for base,size in ((MESH,160),(VERTS,32*16),(COMMANDS,128),(POSITION,16)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
 for depth in range(32):put(m,STACK+c.phase-80*(depth+1)+0x44,0)
 put(m,MESH+0x1c,VERTS+8 if c.alias==1 else COMMANDS);put(m,MESH+0x28,VERTS)
 for i,coords in enumerate(coordinates(c)):
  for j,v in enumerate(coords):put(m,VERTS+16*i+2*j,v,2)
  put(m,VERTS+16*i+6,0x77 if c.preflags and i==3 else 0xffff if c.preflags and i==5 else 0,2)
  put(m,VERTS+16*i+8,1,2);put(m,VERTS+16*i+10,2,2)
 for i,(op,word) in enumerate(command_rows(c)):
  a=read(m,MESH+0x1c)+8*i;put(m,a,op<<24);put(m,a+4,word)
 point=(12345,-12345,22222) if c.position!=4 else (coordinates(c)[0][0],coordinates(c)[0][1],H(coordinates(c)[0][2]+1))
 for i,v in enumerate(point):put(m,POSITION+2*i,v,2)
 return m
def args(c):return (MESH,VERTS+16 if c.alias==1 else VERTS+6 if c.alias==2 else position(c),U(c.threshold),U(c.group))
def reference(initial,c,arguments=None,home=None):
 m=dict(initial);calls=[];stores=[];home=STACK+c.phase if home is None else home
 root=args(c) if arguments is None else arguments;invocations=0
 def mark(a,value):put(m,a,value,2);stores.append((a,value&65535))
 def visit(mesh,pos,threshold,group,depth):
  nonlocal invocations
  invocations+=1;assert invocations<=128 and depth<32,'Fixture recursion bound'
  frame=home-80*(depth+1);base=read(m,frame+0x44);cursor=read(m,mesh+0x1c);ran=False;commands=0
  while m[cursor]!=0xdf:
   ran=True;commands+=1;assert commands<32,'Fixture command bound'
   opcode=m[cursor]
   if opcode==1:base=(read(m,cursor+4)&0xffffff)>>4
   elif opcode==5:
    put(m,frame+0x4c,cursor);packed=read(m,cursor+4);bits=packed;found=False
    for _ in range(3):
     vertex=U(read(m,mesh+0x28)+16*U((bits&255)//10+base))
     if all(H(read(m,vertex+2*j,2))==H(read(m,pos+2*j,2)) for j in range(3)):
      found=True;mark(vertex+6,group)
     else:bits>>=8
    if found:
     bits=packed
     for _ in range(3):
      vertex=U(read(m,mesh+0x28)+16*U((bits&255)//10+base))
      if read(m,vertex+6,2)==0:
       z,x=H(read(m,vertex+4,2)),H(read(m,vertex,2))
       if S(threshold)<S(U(z*z+x*x)):
        mark(vertex+6,group);a=(mesh,vertex,U(threshold),U(group));calls.append((ENTRY,a));visit(*a,depth+1)
      bits>>=8
   cursor=U(cursor+8)
  if ran:put(m,frame+0x44,base)
 visit(*root,0);return m,calls,stores,invocations
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  self.c=c
  super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=SYMS,
   arguments=args(c) if arguments is None else arguments,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def get(self,a,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):
  assert t==ENTRY,('Unexpected call',hex(t));a=tuple(map(U,self.arguments(4)))
  self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):raise AssertionError(('Self recursion must execute owned original words',hex(t)))
def streams():return [bound_blob(*p.payload(p.O/n,p.FN),SYMS) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def state(m):return (m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.current_pc,m.delay_of,getattr(m,'dispatched_word',None))
def verify(words,c):
 m=Machine(words,c,entry=ENTRY).run();end,calls,stores,invocations=reference(m.initial,c)
 if m.calls!=calls:raise Mismatch(('recursive arguments/order',c,m.calls,calls))
 if public(m.memory)!=public(end):raise Mismatch(('public RAM',c,[hex(a) for a in public(end) if m.memory.get(a)!=end[a]][:20]))
 actual=[(a,v) for kind,a,n,v in m.trace if kind=='W' and n==2 and not STACK-4096<=a<STACK+512]
 if actual!=stores:raise Mismatch(('ordered group stores',c,actual,stores))
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f==m.initial_fprs
 return m
def main():
 programs=streams();assert all(w==programs[0] for w in programs)
 assert struct.pack('>128I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(cases());seen=set();count=0;calls=0
 for c in corpus:
  first=verify(programs[0],c);seen.update(first.visits);calls+=len(first.calls)
  for words in programs[1:]:assert state(verify(words,c))==state(first)
  count+=1
  if count%128==0:print(json.dumps(dict(guest_cases_completed=count)),flush=True)
 controls=[]
 for label,old,new in [('index_scale',0x2417000a,0x2417000b),('probe_shift',0x10000003,0x10000001),
  ('x_position_offset',0x866e0000,0x866e0002),('vertex_base_shift',0x000e7902,0x000e7942),
  ('recursive_call',programs[0][103],0),('propagation_count',0x241e0003,0x241e0002)]:
  wrong=programs[0][:];i=wrong.index(old);wrong[i]=new
  for c in corpus:
   try:verify(wrong,c)
   except (Mismatch,Unmapped):controls.append(dict(label=label,index=i,case=vars(c)));break
  else:raise AssertionError(('ineffective mutation',label))
 cuts=0
 for c in (Case(pattern=7),Case(pattern=1,threshold_index=8),Case(alias=1),Case(alias=2),Case(alias=3)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('unfired cut',cut))
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);cuts+=1
 target_seen=seen&set(range(ENTRY,ENTRY+512,4))
 assert len(target_seen)==125 and sorted(set(range(ENTRY,ENTRY+512,4))-target_seen)==[0x151195a4,0x151195e0,0x15119628]
 report=dict(function=p.FN,cases=count,executions=count*4,streams=4,recursive_calls_in_original_cases=calls,
  target_words_visited=len(seen&set(range(ENTRY,ENTRY+512,4))),unvisited_words=[hex(a) for a in range(ENTRY,ENTRY+512,4) if a not in seen],
  literal_all128_words_and_bindings_equal=True,all_public_RAM_saved_state_recursive_arguments_and_ordered_stores_equal=True,
  aliases=['disjoint','commands overlap vertices and packed indices','position overlaps mutable flag','triangle before vertex command with seeded private base'],
  private_base_and_malformed_command_behavior_is_guest_only=True,literal_fault_prefix_quadruples=cuts,semantic_controls=controls,
  native_input_contract='Vertex command before any triangle; no incompatible typed-object overlaps',hardware_acceptance=False,
  source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
