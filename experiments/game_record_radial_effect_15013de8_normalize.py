"""Derive the two independent private-stack store swaps before retail lookup."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
from pathlib import Path
import csv,hashlib,io,json,shutil,struct
from tools.experiments import game_record_radial_effect_15013de8_compile as m
O=m.O;B=m.B;FN=m.FN
def normalize(data,refs):
    ws=list(struct.unpack('>109I',data));before=ws[:]
    pairs=((19,20,0xa7a80050,0xa7a90052),(87,88,0xe7aa0040,0xe7b20048))
    for a,b,left,right in pairs:
        assert (ws[a],ws[b])==(left,right)
        assert a*4 not in refs and b*4 not in refs
        assert left>>21&31==right>>21&31==29
        assert left>>26==right>>26
        size=2 if left>>26==41 else 4
        assert left>>26 in (41,57) and abs((left&65535)-(right&65535))>=size
        # These instructions read their value registers and SP, and write no
        # register. Non-overlapping stores within the same private frame commute.
        ws[a],ws[b]=ws[b],ws[a]
    assert sum(a!=b for a,b in zip(before,ws))==4
    return struct.pack('>109I',*ws),dict(refs)
