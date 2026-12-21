"""Compare x86 menu camera outputs and callback arguments to the retail guest.
Feed the two guest sine results back to C while checking both argument bits.
"""

import subprocess as sp, struct, sys, tempfile
from pathlib import Path
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_orbit_151e6c1c_guest import cases, slot, vm, rom


def swap(buf, offsets, width=4):
    b = bytearray(buf)
    for k in offsets:
        b[k : k + width] = b[k : k + width][::-1]
    return b


def state(buf):
    return swap(swap(buf, range(0, 32, 4)), [32], 2)


def main():
    root = Path(__file__).resolve().parents[2]
    source = Path(sys.argv[1]).read_text()
    spline = (
        (root / "conker/src/game/generated_76C90.c")
        .read_text()
        .split("f32 func_150497E0(f32 *points")[1]
        .split("\n}")[0]
    )
    header = (
        """#include <ultra64.h>
extern s8 *D_8008FDD4;
extern s32 *D_800DBFF0,D_800BE9E4;
extern u8 D_800AB570[];
f32 sinf(f32);
f32 func_150497E0(f32 *points"""
        + spline
        + "\n}\n"
        + source[
            source.index("typedef struct {\n    f32 turn,") : source.index(
                "#undef ORBIT"
            )
        ]
    )
    run, _ = vm(slot)
    data = bytearray(4)
    loads = []
    for a, w, n in [
        (0x8FF40, 1, 6),
        (0x8FF88, 1, 8),
        (0x8FFB0, 1, 12),
        (0xAB570, 1, 8),
        (0x8FF78, 1, 6),
        (0x8FF80, 1, 6),
        (0x8FF48, 4, 6),
        (0x8FF90, 4, 8),
        (0x8FF60, 4, 6),
        (0xAB908, 2, 12),
        (0xAB920, 2, 16),
        *((k, 4, 1) for k in range(0xABA64, 0xABA8C, 4)),
    ]:
        off = a + 0x1A4AC0
        data.extend(swap(rom[off : off + w * n], range(0, w * n, w), w))
        loads.append(f"take(&D_800{a:05X},{w*n});")
    expected = []
    for t in cases():
        events, trig, s, snd, cam, actor, obj = run(t)
        data.extend(state(t[0]))
        data.extend(struct.pack("<iifiiII", *t[1:], *trig))
        row = bytearray(struct.pack("<%dI" % len(events), *events))
        row += (
            state(s)
            + snd
            + swap(cam, range(0, len(cam), 4))
            + swap(actor, [24, 604])
            + swap(obj, range(128, 4096, 256))
        )
        expected.append(row)
    struct.pack_into("<I", data, 0, len(expected))
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "fixture.c").write_text(
            (root / "tools/tests/fixtures/orbit_151e6c1c.c")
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
