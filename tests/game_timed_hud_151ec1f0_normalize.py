"""Closed alpha scheduling/temporary rewrite; one pure shift insertion."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
LABEL='selected'
def branch(w):return w>>26 in(1,4,5,6,7,20,21,22,23)
S16=lambda w:((w&65535)^32768)-32768
def normalize(blob,refs):
    raw=list(struct.unpack('>125I',blob));assert raw[0]==0x27bdffd8 and raw[-4:]==[0x8fbf0024,0x27bd0028,0x03e00008,0]
    edits={19:(0x000518c0,0x00a01825),21:(0x03251023,0x03231823),22:(0x00021840,0x00034040),23:(0x04610007,0x05010007),24:(0,0x01001825)}
    for i,(expected,replacement)in edits.items():assert raw[i]==expected,(i,hex(raw[i]),hex(expected))
    # The last output temporary is not live beyond the byte store.
    at=raw.index(0x01235023);assert raw[at+2]==0xa02a0000;edits[at]=(0x01235023,0x01231823);edits[at+2]=(0xa02a0000,0xa0230000)
    result=[];outrefs={};provenance=[]
    for i,w in enumerate(raw):
        if i==27:result.append(0x000518c0);provenance.append(dict(insertion='else-arm-alpha-times-eight',source_of_moved_shift=19))
        j=len(result);v=edits.get(i,(w,w))[1]
        if branch(w):
            target=i+1+S16(w);mapped=target+(target>=27)
            # Enter the relocated else-arm shift before its original compare.
            if i==18:assert target==27;mapped=27
            v=(v&0xffff0000)|((mapped-j-1)&65535)
        result.append(v);provenance.append(dict(source=i,old=hex(w),new=hex(v)))
        if refs.get(4*i):outrefs[4*j]=refs[4*i]
    assert len(result)==126;return struct.pack('>126I',*result),outrefs,provenance
def main():
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());obj=p.R/report['raw_object'];blob,refs=p.payload(obj,p.FN);normal,bindings,provenance=normalize(blob,refs)
    assert tuple(p.bound_blob(normal,bindings,p.SYMBOLS))==struct.unpack('>126I',(p.O/'original-target.bin').read_bytes())
    row=dict(candidate=LABEL,raw_words=125,retail_words=126,frame=40,pure_shift_insertions=1,omissions=0,register_role_changes_in_alpha_calculation_only=True,branches_retargeted_from_original_C_edges=True,else_arm_starts_at_relocated_shift=True,normalized_words=list(struct.unpack('>126I',normal)),normalized_relocations=bindings,provenance=provenance,source_sha256=report['source_sha256'],source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('normalized_words','normalized_relocations','provenance')}),flush=True)
if __name__=='__main__':main()
