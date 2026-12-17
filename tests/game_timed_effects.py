"""Independent slot 75 countdown model and bounded MIPS runner."""
from dataclasses import dataclass
import itertools
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits, u32 = fp.bits, fp.u32

ENTRY=0x150AF7C4
FRNG, RNG, RESOURCE, FACTORY, COPY = 0x150ADA68, 0x150ADA20, 0x151D8E6C, 0x1515548C, 0x10022EC0
RECORD, OUTPUT, STEP = 0x30000, 0x60000, 0x800BE9E4
FIELDS = tuple(i for i in range(0x42) if i != 0x11) + (0x44,)


@dataclass(frozen=True)
class Case:
    first: int = 0
    second: int = 0
    timestep: int = 1
    lifetime: int = 31
    resource: int = 77
    float_draws: tuple = tuple(map(bits, (.5, .25, .75, .125, .625, 1., 0., .5)))
    integer_draws: tuple = (70, 71, 40, 6, 0, 1, 120, 10)
    float_flags: object = None
    allocation_mask: int = 3
    mode: int = 0
    phase: int = 0
    fcsr: int = 0


def half(value):
    return ((value & 65535) ^ 32768) - 32768


def fixture(c):
    m = {STACK+i: (i*17+0xA5) & 255 for i in range(-2048, 512)}
    m.update({RECORD+i: 0xA5 for i in range(48)})
    m[RECORD+12], m[RECORD+1] = 0xAB, 0xCD
    put(m, RECORD+14, c.lifetime, 2)
    put(m, RECORD+40, c.first, 2)
    put(m, RECORD+42, c.second, 2)
    put(m, STEP, c.timestep)
    put(m, 0x8009F7D0, bits(3.1415927))
    put(m, 0x8009F7D4, bits(.268))
    m.update({OUTPUT+i: 0xA5 for i in range(256)})
    return m


def public(m):
    return {a: v for a, v in m.items() if not STACK-2048 <= a < STACK+512}


def snapshot(m, home, fcsr, target=None, args=()):
    payload = ()
    if target == FACTORY:
        payload = tuple(m[args[0]+i] for i in FIELDS)
    if target == COPY:
        payload = tuple(m[args[1]+i] for i in range(16))
    return tuple(m[RECORD+i] for i in range(48)), read(m, STEP), payload, fcsr


def provider(m, c, target, args, ordinal, home):
    if target == FRNG:
        return c.float_draws[ordinal-1]
    if target == RNG:
        if c.mode & 8:
            m[RECORD+12] = 0xAB + ordinal
            m[RECORD+1] = 0xCD ^ ordinal
        return c.integer_draws[ordinal-1]
    if target == RESOURCE:
        return c.resource
    if target == FACTORY:
        if c.mode & 1 and ordinal == 1:
            put(m, STEP, 5)
            put(m, RECORD+42, 4, 2)
            put(m, RECORD+14, 3, 2)
        if not c.allocation_mask & (1 << (ordinal-1)):
            return 0
        answer = OUTPUT + 128*(ordinal-1)
        for i in range(88):
            m[answer+16+i] = m[args[0]+i]
        m[answer+104] = args[1]
        return answer
    assert target == COPY and args[2] == 16
    for i in range(16):
        m[args[0]+i] = m[args[1]+i]
    return args[0]


def reference(initial, c, home=None):
    m = dict(initial)
    home = STACK+c.phase if home is None else home
    frame = home - 264
    calls, observations, counts = [], [], {}
    fcsr = c.fcsr

    def calc(a, b, op):
        nonlocal fcsr
        value, flags = fp.arithmetic(a, b, op, fcsr & 3)
        fcsr = (fcsr & ~0x3F000) | flags
        return value

    def call(target, *args):
        nonlocal fcsr
        counts[target] = counts.get(target, 0) + 1
        calls.append((target, args))
        observations.append(snapshot(m, home, fcsr, target, args))
        value = provider(m, c, target, args, counts[target], home)
        if target == FRNG and c.float_flags is not None:
            fcsr = (fcsr & ~0x3F000) | c.float_flags[counts[target]-1]
        return value

    def scaled(scale, offset):
        return calc(calc(call(FRNG), bits(scale), 2), bits(offset), 0)

    def expired(offset):
        addr = RECORD + offset
        left = half(read(m, addr, 2) - read(m, STEP))
        put(m, addr, left, 2)
        return left < 0

    def emit(first, coords, resource, lifetime, flags, opacity):
        d = frame + (0xAC if first else 0x40)
        for i, value in enumerate(coords):
            put(m, d+4*i, value)
        m[d+16] = resource
        put(m, d+18, lifetime, 2)
        put(m, d+20, flags, 2)
        put(m, d+22, 1, 2)
        put(m, d+24, 255, 2)
        for i, value in enumerate((0, 255, 255, 255, opacity, 255, 255, 255, 255, 255)):
            m[d+26+i] = value
        words = (0, 0x200004, 0x1F0601, 25, 84 if first else 85, 128, 32)
        for i, value in enumerate(words):
            put(m, d+36+4*i, value)
        m[d+64], m[d+65], m[d+68] = 0, 10 if first else 7, 0
        return call(FACTORY, d, 6 if first else 0, 0, 0, 16 if first else 0,
                    m[RECORD+12], m[RECORD+1])

    if expired(40):
        motion = frame + 0x9C
        x = scaled(280., -140.)
        y = calc(call(FRNG), bits(50.), 2)
        angle = calc(call(FRNG), bits(3.1415927), 2)
        angle = calc(angle, angle, 0)
        speed = calc(call(FRNG), bits(.268), 2)
        for i, value in enumerate((x, y, angle, speed)):
            put(m, motion+4*i, value)
        call(FRNG)
        lifetime = min(call(RNG) % 71 + 20, half(read(m, RECORD+14, 2)))
        result = emit(True, (0, 0, bits(1.), bits(115.)), 255, lifetime, 33, call(RNG) % 71 + 40)
        if result:
            call(COPY, result+112, motion, 16)
        put(m, RECORD+40, call(RNG) % 41 + 45, 2)

    if expired(42):
        x, y = scaled(280., -140.), scaled(200., -100.)
        scale = scaled(2., 1.)
        resource = call(RESOURCE)
        lifetime = min(call(RNG) % 7 + 5, half(read(m, RECORD+14, 2)))
        flags = 33 + 2*bool(call(RNG)) + 4*bool(call(RNG))
        emit(False, (x, y, scale, scale), resource, lifetime, flags, call(RNG) % 121 + 80)
        put(m, RECORD+42, call(RNG) % 11 + 3, 2)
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

    def record_call(self, target):
        arity = {ENTRY: 1, FRNG: 0, RNG: 0, RESOURCE: 0, FACTORY: 7, COPY: 3}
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
            if self.c.float_flags is not None:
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
    for a, b, dt, life, mask, rm in itertools.product(
            (0, 1, -32768), (0, 1, -1), (0, 1), (-1, 10, 100), range(4), range(4)):
        yield Case(a, b, dt, life, allocation_mask=mask, fcsr=rm, phase=8*(mask & 1))
    for value in (0, 1, 0x80000000, 0xFFFFFFFF):
        for mask, mode in itertools.product(range(4), (1, 8, 9)):
            yield Case(integer_draws=(value,)*8, allocation_mask=mask, mode=mode)
    yield Case(integer_draws=(0, 1, 2, 3, 1, 0, 6, 7))
