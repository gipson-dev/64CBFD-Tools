"""Pinned full semantic body and one closed late scheduling/FP-role projection."""
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.experiments import game_angle_pair_15038468_compile as screen
ENTRY=0x15038468;COEFFICIENT=0x80098648;ANGLE=0x150484a0
SYMBOLS={'D_80098648':COEFFICIENT,'func_150484A0':ANGLE}
def normalize(words):
    w=list(words);assert len(w)==110
    assert w[23]==0x10000031 and w[24]==w[72]==0x3c014334 and w[73]==0x44816000
    assert w[74]>>16==0x3c01 and w[75]>>16==0xc420 and w[76]==0xc6080000
    assert w[77]==0x3c0143b4 and w[78]==0x46004282 and w[81]==0x46008482
    assert w[83]==0xc6020000 and w[84]==0x4602603c and w[90]==0x46041181
    # Invalid mode joins the common setup before its coefficient load. Retire
    # the duplicated delay-slot LUI only after moving its shared counterpart.
    w[23]-=1;w[24]=0
    w[72:79]=[w[74],w[75]|(2<<16),w[76],w[72],w[73],w[78]|(2<<16),w[77]]
    w[81]|=2<<16
    w[83]&=~(31<<16);w[84]&=~(31<<16);w[90]&=~(31<<11)
    return w
def streams():
    target_packet.prepare()
    selected=json.loads((O/'selected.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(O/'selected-source.c')==selected['source_sha256']and sha(O/'selected-owner.o')==selected['raw_owner_sha256']
    blob,refs=screen.payload(O/'selected-owner.o',screen.FN)
    raw=screen.bound_blob(blob,refs,SYMBOLS)
    original=list(struct.unpack('>110I',(O/'original-function.bin').read_bytes()))
    projected=normalize(raw);assert projected==original
    assert [i for i,(a,b)in enumerate(zip(raw,projected))if a!=b]==[23,24,72,73,74,75,76,77,78,81,83,84,90]
    assert all(raw[i]==original[i]for i in range(72)if i not in (23,24))
    return original,raw,projected
