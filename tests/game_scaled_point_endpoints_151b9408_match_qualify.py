from tools.experiments.game_scaled_point_endpoints_151b9408_match import *
from tools.tests.game_scaled_point_endpoints_151b9408_match_normalization import derive
import io
def main():
    raw,refs=payload(O/'candidate-v17-owner.o',FN);normal,nrefs,order=derive(raw,refs)
    truth,trefs=payload(O/'original-v11.o',FN);assert (normal,nrefs)==(truth,trefs)
    assert struct.pack('>150I',*bound_blob(normal,nrefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    a,b=struct.unpack('>150I',raw),struct.unpack('>150I',normal)
    floating_words=lambda ws:[w for w in ws if w>>26==17 and(w>>21&31)in(16,17,20,21)]
    assert floating_words(a)==floating_words(b)and a[:5]==b[:5]and a[144:]==b[144:]
    # Neither the owner nor the component base is redefined after its capture.
    for i,w in enumerate(a[73:144],73):
        op=w>>26
        if op in(9,15,33,35):writes={w>>16&31}
        elif op==17:writes={w>>16&31}if(w>>21&31)==0 else set()
        elif op==0:writes={w>>11&31}if w&63 in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43)else set()
        else:assert op in(20,41,49,57),(i,op);writes=set()
        assert not({3,16}&writes),(i,writes)
    for root in(0,1,4,0x7ff0,0x8000,0xffff,0x10000000,0x7fffffe0,0x7fffffff,0x80000000,0x80010000,0xffffffd0,0xffffffe0,0xfffffff0,0xfffffffc,0xffffffff):
        assert(root+0x1c)&0xffffffff==(((root+0x18)&0xffffffff)+4)&0xffffffff
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();append=(O/'guard-additions-v11.csv').read_bytes()
    assert (O/'selected-guards-v11.csv').read_bytes()==before+append and FN.encode()not in before
    columns=next(csv.reader(io.StringIO(before.decode())));rows=list(csv.DictReader(io.StringIO(append.decode()),fieldnames=columns))
    expected={i for i in range(150)if raw[i*4:i*4+4]!=normal[i*4:i*4+4]or refs.get(i*4,[])!=nrefs.get(i*4,[])}
    spec=lambda value:';'.join(kind+':'+name for kind,name in value)or'-'
    assert len(rows)==17 and {int(row['offset'],0)//4 for row in rows}==expected
    for row in rows:
        at=int(row['offset'],0);assert row['filename']==OWNER and row['function']==FN and row['omit']=='false'
        assert int(row['expected'],0)==struct.unpack_from('>I',raw,at)[0]and int(row['replacement'],0)==struct.unpack_from('>I',normal,at)[0]
        assert row['expected_relocations']==spec(refs.get(at,[]))and row['replacement_relocations']==spec(nrefs.get(at,[]))
    bad=bytearray(raw);bad[0]^=1
    try:derive(bytes(bad),refs)
    except AssertionError:pass
    else:raise AssertionError('Raw fingerprint control did not fire')
    (O/'derived-v11.bin').write_bytes(normal);(O/'derived-v11-relocations.json').write_text(json.dumps({str(k):v for k,v in nrefs.items()},indent=2)+'\n')
    row=dict(passed=True,words=150,frame=168,direct_words=133,checked_guards=17,all_named_bindings_and_expected_replacement_words_derived=True,all_35_FP_operations_and_all_stack_locations_fixed=True,one_affine_address_rewrite_and_two_independent_words=True,no_insertions_or_omissions=True,raw_fingerprint_negative_control_effective=True,matching_credit=0)
    for name in('normalization-v11.json','selection-v17.json'):(O/name).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)
if __name__=='__main__':main()
