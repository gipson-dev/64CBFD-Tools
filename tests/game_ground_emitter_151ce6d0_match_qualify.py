from tools.experiments.game_ground_emitter_151ce6d0_match import *

truth = struct.unpack(">212I", (O / "original-target.bin").read_bytes())
assert (
    sha(O / "original-target.bin")
    == json.loads((O / "map-v2.json").read_bytes())["target"]["retail_sha256"]
)
from tools import pad_generated_object as pg

sys.modules["pad_generated_object"] = pg
from tools import pad_c_object as pc

RAW = O / "selected-v12-owner.o"
BEFORE = O / "baseline-v4-owner.o"
ENTRY = 0x151CE6D0
BEFORE_GUARDS = B / "conker/retail_word_patches.us.csv"
GUARDS = O / "selected-guards-v11.csv"


def assemble(text, label):
    src = O / (label + ".s")
    obj = O / (label + ".o")
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    cmd = [
        "mips-linux-gnu-as",
        "-EB",
        "-mtune=vr4300",
        "-march=vr4300",
        "-mabi=32",
        "-I",
        "include",
        "-o",
        obj.relative_to(C).as_posix(),
        src.relative_to(C).as_posix(),
    ]
    q = subprocess.run(cmd, cwd=C, capture_output=True, text=True)
    (O / (label + "-assembly.log")).write_text(q.stdout + q.stderr)
    assert q.returncode == 0 and not (q.stdout or q.stderr), q.stderr
    return obj


def identities(p):
    text, fs, rs = parse_object(p)
    return {
        n: dict(
            body=hashlib.sha256(text[f["value"] : f["value"] + f["size"]]).hexdigest(),
            size=f["size"],
            refs={
                str(at - f["value"]): [list(v) for v in rows]
                for at, rows in rs.items()
                if f["value"] <= at < f["value"] + f["size"]
            },
        )
        for n, f in fs.items()
    }


def pool_check(obj):
    earlier = normalized_pools(BEFORE)
    new = normalized_pools(obj)
    assert (
        earlier[".data"] == new[".data"] == None
        and earlier[".rodata"][1] == new[".rodata"][1] == ()
    )
    before = earlier[".rodata"][0]
    after = new[".rodata"][0]
    rom = C / "conker.us.bin"
    assert (
        sha(rom)
        == json.loads((B / "fingerprints.json").read_bytes())["inputs"]["conker/conker.us.bin"]
    )
    with rom.open("rb") as f:
        f.seek(0x24FAB0)
        values = f.read(24)
    elf = (B / "conker/build/conker.us.elf").read_bytes()
    assert values == struct.pack(">6f", 5624, 3973, 1.0e-10, -1308, 409, 0.001)
    addr = elf_slot_offset(elf, 0x800AAFF0, 24)
    assert elf[addr : addr + 24] == values
    assert (
        len(before) == 192
        and before[-4:] == bytes(4)
        and after == before[:188] + values[12:] + bytes(8)
    )
    return {188 + 4 * i: "D_%08X" % (0x800AAFFC + 4 * i) for i in range(3)}


def derive(obj):
    source, refs = payload(obj, FN)
    assert len(source) == 848 and len(refs) == 27
    assert tuple(bound_blob(source, refs, {**SYMBOLS, ".rodata": 0x800AAF40})) == truth
    pool = pool_check(obj)
    mapped = {}
    pending = None
    used = []
    new = bytearray(source)
    for at, rows in sorted(refs.items()):
        assert len(rows) == 1
        k, n = rows[0]
        if n != ".rodata":
            mapped[at] = rows
            continue
        code = int.from_bytes(source[at : at + 4], "big")
        if k == "R_MIPS_HI16":
            assert pending is None and code == 0x3C010000
            pending = at
            continue
        assert k == "R_MIPS_LO16" and pending != None and code >> 21 == 0x621
        index = code & 65535
        name = pool[index]
        used.append(index)
        assert SYMBOLS[name] == int(name[2:], 16)
        mapped[pending] = [("R_MIPS_HI16", name)]
        mapped[at] = [(k, name)]
        new[at + 2 : at + 4] = bytes(2)
        pending = None
    assert pending is None and used == [188, 192, 196]
    assert tuple(bound_blob(bytes(new), mapped, SYMBOLS)) == truth
    extra = []
    for at in sorted(mapped):
        if refs[at] == mapped[at]:
            continue
        oldword, newword = (int.from_bytes(x[at : at + 4], "big") for x in (source, new))
        a, b = (":".join(x[at][0]) for x in (refs, mapped))
        extra.append(
            f"{OWNER},{FN},0x{at:03X},0x{oldword:08X},0x{newword:08X},{a},{b},Bind the ground effect float to its original literal slot,,,false"
        )
    assert len(extra) == 6
    return (bytes(new), mapped), ("\n".join(extra) + "\n").encode()


