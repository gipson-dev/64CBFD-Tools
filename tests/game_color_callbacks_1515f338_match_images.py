from tools.experiments.game_color_callbacks_1515f338_match import *
from collections import Counter, defaultdict, deque
from tools.check_game_data_layout import audit_layout
import re, ast

helpers = (B / "tools/experiments/game_composite_preset_150b5a3c_image.py").read_text()
for name in ("headers", "token"):
    node = next(
        n for n in ast.parse(helpers).body if isinstance(n, ast.FunctionDef) and n.name == name
    )
    exec(
        compile(ast.get_source_segment(helpers, node), "<qualified-ELF-" + name + ">", "exec"),
        globals(),
    )
ENTRY = 0x1515F338


def predict(before, reference):
    expected = bytearray(before)
    screen = json.loads((O / "map-v2.json").read_bytes())
    for fn in TARGETS:
        addr = int(fn[5:], 16)
        original = (O / ("original-" + fn[5:] + ".bin")).read_bytes()
        (proof,) = [v for v in screen["slots"] if v["name"] == fn]
        assert (
            len(original) == 4 * proof["size_words"]
            and hashlib.sha256(original).hexdigest() == proof["retail_sha256"]
        )
        old, refs = payload(B / ("conker/build/" + SOURCE + ".o"), fn)
        assert len(old) == 12 and (old, refs) == payload(O / "before-v4/stage2.o", fn)
        at = elf_slot_offset(before, addr, len(original))
        assert before[at : at + 12] == struct.pack(
            ">3I", *bound_blob(old, refs, SYMBOLS)
        ) and before[at + 12 : at + len(original)] == bytes(len(original) - 12)
        expected[at : at + len(original)] = original
        hits = [(p, r) for p, n, r, _ in symbol_rows(before) if n == fn]
        assert len(hits) == 1
        pos, row = hits[0]
        assert row[1:3] == (addr, 12) and row[5] == 5
        struct.pack_into(">I", expected, pos + 8, len(original))
    h, hr = headers(expected), headers(reference)
    assert h == hr and expected[:52] == reference[:52] and len(expected) == len(reference)
    old, new = list(symbol_rows(expected)), list(symbol_rows(reference))
    assert Counter(token(n, r) for _, n, r, _ in old) == Counter(token(n, r) for _, n, r, _ in new)
    moved = sum(a[1] != b[1] for a, b in zip(old, new))
    definitions = defaultdict(deque)
    for _, n, r, _ in old:
        definitions[token(n, r)].append(r)
    pool = bytearray(h[".strtab"][5])
    covered = bytearray(len(pool))
    covered[0] = 1
    for pos, n, r, _ in new:
        prior = definitions[token(n, r)].popleft()
        struct.pack_into(">IIIBBH", expected, pos, r[0], *prior[1:])
        encoded = n.encode() + b"\0"
        start = r[0]
        assert start + len(encoded) <= len(pool)
        for i, v in enumerate(encoded):
            assert not covered[start + i] or pool[start + i] == v
            pool[start + i] = v
            covered[start + i] = 1
    assert not any(definitions.values()) and all(covered)
    start = h[".strtab"][4]
    expected[start : start + len(pool)] = pool
    assert expected == reference, "Unaccounted whole-image delta"
    return bytes(expected), moved
