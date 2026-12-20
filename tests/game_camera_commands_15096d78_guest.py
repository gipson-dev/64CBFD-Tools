"""Compare the raw IDO camera command handler against retail using controlled helpers."""
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STOP, SP = 0x15096D78, 0x151FF000, 0x280000
CAM, POINT, PARAM, ACTOR = 0x200000, 0x204000, 0x205000, 0x206000
ARGC = {0x150969A0:1, 0x15096A68:1, 0x15123934:5, 0x151239CC:2,
        0x1512D560:3, 0x1512A390:1, 0x1512D748:3, 0x151254F4:2,
        0x15124770:2, 0x1512868C:1, 0x15084000:1}


def word(v):
    return struct.pack('>I', v & 0xffffffff)


class Runner:
    def __init__(self, rom, code):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        assert u.mem_read(0x884d4+8*4,4)==word(ENTRY)
        u.mem_write(ENTRY,code)
        for pc in ARGC:
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,data):
        args=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        args.append(int.from_bytes(u.mem_read(u.reg_read(UC_MIPS_REG_SP)+16,4),'big'))
        self.calls.append((pc,args[:ARGC[pc]]))
        u.reg_write(UC_MIPS_REG_V0,self.busy if pc==0x150969A0 else 0x7123)

    def run(self,cmd,view,n):
        u=self.u
        self.calls=[]
        self.busy=n&1
        u.mem_write(CAM,bytes(0x7000))
        u.mem_write(0xc0000,bytes(0x20000))
        u.mem_write(0x89520,word(9))
        u.mem_write(0x82fa0,word(1))
        u.mem_write(0xdbff0,word(CAM))
        u.mem_write(0xdc020,word(POINT))
        u.mem_write(0xd3840,word(n))
        u.mem_write(0xdc310+104*view,word(5 if n==6 else 0))
        u.mem_write(CAM+view*0x9a0+0x3d4,word(ACTOR))
        u.mem_write(ACTOR+0x120,bytes([n&1]))
        u.mem_write(POINT,bytes(range(96)))
        x=n%3 if cmd==12 else (0x10002 if n&1 else 0)
        u.mem_write(PARAM,struct.pack('>8i',0,0,x,-45,n%3,123,-98304,-8))
        for reg,val in [(UC_MIPS_REG_A0,view),(UC_MIPS_REG_A1,cmd),(UC_MIPS_REG_A2,PARAM),
                        (UC_MIPS_REG_SP,SP),(UC_MIPS_REG_RA,STOP)]:
            u.reg_write(reg,val & 0xffffffff)
        u.emu_start(ENTRY,STOP,count=1000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==SP
        return (u.reg_read(UC_MIPS_REG_V0),self.calls,u.mem_read(0x89520,4),
                u.mem_read(0xc0000,0x20000),u.mem_read(CAM,0x7000))


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    ref=Runner(rom,rom[0xc4228:0xc4a4c])
    raw=Path(sys.argv[1]).read_bytes()
    test=Runner(rom,raw)
    count=0
    seen=set()
    for cmd in range(-1,29):
        for view in range(3):
            for n in range(3,8):
                expected=ref.run(cmd,view,n)
                assert expected==test.run(cmd,view,n),(cmd,view,n)
                seen.update(pc for pc,args in expected[1])
                count+=1
    assert seen==set(ARGC)
    mutant=Runner(rom,raw[:22*4]+word(0x24020001)+raw[23*4:])
    assert mutant.run(2,2,3)!=ref.run(2,2,3)
    print(count,'camera command cases passed, invalid-view mutation rejected')
