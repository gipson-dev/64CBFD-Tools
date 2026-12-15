from tools.experiments.game_light_packet_1515ec78_match import *
import csv
from tools import pad_generated_object as pg

sys.modules["pad_generated_object"] = pg
from tools import pad_c_object as pc

RAW = O / "selected-v7/stage2.o"
BEFORE = O / "before-v4/stage2.o"
PAD = O / "selected-v7/stage4.o"
ASM = B / "conker/asm/18A8F0.s"
GUARDS = B / "conker/retail_word_patches.us.csv"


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
    assert sha(GUARDS) == sha(C / "retail_word_patches.us.csv") and sha(ASM) == sha(
        C / "asm/18A8F0.s"
    )
    guards = list(csv.DictReader(GUARDS.read_text().splitlines()))
    assert all(n not in TARGETS for n in [r["function"] for r in guards])
    assert SYMBOLS["D_800D9C10"] == 0x800D9C10 and SYMBOLS["func_150A7960"] == 0x150A7960
    assert sections(O / "selected-v7/stage4.o").get(".mdebug", b"") == b""
    assert sha(O / "selected-v7.c") == sha(O / "selected-v7/owner.c")
    prior = B / ("conker/build/" + SOURCE + ".o")
    assert prior.read_bytes() == (O / "before-v4/stage4.o").read_bytes()
    for stage in (1, 2, 4):
        f = f"stage{stage}.o"
        a = O / "before-v4" / f
        b = O / "selected-v7" / f
        assert same_functions(a, b, TARGETS) == 34 and normalized_pools(a) == normalized_pools(b)
        for key in ("func_1515E888", "func_1515EB84", "func_1515EF74"):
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
            assert payload(candidate, n) == (raw, refs), (n, candidate)
        objects[n] = dict(
            words=len(raw) // 4,
            refs=refs,
            sha=sha(p),
            calls=[k for k, r in refs.items() if r[0][0] == "R_MIPS_26"],
        )

    def emit(obj, override=None):
        return pg.emit_padded_assembly(
            obj, ASM, filename=OWNER, word_patches_path=GUARDS, function_objects=override
        )

    ref = assemble(emit(BEFORE, original), label + "-ref")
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
    for fn, adj in zip(TARGETS, (*TARGETS[1:], "func_1515EF74")):
        assert (
            fs[fn]["size"] == 4 * len(TRUTH[fn])
            and fs[fn]["value"] + fs[fn]["size"] == fs[adj]["value"]
        )
    assert sum(len(q["refs"]) for q in objects.values()) == 3
    result = dict(
        passed=True,
        targets=objects,
        all_unpatched_words=191,
        owner=OWNER,
        source_SHA256=sha(O / "selected-v7.c"),
        old_warning_712=1,
        new_warnings=0,
        guard_rows_unchanged=len(guards),
        new_guards=0,
        neighbors=34,
        owner_count=35,
        relocations=3,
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
