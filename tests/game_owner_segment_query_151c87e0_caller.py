from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Complete original 64-word event caller connected to all five query streams."""
from dataclasses import dataclass
import itertools,json,struct
from tools.tests import game_owner_segment_query_151c87e0_guest as g

CALLER,ACTION,EVENT=0x151C86AC,0x151C899C,0x150000
@dataclass(frozen=True)
class Case(g.Case):
    event_code:int=0x20
    flags:int=0x10
    equal:int=1
    selector:int=0
    event_mutation:int=0

def fixture(c):
    m=g.fixture(c)
    m.update({EVENT+i:(i*23+c.seed*11+77)&255 for i in range(32)})
    p=g.owner(c);m[p+0x196]=c.flags&255
    if c.event_code&255==0x3A:
        g.put(m,EVENT,g.ACTOR if c.equal else g.ALT);g.put(m,p+0x138,g.ACTOR);m[EVENT+4]=c.selector&255
    else:
        g.put(m,EVENT,g.ACTOR);g.put(m,EVENT+4,0x12345678 if c.equal else 0x87654321);g.put(m,p+0x138,0x12345678)
    return m

class Service(g.Service):
    def effect(self,t,args,step=None):
        value=super().effect(t,args,step)
        if t==g.DIM and self.c.event_mutation:
            g.put(self.mem,EVENT,g.ALT);self.mem[g.owner(self.c)+0x196]^=0x80
        return value

def action_effect(m,args):
    g.put(m,g.MARK+8,args[0]);g.put(m,g.MARK+12,args[1])
    if args[1]:m[args[1]+0x196]^=0x40

def reference(initial,c):
    m=dict(initial);calls=[];entries=[];observations=[];query_observations=[]
    p=g.owner(c);code=c.event_code&255
    if code==0x20:
        if m[p+0x196]&0x10 and g.read(m,p+0x138)==g.read(m,EVENT+4):
            entries=[(g.ACTOR,p)]
            old=g.Service;g.Service=Service
            try:m,s,value=g.reference(m,c,home=g.STACK+c.phase-24)
            finally:g.Service=old
            calls=[(g.ENTRY,entries[0]),*s.calls];query_observations=s.observations
            if value:
                args=(g.read(m,EVENT),p);calls.append((ACTION,args))
                observations.append((args,g.public_hash(m,c),bytes(m[EVENT+i] for i in range(8))))
                action_effect(m,args)
    elif code==0x3A and g.read(m,p+0x138)==g.read(m,EVENT):
        selector=m[EVENT+4]
        if selector==0:m[p+0x196]|=2
        elif selector==1:m[p+0x196]&=0xFD
        elif selector==2:
            args=(0,p);calls.append((ACTION,args));observations.append((args,g.public_hash(m,c),bytes(m[EVENT+i] for i in range(8))));action_effect(m,args)
    return m,calls,entries,query_observations,observations

class Machine(g.Machine):
    def __init__(self,words,c,caller_words=None):
        body=list(struct.unpack('>64I',(g.O/'original-func_151c86ac.bin').read_bytes())) if caller_words is None else caller_words
        connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(words),4),words))
        super().__init__(body,c,memory=fixture(c),home=g.STACK+c.phase-24,entry=CALLER,
            arguments=(g.owner(c),EVENT,g.u32(c.event_code)),connected=connected)
        self.service=Service(self.memory,c,g.STACK+c.phase-24);self.action_observations=[]
    def record_call(self,t):
        if t==g.ENTRY:
            args=tuple(map(g.u32,self.arguments(2)));assert args==(g.ACTOR,g.owner(self.c))
            self.entries.append(args);self.calls.append((t,args));self.events.append(('ENTRY',t,args))
        elif t==ACTION:
            args=tuple(map(g.u32,self.arguments(2)));self.calls.append((t,args));self.events.append(('CALL',t,args))
            self.action_observations.append((args,g.public_hash(self.memory,self.c),bytes(self.memory[EVENT+i] for i in range(8))))
        else:super().record_call(t)
    def hook(self,t):
        if t!=ACTION:return super().hook(t)
        action_effect(self.memory,self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=0x12345678

def check(words,c,caller_words=None):
    expected,calls,entries,query,action=reference(fixture(c),c)
    m=Machine(words,c,caller_words).run()
    assert m.calls==calls,('caller calls',c,m.calls,calls)
    assert m.entries==entries and m.service.observations==query and m.action_observations==action,('caller snapshots',c)
    assert g.public(m.memory)==g.public(expected),('caller public bytes',c)
    assert m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for code in range(256):
        for equal in (0,1):yield Case(event_code=0xABCD0000|code,equal=equal,selector=code%5,identity=code,seed=code%7)
    for flags,equal,selector,alias,phase in itertools.product((0,2,0x10,0xFF),(0,1),(0,1,2,3,255),(0,1),(0,8)):
        for code in (0x20,0x3A):yield Case(event_code=0x12340000|code,flags=flags,equal=equal,selector=selector,alias=alias,phase=phase)
    for height,norm,hit,mode,alias,phase,mutation in itertools.product((0,-1,6),(0,256),(0,-1),(0,7),(0,1),(0,8),(0,1)):
        yield Case(height=height,norm=norm,hit=hit,mode=mode,alias=alias,phase=phase,event_mutation=mutation,identity=200)

def main():
    target_packet.prepare()
    programs=g.streams();seen=set();count=0
    for c in cases():
        machines=[check(w,c) for w in programs]
        seen.update(machines[0].visits)
        def state(x):return g.literal_state(x),x.action_observations,x.entries
        assert all(state(m)==state(machines[0]) for m in machines[2:])
        count+=1
    missed=[i for i in range(64) if CALLER+4*i not in seen]
    assert missed==[50],missed
    original=list(struct.unpack('>64I',(g.O/'original-func_151c86ac.bin').read_bytes()))
    assert original[48]==0x1000000C and original[50]==original[43]==0x904C0086
    destinations=[i+1+(((w&65535)^32768)-32768) for i,w in enumerate(original) if w>>26 in (4,5,6,7,20,21,22,23)]
    assert 50 not in destinations
    controls=[]
    for label,index,replacement,c in (
        ('wrong-event-byte-mask',2,0x30CE00FE,Case(event_code=0xABCD0021)),
        ('inverted-state-match',23,0x51090025,Case()),
        ('missing-post-query-event-pointer',30,0x00002025,Case(event_mutation=1))):
        bad=list(original);assert bad[index]!=replacement;bad[index]=replacement
        try:check(programs[0],c,bad)
        except (AssertionError,KeyError):controls.append(label)
        else:raise RuntimeError('ineffective caller control '+label)
    q=dict(cases_per_stream=count,streams=5,executions=count*5,complete64_word_original_caller=True,
        natural_caller_words_executed=63,unreachable_duplicate_load_word_indices=missed,
        unreachable_copy_proved_from_original_unconditional_exit_and_branch_destinations=True,
        event_byte_narrowing_all256_values=True,effective_caller_controls=controls,
        both_event_families_state_and_flag_gates=True,post_query_event_pointer_reload=True,
        full_query_and_bounded_action_provider_connected=True,raw_and_normalized_target_ABI_qualified=True,
        valid_actor_owner_alias=True,all_public_bytes_calls_and_provider_observations=True,
        private_home_mutations_not_portable_native_claims=True,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-caller.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
