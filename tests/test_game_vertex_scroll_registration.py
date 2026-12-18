'''Texture scroll registration and two saved coordinate runs.'''
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, ALLOC, LOOKUP = 0x1510C4AC,0x10003C40,0x1510BF60
RECORD, FIRST, SECOND = 0x21000,0x22000,0x23000
REGISTRY, COUNT = 0x800D9E60,0x800D9E64

class ScrollOracle(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def read(self,p,n):
        return bytes(self.memory[p+i] for i in range(n))

    def hook(self,target):
        a,b,c,d=self.r[4:8]
        if target==ALLOC:
            assert (b,c,d)==(1,0,0)
            if self.run_index<0:
                assert a==20
                result=0 if self.fail else RECORD
            else:
                assert a==4*self.lengths[self.run_index]
                result=(FIRST,SECOND)[self.run_index]
        else:
            assert target==LOOKUP and self.read(COUNT,1)==b'\1'
            assert self.read(REGISTRY,4)==struct.pack('>I',RECORD)
            self.run_index+=1
            j=self.run_index
            assert (a,b,d)==(0x26000+256*j,(132,854)[j],0)
            self.put(c,0x28000+j*4096+16*(j+3),4)
            result=self.lengths[j]
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.r[2]=result

def replay(words,rom):
    seen,records=set(),[]
    for i in range(102):
        lengths=(i%10,i//10%10)
        memory={a:0xCD for a in range(STACK-512,STACK+128)}
        for a,n in [(RECORD,20),(FIRST,40),(SECOND,40),(REGISTRY,5)]:
            memory.update(dict.fromkeys(range(a,a+n),0xA5))
        memory[COUNT]=int(i==100)
        memory.update(enumerate(struct.pack('>I',854),0x800917B8))
        for j in range(2):
            base=0x28000+4096*j
            memory.update(enumerate(struct.pack('>I',base),0x800B0E10+j*4))
            memory.update(enumerate(struct.pack('>I',0x26000+256*j),0x800B0E00+j*4))
            for k in range(16):
                memory.update(enumerate(struct.pack('>hh',-1000-k,2200+k),base+16*k+8))
        vm=ScrollOracle(words,memory,(132,0x12345678,0x234500AD,0x65430075),entry=ENTRY,phase=i%2*8)
        vm.run_index,vm.fail,vm.lengths=-1,i==101,lengths
        vm.run()
        seen.update(vm.visits)
        rec=bytearray([165]*20)
        calls=[] if i==100 else [ALLOC]
        if i<100:
            rec[12]=0x78
            struct.pack_into('>HHH',rec,14,0,173,117)
            for j,n in enumerate(lengths):
                calls.append(LOOKUP)
                struct.pack_into('>I',rec,j*4,(FIRST,SECOND)[j] if n else 0)
                if n:
                    calls.append(ALLOC)
                    rec[8+j],rec[10+j]=n,3+j
        assert vm.calls==calls and vm.r[2]==(RECORD if i<100 else 0)
        assert vm.read(RECORD,20)==rec
        for j,p in enumerate((FIRST,SECOND)):
            n=lengths[j] if i<100 else 0
            out=b''.join(struct.pack('>hh',-1000-k,2200+k) for k in range(3+j,3+j+n))
            assert vm.read(p,40)==out.ljust(40,b'\xA5')
        records.append((rec,vm.read(FIRST,40),vm.read(SECOND,40),vm.read(REGISTRY,5)))
    return seen,records

import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class VertexScrollRegistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        assert struct.unpack_from('>I',rom,0x3D464)[0]==0x0C000000|(ENTRY>>2)
        cls.seen,cls.records=replay(struct.unpack_from('>255I',rom,0x13995C),rom)

    def test_guest(self):
        self.assertEqual(self.seen,set(range(ENTRY,ENTRY+1020,4)))

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_138520.c').read_text()
        start=src.rindex('typedef struct {',0,src.index('} BaseTexCoord1510C8A8;'))
        body=src[start:src.index('\n}',src.index('*func_1510C4AC('))+2]
        header=r'''
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef int s32;
typedef struct { int pad[2]; } Gfx;
typedef struct { struct { s16 pad[4],tc[2],color[2]; } v; } Vtx;
#define NULL ((void *)0)
Gfx display[2],*D_800B0E00=display,*D_800B0E04=display+1;
int func_1510BF60(Gfx *, int, Vtx **, int);
'''
        harness=r'''
VertexScroll1510C8A8 scroll,*D_800D9E60[1];
BaseTexCoord1510C8A8 output[2][10];
Vtx vertices[2][16], *D_800B0E10[4]={vertices[0],vertices[1]},*D_800B0E14=vertices[1];
u8 D_800D9E64;
int D_800917B8=854;
static int lengths[2],bad,idx,runs,allocs;
int allocate_memory(int n,int a,int b,int c){
    allocs++;
    if(a!=1 || b || c)bad=1;
    if(!runs){
        if(n!=20)bad=1;
        return idx==101?0:(int)&scroll;
    }
    if(n!=4*lengths[runs-1])bad=1;
    return (int)output[runs-1];
}
int func_1510BF60(Gfx *list,int id,Vtx **p,int mode){
    int j=runs++;
    if(D_800D9E64!=1 || D_800D9E60[0]!=&scroll || list!=display+j ||
        id!=(j?854:132) || mode || j>1)bad=1;
    *p=&vertices[j][3+j];
    return lengths[j];
}
static int run(void){
    for(idx=0;idx<102;idx++){
        lengths[0]=idx%10;lengths[1]=idx/10%10;
        for(int j=0;j<2;j++)for(int k=0;k<16;k++){
            vertices[j][k].v.tc[0]=-1000-k;vertices[j][k].v.tc[1]=2200+k;
        }
        for(unsigned k=0;k<sizeof(scroll);k++)((u8 *)&scroll)[k]=165;
        for(unsigned k=0;k<sizeof(output);k++)((u8 *)output)[k]=165;
        D_800D9E64=idx==100;D_800D9E60[0]=NULL;runs=allocs=0;
        VertexScroll1510C8A8 *r=func_1510C4AC(132,0x12345678,0x234500ad,0x65430075);
        if(bad)return 42;
        if(idx>=100){
            if(r || runs || allocs!=(idx==101) || D_800D9E60[0] || D_800D9E64!=(idx==100))return 42;
            continue;
        }
        if(r!=&scroll || runs!=2 || allocs!=1+!!lengths[0]+!!lengths[1] ||
           r->mode!=120 || r->step!=173 || r->radius!=117 || r->phase || r->reserved0D!=165)return 42;
        for(int j=0;j<2;j++){
            int n=lengths[j];
            if((j?r->second:r->first)!=(n?output[j]:NULL) ||
               (j?r->secondCount:r->firstCount)!=(n?n:165) ||
               (j?r->secondStart:r->firstStart)!=(n?3+j:165))return 42;
            for(int k=0;k<10;k++){
                if(output[j][k].s!=(k<n?-1003-j-k:(short)0xa5a5) ||
                   output[j][k].t!=(k<n?2203+j+k:(short)0xa5a5))return 42;
            }
        }
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'scroll'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('count * 4','count * 3'),('D_800B0E04, D_800917B8','D_800B0E04, id'),
                            ('tc[1]','tc[0]'),('scroll->phase = 0','scroll->phase = 1')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
