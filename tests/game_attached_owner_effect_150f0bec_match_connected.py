"""Execute the complete original31-word caller with each qualified root stream."""
from tools.tests.game_attached_owner_effect_150f0bec_match_guest import *
CALLER=0x15071764;LOOKUP=0x15083e90;FOLLOW=0x150f10d4;SUBMIT=0x15161e24
def follow_effect(m,t):put(m,OWNER+(0x80 if t==FOLLOW else 0x84),t^0x55aa55aa)
class Caller(Machine):
    def __init__(self,w,c,lookup,body):
        self.outer=[];self.lookup=lookup;self.root_initial=None;self.root_home=None;code=dict(zip(range(ENTRY,ENTRY+604,4),w));super().__init__(body,c,entry=CALLER,arguments=(0x1234,),connected=code)
    def record_call(self,t):
        if t==ENTRY:
            self.h=self.r[29];self.root_home=self.h;self.d=self.h-112;self.p=self.h-132;self.root_initial=dict(self.memory)
        if t in(LOOKUP,ENTRY,FOLLOW,SUBMIT):
            args=tuple(map(U,self.arguments(10 if t==SUBMIT else 1)));self.outer.append((t,args));self.events.append(('CALL',t,args));return
        super().record_call(t)
    def hook(self,t):
        if t not in(LOOKUP,FOLLOW,SUBMIT):return super().hook(t)
        if t in(FOLLOW,SUBMIT):follow_effect(self.memory,t)
        value=OWNER if t==LOOKUP and self.lookup else 0
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def run(w,c,lookup):
    body=struct.unpack('>31I',(O/'original-caller-v15.bin').read_bytes());m=Caller(w,c,lookup,body).run();outer=[(LOOKUP,(18,))]
    if lookup:
        assert m.root_initial is not None and m.root_home is not None;r=Reference(m.root_initial,c,home=m.root_home).run();outer +=[(ENTRY,(OWNER,)),(FOLLOW,(OWNER,)),(SUBMIT,(OWNER,1,2,300,70,255,130,0,255,1))]
        want=public(r.m,c);follow_effect(want,FOLLOW);follow_effect(want,SUBMIT);assert public(m.memory,c)==want and m.calls==r.calls and m.snaps==r.snaps and m.fp_operations==r.ops and m.fcsr==r.csr
    else:assert m.root_initial is None and not m.calls and public(m.memory,c)==public(m.initial,c)
    assert m.outer==outer and m.r[29]==STACK+c.phase;return m
def main():
    dest=O/'connected-v18.json';assert not dest.exists()and json.loads((O/'caller-v15.json').read_bytes())['passed'];rows=[Case(integers=(a,b),success=s,mutation=e,rm=rm,connected=mode,phase=phase)for a,b,s,e,rm,mode,phase in itertools.product((0,1),(0,1),(0,1),(0,15),range(4),(0,7),(0,8))];seen=set()
    for c in rows:
        for lookup in(0,1):
            ms=[run(w,c,lookup)for w in streams()];assert observation(ms[0])==observation(ms[1])and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and ms[0].outer==ms[1].outer;assert state(ms[0])==state(ms[2])and ms[0].outer==ms[2].outer;seen|=set(ms[0].visits)
    assert set(range(CALLER,CALLER+124,4))<=seen
    row=dict(passed=True,cases=len(rows)*2,executions=len(rows)*6,actual_original_caller_words=31,all_caller_words_visited=True,caller_and_root_connected_under_bounded_other_providers=True,lookup_NULL_skips_all_emission=True,same_struct127_pointer_passed_and_void_result_ignored=True,ten_argument_following_submit_checked=True,original_padded_complete_machine_state_equal=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
