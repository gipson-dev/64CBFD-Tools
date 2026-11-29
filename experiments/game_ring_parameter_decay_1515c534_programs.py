"""Closed V0/V1/A0 allocation cycle; every other emitted word is retail."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1515c534;TABLE=0x8008b084;TIMER=0x800be9e4
SYMBOLS=dict(D_8008B084=TABLE,D_800BE9E4=TIMER)
def rt(w,n):return(w&~(31<<16))|(n<<16)
def rs(w,n):return(w&~(31<<21))|(n<<21)
def rd(w,n):return(w&~(31<<11))|(n<<11)
def normalize(words,symbols=None):
    w=list(words);assert len(w)==112 and w[0]==0x27bdffe0 and w[111]==0x27bd0020
    assert w[13]==0xafa5001c and w[15]==0xafa60020 and w[19]==0x8fa5001c and w[20]==0x8fa60020
    out=list(w)
    for i in(23,40):assert w[i]==0x90a20014;out[i]=rt(w[i],4)
    for i in(24,26,31,38,41):assert w[i]>>21&31==2;out[i]=rs(w[i],4)
    assert w[27]==0x84c3001c;out[27]=rt(w[27],2)
    for i in(29,34):assert w[i]>>21&31==3;out[i]=rs(w[i],2)
    assert w[35]==0x00002012 and w[36]==0x008a082a and w[39]==0xa0a4001a
    out[35]=rd(w[35],3);out[36]=rs(w[36],3);out[39]=rt(w[39],3)
    assert all(x==y for x,y in zip(w,out)if x>>26 in(17,49,57))
    return out
def streams():
    target_packet.prepare()
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();q=json.loads((O/'selected.json').read_bytes());assert sha(O/'selected-source.c')==q['source_sha256']and sha(O/'selected-owner.o')==q['owner_sha256']
    raw=bound_blob(*payload(O/'selected-owner.o','func_1515C534'),SYMBOLS);truth=list(struct.unpack('>112I',(O/'original-function.bin').read_bytes()));norm=normalize(raw);assert norm==truth
    return truth,raw,norm
def main():
    target_packet.prepare()
    a,b,c=streams();diff=[i for i,(x,y)in enumerate(zip(a,b))if x!=y];assert len(diff)==13
    q=dict(raw_words=112,retail_words=112,raw_frame=32,retail_frame=32,integer_role_words=diff,closed_roles_raw_to_original={'V0':'A0','V1':'V0','A0':'V1'},guards_expected=13,
      insertions=0,omissions=0,relocation_guards=0,all_FP_instructions_operands_and_memory_words_direct=True,all_private_homes_physical=True,all112_normalized_words_literal=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'projection.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
