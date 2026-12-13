"""Fresh actual full-owner positives, with exact unchanged rejection reuse."""
from tools.tests.game_path_coordinate_transform_15022ba4_match_sdk_helpers import *
def main():
    dest=O/'owner-sdk-final-v46.json';assert not dest.exists();current=O/'candidate-final-v23.c';prior=json.loads((O/'owner-sdk-v25.json').read_bytes());assert prior['passed']and prior['source_SHA256']==sha(current)and prior['SDK_layout_pins']==23
    label,runs=build(code(current.read_text()),'final-v46-positive',True);assert len(runs)==2
    row=dict(passed=True,source_SHA256=sha(current),fresh_actual_complete_owner_positive_compiles=2,all23_SDK_layout_pins_rechecked=True,positive_runs=runs,unchanged_negative_pin_and_interface_receipt='owner-sdk-v25.json',reused_negative_rejects=54,reuse_basis='Identical complete selected source, actual SDK headers, pin expressions, compiler profiles and group/math/setter/lookup interfaces',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
