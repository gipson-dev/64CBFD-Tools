"""Execute the pinned query/submission wrappers and real scalar smoother."""
from tools.tests.game_view_channels_150e1860_match_model import *
from tools.tests.game_view_color_script_150d08c0_connected import smooth
from functools import lru_cache
BUFFER=0x800D2F60;COUNT=0x800D3840
TABLES=((QUERY,0x80088498,3),(SUBMIT,0x800884D4,2))

@lru_cache(maxsize=1)
def inputs():
    elf=(B/'conker/build/conker.us.elf').read_bytes();code={};leaves={}
    for name,t,n in(('func_1509BE40',QUERY,92),('func_1509BFB0',SUBMIT,92),('func_150495B0',SMOOTH,54)):
        data=(O/('original-'+name+'-v12.bin')).read_bytes();assert len(data)==4*n
        at=elf_slot_offset(elf,t,4*n);assert elf[at:at+4*n]==data
        code.update(zip(range(t,t+4*n,4),struct.unpack('>%dI'%n,data)))
    for target,table,index in TABLES:
        at=elf_slot_offset(elf,table+index*4,4);leaves[target]=struct.unpack_from('>I',elf,at)[0]
    assert len(set(leaves.values()))==2
    return code,leaves

def memory(c,leaves):
    m=fixture(c);m.update({BUFFER+i:0xA5 for i in range(64)});put(m,COUNT,0x12345678)
    for target,table,index in TABLES:put(m,table+index*4,leaves[target])
    return m

def connected_reference(initial,c,leaves):
    leaf_calls=[];fcsr=c.fcsr
    def provider(m,c,t,args,ordinal):
        nonlocal fcsr
        if t==SMOOTH:fcsr=smooth(m,args,fcsr);return 0
        old=read(m,COUNT);put(m,BUFFER,args[1]&0xFFF);put(m,BUFFER+4,args[2]);put(m,BUFFER+8,args[3]);put(m,COUNT,args[0]+2)
        leaf_calls.append((leaves[t],(args[1]&0xFFF,args[2],BUFFER),tuple(read(m,BUFFER+4*i)for i in range(3)),read(m,COUNT)))
        value=effect(m,c,t,args,ordinal);put(m,COUNT,old);return value
    m,calls,observations=reference(initial,c,provider)
    return m,calls,observations,leaf_calls,fcsr

class Connected(Oracle):
    def __init__(self,words,c,entry=ENTRY,arguments=None,standalone=False):
        code,self.leaf_targets=inputs();self.reverse={v:k for k,v in self.leaf_targets.items()};self.leaves=[];self.standalone=standalone
        super().__init__(words,c,entry=entry,arguments=arguments,connected=code,memory=memory(c,self.leaf_targets))
    def record_call(self,t):
        if t not in self.reverse:return super().record_call(t)
        a=tuple(map(u32,self.arguments(3)));count=read(self.memory,COUNT)
        self.leaves.append((t,a,tuple(read(self.memory,BUFFER+4*i)for i in range(count)),count))
    def hook(self,t):
        assert t in self.reverse,hex(t)
        if self.standalone:self.clobber(0x87654321);return
        target=self.reverse[t];args=self.calls[-1][1];assert self.calls[-1][0]==target
        self.clobber(effect(self.memory,self.c,target,args,self.counts[target]))

def main():
    dest=O/'connected-v16.json';assert not dest.exists()
    assert json.loads((O/'boundaries-v15.json').read_bytes())['passed']
    code,leaves=inputs();count=0;visits=set()
    replies=((0,0,0,0,0),(1,1,0,0,1),(1,0,1,0,0),(1,0,0,1,1),(1,1,1,1,0))
    for q,p,v,dt,mode,phase,rm in itertools.product(replies,(0.,300.),(-40.,0.,40.),(0.,.125,1.),(0,5),(0,8),range(4)):
        c=Case(replies=q,current=(bits(p),)*4,velocity=(bits(v),)*4,dt=bits(dt),mode=mode,phase=phase,fcsr=rm);pair=[]
        for ws in streams():
            m=Connected(ws,c).run();expected,calls,observations,lc,csr=connected_reference(m.initial,c,leaves)
            assert m.calls==calls and m.observations==observations,(c,'connected call snapshots')
            assert m.leaves==lc,(c,'variadic leaf payload',m.leaves,lc)
            assert public(m.memory)==public(expected),(c,'connected memory')
            assert m.fcsr==csr,(c,'connected FCSR',m.fcsr,csr)
            pair.append((m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.observations,m.leaves));visits.update(m.visits)
        assert pair[0]==pair[1];count+=1
    root_coverage={hex(t):sum(t+4*i in visits for i in range(n))for t,n in((QUERY,92),(SUBMIT,92),(SMOOTH,54))}
    standalone=0
    for target,n,phase in itertools.product((QUERY,SUBMIT),range(9),(0,8)):
        flag=0x403D if target==QUERY else 0x3010;args=(n,flag,0x12,*range(0x71000000,0x71000000+n))
        words=[code[target+4*i]for i in range(92)];c=Case(phase=phase)
        m=Connected(words,c,entry=target,arguments=args,standalone=True).run()
        assert read(m.memory,COUNT)==read(m.initial,COUNT)and m.r[2]==0x87654321
        expected=(flag&0xFFF,0x12,*args[3:]);assert m.leaves==[(leaves[target],(flag&0xFFF,0x12,BUFFER),expected,n+2)]
        assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]
        visits.update(m.visits);standalone+=1
    coverage={hex(t):sum(t+4*i in visits for i in range(n))for t,n in((QUERY,92),(SUBMIT,92),(SMOOTH,54))}
    assert coverage[hex(QUERY)]==coverage[hex(SUBMIT)]==92 and coverage[hex(SMOOTH)]==52
    row=dict(passed=True,cases=count,runs=2*count,standalone_wrapper_cases=standalone,standalone_payload_counts_zero_through_eight=True,root_raw_and_original=True,original_current_wrapper_and_smoother_images_pinned=True,root_provider_executed_words=root_coverage,provider_executed_words=coverage,actual_wrapper_varargs_payload_and_global_count_restore=True,independent_float32_scalar_smoothing_and_overshoot=True,four_rounding_modes=True,selected_leaf_addresses={hex(k):hex(v)for k,v in leaves.items()},script_leaf_internals_contracted=True,full_hardware_or_gameplay_claimed=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
