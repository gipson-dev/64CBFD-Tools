"""Closed register/schedule transport, private phi stores and final branch folding."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
LABEL='selected'
SOURCES=[*range(13),13,24,15,16,26,18,19,20,21,17,25,14,22,23,*range(27,60),63,61,60,65,64,62,67,68,66,69,*range(70,91),None,92,93,91,None,94,95,98,96,100,101,99,97,102,103,108,104,105,106,107,109,110,111,None,112,*range(113,149),151,152,149,154,150,153,156,*range(157,166)]

def fp(w,fs=None,ft=None,fd=None):
    if fs is not None:w=(w&~0xf800)|(fs<<11)
    if ft is not None:w=(w&~0x1f0000)|(ft<<16)
    if fd is not None:w=(w&~0x7c0)|(fd<<6)
    return w

def reg(w,old,new):
    op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
    if op==0:
        if rs in old:w=(w&~0x3e00000)|(new[old.index(rs)]<<21)
        if rt in old:w=(w&~0x1f0000)|(new[old.index(rt)]<<16)
        if rd in old:w=(w&~0xf800)|(new[old.index(rd)]<<11)
    else:
        if op!=17 and rs in old:w=(w&~0x3e00000)|(new[old.index(rs)]<<21)
        if op not in(17,)and rt in old:w=(w&~0x1f0000)|(new[old.index(rt)]<<16)
    return w

def normalize(blob,refs):
    raw=struct.unpack('>166I',blob);assert raw[0]==0x27bdffb0 and raw[-1]==0x27bd0050
    assert len(SOURCES)==168 and sorted(v for v in SOURCES if v is not None)==[i for i in range(166)if i!=155]
    physical={v:i for i,v in enumerate(SOURCES)if v is not None};out=[raw[v]if v is not None else {91:0x4480e000,95:0,114:0}[i]for i,v in enumerate(SOURCES)]
    derivation={}
    def change(i,w,why):out[i]=w;derivation[i]=why
    change(0,(out[0]&0xffff0000)|((-72)&65535),'private-frame-size')
    change(167,(out[167]&0xffff0000)|72,'private-frame-size')
    change(13,fp(raw[13],fs=24),'zero-initializer-to-accumulator')
    assert raw[17]==0x46006086 and raw[22]==0x460c1032
    for i in(22,25):change(i,fp(raw[13],fs=28),'zero-sentinel-materialization; cold duplicate comparison folded')
    for i,fs in((23,30),(26,26),(36,16),(48,6),(49,8),(51,10),(54,0),(55,2),(56,12),(70,8),(93,30),(110,6),(131,10),(142,10),(148,10),(153,4)):
        w=out[i];change(i,fp(w,fs=fs)if w>>26==17 else(w&~0x1f0000)|(fs<<16),'closed-FPR-role')
    roles={37:(24,16,24),38:(26,24,None),42:(28,16,None),46:(24,26,4),50:(4,16,14),57:(0,6,18),58:(2,8,20),59:(18,14,4),60:(12,10,22),61:(20,14,8),62:(0,4,6),63:(22,14,4),64:(2,8,10),67:(12,4,6),68:(30,14,10),71:(8,10,4),75:(26,None,24),94:(24,28,None),99:(30,24,0),112:(24,None,2),113:(6,0,12),116:(2,12,8),125:(8,None,10),133:(8,10,10),136:(10,None,10),155:(2,4,2)}
    for i,(fs,ft,fd)in roles.items():change(i,fp(out[i],fs=fs,ft=ft,fd=fd),'closed-FPR-value-role')
    for i,rt in((65,6),(66,10),(69,6),(102,0),(103,24),(106,0),(108,24)):
        change(i,(out[i]&~0x1f0000)|(rt<<16),'private-phi-or-FPR-store-role')
    # Both conditional inverse stores become assignments to F0, followed by
    # one common inverse/total store pair. The duplicate total store is a NOP.
    assert raw[95]==raw[100]==0xe7ac003c and raw[101]==raw[97]==0xe7a20040
    for i in(97,100):change(i,fp(raw[13],fs=0),'private-inverse-phi-zero')
    change(101,0,'duplicate-private-total-store-sunk-to-common-join')
    for i in(35,53,130):
        w=out[i];change(i,(w&~0x3ff0000)|((w>>16&31)<<21)|((w>>21&31)<<16),'commutative-integer-address-operands')
    for i in range(111,159):
        if out[i]>>26 in(17,49,57):continue
        change(i,reg(out[i],[3,5],[5,3]),'closed-index-and-record-pointer-GPR-cycle')
    # LWC1 base fields belong to the GPR cycle too; target FP fields above
    # were handled separately. Low floating registers are not GPRs.
    change(153,(out[153]&~0x3e00000)|(5<<21),'record-pointer-base-cycle')
    # Branch successors use the emitted block boundaries. Phi/loop folding
    # has three explicitly changed successors; all others transport directly.
    special={96:101,98:102,144:152,146:152,157:116}
    for i,s in enumerate(SOURCES):
        if s is None:continue
        w=raw[s];op,rs=w>>26,w>>21&31
        if op in(1,4,5,20,21)or op==17 and rs==8:
            target=s+1+((w&65535)^32768)-32768
            if i==157:
                assert s==153 and raw[155]>>16==0x1000;out[i]=(out[i]&0x03ffffff)|(21<<26)
            target=special.get(i,physical.get(target));assert target is not None,(i,s)
            change(i,(out[i]&0xffff0000)|((target-i-1)&65535),'derived-branch-successor')
    nrefs={4*physical[a//4]:v for a,v in refs.items()};assert len(nrefs)==len(refs)==2
    provenance=[dict(output=i,source=s,raw=None if s is None else hex(raw[s]),normalized=hex(out[i]),derivation=derivation.get(i,'latency-or-zero-reinitialization'if s is None else'transported-unchanged'))for i,s in enumerate(SOURCES)]
    return struct.pack('>168I',*out),nrefs,provenance

def main():
    row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);out,nrefs,prov=normalize(blob,refs);truth,orefs=p.payload(p.O/'original-qualified.o',p.FN)
    differences=[dict(index=i,derived=hex(a),original=hex(b))for i,(a,b)in enumerate(zip(struct.unpack('>168I',out),struct.unpack('>168I',truth)))if a!=b]
    (p.O/'normalization-differences.json').write_text(json.dumps(differences,indent=2)+'\n');assert not differences,differences;assert nrefs==orefs,(nrefs,orefs)
    result=dict(raw_words=166,retail_words=168,raw_frame=80,retail_frame=72,insertions=[91,95,114],omitted_raw_words=[155],all_other_raw_words_have_one_provenance=True,conditional_private_store_phi_folding=True,final_BEQ_plus_B_folded_to_BNEL=True,all_relocations_transported=True,semantic_and_object_image_gates_pending=True,source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
