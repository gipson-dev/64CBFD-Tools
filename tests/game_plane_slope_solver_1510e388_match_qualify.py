from tools.experiments.game_plane_slope_solver_1510e388_match import *
from tools.tests import game_plane_slope_solver_1510e388_match_proof as proof,game_plane_slope_solver_1510e388_match_normalization as norm
def main():
    proof.main();norm.main()
    for n in ('guard-additions-v13.csv','selected-guards-v13.csv','derived-v13.bin'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_all562_paths_and14_controls=True,all171_words_reached=True,private_o32_FPR_pair_word_order_correct=True,old_guard_bytes_unchanged_prefix=True,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
