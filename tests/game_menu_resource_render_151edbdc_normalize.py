"""Register roles and an equal low byte; no scheduling, frame or FP changes."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
LABEL='selected';FIXED_IDS={'D_507':0x507,'D_508':0x508}
def rename(w,m):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==0:return(w&~0x03fff800)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)|(m.get(rd,rd)<<11)
    assert op in(4,5,6,9,10,12,13,15,20,21,35,36,40,43),hex(w)
    return(w&~0x03ff0000)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)
def normalize(blob,refs):
    raw=list(struct.unpack('>220I',blob));assert raw[0]==0x27bdffd8 and raw[-2:]==[0x03e00008,0x27bd0028];out=raw[:]
    for first,end,m in((153,154,{10:13}),(154,155,{2:24}),(156,158,{2:9,4:3}),(161,162,{3:25}),(163,164,{3:10}),(164,165,{3:10,4:3}),(165,166,{4:3}),(182,185,{9:11}),(188,191,{25:12}),(193,214,{10:13,13:24,11:14,12:15})):
        for i in range(first,end):out[i]=rename(raw[i],m)
    # The destructive raw countdown temporary becomes two retail lifetimes.
    assert raw[155]==0x2442ffff;out[155]=(raw[155]&0xfc00ffff)|(24<<21)|(9<<16)
    assert raw[162]==0x2463000f;out[162]=(raw[162]&0xfc00ffff)|(25<<21)|(10<<16)
    # SB stores the same low eight bits before and after the explicit mask.
    assert raw[158]==0xa2240015;out[158]=rename(raw[158],{4:9})
    provenance=[dict(source=i,output=i,raw=hex(a),normalized=hex(b),kind='same'if a==b else'equal-low-byte-store'if i==158 else'closed-temporary-role')for i,(a,b)in enumerate(zip(raw,out))]
    assert out[:152]==raw[:152];return struct.pack('>220I',*out),dict(refs),provenance
def main():
    for name,value in FIXED_IDS.items():assert p.SYMBOLS[name]==value
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=p.payload(p.O/'original-qualified.o',p.FN);different=[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(struct.unpack('>220I',normal),struct.unpack('>220I',truth)))if a!=b];assert not different and nrefs==trefs,(different,nrefs,trefs)
    result=dict(candidate=LABEL,raw_words=220,retail_words=220,frame=40,changed_words=sum(r['raw']!=r['normalized']for r in prov),insertions=0,omissions=0,common_prefix_words=152,all_instruction_positions_control_flow_memory_widths_addresses_and_order_preserved=True,all_FP_instructions_status_order_and_private_lifetimes_unchanged=True,all_relocations_transported_verbatim=True,fixed_numeric_texture_ID_aliases=FIXED_IDS,provenance=prov,source_installed=False,matching_credit=0);(p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
