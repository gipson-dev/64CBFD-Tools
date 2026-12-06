"""Bijection of all 185 C words, SSA register transport and relocated branch targets."""
from pathlib import Path
from collections import Counter
import json,shutil,struct,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p
SOURCES=list(range(185))
changes={35:36,36:35,38:39,39:38,41:45,42:49,45:51,46:48,48:57,49:52,51:61,52:55,53:56,54:63,55:60,56:59,57:41,58:64,59:62,60:42,61:66,62:67,63:46,64:53,65:68,66:54,67:58,68:69,69:70,70:71,71:72}
changes.update({i:i+1 for i in range(72,102)})
changes.update({102:65,109:111,110:112,111:109,112:110,143:144,144:143,148:150,149:151,150:148,151:152,152:153,153:154,154:155,155:156,156:157,157:158,158:159,159:160,160:161,161:162,162:163,163:165,165:149})
for output,source in changes.items():SOURCES[output]=source
assert len(set(SOURCES))==185 and set(SOURCES)==set(range(185))
# Actual SSA use/definition field assignments, rather than a global FPR rename:
# conversions that overwrite their raw source receive distinct retail destinations.
FP={
39:{16:18},40:{6:16},43:{6:4,11:18},45:{16:6},47:{16:16},48:{6:8,11:6},49:{16:10},50:{16:4},51:{16:18},52:{6:16,11:10},55:{6:4,11:18},56:{16:8},57:{16:6},59:{16:16},60:{6:8,11:6},61:{16:10},62:{16:4},63:{16:18},64:{6:16,11:10},66:{6:4,11:18},67:{16:8},68:{16:16},70:{16:4},
91:{6:6},94:{11:10},95:{6:8},96:{6:16},97:{11:6,16:8},99:{11:10},102:{11:16},108:{16:30},110:{16:26},112:{11:28},
128:{11:18},129:{11:4},130:{11:6},131:{11:18,6:0},135:{11:4,6:2},136:{11:0},137:{11:6,6:12},138:{11:2},139:{11:12},
142:{16:8},143:{16:4},144:{16:16},145:{6:10,11:8,16:26},148:{6:6,11:4},150:{6:18,11:16},151:{11:16},152:{11:10,16:28},153:{6:8,11:18,16:6},154:{6:10,11:8,16:30},155:{6:4,11:10,16:16},156:{6:18,11:4},158:{6:8},159:{6:6,11:18},160:{6:10,11:8},161:{11:6},162:{11:10}}

def normalize(blob,refs):
    raw=struct.unpack('>185I',blob);assert raw[0]==0x27bdfef8 and raw[-1]==0x27bd0108
    destination={source:output for output,source in enumerate(SOURCES)};out=[];provenance=[]
    for output,source in enumerate(SOURCES):
        w=raw[source];why=[]
        if source in(27,53,121):
            assert w>>26==0 and w&63==33;rs,rt=w>>21&31,w>>16&31;w=(w&~((31<<21)|(31<<16)))|(rt<<21)|(rs<<16);why.append('commutative-addu')
        if source in FP:
            assert w>>26 in(17,49,57)
            for shift,value in FP[source].items():w=(w&~(31<<shift))|(value<<shift)
            why.append('SSA-FP-use-and-definition-transport')
        op=w>>26
        if op in(4,5)or op==17 and w>>21&31==8:
            target=source+1+(((w&65535)^32768)-32768);assert target in destination
            delta=destination[target]-output-1;assert -32768<=delta<32768;w=(w&0xffff0000)|(delta&65535);why.append('branch-target-through-word-bijection')
        if source!=output:why.append('independent-schedule-or-delay-slot-transport')
        out.append(w);provenance.append(dict(output=output,source=source,raw=f'{raw[source]:08X}',normalized=f'{w:08X}',derivation=why or['unchanged']))
    nrefs={4*destination[o//4]:r for o,r in refs.items()};assert len(nrefs)==len(refs)==16 and Counter(tuple(tuple(x)for x in r)for r in refs.values())==Counter(tuple(tuple(x)for x in r)for r in nrefs.values())
    return struct.pack('>185I',*out),nrefs,provenance

def original():
    obj=p.O/'original-qualified.o';blob,refs=p.payload(obj,p.FN);assert struct.pack('>185I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes();return obj

def main():
    report=json.loads((p.O/'vertex-uv-02-projected-home-report.json').read_bytes());raw=p.R/report['raw_object'];blob,refs=p.payload(raw,p.FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=p.payload(original(),p.FN)
    differences=[(j,f'{a:08X}',f'{b:08X}')for j,(a,b)in enumerate(zip(struct.unpack('>185I',normal),struct.unpack('>185I',truth)))if a!=b]
    assert not differences,differences;assert nrefs==trefs
    for name,src in(('selected-source.c',p.O/'vertex-uv-02-projected-home-source.c'),('selected-owner.o',raw)):
        dst=p.O/name;assert not dst.exists();shutil.copyfile(src,dst)
    (p.O/'selected-report.json').write_text(json.dumps(report,indent=2)+'\n')
    row=dict(function=p.FN,raw_words=185,retail_body_words=185,layout_slot_words=188,frame=264,remaining_same_index_words_normalized=101,unique_raw_provenance=True,all_185_words_used_once=True,all_seven_NOPS_have_raw_provenance=True,insertions=0,omissions=0,relocations=16,conditional_and_loop_targets_derived_from_bijection=True,closed_semantic_proof_pending=True,source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
