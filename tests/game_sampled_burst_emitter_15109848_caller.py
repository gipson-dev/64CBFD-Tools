"""Complete original 211-word producer connected to original/raw/padded child bodies."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from dataclasses import replace
import importlib.util
from tools.tests import game_sampled_burst_emitter_15109848_models as child
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode

from tools.tests import game_sampled_burst_emitter_15109848_producer_model as parent
PARENT=SYMBOLS['func_151094FC'];RETURN=0x15109790;CHILD=ENTRY;CHILD_MARK=parent.MARK+64
BASE_PARENT_EFFECT=parent.effect;ROOT_CASE=None
source=Path(child.__file__).read_text();source=source[source.index('def reference(initial,c,wrong=None):'):source.index('\nclass Machine(')]
source=source.replace('def reference(initial,c,wrong=None):','def reference(initial,c,wrong=None,entry_csr=None):')
old='m=dict(initial);csr=c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)'
assert source.count(old)==1
source=source.replace(old,'m=dict(initial);csr=(c.rm|((c.seed&3)<<2)|((c.seed&8)<<20))if entry_csr is None else entry_csr')
assert source.count('return obs,public(m,c),csr')==1
source=source.replace('return obs,public(m,c),csr','return m,obs,csr')
namespace=dict(child.__dict__);exec(compile(source,str(O/'guest_v15.py')+'::entry-state-and-full-memory-adapter','exec'),namespace)
child_reference=namespace['reference']

def root_public(m,c):return parent.public(m,ROOT_CASE)
def child_config(c,args):
    global ROOT_CASE
    ROOT_CASE=c
    child.POSITION=args[1];child.DIRECTION=args[5];child.MARK=CHILD_MARK;child.public=root_public
    namespace.update(POSITION=args[1],DIRECTION=args[5],MARK=CHILD_MARK,public=root_public)
def child_case(c,ordinal,csr):return child.Case(seed=(c.seed+ordinal*7)%256,phase=c.phase-200,rm=csr&3,mutation=c.seed%32,alias=False)

def initial(c):
    m=parent.fixture(c)
    for a,w in zip(child.CONSTANTS,child.CONSTANT_BITS):parent.put(m,a,w)
    m.update({CHILD_MARK+i:0 for i in range(16)})
    return m

def reference(m,c):
    flat=[];prior=parent.effect
    def effect(memory,case,t,args,n,counts,buffers,csr):
        flat.append(('parent',parent.observe(memory,case,t,args,buffers,csr)))
        if t!=CHILD:return BASE_PARENT_EFFECT(memory,case,t,args,n,counts,buffers,csr)
        child_config(case,args);cc=child_case(case,counts[t],csr)
        final,observations,env=child_reference(memory,cc,entry_csr=csr)
        memory.clear();memory.update(final);flat.extend(('child',x)for x in observations)
        return 0xb1000007,0xa5000000,env
    parent.effect=effect
    try:final,observations,events,env,segments=parent.reference(m,c)
    finally:parent.effect=prior
    return final,flat,env,segments

class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)

class Machine(parent.Machine):
    def __init__(self,words,body,c):
        self.c=c;self.raw=False;self.in_child=False;self.flat=[];self.parent_counts=parent.Counter();self.child_counts=parent.Counter();self.child_dispatches=0
        connected={CHILD+4*i:w for i,w in enumerate(body)}
        FactoryOracle.__init__(self,words,initial(c),c,entry=PARENT,s=SYMBOLS,arguments=(parent.EFFECT,),connected=connected)
        self.initial=dict(self.memory);self.fcsr=parent.initial_csr(c);self.condition=bool(self.fcsr&0x800000)
        self.before_f=self.f[:];self.observations=[];self.fp_events=[];self.counts=self.parent_counts
        base=parent.home(c)-200;self.buffers={k:base+120+i*12 for i,k in enumerate(parent.KEYS)}
        self.code=Code(self.code,self);self.code.ends=()
    def execute(self,w):
        if self.in_child:
            fmt,ft,fs,fd,fn=w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
            if w>>26==17 and fmt==16 and fn in(0,2):self.f[fd],self.fcsr=child.fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
            else:FactoryOracle.execute(self,w)
            self.r[0]=0
        else:parent.Machine.execute(self,w)
    def record_call(self,t):
        if self.in_child:
            assert t in child.ARITY,hex(t)
            args=tuple(map(parent.U,self.arguments(child.ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
            self.child_observations.append(child.observe(self.memory,self.cc,t,args,self.child_buffers,self.fcsr));self.child_counts[t]+=1
            self.flat.append(('child',self.child_observations[-1]));return
        assert t in parent.ARITY,hex(t)
        args=tuple(map(parent.U,self.arguments(parent.ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.observations.append(parent.observe(self.memory,self.c,t,args,self.buffers,self.fcsr));self.parent_counts[t]+=1
        self.flat.append(('parent',self.observations[-1]))
        if t==CHILD:
            assert args[0]==parent.EFFECT
            self.in_child=True;self.child_dispatches+=1;self.child_counts=parent.Counter();self.child_observations=[]
            self.cc=child_case(self.c,self.parent_counts[t],self.fcsr);child_config(self.c,args)
            self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_csr=self.fcsr
            base=self.r[29]-272;self.child_buffers={'particle':base+0xa0,'burst':base+0x28}
    def hook(self,t):
        if self.in_child:
            result,floating,self.fcsr=child.effects(self.memory,self.cc,t,len(self.child_observations),self.child_counts,self.child_buffers,self.fcsr)
            arity=child.ARITY[t]
        else:
            args=self.calls[-1][1]
            result,floating,self.fcsr=BASE_PARENT_EFFECT(self.memory,self.c,t,args,len(self.observations),self.parent_counts,self.buffers,self.fcsr)
            arity=parent.ARITY[t]
        for i in range(max(4,arity)):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=parent.U(result)
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def finish_child(self):
        child_config(self.c,(parent.EFFECT,self.buffers['position'],self.buffers['start'],self.buffers['end'],self.buffers['reference'],self.buffers['direction']))
        final,observations,csr=child_reference(self.child_memory,self.cc,entry_csr=self.child_csr)
        assert self.child_observations==observations and root_public(self.memory,self.c)==root_public(final,self.c)and self.fcsr==csr,(self.c,'complete child')
        assert self.r[29]==self.child_r[29]and self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]
        assert self.f[20:]==self.child_f[20:]
        self.in_child=False
    def verify(self):
        final,flat,csr,segments=reference(self.initial,self.c)
        assert not self.in_child and self.flat==flat,(self.c,'connected call observations',next((i for i,(a,b)in enumerate(zip(self.flat,flat))if a!=b),None))
        assert parent.public(self.memory,self.c)==parent.public(final,self.c)and self.fcsr==csr,(self.c,'connected final state')
        assert self.r[29]==parent.home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]
        assert self.f[20:]==self.before_f[20:]
        return segments

def main():
    words=struct.unpack('>211I',(O/'original-caller-func_151094FC.bin').read_bytes())
    b,r=payload(O/'selected-v18-generated.o','func_151094FC');assert tuple(parent.p.bound_blob(b,r,SYMBOLS))==words
    original=struct.unpack('>246I',(O/'original-target.bin').read_bytes())
    b,r=payload(O/'selected-owner-v17.o',FN);raw=tuple(bound_blob(b,r,SYMBOLS))
    b,r=payload(O/'selected-v18-generated.o',FN);normal=tuple(bound_blob(b,r,SYMBOLS));assert normal==original
    corpus=list(parent.corpus());seen=set();child_seen=set();segments=set();dispatches=skips=0
    for i in range(128):
        c=replace(corpus[i],active=0 if i%13==0 else 1,identity=0 if i%17==0 else 1,emit=-1 if i%11==0 else 0,
            matrix=0 if i%9==0 else 1,mutation=i%32,rate=0,initial_phase=parent.fp.bits((.5,1.,2.,4.5)[i%4]))
        qs=[]
        for body in(original,raw,normal):
            q=Machine(words,body,c).run();segments.update(q.verify());qs.append(q)
        def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.flat
        assert state(qs[0])==state(qs[1])==state(qs[2])
        a=qs[0];dispatches+=a.child_dispatches;skips+=a.child_dispatches==0
        seen|={pc-PARENT for pc in a.visits if PARENT<=pc<PARENT+844}
        child_seen|={pc-CHILD for pc in a.visits if CHILD<=pc<CHILD+984}
    assert seen==set(range(0,844,4))-{100}and child_seen==set(range(0,984,4))and segments==set(range(6))
    c=replace(corpus[7],active=1,identity=1,matrix=1,emit=0,update=-1,mutation=0,rate=0,initial_phase=parent.fp.bits(4.5))
    controls=[];bad=list(words)
    i=next(i for i,w in enumerate(words)if w==0xafb50014)
    bad[i]=(bad[i]&~(31<<16))|(14<<16)
    try:Machine(tuple(bad),normal,c).run().verify()
    except AssertionError:controls.append('caller-passes-reference-as-direction')
    else:raise AssertionError('Ineffective connected ABI control')
    bad=list(normal);i=next(i for i,w in enumerate(bad)if w>>26==40 and w>>21&31==29 and w&65535==0x9b);bad[i]=0
    try:Machine(words,tuple(bad),c).run().verify()
    except AssertionError:controls.append('missing-child-tail-byte')
    else:raise AssertionError('Ineffective connected descriptor control')
    row=dict(function=FN,caller='func_151094FC',caller_words=211,scenarios=128,executions=384,
        actual_child_dispatches=dispatches,scenarios_without_child=skips,caller_words_reached=len(seen),caller_dead_duplicate_word=25,
        child_words_reached=len(child_seen),all_six_parent_segments=True,original_raw_padded_connected_outcomes_equal=True,
        parent_loop_reentry_live_vectors_coefficients_effect_bytes_retained_descriptors_and_FP_environment_checked=True,
        child_preserves_live_parent_saved_GPRs_and_FPRs=True,bounded_external_providers_only=True,
        effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'caller-screen-v24.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
