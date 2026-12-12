from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
from tools.tests import game_double_bank_quad_renderer_1510e120_match_proof as proof,game_double_bank_quad_renderer_1510e120_match_normalization as norm
def main():
    proof.main();norm.main()
    for n in ('guard-additions-v15.csv','selected-guards-v15.csv'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_all_path_equivalence_13_paths_at4_alias_preserving_global_rebases=True,effective_semantic_controls=15,old_guard_bytes_unchanged=True,active_factory_kind0_or1_domain=True,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
