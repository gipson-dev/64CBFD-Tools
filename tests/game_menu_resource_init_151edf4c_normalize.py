"""Closed affine index, constant lifetime, private-home and register normalization."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_menu_resource_init_151edf4c_match as p
LABEL='selected'
FIXED_ALIASES={f'D_8000000{n:X}':0x80000000+n for n in range(12,16)}

def rename(w,m):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==0:return(w&~0x03fff800)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)|(m.get(rd,rd)<<11)
    assert op in(4,5,9,12,13,15,35,36,40,43),hex(w)
    return(w&~0x03ff0000)|(m.get(rs,rs)<<21)|(m.get(rt,rt)<<16)
def swap(w):
    assert w>>26 in(4,5);a,b=w>>21&31,w>>16&31;return(w&~0x03ff0000)|(b<<21)|(a<<16)

def normalize(blob,refs):
    raw=list(struct.unpack('>142I',blob));assert raw[0]==0x27bdff90 and raw[-2:]==[0x03e00008,0x27bd0070]
    # A permutation of all142 input operations. The mode's two constant words
    # move after the texture helper; the one-word vertex flag moves before it.
    order=list(range(26))+[27,28,29,31,32,74]+list(range(33,74))+[26,30,76,75]+list(range(77,142));assert len(order)==142 and sorted(order)==list(range(142));out=[raw[i]for i in order];nrefs={4*j:list(refs[4*i])for j,i in enumerate(order)if 4*i in refs}
    assert raw[32]==0x240a153c;out[30]=0x00005025
    assert raw[74]==0x3c080010;out[31]=rename(raw[74],{8:30})
    assert raw[26]==0x3c1e0f0a and raw[30]==0x37de4000
    out[73]=rename(raw[26],{30:8});out[74]=rename(raw[30],{30:8})
    for j,wanted in((55,4),(60,0),(65,8),(66,0),(78,0)):
        assert(out[j]&65535)==((wanted-5436)&65535),(j,hex(out[j]));out[j]=(out[j]&0xffff0000)|wanted
    for j in(47,77):assert(out[j]&65535)==0x50;out[j]=(out[j]&0xffff0000)|0x6c
    assert out[58]==0x02403025;out[58]=0x24060001
    out[79]=rename(out[79],{2:4});out[80]=rename(out[80],{2:4})
    for j in(82,98,102,108):out[j]=swap(out[j])
    out[104]=rename(out[104],{2:24});out[105]=rename(out[105],{30:8});out[106]=rename(out[106],{2:24,8:30,24:25});out[107]=rename(out[107],{24:25})
    assert out[112]==0x1561ffb6;out[112]=0x1561ffb5
    for j in(124,126):out[j]=rename(out[j],{25:14})
    for j in(127,128):out[j]=rename(out[j],{14:13})
    # These labels describe fixed KSEG0 address components, not movable data.
    assert out[35]==0x3c138000;out[35]&=0xffff0000;nrefs[4*35]=[('R_MIPS_HI16','D_8000000C')]
    for j,n in zip(range(89,93),range(12,16)):
        assert out[j]&65535==n;out[j]&=0xffff0000;nrefs[4*j]=[('R_MIPS_LO16',f'D_8000000{n:X}')]
    provenance=[dict(source=i,output=j,raw=hex(raw[j]),normalized=hex(out[j]),permuted_input_word=hex(raw[i]))for j,i in enumerate(order)]
    return struct.pack('>142I',*out),nrefs,provenance

def main():
    for name,value in FIXED_ALIASES.items():assert p.SYMBOLS[name]==value,(name,p.SYMBOLS.get(name))
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=p.payload(p.O/'original-qualified.o',p.FN)
    different=[(j,hex(a),hex(b))for j,(a,b)in enumerate(zip(struct.unpack('>142I',normal),struct.unpack('>142I',truth)))if a!=b];assert not different and nrefs==trefs,(different,nrefs,trefs)
    result=dict(candidate=LABEL,raw_words=142,retail_words=142,frame=112,changed_words=sum(r['raw']!=r['normalized']or refs.get(4*r['output'],[])!=nrefs.get(4*r['output'],[])for r in prov),insertions=0,omissions=0,permutation_of_all_142_raw_operations=True,affine_byte_cursor_bias_removed=5436,kind_private_home=[0x50,0x6c],constant_saved_and_volatile_roles_exchanged=True,all_ordinary_global_and_function_relocations_transported=True,fixed_KSEG0_components=FIXED_ALIASES,provenance=prov,source_installed=False,matching_credit=0);(p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
