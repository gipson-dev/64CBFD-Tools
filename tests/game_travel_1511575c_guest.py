"""Exercise both retail travel dispatch sites and compare sound arguments and packed state."""
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, RECORD = 0x1511575c,0x280000,0x100000
STOP, ONESHOT, START = 0x100111c8,0x10010f88,0x10010e78
SITES = (0x15113ee8,0x15113fc0)


def word(n):
    return struct.pack(">I",n)


class Runner:
    def __init__(self,rom,code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_map(0x10010000,0x2000)
        u.mem_write(ENTRY,code)
        u.mem_write(0xa2f98,rom[0x247a58:0x247a60])
        preset=rom[0x22d750+29*12:0x22d750+29*12+4]
        assert preset==word(ENTRY)
        u.mem_write(RECORD+56,preset)
        for site in SITES:
            offset=site-0x15000000+0x2d4b0
            frag=rom[offset-8:offset+8]
            assert frag==struct.pack('>4I',0x8e190038,0x02002025,0x0320f809,0)
            u.mem_write(site-8,frag)
        for addr in (STOP,ONESHOT,START):
            u.mem_write(addr,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)

    def call(self,u,pc,size,data):
        args=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp=u.reg_read(UC_MIPS_REG_SP)
        if pc==STOP:
            assert args[0]==self.handle and self.handle
            args=args[:1]
        else:
            args.extend(struct.unpack(">7I",u.mem_read(sp+16,28)))
            if pc==ONESHOT:
                args=args[:10]
                assert args[:5]==[131,20480,0,0,0]
            else:
                assert args[:6]==[0,self.sound,32767,0,0,0]
            assert args[-5:]==[*(v&0xffffffff for v in self.xyz),200,1000]
        self.trace.append((pc,args))
        u.reg_write(UC_MIPS_REG_V0,self.result)
        for i in range(8):
            u.reg_write(UC_MIPS_REG_T0+i,0xabab0000+i)

    def run(self,seed):
        u=self.u
        w=u.mem_write
        self.trace=[]
        r=random.Random(seed)
        site=SITES[seed%2]
        origin=tuple(r.randint(-32768,32767) for _ in range(3))
        self.xyz=origin if seed%4<2 else tuple(r.randint(-32768,32767) for _ in range(3))
        hold=(0,0,1,100,-100,-1,127,-128)[seed//4%8]
        progress=(0,1,127,254,255)[seed//32%5]
        duration=(1,2,3,10,127,255)[seed//160%6]
        self.handle=r.choice([0,0,0x1234,0xffff])
        self.sound=r.choice([0,123,65535])
        self.result=r.choice([0,0x7654])
        w(RECORD+16,struct.pack(">hhh",*self.xyz))
        w(RECORD+60,bytes([r.randrange(256),duration,r.randrange(256),r.randrange(256)]))
        w(RECORD+79,bytes([r.randrange(256)]))
        w(RECORD+90,b'\xa5'*6)
        w(RECORD+124,struct.pack('>hhBbhHH',*origin[:2],progress,hold,origin[2],self.handle,self.sound))
        if seed%17==0:
            w(RECORD+124,word(0))
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg,val in zip(saved,[RECORD,*range(7)]):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(site-8,site+8,count=8000)
        assert u.reg_read(UC_MIPS_REG_PC)==site+8 and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg)for reg in saved]==[RECORD,*range(7)]
        return self.trace,u.mem_read(RECORD,160)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x142c0c:0x1432bc]),Runner(rom,raw)
    seen=set()
    for seed in range(1920):
        reference=a.run(seed)
        assert reference==b.run(seed),seed
        seen.update(pc for pc,args in reference[0])
    assert seen=={START,STOP,ONESHOT}
    # A negative Y offset exposes excess precision at the outward endpoint.
    for runner in (a,b):
        u=runner.u
        u.mem_write(RECORD+16,struct.pack('>hhh',20,1000,-30))
        u.mem_write(RECORD+60,word(0xfc010308))
        u.mem_write(RECORD+79,bytes([4]))
        u.mem_write(RECORD+124,bytes(12))
        u.emu_start(SITES[0]-8,SITES[0]+8,count=8000)
        assert u.reg_read(UC_MIPS_REG_PC)==SITES[0]+8
        assert struct.unpack('>hhh',u.mem_read(RECORD+16,6))==(532,744,162)
    bad=raw.replace(word(0x240d0064),word(0x240d0063))
    mutant=Runner(rom,bad)
    assert bad!=raw and any(a.run(i)!=mutant.run(i) for i in range(32))
    print('1920 paired travel cases and hold mutation passed')