def reference():
    txt = (B / "conker/asm/1FA770.s").read_text()
    src = (
        txt[: txt.index("glabel ")]
        + txt[txt.index("glabel " + FN) : txt.index("endlabel " + FN)]
        + ".size "
        + FN
        + ",.-"
        + FN
        + "\n"
    )
    return assemble(src, "original-v11")


def main():
    dest = O / "qualification-v12.json"
    assert not dest.exists()
    assert json.loads((O / "map-v2.json").read_bytes())["passed"]
    paths = execute(O / "selected-v11.c", "selected-v12", True)
    original = reference()
    padded = paths["padded"]
    assert paths["owner"] == RAW
    expected, extra = derive(RAW)
    assert expected == payload(original, FN) == payload(padded, FN)

    def emit(obj, override=None, guard=GUARDS):
        return pg.emit_padded_assembly(
            obj,
            B / "conker/asm/1FA770.s",
            filename=OWNER,
            word_patches_path=guard,
            function_objects=override,
        )

    ref = assemble(emit(BEFORE, {FN: original}, BEFORE_GUARDS), "reference-v12")
    fit = assemble(emit(RAW), "selected-v12-generated")
    assert ref.read_bytes() == fit.read_bytes() == padded.read_bytes()
    layout = assemble(
        pc.emit_padded_assembly(
            RAW, B / "conker/retail_layout.us.txt", OWNER, word_patches_path=GUARDS
        ),
        "layout-v12",
    )
    assert identities(layout) == identities(fit)
    assert same_functions(BEFORE, RAW, (FN,)) == 51
    assert same_functions(B / ("conker/build/" + SOURCE + ".o"), ref, (FN,)) == 51
    assert normalized_pools(ref) == normalized_pools(O / "baseline-v4-padded.o")
    out, fs, _ = parse_object(fit)
    assert fs[FN]["size"] == 848 and fs[FN]["value"] + 848 == fs["func_151CEA20"]["value"], (
        fs[FN],
        len(out),
    )
    old = list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()))
    assert not any(r["function"] == FN for r in old)
    assert GUARDS.read_bytes() == BEFORE_GUARDS.read_bytes() + extra
    # Each stale expected value must stop the padder before assembly.
    lines = extra.decode().splitlines()
    test = O / "stale-v12.csv"
    assert not test.exists()
    receipts = []
    rows = BEFORE_GUARDS.read_bytes().splitlines(keepends=True)
    owner_prefix = rows[0] + b"".join(x for x in rows[1:] if x.startswith(OWNER.encode() + b","))
    assert len(owner_prefix.splitlines()) > 1238
    for i, row in enumerate(lines * 2):
        fields = row.split(",")
        if i < 6:
            fields[3] = f"0x{int(fields[3], 16) ^ 1:08X}"
        else:
            fields[5] = fields[5].replace(".rodata", ".data")
        broken = lines.copy()
        broken[i % 6] = ",".join(fields)
        probe = owner_prefix + ("\n".join(broken) + "\n").encode()
        test.write_bytes(probe)
        digest = hashlib.sha256(probe).hexdigest()
        assert sha(test) == digest
        try:
            emit(RAW, guard=test)
        except ValueError as err:
            assert FN in str(err) and "stale" in str(err), err
        else:
            raise AssertionError(row)
        receipts.append(
            dict(
                offset=fields[2],
                expected_reloc=fields[5],
                stale_expected=fields[3],
                probe_SHA256=digest,
                rejected=True,
            )
        )
    assert len({r["probe_SHA256"] for r in receipts}) == 12
    (O / "stale-receipts-v12.json").write_text(json.dumps(receipts, indent=2) + "\n")
    for i in (1, 2):
        assert not (O / f"selected-v12-stage{i}.log").read_bytes()

    def warnings(name):
        s = (O / (name + "-stage0.log")).read_text()
        import re

        assert s.count("cfe:") == s.count("Warning 712:") == 6
        return re.sub(r"Warning 712: [^\n]*?, line \d+:", "Warning 712:", s)

    assert warnings("baseline-v4") == warnings("selected-v12")

    result = dict(
        passed=True,
        target=FN,
        owner=OWNER,
        source_sha=sha(O / "selected-v11.c"),
        body_sha=sha(O / "candidate-v11.c"),
        guards_sha=sha(GUARDS),
        object_sha=sha(padded),
        raw_sha=sha(RAW),
        original_sha=sha(original),
        raw_words=212,
        raw_exact_after_literal_binding=212,
        padded_words=212,
        frame=264,
        helper_calls=9,
        reference_assembly_byte_equal=True,
        layout_and_generated_identities=True,
        relocation_count=27,
        pool_bindings=6,
        pool_addends=[188, 192, 196],
        instruction_schedule_changes=0,
        insertions=0,
        omissions=0,
        stale_rejections=12,
        old_warnings=6,
        new_warnings=0,
        unchanged_neighbors=51,
        source_installed=False,
        new_matching_credit=0,
    )
    with dest.open("x") as f:
        json.dump(result, f, indent=2)
    assert json.loads(dest.read_bytes()) == result
    print(result)
