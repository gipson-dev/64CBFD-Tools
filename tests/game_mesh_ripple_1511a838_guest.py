"""Exercise both retail mesh dispatch sites with deterministic allocation and transform helpers."""
import math
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, MESH, BASE, OUT = 0x1511a838,0x280000,0x100000,0x110000,0x120000
STATE = 0x140000
ALLOC,RANDOM,SINE,COSINE,MATRIX,XFORM,END = 0x10003c40,0x150ada20,0x15048a40,0x150489b0,0x1511490c,0x150a7960,0x1511a494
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
        u.mem_write(ENTRY-120,rom[0x147c70:0x147ce8])
        u.mem_write(0xa3180,rom[0x247c40:0x247c48])
        preset=rom[0x22d750+34*12:0x22d750+34*12+4]
        assert preset==word(ENTRY)
        u.mem_write(MESH+56,preset)
        for site in SITES:
            offset=site-0x15000000+0x2d4b0
            frag=rom[offset-8:offset+8]
            assert frag==struct.pack('>4I',0x8e190038,0x02002025,0x0320f809,0)
            u.mem_write(site-8,frag)
        for addr in (ALLOC,RANDOM,SINE,COSINE,MATRIX,XFORM,END):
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
        elif pc==RANDOM:
            arg=self.r.getrandbits(32)
            self.draws+=1
            u.reg_write(UC_MIPS_REG_V0,arg)
        elif pc in (SINE,COSINE):
            assert arg<256
            result=(math.sin if pc==SINE else math.cos)(arg*math.pi/128)
            u.reg_write(UC_MIPS_REG_F0,int.from_bytes(struct.pack('>f',result),'big'))
        elif pc==MATRIX:
            assert args[:2]==(STACK-72,MESH)
        elif pc==XFORM:
            assert arg==STACK-72
            ptr=struct.unpack('>III',u.mem_read(STACK-296+16,12))
            for dest,v in zip(ptr,args[1:]):
                assert STACK-296<=dest<=STACK-4
                u.mem_write(dest,word(v))
            arg=args,ptr
        else:
            assert args[:3]==(MESH,STATE+32,STATE+36)
            u.mem_write(STATE+32,word(123)+word(456))
        self.trace.append((pc,arg))

    def run(self,seed):
        u=self.u
        w=u.mem_write
        self.trace=[]
        self.r=r=random.Random(seed)
        self.draws=self.alloc=0
        site=SITES[seed%2]
        idx=seed//2%2
        count=seed//4%13
        fresh=seed//52%2==0
        self.sizes=[40,count]+[4*count]*3
        w(0xbe9c0,bytes([idx]))
        w(0xbe9e4,word(seed%5))
        w(MESH+22,struct.pack('>H',count))
        w(MESH+32,struct.pack('>III',OUT,OUT+256,BASE))
        w(MESH+60,word(((0,30,200)[seed%3]<<16)|9))
        w(MESH+115,bytes([0xf0|seed//104%4]))
        w(MESH+128,word(0 if fresh else STATE)+word(r.getrandbits(32)))
        w(STATE,bytes(1280))
        if not fresh:
            w(STATE,struct.pack('>4Ifff4B',*[STATE+i*256 for i in range(1,5)],
                12,(3,5,50,260)[seed%4],100,(0,126,128,254)[seed//3%4],7,seed%3!=0,0))
            w(STATE+256,r.randbytes(16))
            for i in range(12):
                for k in (2,3,4):
                    w(STATE+256*k+4*i,struct.pack('>f',r.random()))
        w(BASE,bytes(256))
        w(OUT,bytes([165])*512)
        for i in range(count):
            w(BASE+16*i,struct.pack('>hhh',i%3,1,5))
            if i%3==1:
                w(OUT+idx*256+16*i+6,b'\x40\x00')
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg,val in zip(saved,[MESH,*range(7)]):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(site-8,site+8,count=25000)
        assert u.reg_read(UC_MIPS_REG_PC)==site+8 and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg)for reg in saved]==[MESH,*range(7)]
        assert u.mem_read(OUT+(1-idx)*256,256)==bytes([165])*256
        assert self.draws==(2*count if fresh else 0)
        assert self.alloc==(5 if fresh else 0)
        return self.trace,u.mem_read(STATE,1280),u.mem_read(MESH,160),u.mem_read(BASE,256),u.mem_read(OUT,512)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x147ce8:0x1483e0]),Runner(rom,raw)
    for seed in range(1024):
        assert a.run(seed)==b.run(seed),seed
    # A stationary response pointer must diverge for nonuniform weights.
    assert raw[271*4:272*4] == word(0x26100004)
    stationary = Runner(rom, raw[:271*4] + word(0x26100000) + raw[272*4:])
    # Seed 61 visits two vertices with distinct response factors.
    baseline = Runner(rom, raw).run(61)[1]
    changed = stationary.run(61)[1]
    assert baseline[:516] == changed[:516] and baseline[520:] == changed[520:]
    assert baseline[516:520] != changed[516:520]
    print('Stationary response pointer changed only the second height in state')
    bad=raw.replace(word(0x24040028),word(0x24040027),1)
    assert bad!=raw
    try:
        Runner(rom,bad).run(0)
    except AssertionError:
        print('1024 paired runs passed and allocation mutation rejected')
    else:
        raise AssertionError('unexpected allocation size accepted')
