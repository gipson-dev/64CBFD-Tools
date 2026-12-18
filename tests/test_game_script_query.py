import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY=0x1509fe0c
LOOKUP,EVENT,RANDOM,VIEW=0x1509b704,0x151e5f64,0x150ada68,0x1517efac

class Query(AreaOracle):
    def execute(self,w):
        op,r,t=w>>26,w>>21&31,w>>16&31
        if op==32:
            a=(self.r[r]+((w&65535)^32768)-32768)&0xffffffff
            self.r[t]=((self.get(a,1)^128)-128)&0xffffffff
        elif op==14:self.r[t]=self.r[r]^(w&65535)
        elif op==0 and w&63==4:self.r[w>>11&31]=(self.r[t]<<(self.r[r]&31))&0xffffffff
        elif op==0 and w&63==39:self.r[w>>11&31]=~(self.r[r]|self.r[t])&0xffffffff
        elif w>>21==0x230 and w&63==13:self.f[w>>6&31]=int(floating(self.f[w>>11&31]))&0xffffffff
        else:super().execute(w)
    def record_call(self,target):
        self.calls.append(target)
        self.observed.append((target,None if target==RANDOM else self.r[4]))
    def hook(self,target):
        self.r[2]={LOOKUP:self.record,EVENT:123,RANDOM:0,VIEW:77}[target]
        self.f[0]=bits(self.sample)
        if target==RANDOM:self.r[4:8]=[0xabcd]*4

def replay(words,pool):
    seen=set()
    weights=[(),(0,0),(0,1,3),(1,0,3),(2,2,0,4)]
    for j,(q,k,sample) in enumerate(itertools.product(range(25,47),range(5),(0.,.25,.5,.75,1.))):
        mem={i:0xcd for i in range(STACK-512,STACK+128)}
        mem.update(enumerate(pool,0x8009f500))
        def put(addr,fmt,*vals):mem.update(enumerate(struct.pack('>'+fmt,*vals),addr))
        index=0x18003 if q in (27,43) else k+6
        arg=len(weights[k]) if q==34 else k%4
        put(0x21008,'i',arg)
        for i,v in enumerate(weights[k]):put(0x2100c+i*4,'i',v)
        put(0x800d2e4c,'I',0x22000)
        put(0x22000,'BB',0x80,5)
        put(0x23000,'HH',k<<12,0xff12)
        count=(-1,0,1,3,4)[k]
        put(0x8008fd8c,'b',count)
        put(0x80087270,'4b',1,10,-1,4)
        put(0x800d18a0,'H',4)
        for addr,fmt,v in [(0x800be9f0,'i',-3),(0x800be9f8,'i',45),(0x800be3df,'b',-4),
                           (0x800be3e0,'B',254),(0x8008fd90,'b',-7),(0x800e0bb1,'b',-8),
                           (0x8008fdbc,'H',k*16),(0x800be930+2*arg,'H',65530),
                           (0x800be918+6*arg,'H',50000),(0x800e0b94,'B',k),
                           (0x800e9d00,'I',2),(0x800d3840,'i',k),(0x800d2e40,'B',253)]:
            put(addr,fmt,v)
        vm=Query(words,mem,(index,q,0x21000,0),entry=ENTRY,phase=j%2*8)
        vm.record=0 if q==43 and k==0 else 0x23000
        vm.observed=[]
        vm.sample=sample
        vm.run()
        seen.update(vm.visits)
        mask=sum(1<<i for i in range(count) if i not in (1,2))
        expected={26:(0x580&(1<<index))>>(8*(index//8)),27:0xff12,28:-3,29:mask,30:123,
                  31:45,32:-4,33:254,35:-7,36:-8,37:k*16&16,38:count,39:65530,40:50000,
                  41:k==2,42:arg&2,43:k in (1,4),44:77,45:253}.get(q,0)
        if q==34:
            w=weights[k]
            limit=int(sample*sum(w))
            expected=next((i for i,t in enumerate(itertools.accumulate(w)) if w[i] and t>=limit),len(w)-1)
        calls={27:(LOOKUP,0xffff8003),43:(LOOKUP,0xffff8003),30:(EVENT,arg),
               34:(RANDOM,None),44:(VIEW,arg if k==3 else 0)}
        assert vm.observed==([calls[q]] if q in calls else []),(q,k,vm.observed)
        assert vm.r[2]==expected&0xffffffff,(q,k,sample,vm.r[2],expected)
    return seen,j+1


from pathlib import Path
import subprocess,tempfile,unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]

class ScriptQueryTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22cf68)[0],ENTRY)
        seen,n=replay(struct.unpack_from('>182I',rom,0xcd2bc),rom[0x243fc0:0x244010])
        self.assertEqual(n,550)
        self.assertEqual({i for i in range(182) if ENTRY+4*i not in seen},{107})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_CCD00.c').read_text()
        # Compile only the callback exercised by this harness.
        src=src.replace('s32 func_1509F850(', 'static inline s32 func_1509F850(')
        harness=r'''
u8 flags[2]={0,4}, *D_800D2E4C=flags;
s32 D_800BE9F0,D_800BE9F8,D_800E9D00,D_800D3840;
s8 D_8008FD8C=4,D_80087270[4]={0,10,0,0},D_800BE3DF,D_8008FD90,D_800E0BB1;
u8 D_800BE3E0,D_800E0B94,D_800D2E40;
u16 D_800D18A0=4,D_8008FDBC,D_800BE930[4],D_800BE918[4][3];
static struct249 rec;
static int calls;
static float sample;
struct249 *func_1509B704(s16 i){return i==-1 ? &rec : 0;}
s32 func_151E5F64(s32 x){return x+7;}
f32 func_150ADA68(void){calls++;return sample;}
s32 func_1517EFAC(s32 v){return v+1;}
static int run(void){
    s32 a[]={0,0,3,0,1,3};
    if(func_1509FE0C(10,26,a)!=4 || func_1509FE0C(0,29,a)!=9)return 42;
    if(func_1509FE0C(0,34,a)!=1)return 42;
    sample=.25f;
    if(func_1509FE0C(0,34,a)!=1)return 42;
    sample=.5f;
    if(func_1509FE0C(0,34,a)!=2)return 42;
    if(func_1509FE0C(0,43,a) || !func_1509FE0C(65535,43,a))return 42;
    rec.unk0=0x2000;
    if(func_1509FE0C(65535,43,a))return 42;
    D_800D3840=3;
    if(func_1509FE0C(0,44,a)!=4)return 42;
    a[2]=0;
    if(func_1509FE0C(0,34,a)!=-1 || calls!=4)return 42;
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'query'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-mstackrealign','-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(src,opt),0)
            for old,new in [('>= threshold','> threshold'),('!= 10','!= 9'),('== 3 ?','== 4 ?'),('0x2000','0x4000')]:
                self.assertIn(old,src)
                self.assertEqual(run(src.replace(old,new),'-O2'),42)
