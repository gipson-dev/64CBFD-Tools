"""Explicit installed-phase reuse only under identical qualified fingerprints."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import hashlib,json,sys
R=target_packet.ROOT;O=target_packet.OUT
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target_packet.prepare()
    m=json.loads((target_packet.TOOLROOT/'experiments/game_ring_parameter_decay_1515c534_manifest.json').read_bytes())
    assert sha(R/m['source'])==m['selected_sha256']and sha(R/m['object'])==m['padded_sha256']and sha(R/'conker/build/conker.us.elf')==m['predicted_ELF_sha256']
    for n,v in m['proposals'].items():assert sha(R/n)==sha(O/v['path'])==v['sha256']
    for n,d in m['task_files'].items():assert sha(target_packet.TOOLROOT/n)==d
    for n,d in m['qualified_inputs'].items():assert sha(O/'qualified-inputs'/n)==d
    for n,d in m['private_artifacts'].items():assert sha(O/n)==d
    for n in('pre-primary','pre-sibling'):
        q=json.loads((O/(n+'.json')).read_bytes());assert q['exit']==0 and not q['source_installed']
    pair=json.loads((O/'pair-preinstall.json').read_bytes());assert pair['passes']and pair['fresh_tests']==14 and pair['closed_tools_root_proved']
    reports=['role-proof.json','guest.json','native.json','callers.json','pad-probe.json','actual-make.json','rebases.json','private-image.json']
    qualified={n:m['qualified_inputs'][n]for n in reports}
    assert json.loads((O/'qualified-inputs/native.json').read_bytes())['all_old_and_new_shared_layout_offsets_checked']
    q=dict(reused_qualified_reports=qualified,unchanged_selected_source_raw_owner_padded_owner_guard_case_model_driver_and_fixture_fingerprints=True,
      complete_14_fresh_preinstall_checks_verified=True,installed_global_input_phase_checked=True,production_ELF_strict_prediction_equal=True,semantic_reuse_not_reported_as_fresh=True,
      source_installed=True,matching_credit=0)
    (O/'installed-reuse.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
