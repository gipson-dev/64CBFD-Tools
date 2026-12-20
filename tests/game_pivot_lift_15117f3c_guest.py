"""Exercise both retail pivot dispatch sites and compare unpatched IDO code with retail."""
import math
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, MESH = 0x15117f3c,0x280000,0x100000
PLAYERS, LINKS = 0xcc2d0,0x140000
TRANSFORM,START,SOUND = 0x15117da4,0x15060a30,0x15114d24
SITES = (0x15113ee8,0x15113fc0)


def word(n):
    return struct.pack(">I",n)


class Runner:
    def __init__(self,rom,code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(ENTRY,code)
        u.mem_write(0xa3000,rom[0x247ac0:0x247bf8])
        preset=rom[0x22d750+78*12:0x22d750+78*12+4]
        assert preset==word(ENTRY)
        u.mem_write(MESH+56,preset)
        for site in SITES:
            offset=site-0x15000000+0x2d4b0
            frag=rom[offset-8:offset+8]
            assert frag==struct.pack('>4I',0x8e190038,0x02002025,0x0320f809,0)
            u.mem_write(site-8,frag)
        for addr in (TRANSFORM,START,SOUND):
            u.mem_write(addr,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)


    def call(self,u,pc,size,data):
        args=tuple(u.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
        if pc==TRANSFORM:
            assert args[0]==MESH
            out,=struct.unpack('>I',u.mem_read(STACK-168+16,4))
            assert out==STACK-84
            angle,=struct.unpack('>f',u.mem_read(MESH,4))
            u.mem_write(out,struct.pack('>fff',angle,100.5,25.75))
            self.trace.append((pc,args,angle))
        elif pc==START:
            assert args[0]==363 and args[1] in (0x80000000+PLAYERS,0x80000000+PLAYERS+812)
            self.trace.append((pc,args[:2]))
        else:
            assert args[0]==MESH and args[1] in (1208,1210,20)
            assert args[2:]==(32000,1500)
            extra=struct.unpack('>II',u.mem_read(STACK-168+16,8))
            assert extra==(3500,4 if args[1]==20 else 0)
            self.trace.append((pc,args,extra))
            u.reg_write(UC_MIPS_REG_V0,1)

    def run(self,seed):
        u=self.u
        w=u.mem_write
        self.trace=[]
        r=random.Random(seed)
        site=SITES[seed%2]
        category=(1,41,11,23,40,53,47,60,65,64)[seed//2%10] if seed<3000 else (seed-3000)//2
        mode=r.randrange(4)
        flags=mode|r.choice([0,4,8,12])
        count=r.choice([0,1,2,2,2])
        w(0xbe9f0,word(category))
        w(0xbe9e4,word(r.choice([0,1,3,8,51])))
        w(0x8fd8c,bytes([count]))
        w(MESH,bytes(144))
        w(MESH+56,word(ENTRY))
        w(MESH,struct.pack('>f',r.choice([0,.01,5,32,50,90])))
        w(MESH+44,struct.pack('>fff',1.25,1,r.choice([.5,1,2])))
        w(MESH+79,b'\xff')
        w(MESH+115,bytes([flags]))
        w(MESH+116,struct.pack('>H',r.choice([0,0,1])))
        w(MESH+124,struct.pack('>Iff',r.choice([0,2,3,3,0x103,0x3203]),r.choice([0,.19,.24]),r.choice([0,2,29.99])))
        w(PLAYERS,bytes(1624))
        w(LINKS,bytes(512))
        for i in range(2):
            p=PLAYERS+812*i
            link=LINKS+256*i
            w(p+796,word(link))
            w(p+20,struct.pack('>fff',r.choice([0,20,300]),r.choice([40,50,61]),25))
            w(p+230,struct.pack('>h',50))
            w(link+107,bytes([r.choice([0,0,1,2,3,4])]))
            reject=r.choice([p+101,p+260,link+23,link+39,0,0,0,0,0])
            if reject:
                w(reject,b'\x01')
        before=u.mem_read(MESH,144)
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg,val in zip(saved,[MESH,*range(7)]):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(site-8,site+8,count=25000)
        assert u.reg_read(UC_MIPS_REG_PC)==site+8 and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg)for reg in saved]==[MESH,*range(7)]
        if category not in (1,41,11,23,40,53,47,60,65,64):
            assert not self.trace and before==u.mem_read(MESH,144)
        return self.trace,u.mem_read(MESH,144),u.mem_read(PLAYERS,1624),u.mem_read(LINKS,512)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x1453ec:0x145e1c]),Runner(rom,raw)
    seen=set()
    for seed in range(3134):
        result=a.run(seed)
        assert result==b.run(seed),seed
        seen.update(t[0] for t in result[0])
    assert seen=={TRANSFORM,START,SOUND}
    bad=raw.replace(word(0x24080032),word(0x24080031))
    assert bad!=raw
    c=Runner(rom,bad)
    assert any(a.run(i)!=c.run(i) for i in range(500))
    print('3134 paired runs passed and countdown mutation detected')
