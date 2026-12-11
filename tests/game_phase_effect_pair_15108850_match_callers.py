"""Execute the complete authentic nine-word constructor caller."""
from tools.tests.game_phase_effect_pair_15108850_match_model import *

PARENT=0x15009870

class Caller(Machine):
    def __init__(self,parent,child,c,wrong=False):
        self.root_calls=[];self.wrong=wrong
        code=dict(zip(range(ENTRY,ENTRY+153*4,4),child))
        super().__init__(parent,c,entry=PARENT,arguments=(SOURCE_WORDS[c.seed%4],0xcafe1234),connected=code)
    def record_call(self,target):
        if target!=ENTRY:return super().record_call(target)
        self.root_calls.append(U(self.r[4]));self.root_home=U(self.r[29])
        if self.wrong:self.r[4]=self.r[5]

def main():
    dest=O/'callers-v21.json';assert not dest.exists()
    for name in('guest-v13','native-v16','objects-v14'):assert json.loads((O/(name+'.json')).read_bytes())['passed']
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,PARENT,36);blob=elf[at:at+36]
    assert hashlib.sha256(blob).hexdigest()=='f98a06760aaa139f225254582cad5bb618b85dd083146b1f6b7f03258bbba691'
    assert blob==(R/'conker/conker.us.bin').read_bytes()[0x36d20:0x36d44]
    (O/'original-parent-v21.bin').write_bytes(blob);parent=struct.unpack('>9I',blob)
    assert parent[3]>>26==3 and ((parent[3]&0x3ffffff)<<2 | (PARENT&0xf0000000))==ENTRY
    bodies=(original_words(),raw_words(),normal_words());seen=set();cases=0
    for c in corpus():
        pair=[Caller(parent,w,c)for w in bodies]
        for m in pair:m.run();assert preserved(m)and m.root_calls==[SOURCE_WORDS[c.seed%4]]
        assert public_state(pair[0])==public_state(pair[1]),c
        assert full_state(pair[0])==full_state(pair[2]),c
        seen.update(pc for pc in pair[0].visits if PARENT<=pc<PARENT+36);cases+=1
    assert seen==set(range(PARENT,PARENT+36,4))
    c=Case(1,7,0,8);good=Caller(parent,bodies[0],c);bad=Caller(parent,bodies[1],c,True);good.run();bad.run()
    assert public_state(good)!=public_state(bad)
    cuts=0
    for c in(Case(),Case(1,3,8,0)):
        m=Caller(parent,bodies[0],c);m.run()
        for cut in range(m.all_accesses):
            pair=[Caller(parent,w,c)for w in(bodies[0],bodies[2])]
            for machine in pair:
                machine.cut=cut
                try:machine.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Cut not reached',c,cut))
            assert full_state(pair[0])==full_state(pair[1]);cuts+=1
    row=dict(passed=True,complete_original_parent_words=9,parent_reached_words=9,connected_parent_cases=cases,executions=cases*3,actual_JAL_and_ignored_return_qualified=True,root_home_relative_to_actual_parent_frame=True,all_saved_GPR_FPR_SP_preserved=True,raw_all_public_bytes_and_helper_packets_equal=True,normalized_complete_CPU_RAM_trace_and_access_prefixes_equal=True,complete_fired_access_prefix_cuts=cuts,effective_wrong_forwarding_control=1,deep_factory_child_and_memcpy_are_bounded_observers=True,hardware_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
