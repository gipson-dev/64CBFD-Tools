"""Original RGB collector and display-list scanner, not heap/runtime emulation."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
import hashlib,itertools,json,struct
def main():
 target_packet.prepare()
 rom=(g.R/'conker/conker.us.bin').read_bytes();pins=json.loads((g.O/'baseline/fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
 code={};providers=[]
 for va,n in ((g.COLLECT,149),(g.SCAN,46)):
  offset=va-0x15000000+0x2d4b0;data=rom[offset:offset+4*n];p=g.O/('func_%08X-original.bin'%va)
  if p.exists():assert p.read_bytes()==data
  else:p.write_bytes(data)
  code.update(zip(range(va,va+4*n,4),struct.unpack('>%dI'%n,data)));providers.append(dict(entry=hex(va),words=n,SHA256=hashlib.sha256(data).hexdigest()))
 cases=[g.Case(flags=f,mask=mask,actors=a,groups=n,pattern=f%4)for f,mask,a,n in itertools.product((0,1,2,4,7,8),(1,15),(0,3),(0,7))]
 cases.extend(g.Case(mutation=m,flags=7)for m in (1,4,5,6,7,8))
 cases.extend(g.Case(fail=f)for f in range(1,10))
 ws=g.streams('shape9');visits=set();faults=0
 for c in cases:
  expected=g.Semantics(g.fixture(c),c)
  try:expected.run();wanted=None
  except g.MemoryBoundary as e:wanted=e.args
  for w in ws:
   m=g.Oracle(w,c,connected=code);failure=g.finish(m)
   assert(g.public(m.memory),m.calls,failure)==(g.public(expected.m),expected.calls,wanted),c
   visits.update(m.visits)
  faults+=wanted is not None
 q=dict(cases=len(cases),executions=len(cases)*2,providers=providers,provider_words_reached=len(set(code)&visits),independent_RGB_allocation_and_command_model=True,original_and_raw_C_equal_to_model=True,fault_cases=faults,actual_heap_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
