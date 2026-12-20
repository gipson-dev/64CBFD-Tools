"""Compare the unguarded profile builder with retail, including untouched packet bytes."""
from pathlib import Path
import struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, WRAPPER, STOP = 0x150DBD70, 0x150DDF88, 0x151FFFF0
LOOKUP, ALLOC, COPY = 0x15083E90, 0x15147A80, 0x10022EC0
STACK, OWNER, RESOURCE, ACTOR, PAYLOAD = 0x280000, 0x100000, 0x110000, 0x120000, 0x130000


def word(x):
    return struct.pack(">I", x)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_map(0x10022000, 0x1000)
        u.mem_write(ENTRY, code)
        u.mem_write(WRAPPER, rom[0x10b438:0x10b45c])
        u.mem_write(0xa0c40, rom[0x245700:0x2457b0])
        for addr in (LOOKUP, ALLOC, COPY):
            u.mem_write(addr, word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=addr, end=addr)

    def call(self, u, pc, size, data):
        args = [u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp = u.reg_read(UC_MIPS_REG_SP)
        if pc == LOOKUP:
            assert args[0] == 6
            self.trace.append((pc, 6))
            result = RESOURCE if self.mode else 0
        elif pc == ALLOC:
            args.extend(struct.unpack(">7I", u.mem_read(sp+16, 28)))
            assert args == [sp+356,288,24,4,4,4,0,0,0,255,1]
            self.trace.append((pc, bytes(u.mem_read(args[0],28))))
            result = 0 if self.fail else ACTOR
        else:
            assert args[:3] == [PAYLOAD, sp+72, 284]
            block = bytes(u.mem_read(args[1], 284))
            self.trace.append((pc, block))
            u.mem_write(PAYLOAD, block)
            result = PAYLOAD
        u.reg_write(UC_MIPS_REG_V0, result)
        for reg in [UC_MIPS_REG_V1, UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3]:
            u.reg_write(reg, 0xdead)
        for i in range(0,20,2):
            u.reg_write(UC_MIPS_REG_F0+i, 0x40a00000)

    def run(self, selector, mode, fail, wrapper):
        self.mode, self.fail, self.trace = mode, fail, []
        u = self.u
        u.mem_write(STACK-512, bytes((i+selector+mode)&255 for i in range(544)))
        u.mem_write(ACTOR+152, word(PAYLOAD))
        u.mem_write(PAYLOAD, b'\xa5'*288)
        u.mem_write(OWNER+40, bytes([selector]))
        u.mem_write(RESOURCE+132, struct.pack(">H", 6 if mode==1 else 7))
        u.reg_write(UC_MIPS_REG_A0, OWNER if wrapper else 0xabcd0000|selector)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.reg_write(UC_MIPS_REG_RA, STOP)
        u.emu_start(WRAPPER if wrapper else ENTRY, STOP, count=1000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
        needs = 1 <= selector <= 4
        alloc = selector<6 and (not needs or mode!=0)
        success = alloc and not fail
        assert [c[0] for c in self.trace]==[LOOKUP]*needs+[ALLOC]*alloc+[COPY]*success
        assert u.reg_read(UC_MIPS_REG_V0)==(ACTOR if success else 0)
        return self.trace, bytes(u.mem_read(PAYLOAD,288))


def compare(rom, raw):
    a,b = Runner(rom,rom[0x109220:0x109a08]), Runner(rom,raw)
    for selector in range(256):
        for mode in range(3):
            for fail in (False,True):
                for wrapper in (False,True):
                    args = selector,mode,fail,wrapper
                    assert a.run(*args)==b.run(*args), args
    bad = raw.replace(word(0x24050000+288),word(0x24050000+287))
    assert bad!=raw
    try:
        Runner(rom,bad).run(0,1,False,True)
    except AssertionError:
        return
    raise AssertionError("allocation-size mutation escaped")


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    compare((root/'conker/conker.us.bin').read_bytes(), Path(sys.argv[1]).read_bytes())
    print('3072 paired effect cases and allocation mutation passed')
