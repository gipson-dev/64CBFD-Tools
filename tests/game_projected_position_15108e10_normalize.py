"""Closed scheduling and caller-saved FP allocation transport, with unique word provenance."""
from pathlib import Path
import json,shutil,struct,sys
from tools.experiments import game_projected_position_15108e10_match as p
SOURCES=list(range(123))
for output,source in {59:61,61:59,63:67,64:63,65:64,66:65,67:66,72:80,73:72,74:73,75:74,76:75,77:76,78:77,80:78}.items():SOURCES[output]=source
assert len(SOURCES)==len(set(SOURCES))==123 and set(SOURCES)==set(range(123))

def rename(w,mapping):
    op,fmt=w>>26,w>>21&31
    if op in(49,57):return(w&~(31<<16))|(mapping.get(w>>16&31,w>>16&31)<<16)
    if op==17:
        if fmt in(0,4):return(w&~(31<<11))|(mapping.get(w>>11&31,w>>11&31)<<11)
        if fmt==16:
            for shift in(6,11,16):w=(w&~(31<<shift))|(mapping.get(w>>shift&31,w>>shift&31)<<shift)
    return w

def normalize(blob,refs):
    raw=struct.unpack('>123I',blob);assert raw[0]==0x27bdff38 and raw[-1]==0x27bd00c8
    out=[];provenance=[]
    for output,source in enumerate(SOURCES):
        w=raw[source];why='unchanged'
        if source==10:
            assert w==0x01c28821;rs,rt=w>>21&31,w>>16&31;w=(w&~((31<<21)|(31<<16)))|(rt<<21)|(rs<<16);why='commutative-addu-operands'
        if 59<=source<=80:
            before=w;w=rename(w,{8:0,10:8})
            if w!=before:why='closed-before-ray-FP-allocation'
        elif 90<=source<=106:
            before=w;w=rename(w,{16:10,18:16,4:18,6:4,8:6,10:8})
            if w!=before:why='closed-coordinate-truncation-FP-allocation'
        if source!=output:why+=';independent-ray-argument-schedule'
        out.append(w);provenance.append(dict(output=output,source=source,raw=f'{raw[source]:08X}',normalized=f'{w:08X}',derivation=why))
    locations={source:output for output,source in enumerate(SOURCES)};nrefs={4*locations[o//4]:r for o,r in refs.items()};assert nrefs==refs and len(refs)==5
    return struct.pack('>123I',*out),nrefs,provenance

def original():
    obj=p.O/'original-qualified.o';blob,refs=p.payload(obj,p.FN);assert struct.pack('>123I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes();return obj

def main():
    r=json.loads((p.O/'projected-position-02-reserved-layout-report.json').read_bytes());source=p.O/'selected-source.c';owner=p.O/'selected-owner.o';assert not source.exists() and not owner.exists();shutil.copyfile(p.O/'projected-position-02-reserved-layout-source.c',source);shutil.copyfile(p.R/r['raw_object'],owner);(p.O/'selected-report.json').write_text(json.dumps(r,indent=2)+'\n')
    blob,refs=p.payload(owner,p.FN);normalized,nrefs,prov=normalize(blob,refs);assert(normalized,nrefs)==p.payload(original(),p.FN)
    row=dict(function=p.FN,raw_words=123,retail_words=123,frame=200,remaining_words_normalized=27,unique_raw_provenance=True,all_123_words_used_once=True,closed_FP_allocation_regions=[[59,80],[90,106]],independent_schedule_region=[59,80],commutative_integer_add_index=10,relocations_preserved=5,branch_and_call_locations_fixed=True,insertions=0,omissions=0,source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
