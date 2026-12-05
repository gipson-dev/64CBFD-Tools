"""Close temporary roles, the private flag slot and one equal OR expression."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_particle_packet_151b7144_match as p
LABEL='selected'
def rename(w,m):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==0:return(w&~0x03fff800)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)|(m.get(rd,rd)<<11)
    assert op in(9,13,15,35,36,40,41,43),hex(w)
    return(w&~0x03ff0000)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)
def normalize(blob,refs):
    raw=list(struct.unpack('>121I',blob));assert raw[0]==0x27bdff68 and raw[-4:]==[0x8fbf001c,0x27bd0098,0x03e00008,0];out=raw[:]
    assert(raw[26],raw[28])==(0xafa30024,0x8fa30024);out[26],out[28]=0xafa30020,0x8fa30020
    assert raw[35:39]==[0x3c010001,0x3421ce00,0x01636025,0x01816825]
    # Both forms compute ((second | 1) | first) | 0x1CE00. No memory
    # access, call, branch or FP operation occurs within these four words.
    out[35:39]=[0x0163c025,0x3719ce00,0x3c010001,0x03214025]
    for first,end,m in((42,51,{14:9,15:10,24:11,25:12,13:8}),(51,72,{8:13,9:14,10:15,11:24,12:25,13:8,14:9,15:10,24:11,25:12})):
        for i in range(first,end):out[i]=rename(raw[i],m)
    for i,m in((86,{8:13}),(87,{8:13,9:14}),(89,{9:14}),(92,{10:15}),(93,{10:15,11:24}),(95,{11:24}),(102,{12:25}),(103,{13:8}),(114,{12:25}),(116,{13:8})):out[i]=rename(raw[i],m)
    prov=[dict(source=i,output=i,raw=hex(a),normalized=hex(b),kind='same'if a==b else'private-flag-home'if i in(26,28)else'associative-OR'if 35<=i<39 else'temporary-role')for i,(a,b)in enumerate(zip(raw,out))]
    return struct.pack('>121I',*out),dict(refs),prov
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=p.payload(p.O/'original-qualified.o',p.FN);assert(normal,nrefs)==(truth,trefs)
    result=dict(candidate=LABEL,raw_words=121,retail_words=121,frame=152,changed_words=sum(v['raw']!=v['normalized']for v in prov),insertions=0,omissions=0,all_relocations_transported_verbatim=True,private_flag_home_raw=36,private_flag_home_retail=32,packet_start=40,packet_bytes=112,OR_reassociation_words=[35,36,37,38],all_FP_math_and_order_unchanged=True,provenance=prov,source_installed=False,matching_credit=0);(p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
