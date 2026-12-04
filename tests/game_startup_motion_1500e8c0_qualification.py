"""Literal normalized instruction/fault prefixes and the original table dispatch window."""
import json,struct
from tools.experiments import game_startup_motion_1500e8c0_match as p
from tools.tests import game_startup_motion_1500e8c0_reference as r
from tools.tests import game_startup_motion_1500e8c0_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary

def main():
    names=('original-target.o','selected-generic.o','selected-generated.o');visits=set();prefixes=0
    for c in r.cases():
        expected,calls,raw=r.reference(r.fixture(c),c);states=[]
        for name in names:
            m,f=g.run(name,c);assert f is None and m.calls==calls and m.observations==[raw]and r.public(m.memory)==r.public(expected)
            states.append(g.snapshot(m,f));visits|=m.visits
        assert all(s==states[0]for s in states[1:])
    for c in(r.Case(),r.Case(7,3,7,8),r.Case(9,1,6)):
        base,_=g.run(names[0],c)
        for cut in range(base.all_accesses+1):
            states=[g.snapshot(*g.run(name,c,cut))for name in names];assert all(s==states[0]for s in states[1:]);prefixes+=1
    start,end=0x1500e53c,0x1500e56c;raw=(p.O/'original-callback-window.bin').read_bytes();assert len(raw)==end-start;callback_cases=0;seen=set()
    class Caller(g.Machine):
        def record_call(self,target):
            if target in(r.ENTRY,0x1500aba0):
                args=()if target==r.ENTRY else tuple(self.arguments(1));self.calls.append((target,args));self.events.append(('CALL',target,args))
            else:super().record_call(target)
        def hook(self,target):
            if target==0x1500aba0:
                assert self.calls[-1][1]==(0x12345678,);return
            # The indirect target is connected code, never a contract stub.
            count=len(self.calls);self.calls=self.calls[1:]
            try:super().hook(target)
            finally:
                assert len(self.calls)==count-1;self.calls.insert(0,(r.ENTRY,()))
    for c in list(r.cases())[::4]:
        for selector in(0,1):
            states=[]
            for name in names:
                initial=r.fixture(c);r.put(initial,0x800b0df0,0x90000);initial[0x9000a]=selector;r.put(initial,0x80082d94,r.ENTRY);r.put(initial,r.STACK+c.phase+0x18,0x12345678)
                connected=dict(zip(range(r.ENTRY,r.ENTRY+480,4),g.words(name)))
                m=Caller(list(struct.unpack('>12I',raw)),initial,c,entry=start,connected=connected);m.code=WindowCode(m.code,m);m.code.ends=(end,)
                try:m.run();assert False
                except WindowBoundary:pass
                expected,calls,packet=r.reference(initial,c)
                assert m.calls==([(r.ENTRY,())]+calls if selector else[])+[(0x1500aba0,(0x12345678,))]
                assert r.public(m.memory)==r.public(expected if selector else initial)
                assert m.r[29]==r.STACK+c.phase;seen|={v for v in m.visits if start<=v<end};states.append(g.snapshot(m,None))
            assert all(s==states[0]for s in states[1:]);callback_cases+=1
    assert len({v for v in visits if r.ENTRY<=v<r.ENTRY+480})==120 and len(seen)==12
    report=dict(function=p.FN,cases=240,normalized_executions=720,literal_fault_prefix_triples=prefixes,all120_words_reached=True,full_RAM_registers_calls_and_access_trace_equal=True,original_callback_window_words_reached=12,callback_cases=callback_cases,callback_executions=3*callback_cases,zero_selector_bypass_and_void_return_ignored=True,full_parent_not_executed=True,contract_callees_only=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
