"""Independent binary32, ordered effect-update contract with bounded math services."""
from dataclasses import dataclass
from functools import lru_cache
import struct
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY, WRAP, SINE = 0x150F0E48, 0x15144B68, 0x15047D60
EFFECT, SOURCE, MARK = 0x30000, 0x50000, 0x70000
TIME, RATE0, RATE1 = 0x800BE9A4, 0x800A1870, 0x800A1874
F = lambda value: floating(bits(value))
U = lambda value: value & 0xFFFFFFFF

@dataclass(frozen=True)
class Case:
    seed: int = 0
    match: bool = True
    mutation: int = 0
    alias: int = 0
    phase: int = 0

@lru_cache(None)
def constants():
    from tools.experiments import game_owner_sine_color_150f0e48_match as p
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    blob = (p.B / 'conker/build/conker.us.elf').read_bytes()
    return tuple(struct.unpack_from('>I', blob, elf_slot_offset(blob, address, 4))[0] for address in (RATE0, RATE1))

def source_address(c):
    return (SOURCE, EFFECT, EFFECT + 0x2C, EFFECT + 0x74)[c.alias]

def fixture(c):
    m = {STACK+i: (i*17+c.seed*13+165) & 255 for i in range(-512, 512)}
    for base, length in ((EFFECT-32, 512), (SOURCE-32, 128), (MARK, 16)):
        m.update({base+i: (i*29+c.seed*11+90) & 255 for i in range(length)})
    src = source_address(c)
    for i, value in enumerate((17.25, -91.5, 10000.125)):
        put(m, src+0x14+4*i, bits(value + c.seed*.125))
    for i, value in enumerate((-.5, 0., 17.25)):
        put(m, EFFECT+0xB0+4*i, bits(value + c.seed*.25))
    put(m, EFFECT+0xA8, src)
    m[src+0x3B] = (0, 1, 127, 128, 255)[c.seed % 5]
    m[EFFECT+0xAC] = m[src+0x3B] ^ (0 if c.match else 0x55)
    put(m, TIME, bits((0., -0., .25, -.5, 1., 2., 17.25, -31.5)[c.seed % 8]))
    a, b = constants()
    put(m, RATE0, a)
    put(m, RATE1, b)
    put(m, MARK, 0)
    put(m, 0x800897F4, ENTRY)
    return m

def service(m, c, ordinal):
    put(m, MARK, ordinal)
    if c.mutation == 1 and ordinal == 1:
        put(m, EFFECT+0xB4, bits(17.25+c.seed))
        put(m, EFFECT+0xB8, bits(-91.5-c.seed))
        m[EFFECT+0xAC] ^= 0x33
    elif c.mutation == 2 and ordinal == 4:
        put(m, EFFECT+0xB4, bits(.5))
        put(m, EFFECT+0xB8, bits(.75))
        put(m, TIME, bits(-2.))
    elif c.mutation == 3 and ordinal == 2:
        put(m, EFFECT+0xA8, SOURCE+4)
        put(m, source_address(c)+0x14, bits(1234.5))

def returned(c, ordinal):
    if ordinal <= 3:
        return bits((-.5, -0., .125, .5, .875, 1., 2., 3.25)[(c.seed+ordinal) % 8])
    return bits((-1., -.875, -.5, -.125, -0., 0., .125, .5, .875, 1.)[(c.seed+ordinal) % 10])

def public(m):
    return {a: b for a, b in m.items() if not STACK-512 <= a < STACK+512}

def reference(initial, c):
    m, calls = dict(initial), []
    src = read(m, EFFECT+0xA8)
    if m[src+0x3B] != m[EFFECT+0xAC]:
        return m, calls, 0
    for i in range(3):
        put(m, EFFECT+0x40+4*i, read(m, src+0x14+4*i))
    for i, scale in enumerate((floating(read(m, RATE0)), floating(read(m, RATE1)), .25)):
        value = F(scale * floating(read(m, TIME)))
        put(m, EFFECT+0xB0+4*i, bits(F(floating(read(m, EFFECT+0xB0+4*i)) + value)))
    for i in range(3):
        calls.append((WRAP, (read(m, EFFECT+0xB0+4*i),)))
        service(m, c, len(calls))
        put(m, EFFECT+0xB0+4*i, returned(c, len(calls)))
    for i in range(3):
        calls.append((SINE, (read(m, EFFECT+0xB0+4*i),)))
        service(m, c, len(calls))
        sample = floating(returned(c, len(calls)))
        value = F(F(sample * (50. if i == 2 else 243.)) + (200. if i == 2 else 780.))
        if i == 2:
            assert 0 <= value <= 250
            m[EFFECT+0x2B] = int(value) & 255
        else:
            put(m, EFFECT+0x38+4*i, bits(value))
    return m, calls, 1

def cases():
    for seed in range(40):
        for hit in (False, True):
            for mutation in (0, 1, 2, 3):
                yield Case(seed, hit, mutation, phase=8*(seed & 1))
