"""Full root instructions, bounded providers, independent phase/argument oracle."""
from tools.experiments.game_actor_orientation_phase_15036ce8_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.game_animation_timeline_oracle import floating

ENTRY, QUERY, APPLY = 0x15036ce8, 0x150379dc, 0x15038620
ACTORS, INDEX, PHASE, GATE, CURRENT = 0x800cc2d0, 0x800c3e78, 0x800c3ffa, 0x800c35ea, 0x800d154c
OUTPUT, TABLE, STATE, FLAG_OBJECT = 0x800c3fe8, 0x80098254, 0x30000, 0x31000
K0, K1, K2 = 0x80098354, 0x80098358, 0x8009835c
EARLY_IDS = frozenset((59, 117, 128, 136, 144, 150, 152, 156, 157, 159, 160, 176, 177, 178, 180))
U = lambda value: value & 0xffffffff


@dataclass(frozen=True)
class Case:
    identity: int = 7
    stage: int = 0
    present: int = 1
    gate: int = 0
    flags: int = 0
    first: int = 0x3f800000
    k0: int = 0xc7c34f80
    k1: int = 0xc7c34f80
    k2: int = 0xc7c34f80
    index: int = 0
    mutation: int = 0
    after_stage: int = 255
    phase: int = 0
    seed: int = 0


def cases():
    for identity in range(256):
        for stage in (0, 1):
            for flags in (0, 0x100):
                yield Case(identity=identity, stage=stage, flags=flags, index=identity % 4,
                           phase=8 * (identity & 1), seed=identity & 3)
    for stage in range(256):
        yield Case(stage=stage, flags=0xffff, index=stage % 4, mutation=stage % 4,
                   after_stage=(0, 1, 254, 255)[stage & 3], seed=stage & 3, phase=8 * (stage & 1))
    for gate in (0, 1, 2, 255):
        for present in (0, 1):
            for first in (0xc7c34f80, 0, 0x80000000, 0x7fc12345):
                for flags in (0, 1, 0x100, 0x101, 0xffff):
                    yield Case(gate=gate, present=present, first=first, flags=flags,
                               mutation=gate & 3, seed=flags & 3, phase=8 * (flags & 1))
    for seed in range(96):
        yield Case(identity=(59, 117, 180, 58, 60, 181, 255, 0)[seed & 7],
                   stage=(0, 1, 255)[seed % 3], gate=(0, 1, 2)[seed % 3],
                   flags=(0, 0x100)[seed & 1], first=(0, 0x80000000, 0x7fc12345)[seed % 3],
                   k0=0x3f000000 + seed, k1=(0, 0x80000000, 0x7fc54321)[seed % 3],
                   k2=0xc0000000 + seed, index=seed % 4, mutation=seed % 4,
                   after_stage=(0, 1, 254, 255)[seed & 3], phase=8 * (seed & 1), seed=seed & 3)
    # The captured selector is a byte. These explicitly mapped guest fixtures
    # do not assert an actual256-slot product allocation or portable C bounds.
    for index in (127, 128, 255):
        for stage in (0, 1):
            yield Case(index=index, stage=stage, flags=0x100, seed=3)


@lru_cache(maxsize=1)
def original_table():
    table = (O / 'original-switch-v9.bin').read_bytes()
    assert len(table) == 256
    assert hashlib.sha256(table).hexdigest() == 'ab8b6b5bcc7a3e4e46ee18bde75837ad637fd49ca539613a084f46af5b7b0c45'
    return table


def fixture(c):
    memory = {STACK + c.phase + i: (i * 17 + c.seed * 31 + 165) & 255 for i in range(-1024, 256)}
    actor = ACTORS + c.index * 0x32c
    for base, size in ((actor, 0x32c), (STATE, 72), (FLAG_OBJECT, 768), (OUTPUT, 12)):
        assert base + size <= STACK - 2048 or base >= STACK + 1024
        memory.update({base + i: (i * 29 + c.seed * 13 + 90) & 255 for i in range(size)})
    for base, size in ((INDEX, 1), (PHASE, 1), (GATE, 1), (CURRENT, 4), (K0, 4), (K1, 4), (K2, 4)):
        memory.update({base + i: 0xa5 for i in range(-4, size + 4)})
    for base, value, width in ((actor + 4, c.identity, 1), (actor + 0x324, STATE if c.present else 0, 4),
                               (INDEX, c.index, 1), (PHASE, c.stage, 1), (GATE, c.gate, 1),
                               (CURRENT, FLAG_OBJECT, 4), (FLAG_OBJECT + 0x2f8, c.flags, 2),
                               (STATE, c.first, 4), (K0, c.k0, 4), (K1, c.k1, 4), (K2, c.k2, 4)):
        put(memory, base, value, width)
    table = original_table()
    for i, value in enumerate(table):
        memory[TABLE + i] = value
    return memory


