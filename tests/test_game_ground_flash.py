"""Replay the ground probe and compare every initialized effect field against retail."""
import re, struct, unittest, subprocess
from pathlib import Path
C = Path(__file__).resolve().parents[2] / 'conker'
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK
ENTRY, ACTOR, SURFACE, POOL = (0x1514B364, 0x21000, 0x22000, 0x800A5834)
PROBE, BURST, RANDOM, SPRAY, SECONDARY, FLASH = (0x15046C80, 0x15152B38, 0x150ADA20, 0x15152F70, 0x1514B034, 0x1513D668)

def replay(code=None):

    class Probe(AreaOracle):

        def execute(self, w):
            if w >> 26 == 0 and w & 63 == 27:
                self.hi = self.r[w >> 21 & 31] % self.r[w >> 16 & 31]
            elif w >> 26 == 0 and w & 63 == 16:
                self.r[w >> 11 & 31] = self.hi
            else:
                super().execute(w)

        def record_call(self, t):
            self.calls.append(t)

        def hook(self, t):
            a, b, c, d = self.r[4:8]
            read = lambda n: bytes((self.memory[a + j] for j in range(n)))
            val = 0
            if t == PROBE:
                assert (b, c, d) == (0, int.from_bytes(struct.pack('>f', y - 200), 'big'), SURFACE)
                assert read(12) == struct.pack('>3f', x, y + 200, z)
                val = hit
                self.memory.update(enumerate(bytes(12), ACTOR))
            elif t == RANDOM:
                val = draws[self.calls.count(RANDOM) - 1]
            elif t == BURST:
                assert (b, c) == (ch, g) and read(20)[8:] == pos
                self.log.append(read(116))
            elif t == SPRAY:
                assert b == 255 and read(12) == pos and (read(86)[85] == 155 + draws[0] % 101)
                self.log.append(read(86))
            elif t == SECONDARY:
                assert (b, c) == (ch, g) and read(12) == pos
                self.memory.update(enumerate(struct.pack('>3f', z, x, y), a))
            else:
                assert t == FLASH
                args = tuple(self.arguments(15))[1:]
                assert args == (0, 18, 29, 0, (draws[5] & 1) + (draws[6] & 1), draws[7] & 255, 0x42C80000, 0x42C80000, 0, SURFACE + 4, 0, 0, ch, g), args
                assert read(72)[28:40] == struct.pack('>3f', z, x + 10, y)
                assert read(72)[16:20] == bytes([180 + draws[2] % 51, draws[3] % 101, 0, 255])
                assert read(72)[68:] == bytes([100 + draws[1] % 101, 255, 0, 6])
                self.log.append(read(72))
            for j in (*range(1, 16), 24, 25):
                self.r[j] = 0xBAD00000 + j
            self.f[:20] = [0xDEADBEEF] * 20
            self.r[2] = val
    rom = (C / 'conker.us.bin').read_bytes()
    pool = rom[0x24A2F4:0x24A320]
    words = (struct.unpack_from('>312I', rom, 0x178814) if code is None
             else struct.unpack('>312I', code))
    seen = set()
    logs = []
    for i in range(128):
        ch = [0, 255, 37, 128][i % 4]
        g = 0x87123400 + i
        hit = int(i % 5 != 0)
        x, y, z = (i - 50.25, 64.5 - i, i * 1.25)
        pos = struct.pack('>3f', x, y, z)
        draws = [i * 0x97852163 + j * 0x36454895 + (i // 2 if j == 6 else 0) & 0xFFFFFFFF for j in range(8)]
        mem = dict.fromkeys(range(STACK - 512, STACK + 128), 165)
        for k, v in [(ACTOR, pos), (SURFACE, bytes(64)), (POOL, pool)]:
            mem.update(enumerate(v, k))
        vm = Probe(words, mem, (ACTOR, SURFACE, ch, g), entry=ENTRY, phase=i % 2 * 8)
        vm.log = []
        vm.run()
        seen.update(vm.visits)
        assert vm.calls == [PROBE] + ([BURST, RANDOM, SPRAY, SECONDARY] + [RANDOM] * 7 + [FLASH] if hit else [])
        logs.append(vm.log)
    assert len(seen) == 312
    return (logs, pool)

class GroundFlashTests(unittest.TestCase):

    def test_ground_probe(self):
        ref, pool = replay()
        self.assertEqual(sum((bool(row) for row in ref)), 102)

    def test_effect_fields(self):
        ref, pool = replay()
        from tools.tests.test_game_projected_packet_draw import native_command
        import tempfile
        src = (C / 'src/game/generated_176A00.c').read_text()
        src = src[src.rindex('typedef struct {', 0, src.index('} CompositeBurst;')):src.index('s32 func_1514B844(')]
        pre = '#include <ultra64.h>\n  #include "structs.h"\n  s32 func_150ADA20(void);\n  void func_1514B034(struct17 *,u8,s32);\n  '
        pre += ''.join(('f32 D_800A%04X = %sf;\n' % (22580 + 4 * i, v.hex()) for i, v in enumerate(struct.unpack('>11f', pool))))
        checks = []
        for k, kind in enumerate(['CompositeBurst', 'GroundSpray', 'GroundFlash']):
            frag = src[:src.index('} ' + kind + ';')].rsplit('typedef struct {', 1)[1]
            chunk = []
            for ty, key in re.findall('(\\w+) field([0-9A-F]{2});', frag):
                a = int(key, 16)
                for j in range(3 if ty == 'struct17' else 1):
                    fmt = dict(struct17='f', f32='f', s32='i', s16='h', s8='b', u8='B')[ty]
                    field = 'p->field' + key + ('.unk' + str(j * 4) if ty == 'struct17' else '')
                    vals = [struct.unpack_from('>' + fmt, row[k], a + j * 4)[0] if row else 0 for row in ref]
                    vs = [v.hex() + 'f' if isinstance(v, float) else str(v) for v in vals]
                    if len({v for v, row in zip(vs, ref) if row}) > 1:
                        ident = 'expected%d_%s_%d' % (k, key, j)
                        pre += 'static const ' + ('f32' if fmt == 'f' else 's32') + ' ' + ident + '[128]={' + ','.join(vs) + '};\n'
                        val = ident + '[i]'
                    else:
                        val = vs[1]
                    chunk.append('check(' + field + '==' + val + ');')
            checks.append('\n'.join(chunk))
        harness = r"""
  static int i,step,bad,n;
  static u8 surface[64],channel;
  static s32 group;
  static struct17 actor,initial;
  static void check(int ok){if(!ok)bad=1;}
  s32 func_15046C80(struct17 *p,u16 mask,f32 y,u8 *s){
   check(step++==0 && !mask && s==surface && y==initial.unk4-200);
   check(p->unk0==initial.unk0 && p->unk4==initial.unk4+200 && p->unk8==initial.unk8);
   actor.unk0=actor.unk4=actor.unk8=0;
   return i%5!=0;
  }
  s32 func_150ADA20(void){
   check(step==(n==0?2:4));
   int j=n++;
   return i*0x97852163u+j*0x36454895u+(j==6?i/2:0);
  }
  void func_15152B38(CompositeBurst *p,u8 c,s32 g){
   check(step++==1 && c==channel && g==group);
   CHECK0
  }
  void func_15152F70(GroundSpray *p,u8 c){
   check(step++==2 && n==1 && c==255);
   CHECK1
  }
  void func_1514B034(struct17 *p,u8 c,s32 g){
   check(step++==3 && c==channel && g==group);
   check(p->unk0==initial.unk0 && p->unk4==initial.unk4 && p->unk8==initial.unk8);
   p->unk0=initial.unk8;p->unk4=initial.unk0;p->unk8=initial.unk4;
  }
  u8 *func_1513D668(void *arg,s32 a,u8 b,u8 c,u8 d,u8 e,s16 f,f32 h,f32 j,s32 k,void *s,u8 l,s32 m,u8 ch,s32 g){
   GroundFlash *p=arg;
   check(step++==4 && n==8 && !a && b==18 && c==29 && !d && e==((1-i%2)+((i+i/2)%2)) && f==(s16)((i*0x97852163u+7*0x36454895u)&255));
   check(h==100 && j==100 && !k && s==surface+4 && !l && !m && ch==channel && g==group);
   CHECK2
   return 0;
  }
  static int run(void){
   static const u8 channels[]={0,255,37,128};
   for(i=0;i<128;i++){
    step=n=0;channel=channels[i%4];group=0x87123400u+i;
    actor.unk0=i-50.25f;actor.unk4=64.5f-i;actor.unk8=i*1.25f;initial=actor;
    func_1514B364(&actor,surface,channel,group);
    if(bad||step!=(i%5?5:1)||n!=(i%5?8:0))return 42;
   }
   return 0;
  }
  __attribute__((force_align_arg_pointer)) void _start(void){__asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");}
  """
        for i, v in enumerate(checks):
            harness = harness.replace('CHECK' + str(i), v)
        with tempfile.TemporaryDirectory() as tmp:

            def run(code, opt):
                exe = Path(tmp) / 'run'
                subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-x', 'c', '-', '-o', exe], input=pre + code + harness, text=True, cwd=C.parent, check=True)
                return subprocess.run([exe]).returncode
            for opt in ['-O0', '-O2', '-O3']:
                ret = run(src, opt)
                assert ret == 0
            for a, b in [('200.0f', '199.0f'), ('0x200005', '0x200004'), (' + 155', ' + 154'), ('surface + 4', 'surface + 3'), ('selector & 255', '(selector ^ 1) & 255'), (' + 10.0f', ' + 11.0f')]:
                assert a in src and run(src.replace(a, b), '-O2') == 42, a
