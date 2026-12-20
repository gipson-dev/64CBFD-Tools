"""Compare the raw title input handler with retail, using each build's jump tables."""
from pathlib import Path
import struct
import sys
import tempfile

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ, UC_MEM_WRITE
from unicorn.mips_const import *

CALL, STOP = 0x151e5294, 0x151e52b4
ENTRY, SP, MENU = 0x151de8f0, 0x280000, 0x200000
TABLE = 0xab960
ARGC = {0x151edf4c:0,0x15007778:0,0x151e7dc0:0,0x151e81ec:0,0x150076bc:1,
        0x15007684:0,0x1500764c:0,0x1501d348:5,0x151e530c:0,0x1504332c:4,
        0x15042d94:4,0x1000e7a0:2,0x151df1bc:0,0x151df574:0,0x151dff38:0,
        0x151e0424:0,0x151e09dc:0,0x151e2284:0,0x151e0b70:0,0x151e1744:0,0x151e1214:0}


def word(v):
    return struct.pack('>I',v & 0xffffffff)


class Runner:
    def __init__(self,rom,code,table):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x10000000,0x30000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        self.callback=rom[0x2348b8:0x2348bc]
        u.mem_write(CALL,rom[0x212744:0x212764])
        u.mem_write(ENTRY,code)
        u.mem_write(TABLE,table)
        for pc in ARGC:
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,data):
        args=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        args.append(int.from_bytes(u.mem_read(u.reg_read(UC_MIPS_REG_SP)+16,4),'big'))
        self.calls.append((pc,args[:ARGC[pc]]))
        if pc==0x1000e7a0 and self.drop:
            u.mem_write(0x8fdd4,word(0))

    def run(self,case):
        u=self.u
        self.calls=[]
        self.drop=case.get('drop',False)
        u.mem_write(0x8fd00,bytes(0x200))
        u.mem_write(0xe0a00,bytes(0x300))
        u.mem_write(0x210000,bytes(128))
        u.mem_write(0x8fdd4,word(MENU))
        u.mem_write(0xdbff0,word(0x210000))
        u.mem_write(0xe0bd8,word(0x220000))
        u.mem_write(0x220000+572,word(0x222000))
        u.mem_write(0xbe9f0,word(42))
        u.mem_write(0xbe9e4,word(case.get('step',1)))
        u.mem_write(0xe0a90,word(case.get('ticks',300)))
        u.mem_write(0x8fefc,struct.pack('>h',case.get('timer',0)))
        u.mem_write(0x8fe24,word(0x12345678))
        u.mem_write(0x8fe44,bytes(range(16)))
        u.mem_write(0xe0c00,bytes(range(32,48)))
        for addr,key,default in [(0x8fda4,'init',5),(0x8fd80,'exit',0),(0x8fd70,'skip',0),
                                 (0x8fe30,'busy',0),(0x8fddc,'mask',0),(0xe0b96,'lock',0),
                                 (0xc35ea,'demo',0),(0x8fef8,'choice',1)]:
            u.mem_write(addr,bytes([case.get(key,default)]))
        menu=bytearray(96)
        struct.pack_into('>f',menu,8,case.get('fade',1.0))
        menu[44]=case.get('page',1)
        menu[62:66]=bytes([case.get('mode',0),case.get('option',0),77,99])
        for port in range(4):
            x,y,buttons,oldx,oldy,tx,ty=case.get(port,(0,0,0,0,0,0,0))
            u.mem_write(0xbe918+port*6,struct.pack('>HbbH',0,x,y,0))
            u.mem_write(0xbe930+port*2,struct.pack('>H',buttons))
            for start,val in zip((46,50,54,58),(oldx,oldy,tx,ty)):
                menu[start+port]=val&255
        u.mem_write(MENU,bytes(menu))
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.mem_write(0xe0b94,b'\x03')
        u.mem_write(0x8fdec+3*4,self.callback)
        u.emu_start(CALL,STOP,count=5000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==SP
        return (self.calls,u.mem_read(MENU,96),u.mem_read(0x8fd00,512),
                u.mem_read(0xe0a00,768),u.mem_read(0x210000,128))


def check_input_trace(rom,code,table):
    """Check the gate before sampling each port, including discarded reads."""
    runner=Runner(rom,code,table)
    events=[]

    def record(u,kind,address,size,value,data):
        events.append((kind,address,size,value if kind==UC_MEM_WRITE else None))

    # Keep hooks scoped to data. Action reads include the final port-zero copy.
    for first,last in ((0xbe918,0xbe937),(0xe0b96,0xe0b96),(MENU+34,MENU+41)):
        runner.u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,record,
                          begin=first,end=last)
    for lock in range(256):
        events.clear()
        case={'lock':lock,'mask':0xff}
        if lock:
            # Nonzero inputs and history must be ignored when locked.
            for port in range(4):
                case[port]=(80,-80,0xffff,-51,51,50,50)
        result=runner.run(case)
        expected=[]
        for port in range(4):
            expected.append((UC_MEM_WRITE,MENU+34+2*port,2,0))
            expected.append((UC_MEM_READ,0xe0b96,1,None))
            if not lock:
                # Neutral sticks reach both threshold checks on each axis.
                x=0xbe918+6*port+2
                y=x+1
                expected.extend((UC_MEM_READ,addr,1,None) for addr in (y,y,x,x))
                expected.append((UC_MEM_READ,0xbe930+2*port,2,None))
                expected.extend((UC_MEM_READ,addr,1,None) for addr in (y,x))
        expected.append((UC_MEM_READ,MENU+34,2,None))
        assert events==expected,(lock,events,expected)
        assert result[1][32:42]==bytes(10),lock
        assert result[1][46:62]==bytes(16),lock
        assert result[2][0xdc]==0xf0,lock


