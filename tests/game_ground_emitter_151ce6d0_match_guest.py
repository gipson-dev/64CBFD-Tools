"""Execute the original dispatcher, three emitter streams, sampler, cosine and RNGs."""

from tools.tests.game_ground_emitter_151ce6d0_match_qualify import *
from tools.tests import game_area_sampler_151432bc_match_guest as sm
from tools.tests.game_area_sampler_151432bc_match_guest import (
    STACK,
    A,
    COS,
    RF,
    RNG,
    SCALE,
    TAB,
    SEED,
    DEG,
    Probe,
    FactoryOracle,
    Case,
    AccessBoundary,
    put,
    read,
    F,
    getf,
    data,
    bits,
    floating,
    next_seed,
    half,
)

T = 0x151CE6D0
DIS = 0x15149264
GROUND = 0x1504530C
EMIT = 0x1513D2F0
SAMPLE = 0x151432BC
RETIRE = 0x1516972C
PARAM = 0x800AAFF0
VIEW = 0x80082FA0
TICK = 0x800BE9A4
TABLE = 0x800A4AA0
STEP = 0x800BE9E4
SELECT = 0x8008A56C
EXPIRE = 0x15193390
EXPIRY_TABLE = 0x8008A4C4
G = 0x47000
REC = 0x48000
E = REC + 40
elf = (B / "conker/build/conker.us.elf").read_bytes()


def span(addr, n):
    p = elf_slot_offset(elf, addr, n)
    return elf[p : p + n]


def code(addr, n):
    return struct.unpack(">%dI" % n, span(addr, 4 * n))


def block(addr, w):
    return dict(zip(range(addr, addr + len(w) * 4, 4), w))


dispatcher = code(DIS, 45)
helpers = {**block(SAMPLE, code(SAMPLE, 254)), **sm.HELPERS}
assert all(code(p, 1)[0] == v for p, v in helpers.items())
for v, n in [(TAB, 260), (SCALE, 4), (DEG, 4)]:
    assert span(v, n) == data(sm.DATA, v, n)
assert span(SELECT, 4) == struct.pack(">I", T) and span(EXPIRY_TABLE, 4) == struct.pack(
    ">I", EXPIRE
)


