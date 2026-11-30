"""Derive one closed V0-to-V1 scratch role before loading the retail oracle."""
from tools.experiments import game_record_scaled_effect_150142ec_packet as target_packet
import csv,io,json,shutil,struct
from tools.experiments import game_record_scaled_effect_150142ec_compile as m
O=m.O;B=m.B;FN=m.FN
def access(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if op==0:
        if fn in(0,2,3):return{rt},{rd}
        if fn in(8,9):return{rs},({rd}if fn==9 else set())
        if fn in(16,18):return set(),{rd}
        if fn in(24,25,26,27):return{rs,rt},set()
        return{rs,rt},{rd}
    if op==1:return{rs},set()
    if op in(4,5,20,21):return{rs,rt},set()
    if op in(2,3):return set(),({31}if op==3 else set())
    if op==15:return set(),{rt}
    if op in(40,41,43):return{rs,rt},set()
    if op in(49,57):return{rs},set()
    if op==17:return({rt}if rs==4 else set()),({rt}if rs==0 else set())
    return{rs},{rt}
def normalize(data,refs):
    words=list(struct.unpack('>115I',data));old=words[:]
    assert(words[52],words[53],words[55])==(0x8e020020,0x304effff,0x00027c02)
    assert all(i*4 not in refs for i in(52,53,55))
    assert [i for i in range(53,73)if 2 in access(words[i])[0]]==[53,55]
    assert all(2 not in access(words[i])[1]and 3 not in set.union(*access(words[i]))for i in range(53,73))
    assert words[73]>>26==3 and refs[73*4]==[('R_MIPS_26','func_1514462C')]
    words[52]=(words[52]&~(31<<16))|(3<<16)
    words[53]=(words[53]&~(31<<21))|(3<<21)
    words[55]=(words[55]&~(31<<16))|(3<<16)
    assert sum(a!=b for a,b in zip(old,words))==3
    return struct.pack('>115I',*words),dict(refs)
