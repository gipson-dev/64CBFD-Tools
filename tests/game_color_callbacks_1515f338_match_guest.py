"""Compare all three callbacks on actual dispatcher, sinf, phase wrap and setter paths."""

from tools.tests.game_color_callbacks_1515f338_match_qualify import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, Case
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
import math

F = lambda x: floating(bits(x))
OUTER, INNER, SETTER, SIN, WRAP = 0x1515F270, 0x1515F2E8, 0x1515D4D4, 0x15047D60, 0x15144B68
TARGET_VA = [int(n[5:], 16) for n in TARGETS]
SIZES = dict(zip(TARGET_VA, (163, 163, 200)))
SIZES.update({OUTER: 18, INNER: 20, SETTER: 19, SIN: 104, WRAP: 24})
ELF = (B / "conker/build/conker.us.elf").read_bytes()


def span(addr, n):
    at = elf_slot_offset(ELF, addr, n)
    return ELF[at : at + n]


def words(addr):
    n = SIZES[addr]
    return struct.unpack(">%dI" % n, span(addr, 4 * n))


def block(addr, w):
    return dict(zip(range(addr, addr + len(w) * 4, 4), w))


ACT, ARG, COLOR, FLOATS, PHASE, TICK, STEP, FULL, DIRTY = (
    0x32000,
    0x34000,
    0x800DCD20,
    0x800DCD94,
    0x800DCDA0,
    0x800BE9A4,
    0x800A6530,
    0x800A56A4,
    0x800DCD7C,
)
ROM = {}
for p, size in [(0x8008B090, 64), (0x80085EB0, 12), (0x80098D90, 20), (STEP, 4), (FULL, 4)]:
    ROM.update(dict(enumerate(span(p, size), p)))
assert (
    read(ROM, 0x8008B094) == INNER
    and [read(ROM, 0x8008B0C0 + 4 * i) for i in range(3)] == TARGET_VA
)
getf = lambda m, p: floating(read(m, p))
PI2 = getf(ROM, FULL)


def wave(x):
    h = (bits(x) >> 22) & 511
    if h < 230:
        return x
    assert h < 310
    n = 0
    if h >= 255:
        f = F(x * getf(ROM, 0x80085EB0))
        n = math.trunc(F(f + (0.5 if f >= 0 else -0.5)))
        x = F(F(x - F(n * getf(ROM, 0x80085EB4))) - F(n * getf(ROM, 0x80085EB8)))
    sq = F(x * x)
    acc = getf(ROM, 0x80098DA0)
    for off in [12, 8, 4]:
        acc = F(F(acc * sq) + getf(ROM, 0x80098D90 + off))
    y = F(F(F(x * sq) * acc) + x)
    return -y if n & 1 else y


def stream(obj):
    group = {p: words(p) for p in (OUTER, INNER, SETTER, SIN, WRAP)}
    for n in TARGETS:
        raw, refs = payload(obj, n) if obj else (None, None)
        group[int(n[5:], 16)] = tuple(bound_blob(raw, refs, SYMBOLS)) if obj else TRUTH[n]
    return group


