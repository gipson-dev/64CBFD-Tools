"""Execute the complete 276-word original parent with each child stream."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
import tools.tests.game_dual_height_effect_151d69b4_match_guest as g
from dataclasses import dataclass,replace
from unittest.mock import patch
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.test_game_area_sampler_recovery import AreaOracle

IMAGE=(B/'conker/build/conker.us.elf').read_bytes();PARENT=0x15119fc0
SINF=0x15047d60;COSF=0x15047c00


@dataclass(frozen=True)
class CallerCase(g.Case):
    parent_count:int=0
    active:int=1
    gate:int=1
    far:int=0
    attached:int=1


class CallerCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.root_active and pc==self.owner.root_return:self.owner.finish_root()
        return super().__getitem__(pc)


def fixture(c):
    m=g.fixture(c);p=g.SOURCE_ADDRESS
    g.put(m,p+0x84,c.parent_count);g.put(m,p+0x80,20);g.put(m,p+0x3c,0x10000 if c.attached else 0)
    g.put(m,p+0x7c,g.bits(0.125*(c.seed%4)));g.put(m,p+18,20,2)
    g.put(m,g.SYMBOLS['D_8008FD8C'],1,1);g.put(m,g.SYMBOLS['D_800BE9A4'],g.bits(0.5));g.put(m,g.SYMBOLS['D_800BE9E4'],1)
    g.put(m,g.ACTOR,c.active);m[g.ACTOR+0x127]=0;m[g.ACTOR+0x1ca]=1
    for off,value in ((0x14,g.half(g.read(m,p+16,2))+(1000 if c.far else 0)),(0x1c,g.half(g.read(m,p+20,2))),(0x18,40)):
        g.put(m,g.ACTOR+off,g.bits(float(value)))
    return m


class Machine(g.Machine):
    def __init__(self,parent,child,c):
        self.parent_case=self.c=c;self.counts=g.Counter();self.observations=[];self.factory_records=[]
        self.root_active=False;self.root_return=None;self.root_records=[];self.fcsr=0;self.conversions=[]
        self.lazy_allocated_reads=set();self.zero_backed_reads=set()
        connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(child),4),child))
        connected.update(zip(range(g.HEIGHT,g.HEIGHT+4*len(g.PROGRAMS['func_1504715C']),4),g.PROGRAMS['func_1504715C']))
        FactoryOracle.__init__(self,parent,fixture(c),c,entry=PARENT,s=SYMBOLS,arguments=(g.SOURCE_ADDRESS,),connected=connected)
        self.initial=dict(self.memory);self.parent_before=self.r[:];self.parent_before_f=self.f[:]
        self.before=self.r[:];self.before_f=self.f[:];self.code=CallerCode(self.code,self)

    def execute(self,w):
        if w>>26==17 and ((w>>21&31)in(2,6) or (w>>21&31)==16 and (w&63)==36):
            if (w>>21&31)==16:
                value=g.floating(self.f[w>>11&31]);assert math.isfinite(value)and -(2**31)<=value<2**31
                self.conversions.append(value)
            return AreaOracle.execute(self,w)
        return super().execute(w)

    def get(self,p,n):
        if any(p+i not in self.memory for i in range(n)):
            assert 0x80000000<=p and p+n<=0x800e0000,('Unmapped caller fixture',hex(p),n)
            try:at=elf_slot_offset(IMAGE,p,n)
            except (ValueError,AssertionError):blob=bytes(n);self.zero_backed_reads.add((p,n))
            else:blob=IMAGE[at:at+n];self.lazy_allocated_reads.add((p,n))
            for i,v in enumerate(blob):self.memory.setdefault(p+i,v)
        return super().get(p,n)

    def record_call(self,t):
        if self.root_active:return g.Machine.record_call(self,t)
        arities={g.ENTRY:2,0x1507c3e0:4,0x15060ba4:2,0x1508ee0c:2,0x10010344:5}
        if t in (SINF,COSF):a=(self.f[12],)
        else:
            assert t in arities,hex(t);a=tuple(map(g.U,self.arguments(arities[t])))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t!=g.ENTRY:return
        assert a==(g.SOURCE_ADDRESS,g.ACTOR)
        self.root_active=True;self.root_return=self.r[31]
        self.saved_parent_stream=self.calls,self.observations,self.factory_records
        self.calls,self.observations,self.factory_records=[],[],[]
        self.c=replace(self.parent_case,phase=self.r[29]-g.STACK)
        self.counts=g.Counter();self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:]

    def finish_root(self):
        g.Machine.verify(self)
        self.root_records.append((tuple(self.calls),tuple(self.observations)))
        calls,observations,factories=self.saved_parent_stream;calls.extend(self.calls)
        self.calls,self.observations,self.factory_records=calls,observations,factories
        self.c=self.parent_case;self.root_active=False
        self.before,self.before_f=self.parent_before,self.parent_before_f
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011

    def hook(self,t):
        if self.root_active:return g.Machine.hook(self,t)
        args=self.calls[-1][1];value=0
        if t in (SINF,COSF):value=g.bits((math.sin if t==SINF else math.cos)(g.floating(args[0])))
        elif t==0x1507c3e0:
            for p,v in zip(args[1:],(40,20,30)):g.put(self.memory,p,v,2)
        elif t==0x15060ba4:value=self.c.gate
        else:assert t in (0x1508ee0c,0x10010344),hex(t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if t in (SINF,COSF):self.f[0]=value
        else:self.r[2]=g.U(value)

    def verify_parent(self):
        assert not self.root_active and self.fcsr==0
        assert self.r[16:24]==self.parent_before[16:24] and self.r[26:]==self.parent_before[26:] and self.f[20:]==self.parent_before_f[20:]
        return self


def canonical(m):return(g.public(m.memory),m.r,m.f,m.calls,m.root_records,m.fcsr,m.conversions)


def main():
    global math
    import math
    dest=O/'callers-v17.json';assert not dest.exists()
    row=g.INV['actual_direct_callers'][0];parent=struct.unpack('>276I',(O/'inventory-v3'/(row['function']+'.bin')).read_bytes())
    cases=[CallerCase(seed=i,phase=8*(i%2),mutation=i%4,synthetic=i%2,entity=i%3,accepted=(0,-1)[i%2],attached=i%2)for i in range(12)]
    cases += [CallerCase(parent_count=n)for n in (1,31,32,33)]+[CallerCase(active=0),CallerCase(gate=0),CallerCase(far=1)]
    seen=set();entries=0;lazy=set();zeros=set()
    with patch.object(g,'ACTOR',SYMBOLS['D_800CC2D0']):
        for c in cases:
            models=[Machine(parent,child,c).run().verify_parent()for child in g.streams()]
            assert canonical(models[0])==canonical(models[1])==canonical(models[2]),c
            entries+=len(models[0].root_records);seen|={p for p in models[0].visits if PARENT<=p<PARENT+1104}
            lazy|=models[0].lazy_allocated_reads;zeros|=models[0].zero_backed_reads
    assert entries==12
    result=dict(passed=True,complete_original_caller=row['function'],caller_words=276,cases=len(cases),executions=3*len(cases),
                root_entries_per_stream=entries,every_root_entry_return_checked_by_independent_reference=True,
                all3_streams_same_parent_results=True,caller_visited_words=len(seen),
                caller_unvisited_word_indices=[i for i in range(276)if PARENT+4*i not in seen],
                real_O32_source_actor_arguments_and_void_return=True,
                lazy_frozen_allocated_reads=sorted(lazy),explicit_zero_mutable_backing_reads=sorted(zeros),
                original_caller_C_remains_unfinished_and_uncredited=True,bounded_parent_services=True,
                no_complete_transitive_or_hardware_claim=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
