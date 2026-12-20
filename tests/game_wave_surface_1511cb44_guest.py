"""Exercise both retail mesh dispatch sites with deterministic allocation and texture helpers."""
import math
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, MESH, BASE, OUT = 0x1511cb44,0x280000,0x100000,0x110000,0x120000
STATE = 0x140000
ALLOC,COSINE,CREATE,ROTATE = 0x10003c40,0x150489b0,0x15195fb0,0x15094ab8
SITES = (0x15113ee8,0x15113fc0)


def word(n):
    return struct.pack(">I",n)


class Runner:
    def __init__(self,rom,code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(ENTRY,code)
        u.mem_map(0x10003000,0x1000)
        u.mem_write(ENTRY-24,rom[0x149fdc:0x149ff4])
        u.mem_write(0xa31f4,rom[0x247cb4:0x247cc8])
        preset=rom[0x22d750+19*12:0x22d750+19*12+4]
        assert preset==word(ENTRY)
        u.mem_write(MESH+56,preset)
        for site in SITES:
            offset=site-0x15000000+0x2d4b0
            frag=rom[offset-8:offset+8]
            assert frag==struct.pack('>4I',0x8e190038,0x02002025,0x0320f809,0)
            u.mem_write(site-8,frag)
        for addr in (ALLOC,COSINE,CREATE,ROTATE):
            u.mem_write(addr,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)


    def call(self,u,pc,size,data):
        args=tuple(u.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
        arg=args[0]
        if pc==ALLOC:
            assert args==(self.sizes[self.alloc],1,0,0)
            u.reg_write(UC_MIPS_REG_V0,STATE+self.alloc*256)
            self.alloc+=1
            arg=args
        elif pc==COSINE:
            assert arg<256
            value=math.cos(arg*math.pi/128)
            u.reg_write(UC_MIPS_REG_F0,int.from_bytes(struct.pack('>f',value),'big'))
        elif pc==CREATE:
            assert args==(MESH,1234,0,0)
            assert u.mem_read(STACK-168+16,12)==word(0)*2+word(8)
            u.reg_write(UC_MIPS_REG_V0,0x123456)
            arg=args
        else:
            assert args[:3]==(self.dst,STATE+512,self.count)
            assert u.mem_read(STACK-168+16,8)==word(32)*2
            arg=args
        self.trace.append((pc,arg))

    def run(self,seed):
        u=self.u
        w=u.mem_write
        self.trace=[]
        self.alloc=0
        r=random.Random(seed)
        site=SITES[seed%2]
        idx=seed//2%2
        self.dst=OUT+256*idx
        self.count=count=seed//4%13
        fresh=seed//52%2==0
        category,variant=((4,241),(4,242),(4,7),(19,254),(19,1),(3,254))[seed//104%6]
        supported=category in (4,19)
        rotate=category==19 and variant==254
        pulse=category==4 and variant!=242
        self.sizes=[28,count]+([4*count] if rotate else [])
        w(0x902d8,word(1234))
        w(0xbe9f0,word(category))
        w(0xbe9c0,bytes([idx]))
        w(0xbe9e4,word(seed%5))
        w(MESH+16,struct.pack('>hhhH',1,20,3,count))
        w(MESH+32,struct.pack('>III',OUT,OUT+256,BASE))
        w(MESH+114,bytes([variant]))
        w(MESH+124,word(0 if fresh else STATE))
        w(MESH+138,bytes([77]))
        w(STATE,bytes(768))
        if not fresh:
            w(STATE,struct.pack('>IHHfI4BfI',STATE+256,r.randrange(65536),
                474 if category==4 else 601,100 if category==4 else 36,456,
                seed%256,0 if variant==241 else 128,pulse,109,
                (-1,0,258,359.875)[seed%4],STATE+512))
            w(STATE+256,r.randbytes(16))
            w(STATE+512,r.randbytes(48))
        w(BASE,r.randbytes(256))
        w(OUT,bytes([165])*512)
        for i in range(count):
            w(BASE+16*i,struct.pack('>hhh',i,1,(100,11996,11997,11998,21000,23000)[i%6]))
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg,val in zip(saved,[MESH,*range(7)]):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(site-8,site+8,count=25000)
        assert u.reg_read(UC_MIPS_REG_PC)==site+8 and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg)for reg in saved]==[MESH,*range(7)]
        assert u.mem_read(OUT+(1-idx)*256,256)==bytes([165])*256
        assert self.alloc==(len(self.sizes) if fresh and supported else 0)
        assert sum(pc==ROTATE for pc,_ in self.trace)==rotate
        assert sum(pc==CREATE for pc,_ in self.trace)==(category==19 and fresh)
        if not supported:
            assert not self.trace and u.mem_read(OUT,512)==bytes([165])*512
        return self.trace,u.mem_read(STATE,768),u.mem_read(MESH,160),u.mem_read(BASE,256),u.mem_read(OUT,512)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x149ff4:0x14a844]),Runner(rom,raw)
    for seed in range(1248):
        assert a.run(seed)==b.run(seed),seed
    bad=raw.replace(word(0x2404001c),word(0x2404001b),1)
    assert bad!=raw
    try:
        Runner(rom,bad).run(0)
    except AssertionError:
        print('1248 paired runs passed and allocation mutation rejected')
    else:
        raise AssertionError('unexpected allocation size accepted')
