"""Exercise both retail mesh dispatch sites with deterministic math and player helpers."""
import math
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, MESH, BASE, OUT = 0x15119938,0x280000,0x100000,0x110000,0x120000
PLAYER, STATUS = 0x140000,0x150000
INIT,RANDOM,SINE,COSINE,SINF,LOOKUP = 0x151196d4,0x151ef610,0x15048a40,0x150489b0,0x15047d60,0x1505efd0
SITES = (0x15113ee8,0x15113fc0)


def word(n):
    return struct.pack(">I",n)


class Runner:
    def __init__(self,rom,code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(ENTRY,code)
        u.mem_write(0xa3160,rom[0x247c20:0x247c30])
        preset=rom[0x22d750+82*12:0x22d750+82*12+4]
        assert preset==word(ENTRY)
        u.mem_write(MESH+56,preset)
        for site in SITES:
            offset=site-0x15000000+0x2d4b0
            frag=rom[offset-8:offset+8]
            assert frag==struct.pack('>4I',0x8e190038,0x02002025,0x0320f809,0)
            u.mem_write(site-8,frag)
        for addr in (INIT,RANDOM,SINE,COSINE,SINF,LOOKUP):
            u.mem_write(addr,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)

    def call(self,u,pc,size,data):
        arg=u.reg_read(UC_MIPS_REG_A0)
        if pc==INIT:
            assert arg==MESH
            u.mem_write(arg+132,word(1))
        elif pc==RANDOM:
            arg=self.r.randrange(32768)
            u.reg_write(UC_MIPS_REG_V0,arg)
        elif pc==LOOKUP:
            assert arg==0
            u.reg_write(UC_MIPS_REG_V0,self.player)
        else:
            if pc==SINF:
                arg=u.reg_read(UC_MIPS_REG_F12)&0xffffffff
                result=math.sin(struct.unpack('>f',word(arg))[0])
            else:
                assert arg<256
                result=(math.sin if pc==SINE else math.cos)(arg*math.pi/128)
            u.reg_write(UC_MIPS_REG_F0,int.from_bytes(struct.pack('>f',result),'big'))
        self.trace.append((pc,arg))

    def run(self,seed):
        u=self.u
        w=u.mem_write
        self.trace=[]
        self.r=r=random.Random(seed)
        site=SITES[seed%2]
        idx=seed//2%2
        state=(0,20,236,1023,1024,1025,1055,1056)[seed//4%8]
        count=seed//32%8
        self.player=PLAYER if seed%5 else 0
        w(PLAYER+20,struct.pack('>fff',10+(60 if seed%3 else 0),15,20))
        w(PLAYER+796,word(STATUS))
        w(STATUS+87,bytes([seed%2]))
        w(0xbe9c0,bytes([idx]))
        w(0xbe9a4,struct.pack('>f',(0,.5,1,1.5)[seed//256]))
        w(MESH+4,struct.pack('>f',r.uniform(-270,270)))
        w(MESH+16,struct.pack('>hhhH',10,15,20,count))
        w(MESH+32,struct.pack('>IIIfff',OUT,OUT+256,BASE,1.5,2,-1))
        w(MESH+124,struct.pack('>IfI',state,r.uniform(1,25),seed%2))
        w(BASE,r.randbytes(256))
        for i in range(count):
            flag=((i%4)<<8)|r.randrange(1,256) if i%5 else 0
            w(BASE+16*i,struct.pack('>hhhH',r.randint(-100,100),r.randint(-50,50),r.randint(-100,100),flag))
        w(OUT,bytes([165])*512)
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg,val in zip(saved,[MESH,*range(7)]):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(site-8,site+8,count=8000)
        assert u.reg_read(UC_MIPS_REG_PC)==site+8 and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg)for reg in saved]==[MESH,*range(7)]
        assert u.mem_read(OUT+(1-idx)*256,256)==bytes([165])*256
        return self.trace,u.mem_read(MESH,160),u.mem_read(BASE,256),u.mem_read(OUT,512)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x146de8:0x147470]),Runner(rom,raw)
    for seed in range(1024):
        assert a.run(seed)==b.run(seed),seed
    bad=raw.replace(word(0x240a00ec),word(0x240a00eb))
    assert bad!=raw and a.run(0)!=Runner(rom,bad).run(0)
    print('1024 paired runs and state-reset mutation passed')
