"""Compare the unpatched IDO ribbon with the retail slot under deterministic helper calls."""
from pathlib import Path
import struct, math, random, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STOP, STACK = 0x151B5328, 0x151FFFF0, 0x280000
OWNER, OUT, VIEW = 0x100000, 0x110000, 0x120000
RES = (0x130000, 0x131000)
CALLS = (0x15143134, 0x15142B7C, 0x15142E24, 0x15142C10, 0x15142CF0,
         0x1513F4E4, 0x15142FBC, 0x15143E64, 0x15047D60)
def word(x):
    return struct.pack(">I", x & 0xffffffff)
def bits(x):
    return int.from_bytes(struct.pack(">f", x), "big")

class Runner:
    def __init__(self, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        for addr in CALLS:
            u.mem_write(addr, word(0x03e00008) + word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=addr, end=addr)

    def call(self, u, pc, size, data):
        read = u.reg_read
        args = [read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp = read(UC_MIPS_REG_SP)
        if pc == CALLS[0]:
            idx = len(self.trace)
            self.trace.append((pc, *args[:3]))
            u.mem_write(args[1], struct.pack(">fff", *self.points[idx]))
        elif pc == CALLS[-2]:
            xyz = struct.unpack(">fff", u.mem_read(args[0], 12))
            self.trace.append((pc, xyz))
            u.reg_write(UC_MIPS_REG_F0, bits(math.sqrt(sum(x*x for x in xyz))))
        elif pc == CALLS[-1]:
            angle = read(UC_MIPS_REG_F12) & 0xffffffff
            self.trace.append((pc, angle))
            u.reg_write(UC_MIPS_REG_F0, bits(math.sin(struct.unpack(">f", word(angle))[0])))
        else:
            count = (0, 3, 11, 6, 8, 3, 4)[CALLS.index(pc)]
            args += list(struct.unpack(">7I", u.mem_read(sp+16, 28)))
            self.trace.append((pc, *args[:count]))
            u.reg_write(UC_MIPS_REG_V0, args[0]+8)
        for i in range(10):
            u.reg_write(UC_MIPS_REG_T0+i if i<8 else UC_MIPS_REG_T8+i-8, 0xa0a0+i)
        for i in range(2,20,2):
            u.reg_write(UC_MIPS_REG_F0+i, bits(7+i))

    def run(self, seed):
        u = self.u
        r = random.Random(seed)
        mode, bank, view = seed%16, (seed//16)%2, (seed//32)%4
        self.trace = []
        self.points = [(0.,0.,0.),(float((0,1,250,251,100)[mode%5]),0.,0.)]
        if mode>=10:
            self.points = [tuple(r.uniform(-300,300) for _ in range(3)) for _ in range(2)]
        w = u.mem_write
        w(OWNER, b'\xa5'*0x600)
        w(OUT, b'\x55'*0x200)
        w(STACK-400, b'\xcd'*440)
        w(0xdbff0, word(VIEW))
        w(VIEW+view*0x9a0+760, struct.pack(">fff", 10., 0. if mode==9 else 25., 0.))
        w(0xbe9c0, bytes([bank]))
        w(0xaa41c, struct.pack(">ffff", .1, math.pi/10, 198.4, .1))
        w(0xd2c9c, word(0x100))
        w(0xa4af0, word(16)+word(32))
        for i, ptr in enumerate(RES):
            w(0x8fb80+i*4, bytes([i+2]))
            w(OWNER+1448+8*i, word(ptr)+bytes([23-i]))
            w(ptr, word(int(mode!=i)))
            w(ptr+59, bytes([23-i+int(mode==2+i)]))
            w(ptr+468, word(0 if mode==4+i else ptr+0x400))
        w(OWNER+1464, struct.pack(">fffff",18.,1.,250.,.004,.7))
        for i,val in enumerate((OUT, OWNER, view|0x12340000,0)):
            u.reg_write(UC_MIPS_REG_A0+i,val)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.reg_write(UC_MIPS_REG_RA, STOP)
        u.emu_start(ENTRY, STOP, count=6000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert len(self.trace)==(0 if mode<6 else 29)
        assert u.reg_read(UC_MIPS_REG_V0)==OUT+(0 if mode<6 else 288)
        assert (u.mem_read(OWNER+14,2)==b'\xff\xff')==(mode<4)
        return self.trace, u.mem_read(OWNER,0x600), u.mem_read(OUT,0x200)

def compare(retail, raw):
    a, b = Runner(retail), Runner(raw)
    for i in range(1024):
        assert a.run(i) == b.run(i), i
    # A different texture coordinate must be observable.
    bad = raw.replace(word(0x241407c0), word(0x241407c1))
    assert bad != raw and Runner(bad).run(6) != a.run(6)

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    rom = (root/'conker/conker.us.bin').read_bytes()
    assert rom[0x22f134:0x22f138] == word(ENTRY)
    compare(rom[0x1e27d8:0x1e2f4c], Path(sys.argv[1]).read_bytes())
    print('1024 paired ribbon cases and texture mutation passed')
