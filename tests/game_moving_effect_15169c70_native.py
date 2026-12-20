"""Test moving effects on a 32-bit host and audit the raw IDO output."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
s32 D_800BE9E4=1;
f32 D_800A6CB0=0.4f,D_800A6CB4=57.295776f,D_800A6CB8=57.295776f;
f32 D_800A6CBC=-0.4f,D_800A6CC0=0.7f,D_800A6CC4=-0.7f;
static int freed, released, bursts, rings, sparks;
static MovingEffect197120 e;
f32 func_15048A40(u8 x){return 1;}
f32 func_150484A0(f32 x,f32 z){return 0;}
f32 sqrtf(f32 x){return 1;}
s32 func_150ADA20(void){return 0x8000;}
void func_1510F800(s32 mode){}
s32 func_1510F8D8(s32 x,s32 y,s32 z,u8 **out){return 0;}
void func_15171200(s32 n,s32 k,f32 x,f32 y,f32 z,f32 a,f32 b,f32 c,f32 d,s32 v,s32 l,f32 f,u8 g,s32 h){bursts+=n;}
void func_151718F0(f32 x,f32 y,f32 z,f32 r,s32 l,f32 s,s32 k,s32 n,u8 f,s32 c){rings+=n;}
void func_151709B4(s32 x,s32 y,s32 z,s32 n,f32 s,u8 f,s32 c){sparks+=n;}
void func_1518CA04(s32 id){released+=id;}
void func_1516972C(void *p){freed+=p==&e;}
static int run(void){
    for(int k=0;k<=8;k++){
        e.impact=k;e.y=1;e.vy=-5.5f;e.vx=4;e.rebound=-0.5f;e.friction=0.5f;
        e.resource=7;e.drag=0.5f;e.life=5;e.clearance=2;
        freed=released=bursts=rings=sparks=0;
        func_15169C70(&e);
        if(e.y!=2||freed!=(k==1||k==3||k==4||k==8)||released!=7*freed)return 1;
        if(bursts!=(k==1?4:k==3?2:k==4?3:0)||sparks!=4*(k==3||k==5))return 2;
        if(rings!=(k==1?30:freed||k==6?0:4))return 3;
        if(k==6&&(e.life!=60||e.impact||e.vy!=0))return 4;
        if(!freed&&k!=6&&(e.life!=4||e.vx!=2||e.vy!=3))return 5;
        if(k==2&&e.spinX!=20)return 6;
    }
    freed=0;e.y=100;e.life=1;e.alpha=8;e.motion=1;e.phase=252;e.baseScale=10;
    func_15169C70(&e);
    if(freed||e.alpha!=4||e.life!=1||e.state!=2||e.phase!=4||e.scale!=14)return 7;
    func_15169C70(&e);
    return freed!=1;
}
void _start(void){int r=run(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
"""


def check(source,conker):
    body=source.read_text().split('} ContactEffect1516A3F4;')[0].rsplit('typedef struct',1)[0]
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
        fn = funcs['func_15169C70']
        pos = fn['value']
        assert fn['size'] == 1916
        body = bytearray(text[pos:pos+1916])
        orig=(conker/'conker.us.bin').read_bytes()[0x197120:0x1978a4]
        for off, entries in relocs.items():
            if not pos <= off < pos+1916:
                continue
            ((kind, name),) = entries
            val = int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        words=list(struct.unpack('>479I',body))
        # Retail recycles f0 for friction, reloading zero before stopping.
        for i in [332,339,343,346]:
            assert (words[i]>>16)&31==2
            words[i]-=2<<16
        for i in [110,116,215,254,315,328,337,357]:
            assert i+1+(words[i]&65535)>=359
            words[i]+=2
        words[359:359]=[0x44800000,0]
        # The frame step, shifted delta and alpha use different temporaries.
        for i,fields in [(456,[16]),(461,[21,16]),(462,[16]),(464,[16,11]),(465,[21,16])]:
            for shift in fields:
                old=(words[i]>>shift)&31
                words[i]+=({8:24,24:3,9:8}[old]-old)<<shift
        assert struct.pack('>481I',*words)==orig
        dest.write_bytes(body)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_197120.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native moving effect cases and unguarded IDO owner passed')
