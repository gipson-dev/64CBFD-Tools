import itertools,struct
from tools.tests.test_game_script_query import Query,STACK,LOOKUP

ENTRY=0x1509f850
ZERO,CLOCK,EXIT,SET,MODE,POINT,EVENT,PLAYER,OPEN,CLOSE,PRINT=(
    0x100226f0,0x10024770,0x150ae280,0x1509b5ac,0x1501c730,0x15172e7c,
    0x151e53e8,0x1517ee40,0x151e8214,0x151e4dc4,0x15042e3c)
ARITY={LOOKUP:1,ZERO:2,CLOCK:0,EXIT:0,SET:2,MODE:5,POINT:3,EVENT:1,PLAYER:6,OPEN:0,CLOSE:0,PRINT:2}
MASK=0xffffffff

class Actions(Query):
    def record_call(self,target):
        self.calls.append(target)
        n=ARITY[target]
        args=self.r[4:4+min(4,n)]+[self.get(self.r[29]+4*i,4) for i in range(4,n)]
        self.trace.append((target,*args))

    def hook(self,target):
        if target==ZERO:
            start,size=self.r[4:6]
            assert (start,size)==(0x23010,5)
            for a in range(start,start+size):self.memory[a]=0
        self.r[2]=self.record if target==LOOKUP else 0xabc00000+len(self.trace)
        self.r[3:16]=[0xcccccccc]*13
        self.r[24:26]=[0xcccccccc]*2

