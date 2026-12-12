from tools.experiments.game_textured_quad_factory_150e1ab0_match import *
from tools.tests.game_textured_quad_factory_150e1ab0_match_normalization import derive,static_proof
import io
def main():
    raw,refs=payload(O/'candidate-v16-owner.o',FN);normal,nrefs,order=derive(raw,refs);proof=static_proof(raw,normal,order)
    assert(normal,nrefs)==payload(O/'original-v12.o',FN)
    assert struct.pack('>153I',*bound_blob(normal,nrefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();append=(O/'guard-additions-v12.csv').read_bytes()
    assert(O/'selected-guards-v12.csv').read_bytes()==before+append and FN.encode()not in before
    columns=next(csv.reader(io.StringIO(before.decode())));rows=list(csv.DictReader(io.StringIO(append.decode()),fieldnames=columns))
    changed={i for i in range(153)if raw[i*4:i*4+4]!=normal[i*4:i*4+4]}
    assert len(rows)==10 and {int(r['offset'],0)//4 for r in rows}==changed
    for r in rows:
        at=int(r['offset'],0);assert r['filename']==OWNER and r['function']==FN and r['omit']=='false'
        assert int(r['expected'],0)==struct.unpack_from('>I',raw,at)[0]and int(r['replacement'],0)==struct.unpack_from('>I',normal,at)[0]
        assert r['expected_relocations']==r['replacement_relocations']=='-'and at not in refs
    controls=0
    for bad,br in((bytes([raw[0]^1])+raw[1:],refs),(raw,{**refs,56:[('R_MIPS_26','func_15167A69')]})):
        try:derive(bad,br)
        except AssertionError:controls+=1
        else:raise AssertionError('Stale input accepted')
    (O/'derived-v12.bin').write_bytes(normal);(O/'derived-v12-relocations.json').write_text(json.dumps({str(k):v for k,v in nrefs.items()},indent=2)+'\n')
    row=dict(passed=True,words=153,frame=72,direct_words=143,checked_guards=10,proof=proof,effective_raw_word_and_binding_controls=controls,source_installed=False,new_matching_credit=0)
    for n in('normalization-v12.json','selection-v16.json'):(O/n).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)
if __name__=='__main__':main()
