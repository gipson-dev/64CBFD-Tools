"""Independently link the point light at retail and four signed-low boundaries."""

from tools.tests.game_point_light_1515e888_match_qualify import *

LOCAL = "func_1515E278"


def check_control(n):
    raw, refs = payload(PAD, n)
    pairs = {}
    pending = {}
    for k, [(kind, name)] in sorted(refs.items()):
        if kind == "R_MIPS_HI16":
            assert name not in pending
            pending[name] = k
        elif kind == "R_MIPS_LO16":
            hi = pending.pop(name)
            pairs[k] = hi
            pairs[hi] = k
        else:
            assert kind == "R_MIPS_26"
    assert not pending
    for k, [(kind, name)] in refs.items():
        env = dict(SYMBOLS, invalid=SYMBOLS[name] + (65536 if "HI" in kind else 4))
        mutated = dict(refs)
        for at in {k, pairs.get(k, k)}:
            mutated[at] = [(refs[at][0][0], "invalid")]
        wrong = bound_blob(raw, mutated, env)
        assert [i for i, (v, w) in enumerate(zip(wrong, TRUTH[n])) if v != w] == [k // 4], (
            k,
            kind,
            name,
        )
    return len(refs)


def check(out):
    folder = O / out
    folder.mkdir()
    assert json.loads((O / "qual-v9.json").read_bytes())["passed"]
    objects = [
        O / "selected-v7/stage1.o",
        RAW,
        PAD,
        O / "qual-v9-ref.o",
        O / "qual-v9-layout.o",
    ] + [O / ("qual-v9-" + n + ".o") for n in TARGETS]
    controls = sum(check_control(n) for n in TARGETS)
    assert controls == 5
    symbols = sorted({sym for n in TARGETS for r in payload(PAD, n)[1].values() for _, sym in r})
    count = 0
    slots = 0
    for j, obj in enumerate(objects):
        names = TARGETS if j < 5 else (TARGETS[j - 5],)
        ls = subprocess.check_output(["mips-linux-gnu-nm", str(obj)], text=True).splitlines()
        undefined = [x.split()[-1] for x in ls if x.split()[0] == "U"]
        offset = {
            x.split()[-1]: int(x.split()[0], 16)
            for x in ls
            if len(x.split()) == 3 and x.split()[1].lower() == "t"
        }
        assert all(
            v in undefined or v == LOCAL and v in offset
            for n in names
            for row in payload(obj, n)[1].values()
            for _, v in row
        )
        for layout, lo in enumerate([None, 0x7FFC, 0x8000, 0xFFFC, 0]):
            env = dict(SYMBOLS)
            if layout:
                for z, n in enumerate(symbols):
                    env[n] = (
                        0x15300000 + z * 0x10000 + layout * 256
                        if n.startswith("func_") or n == "sinf"
                        else 0x80500000 + z * 0x10000 + lo
                    )
            for z, n in enumerate(undefined):
                if n not in env:
                    env[n] = 0x80A00000 + 4 * z
            base = (env[LOCAL] - offset[LOCAL]) if j < 5 else int(names[0][5:], 16)
            a = folder / f"l{layout}-{j}.ld"
            a.write_text(
                "SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x80F00000 : SUBALIGN(4) { *(.rodata) } }\n"
                % base
                + "\n".join(n + " = 0x%X;" % env[n] for n in undefined)
                + "\n"
            )
            f = a.with_suffix(".elf")
            q = subprocess.run(
                ["mips-linux-gnu-ld", "-T", str(a), "-o", str(f), str(obj)],
                cwd=C,
                capture_output=True,
                text=True,
            )
            a.with_suffix(".log").write_text(q.stdout + q.stderr)
            assert q.returncode == 0 and not (q.stdout or q.stderr), q.stderr[-500:]
            image = f.read_bytes()
            syms = {n: r[1] for _, n, r, _ in symbol_rows(image) if n}
            if j < 5:
                assert syms[LOCAL] == env[LOCAL]
            count += 1
            for n in names:
                raw, refs = payload(obj, n)
                truth = TRUTH[n]
                pos = elf_slot_offset(image, syms[n], len(raw))
                if not layout and j >= 2:
                    assert syms[n] == int(n[5:], 16)
                result = struct.unpack_from(">%dI" % len(truth), image, pos)
                assert result == tuple(bound_blob(raw, refs, env)), (n, j, layout)
                if j < 2:
                    result = transform(result)
                if not layout:
                    assert result == truth
                else:
                    assert [i for i, (x, y) in enumerate(zip(result, truth)) if x != y] == sorted(
                        k // 4 for k in refs
                    )
                for k, [(kind, name)] in refs.items():
                    v = env[name]
                    w = result[k // 4]
                    if "HI" in kind:
                        assert w & 65535 == ((v + 32768) >> 16) & 65535
                    elif "LO" in kind:
                        assert w & 65535 == v & 65535
                    else:
                        assert w == 0xC000000 | ((v >> 2) & 0x3FFFFFF)
                slots += 1
    result = dict(
        passed=True,
        layouts=5,
        GNU_links=count,
        target_slots=slots,
        controls=controls,
        distinct_symbols=symbols,
        source_installed=False,
        new_matching_credit=0,
    )
    (folder / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


def main():
    check("links-v10")
