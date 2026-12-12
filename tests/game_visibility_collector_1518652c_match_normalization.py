"""Materialize only the sealed structural schedule, two phi additions and proved allocations."""
from tools.tests.game_visibility_collector_1518652c_match_allocation import *
import io
def main():
    dest=O/'normalization-v30.json';assert not dest.exists()
    for n in('selection-v28','allocation-proof-v26','proof-controls-v27'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    raw,rawrefs=payload(O/'candidate-v28-owner.o',FN)
    rows,refs,_=build();retail,origrefs=reference();proof=prove(tuple(r['word']for r in rows),retail,refs,origrefs);normal=(O/'derived-v26.bin').read_bytes();words=struct.unpack('>154I',normal);old=struct.unpack('>152I',raw)
    original=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(original.decode())));previous=list(csv.DictReader(io.StringIO(original.decode())));assert not any(r['filename']==OWNER and r['function']==FN for r in previous)
    note='Normalize proved visibility collector phi, cursor schedule and register allocation';out=[];cursor=0
    def spec(v):return ';'.join(kind+':'+name for kind,name in v)or'-'
    for index,item in enumerate(rows):
        nr=refs.get(4*index,[])
        if item['raw_index']is None:
            assert item['id'].startswith('short-token-phi')and out and out[-1]['offset']==f'0x{(cursor-1)*4:03X}'
            out[-1]['insert_after']=f'0x{words[index]:08X}';out[-1]['insert_after_relocations']=spec(nr);continue
        expected=old[cursor];er=rawrefs.get(4*cursor,[]);insert_next=index+1<len(rows)and rows[index+1]['raw_index']is None
        if expected!=words[index]or er!=nr or insert_next:
            out.append(dict(filename=OWNER,function=FN,offset=f'0x{cursor*4:03X}',expected=f'0x{expected:08X}',replacement=f'0x{words[index]:08X}',expected_relocations=spec(er),replacement_relocations=spec(nr),note=note,insert_after='',insert_after_relocations='',omit='false'))
        cursor+=1
    assert cursor==152 and sum(bool(r['insert_after'])for r in out)==2
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=columns,lineterminator='\n');writer.writerows(out);addition=stream.getvalue().encode();assert addition==(ARTIFACTS/'guard-additions-v30.csv').read_bytes() and original+addition==(ARTIFACTS/'selected-guards-v30.csv').read_bytes();(O/'guard-additions-v30.csv').write_bytes(addition);(O/'selected-guards-v30.csv').write_bytes(original+addition)
    # Independently replay the exact per-raw-offset CSV stream.
    patches={int(r['offset'],0)//4:r for r in out};emitted=[];rrefs={}
    for i,w in enumerate(old):
        p=patches.get(i);rr=rawrefs.get(4*i,[])
        if p:
            assert w==int(p['expected'],0)and spec(rr)==p['expected_relocations'];w=int(p['replacement'],0);rr=[]if p['replacement_relocations']=='-'else[tuple(v.split(':',1))for v in p['replacement_relocations'].split(';')]
        if rr:rrefs[4*len(emitted)]=rr
        emitted.append(w)
        if p and p['insert_after']:
            assert p['insert_after_relocations']=='-';emitted.append(int(p['insert_after'],0))
    assert struct.pack('>154I',*emitted)==normal and rrefs==refs==origrefs
    result=dict(passed=True,raw_words=152,raw_frame=880,retail_words=154,semantic_phi_insertions=2,omissions=0,guard_rows=len(out),literal_raw_word_matches=sum(a==b for a,b in zip(old,words)),structural_aligned_word_matches=78,proved_register_field_rewrites=76,static_CFG_proof=proof,complete_original_CSV_prefix_unchanged=True,previous_owner_guard_rows=sum(r['filename']==OWNER for r in previous),materialized_stream_equals_independent_original_bytes_and_bindings=True,no_placeholder_or_assembly_body_replacement=True,source_SHA256=sha(O/'candidate-v28.c'),raw_SHA256=sha(O/'candidate-v28-owner.o'),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='static_CFG_proof'}),flush=True)
if __name__=='__main__':main()
