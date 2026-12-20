"""Exercise camera script operations and verify the compiler output before padding."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
CameraShiftC3E20 cams[2], *D_800DBFF0=cams;
CameraQueryPoint points[4], *D_800DC020=points;
CameraEventC3E20 D_800D2DC0[3];
CameraEventSetupC3E20 D_800C3600;
struct127 D_800CC2D0[1];
s32 D_800D3840,D_80089520,D_800DC310[2][26],D_800D2DB4,D_80082FA0=1;
u8 D_800C365C,D_800DBFF4[2],actor[300];
f32 D_800D2DB0;
static int calls,queued;
s32 func_150969A0(s32 n){return queued;}
s32 func_15096A68(s32 n){calls++;return 0;}
s32 func_15123934(struct108 *c,s32 x,s32 y,s32 z,s32 m){calls=m;return 0;}
s32 func_151239CC(struct108 *c,s32 m){calls=m;return 0;}
void func_1512A390(void *c){calls++;}
void func_1512D748(struct108 *c,s32 x,s32 y){calls++;}
void func_151254F4(struct108 *c,s32 x){calls=x;}
void func_15124770(struct108 *c,s32 x){calls=x;}
void func_1512868C(struct108 *c){calls++;}
s32 func_15084000(s32 x){return x+1;}
void func_1512D560(u8 *c,s32 m,void *p){calls=calls*10+m;}
static int run(void){
    s32 p[]={0,0,2,-33,1,77,98304,-22};
    *(u8 **)((u8 *)&cams[1]+0x3D4)=actor;
    for(int i=1;i<=28;i++){
        calls=0;
        if(func_15096D78(2,i,p)||calls)return 1;
        if(func_15096D78(1,i,p)!=(i>=4&&i<=9))return 2;
        if((i==4||i==5)&&calls!=17)return 3;
        if(i==10&&(calls!=57||D_800DBFF4[1]!=3||!D_800D2DB4))return 4;
        if(i==11&&(calls!=6||D_800D2DB4))return 5;
        if(i==12&&(calls!=1||D_800D2DC0[2].scale!=1))return 6;
        if(i==14&&(cams[1].origin.unk4!=-33||cams[1].target.unk8!=-22))return 7;
        if((i==18||i==19)&&calls!=3)return 8;
    }
    if(points[2].x!=-33||points[2].z!=77||D_80089520!=1)return 9;
    D_800D3840=7;queued=1;calls=0;
    func_15096D78(1,12,p);
    if(calls||D_800D2DC0[2].scale!=1.5f||D_800D2DC0[2].flags!=77)return 10;
    D_800DC310[1][0]=5;
    return func_15096D78(1,17,p)!=1||calls!=1;
}
void _start(void){int r=run(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
"""


def check(source,conker):
    text=source.read_text()
    body=text.split('s32 func_15096970')[0]+'s32 func_150969A0(s32);\n'
    body+=text[text.index('extern s32 D_800D3840'):text.index('#undef CAMERA_FIELD')]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-mstackrealign','-mpreferred-stack-boundary=2','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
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
        fn = funcs['func_15096D78']
        pos = fn['value']
        assert fn['size'] == 2084
        body = bytearray(text[pos:pos+2084])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0xc4228:0xc4a4c]
        pool=(p/'constants.bin').read_bytes()
        table=[0x15096D78+x-pos for x in struct.unpack_from('>26I',pool)]
        assert struct.pack('>26I',*table)==rom[0x242990:0x2429f8]
        addresses={'.rodata':0x8009ded0}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+2084:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert set(bindings)=={108,116}
        # Restore independent instruction order and the temporary pointer register.
        words=list(struct.unpack('>521I',body))
        order=list(range(521))
        order[173:187]=[182,186,175,173,174,176,177,178,179,180,181,183,184,185]
        order[229],order[230],order[232]=230,232,229
        order[451:454],order[455]=[452,453,455],451
        assert sorted(order)==list(range(521))
        adjusted=[words[i] for i in order]
        for i in [226,227,228,230,237,239,241,245,441,442,448,449,451,453]:
            for shift in ({226:[16],227:[21,16],237:[16],239:[21,16],441:[16],
                           442:[21,16],448:[16,11]}.get(i,[21])):
                assert (adjusted[i]>>shift)&31==3
                adjusted[i]-=1<<shift
        assert struct.pack('>521I',*adjusted)==orig
        dest.write_bytes(body)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_C3E20.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native camera command cases and unguarded IDO owner passed')
