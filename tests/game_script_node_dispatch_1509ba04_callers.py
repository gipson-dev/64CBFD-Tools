"""All known original JAL/delay seams with the real target and two helpers.

Full original parent bytes and decoded return-channel lifetimes are qualified;
only the JAL/delay seams, target, unlink and reset bodies execute here.
"""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import hashlib,itertools,json,struct,sys
O=target_packet.OUT
from tools.tests.game_script_node_dispatch_1509ba04_reference import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
def main():
    target_packet.prepare()
    programs=streams();parents=json.loads((O/'original-callers.json').read_bytes());audit=json.loads((O/'caller-preliminary.json').read_bytes())
    assert len(parents)==len(audit['direct_original_text_JAL_routes'])==3
    count=0;sites=[]
    for parent,route,force in zip(parents,audit['direct_original_text_JAL_routes'],(1,0,0)):
        blob=(O/parent['file']).read_bytes();assert hashlib.sha256(blob).hexdigest()==parent['sha256']==route['original_body_sha256']
        assert parent['words']==route['parent_words'] and parent['function']==route['function']
        for channel in('V0','F0'):
            life=route['return_channels'][channel]
            assert not any(life[k]for k in('first_reads','first_definitions','forwarded_at_parent_returns','unresolved_targets')) and len(life['overwritten_at_calls'])==1
        site=int(route['VA'],0);offset=site-parent['entry'];window=struct.unpack_from('>2I',blob,offset)
        assert window[0]>>26==3 and ((site+4)&0xf0000000)|((window[0]&0x3ffffff)<<2)==ENTRY
        sites.append(site)
        for phase,dirty,pattern,effect in itertools.product((0,8),(0,255),range(8),(0,3,8,32)):
            c=Case(count=4,force=force,dirty=dirty,pattern=pattern,active=pattern%4,effects=effect,phase=phase,connected=True)
            initial=fixture(c);ms=[]
            for words in programs:
                code=dict(zip(range(ENTRY,ENTRY+412,4),words));code[site+8]=0
                m=Oracle(window,c,memory=initial,entry=site,arguments=(force,),connected=code)
                m.code=WindowCode(m.code,m);m.code.ends=(site+8,)
                try:m.run();raise AssertionError('Missing original caller continuation')
                except WindowBoundary:pass
                ms.append(m)
            want=reference(initial,c)
            for m in ms:
                assert m.calls==[(ENTRY,(force,))]+want['calls'],(route,'call contract')
                assert m.call_observations[1:]==want['observations'] and public(m.memory,c)==want['public']
            assert state(ms[0])==state(ms[1])==state(ms[2]);count+=1
    q=dict(cases=count,executions=count*3,streams=3,known_original_JAL_sites=sites,all_three_known_direct_JAL_routes_exercised=True,
        original_JAL_and_delay_words_per_seam=2,full_original_parent_bodies_hash_qualified=True,
        both_return_channels_killed_at_next_calls=True,current_void_s32_contract=True,
        original_reset_unlink_connected=True,complete_public_reference_and_literal_machine_state=True,
        entire_parents_or_computed_route_absence_claimed=False,matching_credit=0)
    (O/'callers.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
