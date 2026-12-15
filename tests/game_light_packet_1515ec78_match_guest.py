"""Execute the original caller slice, light packet function and matrix transform."""

from tools.tests.game_light_packet_1515ec78_match_native import vector, output
from tools.tests.game_light_packet_1515ec78_match_qualify import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, Case
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
import math

ENTRY, BASE, WIN, END = 0x1515EC78, 0x150A7960, 0x1515E0C8, 0x1515E154
TABLE, LIGHT, DISPLAY, COORD = 0x800D9C10, 0x30000, 0x45000, 0x8050FFF0
ELF = (B / "conker/build/conker.us.elf").read_bytes()


def code(va, n):
    i = elf_slot_offset(ELF, va, n * 4)
    return struct.unpack_from(">%dI" % n, ELF, i)


def block(va, ws):
    return dict(zip(range(va, va + len(ws) * 4, 4), ws))


rom = (C / "conker.us.bin").read_bytes()
window = struct.unpack_from(">35I", rom, WIN - ENTRY + 0x18C128)
assert window[16] == 0xC000000 | ((ENTRY >> 2) & 0x3FFFFFF) and window[34] == 0xAC460004
H = block(BASE, code(BASE, 40))
assert (
    hashlib.sha256(struct.pack(">40I", *H.values())).hexdigest()
    == "30f70048d0ec3e01c57fb1236ca47321995a732b3d00e54c45919cbf449a32c9"
)


def stream(p):
    if p is None:
        return TRUTH[FN]
    raw, refs = payload(p, FN)
    return tuple(bound_blob(raw, refs, SYMBOLS))


def word(x):
    return x & 0xFFFFFFFF


def make(k, caller):
    v = vector(k)
    view, flags, indir, floats, pos, point, matrix, valid = v
    hit, direction, vals = output(v)
    skip = caller and k % 19 == 0
    m = {STACK + i: 0x55 for i in range(-192, 400)}
    phase = 8 * (k % 2)
    h = STACK + phase
    out = [0x41002, LIGHT + 6, LIGHT, LIGHT + 4, 0x41000, 0x41000, 0x41000][k % 7]
    for p in [LIGHT, out, DISPLAY]:
        m.update({p + i: 0x5A for i in range(-2, 70)})
    m[LIGHT + 4] = int(skip)
    m[LIGHT + 47] = k & 255
    m[LIGHT + 48] = valid
    for i in range(3):
        put(m, COORD + 4 * i, bits(floats[i]))
        put(
            m, LIGHT + 14 + 2 * i, ([-32768, COORD >> 16, COORD][i] if indir else pos[i]) & 65535, 2
        )
        m[LIGHT + 5 + i] = (29 * k + 87 * i) & 255
        for j in range(4):
            put(m, LIGHT + 20 + j * 6 + 2 * i, (100 * j + 7 * i - 29) & 65535, 2)
    for i, t in enumerate(matrix):
        put(m, TABLE + view * 64 + 4 * i, bits(t))
    args = tuple(map(word, [LIGHT, view, out, *point, flags]))
    if caller:
        for i, x in enumerate([view, *point]):
            put(m, h + 316 + i * 4, word(x))
    want = {a: b for a, b in m.items() if not h - 192 <= a < h + 392}
    calls = [(ENTRY, args)] if caller and not skip else []
    if not skip:
        if not hit:
            calls.append((BASE, (TABLE + view * 64, *map(bits, pos), h - 16, h - 12, h - 8)))
            for i, t in enumerate(vals):
                put(want, LIGHT + 20 + view * 6 + 2 * i, t & 65535, 2)
            want[LIGHT + 48] |= 1 << view
        for i in range(3):
            want[out + i] = want[LIGHT + 5 + i]
            want[out + 4 + i] = want[LIGHT + 5 + i]
            want[out + 8 + i] = direction[i] & 255
            for shift in (32, 40):
                put(want, out + shift + 2 * i, vals[i] & 65535, 2)
        want[out + 12] = want[LIGHT + 47]
    if caller:
        put(want, DISPLAY, 0xDC28000A | (0x5A << 8))
        put(want, DISPLAY + 4, out)
    return m, args, want, phase, calls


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
        if caller:
            self.r[16] = LIGHT
            self.r[6] = args[2]
            self.r[18] = args[-1]
            self.r[19] = DISPLAY
            self.r[10] = 0x5A << 3
            self.r[11] = 0xDC280000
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
        elif op == 17 and fmt == 16 and fn == 4:
            self.f[fd] = bits(math.sqrt(floating(self.f[fs])))
        elif op == 17 and fmt == 16 and fn == 6:
            self.f[fd] = self.f[fs]
        elif op == 0 and fn == 4:
            self.r[fs] = word(self.r[ft] << (self.r[fmt] & 31))
        else:
            super().execute(w)
        self.r[0] = 0

    def record_call(self, t):
        a = tuple(map(word, self.arguments({ENTRY: 7, BASE: 7}[t])))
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
    m, args, want, phase, calls = make(k, caller)
    first = None
    h = STACK + phase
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
            assert q.r[16:24] == q.rr[16:24] and q.r[28:32] == q.rr[28:32] and q.ff[20:] == q.f[20:]
            for p, b in want.items():
                assert q.memory[p] == b, (k, caller, hex(p), b, q.memory[p])
            assert all(
                h - 128 <= p < h + (0x138 if caller else 12) or p in want
                for op, p, n, b in q.trace
                if op == "W"
            )
            if caller:
                assert q.r[6] == args[2] and q.r[2] == DISPLAY
        if first is None:
            first = q
        else:
            assert state(q) == state(first)
    return first


def exercise():
    dest = O / "guest-v13.json"
    assert not dest.exists()
    streams = [stream(obj) for obj in (None, PAD, RAW)]
    assert streams[0] == streams[1] == streams[2]
    complete = 0
    faults = 0
    coverage = set()
    caller_count = 0
    for k in range(512):
        for caller in [False, True]:
            q = check(k, caller, streams)
            coverage.update(q.visits)
            complete += 3
            caller_count += 3 * caller
            if k in (0, 3, 4, 7, 34, 38, 39, 63):
                for cut in range(q.all_accesses):
                    check(k, caller, streams, cut)
                    faults += 3
    missed = [i for i in range(191) if ENTRY + 4 * i not in coverage]
    assert (
        missed == [77]
        and all(a in coverage for a in H)
        and all(WIN + j * 4 in coverage for j in range(35))
    ), missed
    row = dict(
        passed=True,
        executions=complete,
        caller_executions=caller_count,
        caller_window_words=35,
        interrupted_executions=faults,
        full_target_words_visited=191 - len(missed),
        missed=missed,
        raw_public_and_private_memory_equal=True,
        helper_visited=40,
        all_streams_equal=True,
        source_installed=False,
        new_matching_credit=0,
    )
    dest.write_text(json.dumps(row, indent=2) + "\n")
    print(row)


def main():
    exercise()
