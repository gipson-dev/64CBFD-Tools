"""Compare the retail quad update callback with unguarded IDO in big-endian MIPS."""
from pathlib import Path
import struct
import sys
from itertools import product

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STOP = 0x1510DA84, 0x151FF000
SP, RECORD, OWNER = 0x280000, 0x100000, 0x110000
QUERY, FALLBACK, SLOPE = 0x150A3FC4, 0x1510E7A4, 0x1510E388


def word(x):
    return struct.pack('>I', x)


def fl(x):
    return struct.pack('>f', x)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(0x786f0, rom[0x21d1b0:0x248180])
        u.mem_write(0x150489b0, rom[0x75e60:0x76060])
        for pc in (QUERY, FALLBACK, SLOPE):
            u.mem_write(pc, word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=pc, end=pc)

    def call(self, u, pc, size, _):
        r = u.reg_read
        a,b,c,d = [r(i) for i in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3)]
        sp = r(UC_MIPS_REG_SP)
        assert sp == SP-224
        self.trace.append(pc)
        if pc == QUERY:
            assert c == 0 and d == OWNER+0x128
            assert (word(r(UC_MIPS_REG_F12)),word(r(UC_MIPS_REG_F14))) == (fl(-31),fl(43))
            g, = struct.unpack('>I',u.mem_read(sp+16,4))
            u.mem_write(g,fl(5))
            u.reg_write(UC_MIPS_REG_V0,self.hit)
        elif pc == FALLBACK:
            assert (a,b,d) == (0,OWNER+0x128,0)
            assert u.mem_read(sp+16,40) == struct.pack('>IIffffIIff',0,0,-31,self.y,43,self.y,256,0,-10000,self.y)
            u.mem_write(c,fl(5))
        else:
            assert (a,b) == ((0,OWNER+0x128) if self.kind else (0x120000,OWNER+0x18c))
            u.mem_write(c,fl(self.slope))
            u.mem_write(d,fl(-0.75))
            u.reg_write(UC_MIPS_REG_V0,int(self.slope != -9))

    def run(self, kind, bank, y, yaw, slope, variant, hit):
        self.kind, self.hit, self.y, self.slope, self.trace = kind, hit, y, slope, []
        u = self.u
        w = u.mem_write
        w(RECORD,b'Z'*0x130)
        w(RECORD+0x110,word(OWNER))
        w(RECORD+0x120,bytes([kind,0,249,1,variant]))
        w(OWNER,bytes(0x200))
        w(0xbe9c0,bytes([bank]))
        w(0xbe9e4,word(2))
        if kind:
            w(OWNER+0x10,struct.pack('>hhh',-31,y,43))
            w(OWNER+0x94,word(OWNER))
            w(OWNER+0x71,b'\xff')
            w(OWNER+0x6e,bytes([yaw==1]))
            w(OWNER+0x2c,fl(2))
            w(OWNER+0x4d,bytes([25]))
        else:
            w(OWNER+4,bytes([0x25 if yaw==1 else 0]))
            w(OWNER+0x14,struct.pack('>fff',-31,y,43))
            w(OWNER+0x180,fl(5))
            w(OWNER+0x188,word(0x120000))
            w(OWNER+0x14c,fl(2 if hit else 0))
            w(OWNER+0x160,struct.pack('>H',100))
            w(OWNER+0x7a,bytes([yaw]))
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.reg_write(UC_MIPS_REG_A0,RECORD)
        u.reg_write(UC_MIPS_REG_RA,STOP)
        u.reg_write(UC_MIPS_REG_S0,1234)
        u.emu_start(ENTRY,STOP,count=2000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==SP
        assert u.reg_read(UC_MIPS_REG_S0)==1234
        rec = u.mem_read(RECORD,0x130)
        skip = kind and yaw==1
        valid = not skip and (y>=5 or yaw==1)
        expected = ([QUERY]+([] if hit else [FALLBACK]) if kind and not skip else [])
        assert self.trace == expected + ([SLOPE] if valid else [])
        assert rec[0x123] == int(valid and slope!=-9)
        other = 0x90+64*(1-bank)
        assert rec[other:other+64] == b'Z'*64
        if not skip:
            assert rec[0x114:0x120] == struct.pack('>fff',-31,43,5)
        if rec[0x123]:
            off = 0x90+64*bank
            points = [struct.unpack_from('>hhh',rec,off+16*i) for i in range(4)]
            for i in (0,1):
                assert points[i] == tuple(-v for v in points[i+2])
            if variant:
                assert rec[0x122]==255
        return rec


if __name__ == '__main__':
    rom = (Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    assert rom[0x230ea4:0x230ea8] == word(ENTRY) and rom[0x230eac:0x230eb0] == word(0x1510E120)
    retail = Runner(rom,rom[0x13af34:0x13b5d0])
    raw = Runner(rom,Path(sys.argv[1]).read_bytes())
    cases = product(range(2),range(2),(-10,5,126,930),(0,1,32,224),(-9,0,0.5,130),range(2),range(2))
    for n,case in enumerate(cases,1):
        assert retail.run(*case)==raw.run(*case),case
    mutated = bytearray(Path(sys.argv[1]).read_bytes())
    mutated[20:24] = word(0)  # Remove the initial visibility clear.
    broken = Runner(rom,bytes(mutated))
    try:
        broken.run(1,0,5,1,0,0,0)
    except AssertionError:
        pass
    else:
        raise AssertionError('missing visibility clear went undetected')
    print(n,'retail and raw ground quad cases passed')
