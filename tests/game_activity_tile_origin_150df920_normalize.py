"""Closed frame, FPR and temporary-value transport; no insertion or omission."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p
LABEL='selected'
SOURCES=list(range(172));SOURCES[60],SOURCES[61]=61,60
def reg(w,mapping):
    op=w>>26; fields=(21,16,11) if op==0 else (21,) if op==1 else (21,16)
    assert op!=17
    for shift in fields:
        value=w>>shift&31
        if value in mapping:w=(w&~(31<<shift))|(mapping[value]<<shift)
    return w
def normalize(blob,refs):
    raw=struct.unpack('>172I',blob);assert raw[0]==0x27bdffb8 and raw[-1]==0x27bd0048
    out=[raw[j] for j in SOURCES];why={}
    def change(i,value,reason):out[i]=value;why[i]=reason
    change(0,(out[0]&0xffff0000)|((-112)&65535),'private-frame-size')
    change(171,(out[171]&0xffff0000)|112,'private-frame-size')
    for i,shift,value in ((28,16,0),(30,6,2),(33,11,0),(34,11,2)):
        change(i,(out[i]&~(31<<shift))|(value<<shift),'closed-actor-X-and-Y-FPR-roles')
    for i,value in ((70,72),(72,56),(73,72),(75,56)):
        change(i,(out[i]&0xffff0000)|value,'unpassed-live-private-pointer-cell')
    for i in (92,100,119):
        w=out[i];change(i,(w&~0x03ff0000)|((w>>16&31)<<21)|((w>>21&31)<<16),'commutative-integer-address-operands')
    for i in (94,96,102,104,106):
        w=out[i];change(i,(w&~0x03ff0000)|((w>>16&31)<<21)|((w>>21&31)<<16),'symmetric-equality-operands')
    roles={120:{8:3},121:{8:3},124:{9:8},125:{10:9,9:8},126:{11:3,10:9},127:{11:3},130:{13:10},132:{3:4,13:10},146:{6:3,8:3,25:15},148:{4:6,9:24},149:{6:3},150:{4:6},151:{4:6,9:24},152:{10:25,9:24},154:{11:8,10:25},155:{13:9,6:3},156:{14:10,11:8,13:9},157:{14:10,3:4}}
    for i in range(133,146):roles[i]={3:4,4:6,8:3,12:13,14:11,15:14,24:12,25:15}
    for i,mapping in sorted(roles.items()):change(i,reg(out[i],mapping),'closed-command-and-tile-value-GPR-lifetimes')
    for i in (121,125,127):
        w=out[i];change(i,(w&~0x03ff0000)|((w>>16&31)<<21)|((w>>21&31)<<16),'commutative-address-or-symmetric-equality-operands')
    physical={v:i for i,v in enumerate(SOURCES)};nrefs={4*physical[a//4]:v for a,v in refs.items()};assert len(refs)==len(nrefs)==12
    prov=[dict(output=i,source=SOURCES[i],raw=hex(raw[SOURCES[i]]),normalized=hex(out[i]),derivation=why.get(i,'independent-address-initialization-schedule' if SOURCES[i]!=i else 'transported-unchanged')) for i in range(172)]
    return struct.pack('>172I',*out),nrefs,prov
def main():
    from tools.tests.game_activity_tile_origin_150df920_objects import original
    qualified=original();row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);out,nrefs,prov=normalize(blob,refs);truth,orefs=p.payload(qualified,p.FN)
    differences=[dict(index=i,derived=hex(a),original=hex(b)) for i,(a,b) in enumerate(zip(struct.unpack('>172I',out),struct.unpack('>172I',truth))) if a!=b]
    (p.O/'normalization-differences.json').write_text(json.dumps(differences,indent=2)+'\n');assert not differences,differences;assert nrefs==orefs,(nrefs,orefs)
    result=dict(raw_words=172,retail_words=172,raw_frame=72,retail_frame=112,insertions=[],omitted_raw_words=[],all_raw_words_have_one_provenance=True,all_relocations_transported=True,independent_address_initializers_swapped=[60,61],semantic_and_object_image_gates_pending=True,source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='provenance'}),flush=True)
if __name__=='__main__':main()
