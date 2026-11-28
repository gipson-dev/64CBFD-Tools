"""Original five-word caller setup and consumed Boolean return, with full child."""
from pathlib import Path
from tools.experiments import game_reference_distance_vector_gate_15184df0_packet as target_packet
from dataclasses import replace
import itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_reference_distance_vector_gate_15184df0_guest as child
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x15186b08;CALL=0x15186b1c;SUCCESS=0x15186b34;REJECT=0x15187160
class Code(WindowCode):
 def __getitem__(self,pc):
  if pc==CALL+8 and self.owner.control=='return':self.owner.r[2]=0
  if pc in self.ends:self.owner.boundary=pc;raise WindowBoundary
  return super().__getitem__(pc)
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();master=(B/'conker/asm/1B1600.s').read_text();body=master.split('glabel func_15186794\n',1)[1].split('endlabel func_15186794',1)[0];rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body);blob=struct.pack('>'+str(len(rows))+'I',*[int(w,16)for _,_,w in rows]);assert len(rows)==711 and blob==rom[0x1b3c44:0x1b4760];(O/'original-parent.bin').write_bytes(blob)
 token=struct.pack('>I',0xc000000|((child.ENTRY>>2)&0x3ffffff));hits=[i for i in range(0,len(rom)-3,4)if rom[i:i+4]==token];assert hits==[0x1b3fcc]
 window=list(struct.unpack_from('>11I',rom,0x1b3fb8));routes=child.streams();seen=set();cases=[]
 for d,v,s,m,p in itertools.product(child.cases.DISTANCES,range(8),range(7),(0,1),(0,8)):
  i=len(cases);cases.append(child.cases.Case((0,1,25)[i%3],(i//3)%3,(i//9)%7,d,0,s,v,m,p,i%3))
 for a,r,c,p in itertools.product((0,1,25),range(3),range(7),(0,8)):cases.append(child.cases.Case(a,r,c,2000,0,0,0,1,p,c%3))
 def run(words,c,control=None):
  outputs=tuple(child.STACK+c.phase+n for n in(0xd8,0xd4,0xd0));initial=child.fixture(c,outputs);child.put(initial,child.STACK+c.phase+0x13c,c.record);wanted,answer,expectedcalls=child.reference(initial,c,outputs)
  ws=window[:]
  if control=='pointer':ws[0]=(ws[0]&0xffff0000)|0xd4
  connected={child.ENTRY+4*i:w for i,w in enumerate(words)};m=child.Oracle(ws,c,initial,entry=WINDOW,connected=connected,outputs=outputs);m.r[17]=child.U(c.actor);before=m.r[:];m.control=control;m.code=Code(m.code,m);m.code.ends=(SUCCESS,REJECT)
  record=m.record_call
  def record_call(t):
   if t==child.ENTRY:
    args=tuple(map(child.U,m.arguments(5)));assert args==(child.U(c.actor),child.U(c.record),*outputs);m.calls.append((t,args));m.events.append(('CALL',t,args))
   else:record(t)
  m.record_call=record_call
  try:m.run()
  except WindowBoundary:pass
  else:raise AssertionError('caller did not reach the scoped boundary')
  assert m.boundary==(SUCCESS if answer else REJECT)and m.r[2]==child.U(c.actor+1)and m.r[29]==child.STACK+c.phase and m.r[31]==CALL+8
  assert child.public(m.memory)==child.public(wanted)and[memory for t,memory in m.calls if t!=child.ENTRY]==[a for _,a in expectedcalls]
  assert m.r[16:24]==before[16:24]
  expectedcells,_,_,_=child.cases.expected(c)
  assert [child.read(m.memory,p)for p in outputs]==expectedcells[6:9]
  return m
 for c in cases:
  models=[run(ws,c)for _,ws in routes];assert all(child.state(m)==child.state(models[0])and m.boundary==models[0].boundary for m in models[1:]),c;seen.update(models[0].visits)
 controls=[]
 for mode in('pointer','return'):
  try:run(routes[0][1],child.cases.Case(actor=1,distance=1),mode)
  except AssertionError:controls.append(mode)
  else:raise AssertionError(('ineffective caller control',mode))
 assert sum(WINDOW+4*i in seen for i in range(11))==11
 q=dict(direct_JAL_ROMs=[hex(p)for p in hits],original_parent_words_pinned=711,original_window_words=11,original_window_words_executed=11,child_reachable_words_executed=sum(child.ENTRY+4*i in seen for i in range(109)),caller_cases=len(cases),connected_executions=4*len(cases),ABI='s32(s32 actorIndex,s32 recordIndex,f32 *x,f32 *y,f32 *z)',five_original_argument_words_qualified=True,caller_consumes_Boolean_return=True,three_distinct_stack_outputs_checked=True,provider_boundaries_opaque=True,effective_pointer_and_return_controls=controls,complete_original_parent_qualified=False,source_installed=target_packet.installed(),matching_credit=0);(O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
