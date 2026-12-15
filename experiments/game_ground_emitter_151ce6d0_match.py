"""Qualify the existing three-stage owner using the current IDO recipe."""

from pathlib import Path
import csv, hashlib, json, shlex, struct, subprocess, sys
import os

TOOLROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    Path(__file__).with_name("game_ground_emitter_151ce6d0_match_manifest.json").read_bytes()
)
R = Path(os.environ.get("CBFD_CONSUMER_ROOT", str(TOOLROOT.parent))).resolve()
C = R / "conker"
ARTIFACTS = R / MANIFEST["build"]
B = ARTIFACTS / "baseline"
O = Path(
    os.environ.get("CBFD_GROUND_EMITTER_151CE6D0_OUT", str(ARTIFACTS / "public-replay"))
).resolve()
sys.path.insert(0, str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import (
    same_functions,
    symbol_rows,
    elf_slot_offset,
)
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN = "func_151CE6D0"
SOURCE = "src/game/generated_1FA770.c"
OWNER = "generated_1FA770"
WORDS = 212
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS = {
    n: r[1] for _, n, r, _ in symbol_rows((B / "conker/build/conker.us.elf").read_bytes()) if n
}


def reconstruct(old, body):
    stub = b"s32 func_151CE6D0() {\n    return 0;\n}\n\n"
    assert old.count(stub) == 1
    return (
        old.replace(b"callbacks and remaining placeholders from", b"callbacks from")
        .replace(stub, b"")
        .rstrip()
        + b"\n\n"
        + body.rstrip()
        + b"\n"
    )


def commands(label):
    folder = O / (label + "-make")
    target = folder / (SOURCE + ".o")
    target.parent.mkdir(parents=True, exist_ok=True)
    q = subprocess.run(
        [
            "make",
            "-f",
            str(B / "conker/Makefile"),
            "-n",
            "-B",
            "-o",
            "Makefile",
            "BUILD_DIR=" + folder.relative_to(C).as_posix(),
            target.relative_to(C).as_posix(),
        ],
        cwd=C,
        capture_output=True,
        text=True,
    )
    (O / (label + "-Make-dry.txt")).write_text(q.stdout + q.stderr)
    assert q.returncode == 0, q.stderr
    rows = [
        shlex.split(s)
        for s in q.stdout.replace("\\\n", "").splitlines()
        if s and not s.startswith("rm ")
    ]
    assert len(rows) == 3 and all(
        r[0].endswith("/cc") and all(v in r for v in ("-O2", "-g3", "-mips2", "-o32"))
        for r in rows[:1]
    )
    assert rows[1][1].endswith("/pad_generated_object.py") and rows[2][0].endswith("-as")
    assert "--function-object" not in rows[1]
    return rows


def execute(source, label, whole=False):
    recipe = commands(label)
    paths = {}
    actual = []
    replace = {
        SOURCE: source.relative_to(C).as_posix(),
        "retail_word_patches.us.csv": (
            (B / "conker/retail_word_patches.us.csv")
            if source.is_relative_to(B)
            else O / "selected-guards-v11.csv"
        )
        .relative_to(C)
        .as_posix(),
        "asm/1FA770.s": (B / "conker/asm/1FA770.s").relative_to(C).as_posix(),
    }
    for i, row in enumerate(recipe if whole else recipe[:1]):
        cmd = [replace.get(v, v) for v in row]
        if i == 0:
            assert not any(ch.isspace() or ord(ch) in (34, 39) for v in cmd for ch in v)
            for v in (cmd[-1], cmd[cmd.index("-o") + 1]):
                assert not Path(v).is_absolute() and (
                    (C / v).resolve().is_relative_to(O)
                    or (C / v).resolve() == (B / "conker" / SOURCE).resolve()
                )
            assert (C / cmd[-1]).resolve() == source.resolve()
            assert cmd.count("-o") == 1 and cmd[-3] == "-o"
            output = C / cmd[-2]
            assert (
                output.resolve().is_relative_to(O)
                and not output.exists()
                and not output.is_symlink()
            )
        q = subprocess.run(cmd, cwd=C, capture_output=True, text=True)
        (O / (label + "-stage%d.log" % i)).write_text(q.stdout + q.stderr)
        assert q.returncode == 0, (label, i, (q.stdout + q.stderr)[-3500:])
        actual.append(cmd)
        if i in (0, 2):
            src = C / row[row.index("-o") + 1]
            kind = {0: "owner", 2: "padded"}[i]
            dst = O / (label + "-" + kind + ".o")
            assert not dst.exists()
            dst.write_bytes(src.read_bytes())
            paths[kind] = dst
    (O / (label + "-commands.json")).write_text(
        json.dumps(
            dict(
                expanded_frozen_recipe=recipe,
                executed_stages=actual,
                compiler_invocations=1,
                actual_owner_stages=3,
                existing_ASM_processor_stages=0,
                new_ASM_providers=0,
            ),
            indent=2,
        )
        + "\n"
    )
    return paths


_prepared = False


def windows(p):
    p = Path(p).resolve()
    assert p.parts[:2] == ("/", "mnt")
    return p.parts[2].upper() + ":" + chr(92) + str(Path(*p.parts[3:])).replace("/", chr(92))


def fingerprints():
    py = os.environ.get("CBFD_PYTHON_WIN", "python.exe")
    q = subprocess.run(
        [
            py,
            "-I",
            "-B",
            "-X",
            "utf8",
            windows(TOOLROOT / "tests/game_ground_emitter_151ce6d0_match_fingerprints_native.py"),
            windows(R),
        ],
        capture_output=True,
        text=True,
    )
    assert q.returncode == 0, (q.stdout, q.stderr)
    return json.loads(q.stdout)


def prepare_run():
    global _prepared
    if _prepared:
        return
    assert O.parent == ARTIFACTS and not O.exists(), (
        "Fresh directory under the evidence root required",
        str(O),
    )
    fingerprints()
    O.mkdir()
    for n, d in MANIFEST["originals"].items():
        data = (ARTIFACTS / n).read_bytes()
        assert hashlib.sha256(data).hexdigest() == d, n
        (O / n).parent.mkdir(exist_ok=True)
        (O / n).write_bytes(data)
    baseline = B / "conker" / SOURCE
    paths = execute(baseline, "baseline-v4", True)
    assert paths["padded"].read_bytes() == (B / "conker/build" / (SOURCE + ".o")).read_bytes()
    assert (
        reconstruct(baseline.read_bytes(), (O / "candidate-v11.c").read_bytes())
        == (O / "selected-v11.c").read_bytes()
    )
    assert sha(O / "selected-v11.c") == MANIFEST["source_SHA256"]
    import importlib

    for role in MANIFEST["roles"]:
        importlib.import_module("tools.tests.game_ground_emitter_151ce6d0_match_" + role).main()
    assert sha(O / "selected-v12-padded.o") == MANIFEST["padded_SHA256"]
    assert (
        sha(O / "selected-guards-v11.csv")
        == MANIFEST["selected"]["conker/retail_word_patches.us.csv"]
    )
    (O / "cold-replay.json").write_text(
        json.dumps(
            dict(
                passed=True,
                fresh_IDO_invocations=2,
                fresh_roles=len(MANIFEST["roles"]),
                private_actual_Make_scope_and_complete_image_receipts_explicitly_reused=True,
                new_matching_credit=0,
            ),
            indent=2,
        )
        + chr(10)
    )
    _prepared = True


def verify_image():
    fingerprints()
    for n, d in MANIFEST["qualified_receipts"].items():
        assert sha(ARTIFACTS / n) == d, n
    selected = sha(R / ("conker/" + SOURCE)) == MANIFEST["source_SHA256"]
    assert sha(C / SOURCE) in (MANIFEST["source_SHA256"], sha(B / "conker" / SOURCE))
    assert sha(C / "build" / (SOURCE + ".o")) == (
        MANIFEST["padded_SHA256"] if selected else sha(B / "conker/build" / (SOURCE + ".o"))
    )
    assert sha(C / "retail_word_patches.us.csv") == sha(
        ARTIFACTS / "selected-guards-v11.csv"
        if selected
        else B / "conker/retail_word_patches.us.csv"
    )
    assert sha(R / MANIFEST["makefile"]) == (
        MANIFEST["selected_make_SHA256"] if selected else MANIFEST["previous_make_SHA256"]
    )
    assert sha(ARTIFACTS / "predicted-v22.elf") == MANIFEST["predicted_ELF_SHA256"]
    expected = (
        (ARTIFACTS / "predicted-v22.elf").read_bytes()
        if selected
        else (B / "conker/build/conker.us.elf").read_bytes()
    )
    assert (R / "conker/build/conker.us.elf").read_bytes() == expected
    from tools.tests.game_ground_emitter_151ce6d0_match_images import predict

    assert (
        predict(
            (B / "conker/build/conker.us.elf").read_bytes(),
            (ARTIFACTS / "predicted-v22.elf").read_bytes(),
        )[0]
        == (ARTIFACTS / "predicted-v22.elf").read_bytes()
    )
    row = dict(
        passed=True,
        current_complete_image_fresh=True,
        source_and_inputs_fresh=True,
        Makefile_paired_with_source=True,
        whole_image_exclusions=0,
        private_actual_Make_receipts_explicitly_reused=True,
        source_installed=selected,
        new_matching_credit=0,
    )
    (O / "image-verification.json").write_text(json.dumps(row, indent=2) + chr(10))
    return row
