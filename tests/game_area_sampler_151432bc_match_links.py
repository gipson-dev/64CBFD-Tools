"""Check the slot with independent GNU relinks and rebase every active binding."""

from tools.tests.game_area_sampler_151432bc_match_padding import *

VA = 0x151432BC


def link(d, p, i, layout, syms, names):
    blob, refs = payload(p, FN)
    root = {v for row in refs.values() for _, v in row}
    assert root == set(names)
    ls = subprocess.check_output(["mips-linux-gnu-nm", str(p)], text=True).splitlines()
    undefined = [x.split()[-1] for x in ls if x.split()[0] == "U"]
    assert root - set(undefined) == ({"func_151423D8"} if i < 3 else set())
    (offset,) = [int(x.split()[0], 16) for x in ls if x.split()[-1] == FN]
    env = dict(syms)
    for j, n in enumerate(undefined):
        if n not in env:
            env[n] = 0x80A00000 + 4 * j
    base = env["func_151423D8"] - 0xA68 if i < 3 else 0x15100000
    if i < 3 and not layout:
        assert base + offset == VA
    a = d / f"l{layout}-{i}.ld"
    a.write_text(
        "SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x80410000 : SUBALIGN(4) { *(.rodata) } }\n"
        % base
        + "\n".join(n + " = 0x%X;" % env[n] for n in undefined)
        + "\n"
    )
    f = a.with_suffix(".elf")
    q = subprocess.run(
        ["mips-linux-gnu-ld", "-T", str(a), "-o", str(f), str(p)],
        cwd=C,
        capture_output=True,
        text=True,
    )
    a.with_suffix(".log").write_text(q.stdout + q.stderr)
    assert q.returncode == 0 and not (q.stdout or q.stderr), q.stderr[-500:]
    elf = f.read_bytes()
    (addr,) = [r[1] for _, n, r, _ in symbol_rows(elf) if n == FN]
    pos = elf_slot_offset(elf, addr, len(blob))
    ws = struct.unpack_from(">%dI" % (len(blob) // 4), elf, pos)
    assert ws == tuple(bound_blob(blob, refs, env))
    x = env["D_800A5644"]
    assert ws[45] & 65535 == ((x + 32768) >> 16) & 65535 and ws[46] & 65535 == x & 65535
    return schedule(ws) if len(ws) == 252 else list(ws)


def main():
    d = O / "rebase-v14c"
    d.mkdir()
    assert json.loads((O / "proof-v13c/result.json").read_bytes())["passed"]
    objs = [
        ROOT / "stage1.o",
        ROOT / "stage2.o",
        O / "pad-v12/owner.o",
        O / "proof-v13c/original.o",
        O / "proof-v13/original.o",
    ]
    n = ["func_151423D8", "func_150ADA20", "func_150ADA68", "D_800A5644"]
    data, refs = payload(objs[2], FN)
    assert payload(objs[3], FN) == (data, refs)
    assert len(refs) == 14
    controls = 0
    for k, [(typ, name)] in refs.items():
        syms = dict(SYMBOLS)
        syms["alternate"] = syms[name] + (0x10000 if "HI" in typ else 4)
        broken = dict(refs)
        broken.update(
            {
                pos: [(tp, "alternate")]
                for pos, [(tp, nm)] in refs.items()
                if pos == k or (nm == name and "MIPS_26" not in typ)
            }
        )
        bad = bound_blob(data, broken, syms)
        assert [j for j, (x, y) in enumerate(zip(truth, bad)) if x != y] == [k // 4]
        controls += 1
    for layout, lo in enumerate([None, 0x7FFC, 0x8000, 0xFFFC, 0]):
        syms = dict(SYMBOLS)
        syms["D_7FFFFFC0"] = 0x7FFFFFC0
        if layout:
            syms[n[-1]] = 0x80500000 + lo
            for j, t in enumerate(n[:3]):
                syms[t] = 0x15040000 + j * 0x10000 + layout * 0x100 + (0xA68 if j == 0 else 0)
        results = [
            link(d, o, i, layout, syms, n + (["D_7FFFFFC0"] if i == 4 else []))
            for i, o in enumerate(objs)
        ]
        assert all(r == results[0] for r in results)
        if not layout:
            assert results[0] == list(truth)
        else:
            assert [i for i, (x, y) in enumerate(zip(truth, results[0])) if x != y] == sorted(
                k // 4 for k in refs
            )
    r = dict(
        passed=True,
        raw_and_reference_links=25,
        layouts=5,
        distinct_binding_controls=controls,
        original_unmodified_relocations=16,
        actual_relocations=14,
        unchanged_original_asm=True,
        source_installed=False,
        new_matching_credit=0,
    )
    (d / "result.json").write_text(json.dumps(r, indent=2) + "\n")
    print(r)
