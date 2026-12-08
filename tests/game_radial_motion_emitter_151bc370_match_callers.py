"""All 178 original parent words with the three child streams and live frames."""
import tools.tests.game_radial_motion_emitter_151bc370_match_guest as g
from tools.tests.game_radial_motion_emitter_151bc370_match_guest import *
from dataclasses import replace
import math
PARENT=0x151349d0;DESC=0x30000;COORDS=0x40000;PRED=0x151BC580;FREE=0x1516972c
PWORDS=struct.unpack('>178I',(O/'caller-original-v13.bin').read_bytes())
class Code(TrackedCode):
    def __getitem__(self,p):
        if self.owner.active is not None and p==self.owner.active['return']:
            self.owner.child_return()
        return super().__getitem__(p)

def fixture_parent(c):
    c=replace(c,alias=0);m=fixture(c)
    for p,n in((DESC,96),(COORDS,16),(SYMBOLS['D_80089AFC'],32),(SYMBOLS['D_800BE9A4'],4),(SYMBOLS['D_800BE9E4'],4)):
        m.update({p+j:(p+j+c.seed*13)&255 for j in range(n)})
    for j in range(3):put(m,DESC+16+j*4,COORDS+j*4);put(m,COORDS+j*4,bits(float(j+1)));put(m,DESC+44+j*4,bits(float(j+1)+(c.seed%3-1)*0.5))
    put(m,DESC+28,bits(0.125));put(m,DESC+32,bits(1.));put(m,DESC+36,(0,1,0x7fff,0x8000,0xffff)[c.seed%5],2)
    m[DESC+38]=c.seed%8;m[DESC+39]=4;m[DESC+41]=255 if c.seed%3==0 else 0
    put(m,DESC+56,bits(0.25));put(m,DESC+60,bits((0.,0.75,1.,1.25,2.5,6.75,8.)[(c.seed//8)%7]))
    put(m,SYMBOLS['D_800BE9A4'],bits(0.5));put(m,SYMBOLS['D_800BE9E4'],(0,1,7,0xffffffff)[c.seed%4])
    for j,t in enumerate((0x15134cd4,0x151a7610,0x15159bb0,0x151b86f4,ENTRY,0x15136ae4,0x150c2898,PRED)):put(m,SYMBOLS['D_80089AFC']+4*j,t)
    if c.seed%17==0:put(m,SYMBOLS['D_80089AFC']+16,0)
    return m

class Parent(g.Machine):
    def __init__(self,child,c):
        self.c=replace(c,alias=0);self.active=None;self.entries=0;self.boundaries=[];self.parent_calls=0
        FactoryOracle.__init__(self,PWORDS,fixture_parent(c),c,entry=PARENT,s=SYMBOLS,arguments=(DESC,),connected={ENTRY+4*i:w for i,w in enumerate(child)})
        self.before_f=self.f[:];self.code=Code(self.code,self)
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==4:
            self.dispatched_word=w;self.f[w>>6&31]=bits(math.sqrt(floating(self.f[w>>11&31])))
        else:super().execute(w)
    def record_call(self,t):
        if t==ENTRY:
            home=self.r[29];a=(self.f[12],self.f[14],self.r[6],self.r[7],read(self.memory,home+16),read(self.memory,home+20),read(self.memory,home+24));assert a[6]==DESC
            childcase=replace(self.c,phase=home-STACK)
            expected=reference(self.memory,childcase,a,home)
            self.calls.append((t,a));self.events.append(('CALL',t,a));self.entries+=1
            self.active=dict(return_=self.r[31],home=home,case=childcase,expected=expected,start=len(self.calls),obs=len(self.observations),gp=self.r[:],fp=self.f[:],frame=bytes(self.memory[home+j] for j in range(16,176)))
            self.active['return']=self.active.pop('return_');self.counts={INT:0,FLOAT:0,EMIT:0};return
        if self.active is not None:return g.Machine.record_call(self,t)
        assert t in(FLOAT,PRED,FREE),hex(t)
        a=() if t==FLOAT else (self.r[4],);assert not a or a==(DESC,)
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.parent_calls+=1
    def hook(self,t):
        if self.active is not None:
            # Child provider ordinals exclude preceding parent calls.
            oldcalls=self.calls;self.calls=self.calls[self.active['start']:]
            try:g.Machine.hook(self,t)
            finally:self.calls=oldcalls
            return
        assert t in(FLOAT,PRED,FREE)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==FLOAT:self.f[0]=bits((self.c.seed+self.parent_calls)%16/16.)
        else:self.r[2]=int(self.c.seed%2!=0) if t==PRED else 0xabc00000+self.c.seed
    def child_return(self):
        a=self.active;m,calls,obs,result=a['expected']
        assert self.calls[a['start']:]==calls and self.observations[a['obs']:]==obs
        assert public_bytes(self.memory,self.c)==public_bytes(m,self.c) and U(self.r[2])==result
        assert self.r[16:24]==a['gp'][16:24] and self.r[26:]==a['gp'][26:] and self.f[20:]==a['fp'][20:]
        assert bytes(self.memory[a['home']+j] for j in range(16,176))==a['frame'],'Live parent frame changed'
        self.boundaries.append((result,tuple(calls)));self.active=None
    def verify(self):
        assert self.active is None and self.f[20:]==self.before_f[20:]
        assert self.r[16:24]==self.before[16:24] and self.r[26:]==self.before[26:]

def main():
    dest=O/'caller-v28.json';assert not dest.exists();programs=streams();cover=set();entries=0;childcover=[set(),set(),set()];values=set()
    for seed in range(256):
        c=Case(seed,seed&1,0,(seed&1)*8);machines=[]
        for j,ws in enumerate(programs):
            m=Parent(ws,c).run();m.verify();machines.append(m);cover|={p for p in m.visits if PARENT<=p<PARENT+712};childcover[j]|={p for p in m.visits if ENTRY<=p<ENTRY+528}
        x,y,z=machines
        def result(m):return m.memory,m.r,m.f,m.calls,m.observations,m.hi,m.lo,m.condition,m.boundaries
        assert result(x)==result(y)==result(z),(seed,'Caller complete state')
        assert fullstate(x)==fullstate(z);entries+=x.entries;values.update(v for v,_ in x.boundaries)
    assert entries>0 and len(values)>4
    result=dict(passed=True,cases=256,executions=768,complete_original_caller_words=178,parent_words_visited=len(cover),
        child_words_visited=list(map(len,childcover)),child_entries=entries,distinct_forwarded_integer_results=len(values),
        all_child_entrances_independently_reference_verified=True,caller_live_saved_FP20_through_FP31_and_GP_restored=True,
        all_parent_private_frame_bytes_preserved_by_child=True,parent_result_and_complete_public_bytes_equal=True,
        predicate_release_null_callback_and_multiple_emission_routes=True,providers_are_bounded_contracts_not_gameplay=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
