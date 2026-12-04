"""Independent wrapped RGB interpolation screen; private ordinary disjoint domain."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x151739b0
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
FLAGS,COUNTS,TABLE,GROUPS,CURRENT,INDEX,OV_TABLE,OV_RECORDS,OV_DATA,BASE,OFFSETS,ACTORS,GLOBAL=0x30000,0x31000,0x32000,0x33000,0x34000,0x35000,0x36000,0x36800,0x37000,0x38000,0x39000,0x40000,0x50000
@dataclass(frozen=True)
class Case:
 set:int=0;mode:int=0;weight:int=128;selector:int=255;actor:int=0;view:int=0;flags:int=3;count:int=4;phase:int=0;seed:int=0
def args(c):return tuple(map(U,(c.set,c.mode,c.weight,c.selector,c.actor)))
def vertex_base(actor,view):return 0x60000+actor*0x1000+view*0x200
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-512,512)}
 for base,n in ((FLAGS,64),(COUNTS,16),(TABLE,16),(GROUPS,128),(CURRENT,128),(INDEX,128),(OV_TABLE,16),(OV_RECORDS,64),(OV_DATA,128),(BASE,512),(OFFSETS,8),(ACTORS,0x140),(GLOBAL-16,288)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(n)})
 for actor,view in itertools.product(range(2),range(2)):
  base=vertex_base(actor,view);m.update({base+i:(i*13+c.seed*7+0x3d)&255 for i in range(-16,272)})
  put(m,ACTORS+actor*160+0x20+view*4,base)
 for name,value in [('D_800B0DF0',FLAGS),('D_800B0E34',COUNTS),('D_800B0E30',TABLE),('D_800B0E10',GLOBAL),('D_800BE510',BASE),('D_800BE520',OV_TABLE),('D_800BE524',OFFSETS),('D_800DBEF4',ACTORS)]:put(m,SYMS[name],value)
 m[SYMS['D_800BE9C0']]=c.view;m[FLAGS+0x21]=c.flags
 for actor in range(2):put(m,OFFSETS+actor*2,actor*19,2)
 for group in range(2):
  m[COUNTS+group]=c.count;put(m,TABLE+group*4,GROUPS+group*48);put(m,OV_TABLE+group*4,OV_RECORDS+group*16)
  for record in range(4):
   desc=GROUPS+group*48+record*12;at=group*48+record*12
   put(m,desc,CURRENT+at);put(m,desc+4,INDEX+group*32+record*8);put(m,desc+8,(-1,0,1,3)[(record+c.seed)%4]&0xffffffff)
   put(m,OV_RECORDS+group*16+record*4,OV_DATA+at)
   for element,index in enumerate((0,5,11,15)):put(m,INDEX+group*32+record*8+element*2,index,2)
 return m
def reference(initial,c):
 m=dict(initial);count=m[U(read(m,SYMS['D_800B0E34'])+c.set)]
 if not count:return m,[]
 flags=m[U(read(m,SYMS['D_800B0DF0'])+0x21)]
 if not flags&4 and (c.mode==0 and not flags&1 or c.mode==1 and not flags&2):return m,[]
 if c.selector==255:first,end=0,count
 elif c.selector<count:first,end=c.selector,c.selector+1
 else:return m,[]
 vertices=read(m,SYMS['D_800B0E10']) if c.mode==0 else read(m,U(read(m,SYMS['D_800DBEF4'])+c.actor*160+m[SYMS['D_800BE9C0']]*4+32))
 desc=U(read(m,U(read(m,SYMS['D_800B0E30'])+4*c.set))+first*12);writes=[]
 for record in range(first,end):
  new=read(m,desc);indices=read(m,desc+4);element=0
  while element<S(read(m,desc+8)):
   assert element<16,'Fixture escaped its bounded records'
   index=read(m,U(indices+2*element),2)
   if m[U(read(m,SYMS['D_800B0DF0'])+0x21)]&4:
    table=read(m,SYMS['D_800BE520']);base=U(read(m,U(read(m,U(table+4*c.set))+4*record))+3*element)
   else:
    offset=0 if c.mode==0 else read(m,U(read(m,SYMS['D_800BE524'])+2*c.actor),2)
    base=U(read(m,SYMS['D_800BE510'])+3*(index+offset))
   vertex=U(vertices+16*index)
   for channel in range(3):
    old=m[U(base+channel)];latest=m[U(new+3*element+channel)];product=S(U((latest-old)*c.weight));value=(old+(product>>8))&255
    at=U(vertex+12+channel);m[at]=value;writes.append((at,value))
   element+=1
  desc=U(desc+12)
 return m,writes
class Machine(FactoryOracle):
 def __init__(self,words,c):
  self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMS,arguments=args(c));self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def record_call(self,target):raise AssertionError(('Unexpected service in leaf',hex(target)))
def public(memory,c):return {a:v for a,v in memory.items() if not STACK+c.phase-64<=a<STACK+c.phase}
def verify(words,c):
 m=Machine(words,c).run();expected,writes=reference(m.initial,c)
 assert public(m.memory,c)==public(expected,c),('RGB/public memory',c,[hex(a) for a in expected if public(expected,c).get(a)!=public(m.memory,c).get(a)][:12])
 assert all(m.r[i]==m.initial_regs[i] for i in (*range(16,24),28,29,30,31)) and m.f==m.initial_fprs and not m.calls
 return m,len(writes)
def cases():
 for i,(group,mode,flags,selector,weight) in enumerate(itertools.product((0,1),(0,1,2),(0,1,2,3,4,7),(0,1,3,255),(-2147483648,-1,0,128,256,2147483647))):
  yield Case(set=group,mode=mode,flags=flags,selector=selector,weight=weight,actor=i%2,view=(i//2)%2,count=0 if i%7==0 else 4,phase=(i&1)*8,seed=i%11)
def main():
 names=('original-target.o','candidate05-word-flags.o','candidate08-actor-shift-address.o');programs=[bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in names]
 assert struct.pack('>172I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 visited=set();stores=0;corpus=list(cases())
 for i,c in enumerate(corpus):
  runs=[verify(w,c) for w in programs];visited.update(runs[0][0].visits);stores+=runs[0][1]
  if (i+1)%144==0:print(json.dumps(dict(semantic_cases_completed=i+1)),flush=True)
 indexes={(at-ENTRY)//4 for at in visited if ENTRY<=at<ENTRY+688}
 out=dict(function=p.FN,cases=len(corpus),executions=len(corpus)*3,streams=list(names),source_words=[len(w) for w in programs],retail_words=172,frame=64,public_memory_and_all_vertex_RGBA_bytes_equal=True,independent_wrapped_low32_product_and_arithmetic_shift_model=True,original_RGB_stores=stores,original_words_visited=len(indexes),unvisited_original_indices=sorted(set(range(172))-indexes),native_or_aliased_data_qualification_not_claimed=True,private64byte_frame_memory_excluded_from_public_comparison=True,void_ABI_only_pending_full_original_caller_checks=True,return_V0_equality_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'semantic-guest-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
