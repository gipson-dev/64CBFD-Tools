import json
import os
import unittest

from tools.experiments import game_actor_snapshot_151895f4_frame as frame


class PrivateActorSnapshotFrameTests(unittest.TestCase):
    def test_01_fresh_complete_owner_and_private_homes(self):
        result = frame.fresh_owner(os.environ.get('CBFD_FRAME_ROOT_LABEL', 'primary'))
        self.assertEqual(result['unchanged_raw_neighbors'], 14)
        print(json.dumps(result), flush=True)

    def test_02_observed_compiler_inputs_frames_and_completion(self):
        frame.inputs()
        result = {label: frame.trace(label) for label in ('opaque-word', 'index-first')}
        self.assertEqual(result['index-first']['frame'], 144)
        print(json.dumps(result), flush=True)

    def test_03_effective_capture_and_neighbor_controls(self):
        frame.inputs()
        from unittest.mock import patch
        original = frame.observer.validate_observations
        with patch.object(frame.observer, 'validate_observations', return_value={}):
            with self.assertRaises((AssertionError, KeyError)):
                frame.trace('index-first')
        # Change one actual neighboring instruction in memory, retaining refs.
        real_payload = frame.payload
        candidate = frame.OUT / 'index-first-owner.o'
        def corrupt(path, name):
            body, refs = real_payload(path, name)
            if path == candidate and name == 'func_15188810':
                body = bytes([body[0] ^ 1]) + body[1:]
            return body, refs
        with patch.object(frame, 'payload', side_effect=corrupt):
            with self.assertRaises(AssertionError):
                frame.compare_owner(candidate)
        self.assertIs(frame.observer.validate_observations, original)
        print(json.dumps(dict(effective_missing_capture_control=True,
                             effective_neighbor_instruction_control=True,
                             source_installed=False, matching_credit=0)), flush=True)


if __name__ == '__main__':
    unittest.main()
