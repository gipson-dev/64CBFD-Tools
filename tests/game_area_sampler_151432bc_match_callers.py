"""Verify every inbound setup, the fifth o32 word and the forwarded position."""

from tools.tests.game_area_sampler_151432bc_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary

MAP = json.loads((O / "map-v2.json").read_bytes())
OWNER_PTR = 0x74000
specs = [
    (0x150EC5DC, 16, (17, 19, 20, 21), (0x6C, 0x74, 0x68, 0x70)),
    (0x15105A94, 20, (18, 22, 23, 30), (0xCC, 0xD4, 0x8C, 0x88)),
    (0x151A8F1C, None, (), (0, 8, 16, 20)),
    (0x151CE914, 16, (17, 20, 21, 22), (0xC0, 0xC8, 0xA0, 0xC4)),
]


def callset():
    rows = []
    for i, (start, reg, regs, offs) in enumerate(specs):
        p = MAP["sites"][i]
        d = MAP["callers"][p["caller"]]
        base = int(d["start"], 16)
        pc = int(p["pc"], 16)
        b = (O / "callers-v18" / (p["caller"] + ".bin")).read_bytes()
        assert hashlib.sha256(b).hexdigest() == d["retail_sha256"]
        assert (span(base, len(b)) == b) == (i != 3)
        ws = struct.unpack(">%dI" % (len(b) // 4), b)
        assert ws[(pc - base) // 4] == (3 << 26 | (ENTRY >> 2) & 0x3FFFFFF)
        stop = pc + 8 if reg else base + len(b)
        window = ws[(start - base) // 4 : (stop - base) // 4]
        for r, k in zip(regs, offs):
            assert 0x27A00000 + (r << 16) + k in ws[: (start - base) // 4]
        rows.append((start, stop, reg, regs, offs, window))
    return rows


class Caller(Probe):
    def __init__(self, ws, x, row):
        st, self.stop, reg, regs, offs, w = row
        c = Case(phase=8 * (x[3] & 1))
        m = fixture(x)
        h = STACK + c.phase
        m.update({h + j: 165 for j in range(160, 320)})
        self.out = tuple((h if reg else Y) + j for j in offs)
        self.args = (A, *self.out)
        put(m, OWNER_PTR if reg else OWNER_PTR + 44, A)
        link = dict(HELPERS)
        link.update(dict(zip(range(ENTRY, ENTRY + 4 * len(ws), 4), ws)))
        if reg:
            link[self.stop] = 0
        FactoryOracle.__init__(
            self, w, m, c, entry=st, s={}, connected=link, arguments=(OWNER_PTR, Y, Y + 16, Y + 20)
        )
        if reg:
            self.r[reg] = OWNER_PTR
            for i, v in zip(regs, self.out):
                self.r[i] = v
            self.f[6] = bits(17.5)
            self.f[24] = bits(4.0)
            self.code = WindowCode(self.code, self)
            self.code.ends = (self.stop,)
        self.rr = self.r[:]
        self.ff = self.f[:]
        self.fcsr = 0x800004 if x[3] & 1 else 0
        self.condition = bool(self.fcsr & 0x800000)
        self.saved = None
        self.restored = False
        self.want, self.ev, self.expected_writes = reference(m, self.out)

    def record_call(self, t):
        if t == ENTRY:
            a = tuple(self.arguments(5))
            assert not self.calls and a == self.args, (a, self.args)
            self.calls.append((t, a))
        else:
            super().record_call(t)

    def verify(self, iswindow):
        try:
            self.run()
            assert not iswindow
        except WindowBoundary:
            assert iswindow
        assert self.calls == [(ENTRY, self.args)] + self.ev
        assert (
            self.r[16:24] == self.rr[16:24]
            and self.rr[28:31] == self.r[28:31]
            and self.ff[20:] == self.f[20:]
        )
        assert self.want[0] == data(self.memory, A - 8, 48) and self.want[2] == data(
            self.memory, SEED, 8
        )
        for _, p, n, v in self.expected_writes:
            assert read(self.memory, p, n) == v
        if not iswindow:
            assert (
                read(self.memory, Y + 4) == read(self.memory, Y + 16) and self.r[31] == self.rr[31]
            )


def main():
    ss = streams()
    wins = callset()
    total = 0
    rejected = 0
    for row in wins:
        for j in (0, 1, 3, 15, 17, 18, 20, 32, 64, 127, 128, 255):
            for fl in range(4):
                x = (0xE4 + fl, j % 7, bits(ANGLES[j % len(ANGLES)]), j, 0)
                qs = []
                for ws in ss:
                    q = Caller(ws, x, row)
                    q.verify(row[2] is not None)
                    qs.append(q)
                    total += 1
                assert states(qs[0]) == states(qs[2])
                assert qs[1].memory == qs[0].memory and qs[1].trace == qs[0].trace
        # Change the outgoing stack offset, preserving opcode and register.
        orig = row[-1]
        (where,) = [k for k, v in enumerate(orig) if (v & 0xFFE0FFFF) == 0xAFA00010]
        broken = list(orig)
        broken[where] ^= 4
        q = Caller(ss[2], x, (*row[:-1], broken))
        try:
            q.verify(row[2] is not None)
        except AssertionError as e:
            assert e.args and e.args[0][0][:-1] == q.args[:-1] and e.args[0][0][-1] != q.args[-1]
            rejected += 1
        else:
            raise AssertionError
    assert rejected == 4
    r = dict(
        passed=True,
        executions=total,
        call_sites=4,
        full_wrapper=1,
        argument_windows=3,
        existing_exact_callers=3,
        retail_only="func_151CE6D0",
        stacked_bottom_controls=rejected,
        installed=False,
        new_matching_credit=0,
    )
    print(r)
    p = O / "calls-v19b.json"
    assert not p.exists()
    p.write_text(json.dumps(r, indent=2) + "\n")
