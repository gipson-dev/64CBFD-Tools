"""Expand one coalesced state-pointer reload/copy; transport branch/relocation sites."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_linked_timer_150dfefc_match as p
LABEL='selected';SOURCES=[*range(193),None,*range(193,240)]
def normalize(blob,refs):
    raw=struct.unpack('>240I',blob);assert raw[0]==0x27bdff50 and raw[-1]==0x27bd00b0
    assert raw[189]==0x8fa20078 and raw[192]==0xa4480008
    copy=((14<<21)|(2<<11)|37);out=[copy if s is None else raw[s] for s in SOURCES]
    out[189]=(out[189]&~0x1f0000)|(14<<16)
    out[192]=(out[192]&~0x3e00000)|(14<<21)
    for i,shift,reg in ((137,11,19),(141,11,18),(146,21,18),(158,21,19)):
        out[i]=(out[i]&~(31<<shift))|(reg<<shift)
    physical={s:i for i,s in enumerate(SOURCES) if s is not None};why={189:'state-pointer-reload-to-retail-temporary',192:'store-through-reloaded-state-temporary',193:'state-pointer-phi-copy-expanded-from-coalesced-raw-reload'}
    for i in (137,141,146,158):why[i]='closed-first-and-third-burst-RNG-register-cycle'
    for i,s in enumerate(SOURCES):
        if s is None:continue
        w=raw[s];op=w>>26
        if op in (1,4,5,6,7,20,21,22,23):
            target=s+1+(((w&65535)^32768)-32768);assert target in physical
            out[i]=(out[i]&0xffff0000)|((physical[target]-i-1)&65535);why[i]='derived-branch-successor'
    nrefs={4*physical[off//4]:r for off,r in refs.items()};assert len(nrefs)==len(refs)==22
    prov=[dict(output=i,source=s,raw=None if s is None else hex(raw[s]),normalized=hex(out[i]),derivation=why.get(i,'transported-unchanged')) for i,s in enumerate(SOURCES)]
    return struct.pack('>241I',*out),nrefs,prov
def original():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    source,obj=p.O/'original-qualified.s',p.O/'original-qualified.o'
    if obj.exists():assert source.read_text()==text
    else:
        assert not source.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/'original-qualified-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    blob,refs=p.payload(obj,p.FN);assert struct.pack('>241I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes();return obj
def main():
    obj=original();row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);out,nrefs,prov=normalize(blob,refs);truth,orefs=p.payload(obj,p.FN)
    diffs=[dict(index=i,derived=hex(a),original=hex(b)) for i,(a,b) in enumerate(zip(struct.unpack('>241I',out),struct.unpack('>241I',truth))) if a!=b]
    (p.O/'normalization-differences.json').write_text(json.dumps(diffs,indent=2)+'\n');assert not diffs,diffs;assert nrefs==orefs,(nrefs,orefs)
    result=dict(raw_words=240,retail_words=241,frame=176,inserted_original_words=[193],omitted_raw_words=[],all_raw_words_have_one_provenance=True,all_relocations_transported=True,source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='provenance'}),flush=True)
if __name__=='__main__':main()
