"""Verify a full travel cycle, endpoint holds, displacement and sound ownership."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
f32 D_800A2F98=1.0f/255.0f, D_800A2F9C=1.0f/255.0f;
static Travel1575C r;
static int starts,stops,hits,fail;
void func_100111C8(u16 h){
    if(h!=0x8765 || stops!=hits)__builtin_trap();
    stops++;
}
u16 func_10010F88(s32 id,u16 vol,s16 a,u8 b,s32 c,s16 x,s16 y,s16 z,s16 near,s16 far){
    if(id!=131 || vol!=20480 || a || b || c || near!=200 || far!=1000 ||
        x!=r.x || y!=r.y || z!=r.z || hits+1!=stops)__builtin_trap();
    hits++;
    return 42;
}
u16 func_10010E78(u16 h,s32 id,u16 vol,s16 a,u8 b,s32 c,s16 x,s16 y,s16 z,s16 near,s16 far){
    if(h || id!=77 || vol!=32767 || a || b || c || near!=200 || far!=1000 ||
        x!=r.x || y!=r.y || z!=r.z)__builtin_trap();
    starts++;
    return fail?0:0x8765;
}
int main(void);
void _start(void){int result=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(result));}
static void tick(void){
    s16 x=r.x,y=r.y,z=r.z;
    func_1511575C(&r);
    if(r.dx!=(s16)(r.x-x) || r.dy!=(s16)(r.y-y) || r.dz!=(s16)(r.z-z))__builtin_trap();
}
int main(void){
    int duration,i,frames;
    if((u8 *)&r.motion-(u8 *)&r!=128 || (u8 *)&r.dx-(u8 *)&r!=90 ||
       (u8 *)&r.flags-(u8 *)&r!=79 || (u8 *)&r.travel-(u8 *)&r!=60)return 1;
    for(duration=1;duration<=255;duration++){
        starts=stops=hits=0;
        r.x=20;r.y=1000;r.z=-30;
        r.travel=0xfc000308|(duration<<16);
        r.sound=77;r.flags=0;r.originXY=0;r.motion=-1;
        tick();
        if(r.motion!=(u16)-30 || r.originXY!=((20<<16)|1000) || starts)return 2;
        r.flags=4;
        frames=(254/(255/duration))+1;
        for(i=0;i<frames;i++)tick();
        if((u32)r.motion>>16!=0xff64 || r.x!=532 || r.y!=744 || r.z!=162 ||
           starts!=1 || hits || (u32)r.sound!=0x8765004d)return 3;
        for(i=0;i<100;i++)tick();
        if((u32)r.motion>>16!=0xff00 || hits!=1 || stops!=1 || r.sound!=77)return 4;
        for(i=0;i<frames;i++)tick();
        if((u32)r.motion>>16!=157 || r.x!=20 || r.y!=1000 || r.z!=-30 ||
           hits!=(frames==1?1:2) || stops!=hits || r.sound!=77)return 5;
        for(i=0;i<99;i++)tick();
        if(r.motion!=(u16)-30)return 6;
    }
    fail=1;starts=0;
    tick();tick();
    if(starts!=2 || r.sound!=77)return 7;
    r.sound=0;tick();
    if(starts!=2)return 8;
    return 0;
}
"""


def check(source,conker):
    text=source.read_text()
    body='#include <ultra64.h>\n'
    body+=text[text.index('extern f32 D_800A2F98,'):text.index('\n}',text.index('void func_1511575C('))+2]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        # Match R4300 single-precision rounding at each operation, including endpoints.
        for opt in ('-O0','-O2'):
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
        fn = funcs['func_1511575C']
        pos = fn['value']
        assert fn['size'] == 1712
        body = bytearray(text[pos:pos+1712])
        for off, entries in relocs.items():
            if not pos <= off < pos+1712:
                continue
            ((kind, name),) = entries
            val = int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x142c0c:0x1432bc]
        assert body == orig
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_142560.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native travel cases and unguarded IDO owner passed')
