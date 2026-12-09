"""Execute every complete original caller with each qualified child stream."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
import tools.tests.game_angular_request_emitter_15150178_match_guest as g
import math
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from dataclasses import dataclass, fields as dataclass_fields
from unittest.mock import patch
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode

ENTRY = 0x15150178
POS, PACKED, MATRIX, HEAP = 0x90000, 0x92000, 0x95000, 0x98000
IMAGE = (B / 'conker/build/conker.us.elf').read_bytes()
INVENTORY = json.loads((O / 'inventory-v5.json').read_bytes())
PARENT_ARITIES = {
    0x15151A38: 3, 0x15153F18: 5, 0x1504715C: 2, 0x15143134: 3,
    0x150ADA20: 0, 0x150ADA68: 0, 0x15130280: 6, 0x10022EC0: 3,
    0x151C329C: 3, 0x15103254: 7, 0x151D3F14: 3, 0x15182670: 8,
}


@dataclass(frozen=True)
class CallerCase(g.Case):
    allocation: int = 1
    actor_present: int = 1
    slot: int = 0


@dataclass(frozen=True)
class RootCase(g.Case):
    descriptor_address: int = 0
    settings_address: int = 0


base_pointers = g.pointers


def pointers(case):
    if isinstance(case, RootCase):
        return case.descriptor_address, case.settings_address
    return base_pointers(case)


def fixture(case):
    memory = g.fixture(case)
    for address, size in ((POS, 0x500), (PACKED, 0x300), (MATRIX, 36), (HEAP, 0x300)):
        memory.update({address + i: 0 for i in range(size)})
    for i, value in enumerate((1.25, -2.5, 3.75)):
        g.put(memory, POS + 4*i, g.bits(value))
    for offset, value in ((16, 100), (18, -50), (20, 25)):
        g.put(memory, PACKED + offset, value, 2)
    g.put(memory, POS + 0x1D4, PACKED if case.actor_present else 0)
    for i in range(9):
        g.put(memory, MATRIX + 4*i, g.bits(1.0 if i % 4 == 0 else 0.0))
    return memory


def arguments(name, case):
    if name == 'func_150C1F60':
        return (case.channel,)
    if name == 'func_150C2700':
        return (0x12345678, 0x87654321, g.bits(1.25), g.bits(-2.5),
                g.bits(3.75), *([0xA5A5A5A5] * 9), case.channel)
    if name == 'func_150FA520':
        return (POS, case.slot, case.channel, case.extra)
    if name == 'func_151D69B4':
        return (PACKED, POS)
    if name in ('func_151DC260', 'func_151DC484'):
        return (POS, MATRIX, case.extra, case.channel)
    assert name == 'func_151DC6A0'
    return (POS, case.channel, case.extra)


class CallerCode(TrackedCode):
    def __getitem__(self, pc):
        if self.owner.root_active and pc == self.owner.root_return:
            self.owner.finish_root()
        return super().__getitem__(pc)


class Machine(g.Machine):
    def __init__(self, row, words, child, case):
        self.parent_case = self.c = case
        self.fcsr = 0
        self.conversion_inputs = []
        self.root_active = False
        self.root_return = None
        self.root_records = []
        self.root_entry_SPs = []
        self.parent_counts = {}
        self.provider_returns = set()
        self.child = child
        self.lazy_allocated_reads = set()
        self.explicit_zero_mutable_global_reads = set()
        self.counts = {t: 0 for t in (g.GATE, g.RNG, g.REAL, g.VECTOR, g.EVENT)}
        self.observations, self.payloads = [], []
        connected = dict(zip(range(ENTRY, ENTRY + 4*len(child), 4), child))
        FactoryOracle.__init__(self, words, fixture(case), case,
                               entry=int(row['address'], 0), s=SYMBOLS,
                               arguments=arguments(row['function'], case), connected=connected)
        self.parent_before, self.parent_before_f = self.r[:], self.f[:]
        self.code = CallerCode(self.code, self)

    def execute(self, word):
        op, rs, fn = word >> 26, word >> 21 & 31, word & 63
        if op == 17 and (rs in (2, 6) or (rs == 16 and fn == 36)):
            if rs == 16:
                value = g.floating(self.f[word >> 11 & 31])
                assert math.isfinite(value) and -(2**31) <= value < 2**31, ('Outside bounded conversion domain', value)
                self.conversion_inputs.append(value)
            return AreaOracle.execute(self, word)
        return super().execute(word)

    def get(self, address, width):
        if any(address+i not in self.memory for i in range(width)):
            assert 0x80000000 <= address and address+width <= 0x800E0000, ('Unmapped fixture input', hex(address), width)
            try:
                at = elf_slot_offset(IMAGE, address, width)
            except (ValueError, AssertionError):
                blob = bytes(width)
                self.explicit_zero_mutable_global_reads.add((address, width))
            else:
                blob = IMAGE[at:at+width]
                self.lazy_allocated_reads.add((address, width))
            for i, value in enumerate(blob):
                self.memory.setdefault(address+i, value)
        return super().get(address, width)

    def record_call(self, target):
        if self.root_active:
            return g.Machine.record_call(self, target)
        arity = 5 if target == ENTRY else PARENT_ARITIES[target]
        args = tuple(map(g.U, self.arguments(arity)))
        self.calls.append((target, args))
        self.events.append(('CALL', target, args))
        if target != ENTRY:
            return
        self.root_active = True
        self.root_return = self.r[31]
        self.root_entry_SPs.append(self.r[29])
        self.saved_parent_streams = self.calls, self.observations, self.payloads
        self.calls, self.observations, self.payloads = [], [], []
        self.counts = {t: 0 for t in (g.GATE, g.RNG, g.REAL, g.VECTOR, g.EVENT)}
        values = {field.name: getattr(self.parent_case, field.name) for field in dataclass_fields(g.Case)}
        values.update(phase=self.r[29]-g.STACK, context=args[2], channel=args[3], extra=args[4],
                      real=0, alias=0, limit=0, home_mutation=0)
        self.c = RootCase(**values, descriptor_address=args[0], settings_address=args[1])
        frame = 65536 - (self.child[0] & 65535)
        self.vector = self.r[29] - frame + (self.child[34] & 65535)
        self.initial = dict(self.memory)
        self.before, self.before_f = self.r[:], self.f[:]
        self.reason = 'returned'

    def finish_root(self):
        assert self.root_active
        g.Machine.verify(self)
        self.root_records.append((tuple(g.canonical_calls(self.calls)), tuple(self.observations), tuple(self.payloads)))
        parent_calls, parent_observations, parent_payloads = self.saved_parent_streams
        parent_calls.extend(self.calls)
        self.calls, self.observations, self.payloads = parent_calls, parent_observations, parent_payloads
        self.before, self.before_f = self.parent_before, self.parent_before_f
        self.c = self.parent_case
        self.root_active = False
        # interfaces-v15 proves every such output dead in all seven originals.
        for register in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[register] = 0xA5000000 + register
        self.f[:20] = [0xA5000000+i for i in range(20)]
        self.hi, self.lo = 0xA5000010, 0xA5000011

    def hook(self, target):
        if self.root_active:
            return g.Machine.hook(self, target)
        args = self.calls[-1][1]
        ordinal = self.parent_counts.get(target, 0)
        self.parent_counts[target] = ordinal + 1
        value = 0
        if target == 0x150ADA20:
            value = (0, 1, 2, 5, 0xFFFFFFFF, 0x80000000)[(self.c.seed+ordinal) % 6]
        elif target == 0x150ADA68:
            value = g.PATTERNS[(self.c.seed+ordinal) % len(g.PATTERNS)]
        elif target == 0x1504715C:
            for i in range(9):
                g.put(self.memory, args[0]+4*i, g.bits(1.0 if i % 4 == 0 else 0.0))
        elif target == 0x15143134:
            for i, number in enumerate((1.25, -2.5, 3.75)):
                g.put(self.memory, args[1]+4*i, g.bits(number + self.c.seed*.125))
        elif target in (0x15151A38, 0x15153F18):
            if self.c.mutation:
                pointer = args[0] if target == 0x15151A38 else args[1]
                for i in range(3):
                    g.put(self.memory, pointer+4*i, g.bits((i+ordinal+1)*.25))
        elif target in (0x15103254, 0x151D3F14):
            pointer = args[3] if target == 0x15103254 else args[0]
            if self.c.mutation:
                for i in range(3):
                    g.put(self.memory, pointer+4*i, g.bits((i+ordinal+1)*.5))
        elif target == 0x15130280:
            value = HEAP if self.c.allocation else 0
        elif target == 0x10022EC0:
            assert 0 <= args[2] <= 512
            blob = bytes(self.memory[args[1]+i] for i in range(args[2]))
            for i, byte in enumerate(blob):
                self.memory[args[0]+i] = byte
            value = args[0]
        else:
            assert target in (0x151C329C, 0x15182670), hex(target)
        for i in range(4):
            self.put(self.r[29]+4*i, 0xB5000000+i, 4)
        for register in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[register] = 0xA5000000 + register
        self.f[:20] = [0xA5000000+i for i in range(20)]
        self.hi, self.lo = 0xA5000010, 0xA5000011
        if target == 0x150ADA68:
            self.f[0] = value
        else:
            self.r[2] = g.U(value)

    def verify_parent(self):
        assert not self.root_active
        assert self.fcsr == 0, ("Caller conversion control leaked", self.fcsr)
        assert self.r[16:24] == self.parent_before[16:24]
        assert self.r[26:] == self.parent_before[26:]
        assert self.f[20:] == self.parent_before_f[20:]
        return self


def canonical(machine):
    memory = {address: value for address, value in machine.memory.items()
              if not any(sp-2048 <= address < sp for sp in machine.root_entry_SPs)}
    return (memory, machine.r, machine.f, machine.hi, machine.lo, machine.condition,
            g.canonical_calls(machine.calls), machine.root_records, machine.fcsr, machine.conversion_inputs)


def callers_main():
    dest = O / 'callers-v20.json'
    assert not dest.exists()
    assert json.loads((O / 'interfaces-v15.json').read_bytes())['passed']
    children = g.streams()
    cases = [CallerCase(channel=(0xA5C30000 | (255 if i & 1 else 0)),
                        seed=(0, 3, 7, 11)[i % 4], phase=8*(i % 2),
                        mutation=30 if i & 2 else 0, slot=i % 2,
                        allocation=0 if i & 4 else 1) for i in range(8)]
    rows = []
    total, root_entries = 0, 0
    with patch.object(g, 'pointers', pointers):
        for parent in INVENTORY['actual_direct_callers']:
            name = parent['function']
            words = struct.unpack('>' + str(parent['words']) + 'I', (O / 'inventory-v5' / (name+'.bin')).read_bytes())
            seen, root_seen = set(), set()
            entries = 0
            zero_global_reads = set()
            for case in cases + ([CallerCase(actor_present=0)] if name == 'func_150FA520' else []):
                models = []
                for child in children:
                    machine = Machine(parent, words, child, case)
                    machine.run()
                    machine.verify_parent()
                    assert len(machine.root_records) == (0 if name == 'func_150FA520' and not case.actor_present else 1), name
                    models.append(machine)
                assert canonical(models[0]) == canonical(models[1]) == canonical(models[2]), (name, case)
                assert g.state(models[0]) == g.state(models[2]), (name, 'original/normalized complete states')
                seen |= models[0].visits
                root_seen |= {pc for pc in models[0].visits if ENTRY <= pc < ENTRY+648}
                zero_global_reads |= models[0].explicit_zero_mutable_global_reads
                entries += len(models[0].root_records)
                total += 1
            root_entries += entries
            covered = [i for i in range(len(words)) if int(parent['address'], 0)+4*i in seen]
            rows.append(dict(function=name, original_slot_words=len(words), cases=len(cases)+(name=='func_150FA520'),
                             complete_entry_return_executions_per_stream=len(cases)+(name=='func_150FA520'),
                             child_entries_per_stream=entries, covered_parent_words=len(covered),
                             retained_parent_words_unvisited=[i for i in range(len(words)) if i not in covered],
                             child_words_visited=len(root_seen),
                             explicitly_zero_seeded_unbacked_mutable_global_reads=sorted(zero_global_reads)))
            print(json.dumps(rows[-1]), flush=True)
    report = dict(passed=True, cases=total, executions=3*total,
                  complete_original_callers=7, original_caller_observations=rows,
                  child_entries_per_stream=root_entries,
                  every_child_return_checked_against_independent_reference=True,
                  original_normalized_complete_states_equal=True,
                  raw_public_parent_frames_arguments_records_and_results_equal_under_proved_child_frame_mapping=True,
                  caller_volatile_poison_justified_by_all7_static_boundaries=True,
                  full_parent_and_child_instruction_streams_run_from_entry_to_return=True,
                  all_other_parent_services_bounded_and_recorded=True,
                  existing_AreaOracle_finite_in_range_truncation_model_reused=True,
                  actual_CFC1_CTC1_control_restore_checked=True,
                  no_general_FCSR_exception_status_or_invalid_conversion_claim=True,
                  no_full_transitive_or_hardware_gameplay_claim=True,
                  source_installed=False, matching_credit=0, goal_status='active')
    dest.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'original_caller_observations'}), flush=True)

"""Reject three complete original-caller boundary mutations after normal return."""



def controls_main():
    dest = O / 'caller-controls-v23.json'
    assert not dest.exists()
    assert json.loads((O / 'callers-v20.json').read_bytes())['passed']
    specs = (
        ('callback-channel-byte', 'func_150C2700', 0x93A700A3, 0x93A700A2),
        ('actor-matrix-context', 'func_150FA520', 0x27A60148, 0x27A6016C),
        ('companion-channel-byte', 'func_151DC6A0', 0x93A70087, 0x93A70086),
    )
    observations = []
    case = CallerCase(channel=0xA5C300FF, seed=7)
    child = g.streams()[0]
    with patch.object(g, 'pointers', pointers):
        for name, function, before, after in specs:
            row = next(row for row in INVENTORY['actual_direct_callers'] if row['function'] == function)
            words = list(struct.unpack('>' + str(row['words']) + 'I', (O / 'inventory-v5' / (function+'.bin')).read_bytes()))
            indices = [i for i, word in enumerate(words) if word == before and 0 < row["call_index"]-i <= 12]
            assert len(indices) == 1, (name, indices)
            baseline = Machine(row, words, child, case)
            baseline.run()
            baseline.verify_parent()
            words[indices[0]] = after
            mutated = Machine(row, words, child, case)
            mutated.run()
            mutated.verify_parent()
            assert len(baseline.root_records) == len(mutated.root_records) == 1
            assert canonical(baseline) != canonical(mutated), name
            observations.append(dict(name=name, caller=function, index=indices[0],
                                     before=hex(before), after=hex(after),
                                     complete_original_and_mutated_caller_returned=True,
                                     actual_child_executed_and_reference_checked=True,
                                     completed_observation_mismatch_detected=True))
    report = dict(passed=True, controls=len(observations), control_details=observations,
                  no_exception_or_timeout_used_as_semantic_rejection=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'control_details'}), flush=True)

def main():
    callers_main();controls_main()

if __name__=="__main__":main()
