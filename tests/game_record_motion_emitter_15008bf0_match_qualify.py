from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from tools.tests import game_record_motion_emitter_15008bf0_match_proof as proof,game_record_motion_emitter_15008bf0_match_normalization as norm
def main():
    proof.main();norm.main()
    for n in ('guard-additions-v28.csv','selected-guards-v28.csv','derived-v28.bin','derived-v28-relocations.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_all_path_proof_and15_controls=True,raw_words_reached=116,retail_words_reached=117,normalization_placements=4,exact_private_object_addresses=True,old_guard_bytes_unchanged_prefix=True,inserted_return_delay_NOPs=1,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
