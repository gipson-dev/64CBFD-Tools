from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
"""Fired access prefixes, signed arithmetic traps and supported-opcode controls."""
import json
from dataclasses import replace
from tools.tests import game_huffman_parents_151f8994_guest as g
O=g.O

def initial(c):
 m=g.fixture(replace(c,bank=0)if c.bank==0x1FFFFFFF else c)
 if c.counter==0x7FFFFFFF:
  cursor=g.arithmetic(c.cursor,g.u32(c.counter)>>3)
  for i in range(132):m[g.u32((cursor&~3)+i)]=255
 return m

def main():
 target_packet.prepare()
 programs=g.streams();prefixes=0;coverage=set()
 samples=[g.Case(counter=7,escape=4,packed=255,length=9,limit=4),g.Case(counter=7,tree_depth=3,first=128,second=254,limit=4),g.Case(kind=1,counter=7,packed=15,length=3,limit=8),g.Case(kind=1,counter=0,packed=1,length=2,limit=1),g.Case(kind=1,counter=7,packed=15,limit=8,signs=g.SAMPLES+1)]
 for c in samples:
  entry=g.QUAD if c.kind else g.PAIR;xs=programs[entry];full=g.check(xs[0],c);coverage.update(full.visits)
  for cut in range(full.all_accesses):
   states=[]
   for words in xs:
    m=g.Machine(words,c);m.cut=cut
    try:m.run()
    except g.AccessBoundary:pass
    else:raise AssertionError(('missing fired cut',c,cut))
    states.append(g.state(m))
   assert all(s==states[0]for s in states[1:]);prefixes+=1
 traps=[g.Case(cursor=0x7FFFFFFF,counter=8,limit=0),g.Case(index=0x80000000,limit=1),g.Case(kind=1,counter=0x80000000,limit=0),g.Case(kind=1,index=0x80000000,limit=1),g.Case(bank=0x1FFFFFFF,limit=0),g.Case(counter=0x7FFFFFFF,length=1,limit=2),g.Case(samples=0x7FFFFFFE,packed=17,limit=2),g.Case(signs=0x7FFFFFFF,packed=0,limit=2),g.Case(index=0x7FFFFFFE,limit=0x7FFFFFFF)]
 for c in traps:
  memory=initial(c)
  try:g.reference(c,memory)
  except g.ArithmeticFault:pass
  else:raise AssertionError(('ineffective modeled overflow',c))
  states=[]
  for words in programs[g.QUAD if c.kind else g.PAIR]:
   m=g.Machine(words,c,memory)
   try:m.run()
   except g.ArithmeticFault:pass
   else:raise AssertionError(('missing actual signed trap',c))
   states.append(g.state(m))
  assert all(s==states[0]for s in states[1:])
 controls=[]
 for name,entry,old,new,c in [('wrong-pair-second-output',g.PAIR,0xA6760002,0xA6760000,g.Case(packed=0x52,limit=2)),('wrong-quad-mask',g.QUAD,0x316B0001,0x316B0000,g.Case(kind=1,packed=15,limit=1)),('wrong-quad-rewind',g.QUAD,0x22310001,0x22310000,g.Case(kind=1,packed=1,limit=1)),('wrong-counter-store',g.PAIR,0xACA80000,0xACA20000,g.Case(packed=0x52,limit=2))]:
  bad=list(programs[entry][0]);assert bad.count(old)==1;bad[bad.index(old)]=new
  try:g.check(bad,c)
  except AssertionError as e:assert 'public mismatch'in str(e),str(e)
  else:raise AssertionError(('ineffective control',name))
  controls.append(name)
 for name,old,new,c in [('unsigned-cursor-add',0x00892020,0x00892021,traps[0]),('unsigned-limit-subtract',0x02474822,0x02474823,traps[1])]:
  bad=list(programs[g.PAIR][0]);assert bad.count(old)==(2 if name=='unsigned-limit-subtract'else 1);bad[bad.index(old)]=new;m=g.Machine(bad,c,initial(c));m.run();controls.append(name)
 report=dict(fired_access_prefixes=prefixes,streams=4,signed_arithmetic_trap_cases=len(traps),effective_controls=controls,native_C_not_applicable=True,access_model='Logical big-endian accesses including two aligned word reads for LWL/LWR; not hardware bus or CP0 exception state',source_installed=target_packet.installed(),matching_credit=0)
 (O/'faults.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
