"""All four authentic JAL-delay windows with the real root connected."""
from tools.tests.game_sequence_apply_15020ec4_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ROM=(R/'conker/conker.us.bin').read_bytes()
WINDOWS=(('func_1501D348',0x1501DA6C,5,0x1501DA80),('func_1501DE18',0x1501DE80,8,0x1501DEA0),('func_1501E2F8',0x1501E3C0,4,0x1501E348),('func_15019130',0x150191E8,2,0x150191F0))
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(self.arguments(1));self.root_calls.append(a);self.calls.append((t,a))
        else:super().record_call(t)
    def hook(self,t):
        # Provider ordinals exclude the connected root call itself.
        self.calls.pop(0)
        try:super().hook(t)
        finally:self.calls.insert(0,(ENTRY,(self.case.group,)))
def execute(words,c,window):
    parent,start,n,end=window;g=c.group if parent=='func_1501D348'else 0;c=replace(c,group=g)
    initial=fixture(c);expected,calls,obs=reference(initial,c)
    if parent=='func_1501D348':expected[0x800DBFF4]=4
    m=Caller(words,initial,c);m.entry=start;m.root_calls=[]
    body=struct.unpack_from('>%dI'%n,ROM,start-0x15000000+0x2D4B0);assert body[0]==0x0D4083B1 and body[1]in(0x02A02025,0x00002025)
    m.code.update(zip(range(start,start+4*n,4),body));m.code[end]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,)
    m.r[21]=g;m.r[20]=0x12345678;m.r[17]=0x100;m.before_window=m.r[:];m.before_window_f=m.f[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No authentic caller continuation')
    assert public(m.memory)==public(expected),(parent,c,'public');assert m.calls==[(ENTRY,(g,)),*calls]and m.root_calls==[(g,)],(parent,c,'calls',m.calls,calls)
    assert m.observations==obs,(parent,c,'command packet snapshots')
    changed={}
    if parent=='func_1501DE18':changed={16:0x800CC2D0,19:0x800C3E78,17:0,18:25}
    if parent=='func_1501E2F8':changed={16:0x12345778}
    for i in(*range(16,24),28,29,30):assert m.r[i]==changed.get(i,m.before_window[i]),(parent,c,'saved window ABI',i)
    assert m.f[20:]==m.before_window_f[20:]
    return m
def main():
    dest=O/'callers-v22.json';assert not dest.exists();truth,raw=roots();fitted=tuple(bound_blob(*payload(O/'selected-v21-generated.o',FN),SYMBOLS));assert truth==fitted
    prep=json.loads((O/'preparation-v2.json').read_bytes());parents=[]
    for parent,start,n,end in WINDOWS:
        data=(O/('original-parent-'+parent+'.bin')).read_bytes();pin=prep['parent_images'][parent];offset=int(pin['ROM'],0);assert len(data)==4*pin['words']and data==ROM[offset:offset+len(data)]and hashlib.sha256(data).hexdigest()==pin['SHA256']
        parents.append(dict(parent=parent,start=hex(start),end=hex(end),window_words=n,full_parent_words=pin['words'],full_parent_frame=pin['frame']))
    selected=[Case(count=0),Case(gate=0),Case(count=8,kind=-1,cached=255),*[Case(seed=1,count=2,kind=k,submode=s,pattern=p,group=g,cached=255 if p&1 else 0,null_lookup=p&1)for k,s,p,g in itertools.product((1,2,3,4,5),range(4),(0,1,6),(0,1))if k==1 or(s==0 and g==0)]]
    checked=0
    for window in WINDOWS:
        for c in selected:
            a,b,f=[execute(w,c,window)for w in(truth,raw,fitted)];assert public(a.memory)==public(b.memory)==public(f.memory)
            assert(a.memory,a.r,a.f,a.trace,a.calls,a.hi,a.lo)==(f.memory,f.r,f.f,f.trace,f.calls,f.hi,f.lo);checked+=1
    row=dict(passed=True,cases=checked,runs=3*checked,authentic_windows=parents,all_four_complete_parent_ROM_images_verified=True,one_full_word_GPR_argument_and_actual_JAL_delay_assignments_equal=True,return_value_unused=True,real_root_connected_opaque_providers_explicit=True,all_public_bytes_command_snapshots_and_saved_window_ABI_equal=True,original_fitted_complete_states_equal=True,full_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
