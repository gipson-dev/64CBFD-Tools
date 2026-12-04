"""Authentic used-argument/ignored-return window; full caller stays unrecovered."""
import json,struct
from tools.tests import game_sequence_resource_cleanup_1501e540_guest as g
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START,STOP=0x1501e900,0x1501e914
class Machine(g.Machine):
    def __init__(self,*args,**kwargs):
        self.target_args=[];super().__init__(*args,**kwargs)
    def record_call(self,target):
        if target==g.ENTRY:
            self.target_args.append(tuple(self.arguments(1)))
        else:super().record_call(target)
def main():
    blob=(p.O/'original-caller-func_1501E81C.bin').read_bytes()
    assert p.hashlib.sha256(blob).hexdigest()=='6875875ea92c4d6598688abcdc4e078ad29b263d24b6506eddb5dbd0083f4cf1'
    body=list(struct.unpack_from('>5I',blob,START-0x1501e81c))
    assert body==[0x0d407950,0x02002025,0x44800000,0x3c01800c,0x8fa20044]
    seen=set();cases=[c for c in g.cases() if c.phase==0 and c.mode!=7];programs=g.streams();controls=0
    for c in cases:
        runs=[]
        for words in programs:
            code=dict(zip(range(g.ENTRY,g.ENTRY+508,4),words));code[STOP]=0
            m=Machine(body,c,entry=START,connected=code);m.r[16]=c.slot;m.initial_regs=m.r[:]
            m.r[4]=0x87654321;g.put(m.memory,g.STACK+0x44,0x13579bdf)
            m.initial=dict(m.memory);m.code=WindowCode(m.code,m);m.code.ends=(STOP,)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Caller boundary not reached')
            expected,calls,obs=g.reference(m.initial,c,home=g.STACK)
            # The call window uses S0 for A0; target preserves S0 and returns to +8.
            assert m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected)
            assert m.target_args==[(c.slot,)] and m.r[2]==0x13579bdf
            assert m.f[0]==0 and m.r[1]==0x800c0000 and m.r[16]==c.slot and m.r[29]==g.STACK
            assert STOP in m.visits and g.ENTRY in m.visits
            runs.append(m);seen.update(m.visits)
        assert all(g.state(m)==g.state(runs[0]) for m in runs[1:])
    # Independent wrong-slot and removed V0-kill controls on a nonempty fixture.
    c=g.Case(slot=1,count=3);base=programs[0]
    for label,index,word in [('wrong_slot',1,0x00002025),('used_return_kill',4,0)]:
        broken=body[:];broken[index]=word;code=dict(zip(range(g.ENTRY,g.ENTRY+508,4),base));code[STOP]=0
        m=Machine(broken,c,entry=START,connected=code);m.r[16]=1;g.put(m.memory,g.STACK+0x44,0x13579bdf);m.initial=dict(m.memory);m.code=WindowCode(m.code,m);m.code.ends=(STOP,)
        try:m.run()
        except WindowBoundary:pass
        expected,calls,obs=g.reference(m.initial,c,home=g.STACK)
        assert m.calls!=calls or m.observations!=obs or g.public(m.memory)!=g.public(expected) or m.r[2]!=0x13579bdf,label
        controls+=1
    report=dict(function=p.FN,original_caller='func_1501E81C',original_caller_words=len(blob)//4,original_caller_SHA256=p.hashlib.sha256(blob).hexdigest(),literal_window_words=5,window_start=hex(START),window_end=hex(STOP),cases=len(cases),target_executions=len(cases)*4,used_argument_A0_from_S0=True,return_V0_killed_before_use=True,f0_reset_and_global_address_prefix_checked=True,controls=controls,full_original_caller_and_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