def cases():
    for init in range(7):
        for skip in (0,1,3,7,8,15):
            yield dict(init=init,skip=skip)
        yield dict(init=init,exit=1)
    for skip in range(16):
        for fade in (0.0,0.5,1.0):
            yield dict(skip=skip,fade=fade,check_roster=True)
    for mode in (0,1,2,255):
        for selection in (0,1,2,3,4,5,6,7,255):
            for fade in (0.0,0.49,0.5,0.75,1.0,1.125):
                yield {0:(50,-50,0x8000,0,0,0,0),'page':selection,'mode':mode,
                       'option':selection,'fade':fade}
    for timer in (0,1,60,61,62,92,120,121,122,180,181,182,212,260):
        for button in (0,0x8000,0x1000,0x4000,3):
            yield {0:(0,0,button,0,0,0,0),'timer':timer}
    for step in (0,1,2,3,5):
        for timer in (-32768,-1,0,1,59,60,61,91,92,93,120,121,140,179,180,181,211,212,213,32767):
            for button in (0,0x8000):
                yield {0:(0,0,button,0,0,0,0),'timer':timer,'step':step}
    for ticks in (1349,1350):
        for button in (0,0x10,0x8000):
            yield {0:(0,0,button,0,0,0,0),'demo':1,'ticks':ticks}
    # The demo branch tests equality with one, even for noncanonical bytes.
    for flag in range(256):
        for ticks in (1349,1350):
            for button in (0,0x10,0x8000,0x1000):
                yield {0:(0,0,button,0,0,0,0),'demo':flag,'ticks':ticks,
                       'timer':150,'check_demo':True}
    for x in (-128,-51,-50,-49,0,49,50,51,127):
        for old in (-80,-50,-49,0,49,50,90):
            for timer in (0,48,49,50,126):
                for mask in (0,5,15):
                    yield {**{i:(x,~x,buttons,old,-old,timer,timer)
                              for i,buttons in enumerate((0x8000,0x1000,0x4002,1))},
                           'mask':mask,'step':2}
    # Center exactly one port. The other three stay held at the threshold.
    for mask in range(256):
        for centered in range(4):
            yield {**{port:(0 if port==centered else 50,0,0,50,0,49,0)
                      for port in range(4)},
                   'mask':mask,'centered':centered,'step':2}
    yield {0:(90,90,0xffff,90,90,50,50),'lock':1}
    yield dict(drop=True,busy=1)
    for port in range(4):
        for buttons in (1,2,0x1000,0x4000,0x8000,0xffff):
            yield {port:(0,0,buttons,0,0,0,0)}


