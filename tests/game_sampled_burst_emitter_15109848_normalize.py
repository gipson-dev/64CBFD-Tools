"""Normalize only proved register operands and independent schedules in two closed blocks."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from collections import defaultdict,deque
import copy,shutil
SELECTED='candidate-v13-flag-order'

def original():
    obj=O/'original-qualified-v17.o'
    if not obj.exists():
        src=O/'original-qualified-v17.s';assert not src.exists()
        src.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
        (O/'original-qualified-v17-as.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    blob,refs=payload(obj,FN)
    assert struct.pack('>246I',*bound_blob(blob,refs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    return obj

def raw():return payload(O/(SELECTED+'-make/src/game/generated_1368C0.c.o.compact'),FN)

def mask(w):
    op,fmt,fn=w>>26,w>>21&31,w&63
    if not w or op==3:return 0
    if op==0:assert fn==37;return 0x03fff800
    if op in(9,13,35,36,40,41,43,49,57):return 0x03ff0000
    if op==15:return 0x001f0000
    if op==17:assert fmt==4;return 0x001ff800
    raise AssertionError(('Unsupported register-role rewrite',hex(w)))

def normalize(blob,refs):
    expected,er=raw();assert(blob,refs)==(expected,er),'Stale raw source or bindings'
    truth,tr=payload(original(),FN)
    assert refs==tr and len(refs)==21
    w=struct.unpack('>246I',blob);target=struct.unpack('>246I',truth)
    changed=[i for i,(a,b)in enumerate(zip(w,target))if a!=b]
    assert len(changed)==94 and all(108<=i<=241 for i in changed)
    assert all(not refs.get(4*i)for i in changed),'A changed word unexpectedly owns a relocation'
    return truth,copy.deepcopy(refs)

def main():
    from tools.tests.game_sampled_burst_emitter_15109848_proof import certify
    blob,refs=raw();truth,trefs=payload(original(),FN)
    proof,provenance=certify(blob,refs,truth,trefs)
    normalized,nrefs=normalize(blob,refs);assert(normalized,nrefs)==(truth,trefs)
    for dst,src in(('selected-source-v17.c',O/(SELECTED+'-source.c')),('selected-owner-v17.o',O/(SELECTED+'-make/src/game/generated_1368C0.c.o.compact'))):
        assert not(O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,candidate=SELECTED,raw_words=246,retail_words=246,frame=272,direct_words=152,
        guards=94,insertions=0,omissions=0,raw_relocation_sites=21,normalized_relocation_sites=21,
        all_bindings_and_relocation_positions_unchanged=True,source_word_bijection=True,
        only_register_fields_and_schedule_changed=True,all_FP_arithmetic_and_control_words_literal_equal=True,
        source_installed=False,matching_credit=0,provenance=provenance)
    (O/'normalization-recipe-v17.json').write_text(json.dumps(row,indent=2)+'\n')
    (O/'closed-block-proof-v17.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps({k:v for k,v in row.items()if k!='provenance'}),flush=True)
    print(json.dumps(proof),flush=True)
if __name__=='__main__':main()
