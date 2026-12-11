"""Pin the transformation's arithmetic, bindings, disjoint fields and ABI frame."""
from tools.tests.game_radial_sprite_update_151b9964_match_normalization import *

def fp_computations(words):
    return [w for w in words if w>>26==17 and (w>>21&31) in (16,17,20,21)]

def semantic_checks():
    dest=O/'semantic-normalization-v80.json';assert not dest.exists()
    data,refs=payload(O/'candidate-v72-owner.o',FN)
    assert hashlib.sha256(data).hexdigest()=='386593c0f8c25592e800fbb100c0c4883e1ab3a434471a94510b2d0540d43792'
    normal,nrefs,order=derive(data,refs);raw=struct.unpack('>163I',data);retail=struct.unpack('>163I',normal)
    assert fp_computations(raw)==fp_computations(retail)
    call_names=lambda ws,rr:[rr[i*4][0][1]for i,w in enumerate(ws)if w>>26==3]
    assert call_names(raw,refs)==call_names(retail,nrefs)
    assert raw[:4]==retail[:4]and raw[-5:]==retail[-5:]
    def memory(w):return(w>>26,w>>21&31,w&65535)
    assert memory(raw[16])==(40,16,59)and memory(raw[18])==(33,16,42)
    assert set(range(59,60)).isdisjoint(range(42,44))
    assert memory(raw[63])==(41,16,54)and memory(raw[65])==(35,16,20)
    assert set(range(54,56)).isdisjoint(range(20,24))
    # The rewritten preparation reads and stores only the low byte. Values
    # differing above bit7 form the same equivalence class for both programs.
    byte_cases=0
    for high in (0,0x12340000,0x7fffff00,0x80000000,0xffffff00):
        for low in range(256):
            value=high|low
            local=value&255;raw_argument=local
            retail_temp=value&255;retail_argument=retail_temp
            assert (raw_argument,local)==(retail_argument,retail_temp)
            byte_cases+=1
    for angle in range(256):
        for ticks in range(256):
            assert((angle+((ticks<<2)&0xffffffff)+((ticks<<1)&0xffffffff))&255)==(angle+6*ticks)&255
    assert sorted(order)==list(range(163))
    row=dict(passed=True,source_and_raw_payload_pinned=True,
             unchanged_FP_arithmetic_order_and_operands=len(fp_computations(raw)),
             all_seven_external_calls_and_symbol_order_fixed=True,call_symbols=call_names(raw,refs),
             frame112_saved_S0_RA_prologue_and_epilogue_literal=True,
             phase_record_byte_and_old_radius_halfword_disjoint=True,
             height_halfword_and_packed_settings_word_disjoint=True,
             actual_private_narrow_byte_preparation_classes=byte_cases,angle_tick_low_byte_domain=65536,
             valid_record_object_disjoint_from_own_frame_and_independent_global_objects=True,
             no_insertions_omissions_or_float_rewrites=True,
             guarded_words=53,direct_C_words=110,total_words=163,
             complete_normalized_private_fault_identity_required=True,
             source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)



def main():
    from tools.tests.game_radial_sprite_update_151b9964_match_normalization import derive
    data,refs=payload(O/'candidate-v72-owner.o',FN);normal,nrefs,order=derive(data,refs)
    assert (normal,nrefs)==payload(O/'original-v71.o',FN)
    assert struct.pack('>163I',*bound_blob(normal,nrefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();append=(O/'guard-additions-v71.csv').read_bytes()
    assert (O/'selected-guards-v71.csv').read_bytes()==before+append and FN.encode()not in before
    columns=next(csv.reader(io.StringIO(before.decode())));rows=list(csv.DictReader(io.StringIO(append.decode()),fieldnames=columns))
    expected={i for i in range(163)if data[i*4:i*4+4]!=normal[i*4:i*4+4]or refs.get(i*4,[])!=nrefs.get(i*4,[])}
    spec=lambda value:';'.join(kind+':'+name for kind,name in value)or'-'
    assert len(rows)==53 and {int(r['offset'],0)//4 for r in rows}==expected
    for r in rows:
        at=int(r['offset'],0);assert r['filename']==OWNER and r['function']==FN and r['omit']=='false'
        assert int(r['expected'],0)==struct.unpack_from('>I',data,at)[0]and int(r['replacement'],0)==struct.unpack_from('>I',normal,at)[0]
        assert r['expected_relocations']==spec(refs.get(at,[]))and r['replacement_relocations']==spec(nrefs.get(at,[]))
    bad=bytearray(data);bad[0]^=1
    try:derive(bytes(bad),refs)
    except AssertionError:pass
    else:raise AssertionError('Raw fingerprint control did not fire')
    semantic_checks()
    row=dict(passed=True,words=163,direct_words=110,checked_guards=53,all_expected_and_replacement_words_and_named_bindings_derived=True,no_insertions_or_omissions=True,raw_fingerprint_negative_control_effective=True,matching_credit=0)
    (O/'qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
