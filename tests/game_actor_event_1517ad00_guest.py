"""Compare the retail morph call and raw IDO under controlled cache outcomes."""
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, CALL, SP = 0x1517ad00, 0x1502bec8, 0x280000
STATE, VERTICES, OFFSETS, TABLE = 0x200000,0x201000,0x204000,0x205000
MODEL, ALLOC, CLEAR, FREE, LOAD, WRITE = 0x150849a0,0x10003c40,0x100226f0,0x10004074,0x1502b5c8,0x10023d20


def word(x):
    return struct.pack('>I',x)


class Runner:
    def __init__(self,rom,code):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x10000000,0x30000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        u.mem_write(ENTRY,code)
        u.mem_write(CALL-4,rom[0x59374:0x59380])
        assert u.mem_read(CALL,4)==word(0xc000000|((ENTRY>>2)&0x3ffffff))
        for pc in (MODEL,ALLOC,CLEAR,FREE,LOAD,WRITE):
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,data):
        a,b,c,d=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        value=0
        if pc==MODEL:
            value=self.model
            args=(a,)
        elif pc==ALLOC:
            self.allocations+=1
            args=(a,b,c,d)
            if self.fail!=self.allocations:
                value=TABLE+(self.allocations-1)*256
        elif pc==CLEAR:
            args=(a,b)
            u.mem_write(a,bytes(b))
        elif pc==LOAD:
            row,key=struct.unpack('>2I',u.mem_read(u.reg_read(UC_MIPS_REG_SP)+16,8))
            args=(b,c,d,row,key)
            assert SP-152+64<=a<SP
            u.mem_write(a,word(6*337))
            self.loads+=1
            if self.fail!=10+self.loads:
                value=0x210000+key*4096
        elif pc==WRITE:
            args=(a,b)
        else:
            args=(a,)
        self.calls.append((pc,args,value))
        u.reg_write(UC_MIPS_REG_V0,value)

    def run(self,model,case,delay,fail):
        u=self.u
        self.model=model
        self.fail=fail
        self.calls=[]
        self.allocations=self.loads=0
        actor=0xcc2d0+0x32c
        u.mem_write(actor,bytes(0x32c))
        u.mem_write(actor+4,bytes([model]))
        u.mem_write(actor+0x134,bytes([1,delay]))
        u.mem_write(actor+0x1c8,bytes([int(case in ('alt','no-buffer','no-model'))]))
        u.mem_write(actor+0x260,word(STATE))
        if case not in ('no-buffer','absent'):
            u.mem_write(actor+0x290,word(VERTICES))
        u.mem_write(0xbe9c0,b'\x01')
        u.mem_write(0xbe9e4,word(2))
        u.mem_write(0xbeac0,bytes([case=='paused']))
        u.mem_write(0xd19a0+model*4,word(int(case!='no-model')))
        u.mem_write(0xc4310+model*2,struct.pack('>H',0 if case=='empty' else 3))
        u.mem_write(0xc4020+model*4,word(OFFSETS))
        u.mem_write(OFFSETS,struct.pack('>3I',0,337,362))
        u.mem_write(0xdd460,bytes(8))
        u.mem_write(TABLE,bytes(1024))
        u.mem_write(VERTICES,b'\xab'*6400)
        u.mem_write(0x210000,struct.pack('>3h',-17,22,-120)*337)
        u.mem_write(0x211000,struct.pack('>3h',4,-31,106)*337)
        if case=='cached':
            u.mem_write(0xdd460+4*(model==58),word(TABLE))
            for row in range(3):
                entry=TABLE+(row+1)*256
                u.mem_write(TABLE+4*row,word(entry))
                u.mem_write(entry,word(0x210000)+word(0)+word(0x211000)+word(0))
        u.mem_write(STATE,struct.pack('>ff4B',0.5,0.25,0,255 if case=='first' else
                    int(case in ('done','active','paused','no-model')),0 if case=='done' else 3,0))
        u.reg_write(UC_MIPS_REG_A2,1)
        u.reg_write(UC_MIPS_REG_S0,0x80000000+actor)
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.emu_start(CALL-4,CALL+8,count=40000)
        assert u.reg_read(UC_MIPS_REG_PC)==CALL+8 and u.reg_read(UC_MIPS_REG_SP)==SP
        return (u.reg_read(UC_MIPS_REG_V0),self.calls,u.mem_read(STATE,12),
                u.mem_read(TABLE,1024),u.mem_read(VERTICES,6400),u.mem_read(0xdd460,8))


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    ref=Runner(rom,rom[0x1a81b0:0x1a89b0])
    raw=Path(sys.argv[1]).read_bytes()
    test=Runner(rom,raw)
    count=0
    seen=set()
    for model in (0,58,3):
        for case in ('new','first','active','done','paused','empty','absent','no-model','alt','no-buffer','cached'):
            for delay in (0,1,5,255):
                for fail in ([0,1,2,3,4,11,12,13,14,15,16] if case=='new' else [0]):
                    args=(model,case,delay,fail)
                    expected=ref.run(*args)
                    assert expected==test.run(*args),args
                    seen.update(pc for pc,values,v in expected[1])
                    count+=1
    assert seen=={MODEL,ALLOC,CLEAR,FREE,LOAD,WRITE}
    mutant=Runner(rom,raw[:49*4]+word(0x24020000)+raw[50*4:])
    assert mutant.run(*args)!=ref.run(*args)
    print(count,'morph cases passed, invalid-model mutation rejected')
