"""Derive and validate a private natural-length schedule for the bounds sampler."""

from tools.experiments.game_area_sampler_151432bc_match import *
from collections import Counter

ROOT = O / "bounds-v11"


def schedule(ws):
    assert len(ws) == 252 and ws[247] == 0x8FBF001C
    u = list(ws)
    # Move the save of the byte before a0 is decremented in each radial branch.
    for j in (151, 200):
        assert u[j - 1] == 0x00402025 and u[j] == 0x2484FFC0
        assert u[j + 2] >> 16 == 0xA3A2
        u[j : j + 3] = [u[j + 2] + (2 << 16), u[j], u[j + 1]]
    # Complete the result stores before both branches and restore ra in the
    # delay slots. The final path still owns the existing return load.
    for i, step in [(10, 1), (12, 2), (43, 2)]:
        u[i] += step
    assert u[146] >> 16 == u[195] >> 16 == 0x1000
    assert u[146] & 65535 == 100 and u[195] & 65535 == 51
    slots = {146: 2, 195: 1}
    out = []
    for i, x in enumerate(u):
        if i in slots:
            out.extend([u[i + 1], u[i] + slots[i], u[247]])
        elif i - 1 not in slots:
            out.append(x)
    return out


def rows(raw, refs):
    ws = struct.unpack(">252I", raw)
    new = schedule(ws)
    out = []
    j = 0
    for i, before in enumerate(ws):
        after = new[j]
        j += 1
        insert = i in (147, 196)
        if before == after and not insert:
            continue
        assert 4 * i not in refs
        extra = ",,"
        if insert:
            extra = f",0x{new[j]:08X},-"
            j += 1
            note = "Restore the shared return address in the branch delay slot"
        elif i in (146, 195):
            note = "Finish the lower bound store before the return branch"
        elif i in (10, 12, 43):
            note = "Account for the earlier return address restores"
        else:
            note = "Save the radial angle before subtracting a quarter turn"
        out.append(
            f"{OWNER},{FN},0x{i * 4:03X},0x{before:08X},0x{after:08X},-,-,{note}{extra},false"
        )
    assert j == 254 and len(out) == 13
    return ("\n".join(out) + "\n").encode()


def main():
    data, refs = payload(ROOT / "stage2.o", FN)
    raw = bound_blob(data, refs, SYMBOLS)
    assert schedule(raw) == list(truth), [
        (i, hex(x), hex(y)) for i, (x, y) in enumerate(zip(schedule(raw), truth)) if x != y
    ][:12]
    before = (B / "conker/retail_word_patches.us.csv").read_bytes()
    assert FN.encode() not in before and before.endswith(b"\n")
    add = rows(data, refs)
    out = O / "pad-v12"
    out.mkdir()
    g = out / "guards.csv"
    g.write_bytes(before + add)
    q = json.loads((O / "recipe-v3.json").read_bytes())
    obj = out / "owner.o"
    asm = out / "padded.s"
    p = q[3]
    p[2] = safe(ROOT / "stage2.o")
    p[5] = safe(asm)
    p[p.index("--word-patches") + 1] = safe(g)
    a = q[4]
    a[-2:] = [safe(obj), safe(asm)]
    for cmd in [p, a]:
        v = subprocess.run(cmd, cwd=C, capture_output=True, text=True)
        assert not v.returncode and not (v.stdout + v.stderr), v.stderr[-750:]
    padded, bindings = payload(obj, FN)
    assert tuple(bound_blob(padded, bindings, SYMBOLS)) == tuple(truth)
    assert len(bindings) == len(refs) == 14
    assert bindings == {
        i + 4 * int(i >= 148 * 4) + 4 * int(i >= 197 * 4): r for i, r in refs.items()
    }
    assert same_functions(obj, O / "before-v4/stage4.o", (FN,)) == 88
    assert normalized_pools(obj) == normalized_pools(O / "before-v4/stage4.o")
    r = dict(
        passed=True,
        private_gate_only=True,
        installed=False,
        new_matching_credit=0,
        raw_words=len(raw),
        frame=80,
        direct=sum(x == y for x, y in zip(raw, truth)),
        aligned_direct=239,
        derived_rows=len(add.splitlines()),
        insertions=2,
        padded_words=len(truth),
        unchanged_neighbors=88,
        unchanged_pool=True,
        relocations=14,
        owner_sha=sha(ROOT / "owner.c"),
        guard_sha=sha(g),
        object_sha=sha(obj),
    )
    (out / "result.json").write_text(json.dumps(r, indent=2) + "\n")
    print(r)
