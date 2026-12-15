"""Compare raw and scheduled MIPS against retail, using all three real helpers."""

from tools.tests.game_area_sampler_151432bc_match_padding import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, Case, data
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_random_selector_outputs_match import next_seed
import math

ENTRY, COS, RNG, RF = 0x151432BC, 0x151423D8, 0x150ADA20, 0x150ADA68
SEED, SCALE, TAB, DEG, A, Y = 0x800885B0, 0x8009F740, 0x8009A220, 0x800A5644, 0x32000, 0x52000
ELF = (B / "conker/build/conker.us.elf").read_bytes()


def span(p, n):
    j = elf_slot_offset(ELF, p, n)
    return ELF[j : j + n]


def code(p, n):
    return struct.unpack(">%dI" % n, span(p, n * 4))


def mapping(p, n):
    return dict(zip(range(p, p + 4 * n, 4), code(p, n)))


HELPERS = {**mapping(COS, 27), **mapping(RNG, 18), **mapping(RF, 25)}


def rom(p, n):
    return dict(enumerate(span(p, n), p))


DATA = {**rom(TAB, 260), **rom(SCALE, 4), **rom(DEG, 4)}
assert read(DATA, SCALE) == 0x37800080 and read(DATA, DEG) == bits(256 / 360)
F = lambda x: floating(bits(x))
getf = lambda m, p: floating(read(m, p))
half = lambda x: ((x & 65535) ^ 32768) - 32768
X, Y1, Z, H = Y, Y + 4, Y + 8, Y + 12
OUTPUTS = [
    (X, Z, Y1, H),
    (X, X, Y1, H),
    (X, Z, H, H),
    (H, H, H, H),
    (A + 4, Z, Y1, H),
    (X, A, H, A + 8),
    (X, Z, A, A + 4),
    (Y + 12, Y + 8, Y + 4, Y),
]
INPUTS = [
    (5, 12, -9, 21, 8, 19),
    (0, 0, 0, 0, 0, 0),
    (-1, -2, -3, -4, -5, -6),
    (-32768, 32767, -32768, 32767, 32767, -32768),
    (32767, -32768, 32767, -32768, 32767, 32767),
    (0, 123, 9, 0, -32768, -1),
    (7, -32768, 13, 143, -32768, -99),
]
ANGLES = [
    0.0,
    0.5,
    1.40625,
    90.0,
    180.0,
    270.0,
    359.9,
    360.0,
    720.0,
    65536.0,
    -0.0,
    -0.2,
    -1.5,
    -360.0,
    2.0**31,
    2.0**32,
    2.0**33,
    -(2.0**32),
    float("inf"),
    -float("inf"),
    float("nan"),
]


def cases():
    for j in range(256):
        for shape in range(4):
            yield (4 * (j & 63) + shape, j % len(INPUTS), bits(j * (360 / 256) + 0.25), j, 0)
    for i in range(len(ANGLES)):
        for shape in range(4):
            for k in range(1, len(OUTPUTS)):
                yield (0xE0 | shape, i % len(INPUTS), bits(ANGLES[i]), i, k)


def seed(j):
    return ((0x123456789ABCDEF0 * (j + 1)) ^ j * 0x9E3779B9) & 0x1FFFFFFFF


def fixture(x):
    fl, i, t, j, k = x
    m = dict(DATA)
    for a, n in [(A - 8, 48), (Y - 8, 32), (STACK - 256, 416)]:
        m.update({a + b: (j + 17 * b) & 255 for b in range(n)})
    for h, v in enumerate(INPUTS[i]):
        put(m, A + 2 * h, v, 2)
    put(m, A + 16, t)
    put(m, A + 21, fl, 1)
    put(m, SEED, seed(j), 8)
    put(m, STACK + 8 * (j & 1) + 16, OUTPUTS[k][3])
    return m


def signature(m):
    return data(m, A - 8, 48), data(m, Y - 8, 32), data(m, SEED, 8)


