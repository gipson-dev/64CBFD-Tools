import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY,ARGS,TABLE=0x1509d8fc,0x23000,0x8009f24c
LOOKUP,ACTOR,MSG,ENABLE,FLAG,POST,COLUMN,EVENT,MODE=(0x1505eef4,0x15197a7c,0x151403a8,0x151645c4,0x1515f170,0x151494e0,0x1516944c,0x151616d0,0x150dec28)

class Dispatch(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>26==14:self.r[w>>16&31]=self.r[w>>21&31]^(w&65535)
        else:super().execute(w)
    def hook(self,target):
        a,b,c=self.r[4:7]
        if target in (MSG,POST) and b in (0x36,0x34):
            self.observed.append((target,self.get(a,1),b))
        elif target==COLUMN:
            self.observed.append((target,a,self.get(b,4),self.get(b+4,4),c))
        else:
            n=1 if target in (LOOKUP,ACTOR,ENABLE) else 3 if target==EVENT else 2
            self.observed.append((target,*self.r[4:4+n]))
        self.r[2]=0x22330 if target==LOOKUP else 0

def replay(words,table):
    seen=set()
    for j,(cmd,phase,index) in enumerate(itertools.product(range(10,54),range(1,7),(-1,0,1,2,3,0x1234))):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        mem.update(enumerate(table,TABLE))
        mem.update(enumerate(struct.pack('>7i',0,0x1abcd,index,-37,0x145,0x167,0x189),ARGS))
        vm=Dispatch(words,mem,(cmd,phase,ARGS),entry=ENTRY,phase=j%2*8)
        vm.observed=[]
        vm.run()
        seen.update(vm.visits)
        expected=[]
        if cmd==52 and phase==3:expected=[(LOOKUP,0xbcd),(ACTOR,0x22330)]
        if cmd==50 and phase in (2,3):expected=[(MSG,0,0x51+phase)]
        if cmd==45:expected=[(ENABLE,int(phase==6))]
        if cmd==40 and phase in (2,3):expected=[(FLAG,4,3-phase),(FLAG,5,phase-2)]
        if cmd==31 and phase==5:expected=[(MSG,index&255,0x36)]
        if cmd in (30,31) and phase==2:expected=[(POST,index&255,0x34)]
        if cmd==29 and phase==5:expected=[(COLUMN,0x35,bits(-37),((index&255)<<24)|0x456789,0x33)]
        if cmd==28 and phase==5:
            if 0<=index<3:expected=[(POST,0x800a0960+16*index,0x32)]
            else:assert vm.r[2]==1
        if 11<=cmd<=14:expected=[(EVENT,cmd-10,24 if phase==3 else 23,0)]
        if cmd==17:expected=[(MODE,index&255,int(phase==3))]
        assert vm.observed==expected,(cmd,phase,index,vm.observed,expected)
    return seen,j+1

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class PhaseDispatchTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22cfc8)[0],ENTRY)
        self.assertEqual(struct.unpack_from('>I',rom,0xc95b0)[0],0x0320f809)
        seen,n=replay(struct.unpack_from('>176I',rom,0xcadac),rom[0x243d0c:0x243db4])
        self.assertEqual(n,1584)
        self.assertEqual({i for i in range(176) if ENTRY+4*i not in seen},{142,147})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_C9EC0.c').read_text()
        body=src[src.index('void func_15197A7C(u8 *);'):src.index('\n}',src.index('s32 func_1509D8FC('))+2]
        header=r'''
typedef float f32; typedef int s32;
typedef unsigned char u8;
struct struct127 {int id;};
struct struct127 *func_1505EEF4(s32);
void func_151616D0(u8,u8,s32);
'''
        harness=r'''
u8 D_800A0960[3][16];
static struct struct127 actor;
static int calls;
struct struct127 *func_1505EEF4(int id){actor.id=id;return &actor;}
void func_15197A7C(u8 *p){if(p==(u8*)&actor&&actor.id==0xbcd)calls++;}
void func_151403A8(s32 p,u8 op){if(op==0x36&&*(u8*)p==0x34)calls++;}
void func_151494E0(s32 p,u8 op){
    if(op==0x34&&*(u8*)p==0x34)calls++;
    if(op==0x32&&p==(s32)&D_800A0960[2])calls++;
}
void func_151645C4(u8 enabled){if(enabled)calls++;}
void func_1515F170(s32 id,u8 on){if((id==4&&on)||(id==5&&!on))calls++;}
void func_1516944C(s32 id,s32 p,u8 op){
    u8 *q=(u8*)p;
    if(id==0x35&&op==0x33&&*(float*)p==-37&&q[4]==52&&q[5]==69&&q[6]==103&&q[7]==137)calls++;
}
void func_151616D0(u8 channel,u8 event,s32 zero){if(channel==4&&event==24&&!zero)calls++;}
s32 func_150DEC28(u8 id,u8 on){if(id==0x34&&on)calls++;return 0;}
int run(void){
    int a[]={0,0x1abcd,0x1234,-37,0x145,0x167,0x189};
    func_1509D8FC(52,3,a);
    func_1509D8FC(45,6,a);
    func_1509D8FC(40,2,a);
    func_1509D8FC(31,5,a);
    func_1509D8FC(31,2,a);
    func_1509D8FC(29,5,a);
    func_1509D8FC(14,3,a);
    func_1509D8FC(17,3,a);
    if(func_1509D8FC(28,5,a)!=1)return 42;
    a[2]=2;
    func_1509D8FC(28,5,a);
    return calls==10?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'dispatch'
            def run(code,opt):
                # Only the invalid preset path has a defined return value.
                subprocess.run(native_command(opt)+['-Wimplicit-fallthrough=2','-Wno-return-type','-Wno-unused-variable','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('0xFFF','0xFF'),('phase == 6','phase == 5'),('0x36','0x37'),('channel = 4','channel = 3')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
