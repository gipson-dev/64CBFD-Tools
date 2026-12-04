"""Execute original/raw/both-padder words with math ABI clobbers and fault prefixes."""
from dataclasses import replace
from functools import lru_cache
import json, math
from tools.experiments import game_owner_sine_color_150f0e48_match as p
from tools.tests import game_owner_sine_color_150f0e48_reference as ref
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_preset_pointer_selector_1519003c_match import bound_blob

class Machine(FactoryOracle):
    def __init__(self, words, memory, c, entry=ref.ENTRY, connected=None):
        super().__init__(words, memory, c, entry=entry, s={}, arguments=(ref.EFFECT, ref.STACK+c.phase+0x48), connected=connected)
        self.fcsr, self.ordinal = 0x24 | (c.seed & 3), 0

    def execute(self, w):
        op, rs, rt, fs, fd, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
        # This suite confines sinf results to [-1,1]; the target's unsigned cast
        # therefore converts [150,250] with truncation. These three opcodes model
        # that bounded control path, not hardware FP exceptions or rounding.
        if op == 17 and rs == 2:
            assert fs == 31
            self.r[rt] = self.fcsr
            return
        if op == 17 and rs == 6:
            assert fs == 31
            self.fcsr = self.r[rt]
            return
        if op == 17 and rs == 16 and fn == 36:
            value = ref.floating(self.f[fs])
            assert self.fcsr & 3 == 1 and math.isfinite(value) and 0 <= value <= 250
            self.f[fd] = int(value)
            return
        return super().execute(w)

    def record_call(self, target):
        if target == ref.ENTRY:
            args = tuple(self.arguments(2))
            self.calls.append((target, args))
            self.events.append(('CALL', target, args))
            return
        assert target in (ref.WRAP, ref.SINE)
        args = (self.f[12],)
        self.calls.append((target, args))
        self.events.append(('CALL', target, args))

    def hook(self, target):
        self.ordinal += 1
        ref.service(self.memory, self.case, self.ordinal)
        for i in range(4):
            self.put(self.r[29]+4*i, 0xB5000000+i, 4)
        for register in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[register] = 0xA5000000+register
        self.f[:20] = [0xA5000000+i for i in range(20)]
        self.hi, self.lo = 0xA5000010, 0xA5000011
        self.f[0] = ref.returned(self.case, self.ordinal)
        self.fcsr = 0x24 | (self.ordinal & 3)

@lru_cache(None)
def words(name):
    raw, refs = p.payload(p.O / name, p.FN)
    symbols = {n: int(n.rsplit('_', 1)[1], 16) if n.startswith(('D_', 'func_')) else ref.SINE for values in refs.values() for _, n in values}
    return bound_blob(raw, refs, symbols)

def run(name, c, cut=None):
    m = Machine(words(name), ref.fixture(c), c)
    m.cut = cut
    fault = None
    try:
        m.run()
    except AccessBoundary:
        fault = 'access'
    return m, fault

def snapshot(m, fault):
    return m.memory, m.r, m.f, m.fcsr, m.condition, m.hi, m.lo, m.calls, m.trace, m.current_pc, m.delay_of, fault

def main():
    names = ('original-target.o', 'selected-owner.o', 'selected-generated.o', 'selected-generic.o')
    corpus = list(ref.cases())
    corpus += [ref.Case(seed=i, mutation=i % 4, alias=a, phase=8*(i & 1)) for i in range(12) for a in (1, 2, 3)]
    visited, calls = set(), 0
    for c in corpus:
        expected, expected_calls, value = ref.reference(ref.fixture(c), c)
        states = []
        for name in names:
            m, fault = run(name, c)
            assert fault is None and ref.public(m.memory) == ref.public(expected), (c, name, 'RAM')
            assert m.calls == expected_calls and m.r[2] == value, (c, name, 'ABI/calls')
            assert m.r[29] == ref.STACK+c.phase
            for reg in (*range(16, 24), 30, 31):
                assert m.r[reg] == m.before[reg], (c, name, reg)
            visited |= m.visits
            states.append(snapshot(m, fault))
        assert all(s == states[0] for s in states[1:]), c
        calls += len(expected_calls)
    prefixes = 0
    for c in (ref.Case(), ref.Case(match=False), ref.Case(seed=3, mutation=1), ref.Case(seed=7, alias=3, mutation=2)):
        base, _ = run(names[0], c)
        for cut in range(base.all_accesses+1):
            states = [snapshot(*run(name, c, cut)) for name in names]
            assert all(s == states[0] for s in states[1:]), (c, cut)
            prefixes += 1
    reached = len({va for va in visited if ref.ENTRY <= va < ref.ENTRY+472})
    report = dict(function=p.FN, cases=len(corpus), executions=4*len(corpus), independent_contract_RAM_calls_and_return_equal=True, full_original_raw_both_padder_states_and_access_traces_equal=True, backed_guest_alias_cases=36, fault_prefix_quadruples=prefixes, retail_words_reached=reached, literal_word_binding_identity_covers_unreached_cast_fallback=True, standard_frame_and_saved_register_ABI=True, math_services_clobber_caller_GPR_FPR_HILO_and_argument_homes=True, math_services_can_mutate_phase_owner_and_globals=True, math_services_are_contract_stubs_not_native_math_or_hardware_acceptance=True, bounded_unsigned_cast_domain=[150, 250], source_installed=False, matching_credit=0)
    (p.O / 'guest-qualification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
