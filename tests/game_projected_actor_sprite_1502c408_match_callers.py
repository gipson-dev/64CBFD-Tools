"""Authentic state gate, argument setup, JAL/delays and returned-cursor forwarding."""
from tools.tests.game_projected_actor_sprite_1502c408_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1502BC68;AFTER=0x1502BCB8;RETURN=0x1502BC88
class Reached(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(self.arguments(2));self.calls.append((t,a));self.events.append(('CALL',t,a));self.root_entry_wire=wire(self.memory)
        else:super().record_call(t)
def chosen():
    rows=cases();out=[c for c in rows[::11]+rows[256:]if 0<=c.slot<25]
    out +=[Case(seed=1600+slot,slot=slot,width=slot*37&255,active=3,definition=slot*17&255,frame=-1,projection=3,mutation=slot%11)for slot in range(25)]
    return list(dict.fromkeys(out))
def execute(words,c,window):
    initial=fixture(c);initial[actor(c)+5]=2;want,calls,obs,packets,writes,result=reference(initial,c);m=Caller(words,c,initial);m.entry=START
    m.r[16]=actor(c);m.r[17]=U(c.slot);m.r[18]=OUTPUT;m.r[20]=2;m.r[21]=(0,3,0xFFFF8000,0x7FFF)[c.seed%4];before=m.r[:];before_f=m.f[:]
    m.code.update(zip(range(START,START+40,4),window));m.code[AFTER]=0;m.code=Reached(m.code,m);m.code.ends=(AFTER,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Authentic caller did not reach the return-forward boundary')
    assert m.code.reached==AFTER and m.r[31]==RETURN and m.r[18]==m.r[2]==result,(c,'actual return PC and S2 forwarding')
    assert m.root_entry_wire==wire(initial)and m.calls==[(ENTRY,(OUTPUT,U(c.slot))),*calls]
    assert m.observations==obs and m.packet_observations==packets and m.root_writes==writes and public(m.memory)==public(want)
    assert all(m.r[i]==before[i]for i in(16,17,19,20,21,22,23,28,29,30))and m.f[20:]==before_f[20:]
    base=STACK+c.phase;assert all(m.memory[p]==initial[p]for p in range(base+16,base+512))
    return m
def main():
    dest=O/'callers-v19.json';assert not dest.exists();prep=json.loads((O/'preparation-v3.json').read_bytes());pin=prep['complete_parent_images']['func_1502BAD0'];parent=O/'original-parent-func_1502BAD0.bin';rom=(R/'conker/conker.us.bin').read_bytes()
    assert sha(parent)==pin['SHA256']and parent.read_bytes()==rom[0x58F80:0x58F80+4*173]
    full=struct.unpack('>173I',parent.read_bytes());assert 0x24140002 in full,'Pin original S4=2 definition'
    window=struct.unpack_from('>10I',rom,0x59118);assert window==(0x920D0005,0x02402025,0x02202825,0x168D0006,0x02A03025,0x02402025,0x0D40B102,0x02202825,0x1000000B,0x00409025)
    truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert fitted==truth;count=0
    for c in chosen():
        for phase in(0,8):
            c=replace(c,phase=phase);execute(truth,c,window);execute(raw,c,window);execute(fitted,c,window);count+=1
    row=dict(passed=True,actual_JAL_ROM='0x59130',authentic_state_argument_JAL_delay_return_forward_words=10,complete_parent_words=173,complete_parent_frame=72,complete_parent_ROM_SHA256=pin['SHA256'],cases=count,runs=3*count,actual_JAL_return_PC='0x1502BC88',actual_forward_boundary='0x1502BCB8',root_return_V0_forwarded_to_parent_S2=True,all25_ordinary_caller_slots_and_four_unused_A2_values=True,original_raw_fitted_all_public_bytes_child_arguments_snapshots20_packet_bytes_root_writes_parent_frame_and_saved_ABI_equal=True,proper_minimum_API='Gfx *(Gfx *,s32)',whole_parent_execution_or_unused_original_formals_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
