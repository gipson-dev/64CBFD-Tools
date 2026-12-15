"""Link the IDO and assembled owners, checking signed-low carries separately."""

from tools.tests.game_ground_emitter_151ce6d0_match_qualify import *

VA = 0x151CE6D0


def link(d, p, i, layout, syms):
    blob, refs = payload(p, FN)
    root = {v for row in refs.values() for _, v in row}
    ls = subprocess.check_output(["mips-linux-gnu-nm", str(p)], text=True).splitlines()
    undefined = [x.split()[-1] for x in ls if x.split()[0] == "U"]
    assert root - set(undefined) == ({".rodata"} if i == 0 else set()), root - set(undefined)
    (offset,) = [int(x.split()[0], 16) for x in ls if x.split()[-1] == FN]
    env = dict(syms)
    for j, n in enumerate(undefined):
        if n not in env:
            env[n] = 0x80A00000 + 4 * j
    base = VA - offset
    a = d / f"l{layout}-{i}.ld"
    a.write_text(
        "SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x%X : SUBALIGN(4) { *(.rodata) } }\n"
        % (base, syms[".rodata"])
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
    assert addr == VA, hex(addr)
    pos = elf_slot_offset(elf, addr, len(blob))
    ws = struct.unpack_from(">212I", elf, pos)
    assert ws == tuple(bound_blob(blob, refs, env)), (p, layout)
    for hi, lo, n in [(82, 84, "D_800AAFFC"), (88, 107, "D_800AB000"), (111, 112, "D_800AB004")]:
        x = env[n]
        assert ws[hi] & 65535 == ((x + 32768) >> 16) & 65535 and ws[lo] & 65535 == x & 65535
        if i == 0:
            j = elf_slot_offset(elf, x, 4)
            assert elf[j : j + 4] == struct.pack(
                ">f", {"D_800AAFFC": -1308, "D_800AB000": 409, "D_800AB004": 0.001}[n]
            )
    return ws


def main():
    d = O / "links-v13"
    d.mkdir()
    assert json.loads((O / "qualification-v12.json").read_bytes())["passed"]
    objs = [
        RAW,
        O / "selected-v12-padded.o",
        O / "reference-v12.o",
        O / "original-v11.o",
        O / "layout-v12.o",
    ]
    data, refs = payload(objs[1], FN)
    assert all(payload(o, FN) == (data, refs) for o in objs[2:])
    names = sorted({name for row in refs.values() for _, name in row})
    assert len(refs) == 27 and len(names) == 14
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
        assert [j for j, (x, y) in enumerate(zip(truth, bad)) if x != y] == [k // 4], k
        controls += 1
    pool = pool_check(RAW)
    layouts = [None, 0x7FFC, 0x8000, 0xFFFC, 0]
    for layout, lo in enumerate(layouts):
        syms = dict(SYMBOLS)
        syms[".rodata"] = 0x800AAF40
        if layout:
            for j, t in enumerate(names):
                syms[t] = (
                    0x15040000 + j * 0x10000 + layout * 0x100
                    if t.startswith("func_")
                    else 0x80500000 + j * 0x10000 + lo
                )
            syms[".rodata"] = 0x80700000 + lo - 188
            for addend, n in pool.items():
                syms[n] = syms[".rodata"] + addend
        results = [link(d, p, i, layout, syms) for i, p in enumerate(objs)]
        assert all(r == results[0] for r in results)
        if not layout:
            assert results[0] == truth
        else:
            assert [i for i, (x, y) in enumerate(zip(truth, results[0])) if x != y] == sorted(
                k // 4 for k in refs
            )
    r = dict(
        passed=True,
        raw_and_reference_links=25,
        layouts=len(layouts),
        independent_binding_controls=controls,
        relocations=27,
        distinct_symbols=names,
        pool_slots=3,
        source_installed=False,
        new_matching_credit=0,
    )
    (d / "result.json").write_text(json.dumps(r, indent=2) + "\n")
    print(r)
