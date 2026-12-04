"""Execute the authentic callback installer window with actual table entry38."""
import json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.tests import game_object_group_callbacks_15113e54_guest as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY,END,CMD,TABLE=0x1509EBBC,0x1509ED5C,0x130000,0x80088C90
def main():
 whole=(p.O/'original-registration-func_1509E900.bin').read_bytes();meta=json.loads((p.O/'original-registration.json').read_bytes());assert p.hashlib.sha256(whole).hexdigest()==meta['sha256']
 rom=(p.R/'conker/conker.us.bin').read_bytes();off=int(meta['prepared_offset'],16);assert rom[off:off+len(whole)]==whole
 start=ENTRY-int(meta['address'],16);words=list(struct.unpack('>22I',whole[start:start+88]));elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,TABLE+38*12,12);table=elf[at:at+12];assert table==struct.pack('>3I',g.PROVIDER,0,0)
 results=[]
 for arg in (38,39):
  c=g.Case(provider=1);memory=g.fixture(c);memory.update({CMD+i:0 for i in range(16)});g.put(memory,CMD+8,arg);g.put(memory,g.A+0x38,g.SERVICE_A)
  for slot in (38,39):
   pos=elf_slot_offset(elf,TABLE+slot*12,12)
   for i,value in enumerate(elf[pos:pos+12]):memory[TABLE+slot*12+i]=value
  m=g.Machine(words,c,memory=memory,entry=ENTRY,arguments=());m.r[2]=g.A;m.r[16]=CMD;m.window_end=END;m.code=g.provider.WindowCode(dict(m.code),m)
  try:m.run()
  except g.provider.WindowBoundary:pass
  else:raise AssertionError('Installer window did not reach original end branch')
  expected=g.PROVIDER if arg==38 else 0x1511DBC4;assert (g.read(m.memory,g.A+0x38),g.read(m.memory,g.A+0x78),m.memory[g.A+0x92])==(expected,0,0)
  assert not m.calls;results.append(dict(index=arg,callback=hex(expected),visited_words=len(m.visits&set(range(ENTRY,ENTRY+88,4))),branch_stop_observed=True))
 out=dict(function=p.FN,original_registry='func_1509E900',original_full_body_words=285,executed_window_words=22,window_entry=hex(ENTRY),window_end=hex(END),entry38_provider='func_151193F4',entry39_control_provider='func_1511DBC4',callback_pointer_installed_at_object_offset='0x38',actual_original_table_bytes=True,full_registry_execution_or_restoration_not_claimed=True,results=results,source_installed=False,matching_credit=0)
 (p.O/'registry-window.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
