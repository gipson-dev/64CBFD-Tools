"""Qualify the direct body through both complete padders and original substitution."""
import csv, io, json, shutil, struct, sys
from tools.experiments import game_eight_slot_effect_150e3020_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels

OWNER = 'generated_1104D0'
ASM = p.B / 'conker/asm/1104D0.s'
GUARDS = p.B / 'conker/retail_word_patches.us.csv'

def assemble(text, label):
    path = p.O / (label + '.s')
    obj = path.with_suffix('.o')
    assert not path.exists() and not obj.exists()
    path.write_text(text)
    q = p.subprocess.run(['mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300', '-mabi=32', '-I', 'conker/include', '-o', str(obj), str(path)], cwd=p.R, capture_output=True, text=True)
    (p.O / (label + '-as.log')).write_text(q.stdout + q.stderr)
    assert q.returncode == 0 and not q.stderr, q.stderr
    return obj

def emit(kind, obj, override=None):
    kwargs = dict(word_patches_path=GUARDS, function_objects=override or {})
    if kind == 'generated':
        return pg.emit_padded_assembly(obj, ASM, filename=OWNER, **kwargs)
    rows = list(csv.DictReader(io.StringIO((p.B / 'conker/retail_layout.us.txt').read_text())))
    owned = [r for r in rows if r['filename'] == OWNER]
    start, end, _, _ = pg.parse_retail_slice(ASM)
    assert int(owned[0]['address'], 0) == start
    layout = p.O / 'generic-original-owner-layout.csv'
    base = (p.B / 'conker/retail_layout.us.txt').read_bytes()
    last = owned[-1]
    if int(last['end'], 0) != end:
        assert int(last['address'], 0) < end < int(last['end'], 0)
        old = ','.join(last.values()).encode()
        assert base.count(old) == 1
        base = base.replace(old, old.rsplit(b',', 1)[0] + f',0x{end:X}'.encode())
    if layout.exists():
        assert layout.read_bytes() == base
    else:
        layout.write_bytes(base)
    return restore_labels(pc.emit_padded_assembly(obj, layout, OWNER, **kwargs), ASM)

def main():
    row = json.loads((p.O / 'candidate01-typed-report.json').read_bytes())
    assert row['raw_exact'] and not row['changed_neighbors'] and row['pools_fixed']
    for old, new in [('candidate01-typed-source.c', 'selected-source.c'), ('candidate01-typed.o', 'selected-owner.o')]:
        if (p.O / new).exists():
            assert (p.O / new).read_bytes() == (p.O / old).read_bytes()
        else:
            shutil.copyfile(p.O / old, p.O / new)
    (p.O / 'selected.json').write_bytes((json.dumps(row, indent=2) + '\n').encode())
    raw, refs = p.payload(p.O / 'selected-owner.o', p.FN)
    truth = p.payload(p.O / 'original-target.o', p.FN)
    assert (raw, refs) == truth and len(raw) == 488
    neighbors = len(p.parse_object(p.O / 'before.o')[1]) - 1
    assert same_functions(p.O / 'before.o', p.O / 'selected-owner.o', {p.FN}) == neighbors
    before_alloc, after_alloc = [alloc_pools(p.O / n) for n in ('before.o', 'selected-owner.o')]
    assert {k:v for k,v in before_alloc.items() if k != '.reginfo'} == {k:v for k,v in after_alloc.items() if k != '.reginfo'}
    a,b = before_alloc['.reginfo'],after_alloc['.reginfo']
    assert a[:4] == b[:4] and a[5] == b[5] == ()
    oldmask,newmask,retailmask = [struct.unpack('>6I',v[4]) for v in (a,b,alloc_pools(p.O/'original-target.o')['.reginfo'])]
    assert oldmask == (0xA31FFFFE,0,0xF5FF1,0,0,0x7FF0) and newmask == (0xA31FFFFE,0,0xF5FF7,0,0,0x7FF0)
    assert oldmask[:2]+oldmask[3:] == newmask[:2]+newmask[3:] and oldmask[2]^newmask[2] == 6
    assert retailmask[2] & 4 and not retailmask[2] & 2
    metadata = dict(before_CP1_mask=hex(oldmask[2]),selected_CP1_mask=hex(newmask[2]),actual_original_target_mask=hex(retailmask[2]),added_F2_used_by_original_target=True,only_unused_added_bit_is_caller_saved_F1=True,other_raw_allocatable_sections_fixed=True)
    assert not any(r['function'] == p.FN for r in csv.DictReader(io.StringIO(GUARDS.read_text())))
    outputs = []
    for kind in ('generated', 'generic'):
        before = assemble(emit(kind, p.O / 'before.o'), 'before-' + kind)
        assert before.read_bytes() == (p.O / 'before-padded-owner.o').read_bytes()
        after = assemble(emit(kind, p.O / 'selected-owner.o'), 'selected-' + kind)
        original = assemble(emit(kind, p.O / 'before.o', {p.FN: p.O / 'original-target.o'}), 'original-substitution-' + kind)
        assert after.read_bytes() == original.read_bytes() and p.payload(after, p.FN) == truth
        assert same_functions(before, after, {p.FN}) == neighbors and alloc_pools(before) == alloc_pools(after)
        outputs.append(after)
    assert outputs[0].read_bytes() == outputs[1].read_bytes()
    diag = (p.O / 'candidate01-typed-diagnostics.txt').read_bytes()
    assert diag == (p.O / 'before-diagnostics.txt').read_bytes()
    report = dict(function=p.FN, words=122, frame=32, raw_byte_exact=True, new_guards=0, insertions=0, omissions=0, bindings=len(refs), neighbors=neighbors, padded_allocatable_sections_and_metadata_fixed=True, raw_allocation_metadata_audit=metadata, both_complete_padders_and_original_substitution_equal=True, all_neighbor_bodies_bindings_fixed=True, diagnostics_equal=True, diagnostics_bytes=len(diag), source_sha256=p.sha(p.O / 'selected-source.c'), raw_owner_sha256=p.sha(p.O / 'selected-owner.o'), padded_owner_sha256=p.sha(outputs[0]), guard_ledger_sha256=p.sha(GUARDS), source_installed=False, matching_credit=0)
    (p.O / 'objects-screen.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
