"""Bounded slot 44 tests for segment selection, motion data and factory calls."""
import itertools
import math
from dataclasses import dataclass
from functools import lru_cache

from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_owner_segment_query_151c87e0_fp32 import arithmetic, bits, floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read

ENTRY, FRNG, RNG = 0x150EAB10, 0x150ADA68, 0x150ADA20
FACTORY, COPY = 0x151602C0, 0x10022EC0
RECORD, OUTPUT, STEP = 0x30000, 0x60000, 0x800BE9A4
STATE = RECORD + 40
MOTION_FIELDS = (*range(32), *range(52, 58), *range(60, 64))
u32 = fp.u32


@dataclass(frozen=True)
class Case:
    accumulator: float = 2.25
    rate: float = .125
    rate_range: float = .25
    timestep: float = .5
    speed: float = 1.5
    speed_range: float = .75
    segment: tuple = (-5.5, 2.25, 7.75, -3.5, 1., 2., -3., 1.25)
    float_draws: tuple = tuple(map(bits, (.5, .25, .75, 1., 0., .125, .625)))
    integer_draws: tuple = (0, 1, 0xFFFFFFFF)
    float_flags: tuple = ()
    allocation_mask: int = 7
    mode: int = 0
    phase: int = 0
    fcsr: int = 0


def fixture(c):
    m = {STACK+i: (i*17+0xA5) & 255 for i in range(-2048, 512)}
    m.update({RECORD+i: 0xA5 for i in range(104)})
    m[RECORD+12], m[RECORD+1] = 0xAB, 0xCD
    values = (*c.segment, -11.75, 255.25, c.rate, c.rate_range,
              c.accumulator, c.speed, c.speed_range)
    for i, value in enumerate(values):
        put(m, STATE+4*i, bits(value))
    put(m, STATE+60, 0x102030BF)
    put(m, STEP, bits(c.timestep))
    put(m, 0x800A1460, bits(-10000.))
    m.update({OUTPUT+i: 0xA5 for i in range(5*96)})
    return m


def public(m):
    return {a: v for a, v in m.items() if not STACK-2048 <= a < STACK+512}


def snapshot(m, home, fcsr, target=None, args=()):
    payload = ()
    if target == FACTORY:
        payload = (tuple(m[args[0]+i] for i in range(5)),
                   tuple(read(m, args[1]+i) for i in (0, 4, 8)))
    elif target == COPY:
        payload = tuple(m[args[1]+i] for i in MOTION_FIELDS)
    return read(m, STATE+48), payload, fcsr


def provider(m, c, target, args, ordinal, home):
    if target == FRNG:
        if ordinal == 1 and c.mode & 1:
            put(m, STEP, bits(.75))
            put(m, STATE+48, bits(2.5))
        return c.float_draws[(ordinal-1) % len(c.float_draws)]
    if target == RNG:
        if c.mode & 2:
            put(m, STATE+32, bits(8.5))
            put(m, STATE+60, 0xAABBCCDD)
            m[RECORD+12] = 42
        return c.integer_draws[(ordinal-1) % len(c.integer_draws)]
    if target == FACTORY:
        if c.mode & 4:
            m[args[0]+1] += 1
        return OUTPUT+96*(ordinal-1) if c.allocation_mask & (1 << (ordinal-1)) else 0
    assert target == COPY and args[2] == 64
    for i in range(64):
        m[args[0]+i] = m[args[1]+i]
    if c.mode & 8:
        put(m, STATE+48, bits(1.25))
    return args[0]


@lru_cache(maxsize=8192)
def square_root(word, mode):
    """Round finite normal roots by comparing squared adjacent float32 values."""
    value = floating(word)
    assert 0 <= value < 1.e20
    candidate = bits(math.sqrt(value))
    if floating(candidate)**2 == value:
        return candidate, 0
    lower = candidate - (floating(candidate)**2 > value)
    upper = lower + 1
    assert floating(lower)**2 < value < floating(upper)**2
    if mode == 0:
        mid = (floating(lower)+floating(upper)) * .5
        return (upper if value > mid*mid or (value == mid*mid and upper % 2 == 0) else lower), 0x1004
    return (upper if mode == 2 else lower), 0x1004


