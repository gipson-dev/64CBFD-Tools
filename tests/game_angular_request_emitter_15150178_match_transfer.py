"""Capture complete retail callers/providers and the live cached data word."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
import bisect

ENTRY = 0x15150178
DELTA = 0x15000000 - 0x2D4B0


def inventory_main():
    dest = O / 'inventory-v5.json'
    folder = O / 'inventory-v5'
    assert not dest.exists() and not folder.exists()
    assert json.loads((O / 'baseline-qualified-v2.json').read_bytes())['passed']
    folder.mkdir()
    rom = (C / 'conker.us.bin').read_bytes()
    pins = json.loads((B / 'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest() == pins['conker/conker.us.bin']
    rows = list(csv.DictReader((B / 'conker/retail_layout.us.txt').open()))
    known = {row['function'] for row in rows}
    for row in csv.DictReader((B / 'conker/progress.csv').open()):
        if row['function'] == 'function' and row['offset'] == 'offset':
            continue
        if row['function'] not in known:
            start = int(row['offset'])
            rows.append(dict(section=row['section'], filename=row['filename'],
                             function=row['function'], address=hex(start),
                             end=hex(start + int(row['length']))))
            known.add(row['function'])
    byname = {row['function']: row for row in rows}
    byaddress = {int(row['address'], 0): row for row in rows}
    elf = (B / 'conker/build/conker.us.elf').read_bytes()
    captures = {}

    def capture(name):
        if name in captures:
            return captures[name]
        row = byname[name]
        start, end = int(row['address'], 0), int(row['end'], 0)
        delta = DELTA if row['section'] == 'game' else 0x10000000
        blob = rom[start - delta:end - delta]
        path = folder / (name + '.bin')
        path.write_bytes(blob)
        words = struct.unpack('>' + str(len(blob) // 4) + 'I', blob)
        at = elf_slot_offset(elf, start, len(blob))
        record = dict(owner=row['filename'], address=hex(start), ROM=hex(start - delta),
                      words=len(words), SHA256=sha(path),
                      current_complete_ELF_slot_equals_original=elf[at:at + len(blob)] == blob,
                      direct_calls=[dict(index=i, target=hex(((start + 4*i + 4) & 0xF0000000) | ((word & 0x3FFFFFF) << 2)))
                                    for i, word in enumerate(words) if word >> 26 == 3])
        captures[name] = record
        return record

    root = capture(FN)
    assert (folder / (FN + '.bin')).read_bytes() == (O / 'original-target.bin').read_bytes()
    targets = {0x150ADA20: 0, 0x150ADA68: 0, 0x15143794: 4, 0x151D9014: 16}
    assert len(root['direct_calls']) == 12
    assert {int(row['target'], 0) for row in root['direct_calls']} == set(targets)
    providers = {}
    for target, arity in targets.items():
        name = byaddress[target]['function']
        providers[name] = dict(capture(name), root_call_arity=arity)
    ranges = sorted(((int(row['address'], 0) - (DELTA if row['section'] == 'game' else 0x10000000),
                      int(row['end'], 0) - (DELTA if row['section'] == 'game' else 0x10000000), row)
                     for row in rows if row['section'] in ('game', 'init')),
                    key=lambda item: (item[0], item[1], item[2]['function']))
    starts = [start for start, end, row in ranges]
    needle = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))
    callers = []
    outside = []
    pointers = []
    pointer = struct.pack('>I', ENTRY)
    for at in range(0, len(rom) - 3, 4):
        if rom[at:at + 4] == pointer:
            pointers.append(hex(at))
        if rom[at:at + 4] != needle:
            continue
        index = bisect.bisect_right(starts, at) - 1
        if index < 0 or not ranges[index][0] <= at < ranges[index][1]:
            outside.append(hex(at))
            continue
        start, end, row = ranges[index]
        callers.append(dict(function=row['function'],
                            call_VA=hex(int(row['address'], 0) + at - start),
                            call_ROM=hex(at), call_index=(at - start) // 4,
                            **capture(row['function'])))
    cached = SYMBOLS['D_800A5FF4']
    at = elf_slot_offset(elf, cached, 4)
    blob = elf[at:at + 4]
    (folder / 'cached-parameter.bin').write_bytes(blob)
    # Record actual production state; no caller/provider receives extra credit.
    report = dict(passed=True, function=FN, root=root,
                  root_static_calls=12, integer_RNG_sites=5, float_RNG_sites=5,
                  ordinary_runtime_calls='1 + 11 per emitted request',
                  original_providers=providers, actual_direct_callers=callers,
                  unowned_literal_JALs=outside, exact_word_pointer_literals=pointers,
                  computed_callers_not_excluded=True,
                  cached_parameter=dict(address=hex(cached), bits=blob.hex(),
                                        initial_f32=struct.unpack('>f', blob)[0],
                                        SHA256=sha(folder / 'cached-parameter.bin'),
                                        current_allocated_ELF_backing_observed=True),
                  current_API='void(void *, void *, s32, u8, s32)',
                  current_body_is_6_word_ABI_only_placeholder=True,
                  provider_and_caller_additional_matching_credit=0,
                  source_installed=False, matching_credit=0,
                  complete_interfaces_pointer_provenance_and_execution_pending=True,
                  goal_status='active')
    dest.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('actual_direct_callers', 'original_providers', 'root')}
                     | dict(callers=[dict(function=row['function'], words=row['words'],
                                          site=row['call_VA']) for row in callers],
                            providers={name: row['words'] for name, row in providers.items()})), flush=True)

"""Prove the literal angular builder and factory use a transient vector value."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, SAVED, rw, fields
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness

