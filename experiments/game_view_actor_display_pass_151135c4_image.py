"""Private zero-exclusion ELF prediction; actual Make/production remain open."""
import json, struct,shutil
from collections import Counter, defaultdict, deque
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers, token
from tools.check_game_data_layout import audit_layout

def check_literal_image(before,actual,truth):
    import hashlib
    assert hashlib.sha256(before).hexdigest()=='c91e80d283dd31f1c8fedc3b4abb37223db1303067085a48806fd793832ebe36'
    assert hashlib.sha256(truth).hexdigest()=='6fb32e0fd223bedc26d5844fd52346f3a6bce2d1bb0a3d5d11cbd414abf33bf0'
    expected=bytearray(before);at=elf_slot_offset(before,0x151135c4,528);expected[at:at+528]=truth
    rows=[(pos,row) for pos,name,row,_ in symbol_rows(before) if name==p.FN]
    assert len(rows)==1 and rows[0][1][1:3]==(0x151135c4,12)
    struct.pack_into('>I',expected,rows[0][0]+8,528)
    if expected!=actual:raise ValueError('View actor display pass whole-image gate rejected an undeclared change')
    return sum(a!=b for a,b in zip(before,actual))

def link(obj, label,caller=None):
    key = 'build/src/game/generated_13D350.c.o'
    script = (p.B / 'conker/build/conker.ld').read_text()
    assert script.count(key) == 1
    script = script.replace(key, obj.relative_to(p.C).as_posix())
    if caller is not None:
        key='build/src/game_45B80.c.o';assert script.count(key)==1;script=script.replace(key,caller.relative_to(p.C).as_posix())
    path, elf = p.O / (label + '-r2.ld'), p.O / (label + '-r2.elf')
    assert not path.exists() and not elf.exists()
    path.write_bytes(script.encode())
    args = ['mips-linux-gnu-ld', '-T', path.relative_to(p.C).as_posix(),
            *['-T' + name for name in ('undefined_syms.us.txt', 'undefined_funcs.us.txt',
                                      'undefined_syms_auto.txt', 'undefined_funcs_auto.txt')],
            '--no-check-sections', '--no-warn-mismatch', '-o', elf.relative_to(p.C).as_posix()]
    q = p.subprocess.run(args, cwd=p.C, capture_output=True, text=True)
    (p.O / (label + '-link.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0, q.stderr[-2000:]
    canonical=p.O/(label+'.elf')
    if canonical.exists():assert canonical.read_bytes()==elf.read_bytes()
    else:shutil.copyfile(elf,canonical)
    return canonical

def main():
    baseline = link(p.B / 'conker/build/src/game/generated_13D350.c.o', 'independent-baseline')
    before = (p.B / 'conker/build/conker.us.elf').read_bytes()
    assert baseline.read_bytes() == before
    reference = link(p.O / 'original-substitution-labeled-generated.o', 'independent-reference')
    candidate = link(p.O / 'selected-generated.o', 'candidate-link',p.O/'caller-selected-padded.o')
    expected = bytearray(before)
    truth = (p.O / 'original-target.bin').read_bytes()
    at = elf_slot_offset(before, 0x151135C4, 528)
    changed_code = sum(a != b for a, b in zip(before[at:at + 528], truth))
    expected[at:at + 528] = truth
    hits = [(pos, row) for pos, name, row, _ in symbol_rows(expected) if name == p.FN]
    assert len(hits) == 1
    pos, row = hits[0]
    assert row[1:3] == (0x151135C4, 12)
    struct.pack_into('>I', expected, pos + 8, 528)
    ref = reference.read_bytes()
    old_headers, new_headers = headers(expected), headers(ref)
    assert old_headers == new_headers and expected[:52] == ref[:52] and len(expected) == len(ref)
    old, new = symbol_rows(expected), symbol_rows(ref)
    assert Counter(token(name, row) for _, name, row, _ in old) == Counter(token(name, row) for _, name, row, _ in new)
    records = defaultdict(deque)
    for _, name, row, _ in old:
        records[token(name, row)].append(row)
    pool = bytearray(old_headers['.strtab'][5])
    covered = bytearray(len(pool))
    covered[0] = 1
    for pos, name, row, _ in new:
        prior = records[token(name, row)].popleft()
        struct.pack_into('>IIIBBH', expected, pos, row[0], *prior[1:])
        start, encoded = row[0], name.encode() + b'\0'
        assert start + len(encoded) <= len(pool)
        for i, value in enumerate(encoded):
            assert not covered[start + i] or pool[start + i] == value
            pool[start + i], covered[start + i] = value, 1
    assert not any(records.values()) and all(covered)
    start = old_headers['.strtab'][4]
    expected[start:start + len(pool)] = pool
    assert expected == ref == candidate.read_bytes()
    assert check_literal_image(before,candidate.read_bytes(),truth)==sum(a!=b for a,b in zip(before,expected))
    (p.O / 'predicted.elf').write_bytes(expected)
    by_name, fixed = defaultdict(list), 0
    for _, name, row, _ in symbol_rows(expected):
        by_name[name].append(row)
    for _, name, row, _ in symbol_rows(before):
        if name == p.FN or row[3] & 15 != 2 or not row[2] or row[5] == 0:
            continue
        hit = by_name[name]
        assert len(hit) == 1 and hit[0][1:3] == row[1:3]
        va, size = row[1:3]
        a, b = elf_slot_offset(before, va, size), elf_slot_offset(expected, va, size)
        assert before[a:a + size] == expected[b:b + size]
        fixed += 1
    protected = audit_layout(candidate, p.C)
    assert protected['exact'] and protected['different_bytes'] == 0
    report = dict(function=p.FN, baseline_link_reproduced=True,
                  independent_before_C_original_ASM_reference=True, strict_predicted_ELF_equal=True,
                  changed_bytes=sum(a != b for a, b in zip(before, expected)), changed_code_bytes=changed_code,
                  target_extent_before=12, target_extent_after=528,retail_body_words=132,retail_slot_words=132,retained_alignment_words=0,unchanged_owner_neighbors=33,
                  metadata_permutations=sum(a[1] != b[1] for a, b in zip(old, new)),
                  other_named_functions_fixed=fixed, protected_data=protected,
                  predicted_ELF_sha256=p.sha(p.O / 'predicted.elf'), exclusions=0,
                  raw_target_byte_exact=False, guards_added=9, insertions=0, omissions=0,
                  source_installed=False, matching_credit=0, actual_Make_and_production_pending=True)
    (p.O / 'image-screen.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
