"""N194 complete prepared call census, source declarations and caller windows."""
import json,struct
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
rom=(q.R/'conker/conker.us.bin').read_bytes();jal=0x0c000000|((q.ENTRY>>2)&0x3ffffff)
calls=[i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==jal]
assert calls==[0x7fb94,0xdf004]
assert not [i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==q.ENTRY]
assert struct.unpack_from('>6I',rom,0x7fb94)==(jal,0x02002025,0x9209013d,0x51200006,0xc60000c4,0x0d4158bf)
assert struct.unpack_from('>11I',rom,0xdf004)==(jal,0x02002025,0x44800000,0x02002025,0x00002825,0x44070000,0x3c063f80,0xafa00018,0xe7a00010,0x0d417994,0xe7a00014)
text=(q.O/'selected-source.c').read_text();assert text.count('void func_150597FC(struct127 *);')==1 and text.count('void func_150597FC(struct127 *actor)')==1
assert 'void func_1505959C(struct127 *arg0, s32 arg1)' in text
# Each complete post-call continuation up to its next call is listed above:
# caller one reads actor13D and caller two materializes all seven arguments.
# None reads V0. Root target/helper execution separately poisons volatile V0.
def main():
 q.report('actual-ABI-screen',dict(function=q.FN,signature='void(struct127 *)',helper_signature='void(struct127 *,s32)',prepared_image_JAL_offsets=[hex(i) for i in calls],prepared_aligned_pointer_literals=[],all_post_return_instructions_to_next_call_verified=True,return_V0_unused_by_both_callers=True,first_caller='func_15052590',second_caller='func_150B19E0',next_call_one_argument_or_seven_argument_words_observed=True,actual_Make_stages=10,unchanged_neighbors=88,all305_header_dependent_owners_qualified=True,source_installed=False,matching_credit=0))
