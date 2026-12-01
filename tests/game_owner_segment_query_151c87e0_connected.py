from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Original dimension/normalizer/sphere chain on bounded axis-aligned geometry.

Non-perfect sqrt inputs are rejected, not approximated by a hardware claim.
The dimension helper is connected as 317 original words; this integration
covers its state-0/state-4 paths, separately from general provider contracts.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import itertools,json,math,struct
import hashlib
from tools.tests import game_owner_segment_query_151c87e0_guest as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

CALLEE,DOT=0x151452C4,0x15144A74
@dataclass(frozen=True)
class Case(g.Case):
    state:int=0
    dimension:int=0
    center:int=0
    delta:int=10
    offaxis:int=0

@lru_cache(maxsize=1)
def helpers():
    rom=(g.R/'conker/conker.us.bin').read_bytes();elf=(g.r.B/'conker/build/conker.us.elf').read_bytes();code={};ledger=[]
    fp=json.loads((g.r.B/'fingerprints.json').read_bytes())
    assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin']
    for entry,words in ((g.DIM,317),(g.NORM,50),(g.HIT,53),(CALLEE,126),(DOT,13)):
        offset=entry-0x15000000+0x2D4B0;raw=rom[offset:offset+4*words];at=elf_slot_offset(elf,entry,4*words)
        actual=elf[at:at+4*words]
        ledger.append(dict(entry=hex(entry),original_words=words,original_SHA256=hashlib.sha256(raw).hexdigest(),
            production_baseline_SHA256=hashlib.sha256(actual).hexdigest(),
            production_words_different_from_original=sum(a!=b for a,b in zip(struct.unpack('>'+str(words)+'I',raw),struct.unpack('>'+str(words)+'I',actual)))))
        code.update(zip(range(entry,entry+4*words,4),struct.unpack('>'+str(words)+'I',raw)))
    (g.O/'replay-original-provider-bindings.json').write_text(json.dumps(dict(providers=ledger,
        integration_uses_original_prepared_code=True,production_helpers_not_changed=True,
        existing_unmatched_helpers_not_credited=True),indent=2)+'\n')
    return code

def radius(c):return abs(c.model) if c.identity<187 else 50
def height(c):return 180 if c.state==0 else c.dimension*6
def fixture(c):
    m=g.fixture(c);g.put(m,g.ACTOR,c.state);g.put(m,g.ACTOR+0xE4,3,2);g.put(m,g.ACTOR+0xE6,c.dimension,2)
    g.put(m,g.ACTOR+0x14C,g.bits(1.))
    g.put(m,g.ACTOR+0x14,g.bits(float(c.center)));g.put(m,g.ACTOR+0x18,g.bits(4.));g.put(m,g.ACTOR+0x1C,g.bits(2.))
    y=4.+height(c)*.5;z=2.+(radius(c)+1 if c.offaxis else 0)
    for off,x in ((0x34,0.),(0x40,float(c.delta))):
        for i,v in enumerate((x,y,z)):g.put(m,g.owner(c)+off+4*i,g.bits(v))
    return m

class Machine(g.Machine):
    def __init__(self,words,c):
        super().__init__(words,c,memory=fixture(c),connected=helpers())
        self.original_calls=[]
    def execute(self,w):
        op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn==4:
            value=g.floating(self.f[fs]);assert value>=0. and math.isfinite(value)
            root=g.bits(math.sqrt(value));assert Fraction(g.floating(root))**2==Fraction(value),('non-perfect sqrt outside connected probe domain',value)
            self.f[fd]=root;self.fcsr&=~0x3F000
        elif op==17 and fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000
        elif op==17 and fmt==16 and fn==13:
            value=g.floating(self.f[fs]);integer=math.trunc(value);assert -2147483648<=integer<2147483648
            self.f[fd]=g.u32(integer);self.fcsr=(self.fcsr&~0x3F000)|(0x1004 if value!=integer else 0)
        elif op==17 and fmt==16 and fn in (60,62):
            x,y=g.floating(self.f[fs]),g.floating(self.f[rt]);assert math.isfinite(x) and math.isfinite(y)
            self.condition=x<y if fn==60 else x<=y
            self.fcsr=(self.fcsr&~(0x3F000|0x800000))|(0x800000 if self.condition else 0)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        counts={g.DIM:4,g.NORM:4,g.HIT:9,CALLEE:8,DOT:2}
        assert t in counts,hex(t)
        args=tuple(map(g.u32,self.arguments(counts[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.original_calls.append((t,args))
    def hook(self,t):raise AssertionError(('original helper missing from connected chain',hex(t)))

def expected(c):
    if not height(c) or not c.delta or c.offaxis:return 0
    projection=c.center*(1 if c.delta>0 else -1);rad=radius(c)
    first=projection-rad if projection>=rad else projection+rad
    second=projection+rad if projection>=rad else projection-rad
    return int(first>=0 and (second<0 or first<abs(c.delta)))

def main():
    target_packet.prepare()
    programs=g.streams();count=0;seen=set();outcomes=set();traces=set()
    modes=((0,0),(4,-1),(4,0),(4,1))
    for i,((state,dim),center,delta,model,offaxis) in enumerate(itertools.product(modes,(-20,-9,-1,0,1,9,20),(-10,0,10),(0,1,9),(0,1))):
        c=Case(state=state,dimension=dim,center=center,delta=delta,model=model,offaxis=offaxis,
            identity=(0,186,187,255)[i%4],alias=i&1,phase=8*((i>>1)&1))
        machines=[Machine(w,c).run() for w in programs]
        for m in machines:
            assert m.r[2]==expected(c),(c,m.r[2],expected(c))
            assert g.public(m.memory)==g.public(fixture(c)),('original providers changed public actor/model state',c)
            assert m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
        assert all(g.literal_state(m)==g.literal_state(machines[0]) for m in machines[2:])
        assert machines[1].calls==machines[0].calls
        if any(t==g.HIT for t,_ in machines[0].calls):
            a=next(args for t,args in machines[0].calls if t==g.HIT);b=next(args for t,args in machines[0].calls if t==CALLEE)
            assert b==(*a[:4],*a[5:]),'Original nine-to-eight-argument wrapper ABI'
        seen.update(machines[0].visits);outcomes.add(machines[0].r[2]);traces.add(tuple(t for t,_ in machines[0].calls));count+=1
    assert outcomes=={0,1}
    coverage={hex(entry):sum(entry+4*i in seen for i in range(n)) for entry,n in ((g.DIM,317),(g.NORM,50),(g.HIT,53),(CALLEE,126),(DOT,13))}
    q=dict(cases_per_stream=count,streams=5,executions=count*5,all_five_original_providers_connected=True,
        original_provider_words=[317,50,53,126,13],observed_word_coverage=coverage,
        dimension_state0_and_state4_paths=True,axis_aligned_geometry_and_perfect_sqrt_domain=True,
        zero_negative_dimensions_zero_vectors_inside_outside_behind_and_endpoint_cases=True,
        independent_closed_geometry_return_reference=True,original_nine_to_eight_wrapper_forwarding=True,
        all_public_bytes_and_literal_normalized_states_equal=True,raw_target_helper_boundary_arguments_equal=True,
        distinct_call_paths=len(traces),source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
