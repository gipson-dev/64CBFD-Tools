from tools.tests.game_area_sampler_151432bc_match_padding import *
from tools import pad_generated_object as pg

sys.modules["pad_generated_object"] = pg
from tools import pad_c_object as pc


def assemble(dir, n, s):
    f = dir / (n + ".s")
    o = f.with_suffix(".o")
    assert not f.exists() and not o.exists()
    f.write_text(s)
    cmd = json.loads((O / "recipe-v3.json").read_bytes())[4][:-2] + [safe(o), safe(f)]
    q = subprocess.run(cmd, cwd=C, capture_output=True, text=True)
    assert not q.returncode and not (q.stdout + q.stderr), q.stderr[-600:]
    return o


def main():
    out = O / "proof-v13c"
    out.mkdir()
    a = (B / "conker/asm/nonmatchings/game_16EE20/func_151432BC.s").read_text()
    assert a.count("D_7FFFFFC0") == 2 and truth[72] == 0x3C018000 and truth[81] == 0x24A4FFC0
    assert SYMBOLS.get("D_7FFFFFC0", 0x7FFFFFC0) == 0x7FFFFFC0
    raw_dir = O / "proof-v13"
    raw_dir.mkdir()
    assemble(
        raw_dir,
        "original",
        '.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'
        + a.replace("endlabel " + FN, ".size " + FN + ",.-" + FN),
    )
    # The disassembly joined the uint32 high bit and the signed quarter turn.
    # Resolve this constant before comparing relocatable function payloads.
    a = ".equ D_7FFFFFC0,0x7fffffc0\n" + a
    orig = assemble(
        out,
        "original",
        '.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'
        + a.replace("endlabel " + FN, ".size " + FN + ",.-" + FN),
    )
    before = O / "before-v4/stage2.o"
    raw = ROOT / "stage2.o"
    padded = O / "pad-v12/owner.o"
    guard = O / "pad-v12/guards.csv"
    base = B / "conker/retail_word_patches.us.csv"

    def emit(obj, g, override=None):
        return pc.emit_padded_assembly(
            obj,
            B / "conker/retail_layout.us.txt",
            OWNER,
            rodata_symbol="jtbl_800A5218_game",
            word_patches_path=g,
            function_objects=override,
        )

    assert payload(orig, FN) == payload(padded, FN)
    origowner = assemble(out, "reference", emit(before, base, {FN: orig}))
    assert origowner.read_bytes() == padded.read_bytes()
    data, refs = payload(raw, FN)
    extra = rows(data, refs)
    assert guard.read_bytes() == base.read_bytes() + extra
    prefix = base.read_bytes().splitlines(keepends=True)
    own = [l for l in prefix if l.startswith(b"game_16EE20,")]
    assert len(own) == 396
    top = prefix[0] + b"".join(own)
    changes = extra.decode().splitlines()
    failed = 0
    for i, r in enumerate(changes):
        z = r.split(",")
        z[3] = "0x%08X" % (int(z[3], 16) ^ 1)
        rows1 = changes.copy()
        rows1[i] = ",".join(z)
        f = out / "stale.csv"
        f.write_bytes(top + ("\n".join(rows1) + "\n").encode())
        try:
            emit(raw, f)
        except ValueError as e:
            assert "stale word patch for " + FN in str(e)
            failed += 1
        else:
            raise AssertionError(r)
    assert failed == 13
    ws = bound_blob(data, refs, SYMBOLS)
    aligned = [x for i, x in enumerate(truth) if i not in (148, 198)]
    assert len(aligned) == len(ws) and sum(x == y for x, y in zip(aligned, ws)) == 239
    assert [i for i, (x, y) in enumerate(zip(aligned, ws)) if x != y] == [
        10,
        12,
        43,
        146,
        147,
        151,
        152,
        153,
        195,
        196,
        200,
        201,
        202,
    ]
    assert (C / SOURCE).read_bytes() == (B / "conker" / SOURCE).read_bytes() and (
        C / "retail_word_patches.us.csv"
    ).read_bytes() == base.read_bytes()
    result = dict(
        passed=True,
        exact_whole_object=True,
        original_target_equal=True,
        slot_bytes=len(payload(orig, FN)[0]),
        raw_aligned_direct=239,
        stale_control_rejections=failed,
        raw_unchanged_neighbors=88,
        unchanged_prior_owner_guards=len(own),
        source_installed=False,
        new_matching_credit=0,
    )
    print(result)
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
