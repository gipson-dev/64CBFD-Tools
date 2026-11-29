"""Derived source projection: closed bound roles and one address rematerialization.

No retail words are used to construct this projection. Original instructions
are a separate final comparison. The same208-byte frame, saved slots, quad84,
and x/y/z homes CC/C8/C4 are retained physically.
"""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1506e2cc;MATRIX=0x150a7960;PARTICLES=0x151700d8
SYMBOLS=dict(D_800D154C=0x800d154c,func_150A7960=MATRIX,func_151700D8=PARTICLES)
ORDER=[0,1,2,5,6,3,7,8,9,10,11,12,13,14,15,16,17,19,18,20,22,24,23,21,25,26,27,4]+list(range(28,68))+list(range(69,105))
GP_MAP={20:22,22:21,21:23,23:20}
u32=lambda n:n&0xffffffff
def rt(w,n):return(w&~(31<<16))|(n<<16)
def map_index(i):return ORDER.index(69 if i==68 else i)
def normalize(words,symbols=None):
    s=SYMBOLS if symbols is None else symbols;w=list(words);assert len(w)==105
    addr=s['D_800D154C'];hi=((addr+0x8000)>>16)&65535;lo=addr&65535
    assert w[0]==0x27bdff30 and w[2]==(15<<26)|(30<<16)|hi
    assert w[5]==(9<<26)|(30<<21)|(30<<16)|lo
    assert w[4]==0x27b70084 and w[18]==0x02e08025 and w[87]==0x02e02025
    assert w[68]==(15<<26)|(2<<16)|hi and w[69]==(35<<26)|(2<<21)|(2<<16)|lo
    assert [w[i]&65535 for i in(21,22,24,28,29,30)]==[180,156,144,196,200,204]
    result=[]
    for new,old in enumerate(ORDER):
        v=w[old]
        if old in(4,21,22,24):v=rt(v,GP_MAP[v>>16&31])
        elif old in(47,53,60,66):
            assert v>>26 in(5,21)and v>>21&31==16
            v=rt(v,GP_MAP[v>>16&31])
        elif old==18:v=(9<<26)|(29<<21)|(16<<16)|132
        elif old==87:v=(9<<26)|(29<<21)|(4<<16)|132
        elif old==69:v=(35<<26)|(30<<21)|(2<<16)
        op,rs=v>>26,v>>21&31
        if op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
            target=old+1+(((w[old]&65535)^32768)-32768)
            assert target!=69,'No edge may enter the second address-materialization instruction'
            v=(v&~65535)|((map_index(target)-new-1)&65535)
        result.append(v)
    assert len(result)==104;return result
def streams():
    target_packet.prepare()
    q=json.loads((O/'selected.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(O/'selected-source.c')==q['source_sha256']and sha(O/'selected-owner.o')==q['owner_sha256']
    blob,refs=payload(O/'selected-owner.o','func_1506E2CC');raw=bound_blob(blob,refs,SYMBOLS)
    truth=list(struct.unpack('>104I',(O/'original-function.bin').read_bytes()));norm=normalize(raw);assert norm==truth
    return truth,raw,norm
def main():
    target_packet.prepare()
    truth,raw,norm=streams()
    q=dict(raw_words=105,retail_words=104,raw_frame=208,retail_frame=208,
        omitted_redundant_LUI_word=68,compressed_LW_word=69,closed_GPR_cycle=GP_MAP,
        invariant_address_promotions=[18,87],quad_offset=132,quad_bytes=48,output_home_offsets=[204,200,196],
        all104_projected_bound_words_equal_original=True,insertions=0,omissions=1,
        no_FP_operand_or_operation_rewrite=True,proof_and_execution_pending=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'projection.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
