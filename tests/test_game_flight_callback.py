"""Replay the timed flight callback, including inherited normalization outputs."""
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, ACTOR, CHILD = 0x150DE7C0, 0x22000, 0x25000
RNG, POINT, UNIT, DRAW, SPAWN, COPY = 0x150ADA20, 0x1514470C, 0x15145128, 0x150ADA68, 0x1513D2F0, 0x10022EC0

def bits(x):
    return int.from_bytes(struct.pack('>f', x), 'big')

def case(i):
    return ((0, 1, 2, -32768, 32767, -4, 0, -1)[i%8],
            (1, 1, 1, 1, -1, 0, 3, 1)[i%8], (i//8)%2, (i//16)%2,
            [(3,0,4),(0,4,0),(0,0,0),(-3,0,-4)][(i//32)%4])

class Flight(AreaOracle):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            self.hi = self.r[word >> 21 & 31] % self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.hi
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        i = self.index
        timer, tick, kind, success, delta = case(i)
        a, b, c, d = self.r[4:8]
        result = sample = 0
        def read(addr, n):
            return bytes(self.memory[addr+k] for k in range(n))
        if target == RNG:
            result = kind if len(self.calls)==1 else (0xABCDE124+i*317)&0xFFFFFFFF
        elif target == POINT:
            second = self.calls.count(POINT)-1
            assert a == 0x30000+second*64
            for k, x in enumerate(delta):
                self.put(b+4*k,bits(10+k+second*x),4)
        elif target == UNIT:
            xyz = struct.unpack('>3f',read(a,12))
            horizontal = self.calls.count(UNIT)==2
            assert xyz == (delta if not horizontal else (delta[0],0,delta[2]))
            assert (a==b and c==d==0) if horizontal else (a!=b and c and d)
            length = sum(x*x for x in xyz)**0.5
            if length:
                result = 1
                if c: self.put(c,bits(length),4)
                if d: self.put(d,bits(1/length),4)
                for k,x in enumerate(xyz):
                    self.put(b+4*k,bits(x/length),4)
        elif target == DRAW:
            sample = (i%5)*0.25
        elif target == SPAWN:
            assert tuple(self.arguments(12))[1:] == (0x800A4AA0,40,0,0,38,0,3,255,40,i&255,255-i)
            self.request = read(a,88)
            assert self.request[0]==190+kind and self.request[28:40]==struct.pack('>3f',10,11,12)
            result = CHILD if success else 0
        else:
            assert target == COPY and a==CHILD+0x110 and c==40 and success
            self.payload = read(b,c)
            result = a
        for reg in (*range(1,16),24,25):
            self.r[reg] = 0xBAD00000+reg
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2], self.f[0] = result, bits(sample)

def replay(words,rom):
    seen,records = set(), []
    for i in range(128):
        timer,tick,kind,success,delta = case(i)
        memory = dict.fromkeys(range(STACK-512,STACK+128),0xA5)
        memory.update(dict.fromkeys(range(ACTOR,ACTOR+64),0))
        for addr,n in [(0x800A0D00,8),(0x800A0D58,8),(0x800A5480,12)]:
            p = addr-0x8008A4C0+0x22EF80
            memory.update(enumerate(rom[p:p+n],addr))
        memory.update(enumerate(struct.pack('>i',tick),0x800BE9E4))
        memory.update(enumerate(struct.pack('>h2xII',timer,0x30000,0x30040),ACTOR+40))
        memory[ACTOR+12],memory[ACTOR+1]=i,255-i
        vm=Flight(words,memory,(ACTOR,0,0,0),entry=ENTRY,phase=i%2*8)
        vm.index,vm.request,vm.payload=i,None,None
        for k in range(64):
            vm.put(vm.r[29]-256+4*k,bits(k+0.25),4)
        vm.run()
        seen.update(vm.visits)
        expired = (timer-tick)&0x8000
        assert vm.calls == ([RNG,POINT,POINT,UNIT,DRAW,UNIT,DRAW,SPAWN]+[COPY]*success+[RNG] if expired else [])
        expected = 200+((0xABCDE124+i*317)&0xFFFFFFFF)%201 if expired else (timer-tick)&65535
        assert vm.get(ACTOR+40,2)==expected
        records.append((expected,vm.request,vm.payload))
    return seen, records


import unittest
import tempfile
import subprocess
from tools.tests.test_game_projected_packet_draw import native_command


class FlightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        assert struct.unpack_from('>I',rom,0x22F120)[0] == ENTRY
        cls.seen, cls.records = replay(struct.unpack_from('>195I',rom,0x10BC70),rom)

    def test_guest(self):
        self.assertEqual(self.seen,set(range(ENTRY,ENTRY+780,4)))
        self.assertEqual(sum(bool(r[2]) for r in self.records),40)

    def test_native(self):
        src = (ROOT/'conker/src/game/generated_10B7D0.c').read_text()
        start = src.index('typedef struct { f32 x, y, z; } FlightVector;')
        body = src[start:src.index('\n}',src.index('void func_150DE7C0('))+2]
        header = '#include <ultra64.h>\ns32 D_800BE9E4;\nvoid *memcpy(void *,const void *,u32);\n'
        expected = bytearray()
        for timer,request,payload in self.records:
            expected.extend(struct.pack('<H',timer))
            if request:
                offset = 0
                for size in [1,1,2,2,-2,4,4]+[1]*4+[4]*12+[1]*4+[4,1,-3,4,2,2]:
                    if size>0:
                        expected.extend(request[offset:offset+size][::-1])
                    offset+=abs(size)
                assert offset==88
            if payload:
                expected.extend(struct.pack('<10I',*struct.unpack('>10I',payload)))
        header+='static const u8 expected[] = {'+','.join(map(str,expected))+'};\n'
        harness = r"""
FlightModes D_800A0D00={{190,191}};
FlightVector D_800A5480;
u8 D_800A4AA0[1];
f32 D_800A0D58=0.18f, D_800A0D5C=706;
static u8 child[0x138];
static int i, draws, rng, points, units, creates, bad;
static u32 cursor;
static int delta[][3]={{3,0,4},{0,4,0},{0,0,0},{-3,0,-4}};
static void compare(const u8 *data,int size) {
    int k;
    for (k=0;k<size;k++) {
        if (size==88 && (k==6 || k==7 || (k>=77 && k<=79))) continue;
        if(cursor>=sizeof(expected) || expected[cursor++]!=data[k]) bad=1;
    }
}
void *memcpy(void *dst,const void *src,u32 len) {
    u32 k;
    for(k=0;k<len;k++) ((u8 *)dst)[k]=((const u8 *)src)[k];
    return dst;
}
s32 func_150ADA20(void) {return rng++ ? 0xABCDE124u+i*317 : (u32)(i/8%2);}
f32 func_150ADA68(void) {draws++;return (i%5)*0.25f;}
void func_1514470C(void *p, void *out) {
    FlightVector *v=out;
    if ((u32)p!=0x30000u+64*points) bad=1;
    v->x=10+delta[i/32][0]*points;
    v->y=11+delta[i/32][1]*points;
    v->z=12+delta[i/32][2]*points++;
}
s32 func_15145128(FlightVector *v, FlightVector *out, f32 *len, f32 *inv) {
    f32 mag=v->x!=0 ? 5 : v->y!=0 ? 4 : 0;
    units++;
    if (!mag) {
        /* Model the guest's inherited words explicitly for the no-write case. */
        if (len) {
            out->x=44.25f;out->y=45.25f;out->z=46.25f;*len=56.25f;
        }
        return 0;
    }
    if (len) *len=mag;
    if (inv) *inv=1/mag;
    out->x=v->x/mag;out->y=v->y/mag;out->z=v->z/mag;
    return 1;
}
static FlightRequest saved;
void *func_1513D2F0(void *p,s32 table,u8 kind,u8 mode,u8 a,u8 b,u8 c,s32 d,s32 e,s32 f,u8 ch,s32 ctx) {
    if (table!=(s32)D_800A4AA0 || kind!=40 || mode || a || b!=38 || c || d!=3 || e!=255 ||
        f!=40 || ch!=i || ctx!=255-i || draws!=2 || points!=2 || units!=2 || rng!=1) bad=1;
    saved=*(FlightRequest *)p;
    creates++;
    return i&16 ? child : 0;
}
static int run(void) {
    static const s16 timers[]={0,1,2,-32768,32767,-4,0,-1};
    static const s32 ticks[]={1,1,1,1,-1,0,3,1};
    struct { u8 head[40]; FlightEmitter state; } actor;
    for(i=0;i<128;i++){
        draws=rng=points=units=creates=0;
        actor.head[1]=255-i;actor.head[12]=i;
        actor.state.timer=timers[i%8];D_800BE9E4=ticks[i%8];
        actor.state.start=(void *)0x30000;actor.state.end=(void *)0x30040;
        func_150DE7C0((u8 *)&actor);
        compare((u8 *)&actor.state.timer,2);
        if (creates) {
            compare((u8 *)&saved,88);
            if (i&16) compare(child+0x110,40);
        }
        if (bad || creates>1 || rng!=creates*2 || draws!=creates*2) return 42;
    }
    return cursor==sizeof(expected)?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td)/'flight'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('0xBF','0xBE'),('30.0f','31.0f'),('201u','200u'),
                            ('0x3B03','0x3B02'),('0x065C0000','0x06580000'),('= 300;', '= 301;')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
