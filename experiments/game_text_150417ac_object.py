"""Rebuild the isolated 6E770 text renderer with production symbol bindings.

Run from the checkout with python -m tools.experiments.game_text_150417ac_object SOURCE.
Only the private mirror gets the candidate and binding rows. Requires a
production US build, IDO, MIPS binutils and the guest replay dependencies.
"""

import argparse
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile

from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_text_150417ac_guest import qualify
from tools.pad_generated_object import parse_object

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "conker"
SOURCE = Path("src/game/generated_6E770.c")
TARGET = Path("build/src/game/generated_6E770.c.o")
NAME = "func_150417AC"


def bind_layout(raw, refs):
    """Express per-byte IDO symbols and compact pool offsets in production symbols."""
    out = bytearray(raw)
    dest = refs.copy()
    changed = {}
    aliases = {"D_800CBD59": 1, "D_800CBD5B": 3}
    literals = {0x4C: "D_80098B10", 0x50: "jtbl_80098B14_game", 0xBC: "D_80098B80"}
    pending = {}
    seen = []
    for off, rows in sorted(refs.items()):
        [(kind, sym)] = rows
        if sym not in aliases and sym != ".rodata":
            continue
        word = struct.unpack_from(">I", raw, off)[0]
        if kind == "R_MIPS_HI16":
            if word >> 26 != 15 or word & 65535:
                raise ValueError("unexpected high half")
            pending.setdefault(sym, []).append(off)
            continue
        if kind != "R_MIPS_LO16":
            raise ValueError("unexpected relocation")
        if sym in aliases:
            if word & 65535:
                raise ValueError("unexpected byte addend")
            symbol = "D_800CBD58"
            after = word + aliases[sym]
        else:
            symbol = literals[word & 65535]
            seen.append(symbol)
            after = word & 0xFFFF0000
        if sym == ".rodata" and sym not in pending:
            raise ValueError("missing pool high half")
        for at in pending.pop(sym, []) + [off]:
            dest[at] = [(refs[at][0][0], symbol)]
            if at == off:
                struct.pack_into(">I", out, at, after)
            changed[at] = symbol
    if pending or sorted(seen) != sorted(literals.values()):
        raise ValueError("unpaired or incomplete pool references")
    return bytes(out), dest, changed


def compare_padded(obj, production, expected, relocs):
    text, funcs, refs = parse_object(obj)
    baseline, old, old_refs = parse_object(production)
    first = old[NAME]["value"]
    end = old["func_150428D4"]["value"]
    if (
        len(expected) != end - first
        or funcs[NAME]["value"] != first
        or funcs[NAME]["size"] != end - first
    ):
        raise ValueError("Renderer does not occupy its slot")

    def neighbors(table):
        return {k: v for k, v in table.items() if k != NAME}

    def outside(table):
        return {k: v for k, v in table.items() if k < first or k >= end}

    if (
        neighbors(funcs) != neighbors(old)
        or text[:first] != baseline[:first]
        or text[end:] != baseline[end:]
        or outside(refs) != outside(old_refs)
    ):
        raise ValueError("Neighbor layout, code or relocation changed")
    if payload(obj, NAME) != (expected, relocs):
        raise ValueError("Unexpected padded instructions or bindings")
    print(
        "Padded object",
        len(text),
        "bytes,",
        len(old) - 1,
        "unchanged neighbors,",
        len(relocs),
        "renderer relocations",
    )


