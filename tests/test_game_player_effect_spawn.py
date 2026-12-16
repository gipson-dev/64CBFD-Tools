"""Verify the player sprite, original argument setup and particle factory."""

import math
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, public
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowBoundary, WindowCode


ENTRY, SIN, COS, RAND, CREATE = 0x15174690, 0x15047D60, 0x15047C00, 0x150ADA20, 0x15167D84


def f(x):
    return floating(bits(x))


ALLOC, COPY, OUT = 0x15167A68, 0x10023A10, 0x50000


class Scatter(FactoryOracle):
    def record_call(self, target):
        args = (
            (self.f[12],)
            if target in (SIN, COS)
            else tuple(self.arguments({CREATE: 6, ENTRY: 9, RAND: 0, ALLOC: 6, COPY: 3}[target]))
        )
        self.calls.append((target, args))
        if target == CREATE:
            self.request = bytes(self.memory[args[0] + i] for i in range(56))

    def hook(self, target):
        args = self.calls[-1][1]
        for i in (1, *range(2, 16), 24, 25):
            self.r[i] = 0xAC000000 + i
        self.f[:20] = [0xAD000000 + i for i in range(20)]
        if target in (SIN, COS):
            self.f[0] = bits((math.sin if target == SIN else math.cos)(floating(args[0])))
        elif target == RAND:
            self.r[2] = self.draws.pop(0) & 0xFFFFFFFF
        elif target == ALLOC:
            self.r[2] = self.allocation
        elif target == COPY:
            src, dst, count = args
            assert dst == OUT + 16 and count == 56
            for i in range(count):
                self.memory[dst + i] = self.memory[src + i]
        else:
            assert target == CREATE
            self.r[2] = 0


def check(rom, body, player, block, spread, limit, mode, window=None, allocation=None):
    phase, size, fade, vertical, owner = 300, 27, 0x12345678, -5, 17
    if window:
        site, start, phase = window
        size, fade, vertical, owner = 409, 4, 170, 0
    mem = {STACK + i: (i * 53 + 3) & 255 for i in range(-512, 256)}
    state = 0x800CC2D0 + 812 * player
    mem[state + 0xAD] = int(block == 1)
    put(mem, state + 0x118, bits(-10000.0 if block != 2 else -1.0))
    xyz = (54.5, -13.75, 32.5)
    yaw = player * 67.5
    for off, v in zip((0x14, 0x18, 0x1C, 0x40), (*xyz, yaw)):
        put(mem, state + off, bits(v))
    mem.update({0x800A7160 + i: rom[0x24BC20 + i] for i in range(8)})
    put(mem, 0x8008CA4C, 0x91ABCDEF)
    args = (
        player,
        spread & 0xFFFFFFFF,
        phase,
        limit,
        size,
        fade,
        vertical & 0xFFFFFFFF,
        mode,
        owner,
    )
    conn = {}

    def connect(addr, words):
        conn.update({addr + i * 4: w for i, w in enumerate(words)})

    if window:
        mem[0x800C3E78] = player
        put(mem, 0x800D1580, 0)
        connect(ENTRY, body)
        first = start
        initial = struct.unpack_from(
            f">{(site + 8 - start) // 4}I", rom, start - 0x15000000 + 0x2D4B0
        )
    else:
        first = ENTRY
        initial = body
        for i, a in enumerate(args[4:], 4):
            put(mem, STACK + i * 4, a)
    if allocation is not None:
        connect(CREATE, struct.unpack_from(">34I", rom, 0x195234))
        mem.update({OUT + i: 0x5A for i in range(-1, 81)})
    want = dict(mem)
    m = Scatter(
        initial, mem, entry=first, connected=conn, arguments=(0, 0, 0, 0) if window else args
    )
    m.allocation = allocation
    m.draws = ([-17, 23] if spread else []) + ([-21] if limit else [])
    calls = []
    if window:
        if site == 0x1505B758:
            m.r[2] = 7
            m.f[16] = bits(1.0)
        m.code = WindowCode(m.code, m)
        m.code.ends = (site + 8,)
        m.code[site + 8] = 0
        try:
            m.run()
        except WindowBoundary:
            pass
        else:
            raise AssertionError("No caller return")
        calls.append((ENTRY, args))
    else:
        m.run()
    assert m.r[29] == STACK
    if not block:
        a = f(yaw * floating(0x3C8EFA35))
        calls += [(SIN, (bits(a),)), (COS, (bits(a),))] + [(RAND, ())] * (
            2 * bool(spread) + bool(limit)
        )
        packet = STACK - 80
        calls.append((CREATE, (packet, 0, 0, 0xFFFFFFFF, mode, owner)))
        x, y, z = xyz
        x = f(x - f(10 * f(math.sin(a))))
        z = f(z - f(10 * f(math.cos(a))))
        if spread:
            x = f(x - (17 % abs(spread)))
            z = f(z + 23 % abs(spread))
        step = phase + (0xFFFFFFEB % limit if limit else 0)
        req = bytearray(want[packet + i] for i in range(56))
        struct.pack_into(
            ">III8h", req, 0, 0x91ABCDEF, step, fade, 0, 256, int(x), int(y + 5), int(z), 0, 0, 0
        )
        struct.pack_into(
            ">B5h6B", req, 31, 5, vertical, 0, size, size, 512, 0, 0, 255, 255, 255, 255
        )
        struct.pack_into(">h", req, 52, 0)
        assert req == m.request, (req.hex(), m.request.hex())
        if allocation is not None:
            calls.append((ALLOC, (5, owner, 80, 0, mode, 1)))
            if allocation:
                calls.append((COPY, (packet, OUT + 16, 56)))
                want.update({OUT + 16 + i: v for i, v in enumerate(req)})
                want[OUT + 72] = 255
        assert not m.draws
    assert m.calls == calls, (m.calls, calls)
    assert public(m.memory) == public(want)


