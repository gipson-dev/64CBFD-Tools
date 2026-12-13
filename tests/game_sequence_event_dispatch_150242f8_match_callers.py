"""All seven real JAL/argument-delay windows; next child discards the void result."""
from tools.tests.game_sequence_event_dispatch_150242f8_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
class ReachedCode(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(2)));assert a==(U(self.case.pass_),self.case.group);self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
def execute(words,c,site,rom):
    va=site-0x2D4B0+0x15000000;start=va-4;end=va+8;initial=fixture(c);want,calls,obs,writes=reference(initial,c);m=Caller(words,c,initial);m.entry=start
    window=struct.unpack_from('>3I',rom,site-4);assert window[1]==0x0D4090BE and window[0]in(0x24040001,0x00002025,0x02402025),window
    assert window[2]&0xFC1FFFFF==0x00002825,window
    source_register=window[2]>>21&31
    if source_register:m.r[source_register]=c.group
    else:assert c.group==0
    if window[0]==0x02402025:
        assert struct.unpack_from('>I',rom,0x4B7D8)[0]==0x24120001
        m.r[18]=1
    before=m.r[:];before_f=m.f[:]
    m.code.update(zip(range(start,end,4),window));m.code[end]=0;m.code=ReachedCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing real caller return boundary')
    assert m.code.reached==end and m.calls==[(ENTRY,(U(c.pass_),c.group)),*calls]
    assert public(m.memory)==public(want)and m.dispatch_observations==obs and m.root_writes==writes
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    assert m.r[31]==end
    home=STACK+c.phase;assert all(m.memory[p]==initial[p]for p in range(home+16,home+512))
    # The next actual instruction is another JAL. Its argument-setting delay
    # does not read V0; no caller observes the incidental root result bits.
    following=struct.unpack_from('>2I',rom,site+8);assert following[0]>>26==3
    delay=following[1];assert delay>>21&31!=2 and delay>>16&31!=2
    return m
def main():
    dest=O/'callers-v26.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();prep=json.loads((O/'preparation-v3.json').read_bytes());parents=prep['complete_parent_images']
    for name,pin in parents.items():
        p=O/('original-parent-'+name+'.bin');at=int(pin['ROM'],0);assert len(p.read_bytes())==4*pin['words']and p.read_bytes()==rom[at:at+4*pin['words']]and sha(p)==pin['SHA256']
    truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v22-generated.o',FN),SYMBOLS));assert fitted==truth;checked=0;sites=[]
    for text in prep['actual_aligned_direct_JAL_ROM']:
        site=int(text,0);before=struct.unpack_from('>I',rom,site-4)[0];pass_=1 if before in(0x24040001,0x02402025)else 0;delay=struct.unpack_from('>I',rom,site+4)[0];groups=(0,1)if delay>>21&31 else(0,)
        sites.append(dict(ROM=text,pass_=pass_,groups=list(groups),window_words=3,actual_group_source_register=delay>>21&31,actual_mode_source_register=18 if before==0x02402025 else 0,mode_constant_definition_ROM='0x4B7D8'if before==0x02402025 else None))
        rows=[Case(enabled=0),Case(channels=0),Case(null=1),Case(current=3,previous=3),Case(capacity=1),Case(capacity=20,pattern=3),Case(current=33300,previous=32600,start=32700,pattern=1),Case(capacity=1,mutation=1),Case(capacity=1,mutation=3),Case(capacity=1,mutation=4),Case(capacity=1,mutation=5),Case(capacity=1,mutation=6)]
        for j,c in enumerate(rows):
            for group,phase in itertools.product(groups,(0,8)):
                c=replace(c,pass_=pass_,group=group,phase=phase,seed=j);execute(truth,c,site,rom);execute(raw,c,site,rom);execute(fitted,c,site,rom);checked+=1
    row=dict(passed=True,authentic_sites=sites,actual_direct_call_sites=7,complete_parents_ROM_verified=len(parents),cases=checked,runs=3*checked,actual_argument_setup_JAL_delay_and_return_PC_checked=True,all_public_bytes_helper_arguments_snapshots_parent_frame_saved_ABI_equal=True,all_actual_next_JALs_and_delays_ignore_V0=True,void_two_word_API_supported=True,complete_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
