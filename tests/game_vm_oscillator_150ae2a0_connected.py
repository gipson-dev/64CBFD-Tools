from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Bounded finite phase wrapping through the actual 24-word retail helper."""
import itertools,json,struct,functools
from tools.tests import game_vm_oscillator_150ae2a0_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
O=g.O

@functools.lru_cache(maxsize=1)
def backing():
    hits=[]
    for address,data in sections(O/'baseline/conker/build/conker.us.elf').values():
        if address<=0x800a56a4<address+len(data):hits.append(data[0x800a56a4-address:0x800a56a8-address])
    assert len(hits)==1;return hits[0]

def wrap(value,period):
    value=g.floating(value);bound=g.floating(period);steps=0
    while value>=bound:value=g.floating(g.fbits(value-bound));steps+=1;assert steps<100
    while value<0:value=g.floating(g.fbits(value+bound));steps+=1;assert steps<100
    return g.fbits(value)

class Connected(g.Machine):
    def __init__(self,w,c):
        super().__init__(w,c);self.code.update(zip(range(g.WRAP,g.WRAP+96,4),struct.unpack('>24I',(O/'func_15144B68-original.bin').read_bytes())))
        for i,b in enumerate(backing()):self.memory[0x800a56a4+i]=b
    def hook(self,t):assert t==g.SINE;super().hook(t)

def main():
    target_packet.prepare()
    words=g.streams();period=struct.unpack('>I',backing())[0];count=0;visited=set()
    for x,z,time,phase in itertools.product((-20.,-6.3,-0.,0.,0.25,6.28,6.3,20.),(-6.3,0.,6.3),(0.,.5,-1.,10.),(0,8)):
        c=g.Case(time=g.fbits(time),phases=(g.fbits(x),g.fbits(z)),phase=phase);initial=g.fixture(c)
        p0=wrap(g.add(g.get(initial,c.record+0x178),g.mul(c.coefs[0],c.time)),period)
        p1=wrap(g.add(g.get(initial,c.record+0x17c),g.mul(c.coefs[1],c.time)),period)
        model=g.Semantics(g.Case(**{**c.__dict__,'results':(p0,p1,*c.results[2:])}));model.run();machines=[]
        for w in words:
            machine=Connected(w,c);assert g.finish(machine)is None
            expected=g.public(model.m);actual=g.public(machine.memory)
            for i,b in enumerate(backing()):expected[0x800a56a4+i]=b
            assert machine.r[2]==1 and g.saved(machine)and actual==expected and machine.calls==model.calls
            visited.update(machine.visits);machines.append(machine)
        assert all(g.state(m)==g.state(machines[0])for m in machines);count+=1
    q=dict(cases=count,executions=count*4,actual_wrap_helper_words=24,wrap_words_reached=len({p for p in visited if g.WRAP<=p<g.WRAP+96}),four_streams_full_state_equal=True,independent_iterative_binary32_wrap_reference=True,read_only_original_period_bits=hex(period),sine_remains_typed_opaque_provider=True,finite_terminating_range_only=True,hardware_FCSR_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
