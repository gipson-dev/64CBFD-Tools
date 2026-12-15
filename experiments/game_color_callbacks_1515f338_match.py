"""Replay the three color callbacks from frozen US inputs in a fresh build directory."""

from pathlib import Path
import subprocess, json, sys, hashlib
import os

TOOLROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    Path(__file__).with_name("game_color_callbacks_1515f338_match_manifest.json").read_bytes()
)
R = Path(os.environ.get("CBFD_CONSUMER_ROOT", str(TOOLROOT.parent))).resolve()
C = R / "conker"
ARTIFACTS = R / MANIFEST["build"]
B = ARTIFACTS / "baseline"
O = Path(
    os.environ.get("CBFD_COLOR_CALLBACKS_1515F338_OUT", str(ARTIFACTS / "public-replay"))
).resolve()
sys.path.insert(0, str(TOOLROOT.parent))
FN = "func_1515F338"
SOURCE = "src/game/generated_18A8F0.c"
OWNER = "generated_18A8F0"
import re, struct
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

TARGETS = ("func_1515F338", "func_1515F5C4", "func_1515F850")
SYMBOLS = {}
TRUTH = {}


def safe(path):
    a = path.relative_to(C).as_posix()
    assert (
        a.startswith(ARTIFACTS.relative_to(C).as_posix() + "/")
        and (path.resolve().is_relative_to(O) or path.resolve().is_relative_to(B))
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
        if v == SOURCE:
            return safe(p)
        if v in ("retail_word_patches.us.csv", "asm/18A8F0.s"):
            return safe(B / "conker" / v)
        if v.startswith(ARTIFACTS.relative_to(C).as_posix() + "/recipe/"):
            return safe(root / v.split("/recipe/")[1])
        return v

    (root / "src/game").mkdir(parents=True)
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
    if label == "before-v4":
        assert objects[-1].read_bytes() == (B / "conker/build" / (SOURCE + ".o")).read_bytes()
    results = []
    for obj in objects:
        record = {}
        for fn in TARGETS:
            data, refs = payload(obj, fn)
            truth = TRUTH[fn]
            local = {n: v for n, v in SYMBOLS.items()}
            if any("D_800A6530" in str(r) for r in refs):
                assert local.get("D_800A6530", 0x800A6530) == 0x800A6530
                local["D_800A6530"] = 0x800A6530
            ws = bound_blob(data, refs, local)
            diff = [j for j, (x, y) in enumerate(zip(ws, truth)) if x != y]
            record[fn] = dict(
                length=len(ws),
                raw_equal=len(diff) == 0 and len(ws) == len(truth),
                diff=diff,
                call_indices=[j for j, w in enumerate(ws) if w >> 26 == 3],
                refs=len(refs),
                frame=65536 - (ws[0] & 65535) if ws[0] >> 16 == 0x27BD else 0,
            )
            (root / (obj.stem + "-" + fn + ".bin")).write_bytes(struct.pack(">%dI" % len(ws), *ws))
        if label != "before-v4":
            base = O / "before-v4" / obj.name
            for fn in ("func_1515F270", "func_1515F2E8", "func_1515D4D4"):
                record[fn + "_unchanged"] = payload(obj, fn) == payload(base, fn)
            record["pool_unchanged"] = normalized_pools(base) == normalized_pools(obj)
            try:
                record["neighbors"] = same_functions(obj, base, TARGETS)
            except ValueError as e:
                record["neighbor_error"] = str(e)
        print(
            label,
            obj.name,
            [
                (len(TRUTH[n]), record[n]["length"], len(record[n]["diff"]), record[n]["frame"])
                for n in TARGETS
            ],
            record.get("neighbor_error", record.get("neighbors")),
            record.get("pool_unchanged"),
            flush=True,
        )
        results.append(record)
    with (root / "result.json").open("x") as f:
        json.dump(
            dict(
                completed=True,
                input=sha(p),
                results=results,
                source_installed=False,
                new_matching_credit=0,
            ),
            f,
            indent=2,
        )
    return results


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
            windows(TOOLROOT / "tests/game_color_callbacks_1515f338_match_fingerprints_native.py"),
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
    SYMBOLS.update(
        {
            n: r[1]
            for _, n, r, _ in symbol_rows((B / "conker/build/conker.us.elf").read_bytes())
            if n
        }
    )
    for n, size in zip(TARGETS, (163, 163, 200)):
        original = (O / ("original-" + n[5:] + ".bin")).read_bytes()
        addr = int(n[5:], 16) - 0x15000000 + 0x2D4B0
        with (C / "conker.us.bin").open("rb") as rom:
            rom.seek(addr)
            assert rom.read(len(original)) == original
        TRUTH[n] = struct.unpack(">%dI" % size, original)
    rows = json.loads((O / "recipe-v3.json").read_bytes())
    for v in ["-O2", "-g3", "-Wo,-loopunroll,0", "-mips2", "-o32"]:
        assert v in rows[1]
    run("before-v4", baseline.read_bytes(), True)
    assert sha(O / "selected-v7.c") == MANIFEST["source_SHA256"]
    run("selected-v7", (O / "selected-v7.c").read_bytes(), True)
    import importlib

    for role in MANIFEST["roles"]:
        importlib.import_module("tools.tests.game_color_callbacks_1515f338_match_" + role).main()
    assert sha(O / "selected-v7/stage4.o") == MANIFEST["padded_SHA256"]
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
    assert sha(C / "retail_word_patches.us.csv") == sha(B / "conker/retail_word_patches.us.csv")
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
    SYMBOLS.update(
        {
            n: r[1]
            for _, n, r, _ in symbol_rows((B / "conker/build/conker.us.elf").read_bytes())
            if n
        }
    )
    from tools.tests.game_color_callbacks_1515f338_match_images import predict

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
