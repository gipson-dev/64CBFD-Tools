"""Execute the original caller slice, point-light function, base-color helper and lookup."""

from tools.tests.game_point_light_1515e888_match_native import vector, output
from tools.tests.game_point_light_1515e888_match_qualify import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, Case
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
import math
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
import math

ENTRY, BASE, LOOKUP, WIN, END = 0x1515E888, 0x1515E278, 0x1515EB84, 0x15130F74, 0x15130FD0
TABLE, COUNT, AMBIENT, HEAD = 0x800D9E28, 0x800D9E21, 0x800DCD20, 0x800DCD80
ELF = (B / "conker/build/conker.us.elf").read_bytes()


def code(va, n):
    i = elf_slot_offset(ELF, va, n * 4)
    return struct.unpack_from(">%dI" % n, ELF, i)


def block(va, ws):
    return dict(zip(range(va, va + len(ws) * 4, 4), ws))


rom = (C / "conker.us.bin").read_bytes()
window = struct.unpack_from(">23I", rom, 0x15E424)
assert (
    hashlib.sha256(rom[0x15E424:0x15E480]).hexdigest()
    == json.loads((O / "map-v2.json").read_bytes())["abi"]["caller_window_sha256"]
)
assert window[15] == 0x0D457A22
H = {**block(BASE, code(BASE, 113)), **block(LOOKUP, code(LOOKUP, 61))}


def stream(p):
    if p is None:
        return TRUTH[FN]
    raw, refs = payload(p, FN)
    return tuple(bound_blob(raw, refs, SYMBOLS))


def word(x):
    return x & 0xFFFFFFFF


def make(k, caller):
    count, xyz, base, alias, lights, indices = vector(k)
    coincident = k in (576, 577)
    if coincident:
        xyz = lights[0][0]
        indices[0] = 0
        count = 2
        alias = False
        lights[0] = (xyz, lights[0][1], 577 - k)
    if caller:
        assert all(abs(t) < 1 << 24 for t in xyz)
        alias = False
    m = {STACK + i: 0x55 for i in range(-1280, 400)}
    phase = 8 * (k % 2)
    h = STACK + phase
    where = h + 128 if caller else (0x30005 if alias else 0x41001)
    m.update({0x41000 + i: 0x5A for i in range(5)})
    m[COUNT] = count
    put(m, HEAD, 0)
    for j, b in enumerate(base):
        m[AMBIENT + j] = b
    for i, (pt, col, power) in enumerate(lights):
        p = 0x30000 + 64 * i
        for j, b in enumerate(pt):
            put(m, p + 14 + j * 2, b & 65535, 2)
        for j, b in enumerate(col):
            m[p + 5 + j] = b
        m[p + 47] = power
    for i, idx in enumerate(indices):
        put(m, TABLE + 4 * i, 0 if idx == 4 else 0x30000 + 64 * idx)
    unused = -32768 + k
    if caller:
        for i, c in enumerate(xyz):
            put(m, h + 240 + i * 4, bits(c + (-0.75 if c < 0 else 0.75)))
        put(m, h + 266, unused & 65535, 2)
    shade = 0 if caller else ((k >> 2) & 3) << 5
    mask = 255 if caller else word(0xAABB0000 | k)
    options = 0 if caller else 0x80000020
    args = tuple(map(word, [unused, *xyz, mask, where, shade, options]))
    scaled = tuple(b * (4 - (shade >> 5)) >> 2 for b in base)
    if coincident:
        expect = [min(255, a + b) for a, b in zip(scaled, lights[0][1])] if k == 576 else [0] * 3
    else:
        expect = output((count, xyz, scaled, alias, lights, indices))
    return m, args, expect, phase


