"""Measured private spills/copy, quiet-read schedule and closed temporary roles."""
from pathlib import Path
import hashlib,json,struct,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
LABEL='selected'
SETUP=[83,71,72,73,74,75,76,77,79,78,None,None,81,82,80,92,85,86,84,87,89,100,90,88,91,93,101,94,95,102,96,98,None,103,104,105,106,107,108,109,110,111,112,97,99,114,113,115,116,117]
def fp_rename(w,m):
    op=w>>26;rs,rt,fs,fd=w>>21&31,w>>16&31,w>>11&31,w>>6&31
    if op==17:
        if rs==8:return w
        if rs in(0,4):return(w&~0xf800)|(m.get(fs,fs)<<11)
        assert rs==16,hex(w)
        return(w&~0x1fffc0)|(m.get(rt,rt)<<16)|(m.get(fs,fs)<<11)|(m.get(fd,fd)<<6)
    assert op in(49,57),hex(w)
    return(w&~0x1f0000)|(m.get(rt,rt)<<16)
def private(w):
    if w>>21&31!=29:return w
    op=w>>26
    if op not in(9,35,49,57):return w
    off=w&65535;change={0x94:0x84,0x98:0x88,0x9c:0x8c,0x54:0x50,0x4c:0x48}
    return(w&0xffff0000)|change.get(off,off)
def normalize(blob,refs):
    raw=struct.unpack('>210I',blob);assert raw[0]==0x27bdff48 and raw[-1]==0x27bd00b8
    assert len(SETUP)==50 and sorted(s for s in SETUP if s is not None)==list(range(71,118))
    sources=[*range(71),*SETUP,*range(118,210)];assert len(sources)==213
    output={s:i for i,s in enumerate(sources)if s is not None};assert set(output)==set(range(210))
    out=[raw[s]if s is not None else {81:0xe7a20058,82:0xc7a80058,103:0x46006406}[i]for i,s in enumerate(sources)]
    for i,m in((75,{14:2}),(77,{14:2}),(85,{14:8}),(86,{8:4}),(89,{4:6}),(92,{8:4,4:6}),(98,{16:12}),(104,{16:12,12:14}),(113,{6:10,12:14}),(116,{10:8}),(118,{6:10}),(119,{10:8})):out[i]=fp_rename(out[i],m)
    for s in range(130,137):
        if raw[s]>>26 in(17,49,57):out[output[s]]=fp_rename(raw[s],{8:4,4:6})
    for s in range(137,145):
        if raw[s]>>26 in(17,49,57)and not(raw[s]>>26==17 and raw[s]>>21&31==8):out[output[s]]=fp_rename(raw[s],{6:10})
    for s in range(170,189):
        if raw[s]>>26 in(17,49,57):out[output[s]]=fp_rename(raw[s],{10:8,4:6,8:4,6:10})
    assert raw[158]==0x1462000b;out[output[158]]=0x1443000b
    for i,s in enumerate(sources):
        if s is None:continue
        out[i]=private(out[i]);w=raw[s];op,rs=w>>26,w>>21&31
        if op in(4,5,20,21)or op==17 and rs==8:
            target=s+1+((w&65535)^32768)-32768;assert target in output
            out[i]=(out[i]&0xffff0000)|((output[target]-i-1)&65535)
    nrefs={4*output[a//4]:v for a,v in refs.items()};prov=[dict(output=i,source=s,kind='private-spill-or-FPR-copy'if s is None else'unchanged'if out[i]==raw[s]and i==s else'transported-role-schedule',raw=None if s is None else hex(raw[s]),normalized=hex(out[i]))for i,s in enumerate(sources)]
    return struct.pack('>213I',*out),nrefs,prov
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);out,nrefs,prov=normalize(blob,refs);original,orefs=p.payload(p.O/'original-qualified.o',p.FN)
    diffs=[dict(index=i,derived=hex(a),original=hex(b))for i,(a,b)in enumerate(zip(struct.unpack('>213I',out),struct.unpack('>213I',original)))if a!=b]
    assert not diffs,diffs;assert nrefs==orefs,(nrefs,orefs)
    result=dict(candidate=LABEL,raw_words=210,retail_words=213,raw_frame=184,retail_frame=184,logical_insertions=[81,82,103],omissions=0,all_210_raw_words_transported_once=True,all_relocations_transported=True,private_point_raw=148,private_point_retail=132,private_texture_step_raw=84,private_texture_step_retail=80,private_distance_step_raw=76,private_distance_step_retail=72,original_private_denominator_spill=88,semantics_and_padders_and_full_image_still_pending=True,provenance=prov,source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
