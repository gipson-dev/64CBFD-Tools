"""Original two-word destroy-caller call window, with its unused return ABI."""
import json
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools.tests import game_actor_slot_link_clearer_15060d54_guest as g
def main():
 target_packet.prepare()
 count=g.caller_cases(g.streams());assert count==8
 q=dict(function=r.FN,original_caller='func_15060F28',original_caller_words=176,executed_original_window_words=2,window_begin='0x150611A8',window_end='0x150611B0',cases=count,executions=count*4,saved_actor_pointer_passed_in_A0=True,return_register_ignored_before_next_call=True,all_public_bytes_and_caller_saved_actor_pointer_equal=True,production_caller_is_not_claimed_matching=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-connected-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
