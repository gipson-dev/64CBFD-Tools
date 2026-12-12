from tools.experiments.game_sequence_samples_1501f72c_match import *
from tools.tests import game_sequence_samples_1501f72c_match_inventory as inventory,game_sequence_samples_1501f72c_match_proof as proof,game_sequence_samples_1501f72c_match_normalization as norm
def main():
    inventory.main();proof.main();norm.main()
    for n in ('guard-additions-v15.csv','selected-guards-v15.csv','derived-v15.bin','derived-v15-relocations.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_complete_ROM_census_and_both_parent_images=True,literal_prefix_words=152,ordered_linear_FP_paths=2,independent_two_word_swaps=2,literal_prefix_controls=3,linear_semantic_controls=14,normalization_placements=4,prior753_owner_rows_preserved=True,new_guards=24,insertions=1,omissions=0,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
