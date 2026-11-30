from tools.experiments import game_triple_transform_draw_15166d68_packet as target_packet
"""Complete 348-word original render-list parent and an independent public contract."""
from dataclasses import dataclass
import itertools,json,struct
from tools.tests import game_triple_transform_draw_15166d68_guest as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x151674F8;RANGE=0x15168F84;SYMS=g.m.symbol_table
TABLE=SYMS['D_8008B4A8'];HEADS=SYMS['D_800DCE50'];DEPTH=SYMS['D_800DD190'];NEXT=SYMS['D_800DD198'];PAGE=SYMS['D_800BE9C0'];BASES=SYMS['D_800BE9C8'];BUDGET=SYMS['D_800BEBA4'];TAG=SYMS['D_8003C8E0'];SELECTOR=0x12345678
@dataclass(frozen=True)
class Case(g.Case):
 row:int=0
 shape:int=2
 mode:int=0
 budget:int=1000
 depth:int=0
 overlap:int=0
def start(c):return g.NODE-16 if c.overlap else g.OUTPUT
def fixture(c):
 mem=g.fixture(c);out=start(c)
 for p,n in((TABLE,104*52),(HEADS,0x340),(NEXT,32),(SYMS['D_800DD1B0'],0x80),(BASES,16)):
  for i in range(n):mem[p+i]=0
 g.put(mem,TABLE+13*52+8,g.ENTRY);mem[TABLE+13*52+0x30]=c.mode;mem[DEPTH]=c.depth
 mem[PAGE]=c.seed%4;g.put(mem,BUDGET,c.budget);g.put(mem,TAG,0);mem[SYMS['D_800D2DAB']]=0
 for i in range(4):g.put(mem,BASES+4*i,out)
 nodes=[g.NODE+0x200*i for i in range(c.shape)]
 for i,p in enumerate(nodes):g.put(mem,p+8,nodes[i+1]if i+1<len(nodes)else 0);mem[p+0xD0]=(c.countdown+i*37)&255
 g.put(mem,HEADS+c.row*0x1A0+13*4,nodes[0]if nodes else 0);return mem,nodes
def reference(initial,c):
 mem=dict(initial);cursor=start(c);invocations=[];home=g.STACK+c.phase-144
 def cmd(a,b):
  nonlocal cursor
  g.put(mem,cursor,a);g.put(mem,cursor+4,b);cursor+=8
 def zbuffer():g.put(mem,cursor,0xD9FFFFFF);g.put(mem,cursor+4,1)
 cmd(0xDA380003,SYMS['D_80089470']);node=g.read(mem,HEADS+c.row*0x1A0+13*4)
 if node:
  g.put(mem,TAG,0x0700000D);mem[SYMS['D_800D2DAB']]=0
  for n,v in(('D_800DD228',0),('D_800DD220',0),('D_800DD224',2),('D_800DD1B0',0xFFFFFFFF),('D_800DD1B4',0xFFFFFFFF),('D_800DD1B8',0xFFFFFFFF),('D_800DD1FC',0),('D_800DD200',0),('D_800DD208',0xFFFFFFFF),('D_800DD20C',0xFFFFFFFF),('D_800DD210',0xFFFFFFFF),('D_800DD218',0),('D_800DD21C',0)):
   g.put(mem,SYMS[n],v)
  for n,v in(('D_800DD1BC',0),('D_800DD1BE',0),*[(f'D_800DD{x:03X}',0xFFFF)for x in range(0x1C0,0x1D0,2)],('D_800DD1F8',0),('D_800DD204',0xFFFF),('D_800DD206',0xFFFF),('D_800DD214',0)):
   g.put(mem,SYMS[n],v,2)
  rollback=cursor;overflow=False;cmd(0xD9FDFFFF,0);mem[DEPTH]=c.depth+1
  while node:
   following=g.read(mem,node+8);g.put(mem,NEXT+4*(c.depth+1),following);before=cursor
   view=((c.view&65535)^32768)-32768;invocations.append((cursor,node,g.u32(view)))
   mem,cursor=g.reference(mem,c,home=home,record=node,start=cursor)
   if c.mode==1 and(cursor-start(c))//8>c.budget:overflow=True;cursor=before
   node=following
  mem[DEPTH]=c.depth
  if (overflow or c.mode==0)and(cursor-start(c))//8>c.budget:
   zbuffer();return mem,rollback,invocations
  g.put(mem,TAG,0)
 zbuffer();cursor+=8;return mem,cursor,invocations
