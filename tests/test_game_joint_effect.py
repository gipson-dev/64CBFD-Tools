'''Compare joint-based effect submissions with the retail call sequence.'''
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.game_animation_timeline_oracle import bits

ROOT = Path(__file__).resolve().parents[2]
ENTRY, OWNER, BONES = 0x150EBEC0, 0x22000, 0x24000
TRANSFORM, CAST, OFFSET = 0x15145EA4, 0x150AC9C0, 0x15143874
INTEGER, FRACTION = 0x150ADA20, 0x150ADA68
PRIMARY, FLASH, TRAIL = 0x151C229C, 0x151602C0, 0x15102B38
TABLE = 0x800A1548

class JointOracle(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def execute(self,word):
        if word>>26==0 and word&63==27:
            self.remainder=self.r[word>>21&31]%self.r[word>>16&31]
        elif word>>26==0 and word&63==16:
            self.r[word>>11&31]=self.remainder
        else:
            super().execute(word)

    def word(self,addr,n=4):
        return int.from_bytes(bytes(self.memory[addr+j] for j in range(n)),'big')

    def vector(self,addr):
        return [self.word(addr+4*j) for j in range(3)]

    def hook(self,target):
        a,b,c,d=self.r[4:8]
        i=self.index
        result=sample=0
        self.trace.append(target)
        if target in (INTEGER,FRACTION):
            self.draw+=1
            if target==INTEGER:
                result=(0x81234567*i+0x7654321*self.draw)&0xFFFFFFFF
            else:
                sample=((i+3*self.draw)%16)/16
        elif target==TRANSFORM:
            assert d in (1,2) and c==BONES+(128 if d==2 else 64*self.word(TABLE+self.side,1))
            for j in range(d):
                assert self.word(a+4*j)==(0x800A1500+j*12 if d==2 else 0x800A1518+self.side*12)
                dest=self.word(b+4*j)
                for k,x in enumerate(((1,2,3),(9,12,15),(20.5,-8.25,2.75))[j if d==2 else 2]):
                    self.put(dest+4*k,bits(x),4)
        elif target==CAST:
            args=self.arguments(15)
            assert [self.f[12],self.f[14],*args[2:6]]==list(map(bits,(1,2,3,8,10,12)))
            assert not any([*args[6:8],*args[11:]])
            for addr,x in zip(args[8:11],(52,24,38)):
                self.put(addr,bits(x),4)
            result=i>>1&1
        elif target==OFFSET:
            self.trace.extend([a,b])
            self.put(c,bits(3.5),4)
            self.put(d,bits(-4.5),4)
        elif target==PRIMARY:
            args=self.arguments(27)
            assert args[12]==OWNER
            self.trace.extend([*self.vector(a),*self.vector(b),*args[2:12],*args[13:]])
            result=0x26000 if i&4 else 0
        elif target==FLASH:
            self.trace.extend([self.word(a),self.word(a+4,1),*self.vector(b),*self.arguments(11)[2:]])
        else:
            assert target==TRAIL
            args=self.arguments(14)
            assert a==OWNER and c==0x800A1518+12*self.side and d==0x800A1530+12*self.side
            self.trace.extend([b,self.word(args[4]),self.word(args[4]+4),*args[5:8],*self.vector(args[8]),*args[9:]])
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.f[:20]=[0xDEADBEEF]*20
        self.r[2],self.f[0]=result,bits(sample)

def replay(words,rom):
    seen,records=set(),[]
    for i in range(67):
        memory={a:0xCC for a in range(STACK-512,STACK+128)}
        memory.update(enumerate(struct.pack('>I',0 if i==66 else BONES),OWNER+468))
        p=0x22EF80+TABLE-0x8008A4C0
        memory.update(enumerate(rom[p:p+32],TABLE))
        side=2 if i==65 else i&1
        owner=0 if i==64 else OWNER
        channel=255 if i<8 else i
        context=1 if i<8 else 0xAB000000+i
        vm=JointOracle(words,memory,(owner,side,channel,context),entry=ENTRY,phase=i%2*8)
        vm.index,vm.side,vm.draw,vm.trace=i,side,0,[]
        vm.run()
        seen.update(vm.visits)
        calls=[TRANSFORM,TRANSFORM,CAST]
        if i&2:
            calls.extend([INTEGER,FRACTION,OFFSET])
        calls.extend([FRACTION,FRACTION,INTEGER,PRIMARY,INTEGER,INTEGER,FLASH,
                      FRACTION,FRACTION,INTEGER,INTEGER,FRACTION,TRAIL])
        assert vm.calls==(calls if i<64 else [])
        assert vm.r[2]==(0x26000 if i<64 and i&4 else 0)
        records.append(vm.trace)
    return seen,records

import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class JointEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        for off in (0x9DC2C,0x9DC60):
            assert struct.unpack_from('>I',rom,off)[0]==0x0C000000|(ENTRY>>2)
        cls.words=struct.unpack_from('>325I',rom,0x119370)
        cls.seen,cls.records=replay(cls.words,rom)
        p=0x22EF80+TABLE-0x8008A4C0
        cls.values=struct.unpack_from('>7f',rom,p+4)
        assert rom[p:p+2]==bytes((2,4))

    def test_guest(self):
        self.assertEqual(set(range(ENTRY,ENTRY+1300,4))-self.seen,{ENTRY+4*133})
        self.assertEqual(self.words[131]>>16,0x1000)
        self.assertEqual(self.words[133],self.words[95])
        for j,w in enumerate(self.words):
            if w>>26 in (1,4,5,6,7,20,21,22,23):
                self.assertNotEqual(j+1+((w&65535)^32768)-32768,133)

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_119370.c').read_text()
        body=src[src.index('void func_15145EA4('):src.index('\n}',src.index('void *func_150EBEC0('))+2]
        header=r'''
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
typedef int s32;
typedef unsigned u32;
typedef float f32;
typedef struct { float unk0,unk4,unk8; } struct17;
typedef struct17 vertex;
typedef struct { u8 pad[468];u8 *unk1D4; } struct127;
typedef struct { s8 unk0,unk1; s16 unk2; s8 unk4;u8 pad; } Header;
typedef struct { int unk0,unk4,unk8; } Header2;
typedef struct {int value;} struct225;
#define NULL ((void *)0)
'''
        harness='static const unsigned expected[]={'+','.join(str(v) for row in self.records for v in row)+'};\n'
        harness+=''.join(f'f32 D_800A{0x154C+4*i:04X}={x.hex()}f;\n' for i,x in enumerate(self.values))
        harness+=r'''
struct17 D_800A1500,D_800A150C,D_800A1518[2],D_800A1530[2];
u8 D_800A1548[]={2,4};
static struct127 actor;
static u8 bones[512];
static unsigned idx,draw,cursor,bad,side;
static void check(unsigned x){
    if(cursor>=sizeof(expected)/4 || expected[cursor++]!=x)bad=1;
}
static void fl(float x){union{float f;unsigned v;}u={x};check(u.v);}
static void vec(struct17 *p){fl(p->unk0);fl(p->unk4);fl(p->unk8);}
int func_150ADA20(void){check(0x150ADA20);return idx*0x81234567u+0x7654321u*++draw;}
float func_150ADA68(void){check(0x150ADA68);return ((idx+3*++draw)%16)/16.0f;}
void func_15145EA4(struct17 **in,struct17 **out,u8 *matrix,int n){
    check(0x15145EA4);
    if(n==2){
        if(in[0]!=&D_800A1500 || in[1]!=&D_800A150C || matrix!=bones+128)bad=1;
        *out[0]=(struct17){1,2,3};*out[1]=(struct17){9,12,15};
    }else{
        if(n!=1 || in[0]!=&D_800A1518[side] || matrix!=bones+64*D_800A1548[side])bad=1;
        *out[0]=(struct17){20.5f,-8.25f,2.75f};
    }
}
int func_150AC9C0(float a,float b,float c,float d,float e,float f,int g,void *h,
                  float *x,float *y,float *z,float *m,int *n,int o,float p){
    check(0x150AC9C0);
    if(a!=1 || b!=2 || c!=3 || d!=8 || e!=10 || f!=12 || g || h || m || n || o || p)bad=1;
    *x=52;*y=24;*z=38;return idx>>1&1;
}
void func_15143874(short angle,float radius,float *dx,float *dz){
    check(0x15143874);check(angle);fl(radius);*dx=3.5f;*dz=-4.5f;
}
void *func_151C229C(void *a,vertex *b,void *c,vertex *d,u8 e,void *f,
    float g,float h,float i,float j,float k,u8 l,int m,u8 n,u8 o,u8 p,u8 q,u8 r,u8 s,
    s8 t,int u,float v,u8 w,s8 x,int y,u8 z,int ctx){
    check(0x151C229C);vec(a);vec(b);check((unsigned)c);check((unsigned)d);check(e);check((unsigned)f);
    fl(g);fl(h);fl(i);fl(j);fl(k);check(l);if(m!=(int)&actor)bad=1;
    check(n);check(o);check(p);check(q);check(r);check(s);check(t);check(u);fl(v);
    check(w);check(x);check(y);check(z);check(ctx);return idx&4?bones:NULL;
}
struct225 *func_151602C0(Header *a,Header2 *b,int c,int d,int e,int f,u8 g,u8 h,int i,u8 j,int k){
    check(0x151602C0);check((u32)(u8)a->unk0<<24|(u32)(u8)a->unk1<<16|(unsigned short)a->unk2);
    check(a->unk4);check(b->unk0);check(b->unk4);check(b->unk8);
    check(c);check(d);check(e);check(f);check(g);check(h);check(i);check(j);check(k);return NULL;
}
void *func_15102B38(struct127 *a,u8 b,struct17 *c,struct17 *d,float *e,s16 f,u8 g,
                    float h,struct17 *i,u8 j,int k,s16 l,u8 m,int n){
    check(0x15102B38);
    if(a!=&actor || c!=&D_800A1518[side] || d!=&D_800A1530[side])bad=1;
    check(b);fl(e[0]);fl(e[1]);check(f);check(g);fl(h);vec(i);
    check(j);check(k);check(l);check(m);check(n);return NULL;
}
static int run(void){
    for(idx=0;idx<67;idx++){
        draw=0;side=idx==65?2:idx&1;actor.unk1D4=idx==66?NULL:bones;
        void *v=func_150EBEC0(idx==64?NULL:&actor,side,idx<8?255:idx,idx<8?1:0xAB000000u+idx);
        if(bad || v!=(idx<64 && (idx&4)?bones:NULL))return 42;
    }
    return cursor==sizeof(expected)/4?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'joint'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('side >= 2','side >= 1'),('80.0f','70.0f'),('hit.unk8 +=','hit.unk8 -='),
                            ('% 13','% 11'),('return result;','return result ? NULL : &D_800A1500;')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
