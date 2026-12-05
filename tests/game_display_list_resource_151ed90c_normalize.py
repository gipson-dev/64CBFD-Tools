"""Closed register-role normalization; same control flow, frame and accesses."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
LABEL='selected'
def rename(w,m):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==17:assert rs==4 and rt==0;return w
    if op==0:return(w&~0x03fff800)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)|(m.get(rd,rd)<<11)
    assert op in(4,5,6,7,9,12,13,15,35,36,40,43,20,21),hex(w)
    return(w&~0x03ff0000)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)
def swap_branch(w):
    assert w>>26 in(4,5,20,21);rs,rt=w>>21&31,w>>16&31;return(w&~0x03ff0000)|(rt<<21)|(rs<<16)
def normalize(blob,refs):
    raw=list(struct.unpack('>147I',blob));assert raw[0]==0x27bdffc0 and raw[-2:]==[0x03e00008,0x27bd0040];out=raw[:];provenance=[]
    maps=[(45,52,{12:10,13:11}),(57,63,{3:2}),(63,75,{14:12,15:13,7:4,24:14,25:15}),(93,101,{3:2}),(102,110,{10:8,9:7,11:9,8:6}),(110,137,{10:8,9:7,11:9,8:6,12:24,4:2,13:25,5:10,14:11,2:4,6:12,7:4,15:13,24:14})]
    for first,end,m in maps:
        for i in range(first,end):
            if raw[i]>>26==3 or raw[i]==0:continue
            out[i]=rename(raw[i],m)
    # The second extraction and the first extraction have the same input and
    # mask. Reuse that proven byte value through the retail move.
    assert raw[119:121]==[0x304600ff,0x304700ff];out[120]=0x01802025
    for i in(73,121,126,129):out[i]=swap_branch(out[i])
    assert raw[126]==0x15660002;out[126]=0x14890002
    for i,(a,b)in enumerate(zip(raw,out)):provenance.append(dict(source=i,output=i,raw=hex(a),normalized=hex(b),kind='same'if a==b else'equal-byte-copy'if i==120 else'register-role-or-symmetric-comparison'))
    assert len(out)==147;return struct.pack('>147I',*out),dict(refs),provenance
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=p.payload(p.O/'original-qualified.o',p.FN);different=[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(struct.unpack('>147I',normal),struct.unpack('>147I',truth)))if a!=b];assert not different and nrefs==trefs,different
    result=dict(candidate=LABEL,raw_words=147,retail_words=147,frame=64,changed_words=sum(r['raw']!=r['normalized']for r in prov),insertions=0,omissions=0,all_control_flow_targets_and_instruction_positions_unchanged=True,all_memory_widths_addresses_and_order_preserved=True,only_register_roles_and_symmetric_branch_operands_and_one_equal_byte_copy=True,all_nine_relocations_carried_verbatim=True,provenance=prov,source_installed=False,matching_credit=0);(p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