def reference(initial, c, home=None):
    m = dict(initial)
    home = STACK+c.phase if home is None else home
    header, position, motion = home-76, home-120, home-68
    calls, observations, counts = [], [], {}
    fcsr = c.fcsr

    def result(pair):
        nonlocal fcsr
        value, flags = pair
        fcsr = (fcsr & ~0x3F000) | flags
        return value

    def calc(a, b, op=0):
        return result(arithmetic(a, b, op, fcsr & 3))

    def call(target, *args):
        nonlocal fcsr
        counts[target] = counts.get(target, 0) + 1
        calls.append((target, args))
        observations.append(snapshot(m, home, fcsr, target, args))
        value = provider(m, c, target, args, counts[target], home)
        if target == FRNG and c.float_flags:
            fcsr = (fcsr & ~0x3F000) | c.float_flags[counts[target]-1]
        return value

    def state(offset):
        return read(m, STATE+offset)

    def endpoint(offset):
        draw = call(FRNG)
        return [calc(calc(state(i+16), draw, 2), state(i)) for i in (offset, offset+4)]

    def compare(value):
        nonlocal fcsr
        fcsr &= ~0x3F000
        return floating(value)

    def emit():
        speed = calc(calc(call(FRNG), state(56), 2), state(52))
        if compare(speed) == 0:
            return
        start, end = endpoint(0), endpoint(8)
        dx, dz = (calc(b, a, 1) for a, b in zip(start, end))
        squared = calc(calc(dx, dx, 2), calc(dz, dz, 2))
        length = result(square_root(squared, fcsr & 3))
        if compare(length) == 0:
            return
        inverse = calc(bits(1.), length, 3)
        velocity = [calc(delta, inverse, 2) for delta in (dx, dz)]
        if call(RNG) & 1:
            origin = start
        else:
            origin = end
            velocity = [v ^ 0x80000000 for v in velocity]
        remaining = calc(length, speed, 3)
        for i, value in enumerate((*origin, *(calc(v, speed, 2) for v in velocity))):
            put(m, motion+4*i, value)
        put(m, motion+24, remaining)
        for index in (0, 2, 1):
            value = floating((origin[0], state(32), origin[1])[index])
            put(m, position+4*index, result((u32(int(value)), 0x1004 if int(value) != value else 0)))
        color = [m[STATE+i] for i in (63, 60, 61, 62)]
        created = call(FACTORY, header, position, *color, 255, 0, 64, m[RECORD+12], m[RECORD+1])
        if created:
            call(COPY, created+24, motion, 64)

    draw = call(FRNG)
    rate = calc(state(40), calc(draw, state(44), 2))
    put(m, STATE+48, calc(state(48), calc(rate, read(m, STEP), 2)))
    if compare(state(48)) > 1:
        put(m, header, 0x0213012C)
        m[header+4] = 0
        for offset, value in ((16, state(32)), (20, state(36)), (28, bits(-10000.)), (52, 0), (60, 0)):
            put(m, motion+offset, value)
        put(m, motion+56, 0, 2)
        while True:
            emit()
            put(m, STATE+48, calc(state(48), bits(1.), 1))
            if compare(state(48)) <= 1:
                break
    return m, calls, observations, fcsr


class Oracle(fp.Oracle):
    def __init__(self, words, c, entry=ENTRY, connected=None, memory=None):
        self.c = c
        self.home = STACK + c.phase
        FactoryOracle.__init__(self, words, fixture(c) if memory is None else memory, c,
                               entry=entry, arguments=(RECORD,), connected=connected)
        self.initial = dict(self.memory)
        self.before_f = self.f[:]
        self.fcsr = c.fcsr
        self.counts, self.observations = {}, []

    def execute(self, word):
        fmt, ft, fs, fd, fn = (word >> 21) & 31, (word >> 16) & 31, (word >> 11) & 31, (word >> 6) & 31, word & 63
        if word >> 26 == 17 and fmt == 16:
            value = self.f[fs]
            if fn == 3:
                self.f[fd], flags = arithmetic(value, self.f[ft], fn, self.fcsr & 3)
            elif fn == 4:
                self.f[fd], flags = square_root(value, self.fcsr & 3)
            elif fn == 13:
                number = floating(value)
                self.f[fd], flags = u32(int(number)), 0x1004 if number != int(number) else 0
            elif fn in (6, 7):
                self.f[fd], flags = value ^ (0x80000000 if fn == 7 else 0), 0
            else:
                if fn >= 48:
                    self.fcsr &= ~0x3F000
                return super().execute(word)
            self.fcsr = (self.fcsr & ~0x3F000) | flags
            return
        super().execute(word)

    def record_call(self, target):
        arity = {ENTRY: 1, FRNG: 0, RNG: 0, FACTORY: 11, COPY: 3}
        args = tuple(map(u32, self.arguments(arity[target])))
        if target == ENTRY:
            self.home = self.r[29]
        self.calls.append((target, args))
        self.events.append(('CALL', target, args))
        self.counts[target] = self.counts.get(target, 0) + 1
        self.observations.append(snapshot(self.memory, self.home, self.fcsr, target, args))

    def clobber(self, value):
        for i in range(4):
            self.put(self.r[29]+4*i, 0xB5000000+i, 4)
        for r in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[r] = 0xA5000000+r
        self.f[:20] = [0xA5000000+i for i in range(20)]
        self.hi, self.lo = 0xA5000010, 0xA5000011
        self.r[2] = u32(value)

    def hook(self, target):
        value = provider(self.memory, self.c, target, self.calls[-1][1],
                         self.counts[target], self.home)
        self.clobber(value)
        if target == FRNG:
            self.f[0] = value
            if self.c.float_flags:
                self.fcsr = (self.fcsr & ~0x3F000) | self.c.float_flags[self.counts[target]-1]


def check(words, c):
    m = Oracle(words, c).run()
    expected, calls, observations, fcsr = reference(m.initial, c)
    assert m.calls == calls, (c, 'calls', m.calls, calls)
    assert m.observations == observations, (c, 'ordered snapshots')
    assert public(m.memory) == public(expected), (c, 'public memory')
    assert m.fcsr == fcsr, (c, 'FCSR', m.fcsr, fcsr)
    assert m.r[16:24] == m.before[16:24] and m.r[28:] == m.before[28:]
    assert m.f[20:] == m.before_f[20:]
    return m


def cases():
    for level, speed, mask, direction, mode in itertools.product(
            (0., .875, 1., 2.25, 3.5), (0., 1.25, -2.), (0, 1, 5, 7), (0, 1), range(4)):
        yield Case(level, speed=speed, speed_range=0., integer_draws=(direction,),
                   allocation_mask=mask, phase=8*direction, fcsr=mode)
    for flags, mask, rm in itertools.product(range(16), (0, 3), range(4)):
        yield Case(mode=flags, allocation_mask=mask, fcsr=rm)
    for rm in range(4):
        yield Case(segment=(1., 2., 1., 2., 0., 0., 0., 0.), fcsr=rm)
        yield Case(segment=(0., 0., 3., 4., 0., 0., 0., 0.), fcsr=rm)
