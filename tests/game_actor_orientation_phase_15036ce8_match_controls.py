"""Every negative must compile and fail an explicit native observation."""
from tools.tests.game_actor_orientation_phase_15036ce8_match_native import *


def main():
    dest = O / 'controls-v11.json'
    assert not dest.exists()
    assert json.loads((O / 'native-v10.json').read_bytes())['passed']
    root, service_source, harness, count = prepare()
    changes = (
        ('null-state-gate', 'if (state == NULL)', 'if (state != NULL)', 1),
        ('actor-case', 'case 59:', 'case 58:', 1),
        ('exact-one-gate', 'D_800C35EA == 1', 'D_800C35EA != 0', 1),
        ('first-pass-flag', 'firstPass = 0;', 'firstPass = 1;', 1),
        ('following-pass-flag', 'followingPass = 1;', 'followingPass = 0;', 1),
        ('initial-query-kind', 'queryKind = 7;', 'queryKind = 8;', 1),
        ('later-query-kind', 'queryKind = 12;', 'queryKind = 11;', 1),
        ('owner-flag-mask', '& 0x100', '& 0x200', 2),
        ('state-field3A', '*(s16 *)(state + 0x3A) = 45;', '*(s16 *)(state + 0x3A) = 44;', 1),
        ('state-field40', '*(s16 *)(state + 0x40) = 64;', '*(s16 *)(state + 0x40) = 63;', 1),
        ('live-fallback', 'fallback = D_80098358;', 'fallback = D_80098354;', 1),
        ('fallback-equality', '*(f32 *)state == fallback', '*(f32 *)state != fallback', 1),
        ('third-output', 'D_800C3FE8[2] = fallback;', 'D_800C3FE8[1] = fallback;', 1),
        ('query-limit', 'D_800C3E78, 90.0f, 255, 0', 'D_800C3E78, 89.0f, 255, 0', 1),
        ('query-byte-value', 'D_800C3E78, 90.0f, 255, 0', 'D_800C3E78, 90.0f, 254, 0', 1),
        ('apply-mode', '3, 0, 0, 0, followingPass, 0', '4, 0, 0, 0, followingPass, 0', 1),
        ('live-phase-argument', 'firstPass, 0, D_800C3FFA,', 'firstPass, 0, 1,', 1),
        ('phase-increment', 'D_800C3FFA++;', 'D_800C3FFA += 2;', 1),
    )
    controls = []
    for label, old, new, expected in changes:
        assert root.count(old) == expected, (label, root.count(old))
        row = run_native(root.replace(old, new), service_source, harness, 'negative-v11-' + label, '-O2')
        assert row['exit_code'] in range(10, 22), (label, row)
        controls.append(dict(name=label, **row))
    result = dict(passed=True, effective_C_semantic_negatives=len(controls), cases=count, controls=controls,
                  all_compile_and_fail_explicit_observable_checks=True,
                  no_signal_only_or_word_shape_rejections=True,
                  dead_K0_and_K2_value_changes_not_credited_as_functional_controls=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'controls'}), flush=True)


if __name__ == '__main__':
    main()
