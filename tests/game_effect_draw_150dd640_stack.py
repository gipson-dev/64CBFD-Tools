"""Probe the retail trail renderer through its lighting call and draw dispatcher."""
from pathlib import Path
import struct
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.mips_const import *

ENTRY, START, STOP, STACK = 0x150DD640, 0x15147C4C, 0x15147D00, 0x280000
OWNER, OUT, VERT = 0x100000, 0x110000, 0x150000
SLOT = STACK-56-40
LIGHT, ALLOC = 0x1515D914, 0x151D5D60
DRAW = (0x15142E24, 0x15142C10, 0x1513F4E4, 0x15142B7C, 0x15142FBC)


def word(x):
    return struct.pack(">I",x)


def run(rom, flags, inherited, lighting, selector=0, resource=6):
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x300000)
    u.mem_map(0x15000000, 0x200000)
    w = u.mem_write
    u.mem_map(0x10022000,0x1000)
    w(0x150dbd70,rom[0x109220:0x109a08])
    w(0xa0c40,rom[0x245700:0x2457b0])
    w(0x15147a80,rom[0x174f30:0x1750fc])
    w(0x120000+132,struct.pack(">H",resource))
    w(START,rom[0x1750fc:0x1751b0])
    w(0x151462c8,rom[0x173778:0x173968])
    w(ENTRY,rom[0x10aaf0:0x10b380])
    w(0x8a2b4,rom[0x22ed74:0x22ed78])
    assert u.mem_read(0x8a2b4,4)==word(ENTRY)

    def constructor_helper(cpu,pc,size,data):
        dest,src,n = (cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(3))
        if pc==0x10022ec0:
            assert n in (28,284)
            w(dest,bytes(cpu.mem_read(src,n)))
        elif pc==0x100226f0:
            assert src==16
            w(dest,bytes(src))
        elif pc==0x15083e90:
            assert dest==6
            dest=0x120000
        else:
            assert pc==0x15167a68 and n in (160+288+24*25,160+288+24*30)
            dest=OWNER
        cpu.reg_write(UC_MIPS_REG_V0,dest)

    for addr in (0x10022ec0,0x100226f0,0x15083e90,0x15167a68):
        w(addr,word(0x03e00008)+word(0))
        u.hook_add(UC_HOOK_CODE,constructor_helper,begin=addr,end=addr)
    u.reg_write(UC_MIPS_REG_A0,selector)
    u.reg_write(UC_MIPS_REG_RA,STOP)
    u.reg_write(UC_MIPS_REG_SP,STACK)
    u.emu_start(0x150dbd70,STOP,count=2000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_V0)==OWNER
    assert u.mem_read(OWNER+30,2)==b'\x00\x01'
    assert u.mem_read(OWNER+47,3)==bytes([4,4,4])
    assert u.mem_read(OWNER+148,8)==word(OWNER+448)+word(OWNER+160)
    assert u.mem_read(OWNER+60,4)==u.mem_read(OWNER+76,4)==word(0)

    # Supply three active points and isolate the effect of the inherited stack word.
    w(SLOT,word(inherited))
    if flags!=1:
        w(OWNER+30,struct.pack('>H',flags))
    w(OWNER+44,bytes([3,0,3]))
    w(OWNER+60,word(1 if lighting else 0))
    w(OWNER+76,word(lighting))

    for i in range(8):
        w(OWNER+448+24*i,struct.pack('>fffffhBB',i,10,20,1,4,11+i*30,5,0))
    w(0xdd1d8,struct.pack('>f',1))
    w(0xdd1e8,struct.pack('>f',1))
    trace, calls = [], []

    def access(cpu,kind,addr,size,value,data):
        trace.append(cpu.reg_read(UC_MIPS_REG_PC))

    def stub(cpu,pc,size,data):
        calls.append(pc)
        if pc==ALLOC:
            assert cpu.reg_read(UC_MIPS_REG_A2) in (960,1120)
            w(cpu.reg_read(UC_MIPS_REG_A3),word(VERT))
        else:
            cpu.reg_write(UC_MIPS_REG_V0,cpu.reg_read(UC_MIPS_REG_A0)+8)

    for addr in (LIGHT,ALLOC,*DRAW):
        w(addr,word(0x03e00008)+word(0))
        u.hook_add(UC_HOOK_CODE,stub,begin=addr,end=addr)
    u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access,begin=SLOT,end=SLOT+3)
    for reg,val in [(UC_MIPS_REG_A0,OUT),(UC_MIPS_REG_A1,OWNER),(UC_MIPS_REG_A2,0),(UC_MIPS_REG_SP,STACK)]:
        u.reg_write(reg,val)
    u.emu_start(START,STOP,count=8000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP
    assert calls==([LIGHT] if lighting else [])+[ALLOC,*DRAW]
    return trace,bytes(u.mem_read(VERT,416)),bytes(u.mem_read(OUT,256))


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    # Inspect the last selector store at each aligned direct allocator call.
    # This is a check of the reviewed instruction patterns, not a dataflow proof.
    calls={}
    for off in range(0x2d4b0,0x220000,4):
        if rom[off:off+4]!=word(0x0d451ea0):
            continue
        window=struct.unpack_from(">36I",rom,off-136)
        store=max(i for i,x in enumerate(window) if x&0xffe0ffff==0xafa00014)
        reg=(window[store]>>16)&31
        selector=next(x&65535 for x in reversed(window[:store]) if x>>16==0x2400+reg)
        calls[off+0x15000000-0x2d4b0]=selector
    assert sorted(calls.values())==list(range(1,19))
    assert calls[0x150dc51c]==4
    cases=0
    for selector in range(6):
        for resource in (6,7):
            for flags in (1,3):
                for lighting in (0,4):
                    a,b=[run(rom,flags,i,lighting,selector,resource) for i in (1,6)]
                    accesses=([0x1514646c] if lighting else [])+([0x150dd83c] if flags&2 else [])
                    assert a[0]==b[0]==accesses and a[2]==b[2]
                    changed=[i for i,(x,y) in enumerate(zip(a[1],b[1])) if x!=y]
                    assert changed==([15,31] if flags&2 and not lighting else [])
                    for result,index in ((a,1),(b,6)):
                        first=(lighting or index) if flags&2 else 2
                        assert result[1][15:32:16]==bytes([11+30*first]*2)
                    cases+=2
    print(cases,'retail runs passed, including synthetic lighting and flag 0x02 controls')
