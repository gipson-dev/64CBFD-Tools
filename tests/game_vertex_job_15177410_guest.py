"""Enter the vertex job initializer at each original JAL and exercise the retail math."""
from pathlib import Path
import random
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, ALLOC, LOOKUP = 0x15177410, 0x10003c40, 0x151149ac
CALLS = (0x1500edf8,0x15010458,0x150104d0,0x150107f4,0x15010868,0x150108fc)
SP, MODEL, VERTICES, PRIOR, HEAP = 0x280000,0x110000,0x120000,0x130000,0x140000


def word(x):
    return struct.pack('>I',x & 0xffffffff)


class Runner:
    def __init__(self,rom,body):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_map(0x10003000,0x1000)
        u.mem_map(0x10026000,0x1000)
        assert rom[0x26530:0x26538]==bytes.fromhex('03e0000846006004')
        u.mem_write(0x10026530,rom[0x26530:0x26538])
        u.mem_write(ENTRY,body)
        u.mem_write(0x15047c00,rom[0x750b0:0x76100])
        u.mem_write(0x786f0,rom[0x21d1b0:0x24bc94])
        for pc in CALLS:
            pos=pc-0x15000000+0x2d4b0
            jal,delay=struct.unpack_from('>II',rom,pos)
            assert jal==0x0d45dd04 and delay>>21==0x73d
            assert delay&65535 in (20,28)
            # Load the FP input consumed by the caller's stack store in the delay slot.
            u.mem_write(pc-4,word(delay-0x20000000)+rom[pos:pos+8])
        for pc in (ALLOC,LOOKUP):
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,data):
        a,b,c,d=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        if pc==ALLOC:
            assert (b,c,d)==(1,0,0)
            dest=HEAP+len(self.sizes)*256
            self.sizes.append(a)
            u.reg_write(UC_MIPS_REG_V0,0 if self.fail else dest)
        else:
            assert a==self.model_id
            assert u.mem_read(0xdd418,1)==bytes([self.prior+1])
            assert u.mem_read(0xdd410+4*self.prior,4)==word(HEAP)
            self.lookups+=1
            u.reg_write(UC_MIPS_REG_V0,MODEL)

    def run(self,seed):
        r=random.Random(seed)
        u=self.u
        w=u.mem_write
        self.sizes=[]
        self.lookups=0
        pc=CALLS[seed%6]
        flags=(seed//6)%32
        case=seed//192
        self.prior=case%3!=0
        self.fail=case==6
        self.model_id=r.randrange(256)
        count=(0,1,2,9,16,13,5,7)[case]
        origin=[r.randrange(-1000,1000) for _ in range(3)]
        w(HEAP,b'\xa5'*1024)
        w(0xdd410,word(PRIOR if self.prior else 0)+word(0)+bytes([self.prior]))
        w(PRIOR,bytes([self.model_id ^ (case%3==2)]))
        w(MODEL+16,struct.pack('>hhhH',*origin,count))
        w(MODEL+40,word(VERTICES))
        coords=[r.randrange(-2000,2000) for _ in range(3)]
        for i in range(count):
            xyz=[c-o for c,o in zip(coords,origin)] if not i else [r.randrange(-8000,8000) for _ in range(3)]
            w(VERTICES+i*16,struct.pack('>hhh',*xyz))
        for i,v in enumerate([flags,self.model_id,*coords[:2]]):
            u.reg_write(UC_MIPS_REG_A0+i,v&0xffffffff)
        radius=(0,1,600,15000,32768,65535,50,0)[case]
        w(SP-160,bytes(224))
        w(SP+16,struct.pack('>ififii6I',coords[2],r.choice((0,45,90,270)),radius,
                            r.choice((0,7.5,80)),-106,-15,1,2,3,245,246,247))
        u.reg_write(UC_MIPS_REG_SP,SP)
        for i in range(4):
            u.reg_write(UC_MIPS_REG_S0+i,0xa000+i)
        u.emu_start(pc-4,pc+8,count=100000)
        assert u.reg_read(UC_MIPS_REG_PC)==pc+8 and u.reg_read(UC_MIPS_REG_SP)==SP
        assert all(u.reg_read(UC_MIPS_REG_S0+i)==0xa000+i for i in range(4))
        expected=[44]
        if not self.fail:
            expected.append(count)
            if flags&3==2:
                expected.append(count)
            if flags&4:
                expected.append(count*4)
            assert u.mem_read(HEAP,3)==bytes([self.model_id,flags,case%3==1])
            assert u.mem_read(HEAP+12,2)==struct.pack('>H',radius)
            assert u.mem_read(HEAP+20,4)==bytes([0,0,150,241])
            if flags&3==1:
                assert u.mem_read(HEAP+24,6)==bytes([1,2,3,245,246,247])
        assert self.sizes==expected and self.lookups==int(not self.fail)
        return u.mem_read(HEAP,1024),u.mem_read(0xdd410,9),u.mem_read(VERTICES,256)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    retail=Runner(rom,rom[0x1a48c0:0x1a4f44])
    candidate=Runner(rom,raw)
    for seed in range(1536):
        assert retail.run(seed)==candidate.run(seed),seed
    bad=raw.replace(word(0x2404002c),word(0x24040028),1)
    assert bad!=raw
    try:
        Runner(rom,bad).run(0)
    except AssertionError:
        pass
    else:
        raise AssertionError('incorrect job size accepted')
    print('1536 paired vertex job cases passed, allocation size mutation detected')
