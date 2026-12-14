"""Literal memory cuts and explicit private choices at all four original BREAK7 sites."""
from tools.tests.game_timed_billboard_15149838_match_model import *
class Break7(Exception):pass
class TrapMachine(Machine):
    def __init__(self,*a,**kw):super().__init__(*a,**kw);self.zero_choices=0;self.trap_pc=None
    def execute(self,w):
        if w>>26==0 and w&63==27 and self.r[w>>16&31]==0:
            # Chosen HI/LO for this private zero-divisor probe only. No claim
            # that these are VR4300 hardware divide-by-zero result registers.
            self.hi=U(self.r[w>>21&31]);self.lo=0xFFFFFFFF;self.zero_choices+=1;self.r[0]=0;return
        if w==0x0007000D:self.trap_pc=self.current_pc;raise Break7
        super().execute(w)
def main():
    dest=O/'boundaries-v16.json';assert not dest.exists();assert json.loads((O/'model-v15.json').read_bytes())['passed'];ws=programs();cutsets=0;cutruns=0
    for c in(Case(expiry=0),Case(expiry=7,mode=7,life=4,phase=8),Case(expiry=7,mode=3,alias=1,life=4),Case(expiry=7,mode=3,profile=1,fcsr=3)):
        full=check(ws[1],c)
        for cut in range(full.all_accesses):
            states=[]
            for w in ws:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Inactive access cut',cut))
                assert m.all_accesses==cut;states.append(state(m));cutruns+=1
            assert states[0]==states[1]==states[2];cutsets+=1
    templates=[(Case(expiry=1,periods=(0,17,15)),22,12),(Case(expiry=2,periods=(6,0,15)),55,36),(Case(expiry=4,periods=(6,17,0)),101,56),(Case(expiry=4,minimum=0,maximum=0xFFFFFFFF),114,52)]
    runs=controls=0;seen=set();site_counts={}
    for template,index,off in templates:
        for draw,rm in itertools.product((0,1,0xFFFFFFFF),range(4)):
            c=replace(template,integers=(draw,)*5,fcsr=rm|0x54);states=[]
            for w in ws:
                m=TrapMachine(w,c)
                try:m.run()
                except Break7:pass
                else:raise AssertionError('Missing original zero divisor trap')
                assert m.trap_pc==ENTRY+4*index and m.zero_choices==1,(c,m.trap_pc,m.zero_choices)
                expected=draw if index==114 else draw&65535;assert read(m.memory,actor(c)+0x110+off,4 if index==114 else 2)==expected
                states.append(state(m));seen.update(m.visits);runs+=1
            assert states[0]==states[1]==states[2];site_counts[str(index)]=site_counts.get(str(index),0)+1
            broken=list(ws[0]);assert broken[index]==0x0007000D;broken[index]=0;m=TrapMachine(broken,c);m.run();assert m.zero_choices==1 and m.trap_pc is None;controls+=1
    assert all(ENTRY+4*i in seen for i in(22,55,101,114))
    result=dict(passed=True,literal_access_cutsets=cutsets,cut_runs=cutruns,complete_original_raw_padded_fault_state_equal=True,portable_C_fault_semantics_not_claimed=True,explicit_private_zero_DIVU_HI_dividend_LO_ffffffff=True,hardware_divide_by_zero_result_not_claimed=True,original_BREAK7_sites=site_counts,trap_runs=runs,effective_missing_BREAK_controls=controls,all4retained_trap_words_executed_under_explicit_choice=True,normal147plus4trap_words_covered=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
