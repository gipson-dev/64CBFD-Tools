"""Compare native chain state and every callback input with a retail replay."""

import subprocess as sp, struct, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.tests.test_game_projected_packet_draw import native_command
from game_chain_1503b9bc_guest import cases, slot, vm, rom


def swap(buf, offsets, width=4):
    b = bytearray(buf)
    for k in offsets:
        b[k : k + width] = b[k : k + width][::-1]
    return b


def state(buf):
    return swap(swap(buf, range(0, 76, 4)), [76], 2)


def main():
    root = Path(__file__).resolve().parents[2]
    source = Path(sys.argv[1]).read_text()
    header = (
        '#include <ultra64.h>\n#include "structs.h"\nextern u8 D_800CC5CB[];\ns32 func_150ADA20(void);\n'
        + source[
            source.index("typedef f32 ChainMatrix") : source.index("void func_1503B7C0")
        ]
        + "void func_1503B7C0(struct127 *);\n"
        + source[source.index("s32 func_1503B95C") : source.index("#undef CHAIN_CLAMP")]
    )
    run, _ = vm(slot)
    data = bytearray(4)
    loads = []
    for a, n in [
        *((k, 4) for k in range(0x986F0, 0x98740, 16)),
        (0x98740, 5),
        (0x98754, 5),
        (0x98768, 5),
        *((k, 1) for k in range(0x98838, 0x98860, 4)),
    ]:
        off = a + 0x1A4AC0
        data.extend(swap(rom[off : off + 4 * n], range(0, 4 * n, 4)))
        loads.append(f"take(&D_800{a:05X},{4*n});")
    expected = []
    for t in cases():
        events, s, flags, base = run(t)
        data.extend(struct.pack("<I", t[0]))
        data.extend(
            swap(
                swap(t[1], [20, 24, 28, 40, 60, 64, 184, 332, 336, 468, 792, 796]),
                [118, 132],
                2,
            )
        )
        data.extend(state(t[2]))
        data.extend(swap(t[3], [44, 760, 768, 904, 1868, 1876]))
        data.extend(struct.pack("<10I", *t[4:]))
        trig = iter(run.trig)
        j = 0
        while j < len(events):
            addr = events[j]
            if addr in (0x15047C00, 0x15047D60):
                data.extend(struct.pack("<I", next(trig)))
            j += {
                0x1503B7C0: 2,
                0x15047C00: 2,
                0x15047D60: 2,
                0x150ADA20: 2,
                0x1503CB98: 5,
                0x15048360: 3,
                0x150484A0: 4,
                0x15048A70: 4,
            }[addr]
            if addr in (0x15048360, 0x150484A0, 0x15048A70):
                data.extend(struct.pack("<I", events[j - 1]))
        row = bytearray(struct.pack("<%dI" % len(events), *events))
        row += state(s) + flags + swap(base, [0, 4, 8])
        expected.append(row)
    struct.pack_into("<I", data, 0, len(expected))
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "fixture.c").write_text(
            (root / "tools/tests/fixtures/chain_1503b9bc.c")
            .read_text()
            .replace("/*TABLES*/", "\n".join(loads))
        )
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
                "-fno-builtin",
                "fixture.c",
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