def compile_candidate(conker, source):
    """Compile the full owner privately, resolving the candidate's own switches."""
    import shutil
    import subprocess
    sys.path.insert(0, str(conker.parent))
    from tools.pad_generated_object import parse_object
    owner=(conker/'src/game/generated_20AE20.c').read_text()
    start=owner.index('s32 func_151DE8F0() {')
    end=owner.index('\n}',start)+2
    candidate=source.read_text()
    owner=owner[:start]+candidate+owner[end:]
    owner=owner.replace('void func_151DD970(void) {','void func_1500764C(void);\nvoid func_151DD970(void) {')
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'owner.c').write_text(owner)
        (p/'include').symlink_to(conker/'include')
        flags = ('-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared '
                 '-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 '
                 '-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR '
                 '-I include/libc -O2 -g3 -mips2 -o32').split()
        (p/'ido').symlink_to(conker.parent/'ido/ido5.3_recomp')
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_151DE8F0']
        pos = fn['value']
        body=bytearray(text[pos:pos+fn['size']])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','pool.bin'],cwd=p,check=True)
        pool=(p/'pool.bin').read_bytes()
        targets=[ENTRY+x-pos for x in struct.unpack_from('>12I',pool)]
        assert all(ENTRY<=x<ENTRY+len(body) and x%4==0 for x in targets)
        refs=[]
        for off,entries in relocs.items():
            if not pos<=off<pos+len(body):
                continue
            ((kind,name),)=entries
            if name=='.rodata':
                val=0x80000000+TABLE
                refs.append(kind)
            else:
                val=int(name.split('_')[1],16)
            delta={'R_MIPS_HI16':(val+32768)>>16,'R_MIPS_LO16':val&65535,
                   'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value,=struct.unpack_from('>I',body,off-pos)
            struct.pack_into('>I',body,off-pos,value+delta)
        assert sorted(refs)==sorted(['R_MIPS_HI16','R_MIPS_LO16']*2)
        return bytes(body),struct.pack('>12I',*targets)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    assert word(ENTRY)==rom[0x2348b8:0x2348bc]
    source=Path(__file__).resolve().parents[1]/'experiments/game_title_input_151de8f0_candidate.c'
    raw,table=compile_candidate(Path(__file__).resolve().parents[2]/'conker',source)
    retail=rom[0x20bda0:0x20c66c]
    assert len(raw)==len(retail)==563*4
    assert raw[:4]==retail[:4]==word(0x27bdffc0)
    assert table==rom[0x250420:0x250450]
    def calls(code):
        return [(j//4,code[j:j+4]) for j in range(0,len(code),4) if code[j]>>2==3]
    expected=calls(retail)
    actual=calls(raw)
    assert [x for _,x in actual]==[x for _,x in expected]
    assert len(actual)==21
    moved=[j for (j,_),(k,_) in zip(expected,actual) if j!=k]
    assert set(moved)<={53,94}
    exact=sum(raw[j:j+4]==retail[j:j+4] for j in range(0,len(raw),4))
    assert exact>=396
    assert raw[124*4:300*4]==retail[124*4:300*4]
    assert raw[530*4:]==retail[530*4:]
    assert raw[373*4:397*4]==retail[373*4:397*4]
    print('Direct word matches',exact,'of 563, displaced retail calls',moved)
    check_input_trace(rom,retail,rom[0x250420:0x250450])
    check_input_trace(rom,raw,table)
    print('All 256 input lock traces passed for retail and candidate')
    ref=Runner(rom,retail,rom[0x250420:0x250450])
    test=Runner(rom,raw,table)
    seen=set()
    for i,case in enumerate(cases(),1):
        result=ref.run(case)
        actual=test.run(case)
        assert result==actual,(case,result[0],actual[0],[(n,j,x,y)for n in range(1,5)
            for j,(x,y) in enumerate(zip(result[n],actual[n])) if x!=y][:8])
        if case.get('check_demo'):
            demo=case['demo']==1
            button=case[0][2]
            skipped=demo and case['ticks']<1350 and button!=0
            remaining=150 if demo else (120 if button & 0x9000 else 140)
            assert actual[2][0x84]==int(skipped),case
            assert actual[2][0x124:0x128]==word(0 if demo else 0x12345678),case
            assert struct.unpack_from('>h',actual[2],0x1fc)[0]==remaining,case
            assert (0x151df1bc in [pc for pc,args in actual[0]]) == (not demo),case
        if 'centered' in case:
            assert actual[2][0xdc]==case['mask'] & ~(1 << case['centered']),case
        if case.get('check_roster'):
            skip=case['skip']
            ids=bytearray(range(16))
            paired=bytearray(range(32,48))
            if skip < 8:
                ids[skip:16-skip]=ids[2*skip:]
                paired[skip:16-skip]=paired[2*skip:]
            if case['fade'] < 0.5:
                ids=bytes([0]+[255]*15)
                paired=bytes(16)
            assert actual[2][0x70]==0,case
            assert actual[2][0x144:0x154]==ids,case
            assert actual[3][0x200:0x210]==paired,case
        seen.update(pc for pc,args in result[0])
    assert seen==set(ARGC)
    # A press must enter the shared action set even when the stick is idle.
    changed=bytearray(raw)
    hits=[j for j in range(0,len(raw),4) if raw[j]>>2==12 and raw[j+2:j+4]==b'\x80\x00']
    assert hits
    for offset in hits:
        changed[offset+2]=0
    case={0:(0,0,0x8000,0,0,0,0)}
    assert Runner(rom,bytes(changed),table).run(case)!=ref.run(case)
    swapped=table[4:8]+table[:4]+table[8:]
    assert Runner(rom,raw,swapped).run(case)!=ref.run(case)
    # Recompile an overbroad demo predicate and check the noncanonical input.
    with tempfile.TemporaryDirectory() as tmp:
        mutant=Path(tmp)/source.name
        predicate='D_800C35EA != 1'
        original=source.read_text()
        assert original.count(predicate)==1
        mutant.write_text(original.replace(predicate,'D_800C35EA == 0'))
        code,pool=compile_candidate(source.parents[2]/'conker',mutant)
        wrong=Runner(rom,code,pool)
        for flag in (0,1,2):
            case={0:(0,0,0x8000,0,0,0,0),'demo':flag,'ticks':1349,'timer':150}
            assert (wrong.run(case)==ref.run(case)) == (flag!=2),case
        # An extra sample can preserve all outputs while violating the lock.
        gate='} else {\n            TITLE_MENU->stickX[i] = 0;'
        assert original.count(gate)==1
        extra='(void)*(volatile s8 *)&D_800BE918[i].stick_x;'
        mutant.write_text(original.replace(gate,gate+'\n            '+extra))
        code,pool=compile_candidate(source.parents[2]/'conker',mutant)
        locked={'lock':1,0:(80,-80,0xffff,-51,51,50,50)}
        assert Runner(rom,code,pool).run(locked)==ref.run(locked)
        try:
            check_input_trace(rom,code,pool)
        except AssertionError as error:
            lock,observed,_=error.args[0]
            assert lock==1 and (UC_MEM_READ,0xbe91a,1,None) in observed
        else:
            raise AssertionError('locked stick read escaped trace checks')
    print(i,'title input cases passed, button, dispatch, demo and read mutations detected')
    print('Raw words:',len(raw)//4,'frame:',65536-int.from_bytes(raw[2:4],'big'),
          'retail slot:',563,'matching credit: 0')
