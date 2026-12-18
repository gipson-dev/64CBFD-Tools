"""Exercise lookup, mode selection and conditional billboard target copies."""
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, POOL, PACKET, ACTOR = 0x15149550, 0x800A5780, 0x21000, 0x23000
RESET, LOOKUP, RNG, CREATE, COPY = 0x1510F800, 0x1510FD20, 0x150ADA20, 0x1513D524, 0x10022EC0

def case(i):
    return (i & 1, (0, 1, 2, 255)[i//2%4], (i//8)&1, (i//16)&1,
            (i//32)&1, (i*73)&255, 0x81234500+i)

def packet(i):
    raw = struct.pack('>8f3h4BH4BIB3x4f', i-60.75, 44-i, 28.25-i, i+0.25, -i-0.5,
                       14-i, 14+i, 15.25, -299+i, 18+i, -i, 10, 20, 30, 255, 0x8000+i,
                       64, 255, 7, 6, i*8, 13, i/64, -2.25, 4.25, -3.5)

    phase = (0x80000000, 0x00000001, 0x7FC01234, 0x7FA00001,
             0xDEADBEEF, 0x7F800000, 0xC0100000, 0)[i % 8]
    return raw[:60] + struct.pack('>I', phase) + raw[64:]


class Billboard(AreaOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        i = self.index
        lookup, mode, bit, alternate, success, ch, group = case(i)
        a, b, c, d = self.r[4:8]
        result = 0
        if target == RESET:
            assert a == 0
        elif target == LOOKUP:
            assert a == int(i-60.75) & 0xFFFFFFFF and b == int(28.25-i) & 0xFFFFFFFF
            result = 0x23456000+i
        elif target == RNG:
            result = 0xAABBCC00 | (bit if mode not in (1,2) and self.calls.count(RNG)==1 else alternate)
        elif target == CREATE:
            assert tuple(self.arguments(9))[1:] == (7, 14, 6, 10, alternate|2, i*8+80, ch, group)
            request = bytes(self.memory[a+k] for k in range(76))
            assert request[0] == (113 if mode==2 else 19 if mode==1 or bit else 20)
            assert request[28:40] == packet(i)[:12]
            assert request[64:68] == struct.pack('>I', 0x40008000+i+(lookup<<24))
            assert request[72:76] == struct.pack('>I', (0x23456000+i) if lookup else 0)
            self.request = request
            result = ACTOR if success else 0
        else:
            assert target == COPY and success and a == ACTOR+0x110 and c == 80
            self.payload = bytes(self.memory[b+k] for k in range(c))
            assert self.payload[76:] == packet(i)[60:64]
            result = a
        for reg in (*range(1,16),24,25):
            self.r[reg] = 0xBAD00000+reg
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2] = result

def replay(words,pool):
    seen, rows = set(), []
    for i in range(128):
        lookup, mode, bit, alternate, success, ch, group = case(i)
        memory = dict.fromkeys(range(STACK-384,STACK+128),0xA5)
        memory.update(enumerate(pool,POOL))
        memory.update(enumerate(packet(i),PACKET))
        vm = Billboard(words,memory,(PACKET,10,lookup,mode),entry=ENTRY,phase=i%2*8)
        vm.put(vm.r[29]+16,ch,4)
        vm.put(vm.r[29]+20,group,4)
        vm.index, vm.payload = i, None
        vm.run()
        assert vm.calls == ([RESET,LOOKUP] if lookup else [])+([RNG] if mode not in (1,2) else [])+[RNG,CREATE]+([COPY] if success else [])
        assert vm.r[2] == (ACTOR if success else 0)
        seen.update(vm.visits)
        rows.append((vm.request,vm.payload))
    return seen, rows


import tempfile
import subprocess
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


def little(data, layout):
    offset = 0
    out = bytearray()
    for width in layout:
        part = data[offset:offset+abs(width)]
        out.extend(part[::-1] if width > 0 else bytes(-width))
        offset += abs(width)
    assert offset == len(data)
    return out


class BillboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        cls.pool = rom[0x24A240:0x24A24C]
        cls.seen, cls.rows = replay(struct.unpack_from('>186I', rom, 0x176A00), cls.pool)

    def test_guest(self):
        self.assertEqual(self.seen, set(range(ENTRY, ENTRY+744, 4)))

    def test_native(self):
        src = (ROOT/'conker/src/game/generated_176A00.c').read_text()
        begin = src.rindex('typedef struct {',0,src.index('} TimedBillboardTargets15149838;'))
        body = src[begin:src.index('\n}', src.index('void *func_15149550('))+2]
        header = '#include <ultra64.h>\nvoid *memcpy(void *, const void *, u32);\n#include "structs.h"\n'
        header += 'f32 D_800A5780=%sf, D_800A5784=%sf, D_800A5788=%sf;\n' % tuple(
            v.hex() for v in struct.unpack('>3f',self.pool))
        packets, requests, targets = bytearray(), bytearray(), bytearray()
        for i,(request,payload) in enumerate(self.rows):
            packets.extend(little(packet(i),[4]*8+[2]*3+[1]*4+[2]+[1]*4+[4,1,-3]+[4]*4))
            requests.extend(little(request,[1,-1,2,2,-2,4,4]+[1]*4+[4]*12+[1,1,-2,4]))
            targets.extend(little(payload or bytes(80),[4]*3+[2,2]+[4]*5+[2,2]+[4]*4+[2,2]+[4]*3+[1,-3,4]))
        for key,data in [('packets',packets),('requests',requests),('targets',targets)]:
            header += 'static const u8 '+key+'[] = {'+','.join(map(str,data))+'};\n'
        harness = r"""
static int i, bad, stage, draws, copies;
static u8 actor[512];
void *memcpy(void *dst, const void *src, u32 n) {
    u32 k;
    if (dst==actor+0x110) {
        ++copies;
        if (stage!=3 || n!=80) bad=1;
    }
    for (k=0;k<n;k++) ((u8 *)dst)[k]=((const u8 *)src)[k];
    return dst;
}
void func_1510F800(s32 x) {if (stage++ || x) bad=1;}
u8 *func_1510FD20(s32 x,s32 z) {
    if (stage++!=1 || x!=(s32)(i-60.75f) || z!=(s32)(28.25f-i)) bad=1;
    return (u8 *)(0x23456000+i);
}
s32 func_150ADA20(void) {
    if (stage!=2) bad=1;
    return 0xAABBCC00u | ((i >> ((draws++ || (i/2%4==1 || i/2%4==2)) ? 4 : 3)) & 1);
}
void *func_1513D524(void *req,u8 a,u8 b,u8 c,u8 d,u8 e,s32 f,u8 g,s32 h) {
    int k;
    if (stage++!=2 || a!=7 || b!=14 || c!=6 || d!=10 || e!=(2|(i/16%2)) ||
        f!=i*8+80 || g!=(u8)(i*73) || (u32)h!=0x81234500u+i) bad=1;
    for (k=0;k<76;k++) {
        if (k==1 || k==6 || k==7 || k==70 || k==71) continue;
        if (((u8 *)req)[k]!=requests[i*76+k]) bad=1;
    }
    return (i&32) ? actor : 0;
}
static int run(void) {
    static const u8 modes[]={0,1,2,255};
    int k;
    for (i=0;i<128;i++) {
        RandomEffectParams1514AD9C input;
        void *out;
        memcpy(&input,packets+72*i,72);
        stage=(i&1)?0:2;
        draws=copies=0;
        out=func_15149550(&input,10,i&1,modes[i/2%4],(u8)(i*73),0x81234500u+i);
        if (bad || stage!=3 || copies!=(i/32%2) || out!=((i&32)?actor:0) ||
            draws!=1+(i/2%4==0 || i/2%4==3)) return 42;
        if (out) for (k=0;k<80;k++) {
            if (k>=73 && k<76) continue;
            if (actor[0x110+k]!=targets[i*80+k]) return 42;
        }
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td)/'billboard'
            def run(code, opt):
                subprocess.run(native_command(opt)+['-x', 'c', '-', '-o', exe],
                               input=header+code+harness, text=True, check=True, cwd=ROOT)
                return subprocess.run([exe], timeout=10).returncode
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(run(body, opt), 0)
            for old,new in [('0x301','0x302'),('113','112'),('0x01000000','0x02000000'),
                            ('widthPeriod = 6','widthPeriod = 5'),('extra + 80','extra + 79'),
                            ('heightPeriod = 17','heightPeriod = 18')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
