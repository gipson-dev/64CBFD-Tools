"""Actual 17-word dispatch/result window, table index19, and connected child."""
from pathlib import Path
from tools.experiments import game_material_tile_transition_150d83d8_packet as target_packet
from dataclasses import replace
import json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_material_tile_transition_150d83d8_behavior as child
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x15030578;CLEANUP=0x150305ac;CONTINUE=0x150305bc;TABLE=0x800841c0
class Caller(child.Oracle):
 def record_call(self,t):
  assert t==child.ENTRY;args=tuple(self.arguments(2));assert args==(child.owner(self.case),child.ACTOR)
  self.calls.append((t,args));self.events.append(('CALL',t,args))
def machine(words,c,selector,window,table):
 m=Caller(words,c);a=child.owner(c);m.memory[a+7]=selector;m.memory.update({TABLE+i:b for i,b in enumerate(table)})
 m.r[17]=a;m.r[19]=child.ACTOR;m.r[18]=0
 code=dict(zip(range(START,CONTINUE,4),window));code.update(zip(range(child.ENTRY,child.ENTRY+len(words)*4,4),words));code[CLEANUP]=code[CONTINUE]=0
 m.code=WindowCode(code,m);m.code.ends=(CLEANUP,CONTINUE);m.entry=START
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('caller boundary not reached')
 return m
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();body=rom[0x5d918:0x5dfa4];assert len(body)==419*4
 table=rom[0x228c80:0x228cec];assert len(table)==27*4 and struct.unpack_from('>I',table,19*4)[0]==child.ENTRY
 window=struct.unpack_from('>17I',rom,0x5da28);assert window[8]==0x0320f809
 calls=[];pointers=[]
 for at in range(0,len(rom)-3,4):
  w=struct.unpack_from('>I',rom,at)[0]
  if w==child.ENTRY:pointers.append(at)
  if w>>26 in(2,3)and(w&0x3ffffff)*4==child.ENTRY&0xfffffff:calls.append(at)
 assert not calls and pointers==[0x228ccc]
 (O/'original-parent.bin').write_bytes(body);(O/'original-callback-table.bin').write_bytes(table)
 rows=[c for c in child.corpus()[::29]if child.reference(child.fixture(c),c)[1]];routes=child.streams();runs=0;coverage=set()
 for i,c in enumerate(rows):
  c=replace(c,phase=(i&1)*8,realm=i%3)
  for selector in(0,19):
   initial=child.fixture(c);initial[child.owner(c)+7]=selector;initial.update({TABLE+j:b for j,b in enumerate(table)})
   wanted=child.reference(initial,c)[0]if selector else initial
   for name,words in routes:
    m=machine(words,c,selector,window,table)
    assert child.public(m.memory,c)==child.public(wanted,c),(c,selector,name)
    assert CONTINUE in m.visits and m.r[18]==0
    assert len(m.calls)==(1 if selector else 0)
    coverage.update(m.visits);runs+=1
 bad=routes[2][1][:];assert bad[100]==0x00001025;bad[100]=0x24020001
 control=machine(bad,c,19,window,table);assert CLEANUP in control.visits and CONTINUE not in control.visits and control.r[18]==1
 q=dict(connected_runs=runs,registered_pointer_rom='0x228CCC',actual_table_entries=27,actual_table_index=19,
  full_parent_words_pinned=419,original_dispatch_window_words=17,window_words_executed=sum(START+4*i in coverage for i in range(17)),
  child_words_executed=sum(child.ENTRY+4*i in coverage for i in range(110)),two_pointer_ABI=True,
  zero_selector_skips=True,caller_consumes_zero_result=True,effective_nonzero_result_control=True,
  full_parent_qualified=False,other_parent_providers_executed=False,source_installed=target_packet.installed(),matching_credit=0)
 assert q['window_words_executed']==13
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
