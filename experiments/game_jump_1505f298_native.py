"""Compare native jump state and helper call boundaries to retail with a cleared stack.
Run from the repository root with python -m tools.experiments.game_jump_1505f298_native SOURCE.
"""

import subprocess as sp, struct, sys, tempfile
from pathlib import Path
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_jump_1505f298_guest import cases, slot, vm


def swap(a, s):
    x = bytearray(a)
    y = bytearray(s)
    for i in (
        0x14,
        0x18,
        0x1C,
        0x20,
        0x24,
        0x28,
        0x3C,
        0x44,
        0x4C,
        0xB8,
        0xC0,
        0x118,
        0x180,
        0x184,
        0x1CC,
    ):
        x[i : i + 4] = x[i : i + 4][::-1]
    for i in (0x76, 0x78, 0x7A, 0x84):
        x[i : i + 2] = x[i : i + 2][::-1]
    for i in (8, 0x46, 0x4C, 0x68):
        y[i : i + 2] = y[i : i + 2][::-1]
    return x, y


def snapshot(a, s):
    x, y = swap(a, s)
    return x[:0x31C] + x[0x320:] + y


def main():
    root = Path(__file__).resolve().parents[2]
    source = Path(sys.argv[1]).read_text()
    # Isolate the jump handler from unrelated actor functions in this owner.
    start = source.index("void func_151C6EA0(void *, u8, s32);")
    header = (
        source[:source.index("void func_15194FF4")]
        + """
extern u8 D_800CBFA8[];
void func_1506045C(struct127 *,u32,u32,f32,s32);
void func_15060A30(s32, struct127 *);
void func_151AE264(struct127 *);
s32 func_1506E46C(s32, s32, s32);
"""
        + source[start:source.index("#undef MOTION_SIGNED", start)]
    )
    run, _ = vm(slot)
    data = bytearray(4)
    expected = []
    for i, t in enumerate(cases()):
        a, s = swap(t[0], t[1])
        data.extend(a)
        data.extend(s)
        data.extend(struct.pack("<9i", *t[2:-2], t[-1]))
        events, a, s = run(t[:-2] + (0, t[-1]))
        row = bytearray()
        for addr, args, x, y in events:
            row.extend(struct.pack("<%dI" % (1 + len(args)), addr, *args))
            row.extend(snapshot(x, y))
        row.extend(snapshot(a, s))
        expected.append(row)
    struct.pack_into("<I", data, 0, len(expected))
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "candidate.h").write_text(header)
        (p / "cases.bin").write_bytes(data)
        for opt in ["-O0", "-O2"]:
            cmd = [
                str(root / v) if v.startswith("conker/") else v
                for v in native_command(opt)
            ]
            cmd += [
                "-I.",
                "-fno-strict-aliasing",
                "-Wno-unused-variable",
                "-Wl,--defsym,func_1000EFB4=0x1000efb4",
                "-Wl,--defsym,D_80099428=0x80099428",
                str(root / "tools/tests/fixtures/jump_1505f298.c"),
                "-o",
                "native",
            ]
            sp.run(cmd, cwd=p, check=True)
            q = sp.run([p / "native"], cwd=p, capture_output=True)
            off = 0
            for i, row in enumerate(expected):
                out = q.stdout[off : off + len(row)]
                if row != out:
                    k = next(
                        (k for k, (x, y) in enumerate(zip(row, out)) if x != y),
                        len(out),
                    )
                    raise ValueError(
                        (
                            opt,
                            i,
                            k,
                            row[k : k + 8].hex(),
                            out[k : k + 8].hex(),
                            q.returncode,
                        )
                    )
                off += len(row)
            assert q.returncode == 0 and off == len(q.stdout)
            print(opt, len(expected), off)


if __name__ == "__main__":
    main()
