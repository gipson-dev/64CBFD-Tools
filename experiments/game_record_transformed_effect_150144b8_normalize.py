"""Compact one closed private point/matrix workspace after the saved registers."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
import csv,io,json,shutil,struct
from tools.experiments import game_record_transformed_effect_150144b8_compile as m
O=m.O;B=m.B;FN=m.FN
def normalize(data,refs):
    words=list(struct.unpack('>165I',data));old=words[:]
    assert words[0]==0x27bdff40 and words[162]==0x27bd00c0
    assert(words[1],words[3])==(0xafb00030,0xafbf0034)
    saved_end=max((w&65535)+4 for w in(words[1],words[3]));assert saved_end==56
    frame=192;packet=words[156]&65535;assert words[156]>>16==0x27a5 and packet+56==frame
    point=words[20]&65535;matrix=words[6]&65535
    assert point==60 and matrix==point+12 and matrix+64==packet
    positions={6:(4,matrix),20:(25,point),21:(8,point+4),22:(9,point+8),28:(4,matrix),31:(4,point)}
    found={i for i,w in enumerate(words)if w>>26==9 and w>>21&31==29 and point<=w&65535<packet}
    assert found==set(positions)
    assert not any(w>>21&31==29 and w>>26 in(32,33,35,36,37,40,41,43,49,57)and point<=w&65535<packet for w in words)
    # The compact region starts immediately after S0/RA, has the same76 bytes,
    # and remains disjoint from all argument homes, saves and payload fields.
    delta=saved_end-point;assert delta==-4 and saved_end+76<=packet
    for i,(reg,off)in positions.items():
        assert i*4 not in refs and words[i]==(9<<26)|(29<<21)|(reg<<16)|off
        words[i]=(words[i]&~65535)|(off+delta)
    assert sum(a!=b for a,b in zip(old,words))==6
    assert refs[17*4]==[('R_MIPS_26','func_150A8050')]and refs[29*4]==[('R_MIPS_26','func_150A7960')]and refs[33*4]==[('R_MIPS_26','func_15145974')]
    return struct.pack('>165I',*words),dict(refs)
