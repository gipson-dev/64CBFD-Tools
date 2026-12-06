"""Complete original 45-word lifecycle dispatcher connected to every target stream."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from dataclasses import replace

from tools.tests import game_two_segment_particle_emitter_1510a40c_models as g
S8=lambda x:((x&255)^128)-128
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER=p_entry=SYMBOLS['func_15149264'];RETURN=0x151492b8;TICKS=SYMBOLS['D_800BE9E4'];REGISTRY=SYMBOLS['D_8008A4E8'];DESTROY_TABLE=SYMBOLS['D_8008A4C0'];DESTROY=0x19f00100;RELEASE=SYMBOLS['func_1516972C']
def initial(c,index):
    m=g.fixture(c);m[g.EFFECT+13]=index%2;m[g.EFFECT+16]=255 if index%5==0 else 0;m[g.EFFECT+17]=255 if index%8==6 else 28
    g.put(m,g.EFFECT+14,(123,0,65535,32768)[index%4],2);g.put(m,TICKS,(0,1,0xffffffff,0x7fffffff)[index//4%4]);g.put(m,REGISTRY+28*4,ENTRY);g.put(m,DESTROY_TABLE,DESTROY);g.put(m,g.MARK+4,0);g.put(m,g.MARK+8,0);return m
def cleanup(m,c,target,revive):
    if target==DESTROY:
        g.put(m,g.MARK+4,0xd0000000|c.seed)
        if revive:g.put(m,g.EFFECT+14,5,2)
    else:assert target==RELEASE;g.put(m,g.MARK+8,0xe0000000|c.seed)
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
class Machine(g.Machine):
    def __init__(self,words,body,c,index,revive=False):
        self.c=c;self.raw=False;self.in_child=False;self.finished=False;self.revive=revive;self.index=index
        connected={ENTRY+4*i:w for i,w in enumerate(body)}
        FactoryOracle.__init__(self,words,initial(c,index),c,entry=CALLER,s=SYMBOLS,arguments=(g.EFFECT,),connected=connected)
        self.initial=dict(self.memory);self.fcsr=g.initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:];self.observations=[];self.entry_states=[];self.counts=g.Counter();self.provider_count=0
        base=g.home(c)-24-328;self.buffers=g.buffers(base);self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if t==ENTRY:
            assert not self.in_child and not self.finished and self.arguments(1)==(g.EFFECT,)
            self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_observations=len(self.observations);self.child_calls=len(self.calls);self.calls.append((t,(g.EFFECT,)));self.events.append(('CALL',t,(g.EFFECT,)));return
        if self.in_child:
            g.Machine.record_call(self,t);self.provider_count+=1
        else:
            assert t in(DESTROY,RELEASE)and self.arguments(1)==(g.EFFECT,)
            self.calls.append((t,(g.EFFECT,)));self.events.append(('CALL',t,(g.EFFECT,)))
    def hook(self,t):
        if self.in_child:
            a=self.calls[-1][1];value,floating,self.fcsr=g.effects(self.memory,self.c,t,a,self.provider_count,self.counts,self.buffers,self.fcsr);arity=g.ARITY[t]
        else:cleanup(self.memory,self.c,t,self.revive);value,floating,self.fcsr,arity=0xb2000000+t,0xa5000000,self.c.rm,1
        for i in range(max(4,arity)):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=g.U(value);self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def finish_child(self):
        m,obs,csr,segments=g.reference(self.child_memory,self.c)
        assert self.observations[self.child_observations:]==obs and g.public(self.memory,self.c)==g.public(m,self.c)and self.fcsr==csr,(self.index,'complete child')
        assert self.r[29]==self.child_r[29]and self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.finished=True
    def verify(self):
        m=dict(self.initial);targets=[];csr=g.initial_csr(self.c)
        if m[g.EFFECT+13]&1:g.put(m,g.EFFECT+14,g.U(((g.read(m,g.EFFECT+14,2)^32768)-32768)-g.read(m,TICKS)),2)
        called=S8(m[g.EFFECT+17])!=-1
        if called:
            targets.append(ENTRY);m,obs,csr,segments=g.reference(m,self.c);targets.extend(entry[0][0]for entry in obs)
        if((g.read(m,g.EFFECT+14,2)^32768)-32768)<0 and S8(m[g.EFFECT+16])!=-1:targets.append(DESTROY);cleanup(m,self.c,DESTROY,self.revive);csr=self.c.rm
        if((g.read(m,g.EFFECT+14,2)^32768)-32768)<0:targets.append(RELEASE);cleanup(m,self.c,RELEASE,self.revive);csr=self.c.rm
        assert self.finished==called and not self.in_child and [t for t,a in self.calls]==targets,(self.index,'lifecycle call sequence')
        assert g.public(self.memory,self.c)==g.public(m,self.c)and self.fcsr==csr,(self.index,'lifecycle public/FP state')
        assert self.r[29]==g.home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:]
        return self
def streams():
    original=struct.unpack('>281I',(O/'original-target.bin').read_bytes());b,r=payload(O/'selected-owner-v16.o',FN);raw=tuple(bound_blob(b,r,SYMBOLS));b,r=payload(O/'selected-v17-generated.o',FN);normal=tuple(bound_blob(b,r,SYMBOLS));assert normal==original;return original,raw,normal

def main():
    words=struct.unpack('>45I',(O/'original-caller-func_15149264.bin').read_bytes());programs=streams();corpus=list(g.corpus());seen=set();child=set();cases=0;counts=g.Counter()
    for i in range(128):
        c=replace(corpus[i],mutation=i*5%1024);qs=[Machine(words,body,c,i,revive=i%3==0).run().verify()for body in programs];a,b,n=qs
        def outcome(q):return q.memory,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.observations,q.entry_states
        assert outcome(a)==outcome(b)==outcome(n) and a.r==n.r
        difference={j for j,(x,y)in enumerate(zip(a.r,b.r))if x!=y};assert difference<= {5},(i,'Unexpected caller GPR difference',difference)
        if difference:assert c.matrix==0 and b.r[5]==g.home(c)-56 and a.finished and not any(t==g.TRANSFORM for t,args in a.calls)
        seen|={pc for pc in a.visits if CALLER<=pc<CALLER+180};child|={pc for pc in a.visits if ENTRY<=pc<ENTRY+1124};cases+=1;counts['child'if a.finished else'skip']+=1;counts['destroy']+=sum(t==DESTROY for t,args in a.calls);counts['release']+=sum(t==RELEASE for t,args in a.calls)
    controls=[];c=replace(corpus[7],mutation=0,active=1,identity=1,matrix=1,base_rate=0,rate_range=0,initial_phase=g.fp.bits(4.5))
    bad=list(programs[0]);assert bad[34]==0x3c013f80;bad[34]=0x3c014000
    try:Machine(words,tuple(bad),c,3).run().verify()
    except AssertionError:controls.append('wrong-child-threshold-constant')
    else:raise AssertionError('Ineffective child control')
    bad=list(words);assert bad[22]==0x8482000e;bad[22]=0x84820010
    try:Machine(tuple(bad),programs[0],c,3).run().verify()
    except AssertionError:controls.append('wrong-caller-lifetime-reload')
    else:raise AssertionError('Ineffective caller control')
    assert len(seen)==45 and len(child)==281,(len(seen),len(child))
    row=dict(function=FN,caller='func_15149264',caller_words=45,scenarios=cases,executions=cases*3,root_words_covered=len(seen),child_words_covered=len(child),cases_by_outcome=dict(counts),timer_low_half_wrap_signed_selectors_and_skip_paths=True,complete_original_lifecycle_timer_dispatch_destroy_revive_release_flow=True,original_raw_and_normalized_memory_FP_calls_and_ABI_outcomes_equal=True,raw_GPR_exception_only_proved_ABI_dead_A1_on_skipped_matrix_path=True,actual_padded_all_return_registers_literal_exact=True,arbitrary_callback_helpers_are_bounded_contracts=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'caller-qualification-v24.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
