"""Seven independent scheduling words and a closed V0/V1 byte-switch role swap."""
import json,struct
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p
SYMBOLS=dict(D_800CC2D0=0x800cc2d0,D_800D1548=0x800d1548,func_151BEE94=0x151bee94,func_1515C1A0=0x1515c1a0,func_15143E64=0x15143e64,func_15085710=0x15085710,func_10010F30=0x10010f30,func_151BF340=0x151bf340,func_151BF0C8=0x151bf0c8,func_151BEEE0=0x151beee0)
ORDER=list(range(119));ORDER[13:17]=[16,13,14,15];ORDER[53:57]=[54,56,55,53]
def normalize(words):
    assert len(words)==119 and words[0]==0x27bdff50 and words[53]==0x0000a825 and words[55]>>26==3
    output=[words[i]for i in ORDER];roles={2:3,3:2}
    def field(w,s,r):return(w&~(31<<s))|(roles.get(r,r)<<s)
    for i in range(68,89):
        w=output[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        if op==0 and fn==37:w=field(field(field(w,21,rs),16,rt),11,rd)
        elif op==9:w=field(field(w,21,rs),16,rt)
        elif op in(4,5):w=field(field(w,21,rs),16,rt)
        elif op in(35,36,43):w=field(field(w,21,rs),16,rt)
        else:assert w==0 or op in(2,49),('Unexpected switch opcode',i,hex(w))
        output[i]=w
    return output
def streams():
    original=list(struct.unpack('>119I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);normal=normalize(raw);assert normal==original,[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(original,normal))if a!=b];return original,raw,normal
def main():
    a,b,c=streams();report=dict(raw_words=119,retail_words=119,frame=176,raw_same_index_words=sum(x==y for x,y in zip(a,b)),new_guards=sum(x!=y for x,y in zip(a,b)),independent_schedule_word_indices=[13,14,15,16,53,54,56],closed_V0_V1_role_region=[68,88],all119_source_derived_normalized_words_equal_retail=True,no_frame_relocation_or_insertions_or_omissions=True,source_installed=False,matching_credit=0);(p.O/'projection-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
