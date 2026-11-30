from tools.experiments import game_surface_effect_spawn_151cf898_packet as target_packet
"""Both complete18-word original callers connected to target/factory/copy."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_surface_effect_spawn_151cf898_guest as g
O=g.O
def check(program,c,which,minimum=0,delta=0,base=None,starting_fcsr=0):
 entry=(0x150af2e0,0x150cf530)[which];home=g.STACK+c.phase-24
 if which==0:
  c=replace(c,height=g.bits(float(minimum+delta)),lower=g.bits(float(minimum)),fcsr=starting_fcsr)
 else:
  c=replace(c,owner=g.m.symbol_table['D_800CC2D0'])
  base=g.bits((c.seed-128)*.5)if base is None else base
  height,flags=g.calc(base,g.bits(300.),0,starting_fcsr&3)
  c=replace(c,height=height,lower=g.bits(-10000.),fcsr=(starting_fcsr&~0x3f000)|flags)
 memory=g.fixture(c);g.put(memory,g.DESC+2,minimum,2);g.put(memory,g.DESC+8,delta,2)
 if which:g.put(memory,c.owner+0x18,base)
 expected,service=g.reference(memory,c,home)
 code=dict(zip(range(g.ENTRY,g.ENTRY+436,4),program))
 words=list(struct.unpack('>18I',(O/('original-caller-'+f'{entry:x}'+'.bin')).read_bytes()))
 args=(c.owner,g.DESC)if which==0 else(0xabcdef01,)
 x=g.Machine(words,c,memory,entry=entry,arguments=args,extra=code,home=home);x.fcsr=starting_fcsr;x.run()
 assert x.entries==[(c.owner,c.height,c.lower)]
 assert x.calls==service.calls and x.service.observations==service.observations,('caller boundary',which,c,x.service.observations[:1],service.observations[:1])
 assert g.public(x.memory,c)==g.public(expected,c),('caller public memory',which,c)
 assert x.fcsr==service.fcsr
 return x
def cases():
 for which,identity,flags in itertools.product(range(2),range(256),range(8)):
  c=g.Case(seed=identity,identity=identity,attached=not(flags&1),hit=(flags>>1)&1,outcome=(flags>>2)&1,
           mode=7 if identity&2 else 0,phase=8 if identity&1 else 0,rng=(0,130,131,0x80000000,0xffffffff)[identity%5])
  yield c,which,(identity-128)*128,32767-identity*255,None,0
def main():
 target_packet.prepare()
 programs=g.streams();count=0;seen=[set(),set()]
 values=list(cases())
 for minimum,delta,phase,mode,outcome in itertools.product((-32768,-1,0,1,32767),(-32768,-1,0,1,32767),(0,8),(0,7),(0,1)):
  values.append((g.Case(mode=mode,phase=phase,outcome=outcome,identity=255),0,minimum,delta,None,0))
 for base,phase,mode,hit,outcome,rm in itertools.product((0,0x80000000,g.bits(-300.),g.bits(1e10)),(0,8),(0,7),(0,256),(0,1),(0,3)):
  values.append((g.Case(mode=mode,phase=phase,hit=hit,outcome=outcome),1,0,0,base,rm))
 for c,which,minimum,delta,base,rm in values:
  xs=[check(p,c,which,minimum,delta,base,rm)for p in programs]
  assert all(g.state(x)==g.state(xs[0])for x in xs[1:]);seen[which].update(xs[0].visits);count+=1
 assert all(all(entry+4*i in visited for i in range(18))for entry,visited in zip((0x150af2e0,0x150cf530),seen))
 report=dict(cases_per_stream=count,streams=4,executions=count*4,both_complete18_word_callers=True,
             all36_caller_words_executed=True,all256_unsigned_attachment_identities=True,
             signed_halfword_height_sum_and_lower_bound=True,global_actor_height_plus300_and_minus10000=True,
             target_factory_copy_connected=True,void_return_ignored_by_callers=True,
             all_public_memory_calls_observations_and_literal_stream_states=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