def replay(words,pool):
    seen=set()
    for j,(cmd,k,flags) in enumerate(itertools.product(range(25),range(8),range(8))):
        mem={i:0xcd for i in range(STACK-512,STACK+128)}
        mem.update(enumerate(pool,0x8009f4a0))
        def put(a,v,n=4):
            mem.update(enumerate((v&((1<<(8*n))-1)).to_bytes(n,'big'),a))
        idx=8+k
        x=(0,1,2,7,8,15,16,31)[k] if cmd in (15,16) else (0,1,-1,128,255,256,-256,0x1234)[k]
        y=0 if flags&1 else idx
        for i,v in enumerate((x,y,3,4,5)):put(0x21008+i*4,v)
        count=(flags%4)-1
        for a,v in [(0x800d2e4c,0x22000),(0x800d2f58,99),(0x800d2e48,idx if flags&2 else 0),
                    (0x800d3840,4 if flags&2 else 3),(0x80082fa0,count),(0x800d3000,1),(0x800d3004,2),
                    (0x800e9d00,0x102),(0x800d2120,0x55555555),(0x800d2124,0xaaaaaaaa),(0x800be9f4,123)]:
            put(a,v)
        for a in [0x800d2e43,0x800d2e44,0x800d2e69,0x800dde38,0x800be3df,0x800be3e0]:put(a,99,1)
        put(0x80087411,flags&1,1)
        for a in [0x22001,0x800d2e60,0x800d2e61]:put(a,0x57,1)
        put(0x23000,123,2)
        put(0x23006,5,2)
        put(0x2300a,16,2)
        for a in range(0x2300f,0x23016):put(a,255,1)
        vm=Actions(words,mem,(idx,cmd,0x21000,0),entry=ENTRY,phase=j%2*8)
        vm.record=0 if flags&4 else 0x23000
        vm.trace=[]
        vm.run()
        seen.update(vm.visits)
        ret=0
        calls=[]
        if cmd==1 and flags&1:put(0x80087411,0,1)
        elif cmd in (1,2,3,4,5,11):
            calls.append((LOOKUP,idx))
            if cmd in (1,2,11):
                put(0x22001,(7&(1<<k)) if cmd==2 else 0x57|(1<<k),1)
                put(0x800d2f58,1)
                put(0x800d2e43,1,1)
            if vm.record:
                if cmd==5:
                    calls.append((ZERO,0x23010,5))
                    put(0x23010,0,5)
                else:
                    put(0x23000,123|(0x4000 if cmd==4 else 0x8000),2)
                    if cmd==11:calls.extend([(EVENT,0),(EXIT,)])
                    elif cmd in (1,3) and flags&2:calls.append((EXIT,))
                    else:ret=1
        elif cmd==6:calls.append((SET,idx,0))
        elif cmd==7 and flags&2:calls.append((MODE,2,x&MASK,y,0,0))
        elif cmd==8 and flags&2:calls.append((POINT,0x800cc2d0,x&4095,y))
        elif cmd==9:
            put(0x800d2e69,1,1)
            bit=1<<(y%8)
            put(0x800d2e60+y//8,0x57|bit if x else 7&bit,1)
            put(0x800d2e43,1,1)
        elif cmd==10:calls.append((EVENT,x&MASK))
        elif cmd==12:
            calls=[(CLOCK,)]*(1 if x<0 else 2)
            put(0x800d3000,0xabc00000+len(calls))
            if x<0:put(0x800d3004,0xabc00001)
        elif cmd==13:put(0x800dde38,1,1)
        elif cmd==14:put(0x800e9d00,0x102|x)
        elif cmd in (15,16):
            v=0xaaaaaaaa if y else 0x55555555
            put(0x800d2124 if y else 0x800d2120,v&~(1<<x) if cmd==15 else v|(1<<x))
        elif cmd==17:calls.append((PLAYER,0,0,0,0,1,0))
        elif cmd==18:calls=[(PLAYER,x&MASK,y,3,4,5,i) for i in range(count+1)]
        elif cmd==19:
            put(0x800be3df,x,1)
            put(0x800be3e0,y,1)
            put(0x800be9f4,(x+128)%256-128)
        elif cmd==20:calls.append((OPEN,))
        elif cmd==21:calls.append((CLOSE,))
        elif cmd==22:calls.append((PRINT,0x8009f4a0,x&MASK))
        elif cmd==23:put(0x800d2e44,int(bool(x)),1)
        assert (vm.trace,vm.r[2])==(calls,ret),(cmd,k,flags,vm.trace,calls,vm.r[2],ret)
        diff=[(hex(a),v,vm.memory.get(a)) for a,v in mem.items() if not STACK-512<=a<STACK+128 and vm.memory.get(a)!=v]
        assert not diff,(cmd,k,flags,diff)
    return seen,j+1


from pathlib import Path
import subprocess,tempfile,unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT=Path(__file__).resolve().parents[2]

class ScriptActionTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22cfa4)[0],ENTRY)
        seen,n=replay(struct.unpack_from('>367I',rom,0xccd00),rom[0x243f60:0x243fc0])
        self.assertEqual(n,1600)
        # Branch-likely at 251 jumps directly to 264 after loading args[2].
        self.assertEqual({i for i in range(367) if ENTRY+4*i not in seen},{263})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_CCD00.c').read_text()
        # Compile only the callback exercised by this harness.
        src=src.replace('s32 func_1509FE0C(', 'static inline s32 func_1509FE0C(')
        harness=r'''
u8 flags[4], *D_800D2E4C=flags, D_80087410[2],D_800D2E43,D_800D2E44,D_800D2E69,D_800D2E60[4],D_800DDE38,D_800BE3E0;
s8 D_800BE3DF;
s32 D_800E9D00,D_800D3840,D_800D2F58,D_800D2E48,D_80082FA0,D_800BE9F4;
u32 D_800D3000,D_800D3004,D_800D2120,D_800D2124;
struct127 D_800CC2D0[1];
static struct249 rec;
static int calls, loops, bad;
struct249 *func_1509B704(s16 i){return i==9?&rec:0;}
struct248 *func_1509B5AC(s32 i,s32 j){return 0;}
void func_150AE280(void){calls++;}
void func_1501C730(s32 a,s32 b,s32 c,s32 d,s32 e){}
void func_15172E7C(struct127 *p,s32 a,s32 b){}
void func_151E53E8(s32 a){}
void func_151E8214(void){}
void func_151E4DC4(void){}
void func_1517EE40(s32 a,s32 b,s32 c,s32 d,s8 e,s32 i){if(i!=loops++ || e!=-2)bad=1;}
void func_15042E3C(s32 a,...){}
void bzero(void *p,int n){while(n--) *((u8*)p+n)=0;}
u32 osGetCount(void){return ++calls;}
static int run(void){
    s32 a[7]={0,0,-1,9,3,4,-2};
    flags[1]=255;
    if(func_1509F850(9,2,a)!=1 || flags[1]!=2 || rec.unk0!=0x8000)return 42;
    D_80087410[1]=1;
    if(func_1509F850(9,1,a) || D_80087410[1])return 42;
    if(func_1509F850(9,12,a) || D_800D3000!=1 || D_800D3004!=1)return 42;
    a[2]=0;
    if(func_1509F850(9,12,a) || D_800D3000!=3 || D_800D3004!=1)return 42;
    D_80082FA0=2;
    if(func_1509F850(9,18,a) || loops!=3 || bad)return 42;
    a[2]=31;
    if(func_1509F850(9,16,a) || D_800D2124!=0x80000000U)return 42;
    a[2]=255;
    if(func_1509F850(9,19,a) || D_800BE9F4!=-1)return 42;
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'actions'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-mstackrealign','-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(src,opt),0)
            for old,new in [('&= 7 &','&= 1 &'),('<= D_80082FA0','< D_80082FA0'),('args[2] < 0','args[2] <= 0'),('= D_800BE3DF;', '= (u8)D_800BE3DF;')]:
                self.assertIn(old,src)
                self.assertEqual(run(src.replace(old,new),'-O2'),42)