class Probe(Instructions):
    def __init__(self, m, args, phase, caller, ws):
        conn = dict(H)
        if caller:
            conn.update(block(ENTRY, ws))
            conn[END] = 0
        FactoryOracle.__init__(
            self,
            window if caller else ws,
            m,
            Case(phase=phase),
            entry=WIN if caller else ENTRY,
            s={},
            connected=conn,
            arguments=(0,) if caller else args,
        )
        self.rr = self.r[:]
        self.ff = self.f[:]
        self.condition = False
        if caller:
            self.code = WindowCode(self.code, self)
            self.code.ends = (END,)

    def execute(self, w):
        op, fmt, ft, fs, fd, fn = (
            w >> 26,
            w >> 21 & 31,
            w >> 16 & 31,
            w >> 11 & 31,
            w >> 6 & 31,
            w & 63,
        )
        if op == 17 and fmt == 20 and fn == 32:
            v = word(self.f[fs])
            self.f[fd] = bits(float(v if v < 1 << 31 else v - (1 << 32)))
        elif op == 17 and fmt == 16 and fn == 3:
            a = floating(self.f[fs])
            b = floating(self.f[ft])
            self.f[fd] = bits(a / b if b else math.inf if a else math.nan)
        elif op == 17 and fmt == 16 and fn == 13:
            v = floating(self.f[fs])
            self.f[fd] = word(math.trunc(v)) if math.isfinite(v) else 0x80000000
        else:
            super().execute(w)
        self.r[0] = 0

    def record_call(self, t):
        a = tuple(map(word, self.arguments({ENTRY: 8, BASE: 7, LOOKUP: 5}[t])))
        self.calls.append((t, a))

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
        q.condition,
        q.current_pc,
        q.delay_of,
        q.all_accesses,
    )


def check(k, caller, streams, cut=None):
    m, args, want, phase = make(k, caller)
    first = None
    h = STACK + phase
    calls = ([(ENTRY, args)] if caller else []) + [(BASE, args[1:]), (LOOKUP, (*args[1:5], 0))]
    for i, ws in enumerate(streams):
        q = Probe(dict(m), args, phase, caller, ws)
        q.cut = cut
        try:
            q.run()
            assert not caller and cut is None
        except WindowBoundary:
            assert caller and cut is None
        except AccessBoundary:
            assert cut is not None and cut == q.all_accesses
        if cut is None:
            assert q.calls == calls, (q.calls, calls)
            assert q.r[16:24] == q.rr[16:24] and q.r[28:31] == q.rr[28:31] and q.ff[20:] == q.f[20:]
            if not caller:
                assert q.r[31] == q.rr[31]
            out = args[5]
            assert [q.memory[out + j] for j in range(3)] == want, (
                k,
                caller,
                i,
                want,
                [q.memory[out + j] for j in range(3)],
            )
            if caller:
                assert [read(q.memory, h + 226 - 2 * j, 2) for j in range(3)] == want
            assert all(
                h - 1280 <= a < h + (400 if caller else 32) or a in range(out, out + 3)
                for typ, a, n, v in q.trace
                if typ == "W"
            )
        if first is None:
            first = q
        elif ws == TRUTH[FN]:
            assert state(q) == state(first)
        else:

            def ordered(trace):
                private = []
                rest = []
                for event in trace:
                    op, p, n, _ = event
                    if op == "R" and h - 20 <= p <= h - 12 and n == 4:
                        private.append(event)
                    else:
                        rest.append(event)
                return rest, sorted(private)

            assert (q.memory, ordered(q.trace), q.calls, q.r) == (
                first.memory,
                ordered(first.trace),
                first.calls,
                first.r,
            ), (k, i)
    return first


def exercise():
    dest = O / "guest-v13.json"
    assert not dest.exists()
    streams = [stream(obj) for obj in (None, PAD, RAW)]
    assert streams[0] == streams[1] != streams[2]
    complete = 0
    faults = 0
    coverage = set()
    caller_count = 0
    for k in [*range(40), *range(120, 132), *range(248, 578)]:
        for caller in [False, True]:
            if caller and any(abs(t) >= 1 << 24 for t in vector(k)[1]):
                continue
            q = check(k, caller, streams)
            coverage.update(q.visits)
            complete += 3
            caller_count += 3 * caller
            if k in (0, 3, 9, 576, 577):
                for cut in range(q.all_accesses):
                    check(k, caller, streams[:2], cut)
                    faults += 2
    missed = [i for i in range(191) if ENTRY + 4 * i not in coverage]
    assert len(missed) <= 24, missed
    row = dict(
        passed=True,
        executions=complete,
        caller_executions=caller_count,
        caller_window_words=23,
        interrupted_executions=faults,
        full_target_words_visited=191 - len(missed),
        missed=missed,
        raw_public_and_private_memory_equal=True,
        raw_private_coordinate_read_permutation=True,
        connected_default_color_lookup=True,
        empty_lookup_list=True,
        coincident_division="modeled",
        source_installed=False,
        new_matching_credit=0,
    )
    dest.write_text(json.dumps(row, indent=2) + "\n")
    print(row)


def main():
    exercise()
