"""Check ripple setup, shared phases, reset, pinned vertices and damping."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
f32 D_800A3180=1.2f,D_800A3184=.8f;
s32 D_800BE9E4=1;
u8 D_800BE9C0;
static MeshRippleRecord mesh;
static Vtx dst[2][4],src[4];
static u32 pool[5][16];
static int calls,draws,transforms,ends;
s32 allocate_memory(s32 n,s32 a,s32 b,s32 c){
    int sizes[]={40,4,16,16,16};
    if(calls>=5 || n!=sizes[calls] || a!=1 || b || c)__builtin_trap();
    return (s32)pool[calls++];
}
s32 func_150ADA20(void){return ++draws;}
f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
f32 func_15048A40(u8 angle){return 1;}
f32 func_150489B0(u8 angle){return -1;}
void func_1511490C(f32 m[4][4],u8 *a){if(a!=(u8 *)&mesh)__builtin_trap();}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c){
    *a=x+1;*b=y+2;*c=z+3;transforms++;
}
void func_1511A494(u8 *a,s32 *b,s32 *c){*b=++ends;*c=7;}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    MeshRippleState *s;
    mesh.buffers[0]=dst[0];mesh.buffers[1]=dst[1];mesh.base=src;
    mesh.count=4;mesh.config=(32<<16)|5;mesh.flags=7;mesh.phases=0xfffefdfc;
    src[1].v.ob[0]=40;dst[0][2].v.flag=0x4000;
    func_1511A838(&mesh);
    s=mesh.state;
    if(calls!=5 || draws!=8 || s->phase[0]!=8 || s->phase[1]!=6 || s->phase[2]!=8)return 1;
    if(mesh.flags!=4 || s->angle!=7 || s->height[0]!=260 || s->response[1]!=0)return 2;
    if(dst[0][0].v.ob[1]!=262 || dst[0][2].v.ob[1]!=2 || dst[0][2].v.ob[0]!=1)return 3;
    if((u32)mesh.phases!=0x0301fffd || dst[1][0].v.ob[0])return 4;
    D_800BE9C0=1;s->angle=128;
    func_1511A838(&mesh);
    if(s->amplitude!=208 || dst[1][0].v.ob[0]!=6 || dst[1][0].v.ob[2]!=-2)return 5;
    s->angle=255;s->amplitude=6;
    func_1511A838(&mesh);
    if(s->active || s->displacement || s->amplitude!=3 || dst[1][0].v.ob[1]!=2)return 6;
    return calls!=5 || draws!=8 || transforms!=12 || s->material!=3 || s->animation!=7;
}
"""

def check(source,conker):
    text=source.read_text()
    body='#include <ultra64.h>\nextern u8 D_800BE9C0;\nextern s32 D_800BE9E4;\ns32 allocate_memory(s32,s32,s32,s32);\nvoid func_1511490C(f32 [4][4],u8 *);\nvoid func_150A7960(f32 [4][4],f32,f32,f32,f32 *,f32 *,f32 *);\nvoid func_1511A494(u8 *,s32 *,s32 *);\nf32 func_15048A40(u8);\nf32 func_150489B0(u8);\n'
    body+=text[text.index('void func_1511A7C0('):text.index('\n}',text.index('void func_1511A838('))+2]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2','-O3'):
            subprocess.run(['gcc','-m32','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def compile_raw(source, conker, dest):
    """Resolve the raw IDO owner without applying retail word guards."""
    import sys
    import struct
    import shutil
    sys.path.insert(0, str(conker.parent))
    from tools.pad_generated_object import parse_object
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        shutil.copyfile(source, p/'owner.c')
        (p/'include').symlink_to(conker/'include')
        flags = ('-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared '
                 '-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 '
                 '-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR '
                 '-I include/libc -O2 -g3 -mips2 -o32').split()
        (p/'ido').symlink_to(conker.parent/'ido/ido5.3_recomp')
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_1511A838']
        pos = fn['value']
        assert fn['size'] == 1784
        body = bytearray(text[pos:pos+1784])
        for off, entries in relocs.items():
            if not pos <= off < pos+1784:
                continue
            ((kind, name),) = entries
            val = 0x10003c40 if name=="allocate_memory" else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        rom = (conker/'conker.us.bin').read_bytes()
        # Preset 34 and both mesh dispatchers use the callback at +0x38.
        assert struct.unpack_from('>I', rom, 0x22D8E8)[0] == 0x1511A838
        for call in (0x15113EE8, 0x15113FC0):
            start = call - 0x15000000 + 0x2D4B0 - 8
            assert struct.unpack_from('>4I', rom, start) == (
                0x8E190038, 0x02002025, 0x0320F809, 0)
        orig = rom[0x147ce8:0x1483e0]
        import csv
        with (source.parents[2]/'retail_word_patches.us.csv').open() as f:
            guards = {int(r[2],16):(int(r[3],16),int(r[4],16)) for r in csv.reader(f)
                      if len(r)>4 and r[1]=='func_1511A838'}
        actual = {i:(x,y) for i in range(0,1784,4)
                  for x,y in [(int.from_bytes(b[i:i+4],'big') for b in (body,orig))] if x!=y}
        assert len(guards)==22 and guards==actual
        # The height update and response loop now use retail's registers,
        # including the pointer increment in the branch delay slot.
        assert body[239*4:296*4] == orig[239*4:296*4]
        assert all(pos+i not in relocs for i in guards)
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_142560.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native mesh cases and unguarded IDO owner passed')
