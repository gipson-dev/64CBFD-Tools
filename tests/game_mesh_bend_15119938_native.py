"""Verify mesh bending across state transitions and both output buffers."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
f32 D_800A3160=0.7111111283f,D_800A3164=.1f,D_800A3168=6.283185482f,D_800A316C=.3926990926f,D_800BE9A4=1;
u8 D_800BE9C0;
static MeshBend19938 mesh;
static Vtx dst[2][6],src[6];
static u32 player[201], status[24];
static int mode,init,lookup,rng;
void func_151196D4(u8 *m){if(m!=(u8 *)&mesh)__builtin_trap(); mesh.initialized=1;init++;}
s32 func_151EF610(void){rng++;return 2;}
u8 *func_1505EFD0(s32 k){if(k)__builtin_trap();lookup++;return mode?(u8 *)player:NULL;}
f32 func_15048A40(u8 angle){return angle==64?1:0;}
f32 func_150489B0(u8 angle){return angle==64?0:1;}
f32 sinf(f32 x){return .5f;}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    int states[]={20,236,1024,1025,1055,1056};
    int i,j,st,b,k;
    if(sizeof(Vtx)!=16 || (u8 *)&mesh.state-(u8 *)&mesh!=124 || (u8 *)&mesh.base-(u8 *)&mesh!=40)return 1;
    mesh.buffers[0]=dst[0];mesh.buffers[1]=dst[1];mesh.base=src;
    mesh.scaleX=2;mesh.scaleY=1;mesh.scaleZ=3;
    *(u8 **)((u8 *)player+796)=(u8 *)status;
    for(i=0;i<6;i++) {
        src[i].v.ob[0]=4;src[i].v.ob[1]=-2;src[i].v.ob[2]=3;
        src[i].v.flag=i?((i-1)%4)*256+(i==5?64:1):0;
    }
    for(b=0;b<2;b++)for(j=0;j<6;j++)for(mode=0;mode<4;mode++)for(k=0;k<=6;k++){
        D_800BE9C0=b;
        mesh.state=st=states[j];mesh.phase=2;
        mesh.count=k;mesh.initialized=k&1;
        init=lookup=rng=0;
        ((u8 *)status)[87]=mode==3;
        *(f32 *)((u8 *)player+20)=mode==1?56:0;
        for(i=0;i<6;i++)dst[0][i].v.ob[0]=dst[1][i].v.ob[0]=999;
        func_15119938(&mesh);
        if(init!=(1-(k&1)) || lookup!=(j!=5) || rng!=(j<2?2:0))return 2;
        if(st<1024)st=st==20?236:234;
        else if(st!=1056 && --st==1024)st=0;
        if(mode>=2 && j!=5)st=mode==3?1056:1055;
        if(mesh.state!=st || (j==3 && mesh.phase!=0))return 3;
        for(i=0;i<6;i++){
            if(dst[1-b][i].v.ob[0]!=999)return 4;
            if(i>=k){if(dst[b][i].v.ob[0]!=999)return 5;continue;}
            if(dst[b][i].v.ob[0]!=(i==5?10:8) || dst[b][i].v.ob[1]!=(i?1:-2) ||
               dst[b][i].v.ob[2]!=(i==5?-12:i?15:9))return 6;
        }
    }
    /* A quarter turn in Y/Z before the height clamp changes the final depth. */
    mesh.state=1056;mesh.phase=64;D_800BE9A4=0;
    func_15119938(&mesh);
    if(dst[1][1].v.ob[2]!=3 || dst[1][5].v.ob[0]!=2)return 7;
    /* The near-player override must take effect after computing this frame's bend. */
    mesh.state=236;mesh.phase=64;
    func_15119938(&mesh);
    if(mesh.state!=1056 || dst[1][1].v.ob[2]!=15)return 8;
    return 0;
}
"""


def check(source,conker):
    text=source.read_text()
    body='#include <ultra64.h>\nextern u8 D_800BE9C0;\nvoid func_151196D4(u8 *);\nf32 func_15048A40(u8);\nf32 func_150489B0(u8);\n'
    body+=text[text.index('extern f32 D_800A3160,'):text.index('\n}',text.index('void func_15119938('))+2]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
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
        fn = funcs['func_15119938']
        pos = fn['value']
        assert fn['size'] == 1672
        body = bytearray(text[pos:pos+1672])
        for off, entries in relocs.items():
            if not pos <= off < pos+1672:
                continue
            ((kind, name),) = entries
            val = 0x15047d60 if name=="sinf" else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x146de8:0x147470]
        assert body == orig
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_142560.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native mesh cases and unguarded IDO owner passed')
