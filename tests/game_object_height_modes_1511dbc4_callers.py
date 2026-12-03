"""Execute the entire original callback dispatcher on both target call paths."""
import json, struct
from tools.tests import game_object_height_modes_1511dbc4_guest as g
from tools.experiments import game_object_height_modes_1511dbc4_match as p
CALLER=0x15113E54;TABLE=0x90000
class Caller(g.Machine):
 def __init__(self,program,c,path,gate=0,answer=None):
  memory=g.fixture(c);self.entry_calls=[];self.override=answer;self.overrides=0
  for name,value in [('D_800DBEF0',1 if path==0 else 0),('D_800DBF98',0),('D_800DBEF4',g.OBJ),
                     ('D_80087380',0 if path==0 else 1),('D_800D23C0',TABLE)]:g.put(memory,g.SYMS[name],value)
  memory.update({TABLE+i:0 for i in range(32)});g.put(memory,TABLE+2,1,2);g.put(memory,TABLE+8,0x2000,2)
  memory[g.OBJ+0x6f]=0 if gate==1 else 0x40;memory[g.OBJ+0x6e]=1 if gate==2 else 0
  g.put(memory,g.OBJ+0x38,g.ENTRY)
  words=list(struct.unpack('>127I',(p.O/'original-caller-func_15113E54.bin').read_bytes()))
  super().__init__(words,c,memory=memory,entry=CALLER,connected=dict(zip(range(g.ENTRY,g.ENTRY+468,4),program)))
 def record_call(self,target):
  if target==g.ENTRY:
   args=self.arguments(1);assert args==(g.OBJ,);self.entry_calls.append((self.current_pc,args))
  else:super().record_call(target)
 def execute(self,w):
  returning=w==0x27bd0028 and self.r[29]==g.STACK+self.c.phase-64-40
  super().execute(w)
  if returning and self.override is not None:self.r[2]=self.override;self.overrides+=1

def verify(program,c,path,gate=0,answer=None):
 m=Caller(program,c,path,gate,answer).run()
 if gate:expected,calls,obs,env=m.initial,[],[],g.fp.Env(c.rm)
 else:expected,calls,obs,env=g.reference(m.initial,c)
 assert len(m.entry_calls)==(0 if gate else 1)
 assert g.public(m.memory)==g.public(expected),('caller public memory',c,path,gate)
 assert m.calls==calls and m.fp_observations==obs and (m.env.rm,m.env.flags,m.env.log)==(env.rm,env.flags,env.log)
 if answer is not None:assert m.overrides==1
 return m

def main():
 programs=g.streams();seen=set();target_cases=cases=0
 for index in range(256):
  c=g.Case(mode=index%4,fresh=index//4%2,alias=index//8%4,value=(index//3)%16,
           rm=(index//5)%4,mutation=index//32%2,phase=index%2*8,seed=index%7)
  for path,gate in ((0,0),(1,0),(0,1),(1,2)):
   first=verify(programs[0],c,path,gate);seen.update(first.visits)
   for program in programs[1:]:assert g.state(verify(program,c,path,gate))==g.state(first)
   cases+=1;target_cases+=not gate
 controls=0
 for i in range(16):
  c=g.Case(mode=i%4,fresh=i//4%2,value=i,rm=i%4,mutation=i//8)
  for path in (0,1):
   before=verify(programs[0],c,path)
   for answer in (0,0xffffffff,0xdeadbeef,0x80000000):
    after=verify(programs[0],c,path,answer=answer)
    assert (after.r,after.f,after.memory,after.calls)==(before.r,before.f,before.memory,before.calls)
    controls+=1
 look=json.loads((p.O/'read-only-census.json').read_bytes());assert not look['incoming_control_edges'] and look['prepared_aligned_entry_literals']==['0x22d924']
 assert struct.unpack('>3I',(p.O/'original-callback-table-entry.bin').read_bytes())==(g.ENTRY,0,0)
 report=dict(function=p.FN,original_caller='func_15113E54',complete_caller_words=127,caller_frame=64,
             cases=cases,executions=cases*4,target_entered_executions=target_cases*4,
             two_indirect_paths_qualified=True,inactive_flag_and_dead_record_gates=True,
             caller_words_visited=len(seen&set(range(CALLER,CALLER+508,4))),
             callback_argument_object_pointer_checked=True,ignored_return_controls=controls,
             callback_table_entry=39,table_stride=12,pointer_installed_at_object_offset='0x38',
             whole_original_dispatcher_executed=True,registration_is_static_trace=True,
             allocator_and_cosine_are_bounded_services=True,actual_native_original_caller_unclaimed=True,
             source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