def public(memory):
    return {address: value for address, value in memory.items() if not STACK - 2048 <= address < STACK + 1024}


def service(memory, target, arguments, c):
    if target == QUERY:
        kind, index = arguments[1], arguments[3]
        for i, value in enumerate((0x3f000000 + kind * 0x1000 + index,
                                   0x40000000 + index * 0x100 + kind,
                                   0xbf000000 + kind * 0x10 + index)):
            put(memory, OUTPUT + i * 4, value)
        if c.mutation & 1:
            put(memory, INDEX, (c.index + 1) % 4, 1)
            put(memory, PHASE, c.after_stage, 1)
            put(memory, FLAG_OBJECT + 0x2f8, c.flags ^ 0x100, 2)
            put(memory, K0, c.k0 ^ 0x80000000)
            put(memory, K1, c.k1 ^ 0x80000000)
            put(memory, K2, c.k2 ^ 0x80000000)
    else:
        assert target == APPLY
        if c.mutation & 2:
            put(memory, PHASE, c.after_stage, 1)
            put(memory, OUTPUT + 4, 0x40800000 + c.seed)


def reference(initial, c):
    memory, calls = dict(initial), []
    actor = ACTORS + memory[INDEX] * 0x32c
    state = read(memory, actor + 0x324)
    if state == 0:
        return public(memory), calls
    if ((memory[actor + 4] in EARLY_IDS) or memory[GATE] == 1) and memory[PHASE] == 0:
        put(memory, PHASE, 1, 1)
        return public(memory), calls
    first, following = 0, 1
    if memory[PHASE] == 0:
        kind, first, following = 7, 1, 0
        if read(memory, read(memory, CURRENT) + 0x2f8, 2) & 0x100:
            put(memory, state + 0x3a, 45, 2)
            put(memory, state + 0x40, 64, 2)
            fallback = read(memory, K0)
        else:
            fallback = read(memory, K1)
            if floating(read(memory, state)) == floating(fallback):
                put(memory, PHASE, 1, 1)
                return public(memory), calls
    else:
        kind, fallback = 12, read(memory, K2)
    if memory[PHASE] == 0 and not (read(memory, read(memory, CURRENT) + 0x2f8, 2) & 0x100):
        for i in range(3):
            put(memory, OUTPUT + i * 4, fallback)
    else:
        args = (OUTPUT, kind, 0, memory[INDEX], 0x42b40000, 255, 0)
        calls.append((QUERY, args))
        service(memory, QUERY, args, c)
    args = (kind, 0, OUTPUT, memory[INDEX], first, 0, memory[PHASE], 3, 0, 0, 0, following, 0)
    calls.append((APPLY, args))
    service(memory, APPLY, args, c)
    put(memory, PHASE, (memory[PHASE] + 1) & 255, 1)
    return public(memory), calls


