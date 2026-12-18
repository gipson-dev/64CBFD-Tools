import itertools
from tools.tests.test_game_script_query import Query, STACK

ENTRY=0x1510D404
FREE, TRANSFER, ERROR=0x10004074,0x10006240,0x150AD770
FIRST,LAST,PAUSE,GRACE,CURRENT=0x800D9F58,0x800D9F5C,0x800D9F60,0x800DBDBA,0x800DBDBC
STATE,SLOTS,MODE,FAULT=0x800BC448,0x800B0E58,0x8003809C,0x8003C8E0

class ResourceFault(Exception):
    pass

class Cleanup(Query):
    def record_call(self,target):
        self.calls.append(target)
        self.trace.append((target,self.get(CURRENT,4),*self.r[4:4+{FREE:1,TRANSFER:3,ERROR:0}[target]]))

    def hook(self,target):
        if target==ERROR:
            raise ResourceFault()
        if target==TRANSFER and self.mutate:
            self.memory[STATE+(self.r[5]-0x22000)//16]=0x43
        if target==FREE and self.mutate:
            self.memory.update(enumerate((0x1e52).to_bytes(4,'big'),LAST))
        self.r[2:16]=[0xdeadbeef]*14
        self.r[24:26]=[0xdeadbeef]*2

def replay(words):
    seen=set()
    states=(0,1,2,3,4,63,64,65,127,128,255)
    cases=[(2,3,(x,y)) for x,y in itertools.product(states,repeat=2)]
    cases.extend([(0,0,(1,)),(0x1e52,0x1e52,(65,)),(1,0,()),(0,-1,()),(-1,0,()),(0,0x1e53,())])
    for j,((first,last,values),grace,pause,mutate) in enumerate(itertools.product(cases,(0,1,255),(0,1),(False,True))):
        mem={i:0xcd for i in range(STACK-512,STACK+128)}
        def put(a,v,n=4):
            mem.update(enumerate((v%2**(8*n)).to_bytes(n,'big'),a))
        put(FIRST,first)
        put(LAST,last)
        put(PAUSE,pause,1)
        put(GRACE,grace,1)
        put(CURRENT,12)
        put(FAULT,0)
        put(MODE,17)
        for i,v in enumerate(values,first):
            ptr=0x22000+16*i
            put(STATE+i,v,1)
            put(SLOTS+4*i,ptr)
            put(ptr,ptr+0x40000)
            put(ptr+4,12)
        vm=Cleanup(words,mem,(0,0,0,0),entry=ENTRY,phase=j%2*8)
        vm.trace=[]
        vm.mutate=mutate
        fault=False
        try:vm.run()
        except ResourceFault:fault=True
        seen.update(vm.visits)
        trace=[]
        if last!=-1 and (grace or not pause):
            put(GRACE,max(0,grace-1),1)
            put(FIRST,65535)
            put(LAST,-1)
            if first<0 or last>=0x1e53:
                trace.append((ERROR,12))
                put(FAULT,0x0c000046)
            else:
                current=0xffffffff
                pending=[]
                for i,v in enumerate(values,first):
                    ptr=0x22000+16*i
                    if v==1:
                        current=i
                        trace.append((FREE,i,ptr))
                        put(SLOTS+4*i,-1)
                        put(STATE+i,0,1)
                    elif v in (2,3) or v>=128:
                        put(STATE+i,v-1,1)
                        pending.append(i)
                    elif v&64:
                        trace.extend([(TRANSFER,current,ptr+0x4000c,ptr,17),(FREE,current,ptr+0x40000)])
                        put(STATE+i,3 if mutate else v-64,1)
                        pending.append(i)
                if pending:
                    put(FIRST,min(pending))
                    put(LAST,max(pending))
                if mutate and trace:put(LAST,0x1e52)
                put(CURRENT,-2)
        assert fault==bool(trace and trace[0][0]==ERROR)
        assert vm.trace==trace,(j,vm.trace,trace)
        diff=[(hex(a),v,vm.memory.get(a)) for a,v in mem.items() if not STACK-512<=a<STACK+128 and vm.memory.get(a)!=v]
        assert not diff,(j,values,diff)
    return seen,j+1


from pathlib import Path
import subprocess,tempfile,unittest,struct
from tools.tests.test_game_projected_packet_draw import native_command
ROOT=Path(__file__).resolve().parents[2]

class ResourceCleanupTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        seen,n=replay(struct.unpack_from('>129I',rom,0x13a8b4))
        self.assertEqual(n,1524)
        self.assertEqual(seen,set(range(ENTRY,ENTRY+516,4)))

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_139FC0.c').read_text()
        start=src.index('void func_1510D404(void) {')
        src=src[:src.index('/* Step the active player')]+src[start:src.index('void func_1510D608(',start)]
        harness=r'''
s8 D_800BC448[0x1e53];
u32 D_800B0E58[0x1e53];
u8 D_800DBDBA,D_800D9F60;
s32 D_800D9F58,D_800D9F5C,D_800DBDBC,D_8003C8E0;
u32 D_8003809C=17;
static u32 entry[2],data[4];
static int freed,transferred,bad;
void func_150AD770(void){bad=1;}
void func_10004074(void *p){
    if(D_800DBDBC!=1 || (freed==0?p!=entry:p!=data))bad=1;
    freed++;
}
s32 func_10006240(void *p,void *q,u32 mode){
    if(p!=data+3 || q!=entry || mode!=17 || freed!=1)bad=1;
    transferred++;
    D_800BC448[3]=0x43;
    return 0;
}
static int run(void){
    D_800D9F58=1;
    D_800D9F5C=3;
    D_800D9F60=1;
    D_800BC448[1]=1;
    D_800BC448[2]=3;
    D_800BC448[3]=0x41;
    entry[0]=(u32)data;
    entry[1]=12;
    D_800B0E58[1]=D_800B0E58[3]=(u32)entry;
    func_1510D404();
    if(freed || transferred || D_800D9F58!=1)return 42;
    D_800DBDBA=1;
    func_1510D404();
    if(bad || freed!=2 || transferred!=1 || D_800DBDBA || D_800DBDBC!=-2)return 42;
    if(D_800D9F58!=2 || D_800D9F5C!=3 || D_800B0E58[1]!=0xffffffffU)return 42;
    if(D_800BC448[1] || D_800BC448[2]!=2 || D_800BC448[3]!=3)return 42;
    D_800D9F60=0;
    D_800D9F58=D_800D9F5C=0x1e52;
    D_800BC448[0x1e52]=4;
    func_1510D404();
    if(bad || D_800D9F58!=65535 || D_800D9F5C!=-1)return 42;
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'cleanup'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-mstackrealign','-x','c','-','-o',exe],
                               input=code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(src,opt),0)
            for old,new in [('state < 4','state <= 4'),('last >= 0x1E53','last >= 0x1E52'),
                            ('~0x40','~0x41'),('temporary + offset','temporary + 0 * offset')]:
                self.assertIn(old,src)
                self.assertEqual(run(src.replace(old,new),'-O2'),42)
