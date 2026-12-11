"""Execute the whole real frame-layer dispatcher connected to the callback."""
from tools.tests.game_region_motion_callback_150c79bc_match_guest import *
CALLER=0x151749F8;PRE=(0x15165F70,0x15195FF0,0x1510C8A8);POST=(0x1517DE5C,0x151880C0)
ROW=0x90000;ROWPTR=0x800B0DF0;PAIR=0x800B0E00;DISABLED=0x800BE616;CLOCK=0x800BE9E4;PHASE=0x800CBD4E;TABLE=0x8008CD04
_elf=(B/'conker/build/conker.us.elf').read_bytes()
TABLE_BYTES=_elf[elf_slot_offset(_elf,TABLE,112):][:112]
del _elf
def outer_fixture(c,selector,disabled):
    m=fixture(c);put(m,ROWPTR,ROW);m[ROW+11]=selector;m[DISABLED]=disabled
    put(m,PAIR,0x89abcdef);put(m,PAIR+4,0x12345678);put(m,CLOCK,U(c.seed*0x1234567));put(m,PHASE,c.seed*171&65535,2)
    data=TABLE_BYTES
    for i,v in enumerate(data):m[TABLE+i]=v
    return m
class Caller(Machine):
    def __init__(self,caller,root,c,selector,disabled):
        self.dispatches=0;self.root_call=0
        linked=dict(zip(range(ENTRY,ENTRY+724,4),root))
        super().__init__(caller,c,outer_fixture(c,selector,disabled),entry=CALLER,arguments=(0x87654321,c.view),connected=linked)
    def record_call(self,t):
        if t==ENTRY:
            assert self.arguments(1)==(U(self.case.view),);self.dispatches+=1;self.target_home=self.r[29];return
        if t in PRE+POST:
            a=tuple(map(U,self.arguments(2)))if t==PRE[1]else();self.calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
    def hook(self,t):
        if t in COUNTS:
            value=0
            if t==RNG:value=self.case.draws[self.draw];self.draw+=1
            if t in(COS,SIN):value=self.case.trig[t==SIN]
            effect(self.memory,self.case,t,self.root_call,self.target_home);self.root_call+=1
        else:value=0
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if t in(COS,SIN):self.f[0]=value
def expected(c,selector,disabled):
    initial=outer_fixture(c,selector,disabled)
    if selector:m,calls,obs=reference(c,initial)
    else:m,calls,obs=dict(initial),[],[]
    calls=[(PRE[0],()),(PRE[1],(read(initial,PAIR),read(initial,PAIR+4))),(PRE[2],()),*calls]
    if not disabled:calls.extend((t,())for t in POST)
    put(m,PHASE,(read(m,PHASE,2)+(read(m,CLOCK)<<6))&65535,2)
    return m,calls,obs
def main():
    dest=O/'callers-v34.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1A1EA8:0x1A1F54];assert len(data)==172
    elf=(B/'conker/build/conker.us.elf').read_bytes();assert elf[elf_slot_offset(elf,CALLER,172):][:172]==data
    assert (O/'original-caller.bin').read_bytes()==data;caller=struct.unpack('>43I',data);ws=variants();count=0;seen=set()
    for c in corpus():
      for selector,disabled in((8,0),(0,1)):
        final,calls,obs=expected(c,selector,disabled);ms=[]
        for w in ws:
            m=Caller(caller,w,c,selector,disabled);m.run();assert m.calls==calls,(c,'caller arguments');assert m.observations==obs;assert public(m.memory)==public(final);assert m.dispatches==int(selector!=0);ms.append(m)
        assert state(ms[0])==state(ms[2]);seen.update(ms[0].visits);count+=1
    reached=set(range(CALLER,CALLER+172,4))&seen;assert len(reached)==43
    bad=list(caller);assert bad[21]==0x8fa4001c;bad[21]=0x8fa40018
    c=Case();m=Caller(tuple(bad),ws[2],c,8,0)
    try:m.run()
    except AssertionError:pass
    else:raise AssertionError('Wrong forwarded view accepted')
    # Pin the unchanged moving-piece provider and the established eleven-word
    # O32 interface; the provider body is not silently folded into this model.
    provider=rom[0x1A7490:0x1A769C];assert len(provider)==524
    assert elf[elf_slot_offset(elf,SPAWN,524):][:524]==provider
    row=dict(passed=True,caller='func_151749F8',complete_original_caller_words=43,cases=count,executions=count*3,all43_caller_words_reached=True,real_table_index8_connected=True,full_word_view_forwarded_and_root_return_ignored=True,original_padded_complete_state_equal=True,raw_public_effects_and_all_outer_calls_equal=True,effective_wrong_forwarded_argument_control=True,unchanged_constructor131_words_literal=True,constructor_semantic_qualification_from_Note2437_reused_not_reexecuted=True,deep_other_providers_and_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
