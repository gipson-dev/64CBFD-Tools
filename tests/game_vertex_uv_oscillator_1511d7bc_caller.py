"""Complete original 127-word dispatcher connected to each full target stream."""
import json,struct,types
from dataclasses import replace
from collections import Counter
from tools.tests import game_vertex_uv_oscillator_1511d7bc_models as g
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER=p.SYMBOLS['func_15113E54'];GROUP=0x280000
TOTAL,LIMIT,BASE,NGR,GROUPPTR=(p.SYMBOLS[n]for n in('D_800DBEF0','D_800DBF98','D_800DBEF4','D_80087380','D_800D23C0'))
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
RETURNS=(0x15113ef0,0x15113fc8)

def ref_at_csr(m,c,csr):
    ns=dict(g.reference.__globals__);ns['csr']=lambda c:csr
    return types.FunctionType(g.reference.__code__,ns,argdefs=g.reference.__defaults__)(m,c)

def initial(c,index):
    m=g.fixture(c)
    for j in range(1,4):
        for k in range(160):m[g.EFFECT+160*j+k]=(k*13+j*97+c.seed)&255
        m[g.EFFECT+160*j+0x6f]=0x40 if j==2 else 0
        m[g.EFFECT+160*j+0x6e]=1
        for k in range(3):g.put(m,g.EFFECT+160*j+0x5a+2*k,0x8000+j*77+k,2)
        g.put(m,g.EFFECT+160*j+0x80,g.fp.bits(float(j)))
    m[g.EFFECT+0x6f]=0 if index%11==2 else 0x40
    m[g.EFFECT+0x6e]=1 if index%13==4 else 0
    for k in range(3):g.put(m,g.EFFECT+0x5a+2*k,0x8001+k*7919,2)
    for a,v in((BASE,g.EFFECT),(TOTAL,4 if index%4 else 0),(LIMIT,0 if index%4 else 1),(GROUPPTR,GROUP),(NGR,0 if index%17==0 else 3)):g.put(m,a,v)
    for j in range(72):m[GROUP+j]=(j*29+c.seed)&255
    patterns=((0x2000,0x2000,0x1000,0x2001,0x2002,0x2000),
              (0x1000,0x2000),(0x2001,0x2000,0x2002),(0x2002,0x2000),())
    for j in range(3):
        keys=patterns[(index+j)%len(patterns)];g.put(m,GROUP+24*j+2,len(keys),2)
        for k,key in enumerate(keys or (0x2000,)):g.put(m,GROUP+24*j+8+2*k,key,2)
    return m

def parent_ref(initial,c):
    m=dict(initial);csr=g.csr(c);calls=[];obs=[];children=0;saved=[0,0,0,0]
    def child():
        nonlocal m,csr,children
        calls.append((p.ENTRY,(g.EFFECT,)));m,cs,os,csr=ref_at_csr(m,c,csr);calls.extend(cs);obs.extend(os);children+=1
    def enabled(rec):return m[rec+0x6f]&0x40 and m[rec+0x6e]==0
    for j in range(max(0,S(g.U(g.read(m,TOTAL)-g.read(m,LIMIT))))):
        rec=g.read(m,BASE)+160*j
        if enabled(rec):assert rec==g.EFFECT;child()
    j=0
    while j<S(g.read(m,NGR)):
        group=g.read(m,GROUPPTR)+24*j
        if g.read(m,group+8,2)>>12==2:
            k=0
            while k<g.read(m,group+2,2):
                packed=g.read(m,g.read(m,GROUPPTR)+24*j+8+2*k,2)
                if packed>>12==2:
                    rec=g.read(m,BASE)+(packed&4095)*160
                    if enabled(rec):
                        if k:
                            for t,v in enumerate(saved[:3]):g.put(m,rec+0x5a+2*t,v,2)
                            g.put(m,rec+0x80,saved[3])
                        assert rec==g.EFFECT;child()
                    if not k:saved=[g.read(m,rec+0x5a+2*t,2)for t in range(3)]+[g.read(m,rec+0x80)]
                k+=1
        j+=1
    return m,calls,obs,csr,children

class Code(WindowCode):
    def __getitem__(self,pc):
        if pc in RETURNS and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)

