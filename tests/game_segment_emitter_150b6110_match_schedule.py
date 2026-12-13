"""Certify the only changed basic block as disjoint private stores."""
from tools.experiments.game_segment_emitter_150b6110_match import *
from collections import Counter

def certificate(raw,truth,refs):
    assert len(raw)==len(truth)==208
    changed=[i for i,(a,b)in enumerate(zip(raw,truth))if a!=b]
    assert changed==list(range(71,84)),changed
    assert all(raw[i]==truth[i]for i in range(208)if i not in changed)
    assert Counter(raw[71:84])==Counter(truth[71:84])
    assert not any(4*i in refs for i in range(71,84))
    assert raw[82:84]==truth[71:73]==(0xE7A0008C,0xE7A00090)
    assert raw[71:82]==truth[73:84]
    writes=[]
    for w in raw[71:84]:
        op,base,reg,off=w>>26,w>>21&31,w>>16&31,w&65535
        assert op in(40,41,43,57)and base==29
        n={40:1,41:2,43:4,57:4}[op];assert off%n==0 and 0x8C<=off<off+n<=0xBC
        span=set(range(off,off+n));assert all(not span&set(r['bytes'])for r in writes)
        writes.append(dict(word='0x%08X'%w,base='unchanged SP',source_register=('F'if op==57 else'GPR')+str(reg),bytes=sorted(span)))
    # No instruction in the window changes any register, loads memory, branches,
    # calls, changes FCSR, or computes a value. Pairwise disjoint writes commute
    # for arbitrary entry register values and existing valid frame bytes.
    return dict(passed=True,identical_outside_window_words=195,window_start=71,window_words=13,actual_movement='two F0 stores from raw indices82,83 to retail indices71,72',same_instruction_multiset=True,all13_store_destinations_pairwise_disjoint=True,all_store_bases_SP_and_sources_unchanged=True,frame_and_all_local_homes_identical=True,no_register_definition_load_branch_call_FP_operation_or_new_effect=True,valid_frame_complete_result_relation=True,raw_private_access_order_and_fault_prefix_identity_not_claimed=True,writes=writes)

def main():
    dest=O/'schedule-v41.json';assert not dest.exists();data,refs=payload(O/'candidate-v28-owner.o',FN);raw=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>208I',(O/'original-target.bin').read_bytes());row=certificate(raw,truth,refs)
    original=list(csv.DictReader((B/'conker/retail_word_patches.us.csv').open()));assert not any(r['function']==FN for r in original)
    rows=[]
    for i in range(71,84):
        rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected='0x%08X'%struct.unpack_from('>I',data,4*i)[0],replacement='0x%08X'%truth[i],expected_relocations='-',replacement_relocations='-',note='Normalize two independent disjoint segment descriptor float stores',insert_after='',insert_after_relocations='',omit='false'))
    p=O/'proposed-retail-word-patches-v41.csv'
    with p.open('w',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=list(original[0]),lineterminator='\n');writer.writeheader();writer.writerows(original+rows)
    (O/'guard-rows-v41.json').write_text(json.dumps(rows,indent=2)+'\n')
    row.update(function=FN,source='candidate-v28.c',source_SHA256=sha(O/'candidate-v28.c'),raw_owner_SHA256=sha(O/'candidate-v28-owner.o'),raw_payload_SHA256=hashlib.sha256(data).hexdigest(),guards=13,insertions=0,omissions=0,frame=200,words=208,proposed_guards_SHA256=sha(p),prior_guard_rows=len(original),prior_owner_guards=123,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='writes'}))
if __name__=='__main__':main()
