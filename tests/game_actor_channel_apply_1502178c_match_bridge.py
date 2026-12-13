"""Connect the complete original 34-word collision ABI wrapper to an opaque query."""
from tools.tests.game_actor_channel_apply_1502178c_match_model import *
INNER=0x1510E950
def helper_words():
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x13BC54:0x13BCDC]
    old=(B/'conker/build/conker.us.elf').read_bytes();offset=elf_slot_offset(old,PROBE,136);assert old[offset:offset+136]==data
    obj=B/'conker/build/src/game/generated_13BB20.c.o';assert bytes(struct.pack('>34I',*bound_blob(*payload(obj,'func_1510E7A4'),SYMBOLS)))==data
    return struct.unpack('>34I',data)
class Bridge(Oracle):
    def __init__(self,words,initial,c):
        helper=helper_words();super().__init__(words,initial,c,connected=dict(zip(range(PROBE,PROBE+136,4),helper)));self.inner_calls=[]
    def record_call(self,t):
        if t!=INNER:return super().record_call(t)
        a=tuple(map(U,self.arguments(16)));assert a[2]==a[15]==0
        original=self.calls[-1];assert original[0]==PROBE
        forwarded=(a[0],a[1],*a[3:15]);assert forwarded==original[1],('14-to-16 collision ABI forwarding',a,original)
        self.inner_calls.append(a);self.events.append(('INNER-CALL',t,a));assert self.fcsr==self.initial_fcsr
    def hook(self,t):
        assert t in(LOOKUP,INNER,SCALE,COMMAND),('Complete wrapper must execute',hex(t))
        super().hook(PROBE if t==INNER else t)
def runone(c,words):
    initial=fixture(c);expected,calls,obs=reference(initial,c);m=Bridge(words,initial,c);m.run()
    assert public(m.memory)==public(expected)and m.calls==calls and m.observations==obs,(c,'connected wrapper public/ABI')
    assert len(m.inner_calls)==sum(t==PROBE for t,_ in calls)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]and m.fcsr==c.fcsr
    return m
def main():
    dest=O/'bridge-v38.json';assert not dest.exists();truth,raw=roots();fit=tuple(bound_blob(*payload(O/'selected-v33-generated.o',FN),SYMBOLS));assert truth==fit
    rows=[Case(count=0),Case(enabled=0),Case(lookup=0),*[Case(seed=1,count=2,pattern=p,mutation=u,group=g)for p,u,g in itertools.product((0,1,3,6),(0,1,3,5,6),(0,1))if(p+u+g)%5==0]]
    count=0
    for c in rows:
        a,b,f=[runone(c,w)for w in(truth,raw,fit)];assert(a.memory,a.r,a.f,a.trace,a.events,a.inner_calls)==(f.memory,f.r,f.f,f.trace,f.events,f.inner_calls);count+=len(a.inner_calls)
    row=dict(passed=True,cases=len(rows),runs=3*len(rows),logical_collision_calls=count,complete_original_wrapper_words=34,canonical_wrapper_equals_ROM=True,all14_arguments_forwarded_into16_real_O32_homes=True,inserted_third_and_final_word_are_zero=True,narrowed_halfword_argument_is_root_zero=True,source_unchanged=True,large_1510E950_query_is_explicitly_opaque=True,hardware_full_providers_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