def fixture(k):
    angle = (
        [-7.5, 360.0, 2.0**32, 2.0**33, 2.0**34, float("nan")][k // 4 % 6]
        if k % 4 == 2 and k & 64
        else (k * 59) % 360 + 0.5
    )
    m = sm.fixture((k % 256, k % len(sm.INPUTS), bits(angle), k, 0))
    for p, n in [(REC, 128), (G, 8), (STACK - 1024, 1136)]:
        m.update({p + i: (k + 19 * i + 37) & 255 for i in range(n)})
    m.update(dict(enumerate(span(PARAM, 24), PARAM)))
    put(m, SELECT, T)
    put(m, EXPIRY_TABLE, EXPIRE)
    rate = [0, 1.5e6, 3.5e6, -2.5e5][(k // 7) % 4]
    initial = [1.0, 1.000000119, 2.0, 3.5, 0.0, -3.0, 4.25][k % 7]
    put(m, E, A)
    put(m, E + 4, bits(rate))
    put(m, E + 8, bits(initial))
    put(m, E + 12, G)
    put(m, G + 2, [0, 1, 2, 4, 8, 32768, 65535][k // 4 % 7], 2)
    put(m, VIEW, [-1, 0, 1, 3, 15, 16, 31, 32, 33][k // 28 % 9] & 0xFFFFFFFF)
    put(m, TICK, bits(1 if k & 4 else 0.5))
    put(m, STEP, 2)
    put(m, REC + 13, k & 1, 1)
    put(m, REC + 14, (0 if k % 5 == 1 else 12), 2)
    put(m, REC + 16, 1 if k & 4 else 255, 1)
    put(m, REC + 17, 33, 1)
    return m


def mutate(m, j):
    put(m, E + 16, bits(82.25 - j))
    put(m, REC + 1, 202 + j, 1)
    put(m, REC + 12, 133 + j, 1)
    put(m, E + 12, G + 4)


def hits(k, j):
    return [1, 0, j & 1, 1 - (j & 1), int(j % 3 == 0)][(k // 3) % 5]


def expected(k, dis, m):
    m = dict(m)
    events = []
    packets = []
    reads = []
    base = STACK + 8 * (k & 1) - 24 * dis - 264
    p = base + 164
    if dis:
        events.append((T, (REC,)))
        if m[REC + 13] & 1:
            put(m, REC + 14, (read(m, REC + 14, 2) - 2) & 65535, 2)

    def rand(t):
        events.append((t, ()))
        v = next_seed(read(m, SEED, 8))
        put(m, SEED, v, 8)
        return v & 0xFFFFFFFF if t == RNG else F((v & 65535) * getf(m, SCALE))

    a = F(
        getf(m, E + 8)
        + F(F(F(F(5624 + F(rand(RF) * 3973)) * F(1e-10)) * getf(m, TICK)) * getf(m, E + 4))
    )
    views = read(m, VIEW)
    views = 0 if views == 0xFFFFFFFF else views + 1
    shown = read(m, G + 2, 2) & ((1 << min(views, 16)) - 1)
    if a > 1 and shown:
        for off, v, n in [
            (0, 0x6A002203, 4),
            (4, 100, 2),
            (8, 0, 8),
            (16, 0xFFFFFFFF, 4),
            (44, 0, 8),
            (56, 0, 4),
            (60, bits(1.0), 4),
            (64, 0x1CC0061, 4),
            (69, 255, 1),
            (70, 7, 2),
            (72, G, 4),
        ]:
            put(m, p + off, v, n)
    j = 0
    while a > 1:
        if shown:
            vals = [rand(RF) for _ in range(4)]
            for off, v in [
                (40, F(F(vals[0] * 409) - 1308) * F(0.001)),
                (52, F(F(vals[1] * 121) + 23) * F(0.001)),
                (20, F(vals[2] * 25) + 10),
                (24, F(vals[3] * 60) + 60),
            ]:
                put(m, p + off, bits(v))
            coords = (p + 28, p + 36, p - 4, p + 32)
            events.append((SAMPLE, (A, *coords)))
            sig, calls, writes = sm.reference(m, coords)
            events.extend((t, () if t != COS else (num,)) for t, num in calls)
            for _, ad, n, v in writes:
                put(m, ad, v, n)
            put(m, SEED, int.from_bytes(sig[2], "big"), 8)
            events.append((GROUND, (p + 28, read(m, p - 4), E + 16)))
            reads.append(data(m, p + 28, 12))
            mutate(m, j)
            if hits(k, j):
                put(m, p + 32, read(m, E + 16))
                put(m, p + 68, rand(RNG) % 101 + 155, 1)
                events.append(
                    (EMIT, (p, TABLE, 0x1C, 0, 0, 0x22, 0, 0, 0, 0, m[REC + 12], m[REC + 1]))
                )
                packets.append(data(m, p, 88))
            j += 1
        a = F(a - 1.0)
    put(m, E + 8, bits(a))
    if dis and half(read(m, REC + 14, 2)) < 0:
        if m[REC + 16] == 1:
            events.append((EXPIRE, (REC,)))
            if k & 8:
                put(m, REC + 14, 12, 2)
        if half(read(m, REC + 14, 2)) < 0:
            events.append((RETIRE, (REC,)))
    return events, packets, reads, m


class Emitter(Probe):
    def __init__(self, k, dis, m, ws):
        c = Case(phase=8 * (k & 1))
        connected = dict(helpers)
        if dis:
            connected.update(block(T, ws))
        FactoryOracle.__init__(
            self,
            dispatcher if dis else ws,
            m,
            c,
            entry=DIS if dis else T,
            s={},
            connected=connected,
            arguments=(REC,),
        )
        self.rr = self.r[:]
        self.ff = self.f[:]
        self.fcsr = 0
        self.condition = False
        self.saved = None
        self.restored = False
        self.k = k
        self.samples = []
        self.packets = []

    def record_call(self, t):
        count = {EXPIRE: 1, T: 1, RETIRE: 1, SAMPLE: 5, GROUND: 3, EMIT: 12, COS: 1, RNG: 0, RF: 0}[
            t
        ]
        a = tuple(x & 0xFFFFFFFF for x in self.arguments(count)) if count else ()
        self.calls.append((t, a))
        if t == GROUND:
            self.samples.append(data(self.memory, a[0], 12))
        if t == EMIT:
            self.packets.append(data(self.memory, a[0], 88))

    def hook(self, t):
        if t == GROUND:
            j = len(self.samples) - 1
            mutate(self.memory, j)
            value = hits(self.k, j)
        elif t == EMIT:
            value = 0 if len(self.packets) % 2 else 0x12340
        elif t == EXPIRE:
            if self.k & 8:
                put(self.memory, REC + 14, 12, 2)
            value = 0
        else:
            assert t == RETIRE
            value = 0xDEADBEEF
        for reg in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[reg] = 0xA5000000 + reg
        self.f[:20] = [0xA5000000 + x for x in range(20)]
        self.lo = 0x99999999
        self.hi = 0x88888888
        self.r[2] = value


def streams():
    raw = bound_blob(*payload(RAW, FN), {**SYMBOLS, ".rodata": 0x800AAF40})
    padded = bound_blob(*payload(O / "selected-v12-padded.o", FN), SYMBOLS)
    assert tuple(raw) == tuple(padded) == truth
    return truth, raw, padded


def test(k, dis, ss, cut=None):
    m = fixture(k)
    want, packets, reads, after = expected(k, dis, m)
    qs = []
    for i, ws in enumerate(ss):
        q = Emitter(k, dis, dict(m), ws)
        q.cut = cut
        try:
            q.run()
        except AccessBoundary:
            assert cut != None and q.all_accesses == cut
        else:
            assert cut == None
            assert q.r[16:24] == q.rr[16:24] and q.r[28:] == q.rr[28:] and q.f[20:] == q.ff[20:]
            assert q.calls == want, (k, dis, q.calls[:10], want[:10])
            assert q.packets == packets, (
                k,
                dis,
                [(j, a, b) for j, (a, b) in enumerate(zip(q.packets[0], packets[0])) if a != b],
            )
            assert q.samples == reads, (k, dis, q.samples[:2], reads[:2])
            assert all(
                q.memory[ad] == value
                for ad, value in after.items()
                if not STACK - 1024 <= ad < STACK + 112
            ), (k, dis)
            assert all(
                STACK - 1024 <= p < STACK + 112 or p in (SEED, E + 8, REC + 14)
                for typ, p, n, v in q.trace
                if typ == "W"
            )
        if qs:
            assert (
                sm.states(q) == sm.states(qs[0])
                and q.packets == qs[0].packets
                and q.samples == qs[0].samples
            )
        qs.append(q)
    return qs[0]


def suite(ss, n, probes):
    seen = set()
    ground = emitted = interrupted = 0
    counts = {}
    paths = set()
    for k in range(n):
        for dis in (False, True):
            q = test(k, dis, ss)
            seen.update(q.visits)
            ground += len(q.samples)
            emitted += len(q.packets)
            if q.samples:
                paths.add((k & 3, bool(q.packets)))
            if (k, dis) in probes:
                for cut in range(q.all_accesses):
                    test(k, dis, [ss[0], ss[2]], cut)
                    interrupted += 2
    missed = {
        name: [i for i in range(size) if v + 4 * i not in seen]
        for name, v, size in [
            ("emitter", T, 212),
            ("dispatcher", DIS, 45),
            ("sampler", SAMPLE, 254),
            ("cos", COS, 27),
            ("rng", RNG, 18),
            ("float", RF, 25),
        ]
    }
    print(
        "missed",
        missed,
        "paths",
        len(paths),
        "ground",
        ground,
        "packets",
        emitted,
        "interrupted",
        interrupted,
        flush=True,
    )
    return dict(
        missed=missed,
        paths=len(paths),
        executions=6 * n,
        dispatched=3 * n,
        direct=3 * n,
        queries_per_stream=ground,
        packets_per_stream=emitted,
        interrupted=interrupted,
    )


def main():
    result = suite(
        streams(),
        504,
        {(1, True), (31, True), (182, False), (202, True), (231, True), (232, False)},
    )
    assert (
        result["paths"] == 8
        and result["missed"]["emitter"] == [176]
        and result["missed"]["dispatcher"] == []
    )
    result.update(passed=True, source_installed=False, new_matching_credit=0)
    with (O / "guest-v17.json").open("x") as f:
        json.dump(result, f, indent=2)
