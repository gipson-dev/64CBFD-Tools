"""Account for the independent coordinate work and the F4/F10 allocation cycle."""

from tools.experiments.game_point_light_1515e888_match import *

ORIGINAL_LEDGER = B / "conker/retail_word_patches.us.csv"
GUARDS = O / "selected-guards-v7.csv"


def fp(kind, d, s, t=0):
    return 0x46000000 | (t << 16) | (s << 11) | (d << 6) | kind


def load(d, offset):
    return 0xC7A00000 | (d << 16) | offset


def mt(d, s):
    return 0x44800000 | (s << 16) | (d << 11)


def cvt(d, s):
    return 0x46800020 | (s << 11) | (d << 6)


def rename(word):
    op = word >> 26
    fields = []
    if op in (49, 57):
        fields = [16]
    elif op == 17:
        fmt = word >> 21 & 31
        if fmt in (0, 4):
            fields = [11]
        else:
            assert fmt in (16, 20)
            fields = [6, 11]
            if word & 63 in (0, 1, 2, 3):
                fields.append(16)
    for shift in fields:
        if word >> shift & 31 in (4, 10):
            word ^= 14 << shift
    return word


def transform(ws):
    # Schedule the z difference ahead of x and y. Preserve z² + (x² + y²).
    wr = list(ws)
    wr[84] = load(6, 100)
    wr[88] = mt(8, 18)
    wr[95] = mt(8, 16)
    wr[97:112] = [
        load(10, 92),
        0x3C014F80,
        fp(1, 2, 6, 4),
        load(4, 96),
        cvt(6, 8),
        mt(8, 17),
        fp(1, 12, 10, 6),
        cvt(10, 8),
        fp(2, 6, 12, 12),
        fp(1, 14, 4, 10),
        fp(2, 8, 14, 14),
        fp(0, 4, 6, 8),
        fp(2, 10, 2, 2),
        fp(0, 20, 10, 4),
        fp(3, 16, 18, 20),
    ]
    for j in range(121, 166):
        wr[j] = rename(ws[j])
    return tuple(wr)


def terms(ws):
    # The load at 83 zero-extends the byte. Its bgezl at 89 always takes
    # the branch and executes word 90. Both traces rejoin at 95.
    assert ws[83] == 0x904D002F and ws[89] == 0x05A30005
    f = {i: ("initial", i) for i in range(32)}
    gp = {16: "x", 17: "y", 18: "z", 13: "power", 1: "correction"}
    reads = []
    evals = []
    for j in [84, 85, 86, 87, 88, 90, *range(95, 112)]:
        w = ws[j]
        op = w >> 26
        rs = w >> 21 & 31
        t = w >> 16 & 31
        s = w >> 11 & 31
        d = w >> 6 & 31
        if not w:
            continue
        if op == 49:
            assert rs == 29 and (w & 65535) in (92, 96, 100)
            reads.append(w & 65535)
            f[t] = ("position", (w & 65535) - 92)
        elif op == 15:
            assert w == 0x3C014F80
            gp[1] = "correction"
        elif op == 17 and rs == 4:
            assert w & 2047 == 0
            f[s] = gp[t]
        elif op == 17 and rs == 20:
            assert w & 63 == 32 and t == 0
            f[d] = ("float", f[s])
            evals.append(f[d])
        else:
            assert op == 17 and rs == 16 and w & 63 in (0, 1, 2, 3)
            f[d] = ("+-*/"[w & 63], f[s], f[t])
            evals.append(f[d])
    assert sorted(reads) == [92, 96, 100] and gp[1] == "correction"
    return f[16], sorted(evals, key=str), evals[-1]


def prove(a, b):
    assert len(a) == len(b) == 191 and transform(a) == b
    assert a[:84] == b[:84] and a[112:121] == b[112:121] and a[166:] == b[166:]
    assert terms(a) == terms(b)
    dz, dx, dy = [("-", ("position", i), ("float", v)) for i, v in [(8, "z"), (0, "x"), (4, "y")]]
    sq = lambda v: ("*", v, v)
    want = ("/", ("*", ("float", "power"), ("initial", 24)), ("+", sq(dz), ("+", sq(dx), sq(dy))))
    assert terms(a)[0] == want
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    assert len(diff) == 39 and sum(i < 121 for i in diff) == 18
    assert all(rename(a[i]) == b[i] and rename(b[i]) == a[i] for i in range(121, 166))
    return diff


def derive(obj):
    raw, refs = payload(obj, FN)
    a = struct.unpack(">191I", raw)
    assert len(refs) == 5 and max(refs) < 84 * 4
    bound = tuple(bound_blob(raw, refs, SYMBOLS))
    diff = prove(bound, TRUTH[FN])
    out = transform(a)
    extra = []
    for i in diff:
        why = (
            "Schedule independent point light coordinate conversions and squared distance"
            if i < 121
            else "Normalize point light F4 and F10 scratch registers"
        )
        extra.append(f"{OWNER},{FN},0x{4 * i:03X},0x{a[i]:08X},0x{out[i]:08X},-,-,{why},,,false")
    return (struct.pack(">191I", *out), refs), ("\n".join(extra) + "\n").encode()


import csv
from tools import pad_generated_object as pg

sys.modules["pad_generated_object"] = pg
from tools import pad_c_object as pc

RAW = O / "selected-v7/stage2.o"
BEFORE = O / "before-v4/stage2.o"
PAD = O / "selected-v7/stage4.o"
ASM = B / "conker/asm/18A8F0.s"


def assemble(text, label):
    src = O / (label + ".s")
    obj = O / (label + ".o")
    if src.exists() or obj.exists():
        assert (
            src.read_text() == text
            and obj.read_bytes() == assemble(text, label + "-confirmed").read_bytes()
        )
        return obj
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


