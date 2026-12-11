"""Execute the complete original/raw/padded leaf against an independent model."""
from tools.tests.game_oscillation_envelope_1512d748_match_objects import *
from dataclasses import dataclass
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import math
VIEW,ACTOR,TABLE,PRESETS=0x30000,0x50000,0x800dc2c0,0x800895d0
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
    index:int
    preset:tuple
    slot:int=0
    gate:int=0
    mode:int=1
    seed:int=0
    phase:int=0

def corpus():
    retail=(O/'preset-data-v58.bin').read_bytes();n=0
    for i in range(9):yield Case(i,tuple(retail[i*10:i*10+10]),slot=i%4,seed=i);n+=1
    base=(5,7,9,11,30,20,10,40,7,3)
    for gate in range(256):yield Case(n,base,slot=gate,gate=gate,mode=U(0x12345678^gate),seed=gate);n+=1
    for slot in range(256):yield Case(n,base,slot=slot,mode=(0,0xffffffff,0x80000000,0x7fffffff)[slot%4],seed=slot);n+=1
    for field in range(10):
        for value in range(256):
            data=list(base);data[field]=value;yield Case(n,tuple(data),slot=(field+value)%4,mode=U(value*1664525+1013904223),seed=value+field);n+=1
    for seed in range(128):
        x=seed+1;values=[]
        for _ in range(10):x=U(x*1664525+1013904223);values.append(x>>24)
        yield Case(n,tuple(values),slot=seed%4,mode=U(seed*0x1020304),seed=seed,phase=(seed%2)*8);n+=1
    for index in(4097,8193,16385):yield Case(index,base,slot=3,mode=0xaabbccdd,seed=index)

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-256,256)}
    record=TABLE+c.slot*104;address=U(PRESETS+c.index*10)
    for base,size in((VIEW,0x9a0),(ACTOR,0x500),(record-32,168)):
        m.update({base+i:(i*13+c.seed*19+165)&255 for i in range(size)})
    m[VIEW+573]=c.slot;m[ACTOR+288]=c.gate;put(m,VIEW+980,ACTOR)
    for i,v in enumerate(c.preset):m[U(address+i)]=v
    return m

def ratio(a,b):return a/b if b else(math.nan if not a else math.copysign(math.inf,a))
def reference(c,initial):
    m=dict(initial)
    if c.gate:return m
    p=TABLE+c.slot*104;values=tuple(float(v)for v in c.preset)
    for i,v in enumerate(values):put(m,p+i*4,bits(v))
    attack,decay,hold,release,peak,sustain=values[4:]
    ends=(attack,decay+attack,hold+(decay+attack),release+(hold+(decay+attack)))
    for i,v in enumerate(ends):put(m,p+48+i*4,bits(v))
    for off in(40,44,72):put(m,p+off,0)
    for off,v in((64,ratio(peak,attack)),(68,ratio(peak-sustain,decay)),(76,ratio(sustain,release))):put(m,p+off,bits(v))
    put(m,p+80,0);put(m,p+100,c.mode)
    # The initialized local has a measured physical lifetime independent of
    # ISO C aliasing or the caller's pre-existing stack bytes.
    put(m,STACK+c.phase-16+4,bits(sustain))
    return m

class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(VIEW,U(c.index),U(c.mode))if args is None else args,connected=connected)
    def record_call(self,t):raise AssertionError('Leaf unexpectedly called %X'%t)
    def hook(self,t):raise AssertionError('Leaf unexpectedly called %X'%t)

def full(m):return m.memory,m.r,m.f,m.events,m.calls,m.current_pc,m.delay_of,m.trace
def main():
    dest=O/'guest-v60.json';assert not dest.exists()and json.loads((O/'interfaces-v59.json').read_bytes())['passed']
    original=struct.unpack('>142I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v57-generic.o',FN),SYMBOLS));assert original==padded
    cases=list(corpus());base=cases[0]
    # Modular guest addresses and negative indices are guest-only observations.
    cases +=[Case(i,base.preset,slot=2,mode=0xabcdef01,phase=8)for i in(0xffffffff,0x7fffffff,0x80000000)]
    count=0;seen=set();slots=set();gates=set();allvalues=[set()for _ in range(10)]
    for c in cases:
        initial=fixture(c);expected=reference(c,initial);ms=[Machine(ws,c,initial).run()for ws in(original,raw,padded)]
        for m in ms:
            assert m.memory==expected,(c,'Memory differs from independent envelope arithmetic')
            assert not m.calls
        assert full(ms[0])==full(ms[2]),(c,'Original/padded full state differs')
        seen.update(ms[0].visits);slots.add(c.slot);gates.add(c.gate)
        if not c.gate:
            for i,v in enumerate(c.preset):allvalues[i].add(v)
        count+=1
    reached=seen&set(range(ENTRY,ENTRY+568,4));unreachable=sorted(set(range(ENTRY,ENTRY+568,4))-reached)
    assert len(reached)==111 and len(unreachable)==31,(len(reached),unreachable)
    assert slots==gates==set(range(256))and all(s==set(range(256))for s in allvalues)
    cuts=0
    for c in(cases[0],cases[10],Case(6,(5,7,9,11,0,0,0,0,0,0),phase=8)):
        root=Machine(original,c).run()
        for at in range(root.all_accesses):
            pair=[]
            for ws in(original,padded):
                m=Machine(ws,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access boundary did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    result=dict(passed=True,cases=count,executions=count*3,original_words_visited=len(reached),unreachable_unsigned_byte_bias_words=[hex(a)for a in unreachable],all256_actor_slot_and_gate_bytes=True,each_of_ten_preset_bytes_exhausted=True,all_nine_literal_presets=True,large_positive_and_guest_only_negative_indices=True,full32bit_mode_values=True,zero_duration_Inf_NaN_and_negative_decay_cases=True,initialized_SP4_and_all_public_memory_raw_original_padded_equal=True,original_padded_complete_states_equal=True,original_padded_access_cut_pairs=cuts,raw_private_register_and_access_schedule_parity_not_claimed=True,FPU_available_model=True,hardware_FCSR_and_COP1_exceptions_not_modeled=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='unreachable_unsigned_byte_bias_words'}),flush=True)
if __name__=='__main__':main()
