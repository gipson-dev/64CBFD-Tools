from tools.experiments.game_path_history_wave_151cf120_match import *
from tools.tests.game_path_history_wave_151cf120_match_normalization import derive,static_proof
import io
def main():
    raw,refs=payload(O/'candidate-v26-owner.o',FN);normal,nrefs,order=derive(raw,refs);proof=static_proof(raw,normal,order,refs,nrefs)
    assert(normal,nrefs)==payload(O/'original-v34.o',FN)
    assert struct.pack('>152I',*bound_blob(normal,nrefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();append=(O/'guard-additions-v34.csv').read_bytes()
    assert(O/'selected-guards-v34.csv').read_bytes()==before+append and FN.encode()not in before
    columns=next(csv.reader(io.StringIO(before.decode())));rows=list(csv.DictReader(io.StringIO(append.decode()),fieldnames=columns))
    changed={i for i in range(152)if raw[i*4:i*4+4]!=normal[i*4:i*4+4]or refs.get(i*4,[])!=nrefs.get(i*4,[])}
    spec=lambda v:';'.join(kind+':'+name for kind,name in v)or'-'
    assert len(rows)==67 and {int(r['offset'],0)//4 for r in rows}==changed
    for r in rows:
        at=int(r['offset'],0);assert r['filename']==OWNER and r['function']==FN and r['omit']=='false'
        assert int(r['expected'],0)==struct.unpack_from('>I',raw,at)[0]and int(r['replacement'],0)==struct.unpack_from('>I',normal,at)[0]
        assert r['expected_relocations']==spec(refs.get(at,[]))and r['replacement_relocations']==spec(nrefs.get(at,[]))
    bad=bytearray(raw);bad[0]^=1
    try:derive(bytes(bad),refs)
    except AssertionError:pass
    else:raise AssertionError('Bad raw-word fingerprint accepted')
    wrong=dict(refs);wrong[102*4]=[('R_MIPS_HI16','D_800AB018')]
    try:derive(raw,wrong)
    except AssertionError:pass
    else:raise AssertionError('Bad raw binding accepted')
    (O/'derived-v34.bin').write_bytes(normal);(O/'derived-v34-relocations.json').write_text(json.dumps({str(k):v for k,v in nrefs.items()},indent=2)+'\n')
    row=dict(passed=True,words=152,frame=96,direct_words=85,checked_guards=67,proof=proof,effective_raw_word_and_binding_controls=2,source_installed=False,new_matching_credit=0)
    for n in('normalization-v34.json','selection-v26.json'):(O/n).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)
if __name__=='__main__':main()
