"""Six guarded words: a closed address-pair fusion, one schedule swap and multiply order."""
from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
import copy,shutil
WEIGHT='D_800A2504';TOTAL='D_800A251C';DELTA=6*4
def original():
    obj=O/'original-qualified-v3.o'
    if not obj.exists():
        source=O/'original-qualified-v3.s';assert not source.exists();source.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/'original-qualified-v3-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    blob,refs=payload(obj,FN);assert struct.pack('>211I',*bound_blob(blob,refs,SYMBOLS))==(O/'original-target.bin').read_bytes();return obj
def normalize(blob,refs):
    w=list(struct.unpack('>211I',blob));r=copy.deepcopy(refs)
    assert w[0]==0x27bdff38 and w[-1]==0x27bd00c8
    assert w[54:61]==[0x3c010000,0xc4280000,0x3c010000,0xc42a0000,0x46080082,0x3c0a0000,0x25420000],list(map(hex,w[54:61]))
    for i,kind,name in((54,'R_MIPS_HI16',TOTAL),(55,'R_MIPS_LO16',TOTAL),(56,'R_MIPS_HI16',WEIGHT),(57,'R_MIPS_LO16',WEIGHT),(59,'R_MIPS_HI16',WEIGHT),(60,'R_MIPS_LO16',WEIGHT)):
        assert r[4*i]==[(kind,name)],(i,r.get(4*i))
    # The four source words form two relocated LUI/LWC1 address pairs.
    # Fuse them through their proved +24 alias into LUI/ADDIU/LWC1/LWC1.
    # Source56 supplies the common HI; source57's LO moves to ADDIU. The
    # source54/55 total pair becomes that ADDIU and the +24 load. No load,
    # arithmetic value, branch, frame operation or instruction is invented.
    sources=list(range(211));sources[54:60]=[56,54,55,57,59,58]
    assert len(set(sources))==211 and set(sources)==set(range(211))
    out=[w[i]for i in sources];out[54]=(out[54]&~(31<<16))|(3<<16)
    out[55]=(9<<26)|(3<<21)|(3<<16) # ADDIU V1,V1,%lo(weight)
    out[56]=(out[56]&0xfc1f0000)|(3<<21)|DELTA
    out[57]=(out[57]&0xfc1f0000)|(3<<21)
    mul=out[59];fs,ft=mul>>11&31,mul>>16&31;out[59]=(mul&~((31<<11)|(31<<16)))|(ft<<11)|(fs<<16)
    for i in range(54,61):r.pop(4*i,None)
    r.update({54*4:[('R_MIPS_HI16',WEIGHT)],55*4:[('R_MIPS_LO16',WEIGHT)],58*4:[('R_MIPS_HI16',WEIGHT)],60*4:[('R_MIPS_LO16',WEIGHT)]})
    provenance=[dict(output=j,source=i,derivation='closed relocated address-pair fusion'if 54<=j<=57 else'finite multiply commutation and independent LUI schedule'if j in(58,59)else'unchanged',raw=f'{w[i]:08X}',normalized=f'{out[j]:08X}')for j,i in enumerate(sources)]
    return struct.pack('>211I',*out),r,provenance
def main():
    selected=O/'candidate-v14-make/src/game/generated_1368C0.c.o.compact';blob,refs=payload(selected,FN);normal,nrefs,provenance=normalize(blob,refs)
    truth,trefs=payload(original(),FN);assert(normal,nrefs)==(truth,trefs)
    for dst,src in(('selected-source-v3.c',O/'candidate-v14-source.c'),('selected-owner-v3.o',selected)):
        assert not(O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,candidate='candidate-v14',raw_words=211,retail_words=211,frame=200,same_index_words=205,guarded_words=6,insertions=0,omissions=0,source_word_bijection=True,source_address_pair_group_rewrite=True,all_non_group_words_literal_equal=True,alias=dict(weight=WEIGHT,total=TOTAL,delta=DELTA),raw_relocation_sites=len(refs),normalized_relocation_sites=len(nrefs),symbolic_block_and_dead_scratch_proof_pending=True,source_installed=False,matching_credit=0,provenance=provenance)
    (O/'normalization-recipe-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='provenance'}),flush=True)
if __name__=='__main__':main()
