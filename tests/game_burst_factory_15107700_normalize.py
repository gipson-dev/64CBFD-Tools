"""A closed instruction permutation and derived branch-successor transport."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_burst_factory_15107700_match as p
SOURCES=[*range(13),14,15,16,17,18,*range(19,29),48,*range(30,48),13,29,50,51,52,49,55,54,53,*range(56,121)]
assert len(SOURCES)==121 and set(SOURCES)==set(range(121))
def normalize(blob,refs):
    raw=struct.unpack('>121I',blob);assert raw[0]==0x27bdfee0 and raw[-3]==0x27bd0120
    out=[raw[s] for s in SOURCES];physical={s:i for i,s in enumerate(SOURCES)};derivations=[]
    for i,s in enumerate(SOURCES):
        w=raw[s]
        if w>>26 in (1,4,5,6,7,20,21,22,23):
            target=s+1+(((w&65535)^32768)-32768);assert target in physical;out[i]=(w&0xffff0000)|((physical[target]-i-1)&65535)
        derivations.append(dict(output=i,source=s,raw=hex(w),normalized=hex(out[i]),derivation='derived-branch-successor' if w>>26 in (1,4,5,6,7,20,21,22,23) else 'closed-independent-initialization-schedule' if s!=i else 'transported-unchanged'))
    nrefs={4*physical[o//4]:r for o,r in refs.items()};assert len(nrefs)==len(refs)==5
    return struct.pack('>121I',*out),nrefs,derivations
def original():
    source,obj=p.O/'original-qualified.s',p.O/'original-qualified.o';text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    if obj.exists():assert source.read_text()==text
    else:
        assert not source.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/'original-qualified-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    blob,refs=p.payload(obj,p.FN);assert struct.pack('>121I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes();return obj
def main():
    row=json.loads((p.O/'selected-report.json').read_bytes());raw=p.R/row['raw_object'];out,refs,prov=normalize(*p.payload(raw,p.FN));assert (out,refs)==p.payload(original(),p.FN)
    result=dict(raw_words=121,retail_words=121,frame=288,all_raw_words_have_one_provenance=True,insertions=0,omissions=0,only_word_multiset_difference_is_derived_branch_displacement=True,all_five_relocations_transported=True,changed_same_index_words=sum(i!=s or struct.unpack_from('>I',p.payload(raw,p.FN)[0],4*s)[0]!=int(prov[i]['normalized'],16) for i,s in enumerate(SOURCES)),source_installed=False,matching_credit=0,provenance=prov)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='provenance'}),flush=True)
if __name__=='__main__':main()
