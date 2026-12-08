"""Qualify the original setup ABI, complete caller and provider boundaries."""
from pathlib import Path
from collections import deque
import csv, hashlib, inspect, json, struct, subprocess, sys

from tools.experiments.game_player_storage_setup_15005290_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, SAVED, rw, fields
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows

ENTRY, PARENT = 0x15005290, 0x15007B3C
ALLOC, RESOURCE, INITIALIZE = 0x10003C40, 0x1502B5C8, 0x150054C4
VOLATILE = {1, 2, 3, *range(4, 16), 24, 25, 31}

def main():
    dest = O / 'interfaces-v5.json'
    assert not dest.exists()
    assert json.loads((O / 'inventory-v2.json').read_bytes())['passed']
    folder = O / 'interfaces-v5'
    assert not folder.exists()
    folder.mkdir()
    pins = json.loads((B / 'fingerprints.json').read_bytes())['inputs']
    rom = (R / 'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest() == pins['conker/conker.us.bin']
    image = (B / 'conker/build/conker.us.elf').read_bytes()
    layout = {r['function']: r for r in csv.DictReader((B / 'conker/retail_layout.us.txt').open())}
    captures, programs = {}, {}
    for name in ('func_15005290', 'func_15007B3C', 'allocate_memory',
                 'func_10003C6C', 'func_1502B5C8', 'func_150054C4',
                 'func_1512ABF8', 'func_1512D238', 'func_15016370'):
        row = layout[name]
        entry, end = int(row['address'], 0), int(row['end'], 0)
        delta = 0x10000000 if row['section'] == 'init' else 0x15000000 - 0x2D4B0
        blob = rom[entry-delta:end-delta]
        programs[name] = struct.unpack('>' + str(len(blob)//4) + 'I', blob)
        (folder / (name + '.bin')).write_bytes(blob)
        at = elf_slot_offset(image, entry, len(blob))
        captures[name] = dict(entry=hex(entry), words=len(blob)//4,
            SHA256=hashlib.sha256(blob).hexdigest(),
            production_literal_retail=image[at:at+len(blob)] == blob)
        out = subprocess.check_output(['mips-linux-gnu-objdump', '-D', '-b',
            'binary', '-m', 'mips:4000', '-EB', '--adjust-vma='+hex(entry),
            str(folder / (name+'.bin'))], text=True)
        (folder / (name+'.disasm.txt')).write_text(out)

    # Resolve the original parent's only computed jump from its complete table.
    table_at = elf_slot_offset(image, 0x80095A50, 45*4)
    table = image[table_at:table_at+45*4]
    targets = struct.unpack('>45I', table)
    assert all(PARENT <= x < PARENT+426*4 and (x-PARENT)%4 == 0 for x in targets)
    (folder / 'parent-jump-table45.bin').write_bytes(table)
    original_cfg_source = inspect.getsource(CFG)
    old = "if f==8:assert rs==31;out=[delay(('r',i))]"
    new = "if f==8:out=[delay(('r',i))] if rs==31 else [delay(('i',j)) for j in INDIRECT[i]]"
    assert original_cfg_source.count(old) == 1
    indirect = {22: sorted({(x-PARENT)//4 for x in targets})}
    env = dict(deque=deque, fields=fields, rw=rw,
               ALL=frozenset(range(32)), INDIRECT=indirect)
    exec(compile(original_cfg_source.replace(old, new), '<qualified-parent-CFG>', 'exec'), env)
    parent = env['CFG'](programs['func_15007B3C'], PARENT)
    assert parent.words[22] == 0x03000008
    assert parent.calls[233]['target'] == ENTRY
    assert parent.calls[235]['target'] == 0x15016370
    next_cfg = CFG(programs['func_15016370'], 0x15016370)
    next_contracts = {v['target']: dict(reads=sorted(SAVED|{29,31}), writes=sorted(VOLATILE))
                      for v in next_cfg.calls.values()}
    next_in = next_cfg.incoming_summary(next_contracts)
    assert not (set(next_in['reads']) - SAVED - {31}), next_in
    next_fp, _ = fp_liveness(next_cfg,
        {v['target']: (set(), set(range(20))) for v in next_cfg.calls.values()})
    assert not next_fp[next_cfg.start] & set(range(20))
    parent_contracts = {v['target']: dict(reads=sorted(SAVED|{4,5,6,7,29,31}),
                                        writes=sorted(VOLATILE))
                        for v in parent.calls.values()}
    parent_contracts[0x15016370] = dict(reads=sorted(SAVED|{29,31}), writes=sorted(VOLATILE))
    live_gp, gp_passes = parent.liveness(parent_contracts)
    live_fp, fp_passes = fp_liveness(parent,
        {v['target']: (set(), set(range(20))) for v in parent.calls.values()})
    post = ('i', 235)
    assert not live_gp[post] & (VOLATILE-{31}), live_gp[post]
    assert not live_fp[post] & set(range(20))
    assert parent.words[231:235] == (0x3C04800C,0x8C84E9F0,0x0D4014A4,0x8FA50030)

    args = {RESOURCE:{4,5,6,7}, ALLOC:{4,5,6,7}, INITIALIZE:{4,5,6,7},
            0x1512ABF8:set(), 0x1512D238:set()}
    root = CFG(programs['func_15005290'], ENTRY)
    incoming = root.incoming_summary({
        t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))
        for t,a in args.items()})
    assert set(incoming['reads'])-SAVED-{31} == {4,5}, incoming
    root_fp, _ = fp_liveness(root, {t:(set(),set(range(20))) for t in args})
    assert not root_fp[root.start]&set(range(20))
    a = programs['allocate_memory']
    assert len(a) == 11 and a[0] == 0x27BDFFE0
    assert ((a[5]&0x3ffffff)<<2 | 0x10000000) == 0x10003C6C
    assert a[1:5] == (0xAFBF001C,0xAFA7002C,0x8FAE002C,0x00003825)
    assert a[6] == 0xAFAE0010
    symbols = {name: row[1] for _,name,row,_ in symbol_rows(image) if name}
    addresses = {n:hex(symbols[n]) for n in
        ('D_800DC020','D_80089550','D_80082FA0','D_800DBFF0',
         'D_800DC2B0','D_800DC2A0','D_800BE2B0','D_800DBFF4',
         'D_800BE620','D_800894B0','D_800DC010')}
    assert int(addresses['D_800DC2A0'],0) == 0x800DC2A0
    q = dict(passed=True, function='func_15005290',
        role='load player resource and allocate/initialize per-player storage',
        API='void(s32 resourceKey, s32 setupMode)', original_words=141,
        original_frame=112, incoming_GP_arguments=[4,5], incoming_FP_arguments=[],
        actual_parent='func_15007B3C', parent_words=426,
        original_parent_jump_table_entries=45,
        complete_parent_CFG_states=len(parent.edges),
        root_call_index=233, original_call_VA='0x15007EE0',
        arg0='live D_800BE9F0 word',arg1='parent SP+0x30 loaded in JAL delay',
        root_return_and_volatile_GP_FP_dead_at_parent=True,
        first_following_callee='func_15016370',first_following_callee_words=len(next_cfg.words),
        parent_post_live_GP=sorted(live_gp[post]),parent_post_live_FP=sorted(live_fp[post]),
        GP_liveness_passes=gp_passes,FP_liveness_passes=fp_passes,
        resource_API='void *(s32 *byteSize, u32 depth, ...)',
        resource_depth=3, resource_path=['12','full resourceKey','8'],
        size_output_bytes=4, resource_count='low16(u32(byteSize)/24)',
        allocation_API='s32(s32 size, s32 region, s32 policy, s32 flag)',
        allocation_wrapper_words=11,allocator_downstream='func_10003C6C',
        allocator_downstream_stack_word='original fourth wrapper arg becomes fifth; fourth is zero',
        initialized_record_API='s32(u8 *record, u32 index, s16 resourceKey, s32 setupMode)',
        initialized_record_required_bytes=0x9A0,initializer_return_dead=True,
        root_record_address_captured_before_per_record_allocation=True,
        initial_allocation_count='u32(D_80082FA0)+1 modulo32 captured once',
        initial_allocation_strides=[0x9A0,0xB0,64,64],
        pointer_pair='D_800DC2A0 holds two direct pointer slots at +0 and +4',
        pointer_pair_bytes=8,record_pointer_stride=0x9A0,
        per_record_pointer_stride=4,per_record_flag_stride=1,
        loop_is_at_least_once=True,loop_index_and_offsets_modulo32=True,
        loop_bound='live unsigned D_80082FA0 after each initializer; continue if bound>=incremented index',
        per_record_allocation_size='live D_800BE620<<1 modulo32',
        initializer_resourceKey_is_sign_extended_low16=True,
        final_allocation_size='live u32(D_80082FA0)*0x9A0+0x9A0 modulo32',
        addresses=addresses,captures=captures,
        all_input_semantics_memory_extents_and_native_qualification_pending=True,
        source_installed=False,candidate_compiles=0,matching_credit=0,
        Claude_calls_attempted=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('captures','addresses')}),flush=True)

if __name__ == '__main__':
    main()
