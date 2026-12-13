from tools.tests.game_actor_channel_apply_1502178c_match_sdk_helpers import *
import re
def main():
    dest=O/'owner-sdk-final-v31.json';assert not dest.exists();current=(O/'candidate-final-v28.c').read_text();previous=(O/'candidate-v11-small-byte-view.c').read_text()
    for name in('SequenceApplyDescriptor49D30','SequenceAppliedValues49D30','SequenceMotionFeedback49D30'):
        pattern=r'typedef struct\s*\{[^}]*\}\s*'+name+r';';assert re.findall(pattern,current)==re.findall(pattern,previous)
    assert 'void func_1502178C(void *expectedActor, s32 group, s32 index)'in current
    runs=build(code(current),'final-v31-positive',True)
    prior=json.loads((O/'owner-sdk-v22.json').read_bytes());assert prior['passed']and prior['SDK_layout_pins']==26
    row=dict(passed=True,source_SHA256=sha(O/'candidate-final-v28.c'),fresh_actual_complete_owner_positive_compiles=2,all26_SDK_layout_pins_rechecked=True,positive_runs=runs,unchanged_negative_pin_and_interface_receipt='owner-sdk-v22.json',reused_negative_rejects=58,reuse_basis='Identical actual SDK headers, three accessed view declarations, pin expressions and public function interface',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
