"""Both actual seven-word call contracts in one original 23-word caller window.

Connects each dispatcher stream and the original 250-word texture helper;
finite sin/cos return hooks are shared. Does not claim full-parent execution.
"""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import itertools,json,shutil,struct,sys
O=target_packet.OUT
from tools.tests.game_actor_texture_rotation_15062e24_reference import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x15061d80;END=0x15061ddc;PARENT=0x15061b4c
TABLE=0x65000;ANGLES=0x66000;RECORD=0x67000

def main():
    target_packet.prepare()
    if fp32._library is None:
        fp32.O=O/'caller-fp';fp32.O.mkdir(exist_ok=True)
        shutil.copyfile(O/'f32_sse.c',fp32.O/'f32_sse.c')
    programs=streams();parent=struct.unpack('>554I',(O/'func_15061B4C-original.bin').read_bytes())
    window=parent[(WINDOW-PARENT)//4:(END-PARENT)//4];assert len(window)==23
    count=0;coverage=set()
    for rm,phase,alias,anglePair in itertools.product(range(4),(0,8),(0,3),
        ((bits(33.5),bits(-45.75)),(bits(-0.),bits(16777216.)))):
        c=Case(fcsr=rm,phase=phase,alias=alias,connected=True,pattern=5,sectionIndex=1,doubleSpan=1)
        initial=fixture(c);put(initial,TABLE,RECORD);put(initial,RECORD,0);put(initial,RECORD+4,0)
        put(initial,ANGLES,anglePair[0]);put(initial,ANGLES+4,anglePair[1])
        ms=[]
        for words in programs:
            code=dict(zip(range(ENTRY,ENTRY+412,4),words));code[END]=0
            m=Oracle(window,c,memory=initial,entry=WINDOW,arguments=(0,),connected=code)
            m.r[2]=RECORD;m.r[16]=c.category;m.r[17]=TABLE;m.r[20]=ANGLES;m.r[21]=1;m.r[30]=1
            m.code=WindowCode(m.code,m);m.code.ends=(END,)
            try:m.run();raise AssertionError('Missing original continuation boundary')
            except WindowBoundary:pass
            ms.append(m)
        # First angle comes from +4, followed by +0 in the second call.
        wanted_calls=[];expected=initial;fcsr=rm
        for j,angle in enumerate((anglePair[1],anglePair[0])):
            converted,flags=fp32.operation(angle,0,13,fcsr&3)
            fcsr=fp32.update_fcsr(fcsr,flags)
            sub=replace(c,vertexCount=55 if j==0 else 39,coordinateOffset=0 if j==0 else 55,
                angle=converted,doubleSpan=1 if j==0 else 0,fcsr=fcsr)
            wanted_calls.append((ENTRY,args(sub)))
            q=reference(expected,sub);expected=q['memory'];fcsr=q['fcsr'];wanted_calls.extend(q['calls'])
        for m in ms:
            assert m.calls==wanted_calls,(c,anglePair,'caller arguments')
            assert public(m.memory,c)==public(expected,c),(c,anglePair,'connected public result')
            assert m.fcsr==fcsr,(c,anglePair,'connected modeled FCSR')
        compare(ms,c)
        coverage|={p for p in ms[0].visits if WINDOW<=p<END};count+=1
    assert coverage==set(range(WINDOW,END,4))
    q=dict(cases=count,streams=3,executions=count*3,actual_original_caller_words=23,
        original_JAL_sites=[0x15061da4,0x15061dd4],both_direct_target_JAL_routes_exercised=True,
        first_vertex_count=55,second_vertex_count=39,second_coordinate_offset=55,
        original250_word_helper_connected=True,all_four_rounding_modes=True,
        complete_public_bytes_and_call_contracts_against_independent_reference=True,
        normalized_literal_state_and_raw_frame_relation_checked=True,
        entire554_word_parent_or_sin_cos_implementation_executed=False,matching_credit=0)
    (O/'callers.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
