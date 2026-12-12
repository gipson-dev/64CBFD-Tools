"""Reject semantic mutants before deriving relocation-aware full-window guards."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_proof import *

def main():
    dest=O/'normalization-v15.json';assert not dest.exists()
    prior=json.loads((O/'proof-v8.json').read_bytes());assert prior['passed']
    rb,rr=payload(O/'candidate-v13-owner.o',FN);ob,orr=payload(O/'original-reference-v8.o',FN)
    unbound=struct.unpack('>154I',rb);raw=tuple(bound_blob(rb,rr,SYMBOLS));truth=tuple(bound_blob(ob,orr,SYMBOLS));mutants=[]
    selected=json.loads((O/'selection-v14.json').read_bytes());assert sha(O/'candidate-v13.c')==selected['source_SHA256'] and sha(O/'candidate-v13-owner.o')==selected['raw_SHA256']
    assert hashlib.sha256((O/'original-target.bin').read_bytes()).hexdigest()==json.loads((O/'selection-v4.json').read_bytes())['original_SHA256']
    assert struct.pack('>154I',*truth)==(O/'original-target.bin').read_bytes()
    fresh=[]
    for bias in(0,0x10010,0x7FF0,0x18010):
        syms=dict(SYMBOLS,**{n:(SYMBOLS[n]+bias)&0xFFFFFFFF for n in ('D_800BE9C0','D_800DD1B4','D_800DD1C6','D_80091770')})
        fresh.append(compare(tuple(bound_blob(rb,rr,syms)),tuple(bound_blob(ob,orr,syms))))
    assert fresh==prior['placements']

    def changed(label,word,delta):
        hits=[i for i,w in enumerate(unbound)if w==word];assert len(hits)==1,(label,hits)
        bad=list(raw);bad[hits[0]]^=delta;mutants.append((label,bad))
    for row in [('wrong-active-byte',0x922E0123,1),('wrong-matrix-X-field',0x8E250114,4),('wrong-matrix-Z-field',0x8E26011C,4),('wrong-resource-priority',0x2406003E,1),('wrong-opacity-byte',0x92260122,1),('wrong-signed-view-home',0x87A50032,2),('wrong-record-alpha-byte',0x904B008A,1),('wrong-primitive-color-lod',0x35290100,1),('wrong-vertex-count',0x358C4008,0x2000),('wrong-first-triangle-order',0x37180204,0x600),('wrong-second-triangle-order',0x37390406,0x200),('wrong-private-opacity-home',0xAFA60024,4),('wrong-saved-RA-home',0x8FBF001C,4),('wrong-frame',0x27BDFFD8,8)]:changed(*row)
    assert unbound[24:27]==(0xAC590000,0x3C090000,0x91290000)
    bad=list(raw);bad[24:27]=[raw[25],raw[26],raw[24]];mutants.append(('reordered-public-bank-read-before-matrix-header-store',bad))
    rejected=[]
    for label,words in mutants:
        try:compare(tuple(words),truth)
        except(AssertionError,KeyError,TypeError):rejected.append(label)
        else:raise AssertionError(('Ineffective semantic control',label))
    assert len(rejected)==15
    fields=next(csv.reader(io.StringIO((B/'conker/retail_word_patches.us.csv').read_text())))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(before.decode())))
    assert len([r for r in existing if r['filename']==OWNER])==8
    assert not any(r['filename']==OWNER and r['function']==FN for r in existing)
    encode=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
    original=struct.unpack('>154I',ob);rows=[]
    for i,(a,b)in enumerate(zip(unbound,original)):
        ar,br=rr.get(4*i,[]),orr.get(4*i,[])
        if a!=b or ar!=br:
            rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize whole-routine proved quad renderer address materialization, temporaries, private spills and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);added=out.getvalue().encode()
    assert before.endswith(b'\n')
    assert added==(ARTIFACTS/'guard-additions-v15.csv').read_bytes() and before+added==(ARTIFACTS/'selected-guards-v15.csv').read_bytes();(O/'guard-additions-v15.csv').write_bytes(added);(O/'selected-guards-v15.csv').write_bytes(before+added)
    (O/'derived-v15.bin').write_bytes(ob);(O/'derived-v15-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    placements=[dict(paths=r['paths'],raw_reachable_words=len(r['raw_visited']),retail_reachable_words=len(r['retail_visited']),raw_unreachable=sorted(set(range(154))-set(r['raw_visited'])),retail_unreachable=sorted(set(range(154))-set(r['retail_visited'])))for r in prior['placements']]
    assert all(r['raw_reachable_words']==r['retail_reachable_words']==153 for r in placements)
    result=dict(passed=True,whole_raw_vs_retail_proof_freshly_recomputed_at_all4_placements=True,source_SHA256=sha(O/'candidate-v13.c'),raw_object_SHA256=sha(O/'candidate-v13-owner.o'),original_object_SHA256=sha(O/'original-reference-v8.o'),placements=placements,effective_semantic_controls=rejected,guard_rows=len(rows),body_words=154,frame=40,direct_bound_same_slot_words=sum(a==b for a,b in zip(raw,truth)),all_previous_guard_bytes_unchanged_prefix=True,previous_owner_guards=8,retired_rows=0,insertions=0,omissions=0,unreachable_original_duplicate_owner_load_retained=True,source_installed=False,matching_credit=0,scope=__doc__)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
