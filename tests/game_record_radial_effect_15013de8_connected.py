"""Original callback dispatcher and all 186 original consumer words connected."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
import itertools,json,struct
from dataclasses import replace
from tools.tests import game_record_radial_effect_15013de8_reference as g
CALLER=0x1501396c;TABLE=0x80082ecc;PREPARE=0x1510f800;REGION=0x1510fd20
FACTORY=0x1513d524;COPY=0x10022ec0;HEAP=0x50000
EXTRA=(0x800a5780,0x800a5784,0x800a5788)
class Connected(g.Oracle):
    def __init__(self,words,c,outcome=1,null=False):
        super().__init__(words,c);self.outcome=outcome;self.random_calls=0;self.entry=CALLER
        caller=struct.unpack('>16I',(g.O/'func_1501396C-original.bin').read_bytes())
        provider=struct.unpack('>186I',(g.O/'func_15149550-original.bin').read_bytes())
        self.code.update(zip(range(CALLER,CALLER+64,4),caller));self.code.update(zip(range(g.CREATE,g.CREATE+744,4),provider))
        for i in range(4):self.memory[TABLE+56+i]=0
        g.put(self.memory,TABLE+56,0 if null else g.ENTRY)
        self.memory.update({HEAP+i:(i*23+c.pattern*7+0x5a)&255 for i in range(1024)})
        rom=(g.R/'conker/conker.us.bin').read_bytes()
        for p in EXTRA:
            off=0x2275e0+p-0x80082b20
            for i in range(4):self.memory[p+i]=rom[off+i]
        self.initial=dict(self.memory)
    def record_call(self,t):
        if t in(g.RANDOM,g.CREATE):return super().record_call(t)
        counts={g.ENTRY:1,PREPARE:1,REGION:2,FACTORY:9,COPY:3};assert t in counts,hex(t)
        args=tuple(map(g.u32,self.arguments(counts[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        if t==g.RANDOM:
            if not self.random_calls:g.effect(self.memory,self.c,t)
            self.random_calls+=1;value=self.c.random&0xffffffff
        elif t==FACTORY:value=HEAP if self.outcome else 0
        elif t==COPY:
            dest,source,size=self.calls[-1][1];assert size==80
            data=bytes(self.memory[source+i]for i in range(size))
            for i,b in enumerate(data):g.store(self.memory,dest+i,b,1)
            value=dest
        else:
            assert t in(PREPARE,REGION),hex(t);value=0x12345678
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=g.u32(value)
def expected(c,m,outcome):
    top=g.STACK+c.phase;provider_sp=top-24-120-240
    result,calls,packet=g.reference(replace(c,phase=c.phase-24))
    for p,v in g.public(m.initial).items():result.setdefault(p,v)
    x=g.u32(g.s16(g.get(g.fixture(c),c.record,2)));z=g.u32(g.s16(g.get(g.fixture(c),c.record+4,2)))
    # The first target call may mutate the input after the packet positions
    # have been snapshotted. Region lookup consumes the packet's original X/Z.
    calls=[(g.ENTRY,(c.record,))]+calls+[(PREPARE,(0,)),(REGION,(x,z)),(g.RANDOM,()),(FACTORY,(provider_sp+0x94,0,14,0,10,(c.random&1)|2,80,255,1))]
    if outcome:
        copy={i:m.initial[provider_sp+0x44+i]for i in range(80)}
        read=lambda off:int.from_bytes(packet[off:off+4],'big')
        field=lambda off,v,n=4:g.put(copy,off,v,n)
        for off,src in((0,0xc),(4,0x14),(0x14,0x10),(0x18,0x18),(0x1c,0x1c),(0x40,0x40),(0x44,0x44),(0x4c,0x3c)):field(off,read(src))
        a=g.bits(g.floating(read(0xc))+g.floating(read(0x14)));b=g.bits(g.floating(read(0x10))+g.floating(read(0x18)))
        field(8,g.bits(g.floating(a)*0.5));field(0x20,g.bits(g.floating(b)*0.5))
        for off,v in((0xc,0),(0xe,6),(0x24,0),(0x26,17),(0x38,0),(0x3a,15)):field(off,v,2)
        for off,p in zip((0x10,0x28,0x3c),EXTRA):field(off,g.get(m.initial,p))
        field(0x2c,0x6231);field(0x30,0x1a4d);field(0x34,0);field(0x48,0,1)
        for i,v in copy.items():result[HEAP+0x110+i]=v
        calls.append((COPY,(HEAP+0x110,provider_sp+0x44,80)))
    return result,calls,packet
def main():
    target_packet.prepare()
    streams=g.streams();count=0;provider_visits=set();caller_visits=set()
    for vector,mode,random,outcome,phase,mutation in itertools.product(range(3),(0,0xffffffff),(0,0xffffffff),(0,1),(0,8),(0,1)):
        c=g.Case(vector=vector,mode=mode,random=random,phase=phase,mutation=mutation,pattern=-1);machines=[]
        for w in streams:
            m=Connected(w,c,outcome);wanted,calls,packet=expected(c,m,outcome);assert g.run(m)is None
            assert g.public(m.memory)==wanted,(c,outcome,'memory',[(hex(p),v,wanted.get(p))for p,v in g.public(m.memory).items()if v!=wanted.get(p)][:8])
            assert m.calls==calls,(c,'calls',m.calls,calls)
            assert len(m.observed)==1 and all(m.observed[0][i]==packet[i]for i in g.INITIALIZED),(c,'packet')
            assert m.r[2]==1
            provider_visits.update(set(m.visits)&set(range(g.CREATE,g.CREATE+744,4)));caller_visits.update(set(m.visits)&set(range(CALLER,CALLER+64,4)));machines.append(m)
        assert g.state(machines[0])==g.state(machines[2]);count+=1
    nulls=0
    for c in(g.Case(),g.Case(mode=0xffffffff,phase=8)):
        for w in streams:
            m=Connected(w,c,null=True);initial=g.public(m.memory);assert g.run(m)is None
            assert g.public(m.memory)==initial and not m.calls and m.r[2]==1
            caller_visits.update(set(m.visits)&set(range(CALLER,CALLER+64,4)));nulls+=1
    poison=streams[1][:];assert poison[104]==0x24020001;poison[104]=0x24020053
    m=Connected(poison,g.Case());assert g.run(m)is None and m.r[2]==1
    q=dict(cases=count,executions=count*3,null_callback_executions=nulls,original_dispatcher_words=16,original_dispatcher_words_reached=len(caller_visits),original_provider_words=186,original_provider_words_reached=len(provider_visits),all_original_provider_words_present=True,provider_full_path_coverage_claimed=False,actual_original_callback_and_consumer_executed=True,independent_80_byte_consumer_payload_and_factory_arguments_equal=True,original_guarded_complete_machine_and_trace_equal=True,target_result_poison_ignored_by_original_dispatcher=True,original_PRNG_18_words_static_audit_only=True,external_PRNG_region_factory_memcpy_hooks_explicit=True,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
