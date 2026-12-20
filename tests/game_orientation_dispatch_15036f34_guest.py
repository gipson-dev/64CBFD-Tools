"""Compare all actor IDs via the original orientation call and each build's own switch table."""
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, CALL, SP = 0x15036F34, 0x1503A808, 0x280000
QUERY, APPLY = 0x1503B708, 0x15038620
POINT, PHASE, PLAYER = 0xc3fe8, 0xc3ffa, 0xc3e78


def word(v):
    return struct.pack('>I', v)


class Runner:
    def __init__(self, rom, code, table):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        u.mem_write(ENTRY,code)
        u.mem_write(0x98364,table)
        u.mem_write(CALL,rom[0x67cb8:0x67cc0])
        assert u.mem_read(CALL,4)==word(0x0c000000 | ((ENTRY>>2)&0x3ffffff))
        for pc in (QUERY,APPLY):
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,_):
        sp=u.reg_read(UC_MIPS_REG_SP)
        assert sp==SP-160
        args=tuple(u.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
        if pc==QUERY:
            assert args[0]==0x800c3fe8
            extra=struct.unpack('>7I',u.mem_read(sp+16,28))
            assert extra[2]==sp+132
            assert u.mem_read(extra[2],4)==struct.pack('>f',1600000000)
            u.mem_write(POINT,struct.pack('>fff',11,200,-12))
            u.mem_write(extra[2],word(0))
            u.mem_write(PLAYER,bytes([(args[3]+1)%4]))
        else:
            assert args[2]==0x800c3fe8
            extra=struct.unpack('>9I',u.mem_read(sp+16,36))
            assert args[3]==u.mem_read(PLAYER,1)[0]
        self.trace.append((pc,args,extra,bytes(u.mem_read(POINT,12))))

    def run(self,kind,phase,subtype=0,gate=0):
        u=self.u
        self.trace=[]
        player=(kind+phase)%4
        actor=0xcc2d0+player*0x32c
        u.mem_write(PLAYER,bytes([player]))
        u.mem_write(PHASE,bytes([phase]))
        u.mem_write(POINT,struct.pack('>fff',1,2,3))
        u.mem_write(0xbe616,bytes([gate==1]))
        u.mem_write(actor+4,bytes([kind]))
        u.mem_write(actor+0x84,struct.pack('>H',subtype))
        u.mem_write(actor+0x2e8,word(gate==2))
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.reg_write(UC_MIPS_REG_S0,1000)
        u.reg_write(UC_MIPS_REG_S1,1001)
        u.emu_start(CALL,CALL+8,count=500)
        assert u.reg_read(UC_MIPS_REG_PC)==CALL+8 and u.reg_read(UC_MIPS_REG_SP)==SP
        assert u.reg_read(UC_MIPS_REG_S0)==1000 and u.reg_read(UC_MIPS_REG_S1)==1001
        new=u.mem_read(PHASE,1)[0]
        assert new==(phase+bool(self.trace))%256
        if self.trace:
            assert self.trace[-1][0]==APPLY and self.trace[-1][2][2]==phase
        return self.trace,new,bytes(u.mem_read(POINT,12))


if __name__ == '__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1])
    table=raw.with_suffix('.table').read_bytes()
    retail=Runner(rom,rom[0x643e4:0x64b48],rom[0x23ce24:0x23d0e8])
    candidate=Runner(rom,raw.read_bytes(),table)
    cases=[(kind,phase,sub,gate) for kind in range(256) for phase in (0,1,2,255)
           for sub in ((0,7,9,20) if kind==123 else (0,))
           for gate in (range(3) if kind==138 else (0,))]
    for case in cases:
        assert retail.run(*case)==candidate.run(*case),case
    # Replace type 5's table entry with the default path for type 6.
    broken=Runner(rom,raw.read_bytes(),table[4:8]+table[4:])
    assert broken.run(5,0)!=retail.run(5,0)
    print(len(cases),'paired orientation cases passed and incorrect switch target detected')