class Machine(g.Machine):
    def __init__(self,words,body,c,index):
        connected={p.ENTRY+4*i:w for i,w in enumerate(body)}
        super().__init__(words,c,entry=CALLER,memory=initial(c,index),arguments=(0x87654321,),connected=connected)
        self.index=index;self.in_child=False;self.children=0;self.sites=set();self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if t!=p.ENTRY:return super().record_call(t)
        assert not self.in_child and self.arguments(1)==(g.EFFECT,)
        self.sites.add(self.r[31]-8);self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_csr=self.fcsr
        self.obs_start=len(self.observations);self.call_start=len(self.calls)
        self.calls.append((t,(g.EFFECT,)));self.events.append(('CALL',t,(g.EFFECT,)))
    def finish_child(self):
        m,calls,obs,csr=ref_at_csr(self.child_memory,self.c,self.child_csr)
        assert self.calls[self.call_start+1:]==calls and self.observations[self.obs_start:]==obs
        assert g.public(self.memory)==g.public(m) and self.fcsr==csr
        assert self.r[16:24]==self.child_r[16:24] and self.r[28:]==self.child_r[28:] and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.children+=1
    def verify_parent(self):
        m,calls,obs,csr,n=parent_ref(self.initial,self.c)
        assert not self.in_child and self.children==n and self.calls==calls and self.observations==obs,(self.index,'calls')
        assert {a:v for a,v in self.memory.items()if not g.home(self.c)-2048<=a<g.home(self.c)+512}=={a:v for a,v in m.items()if not g.home(self.c)-2048<=a<g.home(self.c)+512},(self.index,'memory')
        assert self.fcsr==csr and self.r[29]==g.home(self.c)
        assert self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:] and self.f[20:]==self.before_f[20:]
        return self

def streams():return g.streams()

def main():
    root=struct.unpack('>127I',(p.O/'original-dispatcher-func_15113E54.bin').read_bytes());programs=streams();coverage=set();child=set();sites=set();counts=Counter();dead=set()
    for i in range(192):
        c=g.Case(seed=i,phase=8*(i%2),rm=i%4,mutation=(i*37)%256,cached=i%3==0,count=1 if i%6==4 else (0,1,3,8)[i%4],page=i%2,alias=i%6,packed=(0x817f8001,0x7f80ffff,0x020103e9)[i%3],phase_word=g.U(0x80000000+i*2701),ticks=0x80000001)
        qs=[Machine(root,b,c,i).run().verify_parent()for b in programs];a,b,n=qs
        def outcome(q):return q.memory,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations
        assert outcome(a)==outcome(b)==outcome(n) and a.r==n.r and a.trace==n.trace and a.entry_states==n.entry_states,(i,'whole caller streams')
        demand=set(json.loads((p.O/'provider-demands-v31.json').read_bytes())['material_helper_conservative_inputs'])
        for x,y in zip(a.entry_states,b.entry_states):
            assert x[0]==y[0] and x[2:]==y[2:]
            reads=range(32) if x[0]==g.ALLOCATE else demand if x[0]==g.MATERIAL else (4,29,31)
            assert all(x[1][r]==y[1][r] for r in reads)
        diff={r for r in range(32)if a.r[r]!=b.r[r]};assert diff<={2,3,8,9},(i,diff);dead|=diff
        coverage|={pc for pc in a.visits if CALLER<=pc<CALLER+508};child|={pc for pc in a.visits if p.ENTRY<=pc<p.ENTRY+552};sites|=a.sites;counts['children']+=a.children;counts['skip'if not a.children else'called']+=1
    controls=[];c=g.Case(seed=7,mutation=0,count=3)
    bad=list(programs[0]);at=next(i for i,w in enumerate(bad) if w>>26==41);bad[at]^=0x10000
    for label,words,body in(('wrong-child-UV-store-register',root,tuple(bad)),('wrong-parent-shared-phase-field',tuple(w+4 if i==88 else w for i,w in enumerate(root)),programs[0])):
        if label.startswith('wrong-parent'):assert root[88]==0xae160080
        try:Machine(words,body,c,3).run().verify_parent()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective caller control',label))
    assert len(coverage)==127 and len(child)==138 and sites=={0x15113ee8,0x15113fc0},(len(coverage),len(child),sites)
    row=dict(function=p.FN,caller='func_15113E54',scenarios=192,executions=576,root_words_covered=127,child_reachable_words_covered=len(child),actual_callback_sites=sorted(map(hex,sites)),counts=dict(counts),raw_ABI_dead_return_GPR_differences=sorted(dead),complete_first_pass_and_group_state_sharing_paths=True,all_memory_FP_calls_and_actual_helper_demands_equal=True,raw_access_order_or_fault_register_parity_claimed=False,actual_padded_all_GPR_literal_equal=True,bounded_providers=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification-v53.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
