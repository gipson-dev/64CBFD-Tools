"""Qualify the direct body through both complete padders and original substitution."""
import csv, io, json, shutil, struct, sys
from tools.experiments import game_owner_sine_color_150f0e48_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels

OWNER = 'generated_11C2B0'
ASM = p.B / 'conker/asm/11C2B0.s'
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
    row = json.loads((p.O / 'candidate04-early-state-report.json').read_bytes())
    assert row['raw_exact'] and not row['changed_neighbors'] and row['pools_fixed']
    for old, new in [('candidate04-early-state-source.c', 'selected-source.c'), ('candidate04-early-state.o', 'selected-owner.o')]:
        assert not (p.O / new).exists()
        shutil.copyfile(p.O / old, p.O / new)
    (p.O / 'selected.json').write_bytes((json.dumps(row, indent=2) + '\n').encode())
    raw, refs = p.payload(p.O / 'selected-owner.o', p.FN)
    truth = p.payload(p.O / 'original-target.o', p.FN)
    assert (raw, refs) == truth and len(raw) == 472
    neighbors = len(p.parse_object(p.O / 'before.o')[1]) - 1
    assert same_functions(p.O / 'before.o', p.O / 'selected-owner.o', {p.FN}) == neighbors
    before_alloc, after_alloc = [alloc_pools(p.O / n) for n in ('before.o', 'selected-owner.o')]
    assert before_alloc == after_alloc, ('Raw allocation metadata requires separate investigation', before_alloc, after_alloc)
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
    diag = (p.O / 'candidate04-early-state-diagnostics.txt').read_bytes()
    assert diag == (p.O / 'before-diagnostics.txt').read_bytes()
    report = dict(function=p.FN, words=118, frame=32, raw_byte_exact=True, new_guards=0, insertions=0, omissions=0, bindings=len(refs), neighbors=neighbors, raw_and_padded_allocatable_sections_and_metadata_fixed=True, both_complete_padders_and_original_substitution_equal=True, all_neighbor_bodies_bindings_fixed=True, diagnostics_equal=True, diagnostics_bytes=len(diag), source_sha256=p.sha(p.O / 'selected-source.c'), raw_owner_sha256=p.sha(p.O / 'selected-owner.o'), padded_owner_sha256=p.sha(outputs[0]), guard_ledger_sha256=p.sha(GUARDS), source_installed=False, matching_credit=0)
    (p.O / 'objects-screen.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
