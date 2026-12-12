"""Fresh whole-routine proof and effective defects before 45 leaf-only guards."""
from tools.tests.game_plane_slope_solver_1510e388_match_proof import *
def main():
    dest=O/'normalization-v13.json';assert not dest.exists()
    source=json.loads((O/'selection-v9.json').read_bytes());assert source['passed']and sha(O/'candidate-v9.c')==source['source_SHA256']and sha(O/'candidate-v9-owner.o')==source['raw_SHA256']
    rb,rr=payload(O/'candidate-v9-owner.o',FN);ob,orr=payload(O/'original-reference-v10.o',FN);assert not rr and not orr and ob==(O/'original-target.bin').read_bytes()
    raw=struct.unpack('>171I',rb);truth=struct.unpack('>171I',ob);positive=compare(raw,truth);assert positive['paths']==562 and len(positive['raw_visited'])==len(positive['retail_visited'])==171
    mutants=[]
    def changed(label,word,delta,occurrence=None):
        hits=[i for i,w in enumerate(raw)if w==word];assert len(hits)==1 if occurrence is None else len(hits)>occurrence,(label,hits)
        bad=list(raw);bad[hits[0 if occurrence is None else occurrence]]^=delta;mutants.append((label,bad))
    changed('packed-coordinate-field',0x852E0000,2)
    changed('indirect-coordinate-field',0x85390000,2)
    changed('shared-six-byte-stride-and-retry-limit',0x24060006,2)
    changed('sixth-attempt-failure-sentinel',0x00E02825,0x00E00000)
    changed('NULL-output-store-offset',0xE5D80000,4,0)
    changed('signed-halfword-became-unsigned',0x852E0000,0x10000000)
    changed('packed-input-precedence',0x12000026,1<<21)
    changed('success-first-output-home',0x8FB80030,4)
    changed('saved-F24-restore-home',0xD7B80010,8)
    changed('frame-size',0x27BDFFD8,8)
    indices=[i for i,w in enumerate(raw)if w>>26==17 and w>>21&31==16 and w&63==1 and w>>6&31==10];assert len(indices)==1
    bad=list(raw);at=indices[0];w=bad[at];fs,ft=w>>11&31,w>>16&31;assert fs!=ft;bad[at]=(w&~((31<<11)|(31<<16)))|(fs<<16)|(ft<<11);mutants.append(('denominator-sign',bad))
    changed('numerator-component',0x46027102,14<<11)
    changed('first-component-divisor',0x460E3203,14<<16)
    changed('success-return-value',0x24020001,1)
    rejected=[]
    for label,words in mutants:
        try:compare(tuple(words),truth)
        except(AssertionError,KeyError,TypeError):rejected.append(label)
        else:raise AssertionError(('Ineffective semantic control',label))
    assert len(rejected)==14
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));existing=list(csv.DictReader(io.StringIO(before.decode())));assert len([r for r in existing if r['filename']==OWNER])==124 and not any(r['filename']==OWNER and r['function']==FN for r in existing)
    rows=[]
    for i,(a,b)in enumerate(zip(raw,truth)):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize whole-routine proved plane solver coordinate temporaries and independent integer/FP schedule',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==45
    assert ob==(ARTIFACTS/'derived-v13.bin').read_bytes()
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=columns,lineterminator='\n').writerows(rows);addition=out.getvalue().encode();assert before.endswith(b'\n')
    (O/'guard-additions-v13.csv').write_bytes(addition);(O/'selected-guards-v13.csv').write_bytes(before+addition);(O/'derived-v13.bin').write_bytes(ob);(O/'derived-v13-relocations.json').write_text('{}\n')
    row=dict(passed=True,fresh_all_path_proof=positive,source_SHA256=sha(O/'candidate-v9.c'),raw_SHA256=sha(O/'candidate-v9-owner.o'),guard_rows=45,direct_words=126,body_words=171,frame=40,effective_semantic_controls=rejected,prior_owner_guards=124,all_prior_manifest_bytes_unchanged_prefix=True,retired_rows=0,insertions=0,omissions=0,alignment_words=0,source_installed=False,matching_credit=0,scope=__doc__)
    row.update(symbolic_helper_SHA256=sha(TOOLROOT/'tests/game_plane_slope_solver_1510e388_match_proof.py'),physical_o32_FPR_pair_word_order_corrected=True,prior_abstract_private_pair_order_probe_retained=True)
    assert (O/'selected-guards-v13.csv').read_bytes()==(ARTIFACTS/'selected-guards-v13.csv').read_bytes()
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='fresh_all_path_proof'}),flush=True)
if __name__=='__main__':main()
