"""Twin trail creation with independently failing allocations and inherited bytes."""
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, OWNER, PARENT = 0x150EEF80,0x22000,0x23000
DRAW, SOURCE, CREATE, COPY = 0x150ADA68,0x15083E90,0x1513D2F0,0x10022EC0
TRAIL, TIMER, RAY, LIGHT = 0x151A7950,0x15149130,0x150EFEC8,0x150F0198
def bits(x):
    return int.from_bytes(struct.pack('>f',x),'big')

class Trails(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def read(self,a,n):
        return bytes(self.memory[a+k] for k in range(n))

    def hook(self,target):
        i=self.index
        a,b,c,d=self.r[4:8]
        result=sample=0
        self.trace.append(target)
        if target==DRAW:
            sample=((i+3*self.calls.count(DRAW))%16)/16
        elif target==SOURCE:
            assert a==18
            result=0 if i&16 else 0x25100
        elif target==CREATE:
            assert tuple(self.arguments(12))[1:]==(0x800A4AA0,29,0,0,28,0,0,0,68,self.channel,self.context)
            self.trace.append(self.read(a,88))
            result=PARENT if i&1 else 0
            self.put(OWNER+59,0x39,1)
        elif target==COPY:
            assert (a,c) in [(PARENT+272,68),(0x28000,16),(0x28100,16),(0x29028,8)]
            data=self.read(b,c)
            self.trace.append((a,data))
            for k,x in enumerate(data):
                self.put(a+k,x,1)
            result=a
        elif target==TRAIL:
            j=self.calls.count(TRAIL)-1
            assert (b,c,d)==(16,self.channel,self.context)
            self.trace.append(self.read(a,80))
            result=0x26000+j*256 if i&(2<<j) else 0
        elif target==TIMER:
            assert tuple(self.arguments(9))==(300,0xFFFFFFFF,34,0xFFFFFFFF,0,32,8,self.channel,self.context)
            result=0x29000 if i&8 else 0
        elif target==RAY:
            assert tuple(self.arguments(8))==(OWNER,self.selector,255,217,160,PARENT,self.channel,self.context)
            result=0x2A000 if i&16 else 0
        else:
            assert target==LIGHT and tuple(self.arguments(7))==(70,255,130,0,PARENT,self.channel,self.context)
            result=0x2B000 if i&32 else 0
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.f[:20]=[0xDEADBEEF]*20
        self.r[2],self.f[0]=result,bits(sample)

def replay(words,rom):
    seen,records=set(),[]
    for i in range(144):
        memory={a:(a*17+i*31)&255 for a in range(STACK-512,STACK+128)}
        for addr in (PARENT+272,0x28000,0x28100,0x29028):
            memory.update(dict.fromkeys(range(addr,addr+68),0xCC))
        memory[OWNER+59]=0xA7
        for j in range(2):
            memory.update(enumerate(struct.pack('>I',0x28000+j*256),0x26060+j*256))
        for addr,n in [(0x800A1814,8),(0x800A5480,12)]:
            p=addr-0x8008A4C0+0x22EF80
            memory.update(enumerate(rom[p:p+n],addr))
        owner=OWNER if i<136 else 0
        selector=(i>>6) if i<128 else (2 if i%2 else 255)
        channel=255 if i<16 else (i*17)&255
        context=1 if i<16 else 0xAB120000+i
        vm=Trails(words,memory,(owner,selector,0xAB000000|channel,context),entry=ENTRY,phase=i%2*8)
        vm.index,vm.channel,vm.context,vm.selector=i,channel,context,selector
        vm.trace=[]
        vm.run()
        seen.update(vm.visits)
        expected=[DRAW,DRAW,SOURCE,CREATE] if i<128 else []
        ok=i<128 and i&1
        if ok:
            expected+=[COPY,TRAIL]+[COPY]*bool(i&2)+[TRAIL]+[COPY]*bool(i&4)+[TIMER]+[COPY]*bool(i&8)+[RAY,LIGHT]
        assert vm.calls==expected and vm.r[2]==(PARENT if ok else 0)
        records.append((vm.r[2],vm.trace,vm.read(PARENT+272,68)))
    return seen,records

import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class TwinTrailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        assert struct.unpack_from('>I',rom,0x11C2EC)[0]==0x0D43BBE0
        cls.seen,cls.records=replay(struct.unpack_from('>259I',rom,0x11C430),rom)

    def test_guest(self):
        self.assertEqual(self.seen,set(range(ENTRY,ENTRY+1036,4)))

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_11C2B0.c').read_text()
        start=src.index('typedef struct {\n    u8 kind, mode;',src.index('void func_150EEE00('))
        end=src.index('\n}',src.index('s32 func_150EEF80(u8 *owner'))+2
        body=src[start:end]
        # Ignore compiler padding and compare real host pointers in the hooks.
        layout={88:[1,1,2,2,-2,4,4]+[1]*4+[4]*12+[1]*4+[4,1,-3,4,2,2],
                80:[2,2,4,4,1,-3,4,1,1,1,1,4,1,1,-2]+[4]*11+[1,-3],
                68:[-4,1,-3,4,1,1,-2,4,4,1,-23]+[4]*5,
                16:[-4,1,-7,1,-3],8:[-4,4]}
        expected=[]
        for result,trace,payload in self.records:
            for entry in trace:
                if isinstance(entry,int):
                    expected.append(entry)
                    continue
                data=entry if isinstance(entry,bytes) else entry[1]
                offset=0
                for size in layout[len(data)]:
                    if size>0:
                        expected.extend(data[offset:offset+size][::-1])
                    offset+=abs(size)
                assert offset==len(data)
            expected.append(0xEEEE)
        header='#include <ultra64.h>\n#include "structs.h"\ntypedef struct {f32 x,y,z;} EffectRayVector;\n'
        harness='\nstatic u32 expected[]={'+','.join(map(str,expected))+'};\n'
        harness+=r"""
EffectRayVector D_800A5480;
u8 D_800A4AA0[4];
f32 D_800A1814=6.2831854820251465f,D_800A1818=0.949999988079071f;
static u8 owner[80],parent[384] __attribute__((aligned(8)));
static u8 trails[2][128] __attribute__((aligned(8))), links[2][16], timer[64];
static u32 i,cursor,bad,draws,count,channel,context;
static void emit(u32 x){
    if(cursor>=sizeof(expected)/4 || x!=expected[cursor])bad=1;
    cursor++;
}
static void block(const void *p,u32 a,u32 b){
    for(;a<b;a++)emit(((const u8 *)p)[a]);
}
f32 func_150ADA68(void){emit(0x150ADA68);return ((i+3* ++draws)%16)/16.0f;}
u8 *func_15083E90(u8 x){emit(0x15083E90);if(x!=18)bad=1;return i&16?0:(u8 *)0x25100;}
void *func_1513D2F0(void *p,s32 b,u8 c,u8 d,u8 e,u8 f,u8 g,s32 h,s32 j,s32 k,u8 l,s32 m){
    emit(0x1513D2F0);
    if(b!=(s32)D_800A4AA0||c!=29||d||e||f!=28||g||h||j||k!=68||l!=channel||(u32)m!=context)bad=1;
    block(p,0,6);block(p,8,77);block(p,80,88);
    owner[59]=0x39;
    return i&1?parent:0;
}
void *memcpy(void *destination,const void *p,u32 n){
    emit(0x10022EC0);
    if(n==68){
        const TwinTrailPayload *q=p;
        if(destination!=parent+272 || q->owner!=owner)bad=1;
        block(p,4,5);block(p,8,14);block(p,16,25);block(p,48,68);
    }else if(n==16){
        const TwinTrailLink *q=p;
        if(q->owner!=owner || q->parent!=parent || count<1 || count>2 || destination!=links[count-1])bad=1;
        block(p,4,5);block(p,12,13);
    }else if(n==8){
        if(destination!=timer+40 || ((const TwinTrailTimer *)p)->parent!=parent)bad=1;
        block(p,4,8);
    }else{bad=1;return destination;}
    for(u32 k=0;k<n;k++)((u8 *)destination)[k]=((const u8 *)p)[k];
    return destination;
}
s32 func_151A7950(u8 *p,s32 b,u8 c,s32 d){
    emit(0x151A7950);
    if(b!=16||c!=channel||(u32)d!=context||count>=2){bad=1;return 0;}
    block(p,0,13);block(p,16,30);block(p,32,77);
    u32 j=count++;
    *(u8 **)(trails[j]+96)=links[j];
    return i&(2<<j)?(s32)trails[j]:0;
}
void *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,s32 g,u8 h,s32 j){
    emit(0x15149130);
    if(a!=300||b!=-1||c!=34||d!=-1||e||f!=32||g!=8||h!=channel||(u32)j!=context)bad=1;
    return i&8?timer:0;
}
u8 *func_150EFEC8(u8 *a,u8 b,u8 c,u8 d,u8 e,s32 f,u8 g,s32 h){
    emit(0x150EFEC8);
    if(a!=owner||b!=i/64||c!=255||d!=217||e!=160||f!=(s32)parent||g!=channel||(u32)h!=context)bad=1;
    return i&16?(u8 *)0x2A000:0;
}
struct225 *func_150F0198(u8 a,u8 b,u8 c,u8 d,void *e,u8 f,s32 g){
    emit(0x150F0198);
    if(a!=70||b!=255||c!=130||d||e!=parent||f!=channel||(u32)g!=context)bad=1;
    return i&32?(struct225 *)0x2B000:0;
}
static int run(void){
    for(i=0;i<144;i++){
        channel=i<16?255:i*17&255;context=i<16?1:0xAB120000+i;
        owner[59]=0xA7;count=draws=0;
        u8 selector=i<128?i/64:(i&1?2:255);
        s32 result=func_150EEF80(i<136?owner:0,selector,channel,context);
        emit(0xEEEE);
        if(bad || result!=((i<128 && (i&1))?(s32)parent:0))return 42;
        if(result){
            TwinTrailPayload *p=(void *)(parent+272);
            if(p->trails[0]!=(i&2?trails[0]:0)||p->trails[1]!=(i&4?trails[1]:0)||
               p->callback!=(i&8?timer:0)||(u32)p->ray!=(i&16?0x2A000:0)||
               (u32)p->light!=(i&32?0x2B000:0))return 42;
        }
    }
    return cursor==sizeof(expected)/4?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'trails'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('selector >= 2','selector >= 1'),('0x2203','0x2202'),('217, 160','216, 160'),
                            ('link.index < 2','link.index < 1'),('descriptor.count = 9','descriptor.count = 8'),
                            ('link.identity = owner[0x3B]','link.identity = payload.identity')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
