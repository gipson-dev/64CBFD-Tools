"""All original JAL/delay boundaries; full parent-function execution not claimed."""
from dataclasses import replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.tests import game_player_status_setter_15085710_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary

class BoundaryMachine(g.Machine):
 def record_call(self,target):
  super().record_call(target);self.target_initial=dict(self.memory);self.target_arguments=self.calls[-1][1]

@lru_cache(maxsize=13)
def original(fn):
 path=p.O/('original-caller-'+fn+'.bin');rows=json.loads((p.O/'corrected-census.json').read_bytes())['original_full_callers'];row=next(r for r in rows if r['function']==fn);assert p.sha(path)==row['SHA256'];return path.read_bytes()

def run_boundary(row,c,target):
 image=original(row['function']);pc=int(row['source'],0);offset=pc-int(row['function'][5:],16);body=list(struct.unpack_from('>2I',image,offset));delay=body[1]
 assert body[0]>>26==3 and ((pc+4)&0xf0000000)|((body[0]&0x3ffffff)<<2)==g.ENTRY
 connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target));m=BoundaryMachine(body,c,entry=pc,connected=connected,initial=g.fixture(c,g.context(c),g.ENTRY));op,rs,rt,rd,fn=delay>>26,delay>>21&31,delay>>16&31,delay>>11&31,delay&63;imm=g.H(delay)
 # Give each delay operand backed input without introducing a provider hook.
 if op in (32,33,35,36,37):
  if rs!=29:m.r[rs]=0x70008000
  value=c.slot if rt==4 else c.field if rt==5 else c.value;size=1 if op in (32,36) else 2 if op in (33,37) else 4
  for i in range(size):m.memory[g.U(m.r[rs]+imm+i)]=0
  g.put(m.memory,g.U(m.r[rs]+imm),value,size)
 elif op==0 and fn in (33,37) and rd in (4,5,6):
  assert rs==0 or rt==0
  operand=rs or rt
  if operand:m.r[operand]=g.U(c.slot if rd==4 else c.field if rd==5 else c.value)
 elif op in (40,41,43):
  size=1 if op==40 else 2 if op==41 else 4
  for i in range(size):m.memory[g.U(m.r[rs]+imm+i)]=0xa5
 elif op==0 and fn in (0,2,3) and rd in (4,5,6):
  shift=delay>>6&31;value=c.slot if rd==4 else c.field if rd==5 else c.value
  if rt:m.r[rt]=g.U(value<<shift) if fn in (2,3) else g.U(value)
 else:assert delay==0 or op==9 or op==0 and fn in (0,2,3,33,37) and rd not in (4,5,6),(hex(pc),hex(delay))
 before=dict(m.memory);regs=m.r[:];effective=regs[4:7]
 if op==9:
  if rt in (4,5,6):effective[rt-4]=g.U(regs[rs]+imm)
 elif op==0 and fn in (33,37) and rd in (4,5,6):effective[rd-4]=g.U(regs[rs]+regs[rt]) if fn==33 else regs[rs]|regs[rt]
 elif op==0 and fn in (0,2,3) and rd in (4,5,6):
  shift=delay>>6&31;effective[rd-4]=g.U(regs[rt]<<shift if fn==0 else regs[rt]>>shift if fn==2 else g.S(regs[rt])>>shift)
 elif op in (32,33,35,36,37):
  value=g.read(before,g.U(regs[rs]+imm),size);value=g.B(value) if op==32 else g.H(value) if op==33 else value
  if rt in (4,5,6):effective[rt-4]=g.U(value)
 elif op in (40,41,43):g.put(before,g.U(regs[rs]+imm),regs[rt],size)
 effective=tuple(effective);actual=replace(c,slot=effective[0],field=effective[1],value=effective[2])
 # The caller may change the slot in its delay; back that record before the JAL.
 backing=g.fixture(actual,m.s)
 for at,value in backing.items():
  if at not in m.memory:m.memory[at]=value;before[at]=value
 end=pc+8;m.code[end]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,)
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('Caller boundary not reached')
 assert m.calls==[(g.ENTRY,effective)],('Arguments',hex(pc),hex(delay),c,m.calls,effective)
 assert m.target_arguments==effective and m.target_initial==before,('Boundary RAM',hex(pc),hex(delay),c,[(hex(a),before.get(a),m.target_initial.get(a)) for a in set(before)|set(m.target_initial) if before.get(a)!=m.target_initial.get(a)][:16])
 assert m.memory==g.reference(before,actual,m.s,home=g.STACK+c.phase),(row,c,'callee RAM')
 assert m.r[29]==regs[29] and m.r[31]==end and m.f==m.initial_fprs
 return m,dict(address=hex(pc),delay=hex(delay),opcode=op)

def main():
 census=json.loads((p.O/'corrected-census.json').read_bytes());rows=census['incoming_control_edges'];assert len(rows)==25
 programs=g.streams(g.symbols());cases=[g.Case(field=f,slot=s,value=v,old=old,mode=flags,gate=flags>>1,second=flags&1,phase=phase) for f,s,v,old,flags,phase in itertools.product((0,3,6,10,11,12),(0,254,255,65535),(1,0x80000000),(0x7fffffff,0x80000000),(0,3),(0,8))]
 count=0;delays={}
 for row in rows:
  for c in cases:
   machines=[]
   for i in (0,2,3):
    m,info=run_boundary(row,c,programs[i]);machines.append(m);delays[info['address']]=info
   assert g.state(machines[0])==g.state(machines[1])==g.state(machines[2]);count+=1
 out=dict(function=p.FN,original_call_sites=25,original_parent_functions=13,caller_owners=10,cases_per_site=len(cases),boundary_cases=count,executions=count*3,three_word_void_interface=True,original_JAL_and_delay_words_executed=True,delay_results_independently_checked=True,all_target_input_homes_and_RAM_checked=True,full_parent_function_execution_claimed=False,raw_shorter_return_packet_covered_in_leaf_tests=True,delays=sorted(delays.values(),key=lambda r:r['address']),source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
