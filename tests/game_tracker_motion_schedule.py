"""Replay the tracker before and after padding, including the visibility loop.

Run with the owner source, its IDO compact object and the padded object.
"""
from hashlib import sha256
from pathlib import Path
import struct
import sys

from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.pad_generated_object import parse_object
from tools.tests.test_game_tracker_motion import ENTRY, ROOT, TrackerMotionTests, replay


def tracker(path):
    text, functions, refs = parse_object(path)
    symbol = functions["func_151787AC"]
    start = symbol["value"]
    end = start + symbol["size"]
    assert end - start == 1004
    return text[start:end], {
        offset - start: [(kind, "D_800A71E4" if name == ".rodata" else name)
                         for kind, name in bindings]
        for offset, bindings in refs.items() if start <= offset < end
    }


def verify(source, compact, padded):
    root = ROOT / "conker"
    elf = (root / "build/conker.us.elf").read_bytes()
    symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
    retail = struct.unpack_from(">251I", (root / "conker.us.bin").read_bytes(), 0x1A5C5C)
    raw, refs = tracker(compact)
    final, bindings = tracker(padded)
    assert sha256(raw).hexdigest() == "0a5558147d5d8bb6b90be9d8d26361c0b4ecff5d15835c51bc41f7d321b9db03"
    assert refs == bindings and len(refs) == 15
    assert sum(raw[i:i+4] != final[i:i+4] for i in range(0, len(raw), 4)) == 44
    linked = bound_blob(final, bindings, symbols)
    assert tuple(linked) == retail
    # Word 225 is an unreachable duplicate load after an unconditional transfer.
    reachable = set(range(ENTRY, ENTRY + 1004, 4)) - {ENTRY + 225 * 4}
    for words in (retail, bound_blob(raw, refs, symbols), linked):
        assert replay(words) == (reachable, 630)
    TrackerMotionTests().check_native(source.read_text())
    print("630 cases per stream, 3 native profiles and 5 negative controls passed")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