class Parent(g.Machine):
 def __init__(self,words,c,parent=None):
  mem,nodes=fixture(c);self.nodes=nodes;self.invocations=[];self.sites=set();self.range_calls=0;self.leaf_expected=None;self.return_checks=0
  super().__init__(original()if parent is None else parent,c,memory=mem,entry=PARENT,arguments=(start(c),SELECTOR,g.u32(c.view),c.row),connected=dict(zip(range(g.ENTRY,g.ENTRY+516,4),words)))
  self.parent_initial=dict(self.memory)
 def record_call(self,t):
  if t==g.ENTRY:
   a=tuple(map(g.u32,self.arguments(3)));view=g.u32(((self.c.view&65535)^32768)-32768)
   assert a[1]in self.nodes and a[2]==view,('indirect arguments',a,self.nodes,view)
   assert self.memory[DEPTH]==self.c.depth+1,'indirect depth'
   self.invocations.append(a);self.sites.add(self.r[31]-8)
   self.leaf_expected=g.reference(self.memory,self.c,home=self.r[29],record=a[1],start=a[0]);self.leaf_saved=self.r[:];self.leaf_fp=self.f[:];return
  assert t==RANGE,hex(t);a=tuple(self.arguments(3));assert a==(SELECTOR,self.r[29]+0x88,self.r[29]+0x84);self.range_calls+=1;self.range_args=a
 def hook(self,t):
  assert t==RANGE;g.put(self.memory,self.range_args[1],13);g.put(self.memory,self.range_args[2],14)
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=0xDEADBEEF
 def execute(self,w):
  if self.current_pc==g.ENTRY+128*4:
   want,end=self.leaf_expected;assert(g.public(self.memory,self.c),self.r[2])==(g.public(want,self.c),end),'leaf contract'
   assert all(self.r[i]==self.leaf_saved[i]for i in(*range(16,24),28,30,31))and self.f==self.leaf_fp;self.return_checks+=1
  super().execute(w)
 def finish(self):
  self.run();mem,end,invocations=reference(self.parent_initial,self.c)
  assert(g.public(self.memory,self.c),self.r[2],self.invocations)==(g.public(mem,self.c),end,invocations),('parent contract',self.c,self.r[2],end,self.invocations,invocations)
  assert self.range_calls==1 and self.memory[DEPTH]==self.c.depth and self.return_checks==len(self.invocations),('missing return checks',self.return_checks,len(self.invocations))
  assert all(self.r[i]==self.before[i]for i in(*range(16,24),28,29,30,31))and self.f[20:]==self.before_f[20:];return self
def original():return list(struct.unpack('>348I',(g.O/'original-parent.bin').read_bytes()))
def main():
 target_packet.prepare()
 image=(g.m.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,PARENT,1392);assert image[at:at+1392]==(g.O/'original-parent.bin').read_bytes()
 at=elf_slot_offset(image,TABLE+13*52+8,4);assert struct.unpack_from('>I',image,at)[0]==g.ENTRY
 census=json.loads((g.O/'caller-census.json').read_bytes());assert not census['aligned_direct_JAL_sites']and census['draw_callback_offset']==8
 rows=[Case(row=row,shape=shape,mode=mode,budget=budget,view=view,seed=i%17,depth=2*(i%2),phase=8*(i%2))for i,(row,shape,mode,budget,view)in enumerate(itertools.product((0,1),range(3),range(3),(1,3,1000),(0,0x8000,0x1234FFFF)))]
 rows.extend(Case(overlap=1,mode=mode,budget=budget,countdown=v,phase=8)for mode,budget,v in itertools.product(range(3),(1,1000),(0,10,255)))
 seen=set();visits=set();executions=0
 for c in rows:
  xs=[Parent(w,c).finish()for w in g.streams()];assert all(g.state(x)==g.state(xs[0])for x in xs[1:]);seen.update(xs[0].sites);visits.update(xs[0].visits);executions+=4
 assert seen=={0x151677F8,0x151678B0}
 controls=[];c=Case(view=0x8000,mode=1)
 for label,changes in[('descriptor-as-node',[(0x151677F4,0x02802825),(0x151678AC,0x02802825)]),('wrong-view-width',[(0x151677E0,0x00163000),(0x1516789C,0x00163000)]),('lost-cached-next',[(0x151677FC,0xAE200000),(0x151678B4,0xAE200000)])]:
  bad=original()
  for va,w in changes:bad[(va-PARENT)//4]=w
  try:Parent(g.streams()[0],c,parent=bad).finish();raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert any(t in str(e)for t in('indirect arguments','parent contract'))
  controls.append(label)
 bad=g.streams()[0][:];assert bad[116]==0x00801025;bad[116]=0x02001025
 try:Parent(bad,c).finish();raise RuntimeError('ineffective wrong-return-cursor')
 except AssertionError as e:assert 'leaf contract'in str(e)
 controls.append('wrong-return-cursor')
 report=dict(executions=executions,cases_per_stream=len(rows),complete_original_parent_words=348,parent_matches_frozen_production_ELF=True,actual_registration='0x8008B754',both_indirect_sites=[hex(v)for v in sorted(seen)],independent_full_parent_public_contract=True,all_three_argument_words_and_return_cursor=True,all_three_modes_and_budget_rollback=True,nested_depths=[0,2],two_rows_and_two_node_chains=True,record_output_overlap_and_cached_next=True,only_range_selector_opaque=True,pre_post_hooks_zero_in_fixture=True,effective_controls=controls,unexecuted_parent_words=[i for i in range(348)if PARENT+4*i not in visits],source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
