"""Two independent setup instructions; complete physical stack layout is retail."""
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import struct
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
O=target_packet.OUT
ENTRY=0x150121c0; FN='func_150121C0'; OWNER='game_3F670'
SYMBOLS=dict(D_80096550=0x80096550,D_80089470=0x80089470,func_1510F800=0x1510f800,func_1510FD20=0x1510fd20,func_15132A4C=0x15132a4c,memcpy=0x10022ec0)
def streams():
    target_packet.prepare()
    raw=bound_blob(*payload(O/'selected-owner-provider-abi.o',FN),SYMBOLS)
    truth=list(struct.unpack('>105I',(O/'original-function.bin').read_bytes()))
    assert len(raw)==105 and [i for i,(a,b)in enumerate(zip(raw,truth))if a!=b]==[86,87]
    assert raw[85:88]==[0x3c128009,0x00008025,0x26529470]
    projected=list(raw);projected[86],projected[87]=raw[87],raw[86];assert projected==truth
    # MOVE S0,ZERO and ADDIU S2,S2,lo16 have disjoint reads/writes, no memory,
    # no branch/call and no integer-overflow trap. Full state agrees at the join.
    assert raw[86]>>21&31==0 and raw[86]>>11&31==16 and raw[86]&63==37
    assert raw[87]>>26==9 and raw[87]>>21&31==raw[87]>>16&31==18
    return truth,raw,projected
