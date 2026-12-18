"""Compare joint-sphere queries with retail, including first-hit and suppression paths."""
import math
import struct
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY = 0x15080D20
ORIGIN, TARGET, TABLE, DESC, MATRICES = 0x800CC2D0+7*0x32C, 0x26000, 0x21000, 0x22000, 0x50000
SIN, COS, TRANSFORM, EFFECT = 0x15047D60,0x15047C00,0x15143134,0x1505D1C4

def bits(x):
    return int.from_bytes(struct.pack('>f',x),'big')

def value(x):
    return struct.unpack('>f',x.to_bytes(4,'big'))[0]

class Query(AreaOracle):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 26:
            self.quotient = self.r[word >> 21 & 31] // self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 18:
            self.r[word >> 11 & 31] = self.quotient
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        result = 0
        if target in (SIN,COS):
            self.trace.append((target,self.f[12]))
            result = bits((math.sin if target==SIN else math.cos)(value(self.f[12])))
        elif target == TRANSFORM:
            a,b,c = self.r[4:7]
            k = self.calls.count(TRANSFORM)-1
            point = tuple(value(self.get(a+j*4,4)) for j in range(3))
            assert point == (-7+k,8-k,32767-k) and c == MATRICES+[0,4,255][k]*64
            self.trace.append((target,point,c))
            for j,x in enumerate((12+self.distances[k],-3,5)):
                self.put(b+4*j,bits(x),4)
        else:
            assert target == EFFECT
            args = (self.f[12],self.f[14],*self.r[6:8],*(self.get(self.r[29]+j,4) for j in range(16,32,4)))
            assert args == (bits(12),bits(-3),bits(5),0x81234567,7,0,0,0)
            self.trace.append((target,args))
        for reg in (*range(1,16),24,25):
            self.r[reg] = 0xBAD00000+reg
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2],self.f[0] = 0xAABBCCDD,result

def replay(words,rom):
    seen,records=set(),[]
    for i in range(128):
        mode, suppressed, rotation = i%8,(i>>3)&1,i>>4
        part = (i*7)%12
        memory = dict.fromkeys(range(STACK-512,STACK+128),0xA5)
        def write(addr,fmt,*args):
            memory.update(enumerate(struct.pack('>'+fmt,*args),addr))
        p = 0x22EF80+0x8009CBD8-0x8008A4C0
        memory.update(enumerate(rom[p:p+8],0x8009CBD8))
        write(ORIGIN+20,'fff',12,-3,5)
        write(ORIGIN+0x14C,'f',2)
        write(ORIGIN+0xB8,'f',rotation*13)
        write(ORIGIN+0x40,'f',rotation*-27)
        write(TARGET+4,'B',41)
        write(TARGET+20,'fff',12,-3,5)
        write(TARGET+0x125,'B',suppressed)
        write(TARGET+0x14C,'ff',1.5,2)
        write(TARGET+0x1D4,'I',MATRICES)
        write(0x800D1C90+4*41,'I',DESC)
        write(DESC+14,'Hh',1 if mode==0 else 65535,-2)
        write(0x8009CBCC+part,'B',0 if mode==1 else 3)
        write(0x80086C60+part*4,'I',TABLE)
        for k,joint in enumerate((0,4,255)):
            write(TABLE+10*k,'BBHhhh',joint,221,65535 if mode==7 and k==2 else 2,-7+k,8-k,32767-k)
        assert bytes(memory[0x8009CBD8+k] for k in range(8)) == rom[p:p+8]
        vm=Query(words,memory,(ORIGIN,TARGET,part,bits(rotation*0.75)),entry=ENTRY,phase=i%2*8)
        vm.trace=[]
        vm.distances=[100,100,100]
        if mode in (2,3,4): vm.distances[mode-2]=0
        if mode==5: vm.distances[0]=5
        if mode==6: vm.distances[0]=5.0001
        vm.put(vm.r[29]+16,bits(1),4)
        vm.put(vm.r[29]+20,0x81234567,4)
        vm.run()
        seen.update(vm.visits)
        answer=vm.r[2]
        if rotation==0:
            assert answer == [0,0,1,5,256,1,0,256][mode],(i,answer)
        assert vm.calls[:4]==[SIN,COS,SIN,COS]
        assert vm.calls.count(EFFECT)==int(bool(answer) and not suppressed)
        records.append((answer,vm.trace))
    return seen,records


from pathlib import Path
import tempfile
import unittest
import subprocess
from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]

class ContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        assert struct.unpack_from('>I',rom,0xAEAD8)[0] == (0x0C000000 | ((ENTRY>>2)&0x3FFFFFF))
        cls.seen,cls.records = replay(struct.unpack_from('>219I',rom,0xAE1D0),rom)
        cls.constants = struct.unpack_from('>ff',rom,0x22EF80+0x8009CBD8-0x8008A4C0)

    def test_guest(self):
        # The two unsigned conversion fallbacks cannot follow a zero-extended halfword.
        unreachable = {87,88,89,163,164,165,166}
        self.assertEqual(self.seen,{ENTRY+4*i for i in range(219) if i not in unreachable})

    def test_native(self):
        src = (ROOT/'conker/src/game/generated_AE1D0.c').read_text()
        body = src[src.index('typedef struct {'):src.index('\n}',src.index('s32 func_15080D20('))+2]
        header = '#include <ultra64.h>\nu8 D_800CC2D0[0x32C*8] __attribute__((aligned(8)));\n'
        rows=[]
        for answer,trace in self.records:
            trig=[]
            for target,arg in trace[:4]:
                trig.extend([arg,bits((math.sin if target==SIN else math.cos)(value(arg)))])
            rows.append('{'+','.join(map(str,[answer,sum(t[0]==TRANSFORM for t in trace),*trig]))+'}')
        harness = '\nstatic u32 table[][10]={'+','.join(rows)+'};\n'
        harness += 'f32 D_8009CBD8='+self.constants[0].hex()+'f,D_8009CBDC='+self.constants[1].hex()+'f;\n'
        harness += r"""
u8 *D_800D1C90[256],D_8009CBCC[256], matrices[256*64];
ContactSphere *D_80086C60[256], data[3];
u8 target[0x32C] __attribute__((aligned(8))), desc[20] __attribute__((aligned(8)));
static int bad,i,k,calls,effects;
static f32 trig(f32 x,int cosine){
    union { u32 u; f32 f; } a;
    a.f=x;
    if(calls>=4 || (calls&1)!=cosine || a.u!=table[i][2+2*calls]){bad=1;return 0;}
    a.u=table[i][3+2*calls++];return a.f;
}
f32 sinf(f32 x){return trig(x,0);}
f32 cosf(f32 x){return trig(x,1);}
void func_15143134(f32 *p,f32 *w,u8 *m){
    if(k>=3 || m!=matrices+64*data[k].joint || p[0]!=-7+k || p[1]!=8-k || p[2]!=32767-k)bad=1;
    int mode=i%8;
    f32 delta=100;
    if(mode==k+2 && mode<=4)delta=0;
    if(k==0 && mode==5)delta=5;
    if(k==0 && mode==6)delta=5.0001f;
    w[0]=12+delta; w[1]=-3; w[2]=5;
    k++;
}
s32 func_1505D1C4(f32 x,f32 y,f32 z,s32 mode,s32 index,u16 a,s32 b,s32 c){
    if(x!=12 || y!=-3 || z!=5 || (u32)mode!=0x81234567 || index!=7 || a || b || c)bad=1;
    effects++;return -1;
}
#define F(p,n) (*(f32 *)((p)+(n)))
static int run(void){
    u8 *o=D_800CC2D0+7*0x32C;
    for(i=0;i<128;i++){
        int mode=i%8,rot=i>>4,part=i*7%12;
        k=calls=effects=0;
        F(o,20)=F(target,20)=12;F(o,24)=F(target,24)=-3;F(o,28)=F(target,28)=5;
        F(o,0x14C)=2; F(o,0xB8)=rot*13; F(o,0x40)=-27*rot;
        target[4]=41;target[0x125]=(i>>3)&1; F(target,0x14C)=1.5f; F(target,0x150)=2;
        *(u8 **)(target+0x1D4)=matrices;
        D_800D1C90[41]=desc;*(u16 *)(desc+14)=mode?65535:1;*(s16 *)(desc+16)=-2;
        D_8009CBCC[part]=mode==1?0:3; D_80086C60[part]=data;
        for(int j=0;j<3;j++) data[j]=(ContactSphere){j==2?255:4*j,221,mode==7&&j==2?65535:2,-7+j,8-j,32767-j};
        u32 answer=func_15080D20(o,target,part,rot*0.75f,1,0x81234567);
        if(bad || calls!=4 || answer!=table[i][0] || (u32)k!=table[i][1] || effects!=(answer && !target[0x125]))return 42;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td)/'query'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('joint + 1','joint + 2'),('!target[0x125]','target[0x125]'),
                            ('> limit*limit','>= limit*limit'),('0x32C','0x330'),
                            ('sphere->x','sphere->z'),('joint * 64','joint * 32')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
