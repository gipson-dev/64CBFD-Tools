import struct,itertools,ctypes
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY=0x150623f4
VIEW,OVERRIDE=0x150a6360,0x150229e4
ACTOR=0x22000

class Visibility(AreaOracle):
    def record_call(self,target):
        assert target in (VIEW,OVERRIDE)
        self.calls.append(target)
        self.observed.append((target,*self.arguments(8 if target==VIEW else 1)))
    def hook(self,target):
        self.r[2]=self.override if target==OVERRIDE else self.replies.pop(0)
        self.f[:20]=[bits(-999.)]*20
    def execute(self,w):
        if w>>26==32:
            addr=(self.r[w>>21&31]+((w&65535)^32768)-32768)&0xffffffff
            self.r[w>>16&31]=((self.get(addr,1)^128)-128)&0xffffffff
        else:super().execute(w)

def replay(words,pool):
    def cases():
        for radius,ch,on,result,n,active,flags in itertools.product([None,0,65535],[0,255],[0,1],[0,1],[-1,0,2],[0,1],[14,15]):
            yield radius,ch,on,result,n,active,flags,0,0,0,0,-1
        for count,r,delta,hit in itertools.product([-1,0,1,2],[0,5,46340,46341,65535],[-1,0,1],[-1,0,1,2]):
            yield 15,255,1,0,2,1,255,1,count,r,delta,hit
    seen=set()
    for j,(radius,ch,on,result,n,active,flags,enabled,count,r,delta,hit) in enumerate(cases()):
        mem={i:0xcd for i in range(STACK-512,STACK+128)}
        def write(a,fmt,*values):mem.update(enumerate(struct.pack('>'+fmt,*values),a))
        for addr in (0x80099694,0x800994e8):mem.update(enumerate(pool,addr))
        write(ACTOR+0x144,'I',0 if radius is None else 0x21000)
        write(0x2102a,'H',radius or 0)
        write(ACTOR+0x127,'B',ch)
        write(ACTOR+4,'B',2)
        write(ACTOR+0x13f,'B',3)
        write(ACTOR+0x74,'B',flags)
        write(ACTOR+0x14,'fff',-1.5,7.25,12.5)
        write(ACTOR+0x150,'f',1.5)
        write(0x800c3638,'B',on)
        write(0x80082fa0,'i',n)
        for k in range(n+1):write(ACTOR+11+k,'B',active if k==n else 0)
        write(0x800d2108,'I',0x23000)
        write(0x23003,'B',enabled)
        write(0x800d2104,'I',0x24000)
        write(0x2400c,'I',0x25000)
        write(0x25000,'hhhH',-300,12,-45,r)
        write(0x8008fd8c,'b',count)
        for k in range(count):
            write(0x800cc2d0+812*k+20,'fff',-300+(r+delta if k==count-1 else 90000),100,-45)
        write(0x800d1c98,'I',0x26000)
        write(0x26010,'h',-4)
        write(0x800be628,'I',0x27000)
        vm=Visibility(words,mem,(ACTOR,0,0,0),phase=j%2*8,entry=ENTRY)
        vm.observed=[]
        vm.override=result
        vm.replies=[0xfffffffe if k==hit else 0 for k in range(n+1)]
        vm.run()
        seen.update(vm.visits)
        calls=[]
        answer=1
        if radius and ch==255:
            if on:calls.append((OVERRIDE,ACTOR))
            if not (on and result):
                if n<0 or not active:answer=0
                elif flags&15==15:
                    near=enabled and count>0 and (r+delta)**2<ctypes.c_int32(r*r).value
                    if not near:
                        answer=0
                        for k in range(n+1):
                            calls.append((VIEW,0x27000+k*384,0x800d9c10+k*64,*map(bits,[-1.5,1.25,12.5,radius,radius,20000])))
                            if k==hit:
                                answer=1
                                break
        assert vm.observed==calls and vm.r[2]==answer,(j,vm.observed,calls,vm.r[2],answer)
    return seen,j+1


