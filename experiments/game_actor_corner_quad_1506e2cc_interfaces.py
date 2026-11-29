"""Correct the table dispatcher result/input contract and its context types."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
from collections import Counter
import hashlib,json,re,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments.game_actor_corner_quad_1506e2cc_caller_compile import compile_owner
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def diagnostics(s):return Counter(x.strip()for x in s.split('cfe:')if x.strip())
def main():
    target_packet.prepare()
    owner='game_A28B0';src=(B/('conker/src/'+owner+'.c')).read_text();a,z=function_span(src,'func_1507B884')
    assert src[a:z].startswith('u8 func_1507B884(void)')
    body='''/* Preserve actor/page context around a byte-selected void script callback.
 * The generic table passes one opcode word; this bridge uses D_800D1890.
 */
void func_1507B884(s32 unusedOpcode) {
    struct127 *savedActor;
    s32 savedPage;
    u8 command;
    void (*callback)(s32);

    command = D_800D1890;
    callback = D_80086150[command];
    if (callback != 0) {
        savedActor = D_800D154C;
        savedPage = D_800C3E78;
        callback(command);
        D_800D154C = savedActor;
        D_800C3E78 = savedPage;
    }
}'''
    path=O/(owner+'-source.c');path.write_bytes((src[:a]+body+src[z:]).encode())
    before,d0=compile_owner(owner,B/('conker/src/'+owner+'.c'),owner+'-before')
    after,d1=compile_owner(owner,path,owner+'-after-word-home')
    count=same_functions(before,after,('func_1507B884',));assert normalized_pools(before)==normalized_pools(after)
    from tools.experiments.game_paired_ground_constructor_match import payload
    old_blob,old_refs=payload(before,'func_1507B884');new_blob,new_refs=payload(after,'func_1507B884')
    import struct
    old_words=list(struct.unpack('>%dI'%(len(old_blob)//4),old_blob));new_words=list(struct.unpack('>%dI'%(len(new_blob)//4),new_blob))
    assert len(old_words)==28 and len(new_words)==29 and new_words[2]==0xafa40020
    assert new_words[:2]+new_words[3:]==old_words,'Signature cleanup changed more than the unread incoming home'
    assert {at-4 if at>8 else at:refs for at,refs in new_refs.items()}==old_refs
    old,new=diagnostics(d0),diagnostics(d1);assert not(new-old),list((new-old).elements())
    retired=list((old-new).elements());assert all('illegal combination of pointer and integer'in d or 'return'in d.lower()for d in retired),retired
    q=dict(owner=owner,other_raw_functions_unchanged=count,pools_unchanged=True,new_diagnostics=0,
        retired_diagnostic_groups=retired,source_sha256=sha(path),original_body_result_was_false_u8_without_return=True,
        current_void_s32_callback_contract=True,one_ignored_input_word=True,saved_actor_pointer_typed=True,page_keeps_retail32_bit_private_home=True,
        sole_new_instruction_is_unread_incoming_home_store=True,unread_home_raw_word=2,raw_words=29,retail_words=28,
        whole_padded_object_audit_pending=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'caller-interfaces.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
