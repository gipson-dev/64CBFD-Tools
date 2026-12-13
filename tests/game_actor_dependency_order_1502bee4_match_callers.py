"""The authentic no-argument JAL/delay and a bounded original V0 liveness audit."""
from tools.tests.game_actor_dependency_order_1502bee4_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
class ReachedCode(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            assert self.arguments(0)==[] or self.arguments(0)==();self.calls.append((t,()));self.events.append(('CALL',t,()));self.root_entry_wire=wire(self.memory)
        else:super().record_call(t)
    def hook(self,t):
        # The caller's ROOT control call is not an opaque provider observation.
        root=self.calls.pop(0);assert root==(ENTRY,())
        try:super().hook(t)
        finally:self.calls.insert(0,root)
def reads(w):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63
    if op==0:
        if fn in(0,2,3):return{rt}
        if fn in(8,9,17,19):return{rs}
        if fn in(12,13,16,18):return set()
        return{rs,rt}
    if op in(2,3,15):return set()
    if op in(4,5,20,21)or 40<=op<=47:return{rs,rt}
    return{rs}
def writes(w):
    op=w>>26;fn=w&63
    if op==0:return set()if fn in(8,12,13,17,19,24,25,26,27)else{w>>11&31}
    if op==3:return{31}
    if op in(1,2,4,5,6,7,20,21,22,23)or 40<=op<=47:return set()
    return{w>>16&31}
def audit_v0(parent,start):
    code=dict(zip(range(0x15019130,0x15019130+4*len(parent),4),parent));pending=[start];seen=set();stops=[]
    while pending:
        pc=pending.pop()
        if pc in seen:continue
        seen.add(pc);assert pc in code,hex(pc);w=code[pc];assert 2 not in reads(w),('Caller observes ROOT V0 before a new definition/call',hex(pc),hex(w))
        if 2 in writes(w):stops.append((hex(pc),'V0 newly defined'));continue
        op=w>>26
        if op==3:
            delay=code[pc+4];assert 2 not in reads(delay);stops.append((hex(pc),'next actual JAL, delay does not read V0; ordinary caller-clobber ABI'));continue
        if op==0 and w&63 in(8,9):raise AssertionError(('Return or indirect call needs further ABI investigation',hex(pc)))
        if op==2:
            assert 2 not in reads(code[pc+4]);pending.append(((pc+4)&0xF0000000)|((w&0x3FFFFFF)<<2));continue
        if op in(1,4,5,6,7,20,21,22,23):
            delay=code[pc+4];assert 2 not in reads(delay)
            if 2 in writes(delay):stops.append((hex(pc+4),'V0 newly defined in delay'));continue
            target=pc+4+4*(((w&65535)^32768)-32768);pending.extend((target,pc+8));continue
        pending.append(pc+4)
    assert stops;return dict(visited_original_instructions=len(seen),stopping_points=stops,no_root_V0_read_before_next_definition_or_ordinary_JAL=True,not_complete_parent_execution=True)
def execute(words,c,window):
    start=0x150192F4;end=start+8;initial=fixture(c);want,calls,obs,writes_=reference(initial,c);m=Caller(words,c,initial);m.entry=start;before=m.r[:];before_f=m.f[:]
    m.code.update(zip(range(start,end,4),window));m.code[end]=0;m.code=ReachedCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing actual parent return boundary')
    assert m.code.reached==end and m.r[31]==end and m.root_entry_wire==wire(initial)
    assert m.calls==[(ENTRY,()),*calls]and m.observations==obs and public(m.memory)==public(want)and m.root_writes==writes_
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    home=STACK+c.phase;assert all(m.memory[p]==initial[p]for p in range(home+16,home+512))
    return m
def main():
    dest=O/'callers-v21.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();prep=json.loads((O/'preparation-v3.json').read_bytes());pin=prep['complete_parent_images']['func_15019130'];parent=(O/'original-parent-func_15019130.bin').read_bytes();assert sha(O/'original-parent-func_15019130.bin')==pin['SHA256']and parent==rom[0x465E0:0x465E0+len(parent)]
    window=struct.unpack_from('>2I',rom,0x467A4);assert window==(0x0D40AFB9,0);audit=audit_v0(struct.unpack('>185I',parent),0x150192FC)
    truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v19-generated.o',FN),SYMBOLS));assert fitted==truth;checked=0
    for c in cases():
        for phase in(0,8):c=replace(c,phase=phase);execute(truth,c,window);execute(raw,c,window);execute(fitted,c,window);checked+=1
    row=dict(passed=True,actual_JAL_ROM='0x467A4',actual_JAL_delay_words=2,actual_next_parent_instructions_do_not_observe_V0=audit,complete_parent_words=185,complete_parent_ROM_SHA256=pin['SHA256'],cases=checked,runs=3*checked,original_raw_fitted_all_public_bytes_child_arguments_snapshots_root_writes_parent_frame_saved_ABI_and_return_PC_equal=True,proper_minimum_API='void(void)',full_parent_or_unused_original_formals_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
