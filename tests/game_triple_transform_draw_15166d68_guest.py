from tools.experiments import game_triple_transform_draw_15166d68_packet as target_packet
"""Independent graphics contract, byte aliases and literal access-cut states."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_triple_transform_draw_15166d68_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x15166D68;STACK=q.STACK;NODE=0x80000;OUTPUT=0x60000;VERTEX=m.symbol_table['D_8008B3E0']
put,read,u32=q.put,q.read,q.u32
@dataclass(frozen=True)
class Case:
 countdown:int=10
 view:int=0x1234FFFF
 alias:int=-1
 private:int=0
 phase:int=0
 seed:int=0
def node(c):return NODE
def output(c):return STACK+c.phase+8 if c.private else NODE+c.alias if c.alias>=0 else OUTPUT+8*(c.seed%2)
def public(mem,c):return{a:b for a,b in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def data(mem,p,n):return bytes(mem[p+i]for i in range(n))
def fixture(c):
 mem={}
 for p,n in((STACK+c.phase-2048,2560),(NODE-16,0x410),(OUTPUT-16,0x410)):
  for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
 mem[NODE+0xD0]=c.countdown;return mem
def reference(initial,c,home=None,record=None,start=None,vertex=None,endian='big'):
 mem=dict(initial);record=node(c)if record is None else record;start=output(c)if start is None else start;vertex=VERTEX if vertex is None else vertex;p=start
 if home is not None:
  for i,b in enumerate(u32(c.view).to_bytes(4,endian)):mem[home+8+i]=b
 def word(value):
  nonlocal p
  for i,b in enumerate(u32(value).to_bytes(4,endian)):mem[p+i]=b
  p+=4
 for k in range(3):
  word(0xDA380003);word(record+0x10+64*k)
  word(0x0100600C);word(vertex)
  coordinate=0x2800-((mem[record+0xD0]<<12)//10)
  for index,(horizontal,t)in enumerate(((0,0x2000),(0,0x2000),(0,0x2400),(0x800,0x2000),(0x800,0x2000),(0x800,0x2400))):
   word(0x02140000+2*index);word(((coordinate+horizontal)<<16)+t)
  for a,b,z in((5,3,0),(2,5,0),(1,4,5),(1,5,2)):
   word(0x05000000|(a*2<<16)|(b*2<<8)|(z*2));word(0)
 assert p==start+288;return mem,p
class Machine(q.FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  self.c=c;self.home=STACK+c.phase
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(output(c),node(c),u32(c.view))if arguments is None else arguments,s={},connected=connected)
  self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=0;self.fp_operations=[]
 def record_call(self,t):raise AssertionError('Leaf must not call '+hex(t))
 def hook(self,t):raise AssertionError('Leaf must not call '+hex(t))
def state(x):return q.state(x)
def check(words,c):
 x=Machine(words,c).run();expected,end=reference(x.initial,c,home=x.home)
 assert(public(x.memory,c),data(x.memory,output(c),288),x.r[2])==(public(expected,c),data(expected,output(c),288),end),('graphics contract',c,x.r[2],end)
 assert not x.calls and x.f==x.before_f
 assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30,31));return x
def streams():
 rows=[list(struct.unpack('>129I',(O/'original-function.bin').read_bytes()))]
 for n in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):rows.append(m.bound_blob(*m.payload(O/n,m.FN),m.symbol_table))
 assert all(w==rows[0]for w in rows);return rows
def cases():
 rows=[Case(countdown=v,seed=v,phase=8*(v%2))for v in range(256)]
 rows.extend(Case(countdown=v,alias=a,seed=v^a,phase=8*(v%2))for a,v in itertools.product((0,0x80,0xB8,0xC0,0xC8,0xD0),range(256)))
 rows.extend(Case(countdown=v,view=view,private=p,phase=phase,seed=i)for i,(v,view,p,phase)in enumerate(itertools.product((0,1,5,10,255),(0,0x7FFF,0x8000,0xFFFF,0x1234FFFF),(0,1),(0,8))))
 return rows
def main():
 target_packet.prepare()
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert all(state(x)==state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
 prefixes=0
 for c in(Case(),Case(countdown=255),Case(alias=0xC0),Case(alias=0xC8),Case(alias=0x80),Case(private=1,phase=8)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for w in programs:
    x=Machine(w,c);x.cut=cut
    try:x.run();raise RuntimeError('missing access cut')
    except q.AccessBoundary:xs.append(x)
   assert all(state(x)==state(xs[0])for x in xs[1:]);prefixes+=1
 missing=set(range(ENTRY,ENTRY+516,4))-seen;assert missing=={ENTRY+4*i for i in(49,53,54,55)},sorted(hex(i)for i in missing)
 assert programs[0][30]==0x2414000A and programs[0][47]==0x16800002 and programs[0][51]==0x16810004
 controls=[]
 for label,old,new in[('wrong-divisor',0x2414000A,0x24140009),('wrong-countdown-byte',0x920E00D0,0x920E00D1),('wrong-matrix-cursor',0x260A0010,0x260A0018),('wrong-ST-height',0x25862000,0x25862001),('wrong-triangle',0x37390600,0x37390800),('wrong-loop-bound',0x240100C0,0x24010080)]:
  bad=programs[0][:];assert bad.count(old)==1;bad[bad.index(old)]=new
  try:check(bad,Case());raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert 'graphics contract'in str(e),str(e)
  controls.append(label)
 report=dict(cases_per_stream=len(rows),executions=4*len(rows),streams=4,retail_words=129,executed_words=125,unreachable_constant_division_guard_words=[49,53,54,55],constant_divisor_CFG_assertions=True,fault_prefix_quads=prefixes,raw_and_normalized_literal_full_states_equal=True,commands=36,output_bytes=288,all256_countdown_bytes=True,six_record_output_alias_offsets=True,source_countdown_reload_after_matrix_and_vertex_writes=True,guest_incoming_home_aliases=True,all_saved_GPR_FPR_and_return_cursor=True,independent_graphics_contract=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
