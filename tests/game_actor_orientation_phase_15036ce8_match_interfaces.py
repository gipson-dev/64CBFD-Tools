"""Minimum original argument flow, typed SDK32 calls and immutable table captures."""
from tools.tests.game_actor_orientation_phase_15036ce8_match_native import *
import ast
import re
from collections import deque

TYPES = '''
typedef struct{u8 retained00[4];u8 identity;u8 retained05[0x31F];u8*state;u8 retained328[4];}NativeActor;
typedef struct{f32 field00;u8 retained04[0x36];s16 field3A;u8 retained3C[4];s16 field40;u8 retained42[6];}NativeState;
typedef struct{u8 retained00[0x2F8];u16 flags;u8 retained2FA[6];}NativeFlags;
'''


def gpr_decoder():
    source = (B / 'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    node = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == 'gpr_effects')
    scope = {}
    exec(compile(ast.get_source_segment(source, node), '<frozen-GPR-operand-decoder>', 'exec'), scope)
    return scope['gpr_effects']


def argument_flow():
    words = struct.unpack('>147I', (O / 'original-target.bin').read_bytes())
    table = struct.unpack('>64I', original_table())
    targets = {(value - ENTRY) // 4 for value in table}
    effects = gpr_decoder()
    pending, seen, visited, calls, returns = deque([(0, frozenset((4, 5, 6, 7)))]), set(), set(), set(), set()

    def apply(index, incoming):
        assert 0 <= index < len(words), index
        visited.add(index)
        reads, writes = effects(words[index])
        assert not reads & incoming, ('Incoming root argument is consumed', index, reads & incoming)
        return incoming - writes

    while pending:
        index, incoming = pending.popleft()
        if (index, incoming) in seen:
            continue
        seen.add((index, incoming))
        after = apply(index, incoming)
        word = words[index]
        op, rs, rt, fn = word >> 26, word >> 21 & 31, word >> 16 & 31, word & 63
        if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or op == 17 and rs == 8:
            offset = ((word & 65535) ^ 32768) - 32768
            delayed = apply(index + 1, after)
            pending.append((index + 1 + offset, delayed))
            likely = (op in (20, 21, 22, 23) or op == 1 and rt in (2, 3) or op == 17 and rt & 2)
            pending.append((index + 2, after if likely else delayed))
        elif op == 3:
            delayed = apply(index + 1, after)
            assert not delayed, ('Not all outgoing register lanes are defined', index, delayed)
            calls.add(index)
            pending.append((index + 2, delayed))
        elif op == 0 and fn == 8:
            delayed = apply(index + 1, after)
            if rs == 31:
                returns.add(index)
            else:
                assert rs == 24
                pending.extend((target, delayed) for target in targets)
        else:
            pending.append((index + 1, after))
    assert visited == set(range(147)) and calls == {113, 136} and returns == {145}
    return dict(all147_words_covered=True, input_A0_A3_never_consumed_before_definition=True,
                actual_switch_targets=sorted(targets), direct_call_indices=sorted(calls),
                minimum_root_API='void(void); result not consumed by any observed original caller',
                original_caller_execution_not_claimed=True)


def main():
    dest = O / 'interfaces-v13.json'
    assert not dest.exists()
    inventory = json.loads((O / 'inventory-v4.json').read_bytes())
    assert not inventory['actual_direct_callers'] and not inventory['unowned_literal_JALs']
    assert inventory['exact_word_pointer_literals'] == ['0x22d044']
    flow = argument_flow()
    pins = ('sizeof(void*)==4', 'sizeof(f32)==4', 'sizeof(s32)==4', 'sizeof(u16)==2', 'sizeof(u8)==1',
            'sizeof(NativeActor)==0x32C', '(u32)&((NativeActor*)0)->identity==4',
            '(u32)&((NativeActor*)0)->state==0x324', 'sizeof(NativeState)==72',
            '(u32)&((NativeState*)0)->field3A==0x3A', '(u32)&((NativeState*)0)->field40==0x40',
            '(u32)&((NativeFlags*)0)->flags==0x2F8', 'sizeof(NativeFlags)==768')
    base = HEADER + TYPES
    positive = base + '''void(*volatile root)(void)=func_15036CE8;
OrientationPhaseQuery15036CE8 volatile query=func_150379DC;
OrientationPhaseApply15036CE8 volatile apply=func_15038620;
void pins(void){
''' + ''.join('switch(0){case 0:case ((' + pin + ')?1:0):break;}\n' for pin in pins) + '}\n'
    cases = {
        'positive': positive,
        'bad-layout': positive.replace('sizeof(NativeState)==72', 'sizeof(NativeState)==68'),
        'bad-return': base + 's32 func_15036CE8(void){return 0;}\n',
        'bad-root-arity': base + 'void probe(void){func_15036CE8(1);}\n',
        'bad-query-float': base + 's32 func_150379DC(f32*,s32,s32,s32,f64,s32,s32);\n',
        'bad-apply-arity': base + 'void probe(void){func_15038620(0,0,NULL,0,0,0,0,0,0,0,0,0);}\n',
    }
    command = json.loads((O / 'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][0]
    cc = command[:command.index('-o')]
    compiles = []
    for compiler, flags, cwd in (('ido', cc, C), ('native', native_command('-O2') + ['-c'], R)):
        for name, source in cases.items():
            path = O / ('abi-v13-' + compiler + '-' + name + '.c')
            obj = path.with_suffix('.o')
            assert not path.exists() and not obj.exists()
            path.write_text(source)
            q = subprocess.run(flags + ['-o', obj.relative_to(cwd).as_posix(), path.relative_to(cwd).as_posix()],
                               cwd=cwd, capture_output=True, text=True)
            path.with_suffix('.log').write_text(q.stdout + q.stderr)
            assert (q.returncode == 0) if name == 'positive' else (q.returncode != 0), (compiler, name, q.stderr)
            if compiler == 'native' and name == 'positive':
                assert not (q.stdout or q.stderr), q.stderr
            compiles.append(dict(compiler=compiler, case=name, exit_code=q.returncode))
    rom = (C / 'conker.us.bin').read_bytes()
    elf = (B / 'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest() == json.loads((B / 'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    captures = []
    for filename, start, address, size in (('23CD10.rodata.s', 0x23cd14, TABLE, 256),
                                           ('22D040.rodata.s', 0x22d040, 0x80088580, 48)):
        snapshot = O / ('original-' + filename.replace('.', '-') + '-v13.s')
        frozen_source = B / ('conker/asm/data/' + filename)
        source_path = snapshot if snapshot.exists() else frozen_source if frozen_source.exists() else R / ('conker/asm/data/' + filename)
        source = source_path.read_bytes()
        rows = re.findall(rb'/\* ([0-9A-F]+) ([0-9A-F]{8}) ([0-9A-F]{8}) \*/', source)
        measured = {int(offset, 16): (int(va, 16), int(value, 16)) for offset, va, value in rows}
        assert [(measured[offset][0], measured[offset][1]) for offset in range(start, start + size, 4)] == [
            (address + 4 * i, value) for i, value in enumerate(struct.unpack('>' + str(size // 4) + 'I', rom[start:start + size]))]
        at = elf_slot_offset(elf, address, size)
        assert elf[at:at + size] == rom[start:start + size]
        if not snapshot.exists():
            snapshot.write_bytes(source)
        captures.append(dict(snapshot=snapshot.name, SHA256=sha(snapshot), old_baseline_source_present=frozen_source.exists(),
                             original_ROM_and_frozen_ELF_range_equal=True, address=hex(address), bytes=size))
    provider_inputs = {}
    for name, meta in inventory['original_providers'].items():
        words = struct.unpack('>' + str(meta['words']) + 'I', (O / 'inventory-v4' / (name + '.bin')).read_bytes())
        frame = 65536 - (words[0] & 65535)
        assert words[0] >> 16 == 0x27bd
        loads = []
        for index, word in enumerate(words):
            op, rs = word >> 26, word >> 21 & 31
            offset = ((word & 65535) ^ 32768) - 32768
            if rs == 29 and offset >= frame and op in (32, 33, 35, 36, 37, 49):
                loads.append(dict(index=index, opcode=op, incoming_offset=offset - frame))
        provider_inputs[name] = dict(frame=frame, incoming_loads=loads,
                                    word_count=meta['words'], SHA256=meta['SHA256'],
                                    called_original_body_executed=False, matching_credit=0)
    assert any(row['incoming_offset'] == 16 and row['opcode'] == 49 for row in provider_inputs['func_150379DC']['incoming_loads'])
    result = dict(passed=True, minimum_root_and_typed_provider_contracts_checked=True,
                  SDK_layout_pins=len(pins), effective_type_layout_arity_rejects=10, compiles=compiles,
                  original_argument_flow=flow, original_query_and_apply_lanes=[7, 13],
                  provider_formal_narrowings_and_general_return_types_not_inferred=True,
                  provider_incoming_loads=provider_inputs, qualified_extra_ASM_snapshots=captures,
                  prior_baseline_not_rewritten=True, original_switch_capture=sha(O / 'original-switch-v9.bin'),
                  literal_pointer_VA='80088584', literal_pointer_ROM='22D044',
                  literal_region_purpose_and_actual_indirect_caller_unestablished=True,
                  no_original_caller_execution_claim=True, both_providers_unmatched_unexecuted_uncredited=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key not in ('compiles', 'provider_incoming_loads')}), flush=True)


if __name__ == '__main__':
    main()