VECTOR = 'vector'
RNG = 0x150ADA20
REAL = 0x150ADA68
TRIG = 0x151423D8
CREATE = 0x15130280
COPY = 0x10022EC0
RNG_WRITES = {1, 2, 4, 5, 6}
VOLATILE = {1, 2, 3, *range(4, 16), 24, 25, 31}
accepted = (B / 'tools/tests/game_randomized_vector_emitter_1514ff44_match_providers.py').read_text()
node = next(n for n in ast.parse(accepted).body if isinstance(n, ast.FunctionDef) and n.name == 'pointer_uses')
exec(compile(ast.get_source_segment(accepted, node), '<qualified-vector-pointer-provenance>', 'exec'), globals())


def providers_main():
    dest = O / 'providers-v6.json'
    folder = O / 'providers-v6'
    assert not dest.exists() and not folder.exists()
    folder.mkdir()
    rom = (C / 'conker.us.bin').read_bytes()
    image = (B / 'conker/build/conker.us.elf').read_bytes()
    rows = {row['function']: row for row in csv.DictReader((B / 'conker/retail_layout.us.txt').open())}
    byaddr = {int(row['address'], 0): name for name, row in rows.items()}
    programs, captures = {}, {}

    def capture(name):
        if name in captures:
            return
        if name == 'func_150ADA20':
            start, end, section = RNG, REAL, 'game'
        else:
            row = rows[name]
            start, end, section = int(row['address'], 0), int(row['end'], 0), row['section']
        delta = 0x10000000 if section == 'init' else 0x15000000 - 0x2D4B0
        blob = rom[start - delta:end - delta]
        at = elf_slot_offset(image, start, len(blob))
        assert image[at:at + len(blob)] == blob, name
        (folder / (name + '.bin')).write_bytes(blob)
        programs[name] = struct.unpack('>' + str(len(blob)//4) + 'I', blob)
        captures[name] = dict(entry=hex(start), words=len(blob)//4,
                              SHA256=hashlib.sha256(blob).hexdigest(), production_literal_retail=True)

    for name in ('func_15143794', 'func_151423D8', 'func_151D9014',
                 'func_150ADA20', 'func_150ADA68', 'memcpy'):
        capture(name)
    table = 0x8008FCD0
    blob = rom[0x234790:0x2347C0]
    at = elf_slot_offset(image, table, 48)
    assert image[at:at + 48] == blob
    (folder / 'selector-table12.bin').write_bytes(blob)
    entries = struct.unpack('>12I', blob)
    callbacks = {}
    for address in sorted(set(entries)):
        name = byaddr[address]
        capture(name)
        cfg = CFG(programs[name], address)
        assert all(value['target'] == RNG for value in cfg.calls.values())
        summary = cfg.incoming_summary({RNG: dict(reads=[31], writes=sorted(RNG_WRITES))})
        assert not (set(summary['reads']) - (SAVED | {31})), (name, summary)
        live, _ = fp_liveness(cfg, {RNG: (set(), set())})
        assert not (live[cfg.start] & set(range(20)))
        callbacks[name] = dict(**summary, actual_no_incoming_volatile_GP_or_FP_argument=True)
    vec = pointer_uses(programs['func_15143794'], 7, {TRIG: 1})
    assert [(row[1], row[2], row[3]) for row in vec['uses']] == [
        ('write', 0, 4), ('write', 4, 4), ('write', 8, 4)], vec
    event = pointer_uses(programs['func_151D9014'], 5,
                        {None: 0, RNG: 0, REAL: 0, CREATE: 6, COPY: 3})
    assert [(row[1], row[2], row[3]) for row in event['uses']] == [
        ('read', 0, 4), ('read', 4, 4), ('read', 8, 4)], event
    assert event['private_pointer_homes'] == [4]
    assert vec['private_pointer_homes'] == [12]
    assert vec['return_address_artifacts'] == [{2: (VECTOR, 0)}]
    assert event['return_address_artifacts'] == [{}]
    changed = list(programs['func_15143794'])
    assert changed[6] >> 26 == 3
    changed[7] = 0x8FA40034
    try:
        pointer_uses(changed, 7, {TRIG: 1})
    except AssertionError as error:
        assert 'after delay' in str(error)
    else:
        raise AssertionError('Delay-slot forwarding control accepted')
    changed = list(programs['func_151D9014'])
    changed[64] = (changed[64] & ~65535) | 12
    observed = pointer_uses(changed, 5, {None: 0, RNG: 0, REAL: 0, CREATE: 6, COPY: 3})
    assert [(row[2], row[3]) for row in observed['uses']] != [(0, 4), (4, 4), (8, 4)]
    root = CFG(struct.unpack('>162I', (O / 'original-target.bin').read_bytes()), 0x15150178)
    formal = {RNG: set(), REAL: set(), 0x15143794: {4, 5, 6, 7}, 0x151D9014: {4, 5, 6, 7}}
    gp = {target: dict(reads=sorted(SAVED | args | {29, 31}),
                       writes=sorted(RNG_WRITES if target in (RNG, REAL) else VOLATILE))
          for target, args in formal.items()}
    live, _ = root.liveness(gp)
    assert root.calls[70]['target'] == 0x15143794
    assert not ({2, 3} & live[('i', 72)])
    pools = {}
    for name, address, size in (('float-unit-scale', 0x8009F740, 4),
                                ('root-cached-parameter', 0x800A5FF4, 4),
                                ('selector-colors', 0x800AB340, 16)):
        at = elf_slot_offset(image, address, size)
        blob = image[at:at + size]
        (folder / (name + '.bin')).write_bytes(blob)
        pools[name] = dict(address=hex(address), bytes=size, SHA256=hashlib.sha256(blob).hexdigest())
    report = dict(passed=True, captures=captures, selector_table_slots=12,
                  selector_distinct_callbacks=len(callbacks), callbacks=callbacks,
                  selector_entries=[hex(value) for value in entries],
                  vector_builder=vec, event_factory=event,
                  actual_delay_slots_processed_before_call_argument_checks=True,
                  effective_provenance_controls=['vector-forwarded-in-trig-call-delay', 'factory-vector-overread12'],
                  root_vector_is_a_transient12_byte_value_object=True,
                  actual_vector_builder_only_writes_three_floats=True,
                  actual_event_factory_only_reads_three_floats_and_copies_them_into_own_packet=True,
                  factory_vector_identity_not_returned_stored_externally_compared_or_forwarded_to_argument_receiving_child=True,
                  vector_builder_V0_address_artifact_ignored_by_actual_root=True,
                  all_actual_selector_callbacks_zero_GP_FP_formals=True,
                  raw_entry_relative_vector=-12, retail_entry_relative_vector=-16,
                  valid_input_records_and_global_state_disjoint_from_owned_local_frame=True,
                  physical_raw_SP_saved_slots_and_fault_identity_not_claimed=True,
                  arbitrary_out_of_table_selector_extensions_not_real_provider_reachability=True,
                  immutable_pools=pools, source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('captures', 'callbacks', 'selector_entries', 'immutable_pools', 'vector_builder', 'event_factory')}
                     | dict(captured_functions=len(captures))), flush=True)

def main():
    inventory_main();providers_main()

if __name__=="__main__":main()
