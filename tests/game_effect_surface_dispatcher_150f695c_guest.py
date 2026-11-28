"""Concrete original/raw guest states, semantic packets and access-fault pairs."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
from dataclasses import replace
import json,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_effect_surface_dispatcher_150f695c_reference as cases
from tools.experiments import game_effect_surface_dispatcher_150f695c_objects as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests import game_paired_actor_initializer_151951e0_guest as fp
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class Oracle(fp.Oracle):
 def __init__(self,words,c,entry=cases.ENTRY,connected=None,memory=None,arguments=None):
  self.c=c;FactoryOracle.__init__(self,words,cases.fixture(c)if memory is None else memory,c,entry=entry,arguments=(*cases.pointers(c),c.fraction,cases.EMITTER)if arguments is None else arguments,connected=connected)
  self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr;self.counts={};self.observations=[];self.emitted=None
 def execute(self,w):
  op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and fmt==16 and fn in(0,2):
   self.f[fd],flags=cases.arithmetic(self.f[fs],self.f[ft],fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags;self.r[0]=0
  elif op==17 and fmt==16 and fn==60:
   self.condition=cases.floating(self.f[fs])<cases.floating(self.f[ft]);self.fcsr&=~0x3f000;self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  n={cases.DECODE:13,cases.RNG:0,cases.QUERY:2,cases.EMIT:16,cases.ENTRY:6}[t];args=tuple(map(cases.U,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args));self.counts[t]=self.counts.get(t,0)+1
  self.observations.append(dict(target=t,args=args,before=dict(cases.public(self.memory))))
  if t==cases.EMIT:
   self.emitted=dict(position=tuple(cases.read(self.memory,args[0]+j*4)for j in range(3)),velocity=tuple(cases.read(self.memory,args[1]+j*4)for j in range(3)),surface=cases.surface_fields(self.memory,args[11],args[7]))
 def hook(self,t):
  value=cases.effect(self.memory,self.c,t,self.calls[-1][1],self.counts[t])
  for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=cases.U(value)
  if t==cases.RNG:self.f[0]=value
def check(ws,c):
 m=Oracle(ws,c).run();expected,calls,steps,packet,fcsr=cases.reference(m.initial,c)
 assert m.calls==calls,('calls',c,m.calls,calls)
 assert cases.public(m.memory)==cases.public(expected),('public bytes',c)
 assert m.observations==steps and m.emitted==packet,('call observations/packet',c)
 assert m.fcsr==fcsr,('final FCSR',c,m.fcsr,fcsr)
 assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
 return m
def main():
 target_packet.prepare()
 retail=objects.original();raw=objects.bound(O/'selected-owner.o');rows=cases.cases();coverage=[set(),set()];paths=set()
 for c in rows:
  a,b=[check(ws,c)for ws in(retail,raw)]
  assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.calls,a.events,a.trace,a.condition)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.calls,b.events,b.trace,b.condition),('Complete terminal state',c)
  for k,m in enumerate((a,b)):coverage[k].update(m.visits)
  paths.add((a.calls[-1][1][7],a.calls[-1][1][13]))
 assert paths=={(0,0),(1,0),(1,1)}
 assert all(s=={cases.ENTRY+i*4 for i in range(103)}for s in coverage),[sorted({cases.ENTRY+i*4 for i in range(103)}-s)for s in coverage]
 faults=0
 for c in(cases.Case(),cases.Case(mode=15,alias=1,phase=8,floats=(cases.bits(.1),cases.bits(.125),cases.bits(.25))),cases.Case(mode=18,floats=(cases.bits(.1),cases.bits(.875),cases.bits(.75)))):
  full=check(retail,c)
  for cut in range(full.all_accesses):
   stopped=[]
   for ws in(retail,raw):
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('access cut not fired')
    stopped.append(m)
   a,b=stopped;assert(a.memory,a.calls,a.events,a.trace)==(b.memory,b.calls,b.events,b.trace),('fault observation prefix',c,cut);faults+=1
 q=dict(cases_per_stream=len(rows),streams=2,executions=len(rows)*2,all103_words_executed=True,all_three_optional_paths=True,all_four_rounding_modes=True,all256_metadata_bytes=True,complete_terminal_memory_registers_and_FCSR_equal=True,ordered_accesses_calls_and_defined_packets_equal=True,access_fault_pairs=faults,complete_fault_prefix_memory_calls_and_trace_equal=True,raw_literal_fault_GPR_EPC_equality_claimed=False,provider_and_emitter_internals_opaque=True,native_incoming_home_mutation_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
