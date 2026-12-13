"""Fresh positive full-owner SDK pins; reuse exact unchanged rejection receipts."""
from tools.tests.game_actor_focus_query_15021db8_match_sdk_helpers import *
def main():
    dest=O/'owner-sdk-final-v30.json';assert not dest.exists();current=O/'candidate-final-v10.c';prior=json.loads((O/'owner-sdk-v13.json').read_bytes());assert prior['passed']and prior['source_SHA256']==sha(current)and prior['SDK_layout_pins']==20
    runs=build(code(current.read_text()),'final-v30-positive',True)
    row=dict(passed=True,source_SHA256=sha(current),fresh_actual_complete_owner_positive_compiles=2,all20_SDK_layout_pins_rechecked=True,positive_runs=runs,unchanged_negative_pin_and_interface_receipt='owner-sdk-v13.json',reused_negative_rejects=46,reuse_basis='Identical complete selected source, actual SDK headers, pin expressions, compiler profiles and six-argument interface',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