def reference(m, o):
    m = dict(m)
    events = []
    writes = []
    s = lambda i: half(read(m, A + 2 * i, 2))

    def out(i, v):
        p = o[i]
        put(m, p, bits(v))
        writes.append(("W", p, 4, bits(v)))

    def rand(t):
        events.append((t, None))
        v = next_seed(read(m, SEED, 8))
        put(m, SEED, v, 8)
        return v & 255 if t == RNG else F((v & 65535) * getf(m, SCALE))

    def cos(t):
        a = t & 255
        events.append((COS, a))
        return [1, -1, -1, 1][a // 64] * getf(m, TAB + 4 * abs((a + 64) % 128 - 64))

    shape = m[A + 21] & 3
    if shape == 3:
        out(0, s(0))
        out(1, s(2))
    elif shape == 2:
        angle = F(getf(m, A + 16) * getf(m, DEG))
        a = int(angle) & 255 if -1.0 < angle < 2.0**32 else 255
        sn, cs = cos(a - 64), cos(a)
        x = F(F(rand(RF) * (2 * s(3))) - s(3))
        z = F(F(rand(RF) * (2 * s(5))) - s(5))
        out(0, F(s(0) + F(F(x * cs) + F(z * sn))))
        out(1, F(s(2) + F(F(z * cs) - F(x * sn))))
    else:
        a = rand(RNG)
        sn, cs = cos(a - 64), cos(a)
        r = F(rand(RF) * s(3))
        out(0, F(s(0) + F(r * cs)))
        out(1, F(s(2) - F(r * sn)))
    out(2, s(1) + s(4))
    out(3, s(1) - (s(4) if shape & 1 else 0))
    return signature(m), events, writes


def streams():
    raw = tuple(bound_blob(*payload(ROOT / "stage2.o", FN), SYMBOLS))
    padded = tuple(bound_blob(*payload(O / "pad-v12/owner.o", FN), SYMBOLS))
    assert padded == truth and len(raw) == 252
    return truth, raw, padded


class Probe(Instructions):
    def __init__(self, ws, x):
        c = Case(phase=8 * (x[3] & 1))
        FactoryOracle.__init__(
            self,
            ws,
            fixture(x),
            c,
            entry=ENTRY,
            s={},
            connected=dict(HELPERS),
            arguments=(A, *OUTPUTS[x[4]][:3]),
        )
        self.rr = self.r[:]
        self.ff = self.f[:]
        self.fcsr = 0x800004 if x[3] & 1 else 0
        self.condition = bool(self.fcsr & 0x800000)
        self.saved = None
        self.restored = False

    def execute(self, w):
        op, fmt, ft, fs, fd, fn = (
            w >> 26,
            w >> 21 & 31,
            w >> 16 & 31,
            w >> 11 & 31,
            w >> 6 & 31,
            w & 63,
        )
        if op == 17 and fmt == 2:
            assert fs == 31
            self.r[ft] = self.fcsr
            if ft == 25:
                self.saved = self.fcsr
        elif op == 17 and fmt == 6:
            assert fs == 31
            self.fcsr = self.r[ft] & 0xFFFFFFFF
            self.condition = bool(self.fcsr & 0x800000)
            if ft == 25:
                self.restored = True
                assert self.fcsr == self.saved
        elif op == 17 and fmt == 16 and fn == 36:
            v = floating(self.f[fs])
            assert self.fcsr == 1
            if not -(2.0**31) <= v < 2.0**31:
                self.fcsr |= 0x10040
                self.f[fd] = 0x80000000
            else:
                if int(v) != v:
                    self.fcsr |= 0x1004
                self.f[fd] = int(v) & 0xFFFFFFFF
        elif op == 17 and fmt == 16 and fn == 7:
            self.f[fd] = self.f[fs] ^ 0x80000000
        elif op == 17 and fmt == 20 and fn == 32:
            v = self.f[fs]
            self.f[fd] = bits(float(v if v < 1 << 31 else v - (1 << 32)))
        else:
            super().execute(w)
        self.r[0] = 0

    def record_call(self, t):
        assert t in (RNG, RF, COS)
        if self.saved is not None:
            assert self.restored and self.fcsr == self.saved
        self.calls.append((t, self.r[4] if t == COS else None))

    def hook(self, t):
        raise AssertionError(hex(t))


def states(q):
    return (
        q.r,
        q.f,
        q.hi,
        q.lo,
        q.memory,
        q.trace,
        q.calls,
        q.fcsr,
        q.condition,
        q.current_pc,
        q.delay_of,
        q.all_accesses,
    )


def check(ss, x, cut=None):
    if cut is None:
        want, events, writes = reference(fixture(x), OUTPUTS[x[4]])
    qs = []
    for idx, ws in enumerate(ss):
        if idx == 1 and cut is not None:
            continue
        q = Probe(ws, x)
        q.cut = cut
        try:
            q.run()
        except AccessBoundary:
            assert cut is not None and q.all_accesses == cut
        else:
            assert cut is None
            assert q.rr[16:24] == q.r[16:24] and q.rr[28:] == q.r[28:] and q.ff[20:] == q.f[20:]
            assert q.calls == events, (x, idx, q.calls, events)
            assert q.restored == ((x[0] & 3) == 2)
            assert signature(q.memory) == want, (x, idx, signature(q.memory), want)
            assert [
                v
                for v in q.trace
                if v[0] == "W" and v[1] != SEED and not STACK - 256 < v[1] < STACK + 128
            ] == writes, (x, writes)
        if idx == 2:
            assert states(qs[0]) == states(q)
        elif idx == 1:
            assert q.memory == qs[0].memory and q.trace == qs[0].trace, (x, idx)
        qs.append(q)
    return qs


def main():
    ss = streams()
    seen = [set(), set(), set()]
    n = 0
    counts = {}
    faults = 0
    for x in cases():
        qs = check(ss, x)
        n += 1
        for j, q in enumerate(qs):
            seen[j] |= q.visits
        if x[4] == 0 and x[3] in (0, 1) or x[4] == 6 and x[3] in (15, 17):
            for cut in range(qs[0].all_accesses):
                check(ss, x, cut)
                faults += 2
    for j, ws in enumerate(ss):
        missed = [i for i in range(len(ws)) if ENTRY + i * 4 not in seen[j]]
        counts[j] = missed
    assert all(set(HELPERS) <= s for s in seen) and counts == {0: [77], 1: [77], 2: [77]}
    r = dict(
        passed=True,
        cases=n,
        unreached_indices=counts,
        interruptions=faults,
        guest_executions=n * 3,
        real_helper_words=len(HELPERS),
        original_padded_full_state=True,
        raw_access_order=True,
        conversion_status_model_only=True,
        new_matching_credit=0,
        source_installed=False,
    )
    print(r)
    p = O / "guest-v16c.json"
    assert not p.exists()
    p.write_text(json.dumps(r, indent=2) + "\n")
