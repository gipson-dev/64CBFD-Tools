"""Check both full padders against the frozen owner and independent retail ASM."""
import json, shutil, sys
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc

OWNER = 'generated_50D80'
BASE_GUARDS = p.B / 'conker/retail_word_patches.us.csv'
GUARDS = p.O / 'proposed-guards.csv'
ASM = p.B / 'conker/asm/50D80.s'

def assemble(text, label):
    path = p.O / (label + '.s')
    obj = path.with_suffix('.o')
    if path.exists() or obj.exists():
        assert path.read_bytes() == text.encode() and obj.is_file()
        return obj
    path.write_bytes(text.encode())
    q = p.subprocess.run(['mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300',
                          '-mabi=32', '-I', 'conker/include', '-o', str(obj), str(path)],
                         cwd=p.R, capture_output=True, text=True)
    (p.O / (label + '-as.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0 and not q.stderr, q.stderr[-2000:]
    return obj

def emit(kind, obj, override=None, guards=None):
    overrides=dict(override or {})
    assert 'func_150241B4' not in overrides
    alternate=p.O/('selected-no-unroll.o' if obj==p.O/'selected-owner.o' else 'before-no-unroll.o')
    assert alternate.is_file()
    overrides['func_150241B4']=alternate
    args = dict(word_patches_path=guards or GUARDS, function_objects=overrides)
    if kind == 'generated':
        return pg.emit_padded_assembly(obj, ASM, filename=OWNER, **args)
    text = pc.emit_padded_assembly(obj, p.B / 'conker/retail_layout.us.txt', OWNER, **args)
    # Generic layout omits local jump exports. Restore original names and
    # offsets only; never add, omit, or replace an instruction for comparison.
    start, end, functions, original_labels = pg.parse_retail_slice(ASM)
    labels = {address - start: names for address, names in original_labels.items()}
    seen, offset, lines = set(), 0, []
    for line in text.splitlines():
        if offset in labels and offset not in seen and line.startswith(('.word ', '.reloc ', '.space ')):
            for name in labels[offset]:
                lines.extend(('.globl ' + name, name + ':'))
            seen.add(offset)
        if line.startswith('.space '):
            end = offset + int(line.split()[1].rstrip(','), 0)
            # Some original jump exports lie inside a placeholder's zero gap.
            # Split only that zero-filled gap to retain names at exact offsets.
            for at in sorted(i for i in labels if offset < i < end):
                lines.append('.space 0x%X, 0' % (at - offset))
                offset = at
                for name in labels[at]:
                    lines.extend(('.globl ' + name, name + ':'))
                seen.add(at)
            if offset != end:
                lines.append('.space 0x%X, 0' % (end - offset))
            offset = end
            continue
        lines.append(line)
        if line.startswith('.word '):
            offset += 4
    assert seen == set(labels)
    return '\n'.join(lines) + '\n'

def main():
    import csv,io,struct
    from tools.experiments.game_sequence_time_bracket_15023de0_relation import prove,ri
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN)
    truth,tr=p.payload(p.O/'original-target.o',p.FN)
    relation=prove(raw,refs,truth,tr)
    assert len(json.loads((p.O/'proof-controls.json').read_bytes())['effective_controls'])==11
    before=BASE_GUARDS.read_bytes();reader=csv.DictReader(io.StringIO(before.decode()));header=reader.fieldnames
    assert not any(row['function']==p.FN for row in reader)
    source=[w[0] for w in struct.iter_unpack('>I',raw)];target=[w[0] for w in struct.iter_unpack('>I',truth)]
    edits=[(ri(j),source[ri(j)],new,False) for j,new in enumerate(target) if source[ri(j)]!=new]
    edits.append((46,source[46],source[46],True));edits.sort()
    notes={36:'Preserve null-root branch target across the omitted duplicate cursor word',40:'Move cursor materialization into the symbolically proved entry window',43:'Use the same modulo32 byte distance by cursor minus root',46:'Omit duplicate cursor materialization already proved at entry word40'}
    rows=[]
    for i,old,new,omit in edits:
        relocation_spec=';'.join(kind+':'+symbol for kind,symbol in refs.get(i*4,[])) or '-'
        rows.append(dict(filename=OWNER,function=p.FN,offset=hex(i*4),expected=hex(old),replacement=hex(new),expected_relocations=relocation_spec,replacement_relocations=relocation_spec,note=notes.get(i,'Normalize register allocation proved by closed operand equality and delay-slot CFG'),insert_after='',insert_after_relocations='',omit='true' if omit else 'false'))
    assert len(rows)==73 and sum(row['omit']=='true' for row in rows)==1
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=header,lineterminator='\r\n' if b'\r\n' in before else '\n').writerows(rows)
    GUARDS.write_bytes(before+stream.getvalue().encode())
    results=[]
    for kind in ('generated','generic'):
        base=assemble(emit(kind,p.O/'before.o',guards=BASE_GUARDS),'before-'+kind)
        assert base.read_bytes()==(p.B/'conker/build/src/game/generated_50D80.c.o').read_bytes()
        selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-'+kind)
        reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'},guards=BASE_GUARDS),'original-substitution-'+kind)
        assert selected.read_bytes()==reference.read_bytes()
        assert p.payload(selected,p.FN)==(truth,tr)
        assert same_functions(base,selected,{p.FN})==10
        assert p.normalized_pools(base)==p.normalized_pools(selected)
        results.append(selected)
    assert results[0].read_bytes()==results[1].read_bytes()
    report=dict(function=p.FN,source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),padded_object_sha256=p.sha(results[0]),raw_words=213,retail_words=212,frame=32,raw_byte_exact=False,raw_word_differences=173,guard_rows_added=73,replacement_rows=72,omissions=1,insertions=0,closed_symbolic_entry_and_CFG_operand_equality_proved=True,all10_neighbor_bodies_bindings_and_pools_fixed=True,existing_func150241B4_no_unroll_selector_preserved=True,both_complete_padders_equal=True,independent_original_substitution_equal=True,generic_comparison_original_jump_label_exports=sum(len(v) for v in pg.parse_retail_slice(ASM)[3].values()),generic_overlay_changes_no_words=True,guards_SHA256=p.sha(GUARDS),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