class Machine(FactoryOracle):
    def __init__(self, words, c, raw=False):
        self.c, self.raw = c, raw
        self.private_observations = []
        super().__init__(words, fixture(c), c, entry=ENTRY, s=SYMBOLS,
                         arguments=(0x12345678, 0x87654321, 0x13579bdf, 0xfedcba98))
        self.initial = dict(self.memory)
        self.before_f = self.f[:]

    def record_call(self, target):
        assert target in (QUERY, APPLY), ('Unbounded provider', hex(target))
        args = tuple(map(U, self.arguments(7 if target == QUERY else 13)))
        self.calls.append((target, args))
        self.events.append(('CALL', target, args))
        home = STACK + self.c.phase - (88 if self.raw else 120)
        locations = (68, 76, 72) if self.raw else (64, 112, 88)
        assert read(self.memory, home + 60) == 0xdead0000
        kind = args[1] if target == QUERY else args[0]
        assert read(self.memory, home + locations[0]) == kind
        if target == QUERY:
            first, following = ((1, 0) if self.initial[PHASE] == 0 else (0, 1))
            assert read(self.memory, home + locations[1]) == first
            assert read(self.memory, home + locations[2]) == following
            self.private_observations.append((target, kind, first, following, 'all real integer homes initialized'))
        else:
            self.private_observations.append((target, kind, args[4], args[11], 'mode home and live flag arguments'))
        # No private frame pointer escapes to either bounded service. Actual
        # output pointers are global; all other lanes are explicit scalar values.
        assert args[0 if target == QUERY else 2] == OUTPUT

    def hook(self, target):
        service(self.memory, target, self.calls[-1][1], self.c)
        for i in range(4):
            self.put(self.r[29] + 4 * i, 0xb5000000 + i, 4)
        for register in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[register] = 0xa5000000 + register
        self.f[:20] = [0xa5000000 + i for i in range(20)]
        self.hi, self.lo = 0xa5000010, 0xa5000011
        self.condition = False

    def verify(self):
        memory, calls = reference(self.initial, self.c)
        assert public(self.memory) == memory, (self.c, 'public memory')
        assert self.calls == calls, (self.c, 'argument/call sequence', self.calls, calls)
        assert all(self.r[r] == self.before[r] for r in (*range(16, 24), 28, 29, 30))
        assert self.f[20:] == self.before_f[20:]
        return self


@lru_cache(maxsize=1)
def streams():
    original = struct.unpack('>147I', (O / 'original-target.bin').read_bytes())
    raw = tuple(bound_blob(*payload(O / 'candidate-v3-owner.o', FN), SYMBOLS))
    final = tuple(bound_blob(*payload(O / 'selected-v8-generated.o', FN), SYMBOLS))
    assert final == original
    return original, raw, final


def state(model):
    return (model.memory, model.r, model.f, model.hi, model.lo, model.condition,
            model.events, model.calls, model.trace, model.private_observations,
            model.current_pc, model.delay_of, model.all_accesses)


def main():
    dest = O / 'guest-v9.json'
    assert not dest.exists()
    assert json.loads((O / 'selection-v8.json').read_bytes())['passed']
    original, raw, final = streams()
    covered, raw_covered, count, calls = set(), set(), 0, 0
    for c in cases():
        a = Machine(original, c).run().verify()
        b = Machine(raw, c, raw=True).run().verify()
        d = Machine(final, c).run().verify()
        assert state(a) == state(d), (c, 'complete original/normalized state')
        assert a.calls == b.calls and public(a.memory) == public(b.memory)
        assert a.private_observations == b.private_observations
        covered |= a.visits
        raw_covered |= b.visits
        count += 1
        calls += len(a.calls)
    assert len(covered) == 147, sorted(set(range(ENTRY, ENTRY + 147 * 4, 4)) - covered)
    assert len(raw_covered) == 151
    result = dict(passed=True, cases=count, executions=count * 3, original_words_visited=len(covered),
                  raw_words_visited=len(raw_covered), original_and_normalized_complete_state_and_trace_equal=True,
                  raw_defined_public_memory_calls_and_real_private_values_equal=True,
                  every_actor_identity_and_every_phase_byte_checked=True, actual_query_arity=7, actual_apply_arity=13,
                  live_provider_phase_and_index_mutations_checked=True, caller_clobber_and_argument_home_poison_checked=True,
                  private_mode_and_two_flag_homes_initialized_and_live_at_each_call=True,
                  saved_RA_and_all_callee_saved_registers_preserved=True, no_private_pointer_escape=True,
                  original_to_raw_frame_difference_explicit=32, native_actual_allocation_domain_indices='0..3',
                  high_selector_cases_guest_model_only=6, provider_calls_per_stream=calls,
                  both_unmatched_provider_bodies_bounded_unexecuted_and_uncredited=True,
                  hardware_FCSR_and_gameplay_acceptance_not_claimed=True, source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
