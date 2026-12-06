"""Derive six relocated address words and undo a proved loop delay-slot copy."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
import copy,shutil
WEIGHT,TOTAL,DELTA='D_800A2504','D_800A251C',24
SELECTED='candidate-v10-named-state'

def original():
    obj=O/'original-qualified-v11.o'
    if not obj.exists():
        src=O/'original-qualified-v11.s';assert not src.exists()
        src.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
        (O/'original-qualified-v11-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    b,r=payload(obj,FN);assert struct.pack('>227I',*bound_blob(b,r,SYMBOLS))==(O/'original-target.bin').read_bytes()
    return obj

def normalize(blob,refs):
    w=list(struct.unpack('>227I',blob));r=copy.deepcopy(refs)
    assert w[0]==0x27bdfef0 and w[-1]==0x27bd0110
    assert w[47:54]==[0x3c010000,0xc4260000,0x3c010000,0xc4240000,0x46003082,0x3c0f0000,0x25e20000]
    for i,kind,name in ((47,'R_MIPS_HI16',TOTAL),(48,'R_MIPS_LO16',TOTAL),(49,'R_MIPS_HI16',WEIGHT),(50,'R_MIPS_LO16',WEIGHT),(52,'R_MIPS_HI16',WEIGHT),(53,'R_MIPS_LO16',WEIGHT)):
        assert r[4*i]==[(kind,name)],(i,r.get(4*i))
    assert w[41]==w[186]==0x02802025 and w[185]==0x4503ff70
    assert not refs.get(185*4) and not refs.get(186*4)
    # Six-word address group has unique instruction provenance, with no FP operand rewrite.
    sources=list(range(227));sources[47:53]=[49,47,48,50,52,51]
    assert len(set(sources))==227
    out=[w[i] for i in sources]
    out[47]=(out[47]&~(31<<16))|(3<<16)
    out[48]=(9<<26)|(3<<21)|(3<<16)
    out[49]=(out[49]&0xfc1f0000)|(3<<21)|DELTA
    out[50]=(out[50]&0xfc1f0000)|(3<<21)
    for i in range(47,54): r.pop(4*i,None)
    r.update({47*4:[('R_MIPS_HI16',WEIGHT)],48*4:[('R_MIPS_LO16',WEIGHT)],51*4:[('R_MIPS_HI16',WEIGHT)],53*4:[('R_MIPS_LO16',WEIGHT)]})
    # Raw BC1TL jumps over the common entry move and executes its copied delay
    # instruction only on the taken path. Retail BC1T/NOP returns to that move.
    assert 185+1+((w[185]&65535)-65536)==42
    out[185]=(w[185]&~((31<<16)|65535))|(1<<16)|((41-(185+1))&65535)
    out[186]=0
    provenance=[dict(output=j,source=i,derivation='relocated address-pair fusion' if 47<=j<=50 else 'independent LUI schedule' if j in (51,52) else 'inverse conditional delay-slot copy; common entry word41 retains the move role' if j in (185,186) else 'unchanged') for j,i in enumerate(sources)]
    return struct.pack('>227I',*out),r,provenance

def main():
    selected=O/(SELECTED+'-make/src/game/generated_1368C0.c.o.compact')
    b,r=payload(selected,FN);normal,nrefs,provenance=normalize(b,r)
    assert (normal,nrefs)==payload(original(),FN)
    from tools.tests.game_owner_matrix_emitter_15109fb8_proof import certify
    proof=certify(b,r,normal,nrefs)
    for dst,src in (('selected-source-v11.c',O/(SELECTED+'-source.c')),('selected-owner-v11.o',selected)):
        assert not (O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,raw_words=227,retail_words=227,frame=272,direct_words=219,guards=8,
             target_insertions=0,target_slot_omissions=0,raw_relocation_sites=len(r),normalized_relocation_sites=len(nrefs),
             six_word_address_group_has_unique_provenance=True,two_word_closed_CFG_delay_copy_fold=True,
             no_FP_commutation_or_arithmetic_rewrite=True,source_installed=False,matching_credit=0,provenance=provenance)
    (O/'normalization-recipe-v11.json').write_text(json.dumps(row,indent=2)+'\n')
    (O/'closed-proof-v11.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps({k:v for k,v in row.items() if k!='provenance'}),flush=True);print(json.dumps(proof),flush=True)

if __name__=='__main__': main()
