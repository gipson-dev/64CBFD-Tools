"""Execute the original indirect callback window and its consumed result branch."""
import json, struct
from tools.experiments import game_owner_sine_color_150f0e48_match as p
from tools.tests import game_owner_sine_color_150f0e48_reference as ref
from tools.tests.game_owner_sine_color_150f0e48_guest import Machine, words, snapshot
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary

def main():
    rom_path = p.R / 'conker/conker.us.bin'
    assert p.sha(rom_path) == json.loads((p.B / 'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    rom = rom_path.read_bytes()
    start, end = 0x15130A24, 0x15130A50
    original = rom[start-0x15000000+0x2D4B0:end-0x15000000+0x2D4B0]
    assert len(original) == 44
    (p.O / 'original-caller-window.bin').write_bytes(original)
    names = ('original-target.o', 'selected-owner.o', 'selected-generated.o', 'selected-generic.o')
    count, visits = 0, set()
    for seed in range(16):
        for hit in (False, True):
            for mode in (0, 1, 2, 3):
                c = ref.Case(seed, hit, mode, phase=8*(seed & 1))
                initial = ref.fixture(c)
                expected, calls, value = ref.reference(initial, c)
                states = []
                for name in names:
                    connected = dict(zip(range(ref.ENTRY, ref.ENTRY+472, 4), words(name)))
                    m = Machine(list(struct.unpack('>11I', original)), initial, c, entry=start, connected=connected)
                    m.r[15], m.r[7] = 37*4, 0
                    m.code = WindowCode(m.code, m)
                    m.code.ends = (end,)
                    try:
                        m.run()
                    except WindowBoundary:
                        pass
                    else:
                        raise AssertionError('Caller did not reach its retained continuation')
                    assert ref.public(m.memory) == ref.public(expected)
                    assert m.calls == [(ref.ENTRY, (ref.EFFECT, ref.STACK+c.phase+0x48))] + calls
                    assert m.r[4] == ref.EFFECT and m.r[7] == (0 if value else 1)
                    assert m.r[29] == ref.STACK+c.phase
                    visits |= m.visits
                    states.append(snapshot(m, None))
                assert all(s == states[0] for s in states[1:])
                count += 1
    report = dict(function=p.FN, original_caller='func_151303EC', caller_window=[hex(start), hex(end)], window_words=11, callback_index=37, table_entry_ROM='0x22e2b4', table_entry_VA='0x800897f4', callback_interface='s32(effect*,void*)', actual_second_argument_is_backed_parent_SP_plus_0x48=True, zero_return_sets_parent_removal_flag=True, nonzero_return_preserves_parent_removal_flag=True, cases=count, executions=4*count, complete_parent_branch_space_not_claimed=True, caller_words_reached=len({v for v in visits if start <= v < end}), source_installed=False, matching_credit=0)
    (p.O / 'caller-qualification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