def check(source, mirror, scheduled=False):
    mirror.mkdir()
    for folder in ["ido", "tools"]:
        (mirror.parent / folder).symlink_to(ROOT / folder, target_is_directory=True)
    for folder in ["include", "asm", "src/libultra"]:
        (mirror / folder).parent.mkdir(exist_ok=True, parents=True)
        (mirror / folder).symlink_to(C / folder, target_is_directory=True)
    (mirror / "Makefile").write_bytes((C / "Makefile").read_bytes())
    (mirror / SOURCE).parent.mkdir(exist_ok=True, parents=True)
    (mirror / SOURCE).write_bytes(source.read_bytes())
    (mirror / TARGET).parent.mkdir(exist_ok=True, parents=True)
    # Discover the main IDO profile from the same rule used for the real
    # build. The separate text measurement profile runs during Make below.
    ledger = Path("retail_word_patches.us.csv")
    (mirror / ledger).write_bytes((C / ledger).read_bytes())
    plan = subprocess.check_output(["make", "-n", str(TARGET)], cwd=mirror, text=True)
    compact = Path(str(TARGET) + ".compact")
    commands = [shlex.split(line) for line in plan.splitlines()]
    [compile_main] = [
        cmd for cmd in commands if cmd[-3:] == ["-o", str(compact), str(SOURCE)]
    ]
    if compile_main[0] != "../ido/ido5.3_recomp/cc":
        raise ValueError("Unexpected IDO command")
    subprocess.run(compile_main, cwd=mirror, check=True)
    qualify(mirror / compact, mirror, require_layout=True)
    raw, refs = payload(mirror / compact, NAME)
    expected, relocs, changed = bind_layout(raw, refs)
    syms = {
        n: r[1]
        for _, n, r, _ in symbol_rows((C / "build/conker.us.elf").read_bytes())
        if n
    }
    original = dict(syms)
    original.update(
        {".rodata": 0x80098AC4, "D_800CBD59": 0x800CBD59, "D_800CBD5B": 0x800CBD5B}
    )
    if bound_blob(expected, relocs, syms, elf_order=True) != bound_blob(
        raw, refs, original, elf_order=True
    ):
        raise ValueError("Binding changes linked instructions")
    lines = (C / ledger).read_text().splitlines()
    prefix = f"generated_6E770,{NAME},"
    if scheduled:
        from tools.experiments.game_text_150417ac_schedule import (
            normalize_renderer,
            guard_rows,
        )

        expected, relocs = normalize_renderer(raw, refs)
        rows = list(guard_rows(raw, refs))
        if [r for r in lines if r.startswith(prefix)] != rows:
            raise ValueError("Renderer ledger disagrees with the derived schedule")
        linked = bound_blob(expected, relocs, syms, elf_order=False)
        slot = (C / "conker.us.bin").read_bytes()[0x6EC5C:0x6FD84]
        if struct.pack(">1098I", *linked) != slot:
            raise ValueError("Scheduled renderer differs from the US slot")
        print("Checked renderer ledger rows", len(rows))
        subprocess.run(["make", str(TARGET)], cwd=mirror, check=True)
        compare_padded(mirror / TARGET, C / TARGET, expected, relocs)
        if (mirror / TARGET).read_bytes() != (C / TARGET).read_bytes():
            raise ValueError("Rebuilt object differs from production")
        return
    with (mirror / ledger).open("w", newline="") as f:
        f.writelines(line + "\n" for line in lines if not line.startswith(prefix))
        writer = csv.writer(f, lineterminator="\n")
        for at in sorted(changed):
            writer.writerow(
                [
                    "generated_6E770",
                    NAME,
                    f"0x{at:03X}",
                    "0x" + raw[at : at + 4].hex().upper(),
                    "0x" + expected[at : at + 4].hex().upper(),
                    ":".join(refs[at][0]),
                    ":".join(relocs[at][0]),
                    "Bind text renderer color bytes and compact literals",
                    "",
                    "",
                    "false",
                ]
            )
    print("Checked binding rows", len(changed))
    subprocess.run(["make", str(TARGET)], cwd=mirror, check=True)
    compare_padded(mirror / TARGET, C / TARGET, expected, relocs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--scheduled",
        action="store_true",
        help="Derive the ledger, verify retail bytes and compare the complete production object",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        path = Path(tmp)
        check(args.source, path / "conker", args.scheduled)


if __name__ == "__main__":
    main()
