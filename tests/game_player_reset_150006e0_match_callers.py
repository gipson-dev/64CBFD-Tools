"""Connect both original category-forwarding windows to every root stream."""
from tools.tests.game_player_reset_150006e0_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
NEXT=0x1510b070
class Caller(Machine):
    def __init__(self,w,c,row,bad=False):
        allwords=struct.unpack('>6I',(O/row['window']).read_bytes());call=int(row['call_VA'],16);first=row['function']=='func_15007B3C';body=list(allwords[1:] if first else allwords[2:]);entry=call-4 if first else call
        if bad:body[2 if first else 1]=0x34040000
        code=dict(zip(range(ENTRY,ENTRY+600,4),w));self.outer=[];self.root_initial=None;self.root_home=None;self.outer_entry=entry;self.outer_end=call+16;self.first=first
        super().__init__(body,c,entry=entry,arguments=(0x800c0000,),connected=code)
        self.r[18]=COUNT;self.before[18]=COUNT
        self.code=WindowCode(self.code,self);self.code.ends={self.outer_end}
    def record_call(self,t):
        if t in (ENTRY,NEXT):
            a=tuple(map(U,self.arguments(1)));self.outer.append((t,a));self.events.append(('CALL',t,a))
            if t==ENTRY:self.home=self.r[29];self.root_home=self.home;self.root_initial=dict(self.memory)
            return
        super().record_call(t)
    def hook(self,t):
        if t!=NEXT:return super().hook(t)
        for i in range(4):self.put(self.r[29]+4*i,0xb6000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
        self.f[:20]=[0xa6000000+i for i in range(20)];self.r[2]=0x7540
def run(w,c,row,bad=False):
    m=Caller(w,c,row,bad)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing caller window end')
    assert m.root_initial is not None;r=Reference(m.root_initial,c,home=m.root_home).run()
    assert observation(m)==(public(r.m,c),r.calls,r.snaps,r.ops,r.csr),(c,'caller observation')
    expected=[(ENTRY,(U(c.category),))]+([(NEXT,(0,))] if m.first else [])
    assert m.outer==expected
    if not m.first:assert m.r[17]==read(m.memory,COUNT) and m.r[16]==0
    return m
def main():
    dest=O/'callers-v19.json';assert not dest.exists();metadata=json.loads((O/'providers-v16.json').read_bytes());programs=streams();seen=set();n=0
    rows=[Case(count=count,category=cat,mutation=mode,connected=connected,rm=rm,phase=phase,seed=3) for count,cat,mode,connected,rm,phase in itertools.product((-1,0,3),(0,0x80000000,0xffffffff),(0,4),(0,3),range(4),(0,8))]
    for row in metadata['callers']:
        for c in rows:
            ms=[run(w,c,row) for w in programs];assert observation(ms[0])==observation(ms[1]) and ms[0].outer==ms[1].outer and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace;assert state(ms[0])==state(ms[2]) and ms[0].outer==ms[2].outer;seen|=set(ms[0].visits);n+=1
    controls=0
    for row in metadata['callers']:
        try:run(programs[0],Case(category=0x87654321,count=0),row,bad=True)
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective caller category control')
    windows=[dict(function=r['function'],complete_parent_words=r['slot_words'],executed_words=5 if r['function']=='func_15007B3C' else 4) for r in metadata['callers']]
    for r in metadata['callers']:
        call=int(r['call_VA'],16);start=call-4 if r['function']=='func_15007B3C' else call;assert set(range(start,call+16,4))<=seen
    report=dict(passed=True,cases=n,executions=n*3,original_caller_windows=windows,all9_window_words_executed=True,category_delay_load_and_void_result_ignored=True,following_zero_argument_or_count_reload_qualified=True,original_padded_complete_window_final_state_equal=True,full_parent_restoration_or_full_parent_execution_not_claimed=True,effective_wrong_category_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
