"""Expand the cached ramp address and derive the retail temporary schedule."""
from pathlib import Path
from collections import Counter
import json,struct,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
LABEL='selected'
S16=lambda w:((w&65535)^32768)-32768
def branch(w):return w>>26 in(1,4,5,6,7,20,21,22,23)or(w>>26==17 and w>>21&31==8)
def normalize(blob,refs):
    raw=list(struct.unpack('>153I',blob));assert raw[0]==0x27bdffd0 and raw[-4:]==[0x8fb00028,0x27bd0030,0x03e00008,0]
    edits={7:(0x3c070000,0x3c0f0000),11:(0x3c070000,0x3c010000),13:(0xa0e00000,0xa0200000),17:(0x90ef0000,0x91ef0000),25:(0xa0e20000,0xa0220000),43:(0x8083002c,0x8085002c),46:(0x14660008,0x14c50008),77:(0x90e40000,0x90630000),79:(0x0082082a,0x0062082a),82:(0x00801025,0x00601025),83:(0x14660009,0x14c50009),132:(0x8083002c,0x8085002c),135:(0x28610003,0x28a10003),137:(0x00035900,0x00055900)}
    for i,(wanted,_)in edits.items():assert raw[i]==wanted,(i,hex(raw[i]),hex(wanted))
    assert raw[8]==raw[12]==0x24e70000 and refs[32]==refs[48]==[('R_MIPS_LO16','D_800900D4')]and raw[84]==0
    atoms={i:(edits.get(i,(w,w))[1],refs.get(4*i,[]))for i,w in enumerate(raw)if i not in(8,12,84)}
    for i in(13,17,25,77):assert not refs.get(4*i);atoms[i]=(atoms[i][0],refs[32])
    atoms['ramp-store-HI']=(0x3c010000,refs[28]);atoms['ramp-reload-HI']=(0x3c030000,refs[28]);assert refs[28]==[('R_MIPS_HI16','D_800900D4')]
    order=[*range(7),7,10,9,18,11,13,14,15,16,17,23,19,20,21,22,26,24,'ramp-store-HI',25,*range(27,47),'ramp-reload-HI',*range(48,62),64,63,65,66,78,*range(67,78),79,80,81,82,83,93,*range(85,93),47,62,*range(94,98),99,98,*range(100,153)]
    assert len(order)==152 and Counter(order)==Counter(atoms.keys()),('Closed atom provenance',len(order),Counter(order)-Counter(atoms.keys()),Counter(atoms.keys())-Counter(order))
    locations={i:j for j,i in enumerate(order)};entry=dict(locations);entry[25]=locations['ramp-store-HI'];entry[93]=locations[47];out=[];bindings={};provenance=[]
    for j,i in enumerate(order):
        w,r=atoms[i];before=w
        if branch(w):
            old_target=i+1+S16(raw[i]);assert old_target in entry,(i,old_target);w=(w&0xffff0000)|((entry[old_target]-j-1)&65535)
        out.append(w)
        if r:bindings[4*j]=r
        provenance.append(dict(output=j,source=i,word_before_branch_remap=hex(before),word=hex(w),bindings=r))
    return struct.pack('>152I',*out),bindings,provenance
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,provenance=normalize(blob,refs);truth,trefs=p.payload(p.O/'original-qualified.o',p.FN);assert normal==truth and nrefs==trefs
    result=dict(candidate=LABEL,raw_words=153,retail_words=152,frame=48,insertions=2,omissions=3,omitted_sources=[8,12,84],omitted_instructions=['two redundant full-address ADDIU words','one vacated no-op delay word'],cached_ramp_address_expanded_into_bound_memory_operands=True,style_and_ramp_temporary_roles_closed=True,all_other_words_and_bindings_carried_from_C=True,no_FP_operation_or_memory_access_omission=True,branches_derived_from_source_edges=True,provenance=provenance,source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
