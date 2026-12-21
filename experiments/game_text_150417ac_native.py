"""Compare a generated_6E770 C candidate with retail on 32-bit x86.

Run with python -m tools.experiments.game_text_150417ac_native SOURCE.
Build the original mapper and metrics alongside the renderer. Replay the
retail cosine results, checking each input, and compare both drawing calls,
state, returned cursor and all 8 KiB of command memory for each case.
"""

import argparse
from pathlib import Path
import struct
import subprocess as sp
import tempfile
import re
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_text_150417ac_guest import inputs, makevm

R = Path(__file__).resolve().parents[2]
C = R / "conker"


def words(*values):
    return struct.pack("<%dI" % len(values), *values)


def flip(data):
    return words(*struct.unpack(">%dI" % (len(data) // 4), data))


def vectors():
    rom = (C / "conker.us.bin").read_bytes()
    vm = makevm(rom, rom[0x6EC5C:0x6FD84], rom[0x23D5D0:0x23D644], capture_cosine=True)
    cases = list(inputs())
    blob = bytearray(
        words(len(cases)) + rom[0x22A3F0:0x22A450] + flip(rom[0x23D5BC:0x23D5D0])
    )
    expected = []
    for t in cases:
        data = t[0]
        ret, events, dl, state, active = vm(t)
        blob.extend(
            struct.pack("<6f4Ii", *t[1:], -1 if data is None else len(data))
            + (data or b"").ljust(32, b"\0")
        )
        log = []
        for tag, *v in events:
            if tag in ("cos", "result"):
                blob.extend(words(*v))
            if tag == "load":
                addr, icon, frame, packet, flags, args = v
                log.extend(
                    [
                        1,
                        addr - 0x80300000,
                        icon,
                        frame,
                        *struct.unpack(">HHB", packet),
                        flags[0],
                        *struct.unpack(">5I", args),
                    ]
                )
            if tag == "draw":
                addr, packet, x, y = v
                log.extend([2, addr - 0x80300000, *struct.unpack(">HHB", packet), x, y])
        log.extend([ret - 0x80300000, state[2], *state[9:], active[0]])
        expected.append(words(*log) + flip(dl))
    return blob, expected


def check(source):
    src = source.read_text()
    header = (
        src[: src.index("extern u8 D_800848D0")]
        + src[src.index("void func_150415E0(") :]
    )
    fixture = (R / "tools/tests/fixtures/text_150417ac.c").read_text()
    blob, expected = vectors()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "candidate.h").write_text(header)
        (p / "native.c").write_text(fixture)
        (p / "cases.bin").write_bytes(blob)
        cmd = native_command("-O2")
        cmd = [str(R / v) if v.startswith("conker/") else v for v in cmd]
        cmd += ["-Wno-type-limits", "-Wno-unused-variable"]
        cmd += [
            "-Wl,--defsym,D_" + v + "=0x" + v
            for v in re.findall(r"extern u8 D_(80091\w{3})\[\];", header)
            + ["800859A0", "800873D0", "80087408"]
        ]
        cmd += ["native.c", "-o", "native"]

        for opt in ["-O0", "-O2"]:
            cmd[2] = opt
            sp.run(cmd, cwd=p, check=True)
            q = sp.run([p / "native"], cwd=p, capture_output=True)
            pos = 0
            for i, row in enumerate(expected):
                out = q.stdout[pos : pos + len(row)]
                if out != row:
                    first = next(
                        (k for k, (x, y) in enumerate(zip(out, row)) if x != y),
                        len(out),
                    )
                    raise SystemExit(
                        f"{opt} case {i} differs at byte {first}, process status {q.returncode}"
                    )
                pos += len(row)
            q.check_returncode()
            if pos != len(q.stdout):
                raise SystemExit("unexpected trailing output")
            print(opt, len(expected), "cases matched", pos, "bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    check(parser.parse_args().source)
