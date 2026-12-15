"""Read only the actual expanded owner command, with a private output root."""

from pathlib import Path
import shlex, subprocess, json, sys, hashlib
import os

TOOLROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    Path(__file__).with_name("game_area_sampler_151432bc_match_manifest.json").read_bytes()
)
R = Path(os.environ.get("CBFD_CONSUMER_ROOT", str(TOOLROOT.parent))).resolve()
C = R / "conker"
ARTIFACTS = R / MANIFEST["build"]
B = ARTIFACTS / "baseline"
O = Path(
    os.environ.get("CBFD_AREA_SAMPLER_151432BC_OUT", str(ARTIFACTS / "public-replay"))
).resolve()
sys.path.insert(0, str(TOOLROOT.parent))
FN = "func_151432BC"
SOURCE = "src/game_16EE20.c"
OWNER = "game_16EE20"


def recipe():
    target = (O / "recipe").relative_to(C).as_posix()
    q = subprocess.run(
        [
            "make",
            "--no-print-directory",
            "-n",
            "-B",
            "-o",
            "Makefile",
            "BUILD_DIR=" + target,
            target + "/" + SOURCE + ".o",
        ],
        cwd=C,
        capture_output=True,
        text=True,
    )
    assert q.returncode == 0, q.stderr[-780:]
    rows = [
        shlex.split(s)
        for s in q.stdout.replace("\\\n", "").splitlines()
        if s and not s.startswith("rm ")
    ]
    with (O / "recipe-v3.json").open("x") as f:
        json.dump(rows, f, indent=2)


import re, struct, os
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import (
    same_functions,
    symbol_rows,
    elf_slot_offset,
)
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS = {
    n: r[1] for _, n, r, _ in symbol_rows((B / "conker/build/conker.us.elf").read_bytes()) if n
}
before = (B / "conker" / SOURCE).read_bytes()
truth = struct.unpack(">254I", (ARTIFACTS / "original-target.bin").read_bytes())


def safe(path):
    a = path.relative_to(C).as_posix()
    assert (
        path.resolve().is_relative_to(ARTIFACTS.resolve())
        and (C / a).resolve() == path.resolve()
        and not re.search(r"""[\s"']""", a)
    )
    return a


def run(label, src, full=False):
    root = O / label
    root.mkdir()
    p = root / "owner.c"
    p.write_bytes(src)
    rows = json.loads((O / "recipe-v3.json").read_bytes())
    assert len(rows) == 5

    def sub(v):
        if v == "retail_word_patches.us.csv":
            return safe(B / "conker" / v)
        if v == SOURCE:
            return safe(p)
        if v.startswith(safe(O / "recipe") + "/"):
            return safe(root / v.split("/recipe/")[1])
        return v

    (root / "src").mkdir()
    objects = []
    for i, row in enumerate(rows if full else rows[:3]):
        cmd = list(map(sub, row))
        if i == 0:
            assert cmd[-2] == ">"
            with (C / cmd[-1]).open("xb") as out:
                q = subprocess.run(cmd[:-2], stdout=out, stderr=subprocess.PIPE, cwd=C)
        else:
            if i == 1:
                assert (
                    cmd[0] == "../ido/ido5.3_recomp/cc"
                    and all(not re.search(r"""[\s"']""", v) for v in cmd)
                    and cmd[cmd.index("-o") + 1] == safe(root / (SOURCE + ".o.compact"))
                )
            q = subprocess.run(cmd, capture_output=True, cwd=C)
        (root / f"stage{i}.log").write_bytes((q.stdout or b"") + q.stderr)
        assert q.returncode == 0, (i, q.stderr[-600:])
        if i in (1, 2, 4):
            o = root / f"stage{i}.o"
            o.write_bytes((root / (SOURCE + (".o" if i == 4 else ".o.compact"))).read_bytes())
            objects.append(o)
    if full:
        assert objects[-1].read_bytes() == (B / "conker/build" / (SOURCE + ".o")).read_bytes()
    rows = []
    for i, obj in enumerate(objects):
        data, refs = payload(obj, FN)
        ws = bound_blob(data, refs, SYMBOLS)
        assert len(ws) > 0
        n = sum(a == b for a, b in zip(ws, truth))
        rec = dict(
            stage=[1, 2, 4][i],
            functions=len(parse_object(obj)[1]),
            words=len(ws),
            frame=65536 - (ws[0] & 65535) if ws[0] >> 16 == 0x27BD else 0,
            direct=n,
            refs=len(refs),
            calls=[j for j, x in enumerate(ws) if x >> 26 == 3],
        )
        if label != "before-v4":
            base = O / "before-v4" / obj.name
            rec.update(
                unchanged_neighbors=same_functions(obj, base, (FN,)),
                pool_unchanged=normalized_pools(base) == normalized_pools(obj),
            )
        print(rec, flush=True)
        rows.append(rec)
        obj.with_suffix(".bin").write_bytes(struct.pack(">%dI" % len(ws), *ws))
    (root / "result.json").write_text(
        json.dumps(
            dict(
                passed=True,
                baseline_rebuild=full,
                stages=rows,
                source_sha256=sha(p),
                production_unchanged=before == (C / SOURCE).read_bytes(),
                installed=False,
                new_matching_credit=0,
            ),
            indent=2,
        )
        + "\n"
    )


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
            windows(TOOLROOT / "tests/game_area_sampler_151432bc_match_fingerprints_native.py"),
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
    recipe()
    rows = json.loads((O / "recipe-v3.json").read_bytes())
    expected = (
        (ARTIFACTS / "recipe-v3.json")
        .read_text()
        .replace(ARTIFACTS.name + "/recipe/", ARTIFACTS.name + "/" + O.name + "/recipe/")
    )
    assert rows == json.loads(expected)
    run("before-v4", before, True)
    run("bounds-v11", (ARTIFACTS / "bounds-v11/owner.c").read_bytes())
    import importlib

    for role in MANIFEST["roles"]:
        importlib.import_module("tools.tests.game_area_sampler_151432bc_match_" + role).main()
    assert sha(O / "pad-v12/owner.o") == MANIFEST["padded_SHA256"]
    assert (
        sha(O / "pad-v12/guards.csv") == MANIFEST["selected"]["conker/retail_word_patches.us.csv"]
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
        ARTIFACTS / "pad-v12/guards.csv" if selected else B / "conker/retail_word_patches.us.csv"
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
    from tools.tests.game_area_sampler_151432bc_match_images import predict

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
