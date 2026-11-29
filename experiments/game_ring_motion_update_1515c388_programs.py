"""Source-derived integer-role/setup projection; every FP word is untouched."""
from pathlib import Path
from tools.experiments import game_ring_motion_update_1515c388_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1515c388;TABLE=0x8008b080;DT=0x800be9a4
SYMBOLS=dict(D_800BE9A4=DT,D_8008B080=TABLE)
def rt(w,n):return(w&~(31<<16))|(n<<16)
def rs(w,n):return(w&~(31<<21))|(n<<21)
def rd(w,n):return(w&~(31<<11))|(n<<11)
def normalize(words,symbols=None):
    s=SYMBOLS if symbols is None else symbols;w=list(words);assert len(w)==107 and w[0]==0x27bdffc0 and w[106]==0x27bd0040
    assert w[9]==0x27af0028 and w[74]==0xafa60040 and w[76]==0xafa70034 and w[80]==0x8fa60040 and w[81]==0x8fa70034
    out=list(w)
    for i,n in((15,12),(16,12),(20,13),(22,13),(59,24),(60,24),(63,25),(64,25),(91,24),(92,24)):out[i]=rt(out[i],n)
    assert w[28]==0x00036900 and w[29]==0x01a71021
    out[28]=rd(w[28],14);out[29]=(7<<21)|(14<<16)|(2<<11)|33
    hi=((s['D_8008B080']+0x8000)>>16)&65535;lo=s['D_8008B080']&65535
    assert w[68]==0x1041000d and w[69]==0x0002c880 and w[70]==(15<<26)|(1<<16)|hi
    assert w[71]==0x00390821 and w[72]==(35<<26)|(1<<21)|(25<<16)|lo
    out[68]=(15<<26)|(25<<16)|hi
    out[69]=(w[68]&~65535)|12
    out[70]=rd(w[69],11)
    out[71]=(25<<21)|(11<<16)|(25<<11)|33
    out[72]=rs(w[72],25)
    assert w[87]==0x00095900 and w[88]==0x00eb6021
    out[87]=rd(w[87],12);out[88]=(7<<21)|(12<<16)|(13<<11)|33
    for i in(89,91,93):out[i]=rs(out[i],13)
    assert all(x==y for x,y in zip(w,out)if x>>26 in(17,49,57))
    return out
def streams():
    target_packet.prepare()
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();q=json.loads((O/'selected.json').read_bytes());assert sha(O/'selected-source.c')==q['source_sha256']and sha(O/'selected-owner.o')==q['owner_sha256']
    d,r=payload(O/'selected-owner.o','func_1515C388');raw=bound_blob(d,r,SYMBOLS);truth=list(struct.unpack('>107I',(O/'original-function.bin').read_bytes()));norm=normalize(raw);assert norm==truth
    return truth,raw,norm
def main():
    target_packet.prepare()
    a,b,c=streams();diff=[i for i,(x,y)in enumerate(zip(a,b))if x!=y];assert len(diff)==21
    q=dict(raw_words=107,retail_words=107,raw_frame=64,retail_frame=64,integer_role_and_setup_words=diff,guards_expected=21,
      insertions=0,omissions=0,all_FP_instructions_operands_and_memory_words_direct=True,all_private_homes_and_snapshot_physical=True,
      untrapped_integer_ADDU_operand_order_word=29,relocated_HI16_words=[68,70],source_installed=target_packet.installed(),matching_credit=0)
    (O/'projection.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
