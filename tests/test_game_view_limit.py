import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK
ENTRY=0x151108c4

class View(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>21==0x230 and w&63==3:self.f[w>>6&31]=bits(floating(self.f[w>>11&31])/floating(self.f[w>>16&31]))
        elif w>>21==0x230 and w&63==13:self.f[w>>6&31]=int(floating(self.f[w>>11&31]))&0xffffffff
        else:super().execute(w)
    def hook(self,target):
        assert target==0x150a29c8 and self.r[4]==0
        self.ids.append(self.r[5])
        self.r[2]=self.answers[self.r[5]]
        self.f[:20]=[bits(-999.)]*20

def replay(words,pool):
    seen=set()
    def f(v):return floating(bits(v))
    def cases():
        for s,y in itertools.product(range(-1,67),[-9000,0,1218,1600,1799.75,2000]):
            yield s,0,y,0,0,0,0,0,0
        for s,y,z,a in itertools.product([0,7],[1599,1600,1601],[-1101,-1100,-1099],[19,20,21,26,27]):
            yield s,0,y,z,a,0,0,0,0
        for x,z in itertools.product([3495,3496,4577,4578],[-1651,-1650,2959,2960]):
            yield 60,x,0,z,0,0,0,0,0
        for y,a,p,q in itertools.product([1217,1218,1999,2000],[-1,0,1],range(3),range(3)):
            yield 11,0,y,0,a,0,0,p,q
        for y,u,v in itertools.product([1899,1900],range(3),range(4)):
            yield 19,0,y,0,0,u,v,0,0
    for j,(s,x,y,z,a,u,v,p,q) in enumerate(cases()):
        mem={k:0xcd for k in range(STACK-512,STACK+128)}
        mem.update(enumerate(pool,0x800a2e00))
        mem.update(enumerate(struct.pack('>i',s),0x800be9f0))
        mem[0x800c35ea]=u
        mem[0x800c35e8]=v
        vm=View(words,mem,(0,0,bits(z),bits(a)),entry=ENTRY,phase=j%2*8)
        vm.f[12],vm.f[14]=bits(x),bits(y)
        vm.answers={24:p,46:q}
        vm.ids=[]
        vm.run()
        seen.update(vm.visits)
        scale={6:(40,200),59:(40,200),20:(22,113),12:(90,150),0:(51,134),7:(54,167),28:(34,130),45:(53,139),48:(53,139)}
        r={65:137,14:165,57:84}.get(s,320)
        if s in scale:
            m,b=scale[s]
            r=int(f(f(f(y*m)/1800)+b))
        if s==0 and y<1600 and a>26:r=0
        if s==7:r=320 if z < -1100 else 0 if a>20 else r
        if s==60:r=320*int(z < -1650 or 3495<x<4578 and z<2960)
        if s==11:r=0 if p==1 and (q or a>0) else 30 if y<1218 else 160 if y<2000 else 320
        if s==19:r=320 if y>=1900 or u==1 and v in (1,2) else 270
        assert vm.ids==([] if s!=11 else [24,46] if p==1 else [24])
        assert vm.r[2]&0xffffffff==r&0xffffffff,(j,s,r,vm.r[2])
    return seen,j+1


from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class ViewLimitTests(unittest.TestCase):
    def test_direct_view_limit(self):
        import csv
        import shlex
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        game = ROOT / 'conker'
        name = 'func_151108C4'
        obj = 'build/src/game/generated_13D350.c.o'
        with (game / 'retail_word_patches.us.csv').open(newline='') as stream:
            self.assertNotIn(name, {r['function'] for r in csv.DictReader(stream)})
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and ' -o ' + obj + '.compact ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            raw = Path(tmp) / 'view.o'
            subprocess.run([*args[:-2], raw, args[-1]], cwd=game, check=True)
            code, refs = payload(raw, name)
        self.assertEqual((len(code), len(refs)), (1080, 22))
        # The owner binds its local read-only section to the start of the switch table.
        table = 'jtbl_800A2E00_game'
        normalized = {i: [(kind, table if sym == '.rodata' else sym) for kind, sym in rows]
                      for i, rows in refs.items()}
        self.assertEqual((code, normalized), payload(game / obj, name))
        elf = (game / 'build/conker.us.elf').read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        self.assertEqual((symbols[name], symbols[table]), (ENTRY, 0x800A2E00))
        rom = (game / 'conker.us.bin').read_bytes()
        retail = rom[0x13DD74:0x13DD74 + 1080]
        words = bound_blob(code, normalized, symbols, elf_order=True)
        self.assertEqual(struct.pack('>270I', *words), retail)
        at = elf_slot_offset(elf, ENTRY, len(retail))
        self.assertEqual(elf[at:at + len(retail)], retail)
        pool = elf_slot_offset(elf, symbols[table], 288)
        self.assertEqual(elf[pool:pool + 288], rom[0x2478C0:0x2479E0])

    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x13d6cc)[0],0x0d444231)
        seen,n=replay(struct.unpack_from('>270I',rom,0x13dd74),rom[0x2478c0:0x2479e0])
        self.assertEqual(n,646)
        self.assertEqual({i for i in range(270) if ENTRY+4*i not in seen},{69,93,101,187})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_13D350.c').read_text()
        start = src.index('s32 func_151108C4(f32 x,')
        body = src[start:src.index('\n}', start)+2]
        header=r'''
typedef float f32; typedef int s32; typedef unsigned int u32; typedef unsigned char u8;
s32 D_800BE9F0, first, second, calls;
u8 D_800C35E8, D_800C35EA;
s32 func_150A29C8(u32 index,u32 id) {
    calls=calls*100+(int)id+(int)index;
    return id==24 ? first : second;
}
'''
        harness=r'''
static int run(void) {
    D_800BE9F0=11;
    if(func_151108C4(0,1218,0,1,90)!=160 || calls!=24)return 42;
    calls=0; first=1;
    if(func_151108C4(0,2000,0,0,90)!=320 || calls!=2446)return 42;
    if(func_151108C4(0,2000,0,1,90)!=0)return 42;
    calls=0; second=1;
    if(func_151108C4(0,1000,0,-1,90)!=0)return 42;
    D_800BE9F0=60;
    if(func_151108C4(3495,0,0,0,90)!=0)return 42;
    D_800BE9F0=0;
    if(func_151108C4(0,1800,0,27,90)!=185)return 42;
    D_800BE9F0=19; D_800C35EA=1; D_800C35E8=2;
    if(func_151108C4(0,0,0,0,90)!=320)return 42;
    return 0;
}
void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'view'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('3495.0f','3494.0f'),('1218.0f','1219.0f'),('0, 46','0, 45'),('51.0f','52.0f'),('upperLimit = 320','upperLimit = 319')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
