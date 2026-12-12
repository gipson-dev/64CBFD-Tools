from tools.tests.game_textured_quad_factory_150e1ab0_match_model import *
PARENTS=('func_150E2DB4','func_150E2EA4');PARENT_ENTRIES=(0x150e2db4,0x150e2ea4)
def parent_args(kind,c):
    p=c.pattern%8;args=[c.owner,0xabcde000|((p*37+c.seed)&255),0x12340000|(0x8000,0xffff,1,0x7fff)[p%4],(0,0x7fffffff,0x80000000,0xffffffff)[p%4],*FLOATS[p],0xabcd0000|(0x8000,1,0xffff,0x7fff)[p%4],0x56780000|(0xffff,0x8000,0x7fff,1)[p%4],0x87650000|(0,1,0x7fff,0x8000,0xffff)[p%5]]
    if kind==0:args.append(0xabcdef00|((p*29+255)&255))
    else:args +=[bits((p+1)*.125),bits(200.+p),0xabcdef00|((p*29+255)&255),0x80000000 if p&1 else 1]
    assert len(args)==(14,17)[kind];return tuple(map(U,args))
def parent_cases():
    for pattern,owner,mi in itertools.product(range(8),(0,AUX,OUTA,OUTB),range(4)):
        yield Case(pattern,1,(pattern+mi)%3,MUTATIONS[mi],(pattern&1)*8,pattern%4,owner,39)
def wrapper_object(label='candidate-v16'):
    cc=json.loads((O/(label+'-commands.json')).read_bytes())['executed_raw_stages'][1];return C/cc[cc.index('-o')+1]
def parent_words(kind,raw=False):
    if not raw:return struct.unpack('>'+str((60,59)[kind])+'I',(O/('original-'+PARENTS[kind]+'-v4.bin')).read_bytes())
    return tuple(bound_blob(*payload(wrapper_object(),PARENTS[kind]),SYMBOLS))
class Caller(Machine):
    def __init__(self,root_words,c,kind,raw_parent=False):
        code=dict(zip(range(ENTRY,ENTRY+4*len(root_words),4),root_words))
        super().__init__(parent_words(kind,raw_parent),c,entry=PARENT_ENTRIES[kind],arguments=parent_args(kind,c),connected=code)
def main():
    dest=O/'callers-v20.json';assert not dest.exists()and json.loads((O/'guest-v18.json').read_bytes())['passed']
    assert same_functions(wrapper_object('baseline-v2'),wrapper_object())==2
    rows=[];cuts=0
    for kind in(0,1):
        assert parent_words(kind)==parent_words(kind,True);seen=set();count=0
        for c in parent_cases():
            a,b,n=Caller(original_words(),c,kind),Caller(raw_words(),c,kind,True),Caller(normal_words(),c,kind)
            for m in(a,b,n):m.run();assert preserved(m)
            assert len(a.root_entries)==1 and a.root_entries[0][1]==wire(fixture(c))
            assert public_state(a)==public_state(b),('Raw connected',kind,c)
            assert full_state(a)==full_state(n),('Literal connected',kind,c)
            seen.update((pc-PARENT_ENTRIES[kind])//4 for pc in a.visits if PARENT_ENTRIES[kind]<=pc<PARENT_ENTRIES[kind]+4*(60,59)[kind]);count+=1
        assert seen==set(range((60,59)[kind])),(kind,seen)
        c=Case(4,1,2,4,8,1,AUX,39);good=Caller(original_words(),c,kind);good.run()
        for cut in range(good.all_accesses):
            pair=[Caller(w,c,kind)for w in(original_words(),normal_words())]
            for m in pair:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Caller cut not fired',kind,cut))
            assert full_state(pair[0])==full_state(pair[1]);cuts+=1
        rows.append(dict(parent=PARENTS[kind],words=(60,59)[kind],cases=count,executions=count*3,reached_words=len(seen),full_original_C_parent_and_root_connected=True,all28_root_argument_lanes_captured=True))
    # Effective ABI controls include the unused first lane and a forwarded owner.
    controls=[];c=Case(0,1,1,0,0,0,AUX,39)
    for lane in(0,16):
        class Bad(Caller):
            def record_call(self,t):
                if t==ENTRY:
                    if lane<4:self.r[4+lane]=1 if lane==0 else 0
                    else:put(self.memory,self.r[29]+4*lane,0)
                super().record_call(t)
        a,b=Caller(original_words(),c,0),Bad(original_words(),c,0);a.run();b.run();assert a.root_entries!=b.root_entries;controls.append(lane)
    row=dict(passed=True,parents=rows,fired_complete_connected_access_cuts=cuts,effective_unused_first_lane_and_owner_ABI_controls=len(controls),whole_original_parent_functions_and_original_or_raw_or_normalized_root_connected=True,actual_frozen28_argument_void_prototype_retained=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
