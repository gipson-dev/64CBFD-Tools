'''Multiline window rendering, command limits and per-line draw arguments.'''
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, WINDOW, REQUEST, TEXT, LIST = 0x1516C934, 0x22000, 0x23000, 0x24000, 0x25000
MEASURE, DRAW = 0x150428D4, 0x150417AC
LINES = (b'', b'\n\nA\n\nBC', b'abc\n', b'\n\n', b'\x81B', b'x'*79)
FLAGS = (0, 4, 0x20000, 0x20004, 0x40000, 0x60004)

class WindowOracle(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def hook(self,target):
        assert target in (MEASURE,DRAW)
        a,b,c,d=self.r[4:8]
        ptr=a if target==MEASURE else d
        line=bytes(self.memory[ptr+j] for j in range(80)).split(b'\0')[0]
        n=len(line)
        result=0
        if target==MEASURE:
            for addr,value in zip((b,c,d),(2*n+1,3,8+n)):
                self.put(addr,value,4)
            self.line=line
        else:
            assert self.line==line and a==LIST+8+16*len(self.trace)
            args=self.arguments(11)
            assert args[10]==n
            self.trace.append((b,c,*args[4:],*line))
            result=a+16
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.f[:20]=[0xDEADBEEF]*20
        self.r[2]=result

def cases():
    for text in LINES:
        for flags in FLAGS:
            for limit in (0,1,3,100):
                yield text,flags,limit

def replay(words,rom):
    seen,records=set(),[]
    for i,(text,flags,limit) in enumerate(cases()):
        memory={a:0xCD for a in range(STACK-512,STACK+128)}
        memory.update(enumerate(text+b'\0',TEXT))
        for addr,n in [(WINDOW,88),(REQUEST,4),(LIST,32),(0x800BE9C0,16),(0x800BEBA4,4)]:
            memory.update(dict.fromkeys(range(addr,addr+n),0))
        vm=WindowOracle(words,memory,(LIST,WINDOW,0x12340031,0x23450042),entry=ENTRY,phase=i%2*8)
        for addr,value in [(WINDOW+16,REQUEST),(REQUEST,flags),(WINDOW+36,TEXT),
                           (0x800BE9C8+4*(i%2),LIST),(0x800BEBA4,limit),
                           (vm.r[29]+16,0x34560053),(vm.r[29]+20,0x45670064)]:
            vm.put(addr,value,4)
        vm.put(0x800BE9C0,i%2,1)
        for j,v in [(48,20.5),(52,10.25),(80,60.0),(84,42.0)]:
            vm.put(WINDOW+j,int.from_bytes(struct.pack('>f',v),'big'),4)
        vm.trace=[]
        vm.run()
        seen.update(vm.visits)
        assert bytes(vm.memory[LIST+k] for k in range(8))==bytes.fromhex('de000000800859a0')
        lines=text.lstrip(b'\n').split(b'\n')
        count=min(len(lines),(limit+1)//2)
        assert vm.calls==[MEASURE,DRAW]*count
        assert vm.r[2]==(LIST if count<len(lines) else LIST+8+16*count)
        records.append((vm.r[2]-LIST,vm.trace))
    return seen,records

import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class MultilineWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        assert struct.unpack_from('>I',rom,0x199D0C)[0]==0x0D45B24D
        cls.seen,cls.records=replay(struct.unpack_from('>201I',rom,0x199DE4),rom)

    def test_guest(self):
        self.assertEqual(self.seen,set(range(ENTRY,ENTRY+804,4)))

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_197C20.c').read_text()
        start=src.rindex('typedef struct {',0,src.index('} TextDrawWindow;'))
        end=src.index('\n}',src.index('Gfx *func_1516C934('))+2
        body=src[start:end]
        words=[]
        for (text,flags,limit),(distance,trace) in zip(cases(),self.records):
            words.extend([flags,limit,*text,0,distance,len(trace)])
            for draw in trace:
                words.extend(draw)
        header='''
typedef unsigned char u8;
typedef int s32;
typedef float f32;
typedef struct { unsigned a,b; } Gfx;
typedef struct { struct { unsigned flags; } source; } TextRequest;
#define gSPDisplayList(p,l) do { Gfx *g=(p); g->a=0xde000000; g->b=(unsigned)(l); } while(0)
void func_150428D4(u8 *,int *,int *,int *);
static const unsigned expected[]={'''+','.join(map(str,words))+'''};
'''
        harness=r'''
Gfx D_800859A0[1], commands[128], *D_800BE9C8[2];
u8 D_800BE9C0;
s32 D_800BEBA4;
static unsigned cursor,remaining,measured,bad;
static unsigned bits(float f) { union {float f;unsigned u;} v={f};return v.u; }
static void check(unsigned x) {
    if(cursor>=sizeof(expected)/4 || expected[cursor++]!=x)bad=1;
}
void func_150428D4(u8 *p,int *w,int *s,int *h) {
    int n=0;
    while(n<80 && p[n])n++;
    *w=2*n+1;*s=3;*h=8+n;
    if(measured++)bad=1;
}
Gfx *func_150417AC(Gfx *g,float x,float y,u8 *p,u8 r,u8 b,u8 c,u8 a,float sx,float sy,int n) {
    if(!remaining || measured!=1 || n<0 || n>79){bad=1;return g;}
    remaining--;measured=0;
    check(bits(x));check(bits(y));check(r);check(b);check(c);check(a);
    check(bits(sx));check(bits(sy));check(n);
    for(int i=0;i<n;i++)check(p[i]);
    if(p[n])bad=1;
    return g+2;
}
static int run(void) {
    for(int i=0;i<144;i++){
        u8 text[80]; TextDrawWindow w={0}; TextRequest request;
        request.source.flags=expected[cursor++];
        D_800BEBA4=expected[cursor++];D_800BE9C0=i&1;
        D_800BE9C8[i&1]=commands;D_800BE9C8[1-(i&1)]=commands+32;
        int j=0;
        do {text[j++]=expected[cursor++];}while(text[j-1]);
        int distance=expected[cursor++];remaining=expected[cursor++];
        w.request=&request;w.text=text;w.x=60;w.y=42;w.halfWidth=20.5f;w.halfHeight=10.25f;
        commands[0].a=commands[0].b=0;
        Gfx *out=func_1516C934(commands,&w,49,66,83,100);
        if(bad || remaining || measured || (out-commands)*8!=distance ||
           commands[0].a!=0xde000000 || commands[0].b!=(unsigned)D_800859A0)return 42;
    }
    return cursor==sizeof(expected)/4?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'window'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [(' > D_800BEBA4',' >= D_800BEBA4'),('y += spacing','y -= spacing'),
                            ('0x20000','0x800'),('0x40000','0x1000'),('return start','return start + 1')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
