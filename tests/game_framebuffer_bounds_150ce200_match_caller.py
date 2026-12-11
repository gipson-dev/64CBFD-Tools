"""Execute the complete real 41-word callback dispatcher around all root forms."""
from tools.tests.game_framebuffer_bounds_150ce200_match_guest import *
CALLER,REGISTRY,TICKS,RETIRE,OTHER,MARK=0x1515ffec,0x8008b0d0,0x800be9e4,0x1516972c,0x151600d8,0xb0000
@dataclass(frozen=True)
class CallerCase(Case):
    header_flags:int=0
    timer:int=10
    ticks:int=1
    callback:int=1
    other_result:int=1

def caller_corpus():
    n=0
    def row(**kw):
        nonlocal n
        c=CallerCase(index=n,phase=(n%2)*8,seed=n,**kw);n+=1;return c
    for flags in range(256):yield row(header_flags=flags,timer=(-1,0,1,32767)[flags%4],ticks=(1,-1,0,32767)[flags%4],state=0 if flags%7==0 else 1,mutation=flags%4)
    for timer,ticks,flags,callback in itertools.product((-32768,-1,0,1,32,32767),(-32768,-1,0,1,32767),(0,1,128,255),(-1,0,1)):yield row(timer=timer,ticks=ticks,header_flags=flags,callback=callback,other_result=n%2)
    for kw in(dict(),dict(state=0),dict(identity=0),dict(matrix=0),dict(project=0),dict(mutation=3),dict(x=bits(-2.),y=bits(-3.)),dict(x=bits(290.),y=bits(214.))):yield row(**kw)

def caller_fixture(c):
    m=fixture(c);m[RECORD+14]=c.header_flags;m[RECORD+15]=c.callback&255;put(m,RECORD+18,c.timer,2);put(m,TICKS,U(c.ticks));put(m,REGISTRY,OTHER);put(m,REGISTRY+4,ENTRY);put(m,MARK,0xa5a5a5a5);return m

class CallerMachine(Machine):
    def __init__(self,root,c,initial=None):
        parent=struct.unpack('>41I',(O/'func_1515FFEC-original-v21.bin').read_bytes());code=dict(zip(range(ENTRY,ENTRY+592,4),root));super().__init__(parent,c,caller_fixture(c)if initial is None else initial,entry=CALLER,args=(RECORD,),connected=code)
    def record_call(self,target):
        if target in(ENTRY,RETIRE,OTHER):
            args=tuple(self.arguments(1));assert args==(RECORD,),args;self.calls.append((target,args));self.events.append(('CALL',target,args));return
        prior=self.case;self.case=replace(prior,phase=prior.phase-32)
        try:super().record_call(target)
        finally:self.case=prior
    def hook(self,target):
        if target in(TRANSFORM,PROJECT):return super().hook(target)
        assert target in(RETIRE,OTHER),hex(target)
        if target==RETIRE:put(self.memory,MARK,0x13579bdf)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(self.case.other_result if target==OTHER else 0xdeadbeef)

def public(m):return{a:v for a,v in m.items()if not STACK-256<=a<STACK+256}
def caller_reference(c,initial):
    m=dict(initial);calls=[];remove=False
    if c.header_flags&1:
        value=(c.timer-c.ticks)&65535;put(m,RECORD+18,value,2);remove=bool(value&32768)
    if not remove and c.callback!=-1:
        target=ENTRY if c.callback==1 else OTHER;calls.append((target,(RECORD,)))
        if target==ENTRY:m,child,answer=reference(replace(c,phase=c.phase-32),m);calls+=child
        else:answer=c.other_result
        if not answer:remove=True
    if remove:calls.append((RETIRE,(RECORD,)));put(m,MARK,0x13579bdf)
    return public(m),calls

def main():
    dest=O/'caller-v34.json';assert not dest.exists()and json.loads((O/'guest-v24.json').read_bytes())['passed'];ws=variants();seen=set();count=0;root_seen=set()
    for c in caller_corpus():
        initial=caller_fixture(c);expected,calls=caller_reference(c,initial);ms=[CallerMachine(w,c,initial).run()for w in ws]
        for m in ms:assert public(m.memory)==expected and m.calls==calls,(c,'public memory/calls',m.calls,calls);assert m.f[20:]==m.saved_f
        assert ms[0].memory==ms[1].memory==ms[2].memory,(c,'whole frame');assert full(ms[0])==full(ms[2]);seen.update(ms[0].visits);root_seen.update(ms[0].visits&set(range(ENTRY,ENTRY+592,4)));count+=1
    parent=seen&set(range(CALLER,CALLER+164,4));assert len(parent)==41,(len(parent),[hex(v)for v in set(range(CALLER,CALLER+164,4))-parent])
    cuts=0
    for c in(CallerCase(),CallerCase(header_flags=1,timer=0,ticks=1),CallerCase(state=0)):
        good=CallerMachine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for root in(ws[0],ws[2]):
                m=CallerMachine(root,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Caller access cut did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    row=dict(passed=True,complete_actual_caller='func_1515FFEC',caller_words=41,caller_words_visited=len(parent),root_words_visited=len(root_seen),cases=count,executions=count*3,all256_header_flag_bytes=True,signed16_timer_wrapping_and_expiry=True,actual2entry_registry_root_slot1_other_slot0_and_minus1_skip=True,root0_result_retires_record=True,whole_memory_raw_original_padded_equal=True,calls_and_independent_public_reference_equal=True,original_padded_complete_states_equal=True,original_padded_fired_caller_access_cut_pairs=cuts,other_callback_retirement_and_root_helpers_are_explicit_observers=True,raw_fault_prefix_and_hardware_FCSR_not_claimed=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active');dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
