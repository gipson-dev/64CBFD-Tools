"""Reject original-instruction semantic changes after normal completion."""
from tools.tests.game_angular_request_emitter_15150178_match_guest import *


def main():
    dest = O / 'semantic-controls-v16.json'
    assert not dest.exists()
    original = streams()[0]
    specifications = (
        ('drop-count-base', 0x0319A021, 0x0300A021),
        ('wrong-first-angle-base', 0x866B0000, 0x866B0004),
        ('wrong-first-inclusive-span', 0x25090001, 0x25090002),
        ('add-radius-instead-of-multiply', 0x46040182, 0x46040180),
        ('wrong-alpha-base-byte', 0x92080024, 0x92080025),
        ('reload-second-cached-argument', 0xE7BA0024, 0xE7B80024),
        ('wrong-mode-byte', 0x920C0038, 0x920C0031),
        ('drop-low-channel-bit', 0x30FE00FF, 0x30FE00FE),
    )
    cases = [Case(count_base=2, count_range=0, first_range=0, second_range=0,
                  channel=0xA5C300FF, seed=seed, real=0) for seed in range(8)]
    for case in cases:
        Machine(original, case).run_checked().verify()
    observations = []
    for name, before, after in specifications:
        indices = [i for i, word in enumerate(original) if word == before]
        assert len(indices) == 1, (name, indices)
        changed = list(original)
        changed[indices[0]] = after
        for case in cases:
            machine = Machine(changed, case).run_checked()
            assert machine.reason == 'returned', (name, machine.reason)
            try:
                machine.verify()
            except AssertionError:
                observations.append(dict(name=name, index=indices[0],
                                         before=hex(before), after=hex(after),
                                         first_fired_seed=case.seed,
                                         execution_completed_normally=True,
                                         independent_reference_rejected=True))
                break
        else:
            raise AssertionError(('Semantic control survived all cases', name))
    report = dict(passed=True, controls=len(observations), control_details=observations,
                  all_negative_executions_completed_before_reference_rejection=True,
                  no_exception_or_timeout_used_as_semantic_rejection=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'control_details'}), flush=True)


if __name__ == '__main__':
    main()