from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class ActorVisibilityTests(unittest.TestCase):
    def test_compiler(self):
        from tools.experiments.game_actor_classifier_candidates import sections
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        from tools.experiments.game_paired_ground_constructor_match import payload

        game = ROOT / 'conker'
        owner = 'build/src/game_83300.c.o'
        name = 'func_150623F4'
        dry = subprocess.check_output(['make', '-nB', owner], cwd=game, text=True)
        command, = [shlex.split(part) for line in dry.splitlines() for part in line.split(' && ')
                    if part.startswith('../ido/') and '/actor_visibility.c' in part]
        with tempfile.TemporaryDirectory(dir=game/'build') as tmp:
            raw = Path(tmp)/'visibility.o'
            command[command.index('-o')+1] = raw.relative_to(game).as_posix()
            subprocess.run(command, cwd=game, check=True)
            body, refs = payload(raw, name)
            pool = sections(raw)['.rodata'][1]
        padded, bindings = payload(game/owner, name)
        self.assertEqual(len(body), 190*4)
        self.assertEqual(body, padded)
        self.assertEqual(len(refs), 22)
        translated = [(pos, [(kind, 'D_80099694' if sym == '.rodata' else sym)
                              for kind, sym in rows]) for pos, rows in refs.items()]
        self.assertEqual(translated, list(bindings.items()))
        self.assertEqual(bindings[0x238], [('R_MIPS_HI16', 'D_80099694')])
        self.assertEqual(bindings[0x250], [('R_MIPS_LO16', 'D_80099694')])
        self.assertEqual(pool[:4], struct.pack('>f', 20000.0))
        elf = game/'build/conker.us.elf'
        base, data = sections(elf)['.game_data']
        self.assertEqual(data[0x80099694-base:0x80099698-base], pool[:4])
        image = elf.read_bytes()
        pos = elf_slot_offset(image, ENTRY, len(body))
        rom = (game/'conker.us.bin').read_bytes()
        self.assertEqual(image[pos:pos+len(body)], rom[0x8f8a4:0x8f8a4+len(body)])
        self.assertNotIn(','+name+',', (game/'retail_word_patches.us.csv').read_text())

    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        seen,n=replay(struct.unpack_from('>190I',rom,0x8f8a4),rom[0x23e154:0x23e158])
        self.assertEqual(n,528)
        self.assertEqual({i for i in range(190) if ENTRY+4*i not in seen},{21,22,23,24,25,26,34,66,74,167})

    def test_native(self):
        src=(ROOT/'conker/src/game/actor_visibility.c').read_text()
        pos=src.index('s32 func_150623F4(struct127 *actor) {')
        body=src[src.rindex('extern f32 D_800D9C10',0,pos):src.index('\n}',pos)+2]
        header=r'''
#include <ultra64.h>
#include "structs.h"
s32 D_80082FA0=1,D_800BE628;
u8 D_800C3638;
s8 D_8008FD8C=1;
struct127 D_800CC2D0[26];
struct124 *D_800D1C90[187];
static u8 enabled[1]={1},cameras[768];
static s32 points[1];
u8 *D_800D2108=enabled;
s32 *D_800D2104=points;
f32 D_800D9C10[2][4][4];
'''
        harness=r'''
static struct127 actor;
static union {struct129 base; u16 fields[24];} bounds;
static struct124 model;
static u16 point[4]={0,0,0,5};
static s32 calls,bad,hit;
s32 func_150229E4(struct127 *p){return p==&actor;}
s32 func_150A6360(u8 *p,f32 m[4][4],f32 x,f32 y,f32 z,f32 h,f32 v,f32 far){
    int i=calls++;
    if(i>1 || p!=cameras+i*384 || m!=D_800D9C10[i] || x!=-2 || y!=9 || z!=3 ||
       h!=65535 || v!=h || far!=20000)bad=1;
    return i==hit ? -2 : 0;
}
static int run(void){
    actor.unk144=&bounds.base;
    bounds.fields[21]=65535;
    actor.unk127=255; actor.unk74=15; actor.unkC=1;
    actor.x_position=-2; actor.y_position=3; actor.z_position=3; actor.y_scale=2;
    D_800D1C90[0]=&model;
    *(s16 *)((u8 *)&model+16)=3;
    D_800BE628=(s32)cameras; points[0]=(s32)point;
    D_800CC2D0[0].x_position=3; D_800CC2D0[0].z_position=4;
    if(func_150623F4(&actor)!=1 || calls!=1 || bad)return 42;
    calls=0; hit=-1;
    if(func_150623F4(&actor) || calls!=2 || bad)return 42;
    calls=0; D_800CC2D0[0].z_position=3;
    if(!func_150623F4(&actor) || calls)return 42;
    actor.unkC=0;
    if(func_150623F4(&actor))return 42;
    D_800C3638=1;
    if(!func_150623F4(&actor))return 42;
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'visible'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('dz * dz <','dz * dz <='),('20000.0f','19999.0f'),('y_position +','y_position -'),('p[0xB]','p[0xA]')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
