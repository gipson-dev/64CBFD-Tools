"""Complete matrix query: source, owner, structural, guest, caller and native gates."""
import unittest
from tools.experiments import game_matrix_position_query_15037698_match as source
from tools.tests import game_matrix_position_query_15037698_proof_controls as proof_controls
from tools.tests import game_matrix_position_query_15037698_execution as execution
from tools.tests import game_matrix_position_query_15037698_callers as callers
from tools.tests import game_matrix_position_query_15037698_faults as faults
from tools.tests import game_matrix_position_query_15037698_rebases as rebases
from tools.tests import game_matrix_position_query_15037698_native as native
from tools.tests import game_matrix_position_query_15037698_native_controls as native_controls
from tools.tests import game_matrix_position_query_15037698_programs as programs
class MatrixPositionQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):source.prepare_run()
    def test_guarded_payload_and_bindings(self):
        original,raw,normal=programs.streams();self.assertEqual(normal,original);self.assertEqual(len(raw),122)
    def test_structural_controls(self):proof_controls.main()
    def test_connected_guest_alias_and_IEEE_contract(self):execution.main()
    def test_all_six_original_incoming_routes(self):callers.main()
    def test_literal_fault_prefixes(self):faults.main()
    def test_actual_GNU_carry_seams(self):rebases.main()
    def test_native_SDK32_profiles_and_controls(self):native.main();native_controls.main()
if __name__=='__main__':unittest.main()
