from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Checked two-region schedule derivation with explicit o32 observation limits."""
import csv, hashlib, json, struct
from tools.experiments import game_owner_segment_query_151c87e0_compile as m

def derive(data,refs):
    before,bindings=m.payload(m.O/'qualified-owner.o',m.FN)
    assert data==before and refs==bindings,'Changed raw code or bindings'
    words=list(struct.unpack('>111I',data));rows=[]
    with (m.O/'proposed-guards.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            if row['function']==m.FN:
                assert row['filename']=='generated_1F4650' and row['expected_relocations']==row['replacement_relocations']=='-'
                assert not row['insert_after'] and not row['insert_after_relocations'] and row['omit']=='false'
                at=int(row['offset'],0);assert at not in refs and words[at//4]==int(row['expected'],0)
                words[at//4]=int(row['replacement'],0);rows.append(at//4)
    assert rows==[*range(35,49),*range(71,81),82]
    truth=list(struct.unpack('>111I',(m.O/'original-function.bin').read_bytes()))
    assert m.bound_blob(struct.pack('>111I',*words),refs,m.symbol_table)==truth
    return struct.pack('>111I',*words),dict(refs)

def prove():
    data,refs=m.payload(m.O/'qualified-owner.o',m.FN);result,bindings=derive(data,refs)
    raw=m.bound_blob(data,refs,m.symbol_table);truth=m.bound_blob(result,bindings,m.symbol_table)
    assert raw[44]==truth[35]==0x27A6006C and raw[48]==truth[37]==0x27A70040
    def first(words,remove):
        indices=[i for i in range(35,49) if i not in remove];positions={i:j for j,i in enumerate(indices)}
        out=[]
        for i in indices:
            w=words[i]
            if w>>26==4 or w>>26==17 and (w>>21&31)==8:
                target=i+1+(((w&65535)^32768)-32768)
                out.append((w>>16,positions.get(target,('outside',target))))
            else:out.append(w)
        return out
    assert first(raw,{44,48})==first(truth,{35,37})
    assert raw[71]==truth[82]==0x02002825
    assert raw[81]==truth[81] and raw[81]>>26==3
    assert raw[82]==truth[80]==0xE7A60078
    assert raw[72:81]==truth[71:80]
    assert all(raw[i]==truth[i] for i in range(111) if i not in {*range(35,49),*range(71,83)})
    # No code between the moved address definitions and call changes a2/a3.
    for w in raw[49:81]:
        op,rt,rd=w>>26,w>>16&31,w>>11&31
        if op in (9,13,15,32,33,35,36,37):assert rt not in (6,7)
        if op==0 and w&63 in (0,2,3,33,35,36,37,38,42,43):assert rd not in (6,7)
    controls=[]
    for label,blob,rel in (('changed-code',bytes([data[0]^1])+data[1:],refs),('changed-binding',data,{})):
        try:derive(blob,rel)
        except AssertionError:controls.append(label)
        else:raise RuntimeError('ineffective normalization control')
    q=dict(raw_words=111,frame=176,checked_words=25,first_region_relocated_constants=[['a2',44,35],['a3',48,37]],
        first_region_nonaddress_operations_and_logical_branches_identical=True,
        second_region_FP_and_memory_order_identical_before_callee_entry=True,
        a1_preparation_and_final_direction_store_commute_with_JAL_delay=True,
        all_other_instructions_and_bindings_identical=True,insertions=0,omissions=0,
        contract='Normal o32 calls; mapped data; actor/owner disjoint from active private frame; lower providers do not inspect unpassed private registers or instruction PCs',
        early_zero_height_volatile_a2_a3_values_not_an_ABI_observation=True,
        raw_fault_prefix_equivalence_not_claimed=True,literal_normalized_stream_fault_checks_separate=True,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-normalization.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':prove()
