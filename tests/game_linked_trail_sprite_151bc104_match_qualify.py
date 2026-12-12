from tools.experiments.game_linked_trail_sprite_151bc104_match import *
from tools.tests.game_linked_trail_sprite_151bc104_match_normalization import derive,static_proof
import io
def main():
    raw,refs=payload(O/'candidate-v32-owner.o',FN);normal,nrefs,order=derive(raw,refs);proof=static_proof(raw,normal,order)
    assert(normal,nrefs)==payload(O/'original-v33.o',FN)
    assert struct.pack('>155I',*bound_blob(normal,nrefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();append=(O/'guard-additions-v33.csv').read_bytes()
    assert(O/'selected-guards-v33.csv').read_bytes()==before+append and FN.encode()not in before
    columns=next(csv.reader(io.StringIO(before.decode())));rows=list(csv.DictReader(io.StringIO(append.decode()),fieldnames=columns))
    changed={i for i in range(155)if raw[i*4:i*4+4]!=normal[i*4:i*4+4]}
    assert len(rows)==52 and {int(r['offset'],0)//4 for r in rows}==changed
    for r in rows:
        at=int(r['offset'],0);assert r['filename']==OWNER and r['function']==FN and r['omit']=='false'
        assert int(r['expected'],0)==struct.unpack_from('>I',raw,at)[0]and int(r['replacement'],0)==struct.unpack_from('>I',normal,at)[0]
        assert r['expected_relocations']==r['replacement_relocations']=='-'and at not in refs
    controls=0
    for bad,br in((bytes([raw[0]^1])+raw[1:],refs),(raw,{**refs,24:[('R_MIPS_HI16','D_8008FD8C')]})):
        try:derive(bad,br)
        except AssertionError:controls+=1
        else:raise AssertionError('Stale input accepted')
    (O/'derived-v33.bin').write_bytes(normal);(O/'derived-v33-relocations.json').write_text(json.dumps({str(k):v for k,v in nrefs.items()},indent=2)+'\n')
    row=dict(passed=True,words=155,frame=224,direct_words=103,checked_guards=52,proof=proof,effective_raw_word_and_binding_controls=controls,source_installed=False,new_matching_credit=0)
    for n in('normalization-v33.json','selection-v32.json'):(O/n).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)
if __name__=='__main__':main()