# Each window ends after the delay slot. The quotient case starts after the zero divisor test.
WINDOWS = (
    (0x15054490, 0x1505445C, 20),
    (0x1505AFAC, 0x1505AF78, 31),
    (0x1505B758, 0x1505B6E4, 4096 // 7),
    (0x1506DB18, 0x1506DA9C, 24),
    (0x1506DE58, 0x1506DE18, 18),
)


class PlayerSpriteTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / "conker"
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.source = (root / "src/game/generated_1A1B40.c").read_text()
        cls.rom = rom = (root / "conker.us.bin").read_bytes()
        elf = (root / "build/conker.us.elf").read_bytes()
        for address, n in [
            (ENTRY, 784),
            (CREATE, 136),
            (0x8008C9DC, 4),
            (0x800A7160, 8),
            (0x8008CA4C, 4),
        ] + [(start, site + 8 - start) for site, start, _ in WINDOWS if site != 0x1505AFAC]:
            offset = (
                address - 0x15000000 + 0x2D4B0
                if address < 0x80000000
                else address - 0x80000000 + 0x1A4AC0
            )
            p = elf_slot_offset(elf, address, n)
            if elf[p : p + n] != rom[offset : offset + n]:
                raise AssertionError(hex(address))
        cls.body = struct.unpack_from(">164I", elf, elf_slot_offset(elf, ENTRY, 656))
        cls.fixture = cls.source.split("void func_15174920")[0] + DRIVER

    def test_direct(self):
        for player in [0, 1, 3]:
            for block in [0, 1, 2]:
                for spread in [0, 7, -6]:
                    for limit in [0, 13, 0x80000000]:
                        for mode in [0, 255]:
                            check(self.rom, self.body, player, block, spread, limit, mode)

    def test_call_windows(self):
        for window in WINDOWS:
            spread, limit = (10, 12) if window[0] == 0x1506DE58 else (0, 0)
            for i in [0, 1, 3]:
                for block in [0, 1, 2]:
                    for out in [0, OUT]:
                        check(self.rom, self.body, i, block, spread, limit, 255, window, out)

    def test_native(self):
        self.run_host(CASES)


DRIVER = r"""
struct127 D_800CC2D0[26];
u32 D_8008CA4C=0x12345678;
f32 D_800A7160=-10000.0f, D_800A7164=0.01745329252f;
static s32 err,trig,count,created,spread,limit,channel;
f32 sinf(f32 v){if(v!=0||trig++!=0)err=1;return 0;}
f32 cosf(f32 v){if(v!=0||trig++!=1)err=2;return 1;}
s32 func_150ADA20(void){
    if(trig!=2)err=3;
    count++;
    if(spread && count<=2)return count==1?-17:23;
    return -21;
}
u8 *func_15167D84(void *ptr,s32 a,s32 b,s8 c,u8 mode,s32 owner){
    PlayerEffect15174690 *p=ptr;
    if(created++||trig!=2||a||b||c!=-1||mode!=channel||owner!=17)err=4;
    if(p->texture!=D_8008CA4C||p->fadeRate!=0x12345678||p->phaseStep!=300+(s32)(limit?0xffffffebU%13:0))err=5;
    if(p->x!=54+(spread?-17%spread:0)||p->z!=22+(spread?23%spread:0)||p->y!=-8)err=6;
    if(p->speed!=256||p->velocityY!=-5||p->width!=27||p->height!=27||p->remaining!=512||p->callbackIndex!=5)err=7;
    if(p->phase||p->velocityX||p->velocityZ||p->zero1A||p->accelerationY||p->fadeStep||p->zero2B||p->flags)err=8;
    if(p->red!=255||p->green!=255||p->blue!=255||p->alpha!=255)err=9;
    return 0;
}
"""
CASES = r"""
int i,j,k,q;
struct127 *s;
if(sizeof(struct127)!=812||sizeof(PlayerEffect15174690)!=56)return 20;
for(i=0;i<3;i++)for(j=0;j<3;j++)for(k=0;k<3;k++)for(q=0;q<4;q++){
    err=trig=count=created=0;
    spread=k==0?0:k==1?7:-6;limit=(q&1)?13:0;channel=(q&2)?255:0;
    s=&D_800CC2D0[i];s->in_water=j==1;s->unk118=j==2?0:D_800A7160;
    s->x_position=54.5f;s->y_position=-13.75f;s->z_position=32.5f;s->unk40=0;
    func_15174690(i,spread,300,limit,27,0x12345678,-5,0x12340000|channel,17);
    if(err)return err;
    if(created!=(j==0)||trig!=created*2||count!=created*((spread?2:0)+!!limit))return 10;
}
"""
