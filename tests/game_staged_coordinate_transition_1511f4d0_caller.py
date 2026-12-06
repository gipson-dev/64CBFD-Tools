"""Execute the original complete dispatcher with each qualified leaf stream."""
from dataclasses import replace
from collections import Counter
import json,struct
from tools.experiments import game_staged_coordinate_transition_1511f4d0_match as p
from tools.tests import game_staged_coordinate_transition_1511f4d0_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER=p.SYMBOLS['func_15113E54'];GROUP=0x280000
TOTAL,LIMIT,BASE,NGR,GROUPPTR=(p.SYMBOLS[n]for n in('D_800DBEF0','D_800DBF98','D_800DBEF4','D_80087380','D_800D23C0'))
RETURNS=(0x15113ef0,0x15113fc8)

def initial(c,index):
    m=g.fixture(c)
    for j in range(4):
        rec=g.EFFECT+160*j;m[rec+0x6f]=0x40 if j==0 and index%11!=2 else 0;m[rec+0x6e]=0 if j==0 and index%13!=4 else 1
        for k in range(3):g.put(m,rec+0x5a+2*k,0x8000+j*77+k,2)
        g.put(m,rec+0x80,g.fp.bits(float(j)))
    for a,v in((BASE,g.EFFECT),(TOTAL,4 if index%4 else 0),(LIMIT,0 if index%4 else 1),(GROUPPTR,GROUP),(NGR,0 if index%17==0 else 3)):g.put(m,a,v)
    for j in range(72):m[GROUP+j]=(j*29+c.seed)&255
    patterns=((0x2000,0x2000,0x1000,0x2001,0x2002,0x2000),(0x1000,0x2000),(0x2001,0x2000,0x2002),(0x2002,0x2000),())
    for j in range(3):
        keys=patterns[(index+j)%len(patterns)];g.put(m,GROUP+24*j+2,len(keys),2)
        for k,key in enumerate(keys or(0x2000,)):g.put(m,GROUP+24*j+8+2*k,key,2)
    return m

def parent_ref(initial,c):
    m=dict(initial);csr=g.csr(c);children=0;saved=[0,0,0,0]
    def child():
        nonlocal m,csr,children
        m,csr=g.reference(m,c,status=csr);children+=1
    def enabled(rec):return m[rec+0x6f]&0x40 and m[rec+0x6e]==0
    for j in range(max(0,g.S(g.U(g.read(m,TOTAL)-g.read(m,LIMIT))))):
        rec=g.read(m,BASE)+160*j
        if enabled(rec):assert rec==g.EFFECT;child()
    j=0
    while j<g.S(g.read(m,NGR)):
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
    return m,csr,children

class Code(WindowCode):
    def __getitem__(self,pc):
        if pc in RETURNS and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
class Machine(g.Machine):
    def __init__(self,words,body,c,index):
        connected={p.ENTRY+4*i:w for i,w in enumerate(body)};super().__init__(words,c,entry=CALLER,memory=initial(c,index),arguments=(0x87654321,),connected=connected)
        self.index=index;self.in_child=False;self.children=0;self.sites=set();self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        assert t==p.ENTRY and not self.in_child and self.arguments(1)==(g.EFFECT,)
        self.sites.add(self.r[31]-8);self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_csr=self.fcsr;self.calls.append((t,(g.EFFECT,)))
    def finish_child(self):
        m,csr=g.reference(self.child_memory,self.c,status=self.child_csr);assert g.public(self.memory)==g.public(m)and self.fcsr==csr
        assert self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]and self.f[20:]==self.child_f[20:];self.in_child=False;self.children+=1
    def verify_parent(self):
        m,csr,n=parent_ref(self.initial,self.c);assert not self.in_child and self.children==n and len(self.calls)==n
        public=lambda m:{a:v for a,v in m.items()if not g.home(self.c)-2048<=a<g.home(self.c)+512}
        assert public(self.memory)==public(m)and self.fcsr==csr,(self.index,'whole public parent state')
        assert self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:];return self

def main():
    root=struct.unpack('>127I',(p.O/'interfaces-v20/func_15113E54.bin').read_bytes());programs=g.streams();coverage=set();child=set();sites=set();counts=Counter();dead=set()
    for i in range(192):
        c=g.Case(seed=i,phase=8*(i%2),rm=i%4,flags=i%8,origin=0 if i%3 else 0x80007fff,first=i%16,second=(i*3)%16,ticks=(1,3,13,0xffffffff)[i%4],size=(71,-71,0x7fffffff)[i%3],scale=0x3eaaaaab)
        a,b,n=[Machine(root,body,c,i).run().verify_parent()for body in programs]
        def observation(q):return g.public(q.memory),q.f,q.hi,q.lo,q.fcsr,q.calls
        assert observation(a)==observation(b)==observation(n)and(a.memory,a.r,a.trace)==(n.memory,n.r,n.trace),(i,'caller correspondence')
        dead|={r for r in range(32)if a.r[r]!=b.r[r]};coverage|={pc for pc in a.visits if CALLER<=pc<CALLER+508};child|={pc for pc in a.visits if p.ENTRY<=pc<p.ENTRY+664};sites|=a.sites;counts['children']+=a.children;counts['skip'if not a.children else'called']+=1
    controls=[];c=g.Case(seed=7)
    bad=list(programs[0]);at=next(i for i,w in enumerate(bad)if w>>26==41 and w&65535==0x150);bad[at]+=4
    for label,words,body in(('wrong-child-coordinate-field',root,tuple(bad)),('wrong-parent-shared-phase-field',tuple(w+4 if i==88 else w for i,w in enumerate(root)),programs[0])):
        if label.startswith('wrong-parent'):assert root[88]==0xae160080
        try:Machine(words,body,c,3).run().verify_parent()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective original-caller control',label))
    assert len(coverage)==127 and sites=={0x15113ee8,0x15113fc0},(len(coverage),sites)
    row=dict(function=p.FN,caller='func_15113E54',scenarios=192,executions=576,root_words_covered=127,child_reachable_words_covered=len(child),actual_callback_sites=sorted(map(hex,sites)),counts=dict(counts),raw_ABI_dead_return_GPR_differences=sorted(dead),complete_first_pass_and_group_sharing_paths=True,all_public_FP_HILO_and_calls_equal=True,raw_private_frame_or_access_order_identity_not_claimed=True,padded_all_GPR_RAM_and_access_order_literal_equal=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification-v21.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
