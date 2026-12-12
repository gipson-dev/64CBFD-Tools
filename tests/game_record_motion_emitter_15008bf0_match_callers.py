"""Connect the complete unchanged dispatcher to each of the three solver streams."""
from tools.tests.game_record_motion_emitter_15008bf0_match_model import *
class ConnectedCode:
    def __init__(self,code,owner):self.code,self.owner=code,owner
    def __contains__(self,pc):return pc in self.code
    def __getitem__(self,pc):
        m=self.owner
        if pc==ENTRY:
            assert m.pending is None
            m.pending=(tuple(m.r[i] for i in SAVED),tuple(m.f[20:]),m.r[31],m.r[4],wire(m.memory)+bytes(m.memory[m.r[29]+i] for i in range(16)))
            m.root_entries.append(m.pending)
        elif m.pending is not None and pc==m.pending[2]:
            saved,fp,continuation,arg,before=m.pending
            assert tuple(m.r[i] for i in SAVED)==saved and tuple(m.f[20:])==fp
            m.root_exits.append((arg,m.r[2],continuation,wire(m.memory)+bytes(m.memory[m.r[29]+i] for i in range(16))))
            m.pending=None
        return self.code[pc]

class Connected(Machine):
    def __init__(self,words,memory,c,root):
        super().__init__(words,memory,c,entry=PARENT,connected={ENTRY+4*i:w for i,w in enumerate(root)})
        self.pending=None;self.code=ConnectedCode(self.code,self)

@lru_cache(None)
def parent_cases():
    selected=tuple(cases())[::40][:64]
    selected=tuple(replace(c,mode=i%4) for i,c in enumerate(selected))
    return tuple((replace(c,phase=phase),selector) for c,phase,selector in itertools.product(selected,(0,8),(22,0,1,2,7,11,12,15,21)))

def main():
    dest=O/'callers-v33.json';assert not dest.exists();words=struct.unpack('>16I',(O/'original-parent-v9.bin').read_bytes())
    frames=[65536-(w&65535) for w in words if w>>16==0x27BD and w&0x8000];assert frames==[24],frames
    visits=[set(),set(),set()];root_visits=[set(),set(),set()];count=0;entered=0
    for c,selector in parent_cases():
        initial=fixture(c,selector);expected,calls,packet,call_wires=reference(initial,c,home=STACK+c.phase-24,parent=True,selector=selector)
        if selector==22:calls=[(ENTRY,(OWNER,))]+calls
        states=[]
        for i,root in enumerate(roots()):
            m=Connected(words,initial,c,root).run()
            assert wire(m.memory)==wire(expected) and m.calls==calls,(i,c,selector,'RAM/calls')
            assert m.observations==([] if packet is None else [packet]) and m.call_wires==call_wires
            assert len(m.root_entries)==len(m.root_exits)==(selector==22) and m.pending is None
            assert m.r[2]==1 and m.r[29]==STACK+c.phase and m.r[31]==0xDEAD0000
            visits[i]|=set(range(PARENT,PARENT+64,4))&m.visits;root_visits[i]|=set(range(ENTRY,ENTRY+468,4))&m.visits
            states.append((wire(m.memory),m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.call_wires,m.root_entries,m.root_exits))
        assert states[0]==states[1]==states[2],(c,selector,'caller continuation');count+=1;entered+=selector==22
    assert len(visits[0])>=14 and visits[0]==visits[1]==visits[2]
    assert [len(v) for v in root_visits]==[117,116,117]
    row=dict(passed=True,parent='func_1501396C',complete_parent_slot_words=16,parent_frame=24,parent_reachable_words=[len(v) for v in visits],parent_unreachable_slot_words=[i for i in range(16) if PARENT+4*i not in visits[0]],cases=count,executions=3*count,Root_entered_cases=entered,actual_null_selector_cases=count-entered,all_eight_actual_null_entries_and_index22_checked=True,Root_reachable_words=[len(v) for v in root_visits],Root_entry_exit_wire_bytes=292,exact_arguments_and_all_saved_GPR_FPR_SP_RA_and_continuations=True,Root_return_ignored_and_parent_return_one=True,original_parent_body_and_table_unchanged=True,other_nonzero_callback_entries_not_executed=True,contract_leaf_services_only=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
