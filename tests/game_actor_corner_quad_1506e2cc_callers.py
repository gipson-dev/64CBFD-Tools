"""Original complete parent and table bridges; explicit ignored-home scope."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_actor_corner_quad_1506e2cc_reference import *
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
PARENT=0x1506de84;BYTE=0x1507b884;WORD=0x15071d38;TABLE=0x80086150;SELECT=0x800d1580;COMMAND=0x800d1890
def original(fn):return list(struct.unpack('>%dI'%((O/(fn+'-original.bin')).stat().st_size//4),(O/(fn+'-original.bin')).read_bytes()))
def caller_streams():
    old=original('func_1507B884');blob,refs=payload(O/'game_A28B0-after-word-home-make/src/game_A28B0.c.o.compact','func_1507B884')
    symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};raw=bound_blob(blob,refs,symbols)
    assert len(raw)==29 and raw[2]==0xafa40020 and raw[:2]+raw[3:]==old
    # The sole removed instruction writes entry SP+0. No own instruction reads
    # that home, exposes SP as a formal pointer, or passes any other pointer.
    for i,w in enumerate(raw):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        if op in(35,36,37)and rs==29:assert ((w&65535)^32768)-32768<32
        if op==9 and rs==29:assert rt==29 and i in(0,26)
        if op==0 and fn in(33,35,37):assert rs!=29 and rt!=29
        if op==43:assert rt!=29
    return old,raw,raw[:2]+raw[3:]
def main():
    target_packet.prepare()
    programs=streams();caller=caller_streams();parent=original('func_1506DE84');word=original('func_15071D38');jt=(O/'parent-jump-table.bin').read_bytes();count=0;coverage=set()
    for route in('parent','byte','word'):
        entry,root=(PARENT,parent)if route=='parent'else(BYTE,caller[0])if route=='byte'else(WORD,word)
        for connected,gate,rm,effect in itertools.product((False,True),(0,1),range(4),(0,3,15)):
            c=Case(connected=connected,gate=gate,fcsr=rm,effects=effect,pattern=2);initial=fixture(c)
            put(initial,TABLE+249*4,PARENT);put(initial,SELECT,249 if route=='word'else 11);initial[COMMAND]=249
            initial.update({0x80099d54+i:v for i,v in enumerate(jt)})
            ms=[]
            for index,leaf in enumerate(programs):
                code=dict(zip(range(ENTRY,ENTRY+len(leaf)*4,4),leaf));code.update(zip(range(PARENT,PARENT+len(parent)*4,4),parent))
                roots=caller[index]if route=='byte'else root
                m=Oracle(roots,c,memory=initial,entry=entry,connected=code,arguments=(0xa5f10273,)).run();ms.append(m)
                if route=='word':want=dict(public=public(initial,c),calls=[],observations=[],fcsr=rm)
                else:
                    home=STACK-40-(32 if route=='byte'else 0);want=reference(initial,c,home)
                    if route=='byte':
                        put(want['public'],SLOT,read(initial,SLOT));want['public'][PAGE]=initial[PAGE]
                assert public(m.memory,c)==want['public'],(route,c,'public')
                assert m.call_observations==want['observations']and m.fcsr==want['fcsr'],(route,c,'observations/status')
                actualcalls=[x for x in m.calls if x[0]in(MATRIX,PARTICLES)];assert actualcalls==want['calls'],(route,c,'helper calls')
            assert state(ms[0])==state(ms[1])==state(ms[2]),(route,c,'complete return state')
            assert ms[0].memory==ms[2].memory and ms[0].trace==ms[2].trace
            # Raw bridge adds one unread formal home. Everything else in its
            # final memory must agree; callback values and context always agree.
            keys=set(ms[0].memory)|set(ms[1].memory);different={p for p in keys if ms[0].memory.get(p)!=ms[1].memory.get(p)}
            # The original parent stores its physical callback return address.
            # Raw bridge's extra home shifts that JALR by one word. This is a
            # second unpassed private cell, restored logically on return.
            allowed=set(range(STACK,STACK+4))|set(range(STACK-36,STACK-32))
            assert different<=allowed if route=='byte'else not different
            coverage|=set(ms[0].visits);count+=1
    assert 0x1506e098 in coverage and 0x1507b8c4 in coverage and 0x15071d60 in coverage
    q=dict(cases=count,executions=count*3,complete_original_parent_and_both_table_dispatchers_executed=True,
      parent_subtype=11,known_table_slot=249,word_dispatcher249_parent_gate_exits_without_leaf=True,
      byte_bridge_original_raw_and_normalized_complete_return_state_equal=True,
      bridge_raw29_to28_only_unread_unexposed_entry_home_omitted=True,raw_bridge_literal_home_or_callee_private_RA_memory_parity_claimed=False,
      original_leaf_route_fresh_actor_cached_height_quad_and_context_restoration_checked=True,
      physical_V0_F0_forwarded_without_explicit_consumption=True,current_void_s32_table_contract=True,
      historical_spelling_or_absence_of_other_computed_routes_claimed=False,matching_credit=0)
    (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
