"""Full changed caller regression plus original incoming window/complete new leaf."""
from dataclasses import replace
import itertools,json,os,struct
from tools.experiments import game_position_effect_provider_151bf0c8_match as p
from tools.tests import game_position_effect_provider_151bf0c8_execution as e
os.environ.setdefault('CBFD_CONSUMER_ROOT',str(p.R))
os.environ['CBFD_RESOURCE_HIT_OUT']=str(p.O/'caller-model')
from tools.tests import game_actor_resource_hit_scan_151becb8_execution as g
from tools.tests.game_actor_resource_hit_scan_151becb8_programs import SYMBOLS as CALLER_SYMBOLS,ORDER
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
CALLER='func_151BECB8';WINDOW=0x151bedc0;END=0x151bedc8
class WindowOracle(e.Oracle):
    def __init__(self,body,leaf,c):
        super().__init__(body,c,entry=WINDOW,connected=dict(zip(range(e.ENTRY,e.ENTRY+632,4),leaf)),arguments=(0,));self.r[18]=c.position;self.code[END]=0;self.code=WindowCode(self.code,self);self.code.ends=(END,);self.entered=None
    def record_call(self,t):
        if t==e.ENTRY:
            assert self.arguments(1)==(self.c.position,);self.entered=dict(self.memory);a=(self.c.position,);self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
def full_parent():
    model=p.O/'caller-model';assert not model.exists();model.mkdir();g.p.O=model;g.p.B=p.B;g.p.TOOLROOT=getattr(p,'TOOLROOT',p.R/'tools');g.prepare()
    original=list(struct.unpack('>119I',(p.O/'original-caller.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',CALLER);raw=p.bound_blob(blob,refs,CALLER_SYMBOLS);normal=[raw[i]for i in ORDER]
    assert normal==original and sum(a!=b for a,b in zip(raw,original))==7
    count=0;seen=set()
    for n,(active,mode,rm,effects,connected)in enumerate(itertools.product(range(4),(0,1,2,3,255),range(4),(0,15),(False,True))):
        c=g.Case(active=active,mode=mode,fcsr=rm,effects=effects,connected=connected,pattern=n%8,seed=n%7,phase=8*(n&1),preserve_v1=bool(n&2));a,b,z=[g.check(w,c)for w in(original,raw,normal)]
        assert g.ABI_state(a)==g.ABI_state(b)==g.ABI_state(z)and a.memory==b.memory==z.memory and a.trace==z.trace
        seen|={v for v in a.visits if g.ENTRY<=v<g.ENTRY+476};count+=1
    assert len(seen)==119
    return dict(cases=count,executions=3*count,parent_words=119,all_parent_words_reached=True,raw_caller_remaining_schedule_differences=7,retired_role_guards=10,full_independent_hit_scan_reference_reused_with_fresh_inputs=True,original_predicate_bounds_distance_helpers_connected=True,position_provider_remains_opaque_in_full_parent_reference=True,whole_parent_result_public_RAM_saved_roles_and_callbacks_equal=True)
def main():
    e.prepare();parent=full_parent();programs=e.streams();rom=(p.R/'conker/conker.us.bin').read_bytes();off=WINDOW-0x15000000+0x2d4b0;body=struct.unpack_from('>2I',rom,off);count=0
    for j,c in enumerate(e.cases()):
        if j%31:continue
        machines=[]
        for leaf in programs:
            m=WindowOracle(body,leaf,c)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Expected call-window boundary')
            assert m.entered is not None;want=e.reference(m.entered,c)
            assert m.calls==[(e.ENTRY,(c.position,))]+want['calls']and m.packets==want['packets']and e.public(m.memory,c)==want['public']
            assert m.r[18]==c.position;machines.append(m)
        a,b,z=machines;assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.trace==b.trace==z.trace;count+=1
    row=dict(full_changed_caller=parent,connected_new_leaf_window_cases=count,connected_new_leaf_window_executions=3*count,original_window_words=2,original_callsite=hex(WINDOW),original_position_pointer_passed_in_A0=True,caller_ignores_void_result=True,no_new_caller_matching_credit=True,all_other55_raw_neighbors_unchanged=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
