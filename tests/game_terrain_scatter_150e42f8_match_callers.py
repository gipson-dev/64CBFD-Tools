"""Execute all fifteen original parent words around each complete root stream."""
from tools.tests.game_terrain_scatter_150e42f8_match_guest import *
from dataclasses import replace
PARENT,CAPTURE=0x150e4514,0x150e41c0
def capture(m,c):
    put(m,CENTER,(-32768,-1,0,32767)[c.seed%4],2)
    put(m,CENTER+4,(32767,0,-1,-32768)[c.seed%4],2)
def expected_parent(c,argument):
    m=fixture(c);put(m,STACK+c.phase+24,argument);capture(m,c)
    return reference(m,c)
class ParentMachine(Machine):
    def __init__(self,words,c,argument,parent):
        super().__init__(words,c);self.entry=PARENT;self.r[29]+=24;self.r[4]=U(argument);self.before=self.r[:]
        self.initial=dict(self.memory);self.parents=[]
        code=dict(self.code);code.update(zip(range(PARENT,PARENT+60,4),parent));self.code=TrackedCode(code,self)
    def record_call(self,t):
        if t==CAPTURE:self.parents.append((t,()));return
        if t==ENTRY:self.parents.append((t,tuple(self.arguments(1))));return
        return super().record_call(t)
    def hook(self,t):
        if t==CAPTURE:
            capture(self.memory,self.c)
            for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
            for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
            self.f[:20]=[0xa5000000+i for i in range(20)];return
        return super().hook(t)
    def verify(self,expected,prefix):
        m,calls,obs,halt=expected
        assert prefix==halt and public(self.memory)==public(m)
        assert self.calls==calls and self.observations==obs
        assert self.parents==[(CAPTURE,()),(ENTRY,(U(self.c.attempts),))]
        if not prefix:
            assert self.f[20:]==self.before_f[20:]
            home=STACK+self.c.phase+24
            assert bytes(self.memory[home+j] for j in range(4,128))==bytes(self.initial[home+j] for j in range(4,128))
def main():
    dest=O/'callers-v33.json';assert not dest.exists();parent=struct.unpack('>15I',(O/'func_150E4514-original-v5.bin').read_bytes());programs=streams();coverage=[set(),set(),set()];cases=0;roots=0
    arguments=(-2147483648,-1000,-61,-60,-59,-31,-30,-29,-1,0,1,29,30,31,59,60,61,149,150,151,300,2147483647)
    for seed,argument in enumerate(arguments):
        q=truncdiv(argument,30);c=Case(seed,q,seed%8,0,(seed&1)*8,(-11,0,12,47)[seed%4],4,0xc61c4000,14 if q>100 else 0)
        expected=expected_parent(c,argument);models=[]
        for j,words in enumerate(programs):
            m=ParentMachine(words,c,argument,parent);prefix=False
            try:m.run()
            except PrefixBoundary:prefix=True
            m.verify(expected,prefix);coverage[j]|=m.visits;models.append(m)
        assert state(models[0])==state(models[2]);cases+=1;roots+=1
    assert all(all(PARENT+4*i in s for i in range(15)) for s in coverage)
    controls=0
    for at,new in((6,0x2401001d),(5,parent[5]^4)):
        bad=list(parent);bad[at]=new;c=Case(3,0,0,0,0);expected=expected_parent(c,29)
        try:m=ParentMachine(programs[0],c,29,bad);m.run();m.verify(expected,False)
        except (AssertionError,KeyError):controls+=1
        else:raise AssertionError(('Ineffective parent control',at))
    before=B/('conker/build/'+SOURCE+'.o');data,refs=payload(before,'func_150E41C0')
    actual=bytes().join(struct.pack('>I',w) for w in bound_blob(data,refs,SYMBOLS))
    original=(C/'conker.us.bin').read_bytes()[0x111670:0x1117a8]
    assert actual==original and len(actual)==312
    result=dict(passed=True,full_original_parent_words=15,cases=cases,executions=cases*3,root_entries=roots,
        signed_parent_division_30_and_all_boundary_arguments=True,unchanged_capture_helper_all_78_words_still_literal=True,
        capture_helper_contract_is_explicit_not_fresh_transitive_trig_test=True,complete_parent_saved_GP_FP_live_frame=True,
        full_original_normalized_state_equal=True,effective_parent_controls=controls,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
