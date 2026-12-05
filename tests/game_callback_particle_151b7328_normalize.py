"""Closed temporary roles, private flag cell and six-word OR/home schedule."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_callback_particle_151b7328_match as p
LABEL='selected'
def rename(w,m):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==0:return(w&~0x03fff800)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)|(m.get(rd,rd)<<11)
    assert op in(9,13,15,35,36,40,41,43),hex(w)
    return(w&~0x03ff0000)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)
def normalize(blob,refs):
    raw=list(struct.unpack('>212I',blob));assert raw[0]==0x27bdff00;out=raw[:]
    for i in(53,54,55):out[i]=rename(raw[i],{3:7})
    assert(raw[169],raw[172])==(0xafa3004c,0x8fa3004c);out[169],out[172]=0xafa30048,0x8fa30048
    assert raw[176:182]==[0x3c010004,0x93af010f,0x8fae0110,0x3421c000,0x0043c025,0x03015025]
    # The two incoming words are private ABI homes. The six instructions have
    # the same live inputs and compute (second | first | 0x4C000) without calls.
    out[176:182]=[0x00435025,0x354bc000,0x8faa0110,0x93b8010f,0x3c010004,0x01614825]
    roles={11:25,9:12,25:13,12:8,13:15,8:14,10:9}
    for i in range(182,197):out[i]=rename(raw[i],roles)
    assert(raw[201],raw[203])==(0xafaf0010,0xafae0014)
    # Independent outgoing arguments are exchanged across a JAL delay slot;
    # both stores retire before the callee starts and touch disjoint words.
    out[201],out[203]=0xafaa0014,0xafb80010
    for i in(204,205):out[i]=rename(raw[i],{24:11})
    provenance=[dict(source=i,output=i,raw=hex(a),normalized=hex(b),kind='same'if a==b else'private-flag-home'if i in(169,172)else'OR-and-ABI-home-schedule'if 176<=i<182 or i in(201,203)else'temporary-role')for i,(a,b)in enumerate(zip(raw,out))]
    return struct.pack('>212I',*out),dict(refs),provenance
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,prov=normalize(blob,refs);assert(normal,nrefs)==p.payload(p.O/'original-qualified.o',p.FN)
    result=dict(candidate=LABEL,raw_words=212,retail_words=212,frame=256,changed_words=sum(v['raw']!=v['normalized']for v in prov),insertions=0,omissions=0,all_relocations_transported_verbatim=True,private_flag_home_raw=76,private_flag_home_retail=72,request_start=228,request_bytes=28,initial_header_start=212,initial_header_bytes=12,packet_start=96,packet_bytes=112,provenance=prov,source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