def sections(file):
    d = file.read_bytes()
    offset = struct.unpack_from(">I", d, 32)[0]
    sz, num, ns = struct.unpack_from(">HHH", d, 46)
    rows = [struct.unpack_from(">10I", d, offset + i * sz) for i in range(num)]
    strings = rows[ns][4]
    return {d[strings + r[0] :].split(b"\0")[0].decode(): d[r[4] : r[4] + r[5]] for r in rows}


def verify(label):
    dest = O / (label + ".json")
    assert not dest.exists()
    assert sha(ORIGINAL_LEDGER) == sha(C / "retail_word_patches.us.csv") and sha(ASM) == sha(
        C / "asm/18A8F0.s"
    )
    guards = list(csv.DictReader(ORIGINAL_LEDGER.read_text().splitlines()))
    assert all(n not in TARGETS for n in [r["function"] for r in guards])
    expected, extra = derive(RAW)
    assert GUARDS.read_bytes() == ORIGINAL_LEDGER.read_bytes() + extra
    assert sections(O / "selected-v7/stage4.o").get(".mdebug", b"") == b""
    assert sha(O / "selected-v7.c") == sha(O / "selected-v7/owner.c")
    prior = B / ("conker/build/" + SOURCE + ".o")
    assert prior.read_bytes() == (O / "before-v4/stage4.o").read_bytes()
    for stage in (1, 2, 4):
        f = f"stage{stage}.o"
        a = O / "before-v4" / f
        b = O / "selected-v7" / f
        assert same_functions(a, b, TARGETS) == 34 and normalized_pools(a) == normalized_pools(b)
        for key in ("func_1515E278", "func_1515E544", "func_1515EB84"):
            assert payload(a, key) == payload(b, key)

    def warnings(n):
        t = (O / n / "stage1.log").read_text()
        return re.sub(r"build/.+/owner.c, line [0-9]+:", r"owner.c:", t)

    assert (
        warnings("before-v4") == warnings("selected-v7")
        and warnings("before-v4").count("Warning 712:") == 1
    )
    src = ASM.read_text()
    original = {}
    objects = {}
    for n in TARGETS:
        asm = (
            src[: src.index("glabel ")]
            + src[src.index("glabel " + n) : src.index("endlabel " + n)]
            + ".size "
            + n
            + ",.-"
            + n
            + "\n"
        )
        p = assemble(asm, label + "-" + n)
        original[n] = p
        raw, refs = payload(p, n)
        assert len(raw) == len(TRUTH[n]) * 4 and tuple(bound_blob(raw, refs, SYMBOLS)) == TRUTH[n]
        for candidate in (O / "selected-v7/stage1.o", RAW, PAD):
            assert (payload(candidate, n) if candidate == PAD else derive(candidate)[0]) == (
                raw,
                refs,
            ), (n, candidate)
        objects[n] = dict(
            words=len(raw) // 4,
            refs=refs,
            sha=sha(p),
            calls=[k for k, r in refs.items() if r[0][0] == "R_MIPS_26"],
        )

    def emit(obj, override=None, guard=GUARDS):
        return pg.emit_padded_assembly(
            obj, ASM, filename=OWNER, word_patches_path=guard, function_objects=override
        )

    ref = assemble(emit(BEFORE, original, ORIGINAL_LEDGER), label + "-ref")
    fit = assemble(emit(RAW), label + "-generated")
    assert ref.read_bytes() == fit.read_bytes() == PAD.read_bytes()
    layout = assemble(
        pc.emit_padded_assembly(
            RAW, B / "conker/retail_layout.us.txt", OWNER, word_patches_path=GUARDS
        ),
        label + "-layout",
    )
    assert identities(layout) == identities(fit) and same_functions(prior, ref, TARGETS) == 34
    _, fs, _ = parse_object(fit)
    for fn, adj in zip(TARGETS, (*TARGETS[1:], "func_1515EB84")):
        assert (
            fs[fn]["size"] == 4 * len(TRUTH[fn])
            and fs[fn]["value"] + fs[fn]["size"] == fs[adj]["value"]
        )
    assert sum(len(q["refs"]) for q in objects.values()) == 5
    # Each stale expected value must stop the padder before assembly.
    lines = extra.decode().splitlines()
    test = O / "stale-v9.csv"
    assert not test.exists()
    receipts = []
    rows = ORIGINAL_LEDGER.read_bytes().splitlines(keepends=True)
    owner_prefix = rows[0] + b"".join(x for x in rows[1:] if x.startswith(OWNER.encode() + b","))
    assert len(owner_prefix.splitlines()) > 1
    for i, row in enumerate(lines * 2):
        fields = row.split(",")
        if i < 39:
            fields[3] = f"0x{int(fields[3], 16) ^ 1:08X}"
        else:
            fields[5] = "R_MIPS_HI16:D_800D9E21"
        broken = lines.copy()
        broken[i % 39] = ",".join(fields)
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

    (O / "stale-receipts-v12.json").write_text(json.dumps(receipts, indent=2) + "\n")
    assert len(receipts) == 78
    result = dict(
        passed=True,
        targets=objects,
        raw_equal_words=152,
        guarded_words=39,
        stale_rejections=len(receipts),
        owner=OWNER,
        source_SHA256=sha(O / "selected-v7.c"),
        old_warning_712=1,
        new_warnings=0,
        guard_prefix=len(guards),
        new_guards=39,
        neighbors=34,
        owner_count=35,
        relocations=5,
        generated_reference_object_equality=True,
        layout_identity_equal=True,
        padded_sha=sha(fit),
        raw_sha=sha(RAW),
        source_installed=False,
        new_matching_credit=0,
    )
    dest.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "targets"}))


def main():
    verify("qual-v9")