def fixture(k, j, path):
    m = dict(ROM)
    for p, n in [(STACK - 352, 448), (COLOR, 8), (ACT, 64), (ARG, 32)]:
        m.update({p + i: (i * 13 + 57 * k + 11) & 255 for i in range(n)})
    put(m, DIRTY, 0xACACACAC)
    put(m, ACT + 59, [1, 1, 1, 0, 2, 1, 1, 1, 1, 1, 1][path], 1)
    put(m, ARG + 24, {8: -1, 9: 12, 10: 10}.get(path, 1) & 0xFFFFFFFF)
    put(m, ARG + 28, {5: 3, 6: -1, 7: 0x7FFFFFFF}.get(path, j) & 0xFFFFFFFF)
    put(m, COLOR + 7, [0, 0, 1, 255][k // 8 % 4], 1)
    phase = F(
        [0.0, 0.01, 1.4, -1.4, 1.58, -2.0, PI2, PI2 + 0.125, 3.142, -7.0, 13.0, -13.0, 0.00001][
            k % 13
        ]
    )
    put(m, PHASE, bits(phase))
    put(m, TICK, bits([0.0, 0.25, -2.0, 1.0, 4.5][k % 5]))
    val = wave(phase)
    targets = [
        (97.0, 96.0, 98.0),
        (229.0, 253.0, 160.0),
        tuple(F(F(val * a) + b) for a, b in ((29.5, 127.5), (71.0, 109.0), (26.0, 26.0))),
    ][j]
    for i, v in enumerate(targets):
        start = (
            v
            if k >> i & 1
            else (0.0, 128.75, 255.0, 300.5, 4096.0, -512.0, 2.0**32, 2.0**33, 2.0**34, -0.01)[
                (k // 3 + i) % 10
            ]
        )
        put(m, FLOATS + i * 4, bits(start))
    return m, targets


def reference(k, j, path, m, dest):
    r = dict(m)
    events = []
    vals = [read(m, COLOR + i, 1) for i in range(3)]
    if path >= 2 and path <= 7:
        events.append((INNER, (ACT, ARG)))
    if path > 2:
        return r, events
    if path:
        events.append((TARGET_VA[j], (ACT, ARG)))
    if j == 2:
        events.append((SIN, (read(m, PHASE),)))
        phase = F(getf(m, PHASE) + F(getf(m, TICK) * getf(m, STEP)))
        events.append((WRAP, (bits(phase),)))
        while phase > PI2:
            phase = F(phase - PI2)
        while phase < 0:
            phase = F(phase + PI2)
        put(r, PHASE, bits(phase))
    for i, d in enumerate(dest):
        p = FLOATS + i * 4
        x = getf(m, p)
        if x != d:
            y = F(x + F(F(d - x) * 0.5))
            put(r, p, bits(y))
            vals[i] = (int(y) & 255) if 0 <= int(y) < 1 << 32 else 255
    events.append((SETTER, tuple(vals + [0])))
    if not read(m, COLOR + 7, 1):
        for i, v in enumerate(vals):
            put(r, COLOR + i, v, 1)
        put(r, DIRTY, 1)
    return r, events


class Probe(Instructions):
    def __init__(self, k, j, path, m, ss):
        entry = (TARGET_VA[j], INNER, OUTER)[min(path, 2)]
        connected = {}
        for a, w in ss.items():
            if a != entry:
                connected.update(block(a, w))
        FactoryOracle.__init__(
            self,
            ss[entry],
            m,
            Case(phase=8 * (k & 1)),
            entry=entry,
            s={},
            connected=connected,
            arguments=(ACT, ARG),
        )
        self.rr = self.r[:]
        self.ff = self.f[:]
        self.fcsr = 4 if k & 1 else 0
        self.condition = False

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
            self.r[ft] = (self.fcsr & ~0x800000) | (int(self.condition) << 23)
        elif op == 17 and fmt == 6:
            assert fs == 31
            self.fcsr = self.r[ft] & 0xFFFFFFFF
            self.condition = bool(self.fcsr & 0x800000)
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
        assert t in SIZES
        args = (
            (self.f[12],)
            if t in (SIN, WRAP)
            else tuple(v & 0xFFFFFFFF for v in self.r[4 : 8 if t == SETTER else 6])
        )
        self.calls.append((t, args))

    def hook(self, t):
        raise AssertionError(hex(t))


def state(q):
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


def check(k, j, path, streams, cut=None):
    m, dest = fixture(k, j, path)
    want, calls = reference(k, j, path, m, dest)
    first = None
    for ss in streams:
        q = Probe(k, j, path, dict(m), ss)
        q.cut = cut
        try:
            q.run()
        except AccessBoundary:
            assert cut is not None and cut == q.all_accesses
        else:
            assert cut is None
            assert q.calls == calls, (k, j, path, q.calls, calls)
            assert q.rr[16:24] == q.r[16:24] and q.rr[28:] == q.r[28:] and q.ff[20:] == q.f[20:]
            bad = [
                (hex(addr), q.memory.get(addr), value)
                for addr, value in want.items()
                if not STACK - 352 <= addr < STACK + 96 and q.memory.get(addr) != value
            ]
            assert not bad, (k, j, path, bad[:6])
            assert all(
                STACK - 352 <= a < STACK + 96
                or a
                in (
                    COLOR,
                    COLOR + 1,
                    COLOR + 2,
                    COLOR + 7,
                    DIRTY,
                    FLOATS,
                    FLOATS + 4,
                    FLOATS + 8,
                    PHASE,
                )
                for typ, a, n, v in q.trace
                if typ == "W"
            )
        if first is None:
            first = q
        else:
            assert state(q) == state(first), (k, j, path, cut)
    return first


def suite(ss, n):
    seen = set()
    active = blocked = cuts = 0
    probes = []
    jumps = set()
    for k in range(n):
        for j in range(3):
            for path in range(11 if k < 16 else 3):
                q = check(k, j, path, ss)
                seen.update(q.visits)
                if path < 3:
                    active += len(ss)
                else:
                    blocked += len(ss)
                jumps.update(t for t, _ in q.calls)
                if (k, path) in ((0, 2), (1, 1), (2, 0), (7, 2), (16, 2), (22, 2), (27, 2)) or (
                    j == 2 and k == 0 and path in (3, 5, 6, 8, 9, 10)
                ):
                    probes.append((k, j, path, q.all_accesses))
    for k, j, path, count in probes:
        for cut in range(count):
            check(k, j, path, [ss[0], ss[-1]], cut)
            cuts += 2
    miss = {hex(a): [i for i in range(n) if a + i * 4 not in seen] for a, n in SIZES.items()}
    print("misses", miss, flush=True)
    assert jumps == set(SIZES) - {OUTER}
    result = dict(
        passed=True,
        fixtures=n,
        executions=active + blocked,
        valid=active,
        blocked=blocked,
        cut_fixtures=len(probes),
        interrupted=cuts,
        misses=miss,
        actual_dispatchers=2,
        connected_sine_wrap_setter=True,
        source_installed=False,
        new_matching_credit=0,
    )
    print(result)
    return result


def main():
    ss = [stream(x) for x in (None, RAW, PAD)]
    result = suite(ss, 128)
    with (O / "guest-v13.json").open("x") as f:
        json.dump(result, f, indent=2)
