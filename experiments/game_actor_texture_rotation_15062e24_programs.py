"""Proposed closed frame/role/schedule projection; still unqualified, uninstalled."""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15062e24;HELPER=0x15094ab8
SYMBOLS=dict(D_800C6360=0x800c6360,D_800C5338=0x800c5338,D_800CC2D0=0x800cc2d0,D_800BE9C0=0x800be9c0,func_15094AB8=HELPER)
ROLE={21:22,22:23,23:21}
def map_instruction(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    def field(w,shift):
        reg=w>>shift&31;return(w&~(31<<shift))|(ROLE.get(reg,reg)<<shift)
    if op==0:
        if fn in(0,2,3):return field(field(w,16),11)
        if fn in(33,35,37,42,43):return field(field(field(w,21),16),11)
        if fn in(24,25):return field(field(w,21),16)
        if fn==18:return field(w,11)
        raise AssertionError(('Unclassified active R word',hex(w)))
    if op==17:
        assert rs in(0,4,20),hex(w)
        return field(w,16)if rs in(0,4)else w
    if op==3:return w
    if op in(4,5,20,21,9,15,35,36,37,43):
        return field(field(w,21),16)
    raise AssertionError(('Unclassified active word',hex(w)))
def normalize(words):
    w=list(words);assert len(w)==103 and w[0]==0x27bdff98 and w[-1]==0x27bd0068
    w[0]+=8;w[-1]-=8
    for i,v in enumerate(w):
        if v>>26 in(35,43)and v>>21&31==29 and v&65535>=104:w[i]=(v&~65535)|((v&65535)-8)
    assert w[22:24]==[0x00008825,0x01c0f025];w[22],w[23]=w[23],w[22]
    w[26:31]=[w[i]for i in(26,28,27,30,29)]
    for i in range(26,91):w[i]=map_instruction(w[i])
    return w
def streams():
    target_packet.prepare()
    selected=json.loads((O/'selected.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(O/'selected-source.c')==selected['source_sha256']and sha(O/'selected-owner.o')==selected['raw_owner_sha256']
    raw,refs=payload(O/'selected-owner.o','func_15062E24');raw=bound_blob(raw,refs,SYMBOLS);truth=list(struct.unpack('>103I',(O/'original-function.bin').read_bytes()));normalized=normalize(raw);assert normalized==truth
    return truth,raw,normalized
def main():
    target_packet.prepare()
    truth,raw,normalized=streams();indices=[i for i,(a,b)in enumerate(zip(raw,normalized))if a!=b];assert len(indices)==24
    frame_words=[i for i in indices if i in(0,102)or(raw[i]>>26 in(35,43)and raw[i]>>21&31==29)]
    assert len(frame_words)==14
    q=dict(words=103,raw_frame=104,retail_frame=96,changed_word_indices=indices,proposed_changes=24,proposed_frame_or_incoming_home_words=len(frame_words),private_frame_delta=8,semantic_GPR_role_cycle={'S5':'S6','S6':'S7','S7':'S5'},active_role_word_range=[26,90],relocation_swap_word_indices=[27,28],opening_independent_swaps=[[22,23],[27,28],[29,30]],projected_bound_words_equal_all_retail_words=True,insertions=0,omissions=0,source_installed=target_packet.installed(),matching_credit=0,qualification_still_required=['Inductive state/stack frame relation and private nonescape','Helper/caller guest execution and own access faults','SDK32 native source with alias/effect controls','Independent original assembly, both padders, actual Make, GNU links, strict image, installed gates'])
    (O/'projection.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
