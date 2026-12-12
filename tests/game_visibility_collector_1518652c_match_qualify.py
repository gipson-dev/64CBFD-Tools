from tools.experiments.game_visibility_collector_1518652c_match import *
from tools.tests.game_visibility_collector_1518652c_match_structural import main as structural
from tools.tests.game_visibility_collector_1518652c_match_allocation import main as allocation
from tools.tests.game_visibility_collector_1518652c_match_proof_controls import main as controls
from tools.tests.game_visibility_collector_1518652c_match_normalization import main as normalization
def main():
    structural();allocation();controls();normalization()
    for n in ('guard-additions-v30.csv','selected-guards-v30.csv'):assert sha(O/n)==MANIFEST['originals'][n]
if __name__=='__main__':main()
