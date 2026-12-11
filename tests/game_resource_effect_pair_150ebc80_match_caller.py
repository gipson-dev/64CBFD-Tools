"""Connect the complete literal 100-word query caller to each root stream."""
from tools.tests.game_resource_effect_pair_150ebc80_match_guest import *
CALLER=0x150eb484;LOOKUP=0x15083e90;GEOMETRY=0x150a34b0;UPDATE=0x150a2864
BASE_POINTER=0x800d3098;TABLE=0x80088aa0;CTX=0x60000;V=0x70000
TABLES=(1,2,4,3,45,46,47,48,49,50,51,52)
@dataclass(frozen=True)
class CallerCase(Case):
    effect:int=255
    context:int=1
    present:int=1
    hit:int=0
    status:int=1

def caller_fixture(c):
    m=fixture(c);base=RECORD-TABLES[c.hit]*52 if 0<=c.hit<4 else RECORD-52
    m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(-32,80*52+32)})
    for at,v in((0,c.x),(2,c.y),(4,c.z),(8,c.height)):put(m,RECORD+at,v,2)
    m.update({CTX+i:(i*7+c.seed*11+90)&255 for i in range(-32,0x310)})
    put(m,BASE_POINTER,base)
    for i,v in enumerate(TABLES):put(m,TABLE+i*4,v)
    put(m,TABLE+48,0x437f0000)
    for i in range(12):put(m,V+i*4,bits((i-5)*.5))
    return m

class CallerMachine(Machine):
    def __init__(self,w,c):
        parent=struct.unpack('>100I',(O/'func_150EB484-original-v9.bin').read_bytes());code=dict(zip(range(ENTRY,ENTRY+568,4),w));self.checks=0;self.root_start=None
        super().__init__(parent,c,caller_fixture(c),entry=CALLER,args=(V,V+16,V+32),connected=code)
    def record_call(self,t):
        if t not in(LOOKUP,GEOMETRY,UPDATE,ENTRY):return super().record_call(t)
        counts={LOOKUP:1,GEOMETRY:4,UPDATE:2,ENTRY:3};a=tuple(self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:assert a==(RECORD,255,1),a;self.root_start=len(self.calls)
    def hook(self,t):
        if t not in(LOOKUP,GEOMETRY,UPDATE):
            old=self.calls;assert self.root_start is not None;self.calls=old[self.root_start:]
            try:super().hook(t)
            finally:self.calls=old
            return
        a=self.calls[-1][1];v=0xdeadbeef
        if t==LOOKUP:v=CTX if self.case.present else 0
        if t==GEOMETRY:
            v=self.case.status if self.checks==self.case.hit else 0;self.checks+=1
            if v:
                for i in range(3):put(self.memory,a[3]+4*i,bits((i+1)*2.5))
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(v)

def public(m):return{a:v for a,v in m.items()if not STACK-512<=a<STACK+256}
def reference_caller(c,initial,machine):
    m=dict(initial);calls=[(LOOKUP,(9,))];base=read(m,BASE_POINTER);indexlist=TABLES if c.present else(76,)
    for n,index in enumerate(indexlist):
        a=(base+index*52,V,V+16,V+32);calls.append((GEOMETRY,a))
        if n!=c.hit:continue
        for i in range(3):put(m,V+32+i*4,bits((i+1)*2.5))
        if not c.present:put(m,base+76*52+24,1);return public(m),calls,[],0
        if n<4:
            calls.append((UPDATE,(index,1)));put(m,CTX+0x2e8,n+1);calls.append((ENTRY,(RECORD,255,1)))
            m,child,obs=reference(c,m,machine.before,machine.saved_f,home=STACK+c.phase-80-152);calls+=child
            return public(m),calls,obs,1
        return public(m),calls,[],1
    return public(m),calls,[],0

def main():
    dest=O/'caller-v15.json';assert not dest.exists()and json.loads((O/'guest-v14.json').read_bytes())['passed'];ws=variants();seen=set();root_seen=set();count=0
    rows=[CallerCase(index=n,hit=h,mutation=mu,status=status,phase=(n%2)*8,seed=n)for n,(h,mu,status)in enumerate(itertools.product(range(-1,12),range(8),(1,0x80000000)))]
    rows +=[CallerCase(present=0,hit=h,mutation=mu,seed=500+mu,phase=8*(mu%2))for h,mu in itertools.product((-1,0),range(8))]
    for c in rows:
        ms=[CallerMachine(w,c)for w in ws];expected,calls,obs,answer=reference_caller(c,caller_fixture(c),ms[0])
        for m in ms:
            m.run();assert public(m.memory)==expected,(c,'public memory');assert m.calls==calls,(c,'calls',m.calls,calls);assert m.observations==obs,(c,'observations');assert m.r[2]==answer and m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[1])==full(ms[2]);seen.update(ms[0].visits);count+=1
    visited=seen&set(range(CALLER,CALLER+400,4));assert len(visited)==100,len(visited)
    cuts=0
    for c in(CallerCase(mutation=7,hit=3,phase=8),CallerCase(present=0,hit=0)):
        good=CallerMachine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=CallerMachine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Missing caller access cut')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    result=dict(passed=True,complete_actual_caller='func_150EB484',caller_words=100,caller_words_visited=len(visited),cases=count,executions=count*3,all_four_priority_hits_eight_secondary_hits_miss_and_null_context=True,root_receives_selected_record_effect255_context1=True,caller_overwrites_incidental_root_return_with1=True,root_contract_mutations_connected=True,complete_memory_and_final_machine_state_equal=True,independent_public_reference_calls_and_observations_equal=True,original_padded_fired_access_cut_pairs=cuts,geometry_context_lookup_and_record_update_are_observers=True,prior_deep_geometry_and_grandparent_qualification_not_rerun=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
