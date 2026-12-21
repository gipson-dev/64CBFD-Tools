"""Replay the dialogue window on 32-bit x86 with recorded retail trig results."""

from pathlib import Path
import struct, tempfile, subprocess as sp, sys
from tools.experiments.game_window_1516b6bc_guest import rom, vm, cases
from tools.tests.test_game_projected_packet_draw import native_command


def main():
    R = Path(__file__).resolve().parents[2]
    source = Path(sys.argv[1]).read_text()
    header = (
        source[: source.index("s32 func_1516A770")]
        + source[
            source.index("typedef struct {") : source.index(
                "/* Select a bank or direct request"
            )
        ]
        + source[
            source.index("typedef struct {", source.index("return w;")) : source.index(
                "#undef WINDOW_COMBINE"
            )
        ]
    )
    trig = []
    ref = vm(rom[0x198B6C:0x199D28], trig)
    samples = list(cases())

    def pack(*v):
        return struct.pack("<%dI" % len(v), *v)

    def words(v):
        return struct.unpack(">%dI" % (len(v) // 4), v)

    data = bytearray(
        pack(
            len(samples),
            *struct.unpack_from(">HH", rom, 0x235022),
            *struct.unpack_from(">HH", rom, 0x235042),
            0x22340,
            0x8000
        )
    )
    expected = []
    for t in samples:
        trig.clear()
        ret, events, w, dl, rgb = ref(t)
        data.extend(struct.pack("<4Ifi5f4s2f", *t, t[9] + 25, t[9] - 9))
        assert len(trig) == (4 if t[1] and t[2] else 0)
        data.extend(pack(*trig))
        logs = []
        for event in events:
            k, addr, *args = event
            logs.extend(
                [{"setup": 1, "draw": 2, "text": 3}[k], (addr - 0x80300000) // 8]
            )
            color = int.from_bytes(args[-1], "big")
            if k == "text":
                assert args[0] == 0x80200000
                logs.extend([args[1], args[2], *words(args[3]), color])
            else:
                if k == "setup":
                    logs.extend(args[:2])
                    args = args[2:]
                logs.extend(
                    [
                        *struct.unpack(">HHB", args[0]),
                        args[1][0],
                        color,
                        *words(args[2]),
                    ]
                )
                if k == "draw":
                    logs.extend(args[3:5])
        logs.extend(
            [
                (ret - 0x80300000) // 8,
                *words(w[72:80]),
                *words(w[112:116]),
                int.from_bytes(rgb, "big"),
            ]
        )
        expected.append(pack(*logs, *words(dl)))
    with tempfile.TemporaryDirectory() as root:
        p = Path(root)
        (p / "candidate.h").write_text(header)
        (p / "cases.bin").write_bytes(data)
        fixture = R / "tools/tests/fixtures/window_1516b6bc.c"
        for opt in ("-O0", "-O2"):
            cmd = [
                str(R / v) if v.startswith("conker/") else v
                for v in native_command(opt)
            ]
            sp.run(cmd + ["-I.", str(fixture), "-o", "native"], cwd=p, check=True)
            q = sp.run([p / "native"], cwd=p, capture_output=True)
            off = 0
            for i, row in enumerate(expected):
                actual = q.stdout[off : off + len(row)]
                if row != actual:
                    j = next(
                        (j for j, (x, y) in enumerate(zip(row, actual)) if x != y),
                        len(actual),
                    )
                    raise ValueError(
                        (
                            opt,
                            i,
                            j,
                            row[j : j + 8].hex(),
                            actual[j : j + 8].hex(),
                            q.returncode,
                        )
                    )
                off += len(row)
            assert q.returncode == 0 and len(q.stdout) == off
            print(opt, len(samples), off)


if __name__ == "__main__":
    main()
